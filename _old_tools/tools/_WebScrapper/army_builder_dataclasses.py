#!/usr/bin/env python
# coding: utf-8

# In[47]:


from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, List, Any, Callable


# In[48]:


@dataclass(frozen=True)
class PeripheralCatalogEntry:
    id: int
    name: str
    mercs: bool = False


# In[49]:


@dataclass(frozen=True)
class Sectorial:
    id: int
    parent: int
    name: str
    slug: str
    discontinued: bool
    logo: Optional[str] = None
    peripherals: dict[int, PeripheralCatalogEntry] = field(default_factory=dict)


# In[50]:


@dataclass(frozen=True)
class Ammunition:
    id: int
    name: str
    wiki: Optional[str] = None


# In[51]:


@dataclass(frozen=True)
class RangeBand:
    max: int
    mod: int


# In[52]:


@dataclass(frozen=True)
class WeaponRanges:
    short: Optional[RangeBand] = None
    med: Optional[RangeBand] = None
    long: Optional[RangeBand] = None
    max: Optional[RangeBand] = None


# In[53]:


@dataclass(frozen=True)
class Weapon:
    id: int
    type: str
    name: str
    mode: str
    ammunition: Optional[str]
    burst: int
    damage: int
    saving: str
    savingNum: int
    properties: List[str]
    distance: WeaponRanges


# In[54]:


@dataclass(frozen=True)
class NamedEntity:
    id: int
    name: str
    wiki: Optional[str] = None


# In[55]:


@dataclass(frozen=True)
class HackProgram:
    name: str
    opponent: str
    attack: str
    burst: str
    damage: str

    devices: List[int] = field(default_factory=list)
    target: List[str] = field(default_factory=list)
    skillType: List[str] = field(default_factory=list)

    special: Optional[str] = None
    extra: Optional[int] = None


# In[56]:


@dataclass(frozen=True)
class MartialArtLevel:
    name: str
    opponent: str
    attack: str
    burst: str
    damage: str


# In[57]:


@dataclass(frozen=True)
class MetaChemTableEntry:
    id: int
    name: str
    value: str

@dataclass(frozen=True)
class BootyTableEntry:
    id: int
    name: str
    value: str


# In[58]:


# Ex Line Troops
@dataclass(frozen=True)
class Category:
    id: int
    name: str

 # Ex Line Troops
@dataclass(frozen=True)
class Characteristics:
    id: int
    name: str   

@dataclass(frozen=True)
class Extras:
    id: int
    name: str   
    type: str



# In[59]:


@dataclass
class InfinityMetadata:
    sectorials: dict[int, Sectorial] = field(default_factory=dict)
    ammunitions: dict[int, Ammunition] = field(default_factory=dict)
    weapons: dict[int, Weapon] = field(default_factory=dict)
    skills: dict[int, NamedEntity] = field(default_factory=dict)
    equips: dict[int, NamedEntity] = field(default_factory=dict)
    hack: List[HackProgram] = field(default_factory=list)
    martial_arts: List[MartialArtLevel] = field(default_factory=list)
    metachemistry: dict[int, MetaChemTableEntry] = field(default_factory=dict)
    booty: dict[int, BootyTableEntry] = field(default_factory=dict)   


# In[60]:


@dataclass(frozen=True)
class WeaponRef:
    weapon: Weapon
    order: Optional[int] = None


# In[61]:


@dataclass(frozen=True)
class SkillRef:
    skill: NamedEntity
    order: Optional[int] = None
    extra: Optional[List[int]] = None


# In[62]:


@dataclass(frozen=True)
class EquipRef:
    equip: NamedEntity
    order: Optional[int] = None


# In[63]:


@dataclass(frozen=True)
class Profile:
    id: int
    name: str
    move: list[int]

    cc: int
    bs: int
    ph: int
    wip: int
    arm: int
    bts: int

    w: int
    s: int
    ava: int
    type: str

    skills: list[SkillRef]
    equip: list[EquipRef]


# In[64]:


@dataclass(frozen=True)
class PeripheralRef:
    """
    A reference to a peripheral by unit id.

    In the army JSON, option.peripheral is typically like:
      "peripheral": [{"id": 233}, {"id": 237}]
    These ids point at other Unit records (with their own profileGroups/options/weapons).
    """
    unit_id: int


# In[65]:


@dataclass(frozen=True)
class Option:
    id: int
    name: str
    points: int
    swc: str
    minis: int
    disabled: bool

    weapons: list[WeaponRef]
    skills: list[SkillRef]
    equip: list[EquipRef]

    peripherals: list[PeripheralRef] = field(default_factory=list)


# In[66]:


@dataclass(frozen=True)
class ProfileGroup:
    id: int
    isc: str
    category: int
    profiles: list[Profile]
    options: list[Option]


# In[67]:


@dataclass
class Unit:
    id: int
    canonical: int
    name: str
    isc: str
    slug: str

    sectorials: list[Sectorial]
    profile_groups: list[ProfileGroup]

    # ---- analysis helpers ----
    def all_weapons(self) -> list[Weapon]:
        seen = {}
        for pg in self.profile_groups:
            for opt in pg.options:
                for w in opt.weapons:
                    id = w.weapon.id
                    if w.weapon.mode:
                        id = f"{w.weapon.id}_{w.weapon.mode}"

                    seen[id] = w.weapon

        return list(seen.values())


# In[68]:


@dataclass
class InfinityArmies:
    meta: InfinityMetadata
    catalogs: dict[str, Any] = field(init=False)

    # sectiorial -> list of ArmyList (vanilla + sectorials)
    armies_by_sectorial: dict[str, List[dict]] = field(default_factory=dict)

    # unit_id -> Unit (across all Sectorials)
    units_by_id: dict[int, Unit] = field(default_factory=dict)

    # canonical_id -> list[Unit]
    units_by_canonical: dict[int, List[Unit]] = field(default_factory=dict)

    def __post_init__(self):
        self.catalogs = {
            "skills": sorted(s.name for s in self.meta.skills.values()),
            "equipment": sorted(e.name for e in self.meta.equips.values()),
            "weapons": sorted(w.name for w in self.meta.weapons.values()),
        }


# In[69]:


@dataclass
class UnitQuery:
    # ---- string matches ----
    skills: Optional[list[str]] = None
    equipment: Optional[list[str]] = None
    weapons: Optional[list[str]] = None

    # ---- numeric profile constraints ----
    cc: Optional[Callable[[int], bool]] = None
    bs: Optional[Callable[[int], bool]] = None
    ph: Optional[Callable[[int], bool]] = None
    wip: Optional[Callable[[int], bool]] = None
    arm: Optional[Callable[[int], bool]] = None
    bts: Optional[Callable[[int], bool]] = None
    w: Optional[Callable[[int], bool]] = None
    s: Optional[Callable[[int], bool]] = None

    # ---- option-level ----
    points: Optional[Callable[[int], bool]] = None
    swc: Optional[Callable[[float], bool]] = None
    order_type: Optional[str] = None  # "REGULAR", "IRREGULAR"

    # ---- tags / categories ----
    troop_type: Optional[str] = None  # "LI", "MI", "HI", "REM", "TAG"

