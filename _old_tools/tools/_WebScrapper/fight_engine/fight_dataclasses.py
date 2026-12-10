#!/usr/bin/env python
# coding: utf-8

# In[13]:


from __future__ import annotations
from army_builder_dataclasses import (  # type: ignore
    InfinityMetadata,
    InfinityArmies,
    Faction,
    Weapon,
    NamedEntity,
    WeaponRef,
    SkillRef,
    EquipRef,
    Profile,
    Option,
    ProfileGroup,
    Unit,
    WeaponRanges,
    RangeBand,
    Ammunition,
    HackProgram,
    MartialArtLevel,
    MetaChemTableEntry,
    BootyTableEntry,
    UnitQuery
)
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import Callable, Iterable, Optional


from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List, Tuple, Callable
import math
import random


# In[14]:


from pathlib import Path
nb = Path.cwd() / "army_builder_dataclasses.ipynb"
get_ipython().system('{sys.executable} -m nbconvert "{nb}" --to python')


# In[15]:


# Ensure current directory is on sys.path
cwd = Path.cwd()
if str(cwd) not in sys.path:
    sys.path.insert(0, str(cwd))


# In[16]:


# ----------------------------
# Enums / core config
# ----------------------------

class AroAction(Enum):
    BS_ATTACK = "BS_ATTACK"
    DODGE = "DODGE"
    RESET = "RESET"
    IDLE = "IDLE"


# In[ ]:


class Ammo(Enum):
    No_dmg = "-"
    N = "N"
    AP = "AP"
    N_EM = "N+E/M"
    EXP = "EXP"
    Shock = "Shock"
    DA = "DA"
    AP_DA = "AP+DA"
    AP_EXP = "AP+EXP"
    EM = "E/M"
    T2 = "T2"
    Smoke = "Smoke"
    Eclipse = "Eclipse"
    Stun = "Stun"
    AP_Shock = "AP+Shock"
    PARA = "PARA"
    AP_T2 = "AP+T2"


class SaveType(Enum):
    ARM = "ARM"
    BTS = "BTS"
    ARM_AND_BTS = "ARM_AND_BTS"  # for plasma-like resolution


@dataclass(frozen=True)
class RangeSpec:
    """
    Which range band to use for the attack mod. If None, we derive from distance.
    """
    band: Optional[str] = None       # "short" | "med" | "long" | "max"
    distance: Optional[int] = None


@dataclass
class TrooperWoundsModel:
    """
    Minimal model. You can replace with full Infinity wound structure later:
      - W: wounds, STR for remotes/tags, NWI, Dogged, etc.
    """
    total_wounds: int = 1


@dataclass
class TrooperStateModel:
    """
    States we might apply. Extend as needed.
    """
    stunned: bool = False
    immobilized: bool = False
    unconscious: bool = False


@dataclass
class ImmunityModel:
    """
    Extend with actual N5 Immunity details later.
    """
    total: bool = False          # treat as ignores ammo special effects (simplified)
    shock: bool = False          # placeholder
    continuous: bool = False     # ignore CONT (simplified)


@dataclass
class AttackProfile:
    """
    Inputs describing a single attack declaration for a trooper.
    """
    action: AroAction
    range: Optional[int] = 0
    weapon_name: Optional[str] = None        # used if action == BS_ATTACK
    # template: no FtF (simplified) unless you override
    is_direct_template: bool = False
    apply_cover: bool = True

    # Overrides / knobs
    burst_override: Optional[int] = None     # override calculated burst
    # "Special Die" count (if you implement)
    special_die: int = 0
    ammo_override: Optional[List[Ammo]] = None
    save_type_override: Optional[SaveType] = None

    # If dodging or reset:
    dodge_mod: int = 0
    reset_mod: int = 0


@dataclass
class DerivedAttack:
    """
    Derived attack numbers used during resolution.
    """
    target_number: int                      # success on 1..target_number
    burst: int
    damage: int                             # PS / Damage
    save_type: SaveType
    ammo: List[Ammo]
    bs_mod_total: int
    # whether FtF applies (false for templates here)
    uses_f2f: bool


# In[ ]:


# ----------------------------
# Exchange simulation
# ----------------------------

@dataclass
class ExchangeInputs:
    active_profile: any
    reactive_profile: any

    active_wounds_model: TrooperWoundsModel
    reactive_wounds_model: TrooperWoundsModel

    active_immunities: ImmunityModel = field(default_factory=ImmunityModel)
    reactive_immunities: ImmunityModel = field(default_factory=ImmunityModel)

    active_attack: AttackProfile = field(
        default_factory=lambda: AttackProfile(action=AroAction.BS_ATTACK))
    reactive_attack: AttackProfile = field(
        default_factory=lambda: AttackProfile(action=AroAction.BS_ATTACK))

    # Cover is computed per attack; these are for stateful “is target in cover?”
    active_in_cover: bool = True
    reactive_in_cover: bool = True

    full_active_name: str = ""
    full_reactive_name: str = ""

    active_weapon: Optional[str] = None
    reactive_weapon: Optional[str] = None
    active_weapon_ammo: Optional[str] = None
    reactive_weapon_ammo: Optional[str] = None


@dataclass
class ExchangeOutputs:
    p_active_win: float
    p_tie: float
    p_reactive_win: float

    active_avg_wounds: float
    active_p_kill: float
    active_p_partial: float
    active_p_stop_state: float

    reactive_avg_wounds: float
    reactive_p_kill: float
    reactive_p_partial: float
    reactive_p_stop_state: float

    full_active_name: str = ""
    full_reactive_name: str = ""

    active_weapon: Optional[str] = None
    reactive_weapon: Optional[str] = None
    active_weapon_ammo: Optional[str] = None
    reactive_weapon_ammo: Optional[str] = None


# In[19]:


print("fight_dataclasses loaded")
