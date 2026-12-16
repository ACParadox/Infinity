"""Identify roster providers and evaluate their dependencies under explicit assumptions."""

from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from typing import Literal

from .models import Army, ArmyList, Profile, Record, Snapshot, Source
from .rules import Analysis, GroupSummary, OrderState, RestrictedOrder, analyze
from .tactics import TacticalContext, tactical_advice


class Conditions(Record):
    unavailable: tuple[str, ...] = ()
    disrupted_teams: tuple[str, ...] = ()
    unavailable_teams: tuple[str, ...] = ()
    placed_network: tuple[str, ...] = ()
    strategos: bool = True


class Provider(Record):
    capability: str
    subtype: str
    trooper_id: str
    profile_id: str
    name: str
    group: int
    team_id: str | None
    domain: str
    availability: Literal["usable", "conditional", "blocked"]
    condition: str | None = None
    deployment: tuple[str, ...] = ()
    support_ids: tuple[str, ...] = ()
    activation: str | None = None
    restricted_orders: tuple[str, ...] = ()
    source: Source
    confidence: Literal["pinned", "curated", "derived"]


class Coverage(Record):
    id: str
    label: str
    dimension: str
    status: Literal["covered", "thin", "missing", "unavailable", "unknown", "omitted"]
    providers: tuple[Provider, ...]
    usable: int
    independent_domains: tuple[str, ...]
    paper_domains: tuple[str, ...]


class Synergy(Record):
    id: str
    label: str
    availability: Literal["usable", "conditional"]
    providers: tuple[str, ...]
    source: str


class TeamEffect(Record):
    id: str
    name: str
    formation: str
    level: int
    bonuses: tuple[str, ...]
    survivors: tuple[str, ...]
    points: int
    available_points: int
    disruption: str | None = None


class Concentration(Record):
    domain: str
    group: int
    points: int
    available_points: int
    roles: tuple[str, ...]
    trooper_ids: tuple[str, ...]


class Assessment(Record):
    revision: int
    snapshot_revision: str
    points: int
    swc: Decimal
    swc_bonus: Decimal
    slots: int
    legality: str
    groups: tuple[GroupSummary, ...]
    teams: tuple[TeamEffect, ...]
    allowances: dict[str, int]
    coverage: tuple[Coverage, ...]
    synergies: tuple[Synergy, ...]
    concentration: tuple[Concentration, ...]
    specialists: tuple[str, ...]
    specialist_types: dict[str, tuple[str, ...]]
    attack_routes: tuple[str, ...]
    scoring_routes: tuple[str, ...]
    command: tuple[str, ...]
    critical: tuple[str, ...]
    findings: dict[str, tuple[str, ...]]
    advice: tuple[str, ...]
    unavailable: tuple[str, ...]
    assumptions: tuple[str, ...]


# Exact item names from the pinned fixtures. Broader categories describe potential tools, not measured table reach.
FEATURES = {
    "specialists": ("Scoring", "Specialists", ("Specialist",)),
    "hackers": ("Technical", "Hacking", ("Hacker", "Hacking Device", "Killer Hacking Device",
                                        "Hacking Device Plus", "EVO Hacking Device")),
    "projection": ("Technical", "Network projection", ("Repeater", "TinBot (Repeater)", "Pitcher",
                                                          "Deployable Repeater", "FastPanda")),
    "em": ("Attack", "E/M", ("E/M Grenades", "E/M Grenade Launcher", "E/M Mine", "E/Mitter", "E/Marat", "Blitzen",
                              "E/M Carbine", "E/M CC Weapon")),
    "anti_heavy": ("Attack", "Anti-heavy tools", ("E/M Grenades", "E/M Grenade Launcher", "E/M Mine", "E/Mitter",
                                                  "E/Marat", "Blitzen", "Panzerfaust", "Feuerbach", "Missile Launcher",
                                                  "AP Spitfire", "AP Heavy Machine Gun", "AP Submachine Gun",
                                                  "K1 Marksman Rifle", "K1 Combi Rifle", "AP Thunderbolt", "E/M Carbine",
                                                  "E/M CC Weapon", "EXP CC Weapon", "Hyper-Rapid Magnetic Cannon")),
    "msv1": ("Technical", "MSV1", ("Multispectral Visor L1",)),
    "msv2": ("Technical", "MSV2", ("Multispectral Visor L2",)),
    "msv3": ("Technical", "MSV3", ("Multispectral Visor L3",)),
    "albedo": ("Technical", "Albedo", ("Albedo",)),
    "smoke": ("Technical", "Smoke", ("Smoke", "Smoke Grenades", "Smoke Grenade Launcher")),
    "eclipse": ("Technical", "Eclipse", ("Eclipse", "Eclipse Grenades", "Eclipse Grenade Launcher")),
    "disco": ("Technical", "Disco", ("Disco Baller",)),
    "white_noise": ("Technical", "White Noise", ("White Noise",)),
    "firewall": ("Technical", "Firewall", ("TinBot: Firewall", "Firewall")),
    "sensor": ("Technical", "Sensor", ("Sensor",)),
    "doctor": ("Scoring", "Doctors", ("Doctor",)),
    "engineer": ("Scoring", "Engineers", ("Engineer",)),
    "paramedic": ("Scoring", "Paramedics", ("Paramedic",)),
    "forward": ("Scoring", "Forward deployment tools", ("Forward Deployment", "Infiltration")),
    "airborne": ("Scoring", "Airborne deployment", ("Combat Jump", "Parachutist")),
    "mobile": ("Scoring", "Mobility tools", ("Motorcycle", "Climbing Plus", "Super-Jump", "Jump", "Terrain")),
    "mobile_scoring": ("Scoring", "Mobile scoring potential", ("role:mobile_scoring",)),
    "zone_control": ("Scoring", "Zone control", ("role:mission_control", "Zone control", "Mission control")),
    "midfield": ("Defense", "Midfield denial", ("role:midfield_defense", "Minelayer", "AP Mine", "E/M Mine",
                                               "Shock Mine", "Cybermine", "Crazykoala", "Armed Turret (Combi Rifle)",
                                               "Armed Turret (Marksman Rifle)")),
    "dz_defense": ("Defense", "Deployment-zone protection", ("DZ defense", "Deployment-zone defense")),
    "deployables": ("Defense", "Deployable weapons", ("AP Mine", "E/M Mine", "Shock Mine", "Cybermine", "Crazykoala",
                                                        "Armed Turret (Combi Rifle)", "Armed Turret (Marksman Rifle)")),
    "close_defense": ("Defense", "Close defense", ("Boarding Shotgun", "Heavy Shotgun", "Light Shotgun", "Chain-colt",
                                                  "Chain Rifle", "Nanopulser", "Light Flamethrower", "Heavy Flamethrower")),
    "intrusion_detection": ("Defense", "Tools against incursions", ("Biometric Visor", "Sensor", "Sixth Sense", "Minelayer")),
    "dedicated_aro": ("Defense", "Dedicated ARO", ("role:aro", "Total Reaction", "Neurocinetics")),
    "disposable_aro": ("Defense", "Disposable ARO tools", ("Flash Pulse", "Panzerfaust", "Blitzen")),
    "close": ("Attack", "Close tools", ("Boarding Shotgun", "Light Shotgun", "Heavy Flamethrower", "Light Flamethrower",
                                         "Heavy Shotgun", "Nanopulser", "Chain-colt", "Chain Rifle", "Pulzar", "Zapper")),
    "close_assault": ("Attack", "Close assault", ("Martial Arts L1", "Martial Arts L2", "Martial Arts L3", "Martial Arts L4",
                                                 "Natural Born Warrior", "role:assault_warband")),
    "medium": ("Attack", "Medium-range weapons", ("Spitfire", "AP Spitfire", "Red Fury", "MULTI Marksman Rifle",
                                                    "Marksman Rifle", "Thunderbolt", "AP Thunderbolt")),
    "long": ("Attack", "Long-range weapons", ("Heavy Machine Gun", "MULTI Heavy Machine Gun", "Feuerbach",
                                                "Sniper Rifle", "MULTI Sniper Rifle", "Missile Launcher", "Hyper-Rapid Magnetic Cannon")),
    "primary": ("Attack", "Primary gunfighters", ("role:primary_gunfighter",)),
    "secondary": ("Attack", "Secondary gunfighters", ("role:secondary_gunfighter",)),
    "attack_routes": ("Attack", "Assigned or inferred attack routes", ("role:primary_gunfighter", "role:secondary_gunfighter")),
    "chain_of_command": ("Command", "Succession support", ("Chain of Command",)),
    "tagcom": ("Technical", "TAGCom", ("TAGCom",)),
    "nco": ("Orders", "NCO utilization", ("NCO",)),
    "tactical_awareness": ("Orders", "Tactical Awareness", ("Tactical Awareness",)),
    "ft_master": ("Orders", "FT Master", ("FT Master",)),
}
DEPLOYMENT = {"Combat Jump", "Parachutist", "Hidden Deployment", "Forward Deployment", "Infiltration"}
PLACEMENT = {"Pitcher", "Deployable Repeater", "FastPanda"}


def profile_names(profile: Profile) -> frozenset[str]:
    return frozenset(item.name.replace("\xa0", " ") for item in (*profile.skills, *profile.base_weapons, *profile.option_weapons,
                                             *profile.base_equipment, *profile.option_equipment) if item.name)


# Conservative active-turn weapon evidence, not a prediction of combat outcomes.
PRIMARY_WEAPONS = frozenset(name.casefold() for name in (
    "Heavy Machine Gun", "HMG", "AP Heavy Machine Gun", "AP HMG", "MULTI Heavy Machine Gun", "MULTI HMG",
    "Spitfire", "AP Spitfire", "Red Fury", "Feuerbach", "Hyper-Rapid Magnetic Cannon", "HRMC",
    "Plasma Rifle", "Plasma Carbine", "MK12", "Mk 12"))
SECONDARY_WEAPONS = frozenset(name.casefold() for name in (
    "MULTI Marksman Rifle", "Marksman Rifle", "AP Marksman Rifle", "K1 Marksman Rifle",
    "Thunderbolt", "AP Thunderbolt", "MULTI Rifle", "AP Rifle", "K1 Combi Rifle",
    "AP Submachine Gun", "Heavy Shotgun", "Boarding Shotgun"))
REACTIVE_SKILLS = {"total reaction", "neurocinetics"}


def gunfighter_tier(profile: Profile) -> int:
    """2 = plausible primary gun, 1 = plausible secondary, 0 = insufficient evidence."""
    if not profile.slots or profile.unresolved or profile.statline.bs < 11:
        return 0
    skills = {i.name.casefold() for i in profile.skills if i.name}
    if skills & REACTIVE_SKILLS:
        return 0
    weapons = {i.name.replace("\xa0", " ").casefold() for i in (*profile.base_weapons, *profile.option_weapons) if i.name}
    if weapons & PRIMARY_WEAPONS:
        return 2 if profile.statline.bs >= 12 else 1
    if weapons & SECONDARY_WEAPONS and profile.statline.bs >= 12:
        return 1
    return 0


@lru_cache(maxsize=8)
def faction_evidence(revision: str, army_id: int, profiles: tuple[tuple[str, frozenset[str]], ...]):
    # Cache exact roster-derived evidence by immutable content. Authored roles remain a separate inference.
    names = set().union(*(names for _, names in profiles))
    return frozenset(key for key, (_, _, aliases) in FEATURES.items() if names.intersection(aliases))


def roster_evidence(army: Army, revision: str):
    names = {p.id: profile_names(p) for p in army.profiles.values()}
    available = faction_evidence(revision, army.id, tuple((p.id, names[p.id]) for p in army.profiles.values() if p.slots))
    return names, available


def tags_for_draft(draft, snapshot, profiles):
    army_blocks = snapshot.catalogs.get(draft.army_id, {})
    tags = defaultdict(dict)
    for block in draft.blocks:
        template = army_blocks.get(block.template_id)
        original = next((c for c in template.configurations if c.id == block.variant_id), None) if template else None
        selected = original if not block.modified else None
        role = block.role.casefold().replace(" ", "_")
        members = tuple(id_ for id_ in block.member_ids if id_ in profiles and profiles[id_].slots)
        anchors = (original.key_profiles or template.key_profiles) if original else ()
        for id_ in members:
            if (anchors and profiles[id_].id in anchors) or (not anchors and len(members) == 1):
                for choice in sorted({role, *((selected.categories or template.categories) if selected else ())}):
                    tags[id_][f"role:{choice}"] = selected.source if selected else profiles[id_].source
        if selected:
            for member in selected.members:
                ids = [key for key in members if profiles[key].id == member.profile_id]
                if len(ids) == 1:
                    for tag in member.tactical_tags:
                        tags[ids[0]][tag] = selected.source
    if draft.expensive_primary in profiles:
        tags[draft.expensive_primary]["role:primary_gunfighter"] = profiles[draft.expensive_primary].source
    return tags


def scenario_teams(draft, snapshot, army, profiles, absent, disrupted, legal_teams):
    membership = {}
    summaries = []
    for team in draft.teams:
        family = army.teams.get(team.family_id)
        if family is None:
            continue
        members = tuple(key for key in team.member_ids if key in profiles)
        survivors = tuple(key for key in members if key not in absent)
        # The pinned COLCORP FT Master includes the Jackal-specific cancellation clause.
        lost_ft_master = (army.id == 107 and any(profiles[key].unit_id == 1813 for key in survivors)
                          and any(profiles[key].unit_id == 1804 and profiles[key].has("FT Master")
                                  and key in absent for key in members))
        reason = ("Unverified or illegal formation" if team.id not in legal_teams else
                  "Entire Fireteam unavailable" if not survivors else "Disruption selected" if team.id in disrupted else
                  "The linked Jackals lost their FT Master" if lost_ft_master else
                  "Fewer than two surviving members" if len(survivors) < 2 else None)
        counts = Counter()
        if reason is None:
            membership.update(dict.fromkeys(survivors, team.id))
            # Match the exact native/wildcard profile and identity used by
            # rules.determine_team, not just the unit ID.
            for key in survivors:
                p = profiles[key]
                row = next((r for r in (*family.members, *family.wildcards)
                            if r.unit_id == p.unit_id and
                            (not r.allowed_profiles or p.id in r.allowed_profiles)), None)
                counts.update({f"unit:{p.unit_id}:{p.group_id}"} | (set(row.counts_as) if row else set()))
        level = max(counts.values(), default=0)
        summaries.append(TeamEffect(id=team.id, name=family.name, formation=team.formation, level=level,
                                    bonuses=snapshot.rules.fireteam_bonuses[:level], survivors=survivors,
                                    points=sum(profiles[key].points for key in members),
                                    available_points=sum(profiles[key].points for key in survivors), disruption=reason))
    return membership, tuple(summaries)


def assess(draft: ArmyList, snapshot: Snapshot, conditions: Conditions = Conditions(),
           official: Analysis | None = None, evidence=None) -> Assessment:
    if draft.snapshot_revision != snapshot.revision or draft.army_id not in snapshot.armies or draft.format_id not in snapshot.formats:
        raise ValueError("Open the list with its original roster snapshot before using the advisor.")
    army: Army = snapshot.armies[draft.army_id]
    troops = {item.id: item for item in draft.troopers}
    profiles = {key: army.profiles[item.profile_id] for key, item in troops.items() if item.profile_id in army.profiles}
    team_ids = {team.id for team in draft.teams}
    if (set(conditions.unavailable) | set(conditions.placed_network)) - troops.keys() or (
            set(conditions.disrupted_teams) | set(conditions.unavailable_teams)) - team_ids:
        raise ValueError("Scenario references a missing purchase or Fireteam.")
    base = official or analyze(draft, snapshot)
    absent = set(conditions.unavailable)
    absent.update(member for team in draft.teams if team.id in conditions.unavailable_teams for member in team.member_ids)
    absent.update(item.id for item in draft.troopers if item.parent_id in absent)
    membership, teams = scenario_teams(draft, snapshot, army, profiles, absent, set(conditions.disrupted_teams),
                                       {team.id for team in base.teams})
    state = OrderState(unavailable=frozenset(absent),
                       disrupted_teams=frozenset(team.id for team in teams if team.disruption),
                       strategos=conditions.strategos)
    orders = analyze(draft, snapshot, state=state) if absent or state.disrupted_teams or not state.strategos else base
    selected_tags = tags_for_draft(draft, snapshot, profiles)
    restrictions: tuple[RestrictedOrder, ...] = tuple(order for group in orders.groups for order in group.restricted)
    access = defaultdict(list)
    for order in restrictions:
        for key in (order.recipients or ()):
            access[key].append(f"{order.kind}: {order.quantity} from {order.provider}")
    exact_names, available = evidence or roster_evidence(army, snapshot.revision)
    playing = {key: exact_names[profile.id] for key, profile in profiles.items() if key not in absent and (profile.slots or profile.puppet or profile.cyberplug)}
    live_tags = {key for key in playing if profiles[key].troop_type == 4}
    live_lt = {key for key in playing if profiles[key].orders.get("LIEUTENANT")}
    provider_rows = defaultdict(list)
    subtype_rows = defaultdict(set)
    for id_, names in playing.items():
        profile = profiles[id_]
        group = troops[id_].group
        tactical = selected_tags[id_]
        derived_attack = False
        if not tactical.keys() & {"role:primary_gunfighter", "role:secondary_gunfighter", "role:aro"}:
            tier = gunfighter_tier(profile)
            if tier:
                tactical = {**tactical, ("role:primary_gunfighter" if tier == 2 else "role:secondary_gunfighter"): profile.source}
                derived_attack = True
        team = membership.get(id_)
        specialist_names = names.intersection(("Doctor", "Engineer", "Paramedic", "Forward Observer", "Specialist Operative",
                                               "Hacker", "Hacking Device", "Killer Hacking Device", "Hacking Device Plus",
                                               "EVO Hacking Device"))
        for key, (_, _, aliases) in FEATURES.items():
            found = set(aliases).intersection(names | tactical.keys())
            if key == "specialists" and specialist_names:
                found = specialist_names
                for skill in specialist_names - {"Hacker"} if len(specialist_names) > 1 else specialist_names:
                    subtype_rows[skill].add(id_)
            if key == "mobile_scoring" and specialist_names:
                found = names.intersection({"Forward Deployment", "Infiltration", "Combat Jump", "Parachutist",
                                            "Super-Jump", "Climbing Plus", "Motorcycle"})
            if not found:
                continue
            applicable = sorted(found)
            condition = activation = None
            supports = ()
            usable = "usable"
            if key == "projection" and set(applicable) <= PLACEMENT:
                condition = "Requires a deployed network tool; Pitcher placement requires a successful roll."
                if id_ not in conditions.placed_network:
                    usable, activation = "conditional", "Deploy the network tool"
            if key == "tagcom":
                supports = tuple(sorted(t for t in live_tags if troops[t].group == group))
                condition = "Requires deployed TAGCom and a TAG in the same Combat Group."
                if not supports:
                    usable = "blocked"
            if key == "ft_master":
                supports = tuple(sorted(t for t, domain in membership.items() if domain == team and t != id_))
                condition = "Requires an intact Fireteam at Order Count."
                if not team:
                    usable = "blocked"
            if key == "nco":
                eligible = [order for order in restrictions if order.kind == "lieutenant" and id_ in order.recipients]
                supports = tuple(order.provider for order in eligible)
                condition = "Shares an available Lieutenant Order. Strategos conversion leaves none for NCO."
                usable = "usable" if eligible else "blocked"
                activation = "Use the Lieutenant Order through NCO"
            if key == "tactical_awareness":
                activation = "Personal Order; this trooper must lead if activating the Fireteam."
            if key == "disco":
                activation = "Deploy the Disco Baller for the Eclipse effect"
            confidence = "curated" if not found.intersection(names) else "pinned"
            if key in {"specialists", "mobile_scoring"} or (derived_attack and key in {"primary", "secondary", "attack_routes"}):
                confidence = "derived"
            provider_rows[key].append(Provider(
                capability=key, subtype=", ".join(applicable), trooper_id=id_, profile_id=profile.id, name=profile.name,
                group=group, team_id=team, domain=team or id_, availability=usable, condition=condition,
                deployment=tuple(sorted(names & DEPLOYMENT)), support_ids=supports, activation=activation,
                restricted_orders=tuple(access[id_]), source=tactical.get(applicable[0], profile.source),
                confidence=confidence,
            ))
    coverage = []
    unknown = army.verification != "current" or len(profiles) != len(troops) or any(p.unresolved for p in profiles.values())
    for key, (dimension, label, aliases) in FEATURES.items():
        rows = provider_rows[key]
        ready = [p for p in rows if p.availability == "usable"]
        domains = tuple(sorted({p.domain for p in ready}))
        paper = tuple(sorted({p.domain for p in rows}))
        if key in draft.intentional_omissions:
            status = "omitted"
        elif rows:
            status = "thin" if len(domains) < 2 else "covered"
        elif unknown or key == "white_noise":
            status = "unknown"
        elif key in available or key == "specialists" or any(alias.startswith("role:") for alias in aliases):
            status = "missing"
        else:
            status = "unavailable"
        coverage.append(Coverage(id=key, label=label, dimension=dimension, status=status, providers=tuple(rows),
                                 usable=len(ready), independent_domains=domains, paper_domains=paper))
    synergies = []
    for id_, label, left, right, source in (
        ("hacking-network", "Hacking with projected reach", ("hackers",), ("projection",),
         "notes/modular-list-building-template.md"),
        ("smoke-visor", "Smoke and a compatible visor", ("smoke",), ("msv2", "msv3"),
         "notes/modular-list-building-template.md"),
    ):
        first, second = ([p for key in choices for p in provider_rows[key] if p.availability != "blocked"]
                         for choices in (left, right))
        if first and second:
            availability = "usable" if all(any(p.availability == "usable" for p in values)
                                           for values in (first, second)) else "conditional"
            synergies.append(Synergy(id=id_, label=label, availability=availability, source=source,
                                     providers=tuple(sorted({p.trooper_id for p in (*first, *second)}))))
    for group in sorted({p.group for p in provider_rows["tagcom"] if p.support_ids}):
        tags = {id_ for p in provider_rows["tagcom"] if p.group == group and p.support_ids
                for id_ in (p.trooper_id, *p.support_ids)}
        synergies.append(Synergy(id=f"tagcom-group-{group}", label=f"TAGCom support in Group {group}",
                                     availability="usable", providers=tuple(sorted(tags)),
                                     source="rules/5b_Special Skills/TAGCom.md"))
    recovery_targets = live_tags | ({draft.expensive_primary} if draft.expensive_primary in playing else set())
    for target in sorted(recovery_targets):
        role = "engineer" if profiles[target].statline.structure else "doctor"
        eligible = tuple(p.trooper_id for p in provider_rows[role] if p.trooper_id != target)
        if eligible:
            synergies.append(Synergy(id=f"recovery:{target}", label=f"Potential {role} access to {profiles[target].name}",
                                     availability="conditional", providers=(target, *eligible),
                                     source="notes/modular-list-building-template.md"))
    domains = defaultdict(list)
    for id_, profile in profiles.items():
        if profile.slots or profile.servant or profile.puppet or profile.cyberplug:
            domains[(troops[id_].group, next((team.id for team in draft.teams if id_ in team.member_ids), id_))].append(id_)
    concentrations = tuple(Concentration(
        domain=domain, group=group, points=sum(profiles[key].points for key in ids),
        available_points=sum(profiles[key].points for key in ids if key not in absent),
        roles=tuple(sorted({tag.removeprefix("role:") for key in ids for tag in selected_tags[key] if tag.startswith("role:")})),
        trooper_ids=tuple(ids),
    ) for (group, domain), ids in sorted(domains.items()))
    command = tuple(sorted(live_lt))
    routes = tuple(sorted({p.domain for p in provider_rows["attack_routes"]}))
    score_routes = tuple(sorted({p.domain for p in provider_rows["specialists"]}))
    critical = tuple(f"{item.label}: one failure domain ({', '.join(p.name for p in item.providers)})"
                     for item in coverage if item.id in {"attack_routes", "specialists", "em", "hackers", "projection"}
                     and item.status != "omitted" and len(item.paper_domains) == 1)
    findings = defaultdict(list)
    if draft.exposed_lieutenant in live_lt:
        findings["Command"].append("The selected Lieutenant is marked exposed.")
    elif any(p.orders.get("LIEUTENANT") for p in profiles.values()) and not live_lt:
        findings["Command"].append("The Lieutenant is unavailable. Succession and Loss of Lieutenant are not simulated.")
    if provider_rows["chain_of_command"]:
        findings["Command"].append("Chain of Command is present. It does not automatically restore Lieutenant Orders in this scenario.")
    if any(p.team_id for p in provider_rows["chain_of_command"] if p.team_id in {membership.get(t) for t in live_lt}):
        findings["Command"].append("The Lieutenant and succession provider share a Fireteam failure domain.")
    for order in restrictions:
        if order.kind == "lieutenant" and len(order.recipients) > 1:
            findings["Command"].append(f"{len(order.recipients)} recipients share the same Lieutenant Order source.")
    if any(p.availability == "blocked" for p in provider_rows["nco"]):
        findings["Command"].append("An NCO has no eligible Lieutenant Order under these assumptions.")
    for group in orders.groups:
        attackers = {p.domain for p in provider_rows["attack_routes"] if p.group == group.id}
        if attackers and not group.flexible_regular:
            findings["Orders"].append(f"Group {group.id} has assigned attackers and no flexible Regular Orders.")
        if len(attackers) > 1:
            findings["Orders"].append(f"{len(attackers)} independent attack routes share Group {group.id}'s Order pool.")
        if group.conditional_regular:
            findings["Orders"].append(f"Group {group.id} regularizes {len(group.conditional_regular)} providers conditionally.")
        if group.strategos_regular:
            findings["Orders"].append(f"Strategos converts {group.strategos_regular} Lieutenant Orders in Group {group.id}.")
    surviving_troops = tuple(t for t in draft.troopers if t.id not in absent)
    tactical_draft = draft.model_copy(update={"troopers": surviving_troops, "teams": tuple(
        team.model_copy(update={"member_ids": effect.survivors}) for team in draft.teams
        for effect in teams if team.id == effect.id and not effect.disruption)})
    context = TacticalContext(exposed_lieutenant=draft.exposed_lieutenant, expensive_primary=draft.expensive_primary)
    advice = tactical_advice(tactical_draft, snapshot, context,
                             orders.model_copy(update={"providers": tuple(p for p in orders.providers if p.trooper_id not in absent)}))
    return Assessment(
        revision=draft.revision, snapshot_revision=snapshot.revision, points=base.points, swc=base.swc_spent,
        swc_bonus=base.swc_bonus, slots=base.slots, legality=base.status, groups=orders.groups, teams=teams,
        allowances=base.allowances_used, coverage=tuple(coverage),
        synergies=tuple({item.id: item for item in synergies}.values()), concentration=concentrations,
        specialists=tuple(sorted({p.trooper_id for p in provider_rows["specialists"]})),
        specialist_types={key: tuple(sorted(ids)) for key, ids in sorted(subtype_rows.items())},
        attack_routes=routes, scoring_routes=score_routes, command=command, critical=critical,
        findings={key: tuple(value) for key, value in findings.items()},
        advice=tuple(item.explanation for item in advice),
        unavailable=tuple(sorted(absent)), assumptions=(
            "Purchased resources and official list legality are evaluated on the saved list.",
            "All surviving troopers are assumed deployed and available unless selected otherwise.",
            "Network deployment is confirmed only for the selected projection providers. Terrain and target reach are unknown.",
            "A lone unavailable member is treated as a departing non-leader; use disruption to model loss of team integrity.",
            "Loss of Lieutenant, succession, reactions and future Order expenditure are outside this scenario.",
        ),
    )
