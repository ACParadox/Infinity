"""Steel Phalanx pin, paired purchase, Fireteam and starting-draft regressions."""

from collections import Counter
from decimal import Decimal

from fastapi.testclient import TestClient

from backend.api import create_app
from backend.catalog import accepted_formations
from backend.edits import new_draft, preview
from backend.models import Edit, Fireteam, Trooper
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
