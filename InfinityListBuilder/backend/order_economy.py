"""M7B: deterministic, single-turn allocation of orders to planned activations.

The rules engine remains authoritative. Restricted resources are allocated
once globally, not added to each recipient's or each Combat Group's pool.
"""
from collections import Counter
from dataclasses import dataclass
from .models import Record

MODEL_VERSION = "m7b-v1"
ASSUMPTIONS = (
    "Illustrative one-turn plan: four primary attack activations, two independent backup activations, two specialist activations per available scoring group, and one technical-support activation per group when present.",
    "All planned attacks and specialist actions use their named eligible leader; shared Fireteam movement is not counted as an extra attack or specialist action.",
    "Regular Orders are group-local. Tactical and NCO Orders require the eligible user to lead a linked activation; personal Irregular, Lieutenant and Impetuous Orders that would break an intact team are not allocated.",
    "Impetuous activations are separate and excluded from the flexible plan, even when solo, because their action and movement restrictions are situational.",
    "No Command Token conversion, mid-turn casualties, Loss of Lieutenant, succession, movement distances, actual objective timing or Order expenditure sequence is simulated. Spare Orders are a reserve, not inherently waste.",
    "Optional deployment and first-turn denial scenarios use Order Count availability; an Order generated before a later casualty is a different situation.",
)


class Demand(Record):
    id: str
    role: str
    group: int
    domain: str
    recipients: tuple[str, ...]
    names: tuple[str, ...]
    quantity: int
    weight: int


class Resource(Record):
    id: str
    kind: str
    group: int
    provider: str | None = None
    recipients: tuple[str, ...] = ()
    quantity: int
    excluded: str | None = None


class Allocation(Record):
    demand: str
    resource: str
    quantity: int


class GroupEconomy(Record):
    group: int
    slots: int
    flexible: int
    irregular: int
    restricted_generated: int
    regular_used: int
    restricted_used: int
    demand: int
    funded: int
    deficit: int
    reserve: int
    primary: bool
    backup: bool


class Economy(Record):
    model_version: str = MODEL_VERSION
    score: float
    groups: tuple[GroupEconomy, ...]
    demands: tuple[Demand, ...]
    resources: tuple[Resource, ...]
    allocations: tuple[Allocation, ...]
    demand_total: int
    funded_total: int
    unmet_total: int
    restricted_used: int
    restricted_unused: int
    warnings: tuple[str, ...]
    assumptions: tuple[str, ...] = ASSUMPTIONS


def providers(assessment, feature):
    coverage = next((c for c in assessment.coverage if c.id == feature), None)
    return tuple(p for p in coverage.providers if p.availability == "usable") if coverage and coverage.status != "omitted" else ()


def planned_demands(draft, snapshot, assessment, combat=None):
    army = snapshot.armies[draft.army_id]
    rows = []
    attacks = providers(assessment, "attack_routes")
    primary_ids = {p.trooper_id for p in providers(assessment, "primary")}
    scored = {f.trooper_id: f.active_score for f in combat.fighters} if combat else {}
    def rank(p):
        return (p.trooper_id in primary_ids, scored.get(p.trooper_id, 0),
                army.profiles[p.profile_id].points, p.trooper_id)
    def add(role, group, domain, eligible, quantity, weight):
        rows.append(Demand(id=f"{role}:{group}:{domain}", role=role, group=group, domain=domain,
                           recipients=tuple(p.trooper_id for p in eligible),
                           names=tuple(p.name for p in eligible), quantity=quantity, weight=weight))
    if attacks and "attack_routes" not in draft.intentional_omissions:
        primary = next((p for p in attacks if combat and p.trooper_id == combat.primary), max(attacks, key=rank))
        # A linked backup gun may take over the attack plan, but never count as
        # an independent backup or spend another member's personal order.
        add("primary", primary.group, primary.domain, (primary,), 4, 4)
        alternatives = [p for p in attacks if p.domain != primary.domain]
        if alternatives:
            backup = next((p for p in alternatives if combat and p.trooper_id == combat.secondary), max(alternatives,key=rank))
            add("backup", backup.group, backup.domain, (backup,), 2, 3)
    mobile = {p.trooper_id for p in providers(assessment, "mobile_scoring")}
    specialists = providers(assessment, "specialists") if "specialists" not in draft.intentional_omissions else ()
    for g in assessment.groups:
        candidates = [p for p in specialists if p.group == g.id]
        if candidates:
            selected = max(candidates,key=lambda p:(p.trooper_id in mobile,
                army.profiles[p.profile_id].statline.wip,p.trooper_id))
            # Same-domain specialist alternatives can lead their own action.
            eligible = tuple(p for p in candidates if p.domain == selected.domain)
            add("scoring",g.id,selected.domain,eligible,2,3)
        technical = [p for feature in ("hackers","projection","sensor") if feature not in draft.intentional_omissions
                     for p in providers(assessment,feature) if p.group==g.id]
        if technical:
            selected = max(technical,key=lambda p:(army.profiles[p.profile_id].statline.wip,p.trooper_id))
            add("support",g.id,selected.domain,(selected,),1,1)
    return tuple(rows)


def available_resources(draft, snapshot, assessment, reductions=None):
    reductions = reductions or {}
    army = snapshot.armies[draft.army_id]
    troop = {t.id:t for t in draft.troopers}
    intact = {key for team in assessment.teams if not team.disruption for key in team.survivors}
    resources = []
    for g in assessment.groups:
        resources.append(Resource(id=f"regular:{g.id}",kind="regular",group=g.id,
                                  quantity=max(0,g.flexible_regular-reductions.get(g.id,0))))
        for i,r in enumerate(g.restricted):
            recipients = tuple(k for k in r.recipients if k in troop and k not in assessment.unavailable)
            reason = None
            if r.kind == "lieutenant":
                recipients = tuple(k for k in recipients if k not in intact or
                    army.profiles[troop[k].profile_id].has("NCO"))
            elif r.kind == "irregular":
                recipients = tuple(k for k in recipients if k not in intact)
            elif r.kind == "impetuous":
                recipients = ()
                reason = "Restricted Impetuous-phase movement/actions; not a planned flexible activation."
            elif r.kind != "tactical":
                recipients = ()
                reason = "Unsupported restricted Order type."
            if not recipients and not reason:
                reason = "No eligible recipient without breaking an intact Fireteam."
            resources.append(Resource(id=f"{r.kind}:{g.id}:{r.provider}:{i}",kind=r.kind,group=g.id,
                                      provider=r.provider,recipients=recipients,quantity=r.quantity,excluded=reason))
    return tuple(resources)


def allocate(demands, resources):
    """Maximum-weight cardinality matching (unit-capacity expanded graph).

    Process higher-priority activation slots first. Augmenting paths can
    relocate previous allocations but never remove a funded higher-priority
    slot. Restricted tokens are tried first to preserve flexible reserves.
    """
    ordered = sorted(resources,key=lambda r:(r.kind=="regular",r.id))
    tokens = [(r,i) for r in ordered if not r.excluded for i in range(r.quantity)]
    tasks = [(d,i) for d in sorted(demands,key=lambda d:(-d.weight,d.id)) for i in range(d.quantity)]
    edges = [tuple(i for i,(r,_) in enumerate(tokens)
                   if (r.kind=="regular" and r.group==d.group) or
                   (r.kind!="regular" and set(r.recipients).intersection(d.recipients))) for d,_ in tasks]
    owners = {}
    def augment(task, seen):
        for i in edges[task]:
            if i in seen:
                continue
            seen.add(i)
            if i not in owners or augment(owners[i],seen):
                owners[i] = task
                return True
        return False
    for i in range(len(tasks)):
        augment(i,set())
    counts = Counter((tasks[task][0].id,tokens[i][0].id) for i,task in owners.items())
    return tuple(Allocation(demand=d,resource=r,quantity=n) for (d,r),n in sorted(counts.items()))


def evaluate_plan(demands, resources, groups):
    allocations = allocate(demands,resources)
    used = Counter()
    funded = Counter()
    by_demand = {d.id:d for d in demands}
    by_resource = {r.id:r for r in resources}
    for a in allocations:
        used[a.resource]+=a.quantity
        funded[a.demand]+=a.quantity
    warnings=[]
    rows=[]
    for g in groups:
        local=[d for d in demands if d.group==g.id]
        regular=next(r.quantity for r in resources if r.kind=="regular" and r.group==g.id)
        requested=sum(d.quantity for d in local)
        received=sum(funded[d.id] for d in local)
        personal=sum(a.quantity for a in allocations if by_demand[a.demand].group==g.id
                     and by_resource[a.resource].kind!="regular")
        reg_used=used[f"regular:{g.id}"]
        rows.append(GroupEconomy(group=g.id,slots=g.slots,flexible=regular,irregular=g.irregular,
            restricted_generated=sum(r.quantity for r in resources if r.group==g.id and r.kind!="regular"),
            regular_used=reg_used,restricted_used=personal,demand=requested,funded=received,
            deficit=requested-received,reserve=regular-reg_used,
            primary=any(d.role=="primary" for d in local),backup=any(d.role=="backup" for d in local)))
        if requested>received:
            warnings.append(f"Group {g.id}: {requested-received} planned activations unfunded.")
        if regular and not local:
            warnings.append(f"Group {g.id}: no selected attack, scoring or support task; its {regular} Regular Orders cannot fund another group.")
    # Reward funded priority, penalize deficits, but do not reward surplus
    # just for moving idle Orders or create additional unrestricted Orders.
    score=sum((funded[d.id]-.75*(d.quantity-funded[d.id]))*d.weight*.5 for d in demands)
    restricted=[r for r in resources if r.kind!="regular"]
    restricted_used=sum(used[r.id] for r in restricted)
    return Economy(score=round(score,3),groups=tuple(rows),demands=demands,resources=resources,
        allocations=allocations,demand_total=sum(d.quantity for d in demands),funded_total=sum(funded.values()),
        unmet_total=sum(d.quantity for d in demands)-sum(funded.values()),restricted_used=restricted_used,
        restricted_unused=sum(r.quantity for r in restricted)-restricted_used,warnings=tuple(warnings))


def order_economy(draft,snapshot,assessment,combat=None,reductions=None):
    demands=planned_demands(draft,snapshot,assessment,combat)
    resources=available_resources(draft,snapshot,assessment,reductions)
    return evaluate_plan(demands,resources,assessment.groups)


class EconomyScenario(Record):
    name: str
    economy: Economy
    removed: dict[int,int] = {}
    unavailable: tuple[str,...] = ()


class EconomyReport(Record):
    baseline: Economy
    scenarios: tuple[EconomyScenario,...]


def economy_report(draft,snapshot,assessment,combat=None):
    from .capability_analysis import Conditions, assess
    from .combat import combat_report
    baseline=order_economy(draft,snapshot,assessment,combat)
    rows=[]
    # Re-evaluate actual order generation and role access for each scenario.
    off_table=tuple(k for g in assessment.groups for k in g.deployment_dependent)
    if off_table:
        value=assess(draft,snapshot,Conditions(unavailable=off_table))
        rows.append(EconomyScenario(name="Deployment-dependent purchases absent at Order Count",
            economy=order_economy(draft,snapshot,value,combat_report(draft,snapshot,value)),unavailable=off_table))
    if any(g.strategos_regular for g in assessment.groups):
        value=assess(draft,snapshot,Conditions(strategos=False))
        rows.append(EconomyScenario(name="Strategos conversion declined",economy=order_economy(
            draft,snapshot,value,combat_report(draft,snapshot,value))))
    # Opening denial only when the eligible on-table order count exceeds ten.
    value=assess(draft,snapshot,Conditions(unavailable=off_table)) if off_table else assessment
    eligible=sum(g.flexible_regular+g.irregular-g.strategos_regular+
                 sum(r.quantity for r in g.restricted if r.kind=="tactical") for g in value.groups)
    army=snapshot.armies[draft.army_id]
    counter=any(army.profiles[t.profile_id].has("Counterintelligence") for t in draft.troopers
                if t.id not in value.unavailable and t.profile_id in army.profiles)
    if eligible>10:
        amount=1 if counter else 2
        pools={g.id:g.flexible_regular for g in value.groups}
        # Adversary may split denial across pools; report the worst allocation.
        options=[]
        for a in range(amount+1):
            removed={1:a,2:amount-a}
            if all(n<=pools.get(k,0) for k,n in removed.items()):
                scenario=order_economy(draft,snapshot,value,combat_report(draft,snapshot,value),removed)
                options.append((scenario.score,removed,scenario))
        if options:
            _,removed,worst=min(options,key=lambda x:x[0])
            rows.append(EconomyScenario(name=f"First-turn strategic Order denial ({amount}; worst group split)",
                         economy=worst,removed=removed,unavailable=off_table))
    return EconomyReport(baseline=baseline,scenarios=tuple(rows))
