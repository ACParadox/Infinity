from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import AtomicWriteError
from .parquet_io import (
    _excel_display_dataframe,
    _excel_sidecar_path,
    _excel_temp_path,
    _format_excel_worksheet,
    _replace_generated_output,
    write_parquet_atomic,
)

SMOKE_ORDER_WEIGHTS_FILENAME = "smoke_eclipse_order_weights.parquet"
SMOKE_ORDER_TARGET_RANGES = (8, 16, 24, 32)
SMOKE_ORDER_REQUIRED_SUCCESSES = 2
SMOKE_ORDER_MOVE_BEFORE_ATTACK_INCHES = 4
SMOKE_ORDER_MOVE_ONLY_INCHES = 8


@dataclass(frozen=True)
class SmokeWeaponSpec:
    key: str
    label: str
    attribute: str
    range_bands: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class SmokeOrderScenario:
    key: str
    label: str
    feature_type: str
    attribute_value: int = 11
    burst_bonus: int = 0
    special_dice: int = 0
    triangulated_fire: bool = False
    x_visor: bool = False
    note: str = ""


@dataclass(frozen=True)
class SmokeOrderWeightSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    excel_path: Path | None = None
    detail_row_count: int = 0
    errors: tuple[str, ...] = ()


SMOKE_WEAPON_SPECS: tuple[SmokeWeaponSpec, ...] = (
    SmokeWeaponSpec(
        key="eclipse_grenades",
        label="Eclipse Grenades",
        attribute="PH",
        range_bands=((8, 0), (16, -3)),
    ),
    SmokeWeaponSpec(
        key="disco_baller",
        label="Disco Baller",
        attribute="BS",
        range_bands=((8, 0), (16, 3), (24, -3), (48, -6)),
    ),
    SmokeWeaponSpec(
        key="smoke_grenades",
        label="Smoke Grenades",
        attribute="PH",
        range_bands=((8, 0), (16, -3)),
    ),
    SmokeWeaponSpec(
        key="smoke_grenade_launcher",
        label="Smoke Grenade Launcher",
        attribute="BS",
        range_bands=((24, 0), (32, -3), (48, -6)),
    ),
)


SMOKE_ORDER_SCENARIOS: tuple[SmokeOrderScenario, ...] = (
    SmokeOrderScenario(
        key="baseline_bs_ph_11",
        label="Baseline BS/PH 11",
        feature_type="baseline",
        attribute_value=11,
        note="Baseline roll attribute for all weapons.",
    ),
    SmokeOrderScenario(
        key="bs_ph_12",
        label="BS/PH 12",
        feature_type="attribute",
        attribute_value=12,
    ),
    SmokeOrderScenario(
        key="bs_ph_13",
        label="BS/PH 13",
        feature_type="attribute",
        attribute_value=13,
    ),
    SmokeOrderScenario(
        key="bs_ph_14",
        label="BS/PH 14",
        feature_type="attribute",
        attribute_value=14,
    ),
    SmokeOrderScenario(
        key="bs_ph_15",
        label="BS/PH 15",
        feature_type="attribute",
        attribute_value=15,
    ),
    SmokeOrderScenario(
        key="bs_attack_plus_1b",
        label="BS Attack +1B",
        feature_type="skill",
        burst_bonus=1,
    ),
    SmokeOrderScenario(
        key="plus_1sd_or_fireteam",
        label="BS Attack +1SD / Fireteam access",
        feature_type="skill_or_fireteam",
        special_dice=1,
        note="First Special Die; use for either BS Attack +1SD or Fireteam access.",
    ),
    SmokeOrderScenario(
        key="plus_2sd_bs_attack_and_fireteam",
        label="BS Attack +1SD + Fireteam access (+2SD)",
        feature_type="combined_skill_fireteam",
        special_dice=2,
        note="Combined case when both BS Attack +1SD and Fireteam access apply.",
    ),
    SmokeOrderScenario(
        key="triangulated_fire",
        label="Triangulated Fire",
        feature_type="skill",
        triangulated_fire=True,
        note="Long Skill: cannot move before the shot and ignores range penalties and bonuses.",
    ),
    SmokeOrderScenario(
        key="x_visor",
        label="X-Visor",
        feature_type="equipment",
        x_visor=True,
        note="For this smoke-order model, negative range MODs are treated as 0.",
    ),
)


def _range_mod_for_distance(
    weapon: SmokeWeaponSpec,
    distance_inches: float,
) -> int | None:
    for max_range, mod in sorted(weapon.range_bands):
        if distance_inches <= max_range:
            return mod
    return None


def _effective_range_mod(
    weapon: SmokeWeaponSpec,
    distance_inches: float,
    scenario: SmokeOrderScenario,
) -> tuple[int | None, int | None]:
    base_mod = _range_mod_for_distance(weapon, distance_inches)
    if base_mod is None:
        return None, None
    if scenario.triangulated_fire:
        return base_mod, 0
    if scenario.x_visor and base_mod < 0:
        return base_mod, 0
    return base_mod, base_mod


def _success_probability(target_number: int) -> float:
    return max(0.0, min(20.0, float(target_number))) / 20.0


def _success_distribution(
    success_probability: float,
    *,
    burst: int,
    special_dice: int,
) -> dict[int, float]:
    kept_success_cap = max(1, burst)
    rolled_dice = max(1, burst + special_dice)
    distribution: dict[int, float] = {}
    for successes in range(rolled_dice + 1):
        probability = (
            math.comb(rolled_dice, successes)
            * success_probability**successes
            * (1.0 - success_probability) ** (rolled_dice - successes)
        )
        kept_successes = min(successes, kept_success_cap)
        distribution[kept_successes] = distribution.get(kept_successes, 0.0) + probability
    return distribution


def _expected_orders_for_successes(
    success_distribution: Mapping[int, float],
    *,
    required_successes: int = SMOKE_ORDER_REQUIRED_SUCCESSES,
) -> float:
    p_zero = float(success_distribution.get(0, 0.0))
    if p_zero >= 1.0:
        return math.inf
    expected_by_remaining = [0.0 for _ in range(required_successes + 1)]
    for remaining in range(1, required_successes + 1):
        numerator = 1.0
        for successes, probability in success_distribution.items():
            if successes <= 0 or probability <= 0.0:
                continue
            next_remaining = max(0, remaining - successes)
            numerator += float(probability) * expected_by_remaining[next_remaining]
        expected_by_remaining[remaining] = numerator / (1.0 - p_zero)
    return expected_by_remaining[required_successes]


def _best_order_plan(
    weapon: SmokeWeaponSpec,
    scenario: SmokeOrderScenario,
    *,
    target_range_inches: int,
) -> dict[str, Any]:
    best: dict[str, Any] | None = None
    can_move_before_attack = not scenario.triangulated_fire
    pre_attack_move = SMOKE_ORDER_MOVE_BEFORE_ATTACK_INCHES if can_move_before_attack else 0
    max_move_orders = math.ceil(max(0, target_range_inches) / SMOKE_ORDER_MOVE_ONLY_INCHES) + 1
    for move_orders in range(max_move_orders + 1):
        attack_distance = max(
            0.0,
            float(target_range_inches)
            - move_orders * SMOKE_ORDER_MOVE_ONLY_INCHES
            - pre_attack_move,
        )
        base_range_mod, effective_range_mod = _effective_range_mod(
            weapon,
            attack_distance,
            scenario,
        )
        if effective_range_mod is None:
            continue
        target_number = scenario.attribute_value + effective_range_mod
        success_probability = _success_probability(target_number)
        burst = 1 + scenario.burst_bonus
        success_distribution = _success_distribution(
            success_probability,
            burst=burst,
            special_dice=scenario.special_dice,
        )
        attack_orders = _expected_orders_for_successes(success_distribution)
        if math.isinf(attack_orders):
            continue
        total_orders = float(move_orders) + attack_orders
        plan = {
            "move_orders_before_attacks": move_orders,
            "move_inches_before_attacks": move_orders * SMOKE_ORDER_MOVE_ONLY_INCHES,
            "move_inches_in_attack_order": pre_attack_move,
            "attack_distance_inches": attack_distance,
            "base_range_mod": base_range_mod,
            "effective_range_mod": effective_range_mod,
            "target_number": max(0, min(20, target_number)),
            "success_probability": success_probability,
            "burst": burst,
            "special_dice": scenario.special_dice,
            "expected_attack_orders": attack_orders,
            "expected_total_orders": total_orders,
        }
        if best is None or total_orders < float(best["expected_total_orders"]):
            best = plan
    if best is None:
        return {
            "move_orders_before_attacks": None,
            "move_inches_before_attacks": None,
            "move_inches_in_attack_order": pre_attack_move,
            "attack_distance_inches": None,
            "base_range_mod": None,
            "effective_range_mod": None,
            "target_number": None,
            "success_probability": 0.0,
            "burst": 1 + scenario.burst_bonus,
            "special_dice": scenario.special_dice,
            "expected_attack_orders": math.inf,
            "expected_total_orders": math.inf,
        }
    return best


def build_smoke_order_detail_records(
    *,
    weapons: Sequence[SmokeWeaponSpec] = SMOKE_WEAPON_SPECS,
    scenarios: Sequence[SmokeOrderScenario] = SMOKE_ORDER_SCENARIOS,
    target_ranges: Sequence[int] = SMOKE_ORDER_TARGET_RANGES,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for scenario in scenarios:
        for weapon in weapons:
            for target_range in target_ranges:
                plan = _best_order_plan(
                    weapon,
                    scenario,
                    target_range_inches=int(target_range),
                )
                expected_orders = float(plan["expected_total_orders"])
                records.append(
                    {
                        "scenario_key": scenario.key,
                        "scenario": scenario.label,
                        "feature_type": scenario.feature_type,
                        "weapon_key": weapon.key,
                        "weapon": weapon.label,
                        "attribute": weapon.attribute,
                        "attribute_value": scenario.attribute_value,
                        "target_range_inches": int(target_range),
                        "required_successes": SMOKE_ORDER_REQUIRED_SUCCESSES,
                        "burst_bonus": scenario.burst_bonus,
                        "burst": plan["burst"],
                        "special_dice": scenario.special_dice,
                        "triangulated_fire": scenario.triangulated_fire,
                        "x_visor": scenario.x_visor,
                        "move_orders_before_attacks": plan["move_orders_before_attacks"],
                        "move_inches_before_attacks": plan["move_inches_before_attacks"],
                        "move_inches_in_attack_order": plan["move_inches_in_attack_order"],
                        "attack_distance_inches": plan["attack_distance_inches"],
                        "base_range_mod": plan["base_range_mod"],
                        "effective_range_mod": plan["effective_range_mod"],
                        "target_number": plan["target_number"],
                        "success_probability": plan["success_probability"],
                        "expected_attack_orders": plan["expected_attack_orders"],
                        "expected_total_orders": expected_orders,
                        "scenario_note": scenario.note,
                    }
                )
    return records


def _mean_expected_orders(records: Sequence[Mapping[str, Any]]) -> float:
    values = [
        float(record["expected_total_orders"])
        for record in records
        if not math.isinf(float(record["expected_total_orders"]))
    ]
    if not values:
        return math.inf
    return sum(values) / len(values)


def _sum_expected_orders(records: Sequence[Mapping[str, Any]]) -> float:
    total = 0.0
    for record in records:
        expected_orders = float(record["expected_total_orders"])
        if math.isinf(expected_orders):
            return math.inf
        total += expected_orders
    return total


def _minimum_attack_orders_for_records(records: Sequence[Mapping[str, Any]]) -> int:
    total = 0
    for record in records:
        required_successes = int(record["required_successes"])
        burst = max(1, int(record["burst"]))
        total += math.ceil(required_successes / burst)
    return total


def build_smoke_order_weapon_summary_records(
    detail_records: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[Mapping[str, Any]]] = {}
    for record in detail_records:
        key = (str(record["scenario_key"]), str(record["weapon_key"]))
        grouped.setdefault(key, []).append(record)

    summary: list[dict[str, Any]] = []
    for (scenario_key, weapon_key), records in grouped.items():
        sorted_records = sorted(records, key=lambda item: int(item["target_range_inches"]))
        first = sorted_records[0]
        total_orders = _sum_expected_orders(sorted_records)
        summary.append(
            {
                "scenario_key": scenario_key,
                "scenario": first["scenario"],
                "feature_type": first["feature_type"],
                "weapon_key": weapon_key,
                "weapon": first["weapon"],
                "attribute": first["attribute"],
                "attribute_value": first["attribute_value"],
                "target_ranges_inches": ", ".join(
                    str(record["target_range_inches"]) for record in sorted_records
                ),
                "placements_per_range": SMOKE_ORDER_REQUIRED_SUCCESSES,
                "total_required_placements": SMOKE_ORDER_REQUIRED_SUCCESSES * len(sorted_records),
                "minimum_attack_orders_for_full_scenario": _minimum_attack_orders_for_records(
                    sorted_records
                ),
                "burst_bonus": first["burst_bonus"],
                "burst": first["burst"],
                "special_dice": first["special_dice"],
                "triangulated_fire": first["triangulated_fire"],
                "x_visor": first["x_visor"],
                "expected_orders_for_full_scenario": total_orders,
                "mean_expected_orders_per_range": (
                    total_orders / len(sorted_records)
                    if sorted_records and not math.isinf(total_orders)
                    else math.inf
                ),
                "scenario_note": first["scenario_note"],
            }
        )
    return sorted(summary, key=lambda item: (str(item["scenario_key"]), str(item["weapon_key"])))


def build_smoke_order_summary_records(
    detail_records: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    weapon_summary_records = build_smoke_order_weapon_summary_records(detail_records)
    by_scenario: dict[str, list[Mapping[str, Any]]] = {}
    for record in weapon_summary_records:
        by_scenario.setdefault(str(record["scenario_key"]), []).append(record)

    baseline_records = by_scenario["baseline_bs_ph_11"]
    baseline_mean = _mean_expected_orders(
        [
            {"expected_total_orders": record["expected_orders_for_full_scenario"]}
            for record in baseline_records
        ]
    )
    scenario_means = {
        key: _mean_expected_orders(
            [
                {"expected_total_orders": record["expected_orders_for_full_scenario"]}
                for record in records
            ]
        )
        for key, records in by_scenario.items()
    }
    best_mean = min(scenario_means.values())
    normalizer = baseline_mean - best_mean
    if normalizer <= 0.0:
        normalizer = 1.0

    summary: list[dict[str, Any]] = []
    scenario_by_key = {scenario.key: scenario for scenario in SMOKE_ORDER_SCENARIOS}
    for scenario_key in by_scenario:
        scenario = scenario_by_key[scenario_key]
        mean_orders = scenario_means[scenario_key]
        order_savings = baseline_mean - mean_orders
        weight = max(0.0, min(10.0, 10.0 * order_savings / normalizer))
        summary.append(
            {
                "feature_key": scenario.key,
                "feature": scenario.label,
                "feature_type": scenario.feature_type,
                "attribute_value": scenario.attribute_value,
                "burst_bonus": scenario.burst_bonus,
                "special_dice": scenario.special_dice,
                "triangulated_fire": scenario.triangulated_fire,
                "x_visor": scenario.x_visor,
                "placements_per_range": SMOKE_ORDER_REQUIRED_SUCCESSES,
                "target_ranges_inches": ", ".join(str(value) for value in SMOKE_ORDER_TARGET_RANGES),
                "total_required_placements": (
                    SMOKE_ORDER_REQUIRED_SUCCESSES * len(SMOKE_ORDER_TARGET_RANGES)
                ),
                "mean_expected_orders_for_full_scenario": mean_orders,
                "baseline_mean_expected_orders_for_full_scenario": baseline_mean,
                "best_mean_expected_orders_for_full_scenario": best_mean,
                "order_savings_vs_baseline": order_savings,
                "additive_weight_0_to_10": weight,
                "standalone_score_0_to_10": weight,
                "score_usage_note": (
                    "Use one attribute row plus applicable skill/equipment rows, then clamp the sum to 10."
                ),
                "scenario_note": scenario.note,
            }
        )
    return summary


def build_smoke_order_assumption_records() -> list[dict[str, Any]]:
    return [
        {
            "assumption": "Scenario",
            "value": (
                "Expected order cost to place two valid smoke/eclipse effects at each listed range, "
                "for eight total placements across the four-range scenario."
            ),
        },
        {
            "assumption": "Minimum attack orders",
            "value": (
                "Each B1 shot can place at most one effect, so non-Burst scenarios need at least "
                "eight attack orders; +1B can place two effects in one order at a range, so its "
                "minimum is four attack orders."
            ),
        },
        {
            "assumption": "Ranges",
            "value": ", ".join(f'{value}"' for value in SMOKE_ORDER_TARGET_RANGES),
        },
        {
            "assumption": "Move before attack",
            "value": f'{SMOKE_ORDER_MOVE_BEFORE_ATTACK_INCHES}" is credited inside a non-Triangulated attack order.',
        },
        {
            "assumption": "Move-only order",
            "value": f'{SMOKE_ORDER_MOVE_ONLY_INCHES}" can be spent before attacking when it lowers expected total orders.',
        },
        {
            "assumption": "Triangulated Fire",
            "value": (
                "Long Skill: no move before the attack, no positive or negative range MODs, "
                "but weapon maximum range still applies."
            ),
        },
        {
            "assumption": "X-Visor",
            "value": "Negative range MODs are treated as 0 for this smoke/eclipse order-cost model.",
        },
        {
            "assumption": "Special Dice",
            "value": (
                "Special Dice roll extra dice but keep successes up to the weapon's Burst; "
                "+1B can score two placements in one order."
            ),
        },
        {
            "assumption": "Normalization",
            "value": (
                "Feature weights use mean order savings versus BS/PH 11 baseline, "
                "normalized so the best tested variable is 10."
            ),
        },
    ]


def _write_smoke_order_excel(
    path: Path,
    *,
    feature_records: Sequence[Mapping[str, Any]],
    summary_records: Sequence[Mapping[str, Any]],
    detail_records: Sequence[Mapping[str, Any]],
    assumption_records: Sequence[Mapping[str, Any]],
) -> None:
    import pandas as pd

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = _excel_temp_path(path)
    try:
        with pd.ExcelWriter(temp_path, engine="openpyxl") as writer:
            for sheet_name, records in (
                ("Feature Weights", feature_records),
                ("Scenario Summary", summary_records),
                ("Range Detail", detail_records),
                ("Assumptions", assumption_records),
            ):
                df = pd.DataFrame(list(records))
                _excel_display_dataframe(df).to_excel(writer, sheet_name=sheet_name, index=False)
                _format_excel_worksheet(writer.book[sheet_name])
        _replace_generated_output(temp_path, path)
    except Exception as exc:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise AtomicWriteError(f"failed to write smoke/eclipse order workbook for {path}: {exc}") from exc


def build_smoke_order_weights_to_output(output_dir: Path) -> SmokeOrderWeightSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    parquet_path = output_dir / SMOKE_ORDER_WEIGHTS_FILENAME
    excel_path = _excel_sidecar_path(parquet_path)
    detail_records = build_smoke_order_detail_records()
    weapon_summary_records = build_smoke_order_weapon_summary_records(detail_records)
    feature_records = build_smoke_order_summary_records(detail_records)
    assumption_records = build_smoke_order_assumption_records()
    try:
        write_parquet_atomic(parquet_path, pd.DataFrame(feature_records), write_excel=False)
        _write_smoke_order_excel(
            excel_path,
            feature_records=feature_records,
            summary_records=weapon_summary_records,
            detail_records=detail_records,
            assumption_records=assumption_records,
        )
    except Exception as exc:
        return SmokeOrderWeightSummary(
            ok=False,
            output_dir=output_dir,
            row_count=0,
            errors=(str(exc),),
        )
    return SmokeOrderWeightSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(feature_records),
        parquet_path=parquet_path,
        excel_path=excel_path,
        detail_row_count=len(detail_records),
    )
