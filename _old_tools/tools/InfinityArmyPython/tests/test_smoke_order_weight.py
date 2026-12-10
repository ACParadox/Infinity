from __future__ import annotations

import pytest

from infinity_army_tools_python import smoke_order_weight as sow


def _detail_by(
    records,
    *,
    scenario_key: str,
    weapon_key: str,
    target_range: int,
):
    for record in records:
        if (
            record["scenario_key"] == scenario_key
            and record["weapon_key"] == weapon_key
            and record["target_range_inches"] == target_range
        ):
            return record
    raise AssertionError((scenario_key, weapon_key, target_range))


def test_expected_order_math_distinguishes_burst_and_special_dice() -> None:
    burst_one = sow._success_distribution(0.5, burst=1, special_dice=0)
    burst_two = sow._success_distribution(0.5, burst=2, special_dice=0)
    special_die = sow._success_distribution(0.5, burst=1, special_dice=1)

    assert sow._expected_orders_for_successes(burst_one) == pytest.approx(4.0)
    assert sow._expected_orders_for_successes(special_die) == pytest.approx(2.0 / 0.75)
    assert sow._expected_orders_for_successes(burst_two) == pytest.approx(20.0 / 9.0)


def test_weapon_scenario_summary_requires_two_placements_at_each_range() -> None:
    detail = sow.build_smoke_order_detail_records()
    weapon_summary = sow.build_smoke_order_weapon_summary_records(detail)
    by_key = {
        (record["scenario_key"], record["weapon_key"]): record
        for record in weapon_summary
    }

    baseline = by_key[("baseline_bs_ph_11", "smoke_grenade_launcher")]
    plus_1b = by_key[("bs_attack_plus_1b", "smoke_grenade_launcher")]
    plus_1sd = by_key[("plus_1sd_or_fireteam", "smoke_grenade_launcher")]

    assert baseline["total_required_placements"] == 8
    assert baseline["minimum_attack_orders_for_full_scenario"] == 8
    assert baseline["expected_orders_for_full_scenario"] >= 8
    assert plus_1sd["minimum_attack_orders_for_full_scenario"] == 8
    assert plus_1sd["expected_orders_for_full_scenario"] >= 8
    assert plus_1b["minimum_attack_orders_for_full_scenario"] == 4
    assert plus_1b["expected_orders_for_full_scenario"] >= 4


def test_feature_weights_use_full_scenario_order_costs() -> None:
    detail = sow.build_smoke_order_detail_records()
    weapon_summary = sow.build_smoke_order_weapon_summary_records(detail)
    feature_summary = {
        record["feature_key"]: record
        for record in sow.build_smoke_order_summary_records(detail)
    }
    baseline_weapon_rows = [
        record
        for record in weapon_summary
        if record["scenario_key"] == "baseline_bs_ph_11"
    ]
    expected_baseline_mean = sum(
        float(record["expected_orders_for_full_scenario"])
        for record in baseline_weapon_rows
    ) / len(baseline_weapon_rows)

    assert feature_summary["baseline_bs_ph_11"]["total_required_placements"] == 8
    assert feature_summary["baseline_bs_ph_11"][
        "mean_expected_orders_for_full_scenario"
    ] == pytest.approx(expected_baseline_mean)


def test_smoke_grenades_buy_move_orders_when_it_beats_throwing_at_bad_range() -> None:
    records = sow.build_smoke_order_detail_records()
    baseline = _detail_by(
        records,
        scenario_key="baseline_bs_ph_11",
        weapon_key="smoke_grenades",
        target_range=24,
    )
    x_visor = _detail_by(
        records,
        scenario_key="x_visor",
        weapon_key="smoke_grenades",
        target_range=24,
    )

    assert baseline["move_orders_before_attacks"] == 2
    assert baseline["attack_distance_inches"] == pytest.approx(4.0)
    assert baseline["effective_range_mod"] == 0
    assert x_visor["move_orders_before_attacks"] == 1
    assert x_visor["attack_distance_inches"] == pytest.approx(12.0)
    assert x_visor["base_range_mod"] == -3
    assert x_visor["effective_range_mod"] == 0
    assert x_visor["expected_total_orders"] < baseline["expected_total_orders"]


def test_triangulated_fire_ignores_positive_mod_and_cannot_move_before_attack() -> None:
    records = sow.build_smoke_order_detail_records()
    baseline = _detail_by(
        records,
        scenario_key="baseline_bs_ph_11",
        weapon_key="disco_baller",
        target_range=16,
    )
    triangulated = _detail_by(
        records,
        scenario_key="triangulated_fire",
        weapon_key="disco_baller",
        target_range=16,
    )

    assert baseline["move_inches_in_attack_order"] == 4
    assert baseline["attack_distance_inches"] == pytest.approx(12.0)
    assert baseline["effective_range_mod"] == 3
    assert triangulated["move_inches_in_attack_order"] == 0
    assert triangulated["attack_distance_inches"] == pytest.approx(16.0)
    assert triangulated["base_range_mod"] == 3
    assert triangulated["effective_range_mod"] == 0
    assert triangulated["expected_total_orders"] > baseline["expected_total_orders"]


def test_smoke_order_feature_weights_are_normalized_and_additive_ready() -> None:
    detail = sow.build_smoke_order_detail_records()
    summary = {
        record["feature_key"]: record
        for record in sow.build_smoke_order_summary_records(detail)
    }

    assert summary["baseline_bs_ph_11"]["additive_weight_0_to_10"] == pytest.approx(0.0)
    assert summary["plus_2sd_bs_attack_and_fireteam"]["additive_weight_0_to_10"] >= summary[
        "plus_1sd_or_fireteam"
    ]["additive_weight_0_to_10"]
    assert summary["bs_ph_15"]["additive_weight_0_to_10"] > summary["bs_ph_12"][
        "additive_weight_0_to_10"
    ]
    assert max(record["additive_weight_0_to_10"] for record in summary.values()) == pytest.approx(10.0)


def test_smoke_order_output_writes_formatted_excel(tmp_path) -> None:
    openpyxl = pytest.importorskip("openpyxl")

    summary = sow.build_smoke_order_weights_to_output(tmp_path)

    assert summary.ok
    assert summary.row_count == len(sow.SMOKE_ORDER_SCENARIOS)
    assert summary.detail_row_count == (
        len(sow.SMOKE_ORDER_SCENARIOS)
        * len(sow.SMOKE_WEAPON_SPECS)
        * len(sow.SMOKE_ORDER_TARGET_RANGES)
    )
    assert summary.parquet_path is not None
    assert summary.parquet_path.exists()
    assert summary.excel_path is not None
    assert summary.excel_path.exists()

    workbook = openpyxl.load_workbook(summary.excel_path)
    assert workbook.sheetnames == [
        "Feature Weights",
        "Scenario Summary",
        "Range Detail",
        "Assumptions",
    ]
    worksheet = workbook["Feature Weights"]
    assert worksheet.freeze_panes == "A2"
    assert worksheet.auto_filter.ref == worksheet.dimensions
    assert worksheet["A1"].font.bold is True
    assert worksheet["A1"].fill.fgColor.rgb in {"00D9D9D9", "FFD9D9D9"}
