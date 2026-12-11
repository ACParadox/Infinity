from decimal import Decimal

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.api import create_app
from backend.catalog import materialize
from backend.edits import new_draft, preview
from backend.import_data import PROJECT, build_snapshot
from backend.models import Edit, Fireteam, Formation, SelectedBlock, Snapshot, Trooper
from backend.rules import OrderState, analyze


def purchase(snapshot, army, unit, option, id_, group=1, parent=None):
    profile = next(p for p in snapshot.armies[army].profiles.values()
                   if (p.unit_id, p.option_id) == (unit, option) and (p.slots or p.servant))
    return Trooper(id=id_, profile_id=profile.id, group=group, parent_id=parent)


def build(snapshot, army, block_id, *, formation=None, variant=None, group=1):
    block = snapshot.catalogs[army][block_id]
    config = variant or block.configurations[0]
    spec = config.fireteams[0]
    troopers, (team,) = materialize(config, {spec.id: formation or spec.formations[0]}, group, "body")
    return troopers, team


def evaluate(snapshot, army, troopers, teams=(), blocks=()):
    draft = new_draft(snapshot, army)
    return preview(draft, Edit(expected_revision=0, put_troopers=troopers,
                               put_teams=teams, put_blocks=blocks), snapshot)


def codes(result):
    return {diagnostic.code for diagnostic in result.analysis.diagnostics}


@pytest.mark.parametrize("block,formation,points,swc,level", [
    ("MO-FT-11", "haris", 109, "1", 2),
    ("MO-FT-11", "core", 109, "1", 2),
    ("MO-FT-12", "haris", 117, "1.5", 3),
    ("MO-FT-13", "duo", 65, "1", 1),
    ("MO-FT-14", "duo", 78, "1", 2),
])
def test_joan_fireteams(snapshot, block, formation, points, swc, level):
    troopers, team = build(snapshot, 103, block, formation=formation)
    offense = SelectedBlock(id="attack", role="Primary gunfighter", member_ids=team.member_ids, team_id=team.id)
    result = evaluate(snapshot, 103, troopers, (team,), (offense,))
    assert result.accepted
    assert result.proposed.blocks[0].member_ids == (troopers[0].id,)
    assert (result.analysis.points, result.analysis.swc_spent, result.analysis.slots) == (
        points, Decimal(swc), len(troopers))
    assert result.analysis.teams[0].level == level
    assert result.analysis.teams[0].coherency_bonus_inches == 2
    assert result.analysis.allowances_used == {formation: 1}
    orders = result.analysis.groups[0]
    assert orders.flexible_regular == len(troopers)
    restricted = {order.kind: order for order in orders.restricted}
    assert restricted["tactical"].team_leader_required == troopers[0].id
    assert restricted["lieutenant"].breaks_team_if_personal == team.id


@pytest.mark.parametrize("quantity,points,level", [(0, 49, 3), (1, 60, 4), (2, 71, 5)])
def test_crosier_optional_members(snapshot, quantity, points, level):
    base = snapshot.catalogs[103]["MO-FT-01"]
    variant = base.configurations[quantity]
    troopers, team = build(snapshot, 103, base.id, variant=variant)
    result = evaluate(snapshot, 103, troopers, (team,))
    assert result.accepted
    assert result.analysis.points == points
    assert result.analysis.teams[0].level == level
    assert len(result.analysis.teams[0].bonuses) == level


def test_kestrel_griffin_firefly(snapshot):
    block = snapshot.catalogs[107]["KES-PG-02"]
    variant = next(v for v in block.configurations if any(m.option_id == 7 and m.unit_id == 1809 for m in v.members))
    troopers, team = build(snapshot, 107, block.id, variant=variant)
    result = evaluate(snapshot, 107, troopers, (team,))
    assert result.accepted and result.analysis.status == "incomplete"
    assert (result.analysis.points, result.analysis.swc_spent) == (61, Decimal(2))
    assert result.analysis.teams[0].level == 2
    wrong = team.model_copy(update={"family_id": "fennecs"})
    result = evaluate(snapshot, 107, troopers, (wrong,))
    assert not result.accepted and "invalid-formation" in codes(result)
    core_without_anchor = wrong.model_copy(update={"formation": "core"})
    assert "team-native-minimum" in codes(evaluate(snapshot, 107, troopers, (core_without_anchor,)))


def test_armored_team_with_undeployed_ancillary(snapshot):
    troopers, team = build(snapshot, 107, "KES-PG-12")
    result = evaluate(snapshot, 107, troopers, (team,))
    assert result.accepted and result.analysis.teams[0].level == 1
    assert result.analysis.slots == 2
    profile = snapshot.armies[107].profiles[troopers[0].profile_id]
    assert any(attachment.kind == "ancillary" for attachment in profile.attached)


def test_ft_master_strategos_and_loss_scenario(snapshot):
    block = snapshot.catalogs[107]["KES-CM-01"]
    haris = next(v for v in block.configurations if v.fireteams[0].formations == ("haris",))
    troopers, team = build(snapshot, 107, block.id, variant=haris)
    result = evaluate(snapshot, 107, troopers, (team,))
    assert result.accepted and result.analysis.teams[0].level == 3
    group = result.analysis.groups[0]
    assert group.printed_irregular == 2
    assert group.flexible_regular == 4
    assert group.strategos_regular == 1
    assert not group.restricted
    assert group.conditional_regular == {item.id: (troopers[0].id,) for item in troopers[1:]}
    dropped = analyze(result.proposed, snapshot, state=OrderState(unavailable={troopers[0].id})).groups[0]
    assert (dropped.flexible_regular, dropped.irregular) == (0, 2)
    unused = analyze(result.proposed, snapshot, state=OrderState(strategos=False)).groups[0]
    assert unused.flexible_regular == 3
    assert [order.kind for order in unused.restricted] == ["lieutenant"]


def test_nco_shares_lieutenant_order_across_groups(snapshot):
    troops = (purchase(snapshot, 103, 42, 4, "joan"), purchase(snapshot, 103, 30, 6, "nco", 2))
    result = evaluate(snapshot, 103, troops)
    assert result.accepted
    orders = [order for group in result.analysis.groups for order in group.restricted if order.kind == "lieutenant"]
    assert len(orders) == 1 and orders[0].quantity == 1
    assert orders[0].recipients == ("joan", "nco")
    assert result.analysis.groups[1].flexible_regular == 1


def test_uniqueness_and_bonus(snapshot):
    joan = purchase(snapshot, 103, 20, 3, "joan")
    result = evaluate(snapshot, 103, (joan,))
    assert result.analysis.swc_bonus == Decimal(1)
    assert result.analysis.swc_spent == 0
    assert result.analysis.swc_limit == 7
    alternate = purchase(snapshot, 103, 42, 4, "alternate")
    assert {"unique-conflict", "multiple-lieutenants"} <= codes(evaluate(snapshot, 103, (joan, alternate)))
    assert "ava" in codes(evaluate(snapshot, 103, (joan, joan.model_copy(update={"id": "dup"}))))


def test_combat_group_and_fireteam_allowances(snapshot):
    a, first = build(snapshot, 103, "MO-FT-11")
    b, second = build(snapshot, 103, "MO-FT-01", formation="core")
    b = tuple(t.model_copy(update={"id": f"b{t.id}"}) for t in b)
    second = second.model_copy(update={"id": "second", "member_ids": tuple(t.id for t in b), "formation": "haris"})
    conflict = evaluate(snapshot, 103, (*a, *b), (first, second))
    assert "team-allowance" in codes(conflict)
    b_split = (b[0].model_copy(update={"group": 2}), *b[1:])
    assert "team-group" in codes(evaluate(snapshot, 103, b_split, (second,)))
    crowded = tuple(purchase(snapshot, 103, 1560, 1, str(i)) for i in range(11))
    assert "group-capacity" in codes(evaluate(snapshot, 103, crowded))
    invalid_group = (crowded[0].model_copy(update={"group": 4}),)
    assert "trooper-group" in codes(evaluate(snapshot, 103, invalid_group))
    expedition = purchase(snapshot, 103, 27, 3, "jump")
    replaced = first.member_ids[-1]
    invalid = (*(t for t in a if t.id != replaced), expedition)
    bad_team = first.model_copy(update={"member_ids": (*first.member_ids[:-1], expedition.id)})
    assert "team-member" in codes(evaluate(snapshot, 103, invalid, (bad_team,)))


def test_named_and_shared_allowance_buckets(snapshot):
    army = snapshot.armies[103]
    family = army.teams["ft-mo-01"]
    special = Formation(id="special", minimum=3, maximum=3, allowances=("haris", "named"))
    family = family.model_copy(update={"formations": {**family.formations, "special": special}})
    updated = army.model_copy(update={"teams": {**army.teams, family.id: family},
                                      "allowances": {**army.allowances, "named": 1}})
    synthetic = snapshot.model_copy(update={"armies": {**snapshot.armies, 103: updated}})
    troops, team = build(synthetic, 103, "MO-FT-01", formation="special")
    result = evaluate(synthetic, 103, troops, (team,))
    assert result.accepted
    assert result.analysis.allowances_used == {"haris": 1, "named": 1}


def test_peripherals_and_pilots(snapshot):
    tag = purchase(snapshot, 103, 33, 3, "tag")
    pilot = snapshot.armies[103].profiles[tag.profile_id].attached[0]
    crabbot = Trooper(id="pilot", profile_id=pilot.profile_id, group=1, parent_id=tag.id)
    without = evaluate(snapshot, 103, (tag,))
    with_pilot = evaluate(snapshot, 103, (tag, crabbot))
    assert with_pilot.accepted
    assert with_pilot.analysis == without.analysis
    doctor = purchase(snapshot, 103, 1487, 2, "doctor")
    bot = purchase(snapshot, 103, 37, 1, "bot", parent=doctor.id)
    with_bot = evaluate(snapshot, 103, (doctor, bot))
    assert with_bot.accepted and with_bot.analysis.slots == 1 and with_bot.analysis.points == 20
    wrong_group = bot.model_copy(update={"group": 2})
    assert "attachment-controller" in codes(evaluate(snapshot, 103, (doctor, wrong_group)))


def test_shared_skills_and_unique_provider(snapshot):
    crosier = purchase(snapshot, 103, 1560, 1, "crosier")
    profile = snapshot.armies[103].profiles[crosier.profile_id]
    assert not profile.option_skills and profile.has("Religious Troop")
    specialist = purchase(snapshot, 107, 1804, 5, "mag")
    result = evaluate(snapshot, 107, (specialist,), blocks=(
        SelectedBlock(id="analysis", role="Specialist", member_ids=(specialist.id,)),
        SelectedBlock(id="orders", role="Cheerleaders", member_ids=(specialist.id,)),
    ))
    assert result.analysis.capability_counts["Specialist"] == 1
    assert result.analysis.points == 19


def test_rejected_tactical_status_and_reinstatement(snapshot):
    mo = snapshot.catalogs[103]
    assert "MO-FT-03" not in mo
    assert "MO-FT-02" not in mo
    assert mo["MO-FT-05"].status == "approved"
    assert "KES-CH-01" not in snapshot.catalogs[107]
    assert snapshot.catalogs[107]["KES-PG-02"].rating is None
    client = TestClient(create_app(snapshot))
    blocks = client.get("/armies/103/catalog").json()
    ids = [block["configuration"]["id"] for block in blocks]
    assert len(ids) == len(set(ids)) and "MO-FT-05:base" in ids and "MO-FT-03:base" not in ids
    total = client.get("/armies/103/catalog", params={"include_history": True}).json()
    assert "MO-FT-03" not in {block["id"] for block in total}
    assert any(config["status"] == "superseded" for block in total for config in block["configurations"])


def test_november_chart_layout_preserves_existing_family_ids_and_rejects_drift():
    # Exercise the Markdown parser independently of the shared snapshot fixture,
    # so a format regression produces one useful diagnostic, not just setup errors.
    from backend.import_data import fireteam_chart, read_pin, repository_source

    cache = Path(os.environ.get("INFINITY_LIST_BUILDER_CACHE", PROJECT / ".source-cache"))
    cases = (
        ("mo", "sectorials/panoceania/military-orders.md",
         ("ft-mo-01", "ft-mo-02", "ft-mo-03", "ft-mo-04")),
        ("kes-old", "sectorials/panoceania/kestrel-colonial-force.md",
         ("fennecs", "kestrel", "armored", "colcorp")),
        ("nca", "sectorials/panoceania/neoterran-capitaline-army.md",
         ("ft-nca-01", "ft-nca-02", "ft-nca-03", "ft-nca-04")),
        ("tak", "sectorials/ariadna/tartary-army-corps.md",
         ("line", "veterans", "mobility", "gunnery")),
        ("cha", "sectorials/ariadna/caledonian-highlander-army.md",
         ("caledonian", "scot", "heavy", "galwegians", "9th")),
    )
    for pin, path, expected_ids in cases:
        payload, _ = read_pin(cache, pin, False)
        document, source = repository_source(PROJECT.parent, path)
        units = {unit["slug"]: unit["id"] for unit in payload["units"]}
        if pin == "cha" and "denma-connolly" in units:
            units["denma-connolly-caledonian-zellenkrieger"] = units["denma-connolly"]
        raw = payload["fireteamChart"]
        issues = []
        teams, allowances = fireteam_chart(raw, document, source, units, issues)
        assert tuple(teams) == expected_ids, path
        assert allowances == {"core": 1, "haris": 1, "duo": None}
        assert not issues
        for family, official in zip(teams.values(), raw["teams"], strict=False):
            assert family.name == official["name"]
            assert set(family.formations) == {kind.lower() for kind in official["type"]}
        # Alter one slug without changing the row count or table structure.
        start = document.index("| Army chart member |")
        first_row = document[start:].splitlines()[2]
        slug = raw["teams"][0]["units"][0]["slug"]
        assert f"`{slug}`" in first_row
        changed = document[:start] + document[start:].replace(
            first_row, first_row.replace(f"`{slug}`", "`invalid-chart-slug`"), 1)
        with pytest.raises(ValueError, match="November Fireteam row disagrees"):
            fireteam_chart(raw, changed, source, units, [])


def test_import_roundtrip_and_reproducibility(snapshot):
    encoded = snapshot.model_dump_json()
    assert Snapshot.model_validate_json(encoded) == snapshot
    cache = Path(os.environ.get("INFINITY_LIST_BUILDER_CACHE", PROJECT / ".source-cache"))
    assert build_snapshot(PROJECT.parent, cache).model_dump_json() == encoded
    from backend.expansion import EXPANSION_ARMY_IDS
    baseline = {103, 107, 104, 305, 302, 702, 909}
    assert baseline <= snapshot.armies.keys()
    assert {key: snapshot.armies[key].verification for key in baseline} == {key: "current" for key in baseline}
    assert {key for key in baseline if snapshot.armies[key].reference_verification == "partial"} == {104, 305, 909}
    assert all(snapshot.armies[key].verification == "partial"
               for key in EXPANSION_ARMY_IDS & snapshot.armies.keys())
    assert not any(issue.code in {"profile-correction", "item-labels"} for issue in snapshot.issues)


def test_api_atomic_preview_apply_stale_and_undo(snapshot):
    client = TestClient(create_app(snapshot))
    created = client.post("/lists", json={"army_id": 103})
    assert created.status_code == 201
    draft = created.json()
    assert draft["analysis"]["points"] == 0
    assert [b["role"] for b in draft["draft"]["blocks"]] == ["Command", "Cheerleaders"]
    url = f"/lists/{draft['id']}"
    troops, team = build(snapshot, 103, "MO-FT-11")
    request = Edit(expected_revision=0, put_troopers=troops, put_teams=(team,)).model_dump(mode="json")
    computed = client.post(f"{url}/preview", json=request)
    assert computed.status_code == 200 and computed.json()["accepted"]
    assert client.get(f"{url}/analysis").json()["draft"]["revision"] == 0
    applied = client.post(f"{url}/edits", json=request)
    assert applied.json() == computed.json()
    assert client.post(f"{url}/edits", json=request).status_code == 409
    switched = Edit(expected_revision=1, put_teams=(team.model_copy(update={"formation": "core"}),))
    result = client.post(f"{url}/edits", json=switched.model_dump(mode="json"))
    assert result.status_code == 200
    assert result.json()["delta"]["allowances"] == {"core": 1, "haris": -1}
    illegal = Edit(expected_revision=2, put_troopers=(troops[0].model_copy(update={"group": 2}),))
    assert client.post(f"{url}/edits", json=illegal.model_dump(mode="json")).status_code == 409
    undone = client.post(f"{url}/undo", json={"expected_revision": 2}).json()
    original_content = {**applied.json()["proposed"], "revision": 3}
    assert undone["draft"] == original_content


def test_api_over_budget_and_locked_edits_leave_draft_unchanged(snapshot):
    client = TestClient(create_app(snapshot))
    draft = client.post("/lists", json={"army_id": 103}).json()
    url = f"/lists/{draft['id']}"
    expensive = tuple(purchase(snapshot, 103, unit, option, str(index))
                      for index, (unit, option) in enumerate(((42, 4), (33, 3), (34, 1), (34, 1),
                                                               (1209, 1), (1209, 1), (1489, 2))))
    request = Edit(expected_revision=0, put_troopers=expensive).model_dump(mode="json")
    rejected = client.post(f"{url}/edits", json=request)
    assert rejected.status_code == 409
    assert "points" in {item["code"] for item in rejected.json()["detail"]["blockers"]}
    assert client.get(f"{url}/analysis").json()["draft"] == draft["draft"]
    locked = expensive[0].model_copy(update={"locked": True})
    added = Edit(expected_revision=0, put_troopers=(locked,)).model_dump(mode="json")
    assert client.post(f"{url}/edits", json=added).status_code == 200
    moved = Edit(expected_revision=1, put_troopers=(locked.model_copy(update={"group": 2}),))
    assert client.post(f"{url}/edits", json=moved.model_dump(mode="json")).status_code == 409


def test_kestrel_screenshot_verified_profiles(snapshot):
    army = snapshot.armies[107]
    squalos = [army.profiles[f"107/1651/1/1/{i}"] for i in (1, 2, 3)]
    assert all(any(s.id == 201 and s.parameters == (305,) for s in p.base_skills) for p in squalos)
    assert all(any(a.profile_id == "107/1651/2/1/1" and a.kind == "ancillary" for a in p.attached) for p in squalos)
    assert all(not p.unresolved for p in army.profiles.values() if p.unit_id in {1651, 1130, 1862, 1811, 1815})
    assert army.profiles["107/1862/2/1/1"].orders == {}
    assert army.profiles["107/1862/2/1/1"].slots == 0
    assert any(s.id == 201 and s.parameters == (6,) for s in army.profiles["107/1811/1/1/1"].base_skills)
    assert any(w.id == 209 and w.name == "Armed Turret (Combi Rifle)" for w in army.profiles["107/1815/1/1/2"].option_weapons)
