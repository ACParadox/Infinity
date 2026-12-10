from __future__ import annotations

import random
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from .all_weapon_analysis import (
    TargetSpec,
    _can_fireteam,
    _is_tag,
    _profile_against,
    _resolve_combatant,
    _success_value,
    default_all_weapon_analysis_dir,
)
from .firefight import (
    FighterProfile,
    RollResult,
    SideInput,
    WeaponProfile,
    classify_d20,
    resolve_face_to_face,
    save_groups_for_hit,
    save_success_value,
)
from .normalize import compact_json
from .parquet_io import write_parquet_atomic
from .weapon_analysis import range_mod_for_weapon, resolve_row_weapon, resolve_weapon_profile

FACE_TO_FACE_RANDOM_FILENAME = "face_to_face_simulation.parquet"
DEFAULT_RANDOM_FACE_TO_FACE_TRIALS = 500


@dataclass(frozen=True)
class RandomFaceToFaceSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


def default_face_to_face_output_dir(raw_dir: Path) -> Path:
    return default_all_weapon_analysis_dir(raw_dir)


def default_main_spec() -> TargetSpec:
    return TargetSpec("Main Firefly", "Fireflies Clandestine Demo Squad", "FIREFLY")


def default_random_target_specs() -> tuple[TargetSpec, ...]:
    return (
        TargetSpec("Fusilier", "Fennec Fusiliers", "FENNEC", "Combi Rifle"),
        TargetSpec("Firefly", "Fireflies Clandestine Demo Squad", "FIREFLY"),
        TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle"),
        TargetSpec("Squalos", "Squalos", "SQUALO", "Heavy Machine Gun"),
    )


def _clean_values(values: Sequence[str | None] | None) -> tuple[str, ...]:
    return tuple(str(value) for value in values or () if value not in (None, ""))


def _configured_value(values: Sequence[str], index: int) -> str | None:
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    if index < len(values):
        return values[index]
    return None


def target_specs_from_values(
    *,
    target_units: Sequence[str | None] | None = None,
    target_labels: Sequence[str | None] | None = None,
    target_options: Sequence[str | None] | None = None,
    target_weapons: Sequence[str | None] | None = None,
    target_sectorials: Sequence[str | None] | None = None,
) -> tuple[TargetSpec, ...] | None:
    units = _clean_values(target_units)
    labels = _clean_values(target_labels)
    options = _clean_values(target_options)
    weapons = _clean_values(target_weapons)
    sectorials = _clean_values(target_sectorials)

    if not any((units, labels, options, weapons, sectorials)):
        return None

    base_specs = (
        tuple(TargetSpec(label=unit, unit=unit) for unit in units)
        if units
        else default_random_target_specs()
    )
    return tuple(
        TargetSpec(
            label=_configured_value(labels, index) or spec.label,
            unit=_configured_value(units, index) or spec.unit,
            option=_configured_value(options, index) or spec.option,
            weapon=_configured_value(weapons, index) or spec.weapon,
            sectorial=_configured_value(sectorials, index) or spec.sectorial,
        )
        for index, spec in enumerate(base_specs)
    )


def _critical_values(success_value: int) -> set[int]:
    if success_value < 1:
        return set()
    if success_value <= 20:
        return {success_value}
    return {20, *range(1, min(success_value - 20, 20) + 1)}


def _discard_index_for_special_die(rolls: list[RollResult]) -> int:
    failures = [(index, roll.value) for index, roll in enumerate(rolls) if not roll.success]
    if failures:
        return min(failures, key=lambda item: item[1])[0]

    non_crit_hits = [
        (index, roll.value)
        for index, roll in enumerate(rolls)
        if roll.success and not roll.critical
    ]
    if non_crit_hits:
        return min(non_crit_hits, key=lambda item: item[1])[0]

    return min(enumerate(rolls), key=lambda item: item[1].value)[0]


def roll_and_keep(
    rng: random.Random,
    *,
    burst: int,
    special_dice: int,
    success_value: int,
) -> tuple[tuple[int, ...], tuple[RollResult, ...]]:
    raw_values = tuple(rng.randint(1, 20) for _ in range(max(0, burst + special_dice)))
    kept = [classify_d20(value, success_value) for value in raw_values]
    for _ in range(max(0, len(kept) - burst)):
        del kept[_discard_index_for_special_die(kept)]
    return raw_values, tuple(kept)


def _save_fails(rng: random.Random, success_value: int) -> bool:
    return rng.randint(1, 20) > success_value


def _wounds_for_hit(
    rng: random.Random,
    hit: RollResult,
    weapon: WeaponProfile,
    target: FighterProfile,
    *,
    max_bucket: int,
) -> int:
    wounds = 0
    for group in save_groups_for_hit(hit, weapon, target):
        save_sv = save_success_value(target, weapon, group.saving)
        for _ in range(group.count):
            if not group.continuous:
                if _save_fails(rng, save_sv):
                    wounds += group.wounds_per_failed_save
                continue
            while _save_fails(rng, save_sv) and wounds < max_bucket:
                wounds += group.wounds_per_failed_save
    return min(wounds, max_bucket)


def _wounds_for_hits(
    rng: random.Random,
    hits: tuple[RollResult, ...],
    weapon: WeaponProfile,
    target: FighterProfile,
    *,
    max_bucket: int,
) -> int:
    return min(
        sum(_wounds_for_hit(rng, hit, weapon, target, max_bucket=max_bucket) for hit in hits),
        max_bucket,
    )


def _best_range_context(weapon: WeaponProfile) -> tuple[int | None, int]:
    if weapon.is_direct_template:
        return 8, 0
    if not weapon.range_bands:
        return None, 0
    max_range, mod = max(weapon.range_bands, key=lambda band: (band[1], band[0]))
    return max_range, mod


def _fireteam_special_die(row: Mapping[str, Any], unit_profiles) -> int:
    return 0 if _is_tag(row) else int(_can_fireteam(row, unit_profiles))


def _scenario_side(
    *,
    name: str,
    profile: FighterProfile,
    weapon: WeaponProfile,
    burst: int,
    special_dice: int,
    success_value: int,
) -> SideInput:
    return SideInput(
        name=name,
        profile=profile,
        action_type="attack",
        burst=burst,
        special_dice=special_dice,
        success_value=success_value,
        weapon=weapon,
    )


def simulate_random_face_to_face_record(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    main_spec: TargetSpec | None = None,
    target_spec: TargetSpec | None = None,
    main_weapon: str | None = None,
    target_weapon: str | None = None,
    trials: int = DEFAULT_RANDOM_FACE_TO_FACE_TRIALS,
    seed: int = 42,
    max_bucket: int = 5,
) -> dict[str, Any]:
    if trials < 1:
        raise ValueError("trials must be at least 1")

    selected_main_spec = main_spec or default_main_spec()
    selected_main_weapon = main_weapon or selected_main_spec.weapon
    main_weapon_is_external = main_weapon is not None
    selected_target_spec = target_spec or default_random_target_specs()[0]
    selected_target_weapon = target_weapon or selected_target_spec.weapon
    main = _resolve_combatant(
        metadata,
        unit_profiles,
        replace(
            selected_main_spec,
            weapon=None if main_weapon_is_external else selected_main_spec.weapon,
        ),
    )
    target = _resolve_combatant(
        metadata,
        unit_profiles,
        replace(selected_target_spec, weapon=selected_target_weapon),
    )
    main_weapon_profile = (
        resolve_weapon_profile(metadata, selected_main_weapon)
        if main_weapon_is_external and selected_main_weapon
        else resolve_row_weapon(metadata, main.row, selected_main_weapon)
    )
    target_weapon_profile = resolve_row_weapon(metadata, target.row, selected_target_weapon)
    distance, main_range_mod = _best_range_context(main_weapon_profile)
    target_range_mod = range_mod_for_weapon(target_weapon_profile, distance) or 0
    active_success_value = _success_value(
        main,
        target,
        main_weapon_profile,
        main_range_mod,
        target_in_cover=True,
    )
    reactive_success_value = _success_value(
        target,
        main,
        target_weapon_profile,
        target_range_mod,
        target_in_cover=True,
    )
    active = _scenario_side(
        name=main.label,
        profile=_profile_against(
            main,
            target,
            target_weapon_profile,
            target_in_cover=True,
        ),
        weapon=main_weapon_profile,
        burst=main_weapon_profile.burst,
        special_dice=_fireteam_special_die(main.row, unit_profiles),
        success_value=active_success_value,
    )
    reactive = _scenario_side(
        name=target.label,
        profile=_profile_against(
            target,
            main,
            main_weapon_profile,
            target_in_cover=True,
        ),
        weapon=target_weapon_profile,
        burst=1,
        special_dice=_fireteam_special_die(target.row, unit_profiles),
        success_value=reactive_success_value,
    )
    rng = random.Random(seed)
    active_wounds = Counter()
    reactive_wounds = Counter()
    active_hits_count = 0
    reactive_hits_count = 0
    active_wins = 0
    reactive_wins = 0
    ties = 0
    neither_wounds = 0

    for _ in range(trials):
        _, active_rolls = roll_and_keep(
            rng,
            burst=active.burst,
            special_dice=active.special_dice,
            success_value=active.success_value,
        )
        _, reactive_rolls = roll_and_keep(
            rng,
            burst=reactive.burst,
            special_dice=reactive.special_dice,
            success_value=reactive.success_value,
        )
        active_hits, reactive_hits = resolve_face_to_face(active_rolls, reactive_rolls)
        if active_hits and not reactive_hits:
            active_wins += 1
        elif reactive_hits and not active_hits:
            reactive_wins += 1
        else:
            ties += 1
        if active_hits:
            active_hits_count += 1
        if reactive_hits:
            reactive_hits_count += 1
        wounds_by_active = _wounds_for_hits(
            rng,
            active_hits,
            main_weapon_profile,
            reactive.profile,
            max_bucket=max_bucket,
        )
        wounds_by_reactive = _wounds_for_hits(
            rng,
            reactive_hits,
            target_weapon_profile,
            active.profile,
            max_bucket=max_bucket,
        )
        active_wounds[wounds_by_active] += 1
        reactive_wounds[wounds_by_reactive] += 1
        if wounds_by_active == 0 and wounds_by_reactive == 0:
            neither_wounds += 1

    def probability(count: int) -> float:
        return count / trials if trials else 0.0

    def distribution(counter: Counter) -> dict[str, float]:
        return {
            str(bucket): probability(counter.get(bucket, 0))
            for bucket in range(max_bucket + 1)
        }

    active_wounds_total = sum(bucket * count for bucket, count in active_wounds.items())
    reactive_wounds_total = sum(bucket * count for bucket, count in reactive_wounds.items())

    return {
        "simulation_type": "random_face_to_face",
        "trials": trials,
        "seed": seed,
        "distance": distance,
        "main_label": main.label,
        "main_isc": str(main.row.get("isc")),
        "main_option": str(main.row.get("option_name")),
        "main_unit_option_name": str(main.row.get("unit_option_name")),
        "main_weapon": main_weapon_profile.display_name,
        "main_burst": active.burst,
        "main_special_dice": active.special_dice,
        "main_success_value": active.success_value,
        "main_critical_values_json": compact_json(sorted(_critical_values(active.success_value))),
        "target_label": target.label,
        "target_isc": str(target.row.get("isc")),
        "target_option": str(target.row.get("option_name")),
        "target_unit_option_name": str(target.row.get("unit_option_name")),
        "target_weapon": target_weapon_profile.display_name,
        "target_burst": reactive.burst,
        "target_special_dice": reactive.special_dice,
        "target_success_value": reactive.success_value,
        "target_critical_values_json": compact_json(
            sorted(_critical_values(reactive.success_value))
        ),
        "main_hit_probability": probability(active_hits_count),
        "target_hit_probability": probability(reactive_hits_count),
        "main_face_to_face_win_probability": probability(active_wins),
        "target_face_to_face_win_probability": probability(reactive_wins),
        "face_to_face_tie_probability": probability(ties),
        "main_expected_wounds": active_wounds_total / trials,
        "target_expected_wounds": reactive_wounds_total / trials,
        "main_wounds_per_order": active_wounds_total / trials,
        "target_wounds_per_order": reactive_wounds_total / trials,
        "main_failure_probability": probability(active_wounds.get(0, 0)),
        "target_failure_probability": probability(reactive_wounds.get(0, 0)),
        "neither_causes_wounds_probability": probability(neither_wounds),
        "main_wound_distribution_json": compact_json(distribution(active_wounds)),
        "target_wound_distribution_json": compact_json(distribution(reactive_wounds)),
        "max_bucket": max_bucket,
    }


def simulate_random_face_to_face_records(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    main_spec: TargetSpec | None = None,
    target_specs: Sequence[TargetSpec] | None = None,
    main_weapon: str | None = None,
    target_weapon: str | None = None,
    trials: int = DEFAULT_RANDOM_FACE_TO_FACE_TRIALS,
    seed: int = 42,
    max_bucket: int = 5,
) -> list[dict[str, Any]]:
    specs = tuple(target_specs or default_random_target_specs())
    if not specs:
        raise ValueError("at least one target must be configured")
    return [
        simulate_random_face_to_face_record(
            metadata,
            unit_profiles,
            main_spec=main_spec,
            target_spec=spec,
            main_weapon=main_weapon,
            target_weapon=target_weapon,
            trials=trials,
            seed=seed,
            max_bucket=max_bucket,
        )
        for spec in specs
    ]


def write_random_face_to_face_parquet(
    output_dir: Path,
    records: Mapping[str, Any] | Sequence[Mapping[str, Any]],
) -> RandomFaceToFaceSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / FACE_TO_FACE_RANDOM_FILENAME
    rows = [dict(records)] if isinstance(records, Mapping) else [dict(record) for record in records]
    write_parquet_atomic(path, pd.DataFrame(rows))
    return RandomFaceToFaceSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(rows),
        parquet_path=path,
    )


def simulate_random_face_to_face_to_output(
    metadata: Mapping[str, Any],
    unit_profiles,
    output_dir: Path,
    *,
    main_spec: TargetSpec | None = None,
    target_specs: Sequence[TargetSpec] | None = None,
    main_weapon: str | None = None,
    target_weapon: str | None = None,
    trials: int = DEFAULT_RANDOM_FACE_TO_FACE_TRIALS,
    seed: int = 42,
) -> RandomFaceToFaceSummary:
    records = simulate_random_face_to_face_records(
        metadata,
        unit_profiles,
        main_spec=main_spec,
        target_specs=target_specs,
        main_weapon=main_weapon,
        target_weapon=target_weapon,
        trials=trials,
        seed=seed,
    )
    return write_random_face_to_face_parquet(output_dir, records)
