"""Compatibility facade for the split combat-analysis implementation.

New code should import from ``infinity_army_tools_python.combat_analysis``.
"""

from __future__ import annotations

from .combat_analysis import core as _core
from .combat_analysis import models as _models
from .combat_analysis import output as _output
from .combat_analysis import profile_attributes as _profile_attributes
from .combat_analysis import simulation_roles as _simulation_roles
from .combat_analysis import weapon_scores as _weapon_scores
from .specialist_weight import load_specialist_weight_config as load_specialist_weight_config
from .weapon_analysis import attack_attribute_for_weapon as attack_attribute_for_weapon
from .weapon_analysis import attack_mod_for_weapon as attack_mod_for_weapon
from .weapon_analysis import is_comms_attack_weapon as is_comms_attack_weapon
from .weapon_analysis import is_hacking_program as is_hacking_program
from .weapon_analysis import profile_from_row as profile_from_row
from .weapon_analysis import weapon_profiles_from_metadata as weapon_profiles_from_metadata

_IMPLEMENTATION_MODULES = (
    _models,
    _core,
    _profile_attributes,
    _weapon_scores,
    _simulation_roles,
    _output,
)

for _module in _IMPLEMENTATION_MODULES:
    for _name in _module.__all__:
        globals()[_name] = getattr(_module, _name)

__all__ = list(
    dict.fromkeys(
        name
        for module in _IMPLEMENTATION_MODULES
        for name in module.__all__
    )
)

del _module, _name
