"""Evaluate structured tactical policies independently of list legality."""

from collections import defaultdict
from collections.abc import Callable

from .models import ArmyList, Predicate, Profile, ProfileSelector, Record, Snapshot, TacticalTarget, Trooper
from .rules import Analysis, analyze

CAPABILITIES = {"chain_of_command", "engineer", "nco", "tagcom", "pitcher", "repeater",
                "deployable_repeater", "fastpanda", "palbot"}
OMISSION_TARGETS = {
    "hacking-projection": {"projection"}, "tag-engineer": {"engineer"}, "tag-techbee": {"tagcom"},
    "active-lt-coc": {"chain_of_command"}, "independent-backup-gun": {"secondary", "attack_routes"},
    "mo-commander-nco": {"nco"},
    "sph-exposed-lt-coc": {"chain_of_command"}, "sph-hacking-pitcher": {"projection"},
    "sph-hector-strategos": {"nco"},
}


class TacticalContext(Record):
    exposed_lieutenant: str | None = None
    expensive_primary: str | None = None


class Advice(Record):
    rule_id: str
    action: str
    priority: str | None = None
    explanation: str
    target: TacticalTarget
    source: str
    existing_providers: tuple[str, ...] = ()


def matches(profile: Profile, selector: ProfileSelector, army_id: int) -> bool:
    return (selector.army_id == army_id
            and (not selector.profile_ids or profile.id in selector.profile_ids)
            and (selector.unit_id is None or profile.unit_id == selector.unit_id)
            and (not selector.unit_ids or profile.unit_id in selector.unit_ids)
            and (selector.role != "lieutenant" or bool(profile.orders.get("LIEUTENANT"))))


def evaluate_predicate(
    predicate: Predicate, facts: dict[str, bool | int | None],
    profile_test: Callable[[ProfileSelector], bool | None], capabilities: set[str],
    groups: dict[str, int],
) -> bool | None:
    """Three-valued logic keeps unsupported predicates unknown under negation."""
    results: list[bool | None] = []
    if predicate.all:
        results.extend(evaluate_predicate(child, facts, profile_test, capabilities, groups)
                       for child in predicate.all)
    if predicate.any:
        values = [evaluate_predicate(child, facts, profile_test, capabilities, groups) for child in predicate.any]
        results.append(True if True in values else None if None in values else False)
    if predicate.negated:
        value = evaluate_predicate(predicate.negated, facts, profile_test, capabilities, groups)
        results.append(None if value is None else not value)
    if predicate.fact:
        value = facts.get(predicate.fact)
        results.append(None if value is None or predicate.equals is None else value == predicate.equals)
    if predicate.profile:
        results.append(profile_test(predicate.profile))
    if predicate.capability:
        results.append(predicate.capability in capabilities
                       if predicate.capability in CAPABILITIES or predicate.capability in capabilities else None)
    if predicate.same_group:
        a, b = predicate.same_group
        results.append(groups[a] == groups[b] if a in groups and b in groups else None)
    return False if False in results else None if not results or None in results else True


def tactical_advice(draft: ArmyList, snapshot: Snapshot, context: TacticalContext = TacticalContext(),
                    analysis: Analysis | None = None) -> tuple[Advice, ...]:
    army = snapshot.armies.get(draft.army_id)
    if army is None or draft.snapshot_revision != snapshot.revision:
        return ()
    troops = {trooper.id: trooper for trooper in draft.troopers}
    known = {key: army.profiles[trooper.profile_id] for key, trooper in troops.items()
             if trooper.profile_id in army.profiles}
    if len(known) != len(troops) or any(profile.unresolved for profile in known.values()):
        return ()
    analysis = analysis or analyze(draft, snapshot)
    groups = {id_: trooper.group for id_, trooper in troops.items()}
    membership = {id_: team.id for team in draft.teams for id_ in team.member_ids}
    roles: dict[str, set[str]] = defaultdict(set)
    for block in draft.blocks:
        for id_ in block.member_ids:
            roles[id_].add(block.role.casefold().replace(" ", "_"))
    selected_lt = {key for key, profile in known.items() if profile.orders.get("LIEUTENANT")}
    tag_ids = {key for key, profile in known.items() if profile.slots and profile.troop_type == 4}
    techbees = {key for key, profile in known.items() if profile.unit_id == 935 and profile.has("TAGCom")}
    tag_groups = {groups[id_] for id_ in tag_ids}
    eligible_techbees = {key for key in techbees if groups[key] in tag_groups}
    providers: dict[str, set[str]] = defaultdict(set)
    for provider in analysis.providers:
        providers[provider.tag.id.casefold().replace(" ", "_")].add(provider.trooper_id)
    # A succession provider in the same Fireteam shares the exposed Lieutenant’s failure domain.
    independent_coc = any(key not in selected_lt and (
        not membership.get(key) or all(membership.get(key) != membership.get(lt) for lt in selected_lt)
    ) for key in providers["chain_of_command"])
    primary = context.expensive_primary
    active = context.exposed_lieutenant
    gun_roles = {"primary_gunfighter", "secondary_gunfighter"}
    facts = {
        "lieutenant.is_active_exposed": True if active in selected_lt else None,
        "command.has_chain_of_command": bool(providers["chain_of_command"] - selected_lt),
        "command.has_independent_chain_of_command": independent_coc,
        "command.strategos_converted": any(group.strategos_regular for group in analysis.groups),
        "command.has_nco": bool(providers["nco"]),
        "list.has_pitcher": bool(providers["pitcher"]),
        "command.has_productive_nco": any(
            id_ not in selected_lt and (not membership.get(id_) or
                                        all(membership.get(id_) != membership.get(lt) for lt in selected_lt))
            and (roles[id_].intersection(gun_roles)
                 or any(roles[key].intersection(gun_roles) for key in known
                        if membership.get(id_) and membership.get(id_) == membership.get(key)))
            for id_ in providers["nco"]
        ),
        "list.has_tag": bool(tag_ids),
        "list.has_engineer": bool(providers["engineer"]),
        "list.has_tagcom_provider_in_tag_group": bool(eligible_techbees),
        "list.has_hacking_device": bool(providers["hacker"] | providers["hacking_device"] |
                                        providers["killer_hacking_device"] | providers["hacking_device_plus"] | providers["evo_hacking_device"]),
        "list.has_usable_network_projection": bool(providers["network_turn-0"] | providers["network_projected"] |
                                                  providers["repeater"] | providers["pitcher"] |
                                                  providers["deployable_repeater"] | providers["fastpanda"]),
        "list.has_expensive_primary_gun": True if primary in known else None,
        "list.has_independent_backup_gun": (any(
            key != primary and roles[key].intersection(gun_roles) and
            (not membership.get(primary) or membership.get(key) != membership.get(primary))
            for key in known
        ) if primary in known else None),
        "selection.recovery_controller_is_linked": any(
            troop.parent_id in membership for key, troop in troops.items() if known[key].servant),
        "selection.has_attached_palbot": any(known[key].servant and troop.parent_id for key, troop in troops.items()),
    }
    advice = []
    seen = set()
    for rule in snapshot.tactical_rules:
        if (draft.army_id not in rule.scope.army_ids or rule.id in seen
                or OMISSION_TARGETS.get(rule.id, set()).intersection(draft.intentional_omissions)):
            continue
        applies = evaluate_predicate(rule.when, facts, lambda selector: any(
            matches(profile, selector, draft.army_id) for profile in known.values()
        ), {key for key, values in providers.items() if values}, groups)
        if applies is not True:
            continue
        target = rule.target
        if target.fireteam_membership == "independent" and target.profile and any(
            key not in membership and matches(profile, target.profile, draft.army_id) for key, profile in known.items()
        ):
            continue
        seen.add(rule.id)
        advice.append(Advice(rule_id=rule.id, action=rule.effect.action, priority=rule.effect.priority,
                             explanation=rule.message, target=target, source=rule.source,
                             existing_providers=tuple(sorted(techbees)) if target.relation == "same_group_as_tag" else ()))
    return tuple(advice)
