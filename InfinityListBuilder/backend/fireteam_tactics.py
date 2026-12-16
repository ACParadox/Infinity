"""M7C: structural Fireteam value, without double-counting shooting or Orders.

The live rules assessment supplies membership and level. Structural value
replaces raw level/count rewards; gunfighter and Order contributions remain
separate. Detailed read-only counterfactuals are computed only on request.
"""
from .models import Record
from .combat import combat_report
from .order_economy import order_economy, providers

MODEL_VERSION = "m7c-v1"
ASSUMPTIONS = (
    "Three-member teams are the default tactical preference, not a legality requirement. Compact Duos can be efficient; four/five members require additional justification.",
    "A shared movement opportunity is not a free Order or additional attack. Movement compatibility uses printed MOV only; terrain, paths and deployment are not simulated.",
    "Attack and dedicated ARO roles come from usable curated or derived capability evidence. A static ARO and a forward attack plan can conflict, but this is a soft warning, not illegality.",
    "Costs of already purchased members are not automatically wasted by linking them. Package points and additional points relative to a chosen lead are shown separately.",
    "Casualty cases are hypothetical non-leader losses at Order Count; deliberate disruption keeps all bodies. No automatic reformation, Command Token spending or leader-loss sequence is assumed.",
    "Structural scores are heuristic and exclude the shooting and activation contributions already counted by M7A/M7B. A dual-role member alone is not a complementary escort.",
)


class Member(Record):
    id: str
    name: str
    profile_id: str
    points: int
    mov: tuple[int,int]
    roles: tuple[str,...]


class Factor(Record):
    name: str
    score: float
    reason: str


class TeamValue(Record):
    id: str
    name: str
    formation: str
    group: int
    level: int
    members: tuple[Member,...]
    points: int
    lead: str | None
    lead_points: int
    escort_points: int
    roles: tuple[str,...]
    factors: tuple[Factor,...]
    score: float
    warnings: tuple[str,...]
    linked_active: float | None = None
    solo_active: float | None = None
    funded_activations: int = 0
    demanded_activations: int = 0
    disruption: str | None = None


class TeamReport(Record):
    model_version: str = MODEL_VERSION
    score: float
    teams: tuple[TeamValue,...]
    warnings: tuple[str,...]
    assumptions: tuple[str,...] = ASSUMPTIONS


ROLE_FEATURES = {"attack":"attack_routes","aro":"dedicated_aro","specialist":"specialists",
                 "forward":"mobile_scoring","repair":"engineer","medical":"doctor",
                 "network":"projection","hacker":"hackers","order_support":"ft_master"}


def structural_factors(size, level, roles, movement, points, preferred=3, *, complementary=None):
    """Bounded extra organizational value, not a second combat score."""
    factors = []
    warnings = []
    def add(name,score,reason):
        if score:
            factors.append(Factor(name=name,score=score,reason=reason))
    attack = "attack" in roles
    aro = "aro" in roles
    scoring = "specialist" in roles
    forward = "forward" in roles
    support = bool({"repair","medical","network","hacker","order_support"} & roles)
    complementary = attack and (scoring or support) if complementary is None else complementary
    purposeful = attack or aro or scoring or support
    if purposeful and size >= 2:
        add("shared_activation",1.5 if level>=2 or complementary else .5,
            "Shared movement and complementary task access; no additional Order counted.")
    if complementary:
        add("complementary_roles",2,"Attack piece accompanied by mission or technical support.")
    if scoring and forward and not aro:
        add("forward_scoring",1,"Forward scoring plan can benefit from coordinated movement.")
    if aro and (attack or forward):
        add("role_conflict",-2.5,"Static ARO and active/forward task may compete for position.")
        warnings.append("Check static ARO versus forward/active positioning; consider separate teams.")
    if movement:
        add("movement_mismatch",-min(2.,movement/10),"Printed movement disparity can constrain shared movement.")
        warnings.append("Mixed printed movement; terrain and actual paths may further constrain the link.")
    if size > preferred:
        add("extra_members",-1.5*(size-preferred),"Extra bodies beyond preferred team size consume points and concentrate roles.")
        warnings.append("Larger than preferred Fireteam size; justify extra bodies against independent options.")
    if level==1:
        warnings.append("Level 1: shared activation only; no Fireteam shooting bonus.")
        if not complementary:
            add("low_bonus",-1,"Limited demonstrated complementary utility at Level 1.")
    if not purposeful:
        add("no_role",-2,"No usable attack, ARO, scoring or technical role identified.")
        warnings.append("No usable tactical task identified for this team.")
    # Cost concentration is a soft opportunity-cost signal, not a charge
    # for the whole team or a duplicate of already allocated points.
    add("concentration",-min(2.,max(0,points-60)/40),"High-cost linked package concentrates purchases.")
    return tuple(factors),tuple(warnings)


def team_report(draft,snapshot,assessment,combat=None,economy=None):
    army=snapshot.armies[draft.army_id]
    troops={t.id:t for t in draft.troopers}
    role_map={}
    for role,feature in ROLE_FEATURES.items():
        for p in providers(assessment,feature):
            role_map.setdefault(p.trooper_id,set()).add(role)
    fighters={f.trooper_id:f for f in combat.fighters} if combat else {}
    preferred=draft.tactical_preferences.fireteam_size or 3
    rows=[]
    for t in assessment.teams:
        members=[]
        for k in t.survivors:
            if k not in troops or troops[k].profile_id not in army.profiles:
                continue
            p=army.profiles[troops[k].profile_id]
            members.append(Member(id=k,name=p.name,profile_id=p.id,points=p.points,
                mov=p.statline.mov,roles=tuple(sorted(role_map.get(k,())))))
        if not members:
            continue
        roles=set(r for m in members for r in m.roles)
        # Avoid treating the same dual-role gun as two distinct conflicting
        # members. Report role conflict only when separate bodies require it.
        conflict=any("aro" in a.roles and ({"attack","forward"} & set(b.roles))
                     for a in members for b in members if a.id!=b.id)
        score_roles=roles if conflict or "aro" not in roles else roles-{"aro"} if {"attack","forward"}&roles else roles
        movement=max(max(m.mov[i] for m in members)-min(m.mov[i] for m in members) for i in (0,1))
        complementary=any("attack" in a.roles and ({"specialist","repair","medical","network","hacker","order_support"}&set(b.roles))
                          for a in members for b in members if a.id!=b.id)
        candidates=[m for m in members if "attack" in m.roles or "aro" in m.roles]
        lead=max(candidates,key=lambda m:((fighters[m.id].active_score if "attack" in m.roles else fighters[m.id].reactive_score) if m.id in fighters else 0,
                    m.points,m.id),default=None)
        if lead is None:
            lead=max(members,key=lambda m:("specialist" in m.roles,m.points,m.id))
        gun=fighters.get(lead.id)
        if t.disruption or not t.level:
            factors=()
            warnings=(t.disruption or "No verified active Fireteam level.",)
        else:
            factors,warnings=structural_factors(len(members),t.level,score_roles,movement,t.available_points,preferred,complementary=complementary)
        local=[d for d in economy.demands if d.domain==t.id] if economy else []
        local_ids={d.id for d in local}
        funded=sum(a.quantity for a in economy.allocations if a.demand in local_ids) if economy else 0
        rows.append(TeamValue(id=t.id,name=t.name,formation=t.formation,group=troops[members[0].id].group,
            level=t.level,members=tuple(members),points=t.available_points,lead=lead.id,lead_points=lead.points,
            escort_points=t.available_points-lead.points,roles=tuple(sorted(roles)),
            factors=factors,score=round(sum(f.score for f in factors),3),warnings=warnings,
            linked_active=gun.active_score if gun else None,solo_active=gun.solo_active_score if gun else None,
            funded_activations=funded,demanded_activations=sum(d.quantity for d in local),disruption=t.disruption))
    return TeamReport(score=round(sum(t.score for t in rows),3),teams=tuple(rows),
        warnings=tuple(f"{t.name}: {w}" for t in rows for w in t.warnings))


class Counterfactual(Record):
    label: str
    unavailable: tuple[str,...] = ()
    level: int
    regular_orders: int
    combat_delta: float
    economy_delta: float
    structural_delta: float
    funded: int
    demand: int
    disruption: str | None = None


class TeamDetail(Record):
    team: TeamValue
    scenarios: tuple[Counterfactual,...]


class DetailedReport(Record):
    baseline: TeamReport
    details: tuple[TeamDetail,...]


def detailed_report(draft,snapshot,assessment):
    from .capability_analysis import Conditions, assess
    from .rules import analyze
    official=analyze(draft,snapshot)
    combat=combat_report(draft,snapshot,assessment)
    economy=order_economy(draft,snapshot,assessment,combat)
    base=team_report(draft,snapshot,assessment,combat,economy)
    details=[]
    for t in base.teams:
        cases=[]
        conditions=[("Disband / disrupted; all bodies retained",Conditions(disrupted_teams=(t.id,)))]
        conditions.extend((f"Unavailable: {m.name} ({m.id})",Conditions(unavailable=(m.id,))) for m in t.members)
        for label,condition in conditions:
            value=assess(draft,snapshot,condition,official)
            c=combat_report(draft,snapshot,value)
            e=order_economy(draft,snapshot,value,c)
            report=team_report(draft,snapshot,value,c,e)
            changed=next((x for x in value.teams if x.id==t.id),None)
            cases.append(Counterfactual(label=label,unavailable=condition.unavailable,
                level=changed.level if changed else 0,regular_orders=sum(g.flexible_regular for g in value.groups),
                combat_delta=round(c.score-combat.score,3),economy_delta=round(e.score-economy.score,3),
                structural_delta=round(report.score-base.score,3),funded=e.funded_total,demand=e.demand_total,
                disruption=changed.disruption if changed else "Team unavailable"))
        details.append(TeamDetail(team=t,scenarios=tuple(cases)))
    return DetailedReport(baseline=base,details=tuple(details))
