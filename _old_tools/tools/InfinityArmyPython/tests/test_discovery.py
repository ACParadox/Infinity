from __future__ import annotations

import json
from pathlib import Path

import pytest

from infinity_army_tools_python.discovery import (
    fallback_targets,
    merge_targets,
    targets_from_metadata,
)
from infinity_army_tools_python.errors import DiscoveryError
from infinity_army_tools_python.models import Target

FIXTURES = Path(__file__).parent / "fixtures"


def test_targets_are_discovered_from_metadata_and_container_is_skipped() -> None:
    metadata = json.loads((FIXTURES / "metadata_n5_minimal.json").read_text(encoding="utf-8"))
    targets = targets_from_metadata(metadata)

    assert [target.id for target in targets] == [101, 102]
    assert targets[0].name == "PanOceania"
    assert targets[1].discontinued is True


def test_named_non_faction_sectorials_are_excluded_from_metadata() -> None:
    metadata = {
        "factions": [
            {"id": 101, "parent": 101, "name": "PanOceania"},
            {"id": 108, "parent": None, "name": "Code: Capital"},
            {"id": 109, "parent": None, "name": "Daebak Force"},
            {"id": 110, "parent": None, "name": "L' Équipe Argent"},
            {"id": 111, "parent": None, "name": "Melek Reaction Group"},
            {"id": 112, "parent": None, "name": "Vipera Pursuit Force"},
            {"id": 113, "parent": None, "name": "The Exrah\xa0Comissariat"},
            {"id": 114, "parent": None, "name": "Ank Program"},
            {"id": 115, "parent": None, "name": "Deras kaar"},
            {"id": 116, "parent": None, "name": "Contracted Back-Up"},
            {"id": 117, "parent": None, "name": "CONTRACTED BACK-UP"},
            {"id": 118, "parent": None, "name": "Teams Gladius"},
            {"id": 119, "parent": None, "name": "Hayabusa"},
            {"id": 120, "parent": 901, "name": "Japanese Secessionist Army"},
            {"id": 121, "parent": 901, "name": "Spiral Corps"},
            {"id": 122, "parent": 901, "name": "Foreign Company"},
        ]
    }

    targets = targets_from_metadata(metadata)

    assert [target.id for target in targets] == [101]


def test_discontinued_can_be_excluded() -> None:
    metadata = json.loads((FIXTURES / "metadata_n5_minimal.json").read_text(encoding="utf-8"))
    targets = targets_from_metadata(metadata, include_discontinued=False)

    assert [target.id for target in targets] == [101]


def test_merge_targets_prefers_metadata_over_fallback() -> None:
    discovered = targets_from_metadata(json.loads((FIXTURES / "metadata_n5_minimal.json").read_text(encoding="utf-8")))
    merged = merge_targets(discovered, fallback_targets())
    by_id = {target.id: target for target in merged}

    assert by_id[101].source == "metadata"
    assert by_id[902].source == "fallback"
    assert 903 not in by_id
    assert 906 not in by_id
    assert 907 not in by_id
    assert merged == sorted(merged, key=lambda target: target.id)


@pytest.mark.parametrize(
    ("metadata", "message"),
    [
        ({}, "factions list"),
        ({"factions": ["not-an-object"]}, "JSON objects"),
        ({"factions": [{"id": "bad", "name": "Broken"}]}, "invalid faction entry"),
        ({"factions": [{"id": 1}]}, "invalid faction entry"),
    ],
)
def test_target_discovery_rejects_invalid_metadata(metadata: dict, message: str) -> None:
    with pytest.raises(DiscoveryError, match=message):
        targets_from_metadata(metadata)


def test_target_discovery_applies_ids_limits_and_discontinued_filters() -> None:
    metadata = {
        "factions": [
            {"id": 1, "name": "Allowed", "parent": "1", "discontinued": "unknown"},
            {"id": 2, "name": "Excluded by id"},
            {"id": 10001, "name": "Container"},
            {"id": 3, "name": "Retired", "discontinued": True},
        ]
    }

    targets = targets_from_metadata(metadata, include_discontinued=False, excluded_ids=frozenset({2}))

    assert [target.id for target in targets] == [1]
    assert targets[0].parent_id == 1
    assert targets[0].discontinued is None


def test_merge_targets_filters_excluded_names_and_discontinued_from_both_sources() -> None:
    fallback = [
        Target(10, "Fallback", None, source="fallback"),
        Target(11, "Code: Capital", None, source="fallback"),
        Target(12, "Retired", None, discontinued=True, source="fallback"),
    ]
    discovered = [
        Target(10, "Metadata", None),
        Target(13, "Daebak Force", None),
        Target(14, "Retired metadata", None, discontinued=True),
    ]

    merged = merge_targets(discovered, fallback, include_discontinued=False)

    assert [(target.id, target.name) for target in merged] == [(10, "Metadata")]
