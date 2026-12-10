"""Local HTTP API; draft writes are atomic for the life of this process."""

import os
from pathlib import Path
from threading import Lock
from uuid import uuid4

from fastapi import FastAPI, HTTPException

from .edits import Preview, new_draft, preview
from .models import ArmyList, Count, Edit, Record, Snapshot
from .rules import Analysis, OrderState, analyze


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
    app = FastAPI(title="InfinityListBuilder", version="0.1.0")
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
    def catalog(army_id: int, include_history: bool = False, profile_id: str | None = None):
        if army_id not in snapshot.catalogs:
            raise HTTPException(404, "Catalog not found.")
        return [block for block in snapshot.catalogs[army_id].values()
                if (include_history or (block.status in {"approved", "conditional"} and block.base
                                        and all(member.profile_id for member in block.base)))
                and (profile_id is None or any(member.profile_id == profile_id
                                               for member in (*block.base, *(member for variant in block.variants
                                                                             for member in variant.members))))]

    @app.get("/catalog/import-report")
    def import_report():
        return {"revision": snapshot.revision, "issues": snapshot.issues}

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

    @app.post("/lists/{id_}/preview")
    def preview_edit(id_: str, edit: Edit) -> Preview:
        with lock:
            draft = get_draft(id_)
        return preview(draft, edit, snapshot)

    @app.post("/lists/{id_}/edits")
    def apply_edit(id_: str, edit: Edit) -> Preview:
        with lock:
            draft = get_draft(id_)
            result = preview(draft, edit, snapshot)
            if not result.accepted:
                raise HTTPException(409, result.model_dump(mode="json"))
            history[id_].append(draft)
            drafts[id_] = result.proposed
        return result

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
