from __future__ import annotations

import json
from pathlib import Path

import pytest

from infinity_army_tools_python.errors import ValidationError
from infinity_army_tools_python.models import ValidationResult
from infinity_army_tools_python.validation import require_valid, validate_metadata, validate_unit_list

FIXTURES = Path(__file__).parent / "fixtures"


def load_fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def test_metadata_fixture_is_valid() -> None:
    result = validate_metadata(load_fixture("metadata_n5_minimal.json"))
    assert result.ok


def test_metadata_missing_required_keys_fails() -> None:
    result = validate_metadata({"factions": []})
    assert not result.ok
    assert "missing required keys" in result.errors[0]


def test_unit_fixture_is_valid() -> None:
    result = validate_unit_list(load_fixture("units_101_minimal.json"))
    assert result.ok


def test_unit_missing_required_keys_fails() -> None:
    result = validate_unit_list({"version": "x"})
    assert not result.ok
    assert "filters" in result.errors[0]
    assert "units" in result.errors[0]


def test_validation_rejects_non_objects_and_wrong_member_types() -> None:
    metadata_non_object = validate_metadata([])  # type: ignore[arg-type]
    unit_non_object = validate_unit_list([])  # type: ignore[arg-type]
    assert metadata_non_object.errors == ("metadata payload must be a JSON object",)
    assert unit_non_object.errors == ("unit payload must be a JSON object",)

    metadata = {
        key: []
        for key in ("factions", "ammunitions", "weapons", "skills", "equips", "hack", "martialArts", "metachemistry", "booty")
    }
    metadata["weapons"] = {}
    result = validate_metadata(metadata)
    assert "must be a list" in "; ".join(result.errors)
    assert "must not be empty" in "; ".join(result.errors)

    unit_result = validate_unit_list({"version": 5, "units": {}, "filters": []})
    assert not unit_result.ok
    assert len(unit_result.errors) == 3
    assert unit_result.warnings


def test_require_valid_raises_combined_errors_and_accepts_success() -> None:
    require_valid(ValidationResult(True))
    with pytest.raises(ValidationError, match="first; second"):
        require_valid(ValidationResult(False, ("first", "second")))
