"""Authoritative list summaries, tactical coverage and portable exports."""

from collections import defaultdict
from decimal import Decimal

from .edits import Preview
from .models import ArmyList, Record, Snapshot
from .rules import Analysis, analyze
from .tactics import Advice, TacticalContext, tactical_advice


class PortableList(Record):
    format: str = "infinity-list-builder"
    version: int = 1
    draft: ArmyList


class Coverage(Record):
    label: str
    providers: tuple[str, ...]
    status: str


class BlockSummary(Record):
    id: str
    name: str
    rating: str | None = None
    roles: tuple[str, ...]
    points: int
    swc: Decimal
    swc_bonus: Decimal
    slots: int
    regular: int
    irregular: int
    restricted: tuple[str, ...]
    tags: tuple[str, ...]
    warnings: tuple[str, ...] = ()


class Overview(Record):
    points_limit: int
    slots_limit: int
    points_remaining: int
    swc_remaining: Decimal | None
    group_capacities: tuple[int, ...]
    allowances: dict[str, int | None]
    coverage: tuple[Coverage, ...]
    blocks: tuple[BlockSummary, ...]
    advice: tuple[Advice, ...]


COVERAGE = {
    "Specialists": ("Specialist",), "Doctor / Paramedic": ("Doctor", "Paramedic"),
    "Engineers": ("Engineer",), "Forward observers": ("Forward Observer",),
    "Primary gunfighters": ("role:primary_gunfighter",), "Secondary gunfighters": ("role:secondary_gunfighter",),
    "ARO": ("role:aro", "Total Reaction", "Neurocinetics"),
    "Anti-heavy": ("Feuerbach", "Blitzen", "Panzerfaust", "Missile Launcher", "EM", "AP Heavy Machine Gun", "E/Mitter"),
    "E/M": ("E/M Grenades", "E/Mitter", "E/Marat", "E/M Mine", "Blitzen", "EM"),
    "Multispectral Visor": ("Multispectral Visor", "Multispectral Visor L1", "Multispectral Visor L2",
                            "Multispectral Visor L3", "MSV1", "MSV2", "MSV3"),
    "Albedo": ("Albedo",), "Smoke": ("Smoke", "Smoke Grenades"), "Eclipse": ("Eclipse", "Eclipse Grenades"),
    "Disco": ("Disco Baller",), "Hacking": ("Hacker", "Hacking Device", "Killer Hacking Device"),
    "Network projection": ("Network projected", "Network turn-0", "Pitcher", "Repeater", "Deployable Repeater"),
    "Recovery": ("Doctor", "Engineer", "Paramedic"), "Midfield defense": ("role:midfield_defense", "Minelayer"),
    "Deployment-zone defense": ("DZ defense", "Deployment-zone defense", "role:dz_defense"),
    "Mission control": ("Mission control", "Sensor", "Specialist"),
    "Airborne threats": ("Combat Jump", "Parachutist", "role:airborne"),
    "Command protection": ("Chain of Command", "Counterintelligence"),
}


def context(draft):
    return TacticalContext(exposed_lieutenant=draft.exposed_lieutenant, expensive_primary=draft.expensive_primary)


def overview(draft: ArmyList, snapshot: Snapshot, analysis: Analysis) -> Overview:
    army = snapshot.armies.get(draft.army_id)
    game = snapshot.formats.get(draft.format_id)
    if not army or not game or draft.snapshot_revision != snapshot.revision:
        return Overview(points_limit=0, slots_limit=0, points_remaining=0, swc_remaining=None, group_capacities=(),
                        allowances={}, coverage=(), blocks=(), advice=())
    advice = tactical_advice(draft, snapshot, context(draft), analysis)
    troops = {item.id: item for item in draft.troopers}
    providers = defaultdict(set)
    by_member = defaultdict(set)
    for item in analysis.providers:
        providers[item.tag.id].add(item.trooper_id)
        by_member[item.trooper_id].add(item.tag.id)
    available = {item.name for profile in army.profiles.values()
                 for item in (*profile.skills, *profile.base_equipment, *profile.option_equipment,
                              *profile.base_weapons, *profile.option_weapons) if item.name}
    block_summaries = []
    proxy_counted = False
    for block in draft.blocks:
        catalog = snapshot.catalogs.get(army.id, {}).get(block.template_id)
        config = next((entry for entry in catalog.configurations if entry.id == block.variant_id), None) if catalog else None
        owned = [item for item in draft.troopers if item.owner_block_id == block.id]
        effective = tuple(config.categories or catalog.categories) if config and not block.modified else ()
        role = block.role.casefold().replace(" ", "_")
        roles = tuple(dict.fromkeys((role, *effective)))
        key_profiles = config.key_profiles or catalog.key_profiles if config else ()
        for id_ in block.member_ids:
            if id_ in troops and (not key_profiles or troops[id_].profile_id in key_profiles):
                for value in roles:
                    providers[f"role:{value}"].add(id_)
        if config and not block.modified:
            # Attribute member-specific authored tags only where a unique exact purchase matches.
            for member in config.members:
                candidates = [key for key in block.member_ids if troops[key].profile_id == member.profile_id]
                if len(candidates) == 1:
                    for tag in member.tactical_tags:
                        providers[tag].add(candidates[0])
                        by_member[candidates[0]].add(tag)
        profiles = [army.profiles[item.profile_id] for item in owned if item.profile_id in army.profiles]
        purchases = [profile for profile in profiles if profile.slots or profile.servant or profile.puppet or profile.cyberplug]
        own_ids = {item.id for item in owned}
        restricted = [f"{order.quantity} {order.kind}" for group in analysis.groups for order in group.restricted
                      if order.provider in own_ids and order.kind != "irregular"]
        converted = {key for group in analysis.groups for key in group.conditional_regular}
        extra_proxies = 0
        for profile in purchases:
            if profile.unit_id == 597:
                extra_proxies += int(proxy_counted)
                proxy_counted = True
        regular = sum(profile.orders.get("REGULAR", 0) for profile in profiles if profile.slots)
        irregular = sum(profile.orders.get("IRREGULAR", 0) for profile in profiles if profile.slots)
        moved = sum(army.profiles[item.profile_id].orders.get("IRREGULAR", 0)
                    for item in owned if item.id in converted)
        for item in owned:
            if any(rule.rule_id == "kes-magistrate-strategos" for rule in advice):
                profile = army.profiles.get(item.profile_id)
                if profile and any(skill.name in {"Strategos L1", "Strategos L2"} for skill in profile.skills):
                    regular += profile.orders.get("LIEUTENANT", 0)
        name = block.label or (catalog.title if catalog else
                               army.units[profiles[0].unit_id].name if block.role == "independent" and profiles else
                               block.role.replace("_", " ").capitalize())
        tags = sorted({tag for key in block.member_ids for tag in by_member[key]})
        rating = (config.rating or catalog.rating) if config and not block.modified else None
        warnings = tuple(issue.message for issue in analysis.diagnostics
                         if issue.entities and set(issue.entities).intersection({block.id, *block.member_ids,
                                                                                 *block.linked_team_ids}))
        block_summaries.append(BlockSummary(id=block.id, name=name, rating=rating, roles=roles,
                                           points=sum(p.points for p in purchases),
                                           swc=sum((max(p.swc, Decimal(0)) for p in purchases), Decimal(0)),
                                           swc_bonus=sum((max(-p.swc, Decimal(0)) for p in purchases), Decimal(0)),
                                           slots=sum(p.slots for p in purchases) - extra_proxies,
                                           regular=regular + moved - extra_proxies,
                                           irregular=irregular - moved, restricted=tuple(restricted), tags=tuple(tags),
                                           warnings=warnings))
    coverage = []
    domains = {member: team.id for team in draft.teams for member in team.member_ids}
    for label, keys in COVERAGE.items():
        ids = set().union(*(providers[key] for key in keys))
        independent = {domains.get(id_, id_) for id_ in ids}
        status = ("covered" if len(ids) == 1 else "redundant" if ids and len(independent) == 1
                  else "multiple" if ids else "unknown" if army.verification != "current"
                  else "unavailable" if label in {"Smoke", "Eclipse", "Disco", "Albedo"} and not available.intersection(keys)
                  else "missing")
        coverage.append(Coverage(label=label, providers=tuple(sorted(ids)), status=status))
    return Overview(points_limit=game.points, slots_limit=game.slots, points_remaining=game.points-analysis.points,
                    swc_remaining=analysis.swc_limit-analysis.swc_spent if analysis.swc_limit is not None else None,
                    group_capacities=game.group_capacities, allowances=army.allowances, coverage=tuple(coverage),
                    blocks=tuple(block_summaries), advice=advice)


def marginal(before: ArmyList, result: Preview, snapshot: Snapshot) -> tuple[str, ...]:
    if not result.accepted:
        return ()
    previous = analyze(before, snapshot)
    old_advice = {item.rule_id for item in tactical_advice(before, snapshot, context(before), previous)}
    new_advice = {item.rule_id for item in tactical_advice(result.proposed, snapshot, context(result.proposed), result.analysis)}
    meaningful = set().union(*COVERAGE.values())
    changes = []
    for tag, amount in result.delta.capabilities.items():
        if tag not in meaningful:
            continue
        after = [provider for provider in result.analysis.providers if provider.tag.id == tag]
        prior = {provider.trooper_id for provider in previous.providers if provider.tag.id == tag}
        if amount < 0:
            changes.append(f"{tag} · {'lost last provider' if not after else f'{-amount} fewer providers'}")
        elif not prior:
            changes.append(f"{tag} · first provider")
        else:
            domains = {provider.team_id or provider.trooper_id for provider in after if provider.trooper_id in prior}
            independent = any((provider.team_id or provider.trooper_id) not in domains
                              for provider in after if provider.trooper_id not in prior)
            changes.append(f"{tag} · {'additional independent provider' if independent else 'shared Fireteam redundancy'}")
        for item in after:
            if item.trooper_id not in prior and item.condition:
                changes.append(f"{tag} dependency · {item.condition}")
    labels = {rule.id: rule.message for rule in snapshot.tactical_rules}
    if result.delta.points >= 0:
        changes.extend(f"Addresses prior tactical gap · {labels[id_]}" for id_ in sorted(old_advice - new_advice))
    tracking = (("Hacker", {"Network projected", "Network turn-0"}, "A Hacker gains a network provider"),
                ("Smoke", {"Multispectral Visor L2", "Multispectral Visor L3", "MSV2", "MSV3"},
                 "Smoke and a compatible visor are available together"))
    for tag, partners, label in tracking:
        def enabled(pool):
            return pool.get(tag, 0) and any(pool.get(partner, 0) for partner in partners)
        if enabled(result.analysis.capability_counts) and not enabled(previous.capability_counts):
            changes.append(f"New synergy · {label}")
    changes.extend(f"New consideration · {labels[id_]}" for id_ in sorted(new_advice - old_advice))
    return tuple(dict.fromkeys(changes))


def export_text(draft: ArmyList, snapshot: Snapshot) -> str:
    army = snapshot.armies[draft.army_id]
    analysis = analyze(draft, snapshot, complete=True)
    troops = {item.id: item for item in draft.troopers}
    def name(id_):
        selected = troops.get(id_)
        return army.profiles[selected.profile_id].name if selected else id_
    lines = [draft.name or "Untitled list", f"{army.name} · {snapshot.rules.id}",
             f"{analysis.points} points · {analysis.swc_spent} SWC spent · +{analysis.swc_bonus} SWC allowance",
             f"{analysis.slots} slots · {analysis.status}", ""]
    for group in analysis.groups:
        orders = ", ".join(f"{order.quantity} {order.kind} ({name(order.provider)})"
                           for order in group.restricted if order.kind != "irregular")
        lines.append(f"Group {group.id} · {group.flexible_regular} Regular · {group.irregular} Irregular"
                     + (f" · {orders}" if orders else ""))
        for item in (trooper for trooper in draft.troopers if trooper.group == group.id):
            profile = army.profiles[item.profile_id]
            weapons = ", ".join(weapon.name or str(weapon.id) for weapon in (*profile.base_weapons, *profile.option_weapons))
            cost = f"{profile.points} pts / {profile.swc} SWC" if profile.slots or profile.servant or profile.puppet or profile.cyberplug else "Included"
            lines.append(f"- {profile.name} [{profile.id}] · {weapons} · {cost}"
                         + (f" · attached to {name(item.parent_id)}" if item.parent_id else ""))
        lines.append("")
    for team in draft.teams:
        level = next((item.level for item in analysis.teams if item.id == team.id), "?")
        lines.append(f"{army.teams[team.family_id].name} {team.formation.title()} · FT{level}")
        lines.extend(f"- {name(member)} ({troops[member].profile_id})" for member in team.member_ids)
    return "\n".join(lines) + "\n"
