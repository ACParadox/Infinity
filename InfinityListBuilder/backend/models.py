from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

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
    base_skills: tuple[Item, ...] = ()
    option_skills: tuple[Item, ...] = ()
    base_equipment: tuple[Item, ...] = ()
    option_equipment: tuple[Item, ...] = ()
    base_weapons: tuple[Item, ...] = ()
    option_weapons: tuple[Item, ...] = ()
    orders: dict[str, Count]
    fto: bool = False
    attached: tuple[Attachment, ...] = ()
    servant: bool = False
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


class MutualLimit(Record):
    unit_ids: tuple[int, ...]
    maximum: Count


class Army(Record):
    id: int
    faction: str
    slug: str
    name: str
    verification: Verification
    units: dict[int, Unit]
    profiles: dict[str, Profile]
    teams: dict[str, FireteamDefinition]
    allowances: dict[str, Count | None]
    mutual_limits: tuple[MutualLimit, ...] = ()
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
    unit_id: int
    option_id: int
    profile_id: str | None = None
    quantity: int = Field(default=1, ge=1)
    tags: tuple[str, ...] = ()


class CatalogQuote(Record):
    points: Count
    net_swc: Decimal
    slots: Count | None = None
    level: Count | None = None


class BlockVariant(Record):
    id: str
    description: str
    members: tuple[BlockMember, ...] = ()
    change: Literal["configuration", "addition", "substitution", "unresolved"] = "configuration"
    source: Source
    formations: tuple[str, ...] = ()
    family_id: str | None = None
    rating: str | None = None
    status: Recommendation = "unreviewed"
    quote: CatalogQuote | None = None


class BlockTemplate(Record):
    id: str
    title: str
    category: str | None = None
    family_id: str | None = None
    formations: tuple[str, ...] = ()
    base: tuple[BlockMember, ...] = ()
    variants: tuple[BlockVariant, ...] = ()
    rating: str | None = None
    status: Recommendation
    tags: tuple[str, ...] = ()
    rationale: str
    source: Source
    rankings: tuple["BlockRating", ...] = ()
    quote: CatalogQuote | None = None


class BlockRating(Record):
    grade: str
    rank: int | None = None
    scope: str
    source: Source


class Snapshot(Record):
    schema_version: Literal[1] = 1
    revision: str
    rules: Ruleset = Ruleset()
    formats: dict[str, GameFormat]
    armies: dict[int, Army]
    catalogs: dict[int, dict[str, BlockTemplate]]
    issues: tuple[Diagnostic, ...]


class Trooper(Record):
    id: str
    profile_id: str
    group: int
    parent_id: str | None = None
    locked: bool = False


class CombatGroup(Record):
    id: int


class SelectedBlock(Record):
    id: str
    role: str
    member_ids: tuple[str, ...] = ()
    template_id: str | None = None
    variant_id: str | None = None
    team_id: str | None = None
    locked: bool = False


class Fireteam(Record):
    id: str
    family_id: str
    formation: str
    member_ids: tuple[str, ...]


class ArmyList(Record):
    schema_version: Literal[1] = 1
    snapshot_revision: str
    army_id: int
    format_id: str = "standard-300"
    revision: Count = 0
    name: str = ""
    mission: str = "all-comers"
    troopers: tuple[Trooper, ...] = ()
    groups: tuple[CombatGroup, ...] = (CombatGroup(id=1), CombatGroup(id=2))
    blocks: tuple[SelectedBlock, ...] = ()
    teams: tuple[Fireteam, ...] = ()
    intentional_omissions: tuple[str, ...] = ()


class Edit(Record):
    expected_revision: Count
    put_troopers: tuple[Trooper, ...] = ()
    remove_troopers: tuple[str, ...] = ()
    put_blocks: tuple[SelectedBlock, ...] = ()
    remove_blocks: tuple[str, ...] = ()
    put_teams: tuple[Fireteam, ...] = ()
    remove_teams: tuple[str, ...] = ()
