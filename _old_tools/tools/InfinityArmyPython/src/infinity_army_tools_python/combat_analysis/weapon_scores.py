"""Generic weapon scoring and per-profile weapon-band candidate simulation."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from ..firefight import (
    SideInput,
    WeaponProfile,
)
from ..normalize import compact_json
from ..weapon_analysis import (
    AMMO_PREFIXES,
    _display_weapon_match_names,
    _load_weapon_names,
    _to_bool,
    _to_int,
    hacking_program_profiles_from_metadata,
    is_comms_attack_weapon,
    is_hacking_program,
    is_reset_weapon,
    profile_from_row,
    range_mod_for_weapon,
    range_mod_with_x_visor,
    resolve_row_weapon,
    weapon_profiles_from_metadata,
)
from .core import (
    _all_weapon_score_combatant,
    _average_metrics,
    _can_fireteam_from_map,
    _category_stat_block_combatant,
    _disposable_count,
    _evaluate_scenario_sides,
    _fireteam_access_by_isc,
    _hacking_program_devices,
    _has_killer_hacking_device_text,
    _has_regular_hacking_device_text,
    _has_trait,
    _is_excluded_weapon,
    _is_impact_template,
    _json_string_list,
    _mean_number,
    _normalize_scoring_key,
    _normalized_text_has_phrase,
    _normalized_traits,
    _overall_range_contexts,
    _range_contexts,
    _range_score_contexts,
    _range_weight_for_context,
    _resolve_combatant,
    _resolve_weapon_scoring_weights,
    _resolved_combat_rules,
    _resolved_weapon_analysis_targets,
    _row_text,
    _scenario,
    _scenario_evaluation_key,
    _scenario_side_variants,
    _state_properties,
    _target_weight_for_weapon,
    _target_weight_payload,
    _to_float,
    _unit_profile_records,
    _weapon_can_target,
    _weapon_category_fields,
    _weapon_category_matches_for,
    _weapon_has_property,
)
from .models import (
    ALL_WEAPON_DISTRIBUTION_COLUMNS,
    ALL_WEAPON_METRIC_COLUMNS,
    ALL_WEAPON_METRIC_PREFIXES,
    ALL_WEAPON_RAW_SCORE_COLUMNS,
    ALL_WEAPON_SCORE_COLUMNS,
    ALL_WEAPON_SCORE_OUTPUT_COLUMNS,
    ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT,
    ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT,
    ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES,
    ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX,
    ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX,
    CLOSE_COMBAT_RANGE,
    DEFAULT_EXACT_COMBINATION_BUDGET,
    DEFAULT_PARTIAL_COVER_PROBABILITY,
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    DIRECT_TEMPLATE_RANGE,
    SUPPRESSIVE_FIRE_RANGE_BANDS,
    UNIT_WEAPON_RANGE_BANDS,
    WEAPON_TRAIT_FLAG_COLUMNS,
    WEAPON_TRAIT_WEIGHT_KEYS,
    Combatant,
    TargetSpec,
    WeaponCategory,
)

WEAPON_VARIANT_PREFIXES = (
    "Continuous Damage",
    "Monofilament",
    "Adhesive",
    "Breaker",
    "Viral",
    "Shock",
    "Stun",
    "Plasma",
    "MULTI",
    "PARA",
    "EXP",
    "DA",
    "T2",
    "AP",
    "K1",
    "E/M",
)
_WEAPON_VARIANT_PREFIX_TOKEN = "(?:" + "|".join(
    re.escape(prefix) for prefix in WEAPON_VARIANT_PREFIXES
) + ")"
_WEAPON_VARIANT_PREFIX_RE = re.compile(
    rf"^(?P<prefix>{_WEAPON_VARIANT_PREFIX_TOKEN}(?:(?:\s*\+\s*|\s+){_WEAPON_VARIANT_PREFIX_TOKEN})*)(?=\s+)",
    flags=re.IGNORECASE,
)
_WEAPON_VARIANT_MODIFIER_RE = re.compile(r"\[[^\[\]]+\]")


def _state_bonus(weapon: WeaponProfile, weights: Mapping[str, float]) -> float:
    states = _state_properties(weapon)
    non_lethal = float(weights["non_lethal"]) if _weapon_has_property(weapon, "Non-lethal") else 0.0
    return min(float(weights["state_cap"]), (float(weights["state"]) * len(states)) + non_lethal)


def _template_bonus(weapon: WeaponProfile, weights: Mapping[str, float]) -> float:
    if weapon.is_direct_template:
        return float(weights["direct_template"])
    if _is_impact_template(weapon):
        return float(weights["impact_template"])
    return 0.0


def _disposable_penalty(weapon: WeaponProfile, weights: Mapping[str, float]) -> float:
    count = _disposable_count(weapon)
    if count == 1:
        return float(weights["disposable_1"])
    if count == 2:
        return float(weights["disposable_2"])
    if count == 3:
        return float(weights["disposable_3"])
    if _weapon_has_property(weapon, "Non-Reloadable"):
        return float(weights["non_reloadable"])
    return 0.0


def _trait_bonus(weapon: WeaponProfile, weights: Mapping[str, float]) -> float:
    bonus = 0.0
    for weight_key in _weapon_trait_weight_keys(weapon):
        bonus += float(weights[weight_key])
    for prop in weapon.properties:
        bonus += float(weights.get(f"trait:{_normalize_scoring_key(prop)}", 0.0))
    for ammo in weapon.ammunition:
        bonus += float(weights.get(f"ammo:{_normalize_scoring_key(ammo)}", 0.0))
    return bonus


def _weapon_trait_weight_keys(weapon: WeaponProfile) -> set[str]:
    normalized_properties = [_normalize_scoring_key(prop) for prop in weapon.properties]
    return {
        weight_key
        for prop in normalized_properties
        for phrase, weight_key in WEAPON_TRAIT_WEIGHT_KEYS
        if _normalized_text_has_phrase(prop, phrase)
    }


def _raw_score(
    metrics: Mapping[str, Any],
    weapon: WeaponProfile,
    weights: Mapping[str, float],
    *,
    range_weight: float = 1.0,
    use_kill_probability: bool = False,
) -> float:
    outcome_probability = (
        float(metrics.get("kill_probability", 0.0)) if use_kill_probability else 1.0 - float(metrics["no_wound_probability"])
    )
    mechanical_score = (
        (float(weights["wounds_per_order"]) * float(metrics["wounds_per_order"]))
        + (float(weights["wound_probability"]) * outcome_probability)
        + (float(weights["face_to_face_win_probability"]) * float(metrics["face_to_face_win_probability"]))
        + (float(weights["opponent_wounds_per_order"]) * float(metrics["opponent_wounds_per_order"]))
        + (float(weights["face_to_face_lose_probability"]) * float(metrics["face_to_face_lose_probability"]))
    )
    effect_probability = float(metrics.get("weapon_effect_probability", 1.0))
    effect_dependent_score = (
        _state_bonus(weapon, weights)
        + _template_bonus(weapon, weights)
        + _trait_bonus(weapon, weights)
    )
    trait_score = (effect_probability * effect_dependent_score) + _disposable_penalty(weapon, weights)
    return (mechanical_score * range_weight) + trait_score


def _scale_scores(records: list[dict[str, Any]], raw_key: str, output_key: str) -> None:
    values = [value for record in records if (value := _to_float(record.get(raw_key))) is not None]
    if not values:
        for record in records:
            record[output_key] = None
        return
    low = min(values)
    high = max(values)
    for record in records:
        raw_value = _to_float(record.get(raw_key))
        if raw_value is None:
            record[output_key] = None
            continue
        if high == low:
            record[output_key] = 10.0
        else:
            record[output_key] = 1.0 + (9.0 * ((raw_value - low) / (high - low)))


def _round_score_half(value: Any) -> float | None:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(score):
        return None
    return max(1.0, min(10.0, math.floor((score * 2.0) + 0.5) / 2.0))


def _round_nearest_whole_number(value: Any) -> int | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return int(math.floor(number + 0.5))


def _prefixed(prefix: str, metrics: Mapping[str, Any]) -> dict[str, Any]:
    return {f"{prefix}_{key}": value for key, value in metrics.items()}


def _weapon_rule_stats(
    weapon: WeaponProfile,
    weights: Mapping[str, float],
) -> dict[str, Any]:
    trait_keys = _weapon_trait_weight_keys(weapon)
    return {
        "weapon_id": weapon.weapon_id,
        "weapon_name": weapon.name,
        "weapon_mode": weapon.mode,
        "weapon_display_name": weapon.display_name,
        "ammunition_json": compact_json(list(weapon.ammunition)),
        "burst": weapon.burst,
        "damage": weapon.damage,
        "saving": weapon.saving,
        "saving_num": weapon.saving_num,
        "properties_json": compact_json(list(weapon.properties)),
        "range_bands_json": compact_json(list(weapon.range_bands)),
        "state_properties_json": compact_json(_state_properties(weapon)),
        "is_direct_template": weapon.is_direct_template,
        "is_impact_template": _is_impact_template(weapon),
        "is_hacking_program": is_hacking_program(weapon),
        "is_comms_attack": is_comms_attack_weapon(weapon),
        "is_reset": is_reset_weapon(weapon),
        "disposable_count": _disposable_count(weapon),
        "state_bonus": _state_bonus(weapon, weights),
        "template_bonus": _template_bonus(weapon, weights),
        "disposable_penalty": _disposable_penalty(weapon, weights),
        "trait_bonus": _trait_bonus(weapon, weights),
        **{flag_column: weight_key in trait_keys for weight_key, flag_column in WEAPON_TRAIT_FLAG_COLUMNS.items()},
    }


def _weapon_variant_label(weapon_name: Any) -> str | None:
    name = str(weapon_name or "").strip()
    if not name:
        return None
    parts: list[str] = []
    if prefix_match := _WEAPON_VARIANT_PREFIX_RE.match(name):
        prefix = re.sub(r"\s*\+\s*", " + ", prefix_match.group("prefix"))
        parts.append(re.sub(r"\s+", " ", prefix).strip())
    parts.extend(_WEAPON_VARIANT_MODIFIER_RE.findall(name))
    return " ".join(parts) or None


def build_all_weapon_analysis_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    main_spec: TargetSpec | None = None,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    use_category_stat_blocks: bool = False,
    orders: int = 1,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
) -> list[dict[str, Any]]:
    scoring_weights = _resolve_weapon_scoring_weights(weapon_scoring_weights)
    resolved_combat_rules = _resolved_combat_rules(combat_rules)
    unit_profile_rows = _unit_profile_records(unit_profiles)
    metadata_weapon_profiles = weapon_profiles_from_metadata(metadata)
    weapon_profiles = _weapon_profiles_with_unit_profile_variants(
        metadata,
        unit_profile_rows,
        metadata_weapon_profiles=metadata_weapon_profiles,
    )
    fireteam_access = _fireteam_access_by_isc(unit_profile_rows)
    main = _all_weapon_score_combatant(
        _resolve_combatant(
            metadata,
            unit_profiles,
            main_spec or TargetSpec("Main Firefly", "Fireflies Clandestine Demo Squad", "FIREFLY"),
            weapon_profiles=weapon_profiles,
            fireteam_access_by_isc=fireteam_access,
        )
    )
    targets = _resolved_weapon_analysis_targets(
        metadata,
        unit_profiles,
        target_specs=target_specs,
        weapon_categories=weapon_categories,
        weapon_profiles=weapon_profiles,
        fireteam_access_by_isc=fireteam_access,
        all_weapon_score=True,
    )
    records = _all_weapon_analysis_records_for_weapon_groups(
        weapon_profiles=weapon_profiles,
        targets=targets,
        main=main,
        weapon_categories=weapon_categories,
        use_category_stat_blocks=use_category_stat_blocks,
        orders=orders,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
        scoring_weights=scoring_weights,
        partial_cover_probability=partial_cover_probability,
        combat_rules=resolved_combat_rules,
    )
    _scale_all_weapon_score_columns(records)
    variant_weapon_names = _special_dice_variant_weapon_names(build_all_weapon_score_records(records))
    if variant_weapon_names:
        variant_records = _all_weapon_analysis_records_for_weapon_groups(
            weapon_profiles=weapon_profiles,
            targets=targets,
            main=main,
            weapon_categories=weapon_categories,
            use_category_stat_blocks=use_category_stat_blocks,
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
            scoring_weights=scoring_weights,
            partial_cover_probability=partial_cover_probability,
            combat_rules=resolved_combat_rules,
            only_weapon_names=variant_weapon_names,
            main_special_dice_bonus=1,
        )
        records.extend(_special_dice_variant_record(record) for record in variant_records)
    suppressive_weapon_names = _suppressive_fire_variant_weapon_names(weapon_profiles)
    if suppressive_weapon_names:
        records.extend(
            _all_weapon_analysis_records_for_weapon_groups(
                weapon_profiles=weapon_profiles,
                targets=targets,
                main=main,
                weapon_categories=weapon_categories,
                use_category_stat_blocks=use_category_stat_blocks,
                orders=orders,
                max_bucket=max_bucket,
                exact_combination_budget=exact_combination_budget,
                scoring_weights=scoring_weights,
                partial_cover_probability=partial_cover_probability,
                combat_rules=resolved_combat_rules,
                only_weapon_names=suppressive_weapon_names,
                suppressive_fire_mode=True,
            )
        )
    if variant_weapon_names or suppressive_weapon_names:
        _scale_all_weapon_score_columns(records)
    return records


def _all_weapon_analysis_records_for_weapon_groups(
    *,
    weapon_profiles: Sequence[WeaponProfile],
    targets: Sequence[Combatant],
    main: Combatant,
    weapon_categories: Sequence[WeaponCategory] | None,
    use_category_stat_blocks: bool,
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    scoring_weights: Mapping[str, float],
    partial_cover_probability: float,
    combat_rules: Mapping[str, float] | None,
    only_weapon_names: set[str] | None = None,
    main_special_dice_bonus: int = 0,
    suppressive_fire_mode: bool = False,
) -> list[dict[str, Any]]:
    only_weapon_keys = {_normalize_scoring_key(name) for name in only_weapon_names} if only_weapon_names is not None else None
    records: list[dict[str, Any]] = []
    for weapon_group in _weapon_score_groups(weapon_profiles):
        if only_weapon_keys is not None and _weapon_score_group_key(weapon_group[0]) not in only_weapon_keys:
            continue
        for target in targets:
            target_records = [
                record
                for weapon in weapon_group
                if not suppressive_fire_mode or _is_suppressive_fire_variant_eligible(weapon)
                if (
                    record := _all_weapon_analysis_record_for_target(
                        weapon=weapon,
                        main=main,
                        target=target,
                        weapon_categories=weapon_categories,
                        use_category_stat_blocks=use_category_stat_blocks,
                        orders=orders,
                        max_bucket=max_bucket,
                        exact_combination_budget=exact_combination_budget,
                        scoring_weights=scoring_weights,
                        partial_cover_probability=partial_cover_probability,
                        combat_rules=combat_rules,
                        main_special_dice_bonus=main_special_dice_bonus,
                        suppressive_fire_mode=suppressive_fire_mode,
                    )
                )
                is not None
            ]
            if target_records:
                records.append(_best_weapon_mode_record_for_target(target_records))
    return records


def _scale_all_weapon_score_columns(records: list[dict[str, Any]]) -> None:
    for raw_key, output_key in zip(
        ALL_WEAPON_RAW_SCORE_COLUMNS,
        ALL_WEAPON_SCORE_COLUMNS,
        strict=True,
    ):
        _scale_scores(records, raw_key, output_key)


def _special_dice_variant_weapon_names(
    summary_records: Sequence[Mapping[str, Any]],
) -> set[str]:
    eligible_records = [record for record in summary_records if _is_special_dice_variant_eligible(record)]
    selected: set[str] = set()
    for score_column, limit in (
        ("active_overall_score", ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT),
        ("aro_overall_score", ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT),
    ):
        ranked = sorted(
            eligible_records,
            key=lambda record: (
                _to_float(record.get(score_column)) is not None,
                _to_float(record.get(score_column)) or float("-inf"),
                str(record.get("weapon_name") or ""),
            ),
            reverse=True,
        )
        selected.update(str(record.get("weapon_name")) for record in ranked[:limit] if record.get("weapon_name"))
    selected.update(
        str(record.get("weapon_name"))
        for record in eligible_records
        if record.get("weapon_name") and _is_disposable_weapon_record(record)
    )
    return selected


def _is_special_dice_variant_eligible(record: Mapping[str, Any]) -> bool:
    weapon_name_key = _normalize_scoring_key(record.get("weapon_name"))
    if weapon_name_key.endswith(_normalize_scoring_key(ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX)):
        return False
    if any(weapon_name_key == _normalize_scoring_key(excluded_name) for excluded_name in ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES):
        return False
    if _to_bool(record.get("is_direct_template")):
        return False
    return not _is_close_combat_weapon_record(record)


def _is_close_combat_weapon_record(record: Mapping[str, Any]) -> bool:
    if str(record.get("best_range_label") or "") == "range_0":
        return True
    category = str(record.get("weapon_category") or "").strip().casefold().replace("_", "-")
    if category == "close-combat":
        return True
    return "cc" in {_normalize_scoring_key(property_name) for property_name in _json_string_list(record.get("properties_json"))}


def _is_disposable_weapon_record(record: Mapping[str, Any]) -> bool:
    return any(
        _normalize_scoring_key(property_name).startswith("disposable")
        for property_name in _json_string_list(record.get("properties_json"))
    )


def _suppressive_fire_variant_weapon_names(
    weapon_profiles: Sequence[WeaponProfile],
) -> set[str]:
    return {
        _weapon_score_group_key(weapon_group[0])
        for weapon_group in _weapon_score_groups(weapon_profiles)
        if any(_is_suppressive_fire_variant_eligible(weapon) for weapon in weapon_group)
    }


def _is_suppressive_fire_variant_eligible(weapon: WeaponProfile) -> bool:
    return (
        _weapon_has_property(weapon, "Suppressive Fire")
        and not weapon.is_cc
        and not weapon.is_direct_template
        and not is_hacking_program(weapon)
    )


def _suppressive_fire_variant_weapon(weapon: WeaponProfile) -> WeaponProfile:
    properties = tuple(dict.fromkeys((*weapon.properties, "Suppressive Fire Mode")))
    return replace(
        weapon,
        name=f"{weapon.name}{ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX}",
        burst=3,
        properties=properties,
        range_bands=SUPPRESSIVE_FIRE_RANGE_BANDS,
    )


def _special_dice_variant_record(record: Mapping[str, Any]) -> dict[str, Any]:
    variant = dict(record)
    for name_column in ("weapon_name", "weapon_display_name"):
        if name_column in variant and variant[name_column]:
            variant[name_column] = f"{variant[name_column]}{ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX}"
    return variant


def _weapon_profile_identity(weapon: WeaponProfile) -> tuple[Any, ...]:
    return (
        weapon.weapon_id,
        _normalize_scoring_key(weapon.name),
        _normalize_scoring_key(weapon.display_name),
        str(weapon.mode or "").casefold(),
        weapon.burst,
        weapon.damage,
        weapon.saving.casefold(),
        weapon.saving_num,
        weapon.ammunition,
        weapon.properties,
        weapon.range_bands,
    )


def _weapon_profiles_with_unit_profile_variants(
    metadata: Mapping[str, Any],
    unit_profile_rows: Sequence[Mapping[str, Any]],
    *,
    metadata_weapon_profiles: Sequence[WeaponProfile] | None = None,
) -> tuple[WeaponProfile, ...]:
    base_profiles = tuple(
        metadata_weapon_profiles if metadata_weapon_profiles is not None else weapon_profiles_from_metadata(metadata)
    )
    profiles: list[WeaponProfile] = []
    seen: set[tuple[Any, ...]] = set()
    for weapon in base_profiles:
        key = _weapon_profile_identity(weapon)
        if key in seen:
            continue
        seen.add(key)
        profiles.append(weapon)

    for row in unit_profile_rows:
        for weapon in _unit_weapon_profiles(
            metadata,
            row,
            weapon_profiles=base_profiles,
            include_hacking_programs=False,
        ):
            key = _weapon_profile_identity(weapon)
            if key in seen:
                continue
            seen.add(key)
            profiles.append(weapon)
    return tuple(profiles)


def _weapon_score_groups(
    weapon_profiles: Sequence[WeaponProfile],
) -> list[tuple[WeaponProfile, ...]]:
    groups: dict[str, list[WeaponProfile]] = {}
    for weapon in weapon_profiles:
        if is_hacking_program(weapon) or _is_excluded_weapon(weapon):
            continue
        groups.setdefault(_weapon_score_group_key(weapon), []).append(weapon)
    return [tuple(groups[key]) for key in sorted(groups)]


def _weapon_score_group_key(weapon: WeaponProfile) -> str:
    return _normalize_scoring_key(weapon.name)


def _all_weapon_analysis_record_for_target(
    *,
    weapon: WeaponProfile,
    main: Combatant,
    target: Combatant,
    weapon_categories: Sequence[WeaponCategory] | None,
    use_category_stat_blocks: bool,
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    scoring_weights: Mapping[str, float],
    partial_cover_probability: float,
    combat_rules: Mapping[str, float] | None,
    main_special_dice_bonus: int = 0,
    suppressive_fire_mode: bool = False,
) -> dict[str, Any] | None:
    if not _weapon_can_target(weapon, target):
        return None
    scoring_weapon = _suppressive_fire_variant_weapon(weapon) if suppressive_fire_mode else weapon
    category_matches = _weapon_category_matches_for(weapon, weapon_categories)
    primary_category = category_matches[0]
    uses_category_stat_block = use_category_stat_blocks and primary_category.stat_block is not None
    weapon_main = _category_stat_block_combatant(
        main,
        primary_category,
        scoring_weapon,
        use_category_stat_blocks=use_category_stat_blocks,
    )
    if suppressive_fire_mode:
        weapon_main = replace(weapon_main, can_fireteam=False)
    weapon_main = _all_weapon_score_combatant(weapon_main)
    best_contexts = _range_contexts(scoring_weapon, best_only=True)
    all_contexts = _range_contexts(scoring_weapon, best_only=False)
    score_contexts = _range_score_contexts(scoring_weapon)
    scenario_contexts = _dedupe_range_contexts(
        [
            *all_contexts,
            *best_contexts,
            *(context for contexts in score_contexts.values() for context in contexts),
        ]
    )
    overall_contexts = _overall_range_contexts(scoring_weapon)
    overall_context_labels = {context["range_label"] for context in overall_contexts}
    target_weight_active = (
        0.0
        if suppressive_fire_mode
        else _target_weight_for_weapon(
            target,
            category_matches,
            mode="active",
        )
    )
    target_weight_aro = _target_weight_for_weapon(
        target,
        category_matches,
        mode="aro",
    )
    target_weapon = target.default_weapon
    active_context_metrics = []
    aro_context_metrics = []
    active_overall_metrics = []
    aro_overall_metrics = []
    overall_context_weights = []
    fallback_used = False
    for context in scenario_contexts:
        if not suppressive_fire_mode:
            metrics, fallback = _scenario(
                main=weapon_main,
                target=target,
                weapon=scoring_weapon,
                target_weapon=target_weapon,
                range_context=context,
                main_is_active=True,
                orders=orders,
                max_bucket=max_bucket,
                exact_combination_budget=exact_combination_budget,
                partial_cover_probability=partial_cover_probability,
                combat_rules=combat_rules,
                main_special_dice_bonus=main_special_dice_bonus,
            )
            active_context_metrics.append((context["range_label"], metrics))
            if context["range_label"] in overall_context_labels:
                active_overall_metrics.append(metrics)
            fallback_used = fallback_used or fallback
        metrics, fallback = _scenario(
            main=weapon_main,
            target=target,
            weapon=scoring_weapon,
            target_weapon=target_weapon,
            range_context=context,
            main_is_active=False,
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
            partial_cover_probability=partial_cover_probability,
            combat_rules=combat_rules,
            main_special_dice_bonus=main_special_dice_bonus,
            suppressive_fire_state=suppressive_fire_mode,
        )
        aro_context_metrics.append((context["range_label"], metrics))
        if context["range_label"] in overall_context_labels:
            aro_overall_metrics.append(metrics)
            overall_context_weights.append(_range_weight_for_context(context, scoring_weights))
        fallback_used = fallback_used or fallback

    best_label = best_contexts[0]["range_label"]
    active_overall = (
        None
        if suppressive_fire_mode
        else _average_metrics(
            active_overall_metrics,
            overall_context_weights,
        )
    )
    active_best = (
        None
        if suppressive_fire_mode
        else _average_metrics([metrics for label, metrics in active_context_metrics if label == best_label])
    )
    aro_overall = _average_metrics(
        aro_overall_metrics,
        overall_context_weights,
    )
    aro_best = _average_metrics([metrics for label, metrics in aro_context_metrics if label == best_label])
    active_bucket_metrics: dict[str, tuple[dict[str, Any] | None, float | None]] = {}
    aro_bucket_metrics: dict[str, tuple[dict[str, Any] | None, float | None]] = {}
    for bucket_name, contexts in score_contexts.items():
        active_bucket_metrics[bucket_name] = (
            (None, None)
            if suppressive_fire_mode
            else _best_range_bucket_metrics(
                contexts,
                active_context_metrics,
                scoring_weapon,
                scoring_weights,
            )
        )
        aro_bucket_metrics[bucket_name] = _best_range_bucket_metrics(
            contexts,
            aro_context_metrics,
            scoring_weapon,
            scoring_weights,
        )
    record = {
        **_weapon_rule_stats(scoring_weapon, scoring_weights),
        **_weapon_category_fields(category_matches),
        "main_unit": weapon_main.label,
        "main_unit_option": str(weapon_main.row.get("unit_option_name")),
        "main_bs": _to_int(weapon_main.row.get("bs")),
        "main_traits_json": compact_json(sorted(weapon_main.traits)),
        "main_can_fireteam": weapon_main.can_fireteam,
        "main_profile_source": ("weapon_category_stat_block" if uses_category_stat_block else "configured_main_profile"),
        "target_label": target.label,
        "target_id": target.target_id,
        "target_unit_option": str(target.row.get("unit_option_name")),
        "target_default_weapon": target_weapon.display_name,
        "target_weight": target.target_weight,
        "target_weight_active": target_weight_active,
        "target_weight_aro": target_weight_aro,
        "target_bs": _to_int(target.row.get("bs")),
        "target_arm": _to_int(target.row.get("arm")),
        "target_bts": _to_int(target.row.get("bts")),
        "target_wounds": target.profile.wounds,
        "target_is_structure": _to_bool(target.row.get("is_structure")),
        "target_traits_json": compact_json(sorted(target.traits)),
        "target_can_fireteam": target.can_fireteam,
        "orders": orders,
        "max_bucket": max_bucket,
        "special_dice_assumed": (
            False if suppressive_fire_mode else weapon_main.can_fireteam or target.can_fireteam or main_special_dice_bonus > 0
        ),
        "special_dice_fallback_used": fallback_used,
        "best_range_label": best_contexts[0]["range_label"],
        "best_range_mod": best_contexts[0]["range_mod"],
        "range_scope_count": len(overall_contexts),
        **_prefixed("aro_overall", aro_overall),
    }
    if active_overall is not None:
        record.update(_prefixed("active_overall", active_overall))
    for bucket_name in ("short_range", "medium_range", "long_range"):
        active_metrics, active_raw_score = active_bucket_metrics[bucket_name]
        if active_metrics is not None:
            record.update(_prefixed(f"active_{bucket_name}", active_metrics))
        record[f"active_{bucket_name}_raw_score"] = active_raw_score
    if active_best is not None:
        record.update(_prefixed("active_best", active_best))
    for bucket_name in ("short_range", "medium_range", "long_range"):
        aro_metrics, aro_raw_score = aro_bucket_metrics[bucket_name]
        if aro_metrics is not None:
            record.update(_prefixed(f"aro_{bucket_name}", aro_metrics))
        record[f"aro_{bucket_name}_raw_score"] = aro_raw_score
    record.update(_prefixed("aro_best", aro_best))
    best_range_weight = _range_weight_for_context(best_contexts[0], scoring_weights)
    record["active_overall_raw_score"] = (
        None if active_overall is None else _raw_score(active_overall, scoring_weapon, scoring_weights)
    )
    record["active_best_raw_score"] = (
        None
        if active_best is None
        else _raw_score(
            active_best,
            scoring_weapon,
            scoring_weights,
            range_weight=best_range_weight,
        )
    )
    record["aro_overall_raw_score"] = _raw_score(aro_overall, scoring_weapon, scoring_weights)
    record["aro_best_raw_score"] = _raw_score(
        aro_best,
        scoring_weapon,
        scoring_weights,
        range_weight=best_range_weight,
    )
    return record


def _best_range_bucket_metrics(
    contexts: Sequence[Mapping[str, Any]],
    context_metrics: Sequence[tuple[str, Mapping[str, Any]]],
    weapon: WeaponProfile,
    scoring_weights: Mapping[str, float],
) -> tuple[dict[str, Any] | None, float | None]:
    metrics_by_label = {label: metrics for label, metrics in context_metrics}
    candidates: list[tuple[float, dict[str, Any]]] = []
    for context in contexts:
        metrics = metrics_by_label.get(str(context.get("range_label")))
        if metrics is None:
            continue
        raw_score = _raw_score(
            metrics,
            weapon,
            scoring_weights,
            range_weight=_range_weight_for_context(context, scoring_weights),
        )
        candidates.append((raw_score, dict(metrics)))
    if not candidates:
        return None, None
    raw_score, metrics = max(candidates, key=lambda item: item[0])
    return metrics, raw_score


def _dedupe_range_contexts(contexts: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    deduped: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for context in contexts:
        key = (
            context.get("range_label"),
            context.get("distance"),
            context.get("range_mod"),
            context.get("range_extension"),
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(dict(context))
    return deduped


def _best_weapon_mode_record_for_target(
    records: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    return dict(
        max(
            records,
            key=lambda record: (
                _best_weapon_mode_score(record),
                _to_int(record.get("damage"), 0) or 0,
                str(record.get("weapon_mode") or ""),
            ),
        )
    )


def _best_weapon_mode_score(record: Mapping[str, Any]) -> float:
    values = [_to_float(record.get(raw_score_column)) for raw_score_column in ALL_WEAPON_RAW_SCORE_COLUMNS]
    return max((value for value in values if value is not None), default=float("-inf"))


def _unique_values_json(rows: Sequence[Mapping[str, Any]], column: str) -> str:
    seen: set[str] = set()
    values: list[Any] = []
    for row in rows:
        value = row.get(column)
        if value is None:
            continue
        key = str(value)
        if key in seen:
            continue
        seen.add(key)
        values.append(value)
    return compact_json(values)


def _average_distribution_json(
    rows: Sequence[Mapping[str, Any]],
    column: str,
    *,
    weight_column: str | None = None,
) -> str:
    buckets: dict[str, float] = {}
    total_weight = 0.0
    for row in rows:
        raw_value = row.get(column)
        if raw_value in (None, ""):
            continue
        try:
            distribution = json.loads(str(raw_value))
        except json.JSONDecodeError:
            continue
        weight = 1.0
        if weight_column is not None:
            try:
                weight = max(0.0, float(row.get(weight_column, 1.0)))
            except (TypeError, ValueError):
                weight = 1.0
        total_weight += weight
        for bucket, probability in distribution.items():
            try:
                buckets[str(bucket)] = buckets.get(str(bucket), 0.0) + (float(probability) * weight)
            except (TypeError, ValueError):
                continue
    if total_weight <= 0:
        return compact_json({})
    return compact_json(
        {
            bucket: round(probability / total_weight, 2)
            for bucket, probability in sorted(buckets.items(), key=lambda item: item[0])
        }
    )


def build_all_weapon_score_records(
    detailed_records: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    groups: dict[str, list[Mapping[str, Any]]] = {}
    for record in detailed_records:
        weapon_name = str(record.get("weapon_name") or "")
        groups.setdefault(weapon_name, []).append(record)

    records: list[dict[str, Any]] = []
    weapon_columns = [
        "weapon_id",
        "weapon_name",
        "weapon_variant",
        "weapon_category",
        "weapon_category_label",
        "ammunition_json",
        "burst",
        "damage",
        "saving",
        "saving_num",
        "properties_json",
        "range_bands_json",
        "state_properties_json",
        "is_direct_template",
        "is_impact_template",
        "is_hacking_program",
        "has_suppressive_fire_trait",
        "has_intuitive_attack",
        "has_speculative_attack",
        "has_targetless",
        "has_silent",
        "best_range_label",
        "best_range_mod",
        "range_scope_count",
    ]
    main_columns = [
        "main_unit_option",
        "main_bs",
    ]
    target_numeric_columns = {
        "target_average_bs": "target_bs",
        "target_average_arm": "target_arm",
        "target_average_bts": "target_bts",
        "target_average_wounds": "target_wounds",
    }

    for weapon_name, rows in sorted(groups.items(), key=lambda item: item[0]):
        first = rows[0]
        summary = {column: first.get(column) for column in weapon_columns + main_columns if column in first}
        summary["weapon_name"] = weapon_name
        summary["weapon_variant"] = _weapon_variant_label(weapon_name)
        summary["target_count"] = len(rows)
        summary["target_ids_json"] = _unique_values_json(rows, "target_id")
        summary["target_labels_json"] = _unique_values_json(rows, "target_label")
        summary["target_unit_options_json"] = _unique_values_json(rows, "target_unit_option")
        summary["target_default_weapons_json"] = _unique_values_json(
            rows,
            "target_default_weapon",
        )
        summary["target_traits_json"] = _unique_values_json(rows, "target_traits_json")
        summary["target_weights_json"] = compact_json(
            [
                {
                    "id": row.get("target_id"),
                    "label": row.get("target_label"),
                    "base": row.get("target_weight"),
                    "active": row.get("target_weight_active"),
                    "aro": row.get("target_weight_aro"),
                }
                for row in rows
            ]
        )
        summary["active_target_weight_total"] = sum(max(0.0, float(row.get("target_weight_active", 0.0) or 0.0)) for row in rows)
        summary["aro_target_weight_total"] = sum(max(0.0, float(row.get("target_weight_aro", 0.0) or 0.0)) for row in rows)
        for output_column, source_column in target_numeric_columns.items():
            summary[output_column] = _round_nearest_whole_number(
                _mean_number(
                    rows,
                    source_column,
                    weight_column="target_weight",
                )
            )

        for prefix in ALL_WEAPON_METRIC_PREFIXES:
            weight_column = "target_weight_active" if prefix.startswith("active_") else "target_weight_aro"
            for metric_column in ALL_WEAPON_METRIC_COLUMNS:
                summary[f"{prefix}_{metric_column}"] = _mean_number(
                    rows,
                    f"{prefix}_{metric_column}",
                    weight_column=weight_column,
                )
            for distribution_column in ALL_WEAPON_DISTRIBUTION_COLUMNS:
                summary[f"{prefix}_{distribution_column}"] = _average_distribution_json(
                    rows,
                    f"{prefix}_{distribution_column}",
                    weight_column=weight_column,
                )

        for raw_score_column in ALL_WEAPON_RAW_SCORE_COLUMNS:
            weight_column = "target_weight_active" if raw_score_column.startswith("active_") else "target_weight_aro"
            summary[raw_score_column] = _mean_number(
                rows,
                raw_score_column,
                weight_column=weight_column,
            )
        records.append(summary)

    for raw_key, output_key in zip(
        ALL_WEAPON_RAW_SCORE_COLUMNS,
        ALL_WEAPON_SCORE_COLUMNS,
        strict=True,
    ):
        _scale_scores(records, raw_key, output_key)
        for record in records:
            record[output_key] = _round_score_half(record.get(output_key))
    return [_ordered_all_weapon_score_record(record) for record in records]


def _ordered_all_weapon_score_record(record: Mapping[str, Any]) -> dict[str, Any]:
    front_columns = (
        "weapon_id",
        "weapon_name",
        "weapon_variant",
        *ALL_WEAPON_SCORE_OUTPUT_COLUMNS,
    )
    ordered = {column: record[column] for column in front_columns if column in record}
    for column, value in record.items():
        if column not in ordered:
            ordered[column] = value
    return ordered


def _range_mod_for_unit_band(weapon: WeaponProfile, distance: int) -> int | None:
    if weapon.is_cc:
        return None
    if weapon.is_direct_template:
        return 0 if distance <= DIRECT_TEMPLATE_RANGE else None
    return range_mod_for_weapon(weapon, distance)


def _unit_role_range_bands(
    *,
    include_close_combat_range: bool = False,
) -> tuple[tuple[str, int], ...]:
    if include_close_combat_range:
        return (("0", CLOSE_COMBAT_RANGE), *UNIT_WEAPON_RANGE_BANDS)
    return UNIT_WEAPON_RANGE_BANDS


def _range_mod_for_unit_role_band(
    weapon: WeaponProfile,
    distance: int,
    *,
    include_close_combat_range: bool = False,
) -> int | None:
    if weapon.is_cc and include_close_combat_range and distance == CLOSE_COMBAT_RANGE:
        return 0
    if distance == CLOSE_COMBAT_RANGE:
        return None
    return _range_mod_for_unit_band(weapon, distance)


def _unit_profile_join_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    id_key = (
        row.get("sectorial_id"),
        row.get("unit_id"),
        row.get("profile_id"),
        row.get("option_id"),
    )
    if all(value is not None for value in id_key):
        return ("ids", *id_key)
    return (
        "names",
        row.get("sectorial"),
        row.get("faction"),
        row.get("unit_id"),
        row.get("profile_name"),
        row.get("option_name"),
        row.get("unit_option_name"),
    )


def _unit_band_identity(row: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "sectorial_id": row.get("sectorial_id"),
        "sectorial": row.get("sectorial"),
        "faction_id": row.get("faction_id"),
        "faction": row.get("faction"),
        "unit_id": row.get("unit_id"),
        "isc": row.get("isc"),
        "profile_name": row.get("profile_name"),
        "profile_id": row.get("profile_id"),
        "option_id": row.get("option_id"),
        "option_name": row.get("option_name"),
        "unit_option_name": row.get("unit_option_name"),
    }


def _unit_combatant_from_row(
    metadata: Mapping[str, Any],
    unit_profiles,
    row: Mapping[str, Any],
    *,
    weapons: Sequence[WeaponProfile] | None = None,
    fireteam_access_by_isc: Mapping[str, bool] | None = None,
) -> Combatant:
    resolved_weapons = list(weapons) if weapons is not None else _unit_weapon_profiles(metadata, row)
    default_weapon = (
        resolved_weapons[0]
        if resolved_weapons
        else WeaponProfile(
            None,
            "No Weapon",
            damage=None,
        )
    )
    return Combatant(
        label=str(row.get("unit_option_name") or row.get("isc") or "Unknown"),
        row=row,
        profile=profile_from_row(row, cover_save_mod=3),
        default_weapon=default_weapon,
        traits=_normalized_traits(row),
        can_fireteam=_can_fireteam_from_map(row, fireteam_access_by_isc, unit_profiles),
    )


def _unit_weapon_profiles(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
    *,
    weapon_profiles: Sequence[WeaponProfile] | None = None,
    include_hacking_programs: bool = True,
) -> list[WeaponProfile]:
    weapons: list[WeaponProfile] = []
    seen: set[tuple[Any, ...]] = set()
    profiles = weapon_profiles if weapon_profiles is not None else weapon_profiles_from_metadata(metadata)
    for weapon_name in _load_weapon_names(row):
        try:
            weapon = resolve_row_weapon(
                metadata,
                row,
                weapon_name,
                weapon_profiles=profiles,
            )
        except ValueError:
            continue
        if _is_excluded_weapon(weapon):
            continue
        key = (
            weapon.weapon_id,
            weapon.name.casefold(),
            str(weapon.mode or "").casefold(),
            weapon.ammunition,
            weapon.properties,
        )
        if key in seen:
            continue
        seen.add(key)
        weapons.append(weapon)
    if include_hacking_programs:
        for weapon in _unit_hacking_program_profiles(metadata, row):
            key = (
                weapon.weapon_id,
                weapon.name.casefold(),
                str(weapon.mode or "").casefold(),
                weapon.ammunition,
                weapon.properties,
            )
            if key in seen:
                continue
            seen.add(key)
            weapons.append(weapon)
    return weapons


def _unit_hacking_program_profiles(
    metadata: Mapping[str, Any],
    row: Mapping[str, Any],
) -> list[WeaponProfile]:
    text = _row_text(row)
    has_regular = _has_regular_hacking_device_text(text)
    has_evo = "evo hacking device" in text
    has_killer = _has_killer_hacking_device_text(text)
    if not has_regular and not has_evo and not has_killer and "hacker" not in text:
        if not any(program in text for program in ("trinity", "oblivion", "carbonite", "spotlight", "total control")):
            return []

    programs = hacking_program_profiles_from_metadata(metadata)
    selected: list[WeaponProfile] = []
    for program in programs:
        if _is_excluded_weapon(program):
            continue
        program_name = program.name.casefold()
        devices = _hacking_program_devices(program)
        explicit = program_name in text or f"upgrade: {program_name}" in text
        device_match = (
            ("hacking device" in devices and has_regular)
            or ("hacking device plus" in devices and has_regular)
            or ("evo hacking device" in devices and has_evo)
            or ("killer hacking device" in devices and has_killer)
        )
        if explicit or device_match:
            selected.append(program)
    return selected


def _unit_weapon_band_candidate_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    unit_profile_rows: Sequence[Mapping[str, Any]] | None = None,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    use_category_stat_blocks: bool = False,
    orders: int = 1,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
    apply_feature_interactions: bool = False,
    main_is_active: bool = True,
    include_close_combat_range: bool = False,
    include_hacking_programs: bool = True,
    stop_on_kill: bool = False,
    score_kills: bool = False,
    preferred_all_weapon_score_index: Mapping[str, Mapping[str, Any]] | None = None,
    preferred_role_turn: str | None = None,
    preferred_unfiltered_category_keys: Sequence[str] = (),
    allowed_category_keys: Sequence[str] | None = None,
    allowed_range_bands: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    scoring_weights = _resolve_weapon_scoring_weights(weapon_scoring_weights)
    resolved_combat_rules = _resolved_combat_rules(combat_rules)
    rows = [dict(row) for row in unit_profile_rows] if unit_profile_rows is not None else (_unit_profile_records(unit_profiles))
    allowed_categories = (
        {str(key).strip() for key in allowed_category_keys if str(key).strip()} if allowed_category_keys is not None else None
    )
    allowed_bands = (
        {str(band).strip() for band in allowed_range_bands if str(band).strip()} if allowed_range_bands is not None else None
    )
    weapon_profiles = weapon_profiles_from_metadata(metadata)
    fireteam_access = _fireteam_access_by_isc(rows)
    targets = _resolved_weapon_analysis_targets(
        metadata,
        unit_profiles,
        target_specs=target_specs,
        weapon_categories=weapon_categories,
        weapon_profiles=weapon_profiles,
        fireteam_access_by_isc=fireteam_access,
        all_weapon_score=False,
    )
    preferred_candidate_keys = (
        _preferred_unit_role_candidate_keys(
            metadata,
            unit_profiles,
            rows=rows,
            weapon_profiles=weapon_profiles,
            fireteam_access=fireteam_access,
            weapon_categories=weapon_categories,
            use_category_stat_blocks=use_category_stat_blocks,
            all_weapon_score_index=preferred_all_weapon_score_index,
            role_turn=preferred_role_turn or ("active" if main_is_active else "reactive"),
            include_close_combat_range=include_close_combat_range,
            include_hacking_programs=include_hacking_programs,
            allowed_categories=allowed_categories,
            allowed_bands=allowed_bands,
            unfiltered_category_keys={str(key) for key in preferred_unfiltered_category_keys},
        )
        if preferred_all_weapon_score_index is not None
        else None
    )
    candidate_specs: list[dict[str, Any]] = []
    scenario_inputs: dict[
        tuple[Any, ...],
        tuple[
            SideInput,
            SideInput,
            SideInput,
            SideInput,
            str,
            frozenset[str],
        ],
    ] = {}
    for row in rows:
        row_weapons = _unit_weapon_profiles(
            metadata,
            row,
            weapon_profiles=weapon_profiles,
            include_hacking_programs=include_hacking_programs,
        )
        main = _unit_combatant_from_row(
            metadata,
            unit_profiles,
            row,
            weapons=row_weapons,
            fireteam_access_by_isc=fireteam_access,
        )
        for weapon in row_weapons:
            category_matches = _weapon_category_matches_for(weapon, weapon_categories)
            category_keys = {category.key for category in category_matches}
            if allowed_categories is not None and not category_keys.intersection(allowed_categories):
                continue
            primary_category = category_matches[0]
            scoring_main = _category_stat_block_combatant(
                main,
                primary_category,
                weapon,
                use_category_stat_blocks=use_category_stat_blocks,
            )
            target_weight_mode = "active" if main_is_active else "aro"
            for band_key, distance in _unit_role_range_bands(
                include_close_combat_range=include_close_combat_range,
            ):
                if allowed_bands is not None and band_key not in allowed_bands:
                    continue
                range_mod = _range_mod_for_unit_role_band(
                    weapon,
                    distance,
                    include_close_combat_range=include_close_combat_range,
                )
                if range_mod is None:
                    continue
                if (
                    preferred_candidate_keys is not None
                    and _unit_role_candidate_identity(row, weapon, band_key) not in preferred_candidate_keys
                ):
                    continue

                range_context = {
                    "range_label": band_key,
                    "distance": distance,
                    "range_mod": range_mod,
                    "range_extension": 0,
                }
                scenario_refs = []
                valid_targets = [target for target in targets if _weapon_can_target(weapon, target)]
                if not valid_targets:
                    continue
                weighted_targets = tuple(
                    (target, target_weight)
                    for target in valid_targets
                    if (
                        target_weight := _target_weight_for_weapon(
                            target,
                            category_matches,
                            mode=target_weight_mode,
                        )
                    )
                    > 0.0
                )
                if not weighted_targets:
                    continue
                scored_targets = tuple(target for target, _ in weighted_targets)
                target_weights = tuple(target_weight for _, target_weight in weighted_targets)
                for target, target_weight in weighted_targets:
                    for (
                        active_side,
                        reactive_side,
                        first_active_side,
                        first_reactive_side,
                        scored_side,
                        cover_weight,
                        holoprojector_nullified_sides,
                    ) in _scenario_side_variants(
                        main=scoring_main,
                        target=target,
                        weapon=weapon,
                        target_weapon=target.default_weapon,
                        range_context=range_context,
                        main_is_active=main_is_active,
                        orders=orders,
                        partial_cover_probability=partial_cover_probability,
                        combat_rules=combat_rules,
                        apply_feature_interactions=apply_feature_interactions,
                    ):
                        scenario_key = _scenario_evaluation_key(
                            active_side,
                            reactive_side,
                            first_active=first_active_side,
                            first_reactive=first_reactive_side,
                            scored_side=scored_side,
                            holoprojector_nullified_sides=holoprojector_nullified_sides,
                            holoprojector_wrong_target_probability=resolved_combat_rules[
                                "holoprojector_wrong_target_probability"
                            ],
                            orders=orders,
                            max_bucket=max_bucket,
                            exact_combination_budget=exact_combination_budget,
                        )
                        scenario_inputs.setdefault(
                            scenario_key,
                            (
                                active_side,
                                reactive_side,
                                first_active_side,
                                first_reactive_side,
                                scored_side,
                                holoprojector_nullified_sides,
                            ),
                        )
                        scenario_refs.append((scenario_key, target_weight * cover_weight))

                candidate_specs.append(
                    {
                        "row": row,
                        "main": scoring_main,
                        "main_profile_source": ("weapon_category_stat_block" if scoring_main is not main else "unit_profile"),
                        "category_matches": category_matches,
                        "weapon": weapon,
                        "band_key": band_key,
                        "distance": distance,
                        "range_mod": range_mod,
                        "scenario_refs": tuple(scenario_refs),
                        "target_count": len(scored_targets),
                        "target_labels": tuple(target.label for target in scored_targets),
                        "target_weights": target_weights,
                        "target_weights_json": _target_weight_payload(
                            scored_targets,
                            target_weights,
                        ),
                        "target_weight_total": sum(target_weights),
                    }
                )

    scenario_results: dict[tuple[Any, ...], tuple[dict[str, Any], bool]] = {}
    for (
        scenario_key,
        (
            active_side,
            reactive_side,
            first_active_side,
            first_reactive_side,
            scored_side,
            holoprojector_nullified_sides,
        ),
    ) in scenario_inputs.items():
        scenario_results[scenario_key] = _evaluate_scenario_sides(
            active_side,
            reactive_side,
            first_active=first_active_side,
            first_reactive=first_reactive_side,
            scored_side=scored_side,
            holoprojector_nullified_sides=holoprojector_nullified_sides,
            holoprojector_wrong_target_probability=resolved_combat_rules[
                "holoprojector_wrong_target_probability"
            ],
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
            stop_on_kill=stop_on_kill,
        )

    records: list[dict[str, Any]] = []
    for candidate in candidate_specs:
        metrics_by_target = []
        fallback_used = False
        scenario_weights = []
        for scenario_key, scenario_weight in candidate["scenario_refs"]:
            metrics, fallback = scenario_results[scenario_key]
            metrics_by_target.append(metrics)
            scenario_weights.append(scenario_weight)
            fallback_used = fallback_used or fallback

        weapon = candidate["weapon"]
        main = candidate["main"]
        range_mod = int(candidate["range_mod"])
        metrics = _average_metrics(metrics_by_target, scenario_weights)
        record = {
            **_unit_band_identity(candidate["row"]),
            **_weapon_rule_stats(weapon, scoring_weights),
            **_weapon_category_fields(candidate["category_matches"]),
            "range_band": candidate["band_key"],
            "role_turn": "active" if main_is_active else "reactive",
            "range_distance_inches": candidate["distance"],
            "range_mod": range_mod,
            "range_mod_after_x_visor": range_mod_with_x_visor(
                range_mod,
                has_x_visor=_has_trait(main.traits, "X-Visor"),
            ),
            "target_count": candidate["target_count"],
            "target_weight_total": candidate["target_weight_total"],
            "target_weights_json": candidate["target_weights_json"],
            "orders": orders,
            "max_bucket": max_bucket,
            "special_dice_assumed": main.can_fireteam,
            "main_profile_source": candidate["main_profile_source"],
            "main_unit": main.label,
            "main_bs": _to_int(main.row.get("bs")),
            "main_traits_json": compact_json(sorted(main.traits)),
            "special_dice_fallback_used": fallback_used,
            **metrics,
        }
        record["raw_score"] = _raw_score(
            metrics,
            weapon,
            scoring_weights,
            use_kill_probability=score_kills,
        )
        records.append(record)

    for band_key in sorted({str(record["range_band"]) for record in records}):
        band_records = [record for record in records if record["range_band"] == band_key]
        _scale_scores(band_records, "raw_score", "score")
    return records


def _empty_unit_band_record(row: Mapping[str, Any]) -> dict[str, Any]:
    record = _unit_band_identity(row)
    for band_key, _ in UNIT_WEAPON_RANGE_BANDS:
        record[f"weapon_band_score_{band_key}"] = None
        record[f"weapon_band_best_weapon_{band_key}"] = None
        record[f"weapon_band_win_probability_{band_key}"] = None
        record[f"weapon_band_lose_probability_{band_key}"] = None
        record[f"weapon_band_wounds_per_order_{band_key}"] = None
        record[f"weapon_band_opponent_wounds_per_order_{band_key}"] = None
        record[f"weapon_band_failure_probability_{band_key}"] = None
    return record


def build_unit_weapon_band_score_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    use_category_stat_blocks: bool = False,
    orders: int = 1,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
) -> list[dict[str, Any]]:
    rows = _unit_profile_records(unit_profiles)
    records = [_empty_unit_band_record(row) for row in rows]
    record_indexes_by_key: dict[tuple[Any, ...], list[int]] = {}
    for index, row in enumerate(rows):
        record_indexes_by_key.setdefault(_unit_profile_join_key(row), []).append(index)
    candidates = _unit_weapon_band_candidate_records(
        metadata,
        unit_profiles,
        unit_profile_rows=rows,
        target_specs=target_specs,
        weapon_categories=weapon_categories,
        use_category_stat_blocks=use_category_stat_blocks,
        orders=orders,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
        weapon_scoring_weights=weapon_scoring_weights,
        partial_cover_probability=partial_cover_probability,
        combat_rules=combat_rules,
    )
    for candidate in candidates:
        key = _unit_profile_join_key(candidate)
        record_indexes = record_indexes_by_key.get(key)
        if not record_indexes:
            continue
        band_key = str(candidate["range_band"])
        score_key = f"weapon_band_score_{band_key}"
        score = float(candidate.get("score") or 0.0)
        for record_index in record_indexes:
            current_score = records[record_index].get(score_key)
            if current_score is not None and float(current_score) >= score:
                continue
            records[record_index][score_key] = score
            records[record_index][f"weapon_band_best_weapon_{band_key}"] = candidate.get("weapon_display_name")
            records[record_index][f"weapon_band_win_probability_{band_key}"] = candidate.get("face_to_face_win_probability")
            records[record_index][f"weapon_band_lose_probability_{band_key}"] = candidate.get("face_to_face_lose_probability")
            records[record_index][f"weapon_band_wounds_per_order_{band_key}"] = candidate.get("wounds_per_order")
            records[record_index][f"weapon_band_opponent_wounds_per_order_{band_key}"] = candidate.get(
                "opponent_wounds_per_order"
            )
            records[record_index][f"weapon_band_failure_probability_{band_key}"] = candidate.get("failure_probability")

    return records


def _traits_from_json(value: Any) -> frozenset[str]:
    return frozenset(name.replace("\xa0", " ").casefold() for name in _json_string_list(value))


def _unit_role_score_side_for_traits(traits: frozenset[str], *, role_turn: str) -> str:
    if _has_trait(traits, "Total Reaction"):
        return "active"
    if _has_trait(traits, "Neurocinetics"):
        return "aro" if role_turn == "active" else "active"
    return "active" if role_turn == "active" else "aro"


def _unit_role_score_range(candidate: Mapping[str, Any]) -> str:
    if _to_bool(candidate.get("is_close_combat")) or str(candidate.get("range_band") or "") == "0":
        return "close_combat"
    distance = _to_int(candidate.get("range_distance_inches"))
    if distance is None:
        distance = _to_int(candidate.get("distance"))
    if distance is None or distance <= 8:
        return "short_range"
    if distance <= 24:
        return "medium_range"
    return "long_range"


def _unit_role_score_column(*, score_side: str, score_range: str) -> str:
    bucket = "short_range" if score_range == "close_combat" else score_range
    return f"{score_side}_{bucket}_score"


def _special_dice_variant_name(weapon_name: str) -> str:
    if weapon_name.endswith(ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX):
        return weapon_name
    return f"{weapon_name}{ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX}"


def _unit_role_weapon_score_names(candidate: Mapping[str, Any]) -> tuple[str, ...]:
    names: list[str] = []
    seen: set[str] = set()

    def add_name(name: Any) -> None:
        text = str(name or "").strip()
        if not text:
            return
        key = _normalize_scoring_key(text)
        if key in seen:
            return
        seen.add(key)
        names.append(text)

    for column in ("weapon_display_name", "weapon_name"):
        name = str(candidate.get(column) or "").strip()
        if not name:
            continue
        add_name(name)
        for match_name in sorted(
            _display_weapon_match_names(name),
            key=lambda item: (-len(item), item),
        ):
            add_name(match_name)

    ammo_prefixes = {prefix.casefold(): prefix for prefix in AMMO_PREFIXES if prefix.casefold() != "n"}
    ammo_candidates = [
        ammo_prefixes[ammo.casefold()]
        for ammo in _json_string_list(candidate.get("ammunition_json"))
        if ammo.casefold() in ammo_prefixes
    ]
    base_names = tuple(names)
    for ammo in ammo_candidates:
        for name in base_names:
            if _normalize_scoring_key(name).startswith(f"{_normalize_scoring_key(ammo)} "):
                continue
            add_name(f"{ammo} {name}")
    return tuple(names)


def _unit_role_weapon_score_row(
    candidate: Mapping[str, Any],
    all_weapon_score_index: Mapping[str, Mapping[str, Any]],
) -> tuple[Mapping[str, Any] | None, str | None, bool]:
    weapon_names = _unit_role_weapon_score_names(candidate)
    if not weapon_names:
        return None, None, False
    if _to_bool(candidate.get("special_dice_assumed")):
        for weapon_name in weapon_names:
            variant_name = _special_dice_variant_name(weapon_name)
            variant = all_weapon_score_index.get(_normalize_scoring_key(variant_name))
            if variant is not None:
                return variant, str(variant.get("weapon_name") or variant_name), True
    for weapon_name in weapon_names:
        score_row = all_weapon_score_index.get(_normalize_scoring_key(weapon_name))
        if score_row is not None:
            return score_row, str(score_row.get("weapon_name") or weapon_name), False
    return None, weapon_names[0], False


def _unit_role_weapon_score_details(
    candidate: Mapping[str, Any],
    *,
    role_turn: str,
    all_weapon_score_index: Mapping[str, Mapping[str, Any]] | None,
) -> dict[str, Any]:
    traits = _traits_from_json(candidate.get("main_traits_json"))
    score_side = _unit_role_score_side_for_traits(traits, role_turn=role_turn)
    score_range = _unit_role_score_range(candidate)
    score_column = _unit_role_score_column(
        score_side=score_side,
        score_range=score_range,
    )
    details: dict[str, Any] = {
        "score_source": "simulated_raw_score",
        "score_name": None,
        "score_column": score_column,
        "score_value": None,
        "score_side": score_side,
        "score_range": score_range,
        "uses_special_dice_variant": False,
    }
    if all_weapon_score_index is None:
        return details
    score_row, score_name, uses_variant = _unit_role_weapon_score_row(
        candidate,
        all_weapon_score_index,
    )
    details["score_source"] = "all_weapon_scores"
    details["score_name"] = score_name
    details["uses_special_dice_variant"] = uses_variant
    if score_row is not None:
        details["score_value"] = _to_float(score_row.get(score_column))
    return details


def _unit_role_candidate_identity(
    row: Mapping[str, Any],
    weapon: WeaponProfile,
    band_key: str,
) -> tuple[Any, ...]:
    return (
        _unit_profile_join_key(row),
        weapon.weapon_id,
        _normalize_scoring_key(weapon.name),
        _normalize_scoring_key(weapon.mode or ""),
        band_key,
    )


def _preferred_unit_role_candidate_keys(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    rows: Sequence[Mapping[str, Any]],
    weapon_profiles: Sequence[WeaponProfile],
    fireteam_access: Mapping[str, bool],
    weapon_categories: Sequence[WeaponCategory] | None,
    use_category_stat_blocks: bool,
    all_weapon_score_index: Mapping[str, Mapping[str, Any]],
    role_turn: str,
    include_close_combat_range: bool,
    include_hacking_programs: bool,
    allowed_categories: set[str] | None,
    allowed_bands: set[str] | None,
    unfiltered_category_keys: set[str],
) -> set[tuple[Any, ...]]:
    candidates_by_group: dict[tuple[tuple[Any, ...], str], list[tuple[tuple[Any, ...], float]]] = {}
    preferred: set[tuple[Any, ...]] = set()
    for row in rows:
        row_weapons = _unit_weapon_profiles(
            metadata,
            row,
            weapon_profiles=weapon_profiles,
            include_hacking_programs=include_hacking_programs,
        )
        main = _unit_combatant_from_row(
            metadata,
            unit_profiles,
            row,
            weapons=row_weapons,
            fireteam_access_by_isc=fireteam_access,
        )
        for weapon in row_weapons:
            category_matches = _weapon_category_matches_for(weapon, weapon_categories)
            category_keys = {category.key for category in category_matches}
            if allowed_categories is not None and not category_keys.intersection(allowed_categories):
                continue
            scoring_main = _category_stat_block_combatant(
                main,
                category_matches[0],
                weapon,
                use_category_stat_blocks=use_category_stat_blocks,
            )
            for band_key, distance in _unit_role_range_bands(
                include_close_combat_range=include_close_combat_range,
            ):
                if allowed_bands is not None and band_key not in allowed_bands:
                    continue
                range_mod = _range_mod_for_unit_role_band(
                    weapon,
                    distance,
                    include_close_combat_range=include_close_combat_range,
                )
                if range_mod is None:
                    continue
                identity = _unit_role_candidate_identity(row, weapon, band_key)
                if category_keys.intersection(unfiltered_category_keys):
                    preferred.add(identity)
                    continue
                candidate = {
                    "weapon_name": weapon.name,
                    "weapon_display_name": weapon.display_name,
                    "ammunition_json": compact_json(list(weapon.ammunition)),
                    "special_dice_assumed": scoring_main.can_fireteam,
                    "range_band": band_key,
                    "range_distance_inches": distance,
                    "main_traits_json": compact_json(sorted(scoring_main.traits)),
                }
                score_details = _unit_role_weapon_score_details(
                    candidate,
                    role_turn=role_turn,
                    all_weapon_score_index=all_weapon_score_index,
                )
                score_value = _to_float(score_details.get("score_value"))
                if score_value is None:
                    continue
                group = (
                    _unit_profile_join_key(row),
                    str(score_details.get("score_range") or ""),
                )
                candidates_by_group.setdefault(group, []).append((identity, score_value))

    for candidates in candidates_by_group.values():
        best_score = max(score for _, score in candidates)
        preferred.update(key for key, score in candidates if score == best_score)
    return preferred


__all__ = [
    "_state_bonus",
    "_template_bonus",
    "_disposable_penalty",
    "_trait_bonus",
    "_weapon_trait_weight_keys",
    "_raw_score",
    "_scale_scores",
    "_round_score_half",
    "_round_nearest_whole_number",
    "_prefixed",
    "_weapon_rule_stats",
    "build_all_weapon_analysis_records",
    "_all_weapon_analysis_records_for_weapon_groups",
    "_scale_all_weapon_score_columns",
    "_special_dice_variant_weapon_names",
    "_is_special_dice_variant_eligible",
    "_is_close_combat_weapon_record",
    "_is_disposable_weapon_record",
    "_suppressive_fire_variant_weapon_names",
    "_is_suppressive_fire_variant_eligible",
    "_suppressive_fire_variant_weapon",
    "_special_dice_variant_record",
    "_weapon_profile_identity",
    "_weapon_profiles_with_unit_profile_variants",
    "_weapon_score_groups",
    "_weapon_score_group_key",
    "_all_weapon_analysis_record_for_target",
    "_best_range_bucket_metrics",
    "_dedupe_range_contexts",
    "_best_weapon_mode_record_for_target",
    "_best_weapon_mode_score",
    "_unique_values_json",
    "_average_distribution_json",
    "build_all_weapon_score_records",
    "_ordered_all_weapon_score_record",
    "_range_mod_for_unit_band",
    "_unit_role_range_bands",
    "_range_mod_for_unit_role_band",
    "_unit_profile_join_key",
    "_unit_band_identity",
    "_unit_combatant_from_row",
    "_unit_weapon_profiles",
    "_unit_hacking_program_profiles",
    "_unit_weapon_band_candidate_records",
    "_empty_unit_band_record",
    "build_unit_weapon_band_score_records",
    "_traits_from_json",
    "_unit_role_score_side_for_traits",
    "_unit_role_score_range",
    "_unit_role_score_column",
    "_special_dice_variant_name",
    "_weapon_variant_label",
    "_unit_role_weapon_score_names",
    "_unit_role_weapon_score_row",
    "_unit_role_weapon_score_details",
    "_unit_role_candidate_identity",
    "_preferred_unit_role_candidate_keys",
]
