"""Shared role matching, record construction, and scoring helpers."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from ..normalize import compact_json
from ..weapon_analysis import (
    _to_bool,
)
from .core import (
    UNCATEGORIZED_WEAPON_CATEGORY,
    _has_killer_hacking_device_text,
    _has_regular_hacking_device_text,
    _json_names,
    _json_string_list,
    _normalize_scoring_key,
    _to_float,
)
from .models import (
    SIMULATION_DERIVED_ROLE_KEYS,
    UNIT_ROLE_SCORE_METRIC_COLUMNS,
    SimulationScoreRoleSpec,
    WeaponCategory,
)
from .weapon_scores import (
    _unit_band_identity,
)

PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS = (
    "Long Range Gunfighter",
    "Medium Range Gunfighter",
    "Short Range Assaulter",
    "Close Combattant",
    "Long Range ARO",
    "Medium Range ARO",
    "Short Range ARO",
    "Direct Template",
    "Midfield Defender",
    "Midfield Ambusher",
    "Fast Alpha Striker",
    "DZ Alpha Striker",
    "Specialist",
    "Hacker",
    "Killer Hacker",
    "Network Projector",
    "TinBot Support",
    "Fireteam Glue",
    "Combat Instinct Hacker",
    "HD+/White Noise",
)


SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS = frozenset(PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS[:8])


SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS = frozenset(
    {
        "long_range_gunfighter",
        "medium_range_gunfighter",
        "short_range_assaulter",
        "long_range_aro",
        "medium_range_aro",
        "short_range_aro",
    }
)


def _candidate_category_keys(candidate: Mapping[str, Any]) -> set[str]:
    keys = set(_json_string_list(candidate.get("weapon_categories_json")))
    primary = str(candidate.get("weapon_category") or "").strip()
    if primary:
        keys.add(primary)
    return keys


def _simulation_role_category(spec: SimulationScoreRoleSpec) -> WeaponCategory:
    return WeaponCategory(key=spec.key, label=spec.label)


def _simulation_role_uses_custom_weapon_category(spec: SimulationScoreRoleSpec) -> bool:
    return bool(
        spec.match_category_keys
        or spec.match_ammunition
        or spec.exclude_close_combat
        or spec.active_target_weight_multipliers is not None
    )


def _simulation_role_uses_range_weapon_scores(spec: SimulationScoreRoleSpec) -> bool:
    return spec.key in SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS


def _simulation_role_uses_hacking_score(spec: SimulationScoreRoleSpec) -> bool:
    return bool(spec.hacking_scenario and spec.hacking_role)


def _simulation_role_uses_specialist_score(spec: SimulationScoreRoleSpec) -> bool:
    return bool(spec.specialist_role)


def _simulation_role_uses_derived_score(spec: SimulationScoreRoleSpec) -> bool:
    return spec.key in SIMULATION_DERIVED_ROLE_KEYS


def _row_loadout_text(row: Mapping[str, Any]) -> str:
    names: list[str] = []
    for column in ("skill_names_json", "equipment_names_json", "weapon_names_json"):
        names.extend(_json_names(row, column))
    return " ".join(names).replace("\xa0", " ").casefold()


def _row_loadout_names(row: Mapping[str, Any]) -> list[str]:
    names: list[str] = []
    for column in ("skill_names_json", "equipment_names_json", "weapon_names_json"):
        names.extend(_json_names(row, column))
    return names


def _normalized_text(value: str) -> str:
    return " ".join(value.replace("\xa0", " ").casefold().split())


def _has_any_text_term(text: str, terms: Sequence[str]) -> bool:
    return any(term in text for term in terms)


def _score_component(
    role_weights: Mapping[str, float],
    key: str,
    label: str,
    category: str,
) -> dict[str, Any] | None:
    score = float(role_weights.get(key, 0.0))
    if score <= 0.0:
        return None
    return {"component": label, "category": category, "score": score}


def _simulation_role_custom_weapon_category(
    spec: SimulationScoreRoleSpec,
    weapon_categories: Sequence[WeaponCategory] | None,
) -> WeaponCategory:
    match_keys = {key for key in spec.match_category_keys if key}
    names: list[str] = []
    for category in weapon_categories or ():
        if category.key in match_keys:
            names.extend(category.name)
    return WeaponCategory(
        key=spec.key,
        label=spec.label,
        name=tuple(dict.fromkeys(names)),
        match_ammunition=spec.match_ammunition,
        exclude_close_combat=spec.exclude_close_combat,
        active_target_weight_multipliers=spec.active_target_weight_multipliers,
    )


def _simulation_role_fields(spec: SimulationScoreRoleSpec) -> dict[str, Any]:
    return {
        "simulation_role_key": spec.key,
        "simulation_role_label": spec.label,
        "simulation_role_turn": spec.turn,
        "simulation_role_range_group": spec.range_group,
        "simulation_role_range_bands_json": compact_json(list(spec.range_bands)),
        "simulation_role_weapon_category_keys_json": compact_json(list(spec.category_keys)),
        "simulation_role_match_ammunition_json": compact_json(list(spec.match_ammunition)),
        "simulation_role_hacking_scenario": spec.hacking_scenario,
        "simulation_role_hacking_role": spec.hacking_role,
        "simulation_role_specialist_role": spec.specialist_role,
    }


def _simulation_role_record(
    record: Mapping[str, Any],
    spec: SimulationScoreRoleSpec,
) -> dict[str, Any]:
    return _ordered_simulation_score_record(
        {
            **record,
            **_simulation_role_fields(spec),
        }
    )


def _simulation_role_candidate_matches(
    candidate: Mapping[str, Any],
    spec: SimulationScoreRoleSpec,
) -> bool:
    if str(candidate.get("range_band") or "") not in spec.range_bands:
        return False
    if not spec.category_keys:
        return True
    return bool(_candidate_category_keys(candidate).intersection(spec.category_keys))


def _ordered_simulation_score_record(record: Mapping[str, Any]) -> dict[str, Any]:
    front_columns = (
        "simulation_role_key",
        "simulation_role_label",
        "role_score",
        "role_key",
        "role_label",
        "role_turn",
        "simulation_role_turn",
        "simulation_role_range_group",
        "sectorial_id",
        "sectorial",
        "faction_id",
        "faction",
        "unit_id",
        "isc",
        "profile_name",
        "profile_id",
        "option_id",
        "option_name",
        "unit_option_name",
        "role_has_candidate",
        "role_best_weapon",
        "role_best_range_band",
        "role_best_range_distance_inches",
        "role_weapon_score_source",
        "role_weapon_score_name",
        "role_weapon_score_column",
        "role_weapon_score_value",
    )
    ordered = {column: record[column] for column in front_columns if column in record}
    for column, value in record.items():
        if column not in ordered:
            ordered[column] = value
    return ordered


def _normalized_simulation_role_spec(spec: SimulationScoreRoleSpec) -> SimulationScoreRoleSpec:
    return SimulationScoreRoleSpec(
        key=spec.key,
        label=spec.label,
        turn=spec.turn.strip().casefold(),
        category_keys=tuple(str(key).strip() for key in spec.category_keys if str(key).strip()),
        range_bands=tuple(str(band).strip() for band in spec.range_bands if str(band).strip()),
        range_group=spec.range_group,
        hacking_scenario=spec.hacking_scenario,
        hacking_role=spec.hacking_role,
        specialist_role=spec.specialist_role,
        match_category_keys=tuple(str(key).strip() for key in spec.match_category_keys if str(key).strip()),
        match_ammunition=tuple(str(ammunition).strip() for ammunition in spec.match_ammunition if str(ammunition).strip()),
        exclude_close_combat=spec.exclude_close_combat,
        active_target_weight_multipliers=spec.active_target_weight_multipliers,
    )


def _specialist_trait_text(row: Mapping[str, Any]) -> str:
    parts: list[str] = []
    for column in ("skill_names_json", "equipment_names_json", "weapon_names_json"):
        parts.extend(_json_names(row, column))
    return " ".join(parts).replace("\xa0", " ").casefold()


def _specialist_json_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        try:
            loaded = json.loads(value)
        except json.JSONDecodeError:
            return value.replace("\xa0", " ").casefold()
        return _specialist_json_text(loaded)
    if isinstance(value, Mapping):
        return " ".join(_specialist_json_text(item) for item in value.values())
    if isinstance(value, Sequence) and not isinstance(value, str | bytes):
        return " ".join(_specialist_json_text(item) for item in value)
    return str(value).replace("\xa0", " ").casefold()


def _specialist_types_from_row(row: Mapping[str, Any]) -> tuple[str, ...]:
    text = _specialist_trait_text(row)
    types: list[str] = []
    if "doctor" in text:
        types.append("Doctor")
    if "engineer" in text:
        types.append("Engineer")
    if "gizmokit" in text or "gizmo kit" in text:
        types.append("GizmoKit")
    if "forward observer" in text:
        types.append("Forward Observer")
    if "paramedic" in text or "medikit" in text or "medi kit" in text:
        types.append("Paramedic")
    if "specialist operative" in text:
        types.append("Specialist Operative")
    if "chain of command" in text and "non specialist" not in text:
        types.append("Chain of Command")
    if _has_regular_hacking_device_text(text) or _has_killer_hacking_device_text(text) or re.search(r"\bhacker\b", text):
        types.append("Hacker")
    if _has_killer_hacking_device_text(text):
        types.append("Killer Hacker")
    if _to_bool(row.get("is_specialist")) and not types:
        types.append("Specialist")
    return tuple(dict.fromkeys(types))


MISSION_SPECIALIST_TYPE_LABELS = frozenset(
    {
        "Doctor",
        "Engineer",
        "Forward Observer",
        "Paramedic",
        "Specialist Operative",
        "Chain of Command",
        "Hacker",
        "Killer Hacker",
        "Specialist",
    }
)


ENGINEER_GIZMOKIT_TYPE_LABELS = frozenset({"Engineer", "GizmoKit"})


DOCTOR_PARAMEDIC_TYPE_LABELS = frozenset({"Doctor", "Paramedic"})


def _unit_role_turns(role_turns: Sequence[str]) -> tuple[str, ...]:
    turns = tuple(dict.fromkeys(str(turn).strip().casefold() for turn in role_turns))
    if not turns:
        raise ValueError("role_turns must contain at least one turn")
    invalid = sorted(turn for turn in turns if turn not in {"active", "reactive"})
    if invalid:
        raise ValueError(f"role_turns entries must be active or reactive: {', '.join(invalid)}")
    return turns


def _unit_role_categories(
    weapon_categories: Sequence[WeaponCategory] | None,
    role_category_keys: Sequence[str] | None,
) -> tuple[WeaponCategory, ...]:
    categories = tuple(weapon_categories or ())
    if role_category_keys is None:
        return categories or (UNCATEGORIZED_WEAPON_CATEGORY,)

    category_by_key = {category.key: category for category in categories}
    resolved: list[WeaponCategory] = []
    for raw_key in role_category_keys:
        key = str(raw_key).strip()
        if not key:
            continue
        resolved.append(category_by_key.get(key, WeaponCategory(key=key, label=key)))
    if not resolved:
        raise ValueError("role_category_keys must contain at least one non-empty key")
    return tuple(resolved)


def _unit_role_category_by_key(
    categories: Sequence[WeaponCategory],
    key: str,
) -> WeaponCategory:
    for category in categories:
        if category.key == key:
            return category
    return WeaponCategory(key=key, label=key)


def _unit_role_label(category: WeaponCategory) -> str:
    if category.stat_block is not None and category.stat_block.label:
        return category.stat_block.label
    return category.label


def _unit_role_key(*, role_turn: str, category: WeaponCategory) -> str:
    return f"{role_turn}_{category.key}"


def _mapping_records(records: Sequence[Mapping[str, Any]] | Any | None) -> list[dict[str, Any]]:
    if records is None:
        return []
    if hasattr(records, "to_dict"):
        return [dict(row) for row in records.to_dict("records")]
    return [dict(row) for row in records]


def _all_weapon_score_index(
    all_weapon_scores: Sequence[Mapping[str, Any]] | Any | None,
) -> dict[str, Mapping[str, Any]] | None:
    records = _mapping_records(all_weapon_scores)
    if not records:
        return None
    index: dict[str, Mapping[str, Any]] = {}
    for record in records:
        for column in ("weapon_name", "weapon_display_name"):
            name = record.get(column)
            if name:
                index[_normalize_scoring_key(name)] = record
    return index


def _unit_role_candidate_sort_key(
    candidate: Mapping[str, Any],
    *,
    raw_score: float,
    weapon_score_details: Mapping[str, Any],
) -> tuple[Any, ...]:
    score_value = _to_float(weapon_score_details.get("score_value"))
    if weapon_score_details.get("score_source") == "all_weapon_scores":
        return (
            score_value is not None,
            score_value if score_value is not None else float("-inf"),
            raw_score,
            str(candidate.get("weapon_display_name") or candidate.get("weapon_name") or ""),
            str(candidate.get("range_band") or ""),
        )
    return (
        raw_score is not None,
        raw_score,
        str(candidate.get("weapon_display_name") or candidate.get("weapon_name") or ""),
        str(candidate.get("range_band") or ""),
    )


def _empty_unit_role_record(
    row: Mapping[str, Any],
    *,
    role_turn: str,
    category: WeaponCategory,
) -> dict[str, Any]:
    record = {
        **_unit_band_identity(row),
        "role_key": _unit_role_key(role_turn=role_turn, category=category),
        "role_label": _unit_role_label(category),
        "role_turn": role_turn,
        "role_weapon_category": category.key,
        "role_weapon_category_label": category.label,
        "role_has_candidate": False,
        "role_score": 0.0,
        "role_raw_score": None,
        "role_best_weapon": None,
        "role_best_range_band": None,
        "role_best_range_distance_inches": None,
        "role_best_range_mod": None,
        "role_weapon_score_source": None,
        "role_weapon_score_name": None,
        "role_weapon_score_column": None,
        "role_weapon_score_value": None,
        "role_weapon_score_side": None,
        "role_weapon_score_range": None,
        "role_weapon_score_uses_special_dice_variant": False,
        "role_target_count": 0,
        "role_target_weight_total": 0.0,
        "role_target_weights_json": compact_json([]),
        "role_special_dice_fallback_used": False,
        "role_main_profile_source": None,
    }
    for column in UNIT_ROLE_SCORE_METRIC_COLUMNS:
        record[f"role_{column}"] = None
    return record


def _unit_role_record_from_candidate(
    candidate: Mapping[str, Any],
    *,
    role_turn: str,
    category: WeaponCategory,
    raw_score: float,
    weapon_score_details: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    score_details = weapon_score_details or {}
    record = {
        **_unit_band_identity(candidate),
        "role_key": _unit_role_key(role_turn=role_turn, category=category),
        "role_label": _unit_role_label(category),
        "role_turn": role_turn,
        "role_weapon_category": category.key,
        "role_weapon_category_label": category.label,
        "role_has_candidate": True,
        "role_score": None,
        "role_raw_score": raw_score,
        "role_best_weapon": candidate.get("weapon_display_name"),
        "role_best_range_band": candidate.get("range_band"),
        "role_best_range_distance_inches": candidate.get("range_distance_inches") or candidate.get("distance"),
        "role_best_range_mod": candidate.get("range_mod"),
        "role_weapon_score_source": score_details.get("score_source"),
        "role_weapon_score_name": score_details.get("score_name"),
        "role_weapon_score_column": score_details.get("score_column"),
        "role_weapon_score_value": score_details.get("score_value"),
        "role_weapon_score_side": score_details.get("score_side"),
        "role_weapon_score_range": score_details.get("score_range"),
        "role_weapon_score_uses_special_dice_variant": bool(score_details.get("uses_special_dice_variant")),
        "role_target_count": candidate.get("target_count"),
        "role_target_weight_total": candidate.get("target_weight_total"),
        "role_target_weights_json": candidate.get("target_weights_json"),
        "role_special_dice_fallback_used": candidate.get("special_dice_fallback_used"),
        "role_main_profile_source": candidate.get("main_profile_source"),
        "weapon_categories_json": candidate.get("weapon_categories_json"),
        "weapon_category_labels_json": candidate.get("weapon_category_labels_json"),
    }
    for column in UNIT_ROLE_SCORE_METRIC_COLUMNS:
        record[f"role_{column}"] = candidate.get(column)
    return record


def _scale_unit_role_scores(records: Sequence[dict[str, Any]]) -> None:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(str(record.get("role_key") or ""), []).append(record)
    for role_records in grouped.values():
        normalize_from_zero = str(role_records[0].get("role_label") or "") in (SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS)
        candidates = [record for record in role_records if record.get("role_has_candidate")]
        values = [value for record in candidates if (value := _to_float(record.get("role_raw_score"))) is not None]
        if not values:
            for record in role_records:
                record["role_score"] = 0.0
            continue
        low = min(values)
        high = max(values)
        for record in role_records:
            raw_score = _to_float(record.get("role_raw_score"))
            if raw_score is None:
                record["role_score"] = 0.0
            elif high == low:
                record["role_score"] = 10.0
            elif normalize_from_zero:
                record["role_score"] = 10.0 * ((raw_score - low) / (high - low))
            else:
                record["role_score"] = 1.0 + (9.0 * ((raw_score - low) / (high - low)))


__all__ = [
    "PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS",
    "SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS",
    "SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS",
    "_candidate_category_keys",
    "_simulation_role_category",
    "_simulation_role_uses_custom_weapon_category",
    "_simulation_role_uses_range_weapon_scores",
    "_simulation_role_uses_hacking_score",
    "_simulation_role_uses_specialist_score",
    "_simulation_role_uses_derived_score",
    "_row_loadout_text",
    "_row_loadout_names",
    "_normalized_text",
    "_has_any_text_term",
    "_score_component",
    "_simulation_role_custom_weapon_category",
    "_simulation_role_fields",
    "_simulation_role_record",
    "_simulation_role_candidate_matches",
    "_ordered_simulation_score_record",
    "_normalized_simulation_role_spec",
    "_specialist_trait_text",
    "_specialist_json_text",
    "_specialist_types_from_row",
    "MISSION_SPECIALIST_TYPE_LABELS",
    "ENGINEER_GIZMOKIT_TYPE_LABELS",
    "DOCTOR_PARAMEDIC_TYPE_LABELS",
    "_unit_role_turns",
    "_unit_role_categories",
    "_unit_role_category_by_key",
    "_unit_role_label",
    "_unit_role_key",
    "_mapping_records",
    "_all_weapon_score_index",
    "_unit_role_candidate_sort_key",
    "_empty_unit_role_record",
    "_unit_role_record_from_candidate",
    "_scale_unit_role_scores",
]
