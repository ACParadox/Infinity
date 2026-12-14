"""Steel Phalanx pin, paired purchase, Fireteam and starting-draft regressions."""

from collections import Counter
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient

from backend.api import create_app
from backend.catalog import accepted_formations
from backend.collection import CollectionEngine
from backend.edits import new_draft, preview
from backend.models import CollectionPreferences, Edit, Fireteam, Trooper
from backend.rules import analyze
from backend.workspace import WorkspaceAction, plan

ARMY = 702
SCYLLA = "702/721/1/1/7"
CHARYBDIS = "702/721/3/1/1"
SYNC_SCYLLA = "702/721/1/1/1"


def trooper(id_, profile, group=1):
    return Trooper(id=id_, profile_id=profile, group=group)


def test_default_cheerleaders(snapshot):
    army = snapshot.armies[ARMY]
    assert army.faction == "ALEPH"
    assert 1874 not in army.units
    assert all(p.unit_id != 1874 for p in army.profiles.values())
    assert army.allowances == {"core": None, "haris": None, "duo": None}
    draft = new_draft(snapshot, ARMY)
    assert Counter(t.profile_id for t in draft.troopers) == {
        "702/595/1/1/1": 2, "702/593/1/1/1": 2, "702/596/1/1/1": 1,
    }
    block = next(b for b in draft.blocks if b.id == "cheerleaders")
    assert block.template_id == "SPH-CH-03"
    assert block.variant_id == "SPH-CH-03:base"
    assert not block.locked and len(block.member_ids) == 5
    assert all(t.owner_block_id == block.id and not t.locked for t in draft.troopers)
    result = analyze(draft, snapshot)
    assert (result.points, result.swc_spent, result.slots) == (34, 0, 5)
    assert result.groups[0].printed_regular == 5
    assert not new_draft(snapshot, ARMY, include_defaults=False).troopers
    assert not new_draft(snapshot, 305).troopers
    # A new draft is the only initialization point; ordinary edits do not refill the block.
    removed = preview(draft, Edit(expected_revision=0, remove_troopers=block.member_ids,
                                  put_blocks=(block.model_copy(update={
                                      "member_ids": (), "template_id": None, "variant_id": None,
                                  }),)), snapshot)
    assert removed.accepted and not removed.proposed.troopers


def test_api_starts_steel_phalanx_draft_with_default(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        created = client.post("/lists", json={"army_id": ARMY, "name": "Steel test"})
        assert created.status_code == 201
        result = created.json()
        assert result["analysis"]["points"] == 34
        assert result["analysis"]["slots"] == 5
        assert len(result["draft"]["troopers"]) == 5


def test_charybdis_pair_purchase(snapshot):
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    scylla = trooper("scylla", SCYLLA)
    bot = trooper("bot", CHARYBDIS)
    pair = analyze(draft.model_copy(update={"troopers": (scylla, bot)}), snapshot)
    assert (pair.points, pair.swc_spent, pair.slots) == (37, Decimal("0.5"), 2)
    assert pair.groups[0].printed_regular == 2
    assert not [d for d in pair.diagnostics if d.severity == "error"]
    for troops in (
        (bot,), (scylla, bot.model_copy(update={"group": 2})),
        (trooper("normal", SYNC_SCYLLA), bot),
        (scylla, bot, trooper("bot2", CHARYBDIS)),
    ):
        result = analyze(draft.model_copy(update={"troopers": troops}), snapshot)
        assert any(d.code == "charybdis-fto-purchase" for d in result.diagnostics)
    normal = analyze(draft.model_copy(update={"troopers": (trooper("normal", SYNC_SCYLLA),)}), snapshot)
    assert (normal.points, normal.slots, normal.groups[0].printed_regular) == (32, 1, 1)


def test_charybdis_fireteam_has_two_distinct_rows(snapshot):
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (trooper("hop", "702/1591/1/1/1"), trooper("scylla", SCYLLA),
              trooper("bot", CHARYBDIS))
    team = Fireteam(id="haris", family_id="steel", formation="haris",
                    member_ids=("hop", "scylla", "bot"))
    result = analyze(draft.model_copy(update={"troopers": troops, "teams": (team,)}), snapshot)
    assert (result.points, result.swc_spent, result.slots) == (77, 2, 3)
    assert result.teams[0].level == 3
    assert not [d for d in result.diagnostics if d.severity == "error"]
    # The pair is a purchase, not a native Steel Phalanx Fireteam anchor by itself.
    duo = team.model_copy(update={"formation": "duo", "member_ids": ("scylla", "bot")})
    invalid = analyze(draft.model_copy(update={"troopers": troops[1:], "teams": (duo,)}), snapshot)
    assert any(d.code == "team-required-choice" for d in invalid.diagnostics)
    for id_ in ("SPH-PG-14", "SPH-PG-18", "SPH-SP-12", "SPH-HK-03"):
        assert accepted_formations(snapshot.catalog_audit[ARMY][id_ + ":base"])


def test_unlimited_cores_but_four_member_maximum(snapshot):
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (
        trooper("phoenix", "702/608/1/1/1"),
        trooper("myr1", "702/588/1/1/4"),
        trooper("myr2", "702/588/1/1/4"),
        trooper("myr3", "702/588/1/1/4"),
        trooper("myr4", "702/588/1/1/4"),
        trooper("thor1", "702/600/1/1/1"),
        trooper("thor2", "702/600/1/1/1"),
        trooper("thor3", "702/600/1/1/6"),
    )
    first = Fireteam(id="myrm", family_id="myrmidons", formation="core",
                     member_ids=("phoenix", "myr1", "myr2", "myr3"))
    second = Fireteam(id="thor", family_id="thorakitai", formation="core",
                      member_ids=("thor1", "thor2", "thor3"))
    result = analyze(draft.model_copy(update={"troopers": troops, "teams": (first, second)}), snapshot)
    assert len(result.teams) == 2
    assert result.teams[0].level == 4
    assert not [d for d in result.diagnostics if d.severity == "error"]
    five = first.model_copy(update={"member_ids": (*first.member_ids, "myr4")})
    invalid = analyze(draft.model_copy(update={"troopers": troops, "teams": (five, second)}), snapshot)
    assert any(d.code == "team-size" for d in invalid.diagnostics)


def steel_collection(snapshot):
    project = Path(__file__).resolve().parents[1]
    return CollectionEngine(snapshot, project / "data/inventory.json", project / "data/proxies.json")


def physical_draft(snapshot, *profiles, mode="unrestricted", approvals=()):
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    return draft.model_copy(update={
        "troopers": tuple(trooper(f"physical{i}", profile) for i, profile in enumerate(profiles)),
        "collection": CollectionPreferences(mode=mode, local_approvals=approvals),
    })


def test_steel_phalanx_collection_exact_identities(snapshot):
    collection = steel_collection(snapshot)
    assert len(collection.instances) == 254
    assert collection.pools["aleph-rebot-chassis"].available == 2
    assert collection.pools["dronbots"].available == 4
    assert collection.pools["mulebots"].available == 2
    assert collection.pools["netrods"].available == 2
    assert collection.pools["netrod-third"].available == 1
    # Every paid profile has a same-unit model option except the three unowned unit types.
    for p in snapshot.armies[ARMY].profiles.values():
        if p.slots or p.servant:
            exact = [c for c in collection.profile_choices(p.id) if c.tier == "exact"]
            assert bool(exact) == (p.unit_id not in {1178, 1471, 596}), p.id
    assert {c.pool_id for c in collection.profile_choices(SCYLLA) if c.tier == "exact"} == {"scylla"}
    assert {c.pool_id for c in collection.profile_choices(CHARYBDIS) if c.tier == "exact"} == {"devabot-charybdis"}


def test_steel_phalanx_collection_default_and_rem_pool(snapshot):
    collection = steel_collection(snapshot)
    draft = new_draft(snapshot, ARMY)
    for mode in ("unrestricted", "owned-only", "approved-proxy"):
        report = collection.assess(draft, mode=mode)
        missing = int(mode == "owned-only")
        assert (report.summary.required, report.summary.exact, report.summary.missing) == (5, 4, missing)
        probot = next(i for i in report.items if i.body.profile_id == "702/596/1/1/1")
        assert probot.status == ("unapproved" if missing else "proxy")
        choices = collection.alternatives(draft, probot.body.id)
        assert any(c.pool_id == "mulebots" and c.approval == "approved" for c in choices)
    for option in (2, 3):
        other = collection.assess(physical_draft(snapshot, f"702/596/1/1/{option}", mode="approved-proxy"))
        assert other.summary.missing == 1
        assert any(c.pool_id == "mulebots" and c.approval == "preferred"
                   for c in collection.profile_choices(f"702/596/1/1/{option}"))
    rems = ("702/593/1/1/1", "702/593/1/1/1", "702/590/1/1/1")
    without = collection.assess(physical_draft(snapshot, *rems, mode="approved-proxy"))
    assert without.summary.exact == 2 and without.summary.conflicts == 1
    with_proxy = collection.assess(physical_draft(snapshot, *rems, mode="approved-proxy",
                                                  approvals=("702-dronbots-590",)))
    assert (with_proxy.summary.exact, with_proxy.summary.proxies, with_proxy.summary.missing) == (2, 1, 0)
    assert len({i.choice.model_id for i in with_proxy.items}) == 3


def test_steel_phalanx_collection_paired_and_bundled_charybdis(snapshot):
    collection = steel_collection(snapshot)
    for profiles in ((SYNC_SCYLLA,), (SCYLLA, CHARYBDIS)):
        report = collection.assess(physical_draft(snapshot, *profiles, mode="owned-only"))
        assert (report.summary.required, report.summary.exact, report.summary.missing) == (2, 2, 0)
        assert {i.choice.pool_id for i in report.items} == {"scylla", "devabot-charybdis"}
    # A hypothetical duplicate requirement cannot reuse the one Charybdis body.
    # This deliberately invalid purchase combination is only testing physical matching.
    collision = collection.assess(physical_draft(snapshot, SYNC_SCYLLA, CHARYBDIS))
    assert collision.summary.conflicts == 1
    assert sum(i.choice is not None and i.choice.pool_id == "devabot-charybdis" for i in collision.items) == 1


def test_steel_phalanx_collection_scoped_proxies_and_attachments(snapshot):
    collection = steel_collection(snapshot)
    hippolyta = collection.assess(physical_draft(snapshot, "702/1471/1/1/1", mode="approved-proxy"))
    assert hippolyta.summary.proxies == 1 and hippolyta.items[0].choice.pool_id == "valkyrie"
    agema = collection.assess(physical_draft(snapshot, "702/602/1/1/1", "702/602/1/1/1",
                                            mode="approved-proxy"))
    assert (agema.summary.exact, agema.summary.proxies) == (1, 1)
    assert any(i.choice.pool_id.startswith("naga") for i in agema.items)
    agamemnon = collection.assess(physical_draft(snapshot, "702/1594/1/1/1", mode="approved-proxy"))
    assert (agamemnon.summary.required, agamemnon.summary.exact, agamemnon.summary.missing) == (2, 1, 1)
    karkata = next(i for i in agamemnon.items if i.body.profile_id == "702/1594/2/1/1")
    assert karkata.status == "unapproved"
    assert any(c.pool_id == "crabbot" and c.approval == "preferred"
               for c in collection.profile_choices(karkata.body.profile_id))
    arjuna = collection.assess(physical_draft(snapshot, "702/1178/1/1/2", mode="approved-proxy"))
    assert (arjuna.summary.required, arjuna.summary.proxies, arjuna.summary.missing) == (2, 1, 1)
    assert any(i.choice and i.choice.pool_id.startswith("dakini-tacbot") for i in arjuna.items)
    assert any(c.pool_id.startswith("deva-functionary") and c.approval == "suggested"
               for c in collection.profile_choices("702/1178/1/1/2"))


def test_steel_phalanx_collection_repair_default_without_bypassing_mode(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        for mode in ("unrestricted", "owned-only", "approved-proxy"):
            created = client.post("/lists", json={"army_id": ARMY, "collection_mode": mode}).json()
            route = f"/lists/{created['id']}"
            assert created["analysis"]["points"] == 34
            assert created["collection"]["missing"] == int(mode == "owned-only")
            report = client.get(route + "/collection").json()
            probot = next(i for i in report["items"] if i["body"]["profile_id"] == "702/596/1/1/1")
            revision = created["collection"]["inventory_revision"]
            edit = {"expected_revision": 0, "expected_inventory_revision": revision, "put_troopers": [
                {"id": "phoenix", "profile_id": "702/608/1/1/1", "group": 1}]}
            checked = client.post(route + "/preview", json=edit).json()
            assert checked["accepted"] == (mode != "owned-only")
            if mode != "owned-only":
                assert created["collection"]["proxies"] == 1
                assert client.post(route + "/edits", json=edit).status_code == 200
                continue
            assert checked["collection"]["blocked"]
            assert report["notices"]
            assert client.get(route).json() == created
            choices = client.post(route + "/workspace-preview", json={
                "kind": "remove_member", "id": probot["body"]["trooper_id"], "expected_revision": 0}).json()
            repair = next(o for o in choices if o["preview"]["accepted"])
            applied = client.post(route + "/edits", json=repair["edit"])
            assert applied.status_code == 200, applied.text
            result = applied.json()
            assert result["accepted"]
            assert not result["collection"]["blocked"]
            assert result["collection"]["summary"]["missing"] == 0
            assert result["analysis"]["points"] == 26
            assert len(result["proposed"]["troopers"]) == 4
            persisted = client.get(route).json()
            assert persisted["draft"] == result["proposed"]
            assert persisted["collection"]["missing"] == 0
            assert persisted["collection"]["mode"] == "owned-only"


def test_steel_phalanx_all_authored_configurations_and_chart(snapshot):
    army = snapshot.armies[ARMY]
    assert {key: set(team.formations) for key, team in army.teams.items()} == {
        "myrmidons": {"core"}, "dactyls": {"duo", "haris"},
        "steel": {"duo", "haris"}, "thorakitai": {"core"}, "heavy": {"duo"},
    }
    assert all((formation.minimum, formation.maximum) == {
        "core": (3, 4), "haris": (3, 3), "duo": (2, 2),
    }[kind] for team in army.teams.values() for kind, formation in team.formations.items())
    configs = [config for block in snapshot.catalogs[ARMY].values() for config in block.configurations]
    assert len(configs) == 136
    assert Counter(kind for config in configs for team in config.fireteams for kind in team.formations) == {
        "core": 43, "haris": 13, "duo": 10,
    }
    for config in configs:
        audit = snapshot.catalog_audit[ARMY][config.id]
        accepted = accepted_formations(audit)
        assert accepted, config.id
        choices = {team.id: team.formations[0] for team in config.fireteams}
        assert any(item.choices == choices and not item.families for item in accepted), config.id


def test_steel_phalanx_unlimited_haris_and_duo_and_required_anchors(snapshot):
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (
        trooper("m1", "702/1593/1/1/1"), trooper("m2", "702/1593/1/1/1"),
        trooper("m3", "702/1593/1/1/1"), trooper("h1", "702/1591/1/1/1"),
        trooper("h2", "702/1591/1/1/1"), trooper("d1", "702/616/1/1/1"),
        trooper("d2", "702/616/1/1/1"), trooper("a", "702/744/1/1/1"),
    )
    # Use exact inexpensive profiles where possible; isolate team rules from army budget.
    haris1 = Fireteam(id="h1", family_id="steel", formation="haris", member_ids=("m1", "m2", "m3"))
    haris2 = Fireteam(id="h2", family_id="dactyls", formation="haris", member_ids=("d1", "d2", "a"))
    result = analyze(draft.model_copy(update={"troopers": troops, "teams": (haris1, haris2)}), snapshot)
    assert result.allowances_used.get("haris") == 2
    assert not [d for d in result.diagnostics if d.code.startswith("team-")]
    duo1 = haris1.model_copy(update={"formation": "duo", "member_ids": ("m1", "m2")})
    duo2 = Fireteam(id="duo2", family_id="steel", formation="duo", member_ids=("h1", "h2"))
    duo3 = Fireteam(id="duo3", family_id="dactyls", formation="duo", member_ids=("d1", "d2"))
    result = analyze(draft.model_copy(update={"troopers": troops, "teams": (duo1, duo2, duo3)}), snapshot)
    assert result.allowances_used.get("duo") == 3
    assert not [d for d in result.diagnostics if d.code.startswith("team-")]
    missing = Fireteam(id="bad", family_id="dactyls", formation="duo", member_ids=("a", "h1"))
    invalid = analyze(draft.model_copy(update={"troopers": troops, "teams": (missing,)}), snapshot)
    assert any(d.code == "team-native-minimum" for d in invalid.diagnostics)


def test_steel_phalanx_pair_workspace_edits(snapshot):
    initial = new_draft(snapshot, ARMY, include_defaults=False)
    def options(draft, kind, id_, **kwargs):
        return plan(draft, WorkspaceAction(expected_revision=draft.revision, kind=kind, id=id_, **kwargs), snapshot)

    purchase = options(initial, "add", "bot", profile_id=CHARYBDIS, group=1)[0]
    assert purchase.preview.accepted
    assert (purchase.preview.analysis.points, purchase.preview.analysis.swc_spent,
            purchase.preview.analysis.slots) == (37, Decimal("0.5"), 2)
    pair = purchase.preview.proposed
    controller = next(t for t in pair.troopers if t.profile_id == SCYLLA)
    bot = next(t for t in pair.troopers if t.profile_id == CHARYBDIS)
    assert pair.troopers[0].owner_block_id == pair.troopers[1].owner_block_id
    assert not preview(pair, Edit(expected_revision=pair.revision, remove_troopers=(controller.id,)), snapshot).accepted
    moved = options(pair, "transfer", bot.id, group=2)[0]
    assert moved.preview.accepted
    assert {t.group for t in moved.preview.proposed.troopers} == {2}
    assert moved.preview.analysis.points == 37
    assert moved.preview.analysis.groups[1].printed_regular == 2
    removed = next(o for o in options(pair, "remove_member", controller.id) if o.preview.accepted)
    assert not removed.preview.proposed.troopers
    downgrade = next(o for o in options(pair, "remove_member", bot.id) if "keep standalone" in o.label)
    assert downgrade.preview.accepted and downgrade.preview.analysis.points == 25
    solo = options(initial, "add", "scylla", profile_id=SCYLLA, group=1)[0].preview.proposed
    assert len(solo.troopers) == 1
    upgrade = options(solo, "add", "bot", profile_id=CHARYBDIS, group=1)[0]
    assert upgrade.preview.accepted and upgrade.preview.analysis.points == 37


def test_steel_phalanx_pair_workspace_preserves_unrelated_fireteam_member(snapshot):
    initial = new_draft(snapshot, ARMY, include_defaults=False)
    added = plan(initial, WorkspaceAction(expected_revision=0, kind="add", id="bot",
                                          profile_id=CHARYBDIS, group=1), snapshot)[0].preview.proposed
    owner = added.troopers[0].owner_block_id
    hop = plan(added, WorkspaceAction(expected_revision=added.revision, kind="add", id="hop",
                                      profile_id="702/1591/1/1/1", group=1, destination=owner), snapshot)[0].preview.proposed
    team = plan(hop, WorkspaceAction(expected_revision=hop.revision, kind="create_team", id=owner,
                                     destination="haris", family="steel", formation="haris",
                                     member_ids=tuple(t.id for t in hop.troopers)), snapshot)[0]
    assert team.preview.accepted
    draft = team.preview.proposed
    options = plan(draft, WorkspaceAction(expected_revision=draft.revision, kind="remove_member", id="bot"), snapshot)
    remove = next(o for o in options if o.label.startswith("Remove Scylla FTO + Charybdis"))
    assert remove.preview.accepted
    assert [t.id for t in remove.preview.proposed.troopers] == ["hop"]
    assert not remove.preview.proposed.teams
    assert "dissolve affected Fireteams" in remove.label


def test_steel_phalanx_default_scope(snapshot):
    # Existing defaults and the explicitly scoped P3 owned-only foundations.
    assert set(snapshot.default_configurations) == {ARMY, 909, 101, 102, 105, 106, 701, 703}
    refs = snapshot.default_configurations[ARMY]
    assert [(ref.block_id, ref.configuration_id) for ref in refs] == [("SPH-CH-03", "SPH-CH-03:base")]
    for army_id in snapshot.armies:
        if army_id not in snapshot.default_configurations:
            assert not new_draft(snapshot, army_id).troopers
    alternate = snapshot.model_copy(update={"formats": {
        **snapshot.formats,
        "test-format": snapshot.formats["standard-300"].model_copy(update={"id": "test-format"}),
    }})
    assert not new_draft(alternate, ARMY, "test-format").troopers
    assert not new_draft(snapshot, ARMY, include_defaults=False).troopers


def test_steel_phalanx_default_initial_assignments(snapshot):
    app = create_app(snapshot, ":memory:")
    try:
        with TestClient(app) as client:
            for mode in ("unrestricted", "owned-only", "approved-proxy"):
                response = client.post("/lists", json={"army_id": ARMY, "collection_mode": mode})
                assert response.status_code == 201, response.text
                created = response.json()
                draft = created["draft"]
                route = f"/lists/{created['id']}"
                assert draft["revision"] == 0
                assert not created["saved"]["can_undo"] and not created["saved"]["can_redo"]
                assert len(draft["blocks"]) == 2
                command = next(b for b in draft["blocks"] if b["role"] == "Command")
                assert command["member_ids"] == [] and not command["locked"]
                cheerleaders = next(b for b in draft["blocks"] if b["id"] == "cheerleaders")
                assert cheerleaders["variant_id"] == "SPH-CH-03:base"
                assert set(cheerleaders["member_ids"]) == {t["id"] for t in draft["troopers"]}
                assert all(t["group"] == 1 and t["owner_block_id"] == "cheerleaders" and not t["locked"]
                           for t in draft["troopers"])
                assert not draft["teams"]
                analysis = created["analysis"]
                assert (analysis["points"], Decimal(analysis["swc_spent"]), analysis["slots"]) == (34, 0, 5)
                assert analysis["groups"][0]["printed_regular"] == 5
                assert analysis["groups"][1]["printed_regular"] == 0
                assert any(d["code"] == "missing-lieutenant" and d["severity"] == "incomplete"
                           for d in analysis["diagnostics"])
                assert not any(d["severity"] == "error" for d in analysis["diagnostics"])
                report = client.get(route + "/collection").json()
                assigned = {item["body"]["id"]: item["choice"]["model_id"] for item in report["items"] if item["choice"]}
                assert len(assigned) == (4 if mode == "owned-only" else 5)
                assert len(set(assigned.values())) == len(assigned)
                assert {key: value["model_id"] for key, value in draft["collection"]["assignments"].items()} == assigned
                assert not any(a["locked"] for a in draft["collection"]["assignments"].values())
                assert draft["collection"]["local_approvals"] == []
                assert client.get(route).json()["draft"] == draft
    finally:
        app.state.store.close()


def test_steel_phalanx_default_edit_transfer_and_saved_list_lifecycle(snapshot, tmp_path):
    database = tmp_path / "steel-default.sqlite3"
    app = create_app(snapshot, database)
    try:
        with TestClient(app) as client:
            created = client.post("/lists", json={"army_id": ARMY, "collection_mode": "approved-proxy"}).json()
            route = f"/lists/{created['id']}"
            original = created["draft"]
            revision = original["revision"]

            def apply_action(kind, id_, **kwargs):
                nonlocal revision
                choices = client.post(route + "/workspace-preview", json={
                    "kind": kind, "id": id_, "expected_revision": revision, **kwargs,
                })
                assert choices.status_code == 200, choices.text
                selected = next(o for o in choices.json() if o["preview"]["accepted"])
                applied = client.post(route + "/edits", json=selected["edit"])
                assert applied.status_code == 200, applied.text
                state = client.get(route).json()
                revision = state["draft"]["revision"]
                return state

            lamedh = next(t for t in original["troopers"] if t["profile_id"] == "702/593/1/1/1")
            transferred = apply_action("transfer", lamedh["id"], group=2)
            assert transferred["analysis"]["points"] == 34
            assert transferred["analysis"]["slots"] == 5
            assert [group["printed_regular"] for group in transferred["analysis"]["groups"]] == [4, 1]
            assert transferred["draft"]["collection"]["assignments"] == original["collection"]["assignments"]
            assert next(t for t in transferred["draft"]["troopers"] if t["id"] == lamedh["id"])["group"] == 2
            netrod = next(t for t in original["troopers"] if t["profile_id"] == "702/595/1/1/1")
            modified = apply_action("remove_member", netrod["id"])
            assert modified["analysis"]["points"] == 28 and modified["analysis"]["slots"] == 4
            assert [group["printed_regular"] for group in modified["analysis"]["groups"]] == [3, 1]
            assert netrod["id"] not in {t["id"] for t in modified["draft"]["troopers"]}
            assert len(modified["draft"]["collection"]["assignments"]) == 4
            assert next(b for b in modified["draft"]["blocks"] if b["id"] == "cheerleaders")["modified"]

            clone = client.post(route + "/duplicate", json={"name": "Modified clone", "expected_revision": revision})
            assert clone.status_code == 201, clone.text
            clone = clone.json()
            assert clone["id"] != created["id"]
            assert clone["draft"] == {**modified["draft"], "name": "Modified clone", "revision": 0}
            exported = client.get(route + "/export").json()
            imported = client.post("/lists/import", json=exported)
            assert imported.status_code == 201, imported.text
            imported = imported.json()
            assert imported["id"] != created["id"]
            assert imported["draft"] == modified["draft"]
            # Keep the database fixture representing an older saved draft with no defaults.
            legacy = new_draft(snapshot, ARMY, name="Existing empty list", include_defaults=False)
            legacy_id = app.state.store.add(legacy)
            historical = legacy.model_copy(update={"snapshot_revision": "historical-snapshot"})
            historical_id = app.state.store.add(historical)
    finally:
        app.state.store.close()
    app = create_app(snapshot, database)
    try:
        with TestClient(app) as client:
            for saved in (modified, clone, imported):
                assert client.get(f"/lists/{saved['id']}").json()["draft"] == saved["draft"]
            assert client.get(f"/lists/{legacy_id}").json()["draft"] == legacy.model_dump(mode="json")
            older = client.get(f"/lists/{historical_id}").json()
            assert older["draft"] == historical.model_dump(mode="json")
            assert older["analysis"]["status"] == "unverified"
            fresh = client.post("/lists", json={"army_id": ARMY}).json()
            assert len(fresh["draft"]["troopers"]) == 5 and fresh["analysis"]["points"] == 34
    finally:
        app.state.store.close()


def test_steel_phalanx_default_removal_history_and_no_reapply(snapshot):
    app = create_app(snapshot, ":memory:")
    try:
        with TestClient(app) as client:
            created = client.post("/lists", json={"army_id": ARMY, "collection_mode": "approved-proxy"}).json()
            route = f"/lists/{created['id']}"
            original = created["draft"]
            duplicate = client.post(route + "/workspace-preview", json={
                "kind": "duplicate", "id": "cheerleaders", "destination": "second-cheerleaders", "expected_revision": 0,
            }).json()
            assert duplicate and not any(option["preview"]["accepted"] for option in duplicate)
            assert any(d["code"] == "ava" for option in duplicate for d in option["preview"]["blockers"])
            assert client.get(route).json()["draft"] == original
            removal = client.post(route + "/workspace-preview", json={
                "kind": "remove_block", "id": "cheerleaders", "expected_revision": 0,
            }).json()
            edit = next(o["edit"] for o in removal if o["preview"]["accepted"])
            assert client.post(route + "/edits", json=edit).status_code == 200
            empty = client.get(route).json()
            assert empty["draft"]["troopers"] == [] and empty["analysis"]["points"] == 0
            assert empty["draft"]["collection"]["assignments"] == {}
            assert [b["role"] for b in empty["draft"]["blocks"]] == ["Command"]
            undone = client.post(route + "/undo", json={"expected_revision": empty["draft"]["revision"]}).json()
            assert undone["draft"] == {**original, "revision": undone["draft"]["revision"]}
            redone = client.post(route + "/redo", json={"expected_revision": undone["draft"]["revision"]}).json()
            assert redone["draft"] == {**empty["draft"], "revision": redone["draft"]["revision"]}
            copied = client.post(route + "/duplicate", json={
                "expected_revision": redone["draft"]["revision"], "name": "No default",
            }).json()
            assert not copied["draft"]["troopers"] and copied["analysis"]["points"] == 0
            exported = client.get(route + "/export").json()
            restored = client.post("/lists/import", json=exported)
            assert restored.status_code == 201, restored.text
            assert restored.json()["draft"] == redone["draft"]
    finally:
        app.state.store.close()


def test_steel_phalanx_default_profile_customization_respects_collection_mode(snapshot):
    app = create_app(snapshot, ":memory:")
    try:
        with TestClient(app) as client:
            created = client.post("/lists", json={"army_id": ARMY, "collection_mode": "approved-proxy"}).json()
            route = f"/lists/{created['id']}"
            original = created["draft"]
            probot = next(t for t in original["troopers"] if t["profile_id"] == "702/596/1/1/1")
            action = {"kind": "profile", "id": probot["id"], "profile_id": "702/596/1/1/2",
                      "expected_revision": 0}
            denied = client.post(route + "/workspace-preview", json=action).json()[0]
            assert not denied["preview"]["accepted"] and denied["preview"]["collection"]["blocked"]
            assert not denied["preview"]["blockers"]
            assert client.get(route).json()["draft"] == original
            changed = client.put(route + "/collection", json={
                "action": "mode", "mode": "unrestricted", "expected_revision": 0,
                "expected_inventory_revision": created["collection"]["inventory_revision"],
            })
            assert changed.status_code == 200, changed.text
            assert changed.json()["draft"]["troopers"] == original["troopers"]
            action["expected_revision"] = changed.json()["draft"]["revision"]
            choice = client.post(route + "/workspace-preview", json=action).json()[0]
            assert choice["preview"]["accepted"]
            applied = client.post(route + "/edits", json=choice["edit"])
            assert applied.status_code == 200, applied.text
            current = client.get(route).json()
            profiles = Counter(t["profile_id"] for t in current["draft"]["troopers"])
            assert profiles == {"702/595/1/1/1": 2, "702/593/1/1/1": 2, "702/596/1/1/2": 1}
            assert current["analysis"]["points"] == 40 and current["analysis"]["slots"] == 5
            assert current["collection"]["missing"] == 1
            assert next(t for t in current["draft"]["troopers"] if t["id"] == probot["id"])["profile_id"] == "702/596/1/1/2"
            assert next(b for b in current["draft"]["blocks"] if b["id"] == "cheerleaders")["modified"]
    finally:
        app.state.store.close()


def test_steel_phalanx_default_excluded_from_isolated_analysis(snapshot, monkeypatch):
    from backend import advisor as advisor_module
    from backend.personal import personal_candidate, template_from_block

    draft = new_draft(snapshot, ARMY)
    template = template_from_block(draft, "cheerleaders", snapshot, "Reusable default", "",
                                   ("cheerleaders",), None)
    candidate = personal_candidate(template, snapshot)
    assert candidate is not None
    assert candidate.formations[0].points == 34 and candidate.formations[0].slots == 5

    # Standalone comparison packages must not carry dangling default block
    # references after replacing the temporary draft's purchased troopers.
    checked = []

    def inspect(package, *args, **kwargs):
        result = analyze(package, *args, **kwargs)
        if any(t.id.startswith("package:") for t in package.troopers):
            assert not any(block.member_ids or block.template_id for block in package.blocks)
            assert not any(d.code in {"block-reference", "block-owner"} for d in result.diagnostics)
            checked.append(result)
        return result

    monkeypatch.setattr(advisor_module, "analyze", inspect)
    choices = advisor_module.Advisor(snapshot).opportunity(
        draft, "702/596/1/1/1", 1, role="cheerleaders", limit=1)
    assert choices and checked
    assert choices[0].standalone.points == checked[0].points
    assert choices[0].standalone.slots == checked[0].slots
    assert len(draft.troopers) == 5


def test_steel_phalanx_advisor_default_order_economy(snapshot):
    from backend.advisor import Advisor
    from backend.capability_analysis import Conditions

    draft = new_draft(snapshot, ARMY)
    advisor = Advisor(snapshot)
    baseline = advisor.baseline(draft)[1]
    assert (baseline.points, baseline.slots) == (34, 5)
    assert [g.flexible_regular for g in baseline.groups] == [5, 0]
    assert not any(g.restricted for g in baseline.groups)
    netrods = {t.id for t in draft.troopers if t.profile_id == "702/595/1/1/1"}
    assert set(baseline.groups[0].deployment_dependent) == netrods
    lost = draft.troopers[0].id
    report = advisor.stress(draft, Conditions(unavailable=(lost,)))
    assert report.scenario.groups[0].flexible_regular == 4
    assert (report.scenario.points, report.scenario.slots) == (34, 5)
    assert lost in report.scenario.unavailable
    assert advisor.baseline(draft)[1] == baseline


def test_steel_phalanx_advisor_paired_purchase_and_team_disruption(snapshot):
    from backend.capability_analysis import Conditions, assess

    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (trooper("hop", "702/1591/1/1/1"), trooper("scylla", SCYLLA),
              trooper("bot", CHARYBDIS))
    team = Fireteam(id="haris", family_id="steel", formation="haris",
                    member_ids=("hop", "scylla", "bot"))
    draft = draft.model_copy(update={"troopers": troops, "teams": (team,)})
    baseline = assess(draft, snapshot)
    assert baseline.groups[0].flexible_regular == 3
    assert baseline.teams[0].level == 3
    disrupted = assess(draft, snapshot, Conditions(disrupted_teams=("haris",)))
    assert disrupted.groups[0].flexible_regular == 3
    assert not any(t.level for t in disrupted.teams)
    casualty = assess(draft, snapshot, Conditions(unavailable=("bot",)))
    assert casualty.groups[0].flexible_regular == 2
    assert "scylla" not in casualty.unavailable
    assert (casualty.points, casualty.slots) == (77, 3)
    removed = assess(draft, snapshot, Conditions(unavailable_teams=("haris",)))
    assert removed.groups[0].flexible_regular == 0
    assert set(removed.unavailable) == {"hop", "scylla", "bot"}
    assert (removed.points, removed.slots) == (77, 3)


def test_steel_phalanx_advisor_and_order_scenario_api_agree(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        created = client.post("/lists", json={"army_id": ARMY}).json()
        route = f"/lists/{created['id']}"
        lost = created["draft"]["troopers"][0]["id"]
        baseline = client.get(route + "/advisor")
        assert baseline.status_code == 200, baseline.text
        stress = client.post(route + "/advisor/stress", json={"unavailable": [lost]})
        orders = client.post(route + "/order-scenario", json={"unavailable": [lost]})
        assert stress.status_code == orders.status_code == 200
        assert stress.json()["scenario"]["groups"] == orders.json()["groups"]
        assert client.get(route).json()["draft"] == created["draft"]


def advisor_coverage(assessment, key):
    return next(item for item in assessment.coverage if item.id == key)


def test_steel_phalanx_hector_strategos_nco_and_lieutenant_loss(snapshot):
    from backend.advisor import Advisor
    from backend.capability_analysis import Conditions

    draft = new_draft(snapshot, ARMY)
    troops = (*draft.troopers, trooper("hector", "702/754/1/1/3"),
              trooper("eudoros", "702/609/1/1/1", 2))
    draft = draft.model_copy(update={"troopers": troops})
    advisor = Advisor(snapshot)
    base = advisor.baseline(draft)[1]
    assert [g.printed_regular for g in base.groups] == [6, 1]
    assert [g.flexible_regular for g in base.groups] == [8, 1]
    assert base.groups[0].strategos_regular == 2
    assert not any(o.kind == "lieutenant" for g in base.groups for o in g.restricted)
    assert advisor_coverage(base, "nco").providers[0].availability == "blocked"
    assert any("Hector's two Lieutenant Orders" in line for line in base.advice)

    personal = advisor.stress(draft, Conditions(strategos=False))
    assert personal.orders == {"1:lieutenant": 2, "1:regular": -2}
    lt = next(o for o in personal.scenario.groups[0].restricted if o.kind == "lieutenant")
    assert lt.quantity == 2 and set(lt.recipients) == {"hector", "eudoros"}
    nco = advisor_coverage(personal.scenario, "nco").providers[0]
    assert nco.availability == "usable" and nco.support_ids == ("hector",)
    assert not any("Hector's two Lieutenant Orders" in line for line in personal.scenario.advice)

    lost = advisor.stress(draft, Conditions(unavailable=("hector",))).scenario
    assert [g.flexible_regular for g in lost.groups] == [5, 1]
    assert not lost.command
    assert advisor_coverage(lost, "nco").providers[0].availability == "blocked"


def test_steel_phalanx_linked_lieutenant_nco_and_impetuous(snapshot):
    from backend.capability_analysis import Conditions, assess

    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (trooper("lt", "702/601/1/1/4"), trooper("nco", "702/609/1/1/1"),
              trooper("myrm", "702/588/1/1/4"))
    team = Fireteam(id="core", family_id="myrmidons", formation="core",
                    member_ids=("lt", "nco", "myrm"))
    draft = draft.model_copy(update={"troopers": troops, "teams": (team,)})
    result = assess(draft, snapshot)
    group = result.groups[0]
    assert group.flexible_regular == 3 and group.strategos_regular == 0
    lt = next(o for o in group.restricted if o.kind == "lieutenant")
    assert lt.quantity == 1 and set(lt.recipients) == {"lt", "nco"}
    assert lt.breaks_team_if_personal == team.id
    impetuous = next(o for o in group.restricted if o.kind == "impetuous" and o.provider == "nco")
    assert "unavailable while linked" in impetuous.condition
    disrupted = assess(draft, snapshot, Conditions(disrupted_teams=(team.id,)))
    assert disrupted.groups[0].flexible_regular == 3
    impetuous = next(o for o in disrupted.groups[0].restricted if o.kind == "impetuous" and o.provider == "nco")
    assert impetuous.condition is None


def test_steel_phalanx_agamemnon_arjuna_tactical_awareness(snapshot):
    from backend.capability_analysis import Conditions, assess

    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (trooper("tag", "702/1594/1/1/3"),
              trooper("arjuna", "702/1178/1/1/10"))
    team = Fireteam(id="heavy", family_id="heavy", formation="duo",
                    member_ids=("tag", "arjuna"))
    draft = draft.model_copy(update={"troopers": troops, "teams": (team,)})
    result = assess(draft, snapshot)
    assert result.groups[0].flexible_regular == 2
    tactical = [o for o in result.groups[0].restricted if o.kind == "tactical"]
    assert len(tactical) == 2
    assert {o.provider for o in tactical} == {"tag", "arjuna"}
    assert all(o.quantity == 1 and o.recipients == (o.provider,)
               and o.team_leader_required == o.provider for o in tactical)
    assert len(advisor_coverage(result, "tactical_awareness").providers) == 2
    assert next(o for o in result.groups[0].restricted if o.kind == "lieutenant").breaks_team_if_personal == team.id
    disrupted = assess(draft, snapshot, Conditions(disrupted_teams=(team.id,)))
    assert all(o.team_leader_required is None for o in disrupted.groups[0].restricted if o.kind == "tactical")
    lost = assess(draft, snapshot, Conditions(unavailable=("tag",)))
    assert lost.groups[0].flexible_regular == 1
    assert [o.provider for o in lost.groups[0].restricted if o.kind == "tactical"] == ["arjuna"]
    assert not any(o.kind == "lieutenant" for o in lost.groups[0].restricted)


def test_steel_phalanx_exposed_command_recovery_and_backup_advice(snapshot):
    from backend.tactics import TacticalContext, tactical_advice

    draft = new_draft(snapshot, ARMY, include_defaults=False)
    tag = trooper("tag", "702/1594/1/1/3")
    context = TacticalContext(exposed_lieutenant="tag", expensive_primary="tag")
    draft = draft.model_copy(update={"troopers": (tag,)})
    ids = lambda d: {a.rule_id for a in tactical_advice(d, snapshot, context)}
    assert {"sph-exposed-lt-coc", "tag-engineer", "independent-backup-gun"} <= ids(draft)
    assert "tag-techbee" not in ids(draft)
    assert "sph-exposed-lt-coc" not in {a.rule_id for a in tactical_advice(draft, snapshot)}
    omitted = draft.model_copy(update={"intentional_omissions": ("chain_of_command", "engineer", "attack_routes")})
    assert not {"sph-exposed-lt-coc", "tag-engineer", "independent-backup-gun"} & ids(omitted)
    supported = draft.model_copy(update={"troopers": (
        tag, trooper("coc", "702/601/1/1/2", 2), trooper("engineer", "702/616/1/1/2"))})
    assert not {"sph-exposed-lt-coc", "tag-engineer"} & ids(supported)

    # Same-Team succession is not independent. A separate surviving Officer is.
    lt = trooper("lt", "702/607/1/1/2")
    coc = trooper("coc", "702/601/1/1/2")
    myrm = trooper("myrm", "702/588/1/1/4")
    linked = draft.model_copy(update={"troopers": (lt, coc, myrm), "teams": (
        Fireteam(id="core", family_id="myrmidons", formation="core", member_ids=("lt", "coc", "myrm")),)})
    exposed = TacticalContext(exposed_lieutenant="lt")
    assert "sph-exposed-lt-coc" in {a.rule_id for a in tactical_advice(linked, snapshot, exposed)}
    separate = linked.model_copy(update={"teams": ()})
    assert "sph-exposed-lt-coc" not in {a.rule_id for a in tactical_advice(separate, snapshot, exposed)}


def test_steel_phalanx_pitcher_policy_and_conditional_projection(snapshot):
    from backend.advisor import Advisor
    from backend.capability_analysis import Conditions
    from backend.tactics import tactical_advice

    draft = new_draft(snapshot, ARMY)
    edit = Edit(expected_revision=draft.revision, put_troopers=(trooper("hacker", "702/588/1/1/6"),))
    hacker = preview(draft, edit, snapshot)
    assert hacker.accepted
    draft = hacker.proposed
    advisor = Advisor(snapshot)
    baseline = advisor.baseline(draft)[1]
    assert advisor_coverage(baseline, "projection").usable == 3
    advice = tactical_advice(draft, snapshot)
    assert any(a.rule_id == "sph-hacking-pitcher" and a.target.capability == "pitcher" for a in advice)
    assert not any(a.rule_id == "hacking-projection" for a in advice)
    omitted = draft.model_copy(update={"intentional_omissions": ("projection",)})
    assert not any(a.rule_id == "sph-hacking-pitcher" for a in tactical_advice(omitted, snapshot))
    pitcher = preview(draft, Edit(expected_revision=draft.revision, put_troopers=(
        trooper("pitcher", "702/612/1/1/3"),)), snapshot)
    assert pitcher.accepted
    evaluated, fit = advisor.decorate(draft, pitcher)
    assert evaluated.accepted and fit is not None
    assert any("No longer flagged:" in line and "Pitcher" in line for line in fit.rule_effects)
    current = advisor.baseline(pitcher.proposed)[1]
    projected = next(p for p in advisor_coverage(current, "projection").providers if p.trooper_id == "pitcher")
    assert projected.availability == "conditional"
    placed = advisor.stress(pitcher.proposed, Conditions(placed_network=("pitcher",))).scenario
    assert advisor_coverage(placed, "projection").usable == 4
    assert not any(a.rule_id == "sph-hacking-pitcher" for a in tactical_advice(pitcher.proposed, snapshot))


def test_steel_phalanx_contextual_catalog_ranking(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        saved = client.post("/lists", json={"army_id": ARMY}).json()
        route = f"/lists/{saved['id']}"
        added = client.post(route + "/edits", json={"expected_revision": 0, "put_troopers": [
            {"id": "hacker", "profile_id": "702/588/1/1/6", "group": 1}]})
        assert added.status_code == 200, added.text
        before = client.get(route).json()
        query = {"category": "network_projection", "include_unavailable": True}
        grade = client.get(route + "/candidates", params=query)
        ranked = client.get(route + "/candidates", params={**query, "sort": "contextual"})
        assert grade.status_code == ranked.status_code == 200
        candidates = ranked.json()
        assert candidates and candidates == client.get(route + "/candidates", params={**query, "sort": "contextual"}).json()
        assert {c["configuration"]["id"]: c["rating"] for c in candidates} == {
            c["configuration"]["id"]: c["rating"] for c in grade.json()}
        for candidate in candidates:
            assert any(m["unit_id"] in {612, 721} for m in candidate["configuration"]["members"])
            assert any(a["rule_id"] == "sph-hacking-pitcher" for a in candidate["advice"])
        fits = [a["tactical"] for c in candidates for a in c["availability"] if a["accepted"]]
        assert fits and all(f is not None for f in fits)
        assert any(any(factor["id"] == "orders" for factor in f["factors"]) for f in fits)
        assert not any(factor["id"] == "scarce_allowance" for f in fits for factor in f["factors"])
        assert client.get(route).json() == before


def test_steel_phalanx_advisor_core_extensions_respect_four_member_cap(snapshot):
    from backend.recommendations import core_extensions

    draft = new_draft(snapshot, ARMY, include_defaults=False)
    troops = (trooper("phoenix", "702/608/1/1/1"),
              trooper("myr1", "702/588/1/1/4"), trooper("myr2", "702/588/1/1/4"),
              trooper("myr3", "702/588/1/1/4"))
    team = Fireteam(id="core", family_id="myrmidons", formation="core",
                    member_ids=("phoenix", "myr1", "myr2"))
    three = draft.model_copy(update={"troopers": troops[:3], "teams": (team,)})
    choices = core_extensions(three, team.id, snapshot)
    assert choices and all(len(p.preview.proposed.teams[0].member_ids) == 4 for p in choices)
    four = draft.model_copy(update={"troopers": troops, "teams": (
        team.model_copy(update={"member_ids": (*team.member_ids, "myr3")}),)})
    assert core_extensions(four, team.id, snapshot) == ()
