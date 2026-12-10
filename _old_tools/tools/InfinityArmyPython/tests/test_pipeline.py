from __future__ import annotations

import asyncio
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from infinity_army_tools_python.all_weapon_analysis import (
    SIMULATION_SCORES_FILENAME,
    UNIT_WEAPON_BAND_SCORES_FILENAME,
)
from infinity_army_tools_python.api import InfinityArmyApiClient
from infinity_army_tools_python.errors import (
    ApiResponseError,
    InfinityArmyToolsError,
    ValidationError,
)
from infinity_army_tools_python.models import (
    AllWeaponScoresOptions,
    BuildParquetOptions,
    BuildParquetSummary,
    CostAnalysisOptions,
    FireteamScoreOptions,
    RandomFaceToFaceOptions,
    RefreshOptions,
    SimulateFirefightOptions,
    SimulationScoresOptions,
    UnitWeaponBandScoresOptions,
    UpdateOptions,
    UpdateSummary,
    ValidateOptions,
)
from infinity_army_tools_python.parquet_io import EXPORT_EXCLUDED_COLUMNS, TABLE_COLUMNS
from infinity_army_tools_python.pipeline import (
    _bounded_concurrency,
    _client_from_options,
    _download_one_unit,
    build_all_weapon_scores,
    build_cost_analysis,
    build_parquet,
    build_simulation_scores,
    build_unit_weapon_band_scores,
    discover_targets_from_payload,
    ensure_supported_game,
    load_metadata_and_targets,
    refresh,
    score_fireteams,
    simulate_firefight,
    simulate_random_face_to_face,
    update_metadata_only,
    update_raw_data,
    update_units_only,
    validate_raw_data,
)
from infinity_army_tools_python.weapons_analysis_config import (
    WeaponAnalysisTargetSpec,
    WeaponCategorySpec,
    WeaponStatBlockSpec,
)

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def write_fixture(path: Path, name: str) -> None:
    path.write_text(json.dumps(fixture(name)), encoding="utf-8")


def write_simulation_fixture_raw(path: Path) -> None:
    metadata = fixture("metadata_n5_minimal.json")
    metadata["weapons"][0].update(
        {
            "ammunition": 2,
            "burst": "3",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Suppressive Fire"],
            "distance": {"short": {"max": 40, "mod": "+3"}},
        }
    )
    write_payload = json.dumps(metadata)
    (path / "metadata_n5.json").write_text(write_payload, encoding="utf-8")
    write_fixture(path / "101.json", "units_101_minimal.json")
    write_fixture(path / "102.json", "units_101_minimal.json")


class AsyncUnitClient:
    def __init__(self, payload=None, exc: Exception | None = None) -> None:
        self.payload = payload or fixture("units_101_minimal.json")
        self.exc = exc

    def units_url(self, target_id: int) -> str:
        return f"https://api.example.test/army/units/en/{target_id}"

    async def aget_units(self, target_id: int):
        del target_id
        if self.exc is not None:
            raise self.exc
        return self.payload


class MetadataAndUnitsClient(AsyncUnitClient):
    def get_metadata(self):
        return fixture("metadata_n5_minimal.json")


def test_update_options_configured_api_base_url_is_used(tmp_path) -> None:
    client = _client_from_options(
        UpdateOptions(
            raw_dir=tmp_path,
            api_base_url="https://api.example.test/",
        )
    )

    assert isinstance(client, InfinityArmyApiClient)
    assert client.metadata_url() == "https://api.example.test/army/infinity/en/metadata"


def test_bounded_concurrency_uses_default_and_caps_max() -> None:
    assert _bounded_concurrency(0) == 4
    assert _bounded_concurrency(99) == 16


def test_discover_targets_can_skip_fallback_and_discontinued() -> None:
    targets = discover_targets_from_payload(
        fixture("metadata_n5_minimal.json"),
        merge_fallback=False,
        include_discontinued=False,
    )

    assert [target.id for target in targets] == [101]


def test_load_metadata_and_targets_validates_raw_metadata(tmp_path) -> None:
    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")

    metadata, targets = load_metadata_and_targets(tmp_path, merge_fallback_enabled=False)

    assert metadata["factions"]
    assert [target.id for target in targets] == [101, 102]


def test_update_metadata_only_dry_run_and_cached_file(tmp_path) -> None:
    dry_summary = update_metadata_only(UpdateOptions(raw_dir=tmp_path, dry_run=True))
    assert dry_summary.dry_run
    assert dry_summary.updated_count == 0

    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    cached_summary = update_metadata_only(UpdateOptions(raw_dir=tmp_path))
    assert cached_summary.ok
    assert cached_summary.updated_count == 0


def test_update_metadata_only_downloads_when_forced(tmp_path) -> None:
    summary = update_metadata_only(
        UpdateOptions(
            raw_dir=tmp_path,
            client=MetadataAndUnitsClient(),
            force=True,
            pretty=True,
        )
    )

    assert summary.updated_count == 1
    assert (tmp_path / "metadata_n5.json").exists()


def test_download_one_unit_handles_dry_run_skips_and_errors(tmp_path) -> None:
    target = discover_targets_from_payload(
        fixture("metadata_n5_minimal.json"),
        merge_fallback=False,
    )[0]

    dry_result = asyncio.run(
        _download_one_unit(
            client=AsyncUnitClient(),
            target=target,
            raw_dir=tmp_path,
            pretty=False,
            dry_run=True,
            force=False,
        )
    )
    assert dry_result.ok

    path = tmp_path / f"{target.id}.json"
    write_fixture(path, "units_101_minimal.json")
    skipped_result = asyncio.run(
        _download_one_unit(
            client=AsyncUnitClient(),
            target=target,
            raw_dir=tmp_path,
            pretty=False,
            dry_run=False,
            force=False,
        )
    )
    assert skipped_result.skipped

    path.unlink()
    api_error = asyncio.run(
        _download_one_unit(
            client=AsyncUnitClient(exc=ApiResponseError("boom", url="https://example.test", status_code=500)),
            target=target,
            raw_dir=tmp_path,
            pretty=False,
            dry_run=False,
            force=True,
        )
    )
    assert not api_error.ok


def test_update_raw_data_with_mock_api(tmp_path) -> None:
    seen_headers: list[httpx.Headers] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_headers.append(request.headers)
        if request.url.path == "/army/infinity/en/metadata":
            return httpx.Response(200, json=fixture("metadata_n5_minimal.json"))
        if request.url.path in {"/army/units/en/101", "/army/units/en/102"}:
            return httpx.Response(200, json=fixture("units_101_minimal.json"))
        return httpx.Response(404, json={"error": "not found"})

    transport = httpx.MockTransport(handler)
    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=transport,
        async_transport=transport,
        jitter=0,
    )

    summary = update_raw_data(
        UpdateOptions(
            raw_dir=tmp_path,
            client=client,
            merge_fallback=False,
            concurrency=2,
        )
    )

    assert summary.ok
    assert (tmp_path / "metadata_n5.json").exists()
    assert (tmp_path / "101.json").exists()
    assert (tmp_path / "102.json").exists()
    assert all(headers["Origin"] == "https://infinityuniverse.com" for headers in seen_headers)


def test_update_raw_data_reports_partial_failure(tmp_path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/army/infinity/en/metadata":
            return httpx.Response(200, json=fixture("metadata_n5_minimal.json"))
        if request.url.path == "/army/units/en/101":
            return httpx.Response(200, json=fixture("units_101_minimal.json"))
        if request.url.path == "/army/units/en/102":
            return httpx.Response(500, json={"error": "boom"})
        return httpx.Response(404, json={"error": "not found"})

    transport = httpx.MockTransport(handler)
    client = InfinityArmyApiClient(
        base_url="https://api.example.test",
        retries=1,
        transport=transport,
        async_transport=transport,
        jitter=0,
    )

    summary = update_raw_data(
        UpdateOptions(
            raw_dir=tmp_path,
            client=client,
            merge_fallback=False,
            concurrency=2,
        )
    )

    assert not summary.ok
    assert len(summary.failed) == 1
    assert (tmp_path / "101.json").exists()
    assert not (tmp_path / "102.json").exists()


def test_update_raw_data_dry_run_uses_fallback_when_metadata_missing(tmp_path) -> None:
    summary = update_raw_data(UpdateOptions(raw_dir=tmp_path, dry_run=True))

    assert summary.dry_run
    assert summary.target_count > 0
    assert summary.updated_count == 0


def test_update_units_only_requires_metadata_unless_allowed(tmp_path) -> None:
    with pytest.raises(InfinityArmyToolsError, match="metadata_n5.json"):
        update_units_only(UpdateOptions(raw_dir=tmp_path))


def test_update_units_only_dry_run_uses_existing_metadata(tmp_path) -> None:
    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")

    summary = update_units_only(
        UpdateOptions(
            raw_dir=tmp_path,
            client=MetadataAndUnitsClient(),
            dry_run=True,
            merge_fallback=False,
        )
    )

    assert summary.dry_run
    assert summary.target_count == 2
    assert (tmp_path / "metadata_n5.json").exists()


def test_update_units_only_downloads_units_from_existing_metadata(tmp_path) -> None:
    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")

    summary = update_units_only(
        UpdateOptions(
            raw_dir=tmp_path,
            client=AsyncUnitClient(),
            merge_fallback=False,
            concurrency=1,
        )
    )

    assert summary.ok
    assert summary.updated_count == 2
    assert (tmp_path / "101.json").exists()
    assert (tmp_path / "102.json").exists()


def test_validate_raw_data_reports_missing_and_invalid_unit_files(tmp_path) -> None:
    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    (tmp_path / "101.json").write_text('{"version": 3}', encoding="utf-8")

    summary = validate_raw_data(ValidateOptions(raw_dir=tmp_path, merge_fallback=False))

    assert not summary.ok
    assert any("version" in error or "units" in error for error in summary.errors)
    assert any("missing unit file" in error for error in summary.errors)


def test_validate_raw_data_returns_metadata_error(tmp_path) -> None:
    (tmp_path / "metadata_n5.json").write_text('{"factions": []}', encoding="utf-8")

    summary = validate_raw_data(ValidateOptions(raw_dir=tmp_path))

    assert not summary.ok
    assert summary.checked_count == 0
    assert "missing required keys" in summary.errors[0]


def test_build_parquet_reports_missing_metadata_and_unit_files(tmp_path) -> None:
    missing_metadata = build_parquet(
        BuildParquetOptions(raw_dir=tmp_path, parquet_dir=tmp_path / "parquet")
    )
    assert not missing_metadata.ok

    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    missing_units = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            merge_fallback=False,
        )
    )
    assert not missing_units.ok
    assert any("missing unit file" in error for error in missing_units.errors)


def test_build_parquet_dry_run_skips_writing_files(tmp_path) -> None:
    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    write_fixture(tmp_path / "101.json", "units_101_minimal.json")
    write_fixture(tmp_path / "102.json", "units_101_minimal.json")

    summary = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            merge_fallback=False,
            dry_run=True,
        )
    )

    assert summary.ok
    assert summary.dry_run
    assert summary.table_row_counts["unit_profiles"] == 1
    assert not (tmp_path / "parquet").exists()


def test_refresh_stops_when_update_fails_and_returns_parquet_when_successful(tmp_path, monkeypatch) -> None:
    failed_update = UpdateSummary(
        ok=False,
        metadata_path=tmp_path / "metadata_n5.json",
        target_count=1,
        updated_count=0,
    )
    monkeypatch.setattr("infinity_army_tools_python.pipeline.update_raw_data", lambda options: failed_update)
    stopped = refresh(
        RefreshOptions(
            raw=UpdateOptions(raw_dir=tmp_path),
            parquet=BuildParquetOptions(raw_dir=tmp_path, parquet_dir=tmp_path / "parquet"),
        )
    )

    assert not stopped.ok
    assert stopped.parquet is None

    def fake_update_raw_data(options):
        return UpdateSummary(
            ok=True,
            metadata_path=options.raw_dir / "metadata_n5.json",
            target_count=0,
            updated_count=0,
        )

    def fake_build_parquet(options):
        return BuildParquetSummary(
            ok=True,
            table_row_counts={"unit_profiles": 1},
            output_dir=options.parquet_dir,
        )

    monkeypatch.setattr("infinity_army_tools_python.pipeline.update_raw_data", fake_update_raw_data)
    monkeypatch.setattr("infinity_army_tools_python.pipeline.build_parquet", fake_build_parquet)
    success = refresh(
        RefreshOptions(
            raw=UpdateOptions(raw_dir=tmp_path),
            parquet=BuildParquetOptions(raw_dir=tmp_path, parquet_dir=tmp_path / "parquet"),
        )
    )

    assert success.parquet is not None
    assert success.ok


def test_ensure_supported_game_raises_validation_error_for_unsupported_game() -> None:
    ensure_supported_game("N5")

    with pytest.raises(ValidationError, match="Unsupported game"):
        ensure_supported_game("N4")


def test_build_parquet_from_mock_raw_cache(tmp_path) -> None:
    pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    (tmp_path / "metadata_n5.json").write_text(
        json.dumps(fixture("metadata_n5_minimal.json")),
        encoding="utf-8",
    )
    (tmp_path / "101.json").write_text(
        json.dumps(fixture("units_101_minimal.json")),
        encoding="utf-8",
    )
    (tmp_path / "102.json").write_text(
        json.dumps(fixture("units_101_minimal.json")),
        encoding="utf-8",
    )

    summary = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            merge_fallback=False,
        )
    )

    assert summary.ok
    assert summary.table_row_counts["unit_profiles"] == 1
    assert (tmp_path / "parquet" / "unit_profiles.parquet").exists()


def test_build_parquet_creates_valid_readable_parquet_files(tmp_path) -> None:
    pd = pytest.importorskip("pandas")
    pq = pytest.importorskip("pyarrow.parquet")

    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    write_fixture(tmp_path / "101.json", "units_101_minimal.json")
    write_fixture(tmp_path / "102.json", "units_101_minimal.json")

    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    (parquet_dir / "old_table.parquet").write_bytes(b"stale")
    (parquet_dir / "old_table.xlsx").write_bytes(b"stale")
    summary = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            merge_fallback=False,
        )
    )

    assert summary.ok
    assert summary.table_row_counts == {"unit_profiles": 1}
    assert [path.name for path in parquet_dir.glob("*.parquet")] == ["unit_profiles.parquet"]
    assert [path.name for path in parquet_dir.glob("*.xlsx")] == ["unit_profiles.xlsx"]

    path = parquet_dir / "unit_profiles.parquet"
    excel_path = parquet_dir / "unit_profiles.xlsx"
    assert path.exists()
    assert path.stat().st_size > 0
    assert excel_path.exists()
    assert excel_path.stat().st_size > 0

    arrow_table = pq.read_table(path)
    df = pd.read_parquet(path)
    excel_df = pd.read_excel(excel_path)

    assert arrow_table.num_rows == summary.table_row_counts["unit_profiles"]
    assert len(df) == summary.table_row_counts["unit_profiles"]
    assert len(excel_df) == summary.table_row_counts["unit_profiles"]
    excluded_columns = EXPORT_EXCLUDED_COLUMNS["unit_profiles"]
    expected_columns = [
        column for column in TABLE_COLUMNS["unit_profiles"] if column not in excluded_columns
    ]
    assert list(df.columns) == expected_columns
    assert list(excel_df.columns) == expected_columns
    assert "option_name" not in df.columns
    assert "option_name" not in excel_df.columns
    assert "option_id" in df.columns
    assert df["option_id"].notna().all()
    assert json.loads(df.iloc[0]["weapon_names_json"]) == ["Combi Rifle"]
    assert json.loads(df.iloc[0]["skill_names_json"]) == ["Regular"]
    assert not list(parquet_dir.glob("*.tmp"))


def test_build_parquet_ignores_existing_unit_weapon_band_scores(tmp_path) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    write_fixture(tmp_path / "metadata_n5.json", "metadata_n5_minimal.json")
    write_fixture(tmp_path / "101.json", "units_101_minimal.json")
    write_fixture(tmp_path / "102.json", "units_101_minimal.json")
    score_dir = tmp_path / "weapon_analysis"
    score_dir.mkdir()
    pd.DataFrame(
        [
            {
                "sectorial": "Vanilla PanOceania",
                "unit_id": 4,
                "profile_name": "NEOTERRA BOLTS",
                "unit_option_name": "'BOLT': [Combi Rifle]",
                "weapon_band_score_8": 7.25,
                "weapon_band_score_16": 8.25,
                "weapon_band_score_24": 6.25,
                "weapon_band_score_96": 5.25,
            }
        ]
    ).to_parquet(score_dir / UNIT_WEAPON_BAND_SCORES_FILENAME, index=False)

    summary = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            merge_fallback=False,
        )
    )

    assert summary.ok
    df = pd.read_parquet(tmp_path / "parquet" / "unit_profiles.parquet")
    assert set(df["sectorial"]) == {"Vanilla PanOceania"}
    assert "sectorial_id" not in df.columns
    removed_columns = {
        "weapon_band_score_8",
        "weapon_band_score_16",
        "weapon_band_score_24",
        "weapon_band_score_32",
        "weapon_band_score_40",
        "weapon_band_score_48",
        "weapon_band_score_96",
        "shooting_score",
        "offensive_active_score",
        "offensive_aro_score",
    }
    assert removed_columns.isdisjoint(df.columns)


def test_weapon_analysis_pipeline_writes_ratings_and_firefight_result(tmp_path) -> None:
    pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)

    parquet_summary = build_parquet(
        BuildParquetOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            merge_fallback=False,
        )
    )
    assert parquet_summary.ok

    fight_summary = simulate_firefight(
        SimulateFirefightOptions(
            raw_dir=tmp_path,
            parquet_dir=tmp_path / "parquet",
            output_dir=tmp_path / "weapon_analysis",
            active_unit="Neoterra",
            reactive_unit="Neoterra",
            active_weapon="Combi Rifle",
            reactive_weapon="Combi Rifle",
        )
    )

    assert fight_summary.ok
    assert fight_summary.result is not None
    assert (tmp_path / "weapon_analysis" / "firefight_result.json").exists()
    assert fight_summary.result["result"]["active_hit_probability"] > 0


def test_all_weapon_scores_pipeline_loads_metadata_and_profiles(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame([{"unit_option_name": "stub"}]).to_parquet(
        parquet_dir / "unit_profiles.parquet",
        index=False,
    )
    captured = {}

    def fake_build_all_weapon_scores_to_output(metadata, unit_profiles, output_dir, **kwargs):
        captured["metadata"] = metadata
        captured["unit_profiles"] = unit_profiles
        captured["output_dir"] = output_dir
        captured["kwargs"] = kwargs

        return SimpleNamespace(
            ok=True,
            output_dir=output_dir,
            row_count=1,
            parquet_path=output_dir / "all_weapons_scores.parquet",
            raw_parquet_path=output_dir / "raw_simulations" / "all_weapon_analysis.parquet",
            raw_row_count=4,
            errors=(),
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_all_weapon_scores_to_output",
        fake_build_all_weapon_scores_to_output,
    )

    summary = build_all_weapon_scores(
        AllWeaponScoresOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "weapon_analysis",
            orders=2,
            exact_combination_budget=20**2,
            partial_cover_probability=0.7,
            weapon_scoring_weights={"impact_template": 1.5},
            targets=(
                WeaponAnalysisTargetSpec(
                    "Reference target",
                    weapon="Combi Rifle",
                    stat_block=WeaponStatBlockSpec("Reference target"),
                    id="reference_target",
                ),
            ),
            weapon_categories=(
                WeaponCategorySpec(
                    "premium",
                    "Premium weapons",
                    ("Spitfire",),
                    stat_block=WeaponStatBlockSpec("Premium shooter", attacker_bs=14),
                    active_target_weight_multipliers={"reference_target": 1.5},
                ),
            ),
            use_category_stat_blocks=True,
            write_raw_analysis=True,
        )
    )

    assert summary.ok
    assert summary.row_count == 1
    assert captured["metadata"]["factions"]
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == tmp_path / "weapon_analysis"
    assert captured["kwargs"]["orders"] == 2
    assert captured["kwargs"]["exact_combination_budget"] == 20**2
    assert captured["kwargs"]["partial_cover_probability"] == 0.7
    assert captured["kwargs"]["weapon_scoring_weights"] == {"impact_template": 1.5}
    assert captured["kwargs"]["target_specs"][0].id == "reference_target"
    assert captured["kwargs"]["weapon_categories"][0].key == "premium"
    assert captured["kwargs"]["weapon_categories"][0].stat_block.bs == 14
    assert captured["kwargs"]["weapon_categories"][0].active_target_weight_multipliers == {
        "reference_target": 1.5
    }
    assert captured["kwargs"]["use_category_stat_blocks"] is True
    assert captured["kwargs"]["write_raw_analysis"] is True
    assert summary.raw_row_count == 4


def test_unit_weapon_band_scores_pipeline_loads_metadata_and_profiles(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame([{"unit_option_name": "stub"}]).to_parquet(
        parquet_dir / "unit_profiles.parquet",
        index=False,
    )
    captured = {}

    def fake_build_unit_weapon_band_scores_to_output(metadata, unit_profiles, output_dir, **kwargs):
        captured["metadata"] = metadata
        captured["unit_profiles"] = unit_profiles
        captured["output_dir"] = output_dir
        captured["kwargs"] = kwargs

        return SimpleNamespace(
            ok=True,
            output_dir=output_dir,
            row_count=1,
            parquet_path=output_dir / UNIT_WEAPON_BAND_SCORES_FILENAME,
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_unit_weapon_band_scores_to_output",
        fake_build_unit_weapon_band_scores_to_output,
    )

    summary = build_unit_weapon_band_scores(
        UnitWeaponBandScoresOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "weapon_analysis",
            orders=2,
            exact_combination_budget=20**2,
            partial_cover_probability=0.65,
            weapon_scoring_weights={"range_band_96": 2.0},
            targets=(
                WeaponAnalysisTargetSpec(
                    "Reference target",
                    weapon="Combi Rifle",
                    stat_block=WeaponStatBlockSpec("Reference target"),
                    id="reference_target",
                ),
            ),
            weapon_categories=(
                WeaponCategorySpec(
                    "long-range-aro",
                    "Long-range ARO weapons",
                    ("Sniper Rifle",),
                    stat_block=WeaponStatBlockSpec("Sniper shooter", attacker_bs=13),
                    target_weight_multipliers={"HI": 1.25},
                ),
            ),
            use_category_stat_blocks=True,
        )
    )

    assert summary.ok
    assert summary.row_count == 1
    assert captured["metadata"]["factions"]
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == tmp_path / "weapon_analysis"
    assert captured["kwargs"]["orders"] == 2
    assert captured["kwargs"]["exact_combination_budget"] == 20**2
    assert captured["kwargs"]["partial_cover_probability"] == 0.65
    assert captured["kwargs"]["weapon_scoring_weights"] == {"range_band_96": 2.0}
    assert captured["kwargs"]["target_specs"][0].id == "reference_target"
    assert captured["kwargs"]["weapon_categories"][0].key == "long-range-aro"
    assert captured["kwargs"]["weapon_categories"][0].stat_block.bs == 13
    assert captured["kwargs"]["weapon_categories"][0].target_weight_multipliers == {
        "HI": 1.25
    }
    assert captured["kwargs"]["use_category_stat_blocks"] is True


def test_simulation_scores_pipeline_loads_profiles_and_all_weapon_scores(
    tmp_path,
    monkeypatch,
) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)
    parquet_dir = tmp_path / "parquet"
    output_dir = tmp_path / "weapon_analysis"
    parquet_dir.mkdir()
    output_dir.mkdir()
    pd.DataFrame(
        [
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
            }
        ]
    ).to_parquet(parquet_dir / "unit_profiles.parquet", index=False)
    pd.DataFrame([{"weapon_name": "Combi Rifle", "active_short_range_score": 7.0}]).to_parquet(
        output_dir / "all_weapons_scores.parquet",
        index=False,
    )
    captured = {}

    def fake_build_simulation_scores_to_output(metadata, unit_profiles, output_dir_arg, **kwargs):
        captured["metadata"] = metadata
        captured["unit_profiles"] = unit_profiles
        captured["output_dir"] = output_dir_arg
        captured["kwargs"] = kwargs
        output_path = output_dir_arg / SIMULATION_SCORES_FILENAME
        pd.DataFrame(
            [
                {
                    "isc": "Line Troopers",
                    "profile_name": "LINE TROOPERS",
                    "option_id": 1,
                    "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                    "simulation_role_label": "Long Range Gunfighter",
                    "role_score": 6.5,
                },
                {
                    "isc": "Line Troopers",
                    "profile_name": "LINE TROOPERS",
                    "option_id": 1,
                    "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                    "simulation_role_label": "Cheap Order",
                    "role_score": 0.0,
                },
            ]
        ).to_parquet(output_path, index=False)

        return SimpleNamespace(
            ok=True,
            output_dir=output_dir_arg,
            row_count=8,
            parquet_path=output_path,
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_simulation_scores_to_output",
        fake_build_simulation_scores_to_output,
    )

    summary = build_simulation_scores(
        SimulationScoresOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=output_dir,
            orders=2,
            exact_combination_budget=20**2,
            partial_cover_probability=0.6,
            weapon_scoring_weights={"direct_template": 1.0},
            simulation_role_weights={"dz_defender": {"camouflage": 2.0}},
            targets=(
                WeaponAnalysisTargetSpec(
                    "Reference target",
                    weapon="Combi Rifle",
                    stat_block=WeaponStatBlockSpec("Reference target"),
                    id="reference_target",
                ),
            ),
            weapon_categories=(
                WeaponCategorySpec(
                    "good",
                    "Good weapons",
                    ("Combi Rifle",),
                    stat_block=WeaponStatBlockSpec("Good shooter", attacker_bs=13),
                ),
            ),
            use_category_stat_blocks=True,
        )
    )

    assert summary.ok
    assert summary.row_count == 8
    assert captured["metadata"]["factions"]
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == output_dir
    assert len(captured["kwargs"]["all_weapon_scores"]) == 1
    assert captured["kwargs"]["all_weapon_scores"].iloc[0]["weapon_name"] == "Combi Rifle"
    assert captured["kwargs"]["orders"] == 2
    assert captured["kwargs"]["exact_combination_budget"] == 20**2
    assert captured["kwargs"]["partial_cover_probability"] == 0.6
    assert captured["kwargs"]["weapon_scoring_weights"] == {"direct_template": 1.0}
    assert captured["kwargs"]["simulation_role_weights"] == {"dz_defender": {"camouflage": 2.0}}
    assert captured["kwargs"]["target_specs"][0].id == "reference_target"
    assert captured["kwargs"]["weapon_categories"][0].key == "good"
    assert captured["kwargs"]["weapon_categories"][0].stat_block.bs == 13
    assert captured["kwargs"]["use_category_stat_blocks"] is True
    enriched = pd.read_parquet(parquet_dir / "unit_profiles.parquet")
    assert enriched.iloc[0]["Long Range Gunfighter"] == pytest.approx(6.5)
    assert pd.isna(enriched.iloc[0]["Cheap Order"])


def test_score_fireteams_pipeline_loads_metadata_payloads_and_profiles(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame([{"sectorial": "Vanilla PanOceania", "unit_option_name": "stub"}]).to_parquet(
        parquet_dir / "unit_profiles.parquet",
        index=False,
    )
    captured = {}

    def fake_build_optimal_fireteams_to_output(**kwargs):
        captured.update(kwargs)
        output_path = kwargs["output_dir"] / "optimal_fireteams.parquet"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(
            [
                {
                    "Sectorial name": "Vanilla PanOceania",
                    "fireteam type": "core",
                    "FT score": 7.25,
                    "FT unit 1": "stub",
                }
            ]
        ).to_parquet(output_path, index=False)
        return SimpleNamespace(
            ok=True,
            output_dir=kwargs["output_dir"],
            row_count=2,
            parquet_path=output_path,
            errors=(),
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_optimal_fireteams_to_output",
        fake_build_optimal_fireteams_to_output,
    )

    summary = score_fireteams(
        FireteamScoreOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "parquet",
            merge_fallback=False,
            fireteam_score_weights={"same_speed": 2.0},
            fireteam_quality_weights={"bs_attack_minus_3": 0.7},
            max_results_per_table_type=3,
        )
    )

    assert summary.ok
    assert summary.row_count == 2
    assert captured["metadata"]["factions"]
    assert set(captured["unit_payloads"]) == {101, 102}
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == tmp_path / "parquet"
    assert captured["fireteam_score_weights"] == {"same_speed": 2.0}
    assert captured["fireteam_quality_weights"] == {"bs_attack_minus_3": 0.7}
    assert captured["max_results_per_table_type"] == 3
    refreshed_profiles = pd.read_parquet(parquet_dir / "unit_profiles.parquet")
    assert list(refreshed_profiles.columns) == ["sectorial", "unit_option_name", "fireteam_score_best"]
    assert refreshed_profiles.iloc[0]["fireteam_score_best"] == pytest.approx(7.25)
    assert (parquet_dir / "optimal_fireteams.parquet").exists()


def test_cost_analysis_pipeline_loads_profiles_and_writes_outputs(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame([{"unit_option_name": "stub"}]).to_parquet(
        parquet_dir / "unit_profiles.parquet",
        index=False,
    )
    pd.DataFrame(
        [
            {
                "Sectorial name": "Vanilla PanOceania",
                "fireteam type": "core",
                "FT score": 8.0,
                "FT unit 1": "stub",
            }
        ]
    ).to_parquet(parquet_dir / "optimal_fireteams.parquet", index=False)
    captured = {}

    def fake_build_cost_analysis_to_output(unit_profiles, output_dir, **kwargs):
        captured["unit_profiles"] = unit_profiles
        captured["output_dir"] = output_dir
        captured["kwargs"] = kwargs

        return SimpleNamespace(
            ok=True,
            output_dir=output_dir,
            feature_row_count=2,
            exception_row_count=0,
            feature_estimates_path=output_dir / "cost_feature_estimates.parquet",
            exceptions_path=None,
            profile_predictions_path=output_dir / "unit_cost_profile_predictions.parquet",
            pairwise_deltas_path=None,
            validation_path=None,
            residual_patterns_path=None,
            profile_prediction_row_count=4,
            pairwise_delta_row_count=0,
            validation_row_count=0,
            residual_pattern_row_count=0,
            point_exception_row_count=0,
            swc_exception_row_count=0,
            combined_exception_row_count=0,
            point_exceptions_path=None,
            swc_exceptions_path=None,
            combined_exceptions_path=None,
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_cost_analysis_to_output",
        fake_build_cost_analysis_to_output,
    )

    summary = build_cost_analysis(
        CostAnalysisOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "cost_analysis",
            min_feature_count=3,
            ridge_alpha=0.25,
            point_training_outlier_percentage=2.5,
            cost_feature_merge_groups=(("ammo:AP", "ammo:AP+Shock"),),
        )
    )

    assert summary.ok
    assert summary.feature_row_count == 2
    assert summary.exception_row_count == 0
    assert summary.exceptions_path is None
    assert summary.profile_predictions_path == tmp_path / "cost_analysis" / "unit_cost_profile_predictions.parquet"
    assert summary.pairwise_deltas_path is None
    assert summary.validation_path is None
    assert summary.residual_patterns_path is None
    assert summary.profile_prediction_row_count == 4
    assert summary.pairwise_delta_row_count == 0
    assert summary.validation_row_count == 0
    assert summary.residual_pattern_row_count == 0
    assert summary.point_exception_row_count == 0
    assert summary.point_exceptions_path is None
    assert summary.swc_exception_row_count == 0
    assert summary.swc_exceptions_path is None
    assert summary.combined_exception_row_count == 0
    assert summary.combined_exceptions_path is None
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == tmp_path / "cost_analysis"
    assert captured["kwargs"]["min_feature_count"] == 3
    assert captured["kwargs"]["ridge_alpha"] == 0.25
    assert captured["kwargs"]["point_training_outlier_percentage"] == 2.5
    assert captured["kwargs"]["feature_merge_groups"] == (("ammo:AP", "ammo:AP+Shock"),)
    assert len(captured["kwargs"]["fireteam_scores"]) == 1


def test_cost_analysis_pipeline_writes_bloat_scores_to_unit_profiles(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    pytest.importorskip("openpyxl")
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame(
        [
            {
                "unit_option_name": "FUSILIER [Combi Rifle]",
                "points": 10,
                "type": "LI",
                "category": "Line Troops",
                "move_first": 4,
                "move_second": 4,
                "cc": 13,
                "bs": 12,
                "ph": 10,
                "wip": 12,
                "arm": 0,
                "bts": 0,
                "w": 1,
                "s": 2,
                "is_irregular": False,
                "is_impetuous": False,
                "is_hackable": False,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Courage"]),
                "equipment_names_json": json.dumps([]),
                "peripherals_json": json.dumps([]),
                "fireteams_json": json.dumps([]),
            }
        ]
    ).to_parquet(parquet_dir / "unit_profiles.parquet", index=False)

    def fake_build_cost_analysis_to_output(unit_profiles, output_dir, **kwargs):
        output_dir.mkdir(parents=True, exist_ok=True)
        feature_path = output_dir / "cost_feature_estimates.parquet"
        pd.DataFrame(
            [{"feature_key": "skill:Courage", "estimated_points_average": 2.0}]
        ).to_parquet(feature_path, index=False)
        return SimpleNamespace(
            ok=True,
            output_dir=output_dir,
            feature_row_count=1,
            exception_row_count=0,
            feature_estimates_path=feature_path,
            exceptions_path=None,
            profile_predictions_path=output_dir / "unit_cost_profile_predictions.parquet",
            pairwise_deltas_path=None,
            validation_path=None,
            residual_patterns_path=None,
            profile_prediction_row_count=1,
            pairwise_delta_row_count=0,
            validation_row_count=0,
            residual_pattern_row_count=0,
            point_exception_row_count=0,
            swc_exception_row_count=0,
            combined_exception_row_count=0,
            point_exceptions_path=None,
            swc_exceptions_path=None,
            combined_exceptions_path=None,
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.build_cost_analysis_to_output",
        fake_build_cost_analysis_to_output,
    )

    summary = build_cost_analysis(
        CostAnalysisOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "cost_analysis",
            cost_bloat_zero_feature_patterns=("skill:Courage",),
            cost_bloat_half_feature_patterns=(),
        )
    )

    enriched = pd.read_parquet(parquet_dir / "unit_profiles.parquet")
    assert summary.ok
    assert enriched.loc[0, "bloated_abs"] == pytest.approx(2.0)
    assert enriched.loc[0, "bloated_rel"] == pytest.approx(20.0)


def test_random_face_to_face_pipeline_loads_metadata_and_profiles(tmp_path, monkeypatch) -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")
    write_simulation_fixture_raw(tmp_path)
    parquet_dir = tmp_path / "parquet"
    parquet_dir.mkdir()
    pd.DataFrame([{"unit_option_name": "stub"}]).to_parquet(
        parquet_dir / "unit_profiles.parquet",
        index=False,
    )
    captured = {}

    def fake_simulate_random_face_to_face_to_output(metadata, unit_profiles, output_dir, **kwargs):
        captured["metadata"] = metadata
        captured["unit_profiles"] = unit_profiles
        captured["output_dir"] = output_dir
        captured["kwargs"] = kwargs

        return SimpleNamespace(
            ok=True,
            output_dir=output_dir,
            row_count=1,
            parquet_path=output_dir / "face_to_face_simulation.parquet",
        )

    monkeypatch.setattr(
        "infinity_army_tools_python.pipeline.simulate_random_face_to_face_to_output",
        fake_simulate_random_face_to_face_to_output,
    )

    summary = simulate_random_face_to_face(
        RandomFaceToFaceOptions(
            raw_dir=tmp_path,
            parquet_dir=parquet_dir,
            output_dir=tmp_path / "weapon_analysis" / "raw_simulations",
            trials=17,
            seed=123,
            main_unit="Orc Troops",
            main_option="ORC",
            main_weapon="MULTI Rifle",
            target_units=("Fennec Fusiliers", "Squalos"),
            target_options=("FENNEC", "SQUALO"),
            target_weapons=("Combi Rifle", "Heavy Machine Gun"),
            target_labels=("Fusilier", "Squalos"),
        )
    )

    assert summary.ok
    assert summary.row_count == 1
    assert captured["metadata"]["factions"]
    assert len(captured["unit_profiles"]) == 1
    assert captured["output_dir"] == tmp_path / "weapon_analysis" / "raw_simulations"
    assert captured["kwargs"]["trials"] == 17
    assert captured["kwargs"]["seed"] == 123
    assert captured["kwargs"]["main_spec"].unit == "Orc Troops"
    assert captured["kwargs"]["main_spec"].option == "ORC"
    assert captured["kwargs"]["main_spec"].weapon == "MULTI Rifle"
    assert [spec.label for spec in captured["kwargs"]["target_specs"]] == [
        "Fusilier",
        "Squalos",
    ]
    assert [spec.weapon for spec in captured["kwargs"]["target_specs"]] == [
        "Combi Rifle",
        "Heavy Machine Gun",
    ]
