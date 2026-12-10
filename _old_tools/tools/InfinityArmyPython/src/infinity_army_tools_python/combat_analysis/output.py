"""Parquet and Excel writers plus public build-to-output orchestration."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from ..errors import AtomicWriteError
from ..parquet_io import (
    _excel_display_dataframe,
    _excel_sidecar_path,
    _excel_temp_path,
    _format_excel_worksheet,
    _replace_generated_output,
    _rounded_parquet_dataframe,
    write_parquet_atomic,
)
from ..weapons_analysis_config import (
    DEFAULT_SIMULATION_SCORE_ORDERS,
)
from .models import (
    ALL_WEAPON_ANALYSIS_FILENAME,
    ALL_WEAPON_RAW_SIMULATIONS_DIRNAME,
    ALL_WEAPON_SCORES_FILENAME,
    DEFAULT_EXACT_COMBINATION_BUDGET,
    DEFAULT_PARTIAL_COVER_PROBABILITY,
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    SIMULATION_SCORES_FILENAME,
    UNIT_WEAPON_BAND_SCORES_FILENAME,
    AllWeaponAnalysisSummary,
    TargetSpec,
    WeaponCategory,
)
from .simulation_roles import (
    build_simulation_score_records,
)
from .weapon_scores import (
    _is_close_combat_weapon_record,
    build_all_weapon_analysis_records,
    build_all_weapon_score_records,
    build_unit_weapon_band_score_records,
)


def write_all_weapon_analysis_output(
    output_dir: Path,
    records: Sequence[Mapping[str, Any]],
) -> AllWeaponAnalysisSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / ALL_WEAPON_ANALYSIS_FILENAME
    df = pd.DataFrame(list(records))
    write_parquet_atomic(path, df)
    return AllWeaponAnalysisSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(records),
        parquet_path=path,
    )


def _write_all_weapon_scores_parquet_and_excel(path: Path, df) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(f".{path.name}.tmp")
    excel_path = _excel_sidecar_path(path)
    excel_temp_path = _excel_temp_path(excel_path)
    output = _rounded_parquet_dataframe(df)
    try:
        try:
            output.to_parquet(temp_path, engine="pyarrow", index=False, compression="zstd")
        except Exception:
            output.to_parquet(temp_path, engine="pyarrow", index=False, compression="snappy")
        _write_all_weapon_scores_excel(excel_temp_path, output)
        _replace_generated_output(temp_path, path)
        _replace_generated_output(excel_temp_path, excel_path)
    except Exception as exc:
        for stale_path in (temp_path, excel_temp_path):
            try:
                stale_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise AtomicWriteError(f"failed to write parquet/excel export for {path}: {exc}") from exc


def _write_all_weapon_scores_excel(path: Path, df) -> None:
    import pandas as pd

    display = _excel_display_dataframe(df)
    cc_mask = (
        display.apply(_is_close_combat_weapon_record, axis=1).astype(bool)
        if len(display.index)
        else pd.Series([], dtype=bool, index=display.index)
    )
    regular_scores = display.loc[~cc_mask].copy()
    close_combat_scores = _rank_close_combat_weapon_scores(display.loc[cc_mask].copy())
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        regular_scores.to_excel(writer, sheet_name="All Weapons", index=False)
        _format_excel_worksheet(writer.book["All Weapons"])
        close_combat_scores.to_excel(writer, sheet_name="CC Weapons", index=False)
        _format_excel_worksheet(writer.book["CC Weapons"])


def _rank_close_combat_weapon_scores(df):
    sort_columns = [column for column in ("active_overall_score", "aro_overall_score", "weapon_name") if column in df.columns]
    if not sort_columns:
        return df
    ascending = [column == "weapon_name" for column in sort_columns]
    return df.sort_values(
        by=sort_columns,
        ascending=ascending,
        na_position="last",
        kind="mergesort",
    )


def write_all_weapon_scores_output(
    output_dir: Path,
    records: Sequence[Mapping[str, Any]],
) -> AllWeaponAnalysisSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / ALL_WEAPON_SCORES_FILENAME
    df = pd.DataFrame(list(records))
    _write_all_weapon_scores_parquet_and_excel(path, df)
    return AllWeaponAnalysisSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(records),
        parquet_path=path,
    )


def write_unit_weapon_band_scores_output(
    output_dir: Path,
    records: Sequence[Mapping[str, Any]],
) -> AllWeaponAnalysisSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / UNIT_WEAPON_BAND_SCORES_FILENAME
    df = pd.DataFrame(list(records))
    write_parquet_atomic(path, df)
    return AllWeaponAnalysisSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(records),
        parquet_path=path,
    )


def write_simulation_scores_output(
    output_dir: Path,
    records: Sequence[Mapping[str, Any]],
) -> AllWeaponAnalysisSummary:
    import pandas as pd

    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / SIMULATION_SCORES_FILENAME
    df = pd.DataFrame(list(records))
    write_parquet_atomic(path, df, write_excel=False)
    return AllWeaponAnalysisSummary(
        ok=True,
        output_dir=output_dir,
        row_count=len(records),
        parquet_path=path,
    )


def build_all_weapon_analysis_to_output(
    metadata: Mapping[str, Any],
    unit_profiles,
    output_dir: Path,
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
) -> AllWeaponAnalysisSummary:
    records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles,
        main_spec=main_spec,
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
    return write_all_weapon_analysis_output(output_dir, records)


def build_all_weapon_scores_to_output(
    metadata: Mapping[str, Any],
    unit_profiles,
    output_dir: Path,
    *,
    main_spec: TargetSpec | None = None,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    use_category_stat_blocks: bool = False,
    write_raw_analysis: bool = False,
    orders: int = 1,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
) -> AllWeaponAnalysisSummary:
    detailed_records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles,
        main_spec=main_spec,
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
    raw_summary = None
    if write_raw_analysis:
        raw_summary = write_all_weapon_analysis_output(
            output_dir / ALL_WEAPON_RAW_SIMULATIONS_DIRNAME,
            detailed_records,
        )
    records = build_all_weapon_score_records(detailed_records)
    summary = write_all_weapon_scores_output(output_dir, records)
    if raw_summary is None:
        return summary
    return AllWeaponAnalysisSummary(
        ok=summary.ok,
        output_dir=summary.output_dir,
        row_count=summary.row_count,
        parquet_path=summary.parquet_path,
        raw_parquet_path=raw_summary.parquet_path,
        raw_row_count=raw_summary.row_count,
        errors=summary.errors,
    )


def build_unit_weapon_band_scores_to_output(
    metadata: Mapping[str, Any],
    unit_profiles,
    output_dir: Path,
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
) -> AllWeaponAnalysisSummary:
    records = build_unit_weapon_band_score_records(
        metadata,
        unit_profiles,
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
    return write_unit_weapon_band_scores_output(output_dir, records)


def build_simulation_scores_to_output(
    metadata: Mapping[str, Any],
    unit_profiles,
    output_dir: Path,
    *,
    target_specs: Sequence[TargetSpec] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    all_weapon_scores: Sequence[Mapping[str, Any]] | Any | None = None,
    use_category_stat_blocks: bool = False,
    orders: int = DEFAULT_SIMULATION_SCORE_ORDERS,
    max_bucket: int = 3,
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    combat_rules: Mapping[str, float] | None = None,
    simulation_role_weights: Mapping[str, Mapping[str, Any]] | None = None,
) -> AllWeaponAnalysisSummary:
    records = build_simulation_score_records(
        metadata,
        unit_profiles,
        target_specs=target_specs,
        weapon_categories=weapon_categories,
        all_weapon_scores=all_weapon_scores,
        use_category_stat_blocks=use_category_stat_blocks,
        orders=orders,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
        weapon_scoring_weights=weapon_scoring_weights,
        partial_cover_probability=partial_cover_probability,
        combat_rules=combat_rules,
        simulation_role_weights=simulation_role_weights,
    )
    return write_simulation_scores_output(output_dir, records)


__all__ = [
    "write_all_weapon_analysis_output",
    "_write_all_weapon_scores_parquet_and_excel",
    "_write_all_weapon_scores_excel",
    "_rank_close_combat_weapon_scores",
    "write_all_weapon_scores_output",
    "write_unit_weapon_band_scores_output",
    "write_simulation_scores_output",
    "build_all_weapon_analysis_to_output",
    "build_all_weapon_scores_to_output",
    "build_unit_weapon_band_scores_to_output",
    "build_simulation_scores_to_output",
]
