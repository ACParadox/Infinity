"""Local application API and same-origin frontend."""

import os
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from uuid import uuid4
from typing import Literal

from fastapi import APIRouter, FastAPI, HTTPException, Query, Response
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from .edits import Preview, new_draft, preview
from .generator import GenerationRequest, GenerationResult, generate, preserved, validate_new_configurations
from .optimizer import (OptimizationRequest, OptimizationResult, OptimizationSave, optimize,
                        validate_save_gain)
from .army_code import ArmyCodeExport, decode_army, encode_army
from .advisor import Advisor, AdvisorPolicy, BudgetAdvice, CompareRow, Option, RankedBudget, StressReport, compare_lists
from .capability_analysis import Assessment, Conditions, FEATURES
from .collection import Choice, CollectionEngine, CollectionReport, Summary
from .combat import CombatReport, combat_report
from .opponent import OpponentSpec, OpponentReport, resolve_opponent, opponent_report
from .fireteam_tactics import DetailedReport, detailed_report
from .deployment_plan import DeploymentPlan, PlanRequest, build_plan
from .order_economy import EconomyReport, economy_report
from .import_data import audit_report
from .missions import METRICS, Missions
from .models import ArmyList, CollectionMode, Count, Edit, GamePlanNote, ModelAssignment, Record, Snapshot, TacticalPreferences
from .personal import (Library, LibraryState, Mark, PersonalRating, compatibility, formation_key, marked_entries,
                       personal_candidate, personal_edit, template_from_block, validate_preferences)
from .planning import Planning
from .persistence import DraftStore, SavedList, now
from .learning import (GameResult, RecordGame, CorrectGame, LearningChange, LearningReport,
                       GAPS, scope_key, report as learning_report)
from .presentation import Overview, PortableList, export_text, marginal, overview
from .recommendations import (
    BudgetResult, BudgetTarget, Candidate, CandidateAvailability, Proposal, SelectConfiguration, catalog_candidates, configuration_edit,
    core_extensions, curated_budget, prioritize, recommendation_rank,
)
from .rules import Analysis, OrderState, analyze, search_blockers
from .tactics import Advice, TacticalContext, tactical_advice
from .workspace import EditOption, WorkspaceAction, curated_options, plan


class CreateDraft(Record):
    army_id: int
    format_id: str = "standard-300"
    name: str = ""
    collection_mode: CollectionMode | None = None


class GeneratedSave(Record):
    expected_revision: int
    expected_inventory_revision: str
    empty: bool = False
    allow_tentative: bool = False
    draft: ArmyList


class ArmyCodeImport(Record):
    code: str


class DraftResult(Record):
    id: str
    draft: ArmyList
    analysis: Analysis
    saved: SavedList
    overview: Overview
    collection: Summary


class Undo(Record):
    expected_revision: Count


class Rename(Undo):
    name: str


class SaveContext(Undo):
    context: TacticalContext


class SaveAdvisor(Undo):
    omissions: tuple[str, ...] = ()
    protected: tuple[str, ...] = ()


class CollectionChange(Undo):
    expected_inventory_revision: str
    action: Literal["mode", "assign", "reset", "unlock", "approve", "revoke", "revalidate"]
    mode: CollectionMode | None = None
    allow_conditional: bool | None = None
    body_id: str | None = None
    model_id: str | None = None
    mapping_id: str | None = None


class PlanChange(Undo):
    mission: str | None = None
    game_plan: str | None = None
    preferences: TacticalPreferences | None = None
    notes: tuple[GamePlanNote, ...] | None = None


class TemplateChange(Record):
    expected_revision: Count
    name: str = ""
    description: str = ""
    categories: tuple[str, ...] = ()
    key_profiles: tuple[str, ...] = ()
    rating: PersonalRating | None = None
    action: Literal["update", "duplicate", "delete"] = "update"


class MissionComparison(Record):
    other_id: str | None = None
    left_mission: str | None = None
    right_mission: str | None = None
    differences: bool = False


def create_app(snapshot: Snapshot | None = None, database: str | Path | None = None) -> FastAPI:
    project = Path(__file__).resolve().parents[1]
    local_database = project / ".local" / "lists.sqlite3"
    if database is None:
        database = os.environ.get("INFINITY_LIST_BUILDER_DB", str(local_database) if snapshot is None else ":memory:")
    if snapshot is None:
        fallback = Path(__file__).resolve().parents[1] / ".snapshot" / "snapshot.json"
        path = Path(os.environ.get("INFINITY_LIST_BUILDER_SNAPSHOT", fallback))
        if not path.is_file():
            raise RuntimeError(f"Snapshot missing at {path}. Run python -m backend.import_data --download.")
        snapshot = Snapshot.model_validate_json(path.read_bytes())
    app = FastAPI(title="InfinityListBuilder", version="1.0.0")
    router = APIRouter()
    store = DraftStore(database)
    app.state.store = store
    missions = Missions(snapshot)
    library = Library(store, snapshot, missions)
    planning = Planning(missions, library)
    advisor = Advisor(snapshot, planning=planning)
    inventory_path = Path(os.environ.get("INFINITY_LIST_BUILDER_INVENTORY", project / "data" / "inventory.json"))
    proxies_path = Path(os.environ.get("INFINITY_LIST_BUILDER_PROXIES", project / "data" / "proxies.json"))
    collection = CollectionEngine(snapshot, inventory_path, proxies_path)

    def get_draft(id_: str) -> ArmyList:
        try:
            return store.read(id_)[0]
        except KeyError as exc:
            raise HTTPException(404, "Draft not found.") from exc

    def view(id_: str, complete: bool = False) -> DraftResult:
        try:
            draft, saved = store.read(id_)
        except KeyError as exc:
            raise HTTPException(404, "Draft not found.") from exc
        result = analyze(draft, snapshot, complete=complete)
        return DraftResult(id=id_, draft=draft, saved=saved, analysis=result, overview=overview(draft, snapshot, result),
                           collection=collection.assess(draft).summary)

    def checked(operation):
        try:
            return operation()
        except KeyError as exc:
            raise HTTPException(404, "Draft not found.") from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    def decorated(draft: ArmyList, result: Preview) -> Preview:
        value, impact = advisor.decorate(draft, result)
        if impact:
            value = value.model_copy(update={"contributions": marginal(draft, result, snapshot)})
        return collection.decorate(draft, value)

    def stamp(edit: Edit | None, evaluated: Preview):
        revision = evaluated.collection["summary"]["inventory_revision"] if evaluated.collection else collection.revision
        return edit.model_copy(update={"expected_inventory_revision": revision}) if edit else None

    def collection_option(draft: ArmyList, item: Option) -> Option:
        if not item.preview:
            return item
        evaluated = collection.decorate(draft, item.preview)
        return item.model_copy(update={"edit": stamp(item.edit, evaluated), "preview": evaluated})

    def workspace_option(draft: ArmyList, item: EditOption | Proposal):
        evaluated = decorated(draft, item.preview)
        return item.model_copy(update={"edit": stamp(item.edit, evaluated), "preview": evaluated})

    def require_inventory(revision: str | None):
        if revision is not None and revision != collection.revision:
            raise ValueError("The inventory changed. Reload the checklist and preview again.")

    @router.get("/missions")
    def mission_presets():
        return {"missions": missions.data.missions, "decks": missions.data.decks,
                "presets": (*missions.data.presets, *library.read().presets.values()),
                "capabilities": {**{key: value[1] for key, value in FEATURES.items()},
                                 **{key: key.replace("-", " ").capitalize() for key in sorted(METRICS)}}}

    @router.get("/library")
    def read_library():
        state = library.read()
        return {"library": state, "warnings": {key: warning for key, template in state.templates.items()
                if (warning := compatibility(template, snapshot) or (
                    "The exact composition requires roster review." if not personal_candidate(template, snapshot) else None))}}

    @router.get("/lists/{id_}/playtests")
    def playtest_report(id_: str):
        draft = get_draft(id_)
        state = library.read()
        preferences = planning.preferences(draft,state)
        preset = missions.presets.get(draft.game_plan) or state.presets.get(draft.game_plan)
        mission,_=missions.resolve(draft)
        return {"report": learning_report(state,draft,preferences,preset,mission.revision if mission else "unresolved"),
                "games": sorted((g for g in state.games.values() if g.roster.army_id==draft.army_id),
                                key=lambda g:(g.feedback.played_on,g.recorded_at,g.id),reverse=True),
                "library_revision": state.revision, "gaps": {k:v[1] for k,v in GAPS.items()}}

    @router.post("/lists/{id_}/playtests", status_code=201)
    def record_playtest(id_: str, request: RecordGame):
        def change(current):
            # Executed inside the library's transaction; no revision race
            # between reading the roster and committing the historical copy.
            _, draft = store.checked(id_,request.expected_revision)
            if draft.snapshot_revision != snapshot.revision:
                raise ValueError("Open the played roster on its original snapshot before recording.")
            value = analyze(draft,snapshot,complete=True)
            if search_blockers(value,draft,snapshot,complete=True):
                raise ValueError("Record a complete locally supported played roster.")
            mission, warning = missions.resolve(draft)
            if not mission:
                raise ValueError(warning)
            army = snapshot.armies[draft.army_id]
            if any(g.list_id==id_ and g.roster.revision==draft.revision and g.feedback==request.feedback for g in current.games.values()):
                raise ValueError("An identical result is already recorded for this revision. Correct it or distinguish the separate game in your notes.")
            id_game = str(uuid4())
            game = GameResult(id=id_game,list_id=id_,recorded_at=now(),roster=draft,
                army_name=army.name,mission_name=mission.name,mission_source_revision=mission.revision,
                profile_names={t.profile_id:army.profiles[t.profile_id].name for t in draft.troopers},
                team_names={t.id:army.teams[t.family_id].name for t in draft.teams},
                validation=value.status,points=value.points,regular_orders=sum(g.flexible_regular for g in value.groups),
                feedback=request.feedback)
            return current.model_copy(update={"games":{**current.games,id_game:game}})
        return checked(lambda: library.change(request.expected_library_revision,change))

    @router.put("/library/playtests/{game_id}")
    def correct_playtest(game_id: str, request: CorrectGame):
        def change(current):
            game = current.games[game_id]
            corrected = GameResult.model_validate({**game.model_dump(),"feedback":request.feedback.model_dump()})
            return current.model_copy(update={"games":{**current.games,game_id:corrected}})
        return checked(lambda: library.change(request.expected_library_revision,change))

    @router.delete("/library/playtests/{game_id}")
    def delete_playtest(game_id: str, expected_library_revision: int):
        def change(current):
            games = dict(current.games)
            del games[game_id]
            return current.model_copy(update={"games":games})
        return checked(lambda: library.change(expected_library_revision,change))

    @router.put("/lists/{id_}/playtests/learning")
    def set_learning(id_: str, request: LearningChange):
        def change(current):
            _, draft = store.checked(id_,request.expected_revision)
            mission, warning = missions.resolve(draft)
            if not mission:
                raise ValueError(warning)
            return current.model_copy(update={"learning_scopes":{**current.learning_scopes,
                scope_key(draft):request.enabled}})
        return checked(lambda: library.change(request.expected_library_revision,change))

    @router.get("/library/export")
    def export_library() -> LibraryState:
        return library.read()

    @router.put("/library/preferences")
    def save_library(request: LibraryState):
        return checked(lambda: library.replace_preferences(request.revision, request))

    @router.post("/library/import")
    def import_library(request: LibraryState, expected_revision: int):
        return checked(lambda: library.import_data(expected_revision, request))

    @router.put("/library/marks")
    def mark_candidate(mark: Mark, expected_revision: int):
        def change(current):
            marks = {**current.marks}
            if mark.favorite or mark.hidden or mark.note or mark.rating:
                marks[mark.id] = mark
            else:
                marks.pop(mark.id, None)
            return current.model_copy(update={"marks": marks})
        return checked(lambda: library.change(expected_revision, change))

    @router.post("/lists/{id_}/library/{block_id}", status_code=201)
    def save_template(id_: str, block_id: str, request: TemplateChange, list_revision: int):
        draft = get_draft(id_)
        if draft.revision != list_revision:
            raise HTTPException(409, "The source list changed. Reload before saving this block.")
        item = checked(lambda: template_from_block(draft, block_id, snapshot, valid_name(request.name), request.description,
                                                   request.categories, request.rating, request.key_profiles))
        return checked(lambda: library.change(request.expected_revision, lambda state: state.model_copy(update={
            "templates": {**state.templates, item.id: item}})))

    @router.put("/library/templates/{id_}")
    def manage_template(id_: str, request: TemplateChange):
        def change(state):
            templates = {**state.templates}
            found = templates[id_]
            if request.action == "delete":
                templates.pop(id_)
            else:
                from uuid import uuid4
                duplicate = request.action == "duplicate"
                key = "personal-" + uuid4().hex if duplicate else id_
                revision = 1 if duplicate else found.revision + 1
                config = found.configuration.model_copy(update={"id": key, "label": valid_name(request.name),
                    "rationale": request.description, "categories": request.categories or found.configuration.categories,
                    "key_profiles": request.key_profiles or found.configuration.key_profiles,
                    "source": found.configuration.source.model_copy(update={"path": key, "revision": str(revision)})})
                templates[key] = found.model_copy(update={"id": key, "revision": revision,
                                                          "configuration": config, "rating": request.rating})
            return state.model_copy(update={"templates": templates})
        return checked(lambda: library.change(request.expected_revision, change))

    @router.get("/lists/{id_}/mission")
    def mission_report(id_: str, mission: str | None = None, deck: str | None = None):
        draft = get_draft(id_)
        effective = planning.protected_context(draft, planning.preferences(draft))
        report = checked(lambda: missions.report(effective, advisor.baseline(effective)[1], mission, deck))
        troops, blocks = {t.id for t in draft.troopers}, {b.id for b in draft.blocks}
        stale = {i: (*[key for key in note.trooper_ids if key not in troops],
                     *[key for key in note.block_ids if key not in blocks]) for i, note in enumerate(draft.game_notes)}
        return {"report": report, "stale_references": stale, "preferences": planning.preferences(draft)}

    @router.put("/lists/{id_}/mission")
    def save_plan(id_: str, request: PlanChange):
        def update(draft):
            if draft.snapshot_revision != snapshot.revision:
                raise ValueError("Open this list on its original roster snapshot before editing.")
            changes = {"revision": draft.revision + 1}
            if request.mission is not None:
                mission, warning = missions.resolve(draft, request.mission)
                if not mission:
                    raise ValueError(warning)
                changes.update(mission=mission.id, mission_revision=mission.revision)
            if request.game_plan is not None:
                if request.game_plan not in missions.presets and request.game_plan not in library.read().presets:
                    raise ValueError("Choose an available game-plan preset.")
                changes["game_plan"] = request.game_plan
            if request.preferences is not None:
                validate_preferences(request.preferences)
                changes["tactical_preferences"] = request.preferences
            if request.notes is not None:
                changes["game_notes"] = request.notes
            return draft.model_copy(update=changes), None
        checked(lambda: store.change(id_, request.expected_revision, update))
        return view(id_)

    @router.post("/lists/{id_}/mission/compare")
    def compare_missions(id_: str, request: MissionComparison):
        left, right = get_draft(id_), get_draft(request.other_id or id_)
        first, second = checked(lambda: (advisor.baseline(left)[1], advisor.baseline(right)[1]))
        shared = request.left_mission if request.other_id else None
        left_report = missions.report(left, first, request.left_mission)
        right_report = missions.report(right, second, request.right_mission or shared)
        rows = compare_lists(left, right, first, second)
        left_collection, right_collection = collection.assess(left).summary, collection.assess(right).summary
        return {"left": left_report, "right": right_report, "rows": [row for row in rows if not request.differences or row.different],
                "left_collection": left_collection, "right_collection": right_collection}

    @router.get("/armies")
    def armies():
        return [{"id": army.id, "name": army.name, "slug": army.slug, "status": army.verification}
                for army in snapshot.armies.values()]

    @router.get("/armies/{army_id}")
    def roster(army_id: int):
        if army_id not in snapshot.armies:
            raise HTTPException(404, "Army not found.")
        return snapshot.armies[army_id]

    @router.get("/armies/{army_id}/catalog")
    def catalog(army_id: int, include_history: bool = False, profile_id: str | None = None,
                category: str | None = None, unit_id: int | None = None, status: str = "approved",
                rating: str | None = None, tag: str | None = None, formation: str | None = None,
                max_points: int | None = None, max_swc: Decimal | None = None):
        if army_id not in snapshot.catalogs:
            raise HTTPException(404, "Catalog not found.")
        if include_history:
            return list(snapshot.catalogs[army_id].values())
        return catalog_selection(army_id, profile_id, category, unit_id, status, rating, tag, formation,
                                 max_points, max_swc)

    @lru_cache(maxsize=64)
    def catalog_selection(army_id, profile_id, category, unit_id, status, rating, tag, formation,
                          max_points=None, max_swc=None):
        return catalog_candidates(snapshot, army_id, profile_id=profile_id, category=category, unit_id=unit_id,
                                  statuses=set(status.split(",")), rating=rating, tag=tag, formation=formation,
                                  max_points=max_points, max_swc=max_swc)

    @router.get("/catalog/import-report")
    def import_report():
        return audit_report(snapshot)

    @router.post("/lists", status_code=201)
    def create(request: CreateDraft) -> DraftResult:
        try:
            draft = new_draft(snapshot, request.army_id, request.format_id, request.name)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        draft = draft.model_copy(update={"collection": draft.collection.model_copy(update={
            "mode": request.collection_mode or planning.preferences(draft).collection_mode or "unrestricted",
            "inventory_revision": collection.revision})})
        # Defaults are real purchases at revision zero. Store their initial model
        # assignments with the draft, even when a collection warning remains.
        # Do not re-run initialization on import, duplicate, reopen or history.
        if draft.troopers:
            draft = collection.persist(draft, collection.assess(draft))
        return view(store.add(draft))

    @router.get("/lists")
    def saved_lists() -> list[SavedList]:
        return store.all()

    @router.get("/lists/{id_}")
    def open_list(id_: str) -> DraftResult:
        return view(id_)

    def valid_name(name):
        if not (name := name.strip()) or len(name) > 120:
            raise HTTPException(422, "Enter a list name between 1 and 120 characters.")
        return name

    @router.patch("/lists/{id_}")
    def rename(id_: str, request: Rename) -> DraftResult:
        name = valid_name(request.name)
        def update(draft):
            return draft.model_copy(update={"name": name, "revision": draft.revision + 1}), None
        checked(lambda: store.change(id_, request.expected_revision, update))
        return view(id_)

    @router.put("/lists/{id_}/context")
    def save_context(id_: str, request: SaveContext) -> DraftResult:
        def update(draft):
            army = snapshot.armies.get(draft.army_id)
            if not army or draft.snapshot_revision != snapshot.revision:
                raise ValueError("Revalidate the roster snapshot before editing.")
            troops = {item.id: item for item in draft.troopers}
            ids = request.context
            if any(key is not None and key not in troops for key in (ids.exposed_lieutenant, ids.expensive_primary)):
                raise ValueError("Tactical context must refer to a purchased trooper.")
            if ids.exposed_lieutenant and not army.profiles[troops[ids.exposed_lieutenant].profile_id].orders.get("LIEUTENANT"):
                raise ValueError("The exposure target must be a Lieutenant.")
            return draft.model_copy(update={**ids.model_dump(), "revision": draft.revision + 1}), None
        checked(lambda: store.change(id_, request.expected_revision, update))
        return view(id_)

    @router.post("/lists/{id_}/duplicate", status_code=201)
    def duplicate(id_: str, request: Rename) -> DraftResult:
        draft = get_draft(id_)
        if draft.revision != request.expected_revision:
            raise HTTPException(409, "Reload the saved list before duplicating.")
        return view(store.add(draft.model_copy(update={"name": valid_name(request.name), "revision": 0})))

    @router.delete("/lists/{id_}", status_code=204)
    def delete(id_: str, expected_revision: int):
        checked(lambda: store.delete(id_, expected_revision))
        return Response(status_code=204)

    @router.post("/lists/import/army", status_code=201)
    def import_army(request: ArmyCodeImport) -> DraftResult:
        try:
            draft = decode_army(request.code, snapshot)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        # Import the actual roster once; never reapply faction defaults.
        draft = collection.persist(draft, collection.assess(draft))
        return view(store.add(draft))

    @router.post("/lists/{id_}/generate")
    def generate_lists(id_: str, request: GenerationRequest) -> GenerationResult:
        return checked(lambda: generate(get_draft(id_), request, snapshot, collection))

    @router.post("/lists/{id_}/generate/save", status_code=201)
    def save_generated(id_: str, request: GeneratedSave) -> DraftResult:
        def save():
            source = get_draft(id_)
            require_inventory(request.expected_inventory_revision)
            draft = request.draft
            if (source.revision != request.expected_revision or draft.snapshot_revision != snapshot.revision
                    or draft.army_id != source.army_id or draft.format_id != source.format_id
                    or draft.collection.inventory_revision != collection.revision):
                raise ValueError("The source or inventory changed. Generate again before saving.")
            if not request.empty:
                if not preserved(source, draft) or any(
                    a.locked and draft.collection.assignments.get(k) != a
                    for k, a in source.collection.assignments.items()):
                    raise ValueError("The candidate changes an existing purchase, Fireteam, block or locked miniature.")
            validate_new_configurations(None if request.empty else source, draft, snapshot, request.allow_tentative)
            if blockers := search_blockers(analyze(draft, snapshot, complete=True), draft, snapshot, complete=True):
                raise ValueError("The generated list fails supported local checks: " + "; ".join(d.message for d in blockers))
            encode_army(draft, snapshot)
            report = collection.assess(draft)
            if draft.collection.mode != "unrestricted" and report.summary.missing:
                raise ValueError("The generated list no longer meets its collection restrictions.")
            draft = collection.persist(draft, report).model_copy(update={"revision": 0})
            return view(store.add(draft))
        return checked(save)

    @router.post("/lists/{id_}/optimize")
    def optimize_list(id_: str, request: OptimizationRequest) -> OptimizationResult:
        return checked(lambda: optimize(get_draft(id_), request, snapshot, collection, advisor))

    @router.post("/lists/{id_}/optimize/save", status_code=201)
    def save_optimized(id_: str, payload: OptimizationSave) -> DraftResult:
        def save():
            source = get_draft(id_)
            report = validate_save_gain(source, payload.draft, payload.request, snapshot, collection, advisor)
            draft = collection.persist(payload.draft, report).model_copy(update={"revision": 0})
            return view(store.add(draft))
        return checked(save)

    @router.get("/lists/{id_}/export/army")
    def export_army(id_: str) -> ArmyCodeExport:
        draft = get_draft(id_)
        return checked(lambda: encode_army(draft, snapshot))

    @router.post("/lists/import", status_code=201)
    def import_list(request: PortableList) -> DraftResult:
        draft = request.draft
        if request.version != 1 or request.format != "infinity-list-builder":
            raise HTTPException(422, "Unsupported native list format or version.")
        army = snapshot.armies.get(draft.army_id)
        missing = sorted({item.profile_id for item in draft.troopers if not army or item.profile_id not in army.profiles})
        if draft.snapshot_revision != snapshot.revision or draft.ruleset_id not in (None, snapshot.rules.id) or missing:
            raise HTTPException(422, {"message": "The native list references a different roster or rules snapshot.",
                                      "saved_snapshot": draft.snapshot_revision, "active_snapshot": snapshot.revision,
                                      "missing_profiles": missing})
        owners = {item.id: set(item.member_ids) for item in draft.blocks}
        if any(item.id not in owners.get(item.owner_block_id, set()) for item in draft.troopers):
            raise HTTPException(422, "Every imported trooper needs a valid owning block.")
        result = analyze(draft, snapshot)
        errors = [issue.model_dump(mode="json") for issue in result.diagnostics
                  if issue.severity == "error" or issue.code in {"block-catalog", "snapshot-or-format"}]
        if errors:
            raise HTTPException(422, errors)
        return view(store.add(draft))

    @router.get("/lists/{id_}/export")
    def native_export(id_: str) -> PortableList:
        return PortableList(draft=get_draft(id_))

    @router.get("/lists/{id_}/export/text", response_class=PlainTextResponse)
    def text_export(id_: str):
        draft = get_draft(id_)
        if draft.snapshot_revision != snapshot.revision:
            raise HTTPException(409, "Revalidation is required before readable export. Native export is available.")
        return export_text(draft, snapshot)

    @router.get("/lists/{id_}/analysis")
    def analysis(id_: str, complete: bool = False) -> DraftResult:
        return view(id_, complete)

    @router.get("/collection/inventory")
    def inventory_view():
        engine = collection
        return {"revision": engine.revision, "confirmed": len(engine.instances), "inventory": engine.inventory,
                "proxies": engine.catalog, "reported_baseline": 253}

    @router.get("/collection/coverage/{army_id}")
    def collection_coverage(army_id: int):
        if army_id not in snapshot.armies:
            raise HTTPException(404, "Army is unavailable in this snapshot.")
        return collection.coverage(army_id)

    @router.post("/collection/inventory/refresh")
    def refresh_inventory():
        nonlocal collection
        with store.lock:
            try:
                collection = checked(lambda: CollectionEngine(snapshot, inventory_path, proxies_path))
            except OSError as exc:
                raise HTTPException(409, "The local inventory or proxy file could not be read.") from exc
            return {"revision": collection.revision, "confirmed": len(collection.instances)}

    @router.get("/lists/{id_}/collection")
    def list_collection(id_: str) -> CollectionReport:
        return collection.assess(get_draft(id_))

    @router.get("/lists/{id_}/collection/choices")
    def collection_choices(id_: str, body: str) -> tuple[Choice, ...]:
        return checked(lambda: collection.alternatives(get_draft(id_), body))

    @router.get("/lists/{id_}/collection/checklist", response_class=PlainTextResponse)
    def checklist(id_: str):
        draft = get_draft(id_)
        if draft.snapshot_revision != snapshot.revision:
            raise HTTPException(409, "Checklist requires the roster snapshot used by this saved list.")
        labels = {item.id: item.name for item in overview(draft, snapshot, analyze(draft, snapshot)).blocks}
        return collection.checklist(draft, labels)

    @router.put("/lists/{id_}/collection")
    def update_collection(id_: str, request: CollectionChange) -> DraftResult:
        def update(draft):
            require_inventory(request.expected_inventory_revision)
            if draft.snapshot_revision != snapshot.revision:
                raise ValueError("Collection changes require the roster snapshot used by this saved list.")
            preferences = draft.collection
            assignments = dict(preferences.assignments)
            approvals = set(preferences.local_approvals)
            body_id = request.body_id
            if request.action in {"assign", "approve", "reset", "unlock", "revoke"}:
                if body_id is None:
                    raise ValueError("Choose a required body.")
                options = collection.alternatives(draft, body_id)
                if request.action == "assign":
                    choice = next((c for c in options if c.model_id == request.model_id), None)
                    if not choice or not collection.usable(choice, preferences):
                        raise ValueError("Choose an available miniature eligible in this collection mode.")
                    if any(key != body_id and value.locked and value.model_id == choice.model_id
                           for key, value in assignments.items()):
                        raise ValueError("That physical miniature is already locked to another body.")
                    pool = collection.instances[choice.model_id]
                    assignments[body_id] = ModelAssignment(model_id=choice.model_id, fingerprint=pool.fingerprint(), locked=True)
                elif request.action == "approve":
                    if not request.mapping_id or not any(c.mapping_id == request.mapping_id for c in options):
                        raise ValueError("Only a physically compatible proxy can be approved.")
                    approvals.add(request.mapping_id)
                elif request.action == "revoke":
                    approvals.discard(request.mapping_id)
                elif request.action == "reset":
                    assignments.pop(body_id, None)
                elif previous := assignments.get(body_id):
                    assignments[body_id] = previous.model_copy(update={"locked": False})
            elif request.action == "mode":
                if request.mode:
                    preferences = preferences.model_copy(update={"mode": request.mode})
                if request.allow_conditional is not None:
                    preferences = preferences.model_copy(update={"allow_conditional": request.allow_conditional})
            preferences = preferences.model_copy(update={"assignments": assignments, "local_approvals": tuple(sorted(approvals))})
            draft = draft.model_copy(update={"collection": preferences, "revision": draft.revision + 1})
            return collection.persist(draft, collection.assess(draft)), None
        checked(lambda: store.change(id_, request.expected_revision, update))
        return view(id_)

    @router.post("/lists/{id_}/order-scenario")
    def order_scenario(id_: str, state: OrderState) -> Analysis:
        draft = get_draft(id_)
        return analyze(draft, snapshot, state=state)

    @router.post("/lists/{id_}/tactics")
    def tactics(id_: str, context: TacticalContext) -> tuple[Advice, ...]:
        draft = get_draft(id_)
        return tactical_advice(draft, snapshot, context)

    @router.get("/lists/{id_}/candidates")
    def list_candidates(id_: str, category: str | None = None, profile_id: str | None = None,
                        unit_id: int | None = None, status: str = "approved", rating: str | None = None,
                        tag: str | None = None, formation: str | None = None, group: int = Query(1, ge=1, le=2),
                        exposed_lieutenant: str | None = None, expensive_primary: str | None = None,
                        include_unavailable: bool = False,
                        sort: Literal["grade", "contextual", "collection"] = "grade",
                        collection_mode: CollectionMode | None = None,
                        exact_owned: bool = False, approved_available: bool = False,
                        max_missing: int | None = Query(None, ge=0),
                        min_remaining: int | None = Query(None, ge=0),
                        proxy_tier: Literal["A", "B", "C"] | None = None,
                        favorites_only: bool = False, favorites_first: bool = False,
                        show_hidden: bool = False, personal_only: bool = False,
                        ) -> list[Candidate]:
        draft = get_draft(id_)
        engine = collection
        army_id = draft.army_id
        state = library.read()
        raw = [] if personal_only else list(catalog_selection(army_id, profile_id, category, unit_id, status, rating, tag, formation))
        if not rating and not tag:
            for t in state.templates.values():
                if t.army != army_id:
                    continue
                candidate = personal_candidate(t, snapshot)
                if not candidate or category and category not in candidate.categories:
                    continue
                if unit_id and not any(m.unit_id == unit_id for m in candidate.configuration.members):
                    continue
                if profile_id and not any(m.profile_id == profile_id for m in candidate.configuration.members):
                    continue
                if formation and formation not in (candidate.formations[0].choices.values() or ("solo",)):
                    if formation != "solo" or candidate.formations[0].choices:
                        continue
                raw.append(candidate)
        official = analyze(draft, snapshot)
        player_draft = draft.model_copy(update={
            "exposed_lieutenant": exposed_lieutenant or draft.exposed_lieutenant,
            "expensive_primary": expensive_primary or draft.expensive_primary,
        })
        baseline = (advisor.baseline(player_draft)[1] if sort == "contextual" or
                    planning.protected_context(player_draft, planning.preferences(player_draft, state)).protected_capabilities
                    else None)
        advice = tactical_advice(draft, snapshot, TacticalContext(
            exposed_lieutenant=exposed_lieutenant or draft.exposed_lieutenant,
            expensive_primary=expensive_primary or draft.expensive_primary))
        probe = "candidate-probe"
        existing_ids = {block.id for block in draft.blocks}
        while probe in existing_ids:
            probe += "-next"
        available = []
        for candidate in raw:
            choices = []
            affordability = []
            applied_marks = []
            for choice in candidate.formations:
                marks = marked_entries(state, candidate, army_id, choice)
                hidden = any(mark.hidden for mark in marks)
                if (hidden and not show_hidden) or (favorites_only and not any(mark.favorite for mark in marks)):
                    continue
                request = SelectConfiguration(expected_revision=draft.revision, block_id=candidate.block_id,
                                              configuration_id=candidate.configuration.id, instance_id=probe,
                                              role=category, formations=choice.choices, families=choice.families,
                                              opt_in=True, group=group, personal_revision=candidate.personal_revision)
                try:
                    edit = configuration_for(draft, request)
                    proposed = preview(player_draft, edit, snapshot, official)
                    fit = None
                    if baseline is not None:
                        proposed, fit = advisor.decorate(player_draft, proposed, baseline)
                    physical = engine.assess(proposed.proposed, collection_mode) if proposed.accepted else None
                    summary = physical.summary if physical else None
                    if (exact_owned and (not summary or summary.status != "exact")
                            or approved_available and (not summary or summary.missing)
                            or max_missing is not None and (not summary or summary.missing > max_missing)
                            or min_remaining is not None and (not summary or summary.remaining_compatible < min_remaining)
                            or proxy_tier and not (physical and any(i.choice and i.choice.tier == proxy_tier for i in physical.items))):
                        continue
                    accepted = proposed.accepted and not (summary and summary.mode != "unrestricted" and summary.missing)
                    entry = CandidateAvailability(accepted=accepted, points=proposed.delta.points,
                                                  net_swc=proposed.delta.swc_spent - proposed.delta.swc_bonus,
                                                  reason=" ".join(issue.message for issue in proposed.blockers) or None,
                                                  collection=summary.model_dump(mode="json") if summary else None,
                                                  tactical=fit.model_dump(mode="json") if fit else None)
                except ValueError as exc:
                    entry = CandidateAvailability(accepted=False, reason=str(exc))
                if entry.accepted or include_unavailable:
                    choices.append(choice)
                    affordability.append(entry)
                    applied_marks.extend(marks)
            if choices:
                available.append(prioritize(candidate.model_copy(update={"formations": tuple(choices),
                    "availability": tuple(affordability), "favorite": any(mark.favorite for mark in applied_marks),
                    "hidden": any(mark.hidden for mark in applied_marks),
                    "personal_rating": next((m.rating for m in applied_marks if m.rating), candidate.personal_rating),
                    "personal_note": next((m.note for m in applied_marks if m.note), "")}),
                                            draft, snapshot, advice, group))
        def candidate_key(candidate):
            status_rank, grade = recommendation_rank(candidate.status, candidate.rating)
            fits = [item.tactical["score"] for item in candidate.availability if item.accepted and item.tactical]
            collection_rank = min(((item.collection["missing"], item.collection["conflicts"],
                                    item.collection["conditional"], item.collection["proxies"])
                                   for item in candidate.availability if item.collection
                                   and (item.accepted or not any(a.accepted for a in candidate.availability))),
                                  default=(999, 999, 999, 999))
            unavailable = not any(item.accepted for item in candidate.availability)
            # Explicit collection sorting puts packable legal options ahead of
            # unavailable ones, without changing tactical grades or the default sort.
            return (0 if sort == "collection" else status_rank, unavailable,
                    not candidate.favorite if favorites_first else False,
                    collection_rank if sort == "collection" else (),
                    status_rank if sort == "collection" else 0,
                    -max(fits, default=-1e6) if sort == "contextual" else grade,
                    grade if sort == "contextual" else -candidate.tactical_priority,
                    candidate.configuration.id)
        return sorted(available, key=candidate_key)

    @router.get("/advisor/policy")
    def advisor_policy() -> AdvisorPolicy:
        return advisor.policy

    @router.post("/lists/{id_}/opponent-matchup")
    def opponent_matchup(id_: str, request: OpponentSpec) -> OpponentReport:
        def report():
            draft = get_draft(id_)
            effective = planning.protected_context(draft, planning.preferences(draft))
            return opponent_report(effective,snapshot,advisor.baseline(effective)[1],resolve_opponent(request,snapshot))
        return checked(report)

    @router.post("/lists/{id_}/deployment-plan")
    def deployment_plan(id_: str, request: PlanRequest) -> DeploymentPlan:
        def report():
            draft = get_draft(id_)
            effective = planning.protected_context(draft, planning.preferences(draft))
            return build_plan(effective,snapshot,missions,request)
        return checked(report)

    @router.get("/lists/{id_}/fireteam-tactics")
    def fireteam_tactics(id_: str) -> DetailedReport:
        def report():
            draft = get_draft(id_)
            return detailed_report(draft,snapshot,advisor.baseline(draft)[1])
        return checked(report)

    @router.get("/lists/{id_}/order-economy")
    def list_order_economy(id_: str) -> EconomyReport:
        def report():
            draft = get_draft(id_)
            assessment = advisor.baseline(draft)[1]
            return economy_report(draft, snapshot, assessment, combat_report(draft, snapshot, assessment))
        return checked(report)

    @router.get("/lists/{id_}/combat")
    def combat(id_: str, distance: int | None = Query(None, ge=1, le=96),
               cover: bool = True, opponent_cover: bool = True) -> CombatReport:
        def report():
            draft = get_draft(id_)
            return combat_report(draft, snapshot, advisor.baseline(draft)[1], all_profiles=True,
                                 distance=distance, cover=cover, opponent_cover=opponent_cover)
        return checked(report)

    @router.get("/lists/{id_}/advisor")
    def assessment(id_: str) -> Assessment:
        return checked(lambda: advisor.baseline(get_draft(id_))[1])

    @router.get("/lists/{id_}/advisor/next")
    def next_edits(id_: str) -> tuple[Option, ...]:
        draft = get_draft(id_)
        def options():
            accepted = []
            state = library.read()
            hidden_configs = {mark.key for mark in state.marks.values() if mark.army == draft.army_id and mark.hidden
                              and mark.kind in {"block", "configuration"}}
            for item in advisor.next_edits(draft, all_options=True):
                if any(b.variant_id in hidden_configs or b.template_id in hidden_configs for b in item.edit.put_blocks):
                    continue
                evaluated = collection_option(draft, item)
                if evaluated.preview.accepted:
                    accepted.append(evaluated)
                    if len(accepted) == advisor.policy.search["results"]:
                        break
            return tuple(accepted)
        return checked(options)

    @router.post("/lists/{id_}/advisor/stress")
    def stress(id_: str, conditions: Conditions) -> StressReport:
        return checked(lambda: advisor.stress(get_draft(id_), conditions))

    @router.get("/lists/{id_}/advisor/formations")
    def formations(id_: str, profile_id: str, group: int = Query(1, ge=1, le=2), role: str | None = None,
                   opt_in: bool = False, replace_block: str | None = None) -> tuple[Option, ...]:
        draft = get_draft(id_)
        return checked(lambda: tuple(collection_option(draft, item) for item in
                                     advisor.opportunity(draft, profile_id, group, role, opt_in, replace_block=replace_block)))

    @router.get("/lists/{id_}/advisor/compare/{other_id}")
    def compare(id_: str, other_id: str, differences: bool = False) -> tuple[CompareRow, ...]:
        first, second = get_draft(id_), get_draft(other_id)
        result = checked(lambda: compare_lists(first, second, advisor.baseline(first)[1], advisor.baseline(second)[1]))
        return tuple(row for row in result if not differences or row.different)

    @router.post("/lists/{id_}/advisor/budget")
    def ranked_budget(id_: str, request: RankedBudget) -> BudgetAdvice:
        draft = get_draft(id_)
        result = checked(lambda: advisor.budget(draft, request))
        options = [collection_option(draft, item) for item in result.options]
        return result.model_copy(update={"options": tuple(sorted(options, key=lambda item: not item.preview.accepted))})

    @router.put("/lists/{id_}/advisor/preferences")
    def advisor_preferences(id_: str, request: SaveAdvisor) -> DraftResult:
        if not (set(request.omissions) | set(request.protected)) <= FEATURES.keys():
            raise HTTPException(422, "Choose a tracked capability.")
        if set(request.omissions).intersection(request.protected):
            raise HTTPException(422, "Choose omission or protection for a capability, not both.")
        def update(draft):
            advisor.baseline(draft)
            changes = {"intentional_omissions": tuple(dict.fromkeys(request.omissions)),
                       "protected_capabilities": tuple(dict.fromkeys(request.protected)),
                       "revision": draft.revision + 1}
            return draft.model_copy(update=changes), None
        checked(lambda: store.change(id_, request.expected_revision, update))
        return view(id_)

    def configuration_for(draft: ArmyList, request: SelectConfiguration) -> Edit:
        if request.block_id.startswith("personal-"):
            return personal_edit(draft, request, library.read().templates.get(request.block_id), snapshot)
        return configuration_edit(draft, request, snapshot)

    def curated_edit(draft: ArmyList, request: SelectConfiguration) -> Edit:
        try:
            return configuration_for(draft, request)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @router.post("/lists/{id_}/configuration-preview")
    def configuration_preview(id_: str, request: SelectConfiguration) -> Preview:
        checked(lambda: require_inventory(request.expected_inventory_revision))
        draft = get_draft(id_)
        return decorated(draft, preview(draft, curated_edit(draft, request), snapshot))

    def apply(id_: str, expected: int, build_edit, inventory_revision: str | None = None) -> Preview:
        def update(draft):
            edit = build_edit(draft)
            require_inventory(inventory_revision or edit.expected_inventory_revision)
            result = decorated(draft, preview(draft, edit, snapshot))
            if not result.accepted:
                raise HTTPException(409, result.model_dump(mode="json"))
            return result.proposed, result
        return checked(lambda: store.change(id_, expected, update))

    @router.post("/lists/{id_}/configuration-edits")
    def configuration_apply(id_: str, request: SelectConfiguration) -> Preview:
        return apply(id_, request.expected_revision, lambda draft: curated_edit(draft, request),
                     request.expected_inventory_revision)

    @router.get("/lists/{id_}/core-extensions/{team_id}")
    def extensions(id_: str, team_id: str) -> tuple[Proposal, ...]:
        draft = get_draft(id_)
        try:
            return tuple(workspace_option(draft, item) for item in core_extensions(draft, team_id, snapshot))
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @router.post("/lists/{id_}/budget-suggestions")
    def budget(id_: str, target: BudgetTarget) -> BudgetResult:
        draft = get_draft(id_)
        def evaluate():
            baseline = advisor.baseline(draft)[1]
            result = curated_budget(draft, target, snapshot)
            suggestions = []
            for proposal in result.suggestions:
                evaluated, fit = advisor.decorate(draft, proposal.preview, baseline)
                if evaluated.accepted:
                    evaluated = collection.decorate(draft, evaluated)
                    suggestions.append((fit.score, proposal.model_copy(update={"preview": evaluated,
                                                                              "edit": stamp(proposal.edit, evaluated)})))
            suggestions.sort(key=lambda pair: -pair[0])
            return result.model_copy(update={"suggestions": tuple(item for _, item in suggestions)})
        return checked(evaluate)

    @router.post("/lists/{id_}/preview")
    def preview_edit(id_: str, edit: Edit) -> Preview:
        checked(lambda: require_inventory(edit.expected_inventory_revision))
        draft = get_draft(id_)
        return decorated(draft, preview(draft, edit, snapshot))

    @router.post("/lists/{id_}/edits")
    def apply_edit(id_: str, edit: Edit) -> Preview:
        return apply(id_, edit.expected_revision, lambda _: edit)

    @router.post("/lists/{id_}/workspace-preview")
    def workspace_preview(id_: str, request: WorkspaceAction) -> tuple[EditOption, ...]:
        draft = get_draft(id_)
        options = checked(lambda: plan(draft, request, snapshot))
        return tuple(workspace_option(draft, option) for option in options)

    @router.get("/lists/{id_}/variants/{block_id}")
    def block_variants(id_: str, block_id: str, opt_in: bool = False) -> tuple[EditOption, ...]:
        draft = get_draft(id_)
        if draft.snapshot_revision != snapshot.revision:
            raise HTTPException(409, "Revalidate the list before editing its configurations.")
        return tuple(workspace_option(draft, option)
                     for option in curated_options(draft, block_id, snapshot, opt_in))

    @router.post("/lists/{id_}/undo")
    def undo(id_: str, request: Undo) -> DraftResult:
        checked(lambda: store.navigate(id_, request.expected_revision, -1))
        return view(id_)

    @router.post("/lists/{id_}/redo")
    def redo(id_: str, request: Undo) -> DraftResult:
        checked(lambda: store.navigate(id_, request.expected_revision, 1))
        return view(id_)

    app.include_router(router)
    app.include_router(router, prefix="/api", include_in_schema=False)
    frontend = project / "frontend" / "dist"
    if frontend.is_dir():
        app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
    return app
