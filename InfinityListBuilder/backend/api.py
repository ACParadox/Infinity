"""Local application API and same-origin frontend."""

import os
from decimal import Decimal
from pathlib import Path

from fastapi import APIRouter, FastAPI, HTTPException, Query, Response
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from .edits import Preview, new_draft, preview
from .import_data import audit_report
from .models import ArmyList, Count, Edit, Record, Snapshot
from .persistence import DraftStore, SavedList
from .presentation import Overview, PortableList, export_text, marginal, overview
from .recommendations import (
    BudgetResult, BudgetTarget, Candidate, CandidateAvailability, Proposal, SelectConfiguration, catalog_candidates, configuration_edit,
    core_extensions, curated_budget, prioritize, recommendation_rank,
)
from .rules import Analysis, OrderState, analyze
from .tactics import Advice, TacticalContext, tactical_advice
from .workspace import EditOption, WorkspaceAction, curated_options, plan


class CreateDraft(Record):
    army_id: int
    format_id: str = "standard-300"
    name: str = ""


class DraftResult(Record):
    id: str
    draft: ArmyList
    analysis: Analysis
    saved: SavedList
    overview: Overview


class Undo(Record):
    expected_revision: Count


class Rename(Undo):
    name: str


class SaveContext(Undo):
    context: TacticalContext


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
        return DraftResult(id=id_, draft=draft, saved=saved, analysis=result, overview=overview(draft, snapshot, result))

    def checked(operation):
        try:
            return operation()
        except KeyError as exc:
            raise HTTPException(404, "Draft not found.") from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    def decorated(draft: ArmyList, result: Preview) -> Preview:
        return result.model_copy(update={"contributions": marginal(draft, result, snapshot)})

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
                        ) -> list[Candidate]:
        draft = get_draft(id_)
        army_id = draft.army_id
        raw = catalog_candidates(snapshot, army_id, category=category, profile_id=profile_id, unit_id=unit_id,
                                 statuses=set(status.split(",")), rating=rating, tag=tag, formation=formation)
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
            for choice in candidate.formations:
                request = SelectConfiguration(expected_revision=draft.revision, block_id=candidate.block_id,
                                              configuration_id=candidate.configuration.id, instance_id=probe,
                                              role=category, formations=choice.choices, families=choice.families,
                                              opt_in=True, group=group)
                try:
                    edit = configuration_edit(draft, request, snapshot)
                    proposed = preview(draft, edit, snapshot)
                    entry = CandidateAvailability(accepted=proposed.accepted, points=proposed.delta.points,
                                                  net_swc=proposed.delta.swc_spent - proposed.delta.swc_bonus,
                                                  reason=" ".join(issue.message for issue in proposed.blockers) or None)
                except ValueError as exc:
                    entry = CandidateAvailability(accepted=False, reason=str(exc))
                if entry.accepted or include_unavailable:
                    choices.append(choice)
                    affordability.append(entry)
            if choices:
                available.append(prioritize(candidate.model_copy(update={"formations": tuple(choices),
                                                                         "availability": tuple(affordability)}),
                                            draft, snapshot, advice, group))
        return sorted(available, key=lambda candidate: (recommendation_rank(candidate.status, None)[0],
                                                         -candidate.tactical_priority,
                                                         recommendation_rank(candidate.status, candidate.rating)[1]))

    def curated_edit(draft: ArmyList, request: SelectConfiguration) -> Edit:
        try:
            return configuration_edit(draft, request, snapshot)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @router.post("/lists/{id_}/configuration-preview")
    def configuration_preview(id_: str, request: SelectConfiguration) -> Preview:
        draft = get_draft(id_)
        return decorated(draft, preview(draft, curated_edit(draft, request), snapshot))

    def apply(id_: str, expected: int, build_edit) -> Preview:
        def update(draft):
            result = decorated(draft, preview(draft, build_edit(draft), snapshot))
            if not result.accepted:
                raise HTTPException(409, result.model_dump(mode="json"))
            return result.proposed, result
        return checked(lambda: store.change(id_, expected, update))

    @router.post("/lists/{id_}/configuration-edits")
    def configuration_apply(id_: str, request: SelectConfiguration) -> Preview:
        return apply(id_, request.expected_revision, lambda draft: curated_edit(draft, request))

    @router.get("/lists/{id_}/core-extensions/{team_id}")
    def extensions(id_: str, team_id: str) -> tuple[Proposal, ...]:
        draft = get_draft(id_)
        try:
            return core_extensions(draft, team_id, snapshot)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @router.post("/lists/{id_}/budget-suggestions")
    def budget(id_: str, target: BudgetTarget) -> BudgetResult:
        draft = get_draft(id_)
        return curated_budget(draft, target, snapshot)

    @router.post("/lists/{id_}/preview")
    def preview_edit(id_: str, edit: Edit) -> Preview:
        draft = get_draft(id_)
        return decorated(draft, preview(draft, edit, snapshot))

    @router.post("/lists/{id_}/edits")
    def apply_edit(id_: str, edit: Edit) -> Preview:
        return apply(id_, edit.expected_revision, lambda _: edit)

    @router.post("/lists/{id_}/workspace-preview")
    def workspace_preview(id_: str, request: WorkspaceAction) -> tuple[EditOption, ...]:
        draft = get_draft(id_)
        options = checked(lambda: plan(draft, request, snapshot))
        return tuple(option.model_copy(update={"preview": decorated(draft, option.preview)}) for option in options)

    @router.get("/lists/{id_}/variants/{block_id}")
    def block_variants(id_: str, block_id: str, opt_in: bool = False) -> tuple[EditOption, ...]:
        draft = get_draft(id_)
        if draft.snapshot_revision != snapshot.revision:
            raise HTTPException(409, "Revalidate the list before editing its configurations.")
        return tuple(option.model_copy(update={"preview": decorated(draft, option.preview)})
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
