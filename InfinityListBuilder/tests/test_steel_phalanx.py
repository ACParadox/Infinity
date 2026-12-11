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
        assert (report.summary.required, report.summary.exact, report.summary.missing) == (5, 4, 1)
        probot = next(i for i in report.items if i.body.profile_id == "702/596/1/1/1")
        assert probot.status == "unapproved"
        choices = collection.alternatives(draft, probot.body.id)
        assert any(c.pool_id == "mulebots" and c.approval == "preferred" for c in choices)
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
            assert created["collection"]["missing"] == 1
            report = client.get(route + "/collection").json()
            probot = next(i for i in report["items"] if i["body"]["profile_id"] == "702/596/1/1/1")
            revision = created["collection"]["inventory_revision"]
            edit = {"expected_revision": 0, "expected_inventory_revision": revision, "put_troopers": [
                {"id": "phoenix", "profile_id": "702/608/1/1/1", "group": 1}]}
            checked = client.post(route + "/preview", json=edit).json()
            assert checked["accepted"] == (mode == "unrestricted")
            if mode == "unrestricted":
                continue
            assert checked["collection"]["blocked"]
            assert report["notices"]
            assert client.get(route).json() == created
            if mode == "approved-proxy":
                approved = client.put(route + "/collection", json={
                    "expected_revision": 0, "expected_inventory_revision": revision, "action": "approve",
                    "body_id": probot["body"]["id"], "mapping_id": "702-mulebots-596"})
                assert approved.status_code == 200, approved.text
                assert approved.json()["collection"]["missing"] == 0
                assert approved.json()["analysis"]["points"] == 34
                assert approved.json()["collection"]["proxies"] == 1
                edit["expected_revision"] = 1
                assert client.post(route + "/edits", json=edit).status_code == 200
            else:
                choices = client.post(route + "/workspace-preview", json={
                    "kind": "remove_member", "id": probot["body"]["trooper_id"], "expected_revision": 0}).json()
                repair = next(o for o in choices if o["preview"]["accepted"])
                applied = client.post(route + "/edits", json=repair["edit"])
                assert applied.status_code == 200, applied.text
                assert applied.json()["collection"]["missing"] == 0
                assert applied.json()["analysis"]["points"] == 26
                assert len(applied.json()["draft"]["troopers"]) == 4
