"""Shared configuration and score-component helpers for derived roles."""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from typing import Any

from ..weapon_analysis import (
    _to_int,
)
from ..weapons_analysis_config import (
    DEFAULT_SIMULATION_ROLE_WEIGHTS,
)
from .core import (
    _has_killer_hacking_device_text,
    _has_regular_hacking_device_text,
    _is_tag,
    _json_names,
    _row_has_fireteam_access,
)
from .role_common import (
    _normalized_text,
    _score_component,
)


def _append_score_component(
    breakdown: list[dict[str, Any]],
    role_weights: Mapping[str, float],
    key: str,
    label: str,
    category: str,
) -> None:
    if component := _score_component(role_weights, key, label, category):
        breakdown.append(component)


def _capped_component_score(
    breakdown: Sequence[Mapping[str, Any]],
    *,
    category: str,
    cap: float,
) -> float:
    raw_score = sum(float(component.get("score") or 0.0) for component in breakdown if component.get("category") == category)
    return min(cap, raw_score)


def _simulation_role_weights(
    weights: Mapping[str, Mapping[str, Any]] | None,
) -> dict[str, dict[str, Any]]:
    resolved = {
        role_key: _copy_simulation_weight_mapping(role_weights)
        for role_key, role_weights in DEFAULT_SIMULATION_ROLE_WEIGHTS.items()
    }
    if weights is None:
        return resolved
    for role_key, role_weights in weights.items():
        if role_key not in resolved:
            continue
        _merge_simulation_weight_mapping(resolved[role_key], role_weights)
    return resolved


def _copy_simulation_weight_mapping(weights: Mapping[str, Any]) -> dict[str, Any]:
    copied: dict[str, Any] = {}
    for key, value in weights.items():
        copied[str(key)] = _copy_simulation_weight_mapping(value) if isinstance(value, Mapping) else value
    return copied


def _merge_simulation_weight_mapping(
    destination: dict[str, Any],
    overrides: Mapping[str, Any],
) -> None:
    for raw_key, value in overrides.items():
        key = str(raw_key)
        if isinstance(value, Mapping):
            current = destination.get(key)
            nested = _copy_simulation_weight_mapping(current) if isinstance(current, Mapping) else {}
            _merge_simulation_weight_mapping(nested, value)
            destination[key] = nested
            continue
        destination[key] = float(value)


def _is_mine_name(name: str) -> bool:
    normalized = _normalized_text(name)
    return ("mine" in normalized or "mines" in normalized or "cybermine" in normalized) and "mine dispenser" not in normalized


def _row_has_skill(row: Mapping[str, Any], skill: str) -> bool:
    skill_pattern = re.escape(_normalized_text(skill))
    return any(re.search(rf"\b{skill_pattern}\b", _normalized_text(name)) for name in _json_names(row, "skill_names_json"))


def _network_projector_names(
    row: Mapping[str, Any],
    columns: Sequence[str],
) -> tuple[str, ...]:
    names: list[str] = []
    for column in columns:
        names.extend(_normalized_text(name) for name in _json_names(row, column))
    return tuple(names)


def _network_has_exact_loadout_name(
    row: Mapping[str, Any],
    names: Sequence[str],
    *,
    columns: Sequence[str] = ("skill_names_json", "equipment_names_json", "weapon_names_json"),
) -> bool:
    wanted = {_normalized_text(name) for name in names}
    return any(name in wanted for name in _network_projector_names(row, columns))


def _network_has_deployable_repeater(row: Mapping[str, Any]) -> bool:
    return _network_has_exact_loadout_name(
        row,
        ("Deployable Repeater",),
        columns=("equipment_names_json", "weapon_names_json"),
    )


def _network_has_fastpanda(row: Mapping[str, Any]) -> bool:
    return _network_has_exact_loadout_name(
        row,
        ("FastPanda", "Fast Panda"),
        columns=("equipment_names_json", "weapon_names_json"),
    )


def _network_has_pitcher(row: Mapping[str, Any]) -> bool:
    return any("pitcher" in name for name in _network_projector_names(row, ("weapon_names_json",)))


def _network_has_fireteam_access(row: Mapping[str, Any]) -> bool:
    return not _is_tag(row) and _row_has_fireteam_access(row)


def _row_points_value(row: Mapping[str, Any]) -> int | None:
    for key in ("points", "pts", "cost"):
        points = _to_int(row.get(key))
        if points is not None:
            return points
    return None


def _network_is_hacker_or_killer_hacker(text: str) -> bool:
    return (
        _has_regular_hacking_device_text(text)
        or _has_killer_hacking_device_text(text)
        or "evo hacking device" in text
        or re.search(r"\bhacker\b", text) is not None
    )


def _binary_derived_role_score(
    role_weights: Mapping[str, Mapping[str, Any]],
    *,
    key: str,
    component: str,
    matches: bool,
) -> tuple[float, str | None, list[dict[str, Any]]]:
    if not matches:
        return 0.0, None, []
    score = max(0.0, min(10.0, float(role_weights.get(key, {}).get("score", 10.0))))
    return (
        score,
        component,
        [
            {
                "component": component,
                "category": "binary_role",
                "score": score,
            }
        ],
    )


__all__ = [
    "_append_score_component",
    "_capped_component_score",
    "_simulation_role_weights",
    "_copy_simulation_weight_mapping",
    "_merge_simulation_weight_mapping",
    "_is_mine_name",
    "_row_has_skill",
    "_network_projector_names",
    "_network_has_exact_loadout_name",
    "_network_has_deployable_repeater",
    "_network_has_fastpanda",
    "_network_has_pitcher",
    "_network_has_fireteam_access",
    "_row_points_value",
    "_network_is_hacker_or_killer_hacker",
    "_binary_derived_role_score",
]
