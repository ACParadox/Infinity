"""Local HTTP API; draft writes are atomic for the life of this process."""

import os
from decimal import Decimal
from pathlib import Path
from threading import Lock
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query

from .edits import Preview, new_draft, preview
from .import_data import audit_report
from .models import ArmyList, Count, Edit, Record, Snapshot
from .recommendations import (
    BudgetResult, BudgetTarget, Candidate, Proposal, SelectConfiguration, catalog_candidates, configuration_edit,
    core_extensions, curated_budget, prioritize, recommendation_rank,
)
from .rules import Analysis, OrderState, analyze
from .tactics import Advice, TacticalContext, tactical_advice


class CreateDraft(Record):
    army_id: int
    format_id: str = "standard-300"
    name: str = ""


class DraftResult(Record):
    id: str
    draft: ArmyList
    analysis: Analysis


class Undo(Record):
    expected_revision: Count


def create_app(snapshot: Snapshot | None = None) -> FastAPI:
    if snapshot is None:
        fallback = Path(__file__).resolve().parents[1] / ".snapshot" / "snapshot.json"
        path = Path(os.environ.get("INFINITY_LIST_BUILDER_SNAPSHOT", fallback))
        if not path.is_file():
            raise RuntimeError(f"Snapshot missing at {path}. Run python -m backend.import_data --download.")
        snapshot = Snapshot.model_validate_json(path.read_bytes())
    app = FastAPI(title="InfinityListBuilder", version="0.5.0")
    drafts: dict[str, ArmyList] = {}
    history: dict[str, list[ArmyList]] = {}
    lock = Lock()

    def get_draft(id_: str) -> ArmyList:
        if id_ not in drafts:
            raise HTTPException(404, "Draft not found.")
        return drafts[id_]

    @app.get("/armies")
    def armies():
        return [{"id": army.id, "name": army.name, "slug": army.slug, "status": army.verification}
                for army in snapshot.armies.values()]

    @app.get("/armies/{army_id}")
    def roster(army_id: int):
        if army_id not in snapshot.armies:
            raise HTTPException(404, "Army not found.")
        return snapshot.armies[army_id]

    @app.get("/armies/{army_id}/catalog")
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

    @app.get("/catalog/import-report")
    def import_report():
        return audit_report(snapshot)

    @app.post("/lists", status_code=201)
    def create(request: CreateDraft) -> DraftResult:
        try:
            draft = new_draft(snapshot, request.army_id, request.format_id, request.name)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        id_ = str(uuid4())
        with lock:
            drafts[id_] = draft
            history[id_] = []
        return DraftResult(id=id_, draft=draft, analysis=analyze(draft, snapshot))

    @app.get("/lists/{id_}/analysis")
    def analysis(id_: str, complete: bool = False) -> DraftResult:
        with lock:
            draft = get_draft(id_)
        return DraftResult(id=id_, draft=draft, analysis=analyze(draft, snapshot, complete=complete))

    @app.post("/lists/{id_}/order-scenario")
    def order_scenario(id_: str, state: OrderState) -> Analysis:
        with lock:
            draft = get_draft(id_)
        return analyze(draft, snapshot, state=state)

    @app.post("/lists/{id_}/tactics")
    def tactics(id_: str, context: TacticalContext) -> tuple[Advice, ...]:
        with lock:
            draft = get_draft(id_)
        return tactical_advice(draft, snapshot, context)

    @app.get("/lists/{id_}/candidates")
    def list_candidates(id_: str, category: str | None = None, profile_id: str | None = None,
                        unit_id: int | None = None, status: str = "approved", rating: str | None = None,
                        tag: str | None = None, formation: str | None = None, group: int = Query(1, ge=1, le=2),
                        exposed_lieutenant: str | None = None, expensive_primary: str | None = None
                        ) -> list[Candidate]:
        with lock:
            draft = get_draft(id_)
        army_id = draft.army_id
        raw = catalog_candidates(snapshot, army_id, category=category, profile_id=profile_id, unit_id=unit_id,
                                 statuses=set(status.split(",")), rating=rating, tag=tag, formation=formation)
        advice = tactical_advice(draft, snapshot, TacticalContext(exposed_lieutenant=exposed_lieutenant,
                                                                  expensive_primary=expensive_primary))
        probe = "candidate-probe"
        existing_ids = {block.id for block in draft.blocks}
        while probe in existing_ids:
            probe += "-next"
        available = []
        for candidate in raw:
            choices = []
            for choice in candidate.formations:
                request = SelectConfiguration(expected_revision=draft.revision, block_id=candidate.block_id,
                                              configuration_id=candidate.configuration.id, instance_id=probe,
                                              role=category, formations=choice.choices, families=choice.families,
                                              opt_in=True, group=group)
                try:
                    edit = configuration_edit(draft, request, snapshot)
                except ValueError:
                    continue
                if preview(draft, edit, snapshot).accepted:
                    choices.append(choice)
            if choices:
                available.append(prioritize(candidate.model_copy(update={"formations": tuple(choices)}),
                                            draft, snapshot, advice, group))
        return sorted(available, key=lambda candidate: (recommendation_rank(candidate.status, None)[0],
                                                         -candidate.tactical_priority,
                                                         recommendation_rank(candidate.status, candidate.rating)[1]))

    def curated_edit(draft: ArmyList, request: SelectConfiguration) -> Edit:
        try:
            return configuration_edit(draft, request, snapshot)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc

    @app.post("/lists/{id_}/configuration-preview")
    def configuration_preview(id_: str, request: SelectConfiguration) -> Preview:
        with lock:
            draft = get_draft(id_)
        return preview(draft, curated_edit(draft, request), snapshot)

    def apply(id_: str, draft: ArmyList, edit: Edit) -> Preview:
        result = preview(draft, edit, snapshot)
        if not result.accepted:
            raise HTTPException(409, result.model_dump(mode="json"))
        history[id_].append(draft)
        drafts[id_] = result.proposed
        return result

    @app.post("/lists/{id_}/configuration-edits")
    def configuration_apply(id_: str, request: SelectConfiguration) -> Preview:
        with lock:
            draft = get_draft(id_)
            return apply(id_, draft, curated_edit(draft, request))

    @app.get("/lists/{id_}/core-extensions/{team_id}")
    def extensions(id_: str, team_id: str) -> tuple[Proposal, ...]:
        with lock:
            draft = get_draft(id_)
        try:
            return core_extensions(draft, team_id, snapshot)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/lists/{id_}/budget-suggestions")
    def budget(id_: str, target: BudgetTarget) -> BudgetResult:
        with lock:
            draft = get_draft(id_)
        return curated_budget(draft, target, snapshot)

    @app.post("/lists/{id_}/preview")
    def preview_edit(id_: str, edit: Edit) -> Preview:
        with lock:
            draft = get_draft(id_)
        return preview(draft, edit, snapshot)

    @app.post("/lists/{id_}/edits")
    def apply_edit(id_: str, edit: Edit) -> Preview:
        with lock:
            draft = get_draft(id_)
            return apply(id_, draft, edit)

    @app.post("/lists/{id_}/undo")
    def undo(id_: str, request: Undo) -> DraftResult:
        with lock:
            draft = get_draft(id_)
            if draft.revision != request.expected_revision or not history[id_]:
                raise HTTPException(409, "Draft revision changed or history is empty.")
            restored = history[id_].pop().model_copy(update={"revision": draft.revision + 1})
            drafts[id_] = restored
        return DraftResult(id=id_, draft=restored, analysis=analyze(restored, snapshot))

    return app
