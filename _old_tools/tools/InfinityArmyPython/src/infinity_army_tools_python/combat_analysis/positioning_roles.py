"""Deployment, positioning, visual-modifier, and alpha-strike role heuristics."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

from ..weapon_analysis import (
    _to_int,
)
from .core import (
    _has_killer_hacking_device_text,
    _json_names,
    _row_text,
)
from .models import (
    SIMULATION_ARMED_TURRET_TERMS,
    SIMULATION_DISCOVER_TOOL_TERMS,
    SIMULATION_DROP_BEAR_TERMS,
    SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS,
    SIMULATION_DZ_DEFENDER_MINE_TERMS,
    SIMULATION_DZ_DEFENDER_PERIMETER_TERMS,
    SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS,
    SIMULATION_MIDFIELD_PERIMETER_TERMS,
    SIMULATION_MINE_DISPENSER_TERMS,
    SIMULATION_STOPPING_WEAPON_TERMS,
)
from .role_common import (
    _has_any_text_term,
    _normalized_text,
    _row_loadout_names,
    _row_loadout_text,
)
from .role_heuristic_common import (
    _append_score_component,
    _capped_component_score,
    _is_mine_name,
    _row_has_skill,
)


def _simulation_msv_access_level(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> int | None:
    text = _row_text(row)
    msv_weights = role_weights.get("msv_access", {})
    levels = [
        int(match.group(1)) for key in msv_weights if (match := re.fullmatch(r"MSV([1-3])", str(key).strip(), re.IGNORECASE))
    ]
    for level in sorted(levels, reverse=True):
        if re.search(rf"\bmsv\s*l?\s*{level}\b", text):
            return level
        if re.search(rf"\bmultispectral\s+visor[^\d]*(?:level|l)?\s*{level}\b", text):
            return level
    return None


def _simulation_albedo_mod(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, float]],
) -> int | None:
    text = _row_text(row)
    albedo_weights = role_weights.get("albedo_shooter", {})
    mods = [
        int(match.group(1))
        for key in albedo_weights
        if (match := re.fullmatch(r"Albedo\s*-\s*([36])", str(key).strip(), re.IGNORECASE))
    ]
    for mod in sorted(mods, reverse=True):
        if re.search(rf"\balbedo[^\d-]*-\s*{mod}\b", text):
            return mod
    return None


def _simulation_dz_defender_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, float]],
) -> list[dict[str, Any]]:
    text = _row_text(row)
    loadout_text = _row_loadout_text(row)
    dz_weights = role_weights.get("dz_defender", {})
    has_minelayer = "minelayer" in text
    has_mine = _has_any_text_term(loadout_text, SIMULATION_DZ_DEFENDER_MINE_TERMS)
    has_deployable_repeater = _has_any_text_term(
        loadout_text,
        SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS,
    )
    breakdown: list[dict[str, Any]] = []
    if has_minelayer and (score := dz_weights.get("minelayer", 0.0)) > 0.0:
        breakdown.append({"component": "Minelayer", "score": score})
    if "decoy" in text and (score := dz_weights.get("decoy", 0.0)) > 0.0:
        breakdown.append({"component": "Decoy", "score": score})
    if ("repeater" in loadout_text or has_deployable_repeater) and (score := dz_weights.get("repeater", 0.0)) > 0.0:
        breakdown.append({"component": "Repeater", "score": score})
    if has_mine and not has_minelayer and (score := dz_weights.get("non_minelayer_mine", 0.0)) > 0.0:
        breakdown.append({"component": "non-Minelayer mine", "score": score})
    if (
        _has_any_text_term(loadout_text, SIMULATION_DZ_DEFENDER_PERIMETER_TERMS)
        and (score := dz_weights.get("perimeter_weapon", 0.0)) > 0.0
    ):
        breakdown.append({"component": "perimeter weapon / turret", "score": score})
    if has_deployable_repeater and (score := dz_weights.get("deployable_repeater", 0.0)) > 0.0:
        breakdown.append({"component": "Deployable Repeater", "score": score})
    if "holomask" in text and (score := dz_weights.get("holomask", 0.0)) > 0.0:
        breakdown.append({"component": "Holomask", "score": score})
    if ("camouflage" in text or "camouflaged state" in text) and (score := dz_weights.get("camouflage", 0.0)) > 0.0:
        breakdown.append({"component": "Camouflage", "score": score})
    return breakdown


def _has_forward_deployment_distance(text: str, *, inches: int) -> bool:
    equivalents = ("8", "20") if inches == 8 else ("4", "10")
    distance_pattern = "|".join(re.escape(value) for value in equivalents)
    return bool(
        re.search(
            rf"forward deployment\s*\[[^\]]*(?:\+)?\s*(?:{distance_pattern})\s*(?:in|inch|inches|\"|cm)?[^\]]*\]",
            text,
        )
    )


def _has_non_minelayer_mine(names: Sequence[str], *, has_minelayer: bool) -> bool:
    return not has_minelayer and any(_is_mine_name(name) for name in names)


def _has_other_deployable_weapon(names: Sequence[str]) -> bool:
    counted_terms = (
        *SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS,
        *SIMULATION_DZ_DEFENDER_PERIMETER_TERMS,
        *SIMULATION_DROP_BEAR_TERMS,
        *SIMULATION_MINE_DISPENSER_TERMS,
        *SIMULATION_ARMED_TURRET_TERMS,
        "mine",
        "mines",
        "cybermine",
    )
    for name in names:
        normalized = _normalized_text(name)
        if not _has_any_text_term(normalized, SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS):
            continue
        if any(term in normalized for term in counted_terms):
            continue
        return True
    return False


def _simulation_midfield_defender_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, float]],
) -> tuple[float, list[dict[str, Any]]]:
    text = _row_text(row)
    loadout_text = _row_loadout_text(row)
    weapon_text = " ".join(_json_names(row, "weapon_names_json")).replace("\xa0", " ").casefold()
    loadout_names = _row_loadout_names(row)
    weights = role_weights.get("midfield_defender", {})
    breakdown: list[dict[str, Any]] = []

    if _has_forward_deployment_distance(text, inches=4):
        _append_score_component(
            breakdown,
            weights,
            "forward_deployment_4",
            'Forward Deployment [4"]',
            "access",
        )
    if _has_forward_deployment_distance(text, inches=8):
        _append_score_component(
            breakdown,
            weights,
            "forward_deployment_8",
            'Forward Deployment [8"]',
            "access",
        )
    if re.search(r"\binfiltration\b", text):
        _append_score_component(breakdown, weights, "infiltration", "Infiltration", "access")
    if "strategic deployment" in text:
        _append_score_component(
            breakdown,
            weights,
            "strategic_deployment",
            "Strategic Deployment",
            "access",
        )

    access_score = _capped_component_score(
        breakdown,
        category="access",
        cap=float(weights.get("access_max_score", 3.0)),
    )
    if access_score <= 0.0:
        return 0.0, []

    has_minelayer = "minelayer" in text
    has_deployable_repeater = _has_any_text_term(
        loadout_text,
        SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS,
    )
    if has_minelayer:
        _append_score_component(breakdown, weights, "minelayer", "Minelayer", "payload")
    if "repeater" in loadout_text or has_deployable_repeater:
        _append_score_component(breakdown, weights, "repeater", "Repeater", "payload")
    if has_deployable_repeater:
        _append_score_component(
            breakdown,
            weights,
            "deployable_repeater",
            "Deployable Repeater",
            "payload",
        )
    if _has_any_text_term(loadout_text, SIMULATION_MIDFIELD_PERIMETER_TERMS):
        _append_score_component(
            breakdown,
            weights,
            "perimeter_weapon",
            "perimeter weapon / CrazyKoala / MadTrap",
            "payload",
        )
    if _has_any_text_term(loadout_text, SIMULATION_ARMED_TURRET_TERMS):
        _append_score_component(breakdown, weights, "armed_turret", "Armed Turret", "payload")
    if _has_non_minelayer_mine(loadout_names, has_minelayer=has_minelayer):
        _append_score_component(
            breakdown,
            weights,
            "non_minelayer_mine",
            "non-Minelayer mine",
            "payload",
        )
    if _has_any_text_term(loadout_text, SIMULATION_DROP_BEAR_TERMS):
        _append_score_component(breakdown, weights, "drop_bears", "Drop Bears", "payload")
    if _has_any_text_term(loadout_text, SIMULATION_MINE_DISPENSER_TERMS):
        _append_score_component(breakdown, weights, "mine_dispenser", "Mine Dispenser", "payload")
    if _has_other_deployable_weapon(loadout_names):
        _append_score_component(
            breakdown,
            weights,
            "other_deployable_weapon",
            "other deployable weapon",
            "payload",
        )

    if "camouflage" in text or "camouflaged state" in text:
        _append_score_component(breakdown, weights, "camouflage", "Camouflage", "concealment")
    if "decoy" in text:
        _append_score_component(breakdown, weights, "decoy", "Decoy", "concealment")
    if "holomask" in text:
        _append_score_component(breakdown, weights, "holomask", "Holomask", "concealment")
    if "holoecho" in text or "holoprojector" in text:
        _append_score_component(
            breakdown,
            weights,
            "holoecho_holoprojector",
            "Holoecho / Holoprojector",
            "concealment",
        )

    if _has_any_text_term(weapon_text, SIMULATION_STOPPING_WEAPON_TERMS):
        _append_score_component(
            breakdown,
            weights,
            "stopping_weapon",
            "E/M, PARA, Adhesive, Stun, or Isolation-style weapon",
            "deterrence",
        )
    if _has_any_text_term(loadout_text, SIMULATION_DISCOVER_TOOL_TERMS):
        _append_score_component(
            breakdown,
            weights,
            "sensor_discover",
            "Sensor / strong Discover tool",
            "deterrence",
        )
    if "sixth sense" in text or "combat instinct" in text:
        _append_score_component(
            breakdown,
            weights,
            "sixth_sense_combat_instinct",
            "Sixth Sense / Combat Instinct",
            "deterrence",
        )

    payload_score = _capped_component_score(
        breakdown,
        category="payload",
        cap=float(weights.get("payload_max_score", 4.0)),
    )
    concealment_score = _capped_component_score(
        breakdown,
        category="concealment",
        cap=float(weights.get("concealment_max_score", 3.0)),
    )
    deterrence_score = _capped_component_score(
        breakdown,
        category="deterrence",
        cap=float(weights.get("deterrence_max_score", 2.0)),
    )
    total_score = min(
        float(weights.get("max_score", 10.0)),
        access_score + payload_score + concealment_score + deterrence_score,
    )
    breakdown.extend(
        [
            {"component": "access subtotal", "category": "subtotal", "score": access_score},
            {"component": "payload subtotal", "category": "subtotal", "score": payload_score},
            {
                "component": "concealment subtotal",
                "category": "subtotal",
                "score": concealment_score,
            },
            {
                "component": "deterrence subtotal",
                "category": "subtotal",
                "score": deterrence_score,
            },
        ]
    )
    return total_score, breakdown


def _simulation_midfield_access_breakdown(
    text: str,
    weights: Mapping[str, float],
    *,
    forward_deployment_4_label: str,
    forward_deployment_8_label: str,
    include_airborne_bucket: bool,
) -> list[dict[str, Any]]:
    breakdown: list[dict[str, Any]] = []
    if _has_forward_deployment_distance(text, inches=4):
        _append_score_component(
            breakdown,
            weights,
            "forward_deployment_4",
            forward_deployment_4_label,
            "access",
        )
    if _has_forward_deployment_distance(text, inches=8):
        _append_score_component(
            breakdown,
            weights,
            "forward_deployment_8",
            forward_deployment_8_label,
            "access",
        )
    if re.search(r"\binfiltration\b", text):
        _append_score_component(breakdown, weights, "infiltration", "Infiltration", "access")
    if "strategic deployment" in text:
        _append_score_component(
            breakdown,
            weights,
            "strategic_deployment",
            "Strategic Deployment",
            "access",
        )
    if include_airborne_bucket and ("parachutist" in text or "combat jump" in text):
        _append_score_component(
            breakdown,
            weights,
            "parachutist_combat_jump",
            "Parachutist / Combat Jump",
            "access",
        )
    return breakdown


def _simulation_midfield_ambusher_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, float]],
) -> tuple[float, list[dict[str, Any]]]:
    text = _row_text(row)
    weights = role_weights.get("midfield_ambusher", {})
    breakdown = _simulation_midfield_access_breakdown(
        text,
        weights,
        forward_deployment_4_label='Forward Deployment [4"]',
        forward_deployment_8_label='Forward Deployment [8"]',
        include_airborne_bucket=True,
    )
    access_score = _capped_component_score(
        breakdown,
        category="access",
        cap=float(weights.get("access_max_score", 4.0)),
    )
    if access_score <= 0.0:
        return 0.0, []

    if "camouflage" in text or "camouflaged state" in text:
        _append_score_component(breakdown, weights, "camouflage", "Camouflage", "concealment")
    if "hidden deployment" in text:
        _append_score_component(
            breakdown,
            weights,
            "hidden_deployment",
            "Hidden Deployment",
            "concealment",
        )
    if "decoy" in text:
        _append_score_component(breakdown, weights, "decoy", "Decoy", "concealment")
    if "minelayer" in text:
        _append_score_component(breakdown, weights, "minelayer", "Minelayer", "concealment")

    concealment_score = _capped_component_score(
        breakdown,
        category="concealment",
        cap=float(weights.get("concealment_max_score", 6.0)),
    )
    total_score = min(
        float(weights.get("max_score", 10.0)),
        access_score + concealment_score,
    )
    breakdown.extend(
        [
            {"component": "access subtotal", "category": "subtotal", "score": access_score},
            {
                "component": "concealment subtotal",
                "category": "subtotal",
                "score": concealment_score,
            },
        ]
    )
    return total_score, breakdown


def _bounded_float(value: float, *, minimum: float, maximum: float) -> float:
    return min(maximum, max(minimum, value))


def _role_weight_float(
    weights: Mapping[str, float],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _fast_alpha_ph_multiplier(
    *,
    ph: int,
    baseline: float,
    minimum: float,
    maximum: float,
) -> float:
    if baseline <= 0.0:
        return 1.0
    return _bounded_float(float(ph) / baseline, minimum=minimum, maximum=maximum)


def _deployment_skill_effective_ph(
    row: Mapping[str, Any],
    skill: str,
    *,
    default_ph: int,
) -> int:
    skill_pattern = re.escape(_normalized_text(skill))
    override_values: list[int] = []
    for name in _json_names(row, "skill_names_json"):
        normalized = _normalized_text(name)
        if not re.search(rf"\b{skill_pattern}\b", normalized):
            continue
        if match := re.search(r"\bph\s*=?\s*(\d+)\b", normalized):
            override_values.append(int(match.group(1)))
    return max(override_values, default=default_ph)


def _has_enemy_dz_parachutist(row: Mapping[str, Any]) -> bool:
    enemy_dz_terms = (
        "enemy deployment zone",
        "enemy dz",
        "deployment zone",
        "dep zone",
        "dz",
    )
    for name in _json_names(row, "skill_names_json"):
        normalized = _normalized_text(name)
        if "parachutist" in normalized and any(term in normalized for term in enemy_dz_terms):
            return True
    return False


def _append_fast_alpha_component(
    breakdown: list[dict[str, Any]],
    *,
    component: str,
    category: str,
    score: float,
) -> None:
    if score <= 0.0:
        return
    breakdown.append({"component": component, "category": category, "score": score})


def _fast_alpha_dodge_bonus_inches(text: str) -> int:
    bonuses: list[int] = []
    for match in re.finditer(
        r"\bdodge\b[^\d+]{0,16}\+\s*(\d+)",
        text,
    ):
        bonuses.append(int(match.group(1)))
    return max(bonuses, default=0)


def _fast_alpha_starting_position(
    text: str,
    weights: Mapping[str, float],
) -> tuple[float, float]:
    starting_position = _role_weight_float(
        weights,
        "normal_starting_position",
        _role_weight_float(weights, "own_dz_edge", 12.0),
    )
    order_tax = 0.0

    if _has_forward_deployment_distance(text, inches=4):
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "forward_deployment_4_starting_position", 16.0),
        )
    if _has_forward_deployment_distance(text, inches=8):
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "forward_deployment_8_starting_position", 20.0),
        )
    if re.search(r"\binfiltration\b", text):
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "infiltration_starting_position", 24.0),
        )
    if re.search(r"\bimpersonation\b", text):
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "impersonation_starting_position", 24.0),
        )
    if "strategic deployment" in text:
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "strategic_deployment_starting_position", 16.0),
        )
    if "parachutist" in text or "combat jump" in text:
        starting_position = max(
            starting_position,
            _role_weight_float(weights, "combat_jump_or_parachutist_starting_position", 24.0),
        )
        order_tax = _role_weight_float(weights, "combat_jump_or_parachutist_order_tax", 1.0)

    return starting_position, order_tax


def _fast_alpha_deployment_breakdown(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, float],
) -> list[dict[str, Any]]:
    ph = _to_int(row.get("ph"), 10) or 10
    breakdown: list[dict[str, Any]] = []

    if _has_forward_deployment_distance(text, inches=4):
        _append_fast_alpha_component(
            breakdown,
            component='Forward Deployment [4"]',
            category="deployment",
            score=_role_weight_float(weights, "forward_deployment_4", 1.25),
        )
    if _has_forward_deployment_distance(text, inches=8):
        _append_fast_alpha_component(
            breakdown,
            component='Forward Deployment [8"]',
            category="deployment",
            score=_role_weight_float(weights, "forward_deployment_8", 2.5),
        )
    if re.search(r"\binfiltration\b", text):
        multiplier = _fast_alpha_ph_multiplier(
            ph=ph,
            baseline=_role_weight_float(weights, "infiltration_ph_baseline", 13.0),
            minimum=_role_weight_float(weights, "infiltration_ph_min_multiplier", 0.7),
            maximum=_role_weight_float(weights, "infiltration_ph_max_multiplier", 1.1),
        )
        _append_fast_alpha_component(
            breakdown,
            component="Infiltration",
            category="deployment",
            score=_role_weight_float(weights, "infiltration", 3.75) * multiplier,
        )
    if "parachutist" in text or "combat jump" in text:
        multiplier = 1.0
        if "combat jump" in text:
            multiplier = _fast_alpha_ph_multiplier(
                ph=ph,
                baseline=_role_weight_float(weights, "combat_jump_ph_baseline", 13.0),
                minimum=_role_weight_float(weights, "combat_jump_ph_min_multiplier", 0.6),
                maximum=_role_weight_float(weights, "combat_jump_ph_max_multiplier", 1.15),
            )
        _append_fast_alpha_component(
            breakdown,
            component="Combat Jump / Parachutist",
            category="deployment",
            score=_role_weight_float(weights, "combat_jump_or_parachutist", 2.5) * multiplier,
        )
    if re.search(r"\bimpersonation\b", text):
        _append_fast_alpha_component(
            breakdown,
            component="Impersonation",
            category="deployment",
            score=_role_weight_float(weights, "impersonation", 5.0),
        )
    if "strategic deployment" in text:
        _append_fast_alpha_component(
            breakdown,
            component="Strategic Deployment",
            category="deployment",
            score=_role_weight_float(weights, "strategic_deployment", 1.25),
        )

    return breakdown


def _fast_alpha_movement_breakdown(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, float],
) -> tuple[float, list[dict[str, Any]]]:
    move_first = float(_to_int(row.get("move_first"), 4) or 4)
    move_second = float(_to_int(row.get("move_second"), 4) or 4)
    starting_position, order_tax = _fast_alpha_starting_position(text, weights)
    enemy_dz_edge = _role_weight_float(weights, "enemy_dz_edge", 36.0)
    safe_route_multiplier = _role_weight_float(weights, "safe_route_multiplier", 1.25)
    distance_to_enemy_dz = max(0.0, enemy_dz_edge - starting_position)
    effective_distance = distance_to_enemy_dz * safe_route_multiplier
    has_climbing_plus = "climbing plus" in text
    has_super_jump = "super-jump" in text or "super jump" in text
    effective_move_per_order = move_first + move_second
    if has_climbing_plus:
        effective_move_per_order += _role_weight_float(
            weights,
            "climbing_plus_effective_move_bonus",
            0.5,
        )
    if has_super_jump:
        effective_move_per_order += _role_weight_float(
            weights,
            "super_jump_effective_move_bonus",
            0.5,
        )
    effective_move_per_order = max(0.1, effective_move_per_order)
    movement_orders = math.ceil(effective_distance / effective_move_per_order) if effective_distance > 0 else 0
    orders_to_enemy_dz = movement_orders + max(0, math.ceil(order_tax))
    order_score = _bounded_float(
        _role_weight_float(weights, "movement_order_score_base", 8.0)
        - (_role_weight_float(weights, "movement_order_score_per_order", 1.5) * orders_to_enemy_dz),
        minimum=_role_weight_float(weights, "movement_order_score_min", 0.5),
        maximum=_role_weight_float(weights, "movement_cap", 7.0),
    )

    breakdown = [
        {
            "component": "orders to enemy DZ",
            "category": "diagnostic",
            "score": float(orders_to_enemy_dz),
        },
        {
            "component": "starting position",
            "category": "diagnostic",
            "score": starting_position,
        },
        {
            "component": "effective distance",
            "category": "diagnostic",
            "score": effective_distance,
        },
        {
            "component": "order-distance score",
            "category": "movement",
            "score": order_score,
        },
    ]

    if move_first >= 8:
        move_first_bonus = _role_weight_float(weights, "move_first_8_bonus", 1.5)
    elif move_first >= 6:
        move_first_bonus = _role_weight_float(weights, "move_first_6_bonus", 1.0)
    elif move_first >= 5:
        move_first_bonus = _role_weight_float(weights, "move_first_5_bonus", 0.5)
    else:
        move_first_bonus = 0.0
    _append_fast_alpha_component(
        breakdown,
        component="MOV first bonus",
        category="movement",
        score=move_first_bonus,
    )

    move_total = move_first + move_second
    if move_total >= 14:
        move_total_bonus = _role_weight_float(weights, "move_total_14_bonus", 1.5)
    elif move_total >= 12:
        move_total_bonus = _role_weight_float(weights, "move_total_12_bonus", 1.0)
    elif move_total >= 10:
        move_total_bonus = _role_weight_float(weights, "move_total_10_bonus", 0.5)
    else:
        move_total_bonus = 0.0
    _append_fast_alpha_component(
        breakdown,
        component="MOV total bonus",
        category="movement",
        score=move_total_bonus,
    )

    if has_climbing_plus:
        _append_fast_alpha_component(
            breakdown,
            component="Climbing Plus",
            category="movement",
            score=_role_weight_float(weights, "climbing_plus_mobility_bonus", 0.75),
        )
    if has_super_jump:
        _append_fast_alpha_component(
            breakdown,
            component="Super-Jump",
            category="movement",
            score=_role_weight_float(weights, "super_jump_mobility_bonus", 0.75),
        )

    dodge_bonus_inches = _fast_alpha_dodge_bonus_inches(text)
    if dodge_bonus_inches >= 4:
        dodge_score = _role_weight_float(weights, "dodge_4_bonus", 1.0)
    elif dodge_bonus_inches >= 3:
        dodge_score = _role_weight_float(weights, "dodge_3_bonus", 0.75)
    elif dodge_bonus_inches >= 2:
        dodge_score = _role_weight_float(weights, "dodge_2_bonus", 0.5)
    else:
        dodge_score = 0.0
    _append_fast_alpha_component(
        breakdown,
        component="Dodge movement bonus",
        category="movement",
        score=dodge_score,
    )

    movement_score = _capped_component_score(
        breakdown,
        category="movement",
        cap=_role_weight_float(weights, "movement_cap", 7.0),
    )
    breakdown.append({"component": "movement subtotal", "category": "subtotal", "score": movement_score})
    return movement_score, breakdown


def _simulation_fast_alpha_striker_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, float]],
) -> tuple[float, list[dict[str, Any]]]:
    text = _row_text(row)
    weights = role_weights.get("fast_alpha_striker", {})
    deployment_breakdown = _fast_alpha_deployment_breakdown(row, text, weights)
    deployment_score = _capped_component_score(
        deployment_breakdown,
        category="deployment",
        cap=_role_weight_float(weights, "deployment_cap", 3.0),
    )
    movement_score, movement_breakdown = _fast_alpha_movement_breakdown(row, text, weights)
    total_score = min(
        _role_weight_float(weights, "max_score", 10.0),
        deployment_score + movement_score,
    )
    breakdown = [
        *deployment_breakdown,
        {"component": "deployment subtotal", "category": "subtotal", "score": deployment_score},
        *movement_breakdown,
    ]
    return total_score, breakdown


def _dz_alpha_insertion_breakdown(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, float],
) -> list[dict[str, Any]]:
    ph = _to_int(row.get("ph"), 10) or 10
    breakdown: list[dict[str, Any]] = []

    if re.search(r"\bimpersonation\b", text):
        _append_fast_alpha_component(
            breakdown,
            component="Impersonation",
            category="insertion",
            score=_role_weight_float(weights, "impersonation", 8.0),
        )

    if _has_enemy_dz_parachutist(row):
        _append_fast_alpha_component(
            breakdown,
            component="Parachutist with enemy-DZ access",
            category="insertion",
            score=_role_weight_float(weights, "parachutist_enemy_dz", 7.0),
        )

    if _row_has_skill(row, "Combat Jump"):
        effective_ph = _deployment_skill_effective_ph(row, "Combat Jump", default_ph=ph)
        if effective_ph >= _role_weight_float(weights, "combat_jump_min_ph", 13.0):
            multiplier = _fast_alpha_ph_multiplier(
                ph=effective_ph,
                baseline=_role_weight_float(weights, "combat_jump_ph_baseline", 13.0),
                minimum=_role_weight_float(weights, "combat_jump_ph_min_multiplier", 0.6),
                maximum=_role_weight_float(weights, "combat_jump_ph_max_multiplier", 1.15),
            )
            _append_fast_alpha_component(
                breakdown,
                component=f"Combat Jump PH {effective_ph}",
                category="insertion",
                score=_role_weight_float(weights, "combat_jump", 4.0) * multiplier,
            )

    if _row_has_skill(row, "Infiltration"):
        effective_ph = _deployment_skill_effective_ph(row, "Infiltration", default_ph=ph)
        if effective_ph >= _role_weight_float(weights, "infiltration_min_ph", 13.0):
            multiplier = _fast_alpha_ph_multiplier(
                ph=effective_ph,
                baseline=_role_weight_float(weights, "infiltration_ph_baseline", 15.0),
                minimum=_role_weight_float(weights, "infiltration_ph_min_multiplier", 0.7),
                maximum=_role_weight_float(weights, "infiltration_ph_max_multiplier", 1.1),
            )
            _append_fast_alpha_component(
                breakdown,
                component=f"Infiltration PH {effective_ph}",
                category="insertion",
                score=_role_weight_float(weights, "infiltration", 5.0) * multiplier,
            )

    return breakdown


def _dz_alpha_reliability_breakdown(
    row: Mapping[str, Any],
    text: str,
    weights: Mapping[str, float],
) -> list[dict[str, Any]]:
    breakdown: list[dict[str, Any]] = []
    if "camouflage" in text or "camouflaged state" in text:
        _append_fast_alpha_component(
            breakdown,
            component="Camouflage",
            category="reliability",
            score=_role_weight_float(weights, "camouflage", 1.0),
        )
    if "hidden deployment" in text:
        _append_fast_alpha_component(
            breakdown,
            component="Hidden Deployment",
            category="reliability",
            score=_role_weight_float(weights, "hidden_deployment", 1.0),
        )
    if re.search(r"\bimpersonation\b", text):
        _append_fast_alpha_component(
            breakdown,
            component="Impersonation reliability",
            category="reliability",
            score=_role_weight_float(weights, "impersonation_reliability", 2.0),
        )
    if _has_killer_hacking_device_text(text) or "hacking device plus" in text or "cybermask" in text:
        _append_fast_alpha_component(
            breakdown,
            component="Killer Hacking Device / Cybermask",
            category="reliability",
            score=_role_weight_float(weights, "killer_hacking_device_cybermask", 1.0),
        )
    if "stealth" in text:
        _append_fast_alpha_component(
            breakdown,
            component="Stealth",
            category="reliability",
            score=_role_weight_float(weights, "stealth", 0.5),
        )
    return breakdown


def _simulation_dz_alpha_striker_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, list[dict[str, Any]]]:
    text = _row_text(row)
    weights = role_weights.get("dz_alpha_striker", {})
    insertion_breakdown = _dz_alpha_insertion_breakdown(row, text, weights)
    insertion_score = _capped_component_score(
        insertion_breakdown,
        category="insertion",
        cap=_role_weight_float(weights, "insertion_cap", 8.0),
    )
    if insertion_score <= 0.0:
        return 0.0, []

    reliability_breakdown = _dz_alpha_reliability_breakdown(row, text, weights)
    reliability_score = _capped_component_score(
        reliability_breakdown,
        category="reliability",
        cap=_role_weight_float(weights, "reliability_cap", 2.5),
    )
    arrival_quality_score = _capped_component_score(
        (),
        category="arrival_quality",
        cap=_role_weight_float(weights, "arrival_quality_cap", 0.0),
    )
    total_score = min(
        _role_weight_float(weights, "max_score", 10.0),
        insertion_score + reliability_score + arrival_quality_score,
    )
    breakdown = [
        *insertion_breakdown,
        {"component": "insertion subtotal", "category": "subtotal", "score": insertion_score},
        *reliability_breakdown,
        {
            "component": "reliability subtotal",
            "category": "subtotal",
            "score": reliability_score,
        },
        {
            "component": "arrival quality subtotal",
            "category": "subtotal",
            "score": arrival_quality_score,
        },
    ]
    return total_score, breakdown


__all__ = [
    "_simulation_msv_access_level",
    "_simulation_albedo_mod",
    "_simulation_dz_defender_breakdown",
    "_has_forward_deployment_distance",
    "_has_non_minelayer_mine",
    "_has_other_deployable_weapon",
    "_simulation_midfield_defender_breakdown",
    "_simulation_midfield_access_breakdown",
    "_simulation_midfield_ambusher_breakdown",
    "_bounded_float",
    "_role_weight_float",
    "_fast_alpha_ph_multiplier",
    "_deployment_skill_effective_ph",
    "_has_enemy_dz_parachutist",
    "_append_fast_alpha_component",
    "_fast_alpha_dodge_bonus_inches",
    "_fast_alpha_starting_position",
    "_fast_alpha_deployment_breakdown",
    "_fast_alpha_movement_breakdown",
    "_simulation_fast_alpha_striker_breakdown",
    "_dz_alpha_insertion_breakdown",
    "_dz_alpha_reliability_breakdown",
    "_simulation_dz_alpha_striker_breakdown",
]
