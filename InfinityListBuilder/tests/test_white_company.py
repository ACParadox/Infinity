"""White Company roster, catalog, default draft, collection and paired purchase regressions."""

from collections import Counter
from decimal import Decimal
from pathlib import Path

from fastapi.testclient import TestClient

from backend.api import create_app
from backend.catalog import accepted_formations, materialize
from backend.collection import CollectionEngine, requirements
from backend.edits import new_draft, preview
from backend.models import Edit, Fireteam, Trooper
from backend.rules import analyze
from backend.workspace import WorkspaceAction, plan

ARMY = 909
FUGAZI = "909/19/1/1/1"
MULEBOT = "909/38/1/1/1"
CORDELIA = "909/380/3/1/1"


def troop(key, profile, group=1, parent=None):
    return Trooper(id=key, profile_id=profile, group=group, parent_id=parent)


def isolated(snapshot, *troops, teams=()):
    return new_draft(snapshot, ARMY, include_defaults=False).model_copy(update={
        "troopers": troops, "teams": teams,
    })


def test_white_company_pin_and_catalog(snapshot):
    army = snapshot.armies[ARMY]
    assert (army.slug, army.faction, army.reference_verification) == ("white-company", "NA2", "partial")
    assert len(army.units) == 44
    assert not {1925, 1939}.intersection(army.units)
    assert sum(p.slots > 0 or p.servant for p in army.profiles.values()) == 148
    assert sum(not p.slots and not p.servant for p in army.profiles.values()) == 6
    assert army.allowances == {"core": 1, "haris": 1, "duo": None}
    assert set(army.teams) == {f"ft-{i:02}" for i in range(1, 7)}
    assert len(snapshot.catalogs[ARMY]) == 85
    assert len(snapshot.catalog_audit[ARMY]) == 87
    for block in snapshot.catalogs[ARMY].values():
        for config in block.configurations:
            audited = accepted_formations(snapshot.catalog_audit[ARMY][config.id])
            assert audited, (config.id, snapshot.catalog_audit[ARMY][config.id])
            for team in config.fireteams:
                assert set(team.formations) <= {form.choices[team.id] for form in audited}
    assert all(id_ not in snapshot.catalogs[ARMY] for id_ in ("WC-CH-01", "WC-CS-05", "WC-CS-06"))
    assert all("combat_support" not in b.categories for b in snapshot.catalogs[ARMY].values()
               if b.id in {"WC-MD-05", "WC-AS-01"})


def test_white_company_default_and_optional_third_fugazi(snapshot):
    assert [(r.block_id, r.configuration_id) for r in snapshot.default_configurations[ARMY]] == [
        ("WC-CH-02", "WC-CH-02:base")]
    draft = new_draft(snapshot, ARMY)
    assert Counter(t.profile_id for t in draft.troopers) == {FUGAZI: 2, MULEBOT: 1}
    block = next(b for b in draft.blocks if b.id == "cheerleaders")
    assert (block.template_id, block.variant_id) == ("WC-CH-02", "WC-CH-02:base")
    assert all(not t.locked and t.owner_block_id == block.id for t in draft.troopers)
    result = analyze(draft, snapshot)
    assert (result.points, result.swc_spent, result.slots, result.groups[0].printed_regular) == (22, 0, 3, 3)
    optional = next(c for c in snapshot.catalogs[ARMY]["WC-CH-02"].configurations
                    if c.id.endswith(":third-fugazi"))
    troops, teams = materialize(optional, {}, 1, "optional")
    expanded = analyze(isolated(snapshot, *troops, teams=teams), snapshot)
    assert (expanded.points, expanded.slots, expanded.groups[0].printed_regular) == (29, 4, 4)
    assert not new_draft(snapshot, ARMY, include_defaults=False).troopers
    other = snapshot.model_copy(update={"formats": {
        **snapshot.formats, "test-format": snapshot.formats["standard-300"].model_copy(update={"id": "test-format"}),
    }})
    assert not new_draft(other, ARMY, "test-format").troopers
    removed = preview(draft, Edit(expected_revision=0, remove_troopers=block.member_ids,
                                  put_blocks=(block.model_copy(update={
                                      "member_ids": (), "template_id": None, "variant_id": None,
                                  }),)), snapshot)
    assert removed.accepted and not removed.proposed.troopers


def test_white_company_native_anchors_and_matching(snapshot):
    troops = (troop("hawk", "909/1556/1/1/9"), troop("fus", "909/1/1/1/1"),
              troop("para", "909/1/1/1/9"))
    team = Fireteam(id="core", family_id="ft-01", formation="core", member_ids=("hawk", "fus", "para"))
    result = analyze(isolated(snapshot, *troops, teams=(team,)), snapshot)
    assert result.teams[0].level == 3
    assert result.points == 61
    no_anchor = (troops[0], troop("fus", "909/1072/1/1/3"), troop("para", "909/1246/1/1/4"))
    invalid = analyze(isolated(snapshot, *no_anchor, teams=(team,)), snapshot)
    assert any(d.code == "team-native-minimum" for d in invalid.diagnostics)

    duo = Fireteam(id="duo", family_id="ft-02", formation="duo", member_ids=("karhu", "kaplan"))
    mixed = (troop("karhu", "909/1485/1/1/3"), troop("kaplan", "909/338/1/1/7"))
    assert analyze(isolated(snapshot, *mixed, teams=(duo,)), snapshot).teams[0].level == 1
    no_native = (troop("karhu", "909/1246/1/1/4"), troop("kaplan", "909/1556/1/1/6"))
    assert any(d.code == "team-required-choice" for d in
               analyze(isolated(snapshot, *no_native, teams=(duo,)), snapshot).diagnostics)

    white = Fireteam(id="haris", family_id="ft-03", formation="haris", member_ids=("orc", "hannibal", "blade"))
    troops = (troop("orc", "909/5/1/1/3"), troop("hannibal", "909/1345/1/1/9"),
              troop("blade", "909/1751/1/1/2"))
    assert analyze(isolated(snapshot, *troops, teams=(white,)), snapshot).teams[0].level == 2
    bad = (*troops[:2], troop("blade", "909/1751/1/1/3"))
    assert any(d.code == "team-member" for d in analyze(isolated(snapshot, *bad, teams=(white,)), snapshot).diagnostics)


def test_white_company_servant_and_peripherals(snapshot):
    engineer = troop("eng", "909/138/1/1/1")
    servant = troop("bot", "909/161/1/1/1", parent="eng")
    result = analyze(isolated(snapshot, engineer, servant), snapshot)
    assert (result.points, result.slots, result.groups[0].printed_regular) == (17, 1, 1)
    orphan = analyze(isolated(snapshot, servant), snapshot)
    assert any(d.code == "attachment-controller" for d in orphan.diagnostics)
    peacemaker = troop("rem", "909/36/1/1/1")
    assert len(requirements(isolated(snapshot, peacemaker), snapshot)) == 2
    assert analyze(isolated(snapshot, peacemaker), snapshot).slots == 1
    carmen = troop("carmen", "909/1153/1/1/4264")
    assert len(requirements(isolated(snapshot, carmen), snapshot)) == 2
    assert analyze(isolated(snapshot, carmen), snapshot).points == 17


def test_scarface_compulsory_purchase_and_workspace(snapshot):
    for option, points in ((1, 80), (2, 76), (3, 76)):
        tag = troop("tag", f"909/380/1/1/{option}")
        cordelia = troop("cordelia", CORDELIA)
        pair = isolated(snapshot, tag, cordelia)
        analysis = analyze(pair, snapshot)
        assert (analysis.points, analysis.swc_spent, analysis.slots) == (points, Decimal("1.5"), 2)
        assert analysis.groups[0].printed_regular == 2
        assert not [d for d in analysis.diagnostics if d.severity == "error"]
        assert len(requirements(pair, snapshot)) == 3  # TAG, TurtleMek, Cordelia
        for bad in ((tag,), (cordelia,), (tag, cordelia.model_copy(update={"group": 2}))):
            assert any(d.code == "scarface-cordelia-purchase"
                       for d in analyze(isolated(snapshot, *bad), snapshot).diagnostics)
    draft = new_draft(snapshot, ARMY, include_defaults=False)
    action = WorkspaceAction(expected_revision=0, kind="add", id="scarface", profile_id="909/380/1/1/2")
    options = plan(draft, action, snapshot)
    assert len(options) == 1 and options[0].preview.accepted
    proposed = options[0].preview.proposed
    assert {t.profile_id for t in proposed.troopers} == {"909/380/1/1/2", CORDELIA}
    remove = plan(proposed, WorkspaceAction(expected_revision=proposed.revision, kind="remove_member",
                                            id="scarface"), snapshot)
    assert any(item.preview.accepted and not item.preview.proposed.troopers for item in remove)


def test_white_company_collection_uses_existing_bodies(snapshot):
    project = Path(__file__).resolve().parents[1]
    engine = CollectionEngine(snapshot, project / "data/inventory.json", project / "data/proxies.json")
    assert len(engine.instances) == 254
    draft = new_draft(snapshot, ARMY)
    for mode in ("owned-only", "approved-proxy", "unrestricted"):
        report = engine.assess(draft, mode=mode)
        assert (report.summary.required, report.summary.exact, report.summary.missing) == (3, 3, 0)
    assert {c.pool_id for c in engine.profile_choices("909/1556/1/1/9") if c.tier == "exact"} == {
        "john-hawkwood-k1-marksman-rifle"}
    assert len({c.pool_id for c in engine.profile_choices("909/1246/1/1/6") if c.tier == "exact"}) == 2
    assert any(c.pool_id == "shizoku-kogeki-tai" and c.approval == "approved"
               for c in engine.profile_choices("909/1246/1/1/6"))
    assert any(c.pool_id == "palbots" and c.approval == "approved"
               for c in engine.profile_choices("909/161/1/1/1"))
    assert {c.pool_id for c in engine.profile_choices("909/36/2/1/1") if c.tier == "exact"} == {"auxbot"}


def test_white_company_api_starting_draft(snapshot):
    with TestClient(create_app(snapshot, ":memory:")) as client:
        result = client.post("/lists", json={"army_id": ARMY, "collection_mode": "owned-only"})
        assert result.status_code == 201, result.text
        created = result.json()
        assert created["analysis"]["points"] == 22
        assert created["analysis"]["slots"] == 3
        assert created["collection"]["missing"] == 0
        assert created["draft"]["revision"] == 0
        assert len(created["draft"]["troopers"]) == 3
        assert client.get("/armies/909/catalog").status_code == 200
