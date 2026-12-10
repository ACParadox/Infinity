from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from infinity_army_tools_python import cli
from infinity_army_tools_python.cli import app
from infinity_army_tools_python.models import (
    AllWeaponScoresBuildSummary,
    BuildParquetSummary,
    CostAnalysisBuildSummary,
    CostAnalysisOptions,
    FirefightBuildSummary,
    FireteamScoreBuildSummary,
    RandomFaceToFaceBuildSummary,
    RefreshSummary,
    SimulationScoresBuildSummary,
    Target,
    UnitWeaponBandScoresBuildSummary,
    UpdateSummary,
    ValidationSummary,
)


def test_cli_help() -> None:
    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Infinity Army N5" in result.output


def write_config(
    path: Path,
    *,
    output_dir: str,
    parquet_output_dir: str = "parquet-units",
    weapon_scoring_weights: dict[str, float] | None = None,
    scoring_weights_path: str | None = None,
    fireteam_score_weights: dict[str, float] | None = None,
    fireteam_quality_weights: dict[str, float] | None = None,
    fireteam_score_weights_path: str | None = None,
    cost_feature_merge_groups: list[list[str]] | None = None,
    cost_bloat_zero_feature_patterns: list[str] | None = None,
    cost_bloat_half_feature_patterns: list[str] | None = None,
    known_swc_exceptions: list[str] | None = None,
) -> None:
    payload = {
        "api_base_url": "https://api.example.test",
        "json_output_dir": output_dir,
        "parquet_output_dir": parquet_output_dir,
    }
    if weapon_scoring_weights is not None:
        payload["weapon_scoring_weights"] = weapon_scoring_weights
    if scoring_weights_path is not None:
        payload["scoring_weights_path"] = scoring_weights_path
    if fireteam_score_weights is not None:
        payload["fireteam_score_weights"] = fireteam_score_weights
    if fireteam_quality_weights is not None:
        payload["fireteam_quality_weights"] = fireteam_quality_weights
    if fireteam_score_weights_path is not None:
        payload["fireteam_score_weights_path"] = fireteam_score_weights_path
    if cost_feature_merge_groups is not None:
        payload["cost_feature_merge_groups"] = cost_feature_merge_groups
    if cost_bloat_zero_feature_patterns is not None:
        payload["cost_bloat_zero_feature_patterns"] = cost_bloat_zero_feature_patterns
    if cost_bloat_half_feature_patterns is not None:
        payload["cost_bloat_half_feature_patterns"] = cost_bloat_half_feature_patterns
    if known_swc_exceptions is not None:
        payload["known_swc_exceptions"] = known_swc_exceptions
    path.write_text(json.dumps(payload), encoding="utf-8")


def write_scoring_weights_config(path: Path) -> None:
    path.write_text(
        json.dumps(
            {
                "all_weapon_scores": {
                    "orders": 2,
                    "max_bucket": 4,
                    "exact_combination_budget": 25,
                    "partial_cover_probability": 0.7,
                    "scoring_weights": {
                        "wounds_per_order": 2.25,
                        "range_band_8": 0.42,
                        "range_band_96": 2.0,
                    },
                    "use_category_stat_blocks": True,
                    "write_raw_analysis": True,
                },
                "targets": [
                    {
                        "id": "reference_target",
                        "label": "Reference target",
                        "weapon": "Combi Rifle",
                        "stat_block": {
                            "label": "Reference target",
                            "bs": 12,
                            "cc": 14,
                            "arm": 1,
                            "bts": 3,
                            "ph": 11,
                            "wounds": 1,
                        },
                    }
                ],
                "simulation_scores": {
                    "orders": 5,
                    "max_bucket": 7,
                    "exact_combination_budget": 64,
                    "partial_cover_probability": 0.6,
                    "role_weights": {
                        "long_range_gunfighter": {
                            "wounds_per_order": 3.25,
                        }
                    },
                },
                "weapon_categories": [
                    {
                        "key": "premium",
                        "label": "Premium weapons",
                        "name": ["Spitfire"],
                        "stat_block": {
                            "label": "Premium test shooter",
                            "bs": 14,
                            "cc": 18,
                            "arm": 3,
                            "bts": 3,
                            "ph": 12,
                            "wounds": 2,
                            "type": "HI",
                            "can_fireteam": True,
                        },
                    }
                ],
                "weapon_scoring_weights": {
                    "non_lethal": 0.37,
                    "disposable_1": -0.91,
                },
            }
        ),
        encoding="utf-8",
    )


def test_update_command_uses_json_config_for_api_and_output_dir(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_update_raw_data(options):
        captured["options"] = options
        return UpdateSummary(
            ok=True,
            metadata_path=options.raw_dir / "metadata_n5.json",
            target_count=0,
            updated_count=0,
            dry_run=options.dry_run,
        )

    monkeypatch.setattr(cli, "update_raw_data", fake_update_raw_data)

    result = CliRunner().invoke(app, ["update", "--config", str(config_path), "--dry-run"])

    assert result.exit_code == 0
    assert captured["options"].api_base_url == "https://api.example.test"
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()


def test_update_command_output_dir_overrides_json_config(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    explicit_dir = tmp_path / "explicit-json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_update_raw_data(options):
        captured["options"] = options
        return UpdateSummary(
            ok=True,
            metadata_path=options.raw_dir / "metadata_n5.json",
            target_count=0,
            updated_count=0,
        )

    monkeypatch.setattr(cli, "update_raw_data", fake_update_raw_data)

    result = CliRunner().invoke(
        app,
        ["update", "--config", str(config_path), "--output-dir", str(explicit_dir)],
    )

    assert result.exit_code == 0
    assert captured["options"].raw_dir == explicit_dir


def test_update_metadata_command_uses_config(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_update_metadata_only(options):
        captured["options"] = options
        return UpdateSummary(
            ok=True,
            metadata_path=options.raw_dir / "metadata_n5.json",
            target_count=0,
            updated_count=1,
        )

    monkeypatch.setattr(cli, "update_metadata_only", fake_update_metadata_only)

    result = CliRunner().invoke(app, ["update-metadata", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].api_base_url == "https://api.example.test"


def test_update_units_command_reports_failed_summary(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")

    def fake_update_units_only(options):
        del options
        return UpdateSummary(
            ok=False,
            metadata_path=tmp_path / "raw-json" / "metadata_n5.json",
            target_count=1,
            updated_count=0,
            failed=(),
        )

    monkeypatch.setattr(cli, "update_units_only", fake_update_units_only)

    result = CliRunner().invoke(app, ["update-units", "--config", str(config_path)])

    assert result.exit_code == 1
    assert "Targets: 1" in result.output


def test_validate_command_prints_warnings_and_errors(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_validate_raw_data(options):
        captured["options"] = options
        return ValidationSummary(
            ok=False,
            checked_count=2,
            errors=("bad unit",),
            warnings=("soft warning",),
        )

    monkeypatch.setattr(cli, "validate_raw_data", fake_validate_raw_data)

    result = CliRunner().invoke(app, ["validate", "--config", str(config_path), "--verbose"])

    assert result.exit_code == 1
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert "Checked files: 2" in result.output
    assert "Warning: soft warning" in result.output
    assert "bad unit" in result.output


def test_list_targets_command_uses_fallback_when_metadata_load_fails(monkeypatch) -> None:
    def fake_load_metadata_and_targets(*args, **kwargs):
        del args, kwargs
        raise ValueError("missing metadata")

    monkeypatch.setattr(cli, "load_metadata_and_targets", fake_load_metadata_and_targets)
    monkeypatch.setattr(
        cli,
        "fallback_targets",
        lambda: [Target(id=101, name="PanOceania", parent_id=101, source="fallback")],
    )

    result = CliRunner().invoke(app, ["list-targets"])

    assert result.exit_code == 0
    assert "PanOceania" in result.output
    assert "fallback" in result.output


def test_build_parquet_command_uses_configured_parquet_output_dir(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_build_parquet(options):
        captured["options"] = options
        return BuildParquetSummary(
            ok=False,
            table_row_counts={"units": 2},
            output_dir=options.parquet_dir,
            errors=("missing file",),
            dry_run=options.dry_run,
        )

    monkeypatch.setattr(cli, "build_parquet", fake_build_parquet)

    result = CliRunner().invoke(app, ["build-parquet", "--config", str(config_path)])

    assert result.exit_code == 1
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert "units: 2" in result.output
    assert "missing file" in result.output


def test_build_parquet_command_uses_configured_known_swc_exceptions(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        output_dir="raw-json",
        known_swc_exceptions=["KUSANAGI, Lieutenant"],
    )
    captured = {}

    def fake_build_parquet(options):
        captured["options"] = options
        return BuildParquetSummary(
            ok=True,
            table_row_counts={"unit_profiles": 2},
            output_dir=options.parquet_dir,
        )

    monkeypatch.setattr(cli, "build_parquet", fake_build_parquet)

    result = CliRunner().invoke(app, ["build-parquet", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].known_swc_exceptions["over_but_fair"] == (
        "KUSANAGI, Lieutenant",
    )


def test_build_parquet_command_output_dir_overrides_config(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    explicit_parquet_dir = tmp_path / "explicit-parquet"
    captured = {}

    def fake_build_parquet(options):
        captured["options"] = options
        return BuildParquetSummary(
            ok=True,
            table_row_counts={"units": 2},
            output_dir=options.parquet_dir,
        )

    monkeypatch.setattr(cli, "build_parquet", fake_build_parquet)

    result = CliRunner().invoke(
        app,
        ["build-parquet", "--config", str(config_path), "--output-dir", str(explicit_parquet_dir)],
    )

    assert result.exit_code == 0
    assert captured["options"].parquet_dir == explicit_parquet_dir


def test_simulate_firefight_command_uses_configured_inputs(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_simulate_firefight(options):
        captured["options"] = options
        return FirefightBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            result={
                "result": {
                    "active_expected_wounds": 0.5,
                    "reactive_expected_wounds": 0.1,
                }
            },
        )

    monkeypatch.setattr(cli, "run_simulate_firefight", fake_simulate_firefight)

    result = CliRunner().invoke(
        app,
        [
            "simulate-firefight",
            "--config",
            str(config_path),
            "--active-unit",
            "Bolt",
            "--reactive-unit",
            "Orc",
            "--active-weapon",
            "Combi Rifle",
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (tmp_path / "raw-json" / "weapon_analysis").resolve()
    assert captured["options"].active_unit == "Bolt"
    assert captured["options"].reactive_unit == "Orc"
    assert captured["options"].active_weapon == "Combi Rifle"
    assert "active_expected_wounds: 0.5" in result.output


def test_score_all_weapons_command_uses_requested_default_output_dir(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_scoring_weights_config(weapons_path)
    write_config(
        config_path,
        output_dir="raw-json",
        scoring_weights_path="scoring_weights.json",
        weapon_scoring_weights={"impact_template": 1.5},
    )
    captured = {}

    def fake_build_all_weapon_scores(options):
        captured["options"] = options
        return AllWeaponScoresBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=16,
            raw_row_count=48,
            raw_parquet_path=options.output_dir / "raw_simulations" / "all_weapon_analysis.parquet",
        )

    monkeypatch.setattr(cli, "build_all_weapon_scores", fake_build_all_weapon_scores)

    result = CliRunner().invoke(app, ["score-all-weapons", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (
        tmp_path / "raw-json" / "weapon_analysis"
    ).resolve()
    assert captured["options"].weapon_scoring_weights["impact_template"] == 1.5
    assert captured["options"].weapon_scoring_weights["non_lethal"] == 0.37
    assert captured["options"].weapon_scoring_weights["disposable_1"] == -0.91
    assert captured["options"].weapon_scoring_weights["wounds_per_order"] == 2.25
    assert captured["options"].weapon_scoring_weights["range_band_8"] == 0.42
    assert captured["options"].orders == 2
    assert captured["options"].max_bucket == 4
    assert captured["options"].exact_combination_budget == 25
    assert captured["options"].partial_cover_probability == 0.7
    assert captured["options"].targets[0].id == "reference_target"
    assert captured["options"].weapon_categories[0].key == "premium"
    assert captured["options"].use_category_stat_blocks is True
    assert captured["options"].write_raw_analysis is True
    assert "all_weapons_scores: 16" in result.output
    assert "all_weapon_analysis: 48" in result.output


def test_score_unit_weapon_bands_command_uses_requested_default_output_dir(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_scoring_weights_config(weapons_path)
    write_config(
        config_path,
        output_dir="raw-json",
        scoring_weights_path="scoring_weights.json",
    )
    captured = {}

    def fake_build_unit_weapon_band_scores(options):
        captured["options"] = options
        return UnitWeaponBandScoresBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=16,
        )

    monkeypatch.setattr(
        cli,
        "build_unit_weapon_band_scores",
        fake_build_unit_weapon_band_scores,
    )

    result = CliRunner().invoke(app, ["score-unit-weapon-bands", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (
        tmp_path / "raw-json" / "weapon_analysis"
    ).resolve()
    assert captured["options"].weapon_scoring_weights["range_band_96"] == 2.0
    assert captured["options"].orders == 2
    assert captured["options"].max_bucket == 4
    assert captured["options"].exact_combination_budget == 25
    assert captured["options"].partial_cover_probability == 0.7
    assert captured["options"].targets[0].id == "reference_target"
    assert captured["options"].weapon_categories[0].key == "premium"
    assert captured["options"].use_category_stat_blocks is True
    assert "unit_weapons_band_score_all: 16" in result.output


def test_score_simulation_scores_command_passes_role_specific_combat_weights(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "scoring_weights.json"
    write_scoring_weights_config(weights_path)
    write_config(
        config_path,
        output_dir="raw-json",
        scoring_weights_path="scoring_weights.json",
        weapon_scoring_weights={"impact_template": 1.5},
    )
    captured = {}

    def fake_build_simulation_scores(options):
        captured["options"] = options
        return SimulationScoresBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=12,
        )

    monkeypatch.setattr(cli, "build_simulation_scores", fake_build_simulation_scores)

    result = CliRunner().invoke(app, ["score-simulation-scores", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].weapon_scoring_weights["impact_template"] == 1.5
    assert "wounds_per_order" not in captured["options"].weapon_scoring_weights
    assert captured["options"].simulation_role_weights["long_range_gunfighter"]["wounds_per_order"] == 3.25
    assert captured["options"].orders == 5
    assert captured["options"].max_bucket == 7
    assert captured["options"].exact_combination_budget == 64
    assert captured["options"].partial_cover_probability == 0.6
    assert "simulation_scores: 12" in result.output


def test_score_fireteams_command_uses_parquet_dir_as_default_output_dir(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        output_dir="raw-json",
        fireteam_score_weights={"same_speed": 2.0},
        fireteam_quality_weights={"bs_attack_minus_3": 0.6},
    )
    captured = {}

    def fake_score_fireteams(options):
        captured["options"] = options
        return FireteamScoreBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=7,
        )

    monkeypatch.setattr(cli, "score_fireteams", fake_score_fireteams)

    result = CliRunner().invoke(app, ["score-fireteams", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].fireteam_score_weights["same_speed"] == 2.0
    assert captured["options"].fireteam_quality_weights["bs_attack_minus_3"] == 0.6
    assert "optimal_fireteams: 7" in result.output


def test_score_fireteams_command_uses_separate_weight_file(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "fireteam-weights.json"
    weights_path.write_text(
        json.dumps(
            {
                "fireteam_category_caps": {"efficiency_score": 1.5},
                "fireteam_score_weights": {
                    "same_speed": 4.0,
                    "super_expensive_penalty": -5.0,
                },
                "fireteam_efficiency_weights": {
                    "primary_anchor_plus_one_cheap_support": 0.75,
                },
                "fireteam_quality_weights": {
                    "bs_attack_minus_3": 0.8,
                },
            }
        ),
        encoding="utf-8",
    )
    write_config(
        config_path,
        output_dir="raw-json",
        fireteam_score_weights={"same_speed": 2.0},
        fireteam_quality_weights={"bs_attack_minus_3": 0.6},
    )
    captured = {}

    def fake_score_fireteams(options):
        captured["options"] = options
        return FireteamScoreBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=7,
        )

    monkeypatch.setattr(cli, "score_fireteams", fake_score_fireteams)

    result = CliRunner().invoke(
        app,
        [
            "score-fireteams",
            "--config",
            str(config_path),
            "--fireteam-score-weights-file",
            str(weights_path),
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].fireteam_score_weights["same_speed"] == 4.0
    assert captured["options"].fireteam_score_weights["two_plus_super_expensive_units"] == -5.0
    assert captured["options"].fireteam_score_weights["primary_anchor_plus_one_cheap_support"] == 0.75
    assert captured["options"].fireteam_category_caps["efficiency_score"] == 1.5
    assert captured["options"].fireteam_quality_weights["bs_attack_minus_3"] == 0.8
    assert "optimal_fireteams: 7" in result.output


def test_analyze_costs_command_uses_requested_default_output_dir(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        output_dir="raw-json",
        cost_feature_merge_groups=[["ammo:AP", "ammo:AP+Shock"]],
        cost_bloat_zero_feature_patterns=["skill:Courage"],
        cost_bloat_half_feature_patterns=["skill:Booty*"],
    )
    captured = {}

    def fake_build_cost_analysis(options):
        captured["options"] = options
        return CostAnalysisBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            feature_row_count=9,
            exception_row_count=3,
            validation_row_count=4,
            profile_prediction_row_count=5,
            pairwise_delta_row_count=6,
            residual_pattern_row_count=7,
            point_exception_row_count=1,
            swc_exception_row_count=2,
            combined_exception_row_count=3,
        )

    monkeypatch.setattr(cli, "build_cost_analysis", fake_build_cost_analysis)

    result = CliRunner().invoke(
        app,
        [
            "analyze-costs",
            "--config",
            str(config_path),
            "--min-feature-count",
            "2",
            "--ridge-alpha",
            "0.5",
            "--point-training-outlier-percentage",
            "2.5",
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (
        tmp_path / "raw-json" / "cost_analysis"
    ).resolve()
    assert captured["options"].min_feature_count == 2
    assert captured["options"].ridge_alpha == 0.5
    assert captured["options"].point_training_outlier_percentage == 2.5
    assert captured["options"].cost_feature_merge_groups == (("ammo:AP", "ammo:AP+Shock"),)
    assert captured["options"].cost_bloat_zero_feature_patterns == ("skill:Courage",)
    assert captured["options"].cost_bloat_half_feature_patterns == ("skill:Booty*",)
    assert "cost_feature_estimates: 9" in result.output
    assert "unit_cost_profile_predictions: 5" in result.output
    assert "unit_cost_pairwise_deltas:" not in result.output
    assert "cost_validation:" not in result.output
    assert "cost_residual_patterns:" not in result.output
    assert "unit_cost_points_exceptions:" not in result.output
    assert "unit_cost_swc_exceptions:" not in result.output
    assert "unit_cost_combined_exceptions:" not in result.output


def test_analyze_costs_command_defaults_training_outlier_percentage_to_zero(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_build_cost_analysis(options: CostAnalysisOptions):
        captured["options"] = options
        return CostAnalysisBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            feature_row_count=1,
            exception_row_count=0,
            profile_prediction_row_count=1,
        )

    monkeypatch.setattr(cli, "build_cost_analysis", fake_build_cost_analysis)

    result = CliRunner().invoke(
        app,
        [
            "analyze-costs",
            "--config",
            str(config_path),
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].ridge_alpha == 13.0
    assert captured["options"].point_training_outlier_percentage == 0.0


def test_random_face_to_face_command_uses_default_output_dir(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_simulate_random_face_to_face(options):
        captured["options"] = options
        return RandomFaceToFaceBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=1,
            parquet_path=options.output_dir / "face_to_face_simulation.parquet",
        )

    monkeypatch.setattr(cli, "simulate_random_face_to_face", fake_simulate_random_face_to_face)

    result = CliRunner().invoke(
        app,
        [
            "simulate-random-face-to-face",
            "--config",
            str(config_path),
            "--seed",
            "7",
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].parquet_dir == (tmp_path / "parquet-units").resolve()
    assert captured["options"].output_dir == (
        tmp_path / "raw-json" / "weapon_analysis" / "raw_simulations"
    ).resolve()
    assert captured["options"].trials == 500
    assert captured["options"].seed == 7
    assert "face_to_face_simulation: 1" in result.output


def test_random_face_to_face_command_accepts_configured_main_and_targets(
    tmp_path,
    monkeypatch,
) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, output_dir="raw-json")
    captured = {}

    def fake_simulate_random_face_to_face(options):
        captured["options"] = options
        return RandomFaceToFaceBuildSummary(
            ok=True,
            output_dir=options.output_dir,
            row_count=2,
            parquet_path=options.output_dir / "face_to_face_simulation.parquet",
        )

    monkeypatch.setattr(cli, "simulate_random_face_to_face", fake_simulate_random_face_to_face)

    result = CliRunner().invoke(
        app,
        [
            "simulate-random-face-to-face",
            "--config",
            str(config_path),
            "--trials",
            "25",
            "--main-unit",
            "Orc Troops",
            "--main-option",
            "ORC",
            "--main-weapon",
            "MULTI Rifle",
            "--target-unit",
            "Fennec Fusiliers",
            "--target-option",
            "FENNEC",
            "--target-weapon",
            "Combi Rifle",
            "--target-label",
            "Fusilier",
            "--target-unit",
            "Squalos",
            "--target-option",
            "SQUALO",
            "--target-weapon",
            "Heavy Machine Gun",
            "--target-label",
            "Squalos",
        ],
    )

    assert result.exit_code == 0
    assert captured["options"].trials == 25
    assert captured["options"].main_unit == "Orc Troops"
    assert captured["options"].main_option == "ORC"
    assert captured["options"].main_weapon == "MULTI Rifle"
    assert captured["options"].target_units == ("Fennec Fusiliers", "Squalos")
    assert captured["options"].target_options == ("FENNEC", "SQUALO")
    assert captured["options"].target_weapons == ("Combi Rifle", "Heavy Machine Gun")
    assert captured["options"].target_labels == ("Fusilier", "Squalos")
    assert "face_to_face_simulation: 2" in result.output


def test_refresh_command_prints_update_and_parquet_summary(tmp_path, monkeypatch) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        output_dir="raw-json",
        weapon_scoring_weights={"impact_template": 1.75},
    )
    captured = {}

    def fake_refresh(options):
        captured["options"] = options
        update = UpdateSummary(
            ok=True,
            metadata_path=options.raw.raw_dir / "metadata_n5.json",
            target_count=1,
            updated_count=1,
        )
        parquet = BuildParquetSummary(
            ok=True,
            table_row_counts={"units": 1},
            output_dir=options.parquet.parquet_dir,
        )
        return RefreshSummary(ok=True, update=update, parquet=parquet)

    monkeypatch.setattr(cli, "run_refresh", fake_refresh)

    result = CliRunner().invoke(app, ["refresh", "--config", str(config_path)])

    assert result.exit_code == 0
    assert captured["options"].raw.raw_dir == (tmp_path / "raw-json").resolve()
    assert captured["options"].raw.api_base_url == "https://api.example.test"
    assert captured["options"].parquet.parquet_dir == (tmp_path / "parquet-units").resolve()
    assert "Files updated: 1" in result.output
    assert "units: 1" in result.output
