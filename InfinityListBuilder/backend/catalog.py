"""Read schema-validated catalog JSON and audit it against the roster."""

import hashlib
import json
from itertools import product
from pathlib import Path

from jsonschema import Draft202012Validator

from .edits import new_draft
from .expansion import EXPANSION_ARMY_IDS
from .models import (
    Army, BlockTemplate, CatalogData, Configuration, ConfigurationAudit, Diagnostic,
    Fireteam, FormationAudit, Snapshot, Source, Trooper,
)
from .rules import analyze

HISTORICAL = {"rejected", "superseded"}
CATALOG_SCHEMA = "InfinityListBuilder/schemas/block-catalog.schema.json"


def load_catalog(root: Path, folder: str, army: Army, schema: dict) -> tuple[CatalogData, Source]:
    relative = f"notes/factions/{folder}/list-building/list-building-blocks.json"
    text = (root / relative).read_text(encoding="utf-8")
    data = json.loads(text)
    Draft202012Validator(schema).validate(data)
    catalog = CatalogData.model_validate(data)
    reference_status = army.reference_verification or army.verification
    # Ikari and StarCo have current archived references, but their November
    # catalog/roster integration is explicitly partial until runtime acceptance.
    # Keep both statuses without treating the catalog as a current roster.
    verification_matches = (
        catalog.roster.verification == reference_status
        or (army.id in {904, 905} and army.id in EXPANSION_ARMY_IDS
            and army.verification == "partial" and reference_status == "current"
            and catalog.roster.verification == "partial")
    )
    if ((catalog.army_id, catalog.army_slug) != (army.id, army.slug)
            or not verification_matches
            or not any(source.revision == catalog.roster.army_source_commit
                       and source.path.endswith(f"/{catalog.roster.army_source_version}.json") for source in army.sources)
            or catalog.roster.path not in {source.path for source in army.sources}):
        raise ValueError(f"Catalog roster manifest disagrees with the imported pin: {relative}")
    sha = hashlib.sha256(text.encode()).hexdigest()
    return catalog, Source(path=relative, revision=f"sha256:{sha}", digest=sha)


def effective_status(block: BlockTemplate, config: Configuration) -> str:
    statuses = ("approved", "conditional", "tentative", "unreviewed", "superseded", "rejected")
    return max((block.status, config.status), key=statuses.index)


def materialize(config: Configuration, choices: dict[str, str], group: int, prefix: str,
                reuse: dict[str, Trooper] | None = None,
                families: dict[str, str] | None = None) -> tuple[tuple[Trooper, ...], tuple[Fireteam, ...]]:
    """Expand quantities once and bind independent support to an existing instance if requested."""
    reuse = reuse or {}
    ids = {member.id: ((reuse[member.id].id,) if member.id in reuse else
                       tuple(f"{prefix}:{member.id}:{number + 1}" for number in range(member.quantity)))
           for member in config.members}
    troops = tuple(
        reuse[member.id] if member.id in reuse else Trooper(
            id=id_, profile_id=member.profile_id, group=group,
            parent_id=ids[member.parent_member_id][0] if member.parent_member_id else None,
        )
        for member in config.members for id_ in ids[member.id]
    )
    teams = tuple(Fireteam(id=f"{prefix}:{team.id}", family_id=(families or {}).get(team.id, team.family_id),
                           formation=choices[team.id],
                           member_ids=tuple(id_ for member in team.member_ids for id_ in ids[member]))
                  for team in config.fireteams)
    return troops, teams


def signature(config: Configuration, choices: dict[str, str] | None = None,
              families: dict[str, str] | None = None) -> tuple:
    members = {member.id: member for member in config.members}

    def key(member):
        parent = members.get(member.parent_member_id)
        return (member.profile_id or "", parent.profile_id if parent and parent.profile_id else "")

    purchases = sorted(key(member) for member in config.members for _ in range(member.quantity))
    teams = sorted(((families or {}).get(team.id, team.family_id),
                    (choices[team.id],) if choices is not None else tuple(sorted(team.formations)),
                    tuple(sorted(key(members[item]) for item in team.member_ids if item in members
                                 for _ in range(members[item].quantity)))) for team in config.fireteams)
    return tuple(purchases), tuple(teams)


def configuration_problems(block: BlockTemplate, config: Configuration, army: Army) -> list[Diagnostic]:
    problems = []

    def report(code, message):
        problems.append(Diagnostic(code=code, severity="unverified", message=message,
                                   entities=(block.id, config.id), source=config.source))

    if block.mapping_status != "mapped" or config.mapping_status != "mapped":
        report("mapping-review", "The catalog author flagged this mapping for review.")
    members = {member.id: member for member in config.members}
    if not members or len(members) != len(config.members):
        report("configuration-members", "Missing or duplicate member IDs.")
    if len({team.id for team in config.fireteams}) != len(config.fireteams):
        report("configuration-teams", "Duplicate Fireteam IDs.")
    for member in config.members:
        profile = army.profiles.get(member.profile_id)
        if (profile is None or (profile.unit_id, profile.option_id) != (member.unit_id, member.option_id)):
            report("configuration-profile", f"{member.id} does not resolve to the stated profile {member.profile_id}.")
        elif not profile.slots and not profile.servant and not profile.puppet and not profile.cyberplug:
            report("configuration-bundled", f"{member.id} is a roster-derived bundled option.")
        if member.parent_member_id:
            parent = members.get(member.parent_member_id)
            if parent is None or parent.quantity != 1 or parent.parent_member_id is not None:
                report("configuration-parent", f"{member.id} lacks an unambiguous parent.")
    linked = {member for team in config.fireteams for member in team.member_ids}
    for team in config.fireteams:
        if not set(team.member_ids) <= members.keys():
            report("configuration-team-members", f"{team.id} references an unknown member.")
    for support in config.required_support:
        member = members.get(support.member_id)
        if member is None or member.id in linked or member.quantity != 1 or member.parent_member_id:
            report("configuration-support", f"{support.member_id} must be an independent single support purchase.")
    profiles = [army.profiles[member.profile_id] for member in config.members if member.profile_id in army.profiles]
    joan_lt = army.id == 103 and any(p.unit_id in {20, 42} and p.orders.get("LIEUTENANT") for p in profiles)
    if joan_lt:
        warcors = [member for member in config.members if member.profile_id == "103/50/1/1/1"]
        if (len(warcors) != 1 or warcors[0].id not in {entry.member_id for entry in config.required_support}):
            report("configuration-joan-support", "Curated Joan LT selections require one reusable independent Warcor.")
    categories = config.categories or block.categories
    if block.primary_category and block.primary_category not in block.categories:
        report("configuration-category-index", "Block primary category is missing from its category index.")
    if "command" in categories and not any(profile.orders.get("LIEUTENANT") for profile in profiles):
        report("configuration-command-category", "Command category has no Lieutenant profile.")
    if "chain_of_command" in categories and not any(profile.has("Chain of Command") for profile in profiles):
        report("configuration-coc-category", "Chain of Command category has no CoC profile.")
    if any(profile_id not in army.profiles for profile_id in (*block.key_profiles, *block.discover_profiles, *config.key_profiles)):
        report("configuration-key-profile", "A discovery profile is absent from the pinned roster.")
    if army.id == 107 and any(member.profile_id in {"107/1810/1/1/1", "107/1810/1/1/3"}
                              and member.id not in linked for member in config.members):
        report("griffin-link-only", "The selected Griffin profile is recommended only within a Fireteam.")
    return problems


def audit_formation(draft, snapshot, config, choices, *, families=None) -> FormationAudit:
    families = families or {}
    authored = not families and all(choices[team.id] in team.formations for team in config.fireteams)
    troops, teams = materialize(config, choices, config.preferred_group or 1, "audit", families=families)
    result = analyze(draft.model_copy(update={"troopers": troops, "teams": teams}), snapshot)
    levels = {team.id.removeprefix("audit:"): team.level for team in result.teams}
    # A provisional faction's overall coverage is partial, but the concrete
    # supported subset can be audited. Exact profile, quote, membership, and
    # special-condition diagnostics still quarantine individual configurations.
    # Complete-list analysis continues to report the faction's partial coverage.
    diagnostics = [issue.model_copy(update={"source": config.source}) for issue in result.diagnostics
                   if issue.severity in {"error", "unverified"}
                   and not (draft.army_id in EXPANSION_ARMY_IDS and issue.code == "roster-coverage")]

    def compare(label, quoted, actual):
        if quoted is not None and quoted != actual:
            diagnostics.append(Diagnostic(code="source-quote", severity="unverified",
                                          message=f"{label}: quoted {quoted}, calculated {actual}.", source=config.source))

    if config.source_quote:
        compare("Points", config.source_quote.points, result.points)
        compare("Net SWC", config.source_quote.net_swc, result.swc_spent - result.swc_bonus)
        compare("Slots", config.source_quote.slots, result.slots)
        linked = {id_ for team in teams for id_ in team.member_ids}
        army = snapshot.armies[draft.army_id]
        compare("Fireteam points", config.source_quote.base_ft_points,
                sum(army.profiles[troop.profile_id].points for troop in troops if troop.id in linked))
    for team in config.fireteams:
        if team.id in levels and team.id not in families:
            compare(f"{team.id} Fireteam level", team.quoted_level, levels[team.id])
    if not authored and draft.army_id == 103 and any(level < 2 for level in levels.values()):
        diagnostics.append(Diagnostic(code="mo-ft2-preference", severity="tactical", source=config.source,
                                      message="The alternate formation falls below MO's FT2 recommendation floor."))
    return FormationAudit(choices=choices, families=families, authored=authored, points=result.points,
                          swc_spent=result.swc_spent, swc_bonus=result.swc_bonus, slots=result.slots,
                          levels=levels, diagnostics=tuple(diagnostics))


def alternate_options(config: Configuration, army: Army):
    counts = {member.id: member.quantity for member in config.members}
    for team in config.fireteams:
        offered = [(team.family_id, kind) for kind in team.formations]
        if sum(counts[id_] for id_ in team.member_ids) == 3:
            family = army.teams.get(team.family_id)
            for kind in ("haris", "core"):
                if kind not in team.formations:
                    if family and kind in family.formations:
                        offered.append((family.id, kind))
                    else:
                        offered.extend((other.id, kind) for other in army.teams.values() if kind in other.formations)
        yield offered


def audit_catalog(snapshot: Snapshot) -> dict[int, dict[str, ConfigurationAudit]]:
    audit = {}
    for army_id, blocks in snapshot.catalogs.items():
        army = snapshot.armies[army_id]
        draft = new_draft(snapshot, army_id, include_defaults=False)
        by_id = {}
        indexed = {(block.id, config.id): config for block in blocks.values() for config in block.configurations}
        for block in blocks.values():
            for config in block.configurations:
                if config.id in by_id:
                    raise ValueError(f"Duplicate configuration ID {config.id}")
                problems = configuration_problems(block, config, army)
                equivalent = config.equivalent_to
                if equivalent:
                    target = indexed.get((equivalent.block_id, equivalent.configuration_id))
                    if target is None or target.equivalent_to or signature(config) != signature(target):
                        problems.append(Diagnostic(code="equivalence", severity="unverified", source=config.source,
                                                   message="Equivalence target is missing, chained, or has different purchases or teams."))
                tested = []
                unsafe = {"configuration-members", "configuration-profile", "configuration-parent",
                          "configuration-team-members", "configuration-teams"}
                if not any(issue.code in unsafe for issue in problems):
                    authored = [tuple((team.family_id, kind) for kind in team.formations) for team in config.fireteams]
                    for combination in product(*authored):
                        choices = {team.id: kind for team, (_, kind) in zip(config.fireteams, combination)}
                        tested.append(audit_formation(draft, snapshot, config, choices))
                    if (not problems and effective_status(block, config) == "approved"
                            and any(not item.diagnostics for item in tested)):
                        for combination in product(*alternate_options(config, army)):
                            if all(selection in authored[index] for index, selection in enumerate(combination)):
                                continue
                            choices = {team.id: kind for team, (_, kind) in zip(config.fireteams, combination)}
                            families = {team.id: family for team, (family, _) in zip(config.fireteams, combination)
                                        if family != team.family_id}
                            proposed = audit_formation(draft, snapshot, config, choices, families=families)
                            if not proposed.diagnostics:
                                tested.append(proposed)
                by_id[config.id] = ConfigurationAudit(block_id=block.id, configuration_id=config.id,
                                                       formations=tuple(tested), diagnostics=tuple(problems))
        audit[army_id] = by_id
    return audit


def accepted_formations(audit: ConfigurationAudit) -> tuple[FormationAudit, ...]:
    return () if audit.diagnostics else tuple(formation for formation in audit.formations if not formation.diagnostics)
