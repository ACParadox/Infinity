"""M7E: optional opponent-specific evaluation on the pinned rules snapshot.

An Army code describes purchased profiles, not Fireteams, positions or play.
Preset threats are explicitly fictional. No inferred hidden information.
"""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

from pydantic import Field

from .army_code import decode_army
from .combat import Combatant, Weapon, duel, profile_combatant, profile_weapons, range_mod, weapon_catalog
from .models import Record
from .order_economy import available_resources, providers

MODEL_VERSION = "m7e-v1"
Preset = Literal["armour","evasion","long-range","close-pressure","hacking","balanced"]
ASSUMPTIONS = (
    "Opponent Army codes are locally decoded purchased profiles only. Fireteams, deployment, terrain, private information and actual tactics are unknown; opponents are modeled at Fireteam level zero.",
    "Preset enemies are fictional archetypes, not predictions of a faction's roster.",
    "At most four distinct supported enemy threat profiles are sampled, retaining their exact purchased quantities and indicating excluded profiles. Both sides are in Partial Cover when permitted.",
    "For each sampled opponent, compare best own rolled weapon mode against its least favorable supported counter-mode at the selected distance. Active and reactive exchanges are separate, not a sequence.",
    "Technical counters are capability evidence, not simulated hacking, template, Smoke, camouflage discovery, melee or E/M outcomes. Unsupported weapons and modifiers remain unmodeled.",
    "Active matchup credit is scaled by each route’s individual eligible Order ceiling (saturates at three). This is not a joint allocation; M7B retains the shared resource ledger.",
    "Matchup utility is bounded and heuristic; not a win probability. Generic mission, resilience, collection, lock and legality checks remain independent.",
)


class OpponentSpec(Record):
    preset: Preset = "balanced"
    army_code: str | None = Field(default=None,max_length=16000)
    distance: int = Field(default=24,ge=1,le=96)
    active_fraction: float = Field(default=.75,ge=0,le=1,allow_inf_nan=False)


@dataclass(frozen=True)
class Threat:
    id: str
    name: str
    combatant: Combatant
    weapons: tuple[Weapon,...]
    quantity: int = 1
    notes: tuple[str,...] = ()


@dataclass(frozen=True)
class Context:
    name: str
    source: str
    distance: int
    active_fraction: float
    threats: tuple[Threat,...]
    pressures: tuple[str,...]
    warnings: tuple[str,...]


def mode(name):
    return next(w for w in weapon_catalog() if w.name==name)


def presets():
    return {
        "armour": ((Threat("armour","Heavy armour",Combatant(14,6,6,3),(mode("Heavy Machine Gun"),)),),("armour",)),
        "evasion": ((Threat("evasion","Evasive sniper",Combatant(12,2,3,1,mimetism=6),(mode("MULTI Sniper Rifle (Anti-materiel Mode)"),)),),("evasion","concealment")),
        "long-range": ((Threat("sniper","Long-range defender",Combatant(13,3,3,2),(mode("MULTI Sniper Rifle (Anti-materiel Mode)"),)),),("long-range",)),
        "close-pressure": ((Threat("close","Close-range attacker",Combatant(13,3,3,2),(mode("Combi Rifle"),)),),("close-pressure",)),
        "hacking": ((Threat("hacking","Armed technical specialist",Combatant(12,2,6,1),(mode("Combi Rifle"),)),),("hacking",)),
        "balanced": ((Threat("light","Light infantry",Combatant(12,1,0,1),(mode("Combi Rifle"),)),
            Threat("armour","Heavy armour",Combatant(14,6,6,3),(mode("Heavy Machine Gun"),)),
            Threat("evasion","Evasive sniper",Combatant(12,2,3,1,mimetism=6),(mode("MULTI Sniper Rifle (Anti-materiel Mode)"),))),("armour","evasion")),
    }


def resolve_opponent(spec, snapshot):
    if spec is None:
        return None
    if spec.army_code is None:
        threats,pressures=presets()[spec.preset]
        return Context(spec.preset.replace("-"," ").title(),"fictional preset",spec.distance,spec.active_fraction,threats,pressures,())
    draft=decode_army(spec.army_code,snapshot)
    army=snapshot.armies[draft.army_id]
    quantities=Counter(t.profile_id for t in draft.troopers)
    threats=[]
    pressures=set()
    unsupported=[]
    for id_,quantity in sorted(quantities.items()):
        p=army.profiles[id_]
        names={i.name or "" for i in (*p.skills,*p.base_equipment,*p.option_equipment,*p.base_weapons,*p.option_weapons)}
        shooter,warnings=profile_combatant(p)
        weapons,missing=profile_weapons(p)
        if shooter.arm>=4 or shooter.wounds>=3:
            pressures.add("armour")
        if shooter.mimetism:
            pressures.add("evasion")
        if names & {"Camouflage","Hidden Deployment","Impersonation"}:
            pressures.add("concealment")
        if any("Hacking Device" in name or name=="Hacker" for name in names):
            pressures.add("hacking")
        if names & {"Infiltration","Forward Deployment","Combat Jump","Parachutist","Impersonation"}:
            pressures.add("close-pressure")
        if any(range_mod(w,32) is not None and range_mod(w,32)>=0 for w in weapons):
            pressures.add("long-range")
        if not weapons or not shooter.bs or p.unresolved:
            unsupported.append(f"{p.name} ({id_}) ×{quantity}")
            continue
        threats.append((Threat(id_,p.name,shooter,weapons,quantity,tuple((*warnings,*missing))),p.points))
    # Choose distinct representatives of armour, evasion, range, and
    # remaining high-cost threats; quantity does not duplicate a sample.
    selected=[]
    for key in (
        lambda x:(x[0].combatant.arm+2*x[0].combatant.wounds,x[1],x[0].id),
        lambda x:(x[0].combatant.mimetism,x[1],x[0].id),
        lambda x:(max((range_mod(w,spec.distance) if range_mod(w,spec.distance) is not None else -20 for w in x[0].weapons)),x[0].combatant.bs,x[1],x[0].id),
        lambda x:(x[1],x[0].quantity,x[0].id),
    ):
        remaining=[x for x in threats if x[0] not in selected]
        if remaining:
            selected.append(max(remaining,key=key)[0])
    if not selected:
        raise ValueError("Opponent roster has no supported rolled shooting profiles; use an explicit fictional threat preset.")
    warnings=[]
    if unsupported:
        warnings.append("Unsupported shooting profiles: "+", ".join(unsupported))
    omitted=[f"{t.name} ({t.id}) ×{t.quantity}" for t,_ in threats if t not in selected]
    if omitted:
        warnings.append("Supported but not sampled: "+", ".join(omitted))
    if army.verification!="current":
        warnings.append("Opponent roster snapshot coverage is provisional.")
    return Context(army.name+" — "+(draft.name or "Army roster"),"locally decoded Army code",spec.distance,
                   spec.active_fraction,tuple(selected),tuple(sorted(pressures)),tuple(warnings))


def exchange_value(row):
    return max(-1.,min(1.,row.wound+.4*row.neutralize-.65*row.incoming_neutralize-.2*row.incoming_wound))


@lru_cache(maxsize=32768)
def robust_exchange(shooter,weapons,target,counters,distance,active):
    """Conservative minimax across supported modes; no hidden state search."""
    viable=tuple(w for w in weapons if range_mod(w,distance) is not None)
    if not viable:
        return None
    opposing=tuple(w for w in counters if range_mod(w,distance) is not None) or counters[:1]
    def worst(w):
        return min((duel(shooter,w,target,c,distance,active) for c in opposing),
                   key=lambda d:(exchange_value(d),d.wound,d.weapon,d.opponent_weapon))
    return max((worst(w) for w in viable),key=lambda d:(exchange_value(d),d.wound,d.weapon))


class CounterRoute(Record):
    trooper_id: str
    name: str
    domain: str
    group: int
    weapon: str
    opponent_weapon: str
    utility: float
    available_orders: int | None = None
    funded_utility: float
    wound: float
    incoming_wound: float
    neutralize: float
    expected_orders: float | None
    unmodelled: tuple[str,...] = ()


class ThreatResult(Record):
    id: str
    name: str
    quantity: int
    bs: int
    arm: int
    bts: int
    wounds: int
    mimetism: int
    active: CounterRoute | None
    backup: CounterRoute | None
    reactive: CounterRoute | None
    notes: tuple[str,...]
    score: float


class ToolCoverage(Record):
    pressure: str
    tools: tuple[str,...]
    domains: int
    conditional: bool = False


class OpponentReport(Record):
    model_version: str = MODEL_VERSION
    name: str
    source: str
    distance: int
    active_fraction: float
    score: float
    threats: tuple[ThreatResult,...]
    counters: tuple[ToolCoverage,...]
    warnings: tuple[str,...]
    assumptions: tuple[str,...] = ASSUMPTIONS


PRESSURE_TOOLS={
    "armour":("anti_heavy","em","hackers"),
    "evasion":("msv1","msv2","msv3"),
    "concealment":("sensor","intrusion_detection"),
    "hacking":("firewall","hackers","projection","em"),
    "long-range":("long","smoke","eclipse","white_noise"),
    "close-pressure":("midfield","deployables","close_defense","dz_defense"),
}


def opponent_report(draft,snapshot,assessment,context):
    if context is None:
        return None
    army=snapshot.armies[draft.army_id]
    troop={t.id:t for t in draft.troopers}
    levels={k:t.level for t in assessment.teams if t.level and not t.disruption for k in t.survivors}
    attacks={p.trooper_id:p for p in providers(assessment,"attack_routes")}
    defenders={p.trooper_id:p for p in (*providers(assessment,"dedicated_aro"),*attacks.values())}
    fighters={}
    for k,p in {**attacks,**defenders}.items():
        profile=army.profiles[troop[k].profile_id]
        shooter,warnings=profile_combatant(profile,levels.get(k,0))
        weapons,missing=profile_weapons(profile)
        if weapons and shooter.bs:
            fighters[k]=(p,shooter,weapons,tuple((*warnings,*missing)))
    resources=available_resources(draft,snapshot,assessment)
    def order_access(k,p):
        # Individual ceiling only, not a joint allocation. Shared resources
        # remain governed by the M7B Order ledger.
        return sum(r.quantity for r in resources if not r.excluded and
                   ((r.kind=="regular" and r.group==p.group) or
                    (r.kind!="regular" and k in r.recipients)))
    rows=[]
    warnings=list(context.warnings)
    for t in context.threats:
        def routes(eligible,active):
            found=[]
            for k in eligible:
                if k not in fighters:
                    continue
                p,s,w,gaps=fighters[k]
                d=robust_exchange(s,w,t.combatant,t.weapons,context.distance,active)
                if d is not None:
                    access=order_access(k,p) if active else None
                    raw=exchange_value(d)
                    funded=max(0.,raw)*(min(1.,access/3) if access is not None else 1.)
                    found.append(CounterRoute(trooper_id=k,name=p.name,domain=p.domain,group=p.group,
                        weapon=d.weapon,opponent_weapon=d.opponent_weapon,utility=round(raw,5),available_orders=access,funded_utility=round(funded,5),
                        wound=d.wound,incoming_wound=d.incoming_wound,neutralize=d.neutralize,
                        expected_orders=d.expected_orders,unmodelled=gaps))
            return sorted(found,key=lambda r:(-r.funded_utility,-r.utility,-r.wound,r.incoming_wound,r.trooper_id))
        active=routes(attacks,True)
        reactive=routes(defenders,False)
        lead=active[0] if active else None
        backup=next((r for r in active if lead and r.domain!=lead.domain),None)
        aro=reactive[0] if reactive else None
        # Missing routes score zero, not an invented losing duel. Negative
        # exchanges are shown; zero is preferable to choosing a bad fight.
        act=.7*(lead.funded_utility if lead else 0)+.3*(backup.funded_utility if backup else 0)
        react=aro.funded_utility if aro else 0.
        score=context.active_fraction*act+(1-context.active_fraction)*react
        if not lead or lead.funded_utility<=0:
            warnings.append(f"No positive Order-supported modeled active exchange against {t.name} ({t.id}) at {context.distance} inches.")
        if not backup:
            warnings.append(f"No independent modeled backup against {t.name} ({t.id}).")
        rows.append(ThreatResult(id=t.id,name=t.name,quantity=t.quantity,bs=t.combatant.bs,arm=t.combatant.arm,
            bts=t.combatant.bts,wounds=t.combatant.wounds,mimetism=t.combatant.mimetism,
            active=lead,backup=backup,reactive=aro,notes=t.notes,score=round(score,5)))
    counters=[]
    for pressure in context.pressures:
        features=PRESSURE_TOOLS[pressure]
        available={p.domain for feature in features for p in providers(assessment,feature)}
        tools=tuple(feature for feature in features if providers(assessment,feature))
        counters.append(ToolCoverage(pressure=pressure,tools=tools,domains=len(available)))
        if not tools:
            warnings.append(f"No usable capability evidence for {pressure} counter tools.")
    # Weight sampled profiles by a capped purchased multiplicity; no fake
    # exact coverage of omitted opponent units. Technical credit is capped.
    shot=sum(r.score*min(3,r.quantity) for r in rows)/max(1,sum(min(3,r.quantity) for r in rows))
    tech=sum(min(2,r.domains)/2 for r in counters)/max(1,len(counters))
    return OpponentReport(name=context.name,source=context.source,distance=context.distance,active_fraction=context.active_fraction,
        score=round(20*shot+4*tech,3),threats=tuple(rows),counters=tuple(counters),
        warnings=tuple(dict.fromkeys(warnings)))


def profile_bias(profile,context):
    """Cheap bounded refill proposal bias; final scores use robust duels."""
    if context is None or profile.unresolved:
        return 0.
    shooter,_=profile_combatant(profile)
    weapons,_=profile_weapons(profile)
    names={i.name or "" for i in (*profile.skills,*profile.base_equipment,*profile.option_equipment,*profile.base_weapons,*profile.option_weapons)}
    score=0.
    if "armour" in context.pressures and any("AP" in w.ammo or w.save=="ARM=0" for w in weapons):
        score+=3
    if "evasion" in context.pressures and shooter.msv:
        score+=min(3,shooter.msv*1.5)
    if "concealment" in context.pressures and names & {"Sensor","Biometric Visor","Sixth Sense"}:
        score+=2
    if "hacking" in context.pressures and any("Firewall" in n or "Hacking Device" in n for n in names):
        score+=2
    if "close-pressure" in context.pressures and names & {"Minelayer","AP Mine","E/M Mine","Chain Rifle","Boarding Shotgun"}:
        score+=2
    if any((m:=range_mod(w,context.distance)) is not None and m>0 and w.burst>=3 for w in weapons):
        score+=2
    return min(8.,score)
