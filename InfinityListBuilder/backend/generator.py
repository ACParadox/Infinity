"""Bounded, reproducible whole-list generation using existing edit/rules engines."""
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from random import Random

from pydantic import Field

from .army_code import ArmyCodeExport, encode_army, wire_index
from .combat import combat_report
from .opponent import profile_bias, opponent_report
from .fireteam_tactics import team_report
from .order_economy import order_economy
from .capability_analysis import assess, gunfighter_tier, tags_for_draft
from .catalog import effective_status
from .collection import CollectionEngine, Summary
from .edits import new_draft, preview
from .models import ArmyList, CollectionMode, Edit, Record, Snapshot, Trooper
from .recommendations import SelectConfiguration, catalog_candidates, configuration_edit
from .rules import Analysis, analyze, search_valid, search_blockers, search_coverage_notice


class GenerationRequest(Record):
    expected_revision: int
    expected_inventory_revision: str | None = None
    empty: bool = False
    points: int = Field(default=300, ge=1, le=300)
    min_points: int | None = Field(default=None, ge=0, le=300)
    swc: Decimal = Field(default=Decimal(6), ge=0, le=6)
    min_orders: int = Field(default=10, ge=0, le=20)
    mandatory_units: dict[int, int] = Field(default_factory=dict)
    mandatory_profiles: dict[str, int] = Field(default_factory=dict)
    lieutenant: str | None = None
    collection_mode: CollectionMode | None = None
    allow_conditional: bool | None = None
    count: int = Field(default=3, ge=1, le=6)
    seed: int = Field(default=42, ge=0, le=2147483647)
    attempts: int = Field(default=16, ge=1, le=32)
    allow_tentative: bool = False
    strategy_offset: int = Field(default=0, ge=0, le=4)


class GeneratedCandidate(Record):
    draft: ArmyList
    analysis: Analysis
    collection: Summary
    army: ArmyCodeExport
    regular_orders: int
    score: float
    strategy: str
    strengths: tuple[str, ...]
    weaknesses: tuple[str, ...]


class GenerationResult(Record):
    candidates: tuple[GeneratedCandidate, ...]
    attempts: int
    evaluated: int
    messages: tuple[str, ...]


@dataclass(frozen=True)
class Purchase:
    profiles: tuple[str, ...]
    points: int
    slots: int
    orders: int
    curated: object = None
    formation: object = None
    attack_tiers: tuple[int, ...] = ()


def regular(value):
    return sum(g.flexible_regular for g in value.groups)


def counts(draft, army):
    profiles = Counter(t.profile_id for t in draft.troopers)
    units = Counter()
    for key, n in profiles.items():
        p = army.profiles[key]
        if p.slots:
            units[p.unit_id] += n
    return profiles, units


def deficits(draft, army, request):
    profiles, units = counts(draft, army)
    return (sum(max(0, n - profiles[k]) for k, n in request.mandatory_profiles.items())
            + sum(max(0, n - units[k]) for k, n in request.mandatory_units.items())
            + int(bool(request.lieutenant and not profiles[request.lieutenant])))


def preserved(before, after):
    # Generation is additive. Even unlocked existing purchases and populated
    # blocks remain intact; only empty, unlocked placeholders may be filled.
    for old, new in ((before.troopers, after.troopers), (before.teams, after.teams)):
        indexed = {item.id: item for item in new}
        if any(indexed.get(item.id) != item for item in old):
            return False
    indexed = {item.id: item for item in after.blocks}
    return all(indexed.get(b.id) == b for b in before.blocks
               if b.locked or b.member_ids or b.linked_team_ids)


def validate_new_configurations(source, target, snapshot, allow_tentative=False):
    """Recheck newly selected catalog statuses on save; existing selections stay intact."""
    old = {b.id: (b.template_id, b.variant_id) for b in source.blocks} if source else {}
    allowed = {"approved", "tentative", "conditional"} if allow_tentative else {"approved"}
    catalog = snapshot.catalogs.get(target.army_id, {})
    for b in target.blocks:
        if not b.template_id or not b.variant_id or old.get(b.id) == (b.template_id, b.variant_id):
            continue
        template = catalog.get(b.template_id)
        config = next((c for c in template.configurations if c.id == b.variant_id), None) if template else None
        if not config or effective_status(template, config) not in allowed:
            raise ValueError("New catalog selection is unavailable or requires explicit tactical opt-in.")


def attack_domain_tiers(draft, snapshot, army):
    profiles = {t.id: army.profiles[t.profile_id] for t in draft.troopers}
    tags = tags_for_draft(draft, snapshot, profiles)
    membership = {k: team.id for team in draft.teams for k in team.member_ids}
    domains = {}
    for id_, p in profiles.items():
        roles = tags[id_]
        tier = (2 if "role:primary_gunfighter" in roles else 1 if "role:secondary_gunfighter" in roles
                else 0 if "role:aro" in roles else gunfighter_tier(p))
        domain = membership.get(id_, id_)
        domains[domain] = max(domains.get(domain, 0), tier)
    return tuple(domains.values())


def purchases(snapshot, army, allow_tentative=False):
    index, _ = wire_index(army)
    result = []
    seen = set()

    def add(ids, curated=None, formation=None):
        ps = [army.profiles[k] for k in ids]
        if not ps or any(p.unresolved for p in ps):
            return
        if not curated and any(not p.slots for p in ps):
            return
        if not any(p.slots for p in ps):
            return
        signature = (tuple(sorted(ids)), curated.configuration.id if curated else None,
                     tuple(sorted(formation.choices.items())) if formation else (),
                     tuple(sorted(formation.families.items())) if formation else ())
        if signature in seen:
            return
        seen.add(signature)
        result.append(Purchase(tuple(ids), sum(p.points for p in ps), sum(p.slots for p in ps),
                               sum(p.orders.get("REGULAR", 0) for p in ps), curated, formation,
                               tuple(gunfighter_tier(p) for p in ps)))

    for ids in index.values():
        add(ids)
    for candidate in catalog_candidates(snapshot, army.id, statuses={"approved", "tentative", "conditional"}
                                        if allow_tentative else {"approved"}):
        ids = tuple(m.profile_id for m in candidate.configuration.members for _ in range(m.quantity))
        for form in candidate.formations:
            add(ids, candidate, form)
    return tuple(result)


STRATEGIES = ("balanced", "fireteam", "specialists", "heavy attack", "order efficiency")


def is_specialist(profile):
    return any(profile.has(s) for s in ("Doctor", "Engineer", "Forward Observer",
                                        "Specialist Operative", "Paramedic", "Hacker")) or any(
        "Hacking Device" in (i.name or "") for i in (*profile.base_equipment, *profile.option_equipment))


def specialist_credit(domains):
    return min(3, domains) + .25 * min(2, max(0, domains - 3))


def priority(purchase, value, army, request, strategy, rng, current, units, has_lt, required, prior_units, attack_tiers=(), matchup_bias=None):
    ps = [army.profiles[k] for k in purchase.profiles]
    incoming = Counter(purchase.profiles)
    added = Counter(p.unit_id for p in ps if p.slots)
    missing = sum(min(max(0, n - current[k]), incoming[k]) for k, n in request.mandatory_profiles.items())
    missing += sum(min(max(0, n - units[k]), added[k]) for k, n in request.mandatory_units.items())
    lt = any(p.orders.get("LIEUTENANT") for p in ps)
    if has_lt and lt:
        # Curated packages may reuse an existing Lieutenant.
        if not purchase.curated or not any(current[p.id] for p in ps if p.orders.get("LIEUTENANT")):
            return None
    if request.lieutenant and lt and any(p.id != request.lieutenant for p in ps if p.orders.get("LIEUTENANT")):
        return None
    if request.lieutenant and not has_lt and incoming[request.lieutenant]:
        missing += 2
    if not has_lt and not lt and not missing:
        return None
    if required and has_lt and not missing:
        return None
    remaining = request.points - value.points
    # Catalog support may reuse existing bodies, so its quoted gross cost is only a guide.
    if purchase.points > remaining and (not purchase.curated or not any(current[k] for k in incoming)):
        return None
    if not purchase.curated and not any(p.unit_id == 597 for p in ps) and purchase.slots > 15 - value.slots:
        return None
    slots_left = max(1, 15 - value.slots)
    need_orders = max(0, request.min_orders - regular(value))
    aim = remaining / max(1, min(slots_left, max(need_orders, 3)))
    average = purchase.points / max(1, purchase.slots)
    specialists = sum(is_specialist(p) for p in ps)
    existing_specialists = sum(n for k, n in current.items() if is_specialist(army.profiles[k]))
    specialist_gain = specialist_credit(existing_specialists + specialists) - specialist_credit(existing_specialists)
    score = missing * 150 + (30 if lt and not has_lt else 0)
    score += 5 * min(need_orders, purchase.orders) - abs(average - aim) * .55
    score += 3 * specialist_gain + (4 if purchase.curated else 0)
    if 2 not in attack_tiers and 2 in purchase.attack_tiers:
        score += 32
    elif sum(t > 0 for t in attack_tiers) < 2 and any(purchase.attack_tiers):
        score += 18
    if purchase.curated and purchase.curated.status != "approved":
        score -= 4
    score -= sum(units[p.unit_id] for p in ps) * 2
    score -= sum(prior_units[p.unit_id] for p in ps) * 3
    if strategy == "fireteam" and purchase.formation:
        score += 5 * len(purchase.formation.choices)
    if strategy == "specialists":
        score += 5 * specialist_gain
    if strategy == "heavy attack":
        score += sum(6 * t for t in purchase.attack_tiers)
    if strategy == "order efficiency":
        score += 5 * purchase.orders - average * .12
    if matchup_bias:
        score += max((matchup_bias.get(p.id,0.) for p in ps),default=0.)
    return score + rng.uniform(0, 22)


def candidate_edit(draft, purchase, group, snapshot):
    prefix = f"generated:{draft.revision}:{len(draft.troopers)}"
    existing = {b.id for b in draft.blocks} | {t.id for t in draft.troopers}
    while any(key == prefix or key.startswith(prefix + ":") for key in existing):
        prefix += ":new"
    if purchase.curated:
        c, form = purchase.curated, purchase.formation
        return configuration_edit(draft, SelectConfiguration(
            expected_revision=draft.revision, block_id=c.block_id,
            configuration_id=c.configuration.id, instance_id=prefix, group=group,
            formations=form.choices, families=form.families, opt_in=c.status in {"tentative", "conditional"}), snapshot)
    return Edit(expected_revision=draft.revision, put_troopers=tuple(
        Trooper(id=f"{prefix}:{i}", profile_id=p, group=group)
        for i, p in enumerate(purchase.profiles)))


def breakdown(draft, snapshot, analysis, collection, strategy, opponent=None):
    assessment = assess(draft, snapshot)
    combat = combat_report(draft, snapshot, assessment)
    economy = order_economy(draft,snapshot,assessment,combat)
    fireteams = team_report(draft,snapshot,assessment,combat,economy)
    good = [f"{regular(analysis)} flexible Regular Orders; {analysis.slots} purchased slots.",
            f"{len(assessment.specialists)} specialist providers; {len(draft.teams)} Fireteams."]
    bad = []
    good.extend(f"{c.label}: {c.usable} usable providers" for c in assessment.coverage if c.status == "covered")
    bad.extend(f"{c.label}: {c.status}" for c in assessment.coverage if c.status in {"thin", "missing", "unavailable", "unknown"})
    bad.extend(assessment.critical)
    bad.extend(d.message for d in analysis.diagnostics if d.severity == "tactical")
    if collection.missing:
        bad.append(f"{collection.missing} physical bodies unresolved in the collection.")
    if collection.conditional:
        bad.append(f"{collection.conditional} conditional proxies require clear representation.")
    score = (analysis.points * .25 + regular(analysis) * 3 + specialist_credit(len(next(c for c in assessment.coverage if c.id == "specialists").independent_domains)) * 2
             + sum(c.status == "covered" for c in assessment.coverage) * 2
             - collection.missing * 4 - collection.conditional)
    primary = next(c for c in assessment.coverage if c.id == "primary")
    routes = next(c for c in assessment.coverage if c.id == "attack_routes")
    if primary.status != "omitted" and not primary.independent_domains:
        score -= 24
        bad.append("No usable primary gunfighter identified.")
    if routes.status != "omitted" and len(routes.independent_domains) < 2:
        score -= 12
        bad.append("Fewer than two independent usable attack routes.")
    score += combat.score + economy.score + fireteams.score
    bad.extend(fireteams.warnings)
    good.append(f"Fireteam structural quality: {fireteams.score:.2f}.")
    good.append(f"Planned activation coverage: {economy.funded_total}/{economy.demand_total}; {economy.restricted_used} restricted Orders allocated.")
    bad.extend(economy.warnings)
    if combat.primary:
        good.append(f"Modelled shooting quality: {combat.score:.2f} (fixed matchup benchmark).")
    if combat.unsupported_attackers:
        bad.append("Some assigned attack providers lack a supported rolled weapon mode.")
    if opponent:
        matchup = opponent_report(draft,snapshot,assessment,opponent)
        score += matchup.score
        good.append(f"Opponent-specific quality: {matchup.score:.2f}.")
    return score, tuple(dict.fromkeys(good)), tuple(dict.fromkeys(bad))


def generate(source: ArmyList, request: GenerationRequest, snapshot: Snapshot,
             collection: CollectionEngine, *, opponent=None) -> GenerationResult:
    if source.revision != request.expected_revision or source.snapshot_revision != snapshot.revision:
        raise ValueError("The source list or snapshot changed; reload before generating.")
    if request.expected_inventory_revision and request.expected_inventory_revision != collection.revision:
        raise ValueError("Inventory changed; reload before generating.")
    army = snapshot.armies[source.army_id]
    minimum = max(0, request.points - 5) if request.min_points is None else request.min_points
    if minimum > request.points:
        raise ValueError("Minimum points cannot exceed the points cap.")
    if any(k not in army.units or not 1 <= n <= 15 for k, n in request.mandatory_units.items()):
        raise ValueError("Mandatory units must be roster unit IDs with quantities 1–15.")
    if any(k not in army.profiles or not army.profiles[k].slots or not 1 <= n <= 15
           for k, n in request.mandatory_profiles.items()):
        raise ValueError("Mandatory profiles must be purchasable roster profiles with quantities 1–15.")
    if request.lieutenant and (request.lieutenant not in army.profiles
                              or not army.profiles[request.lieutenant].orders.get("LIEUTENANT")):
        raise ValueError("Select an exact Lieutenant profile from this army.")
    base = (new_draft(snapshot, source.army_id, source.format_id, source.name, include_defaults=False)
            if request.empty else source)
    preferences = source.collection.model_copy(update={
        "mode": request.collection_mode or source.collection.mode,
        "allow_conditional": source.collection.allow_conditional if request.allow_conditional is None else request.allow_conditional,
        "assignments": {} if request.empty else source.collection.assignments,
        "inventory_revision": collection.revision})
    base = base.model_copy(update={"collection": preferences})
    initial = analyze(base, snapshot)
    if blockers := search_blockers(initial, base, snapshot):
        raise ValueError("Resolve source roster issues before generation: " + "; ".join(d.message for d in blockers))
    if initial.points > request.points or initial.swc_spent - initial.swc_bonus > request.swc:
        raise ValueError("Existing purchases exceed the requested limits.")
    if preferences.mode != "unrestricted" and collection.assess(base).summary.missing:
        raise ValueError("Existing purchases cannot be represented in the selected collection mode.")
    if request.lieutenant and any(army.profiles[t.profile_id].orders.get("LIEUTENANT")
                                 and t.profile_id != request.lieutenant for t in base.troopers):
        raise ValueError("Existing Lieutenant differs from the required profile; generation preserves existing purchases.")
    pool = purchases(snapshot, army, request.allow_tentative)
    if preferences.mode != "unrestricted":
        # Cheap necessary test before the more expensive whole-roster assignment.
        # Whole-list matching still decides conflicts, peripherals and locked bodies.
        def represented(profile_id):
            return any(collection.usable(c, preferences) for c in collection.profile_choices(
                profile_id, any(k.startswith("local/") for k in preferences.local_approvals)))
        eligible = {p for item in pool for p in item.profiles if represented(p)}
        pool = tuple(item for item in pool if set(item.profiles) <= eligible)
    matchup_bias = {k:profile_bias(army.profiles[k],opponent) for k in {p for item in pool for p in item.profiles}} if opponent else None
    rng = Random(request.seed)
    results = []
    signatures = []
    evaluated = 0
    budget = request.attempts * 450
    for attempt in range(request.attempts):
        strategy = STRATEGIES[(request.strategy_offset + attempt) % len(STRATEGIES)]
        draft, value = base, initial
        for step in range(24):
            if (value.points >= minimum and value.points <= request.points and regular(value) >= request.min_orders
                    and not deficits(draft, army, request)):
                final = analyze(draft, snapshot, complete=True)
                if search_valid(final, draft, snapshot, complete=True):
                    report = collection.assess(draft)
                    if preferences.mode == "unrestricted" or not report.summary.missing:
                        composition = Counter(army.profiles[t.profile_id].unit_id for t in draft.troopers
                                              if army.profiles[t.profile_id].slots)
                        # Ignore combat-group swaps and loadout-only variants.
                        if all(sum((composition - old).values()) + sum((old - composition).values()) >= 3
                               for old in signatures):
                            suffix = f" — {strategy} {attempt + 1}"
                            name = (source.name or army.name)[:120 - len(suffix)] + suffix
                            named = draft.model_copy(update={"name": name})
                            try:
                                exported = encode_army(named, snapshot)
                            except ValueError:
                                pass
                            else:
                                named = collection.persist(named, report)
                                score, strengths, weaknesses = breakdown(named, snapshot, final, report.summary, strategy, opponent)
                                results.append(GeneratedCandidate(draft=named, analysis=final, collection=report.summary,
                                    army=exported, regular_orders=regular(final), score=score, strategy=strategy,
                                    strengths=strengths, weaknesses=weaknesses))
                                signatures.append(composition)
                                break
            if (evaluated >= budget or value.points >= request.points
                    or value.slots >= snapshot.formats[draft.format_id].slots):
                break
            current, units = counts(draft, army)
            has_lt = any(army.profiles[k].orders.get("LIEUTENANT") for k in current)
            required = deficits(draft, army, request)
            prior_units = Counter()
            for composition in signatures:
                prior_units.update(composition)
            attack_tiers = attack_domain_tiers(draft, snapshot, army)
            ranked = [(score, item) for item in pool
                      if (score := priority(item, value, army, request, strategy, rng, current, units,
                                             has_lt, required, prior_units, attack_tiers, matchup_bias)) is not None]
            ranked.sort(key=lambda row: row[0], reverse=True)
            # Reserve a shortlist of inexpensive standalone fillers even when
            # high-scoring curated packages dominate the main ranking.
            main = ranked[:80]
            selected_ids = {id(item) for _, item in main}
            fillers = [(score, item) for score, item in ranked if not item.curated and id(item) not in selected_ids]
            shortlist = main + fillers[:40]
            viable = []
            for score, item in shortlist:
                if evaluated >= budget:
                    break
                capacities = snapshot.formats[draft.format_id].group_capacities
                # During construction prefer the primary group's initial
                # eight-slot foundation; subsequently direct attackers toward
                # usable pooled Orders and respect explicit block-role preferences.
                preferred = draft.tactical_preferences.group_roles.get(item.curated.category.casefold()) if (
                    item.curated and hasattr(item.curated, "category") and isinstance(item.curated.category,str)) else None
                groups = sorted(value.groups, key=lambda g: (g.slots >= capacities[g.id - 1],
                    preferred is not None and g.id != preferred,
                    (-(g.flexible_regular) if any(item.attack_tiers) and g.slots >= 8 else
                     (g.id != 1 if g.slots < 8 else g.slots)), g.id))
                for group in groups:
                    try:
                        edit = candidate_edit(draft, item, group.id, snapshot)
                        trial = preview(draft, edit, snapshot, value)
                    except ValueError:
                        continue
                    evaluated += 1
                    after = trial.analysis
                    if (not trial.accepted or not search_valid(after, trial.proposed, snapshot) or after.points > request.points
                            or after.swc_spent - after.swc_bonus > request.swc
                            or len(trial.proposed.troopers) <= len(draft.troopers)
                            or not preserved(base, trial.proposed)):
                        continue
                    if preferences.mode != "unrestricted" and collection.assess(trial.proposed).summary.missing:
                        continue
                    viable.append((score, trial))
                    break
                if len(viable) >= 4:
                    break
            if not viable:
                break
            _, selected = rng.choice(viable[:3]) if attempt else viable[0]
            draft, value = selected.proposed, selected.analysis
        if len(results) >= request.count or evaluated >= budget:
            break
    results.sort(key=lambda r: r.score, reverse=True)
    messages = ["Bounded heuristic search; no claim of optimality or proof of infeasibility.",
                "All returned rosters passed supported purchase checks and Army-code round-trip export. Official I.T.S. Check remains external."]
    if notice := search_coverage_notice(source, snapshot):
        messages.append(notice)
    if request.allow_tentative:
        messages.append("Audited tentative and conditional tactical configurations were explicitly enabled; their tactical status is unchanged.")
    if evaluated >= budget:
        messages.append("The edit-evaluation budget was exhausted; the search is not exhaustive.")
    if len(results) < request.count:
        messages.append(f"Found {len(results)} of {request.count} requested distinct lists. Try more attempts, a wider points range, fewer mandatory purchases or a lower Order target.")
    return GenerationResult(candidates=tuple(results), attempts=attempt + 1, evaluated=evaluated,
                            messages=tuple(messages))
