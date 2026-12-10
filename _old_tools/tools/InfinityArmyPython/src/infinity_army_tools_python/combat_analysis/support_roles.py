"""Hacking and specialist role simulation adapters."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..firefight import (
    WeaponProfile,
)
from ..hacking_weight import (
    hacking_weight_with_config,
    load_hacking_weight_config,
)
from ..normalize import compact_json
from ..specialist_weight import (
    load_specialist_weight_config,
    specialist_weight_baseline_with_config,
    specialist_weight_with_config,
)
from ..weapon_analysis import (
    _to_bool,
    _to_int,
)
from .core import (
    _can_fireteam_from_map,
    _fireteam_access_by_isc,
    _has_killer_hacking_device_text,
    _has_trait,
    _json_names,
    _normalized_traits,
    _row_text,
    _to_float,
)
from .models import (
    UNIT_ROLE_SCORE_METRIC_COLUMNS,
    SimulationScoreRoleSpec,
)
from .role_common import (
    DOCTOR_PARAMEDIC_TYPE_LABELS,
    ENGINEER_GIZMOKIT_TYPE_LABELS,
    MISSION_SPECIALIST_TYPE_LABELS,
    _empty_unit_role_record,
    _simulation_role_candidate_matches,
    _simulation_role_category,
    _simulation_role_record,
    _simulation_role_uses_range_weapon_scores,
    _specialist_json_text,
    _specialist_trait_text,
    _specialist_types_from_row,
    _unit_role_candidate_sort_key,
    _unit_role_key,
    _unit_role_record_from_candidate,
)
from .weapon_scores import (
    _unit_band_identity,
    _unit_hacking_program_profiles,
    _unit_profile_join_key,
    _unit_role_weapon_score_details,
    _unit_weapon_profiles,
)


def _unit_hacking_program_names(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
) -> tuple[str, ...]:
    names = [weapon.name for weapon in _unit_hacking_program_profiles(metadata, row) if weapon.name]
    return tuple(dict.fromkeys(names))


def _hacking_role_programs(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    *,
    hacking_role: str,
) -> tuple[str, ...]:
    programs = _unit_hacking_program_names(metadata, row)
    role = hacking_role.casefold()
    if role == "killer_hacker":
        return tuple(program for program in programs if program == "Trinity")
    if role == "hacker":
        return tuple(program for program in programs if program != "Trinity")
    return programs


def _hacking_attacker_profile_from_row(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    *,
    hacking_role: str,
) -> dict[str, Any] | None:
    programs = _hacking_role_programs(metadata, row, hacking_role=hacking_role)
    if not programs:
        return None
    text = _row_text(row)
    role = hacking_role.casefold()
    return {
        "name": str(row.get("unit_option_name") or row.get("isc") or "Hacker"),
        "wip": _to_int(row.get("wip")) or 13,
        "bts": _to_int(row.get("bts")) or 0,
        "wounds": _to_int(row.get("w")) or 1,
        "structure": (_to_int(row.get("w")) or 1) if _to_bool(row.get("is_structure")) else 0,
        "is_hacker": True,
        "is_killer_hacker": role == "killer_hacker" or _has_killer_hacking_device_text(text),
        "is_hackable": True,
        "is_tag": str(row.get("type") or "").strip().upper() == "TAG",
        "programs": programs,
        "skill_names_json": row.get("skill_names_json"),
        "equipment_names_json": row.get("equipment_names_json"),
    }


def _empty_hacking_role_record(
    row: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
) -> dict[str, Any]:
    return _simulation_role_record(
        _empty_unit_role_record(
            row,
            role_turn=spec.turn,
            category=_simulation_role_category(spec),
        ),
        spec,
    )


def _hacking_role_record(
    row: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
    result: Mapping[str, Any],
    attacker_profile: Mapping[str, Any],
) -> dict[str, Any]:
    raw_score = float(result.get("hacking_score") or 0.0)
    record = {
        **_unit_band_identity(row),
        "role_key": _unit_role_key(
            role_turn=spec.turn,
            category=_simulation_role_category(spec),
        ),
        "role_label": spec.label,
        "role_turn": spec.turn,
        "role_weapon_category": spec.key,
        "role_weapon_category_label": spec.label,
        "role_has_candidate": raw_score > 0.0,
        "role_score": None,
        "role_raw_score": raw_score,
        "role_best_weapon": result.get("best_program"),
        "role_best_range_band": "hacking_area",
        "role_best_range_distance_inches": None,
        "role_best_range_mod": None,
        "role_weapon_score_source": "hacking_weight",
        "role_weapon_score_name": result.get("best_program"),
        "role_weapon_score_column": "hacking_score",
        "role_weapon_score_value": result.get("hacking_score"),
        "role_weapon_score_side": "active",
        "role_weapon_score_range": "hacking",
        "role_weapon_score_uses_special_dice_variant": False,
        "role_target_count": 1 if raw_score > 0.0 else 0,
        "role_target_weight_total": 1.0 if raw_score > 0.0 else 0.0,
        "role_target_weights_json": compact_json(
            [
                {
                    "id": spec.hacking_role,
                    "label": spec.label,
                    "weight": 1.0,
                }
            ]
            if raw_score > 0.0
            else []
        ),
        "role_special_dice_fallback_used": False,
        "role_main_profile_source": "unit_profile",
        "role_hacking_score": result.get("hacking_score"),
        "role_raw_hacking_score": result.get("raw_hacking_score"),
        "role_hacking_baseline_raw_score": result.get("baseline_raw_hacking_score"),
        "role_hacking_relative_to_baseline": result.get("relative_to_baseline"),
        "role_hacking_best_program": result.get("best_program"),
        "role_hacking_best_response": result.get("best_response"),
        "role_hacking_expected_orders": result.get("expected_orders"),
        "role_hacking_order_efficiency": result.get("order_efficiency"),
        "role_hacking_programs_json": compact_json(list(attacker_profile.get("programs") or [])),
        "role_hacking_state_probabilities_json": compact_json(result.get("state_probabilities") or {}),
        "role_hacking_component_scores_json": compact_json(result.get("component_scores") or {}),
    }
    for column in UNIT_ROLE_SCORE_METRIC_COLUMNS:
        record[f"role_{column}"] = None
    return _simulation_role_record(record, spec)


def _build_hacking_simulation_role_records(
    metadata: Mapping[str, Any],
    rows: Sequence[Mapping[str, Any]],
    specs: Sequence[SimulationScoreRoleSpec],
) -> dict[tuple[tuple[Any, ...], str], dict[str, Any]]:
    if not specs:
        return {}
    config = load_hacking_weight_config()
    records: dict[tuple[tuple[Any, ...], str], dict[str, Any]] = {}
    for row in rows:
        row_key = _unit_profile_join_key(row)
        for spec in specs:
            attacker_profile = _hacking_attacker_profile_from_row(
                metadata,
                row,
                hacking_role=str(spec.hacking_role or ""),
            )
            if attacker_profile is None:
                continue
            result = hacking_weight_with_config(
                attacker_profile,
                None,
                config,
                scenario=spec.hacking_scenario,
            )
            if float(result.get("hacking_score") or 0.0) <= 0.0:
                continue
            records[(row_key, spec.key)] = _hacking_role_record(
                row,
                spec=spec,
                result=result,
                attacker_profile=attacker_profile,
            )
    return records


def _specialist_role_type_labels(role: str | None) -> frozenset[str]:
    normalized = str(role or "specialist").strip().casefold()
    if normalized == "engineer_gizmokit":
        return ENGINEER_GIZMOKIT_TYPE_LABELS
    if normalized == "doctor_paramedic":
        return DOCTOR_PARAMEDIC_TYPE_LABELS
    return MISSION_SPECIALIST_TYPE_LABELS


def _specialist_types_for_role(
    spec: SimulationScoreRoleSpec,
    specialist_types: Sequence[str],
    *,
    has_peripheral_specialist: bool,
) -> tuple[str, ...]:
    wanted = _specialist_role_type_labels(spec.specialist_role)
    matched = tuple(type_label for type_label in specialist_types if type_label in wanted)
    if matched:
        return matched
    if str(spec.specialist_role or "specialist").strip().casefold() == "specialist" and has_peripheral_specialist:
        return ("Peripheral Specialist",)
    return ()


def _row_has_peripheral_specialist(row: Mapping[str, Any]) -> bool:
    if _to_bool(row.get("peripheral_is_specialist")):
        return True
    text = _specialist_json_text(row.get("peripherals_json"))
    if not text:
        return False
    if "chain of command" in text and "non specialist" not in text:
        return True
    return any(
        term in text
        for term in (
            "doctor",
            "engineer",
            "forward observer",
            "hacker",
            "hacking device",
            "paramedic",
            "specialist operative",
        )
    )


def _row_has_specialist_access(row: Mapping[str, Any]) -> bool:
    return bool(
        set(_specialist_types_from_row(row)).intersection(MISSION_SPECIALIST_TYPE_LABELS) or _row_has_peripheral_specialist(row)
    )


def _specialist_weapon_range_band(weapon: WeaponProfile) -> str:
    if weapon.is_cc or weapon.is_direct_template:
        return "short"
    good_ranges = [int(max_range) for max_range, mod in weapon.range_bands if int(max_range) > 0 and int(mod) >= 0]
    max_good_range = max(good_ranges) if good_ranges else 16
    if max_good_range <= 8:
        return "short"
    if max_good_range <= 24:
        return "medium"
    return "long"


def _specialist_weight_weapon(weapon: WeaponProfile) -> dict[str, Any] | None:
    if weapon.damage is None:
        return None
    return {
        "name": weapon.display_name,
        "range_band": _specialist_weapon_range_band(weapon),
        "damage": int(weapon.damage),
        "burst_active": max(1, int(weapon.burst)),
        "burst_reactive": 1,
        "traits": list(weapon.properties),
    }


def _specialist_weight_weapons(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
) -> list[dict[str, Any]]:
    weapons: list[dict[str, Any]] = []
    for weapon in _unit_weapon_profiles(metadata, row, include_hacking_programs=False):
        entry = _specialist_weight_weapon(weapon)
        if entry is not None:
            weapons.append(entry)
    return weapons


def _specialist_profile_from_row(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    *,
    fireteam_access_by_isc: Mapping[str, bool] | None = None,
    unit_profiles: Sequence[Mapping[str, Any]] | None = None,
    has_specialist_access: bool | None = None,
) -> dict[str, Any] | None:
    if has_specialist_access is None:
        has_specialist_access = _row_has_specialist_access(row)
    if not has_specialist_access:
        return None
    is_structure = _to_bool(row.get("is_structure"))
    wounds_or_structure = _to_int(row.get("w")) or 1
    traits = _normalized_traits(row)
    profile = {
        "name": str(row.get("unit_option_name") or row.get("isc") or "Specialist"),
        "move_first": _to_int(row.get("move_first")) or 4,
        "move_second": _to_int(row.get("move_second")) or 4,
        "silhouette": _to_int(row.get("s")) or 2,
        "bs": _to_int(row.get("bs")) or 10,
        "cc": _to_int(row.get("cc")) or 10,
        "wip": _to_int(row.get("wip")) or 10,
        "ph": _to_int(row.get("ph")) or 10,
        "arm": _to_int(row.get("arm")) or 0,
        "bts": _to_int(row.get("bts")) or 0,
        "wounds": 0 if is_structure else wounds_or_structure,
        "structure": wounds_or_structure if is_structure else 0,
        "type": str(row.get("type") or ""),
        "skills": _json_names(row, "skill_names_json"),
        "equipment": _json_names(row, "equipment_names_json"),
        "is_specialist": has_specialist_access,
        "has_fireteam": _can_fireteam_from_map(row, fireteam_access_by_isc, unit_profiles or ()),
        "is_hackable": _to_bool(row.get("is_hackable"))
        or str(row.get("type") or "").strip().upper() in {"HI", "TAG", "REM", "VH"},
        "has_stealth": _has_trait(traits, "Stealth"),
        "has_killer_hacking_device": _has_killer_hacking_device_text(_specialist_trait_text(row)),
        "has_zero_pain": _has_trait(traits, "Zero Pain"),
        "has_firewall": _has_trait(traits, "Firewall") or _has_trait(traits, "TinBot"),
        "peripheral_is_specialist": _row_has_peripheral_specialist(row),
    }
    weapons = _specialist_weight_weapons(metadata, row)
    if weapons:
        profile["weapons"] = weapons
    return profile


def _empty_specialist_role_record(
    row: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
) -> dict[str, Any]:
    return _simulation_role_record(
        _empty_unit_role_record(
            row,
            role_turn=spec.turn,
            category=_simulation_role_category(spec),
        ),
        spec,
    )


def _specialist_role_record(
    row: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
    result: Mapping[str, Any],
    specialist_profile: Mapping[str, Any],
    specialist_types: Sequence[str],
) -> dict[str, Any]:
    raw_score = float(result.get("specialist_score") or 0.0)
    best_label = ", ".join(specialist_types) if specialist_types else "Specialist"
    role_range_band = spec.range_bands[0] if spec.range_bands else "mission_objective"
    target_label = "Support target" if spec.range_group == "support" else "Mission objective"
    record = {
        **_unit_band_identity(row),
        "role_key": _unit_role_key(
            role_turn=spec.turn,
            category=_simulation_role_category(spec),
        ),
        "role_label": spec.label,
        "role_turn": spec.turn,
        "role_weapon_category": spec.key,
        "role_weapon_category_label": spec.label,
        "role_has_candidate": raw_score > 0.0,
        "role_score": None,
        "role_raw_score": raw_score,
        "role_best_weapon": best_label,
        "role_best_range_band": role_range_band,
        "role_best_range_distance_inches": None,
        "role_best_range_mod": None,
        "role_weapon_score_source": "specialist_weight",
        "role_weapon_score_name": best_label,
        "role_weapon_score_column": "specialist_score",
        "role_weapon_score_value": result.get("specialist_score"),
        "role_weapon_score_side": "active",
        "role_weapon_score_range": spec.range_group,
        "role_weapon_score_uses_special_dice_variant": False,
        "role_target_count": 1 if raw_score > 0.0 else 0,
        "role_target_weight_total": 1.0 if raw_score > 0.0 else 0.0,
        "role_target_weights_json": compact_json(
            [{"id": role_range_band, "label": target_label, "weight": 1.0}] if raw_score > 0.0 else []
        ),
        "role_special_dice_fallback_used": False,
        "role_main_profile_source": "unit_profile",
        "role_specialist_score": result.get("specialist_score"),
        "role_raw_specialist_score": result.get("raw_specialist_score"),
        "role_specialist_baseline_raw_score": result.get("baseline_raw_specialist_score"),
        "role_specialist_relative_to_baseline": result.get("relative_to_baseline"),
        "role_specialist_objective_success_probability": result.get("objective_success_probability"),
        "role_specialist_overall_objective_success_probability": result.get("overall_objective_success_probability"),
        "role_specialist_reach_objective_probability": result.get("reach_objective_probability"),
        "role_specialist_death_or_stopped_probability": result.get("death_or_stopped_probability"),
        "role_specialist_expected_orders": result.get("expected_orders"),
        "role_specialist_objective_attempt_probability": result.get("objective_attempt_probability"),
        "role_specialist_types_json": compact_json(list(specialist_types)),
        "role_specialist_component_scores_json": compact_json(result.get("component_scores") or {}),
        "role_specialist_weapons_json": compact_json(specialist_profile.get("weapons") or []),
    }
    for column in UNIT_ROLE_SCORE_METRIC_COLUMNS:
        record[f"role_{column}"] = None
    return _simulation_role_record(record, spec)


def _build_specialist_simulation_role_records(
    metadata: Mapping[str, Any],
    rows: Sequence[Mapping[str, Any]],
    specs: Sequence[SimulationScoreRoleSpec],
) -> dict[tuple[tuple[Any, ...], str], dict[str, Any]]:
    if not specs:
        return {}
    config = load_specialist_weight_config()
    baseline = specialist_weight_baseline_with_config(config)
    fireteam_access = _fireteam_access_by_isc(rows)
    records: dict[tuple[tuple[Any, ...], str], dict[str, Any]] = {}
    score_cache: dict[str, dict[str, Any]] = {}
    for row in rows:
        row_key = _unit_profile_join_key(row)
        specialist_types = _specialist_types_from_row(row)
        has_peripheral_specialist = _row_has_peripheral_specialist(row)
        matching_specs = tuple(
            (spec, role_types)
            for spec in specs
            if (
                role_types := _specialist_types_for_role(
                    spec,
                    specialist_types,
                    has_peripheral_specialist=has_peripheral_specialist,
                )
            )
        )
        if not matching_specs:
            continue
        specialist_profile = _specialist_profile_from_row(
            metadata,
            row,
            fireteam_access_by_isc=fireteam_access,
            unit_profiles=rows,
            has_specialist_access=True,
        )
        if specialist_profile is None:
            continue
        for spec, role_types in matching_specs:
            cache_profile = dict(specialist_profile)
            cache_profile.pop("name", None)
            cache_key = compact_json(cache_profile)
            result = score_cache.get(cache_key)
            if result is None:
                result = specialist_weight_with_config(
                    specialist_profile,
                    config,
                    baseline_result=baseline,
                )
                score_cache[cache_key] = dict(result)
            if float(result.get("specialist_score") or 0.0) <= 0.0:
                continue
            records[(row_key, spec.key)] = _specialist_role_record(
                row,
                spec=spec,
                result=result,
                specialist_profile=specialist_profile,
                specialist_types=role_types,
            )
    return records


def _record_best_simulation_candidate(
    candidate: Mapping[str, Any],
    *,
    spec: SimulationScoreRoleSpec,
    role_turn: str,
    all_weapon_score_index: Mapping[str, Mapping[str, Any]] | None,
    best_by_key: dict[tuple[tuple[Any, ...], str], dict[str, Any]],
    best_sort_by_key: dict[tuple[tuple[Any, ...], str], tuple[Any, ...]],
) -> None:
    raw_score = _to_float(candidate.get("raw_score"))
    if raw_score is None:
        return
    if not _simulation_role_candidate_matches(candidate, spec):
        return
    key = (_unit_profile_join_key(candidate), spec.key)
    weapon_score_details = _unit_role_weapon_score_details(
        candidate,
        role_turn=role_turn,
        all_weapon_score_index=all_weapon_score_index,
    )
    if (
        _simulation_role_uses_range_weapon_scores(spec)
        and all_weapon_score_index is not None
        and _to_float(weapon_score_details.get("score_value")) is None
    ):
        return
    sort_key = _unit_role_candidate_sort_key(
        candidate,
        raw_score=raw_score,
        weapon_score_details=weapon_score_details,
    )
    current_sort_key = best_sort_by_key.get(key)
    if current_sort_key is not None and sort_key <= current_sort_key:
        return
    record = _unit_role_record_from_candidate(
        candidate,
        role_turn=role_turn,
        category=_simulation_role_category(spec),
        raw_score=raw_score,
        weapon_score_details=weapon_score_details,
    )
    best_by_key[key] = _simulation_role_record(record, spec)
    best_sort_by_key[key] = sort_key


__all__ = [
    "_unit_hacking_program_names",
    "_hacking_role_programs",
    "_hacking_attacker_profile_from_row",
    "_empty_hacking_role_record",
    "_hacking_role_record",
    "_build_hacking_simulation_role_records",
    "_specialist_role_type_labels",
    "_specialist_types_for_role",
    "_row_has_peripheral_specialist",
    "_row_has_specialist_access",
    "_specialist_weapon_range_band",
    "_specialist_weight_weapon",
    "_specialist_weight_weapons",
    "_specialist_profile_from_row",
    "_empty_specialist_role_record",
    "_specialist_role_record",
    "_build_specialist_simulation_role_records",
    "_record_best_simulation_candidate",
]
