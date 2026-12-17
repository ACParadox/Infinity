"""M6C: bounded destroy/refill and Combat Group optimization of whole legal lists.

A connected purchase component is an atomic search unit, not a single profile.
All final candidates are checked against the original locks, rules, inventory
and capability protection; the source is never modified.
"""
from collections import Counter
from decimal import Decimal
from itertools import combinations
from random import Random

from pydantic import Field

from .advisor import Advisor, Impact, rank
from .army_code import ArmyCodeExport, encode_army
from .capability_analysis import Conditions, assess
from .collection import CollectionEngine, Summary, requirements
from .combat import combat_report
from .opponent import OpponentSpec, OpponentReport, resolve_opponent, opponent_report
from .fireteam_tactics import TeamReport, team_report
from .order_economy import Economy, order_economy
from .edits import preview
from .expansion_purchases import DEPENDENCIES, PACKAGES
from .generator import GenerationRequest, generate, regular, validate_new_configurations, specialist_credit
from .models import ArmyList, Edit, Record, Snapshot
from .rules import Analysis, OrderState, analyze, group_orders, search_valid, search_blockers, search_coverage_notice


class OptimizationRequest(Record):
    expected_revision: int
    expected_inventory_revision: str
    points: int = Field(default=300, ge=1, le=300)
    min_points: int = Field(default=295, ge=0, le=300)
    swc: Decimal = Field(default=Decimal(6), ge=0, le=6)
    min_orders: int = Field(default=10, ge=0, le=20)
    group_only: bool = False
    keep_lieutenant: bool = True
    allow_tentative: bool = False
    min_gain: float = Field(default=5, ge=0, le=1000, allow_inf_nan=False)
    include_tradeoffs: bool = False
    count: int = Field(default=4, ge=1, le=8)
    neighborhoods: int = Field(default=8, ge=1, le=16)
    refill_attempts: int = Field(default=2, ge=1, le=3)
    seed: int = Field(default=42, ge=0, le=2147483647)
    opponent: OpponentSpec | None = None
    opponent_weight: float = Field(default=1, ge=0, le=5, allow_inf_nan=False)
    tactical_weight: float = Field(default=1, ge=0, le=5, allow_inf_nan=False)
    resilience_weight: float = Field(default=1, ge=0, le=5, allow_inf_nan=False)
    mission_weight: float = Field(default=1, ge=0, le=5, allow_inf_nan=False)
    collection_weight: float = Field(default=1, ge=0, le=5, allow_inf_nan=False)


class Component(Record):
    troops: tuple[str, ...]
    blocks: tuple[str, ...]
    teams: tuple[str, ...]
    points: int
    locked: bool


class Scenario(Record):
    label: str
    orders: int
    attack_routes: int
    scoring_routes: int
    order_economy: float = 0
    unmet_activations: int = 0
    combat_quality: float = 0
    fireteam_quality: float = 0


class Quality(Record):
    tactical: float
    opponent_quality: float = 0
    opponent_plan: OpponentReport | None = None
    order_economy: float = 0
    order_plan: Economy | None = None
    fireteam_quality: float = 0
    fireteam_plan: TeamReport | None = None
    combat: float = 0
    combat_modelled_profiles: int = 0
    combat_unsupported_attackers: int = 0
    combat_primary: str | None = None
    combat_secondary: str | None = None
    resilience: float
    mission: float
    collection: float
    total: float
    personal: float = 0
    orders: int
    attack_routes: int
    scoring_routes: int
    specialists: int
    mission_name: str
    objectives_covered: int
    objectives_total: int
    classified_covered: int
    scenarios: tuple[Scenario, ...]
    risks: tuple[str, ...]


class OptimizedCandidate(Record):
    draft: ArmyList
    analysis: Analysis
    collection: Summary
    army: ArmyCodeExport
    quality: Quality
    delta: float
    impact: Impact
    changes: tuple[str, ...]
    neighborhood: str


class OptimizationResult(Record):
    baseline: Quality
    baseline_analysis: Analysis
    baseline_collection: Summary
    candidates: tuple[OptimizedCandidate, ...]
    neighborhoods: int
    evaluated: int
    eligible_count: int = 0
    below_threshold_count: int = 0
    best_observed_delta: float | None = None
    messages: tuple[str, ...]


class OptimizationSave(Record):
    request: OptimizationRequest
    draft: ArmyList


def components(draft, snapshot, keep_lieutenant=True):
    """Union ownership, references, Fireteams, attachments and reviewed package dependencies.

    Shared support is intentionally conservative: touching a connected block
    may require replacing the entire connected purchase rather than breaking it.
    """
    army = snapshot.armies[draft.army_id]
    parent = {}
    def root(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    def join(keys):
        keys = tuple(keys)
        if keys:
            first = root(keys[0])
            for k in keys[1:]:
                parent[root(k)] = first
    for t in draft.troopers:
        join([("t", t.id), *((("t", t.parent_id),) if t.parent_id else ()),
              *((("b", t.owner_block_id),) if t.owner_block_id else ())])
    for b in draft.blocks:
        join([("b", b.id), *(("t", k) for k in b.member_ids), *(("f", k) for k in b.linked_team_ids)])
    for team in draft.teams:
        join([("f", team.id), *(("t", k) for k in team.member_ids)])
    compound = set(DEPENDENCIES) | set(PACKAGES) | {380, 721}
    for uid in compound:
        # Group all same-unit dependent purchases, even when manually split
        # across owning blocks. Legality is still decided by the rules engine.
        join(("t", t.id) for t in draft.troopers if army.profiles[t.profile_id].unit_id == uid)
    protected = {("t", t.id) for t in draft.troopers if t.locked or
                 (keep_lieutenant and army.profiles[t.profile_id].orders.get("LIEUTENANT"))}
    protected |= {("b", b.id) for b in draft.blocks if b.locked}
    protected |= {("t", body.trooper_id) for body in requirements(draft, snapshot)
                  if (a := draft.collection.assignments.get(body.id)) and a.locked}
    locked_roots = {root(k) for k in protected}
    groups = {}
    for k in parent:
        groups.setdefault(root(k), []).append(k)
    profiles = {t.id: army.profiles[t.profile_id] for t in draft.troopers}
    return tuple(Component(troops=tuple(sorted(k for typ, k in keys if typ == "t")),
                           blocks=tuple(sorted(k for typ, k in keys if typ == "b")),
                           teams=tuple(sorted(k for typ, k in keys if typ == "f")),
                           points=sum(profiles[k].points for typ, k in keys if typ == "t"),
                           locked=r in locked_roots)
                 for r, keys in groups.items() if any(typ == "t" for typ, _ in keys))


def preserves_locks(source, target, snapshot, keep_lieutenant=True):
    locked = [c for c in components(source, snapshot, keep_lieutenant) if c.locked]
    for kind, keys in (("troopers", {k for c in locked for k in c.troops}),
                       ("blocks", {k for c in locked for k in c.blocks} | {b.id for b in source.blocks if b.locked}),
                       ("teams", {k for c in locked for k in c.teams})):
        old = {x.id: x for x in getattr(source, kind)}
        new = {x.id: x for x in getattr(target, kind)}
        if any(new.get(k) != old[k] for k in keys):
            return False
    troop_ids = {k for c in locked for k in c.troops}
    old_teams = {t.id: t for t in source.teams}
    if any(set(t.member_ids) & troop_ids and old_teams.get(t.id) != t for t in target.teams):
        return False
    bodies = {b.id for b in requirements(target, snapshot)}
    return all(k in bodies and target.collection.assignments.get(k) == a
               for k, a in source.collection.assignments.items() if a.locked)


def signature(draft):
    # Ignore synthetic instance IDs and cosmetic labels, but retain groups
    # and Fireteam membership (including exact loadouts).
    profiles = {t.id: (t.profile_id, t.group) for t in draft.troopers}
    return (tuple(sorted(profiles.values())),
            tuple(sorted((t.family_id, t.formation, tuple(sorted(profiles[k] for k in t.member_ids)))
                         for t in draft.teams)),
            tuple(sorted((profiles[t.id], profiles[t.parent_id]) for t in draft.troopers if t.parent_id)))


def destroy(source, selected, snapshot):
    if any(c.locked for c in selected):
        return None
    edit = Edit(expected_revision=source.revision,
                remove_troopers=tuple(k for c in selected for k in c.troops),
                remove_blocks=tuple(k for c in selected for k in c.blocks),
                remove_teams=tuple(k for c in selected for k in c.teams))
    trial = preview(source, edit, snapshot)
    if not trial.accepted or not search_valid(trial.analysis, trial.proposed, snapshot):
        return None
    remaining = {b.id for b in requirements(trial.proposed, snapshot)}
    collection = source.collection.model_copy(update={
        "assignments": {k: v for k, v in source.collection.assignments.items() if k in remaining}})
    return trial.proposed.model_copy(update={"collection": collection})


def redistribute(source, selected, snapshot):
    """Move or exchange complete components in one atomic edit."""
    if any(c.locked for c in selected):
        return None
    indexed = {t.id: t for t in source.troopers}
    groups = [{indexed[k].group for k in c.troops} for c in selected]
    if any(len(g) != 1 for g in groups) or len(source.groups) != 2:
        return None
    destinations = {next(iter(g)): next(x.id for x in source.groups if x.id not in g) for g in groups}
    moving = {k for c in selected for k in c.troops}
    blocks = {k for c in selected for k in c.blocks}
    # Reference-only blocks can be in a different group; never split them.
    if any(b.group not in destinations for b in source.blocks if b.id in blocks):
        return None
    edit = Edit(expected_revision=source.revision,
        put_troopers=tuple(t.model_copy(update={"group": destinations[t.group]}) for t in source.troopers if t.id in moving),
        put_blocks=tuple(b.model_copy(update={"group": destinations[b.group]}) for b in source.blocks if b.id in blocks))
    trial = preview(source, edit, snapshot)
    return trial.proposed if trial.accepted and search_valid(trial.analysis, trial.proposed, snapshot) else None


def same_purchases(source, target):
    """Exact instance identity, roles, links and blocks; only group may change."""
    def without_group(items):
        return {item.id: item.model_dump(exclude={"group"}) for item in items}
    return (without_group(source.troopers) == without_group(target.troopers)
            and without_group(source.blocks) == without_group(target.blocks)
            and {t.id:t for t in source.teams} == {t.id:t for t in target.teams})


def ranked_group_moves(source, snapshot, assessment, combat, movable, seed, limit=32):
    """Rank bounded multi-component assignments before expensive validation.

    The inexpensive projection keeps exact component slot/Regular contributions
    and approximate fixed task pressure. Final candidates are always checked
    by the original rules, collection, protection and complete economy model.
    """
    if len(source.groups) != 2 or {g.id for g in source.groups} != {1,2}:
        return ()
    army = snapshot.armies[source.army_id]
    troop = {t.id:t for t in source.troopers}
    profiles = {k:army.profiles[t.profile_id] for k,t in troop.items()}
    membership = {k:t for t in source.teams for k in t.member_ids}
    lt = next((k for k,p in profiles.items() if p.orders.get("LIEUTENANT")),None)
    original = {g.id:g for g in assessment.groups}
    tasks = order_economy(source,snapshot,assessment,combat).demands
    task_by_troop = {k:i for i,c in enumerate(movable) for k in c.troops}
    rows = []
    indices = []
    for i,c in enumerate(movable):
        groups = {troop[k].group for k in c.troops}
        if len(groups)!=1:
            continue
        group=next(iter(groups))
        if any(b.group!=group for b in source.blocks if b.id in c.blocks):
            continue
        stats=group_orders(group,list(c.troops),profiles,membership,OrderState(),lt)
        rows.append((c,group,stats.slots,stats.flexible_regular))
        indices.append(i)
    n=len(rows)
    if not n:
        return ()
    positions={old:new for new,old in enumerate(indices)}
    task_rows=[(d.group,d.quantity,d.weight,positions.get(task_by_troop.get(d.recipients[0]))) for d in tasks]
    caps=snapshot.formats[source.format_id].group_capacities
    rng=Random(seed)
    # All singles and pairs; exhaustive small assignment sets, sampled larger ones.
    masks=set(1<<i for i in range(n))
    masks.update((1<<i)|(1<<j) for i,j in combinations(range(n),2))
    if n<=12:
        masks.update(range(1,1<<n))
    else:
        for _ in range(4096):
            masks.add(rng.randrange(1,1<<n))
    ranked=[]
    for mask in sorted(masks):
        slots=[original[1].slots,original[2].slots]
        pool=[original[1].flexible_regular,original[2].flexible_regular]
        for i,(_,group,count,orders) in enumerate(rows):
            if mask & (1<<i):
                slots[group-1]-=count; slots[2-group]+=count
                pool[group-1]-=orders; pool[2-group]+=orders
        if any(v<0 or v>caps[i] for i,v in enumerate(slots)):
            continue
        demand=[[],[]]
        for group,quantity,weight,i in task_rows:
            destination=3-group if i is not None and mask&(1<<i) else group
            demand[destination-1].extend([weight]*quantity)
        value=sum(sum(sorted(d,reverse=True)[:max(0,pool[i])]) for i,d in enumerate(demand))
        # Prefer fewer changes on equal projected funding.
        ranked.append((value,-mask.bit_count(),mask))
    ranked.sort(reverse=True)
    # Preserve some diversity, including smaller moves, rather than only
    # variants of one high-scoring projected assignment.
    best=ranked[:max(1,limit*3//4)]
    remaining=ranked[len(best):]
    rng.shuffle(remaining)
    best+=remaining[:max(0,limit-len(best))]
    return tuple(tuple(c for i,(c,_,_,_) in enumerate(rows) if mask&(1<<i)) for _,_,mask in best)


def usable_routes(assessment, capability):
    item = next((c for c in assessment.coverage if c.id == capability), None)
    return len(item.independent_domains) if item and item.status != "omitted" else 0


def meaningful_gain(delta, minimum=5):
    return delta > 0 and delta >= minimum


def specialist_value(domains):
    # Three independent scoring routes retain full credit; the next two
    # provide diminishing returns, not unlimited incentive to buy specialists.
    return specialist_credit(domains)


def objective(assessment, policy):
    # Saturate independent backup at two domains; redundant specialists in
    # the same failure domain do not receive independent-backup credit.
    score = 0.0
    for c in assessment.coverage:
        if c.status == "omitted":
            continue
        domains = len(c.independent_domains)
        score += policy.focus.get(c.id, 0) * (4 * min(1, domains) + 2 * min(1, max(0, domains - 1))
                                                + (1 if not domains and c.providers else 0))
    score += 2 * min(15, regular(assessment))
    score += 2 * min(4, usable_routes(assessment, "attack_routes")) + specialist_value(usable_routes(assessment, "specialists"))
    primary = next((c for c in assessment.coverage if c.id == "primary"), None)
    routes = next((c for c in assessment.coverage if c.id == "attack_routes"), None)
    if primary and primary.status != "omitted" and not primary.independent_domains:
        score -= 24
    if routes and routes.status != "omitted":
        if len(routes.independent_domains) < 2:
            score -= 12
        else:
            score += 6
    # A second strong primary in a different failure domain is also a backup.
    score += sum(2 if s.availability == "usable" else 1 for s in assessment.synergies)
    return score


def scenarios(draft, snapshot, advisor, assessment, official):
    conditions = []
    army = snapshot.armies[draft.army_id]
    attack = next((c for c in assessment.coverage if c.id == "attack_routes"), None)
    if attack and attack.providers:
        p = max(attack.providers, key=lambda p: (p.availability == "usable", army.profiles[p.profile_id].points, p.trooper_id))
        conditions.append(("Highest-cost attack provider unavailable", Conditions(unavailable=(p.trooper_id,))))
    if assessment.teams:
        team = max(assessment.teams, key=lambda t: (t.points, t.id))
        conditions.append(("Largest Fireteam disrupted", Conditions(disrupted_teams=(team.id,))))
    lt = next((t.id for t in draft.troopers if army.profiles[t.profile_id].orders.get("LIEUTENANT")), None)
    if lt:
        conditions.append(("Lieutenant unavailable", Conditions(unavailable=(lt,))))
    rows = []
    for label, condition in conditions:
        value = assess(draft, snapshot, condition, official, advisor.evidence[draft.army_id])
        combat = combat_report(draft,snapshot,value)
        economy = order_economy(draft, snapshot, value,combat)
        teams = team_report(draft,snapshot,value,combat,economy)
        rows.append(Scenario(label=label, orders=regular(value), attack_routes=usable_routes(value, "attack_routes"),
                             scoring_routes=usable_routes(value, "specialists"),
                             order_economy=economy.score, unmet_activations=economy.unmet_total,
                             combat_quality=combat.score,fireteam_quality=teams.score))
    return tuple(rows)


def quality(draft, snapshot, advisor, assessment, official, report, request, opponent=None):
    combat = combat_report(draft, snapshot, assessment)
    economy = order_economy(draft, snapshot, assessment, combat)
    fireteams = team_report(draft,snapshot,assessment,combat,economy)
    matchup = opponent_report(draft,snapshot,assessment,opponent)
    matchup_score = matchup.score if matchup else 0.
    tactical = objective(assessment, advisor.policy) + combat.score + economy.score + fireteams.score
    stress = scenarios(draft, snapshot, advisor, assessment, official)
    resilience = min((2 * s.orders + 5 * min(3, s.attack_routes) + 3 * min(3, s.scoring_routes) - s.unmet_activations + .5*(s.combat_quality+s.fireteam_quality)
                      for s in stress), default=0)
    mission_name, mission_score, covered, total, classified = draft.mission, 0., 0, 0, 0
    risks = [*assessment.critical, *economy.warnings, *fireteams.warnings]
    if matchup:
        risks.extend(matchup.warnings)
    if combat.unsupported_attackers:
        risks.append(f"{len(combat.unsupported_attackers)} attack providers have no supported rolled weapon mode.")
    if not usable_routes(assessment, "primary") and not any(c.id == "primary" and c.status == "omitted" for c in assessment.coverage):
        risks.append("No usable primary gunfighter identified.")
    if usable_routes(assessment, "attack_routes") < 2 and not any(c.id == "attack_routes" and c.status == "omitted" for c in assessment.coverage):
        risks.append("Fewer than two independent usable attack routes.")
    if advisor.planning:
        missions = advisor.planning.missions
        mission, warning = missions.resolve(draft)
        report_m = missions.report(draft, assessment)
        mission_name = mission.name if mission else draft.mission
        covered = sum(c.domains > 0 for c in report_m.objectives)
        total = len(report_m.objectives)
        classified = report_m.covered
        weights = mission.weights if mission else {}
        _, _, metrics = missions.metrics(draft, assessment, any(k.startswith("classified-") for k in weights))
        # Mission-specific breadth and objective coverage remain valuable.
        # Cap repeated specialist access instead of rewarding every extra body.
        metrics = dict(metrics)
        for key in ("specialist-domains", "mobile-domains", "specialists", "mobile_scoring"):
            if key in metrics:
                metrics[key] = specialist_value(metrics[key])
        if "scoring-order-access" in metrics:
            metrics["scoring-order-access"] = min(6, metrics["scoring-order-access"])
        mission_score = sum(weight * metrics.get(k, 0) for k, weight in weights.items()) + covered * 3
        if warning:
            risks.append(warning)
    physical = report.summary
    collection_score = 30 * (physical.exact + .75 * physical.proxies + .4 * physical.conditional) / max(1, physical.required)
    if physical.missing:
        risks.append(f"{physical.missing} miniature bodies unresolved.")
    # Points utilization is a small tiebreaker, not a substitute for tactical quality.
    total_score = (request.tactical_weight * tactical + request.resilience_weight * resilience
                   + request.mission_weight * mission_score + request.collection_weight * collection_score
                   + request.opponent_weight * matchup_score + .01 * official.points)
    return Quality(tactical=round(tactical, 3), opponent_quality=matchup_score, opponent_plan=matchup, order_economy=economy.score, order_plan=economy, fireteam_quality=fireteams.score,
                   fireteam_plan=fireteams, combat=combat.score,
                   combat_modelled_profiles=len(combat.fighters), combat_unsupported_attackers=len(combat.unsupported_attackers),
                   combat_primary=combat.primary,
                   combat_secondary=combat.secondary, resilience=round(resilience, 3), mission=round(mission_score, 3),
                   collection=round(collection_score, 3), total=round(total_score, 3), orders=regular(assessment),
                   attack_routes=usable_routes(assessment, "attack_routes"), scoring_routes=usable_routes(assessment, "specialists"),
                   specialists=len(assessment.specialists), mission_name=mission_name, objectives_covered=covered,
                   objectives_total=total, classified_covered=classified, scenarios=stress, risks=tuple(dict.fromkeys(risks)))


def impact_for(source, draft, before, after, snapshot, advisor):
    ranked = source
    if advisor.planning:
        state = advisor.planning.library.read()
        prefs = advisor.planning.preferences(source, state)
        ranked = advisor.planning.protected_context(source, prefs)
    fit = rank(before, after, ranked, snapshot, advisor.policy, draft)
    if advisor.planning:
        mission, personal = advisor.planning.layers(ranked, draft, before, after, fit, prefs, state)
        from .advisor import Factor
        m, p = sum(v for v, _ in mission), sum(v for v, _ in personal)
        fit = fit.model_copy(update={"base_score": fit.score, "mission_score": round(m, 3),
            "personal_score": round(p, 3), "score": round(fit.score + m + p, 3),
            "factors": (*fit.factors, *(Factor(id=k, points=v, reason=r)
                for k, rows in (("mission", mission), ("personal", personal)) for v, r in rows))})
    return fit


def changes(source, target, snapshot):
    army = snapshot.armies[source.army_id]
    def roster(draft):
        return Counter((t.profile_id, t.group) for t in draft.troopers)
    old, new = roster(source), roster(target)
    rows = []
    if same_purchases(source, target):
        new_groups = {t.id:t.group for t in target.troopers}
        return tuple(f"Move {army.profiles[t.profile_id].name} [{t.profile_id}] from Group {t.group} to Group {new_groups[t.id]}"
                     for t in source.troopers if t.group != new_groups[t.id])
    for label, delta in (("Remove", old - new), ("Add", new - old)):
        for (profile_id, group), n in sorted(delta.items()):
            p = army.profiles[profile_id]
            rows.append(f"{label} {n}× {p.name} [{p.id}] from Group {group}" if label == "Remove"
                        else f"Add {n}× {p.name} [{p.id}] to Group {group}")
    for t in source.teams:
        if t not in target.teams:
            rows.append(f"Replace or remove {t.formation} Fireteam {t.id}")
    for t in target.teams:
        if t not in source.teams:
            rows.append(f"Add {t.formation} Fireteam {t.id}")
    remaining = {t.id for t in target.troopers}
    blocks = {b.id for b in target.blocks}
    if any(set(n.trooper_ids) - remaining or set(n.block_ids) - blocks for n in target.game_notes):
        rows.append("Review game-plan notes: some saved references were removed.")
    return tuple(rows)


def validate_source(source, request, snapshot, collection):
    if source.revision != request.expected_revision or source.snapshot_revision != snapshot.revision:
        raise ValueError("The source list or snapshot changed. Reload before optimizing.")
    if request.expected_inventory_revision != collection.revision:
        raise ValueError("Inventory changed. Reload before optimizing.")
    if request.min_points > request.points:
        raise ValueError("Minimum points cannot exceed the cap.")
    if not any((request.tactical_weight, request.resilience_weight, request.mission_weight, request.collection_weight, request.opponent_weight if request.opponent else 0)):
        raise ValueError("Choose at least one positive optimization weight.")
    official = analyze(source, snapshot, complete=True)
    if blockers := search_blockers(official, source, snapshot, complete=True):
        raise ValueError("Optimization requires a complete locally supported roster: " + "; ".join(d.message for d in blockers))
    report = collection.assess(source)
    if (any(item.locked and item.choice is None for item in report.items)
            or any(a.locked and k not in {b.id for b in requirements(source, snapshot)}
                   for k, a in source.collection.assignments.items())):
        raise ValueError("Resolve conflicting or stale locked miniature assignments before optimization.")
    return official, report


def validate_candidate(source, draft, request, snapshot, collection, advisor, before):
    if (draft.army_id, draft.snapshot_revision, draft.format_id, draft.ruleset_id) != (
            source.army_id, source.snapshot_revision, source.format_id, source.ruleset_id):
        raise ValueError("Candidate changes the source army, format or snapshot.")
    for key in ("mission", "mission_revision", "game_plan", "tactical_preferences", "game_notes",
                "intentional_omissions", "protected_capabilities", "groups"):
        if getattr(draft, key) != getattr(source, key):
            raise ValueError("Candidate changes the source planning context.")
    for key in ("mode", "allow_conditional", "local_approvals"):
        if getattr(draft.collection, key) != getattr(source.collection, key):
            raise ValueError("Candidate changes collection restrictions or proxy approvals.")
    if not preserves_locks(source, draft, snapshot, request.keep_lieutenant):
        raise ValueError("Candidate changes a protected purchase, Fireteam, block or miniature lock.")
    if request.group_only and not same_purchases(source, draft):
        raise ValueError("Group-only optimization cannot change purchases, blocks or Fireteams.")
    validate_new_configurations(source, draft, snapshot, request.allow_tentative)
    owners = {b.id: set(b.member_ids) for b in draft.blocks}
    if any(t.id not in owners.get(t.owner_block_id, set()) for t in draft.troopers):
        raise ValueError("Every candidate purchase must have a valid owning block.")
    remaining = {t.id for t in draft.troopers}
    for key in ("exposed_lieutenant", "expensive_primary"):
        old = getattr(source, key)
        if getattr(draft, key) != (old if old in remaining else None):
            raise ValueError("Candidate changes tactical context for a retained purchase.")
    official = analyze(draft, snapshot, complete=True)
    if (not search_valid(official, draft, snapshot, complete=True) or not request.min_points <= official.points <= request.points
            or official.swc_spent - official.swc_bonus > request.swc or regular(official) < request.min_orders):
        raise ValueError("Candidate fails complete roster validation or optimization limits.")
    report = collection.assess(draft)
    if (draft.collection.mode != "unrestricted" and report.summary.missing
            or any(i.locked and not i.choice for i in report.items)):
        raise ValueError("Candidate fails physical collection assignment.")
    after = advisor.baseline(draft)[1]
    fit = impact_for(source, draft, before, after, snapshot, advisor)
    if fit.protected_losses:
        raise ValueError("Candidate reduces a protected tactical capability.")
    exported = encode_army(draft, snapshot)
    return official, report, after, fit, exported


def scored_candidate(draft, snapshot, advisor, after, value, models, request, fit, opponent=None):
    score = quality(draft, snapshot, advisor, after, value, models, request, opponent)
    bonus = fit.personal_score or 0
    return score.model_copy(update={"total": round(score.total + bonus, 3), "personal": round(bonus, 3)})


def validate_save_gain(source, draft, request, snapshot, collection, advisor):
    official, report = validate_source(source, request, snapshot, collection)
    opponent = resolve_opponent(request.opponent, snapshot)
    before = advisor.baseline(source)[1]
    value, models, after, fit, _ = validate_candidate(source, draft, request, snapshot, collection, advisor, before)
    baseline = quality(source, snapshot, advisor, before, official, report, request, opponent)
    candidate = scored_candidate(draft, snapshot, advisor, after, value, models, request, fit, opponent)
    delta = round(candidate.total - baseline.total, 3)
    if not request.include_tradeoffs and not meaningful_gain(delta, request.min_gain):
        raise ValueError("Candidate falls below the requested meaningful gain; explicitly enable comparison alternatives to save it.")
    return models


def optimize(source: ArmyList, request: OptimizationRequest, snapshot: Snapshot,
             collection: CollectionEngine, advisor: Advisor) -> OptimizationResult:
    official, report = validate_source(source, request, snapshot, collection)
    opponent = resolve_opponent(request.opponent, snapshot)
    before = advisor.baseline(source)[1]
    baseline = quality(source, snapshot, advisor, before, official, report, request, opponent)
    movable = [c for c in components(source, snapshot, request.keep_lieutenant) if not c.locked]
    rng = Random(request.seed)
    results = []
    seen = {signature(source)}
    evaluated = 0
    explored = 0
    attempts = 0

    def consider(draft, label):
        nonlocal evaluated
        if draft is None:
            return
        key = signature(draft)
        if key in seen:
            return
        seen.add(key)
        evaluated += 1
        suffix = f" — optimized {evaluated}"
        named = draft.model_copy(update={"name": (source.name or snapshot.armies[source.army_id].name)[:120-len(suffix)] + suffix})
        try:
            value, models, after, fit, exported = validate_candidate(
                source, named, request, snapshot, collection, advisor, before)
        except ValueError:
            return
        named = collection.persist(named, models)
        score = scored_candidate(named, snapshot, advisor, after, value, models, request, fit, opponent)
        results.append(OptimizedCandidate(draft=named, analysis=value, collection=models.summary,
            army=exported, quality=score, delta=round(score.total-baseline.total, 3), impact=fit,
            changes=changes(source, named, snapshot), neighborhood=label))

    # Group moves and two-component swaps are cheap and can be valuable even
    # without changing a single profile. Test them before destructive search.
    combat = combat_report(source, snapshot, before)
    for selected in ranked_group_moves(source, snapshot, before, combat, movable, request.seed):
        consider(redistribute(source, selected, snapshot), f"Combat Group redistribution ({len(selected)} connected components)")

    # Replace linked attack packages and support simultaneously; alternate
    # high-cost, low-cost and mixed neighborhoods rather than single swaps.
    expensive = sorted(movable, key=lambda c: (-c.points, c.troops))
    # Prefer reclaiming a cheap specialist component when independent backup
    # already exists elsewhere, rather than assuming every specialist is redundant.
    specialist = next((c for c in before.coverage if c.id == "specialists"), None)
    def support_priority(component):
        providers = [p for p in specialist.providers if p.trooper_id in component.troops] if specialist else []
        outside = {p.domain for p in specialist.providers if p.trooper_id not in component.troops
                   and p.availability == "usable"} if specialist else set()
        redundant = bool(providers and len(outside) >= 2)
        return (not redundant, component.points, component.troops)
    cheap = sorted(movable, key=support_priority)
    plans = []
    for c in expensive:
        if c.teams:
            plans.append((c,))
            support = next((s for s in cheap if s != c), None)
            if support:
                plans.append((c, support))
    for a, b in zip(expensive, cheap):
        if a != b:
            plans.append((a, b))
    for c in expensive:
        plans.append((c,))
    unique = set()
    for selected in (() if request.group_only else plans):
        key = tuple(sorted(k for c in selected for k in c.troops))
        if key in unique:
            continue
        unique.add(key)
        if explored >= request.neighborhoods:
            break
        base = destroy(source, selected, snapshot)
        if base is None:
            continue
        explored += 1
        try:
            generated = generate(base, GenerationRequest(expected_revision=base.revision,
                expected_inventory_revision=collection.revision, points=request.points, min_points=request.min_points,
                swc=request.swc, min_orders=request.min_orders, count=min(2, request.refill_attempts),
                attempts=request.refill_attempts, allow_tentative=request.allow_tentative, strategy_offset=(3, 1, 4, 2, 0)[(explored-1) % 5],
                seed=rng.randrange(2147483648)), snapshot, collection, opponent=opponent if request.opponent_weight else None)
        except ValueError:
            continue
        attempts += generated.evaluated
        for candidate in generated.candidates:
            consider(candidate.draft, f"Replace {len(selected)} connected purchase component(s)")
            # Also examine one coordinated post-refill Group transfer.
            options = [c for c in components(candidate.draft, snapshot, request.keep_lieutenant) if not c.locked]
            if options:
                assessment = advisor.baseline(candidate.draft)[1]
                moves = ranked_group_moves(candidate.draft, snapshot, assessment,
                    combat_report(candidate.draft, snapshot, assessment), options, request.seed, limit=4)
                for selected in moves[:2]:
                    consider(redistribute(candidate.draft, selected, snapshot), "Replace purchases + redistribute Orders")

    results.sort(key=lambda c: (c.quality.total, c.delta), reverse=True)
    # Keep the best candidate per exact purchase composition first, then
    # Group-only alternatives when distinct purchase alternatives are scarce.
    eligible = [c for c in results if meaningful_gain(c.delta, request.min_gain)]
    below = [c for c in results if not meaningful_gain(c.delta, request.min_gain)]
    # Never displace a meaningful alternative with a lower-ranked distinct
    # composition merely to fill the requested count.
    different, repeated, compositions = [], [], set()
    for c in eligible:
        composition = tuple(sorted(t.profile_id for t in c.draft.troopers))
        if composition in compositions:
            repeated.append(c)
        else:
            different.append(c)
            compositions.add(composition)
    best = (different + repeated)[:request.count]
    if request.include_tradeoffs:
        best += below[:max(0, request.count - len(best))]
    best.sort(key=lambda c: c.quality.total, reverse=True)
    messages = ["Scores are heuristic comparisons, not win probabilities or a proof of optimality.",
                f"Evaluated {evaluated} distinct complete-list alternatives and {attempts} refill edits.",
                "All candidates meet the same local rules and collection restrictions; official I.T.S. Check remains external.",
                "Stress tests assume surviving models are available; Loss of Lieutenant, succession and future Order expenditure are not simulated."]
    if opponent:
        messages.append(f"Opponent-specific ranking: {opponent.name}; {len(opponent.threats)} sampled profiles at {opponent.distance} inches. Opponent quality is a separate weighted dimension.")
    if notice := search_coverage_notice(source, snapshot):
        messages.append(notice)
    if request.allow_tentative:
        messages.append("Audited tentative and conditional tactical configurations were explicitly enabled; their tactical status is unchanged.")
    if not movable:
        messages.append("All connected purchase components are protected; unlock selections to expand the search.")
    messages.append(f"{len(eligible)} alternatives met the minimum gain of {request.min_gain:g}; "
                    f"{len(below)} fell below it (including ties and regressions).")
    if not eligible:
        messages.append("No meaningful improvement found within this search budget. The original remains the recommended baseline.")
    if request.include_tradeoffs:
        messages.append("Below-threshold alternatives are comparison-only, not recommended improvements.")
    return OptimizationResult(baseline=baseline, baseline_analysis=official, baseline_collection=report.summary,
                              candidates=tuple(best), neighborhoods=explored, evaluated=evaluated, messages=tuple(messages),
                              eligible_count=len(eligible), below_threshold_count=len(below),
                              best_observed_delta=results[0].delta if results else None)
