# tests/test_create_army_builder_info.py
from __future__ import annotations

import sys
from pathlib import Path
import dataclasses 
import json
import types

import pytest


ROOT = Path(__file__).resolve().parents[1]  # project root
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import create_army_builder_info as m  # type: ignore #noqa


def _patch_fake_abd(monkeypatch):
    """
    Patch m.abd with a minimal fake object model matching what load_all_armies()
    expects to construct: InfinityArmies, Unit, ProfileGroup, and metadata.sectorials.
    """

    @dataclasses.dataclass(frozen=True)
    class FakeSectorial:
        id: int
        name: str
        peripherals: dict = dataclasses.field(default_factory=dict)

    @dataclasses.dataclass
    class FakeMeta:
        sectorials: dict[int, FakeSectorial]

    @dataclasses.dataclass
    class FakeProfileGroup:
        id: int
        isc: str
        category: int
        profiles: list
        options: list

    @dataclasses.dataclass
    class FakeUnit:
        id: int
        canonical: int
        name: str
        isc: str
        slug: str
        sectorials: list
        profile_groups: list

    @dataclasses.dataclass
    class FakeInfinityArmies:
        meta: FakeMeta
        # deliberately omit these to test "ensure attributes exist" logic:
        # armies_by_sectorial, units_by_id, units_by_canonical

    m.abd = types.SimpleNamespace(
        InfinityArmies=FakeInfinityArmies,
        PeripheralCatalogEntry=object,
        InfinityMetadata=FakeMeta,
        Sectorial=FakeSectorial,
        Unit=FakeUnit,
        ProfileGroup=FakeProfileGroup,
    )

    # loader may call parse_profile/parse_option if profileGroups exist; keep safe
    monkeypatch.setattr(m, "parse_profile", lambda p, meta: p, raising=False)
    monkeypatch.setattr(m, "parse_option", lambda o, meta: o, raising=False)

    return FakeSectorial, FakeMeta


def test_load_all_armies_happy_path_groups_sectorials_and_indexes_units(monkeypatch, tmp_path: Path):
    FakeSectorial, FakeMeta = _patch_fake_abd(monkeypatch)

    # Patch parse_peripherals_from_filters
    monkeypatch.setattr(
        m,
        "parse_peripherals_from_filters",
        lambda filters: {123: {"id": 123, "name": "PeriphX"}
                         } if filters.get("has_periph") else {},
    )

    merged = [
        {
            "name": "O-12 Vanilla",
            "parent_name": "O-12",
            "filters": {"has_periph": True},
            "units": [
                {"id": 10, "canonical": 1001, "name": "U10",
                    "isc": "U10", "slug": "u10"},
                # include idArmy but also include id because current loader uses u["id"]
                {"id": 11, "idArmy": 11, "canonical": 1002,
                    "name": "U11", "isc": "U11", "slug": "u11"},
                {"id": 12, "canonical": 1003, "name": "U12",
                    "isc": "U12", "slug": "u12"},
            ],
        },
        {
            "name": "Starmada",
            "parent_name": "O-12",
            "filters": {"has_periph": False},
            "units": [
                # canonical collides with unit 10 -> list length should be 2
                {"id": 20, "canonical": 1001, "name": "U20",
                    "isc": "U20", "slug": "u20"},
            ],
        },
    ]

    input_file = tmp_path / "merged_army_builder.json"
    input_file.write_text(json.dumps(merged), encoding="utf-8")

    meta = FakeMeta(
        sectorials={
            1: FakeSectorial(id=1, name="O-12 Vanilla"),
            2: FakeSectorial(id=2, name="Starmada"),
        }
    )

    armies = m.load_all_armies(
        meta=meta, army_file=input_file, base_path=tmp_path)

    # sectorials stored as list per name
    assert hasattr(armies, "armies_by_sectorial")
    assert "O-12 Vanilla" in armies.armies_by_sectorial
    assert "Starmada" in armies.armies_by_sectorial
    assert isinstance(armies.armies_by_sectorial["O-12 Vanilla"], list)
    assert armies.armies_by_sectorial["O-12 Vanilla"][0]["parent_name"] == "O-12"

    # unit indexing: now Unit objects
    assert hasattr(armies, "units_by_id")
    assert armies.units_by_id[10].canonical == 1001
    assert armies.units_by_id[11].canonical == 1002
    assert armies.units_by_id[12].canonical == 1003
    assert armies.units_by_id[20].canonical == 1001

    assert hasattr(armies, "units_by_canonical")
    assert 1001 in armies.units_by_canonical
    assert len(armies.units_by_canonical[1001]) == 2  # unit 10 and unit 20

    # peripherals injected into matching meta.sectorials by *sectorial name*
    assert meta.sectorials[1].name == "O-12 Vanilla"
    assert meta.sectorials[1].peripherals  # non-empty from has_periph=True
    assert meta.sectorials[2].name == "Starmada"
    assert meta.sectorials[2].peripherals == {}  # unchanged


def test_load_all_armies_skips_non_dict_and_missing_keys(monkeypatch, tmp_path: Path):
    _, FakeMeta = _patch_fake_abd(monkeypatch)

    monkeypatch.setattr(
        m, "parse_peripherals_from_filters", lambda filters: {})

    merged = [
        "not a dict",
        {"parent_name": "O-12", "units": []},                  # missing name
        # missing parent_name
        {"name": "O-12 Vanilla", "units": []},
        {"name": "O-12 Vanilla", "parent_name": "O-12", "units": []},  # valid
    ]
    input_file = tmp_path / "merged.json"
    input_file.write_text(json.dumps(merged), encoding="utf-8")

    meta = FakeMeta(sectorials={})
    armies = m.load_all_armies(
        meta=meta, army_file=input_file, base_path=tmp_path)

    assert "O-12 Vanilla" in armies.armies_by_sectorial
    assert isinstance(armies.armies_by_sectorial["O-12 Vanilla"], list)
    assert len(armies.armies_by_sectorial["O-12 Vanilla"]) == 1
    assert armies.armies_by_sectorial["O-12 Vanilla"][0]["parent_name"] == "O-12"


def test_load_all_armies_keeps_sectorial_when_units_is_not_list(monkeypatch, tmp_path: Path):
    _, FakeMeta = _patch_fake_abd(monkeypatch)

    monkeypatch.setattr(
        m, "parse_peripherals_from_filters", lambda filters: {})

    merged = [
        {"name": "BadUnitsSectorial", "parent_name": "O-12", "units": {"oops": 1}},
    ]
    input_file = tmp_path / "merged.json"
    input_file.write_text(json.dumps(merged), encoding="utf-8")

    meta = FakeMeta(sectorials={})
    armies = m.load_all_armies(
        meta=meta, army_file=input_file, base_path=tmp_path)

    # sectorial stored (as list), but no unit indexing (units treated as empty list)
    assert "BadUnitsSectorial" in armies.armies_by_sectorial
    assert isinstance(armies.armies_by_sectorial["BadUnitsSectorial"], list)
    assert armies.armies_by_sectorial["BadUnitsSectorial"][0]["parent_name"] == "O-12"

    assert armies.units_by_id == {}
    assert armies.units_by_canonical == {}


def test_load_all_armies_raises_when_top_level_not_list(monkeypatch, tmp_path: Path):
    _, FakeMeta = _patch_fake_abd(monkeypatch)

    monkeypatch.setattr(
        m, "parse_peripherals_from_filters", lambda filters: {})

    input_file = tmp_path / "merged.json"
    input_file.write_text(json.dumps({"not": "a list"}), encoding="utf-8")

    meta = FakeMeta(sectorials={})
    with pytest.raises(TypeError):
        m.load_all_armies(meta=meta, army_file=input_file, base_path=tmp_path)
