from __future__ import annotations

import os

import pytest

from infinity_army_tools_python.api import InfinityArmyApiClient
from infinity_army_tools_python.discovery import targets_from_metadata
from infinity_army_tools_python.json_io import read_json, write_json_atomic
from infinity_army_tools_python.validation import validate_metadata, validate_unit_list

pytestmark = pytest.mark.integration


def skip_unless_live_api_enabled() -> None:
    if os.getenv("RUN_LIVE_ARMY_API_TESTS") != "1":
        pytest.skip("set RUN_LIVE_ARMY_API_TESTS=1 to call the live Army Builder API")


def test_live_army_builder_api_extracts_valid_metadata_and_units() -> None:
    skip_unless_live_api_enabled()

    client = InfinityArmyApiClient(timeout=30, retries=2)

    metadata = client.get_metadata()
    metadata_result = validate_metadata(metadata)
    assert metadata_result.ok, metadata_result.errors

    targets = targets_from_metadata(metadata, include_discontinued=False)
    assert targets

    target = next((item for item in targets if item.id == 101), targets[0])
    units = client.get_units(target.id)
    unit_result = validate_unit_list(units)
    assert unit_result.ok, unit_result.errors

    assert units["units"]
    assert any(str(unit.get("isc") or unit.get("name") or "").strip() for unit in units["units"])


def test_live_army_builder_api_saves_metadata_json_then_cleans_up(tmp_path) -> None:
    skip_unless_live_api_enabled()

    client = InfinityArmyApiClient(timeout=30, retries=2)
    output_path = tmp_path / "metadata.json"

    try:
        metadata = client.get_metadata()
        write_json_atomic(output_path, metadata, pretty=True)

        assert output_path.exists()
        saved_metadata = read_json(output_path)
        assert saved_metadata == metadata

        metadata_result = validate_metadata(saved_metadata)
        assert metadata_result.ok, metadata_result.errors
        assert saved_metadata["factions"]
    finally:
        output_path.unlink(missing_ok=True)

    assert not output_path.exists()


def test_live_army_builder_api_saves_one_faction_json_then_cleans_up(tmp_path) -> None:
    skip_unless_live_api_enabled()

    client = InfinityArmyApiClient(timeout=30, retries=2)
    metadata = client.get_metadata()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    target = next((item for item in targets if item.id == 101), targets[0])
    output_path = tmp_path / f"{target.id}.json"

    try:
        units = client.get_units(target.id)
        write_json_atomic(output_path, units, pretty=True)

        assert output_path.exists()
        saved_units = read_json(output_path)
        assert saved_units == units

        unit_result = validate_unit_list(saved_units)
        assert unit_result.ok, unit_result.errors
        assert saved_units["units"]
    finally:
        output_path.unlink(missing_ok=True)

    assert not output_path.exists()
