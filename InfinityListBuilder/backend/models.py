from decimal import Decimal
from typing import Annotated, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

Count = Annotated[int, Field(ge=0)]
Verification = Literal["current", "partial", "stale"]
Recommendation = Literal["approved", "conditional", "tentative", "rejected", "superseded", "unreviewed"]
Severity = Literal["error", "incomplete", "unverified", "tactical", "info"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Source(Record):
    path: str
    revision: str
    digest: str | None = None
    line: int | None = None


class Diagnostic(Record):
    code: str
    severity: Severity
    message: str
    entities: tuple[str, ...] = ()
    source: Source | None = None


class Item(Record):
    id: int
    name: str | None = None
    parameters: tuple[int, ...] = ()
    quantity: int = 1


class Statline(Record):
    mov: tuple[int, int]
    cc: int
    bs: int
    ph: int
    wip: int
    arm: int
    bts: int
    wounds: int
    structure: bool
    silhouette: int


class Attachment(Record):
    profile_id: str
    quantity: Count
    kind: Literal["peripheral", "ancillary", "alternate-form"]


class Unit(Record):
    id: int
    name: str
    slug: str
    ava: Count | None  # None is the source's Total AVA.
    notes: str | None = None


class Profile(Record):
    id: str
    unit_id: int
    group_id: int
    base_id: int
    option_id: int
    name: str
    statline: Statline
    points: Count
    swc: Decimal  # Signed: negative represents a bonus to the allowance.
    slots: Count = 1
    troop_type: int | None = None
    category_id: int | None = None
    base_skills: tuple[Item, ...] = ()
    option_skills: tuple[Item, ...] = ()
    base_equipment: tuple[Item, ...] = ()
    option_equipment: tuple[Item, ...] = ()
    base_weapons: tuple[Item, ...] = ()
    option_weapons: tuple[Item, ...] = ()
    orders: dict[str, Count]
    fto: bool = False
    attached: tuple[Attachment, ...] = ()
    alternate_profiles: tuple[str, ...] = ()
    servant: bool = False
    puppet: bool = False
    cyberplug: bool = False  # Paid Peripheral (Cyberplug); one model, no extra slot or Order.
    source: Source
    overrides: tuple[Source, ...] = ()
    unresolved: tuple[str, ...] = ()

    @property
    def skills(self) -> tuple[Item, ...]:
        # Parameterized entries can coexist. An empty option array leaves the base intact.
        return tuple({(item.id, item.parameters): item for item in (*self.base_skills, *self.option_skills)}.values())

    def has(self, skill: str) -> bool:
        return any(item.name == skill for item in self.skills)


class Formation(Record):
    id: str
    minimum: Count
    maximum: Count
    allowances: tuple[str, ...]


class MemberRule(Record):
    unit_id: int
    minimum: Count = 0
    maximum: Count
    required_choice: bool = False
    counts_as: tuple[str, ...] = ()
    fto_only: bool = False
    allowed_profiles: tuple[str, ...] = ()


class FireteamDefinition(Record):
    id: str
    name: str
    formations: dict[str, Formation]
    members: tuple[MemberRule, ...]
    wildcards: tuple[MemberRule, ...] = ()
    source: Source
    conditional: str = ""
    automatic_benefits: tuple[str, ...] = ()


class MutualLimit(Record):
    unit_ids: tuple[int, ...]
    maximum: Count
    # Army relations use "profile" for the profile-group ID, not the loadout.
    # An absent key retains the normal (possibly compound) unit purchase count.
    profile_groups: dict[int, tuple[int, ...]] = Field(default_factory=dict)


class Army(Record):
    id: int
    faction: str
    slug: str
    name: str
    verification: Verification
    reference_verification: Verification | None = None
    units: dict[int, Unit]
    profiles: dict[str, Profile]
    teams: dict[str, FireteamDefinition]
    allowances: dict[str, Count | None]
    mutual_limits: tuple[MutualLimit, ...] = ()
    # Unit-level Army wire option -> independently purchased local profiles.
    # Populated only from reviewed enabled package rows in the pinned source.
    army_code_packages: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    sources: tuple[Source, ...]


class Ruleset(Record):
    id: str = "n5.3-faq-0.1"
    fireteam_bonuses: tuple[str, ...] = (
        "Single Regular Order activation", "BS Attack (+1 SD)",
        "+3 Discover and +1 Dodge", "+1 BS", "Sixth Sense",
    )


class GameFormat(Record):
    id: str = "standard-300"
    points: Count = 300
    swc: Decimal = Decimal(6)
    slots: Count = 15
    group_capacities: tuple[Count, ...] = (10, 10)


class CapabilityTag(Record):
    id: str
    parameter: str | None = None


class CapabilityProvider(Record):
    tag: CapabilityTag
    trooper_id: str
    team_id: str | None = None
    kind: Literal["inherent", "conditional", "derived"] = "inherent"
    condition: str | None = None
    dependencies: tuple[str, ...] = ()


class BlockMember(Record):
    id: str
    unit_id: int
    option_id: int
    profile_id: str | None = None
    quantity: int = Field(default=1, ge=1)
    label: str
    tactical_tags: tuple[str, ...] = ()
    parent_member_id: str | None = None


class CatalogQuote(Record):
    points: Count | None = None
    base_ft_points: Count | None = None
    net_swc: Decimal | None = None
    slots: Count | None = None
    text: str = ""


class ConfigurationTeam(Record):
    id: str
    family_id: str
    formations: tuple[str, ...]
    member_ids: tuple[str, ...]
    quoted_level: Count | None = None


class ConfigurationRef(Record):
    block_id: str
    configuration_id: str


class RequiredSupport(Record):
    member_id: str
    reason: str


class Configuration(Record):
    id: str
    label: str
    status: Recommendation
    rating: str | None = None
    preferred_group: int | None = None
    members: tuple[BlockMember, ...]
    fireteams: tuple[ConfigurationTeam, ...]
    source_quote: CatalogQuote | None = None
    source: Source
    rationale: str
    tactical_tags: tuple[str, ...] = ()
    mapping_status: Literal["mapped", "needs_review"]
    diagnostics: tuple[str, ...] = ()
    required_support: tuple[RequiredSupport, ...] = ()
    equivalent_to: ConfigurationRef | None = None
    categories: tuple[str, ...] = ()
    key_profiles: tuple[str, ...] = ()


class FormationAudit(Record):
    choices: dict[str, str]
    families: dict[str, str] = Field(default_factory=dict)
    authored: bool = True
    points: int = 0
    swc_spent: Decimal = Decimal(0)
    swc_bonus: Decimal = Decimal(0)
    slots: int = 0
    levels: dict[str, int] = Field(default_factory=dict)
    diagnostics: tuple[Diagnostic, ...] = ()


class ConfigurationAudit(Record):
    block_id: str
    configuration_id: str
    formations: tuple[FormationAudit, ...]
    diagnostics: tuple[Diagnostic, ...] = ()


class BlockTemplate(Record):
    id: str
    title: str
    primary_category: str | None
    categories: tuple[str, ...]
    rating: str | None
    status: Recommendation
    key_profiles: tuple[str, ...]
    discover_profiles: tuple[str, ...] = ()
    configurations: tuple[Configuration, ...]
    relationships: tuple[dict, ...] = ()
    notes: tuple[str, ...] = ()
    source: Source
    rankings: tuple["BlockRating", ...] = ()
    source_references: tuple[int, ...] = ()
    mapping_status: Literal["mapped", "needs_review"]
    aliases: tuple[str, ...] = ()


class BlockRating(Record):
    grade: str
    rank: int | None = None
    scope: str
    source: Source


class CatalogManifest(Record):
    path: str
    army_source_version: str
    army_source_commit: str
    verification: Verification


class CatalogData(Record):
    schema_version: Literal[1]
    army_id: int
    army_slug: str
    source: Source
    roster: CatalogManifest
    policy_notes: tuple[str, ...] = ()
    blocks: tuple[BlockTemplate, ...]
    unresolved: tuple[dict, ...] = ()
    migration: dict = Field(default_factory=dict)


class Snapshot(Record):
    schema_version: Literal[2] = 2
    revision: str
    rules: Ruleset = Ruleset()
    formats: dict[str, GameFormat]
    armies: dict[int, Army]
    catalogs: dict[int, dict[str, BlockTemplate]]
    issues: tuple[Diagnostic, ...]
    catalog_audit: dict[int, dict[str, ConfigurationAudit]] = Field(default_factory=dict)
    default_configurations: dict[int, tuple[ConfigurationRef, ...]] = Field(default_factory=dict)
    tactical_rules: tuple["TacticalRule", ...] = ()


class Trooper(Record):
    id: str
    profile_id: str
    group: int
    parent_id: str | None = None
    locked: bool = False
    owner_block_id: str | None = None


class CombatGroup(Record):
    id: int


class SelectedBlock(Record):
    id: str
    role: str
    member_ids: tuple[str, ...] = ()
    template_id: str | None = None
    variant_id: str | None = None
    team_id: str | None = None
    team_ids: tuple[str, ...] = ()
    locked: bool = False
    group: int = 1
    label: str = ""
    modified: bool = False
    original_variant_id: str | None = None
    personal_source: Source | None = None

    @property
    def linked_team_ids(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys((*self.team_ids, *((self.team_id,) if self.team_id else ()))))


class Fireteam(Record):
    id: str
    family_id: str
    formation: str
    member_ids: tuple[str, ...]


CollectionMode = Literal["unrestricted", "owned-only", "approved-proxy"]


class ModelAssignment(Record):
    model_id: str
    fingerprint: str
    locked: bool = False


class CollectionPreferences(Record):
    mode: CollectionMode = "unrestricted"
    inventory_revision: str | None = None
    assignments: dict[str, ModelAssignment] = Field(default_factory=dict)
    local_approvals: tuple[str, ...] = ()
    allow_conditional: bool = False


Priority = Annotated[float, Field(ge=-8, le=8, allow_inf_nan=False)]


class TacticalPreferences(Record):
    weights: dict[str, Priority] = Field(default_factory=dict)
    primary_profiles: tuple[str, ...] | None = None
    secondary_profiles: tuple[str, ...] | None = None
    command_profiles: tuple[str, ...] | None = None
    favored_categories: tuple[str, ...] | None = None
    favored_configurations: tuple[str, ...] | None = None
    unwanted_configurations: tuple[str, ...] | None = None
    group_roles: dict[str, Literal[1, 2]] = Field(default_factory=dict)
    fireteam_size: Literal[2, 3, 4, 5] | None = None
    organization: Literal["independent", "linked", "either"] | None = None
    protection: tuple[str, ...] | None = None
    omissions: tuple[str, ...] | None = None
    collection_mode: CollectionMode | None = None


class GamePlanNote(Record):
    section: str = Field(min_length=1, max_length=80)
    text: str = Field(max_length=6000)
    trooper_ids: tuple[str, ...] = ()
    block_ids: tuple[str, ...] = ()


class ArmyList(Record):
    schema_version: Literal[1] = 1
    snapshot_revision: str
    army_id: int
    format_id: str = "standard-300"
    revision: Count = 0
    name: str = ""
    mission: str = "all-comers"
    mission_revision: str | None = None
    game_plan: str = "balanced"
    tactical_preferences: TacticalPreferences = Field(default_factory=TacticalPreferences)
    game_notes: tuple[GamePlanNote, ...] = ()
    troopers: tuple[Trooper, ...] = ()
    groups: tuple[CombatGroup, ...] = (CombatGroup(id=1), CombatGroup(id=2))
    blocks: tuple[SelectedBlock, ...] = ()
    teams: tuple[Fireteam, ...] = ()
    intentional_omissions: tuple[str, ...] = ()
    protected_capabilities: tuple[str, ...] = ()
    ruleset_id: str | None = None
    exposed_lieutenant: str | None = None
    expensive_primary: str | None = None
    collection: CollectionPreferences = Field(default_factory=CollectionPreferences)


class Edit(Record):
    expected_revision: Count
    expected_inventory_revision: str | None = None
    put_troopers: tuple[Trooper, ...] = ()
    remove_troopers: tuple[str, ...] = ()
    put_blocks: tuple[SelectedBlock, ...] = ()
    remove_blocks: tuple[str, ...] = ()
    put_teams: tuple[Fireteam, ...] = ()
    remove_teams: tuple[str, ...] = ()
    block_order: tuple[str, ...] | None = None


class ProfileSelector(Record):
    army_id: int
    profile_ids: tuple[str, ...] = ()
    unit_id: int | None = None
    unit_ids: tuple[int, ...] = ()
    role: Literal["lieutenant"] | None = None


class Predicate(Record):
    all: tuple["Predicate", ...] = ()
    any: tuple["Predicate", ...] = ()
    negated: "Predicate | None" = Field(default=None, validation_alias=AliasChoices("not", "negated"))
    fact: str | None = None
    equals: bool | int | None = None
    profile: ProfileSelector | None = None
    capability: str | None = None
    same_group: tuple[str, str] | None = None


class TacticalTarget(Record):
    any: tuple["TacticalTarget", ...] = ()
    category: str | None = None
    capability: str | None = None
    profile: ProfileSelector | None = None
    unit_id: int | None = None
    relation: str | None = None
    independent_of_lieutenant: bool = False
    fireteam_membership: Literal["independent"] | None = None


class TacticalRule(Record):
    id: str
    scope: "TacticalScope"
    kind: Literal["recommend", "synergy", "deprioritize", "personal_catalog_requirement", "rules_engine_reference"]
    when: Predicate
    target: TacticalTarget
    effect: "TacticalEffect"
    message: str
    source: str


class TacticalScope(Record):
    army_ids: tuple[int, ...]


class TacticalEffect(Record):
    action: Literal["suggest_missing_provider", "explain_tradeoff", "suggest_add_or_move_existing_provider",
                    "ensure_required_support_in_curated_command_preview", "validate_with_rules_engine"]
    priority: Literal["increase", "decrease", "exclude_incompatible_attachment"] | None = None
    reuse_existing: bool = False


Snapshot.model_rebuild()
