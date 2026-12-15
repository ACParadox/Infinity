"""M7A: deterministic single-target N5 shooting estimates.

Sources: committed Weapon Chart, Rolls, Face to Face Rolls, Saving Roll,
Combined Saving Roll and Fireteam Bonuses. No random sampling or live API.
Unmodelled rules are not treated as verified combat outcomes.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from math import comb
from pathlib import Path
import json

from .models import Record

DATA = Path(__file__).resolve().parents[1] / "data/combat-weapons.json"
MODEL_VERSION = "m7a-v1"
LIMITATIONS = (
    "Single-target rolled BS attacks with mutual line of fire; default both in Partial Cover. Interactive report can change range and cover.",
    "Fixed range and opponents; no movement, smoke, Surprise Attack, hacking, templates against additional targets, Disposable depletion or deployment effects.",
    "Shock, NWI, Dogged, Immunity, regeneration, alternate forms, Nanoscreen and Frenzy state changes are not simulated; neutralization means printed VITA/STR exhausted.",
    "Expected Orders assume the same engagement can be repeated, ignoring retaliation, movement, healing and state changes. Not a match-win estimate.",
    "Unknown weapon modes and unrecognized modifier parameters are excluded or reported; estimates can understate or overstate actual profiles.",
    "Utility weights and three fictional matchup archetypes are initial heuristic choices, not tournament-calibrated ratings.",
)
ALIASES = {"hmg": "heavy machine gun", "ap hmg": "ap heavy machine gun",
           "multi hmg": "multi heavy machine gun", "spitfire multi": "multi spitfire",
           "hrmc": "hyper-rapid magnetic cannon", "smg": "submachine gun",
           "ap smg": "ap submachine gun"}


@dataclass(frozen=True)
class Weapon:
    name: str
    weapon: str
    ranges: tuple
    ps: int
    burst: int
    ammo: str
    save: str
    saves: int
    traits: str
    extra_burst: int = 0
    extra_sd: int = 0
    ps_mod: int = 0


@lru_cache(maxsize=1)
def weapon_catalog():
    rows = json.loads(DATA.read_text(encoding="utf-8"))["modes"]
    return tuple(Weapon(**{**r, "ranges": tuple(r["ranges"])}) for r in rows)


def normalized(name):
    n = " ".join((name or "").casefold().split())
    return ALIASES.get(n, n)


@dataclass(frozen=True)
class Combatant:
    bs: int
    arm: int
    bts: int
    wounds: int
    mimetism: int = 0
    msv: int = 0
    marksmanship: bool = False
    cover: bool = True
    level: int = 0
    burst_mod: int = 0
    special_dice: int = 0
    sr_mod: int = 0
    enemy_mod: int = 0
    total_reaction: bool = False
    neurocinetics: bool = False
    xvisor: bool = False
    limited_cover: bool = False
    no_cover: bool = False


def profile_combatant(profile, level=0):
    items = (*profile.skills, *profile.base_equipment, *profile.option_equipment)
    names = {normalized(i.name) for i in items}
    # Archived numeric extras verified in the repository's pinned-profile
    # audits: 6=-3, 7=-6, 8=+1B, 308=+1SD, 305=SR-1.
    mim, burst, sd, sr, enemy = 0, 0, 0, 0, 0
    warnings = []
    for item in items:
        name = normalized(item.name)
        if name.startswith("mimetism"):
            if 7 in item.parameters or "-6" in name:
                mim = max(mim, 6)
            elif 6 in item.parameters or "-3" in name:
                mim = max(mim, 3)
            else:
                warnings.append("Unresolved Mimetism parameter")
        elif name == "bs attack" or name.startswith("bs attack ("):
            params = set(item.parameters)
            burst = max(burst, int(8 in params or "+1b" in name))
            sd = max(sd, int(308 in params or "+1sd" in name.replace(" ", "")))
            sr = min(sr, -int(305 in params or "sr-1" in name))
            enemy = min(enemy, -3 if 6 in params or "(-3)" in name else 0)
            unknown = params - {6, 8, 308, 305}
            if unknown:
                warnings.append(f"Unsupported BS Attack extras: {sorted(unknown)}")
    msv = max((n for n in (1, 2, 3) if f"multispectral visor l{n}" in names), default=0)
    stat = profile.statline
    return Combatant(stat.bs, stat.arm, stat.bts, max(1, stat.wounds), mim, msv,
        "marksmanship" in names, True, level, burst, sd, sr, enemy,
        "total reaction" in names, "neurocinetics" in names, bool({"x-visor", "x visor"} & names),
        "limited cover" in names, "no cover" in names), tuple(dict.fromkeys(warnings))


@lru_cache(maxsize=512)
def modes_for(name):
    return tuple(w for w in weapon_catalog() if normalized(w.weapon) == name or normalized(w.name) == name)


def profile_weapons(profile):
    weapons = []
    missing = []
    for item in (*profile.base_weapons, *profile.option_weapons):
        name = normalized(item.name)
        matches = modes_for(name)
        if not matches:
            if item.name:
                missing.append(item.name)
            continue
        # Only independently verified modifiers are applied. Unknown extras
        # are exposed rather than interpreted as raw numeric values.
        if set(item.parameters) - {8, 308, 303}:
            missing.append(f"{item.name} (unmodelled extras {item.parameters})")
        weapons.extend(replace(w, extra_burst=int(8 in item.parameters),
                               extra_sd=int(308 in item.parameters),
                               ps_mod=6-w.ps if 303 in item.parameters else 0) for w in matches)
    return tuple(dict.fromkeys(weapons)), tuple(dict.fromkeys(missing))


def range_mod(weapon, distance):
    return next((mod for limit, mod in zip((8, 16, 24, 32, 40, 48, 96), weapon.ranges)
                 if distance <= limit), None) if distance > 0 else None


def shooting_values(shooter, target, weapon, distance, active, opposed=True):
    mod = range_mod(weapon, distance)
    if mod is None:
        return 0, 0, 0
    if shooter.xvisor and mod < 0:
        mod = min(0, mod + 3)
    mim = 0 if shooter.msv >= 2 else max(0, target.mimetism - (3 if shooter.msv == 1 else 0))
    # Marksmanship ignores the BS MOD for cover, not the saving-roll bonus.
    cover = 3 if target.cover and not (shooter.marksmanship or target.limited_cover or target.no_cover) else 0
    sv = shooter.bs + max(-12, min(12, mod - mim - cover + (target.enemy_mod if opposed else 0) + int(shooter.level >= 4)))
    full = active and not shooter.neurocinetics or not active and (shooter.total_reaction or shooter.neurocinetics)
    burst = min(6, weapon.burst + shooter.burst_mod + weapon.extra_burst) if full else 1
    sd = shooter.special_dice + weapon.extra_sd + int(shooter.level >= 2)
    return max(0, sv), burst, sd


@lru_cache(maxsize=128)
def faces(sv):
    """Normal success face values and critical face count; SV >20 supported."""
    if sv <= 0:
        return (), 0
    crit = {sv} if sv <= 20 else {20, *range(1, min(20, sv-20)+1)}
    normal = tuple(n for n in range(1, min(20, sv)+1) if n not in crit)
    return normal, len(crit)


@lru_cache(maxsize=8192)
def enemy_maxima(sv, burst, sd):
    """Unconditional mass of enemy maximum normal success, with no critical.
    The missing mass is enemy critical outcomes. Keeping the best dice is
    dominant in this single-target model; SD never increases retained Burst.
    """
    if burst <= 0 or sv <= 0:
        return ((0, 1.),)
    normal, crit = faces(sv)
    n = burst + sd
    fail = 20-len(normal)-crit
    previous = 0.
    out = []
    for threshold in (0, *normal):
        cdf = ((fail + sum(v <= threshold for v in normal))/20)**n
        out.append((threshold, cdf-previous))
        previous = cdf
    return tuple(out)


@lru_cache(maxsize=32768)
def hit_distribution(sv, burst, sd, enemy_sv, enemy_burst, enemy_sd):
    """Return (normal hits, critical hits, probability), including zero.
    All successes at or below enemy's best normal result cancel; critical
    ties cancel everything. A critical and higher normal successes can coexist.
    """
    if burst <= 0 or sv <= 0:
        return ((0, 0, 1.),)
    normal, critical = faces(sv)
    n = burst + sd
    counts = {}
    maxima = enemy_maxima(enemy_sv, enemy_burst, enemy_sd)
    counts[0, 0] = max(0., 1-sum(p for _, p in maxima))
    pc = critical/20
    for threshold, weight in maxima:
        ph = sum(v > threshold for v in normal)/20
        po = max(0.,1-pc-ph)
        for c in range(n+1):
            for h in range(n-c+1):
                probability = weight*comb(n,c)*comb(n-c,h)*pc**c*ph**h*po**(n-c-h)
                kept_c = min(burst,c)
                kept_h = min(burst-kept_c,h)
                key = kept_h, kept_c
                counts[key] = counts.get(key,0.) + probability
    return tuple((h,c,p) for (h,c),p in sorted(counts.items()) if p > 1e-15)


def failure_probability(ps, armor, cover, sr_mod=0):
    return 1-max(0,min(20,ps+armor+(3 if cover else 0)+sr_mod))/20


def saving_probabilities(weapon, shooter, target):
    attr = weapon.save
    ps = weapon.ps + weapon.ps_mod
    if attr == "ARM and BTS":
        attrs = [target.arm,target.bts]
    else:
        base = target.bts if attr.startswith("BTS") else target.arm
        if attr.endswith("/2"):
            base = (base+1)//2
        elif attr.endswith("=0"):
            base = 0
        attrs = [base]*weapon.saves
    chances = tuple(failure_probability(ps, armor, target.cover and not target.no_cover, shooter.sr_mod) for armor in attrs)
    # Combined ARM+BTS critical adds one ARM save; other ammo adds one
    # additional save against the usual attribute (not another whole hit).
    return chances, chances[0]


def convolve_save(dist, failure, damage):
    result = [0.]*(len(dist)+damage)
    for i,p in enumerate(dist):
        result[i] += p*(1-failure)
        result[i+damage] += p*failure
    return result


@lru_cache(maxsize=65536)
def wound_distribution(hits, chances, extra, damage):
    total = [0.]
    for h,c,p in hits:
        dist = [1.]
        for failure in chances*(h+c):
            dist = convolve_save(dist,failure,damage)
        # T2's extra critical save inflicts only one wound.
        for _ in range(c):
            dist = convolve_save(dist,extra,1)
        total += [0.] * max(0,len(dist)-len(total))
        for i,v in enumerate(dist):
            total[i] += p*v
    return tuple(total)


def orders_to_exhaust(dist, wounds):
    """Repeated identical attacks, retaliation ignored, target only loses wounds."""
    positive = sum(dist[1:])
    if positive <= 1e-12:
        return None
    expected = [0.]
    for remaining in range(1,wounds+1):
        expected.append((1+sum(p*expected[max(0,remaining-k)] for k,p in enumerate(dist) if k))/positive)
    return expected[-1]


class Duel(Record):
    weapon: str
    opponent_weapon: str
    ps: int
    ammo: str
    save_attribute: str
    saves_per_hit: int
    chart_range_mod: int | None
    distance: int
    active: bool
    success_value: int
    burst: int
    special_dice: int
    opponent_success_value: int
    opponent_burst: int
    opponent_special_dice: int
    hit: float
    wound: float
    neutralize: float
    incoming_wound: float
    incoming_neutralize: float
    expected_wounds: float
    expected_orders: float | None


@lru_cache(maxsize=32768)
def duel(shooter, weapon, target, counter, distance, active=True):
    sv,b,sd = shooting_values(shooter,target,weapon,distance,active,range_mod(counter,distance) is not None)
    ev,eb,es = shooting_values(target,shooter,counter,distance,not active,range_mod(weapon,distance) is not None)
    hits = hit_distribution(sv,b,sd,ev,eb,es)
    enemy = hit_distribution(ev,eb,es,sv,b,sd)
    saves, extra = saving_probabilities(weapon,shooter,target)
    other, other_extra = saving_probabilities(counter,target,shooter)
    dist = wound_distribution(hits,saves,extra,2 if "T2" in weapon.ammo else 1)
    incoming = wound_distribution(enemy,other,other_extra,2 if "T2" in counter.ammo else 1)
    orders = orders_to_exhaust(dist,target.wounds)
    return Duel(weapon=weapon.name, opponent_weapon=counter.name,ps=weapon.ps+weapon.ps_mod,
        ammo=weapon.ammo,save_attribute=weapon.save,saves_per_hit=weapon.saves,
        chart_range_mod=range_mod(weapon,distance),distance=distance,active=active,
        success_value=sv,burst=b,special_dice=sd,opponent_success_value=ev,opponent_burst=eb,opponent_special_dice=es,
        hit=round(sum(p for h,c,p in hits if h+c),6),wound=round(sum(dist[1:]),6),
        neutralize=round(sum(dist[target.wounds:]),6),incoming_wound=round(sum(incoming[1:]),6),
        incoming_neutralize=round(sum(incoming[shooter.wounds:]),6),
        expected_wounds=round(sum(i*p for i,p in enumerate(dist)),6),
        expected_orders=round(orders,3) if orders is not None else None)


# Explicit, fictional benchmark archetypes, not asserted unit profiles.
TARGETS = (
    ("Light infantry", Combatant(12,1,0,1), "Combi Rifle", 12),
    ("Evasive sniper", Combatant(12,2,3,1,mimetism=6), "MULTI Sniper Rifle (Anti-materiel Mode)", 30),
    ("Heavy armour", Combatant(14,6,6,3), "Heavy Machine Gun", 20),
)


def utility(row):
    # Reward actual wound conversion and survival, not simply FtF wins.
    return max(0., row.wound + .5*row.neutralize + .15*min(3,row.expected_wounds)
               - .65*row.incoming_neutralize - .2*row.incoming_wound)


def mode_priority(row):
    return (utility(row), row.wound, row.neutralize, -row.incoming_wound, row.burst)


class Matchup(Record):
    target: str
    target_bs: int
    target_arm: int
    target_bts: int
    target_wounds: int
    target_mimetism: int
    active: Duel
    reactive: Duel


class ModeSummary(Record):
    name: str
    ranges: tuple[int | None,...]
    ps: int
    ammo: str
    save_attribute: str
    saves_per_hit: int
    printed_burst: int


class Gunfighter(Record):
    trooper_id: str
    profile_id: str
    name: str
    group: int
    domain: str
    fireteam_level: int
    bs: int
    arm: int
    bts: int
    wounds: int
    mimetism: int
    msv: int
    points: int
    package_points: int
    active_score: float
    reactive_score: float
    solo_active_score: float
    efficiency: float
    matchups: tuple[Matchup,...]
    modes: tuple[ModeSummary,...]
    unmodelled: tuple[str,...]


@lru_cache(maxsize=8192)
def evaluate(shooter, weapons, distance_override=None, opponent_cover=True):
    catalog = {w.name:w for w in weapon_catalog()}
    rows = []
    for label,target,weapon_name,distance in TARGETS:
        distance = distance_override if distance_override is not None else distance
        target = replace(target,cover=opponent_cover)
        counter = catalog[weapon_name]
        act = max((duel(shooter,w,target,counter,distance,True) for w in weapons),key=mode_priority)
        aro = max((duel(shooter,w,target,counter,distance,False) for w in weapons),key=mode_priority)
        rows.append(Matchup(target=label,target_bs=target.bs,target_arm=target.arm,target_bts=target.bts,
                            target_wounds=target.wounds,target_mimetism=target.mimetism,active=act,reactive=aro))
    return (round(sum(utility(r.active) for r in rows)/len(rows),4),
            round(sum(utility(r.reactive) for r in rows)/len(rows),4),tuple(rows))


class CombatReport(Record):
    model_version: str = MODEL_VERSION
    fighters: tuple[Gunfighter,...]
    primary: str | None
    secondary: str | None
    score: float
    unsupported_attackers: tuple[str,...]
    limitations: tuple[str,...] = LIMITATIONS


def combat_report(draft, snapshot, assessment, *, all_profiles=False, distance=None, cover=True, opponent_cover=True):
    army = snapshot.armies[draft.army_id]
    attack = next((c for c in assessment.coverage if c.id=="attack_routes"),None)
    active_providers = {p.trooper_id:p for p in attack.providers if p.availability=="usable"} if attack else {}
    aro = next((c for c in assessment.coverage if c.id=="dedicated_aro"),None)
    aro_ids = {p.trooper_id for p in aro.providers if p.availability=="usable"} if aro else set()
    teams = {member:t for t in assessment.teams if t.level for member in t.survivors}
    fighters, unsupported = [], []
    for troop in draft.troopers:
        p = army.profiles.get(troop.profile_id)
        if p is None or not p.slots or p.unresolved or not p.statline.bs:
            continue
        if not all_profiles and troop.id not in active_providers and troop.id not in aro_ids:
            continue
        weapons, missing = profile_weapons(p)
        if not weapons:
            if troop.id in active_providers:
                unsupported.append(troop.id)
            continue
        team = teams.get(troop.id)
        level = team.level if team else 0
        shooter, warnings = profile_combatant(p,level)
        shooter = replace(shooter,cover=cover)
        active,reactive,rows = evaluate(shooter,weapons,distance,opponent_cover)
        solo = evaluate(replace(shooter,level=0),weapons,distance,opponent_cover)[0] if level else active
        domain = active_providers[troop.id].domain if troop.id in active_providers else (team.id if team else troop.id)
        cost = team.points if team else p.points
        fighters.append(Gunfighter(trooper_id=troop.id,profile_id=p.id,name=p.name,group=troop.group,
            domain=domain,fireteam_level=level,bs=shooter.bs,arm=shooter.arm,bts=shooter.bts,
            wounds=shooter.wounds,mimetism=shooter.mimetism,msv=shooter.msv,points=p.points,package_points=cost,
            active_score=active,reactive_score=reactive,solo_active_score=solo,
            efficiency=round(100*active/max(1,cost),3),matchups=rows if all_profiles else (),
            modes=tuple(ModeSummary(name=w.name,ranges=w.ranges,ps=w.ps+w.ps_mod,ammo=w.ammo,
                save_attribute=w.save,saves_per_hit=w.saves,printed_burst=w.burst) for w in weapons) if all_profiles else (),
            unmodelled=tuple(dict.fromkeys((*warnings,*missing)))))
    fighters.sort(key=lambda f:(-f.active_score,-f.efficiency,f.trooper_id))
    def package_value(f):
        # Keep raw effectiveness dominant; a modest bounded efficiency term
        # distinguishes comparable guns that consume very different budgets.
        return f.active_score + .125*min(1., .3*f.efficiency)
    eligible = sorted((f for f in fighters if f.trooper_id in active_providers and f.active_score > 0),
                      key=lambda f: (-package_value(f), -f.active_score, f.trooper_id))
    primary = eligible[0] if eligible else None
    secondary = next((f for f in eligible if primary and f.domain!=primary.domain),None)
    # Bounded supplement to the tactical heuristic; unknowns remain unknown.
    # It cannot replace protected capability, mission or collection rules.
    score = 0. if "attack_routes" in draft.intentional_omissions else (
        8*(package_value(primary) if primary else 0)+4*(package_value(secondary) if secondary else 0))
    if "dedicated_aro" not in draft.intentional_omissions:
        score += 3*max((f.reactive_score for f in fighters if f.trooper_id in aro_ids),default=0.)
    return CombatReport(fighters=tuple(fighters),primary=primary.trooper_id if primary else None,
        secondary=secondary.trooper_id if secondary else None,score=round(score,3),
        unsupported_attackers=tuple(unsupported))
