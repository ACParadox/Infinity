from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("pandas")

from infinity_army_tools_python.discovery import targets_from_metadata
from infinity_army_tools_python.normalize import normalize_all

FIXTURES = Path(__file__).parent / "fixtures"


def test_normalize_all_builds_expected_tables() -> None:
    metadata = json.loads((FIXTURES / "metadata_n5_minimal.json").read_text(encoding="utf-8"))
    units = json.loads((FIXTURES / "units_101_minimal.json").read_text(encoding="utf-8"))
    targets = targets_from_metadata(metadata)

    tables = normalize_all(metadata, {101: units}, targets)

    assert len(tables["factions"]) == 3
    assert len(tables["units"]) == 1
    assert len(tables["profile_groups"]) == 1
    assert len(tables["profiles"]) == 1
    assert len(tables["options"]) == 1
    assert len(tables["orders"]) == 1
    assert len(tables["unit_filter_items"]) == 7

    profile = tables["profiles"].iloc[0]
    assert profile["move_first"] == 4
    assert profile["move_second"] == 4
    assert not bool(profile["is_structure"])

    option_items = tables["option_items"]
    assert option_items.iloc[0]["item_kind"] == "weapon"
    assert option_items.iloc[0]["item_id"] == 33


def test_normalize_all_filters_units_not_in_current_target_factions() -> None:
    metadata = json.loads((FIXTURES / "metadata_n5_minimal.json").read_text(encoding="utf-8"))
    units = json.loads((FIXTURES / "units_101_minimal.json").read_text(encoding="utf-8"))
    empty_factions_unit = json.loads(json.dumps(units["units"][0]))
    empty_factions_unit["id"] = 9001
    empty_factions_unit["factions"] = []
    wrong_factions_unit = json.loads(json.dumps(units["units"][0]))
    wrong_factions_unit["id"] = 9002
    wrong_factions_unit["factions"] = [1102]
    units["units"].extend([empty_factions_unit, wrong_factions_unit])
    targets = targets_from_metadata(metadata)

    tables = normalize_all(metadata, {101: units}, targets)

    assert set(tables["units"]["unit_id"]) == {4}
