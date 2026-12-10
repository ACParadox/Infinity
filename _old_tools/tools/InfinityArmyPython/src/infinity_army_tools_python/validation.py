from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .errors import ValidationError
from .models import ValidationResult

METADATA_REQUIRED_KEYS = {
    "factions",
    "ammunitions",
    "weapons",
    "skills",
    "equips",
    "hack",
    "martialArts",
    "metachemistry",
    "booty",
}

METADATA_LIST_KEYS = METADATA_REQUIRED_KEYS
UNIT_REQUIRED_KEYS = {"version", "units", "filters"}
UNIT_OPTIONAL_KEYS = {
    "reinforcements",
    "resume",
    "fireteams",
    "relations",
    "specops",
    "fireteamChart",
}


def validate_metadata(payload: Mapping[str, Any]) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, Mapping):
        return ValidationResult(False, ("metadata payload must be a JSON object",))

    missing = sorted(METADATA_REQUIRED_KEYS - set(payload))
    if missing:
        errors.append(f"metadata missing required keys: {', '.join(missing)}")

    for key in sorted(METADATA_LIST_KEYS & set(payload)):
        if not isinstance(payload[key], list):
            errors.append(f"metadata key {key!r} must be a list")

    if isinstance(payload.get("factions"), list) and not payload["factions"]:
        errors.append("metadata factions list must not be empty")

    return ValidationResult(not errors, tuple(errors), tuple(warnings))


def validate_unit_list(payload: Mapping[str, Any]) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, Mapping):
        return ValidationResult(False, ("unit payload must be a JSON object",))

    missing = sorted(UNIT_REQUIRED_KEYS - set(payload))
    if missing:
        errors.append(f"unit payload missing required keys: {', '.join(missing)}")

    version = payload.get("version")
    if "version" in payload and not isinstance(version, str):
        errors.append("unit payload key 'version' must be a string")

    units = payload.get("units")
    if "units" in payload and not isinstance(units, list):
        errors.append("unit payload key 'units' must be a list")

    filters = payload.get("filters")
    if "filters" in payload and not isinstance(filters, Mapping):
        errors.append("unit payload key 'filters' must be an object")

    for key in sorted(UNIT_OPTIONAL_KEYS - set(payload)):
        warnings.append(f"optional key {key!r} is missing")

    return ValidationResult(not errors, tuple(errors), tuple(warnings))


def require_valid(result: ValidationResult) -> None:
    if not result.ok:
        raise ValidationError("; ".join(result.errors))

