from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .config import (
    API_BASE_URL,
    DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
    DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
)
from .weapons_analysis_config import WeaponAnalysisTargetSpec, WeaponCategorySpec


@dataclass(frozen=True)
class Target:
    id: int
    name: str
    parent_id: int | None
    slug: str | None = None
    discontinued: bool | None = None
    logo: str | None = None
    source: str = "metadata"


@dataclass(frozen=True)
class DownloadResult:
    target_id: int | None
    url: str
    output_path: Path
    ok: bool
    status_code: int | None = None
    error: str | None = None
    skipped: bool = False


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class BuildManifest:
    game: str
    generated_at: datetime
    metadata_file: Path
    unit_file_count: int
    target_count: int
    api_versions: tuple[str, ...]


@dataclass(frozen=True)
class UpdateOptions:
    raw_dir: Path
    api_base_url: str = API_BASE_URL
    game: str = "N5"
    timeout: float = 30.0
    retries: int = 3
    concurrency: int = 4
    force: bool = False
    dry_run: bool = False
    pretty: bool = False
    verbose: bool = False
    merge_fallback: bool = True
    include_discontinued: bool = True
    download_metadata_if_missing: bool = False
    client: Any | None = field(default=None, compare=False)


@dataclass(frozen=True)
class ValidateOptions:
    raw_dir: Path
    game: str = "N5"
    merge_fallback: bool = True
    include_discontinued: bool = True


@dataclass(frozen=True)
class BuildParquetOptions:
    raw_dir: Path
    parquet_dir: Path
    game: str = "N5"
    merge_fallback: bool = True
    include_discontinued: bool = True
    dry_run: bool = False
    known_swc_exceptions: Mapping[str, Sequence[str]] | Sequence[str] | None = None


@dataclass(frozen=True)
class AllWeaponScoresOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    game: str = "N5"
    orders: int = 1
    max_bucket: int = 3
    exact_combination_budget: int = 20**2
    partial_cover_probability: float = 0.8
    combat_rules: Mapping[str, float] | None = None
    weapon_scoring_weights: Mapping[str, float] | None = None
    targets: Sequence[WeaponAnalysisTargetSpec] | None = None
    weapon_categories: Sequence[WeaponCategorySpec] | None = None
    use_category_stat_blocks: bool = False
    write_raw_analysis: bool = False


@dataclass(frozen=True)
class UnitWeaponBandScoresOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    game: str = "N5"
    orders: int = 1
    max_bucket: int = 3
    exact_combination_budget: int = 20**2
    partial_cover_probability: float = 0.8
    combat_rules: Mapping[str, float] | None = None
    weapon_scoring_weights: Mapping[str, float] | None = None
    targets: Sequence[WeaponAnalysisTargetSpec] | None = None
    weapon_categories: Sequence[WeaponCategorySpec] | None = None
    use_category_stat_blocks: bool = False


@dataclass(frozen=True)
class SimulationScoresOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    game: str = "N5"
    orders: int = 1
    max_bucket: int = 3
    exact_combination_budget: int = 20**2
    partial_cover_probability: float = 0.8
    combat_rules: Mapping[str, float] | None = None
    weapon_scoring_weights: Mapping[str, float] | None = None
    targets: Sequence[WeaponAnalysisTargetSpec] | None = None
    weapon_categories: Sequence[WeaponCategorySpec] | None = None
    use_category_stat_blocks: bool = False
    simulation_role_weights: Mapping[str, Mapping[str, Any]] | None = None


@dataclass(frozen=True)
class FireteamScoreOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    game: str = "N5"
    merge_fallback: bool = True
    include_discontinued: bool = True
    fireteam_score_weights: Mapping[str, float] | None = None
    fireteam_category_caps: Mapping[str, float] | None = None
    fireteam_quality_weights: Mapping[str, float] | None = None
    max_results_per_table_type: int = DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE
    max_candidates_per_rule: int = DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE
    max_candidate_pool: int = DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL
    max_combinations_per_table_type: int = DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE


@dataclass(frozen=True)
class CostAnalysisOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    min_feature_count: int = 1
    ridge_alpha: float = 13.0
    point_training_outlier_percentage: float = 0.0
    cost_feature_merge_groups: Sequence[Sequence[str]] | None = None
    cost_bloat_zero_feature_patterns: Sequence[str] | None = None
    cost_bloat_half_feature_patterns: Sequence[str] | None = None


@dataclass(frozen=True)
class RandomFaceToFaceOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    game: str = "N5"
    trials: int = 500
    seed: int = 42
    main_label: str = "Main Firefly"
    main_unit: str = "Fireflies Clandestine Demo Squad"
    main_option: str | None = "FIREFLY"
    main_weapon: str | None = None
    main_sectorial: str | None = None
    target_labels: tuple[str, ...] = ()
    target_units: tuple[str, ...] = ()
    target_options: tuple[str, ...] = ()
    target_weapons: tuple[str, ...] = ()
    target_sectorials: tuple[str, ...] = ()


@dataclass(frozen=True)
class SimulateFirefightOptions:
    raw_dir: Path
    parquet_dir: Path
    output_dir: Path
    active_unit: str
    reactive_unit: str
    game: str = "N5"
    active_option: str | None = None
    reactive_option: str | None = None
    active_sectorial: str | None = None
    reactive_sectorial: str | None = None
    active_weapon: str | None = None
    reactive_weapon: str | None = None
    active_weapon_mode: str | None = None
    reactive_weapon_mode: str | None = None
    distance: int | None = 15
    active_mod: int = 0
    reactive_mod: int = 0
    active_in_cover: bool = True
    reactive_in_cover: bool = True
    active_burst: int | None = None
    reactive_burst: int | None = 1
    orders: int = 1
    max_bucket: int = 3


@dataclass(frozen=True)
class AllWeaponScoresBuildSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    raw_parquet_path: Path | None = None
    raw_row_count: int = 0
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class UnitWeaponBandScoresBuildSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class SimulationScoresBuildSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class FireteamScoreBuildSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class CostAnalysisBuildSummary:
    ok: bool
    output_dir: Path
    feature_row_count: int
    exception_row_count: int
    feature_estimates_path: Path | None = None
    profile_predictions_path: Path | None = None
    pairwise_deltas_path: Path | None = None
    validation_path: Path | None = None
    residual_patterns_path: Path | None = None
    exceptions_path: Path | None = None
    profile_prediction_row_count: int = 0
    pairwise_delta_row_count: int = 0
    validation_row_count: int = 0
    residual_pattern_row_count: int = 0
    point_exception_row_count: int = 0
    swc_exception_row_count: int = 0
    combined_exception_row_count: int = 0
    point_exceptions_path: Path | None = None
    swc_exceptions_path: Path | None = None
    combined_exceptions_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class RandomFaceToFaceBuildSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class FirefightBuildSummary:
    ok: bool
    output_dir: Path
    json_path: Path | None = None
    result: dict[str, Any] | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class RefreshOptions:
    raw: UpdateOptions
    parquet: BuildParquetOptions


@dataclass(frozen=True)
class UpdateSummary:
    ok: bool
    metadata_path: Path
    target_count: int
    updated_count: int
    failed: tuple[DownloadResult, ...] = ()
    dry_run: bool = False


@dataclass(frozen=True)
class ValidationSummary:
    ok: bool
    checked_count: int
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class BuildParquetSummary:
    ok: bool
    table_row_counts: dict[str, int]
    output_dir: Path
    errors: tuple[str, ...] = ()
    dry_run: bool = False


@dataclass(frozen=True)
class RefreshSummary:
    ok: bool
    update: UpdateSummary
    parquet: BuildParquetSummary | None
