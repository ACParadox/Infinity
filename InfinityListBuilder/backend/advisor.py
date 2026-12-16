"""Score bounded, validated edit alternatives against the same saved army."""

from collections import Counter
from decimal import Decimal
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from typing import Literal

from pydantic import Field

from .capability_analysis import Assessment, Conditions, FEATURES, assess, roster_evidence
from .catalog import materialize
from .edits import Preview, new_draft, order_totals, preview
from .combat import combat_report
from .fireteam_tactics import team_report
from .order_economy import order_economy
from .models import ArmyList, Diagnostic, Edit, Record, Snapshot, TacticalPreferences
from .personal import marked_entries
from .recommendations import (
    BudgetTarget, SelectConfiguration, catalog_candidates, configuration_edit, core_extensions,
    curated_budget, meets_target, recommendation_rank,
)
from .rules import Analysis, analyze
from .workspace import WorkspaceAction, curated_options, plan, transfer_destinations


class AdvisorPolicy(Record):
    version: Literal[1]
    weights: dict[str, float]
    focus: dict[str, float]
    budget: dict[str, Decimal]
    search: dict[str, int]


class Factor(Record):
    id: str
    points: float
    reason: str


class CapabilityChange(Record):
    id: str
    label: str
    kind: str
    before_providers: tuple[str, ...]
    after_providers: tuple[str, ...]
    before_domains: int
    after_domains: int
    before_usable: int
    after_usable: int
    before_groups: tuple[int, ...]
    after_groups: tuple[int, ...]
    access_moves: tuple[tuple[str, int, int], ...] = ()
    dependencies: tuple[str, ...] = ()


class Resource(Record):
    points: int
    swc: Decimal
    swc_bonus: Decimal
    slots: int
    orders: dict[str, int]
    allowances: dict[str, int]


class Impact(Record):
    score: float
    base_score: float | None = None
    mission_score: float = 0
    personal_score: float = 0
    factors: tuple[Factor, ...]
    capabilities: tuple[CapabilityChange, ...]
    before: Resource
    after: Resource
    protected_losses: tuple[str, ...]
    weaknesses: tuple[str, ...]
    rule_effects: tuple[str, ...]


class Option(Record):
    title: str
    kind: str
    edit: Edit | None
    preview: Preview | None
    fit: Impact | None
    group: int | None = None
    grade: str | None = None
    status: str | None = None
    members: tuple[str, ...] = ()
    formations: tuple[str, ...] = ()
    team_bonuses: tuple[str, ...] = ()
    competing_teams: tuple[str, ...] = ()
    affected_blocks: tuple[str, ...] = ()
    affected_troopers: tuple[str, ...] = ()
    evidence: str | None = None
    limitation: str | None = None
    standalone: Resource | None = None
    escort_value: tuple[str, ...] = ()


class StressReport(Record):
    baseline: Assessment
    scenario: Assessment
    changes: tuple[CapabilityChange, ...]
    orders: dict[str, int]
    lost_synergies: tuple[str, ...]


class CompareRow(Record):
    label: str
    left: str
    right: str
    different: bool


class BudgetAdvice(Record):
    options: tuple[Option, ...]
    coverage: str | None = None
    audited_variants: int


class RankedBudget(Record):
    mode: Literal["spend_points", "spend_swc", "free_points", "free_swc", "points_for_swc", "swc_for_points"]
    amount: Decimal = Field(default=Decimal(0), ge=0)
    block_id: str | None = None
    trooper_id: str | None = None
    include_partial: bool = False
    max_points: Decimal | None = Field(default=None, ge=0, le=300)
    max_swc: Decimal | None = Field(default=None, ge=0, le=10)


def resources(value: Assessment) -> Resource:
    return Resource(points=value.points, swc=value.swc, swc_bonus=value.swc_bonus, slots=value.slots,
                    orders=order_totals(value), allowances=value.allowances)


def capability_changes(before: Assessment, after: Assessment) -> tuple[CapabilityChange, ...]:
    deltas = []
    for old, new in zip(before.coverage, after.coverage, strict=True):
        left = tuple(sorted({p.trooper_id for p in old.providers}))
        right = tuple(sorted({p.trooper_id for p in new.providers}))
        before_groups = tuple(sorted({p.group for p in old.providers if p.availability == "usable"}))
        after_groups = tuple(sorted({p.group for p in new.providers if p.availability == "usable"}))
        before_conditions = {(p.trooper_id, p.availability, p.condition, p.support_ids) for p in old.providers if p.condition}
        old_groups = {p.trooper_id: p.group for p in old.providers if p.availability == "usable"}
        moves = tuple((p.trooper_id, old_groups[p.trooper_id], p.group) for p in new.providers
                      if p.availability == "usable" and p.trooper_id in old_groups and old_groups[p.trooper_id] != p.group)
        dependencies = tuple(dict.fromkeys(
            f"{p.name}: {p.condition}" for p in new.providers if p.condition
            and (p.trooper_id, p.availability, p.condition, p.support_ids) not in before_conditions))
        if not left and right:
            kind = "first_provider"
        elif left and not right:
            kind = "lost_capability"
        elif len(new.independent_domains) > len(old.independent_domains):
            kind = "independent_backup" if old.independent_domains else "enabled_provider"
        elif len(new.independent_domains) < len(old.independent_domains):
            kind = "lost_independence"
        elif before_groups != after_groups or moves:
            kind = "group_access"
        elif len(right) > len(left):
            kind = "shared_redundancy"
        elif len(right) < len(left):
            kind = "redundant_provider_removed"
        elif dependencies:
            kind = "new_dependency"
        elif left != right or old.status != new.status:
            kind = "provider_changed"
        else:
            continue
        deltas.append(CapabilityChange(id=old.id, label=old.label, kind=kind, before_providers=left,
                                       after_providers=right, before_domains=len(old.independent_domains),
                                       after_domains=len(new.independent_domains), before_usable=old.usable,
                                       after_usable=new.usable, before_groups=before_groups,
                                       after_groups=after_groups, access_moves=moves, dependencies=dependencies))
    return tuple(deltas)


def rank(before: Assessment, after: Assessment, draft: ArmyList, snapshot: Snapshot, policy: AdvisorPolicy,
         proposed: ArmyList | None = None) -> Impact:
    changes = capability_changes(before, after)
    weights = policy.weights
    factors = []

    def factor(id_, value, reason):
        if value:
            factors.append(Factor(id=id_, points=round(value, 3), reason=reason))

    mapping = {"first_provider": "first", "independent_backup": "independent", "enabled_provider": "independent",
               "shared_redundancy": "dependent", "lost_capability": "last_lost",
               "lost_independence": "redundant_lost", "redundant_provider_removed": "redundant_lost"}
    protected = []
    for change in changes:
        if change.id in draft.protected_capabilities and (
                change.before_domains > change.after_domains or (change.before_providers and not change.after_providers)):
            protected.append(change.label)
            factor("protected_loss", weights["protected_loss"], f"Reduces protected {change.label}")
        if change.id in draft.intentional_omissions:
            continue
        importance = policy.focus.get(change.id, 0)
        if choose := mapping.get(change.kind):
            if choose == "first" and not change.after_usable:
                choose = "conditional_first"
            weight = weights["last_lost"] if change.kind == "lost_independence" and not change.after_domains else weights[choose]
            factor(choose, weight * importance, f"{change.label}: {change.kind.replace('_', ' ')}")
        group_delta = len(set(change.after_groups) - set(change.before_groups)) - len(
            set(change.before_groups) - set(change.after_groups))
        if change.kind == "group_access":
            factor("group_access", weights["group_access"] * importance * group_delta,
                   f"{change.label} access shifts across Combat Groups")
    left = {item.id: item for item in before.synergies}
    right = {item.id: item for item in after.synergies}
    for id_ in sorted(left.keys() | right.keys()):
        old = left.get(id_)
        new = right.get(id_)
        old_value = (1 if old.availability == "usable" else .5) if old else 0
        new_value = (1 if new.availability == "usable" else .5) if new else 0
        if id_ == "hacking-network" and "projection" in draft.intentional_omissions:
            continue
        if id_.startswith("tagcom") and "tagcom" in draft.intentional_omissions:
            continue
        value = (new_value - old_value) * weights["synergy_enabled" if new_value > old_value else "synergy_disabled"]
        factor("synergy", abs(value) if new_value > old_value else -abs(value),
               f"{(new or old).label}: {'improves' if new_value > old_value else 'declines'} under the assumptions")
    orders_delta = sum(g.flexible_regular for g in after.groups) - sum(g.flexible_regular for g in before.groups)
    factor("orders", max(-3, min(3, orders_delta)) * weights["flexible_orders"],
           f"{orders_delta:+d} flexible Regular Orders")
    before_team = {t.id: t.level for t in before.teams}
    after_team = {t.id: t.level for t in after.teams}
    team_delta = sum(after_team.values()) - sum(before_team.values())
    if proposed is None:
        factor("team_level", max(-2, min(2, team_delta)) * weights["team_level"],
               f"{team_delta:+d} total Fireteam levels")
    army = snapshot.armies[draft.army_id]
    for bucket in sorted(before.allowances.keys() | after.allowances.keys()):
        if army.allowances.get(bucket) is not None:
            delta = after.allowances.get(bucket, 0) - before.allowances.get(bucket, 0)
            factor("scarce_allowance", delta * weights["scarce_allowance"],
                   f"{delta:+d} capped {bucket} allowance")
    points = after.points - before.points
    swc = after.swc - after.swc_bonus - before.swc + before.swc_bonus
    factor("cost", -points / max(1, weights["points_per_step"]), f"{points:+d} list points")
    factor("swc", -float(swc) * weights["swc_cost"], f"{swc:+f} net SWC")
    maximum_before = max((entry.points for entry in before.teams if entry.level), default=0)
    maximum_after = max((entry.points for entry in after.teams if entry.level), default=0)
    if proposed is None and maximum_after > maximum_before:
        factor("concentration", weights["concentration"] * (maximum_after - maximum_before) / 50,
               f"Largest linked purchase grows from {maximum_before} to {maximum_after} points")
    if proposed:
        previous_combat = combat_report(draft, snapshot, before)
        next_combat = combat_report(proposed, snapshot, after)
        previous_economy = order_economy(draft, snapshot, before, previous_combat)
        next_economy = order_economy(proposed, snapshot, after, next_combat)
        factor("order_economy", next_economy.score - previous_economy.score,
               f"Funded planned activations {previous_economy.funded_total}/{previous_economy.demand_total} → "
               f"{next_economy.funded_total}/{next_economy.demand_total}; shared restricted resources counted once")
        factor("combat_quality", next_combat.score - previous_combat.score,
               f"Modelled gunfighter/ARO quality {previous_combat.score:.2f} → {next_combat.score:.2f} (fixed matchups)")
        old_teams = team_report(draft,snapshot,before,previous_combat,previous_economy)
        new_teams = team_report(proposed,snapshot,after,next_combat,next_economy)
        def weighted_team_value(report):
            # Retain the existing configurable advisor weights. The default
            # policy (team_level=1, movement_mismatch=-1, concentration=-1)
            # leaves the structural model unchanged.
            return sum(f.score * (-weights.get("movement_mismatch", -1) if f.name == "movement_mismatch"
                                  else -weights.get("concentration", -1) if f.name == "concentration"
                                  else weights.get("team_level", 1))
                       for team in report.teams for f in team.factors)
        factor("fireteam_quality", weighted_team_value(new_teams)-weighted_team_value(old_teams),
               f"Fireteam role fit and structural value {old_teams.score:.2f} → {new_teams.score:.2f}")
    weaknesses = tuple(dict.fromkeys((*after.critical, *(x.label + " missing" for x in after.coverage
        if x.status == "missing" and x.id in policy.focus))))
    effects = tuple([f"New consideration: {value}" for value in after.advice if value not in before.advice]
                    + [f"No longer flagged: {value}" for value in before.advice if value not in after.advice])
    return Impact(score=round(sum(item.points for item in factors), 3), factors=tuple(factors), capabilities=changes,
                  before=resources(before), after=resources(after), protected_losses=tuple(protected),
                  weaknesses=weaknesses, rule_effects=effects)


def changed_items(before: ArmyList, after: ArmyList, kind: str):
    left = {item.id: item for item in getattr(before, kind)}
    right = {item.id: item for item in getattr(after, kind)}
    return tuple(sorted(id_ for id_ in left.keys() | right.keys() if left.get(id_) != right.get(id_)))


class Advisor:
    def __init__(self, snapshot: Snapshot, policy: AdvisorPolicy | None = None, planning=None):
        self.snapshot = snapshot
        self.planning = planning
        path = Path(__file__).resolve().parents[1] / "data" / "advisor.json"
        self.policy = policy or AdvisorPolicy.model_validate_json(path.read_bytes())
        self.evidence = {army.id: roster_evidence(army, snapshot.revision) for army in snapshot.armies.values()}
        self.cached_baseline = lru_cache(maxsize=64)(self._baseline)
        self.cached_next = lru_cache(maxsize=24)(self._next)

    def _baseline(self, document):
        draft = ArmyList.model_validate_json(document)
        official = analyze(draft, self.snapshot)
        return official, assess(draft, self.snapshot, official=official, evidence=self.evidence.get(draft.army_id))

    def baseline(self, draft):
        # Free-form notes and list identity cannot change provider evidence.
        normalized = draft.model_copy(update={"revision": 0, "name": "", "game_notes": (),
            "mission": "all-comers", "mission_revision": None, "game_plan": "balanced",
            "tactical_preferences": TacticalPreferences()})
        official, assessment = self.cached_baseline(normalized.model_dump_json())
        return official, assessment.model_copy(update={"revision": draft.revision})

    def decorate(self, draft: ArmyList, evaluated: Preview, before: Assessment | None = None):
        if not evaluated.accepted:
            return evaluated, None
        before = before or self.baseline(draft)[1]
        after = assess(evaluated.proposed, self.snapshot, official=evaluated.analysis, evidence=self.evidence[draft.army_id])
        ranked_draft = draft
        if self.planning:
            state = self.planning.library.read()
            preferences = self.planning.preferences(draft, state)
            ranked_draft = self.planning.protected_context(draft, preferences)
        fit = rank(before, after, ranked_draft, self.snapshot, self.policy, evaluated.proposed)
        if self.planning:
            mission, personal = self.planning.layers(ranked_draft, evaluated.proposed, before, after, fit, preferences, state)
            mission_score, personal_score = (round(sum(points for points, _ in rows), 3) for rows in (mission, personal))
            fit = fit.model_copy(update={"base_score": fit.score, "mission_score": mission_score, "personal_score": personal_score,
                "score": round(fit.score + mission_score + personal_score, 3),
                "factors": (*fit.factors, *(Factor(id=kind, points=points, reason=reason) for kind, rows in
                                           (("mission", mission), ("personal", personal)) for points, reason in rows))})
        blockers = tuple(Diagnostic(code="protected-capability", severity="tactical",
                                    message=f"Change reduces protected {name}. Clear its protection to proceed.")
                         for name in fit.protected_losses)
        value = evaluated.model_copy(update={"tactical": fit.model_dump(mode="json"),
                                             "accepted": not blockers, "blockers": blockers})
        return value, fit

    def option(self, draft, kind, title, edit, evaluated, before, **extra):
        value, fit = self.decorate(draft, evaluated, before)
        if not value.accepted and not extra.get("limitation"):
            extra["limitation"] = " ".join(issue.message for issue in value.blockers) or None
        return Option(title=title, kind=kind, edit=edit if value.accepted else None, preview=value, fit=fit,
                      affected_blocks=changed_items(draft, value.proposed, "blocks"),
                      affected_troopers=changed_items(draft, value.proposed, "troopers"), **extra)

    def stress(self, draft, conditions):
        official, baseline = self.baseline(draft)
        scenario = assess(draft, self.snapshot, conditions, official, self.evidence[draft.army_id])
        before, after = order_totals(baseline), order_totals(scenario)
        surviving = {(link.id, link.availability) for link in scenario.synergies}
        return StressReport(baseline=baseline, scenario=scenario, changes=capability_changes(baseline, scenario),
                            orders={key: after.get(key, 0) - before.get(key, 0) for key in sorted(before.keys() | after.keys())
                                    if after.get(key, 0) != before.get(key, 0)},
                            lost_synergies=tuple(link.label for link in baseline.synergies
                                                 if (link.id, link.availability) not in surviving))

    def opportunity(self, draft, profile_id, group, role=None, opt_in=False, limit=48, replace_block=None):
        official, before = self.baseline(draft)
        army = self.snapshot.armies[draft.army_id]
        if profile_id not in army.profiles:
            raise ValueError("Choose an exact key profile in the current roster.")
        if replace_block:
            block = next((block for block in draft.blocks if block.id == replace_block), None)
            if block is None or not any(t.profile_id == profile_id and t.id in block.member_ids for t in draft.troopers):
                raise ValueError("The block being compared must reference that exact purchased profile.")
            group = block.group
            if not role and block.role.casefold() != "independent":
                role = block.role.casefold().replace(" ", "_")
        options = []
        pool = catalog_candidates(self.snapshot, draft.army_id, profile_id=profile_id, category=role,
                                  statuses={"approved", "conditional", "tentative"} if opt_in else {"approved"})
        for candidate in pool:
            config = candidate.configuration
            if profile_id not in {member.profile_id for member in config.members}:
                continue
            for index, formation in enumerate(candidate.formations):
                if len(options) >= limit:
                    return tuple(options)
                selection = SelectConfiguration(expected_revision=draft.revision, block_id=candidate.block_id,
                                                configuration_id=config.id,
                                                instance_id=f"compare:{draft.revision}:{config.id}:{index}"[:80],
                                                formations=formation.choices, families=formation.families, group=group,
                                                role=role, opt_in=opt_in)
                declared = tuple((f"{army.teams[formation.families.get(team.id, team.family_id)].name} "
                                  f"{formation.choices[team.id]} · FT{formation.levels.get(team.id, 0)}")
                                 for team in config.fireteams)
                bonuses = tuple(dict.fromkeys(bonus for level in formation.levels.values()
                                               for bonus in self.snapshot.rules.fireteam_bonuses[:level]))
                names = tuple(f"{member.quantity}× {member.label}" for member in config.members)
                levels = set(member for team in config.fireteams for member in team.member_ids)
                escort = tuple(f"{member.label}: {'shares the Fireteam domain' if member.id in levels else 'independent purchase'}"
                               + (f' · {", ".join(member.tactical_tags[:3])}' if member.tactical_tags else '')
                               for member in config.members if member.profile_id != profile_id)
                package_troops, package_teams = materialize(config, formation.choices, group, "package",
                                                           families=formation.families)
                package = new_draft(self.snapshot, draft.army_id, draft.format_id, include_defaults=False).model_copy(update={
                    "troopers": package_troops, "teams": package_teams})
                package_rules = analyze(package, self.snapshot)
                standalone = Resource(points=formation.points, swc=formation.swc_spent, swc_bonus=formation.swc_bonus,
                                      slots=formation.slots, orders=order_totals(package_rules),
                                      allowances=package_rules.allowances_used)
                meta = dict(group=group, grade=candidate.rating, status=candidate.status, members=names,
                            formations=declared or ("Independent",), team_bonuses=bonuses, evidence=config.source.path,
                            standalone=standalone, escort_value=escort)
                try:
                    if replace_block:
                        changes = curated_options(draft, replace_block, self.snapshot, opt_in,
                                                  catalog_id=candidate.block_id, config_id=config.id,
                                                  choices=formation.choices, families=formation.families, include_current=True)
                        if not changes:
                            raise ValueError("The selected block is locked or cannot be replaced by this configuration.")
                        change = changes[0]
                        edit, evaluated = change.edit, change.preview
                        if change.label == "Current configuration":
                            options.append(Option(title=candidate.title, kind="current", edit=None, preview=evaluated,
                                                  fit=rank(before, before, draft, self.snapshot, self.policy), **meta))
                            continue
                    else:
                        edit = configuration_edit(draft, selection, self.snapshot)
                        evaluated = preview(draft, edit, self.snapshot, official)
                except ValueError as exc:
                    options.append(Option(title=candidate.title, kind="configuration", edit=None, preview=None,
                                          fit=None, limitation=str(exc), **meta))
                    continue
                buckets = {key for issue in evaluated.blockers if issue.code == "team-allowance" for key in issue.entities}
                competing = tuple(t.name + " " + t.formation for t in before.teams
                                  if any(bucket in buckets for current in official.teams if current.id == t.id
                                         for bucket in current.allowances))
                options.append(self.option(draft, "configuration", candidate.title, edit, evaluated, before,
                                           competing_teams=competing,
                                           limitation=" ".join(issue.message for issue in evaluated.blockers) or None, **meta))
        return tuple(options)

    def budget(self, draft, request: RankedBudget, option_limit=12):
        _, before = self.baseline(draft)
        target = BudgetTarget(mode=request.mode, amount=request.amount, block_id=request.block_id,
                              trooper_id=request.trooper_id)
        unbounded = target.model_copy(update={"amount": Decimal(0)}) if request.include_partial else target
        legacy = curated_budget(draft, unbounded, self.snapshot)
        options = []
        for proposal in legacy.suggestions:
            delta = proposal.preview.delta
            if (abs(delta.points) > (request.max_points if request.max_points is not None else self.policy.budget["max_points"])
                    or abs(delta.swc_spent - delta.swc_bonus) > (
                        request.max_swc if request.max_swc is not None else self.policy.budget["max_swc"])):
                continue
            full = meets_target(target, delta)
            swc = delta.swc_spent - delta.swc_bonus
            applicable = swc if target.mode in {"spend_swc", "free_swc", "points_for_swc"} else Decimal(delta.points)
            slack = abs(abs(applicable) - target.amount) if target.amount else Decimal(0)
            selected = proposal.edit.put_blocks[0]
            catalog = self.snapshot.catalogs[draft.army_id].get(selected.template_id)
            config = next((c for c in catalog.configurations if c.id == selected.variant_id), None) if catalog else None
            option = self.option(draft, "budget", proposal.explanation, proposal.edit, proposal.preview, before,
                                 members=tuple(value for value in (proposal.original_profile, proposal.replacement_profile) if value),
                                 evidence=config.source.path if config else None, status=config.status if config else None,
                                 limitation=None if full else "Partial adjustment. This does not meet the requested target.")
            if option.edit:
                options.append((option, slack))
        options.sort(key=lambda item: (item[0].limitation is not None, -item[0].fit.score, item[1], item[0].members))
        return BudgetAdvice(options=tuple(item for item, _ in options[:option_limit]), audited_variants=self.variant_coverage(draft.army_id),
                            coverage=None if options else "No eligible curated single-profile swap meets these limits.")

    @lru_cache(maxsize=16)
    def variant_coverage(self, army_id):
        count = 0
        for block in self.snapshot.catalogs[army_id].values():
            for a, b in combinations((config for config in block.configurations
                                      if config.status in {"approved", "conditional"}), 2):
                left = Counter({key: sum(member.quantity for member in a.members if member.profile_id == key)
                                for key in {member.profile_id for member in a.members}})
                right = Counter({key: sum(member.quantity for member in b.members if member.profile_id == key)
                                 for key in {member.profile_id for member in b.members}})
                if (left - right).total() == 1 and (right - left).total() == 1:
                    count += 1
        return count

    def next_edits(self, draft, all_options=False):
        revision = self.planning.library.read().revision if self.planning else 0
        options = self.cached_next(draft.model_dump_json(), revision)
        return options if all_options else options[:self.policy.search["results"]]

    def _next(self, document, library_revision):
        draft = ArmyList.model_validate_json(document)
        official, before = self.baseline(draft)
        options = []
        state = self.planning.library.read() if self.planning else None
        relevant = ("network_projection", "recovery", "secondary_gunfighter", "cheerleaders",
                    "chain_of_command", "command", "specialist", "primary_gunfighter", "aro")
        mission = self.planning.missions.resolve(draft)[0] if self.planning else None
        if mission and mission.id in {"supplies", "domination", "specialist-intensive", "classified-coverage"}:
            relevant = tuple(dict.fromkeys(("specialist", "midfield_defense", "airborne", *relevant)))
        pool = catalog_candidates(self.snapshot, draft.army_id)
        groups = [g.id for g in draft.groups]
        queue = []
        for category in relevant:
            queue.extend([candidate for candidate in pool if category in candidate.categories][:5])
        source = list({item.configuration.id: item for item in queue}.values())[:self.policy.search["catalog_configurations"]]
        for index, candidate in enumerate(source):
            for group in groups:
                for choice in candidate.formations:
                    if state and any(mark.hidden for mark in marked_entries(state, candidate, draft.army_id, choice)):
                        continue
                    selection = SelectConfiguration(expected_revision=draft.revision, block_id=candidate.block_id,
                                                    configuration_id=candidate.configuration.id,
                                                    instance_id=f"advisor:{draft.revision}:{index}:{group}",
                                                    formations=choice.choices, families=choice.families, group=group)
                    try:
                        edit = configuration_edit(draft, selection, self.snapshot)
                    except ValueError:
                        continue
                    result = preview(draft, edit, self.snapshot, official)
                    if result.accepted and result.analysis.status != "unverified":
                        options.append(self.option(draft, "add", candidate.title, edit, result, before, group=group,
                                                   grade=candidate.rating, status=candidate.status,
                                                   members=tuple(member.label for member in candidate.configuration.members),
                                                   formations=tuple(choice.choices.values()), evidence=candidate.configuration.source.path))
        for block in draft.blocks:
            if block.template_id and not block.locked:
                try:
                    alternatives = curated_options(draft, block.id, self.snapshot, False)
                except ValueError:
                    continue
                for alternative in [a for a in alternatives if a.preview.accepted][:self.policy.search["variants_per_block"]]:
                    options.append(self.option(draft, "variant", alternative.label, alternative.edit,
                                               alternative.preview, before))
        for team in draft.teams:
            if team.formation == "core" and len(team.member_ids) in {3, 4}:
                try:
                    extensions = core_extensions(draft, team.id, self.snapshot)
                except ValueError:
                    continue
                for value in extensions[:self.policy.search["extensions_per_team"]]:
                    options.append(self.option(draft, "extension", value.explanation, value.edit, value.preview, before,
                                               members=(value.replacement_profile,) if value.replacement_profile else ()))
        tagcom = next((item for item in before.coverage if item.id == "tagcom"), None)
        army = self.snapshot.armies[draft.army_id]
        tag_groups = {t.group for t in draft.troopers if army.profiles[t.profile_id].troop_type == 4}
        troops = {t.id: t for t in draft.troopers}
        blocks = {block.id: block for block in draft.blocks}
        if mission and mission.id in {"supplies", "domination", "specialist-intensive"} and len(groups) == 2:
            _, specialists, _ = self.planning.missions.metrics(draft, before)
            orders = {g.id: g.flexible_regular for g in before.groups}
            stronger = max(groups, key=lambda g: (orders.get(g, 0), -g))
            for runner in [r for r in specialists if r.domain == r.id and r.group != stronger
                           and orders.get(stronger, 0) > r.flexible_orders][:4]:
                member = troops[runner.id]
                owner = blocks.get(member.owner_block_id)
                if not owner or owner.locked or member.locked or owner.role.casefold() == "command":
                    continue
                destinations = transfer_destinations(draft, owner, stronger)
                preferred = min(destinations, key=lambda b: (bool(b.member_ids), b.id), default=None)
                request = WorkspaceAction(expected_revision=draft.revision, kind="transfer", id=member.id, group=stronger,
                                          destination=preferred.id if preferred else None)
                try:
                    moves = plan(draft, request, self.snapshot)
                except ValueError:
                    continue
                for move in moves:
                    options.append(self.option(draft, "move", f"Move {runner.name} for mission Order support",
                                               move.edit, move.preview, before, group=stronger))
        for provider in (tagcom.providers if tagcom else ()):
            member = troops[provider.trooper_id]
            owner = blocks.get(member.owner_block_id)
            if provider.availability != "blocked" or not owner or owner.locked or member.locked:
                continue
            for group in sorted(tag_groups - {provider.group}):
                independent = (not owner.linked_team_ids and all(key == member.id or troops[key].parent_id == member.id
                                                                for key in owner.member_ids))
                destinations = transfer_destinations(draft, owner, group)
                preferred = min(destinations, key=lambda item: (bool(item.member_ids), item.id), default=None)
                action = WorkspaceAction(expected_revision=draft.revision, kind="move_block" if independent else "transfer",
                                         id=owner.id if independent else member.id, group=group,
                                         destination=preferred.id if preferred and not independent else None)
                try:
                    changes = plan(draft, action, self.snapshot)
                except ValueError:
                    continue
                for change in changes:
                    if change.preview.accepted:
                        options.append(self.option(draft, "move", f"Move {provider.name} to Group {group} for TAGCom",
                                                   change.edit, change.preview, before, group=group))
        for mode in ("free_points", "free_swc", "spend_points", "spend_swc"):
            options.extend(self.budget(draft, RankedBudget(mode=mode), option_limit=2).options)
        reviewed = [item for item in options if item.edit and item.fit and item.preview and
                    item.fit.score > 0 and item.preview.analysis.status != "unverified"]
        ordered = sorted(reviewed, key=lambda item: (-item.fit.score,
                         recommendation_rank(item.status or "approved", item.grade), item.title, item.group or 0))
        distinct = {}
        for item in ordered:
            key = (item.title, item.group, item.members, item.formations)
            distinct.setdefault(key, item)
        return tuple(distinct.values())


def compare_lists(left_draft: ArmyList, right_draft: ArmyList, left: Assessment, right: Assessment):
    def representation(draft, status):
        names = {t.id: t.profile_id for t in draft.troopers}
        values = {
            "Points": str(status.points), "SWC spent": str(status.swc), "SWC allowance bonus": str(status.swc_bonus),
            "Slots": str(status.slots), "Validation": status.legality,
            "Command": ", ".join(names.get(id_, id_) for id_ in status.command) or "—",
            "Specialists": str(len(status.specialists)), "Independent attack routes": str(len(status.attack_routes)),
            "Independent scoring routes": str(len(status.scoring_routes)),
            "Shared failure risks": " · ".join(status.critical) or "—",
            "Command findings": " · ".join(status.findings.get("Command", ())) or "—",
        }
        for g in status.groups:
            by_kind = Counter()
            for order in g.restricted:
                if order.kind != "irregular":
                    by_kind[order.kind] += order.quantity
            values[f"Group {g.id} Orders"] = (f"{g.flexible_regular} Regular, {g.irregular} Irregular"
                                             + "".join(f", {n} {key}" for key, n in sorted(by_kind.items())))
        for bucket, used in sorted(status.allowances.items()):
            values[f"{bucket.title()} allocation"] = str(used)
        for coverage in status.coverage:
            values[coverage.label] = f"{coverage.usable} usable / {len(coverage.providers)} providers · {coverage.status}"
            if coverage.id in {"primary", "secondary", "dedicated_aro"} and coverage.providers:
                values[coverage.label] += " · " + ", ".join(provider.name for provider in coverage.providers)
        values["Tactical trade-offs"] = " · ".join(status.advice) or "—"
        values["Linked points"] = ", ".join(f"{t.name} FT{t.level} / {t.points} pts" for t in status.teams) or "—"
        return values
    a, b = representation(left_draft, left), representation(right_draft, right)
    return tuple(CompareRow(label=key, left=a.get(key, "—"), right=b.get(key, "—"),
                            different=a.get(key, "—") != b.get(key, "—")) for key in dict.fromkeys((*a, *b)))
