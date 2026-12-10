"""Dispatch and record assembly for deterministic profile role heuristics."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..normalize import compact_json
from . import command_roles as _command_roles
from . import network_roles as _network_roles
from . import positioning_roles as _positioning_roles
from . import role_heuristic_common as _role_heuristic_common
from . import utility_roles as _utility_roles
from .command_roles import (
    _simulation_chain_of_command_breakdown,
    _simulation_lieutenant_breakdown,
)
from .models import (
    SimulationScoreRoleSpec,
)
from .network_roles import (
    _combat_instinct_hacker_score,
    _hacking_device_plus_or_white_noise_score,
    _simulation_network_projector_breakdown,
    _tinbot_support_score,
)
from .positioning_roles import (
    _simulation_albedo_mod,
    _simulation_dz_alpha_striker_breakdown,
    _simulation_dz_defender_breakdown,
    _simulation_fast_alpha_striker_breakdown,
    _simulation_midfield_ambusher_breakdown,
    _simulation_midfield_defender_breakdown,
    _simulation_msv_access_level,
)
from .role_common import (
    _empty_unit_role_record,
    _simulation_role_category,
    _simulation_role_record,
)
from .role_heuristic_common import (
    _binary_derived_role_score,
)
from .utility_roles import (
    _baggage_score,
    _evo_hacker_score,
    _ft_master_score,
    _guided_attack_score,
    _sensor_score,
    _simulation_bonus_orders_spender_breakdown,
    _simulation_fireteam_glue_breakdown,
    _simulation_loss_of_lieutenant_resist_breakdown,
    _simulation_order_generation_breakdown,
)
from .weapon_scores import (
    _unit_profile_join_key,
)


def _simulation_derived_role_score(
    row: Mapping[str, Any],
    spec: SimulationScoreRoleSpec,
    role_weights: Mapping[str, Mapping[str, Any]],
    *,
    lieutenant_swc_delta_by_key: Mapping[tuple[Any, ...], float] | None = None,
    lieutenant_cheap_same_loadout_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    lieutenant_same_wip_options_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    lieutenant_decoy_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    chain_of_command_identical_profile_by_key: Mapping[tuple[Any, ...], bool] | None = None,
) -> tuple[float, str | None, list[dict[str, Any]]]:
    if spec.key == "msv_access":
        level = _simulation_msv_access_level(row, role_weights)
        if level is None:
            return 0.0, None, []
        score = role_weights["msv_access"][f"MSV{level}"]
        return score, f"MSV{level}", [{"component": f"MSV{level}", "score": score}]

    if spec.key == "albedo_shooter":
        mod = _simulation_albedo_mod(row, role_weights)
        if mod is None:
            return 0.0, None, []
        score = role_weights["albedo_shooter"][f"Albedo -{mod}"]
        return score, f"Albedo -{mod}", [{"component": f"Albedo -{mod}", "score": score}]

    if spec.key == "dz_defender":
        breakdown = _simulation_dz_defender_breakdown(row, role_weights)
        raw_score = sum(float(item["score"]) for item in breakdown)
        score = min(float(role_weights["dz_defender"].get("max_score", 10.0)), raw_score)
        if not breakdown:
            return 0.0, None, []
        return score, spec.label, breakdown

    if spec.key == "midfield_defender":
        score, breakdown = _simulation_midfield_defender_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, spec.label, breakdown

    if spec.key == "midfield_ambusher":
        score, breakdown = _simulation_midfield_ambusher_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, spec.label, breakdown

    if spec.key == "fast_alpha_striker":
        score, breakdown = _simulation_fast_alpha_striker_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, spec.label, breakdown

    if spec.key == "dz_alpha_striker":
        score, breakdown = _simulation_dz_alpha_striker_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, spec.label, breakdown

    if spec.key == "network_projector":
        score, best_label, breakdown = _simulation_network_projector_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "tinbot_support":
        score, best_label, breakdown = _tinbot_support_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "fireteam_glue":
        score, breakdown = _simulation_fireteam_glue_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, spec.label, breakdown

    if spec.key == "combat_instinct_hacker":
        score, best_label, breakdown = _combat_instinct_hacker_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "ft_master":
        score, best_label, breakdown = _ft_master_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "baggage":
        score, best_label, breakdown = _baggage_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "evo_hacker":
        score, best_label, breakdown = _evo_hacker_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "sensor":
        score, best_label, breakdown = _sensor_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "guided_attack":
        score, best_label, breakdown = _guided_attack_score(row, role_weights)
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "loss_of_lieutenant_resist":
        score, breakdown = _simulation_loss_of_lieutenant_resist_breakdown(
            row,
            role_weights,
        )
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, spec.label, breakdown

    if spec.key == "hacking_device_plus_or_white_noise_access":
        score, best_label, breakdown = _hacking_device_plus_or_white_noise_score(
            row,
            role_weights,
        )
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "order_generation":
        score, breakdown = _simulation_order_generation_breakdown(row, role_weights)
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, spec.label, breakdown

    if spec.key == "bonus_orders_spender":
        score, best_label, breakdown = _simulation_bonus_orders_spender_breakdown(
            row,
            role_weights,
        )
        if score <= 0.0:
            return 0.0, None, []
        return score, best_label, breakdown

    if spec.key == "lieutenant":
        row_key = _unit_profile_join_key(row)
        swc_delta = (lieutenant_swc_delta_by_key or {}).get(row_key)
        score, breakdown = _simulation_lieutenant_breakdown(
            row,
            role_weights,
            swc_delta=swc_delta,
            has_cheap_same_loadout_non_lieutenant=bool((lieutenant_cheap_same_loadout_by_key or {}).get(row_key)),
            has_same_wip_lieutenant_options=bool((lieutenant_same_wip_options_by_key or {}).get(row_key)),
        )
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, spec.label, breakdown

    if spec.key == "lieutenant_decoy":
        row_key = _unit_profile_join_key(row)
        score, best_label, breakdown = _binary_derived_role_score(
            role_weights,
            key="lieutenant_decoy",
            component="Lieutenant Decoy",
            matches=bool((lieutenant_decoy_by_key or {}).get(row_key)),
        )
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, best_label, breakdown

    if spec.key == "chain_of_command":
        row_key = _unit_profile_join_key(row)
        score, breakdown = _simulation_chain_of_command_breakdown(
            row,
            role_weights,
            has_identical_non_chain_profile=bool((chain_of_command_identical_profile_by_key or {}).get(row_key)),
        )
        if score <= 0.0:
            return 0.0, None, breakdown
        return score, spec.label, breakdown

    return 0.0, None, []


def _derived_simulation_role_record(
    row: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
    role_weights: Mapping[str, Mapping[str, Any]],
    lieutenant_swc_delta_by_key: Mapping[tuple[Any, ...], float] | None = None,
    lieutenant_cheap_same_loadout_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    lieutenant_same_wip_options_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    lieutenant_decoy_by_key: Mapping[tuple[Any, ...], bool] | None = None,
    chain_of_command_identical_profile_by_key: Mapping[tuple[Any, ...], bool] | None = None,
) -> dict[str, Any]:
    score, best_label, breakdown = _simulation_derived_role_score(
        row,
        spec,
        role_weights,
        lieutenant_swc_delta_by_key=lieutenant_swc_delta_by_key,
        lieutenant_cheap_same_loadout_by_key=lieutenant_cheap_same_loadout_by_key,
        lieutenant_same_wip_options_by_key=lieutenant_same_wip_options_by_key,
        lieutenant_decoy_by_key=lieutenant_decoy_by_key,
        chain_of_command_identical_profile_by_key=chain_of_command_identical_profile_by_key,
    )
    category = _simulation_role_category(spec)
    record = _empty_unit_role_record(
        row,
        role_turn=spec.turn,
        category=category,
    )
    record.update(
        {
            "role_has_candidate": score > 0.0,
            "role_score": score,
            "role_raw_score": score,
            "role_best_weapon": best_label,
            "role_best_range_band": spec.range_bands[0] if spec.range_bands else "derived",
            "role_weapon_score_source": "derived_role",
            "role_weapon_score_name": best_label,
            "role_weapon_score_column": f"{spec.key}_score",
            "role_weapon_score_value": score,
            "role_weapon_score_side": spec.turn,
            "role_weapon_score_range": spec.range_group,
            "role_target_count": 1 if score > 0.0 else 0,
            "role_target_weight_total": 1.0 if score > 0.0 else 0.0,
            "role_target_weights_json": compact_json(
                [
                    {
                        "id": spec.key,
                        "label": spec.label,
                        "weight": 1.0,
                    }
                ]
                if score > 0.0
                else []
            ),
            "role_main_profile_source": "unit_profile",
            "role_derived_score": score,
            "role_derived_score_breakdown_json": compact_json(breakdown),
        }
    )
    return _simulation_role_record(record, spec)


_DERIVED_ROLE_MODULES = (
    _role_heuristic_common,
    _positioning_roles,
    _network_roles,
    _utility_roles,
    _command_roles,
)

for _module in _DERIVED_ROLE_MODULES:
    for _name in _module.__all__:
        globals()[_name] = getattr(_module, _name)

__all__ = list(
    dict.fromkeys(
        ["_simulation_derived_role_score", "_derived_simulation_role_record"]
        + [name for module in _DERIVED_ROLE_MODULES for name in module.__all__]
    )
)

del _module, _name
