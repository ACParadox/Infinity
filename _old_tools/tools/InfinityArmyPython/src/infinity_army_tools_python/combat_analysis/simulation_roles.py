"""Unit role score orchestration and compatibility namespace."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from ..weapons_analysis_config import (
    DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS,
    DEFAULT_SIMULATION_SCORE_ORDERS,
)
from . import derived_roles as _derived_roles
from . import role_attachment as _role_attachment
from . import role_common as _role_common
from . import role_specs as _role_specs
from . import support_roles as _support_roles
from .core import (
    _to_float,
    _unit_profile_records,
)
from .derived_roles import (
    _derived_simulation_role_record,
    _lieutenant_weight,
    _simulation_chain_of_command_identical_profile_by_key,
    _simulation_lieutenant_cheap_same_loadout_by_key,
    _simulation_lieutenant_decoy_by_key,
    _simulation_lieutenant_same_wip_options_by_key,
    _simulation_lieutenant_swc_delta_by_key,
    _simulation_role_weights,
)
from .models import (
    DEFAULT_PARTIAL_COVER_PROBABILITY,
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    SimulationScoreRoleSpec,
    TargetSpec,
    WeaponCategory,
)
from .role_attachment import (
    _apply_transformation_weighted_scores,
    _dedupe_simulation_profile_rows,
)
from .role_common import (
    _all_weapon_score_index,
    _empty_unit_role_record,
    _normalized_simulation_role_spec,
    _ordered_simulation_score_record,
    _scale_unit_role_scores,
    _simulation_role_category,
    _simulation_role_custom_weapon_category,
    _simulation_role_record,
    _simulation_role_uses_custom_weapon_category,
    _simulation_role_uses_derived_score,
    _simulation_role_uses_hacking_score,
    _simulation_role_uses_range_weapon_scores,
    _simulation_role_uses_specialist_score,
    _unit_role_candidate_sort_key,
    _unit_role_categories,
    _unit_role_category_by_key,
    _unit_role_record_from_candidate,
    _unit_role_turns,
)
from .role_specs import (
    default_simulation_score_roles,
)
from .support_roles import (
    _build_hacking_simulation_role_records,
    _build_specialist_simulation_role_records,
    _record_best_simulation_candidate,
)
from .weapon_scores import (
    _unit_profile_join_key,
    _unit_role_weapon_score_details,
    _unit_weapon_band_candidate_records,
)

SIMULATION_SCORING_BATCH_SIZE = 256


def _simulation_profile_batches(
    rows: Sequence[Mapping[str, Any]],
) -> Sequence[Sequence[Mapping[str, Any]]]:
    return tuple(
        rows[start : start + SIMULATION_SCORING_BATCH_SIZE]
        for start in range(0, len(rows), SIMULATION_SCORING_BATCH_SIZE)
    )


def _simulation_role_weapon_scoring_weights(
    spec: SimulationScoreRoleSpec,
    *,
    base_weights: Mapping[str, float] | None,
    role_weights: Mapping[str, Mapping[str, Any]],
) -> dict[str, float]:
    resolved = dict(base_weights or {})
    configured_role_weights = role_weights.get(spec.key, {})
    for key in DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS:
        if key in configured_role_weights:
            resolved[key] = float(configured_role_weights[key])
    return resolved


def _simulation_role_scoring_groups(
    specs: Sequence[SimulationScoreRoleSpec],
    *,
    base_weights: Mapping[str, float] | None,
    role_weights: Mapping[str, Mapping[str, Any]],
) -> list[tuple[list[SimulationScoreRoleSpec], dict[str, float]]]:
    groups: dict[
        tuple[bool, tuple[tuple[str, float], ...]],
        tuple[list[SimulationScoreRoleSpec], dict[str, float]],
    ] = {}
    for spec in specs:
        scoring_weights = _simulation_role_weapon_scoring_weights(
            spec,
            base_weights=base_weights,
            role_weights=role_weights,
        )
        group_key = (
            _simulation_role_uses_range_weapon_scores(spec),
            tuple(sorted(scoring_weights.items())),
        )
        group = groups.get(group_key)
        if group is None:
            groups[group_key] = ([spec], scoring_weights)
        else:
            group[0].append(spec)
    return list(groups.values())


def build_unit_role_score_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    all_weapon_scores: Sequence[Mapping[str, Any]] | Any | None = None,
    role_category_keys: Sequence[str] | None = None,
    role_turns: Sequence[str] = ("active",),
    include_zero_scores: bool = True,
    use_category_stat_blocks: bool = False,
    orders: int = 1,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
) -> list[dict[str, Any]]:
    rows = _unit_profile_records(unit_profiles)
    categories = _unit_role_categories(weapon_categories, role_category_keys)
    category_keys = {category.key for category in categories}
    turns = _unit_role_turns(role_turns)
    all_weapon_score_index = _all_weapon_score_index(all_weapon_scores)
    best_by_key: dict[tuple[tuple[Any, ...], str, str], dict[str, Any]] = {}
    best_sort_by_key: dict[tuple[tuple[Any, ...], str, str], tuple[Any, ...]] = {}

    for role_turn in turns:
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
            main_is_active=role_turn == "active",
            include_close_combat_range=True,
        )
        for candidate in candidates:
            category_key = str(candidate.get("weapon_category") or "")
            if category_key not in category_keys:
                continue
            raw_score = _to_float(candidate.get("raw_score"))
            if raw_score is None:
                continue
            key = (_unit_profile_join_key(candidate), role_turn, category_key)
            weapon_score_details = _unit_role_weapon_score_details(
                candidate,
                role_turn=role_turn,
                all_weapon_score_index=all_weapon_score_index,
            )
            sort_key = _unit_role_candidate_sort_key(
                candidate,
                raw_score=raw_score,
                weapon_score_details=weapon_score_details,
            )
            current_sort_key = best_sort_by_key.get(key)
            if current_sort_key is None or sort_key > current_sort_key:
                best_by_key[key] = _unit_role_record_from_candidate(
                    candidate,
                    role_turn=role_turn,
                    category=_unit_role_category_by_key(categories, category_key),
                    raw_score=raw_score,
                    weapon_score_details=weapon_score_details,
                )
                best_sort_by_key[key] = sort_key

    records: list[dict[str, Any]] = []
    if include_zero_scores:
        for row in rows:
            row_key = _unit_profile_join_key(row)
            for role_turn in turns:
                for category in categories:
                    key = (row_key, role_turn, category.key)
                    records.append(best_by_key.get(key) or _empty_unit_role_record(row, role_turn=role_turn, category=category))
    else:
        records = list(best_by_key.values())

    _scale_unit_role_scores(records)
    return records


def build_simulation_score_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    all_weapon_scores: Sequence[Mapping[str, Any]] | Any | None = None,
    role_specs: Sequence[SimulationScoreRoleSpec] | None = None,
    include_zero_scores: bool = True,
    use_category_stat_blocks: bool = False,
    orders: int = DEFAULT_SIMULATION_SCORE_ORDERS,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
    simulation_role_weights: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    rows = _dedupe_simulation_profile_rows(_unit_profile_records(unit_profiles))
    resolved_simulation_role_weights = _simulation_role_weights(simulation_role_weights)
    specs = tuple(_normalized_simulation_role_spec(spec) for spec in (role_specs or default_simulation_score_roles()))
    if not specs:
        return []
    scored_specs = tuple(spec for spec in specs if not _simulation_role_uses_derived_score(spec))
    derived_specs = tuple(spec for spec in specs if _simulation_role_uses_derived_score(spec))
    turns = _unit_role_turns(tuple(spec.turn for spec in scored_specs)) if scored_specs else ()
    specs_by_turn: dict[str, list[SimulationScoreRoleSpec]] = {turn: [] for turn in turns}
    for spec in scored_specs:
        specs_by_turn.setdefault(spec.turn, []).append(spec)

    all_weapon_score_index = _all_weapon_score_index(all_weapon_scores)
    best_by_key: dict[tuple[tuple[Any, ...], str], dict[str, Any]] = {}
    best_sort_by_key: dict[tuple[tuple[Any, ...], str], tuple[Any, ...]] = {}
    hacking_specs = [spec for spec in scored_specs if _simulation_role_uses_hacking_score(spec)]
    specialist_specs = [spec for spec in scored_specs if _simulation_role_uses_specialist_score(spec)]
    best_by_key.update(
        _build_hacking_simulation_role_records(
            metadata,
            rows,
            hacking_specs,
        )
    )
    best_by_key.update(
        _build_specialist_simulation_role_records(
            metadata,
            rows,
            specialist_specs,
        )
    )

    for role_turn, turn_specs in specs_by_turn.items():
        turn_specs = [
            spec
            for spec in turn_specs
            if not _simulation_role_uses_hacking_score(spec) and not _simulation_role_uses_specialist_score(spec)
        ]
        standard_specs = [spec for spec in turn_specs if not _simulation_role_uses_custom_weapon_category(spec)]
        custom_specs = [spec for spec in turn_specs if _simulation_role_uses_custom_weapon_category(spec)]
        if not standard_specs and not custom_specs:
            continue
        for weighted_standard_specs, role_weapon_scoring_weights in _simulation_role_scoring_groups(
            standard_specs,
            base_weights=weapon_scoring_weights,
            role_weights=resolved_simulation_role_weights,
        ):
            allowed_category_keys = (
                None
                if any(not spec.category_keys for spec in weighted_standard_specs)
                else tuple(
                    dict.fromkeys(category_key for spec in weighted_standard_specs for category_key in spec.category_keys)
                )
            )
            allowed_range_bands = tuple(
                dict.fromkeys(range_band for spec in weighted_standard_specs for range_band in spec.range_bands)
            )
            for row_batch in _simulation_profile_batches(rows):
                candidates = _unit_weapon_band_candidate_records(
                    metadata,
                    unit_profiles,
                    unit_profile_rows=row_batch,
                    target_specs=target_specs,
                    weapon_categories=weapon_categories,
                    use_category_stat_blocks=use_category_stat_blocks,
                    orders=orders,
                    max_bucket=max_bucket,
                    exact_combination_budget=exact_combination_budget,
                    weapon_scoring_weights=role_weapon_scoring_weights,
                    partial_cover_probability=partial_cover_probability,
                    combat_rules=combat_rules,
                    apply_feature_interactions=_simulation_role_uses_range_weapon_scores(
                        weighted_standard_specs[0]
                    ),
                    main_is_active=role_turn == "active",
                    include_close_combat_range=True,
                    include_hacking_programs=False,
                    stop_on_kill=True,
                    score_kills=True,
                    preferred_all_weapon_score_index=all_weapon_score_index,
                    preferred_role_turn=role_turn,
                    preferred_unfiltered_category_keys=tuple(
                        dict.fromkeys(
                            category_key
                            for role_spec in weighted_standard_specs
                            for category_key in role_spec.category_keys
                        )
                    ),
                    allowed_category_keys=allowed_category_keys,
                    allowed_range_bands=allowed_range_bands,
                )
                for candidate in candidates:
                    for spec in weighted_standard_specs:
                        _record_best_simulation_candidate(
                            candidate,
                            spec=spec,
                            role_turn=role_turn,
                            all_weapon_score_index=all_weapon_score_index,
                            best_by_key=best_by_key,
                            best_sort_by_key=best_sort_by_key,
                        )

        for spec in custom_specs:
            custom_category = _simulation_role_custom_weapon_category(
                spec,
                weapon_categories,
            )
            for row_batch in _simulation_profile_batches(rows):
                candidates = _unit_weapon_band_candidate_records(
                    metadata,
                    unit_profiles,
                    unit_profile_rows=row_batch,
                    target_specs=target_specs,
                    weapon_categories=(custom_category,),
                    use_category_stat_blocks=use_category_stat_blocks,
                    orders=orders,
                    max_bucket=max_bucket,
                    exact_combination_budget=exact_combination_budget,
                    weapon_scoring_weights=_simulation_role_weapon_scoring_weights(
                        spec,
                        base_weights=weapon_scoring_weights,
                        role_weights=resolved_simulation_role_weights,
                    ),
                    partial_cover_probability=partial_cover_probability,
                    combat_rules=combat_rules,
                    main_is_active=role_turn == "active",
                    include_close_combat_range=True,
                    include_hacking_programs=False,
                    stop_on_kill=True,
                    score_kills=True,
                    allowed_category_keys=(spec.key,),
                    allowed_range_bands=spec.range_bands,
                )
                for candidate in candidates:
                    _record_best_simulation_candidate(
                        candidate,
                        spec=spec,
                        role_turn=role_turn,
                        all_weapon_score_index=all_weapon_score_index,
                        best_by_key=best_by_key,
                        best_sort_by_key=best_sort_by_key,
                    )

    records: list[dict[str, Any]] = []
    if include_zero_scores:
        for row in rows:
            row_key = _unit_profile_join_key(row)
            for spec in scored_specs:
                key = (row_key, spec.key)
                if key in best_by_key:
                    records.append(best_by_key[key])
                    continue
                empty = _empty_unit_role_record(
                    row,
                    role_turn=spec.turn,
                    category=_simulation_role_category(spec),
                )
                records.append(_simulation_role_record(empty, spec))
    else:
        records = list(best_by_key.values())

    _scale_unit_role_scores(records)
    if derived_specs:
        has_lieutenant_role = any(spec.key == "lieutenant" for spec in derived_specs)
        has_chain_of_command_role = any(spec.key == "chain_of_command" for spec in derived_specs)
        lieutenant_weights = resolved_simulation_role_weights.get("lieutenant", {})
        lieutenant_swc_delta_by_key = _simulation_lieutenant_swc_delta_by_key(rows) if has_lieutenant_role else {}
        lieutenant_cheap_same_loadout_by_key = (
            _simulation_lieutenant_cheap_same_loadout_by_key(
                rows,
                cheap_points_max=_lieutenant_weight(
                    lieutenant_weights,
                    "cheap_non_lieutenant_points_max",
                    15.0,
                ),
            )
            if has_lieutenant_role
            else {}
        )
        lieutenant_same_wip_options_by_key = _simulation_lieutenant_same_wip_options_by_key(rows) if has_lieutenant_role else {}
        lieutenant_decoy_by_key = (
            _simulation_lieutenant_decoy_by_key(rows) if any(spec.key == "lieutenant_decoy" for spec in derived_specs) else {}
        )
        chain_of_command_identical_profile_by_key = (
            _simulation_chain_of_command_identical_profile_by_key(rows) if has_chain_of_command_role else {}
        )
        if include_zero_scores:
            scored_records_by_key = {
                (_unit_profile_join_key(record), str(record.get("simulation_role_key") or "")): record for record in records
            }
            ordered_records: list[dict[str, Any]] = []
            for row in rows:
                row_key = _unit_profile_join_key(row)
                for spec in specs:
                    if _simulation_role_uses_derived_score(spec):
                        ordered_records.append(
                            _derived_simulation_role_record(
                                row,
                                spec=spec,
                                role_weights=resolved_simulation_role_weights,
                                lieutenant_swc_delta_by_key=lieutenant_swc_delta_by_key,
                                lieutenant_cheap_same_loadout_by_key=lieutenant_cheap_same_loadout_by_key,
                                lieutenant_same_wip_options_by_key=lieutenant_same_wip_options_by_key,
                                lieutenant_decoy_by_key=lieutenant_decoy_by_key,
                                chain_of_command_identical_profile_by_key=chain_of_command_identical_profile_by_key,
                            )
                        )
                    else:
                        ordered_records.append(scored_records_by_key[(row_key, spec.key)])
            records = ordered_records
        else:
            for row in rows:
                for spec in derived_specs:
                    record = _derived_simulation_role_record(
                        row,
                        spec=spec,
                        role_weights=resolved_simulation_role_weights,
                        lieutenant_swc_delta_by_key=lieutenant_swc_delta_by_key,
                        lieutenant_cheap_same_loadout_by_key=lieutenant_cheap_same_loadout_by_key,
                        lieutenant_same_wip_options_by_key=lieutenant_same_wip_options_by_key,
                        lieutenant_decoy_by_key=lieutenant_decoy_by_key,
                        chain_of_command_identical_profile_by_key=chain_of_command_identical_profile_by_key,
                    )
                    if record.get("role_has_candidate"):
                        records.append(record)
    _apply_transformation_weighted_scores(records, rows)
    return [_ordered_simulation_score_record(record) for record in records]


_ROLE_MODULES = (
    _role_specs,
    _role_attachment,
    _role_common,
    _derived_roles,
    _support_roles,
)

for _module in _ROLE_MODULES:
    for _name in _module.__all__:
        globals()[_name] = getattr(_module, _name)

__all__ = list(
    dict.fromkeys(
        ["build_unit_role_score_records", "build_simulation_score_records"]
        + [name for module in _ROLE_MODULES for name in module.__all__]
    )
)

del _module, _name
