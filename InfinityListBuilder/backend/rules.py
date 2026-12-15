"""Deterministic list construction rules for the supported N5.3 format."""

from collections import Counter, defaultdict
from decimal import Decimal

from pydantic import Field

from .expansion import EXPANSION_ARMY_IDS
from .expansion_purchases import mutual_usage, validate_purchases
from .models import (
    Army, ArmyList, CapabilityProvider, CapabilityTag, Diagnostic, Fireteam, Profile,
    Record, Severity, Snapshot,
)


class TeamSummary(Record):
    id: str
    level: int
    bonuses: tuple[str, ...]
    allowances: tuple[str, ...]
    coherency_bonus_inches: int = 0


class RestrictedOrder(Record):
    kind: str
    provider: str
    quantity: int
    recipients: tuple[str, ...]
    team_leader_required: str | None = None
    breaks_team_if_personal: str | None = None
    condition: str | None = None


class OrderState(Record):
    unavailable: frozenset[str] = frozenset()
    disrupted_teams: frozenset[str] = frozenset()
    strategos: bool = True


class GroupSummary(Record):
    id: int
    slots: int
    printed_regular: int = 0
    printed_irregular: int = 0
    flexible_regular: int = 0
    irregular: int = 0
    conditional_regular: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    strategos_regular: int = 0
    unavailable: dict[str, dict[str, int]] = Field(default_factory=dict)
    deployment_dependent: tuple[str, ...] = ()
    restricted: tuple[RestrictedOrder, ...] = ()


class Analysis(Record):
    points: int
    swc_spent: Decimal
    swc_bonus: Decimal
    swc_limit: Decimal | None
    slots: int
    groups: tuple[GroupSummary, ...]
    teams: tuple[TeamSummary, ...]
    allowances_used: dict[str, int]
    providers: tuple[CapabilityProvider, ...]
    capability_counts: dict[str, int]
    diagnostics: tuple[Diagnostic, ...]
    status: str


def search_blockers(value: Analysis, draft: ArmyList, snapshot: Snapshot, *, complete=False):
    """Permit only the registered expansion-wide coverage warning in M6 search.

    Never change the underlying analysis or certify a provisional faction.
    Unknown profiles, teams, conditions, allowances and concrete unresolved
    grouped relations remain blockers, as do all ordinary rules errors.
    """
    army = snapshot.armies.get(draft.army_id)
    provisional = bool(army and army.id in EXPANSION_ARMY_IDS and army.verification == "partial")
    blockers = [d for d in value.diagnostics
                if d.severity == "error" or (complete and d.severity == "incomplete")
                or (d.severity == "unverified" and not (provisional and d.code == "roster-coverage"))]
    if provisional:
        selected = {str(army.profiles[t.profile_id].unit_id) for t in draft.troopers
                    if t.profile_id in army.profiles}
        for issue in snapshot.issues:
            if (issue.code == "grouped-roster-relation" and issue.source in army.sources
                    and selected.intersection(issue.entities)):
                blockers.append(issue)
    return tuple(blockers)


def search_valid(value: Analysis, draft: ArmyList, snapshot: Snapshot, *, complete=False):
    return not search_blockers(value, draft, snapshot, complete=complete)


def search_coverage_notice(draft: ArmyList, snapshot: Snapshot):
    army = snapshot.armies[draft.army_id]
    if army.verification != "current":
        return ("Provisional roster coverage: selected purchases passed supported local checks; "
                "full faction coverage is not verified. Review the original roster diagnostics and official Army.")
    return None


def determine_team(team: Fireteam, army: Army, profiles: dict[str, Profile],
                   groups: dict[str, int], servant_controllers: set[str], report) -> tuple[int, tuple[str, ...]]:
    family = army.teams.get(team.family_id)
    if family is None:
        report("unknown-family", "unverified", "Fireteam family is unavailable in this snapshot.", team.id)
        return 0, ()
    rule = family.formations.get(team.formation)
    if rule is None:
        report("invalid-formation", "error", f"{family.name} does not allow {team.formation}.", team.id)
        return 0, ()
    if len(team.member_ids) != len(set(team.member_ids)) or not rule.minimum <= len(team.member_ids) <= rule.maximum:
        report("team-size", "error", "Invalid number of distinct members for this formation.", team.id)
    if len({groups[id_] for id_ in team.member_ids if id_ in groups}) > 1:
        report("team-group", "error", "All Fireteam members must share a Combat Group.", team.id)
    native = family.members
    wildcard = family.wildcards

    def row_key(row):
        return row.unit_id, row.allowed_profiles

    def matches(row, profile):
        return row.unit_id == profile.unit_id and (not row.allowed_profiles or profile.id in row.allowed_profiles)
    identities = Counter()
    assigned = Counter()
    native_assigned = Counter()
    for id_ in dict.fromkeys(team.member_ids):
        profile = profiles.get(id_)
        if profile is None:
            report("team-unknown-member", "error", "Fireteam member has no resolved purchase.", team.id, id_)
            continue
        row = next((entry for entry in native if matches(entry, profile)), None)
        if row is None:
            row = next((entry for entry in wildcard if matches(entry, profile)), None)
        if (row is None or not profile.slots or any(item.kind == "peripheral" for item in profile.attached)
                or id_ in servant_controllers
                or profile.has("Combat Jump") or profile.has("Parachutist")
                or (row.fto_only and not profile.fto)
                or (row.allowed_profiles and profile.id not in row.allowed_profiles)):
            report("team-member", "error", "Exact profile is ineligible for this Fireteam.", team.id, id_)
            continue
        key = row_key(row)
        assigned[key] += 1
        if row in native:
            native_assigned[key] += 1
        if assigned[key] > row.maximum:
            report("team-member-limit", "error", "Fireteam member maximum exceeded.", team.id, id_)
        identities.update(set(row.counts_as) | {f"unit:{profile.unit_id}:{profile.group_id}"})
        if army.id == 103 and family.id == "ft-mo-03" and profile.unit_id == 47:
            report("crusade-konstantinos", "error",
                   "Project restriction: Konstantinos cannot join Crusade pending resolution of the reported Army/chart conflict.",
                   team.id, id_)
    if (army.id == 604 and family.id in {"unidrons", "onyx"}
            and any(unit == 1513 for unit, _ in assigned)
            and not any(unit in {495, 765} for unit, _ in native_assigned)):
        report("team-member", "error", "Nourkias needs an Umbra Legate or Samaritan here.", team.id)
    for row in family.members:
        if native_assigned[row_key(row)] < row.minimum:
            report("team-native-minimum", "error", "Required native member is missing.", team.id, str(row.unit_id))
    required = [row for row in family.members if row.required_choice]
    if required and not any(native_assigned[row_key(row)] for row in required):
        report("team-required-choice", "error", "At least one eligible required-choice member is needed.", team.id)
    if family.conditional:
        report("team-special-condition", "unverified", family.conditional, team.id)
    return max(identities.values(), default=0), rule.allowances


def group_orders(group: int, ids: list[str], profiles: dict[str, Profile], team_members: dict[str, Fireteam],
                 state: OrderState, active_lt: str | None) -> GroupSummary:
    # G: Jumper contributes one slot and one order across all its Proxy bodies.
    proxies = [key for key in ids if profiles[key].unit_id == 597]
    if proxies:
        provider = next((k for k in proxies if k not in state.unavailable), proxies[0])
        ids = [k for k in ids if k not in proxies or k == provider]
    printed = Counter()
    flexible = irregular = strategos = 0
    restricted = []
    unavailable = {}
    conversions = {}
    deployment = []
    available = set(profiles) - state.unavailable
    leadership = (active_lt in available and profiles[active_lt].has("Inspiring Leadership"))
    ncos = tuple(id_ for id_, profile in profiles.items() if id_ in available and profile.has("NCO"))
    for id_ in ids:
        profile = profiles[id_]
        if not profile.slots:
            continue
        printed.update(profile.orders)
        if profile.has("Combat Jump") or profile.has("Parachutist") or profile.has("Hidden Deployment"):
            deployment.append(id_)
        if id_ not in available:
            unavailable[id_] = dict(profile.orders)
            continue
        team = team_members.get(id_)
        intact = team is not None and team.id not in state.disrupted_teams
        masters = tuple(member for member in team.member_ids
                        if member in available and profiles[member].has("FT Master")) if intact else ()
        providers = tuple(dict.fromkeys((*masters, *((active_lt,) if leadership else ()))))
        flexible += profile.orders.get("REGULAR", 0)
        if printed_irregular := profile.orders.get("IRREGULAR", 0):
            if providers:
                flexible += printed_irregular
                conversions[id_] = providers
            else:
                irregular += printed_irregular
                restricted.append(RestrictedOrder(kind="irregular", provider=id_, quantity=printed_irregular,
                                                  recipients=(id_,), condition="Personal Order"))
        for kind, quantity in profile.orders.items():
            if kind in {"REGULAR", "IRREGULAR"} or not quantity:
                continue
            if kind == "LIEUTENANT":
                if id_ != active_lt:
                    continue
                if state.strategos and any(item.name in {"Strategos", "Strategos L1", "Strategos L2"}
                                           for item in profile.skills):
                    flexible += quantity
                    strategos += quantity
                    continue
                restricted.append(RestrictedOrder(
                    kind="lieutenant", provider=id_, quantity=quantity,
                    recipients=tuple(dict.fromkeys((id_, *ncos))),
                    breaks_team_if_personal=team.id if intact else None,
                    condition="The Lieutenant and eligible NCOs share this resource.",
                ))
            else:
                restricted.append(RestrictedOrder(
                    kind=kind.lower(), provider=id_, quantity=quantity, recipients=(id_,),
                    team_leader_required=id_ if intact and kind == "TACTICAL" else None,
                    condition=("The provider must lead the Fireteam when using this Order with it."
                               if intact and kind == "TACTICAL" else
                               "Impetuous activation is unavailable while linked."
                               if intact and kind == "IMPETUOUS" else None),
                ))
    return GroupSummary(id=group, slots=sum(profiles[id_].slots for id_ in ids),
                        printed_regular=printed["REGULAR"], printed_irregular=printed["IRREGULAR"],
                        flexible_regular=flexible, irregular=irregular, conditional_regular=conversions,
                        strategos_regular=strategos, restricted=tuple(restricted),
                        deployment_dependent=tuple(deployment), unavailable=unavailable)


def capabilities(profiles: dict[str, Profile], membership: dict[str, Fireteam]):
    providers = {}
    specialists = {"Doctor", "Engineer", "Paramedic", "Forward Observer", "Specialist Operative",
                   "Hacker", "Hacking Device", "Hacking Device Plus", "Killer Hacking Device"}
    for id_, profile in profiles.items():
        if not profile.slots and not profile.puppet and not profile.cyberplug:
            continue
        team = membership.get(id_)
        tags = {}
        for skill in profile.skills:
            if skill.name:
                tags[skill.name] = (None, "inherent")
            if skill.name in specialists:
                tags["Specialist"] = (None, "derived")
        for item in (*profile.base_equipment, *profile.option_equipment, *profile.base_weapons, *profile.option_weapons):
            if item.name:
                tags[item.name] = (None, "inherent")
            if item.name in specialists:
                tags["Specialist"] = (None, "derived")
            match item.name:
                case "Repeater":
                    tags["Network turn-0"] = ("Provider deployed", "conditional")
                case "Pitcher" | "Deployable Repeater" | "FastPanda":
                    tags["Network projected"] = ("Deploy the projection tool", "conditional")
                case "Disco Baller":
                    tags["Eclipse effect"] = ("Disco Baller deployed", "conditional")
                case "Smoke Grenades" | "Smoke Grenade Launcher":
                    tags["Smoke"] = (None, "inherent")
                case "Eclipse Grenades" | "Eclipse Grenade Launcher":
                    tags["Eclipse"] = (None, "inherent")
        for tag, (condition, kind) in tags.items():
            providers[tag, id_] = CapabilityProvider(tag=CapabilityTag(id=tag), trooper_id=id_,
                                                     team_id=team.id if team else None,
                                                     kind=kind, condition=condition)
    return tuple(providers[key] for key in sorted(providers))


def analyze(draft: ArmyList, snapshot: Snapshot, *, complete: bool = False,
            state: OrderState = OrderState()) -> Analysis:
    diagnostics = []

    def report(code: str, severity: Severity, message: str, *entities: str):
        diagnostics.append(Diagnostic(code=code, severity=severity, message=message, entities=entities))

    army = snapshot.armies.get(draft.army_id)
    game = snapshot.formats.get(draft.format_id)
    if draft.snapshot_revision != snapshot.revision or army is None or game is None:
        report("snapshot-or-format", "unverified", "Snapshot, army or game format is unavailable.")
        return Analysis(points=0, swc_spent=Decimal(0), swc_bonus=Decimal(0), swc_limit=None, slots=0,
                        groups=(), teams=(), allowances_used={}, providers=(), capability_counts={},
                        diagnostics=tuple(diagnostics), status="unverified")
    if army.verification != "current":
        report("roster-coverage", "unverified", f"{army.name} roster is {army.verification}.")
    group_ids = {group.id for group in draft.groups}
    if len(group_ids) != len(draft.groups) or not group_ids <= set(range(1, len(game.group_capacities) + 1)):
        report("groups", "error", "Combat Groups must be distinct and supported by the format.")
    troopers = {trooper.id: trooper for trooper in draft.troopers}
    if len(troopers) != len(draft.troopers):
        report("duplicate-trooper", "error", "Trooper instance IDs must be unique.")
    profiles = {}
    for id_, trooper in troopers.items():
        profile = army.profiles.get(trooper.profile_id)
        if trooper.group not in group_ids:
            report("trooper-group", "error", "Trooper has no allowed Combat Group.", id_)
        if profile is None:
            report("unknown-profile", "unverified", "Exact profile is missing from this roster.", id_)
            continue
        if not profile.slots:
            controller = troopers.get(trooper.parent_id)
            controller_profile = army.profiles.get(controller.profile_id) if controller else None
            if (controller is None or controller.group != trooper.group
                    or controller.parent_id is not None or controller_profile is None):
                report("attachment-controller", "error", "Ancillary trooper requires a valid same-group controller.", id_)
            elif profile.puppet:
                if controller_profile.unit_id != 1098 or controller_profile.group_id != 1:
                    report("puppet-controller", "error", "PuppetBots require a Puppet Master.", id_)
            elif profile.cyberplug:
                if not controller_profile.has("Cyberplug"):
                    report("cyberplug-controller", "error", "A Cyberplug Peripheral requires a controller with Cyberplug.", id_)
            elif profile.servant:
                if not (controller_profile.has("Doctor") or controller_profile.has("Engineer")):
                    report("servant-controller", "error", "A Servant requires a Doctor or Engineer.", id_)
            elif not any(item.profile_id == profile.id
                         for item in controller_profile.attached):
                report("attachment-profile", "error", "Ancillary profile is not included by its controller.", id_)
        elif trooper.parent_id is not None:
            report("attachment-parent", "error", "A normal purchase cannot be assigned as an ancillary.", id_)
        if profile.unresolved:
            report("profile-coverage", "unverified", "Selected profile has unresolved source corrections.", id_)
        profiles[id_] = profile
    for parent, parent_profile in profiles.items():
        limits = {item.profile_id: item.quantity for item in parent_profile.attached}
        actual = Counter(profile.id for id_, profile in profiles.items()
                         if troopers[id_].parent_id == parent and not profile.servant and not profile.puppet and not profile.cyberplug)
        servants = sum(1 for id_, profile in profiles.items() if troopers[id_].parent_id == parent and profile.servant)
        cyberplugs = sum(1 for id_, profile in profiles.items() if troopers[id_].parent_id == parent and profile.cyberplug)
        if cyberplugs > 2:
            report("cyberplug-quantity", "error", "A controller may take up to two Cyberplug Peripherals.", parent)
        if cyberplugs and servants:
            report("cyberplug-servant-conflict", "error", "A Cyberplug controller cannot also take Servants.", parent)
        if servants > 2:
            report("servant-quantity", "error", "A controller may take up to two Servants.", parent)
        if any(quantity > limits.get(key, 0) for key, quantity in actual.items()):
            report("attachment-quantity", "error", "Included attachment quantity exceeded.", parent)
    bought = {id_: profile for id_, profile in profiles.items() if profile.slots}
    purchased = {id_: profile for id_, profile in profiles.items() if profile.slots or profile.servant or profile.puppet or profile.cyberplug}
    # Steel Phalanx also allows Scylla FTO alone. Acontecimento requires the pair.
    charybdis = f"{army.id}/721/3/1/1"
    scylla_fto = f"{army.id}/721/1/1/7"
    if army.id in {102, 702}:
        for group in group_ids:
            bots = [id_ for id_, p in bought.items() if p.id == charybdis and troopers[id_].group == group]
            controllers = [id_ for id_, p in bought.items() if p.id == scylla_fto and troopers[id_].group == group]
            if len(bots) > len(controllers) or (army.id == 102 and len(bots) < len(controllers)):
                report("charybdis-fto-purchase", "error",
                       "Charybdis FTO requires the paid Scylla FTO pair in the same Combat Group.", *bots, *controllers)
    # Scarface and Cordelia are two paid troopers sharing one AVA.
    cordelia = f"{army.id}/380/3/1/1"
    if army.id in {401, 403, 902, 904, 909}:
        for group in group_ids:
            tags = [id_ for id_, p in bought.items() if p.unit_id == 380 and p.group_id == 1
                    and troopers[id_].group == group]
            engineers = [id_ for id_, p in bought.items() if p.id == cordelia and troopers[id_].group == group]
            if len(tags) != len(engineers):
                report("scarface-cordelia-purchase", "error",
                       "Scarface and Cordelia must be purchased together in the same Combat Group.", *tags, *engineers)
    counts = Counter(profile.unit_id for profile in purchased.values() if profile.id not in {charybdis, cordelia})
    validate_purchases(army, purchased, troopers, counts, report)
    for unit_id, used in counts.items():
        cap = army.units[unit_id].ava
        if cap is not None and used > cap:
            report("ava", "error", f"{army.units[unit_id].name} exceeds AVA {cap}.", str(unit_id))
    for limit in army.mutual_limits:
        if mutual_usage(limit, purchased, counts) > limit.maximum:
            report("unique-conflict", "error", "Mutually exclusive profiles exceed the shared roster limit.",
                   *(str(unit_id) for unit_id in limit.unit_ids))
    points = sum(profile.points for profile in purchased.values())
    spent = sum((max(Decimal(0), profile.swc) for profile in purchased.values()), Decimal(0))
    bonus = sum((max(Decimal(0), -profile.swc) for profile in purchased.values()), Decimal(0))
    slots = sum(profile.slots for profile in bought.values())
    # Match per-group accounting even for invalid drafts with split Proxies.
    proxy_groups = Counter(troopers[key].group for key, p in bought.items() if p.unit_id == 597)
    slots -= sum(max(0, quantity - 1) for quantity in proxy_groups.values())
    for code, used, cap in (("points", points, game.points), ("swc", spent, game.swc + bonus),
                            ("slots", slots, game.slots)):
        if used > cap:
            report(code, "error", f"{used} exceeds {code} limit {cap}.")
    lieutenants = tuple(id_ for id_, profile in bought.items() if profile.orders.get("LIEUTENANT"))
    if len(lieutenants) > 1:
        report("multiple-lieutenants", "error", "Exactly one Lieutenant is permitted.", *lieutenants)
    elif not lieutenants:
        report("missing-lieutenant", "error" if complete else "incomplete", "Select a Lieutenant for a complete list.")
    if len({team.id for team in draft.teams}) != len(draft.teams):
        report("duplicate-team", "error", "Fireteam IDs must be unique.")
    membership = {}
    occupied = set()
    summaries = []
    used = Counter()
    group_map = {key: item.group for key, item in troopers.items()}
    servant_controllers = {troopers[id_].parent_id for id_, profile in profiles.items() if profile.servant or profile.cyberplug}
    if army.id == 503:
        for key, p in bought.items():
            if p.unit_id == 1853 and not any(other.unit_id == 399 and group_map[k] == group_map[key]
                                              for k, other in bought.items()):
                report("tag-treiber-support", "tactical", "TAG-Treiber needs a same-group Lizard to use TAGCom.", key)
    for team in draft.teams:
        start = len(diagnostics)
        if occupied.intersection(team.member_ids):
            report("team-exclusivity", "error", "A trooper cannot belong to multiple Fireteams.", team.id)
        occupied.update(team.member_ids)
        level, buckets = determine_team(team, army, profiles, group_map, servant_controllers, report)
        used.update(buckets)
        if any(issue.severity in {"error", "unverified"} for issue in diagnostics[start:]):
            continue
        members = [bought[id_] for id_ in team.member_ids]
        if army.id == 502 and team.family_id == "correctional" and any(p.unit_id == 1578 for p in members):
            if not any(bought[key].unit_id == 1579 and key not in state.unavailable for key in team.member_ids):
                report("diablo-lobo", "error", "A linked Diablo needs a Lobo in its Fireteam.", team.id)
                continue
        if army.id == 202 and team.family_id == "ft-02" and any(
                key in state.unavailable and bought[key].group_id == 2 and bought[key].unit_id == 146
                for key in team.member_ids):
            report("monitor-lost", "tactical", "The Kuang Shi Fireteam is cancelled without its Monitor.", team.id)
            continue
        for key in team.member_ids:
            attachments = {item.profile_id for item in bought[key].attached if item.kind == "ancillary"}
            if attachments:
                if any(t.parent_id == key and t.profile_id in attachments and t.id not in state.unavailable
                       for t in draft.troopers):
                    report("active-ancillary", "error", "An active ancillary prevents linking.", team.id, key)
                report("linked-ancillary", "tactical",
                       "While linked, keep the ancillary undeployed, Disconnected or Null.", team.id, key)
        if any(issue.severity == "error" for issue in diagnostics[start:]):
            continue
        coherency = (2 if all(profile.orders.get("REGULAR") for profile in members)
                     and any(profile.has("FT Master") or profile.has("Inspiring Leadership") for profile in members) else 0)
        bonuses = snapshot.rules.fireteam_bonuses[:level] + army.teams[team.family_id].automatic_benefits
        summaries.append(TeamSummary(id=team.id, level=level, bonuses=bonuses,
                                     allowances=buckets, coherency_bonus_inches=coherency))
        membership.update(dict.fromkeys(team.member_ids, team))
    for bucket, count in used.items():
        if bucket not in army.allowances:
            report("unknown-allowance", "unverified", "The Fireteam allowance bucket is missing.", bucket)
        elif (cap := army.allowances[bucket]) is not None and count > cap:
            report("team-allowance", "error", f"Fireteam allowance {bucket} exceeded.", bucket)
    if len({block.id for block in draft.blocks}) != len(draft.blocks):
        report("duplicate-block", "error", "Block IDs must be unique.")
    owners = {block.id: block for block in draft.blocks}
    for trooper in draft.troopers:
        if trooper.owner_block_id:
            owner = owners.get(trooper.owner_block_id)
            if not owner or trooper.id not in owner.member_ids or trooper.group != owner.group:
                report("block-owner", "error", "The trooper needs an owning block in its Combat Group.", trooper.id)
            if trooper.parent_id in troopers and troopers[trooper.parent_id].owner_block_id != trooper.owner_block_id:
                report("attachment-owner", "error", "An attachment shares its controller's owning block.", trooper.id)
    command = [block for block in draft.blocks if block.role.casefold() == "command"]
    if len(command) != 1 or (lieutenants and lieutenants[0] not in command[0].member_ids):
        report("command-block", "error" if complete or len(command) > 1 else "incomplete",
               "A complete list has one Command block containing its Lieutenant.")
    for block in draft.blocks:
        if any(id_ not in troopers for id_ in block.member_ids):
            report("block-reference", "error", "Block references an unknown trooper.", block.id)
        for team_id in block.linked_team_ids:
            referenced = next((team for team in draft.teams if team.id == team_id), None)
            if referenced is None or not set(referenced.member_ids) <= set(block.member_ids):
                report("block-team", "error", "Block references a missing team or omits its members.", block.id)
        if block.template_id:
            template = snapshot.catalogs.get(army.id, {}).get(block.template_id)
            if template is None or (block.variant_id and not any(v.id == block.variant_id for v in template.configurations)):
                report("block-catalog", "unverified", "Block template or variant is unavailable.", block.id)
            elif template.status in {"rejected", "superseded"}:
                report("tactical-status", "tactical", f"Catalog recommendation is {template.status}.", block.id)
    groups = tuple(
        group_orders(group_id, [id_ for id_ in profiles if group_map[id_] == group_id],
                     profiles, membership, state, lieutenants[0] if len(lieutenants) == 1 else None)
        for group_id in sorted(group_ids) if 1 <= group_id <= len(game.group_capacities)
    )
    for group in groups:
        if group.slots > game.group_capacities[group.id - 1]:
            report("group-capacity", "error", "Combat Group capacity exceeded.", str(group.id))
    providers = capabilities(profiles, membership)
    severities = {issue.severity for issue in diagnostics}
    status = ("illegal" if "error" in severities else "unverified" if "unverified" in severities
              else "incomplete" if "incomplete" in severities else "valid-for-supported-rules")
    return Analysis(points=points, swc_spent=spent, swc_bonus=bonus, swc_limit=game.swc + bonus,
                    slots=slots, groups=groups, teams=tuple(summaries), allowances_used=dict(used),
                    providers=providers, capability_counts=dict(Counter(item.tag.id for item in providers)),
                    diagnostics=tuple(diagnostics), status=status)
