from decimal import Decimal

from fastapi.testclient import TestClient

from backend.api import create_app
from backend.edits import new_draft, preview
from backend.models import Edit, SelectedBlock, Trooper
from backend.recommendations import SelectConfiguration, configuration_edit
from backend.workspace import WorkspaceAction, curated_options, plan


def choose(draft, snapshot, block, formation=None, suffix="base", opt_in=False):
    request = SelectConfiguration(expected_revision=draft.revision, block_id=block,
                                  configuration_id=f"{block}:{suffix}", instance_id=block.lower(),
                                  formations={"ft1": formation} if formation else {}, group=1, opt_in=opt_in)
    return preview(draft, configuration_edit(draft, request, snapshot), snapshot)


def choices(draft, snapshot, kind, id_, **kwargs):
    return plan(draft, WorkspaceAction(expected_revision=draft.revision, kind=kind, id=id_, **kwargs), snapshot)


def test_transfer_chooses_destination_and_preserves_identity_and_cost(snapshot):
    base = choose(new_draft(snapshot, 103), snapshot, "MO-CH-01").proposed
    member = next(item for item in base.troopers if item.profile_id == "103/38/1/1/1")
    assert member.owner_block_id == "cheerleaders"
    appended = preview(base, Edit(expected_revision=base.revision,
                                 put_blocks=(SelectedBlock(id="support-two", role="cheerleaders", group=2),)), snapshot)
    (move,) = choices(appended.proposed, snapshot, "transfer", member.id, group=2)
    assert move.preview.accepted
    moved = next(item for item in move.preview.proposed.troopers if item.id == member.id)
    assert moved.profile_id == member.profile_id and moved.owner_block_id == "support-two" and moved.group == 2
    delta = move.preview.delta
    assert (delta.points, delta.swc_spent, delta.slots) == (0, Decimal(0), 0)
    assert delta.orders == {"1:regular": -1, "2:regular": 1}
    assert all(member.id not in block.member_ids for block in move.preview.proposed.blocks if block.id == "cheerleaders")


def test_linked_removal_repair_is_explicit_and_retires_old_rating(snapshot):
    base = choose(new_draft(snapshot, 103), snapshot, "MO-FT-01", "haris")
    member = base.proposed.troopers[-1]
    repairs = choices(base.proposed, snapshot, "remove_member", member.id)
    dissolve = next(option for option in repairs if option.label.startswith("Dissolve"))
    assert dissolve.preview.accepted and dissolve.preview.delta.allowances == {"haris": -1}
    assert len(dissolve.preview.proposed.troopers) == 2
    assert not dissolve.preview.proposed.teams
    modified = next(block for block in dissolve.preview.proposed.blocks if block.template_id)
    assert modified.modified and modified.original_variant_id == "MO-FT-01:base"
    assert base.proposed.teams[0].formation == "haris"
    repaired = next(option for option in repairs if option.preview.accepted and option.preview.proposed.teams)
    assert repaired.preview.proposed.teams[0].formation in {"duo", "haris"}
    assert any(option.label.startswith("Curated replacement") for option in repairs)


def test_curated_variant_retains_exact_members_and_requires_opt_in(snapshot):
    draft = choose(new_draft(snapshot, 103), snapshot, "MO-FT-01", "core").proposed
    block = next(item for item in draft.blocks if item.template_id)
    before = {item.id for item in draft.troopers}
    options = curated_options(draft, block.id, snapshot, opt_in=False)
    assert all(item.preview.delta.points != 11 for item in options)
    opted_in = curated_options(draft, block.id, snapshot, opt_in=True)
    extra = next(item for item in opted_in if item.preview.accepted and item.preview.delta.points == 11)
    assert before <= {item.id for item in extra.preview.proposed.troopers}
    assert extra.preview.analysis.teams[0].level == 4
    assert all("conditional" not in item.label for item in options)
    assert "conditional" in extra.label


def test_sqlite_restart_redo_export_and_stale_rejection(snapshot, tmp_path):
    path = tmp_path / "lists.sqlite3"
    app = create_app(snapshot, path)
    client = TestClient(app)
    view = client.post("/lists", json={"army_id": 103, "name": "Persistent roster"}).json()
    route = f"/lists/{view['id']}"
    change = {"expected_revision": 0, "put_troopers": [
        {"id": "joan", "profile_id": "103/42/1/1/4", "group": 1}]}
    assert client.post(route + "/edits", json=change).status_code == 200
    assert client.put(route + "/context", json={"expected_revision": 1,
                                               "context": {"exposed_lieutenant": "joan"}}).status_code == 200
    before = client.get(route).json()
    bad = {"expected_revision": 2, "put_troopers": [{"id": "invalid", "profile_id": "bad", "group": 1}]}
    assert client.post(route + "/edits", json=bad).status_code == 409
    assert client.get(route).json() == before
    assert client.post(route + "/edits", json=change).status_code == 409
    app.state.store.close()
    reopened = create_app(snapshot, path)
    client = TestClient(reopened)
    assert client.get(route).json() == before
    assert client.get("/lists").json()[0]["name"] == "Persistent roster"
    assert client.post(route + "/undo", json={"expected_revision": 2}).json()["draft"]["exposed_lieutenant"] is None
    restored = client.post(route + "/redo", json={"expected_revision": 3}).json()
    assert restored["draft"] == {**before["draft"], "revision": 4}
    exported = client.get(route + "/export").json()
    returned = client.post("/lists/import", json=exported)
    assert returned.status_code == 201 and returned.json()["draft"] == exported["draft"]
    bad_export = {**exported, "draft": {**exported["draft"], "snapshot_revision": "old"}}
    assert client.post("/lists/import", json=bad_export).status_code == 422
    text = client.get(route + "/export/text")
    assert text.status_code == 200 and all(value in text.text for value in ("Group 1", "Persistent roster", "45 points"))
    assert client.delete(route + "?expected_revision=4").status_code == 204
    assert client.get(route).status_code == 404
    reopened.state.store.close()


def test_command_removal_and_member_unlock(snapshot):
    draft = new_draft(snapshot, 103)
    bought = preview(draft, Edit(expected_revision=0, put_troopers=(
        Trooper(id="joan", profile_id="103/42/1/1/4", group=1, locked=True),)), snapshot).proposed
    (blocked,) = choices(bought, snapshot, "remove_member", "joan")
    assert not blocked.preview.accepted
    (unlock,) = choices(bought, snapshot, "lock_member", "joan")
    assert unlock.preview.accepted
    (removed,) = choices(unlock.preview.proposed, snapshot, "remove_member", "joan")
    assert removed.preview.accepted
    assert removed.preview.proposed.blocks[0].role == "Command"
    assert not removed.preview.proposed.blocks[0].member_ids
    assert removed.preview.analysis.status == "incomplete"
