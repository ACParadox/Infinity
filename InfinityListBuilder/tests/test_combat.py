"""M7A independent dice oracle, rules fixtures and application integration."""
from collections import Counter
from dataclasses import replace
from itertools import product

import pytest
from fastapi.testclient import TestClient

from backend.advisor import Advisor
from backend.api import create_app
from backend.army_audit import representative
from backend.combat import (
    Combatant, combat_report, duel, faces, failure_probability, hit_distribution,
    orders_to_exhaust, profile_combatant, range_mod, saving_probabilities,
    shooting_values, weapon_catalog, wound_distribution,
)
from backend.rules import analyze


def weapon(name):
    return next(w for w in weapon_catalog() if w.name == name)


def brute_force(sv, burst, sd, ev, eb, es):
    # Enumerate raw physical dice independently, retain the best legal Burst,
    # then compare every success directly. No use of analytic CDF or binomial.
    def kept(values, target, count):
        if target <= 0:
            return []
        critical = {target} if target <= 20 else {20, *range(1, target-19)}
        successes = [(x in critical, x) for x in values if x <= target]
        return sorted(successes, reverse=True)[:count]

    out = Counter()
    n = 0
    for values in product(range(1,21), repeat=burst+sd+eb+es):
        a = kept(values[:burst+sd], sv, burst)
        b = kept(values[burst+sd:], ev, eb)
        if any(critical for critical,_ in b):
            hits = []
        else:
            hits = [(critical,value) for critical,value in a
                    if critical or all(value > other for _,other in b)]
        out[sum(not c for c,_ in hits),sum(c for c,_ in hits)] += 1
        n += 1
    return {k:v/n for k,v in out.items()}


@pytest.mark.parametrize("args", [(10,1,0,10,1,0),(12,2,1,9,1,0),
    (23,1,1,12,1,1),(0,1,0,14,1,0),(12,1,0,0,0,0)])
def test_exact_hit_distribution_against_physical_dice(args):
    actual = {(h,c):p for h,c,p in hit_distribution(*args)}
    expected = brute_force(*args)
    assert sum(actual.values()) == pytest.approx(1)
    assert actual == pytest.approx(expected)


def test_equal_b1_and_critical_ties():
    distribution = {(h,c):p for h,c,p in hit_distribution(10,1,0,10,1,0)}
    assert distribution[0,1] == pytest.approx(19/400)
    assert distribution[1,0] == pytest.approx(126/400)
    assert distribution[0,0] == pytest.approx(255/400)
    assert faces(23)[1] == 4


def test_special_dice_are_not_burst_and_fireteam_four_adds_bs():
    hmg = weapon("Heavy Machine Gun")
    a = Combatant(13,3,3,2)
    b = Combatant(12,1,0,1)
    assert shooting_values(a,b,hmg,24,True) == (13,4,0)
    assert shooting_values(replace(a,level=2),b,hmg,24,True) == (13,4,1)
    assert shooting_values(replace(a,level=4),b,hmg,24,True) == (14,4,1)
    assert shooting_values(replace(a,level=2),b,hmg,24,False) == (13,1,1)
    assert shooting_values(replace(a,neurocinetics=True,burst_mod=1),b,hmg,24,True)[1] == 1
    assert shooting_values(replace(a,neurocinetics=True,burst_mod=1),b,hmg,24,False)[1] == 5
    assert shooting_values(replace(a,total_reaction=True,burst_mod=1),b,hmg,24,False)[1] == 5
    assert shooting_values(replace(a,special_dice=1,level=2),b,hmg,24,True)[2] == 2


def test_msv_range_marksmanship_and_cover():
    hmg = weapon("Heavy Machine Gun")
    a = Combatant(13,3,3,2)
    b = Combatant(12,1,0,1,mimetism=6)
    assert range_mod(hmg,8) == -3
    assert range_mod(hmg,16) == 0
    assert range_mod(hmg,17) == 3
    assert range_mod(hmg,49) is None
    assert shooting_values(a,b,hmg,24,True)[0] == 7
    assert shooting_values(replace(a,msv=1),b,hmg,24,True)[0] == 10
    assert shooting_values(replace(a,msv=2),b,hmg,24,True)[0] == 13
    assert shooting_values(replace(a,msv=2,marksmanship=True),b,hmg,24,True)[0] == 16
    assert shooting_values(a,b,hmg,96,True) == (0,0,0)


def test_ps_arm_ap_combined_critical_and_t2():
    shooter = Combatant(13,3,3,2)
    target = Combatant(12,5,3,3)
    assert failure_probability(5,5,True) == pytest.approx(.35)
    ap = weapon("AP Heavy Machine Gun")
    assert saving_probabilities(ap,shooter,target)[0] == pytest.approx((.45,))
    assert saving_probabilities(ap,replace(shooter,sr_mod=-1),target)[0] == pytest.approx((.50,))
    # Marksmanship doesn't remove cover's SR bonus.
    assert saving_probabilities(ap,replace(shooter,marksmanship=True),target) == saving_probabilities(ap,shooter,target)
    plasma = weapon("Plasma Rifle (Hit Mode)")
    saves, extra = saving_probabilities(plasma,shooter,target)
    assert saves == pytest.approx((.3,.4))
    assert extra == pytest.approx(.3)
    assert wound_distribution(((0,1,1.),),(1.,),1.,2) == pytest.approx((0,0,0,1))
    assert wound_distribution(((0,1,1.),),(1.,1.),1.,1) == pytest.approx((0,0,0,1))
    assert orders_to_exhaust((.5,.5),3) == pytest.approx(6)
    assert orders_to_exhaust((1.,),1) is None


def test_duel_probabilities_and_link_gain():
    a = Combatant(13,3,3,2)
    b = Combatant(12,2,3,1)
    hmg = weapon("Heavy Machine Gun")
    sniper = weapon("MULTI Sniper Rifle (Anti-materiel Mode)")
    solo = duel(a,hmg,b,sniper,28,True)
    linked = duel(replace(a,level=2),hmg,b,sniper,28,True)
    assert linked.burst == solo.burst == 4
    assert linked.special_dice == 1
    assert linked.hit >= solo.hit
    assert linked.wound >= solo.wound
    assert linked.incoming_wound <= solo.incoming_wound
    assert 0 <= linked.neutralize <= linked.wound <= linked.hit <= 1


def test_report_uses_real_roster_and_preserves_source(snapshot):
    draft = representative(snapshot,107)
    before = draft.model_dump_json()
    advisor = Advisor(snapshot)
    assessment = advisor.baseline(draft)[1]
    report = combat_report(draft,snapshot,assessment,all_profiles=True)
    assert report.fighters
    assert report.score >= 0
    assert all(f.profile_id in snapshot.armies[107].profiles for f in report.fighters)
    if report.secondary:
        primary = next(f for f in report.fighters if f.trooper_id == report.primary)
        secondary = next(f for f in report.fighters if f.trooper_id == report.secondary)
        assert primary.domain != secondary.domain
    alternate = combat_report(draft,snapshot,assessment,all_profiles=True,distance=8,cover=False)
    assert all(m.active.distance == 8 and m.reactive.distance == 8 for f in alternate.fighters for m in f.matchups)
    assert draft.model_dump_json() == before


def test_combat_api_read_only(snapshot):
    draft = representative(snapshot,107)
    with TestClient(create_app(snapshot,":memory:")) as client:
        created = client.post("/lists/import",json={"format":"infinity-list-builder","version":1,"draft":draft.model_dump(mode="json")})
        assert created.status_code == 201, created.text
        row = created.json()
        route = "/lists/"+row["id"]
        result = client.get(route+"/combat",params={"distance":20,"cover":False})
        assert result.status_code == 200, result.text
        data = result.json()
        assert data["fighters"] and data["limitations"]
        assert all(m["active"]["distance"] == 20 for f in data["fighters"] for m in f["matchups"])
        assert client.get(route+"/combat",params={"distance":97}).status_code == 422
        assert client.get(route).json() == row


def test_limited_and_no_cover_keep_distinct_saving_mods():
    hmg = weapon("Heavy Machine Gun")
    a = Combatant(13,3,3,2)
    b = Combatant(12,1,0,1)
    limited = replace(b,limited_cover=True)
    none = replace(b,no_cover=True)
    assert shooting_values(a,limited,hmg,24,True)[0] == 16
    assert shooting_values(a,none,hmg,24,True)[0] == 16
    assert saving_probabilities(hmg,a,limited) == saving_probabilities(hmg,a,b)
    assert saving_probabilities(hmg,a,none)[0][0] > saving_probabilities(hmg,a,b)[0][0]


def test_weapon_modes_reproduce_repository_chart():
    from pathlib import Path
    chart = Path(__file__).resolve().parents[2] / "rules/4_Ammunition and Weaponry/Weapon_Chart.md"
    rows = {}
    for line in chart.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            cells = [x.strip() for x in line.split("|")[1:-1]]
            if len(cells) == 14:
                rows.setdefault(cells[0], []).append(cells)
    assert len(weapon_catalog()) == 63
    for mode in weapon_catalog():
        assert any(tuple(int(x) if x.lstrip("+-").isdigit() else None for x in row[1:8]) == mode.ranges
                   and row[8] == str(mode.ps) and row[9] == str(mode.burst)
                   and row[10] == mode.ammo and row[11] == mode.save
                   and (row[12] == str(mode.saves) or row[12] == "1 and 1" and mode.saves == 2)
                   for row in rows[mode.name]), mode.name


def test_karhu_feuerbach_uses_native_burst_and_fireteam_sd(snapshot):
    from backend.combat import profile_weapons
    army = snapshot.armies[101]
    profile = army.profiles["101/1485/1/1/3"]
    shooter, warnings = profile_combatant(profile,level=2)
    feuerbach = next(w for w in profile_weapons(profile)[0] if w.name=="Feuerbach (Burst Mode)")
    target = Combatant(12,3,3,2)
    sv, burst, sd = shooting_values(shooter,target,feuerbach,24,True)
    # Pinned Feuerbach (+1B): base B2 becomes B3; FT2 adds an extra
    # special die, but not a fourth retained hit.
    assert burst == 3
    assert sd >= 1
    assert feuerbach.ammo == "AP+DA"
    assert feuerbach.saves == 2
