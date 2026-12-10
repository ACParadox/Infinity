from __future__ import annotations

from collections.abc import Mapping, Sequence
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from .errors import AtomicWriteError

TABLE_COLUMNS: dict[str, list[str]] = {
    "factions": [
        "game",
        "faction_id",
        "parent_id",
        "name",
        "slug",
        "discontinued",
        "logo",
        "is_vanilla",
    ],
    "metadata_items": ["game", "item_kind", "item_id", "name", "abbr", "payload_json"],
    "units": [
        "game",
        "target_id",
        "target_name",
        "api_version",
        "unit_id",
        "id_army",
        "canonical",
        "isc",
        "isc_abbr",
        "name",
        "slug",
        "notes",
        "unit_factions_json",
        "source_file",
    ],
    "profile_groups": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "category_id",
        "isc",
        "notes",
        "source_file",
    ],
    "profiles": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "profile_id",
        "name",
        "move_first",
        "move_second",
        "cc",
        "bs",
        "ph",
        "wip",
        "arm",
        "bts",
        "w",
        "s",
        "ava",
        "type_id",
        "is_structure",
        "logo",
        "notes",
        "source_file",
    ],
    "options": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "option_scope",
        "option_id",
        "name",
        "points",
        "swc",
        "minis",
        "disabled",
        "source_file",
    ],
    "profile_items": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "profile_id",
        "item_kind",
        "item_id",
        "item_order",
        "quantity",
        "extra_json",
        "payload_json",
        "source_file",
    ],
    "option_items": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "option_scope",
        "option_id",
        "item_kind",
        "item_id",
        "item_order",
        "quantity",
        "extra_json",
        "payload_json",
        "source_file",
    ],
    "orders": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "option_scope",
        "option_id",
        "order_type",
        "list_value",
        "total",
        "payload_json",
        "source_file",
    ],
    "unit_filter_items": [
        "game",
        "target_id",
        "unit_id",
        "filter_kind",
        "filter_id",
        "payload_json",
        "source_file",
    ],
    "fireteams": [
        "game",
        "target_id",
        "fireteam_id",
        "fireteam_name",
        "fireteam_kind",
        "unit_id",
        "profile_id",
        "option_id",
        "role",
        "minimum_count",
        "maximum_count",
        "counts_as_json",
        "wildcard",
        "requirement_json",
        "payload_json",
        "source_file",
    ],
    "relations": [
        "game",
        "target_id",
        "unit_id",
        "profile_group_id",
        "profile_id",
        "option_scope",
        "option_id",
        "relation_kind",
        "related_unit_id",
        "related_profile_id",
        "related_option_id",
        "related_item_id",
        "related_item_kind",
        "required",
        "quantity",
        "owner",
        "payload_json",
        "source_file",
    ],
    "unit_profiles": [
        "unit_id",
        "faction",
        "sectorial",
        "profile_name",
        "option_name",
        "unit_option_name",
        "option_id",
        "category",
        "type",
        "move_first",
        "move_second",
        "cc",
        "bs",
        "ph",
        "wip",
        "arm",
        "bts",
        "w",
        "s",
        "ava",
        "is_structure",
        "points",
        "swc",
        "predicted_swc",
        "delta_prediction",
        "swc_heuristic_rules_json",
        "known_swc_exception",
        "is_irregular",
        "is_impetuous",
        "is_peripheral",
        "has_cube",
        "is_hackable",
        "is_specialist",
        "has_vision_control",
        "fireteam_score_best",
        "bloated_abs",
        "bloated_rel",
        "Deployed",
        "Hidden",
        "Mobile",
        "Vision Control",
        "Minelayer",
        "Leadership",
        "Offense",
        "Defense",
        "ARO",
        "skill_names_json",
        "equipment_names_json",
        "weapon_names_json",
        "peripherals_json",
        "fireteams_json",
        "parent_unit",
        "required_units_json",
    ],
}

INTEGER_COLUMNS = {
    "faction_id",
    "parent_id",
    "target_id",
    "sectorial_id",
    "unit_id",
    "id_army",
    "canonical",
    "profile_group_id",
    "category_id",
    "profile_id",
    "move_first",
    "move_second",
    "cc",
    "bs",
    "ph",
    "wip",
    "arm",
    "bts",
    "w",
    "s",
    "ava",
    "type_id",
    "option_id",
    "points",
    "fireteam_id",
    "minimum_count",
    "maximum_count",
    "related_unit_id",
    "related_profile_id",
    "related_option_id",
    "related_item_id",
    "parent_faction_id",
    "regular_orders",
    "irregular_orders",
    "impetuous_orders",
    "item_id",
    "item_order",
    "quantity",
    "list_value",
    "total",
    "target_count",
    "unit_file_count",
    "unit_count",
}

BOOLEAN_COLUMNS = {
    "discontinued",
    "is_vanilla",
    "is_structure",
    "wildcard",
    "required",
    "has_peripheral",
    "has_fireteam_entry",
    "has_required_relation",
    "is_irregular",
    "is_impetuous",
    "is_peripheral",
    "has_cube",
    "is_hackable",
    "is_specialist",
    "Deployed",
    "Hidden",
    "Mobile",
    "Vision Control",
    "Minelayer",
}
FLOAT_COLUMNS = {
    "delta_prediction",
    "predicted_swc",
    "fireteam_score_best",
    "bloated_abs",
    "bloated_rel",
}
TIMESTAMP_COLUMNS = {"generated_at"}
PARQUET_FLOAT_DECIMALS = 2
EXPORT_EXCLUDED_COLUMNS: dict[str, set[str]] = {
    "unit_profiles": {"option_name", "unit_id"},
}
INACTIVE_SYMBIONT_ARMOR_PROFILE_NAME = "Inactive Symbiont Armor"
INACTIVE_SYMBIONT_ARMOR_EXCEL_NA_COLUMNS = {
    "points",
    "swc",
    "predicted_swc",
    "delta_prediction",
    "swc_heuristic_rules_json",
    "known_swc_exception",
}


def _round_half_up(value: Any, decimals: int = PARQUET_FLOAT_DECIMALS) -> float:
    try:
        quantizer = Decimal("1").scaleb(-decimals)
        return float(Decimal(str(value)).quantize(quantizer, rounding=ROUND_HALF_UP))
    except (InvalidOperation, TypeError, ValueError):
        return value


def _rounded_parquet_dataframe(df):
    import pandas as pd
    from pandas.api.types import is_float_dtype

    rounded = df.copy()
    for column in rounded.columns:
        if not is_float_dtype(rounded[column]):
            continue
        original_dtype = rounded[column].dtype
        rounded[column] = rounded[column].map(
            lambda value: value if pd.isna(value) else _round_half_up(value)
        )
        rounded[column] = pd.to_numeric(rounded[column], errors="coerce")
        if str(original_dtype) == "Float64":
            rounded[column] = rounded[column].astype("Float64")
    return rounded


def _excel_display_dataframe(df):
    if "profile_name" not in df.columns:
        return df
    inactive_symbiont_mask = df["profile_name"].astype("string").str.contains(
        INACTIVE_SYMBIONT_ARMOR_PROFILE_NAME,
        case=False,
        regex=False,
        na=False,
    )
    if not bool(inactive_symbiont_mask.any()):
        return df

    output = df.copy()
    for column in INACTIVE_SYMBIONT_ARMOR_EXCEL_NA_COLUMNS:
        if column in output.columns:
            output[column] = output[column].astype("object")
            output.loc[inactive_symbiont_mask, column] = "N/A"
    return output


def _excel_sidecar_path(path: Path) -> Path:
    return path.with_suffix(".xlsx")


def _excel_temp_path(path: Path) -> Path:
    return path.with_name(f".{path.stem}.tmp{path.suffix}")


def _replace_generated_output(temp_path: Path, target_path: Path) -> None:
    try:
        temp_path.replace(target_path)
    except PermissionError:
        target_path.unlink(missing_ok=True)
        temp_path.replace(target_path)


def _format_excel_worksheet(worksheet) -> None:
    from openpyxl.styles import Font, PatternFill

    header_fill = PatternFill(fill_type="solid", fgColor="D9D9D9")
    for cell in worksheet[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill

    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.freeze_panes = "A2"


def records_to_dataframe(
    records: Sequence[Mapping[str, Any]],
    columns: Sequence[str],
):
    import pandas as pd

    normalized = [{column: record.get(column) for column in columns} for record in records]
    df = pd.DataFrame(normalized, columns=list(columns))
    for column in df.columns:
        if column in INTEGER_COLUMNS:
            df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")
        elif column in FLOAT_COLUMNS:
            df[column] = pd.to_numeric(df[column], errors="coerce").astype("Float64")
        elif column in BOOLEAN_COLUMNS:
            df[column] = df[column].astype("boolean")
        elif column in TIMESTAMP_COLUMNS:
            df[column] = pd.to_datetime(df[column], utc=True, errors="coerce")
        elif column not in TIMESTAMP_COLUMNS:
            df[column] = df[column].astype("string")
    return df


def write_parquet_atomic(path: Path, df, *, write_excel: bool = True) -> None:
    import pandas as pd

    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_name(f".{path.name}.tmp")
    excel_path = _excel_sidecar_path(path)
    excel_temp_path = _excel_temp_path(excel_path) if write_excel else None
    output = _rounded_parquet_dataframe(df)
    try:
        try:
            output.to_parquet(temp_path, engine="pyarrow", index=False, compression="zstd")
        except Exception:
            output.to_parquet(temp_path, engine="pyarrow", index=False, compression="snappy")
        if write_excel and excel_temp_path is not None:
            with pd.ExcelWriter(excel_temp_path, engine="openpyxl") as writer:
                _excel_display_dataframe(output).to_excel(writer, index=False)
                _format_excel_worksheet(writer.book.active)
        _replace_generated_output(temp_path, path)
        if write_excel and excel_temp_path is not None:
            _replace_generated_output(excel_temp_path, excel_path)
        else:
            excel_path.unlink(missing_ok=True)
    except Exception as exc:
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass
        if excel_temp_path is not None:
            try:
                excel_temp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise AtomicWriteError(f"failed to write parquet/excel export for {path}: {exc}") from exc


def _export_dataframe(table_name: str, df):
    excluded_columns = EXPORT_EXCLUDED_COLUMNS.get(table_name)
    if not excluded_columns:
        return df
    columns_to_drop = [column for column in excluded_columns if column in df.columns]
    if not columns_to_drop:
        return df
    return df.drop(columns=columns_to_drop)


def write_dataset(output_dir: Path, tables: Mapping[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        write_parquet_atomic(output_dir / f"{name}.parquet", _export_dataframe(name, df))


def write_single_table_dataset(output_dir: Path, table_name: str, df) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    target_path = output_dir / f"{table_name}.parquet"
    target_excel_path = _excel_sidecar_path(target_path)
    for stale_path in [*output_dir.glob("*.parquet"), *output_dir.glob("*.xlsx")]:
        if stale_path not in {target_path, target_excel_path}:
            try:
                stale_path.unlink()
            except PermissionError:
                pass
    write_parquet_atomic(target_path, _export_dataframe(table_name, df))
