"""P5 regression gates for recovered purchases and source disagreements."""

from collections import Counter

import pytest

from backend.army_code import decode_army, encode_army, purchased_groups, wire_index
from backend.collection import requirements
from backend.edits import new_draft, preview
from backend.models import Edit, Fireteam, Trooper
from backend.rules import analyze, determine_team


@pytest.mark.parametrize("army_id,unit,expected", [
    (105, 1216, {
        1: (74, 5, 70, 197), 2: (33, 87, 70, 5),
        3: (103, 154, 70, 5), 4: (103, 72, 5, 70),
        5: (33, 87, 70, 5), 6: (169, 197, 70, 5),
    }),
    (701, 1556, {6: (110, 65, 189, 11), 7: (33, 65, 189, 11)}),
])
def test_reconciled_weapon_placeholders_preserve_exact_ids(snapshot, army_id, unit, expected):
    army = snapshot.armies[army_id]
    profiles = {p.option_id: p for p in army.profiles.values() if p.unit_id == unit and p.slots}
    assert set(profiles) == set(expected)
    assert all(tuple(w.id for w in profiles[opt].option_weapons) == ids
               for opt, ids in expected.items())
    assert all(not p.unresolved for p in profiles.values())
    assert army.units[unit].ava == (3 if army_id == 105 else 1)


@pytest.mark.parametrize("army_id,ava", [(601, 1), (605, 2)])
def test_sartroids_paid_options_and_autonomous_modes(snapshot, army_id, ava):
    army = snapshot.armies[army_id]
    index, _ = wire_index(army)
    for unit, options in ((1885, (1, 2, 3)), (1886, (1, 2))):
        assert army.units[unit].ava == ava
        paid = [p for p in army.profiles.values() if p.unit_id == unit and p.cyberplug]
        assert {p.option_id for p in paid} == set(options)
        for p in paid:
            assert p.base_id == 1 and not p.slots and not p.orders and not p.unresolved
            alternate, = p.alternate_profiles
            mode = army.profiles[alternate]
            assert mode.base_id == 2 and mode.name.endswith(" - AUTONOMOUS PROFILE")
            assert not mode.cyberplug and not mode.slots and not mode.points and not mode.orders
            assert not p.attached and p.statline.silhouette == mode.statline.silhouette == 5
            assert index[(unit, 1, p.option_id)] == (p.id,)


@pytest.mark.parametrize("army_id,controller_id", [
    (601, "601/507/1/1/6"), (605, "605/1884/1/1/1"),
])
def test_cyberplug_controller_costs_and_code_roundtrip(snapshot, army_id, controller_id):
    army = snapshot.armies[army_id]
    draft = new_draft(snapshot, army_id, include_defaults=False)
    controller = Trooper(id="controller", profile_id=controller_id, group=1)
    ranter = Trooper(id="r", profile_id=f"{army_id}/1885/1/1/1", group=1, parent_id=controller.id)
    puzzler = Trooper(id="p", profile_id=f"{army_id}/1886/1/1/1", group=1, parent_id=controller.id)
    result = preview(draft, Edit(expected_revision=0, put_troopers=(controller, ranter, puzzler)), snapshot)
    assert result.accepted, result.blockers
    assert result.analysis.points == army.profiles[controller_id].points + 18 + 13
    assert result.analysis.slots == 1
    assert result.analysis.groups[0].printed_regular == army.profiles[controller_id].orders.get("REGULAR", 0)
    assert len(requirements(result.proposed, snapshot)) == 3
    export = encode_army(result.proposed, snapshot)
    decoded = decode_army(export.code, snapshot)
    assert encode_army(decoded, snapshot).code == export.code
    assert Counter(purchased_groups(decoded, snapshot)[1]) == Counter(
        t.profile_id for t in (controller, ranter, puzzler))
    parent = next(t for t in decoded.troopers if t.profile_id == controller_id)
    assert all(t.parent_id == parent.id for t in decoded.troopers if t.id != parent.id)

    def errors(troops):
        changed = draft.model_copy(update={"troopers": tuple(troops)})
        return {d.code for d in analyze(changed, snapshot).diagnostics if d.severity == "error"}

    assert "attachment-controller" in errors((ranter,))
    assert "attachment-controller" in errors((controller, ranter.model_copy(update={"group": 2})))
    ordinary = next(p for p in army.profiles.values()
                    if p.slots and not p.has("Cyberplug") and not p.attached)
    assert "cyberplug-controller" in errors((controller.model_copy(update={"profile_id": ordinary.id}), ranter))
    assert "cyberplug-quantity" in errors((controller, ranter, puzzler, ranter.model_copy(update={"id": "r2"})))
    duplicate = ranter.model_copy(update={"id": "r2"})
    if army_id == 601:
        assert "ava" in errors((controller, ranter, duplicate))
    alternate = ranter.model_copy(update={"profile_id": army.profiles[ranter.profile_id].alternate_profiles[0]})
    assert "attachment-profile" in errors((controller, alternate))


def test_frrm_independent_ava_policy_retains_unverified_source_relation(snapshot):
    army = snapshot.armies[303]
    assert [army.units[uid].ava for uid in (257, 1524, 256)] == [2, 2, 2]
    warning, = [d for d in snapshot.issues if d.code == "grouped-roster-relation"
                and d.source in army.sources and set(d.entities) == {"257", "1524", "256"}]
    assert warning.severity == "unverified"
    draft = new_draft(snapshot, 303, include_defaults=False)
    mul, kuryer, dozer = ("303/257/1/2/1", "303/1524/1/1/1", "303/256/1/1/1")

    def errors(ids):
        troops = tuple(Trooper(id=f"p{i}", profile_id=p, group=1) for i, p in enumerate(ids))
        return [d for d in analyze(draft.model_copy(update={"troopers": troops}), snapshot).diagnostics
                if d.severity == "error"]

    assert not errors([mul, mul, kuryer, kuryer])
    assert not errors([mul, mul, kuryer, kuryer, dozer, dozer])
    for p, uid in ((mul, "257"), (kuryer, "1524"), (dozer, "256")):
        assert any(d.code == "ava" and uid in d.entities for d in errors([p, p, p]))


def test_konstantinos_project_restriction_and_native_anchors(snapshot):
    army = snapshot.armies[103]
    konstantinos = army.profiles["103/47/1/1/1"]
    assert konstantinos.fto
    for family_id in ("ft-mo-01", "ft-mo-02", "ft-mo-03"):
        family = army.teams[family_id]
        row = next(r for r in family.members if r.minimum or r.required_choice)
        native = next(p for p in army.profiles.values() if p.unit_id == row.unit_id and p.slots
                      and (not row.fto_only or p.fto)
                      and (not row.allowed_profiles or p.id in row.allowed_profiles)
                      and not p.has("Combat Jump") and not p.has("Parachutist")
                      and not any(a.kind == "peripheral" for a in p.attached))
        team = Fireteam(id="team", family_id=family_id, formation="duo", member_ids=("native", "k"))
        errors = []
        determine_team(team, army, {"native": native, "k": konstantinos}, {"native": 1, "k": 1},
                       set(), lambda code, severity, *_: errors.append((code, severity)))
        assert errors == ([("crusade-konstantinos", "error")] if family_id == "ft-mo-03" else [])


def test_ariadna_shadowcrow_solo_cannot_join_either_family(snapshot):
    army = snapshot.armies[301]
    solo = army.profiles["301/1942/1/1/4"]
    for family_id, family in army.teams.items():
        row = next(r for r in family.wildcards if r.unit_id == 1942)
        assert row.fto_only and row.maximum == 1
        native = next(p for p in army.profiles.values() if p.unit_id == family.members[0].unit_id
                      and p.slots and not p.has("Parachutist") and not p.has("Combat Jump"))
        team = Fireteam(id="team", family_id=family_id, formation="duo", member_ids=("native", "s"))
        errors = []
        determine_team(team, army, {"native": native, "s": solo}, {"native": 1, "s": 1},
                       set(), lambda code, *_: errors.append(code))
        assert "team-member" in errors
