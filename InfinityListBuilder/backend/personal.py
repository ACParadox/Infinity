"""SQLite user library, scoped preferences, and exact personal templates."""

from uuid import uuid4
from typing import Literal

from pydantic import Field

from .catalog import audit_formation, configuration_problems
from .edits import new_draft
from .missions import METRICS, Preset
from .learning import GameResult
from .capability_analysis import FEATURES
from .models import (ArmyList, BlockMember, BlockTemplate, Configuration, ConfigurationTeam, Count, Record, RequiredSupport,
                     Snapshot, Source, TacticalPreferences)
from .recommendations import Candidate, SelectConfiguration, purchase_configuration

PersonalRating = Literal["1", "2", "3", "4", "5"]


class Mark(Record):
    army: int
    kind: Literal["unit", "profile", "block", "configuration", "formation"]
    key: str
    favorite: bool = False
    hidden: bool = False
    rating: PersonalRating | None = None
    note: str = Field(default="", max_length=2000)

    @property
    def id(self):
        return f"{self.army}:{self.kind}:{self.key}"


class PersonalBlock(Record):
    id: str
    revision: Count
    army: int
    roster_revision: str
    configuration: Configuration
    rating: PersonalRating | None = None
    origin: Source | None = None


class LibraryState(Record):
    version: Literal[1] = 1
    revision: Count = 0
    marks: dict[str, Mark] = Field(default_factory=dict)
    templates: dict[str, PersonalBlock] = Field(default_factory=dict)
    scopes: dict[str, TacticalPreferences] = Field(default_factory=dict)
    presets: dict[str, Preset] = Field(default_factory=dict)
    games: dict[str, GameResult] = Field(default_factory=dict)
    learning_scopes: dict[str, bool] = Field(default_factory=dict)


def validate_preferences(value):
    if value.weights.keys() - (FEATURES.keys() | METRICS):
        raise ValueError("Choose a recognized capability or planning metric.")
    protection, omissions = set(value.protection or ()), set(value.omissions or ())
    if protection.intersection(omissions) or (protection | omissions) - FEATURES.keys():
        raise ValueError("Protected and omitted capabilities must be distinct recognized capabilities.")


def effective_preferences(state: LibraryState, draft: ArmyList):
    scopes = ("global", f"army:{draft.army_id}", f"mission:{draft.mission}",
              f"army:{draft.army_id}:mission:{draft.mission}")
    values = {}
    for layer in [*(state.scopes[key] for key in scopes if key in state.scopes), draft.tactical_preferences]:
        for key, value in layer.model_dump().items():
            if value is None:
                continue
            values[key] = {**values.get(key, {}), **value} if isinstance(value, dict) else value
    return TacticalPreferences.model_validate(values)


def marked_entries(state, candidate, army, formation_groups=None):
    profiles = tuple(m.profile_id for m in candidate.configuration.members)
    units = tuple(str(m.unit_id) for m in candidate.configuration.members)
    keys = [("configuration", candidate.configuration.id), ("block", candidate.block_id)]
    keys.extend(("block", key) for key in candidate.source_blocks if key != candidate.block_id)
    keys.extend(("profile", key) for key in profiles)
    keys.extend(("unit", key) for key in units)
    if formation_groups:
        keys.insert(0, ("formation", formation_key(candidate.configuration.id, formation_groups.choices, formation_groups.families)))
    return tuple(state.marks[key] for kind, item in keys if (key := f"{army}:{kind}:{item}") in state.marks)


def formation_key(config, choices, families):
    return config + "@" + ",".join(f"{key}={value}/{families.get(key, '')}" for key, value in sorted(choices.items()))


class Library:
    def __init__(self, store, snapshot: Snapshot, missions):
        self.store, self.snapshot, self.missions = store, snapshot, missions
        with store.lock:
            store.connection.execute("CREATE TABLE IF NOT EXISTS personal_library (id INTEGER PRIMARY KEY, data TEXT NOT NULL)")
            store.connection.execute("INSERT OR IGNORE INTO personal_library VALUES(1,?)", (LibraryState().model_dump_json(),))
        self._raw = None
        self._data = LibraryState()

    def read(self):
        with self.store.lock:
            raw = self.store.connection.execute("SELECT data FROM personal_library WHERE id=1").fetchone()[0]
            if raw != self._raw:
                self._data = LibraryState.model_validate_json(raw)
                self._raw = raw
            return self._data

    def change(self, expected, change):
        with self.store.transaction():
            current = self.read()
            if current.revision != expected:
                raise ValueError("The personal library changed. Reload it before saving.")
            changed = change(current)
            self.validate(changed)
            updated = changed.model_copy(update={"revision": current.revision + 1})
            self.store.connection.execute("UPDATE personal_library SET data=? WHERE id=1", (updated.model_dump_json(),))
        return updated

    def validate(self, state):
        if any(key != game.id for key, game in state.games.items()):
            raise ValueError("Game record keys do not match their identities.")
        valid_learning = {f"army:{army}:mission:{mission}" for army in self.snapshot.armies for mission in self.missions.missions}
        if state.learning_scopes.keys() - valid_learning:
            raise ValueError("Invalid playtest learning scope.")
        if any(key != entry.id for key, entry in state.marks.items()):
            raise ValueError("Personal mark keys do not match their targets.")
        for key, item in state.scopes.items():
            guards = {"global", *(f"army:{army}" for army in self.snapshot.armies),
                      *(f"mission:{mission}" for mission in self.missions.missions),
                      *(f"army:{army}:mission:{mission}" for army in self.snapshot.armies for mission in self.missions.missions)}
            if key not in guards:
                raise ValueError("Invalid preference scope.")
            validate_preferences(item)
        for id_, preset in state.presets.items():
            if not id_.startswith("custom-") or id_ != preset.id:
                raise ValueError("Personal presets need a custom ID.")
            validate_preferences(TacticalPreferences(weights=preset.weights))
        for id_, entry in state.templates.items():
            if not id_.startswith("personal-") or id_ != entry.id or entry.configuration.id != id_:
                raise ValueError("Invalid template identity.")
            if entry.configuration.rating is not None:
                raise ValueError("Personal blocks use separate personal ratings.")

    def replace_preferences(self, expected, updated):
        def change(current):
            # Template composition and revisions have their own explicit lifecycle.
            return current.model_copy(update={"marks": updated.marks, "scopes": updated.scopes, "presets": updated.presets})
        return self.change(expected, change)

    def import_data(self, expected, supplied: LibraryState):
        def change(current):
            merged = {}
            for key in ("marks", "scopes", "presets", "templates", "games", "learning_scopes"):
                existing, incoming = getattr(current, key), getattr(supplied, key)
                for id_ in existing.keys() & incoming.keys():
                    if existing[id_] != incoming[id_]:
                        raise ValueError(f"Conflicting personal entry: {id_}. Export or resolve the existing entry first.")
                merged[key] = {**existing, **incoming}
            return current.model_copy(update=merged)
        return self.change(expected, change)


def template_from_block(draft, block_id, snapshot, name, description, roles, rating, key_profiles=()):
    if draft.snapshot_revision != snapshot.revision:
        raise ValueError("Open the active roster snapshot before saving a template.")
    block = next((b for b in draft.blocks if b.id == block_id), None)
    if not block or not block.member_ids:
        raise ValueError("Select a populated block to reuse.")
    army = snapshot.armies[draft.army_id]
    troops = {t.id: t for t in draft.troopers}
    teams = tuple(team for team in draft.teams if team.id in block.linked_team_ids)
    keys = list(dict.fromkeys((*block.member_ids, *(key for team in teams for key in team.member_ids))))
    keys += [t.id for t in draft.troopers if t.parent_id in keys and t.id not in keys]
    for key in tuple(keys):
        if (parent := troops[key].parent_id) and parent not in keys:
            keys.append(parent)
    if draft.army_id == 702:
        # The paid FTO bot is not a Servant and cannot be saved as a standalone purchase.
        # Do not silently copy a controller owned by another block.
        for key in keys:
            bot = troops[key]
            if bot.profile_id == "702/721/3/1/1" and not any(
                    troops[other].profile_id == "702/721/1/1/7" and troops[other].group == bot.group
                    for other in keys):
                raise ValueError("Save a block containing both Scylla FTO and Charybdis FTO in the same Combat Group.")
    if draft.army_id == 909:
        scarface = {"909/380/1/1/1", "909/380/1/1/2", "909/380/1/1/3"}
        cordelia = {"909/380/3/1/1"}
        for key in keys:
            member = troops[key]
            partner = cordelia if member.profile_id in scarface else scarface if member.profile_id in cordelia else set()
            if partner and not any(troops[other].profile_id in partner and troops[other].group == member.group
                                   for other in keys):
                raise ValueError("Save a block containing both Scarface and Cordelia in the same Combat Group.")
    if any(troops[key].group != block.group for team in teams for key in team.member_ids):
        raise ValueError("Select a block whose linked members share its Combat Group.")
    config_id = "personal-" + uuid4().hex
    ids = {key: f"m{i}" for i, key in enumerate(keys, 1)}
    old_template = snapshot.catalogs[draft.army_id].get(block.template_id)
    old_config = next((config for config in old_template.configurations
                       if config.id == (block.variant_id or block.original_variant_id)), None) if old_template else None
    origin = old_config.source if old_config else block.personal_source
    prior_support = {member.profile_id for member in old_config.members
                     if any(entry.member_id == member.id for entry in old_config.required_support)} if old_config else set()
    linked = {key for team in teams for key in team.member_ids}
    support = tuple(RequiredSupport(member_id=ids[key], reason="Reusable independent support.")
                    for key in keys if key not in linked and not troops[key].parent_id and
                    (troops[key].owner_block_id != block.id or troops[key].profile_id in prior_support))
    members = tuple(BlockMember(id=ids[key], profile_id=troops[key].profile_id, unit_id=p.unit_id,
                                option_id=p.option_id, label=p.name, parent_member_id=ids.get(troops[key].parent_id))
                    for key in keys for p in (army.profiles[troops[key].profile_id],))
    chosen_keys = key_profiles or (old_config.key_profiles if old_config else ())
    if not set(chosen_keys) <= {m.profile_id for m in members}:
        chosen_keys = tuple(key for key in chosen_keys if key in {m.profile_id for m in members})
    config = Configuration(id=config_id, label=name, status="approved", rationale=description,
                           preferred_group=block.group, categories=roles or (block.role.casefold().replace(" ", "_"),),
                           source=Source(path=config_id, revision="1"), mapping_status="mapped",
                           members=members, required_support=support, key_profiles=chosen_keys,
                           fireteams=tuple(ConfigurationTeam(id=f"ft{i}", family_id=team.family_id,
                                           formations=(team.formation,), member_ids=tuple(ids[key] for key in team.member_ids))
                                           for i, team in enumerate(teams, 1)))
    return PersonalBlock(id=config_id, revision=1, army=draft.army_id, roster_revision=snapshot.revision,
                         configuration=config, rating=rating, origin=origin)


def compatibility(template, snapshot):
    army = snapshot.armies.get(template.army)
    if not army or template.roster_revision != snapshot.revision:
        return "The template refers to a different roster snapshot. Recreate it from a reviewed list."
    config = template.configuration
    members = {m.id: m for m in config.members}
    if len(members) != len(config.members) or not members or sum(m.quantity for m in config.members) > 30 or any(
            m.profile_id not in army.profiles or m.parent_member_id and (
                m.parent_member_id not in members or members[m.parent_member_id].quantity != 1 or
                members[m.parent_member_id].parent_member_id) for m in config.members):
        return "The template has an obsolete profile, duplicate member or unsupported parent relationship."
    if any(len(t.formations) != 1 or not set(t.member_ids) <= members.keys() or
           t.family_id not in army.teams for t in config.fireteams):
        return "The template has an obsolete or incomplete Fireteam."
    adapter = BlockTemplate(id=template.id, title=config.label, primary_category=None, categories=config.categories,
                            rating=None, status="approved", key_profiles=config.key_profiles, configurations=(config,),
                            source=config.source, mapping_status="mapped")
    if issues := configuration_problems(adapter, config, army):
        return issues[0].message
    return None


def personal_candidate(template, snapshot):
    if compatibility(template, snapshot):
        return None
    config = template.configuration
    choices = {t.id: t.formations[0] for t in config.fireteams}
    draft = new_draft(snapshot, template.army, include_defaults=False)
    audit = audit_formation(draft, snapshot, config, choices)
    if any(d.severity in {"error", "unverified"} for d in audit.diagnostics):
        return None
    return Candidate(block_id=template.id, title=config.label, configuration=config, categories=config.categories,
                     status="approved", rating=None, personal_rating=template.rating, personal=True,
                     personal_revision=template.revision, formations=(audit,))


def personal_edit(draft, request: SelectConfiguration, template, snapshot):
    if template is None or template.army != draft.army_id:
        raise ValueError("The personal block is unavailable for this faction.")
    if request.personal_revision != template.revision or request.configuration_id != template.configuration.id:
        raise ValueError("The personal block changed. Choose the current revision and preview again.")
    candidate = personal_candidate(template, snapshot)
    if not candidate:
        raise ValueError(compatibility(template, snapshot) or "The exact personal composition requires roster review.")
    formation = candidate.formations[0]
    if (request.formations, request.families) != (formation.choices, formation.families):
        raise ValueError("Select the exact saved personal formation.")
    options = candidate.categories
    role = request.role or next(iter(options), "custom")
    if request.role and request.role not in options:
        raise ValueError("Choose a role recorded on the personal block.")
    return purchase_configuration(draft, request, snapshot, candidate.configuration, options, role, None,
                                  Source(path=template.id, revision=str(template.revision), digest=template.roster_revision))
