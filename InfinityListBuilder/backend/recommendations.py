"""Catalog discovery, explicit selection and hypothetical list changes."""

from collections import Counter
from decimal import Decimal
from typing import Literal

from pydantic import Field

from .catalog import HISTORICAL, accepted_formations, effective_status, materialize, signature
from .edits import Preview, preview
from .models import (
    ArmyList, BlockTemplate, Configuration, Count, Edit, FormationAudit, Profile,
    Recommendation, Record, SelectedBlock, Snapshot, Source, Trooper,
)
from .rules import analyze
from .tactics import Advice, matches, tactical_advice


class Candidate(Record):
    block_id: str
    title: str
    configuration: Configuration
    categories: tuple[str, ...]
    status: Recommendation
    rating: str | None
    formations: tuple[FormationAudit, ...]
    source_blocks: tuple[str, ...] = ()
    tactical_priority: int = 0
    advice: tuple[Advice, ...] = ()
    availability: tuple["CandidateAvailability", ...] = ()
    personal: bool = False
    personal_rating: str | None = None
    favorite: bool = False
    hidden: bool = False
    personal_note: str = ""
    personal_revision: int | None = None


class CandidateAvailability(Record):
    collection: dict | None = None
    accepted: bool
    points: int | None = None
    net_swc: Decimal | None = None
    reason: str | None = None
    tactical: dict | None = None


class SelectConfiguration(Record):
    expected_inventory_revision: str | None = None
    expected_revision: Count
    block_id: str
    configuration_id: str
    instance_id: str = Field(min_length=1, max_length=80)
    group: int | None = Field(default=None, ge=1)
    role: str | None = None
    formations: dict[str, str] = Field(default_factory=dict)
    families: dict[str, str] = Field(default_factory=dict)
    opt_in: bool = False
    allow_repeat: bool = False
    personal_revision: int | None = None


class Proposal(Record):
    explanation: str
    edit: Edit
    preview: Preview
    original_profile: str | None = None
    replacement_profile: str | None = None
    advice: tuple[Advice, ...] = ()


class BudgetTarget(Record):
    mode: Literal["spend_points", "spend_swc", "free_points", "free_swc", "points_for_swc", "swc_for_points"]
    amount: Decimal = Field(default=Decimal(0), ge=0)
    block_id: str | None = None
    trooper_id: str | None = None


class BudgetResult(Record):
    suggestions: tuple[Proposal, ...]
    coverage: str | None = None


def profile_items(profile: Profile) -> set[str]:
    return {item.name.casefold() for item in (*profile.skills, *profile.base_equipment, *profile.option_equipment,
                                            *profile.base_weapons, *profile.option_weapons) if item.name}


def categories(block: BlockTemplate, config: Configuration) -> tuple[str, ...]:
    return config.categories or block.categories


def recommendation_rank(status: str, rating: str | None) -> tuple:
    label = rating.replace("−", "-") if rating else ""
    grade = ("A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D")
    return (("approved", "conditional", "tentative", "unreviewed").index(status),
            grade.index(label) if label in grade else len(grade))


def oversized_fireteam(config: Configuration) -> bool:
    """Larger Cores are opt-in extensions, never standalone recommendations."""
    quantities = {member.id: member.quantity for member in config.members}
    return any(sum(quantities.get(id_, 0) for id_ in team.member_ids) > 3
               for team in config.fireteams)


def catalog_candidates(
    snapshot: Snapshot, army_id: int, *, category: str | None = None, profile_id: str | None = None,
    unit_id: int | None = None, statuses: set[str] | None = None, rating: str | None = None,
    tag: str | None = None, formation: str | None = None, max_points: int | None = None,
    max_swc: Decimal | None = None,
) -> tuple[Candidate, ...]:
    army = snapshot.armies[army_id]
    candidates = []
    statuses = statuses or {"approved"}
    for block in snapshot.catalogs[army_id].values():
        for config in block.configurations:
            if oversized_fireteam(config):
                continue
            status = effective_status(block, config)
            roles = categories(block, config)
            grade = config.rating or block.rating
            if (status in HISTORICAL or status not in statuses or (category and category not in roles)
                    or (rating and grade != rating)):
                continue
            discovery = set(config.key_profiles or block.key_profiles) | set(block.discover_profiles)
            discovery.update(member.profile_id for member in config.members)
            if profile_id and profile_id not in discovery:
                continue
            if unit_id is not None and not any(id_ in army.profiles and army.profiles[id_].unit_id == unit_id
                                               for id_ in discovery):
                continue
            if tag:
                tags = {item.casefold() for item in config.tactical_tags}
                for member in config.members:
                    tags.update(item.casefold() for item in member.tactical_tags)
                    if member.profile_id in army.profiles:
                        tags.update(profile_items(army.profiles[member.profile_id]))
                if tag.casefold() not in tags:
                    continue
            audited = accepted_formations(snapshot.catalog_audit[army_id][config.id])
            choices = tuple(choice for choice in audited
                            if (not formation or formation in choice.choices.values()
                                or (formation == "solo" and not choice.choices))
                            and (max_points is None or choice.points <= max_points)
                            and (max_swc is None or choice.swc_spent - choice.swc_bonus <= max_swc))
            if choices:
                candidates.append(Candidate(block_id=block.id, title=block.title, configuration=config,
                                            categories=roles, status=status, rating=grade, formations=choices,
                                            source_blocks=(block.id, *block.aliases)))
    candidates.sort(key=lambda c: (*recommendation_rank(c.status, c.rating),
                                   c.configuration.equivalent_to is not None, c.configuration.id))
    seen: dict[tuple, tuple[Candidate, FormationAudit]] = {}
    for candidate in candidates:
        for variant in candidate.formations:
            key = signature(candidate.configuration, variant.choices, variant.families)
            if key not in seen:
                seen[key] = (candidate, variant)
            else:
                canonical, selected_form = seen[key]
                if variant.authored and not selected_form.authored and candidate.status == canonical.status:
                    canonical, candidate_metadata = candidate, canonical
                    selected_form = variant
                else:
                    candidate_metadata = candidate
                seen[key] = (canonical.model_copy(update={
                    "categories": tuple(dict.fromkeys((*canonical.categories, *candidate_metadata.categories))),
                    "source_blocks": tuple(dict.fromkeys((*canonical.source_blocks, *candidate_metadata.source_blocks))),
                }), selected_form)
    combined = {}
    for candidate, equivalent_form in seen.values():
        config = candidate.configuration
        if config.id in combined:
            previous = combined[config.id]
            candidate = previous.model_copy(update={
                "formations": (*previous.formations, equivalent_form),
                "categories": tuple(dict.fromkeys((*previous.categories, *candidate.categories))),
                "source_blocks": tuple(dict.fromkeys((*previous.source_blocks, *candidate.source_blocks))),
            })
        else:
            candidate = candidate.model_copy(update={"formations": (equivalent_form,)})
        combined[config.id] = candidate
    return tuple(combined.values())


def find_configuration(snapshot: Snapshot, army_id: int, block_id: str, config_id: str):
    block = snapshot.catalogs.get(army_id, {}).get(block_id)
    if block:
        for config in block.configurations:
            if config.id == config_id:
                return block, config
    raise ValueError("The block and configuration combination does not exist.")


def configuration_edit(draft: ArmyList, request: SelectConfiguration, snapshot: Snapshot) -> Edit:
    block, config = find_configuration(snapshot, draft.army_id, request.block_id, request.configuration_id)
    if oversized_fireteam(config):
        raise ValueError("Select a three-member Core, then add each optional member through Core extensions.")
    status = effective_status(block, config)
    if status in HISTORICAL or (status != "approved" and not request.opt_in):
        raise ValueError("The recommendation is historical or requires explicit opt-in.")
    audit = snapshot.catalog_audit[draft.army_id][config.id]
    choices = accepted_formations(audit)
    if not any(choice.choices == request.formations and choice.families == request.families for choice in choices):
        raise ValueError("Select an explicit audited formation for every Fireteam.")
    role_options = categories(block, config)
    role = request.role or next(iter(role_options), "custom")
    if request.role and request.role not in role_options:
        equivalents = catalog_candidates(snapshot, draft.army_id, category=request.role,
                                         statuses={"approved", "conditional", "tentative", "unreviewed"}
                                         if request.opt_in else {"approved"})
        if not any(signature(candidate.configuration, other.choices, other.families)
                   == signature(config, request.formations, request.families)
                   for candidate in equivalents for other in candidate.formations):
            raise ValueError("The selected configuration is not indexed under that role.")
    if draft.army_id == 302 and (
        block.id in {"CHA-CH-04", "CHA-CH-09"} or (block.id == "CHA-WB-11" and role == "cheerleaders")
    ) and not any(t.profile_id == "302/259/1/1/2" for t in draft.troopers):
        raise ValueError("This Caledonia catalog recommendation requires Wallace as Lieutenant.")
    return purchase_configuration(draft, request, snapshot, config, role_options, role, block.id)


def purchase_configuration(draft: ArmyList, request: SelectConfiguration, snapshot: Snapshot, config: Configuration,
                           role_options, role: str, template_id: str | None, personal_source: Source | None = None) -> Edit:
    group = request.group or config.preferred_group or 1
    command = next((item for item in draft.blocks if item.role.casefold() == "command"), None)
    command_target = command if "command" in role_options else None
    placeholder = next((item for item in draft.blocks
                        if item.role.casefold() == role.casefold() and item.group == group
                        and not item.member_ids and not item.template_id and not item.locked), None)
    target = command_target or placeholder
    block_id = target.id if target else request.instance_id
    army = snapshot.armies[draft.army_id]
    linked = {key for team in draft.teams for key in team.member_ids}
    reuse = {}
    support = {entry.member_id for entry in config.required_support}
    claimed = set()
    for member in config.members:
        profile = army.profiles[member.profile_id]
        if member.quantity != 1 or (member.id not in support and not profile.orders.get("LIEUTENANT")):
            continue
        existing = next((item for item in draft.troopers if item.profile_id == member.profile_id
                         and item.id not in linked and item.id not in claimed and item.parent_id is None
                         and (item.group == group or (member.id in support and profile.unit_id != 146))), None)
        if existing is not None:
            reuse[member.id] = existing
            claimed.add(existing.id)
    prefix = f"{block_id}:{request.instance_id}" if personal_source else block_id
    troops, teams = materialize(config, request.formations, group, prefix, reuse, request.families)
    existing_ids = {item.id for item in draft.troopers}
    purchased = tuple(item for item in troops if item.id not in {t.id for t in reuse.values()})
    if any(item.id in existing_ids for item in purchased):
        raise ValueError("The requested instance ID has already been used.")
    if any(team.id in {item.id for item in draft.teams} for team in teams):
        raise ValueError("The requested Fireteam ID has already been used.")
    if any(item.id == block_id and (item != target or item.template_id or item.personal_source or item.linked_team_ids
                                   or not set(item.member_ids) <= {t.id for t in reuse.values()})
           for item in draft.blocks):
        raise ValueError("The destination block is populated or already has that ID.")
    for selected in draft.blocks:
        if (personal_source and selected.personal_source == personal_source and not request.allow_repeat):
            raise ValueError("This personal template revision is already selected.")
        if request.allow_repeat or not selected.template_id or not selected.variant_id:
            continue
        _, other = find_configuration(snapshot, draft.army_id, selected.template_id, selected.variant_id)
        actual_teams = {team.id.removeprefix(f"{selected.id}:"): team.formation for team in draft.teams
                        if team.id in selected.linked_team_ids}
        families = {team.id.removeprefix(f"{selected.id}:"): team.family_id for team in draft.teams
                    if team.id in selected.linked_team_ids}
        if set(actual_teams) == {t.id for t in other.fireteams} and (
                signature(other, actual_teams, families) == signature(config, request.formations, request.families)):
            raise ValueError("An equivalent configuration is already selected. Explicitly allow a repeat to buy it again.")
    selected = SelectedBlock(id=block_id, role="Command" if command_target else role, group=group,
                             member_ids=tuple(item.id for item in troops), template_id=template_id,
                             variant_id=config.id if template_id else None, personal_source=personal_source,
                             label=config.label if personal_source else "", team_ids=tuple(team.id for team in teams))
    return Edit(expected_revision=request.expected_revision, put_troopers=purchased,
                put_teams=teams, put_blocks=(selected,))


def core_extensions(draft: ArmyList, team_id: str, snapshot: Snapshot) -> tuple[Proposal, ...]:
    army = snapshot.armies[draft.army_id]
    team = next((item for item in draft.teams if item.id == team_id), None)
    if team is None or team.formation != "core" or len(team.member_ids) not in {3, 4}:
        raise ValueError("Select a three- or four-member Core.")
    owner = next((block for block in draft.blocks if team.id in block.linked_team_ids), None)
    troops = {item.id: item for item in draft.troopers}
    before = analyze(draft, snapshot)
    if not any(summary.id == team.id for summary in before.teams):
        raise ValueError("Select a currently valid Core.")
    family = army.teams[team.family_id]
    # A full Core cannot be enlarged; use the pinned faction chart, not a global size of five.
    if len(team.member_ids) >= family.formations["core"].maximum:
        return ()
    eligible_units = {member.unit_id for member in (*family.members, *family.wildcards)}
    group = troops[team.member_ids[0]].group
    present = set().union(*(profile_items(army.profiles[troops[key].profile_id]) for key in team.member_ids))
    suggestions = []
    for profile in army.profiles.values():
        if (profile.unit_id not in eligible_units or not profile.slots or profile.orders.get("LIEUTENANT")
                or (army.id == 103 and profile.has("Commlink"))):
            continue
        id_ = f"{team.id}:extension:{len(team.member_ids) + 1}:{profile.id}"
        if id_ in troops:
            continue
        extra = Trooper(id=id_, profile_id=profile.id, group=group)
        enlarged = team.model_copy(update={"member_ids": (*team.member_ids, id_)})
        blocks = (owner.model_copy(update={"member_ids": (*owner.member_ids, id_), "variant_id": None}),) if owner else ()
        edit = Edit(expected_revision=draft.revision, put_troopers=(extra,), put_teams=(enlarged,), put_blocks=blocks)
        result = preview(draft, edit, snapshot)
        valuable = (profile_items(profile) - present) & {
            "doctor", "engineer", "paramedic", "forward observer", "specialist operative", "hacker", "nco",
            "tactical awareness", "pitcher", "repeater", "sensor", "multispectral visor", "blitzen",
            "panzerfaust", "disco baller", "hmg", "feuerbach", "missile launcher", "multi sniper rifle",
        }
        bonus = result.delta.team_levels.get(team.id, 0)
        if (result.accepted and any(summary.id == team.id for summary in result.analysis.teams)
                and (valuable or bonus > 0)):
            explanation = "Adds " + ", ".join(sorted(valuable)) if valuable else "Raises the Fireteam bonus level"
            suggestions.append(Proposal(explanation=explanation, edit=edit, preview=result,
                                        replacement_profile=profile.id))
    return tuple(sorted(suggestions, key=lambda proposal: (proposal.preview.delta.points,
                                                           proposal.preview.delta.swc_spent, proposal.replacement_profile)))


def meets_target(target: BudgetTarget, change) -> bool:
    points = Decimal(change.points)
    swc = change.swc_spent - change.swc_bonus
    mode = target.mode
    if mode == "spend_points":
        return points > 0 and points >= target.amount
    if mode == "spend_swc":
        return swc > 0 and swc >= target.amount
    if mode == "free_points":
        return points < 0 and -points >= target.amount
    if mode == "free_swc":
        return swc < 0 and -swc >= target.amount
    if mode == "points_for_swc":
        return points > 0 and swc < 0 and -swc >= target.amount
    return swc > 0 and points < 0 and -points >= target.amount


def curated_budget(draft: ArmyList, target: BudgetTarget, snapshot: Snapshot) -> BudgetResult:
    proposals = []
    troops = {trooper.id: trooper for trooper in draft.troopers}
    army = snapshot.armies[draft.army_id]
    for selected in draft.blocks:
        if selected.locked or not selected.template_id or not selected.variant_id or (
                target.block_id and target.block_id != selected.id):
            continue
        block, original = find_configuration(snapshot, draft.army_id, selected.template_id, selected.variant_id)
        current = Counter(troops[id_].profile_id for id_ in selected.member_ids if id_ in troops)
        if current != Counter(member.profile_id for member in original.members for _ in range(member.quantity)):
            continue
        occupied = [team for team in draft.teams if team.id in selected.linked_team_ids]
        actual = {team.id.removeprefix(f"{selected.id}:"): team.formation for team in occupied}
        current_families = {team.id.removeprefix(f"{selected.id}:"): team.family_id for team in occupied}
        for config in block.configurations:
            if config.id == original.id or effective_status(block, config) not in {"approved", "conditional"}:
                continue
            audits = accepted_formations(snapshot.catalog_audit[draft.army_id][config.id])
            if not any(audit.choices == actual and all(
                    audit.families.get(team.id, team.family_id) == current_families.get(team.id)
                    for team in config.fireteams) for audit in audits):
                continue
            replacement = Counter(member.profile_id for member in config.members for _ in range(member.quantity))
            removed, added = current - replacement, replacement - current
            if removed.total() != 1 or added.total() != 1:
                continue
            old, new = next(iter(removed)), next(iter(added))
            if (bool(army.profiles[old].orders.get("LIEUTENANT")) != bool(army.profiles[new].orders.get("LIEUTENANT"))
                    or ("chain_of_command" in categories(block, original)
                        and not army.profiles[new].has("Chain of Command")
                        and army.profiles[old].has("Chain of Command"))):
                continue
            if any(member.parent_member_id or member.id in {entry.member_id for entry in config.required_support}
                   for member in config.members if member.profile_id == new):
                continue
            for key in selected.member_ids:
                if (key not in troops or troops[key].profile_id != old or troops[key].locked
                        or (target.trooper_id and key != target.trooper_id)):
                    continue
                projected = {id_: (new if id_ == key else troops[id_].profile_id) for id_ in selected.member_ids}
                # A profile swap must preserve actual team membership and the family/type selected by the player.
                config_members = {member.id: member for member in config.members}
                declares = sorted((current_families[team.id], actual[team.id], sorted(
                    config_members[id_].profile_id for id_ in team.member_ids
                    for _ in range(config_members[id_].quantity))) for team in config.fireteams)
                taken = sorted((team.family_id, team.formation, sorted(projected[id_] for id_ in team.member_ids))
                               for team in occupied)
                if declares != taken:
                    continue
                change = troops[key].model_copy(update={"profile_id": new})
                updated = selected.model_copy(update={"variant_id": config.id})
                edit = Edit(expected_revision=draft.revision, put_troopers=(change,), put_blocks=(updated,))
                result = preview(draft, edit, snapshot)
                if result.accepted and meets_target(target, result.delta):
                    proposals.append(Proposal(explanation=config.rationale, edit=edit, preview=result,
                                              original_profile=old, replacement_profile=new,
                                              advice=tactical_advice(result.proposed, snapshot, analysis=result.analysis)))
    unique = {(proposal.edit.put_troopers[0].id, proposal.replacement_profile): proposal for proposal in proposals}
    return BudgetResult(suggestions=tuple(unique.values()), coverage=None if proposals else
                        "No compatible curated single-profile alternative meets this target.")


def prioritize(candidate: Candidate, draft: ArmyList, snapshot: Snapshot, advice: tuple[Advice, ...],
               group: int) -> Candidate:
    army = snapshot.armies[draft.army_id]
    profiles = [army.profiles[member.profile_id] for member in candidate.configuration.members]
    tags = {tag.replace(" ", "_") for profile in profiles for tag in profile_items(profile)}
    tags.update(tag.casefold().replace(" ", "_") for tag in candidate.configuration.tactical_tags)
    troops = {trooper.id: trooper for trooper in draft.troopers}
    tag_groups = {trooper.group for trooper in troops.values()
                  if army.profiles[trooper.profile_id].troop_type == 4}

    def applies(target):
        if target.any:
            return any(applies(item) for item in target.any)
        if target.relation == "same_group_as_tag" and group not in tag_groups:
            return False
        if target.relation == "independent_failure_domain" and not any(
                role in candidate.categories for role in ("secondary_gunfighter", "primary_gunfighter")):
            return False
        return ((target.category is None or target.category in candidate.categories)
                and (target.capability is None or target.capability in tags)
                and (target.unit_id is None or any(profile.unit_id == target.unit_id for profile in profiles))
                and (target.profile is None or any(matches(profile, target.profile, draft.army_id) for profile in profiles)))

    applicable = tuple(item for item in advice if item.priority in {"increase", "decrease"} and applies(item.target))
    return candidate.model_copy(update={"tactical_priority": sum(1 if item.priority == "increase" else -1
                                                                for item in applicable), "advice": applicable})
