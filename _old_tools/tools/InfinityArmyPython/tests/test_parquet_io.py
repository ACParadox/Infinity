from __future__ import annotations

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
pytest.importorskip("openpyxl")

from openpyxl import load_workbook  # noqa: E402

from infinity_army_tools_python.parquet_io import (  # noqa: E402
    TABLE_COLUMNS,
    records_to_dataframe,
    write_dataset,
    write_parquet_atomic,
    write_single_table_dataset,
)


def test_write_dataset_round_trips(tmp_path) -> None:
    df = records_to_dataframe(
        [
            {
                "game": "N5",
                "faction_id": 101,
                "parent_id": 101,
                "name": "PanOceania",
                "slug": "panoceania",
                "discontinued": False,
                "logo": "logo.svg",
                "is_vanilla": True,
            }
        ],
        TABLE_COLUMNS["factions"],
    )

    write_dataset(tmp_path, {"factions": df})

    loaded = pd.read_parquet(tmp_path / "factions.parquet")
    loaded_excel = pd.read_excel(tmp_path / "factions.xlsx")
    assert len(loaded) == 1
    assert len(loaded_excel) == 1
    assert loaded.iloc[0]["faction_id"] == 101
    assert loaded_excel.iloc[0]["faction_id"] == 101


def test_write_parquet_atomic_rounds_float_columns_to_two_decimals(tmp_path) -> None:
    df = pd.DataFrame(
        [
            {
                "name": "rounded",
                "value": 1.235,
                "score": 7.777,
            }
        ]
    )

    write_parquet_atomic(tmp_path / "rounded.parquet", df)

    loaded = pd.read_parquet(tmp_path / "rounded.parquet")
    loaded_excel = pd.read_excel(tmp_path / "rounded.xlsx")
    assert loaded.iloc[0]["value"] == 1.24
    assert loaded.iloc[0]["score"] == 7.78
    assert loaded_excel.iloc[0]["value"] == 1.24
    assert loaded_excel.iloc[0]["score"] == 7.78


def test_write_parquet_atomic_can_skip_excel_sidecar_and_remove_stale_file(tmp_path) -> None:
    df = pd.DataFrame([{"name": "parquet only", "value": 1}])
    stale_excel = tmp_path / "parquet_only.xlsx"
    stale_excel.write_bytes(b"stale")

    write_parquet_atomic(tmp_path / "parquet_only.parquet", df, write_excel=False)

    loaded = pd.read_parquet(tmp_path / "parquet_only.parquet")
    assert len(loaded) == 1
    assert loaded.iloc[0]["name"] == "parquet only"
    assert not stale_excel.exists()


def test_write_parquet_atomic_formats_excel_header_row(tmp_path) -> None:
    df = pd.DataFrame(
        [
            {
                "name": "formatted",
                "value": 1,
                "score": 2,
            }
        ]
    )

    write_parquet_atomic(tmp_path / "formatted.parquet", df)

    workbook = load_workbook(tmp_path / "formatted.xlsx")
    worksheet = workbook.active
    header_cells = list(worksheet[1])
    assert [cell.value for cell in header_cells] == ["name", "value", "score"]
    assert all(cell.font.bold for cell in header_cells)
    assert all(cell.fill.fill_type == "solid" for cell in header_cells)
    assert all(str(cell.fill.fgColor.rgb).endswith("D9D9D9") for cell in header_cells)
    assert all(cell.alignment.horizontal is None for cell in header_cells)
    assert worksheet.auto_filter.ref == "A1:C2"
    assert worksheet.freeze_panes == "A2"


def test_write_parquet_atomic_displays_inactive_symbiont_cost_swc_values_as_na_in_excel(tmp_path) -> None:
    df = pd.DataFrame(
        [
            {
                "profile_name": "Inactive Symbiont Armor",
                "points": None,
                "swc": "N/A",
                "predicted_swc": None,
                "delta_prediction": None,
                "swc_heuristic_rules_json": "N/A",
                "known_swc_exception": "N/A",
            },
            {
                "profile_name": "Active Symbiont Armor",
                "points": 12,
                "swc": "0",
                "predicted_swc": 0.0,
                "delta_prediction": 0.0,
                "swc_heuristic_rules_json": "[]",
                "known_swc_exception": "N/A",
            },
        ]
    )

    write_parquet_atomic(tmp_path / "symbiont.parquet", df)

    loaded = pd.read_parquet(tmp_path / "symbiont.parquet")
    assert pd.isna(loaded.iloc[0]["points"])
    assert pd.isna(loaded.iloc[0]["predicted_swc"])
    assert pd.isna(loaded.iloc[0]["delta_prediction"])

    workbook = load_workbook(tmp_path / "symbiont.xlsx")
    worksheet = workbook.active
    columns = [cell.value for cell in worksheet[1]]
    inactive_values = dict(zip(columns, [cell.value for cell in worksheet[2]], strict=True))
    for column in (
        "points",
        "swc",
        "predicted_swc",
        "delta_prediction",
        "swc_heuristic_rules_json",
        "known_swc_exception",
    ):
        assert inactive_values[column] == "N/A"


def test_unit_profiles_export_omits_unit_id_column(tmp_path) -> None:
    df = records_to_dataframe(
        [
            {
                "unit_id": 4,
                "faction": "PanOceania",
                "sectorial": "Vanilla PanOceania",
                "profile_name": "BOLT",
                "option_name": "BOLT",
                "unit_option_name": "BOLT",
                "option_id": 42,
            }
        ],
        TABLE_COLUMNS["unit_profiles"],
    )

    write_single_table_dataset(tmp_path, "unit_profiles", df)

    loaded = pd.read_parquet(tmp_path / "unit_profiles.parquet")
    loaded_excel = pd.read_excel(tmp_path / "unit_profiles.xlsx")
    assert "unit_id" in df.columns
    assert "unit_id" not in loaded.columns
    assert "unit_id" not in loaded_excel.columns
    assert loaded.loc[0, "option_id"] == 42
    assert loaded_excel.loc[0, "option_id"] == 42
    assert loaded.columns[0] == "faction"
