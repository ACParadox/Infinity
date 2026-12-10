"""Fireteam, order-economy, and binary utility role heuristics."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from ..normalize import compact_json
from ..weapon_analysis import (
    _to_bool,
    _to_int,
)
from .core import (
    _fireteam_entries,
    _json_names,
    _json_sequence,
    _row_text,
)
from .models import (
    SIMULATION_ARMED_TURRET_TERMS,
    SIMULATION_DROP_BEAR_TERMS,
    SIMULATION_GUIDED_ATTACK_WEAPON_TERMS,
    SIMULATION_MIDFIELD_PERIMETER_TERMS,
    SIMULATION_MINE_DISPENSER_TERMS,
)
from .role_common import (
    _has_any_text_term,
    _normalized_text,
    _row_loadout_names,
    _row_loadout_text,
    _specialist_types_from_row,
)
from .role_heuristic_common import (
    _binary_derived_role_score,
    _is_mine_name,
    _network_has_deployable_repeater,
    _network_has_fastpanda,
    _network_has_fireteam_access,
    _network_has_pitcher,
    _row_has_skill,
    _row_points_value,
)

FIRETEAM_TYPE_NAMES = frozenset({"core", "haris", "duo"})


def _fireteam_glue_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _fireteam_entry_requirement(entry: Mapping[str, Any]) -> Mapping[str, Any]:
    raw = entry.get("requirement_json")
    if isinstance(raw, Mapping):
        return raw
    if raw is None:
        return {}
    try:
        loaded = json.loads(str(raw))
    except json.JSONDecodeError:
        return {}
    return loaded if isinstance(loaded, Mapping) else {}


def _fireteam_entry_required(entry: Mapping[str, Any]) -> bool:
    requirement = _fireteam_entry_requirement(entry)
    raw_min = entry.get("minimum_count")
    requirement_min = requirement.get("min", requirement.get("minimum"))
    return (
        _to_bool(entry.get("required"))
        or _to_bool(requirement.get("required"))
        or str(raw_min).strip() == "*"
        or str(requirement_min).strip() == "*"
        or (_to_int(raw_min, 0) or 0) > 0
        or (_to_int(requirement_min, 0) or 0) > 0
    )


def _fireteam_entry_wildcard(entry: Mapping[str, Any]) -> bool:
    text = " ".join(_normalized_text(str(entry.get(key) or "")) for key in ("fireteam_name", "role", "match_reason"))
    return _to_bool(entry.get("wildcard")) or "wildcard" in text


def _fireteam_entry_table_key(entry: Mapping[str, Any]) -> str:
    fireteam_name = str(entry.get("fireteam_name") or "").strip()
    if fireteam_name:
        return fireteam_name.casefold()
    fireteam_id = str(entry.get("fireteam_id") or "").strip()
    if fireteam_id:
        return fireteam_id
    return compact_json(entry)


def _fireteam_entry_count_as_keywords(entry: Mapping[str, Any]) -> list[str]:
    keywords: list[str] = []
    for key in ("counts_as_json", "counts_as", "countsAs"):
        for value in _json_sequence(entry.get(key)):
            text = str(value).strip()
            if text and _normalized_text(text) not in FIRETEAM_TYPE_NAMES:
                keywords.append(text)
        raw = entry.get(key)
        if isinstance(raw, str) and raw.strip() and not raw.strip().startswith(("[", "{")):
            text = raw.strip()
            if _normalized_text(text) not in FIRETEAM_TYPE_NAMES:
                keywords.append(text)
    return keywords


def _fireteam_keywords_from_text(value: Any) -> list[str]:
    text = str(value or "")
    keywords: list[str] = []
    for raw_group in re.findall(r"[\[(]([^\])]+)[\])]", text):
        for token in re.split(r"[,/;]", raw_group):
            cleaned = token.strip()
            if not cleaned:
                continue
            normalized = _normalized_text(cleaned)
            if normalized in {"fto", "fireteam", "fireteams"} or normalized.startswith("fto-"):
                continue
            keywords.append(cleaned)
    return keywords


def _fireteam_entry_keywords(entry: Mapping[str, Any]) -> set[str]:
    requirement = _fireteam_entry_requirement(entry)
    raw_keywords: list[str] = []
    raw_keywords.extend(_fireteam_entry_count_as_keywords(entry))
    for key in ("fireteam_keywords_json", "keywords_json", "fireteam_keywords", "keywords"):
        raw_keywords.extend(str(value).strip() for value in _json_sequence(entry.get(key)))
    for key in ("role", "unit_comment", "comment"):
        raw_keywords.extend(_fireteam_keywords_from_text(entry.get(key)))
    raw_keywords.extend(_fireteam_keywords_from_text(requirement.get("comment")))
    return {_normalized_text(keyword) for keyword in raw_keywords if _normalized_text(keyword)}


def _fireteam_glue_required_score(
    required_table_count: int,
    weights: Mapping[str, Any],
) -> tuple[float, str | None]:
    if required_table_count >= 3:
        return (
            _fireteam_glue_weight(weights, "required_normal_3_tables", 3.5),
            "Required normal member in 3 Fireteam tables",
        )
    if required_table_count == 2:
        return (
            _fireteam_glue_weight(weights, "required_normal_2_tables", 3.0),
            "Required normal member in 2 Fireteam tables",
        )
    if required_table_count == 1:
        return (
            _fireteam_glue_weight(weights, "required_normal_1_table", 2.0),
            "Required normal member in 1 Fireteam table",
        )
    return 0.0, None


def _fireteam_glue_keyword_score(
    keyword_count: int,
    weights: Mapping[str, Any],
) -> tuple[float, str | None]:
    if keyword_count >= 2:
        return (
            _fireteam_glue_weight(weights, "two_fireteam_keywords", 3.0),
            "two Fireteam keywords",
        )
    if keyword_count == 1:
        return (
            _fireteam_glue_weight(weights, "one_fireteam_keyword", 2.0),
            "one Fireteam keyword",
        )
    return 0.0, None


def _fireteam_glue_cost_score(
    row: Mapping[str, Any],
    weights: Mapping[str, Any],
) -> tuple[float, str | None]:
    points = _row_points_value(row)
    if points is None:
        return 0.0, None
    if points <= 10:
        return _fireteam_glue_weight(weights, "points_10_or_less", 4.0), "<= 10 pts"
    if points <= 15:
        return _fireteam_glue_weight(weights, "points_11_to_15", 3.5), "11-15 pts"
    if points <= 20:
        return _fireteam_glue_weight(weights, "points_16_to_20", 2.75), "16-20 pts"
    if points <= 25:
        return _fireteam_glue_weight(weights, "points_21_to_25", 2.0), "21-25 pts"
    if points <= 30:
        return _fireteam_glue_weight(weights, "points_26_to_30", 1.0), "26-30 pts"
    if points <= 35:
        return _fireteam_glue_weight(weights, "points_31_to_35", 0.5), "31-35 pts"
    return _fireteam_glue_weight(weights, "points_36_plus", 0.0), "36+ pts"


def _simulation_fireteam_glue_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, list[dict[str, Any]]]:
    entries = _fireteam_entries(row)
    if not entries:
        return 0.0, []

    weights = role_weights.get("fireteam_glue", {})
    required_tables = {
        _fireteam_entry_table_key(entry)
        for entry in entries
        if _fireteam_entry_required(entry) and not _fireteam_entry_wildcard(entry)
    }
    required_score, required_label = _fireteam_glue_required_score(len(required_tables), weights)
    wildcard_score = (
        _fireteam_glue_weight(weights, "wildcard_required", 4.0)
        if any(_fireteam_entry_wildcard(entry) for entry in entries)
        else 0.0
    )
    keyword_score, keyword_label = _fireteam_glue_keyword_score(
        max((len(_fireteam_entry_keywords(entry)) for entry in entries), default=0),
        weights,
    )

    type_options: list[tuple[float, str, dict[str, Any]]] = [(0.0, "Non-required member of a fireteam", {})]
    if required_label is not None:
        type_options.append((required_score, required_label, {"required_table_count": len(required_tables)}))
    if wildcard_score > 0.0:
        type_options.append((wildcard_score, "Wildcard required to complete a Fireteam", {}))
    if keyword_label is not None:
        type_options.append((keyword_score, keyword_label, {}))
    type_score, type_label, type_metadata = max(type_options, key=lambda option: option[0])
    type_score = min(_fireteam_glue_weight(weights, "type_cap", 6.0), type_score)

    cost_score, cost_label = _fireteam_glue_cost_score(row, weights)
    cost_score = min(_fireteam_glue_weight(weights, "cost_cap", 4.0), cost_score)
    score = min(_fireteam_glue_weight(weights, "max_score", 10.0), type_score + cost_score)

    breakdown: list[dict[str, Any]] = [
        {
            "component": type_label,
            "category": "type",
            "score": type_score,
            **type_metadata,
        }
    ]
    if cost_label is not None and cost_score > 0.0:
        breakdown.append(
            {
                "component": cost_label,
                "category": "cost",
                "score": cost_score,
            }
        )
    breakdown.append(
        {
            "component": "Fireteam Glue final score",
            "category": "total",
            "score": score,
        }
    )
    return score, breakdown


def _ft_master_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    text = _row_text(row)
    return _binary_derived_role_score(
        role_weights,
        key="ft_master",
        component="FT Master",
        matches="ft master" in text,
    )


def _baggage_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    return _binary_derived_role_score(
        role_weights,
        key="baggage",
        component="Baggage",
        matches="baggage" in _row_text(row),
    )


def _evo_hacker_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    text = _row_text(row)
    return _binary_derived_role_score(
        role_weights,
        key="evo_hacker",
        component="EVO Hacker",
        matches="evo hacking device" in text or "evo hacker" in text,
    )


def _sensor_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    return _binary_derived_role_score(
        role_weights,
        key="sensor",
        component="Sensor",
        matches="sensor" in _row_text(row),
    )


def _simulation_has_guided_attack(row: Mapping[str, Any]) -> bool:
    weapon_text = _normalized_text(" ".join(_json_names(row, "weapon_names_json")))
    return any(term in weapon_text for term in SIMULATION_GUIDED_ATTACK_WEAPON_TERMS)


def _guided_attack_score(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    return _binary_derived_role_score(
        role_weights,
        key="guided_attack",
        component="Guided Attack",
        matches=_simulation_has_guided_attack(row),
    )


def _row_is_regular_order(row: Mapping[str, Any]) -> bool:
    if "is_regular" in row:
        return _to_bool(row.get("is_regular"))
    return not _row_has_irregular_order(row)


def _row_has_irregular_order(row: Mapping[str, Any]) -> bool:
    if _to_bool(row.get("is_irregular")):
        return True
    if _row_has_skill(row, "Irregular"):
        return True
    if "is_regular" in row:
        return not _to_bool(row.get("is_regular"))
    return False


def _row_has_impetuous_order(row: Mapping[str, Any]) -> bool:
    return _to_bool(row.get("is_impetuous")) or _row_has_skill(row, "Impetuous")


def _loss_of_lieutenant_resist_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _append_loss_of_lieutenant_resist_component(
    breakdown: list[dict[str, Any]],
    weights: Mapping[str, Any],
    *,
    key: str,
    component: str,
    default: float,
) -> None:
    score = _loss_of_lieutenant_resist_weight(weights, key, default)
    if score <= 0.0:
        return
    breakdown.append(
        {
            "component": component,
            "category": "loss_of_lieutenant_resist",
            "score": score,
        }
    )


def _simulation_loss_of_lieutenant_resist_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, list[dict[str, Any]]]:
    weights = role_weights.get("loss_of_lieutenant_resist", {})
    breakdown: list[dict[str, Any]] = []

    if _row_has_skill(row, "Warhorse"):
        _append_loss_of_lieutenant_resist_component(
            breakdown,
            weights,
            key="warhorse",
            component="Warhorse",
            default=10.0,
        )
    if _row_has_skill(row, "Tactical Awareness"):
        _append_loss_of_lieutenant_resist_component(
            breakdown,
            weights,
            key="tactical_awareness",
            component="Tactical Awareness",
            default=5.0,
        )
    if _row_has_impetuous_order(row):
        _append_loss_of_lieutenant_resist_component(
            breakdown,
            weights,
            key="impetuous",
            component="Impetuous",
            default=4.0,
        )
    if _row_has_irregular_order(row):
        _append_loss_of_lieutenant_resist_component(
            breakdown,
            weights,
            key="irregular",
            component="Irregular",
            default=2.0,
        )

    if not breakdown:
        return 0.0, []

    raw_score = sum(float(component.get("score") or 0.0) for component in breakdown)
    score = min(
        _loss_of_lieutenant_resist_weight(weights, "max_score", 10.0),
        raw_score,
    )
    breakdown.append(
        {
            "component": "Loss of LT Resist final score",
            "category": "total",
            "score": score,
        }
    )
    return score, breakdown


def _order_generation_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _append_order_generation_component(
    breakdown: list[dict[str, Any]],
    *,
    component: str,
    category: str,
    value: float,
) -> None:
    if value <= 0.0:
        return
    breakdown.append({"component": component, "category": category, "score": value})


def _simulation_order_generation_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, list[dict[str, Any]]]:
    weights = role_weights.get("order_generation", {})
    points = _row_points_value(row)
    if points is None:
        return 0.0, []

    has_tactical_awareness = _row_has_skill(row, "Tactical Awareness")
    has_nco = _row_has_skill(row, "NCO")
    has_fireteam_access = _network_has_fireteam_access(row)
    breakdown: list[dict[str, Any]] = []
    effective_order_value = 0.0

    if _row_is_regular_order(row):
        value = _order_generation_weight(weights, "regular_order_value", 1.0)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="Regular Order",
            category="effective_order_value",
            value=value,
        )
    if _row_has_impetuous_order(row):
        value = _order_generation_weight(weights, "impetuous_order_value", 0.35)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="Impetuous Order",
            category="effective_order_value",
            value=value,
        )
    if has_tactical_awareness:
        value = _order_generation_weight(weights, "tactical_awareness_order_value", 0.75)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="Tactical Awareness",
            category="effective_order_value",
            value=value,
        )
    if has_nco:
        value = _order_generation_weight(weights, "nco_order_value", 0.55)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="NCO",
            category="effective_order_value",
            value=value,
        )
    if has_tactical_awareness and has_fireteam_access:
        value = _order_generation_weight(weights, "tactical_awareness_fireteam_bonus", 0.9)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="Tactical Awareness + Fireteam access",
            category="fireteam_order_synergy",
            value=value,
        )
    if has_nco and has_fireteam_access:
        value = _order_generation_weight(weights, "nco_fireteam_bonus", 0.75)
        effective_order_value += value
        _append_order_generation_component(
            breakdown,
            component="NCO + Fireteam access",
            category="fireteam_order_synergy",
            value=value,
        )

    minimum_effective_order_value = _order_generation_weight(
        weights,
        "minimum_effective_order_value",
        0.01,
    )
    points_per_effective_order = float(points) / max(
        effective_order_value,
        minimum_effective_order_value,
    )
    zero_score_points_per_order = _order_generation_weight(
        weights,
        "zero_score_points_per_order",
        30.0,
    )
    max_score_points_per_order = _order_generation_weight(
        weights,
        "max_score_points_per_order",
        7.0,
    )
    max_score = _order_generation_weight(weights, "max_score", 10.0)
    denominator = zero_score_points_per_order - max_score_points_per_order
    raw_score = (
        max_score if denominator <= 0.0 else max_score * (zero_score_points_per_order - points_per_effective_order) / denominator
    )
    score = max(0.0, min(max_score, raw_score))
    breakdown.extend(
        [
            {
                "component": "effective order value",
                "category": "diagnostic",
                "score": effective_order_value,
            },
            {
                "component": "points per effective order",
                "category": "diagnostic",
                "score": points_per_effective_order,
            },
            {
                "component": "cost per effective order score",
                "category": "score",
                "score": score,
            },
        ]
    )
    return score, breakdown


def _bonus_order_weight(
    weights: Mapping[str, Any],
    key: str,
    default: float,
) -> float:
    return float(weights.get(key, default))


def _append_bonus_order_component(
    breakdown: list[dict[str, Any]],
    weights: Mapping[str, Any],
    key: str,
    component: str,
) -> None:
    score = _bonus_order_weight(weights, key, 0.0)
    if score <= 0.0:
        return
    breakdown.append(
        {
            "component": component,
            "category": "bonus_order_outlet",
            "score": score,
        }
    )


def _bonus_order_has_long_range_speculative_fire(names: Sequence[str], text: str) -> bool:
    return "speculative attack" in text or any("grenade launcher" in _normalized_text(name) for name in names)


def _bonus_order_has_short_range_speculative_fire(names: Sequence[str]) -> bool:
    return any("grenades" in (normalized := _normalized_text(name)) and "launcher" not in normalized for name in names)


def _bonus_order_has_mines_or_offensive_deployables(names: Sequence[str]) -> bool:
    if any(_is_mine_name(name) for name in names):
        return True
    offensive_terms = (
        *SIMULATION_ARMED_TURRET_TERMS,
        "dazer",
        "disco baller",
        "discoballer",
    )
    return any(_has_any_text_term(_normalized_text(name), offensive_terms) for name in names)


def _bonus_order_has_support_tool(row: Mapping[str, Any]) -> bool:
    support_types = {"Doctor", "Paramedic", "Engineer", "GizmoKit"}
    return any(type_label in support_types for type_label in _specialist_types_from_row(row))


def _simulation_bonus_orders_spender_breakdown(
    row: Mapping[str, Any],
    role_weights: Mapping[str, Mapping[str, Any]],
) -> tuple[float, str | None, list[dict[str, Any]]]:
    weights = role_weights.get("bonus_orders_spender", {})
    text = _row_text(row)
    loadout_text = _row_loadout_text(row)
    loadout_names = _row_loadout_names(row)
    weapon_names = _json_names(row, "weapon_names_json")
    breakdown: list[dict[str, Any]] = []

    if _has_any_text_term(loadout_text, SIMULATION_MINE_DISPENSER_TERMS):
        _append_bonus_order_component(
            breakdown,
            weights,
            "mine_dispenser",
            "Mine Dispenser",
        )
    if _bonus_order_has_long_range_speculative_fire(weapon_names, text):
        _append_bonus_order_component(
            breakdown,
            weights,
            "long_range_speculative_fire",
            "long-range Speculative Fire weapon",
        )
    if _has_any_text_term(loadout_text, SIMULATION_MIDFIELD_PERIMETER_TERMS) or _has_any_text_term(
        loadout_text, SIMULATION_DROP_BEAR_TERMS
    ):
        _append_bonus_order_component(
            breakdown,
            weights,
            "perimeter_weapon",
            "perimeter weapon / CrazyKoala / MadTrap / Drop Bears",
        )
    if _bonus_order_has_mines_or_offensive_deployables(loadout_names):
        _append_bonus_order_component(
            breakdown,
            weights,
            "mines_offensive_deployables",
            "mines / offensive deployables",
        )
    if _network_has_deployable_repeater(row) or _network_has_fastpanda(row) or _network_has_pitcher(row):
        _append_bonus_order_component(
            breakdown,
            weights,
            "deployable_repeater_fastpanda_pitcher",
            "Deployable Repeater / FastPanda / Pitcher",
        )
    if _bonus_order_has_support_tool(row):
        _append_bonus_order_component(
            breakdown,
            weights,
            "support_tool",
            "Doctor/Paramedic/Engineer/GizmoKit",
        )
    if _bonus_order_has_short_range_speculative_fire(weapon_names):
        _append_bonus_order_component(
            breakdown,
            weights,
            "short_range_speculative_fire",
            "short-range Speculative Fire weapon",
        )
    if "sensor" in loadout_text:
        _append_bonus_order_component(breakdown, weights, "sensor", "Sensor")
    if "deactivator" in loadout_text:
        _append_bonus_order_component(breakdown, weights, "deactivator", "Deactivator")

    if not breakdown:
        return 0.0, None, []

    best = max(breakdown, key=lambda component: float(component["score"]))
    score = min(
        _bonus_order_weight(weights, "max_score", 10.0),
        float(best["score"]),
    )
    breakdown.append(
        {
            "component": "Bonus Orders Spender final score",
            "category": "total",
            "score": score,
        }
    )
    return score, str(best["component"]), breakdown


__all__ = [
    "FIRETEAM_TYPE_NAMES",
    "_fireteam_glue_weight",
    "_fireteam_entry_requirement",
    "_fireteam_entry_required",
    "_fireteam_entry_wildcard",
    "_fireteam_entry_table_key",
    "_fireteam_entry_count_as_keywords",
    "_fireteam_keywords_from_text",
    "_fireteam_entry_keywords",
    "_fireteam_glue_required_score",
    "_fireteam_glue_keyword_score",
    "_fireteam_glue_cost_score",
    "_simulation_fireteam_glue_breakdown",
    "_ft_master_score",
    "_baggage_score",
    "_evo_hacker_score",
    "_sensor_score",
    "_simulation_has_guided_attack",
    "_guided_attack_score",
    "_row_is_regular_order",
    "_row_has_irregular_order",
    "_row_has_impetuous_order",
    "_loss_of_lieutenant_resist_weight",
    "_append_loss_of_lieutenant_resist_component",
    "_simulation_loss_of_lieutenant_resist_breakdown",
    "_order_generation_weight",
    "_append_order_generation_component",
    "_simulation_order_generation_breakdown",
    "_bonus_order_weight",
    "_append_bonus_order_component",
    "_bonus_order_has_long_range_speculative_fire",
    "_bonus_order_has_short_range_speculative_fire",
    "_bonus_order_has_mines_or_offensive_deployables",
    "_bonus_order_has_support_tool",
    "_simulation_bonus_orders_spender_breakdown",
]
