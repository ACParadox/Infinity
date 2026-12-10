# tests/test_load_army_info_module.py
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict
from dataclasses import dataclass, field

import pandas as pd
import ast

from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]  # project root
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from load_army_info import build_options_df_from_sectorials  # type: ignore # noqa
import army_builder_dataclasses as abd # noqa
import load_army_info as lai # noqa
import create_army_builder_info as cabi # noqa
import load_army_info as m   # noqa

MODULE_PATH = Path(__file__).resolve().parents[1] / "load_army_info.py"
from load_army_info import build_options_df_from_sectorials # noqa 


@pytest.fixture
def make_weapon():
    """
    Factory for abd.Weapon with safe defaults for tests.
    Usage:
        w = make_weapon(name="Pistol")
        w = make_weapon(name="MULTI Rifle", mode="AP Mode", ammunition="AP", properties=["Suppressive Fire"])
    """
    def _make_weapon(
        *,
        id: int = 1,
        type: str = "BS",
        name: str = "Test Weapon",
        mode: str | None = None,
        ammunition: str = "N",
        burst: int = 1,
        damage: int = 0,
        saving: str = "-",
        savingNum: int = 0,
        properties: list[str] | None = None,
        distance: abd.WeaponRanges | None = None,
    ) -> abd.Weapon:
        return abd.Weapon(
            id=id,
            type=type,
            name=name,
            mode=mode,
            ammunition=ammunition,
            burst=burst,
            damage=damage,
            saving=saving,
            savingNum=savingNum,
            properties=[] if properties is None else properties,
            distance=abd.WeaponRanges() if distance is None else distance,
        )
    return _make_weapon


@pytest.fixture
def make_weapon_ref(make_weapon):
    """
    Factory for abd.WeaponRef.
    Usage:
        wr = make_weapon_ref(name="Pistol")
        wr = make_weapon_ref(name="MULTI Rifle", mode="AP Mode", ammunition="AP")
    """
    def _make_weapon_ref(*, order: int | None = None, **weapon_kwargs) -> abd.WeaponRef:
        return abd.WeaponRef(
            weapon=make_weapon(**weapon_kwargs),
            order=order,
        )
    return _make_weapon_ref

@pytest.fixture
def make_abd_option():
    def _make_abd_option(
        *,
        id: int = 1,
        name: str = "OPT",
        points: int = 0,
        swc: float = 0.0,
        minis: int = 1,
        disabled: bool = False,
        weapons=None,
        skills=None,
        equip=None,
        peripherals=None,
    ) -> abd.Option:
        return abd.Option(
            id=id,
            name=name,
            points=points,
            swc=swc,
            minis=minis,
            disabled=disabled,
            weapons=[] if weapons is None else weapons,
            skills=[] if skills is None else skills,
            equip=[] if equip is None else equip,
            peripherals=[] if peripherals is None else peripherals,
        )
    return _make_abd_option

def load_functions_only(module_path: Path) -> Dict[str, Any]:
    """
    Execute ONLY:
      - imports
      - function defs
      - class defs
    from a notebook-exported .py to avoid side-effects at import time.
    """
    src = module_path.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=str(module_path))

    allowed = (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)
    new_body = [n for n in tree.body if isinstance(n, allowed)]
    mod = ast.Module(body=new_body, type_ignores=[])

    ns: Dict[str, Any] = {"__file__": str(module_path)}
    code = compile(mod, filename=str(module_path), mode="exec")
    exec(code, ns, ns)
    return ns


@pytest.fixture(scope="module")
def modns() -> Dict[str, Any]:
    if not MODULE_PATH.exists():
        pytest.skip(f"MODULE_PATH does not exist: {MODULE_PATH}")
    return load_functions_only(MODULE_PATH)


# ----------------------------
# Tests
# ----------------------------

def test_normalize_name(modns: Dict[str, Any]):
    normalize_name = modns["normalize_name"]
    assert normalize_name("  Shukra [Chain of Command] ") == "shukra"
    assert normalize_name("MIMETISM [-3]") == "mimetism"


def test_describe_unit_option_dedupes_weapons_and_adds_tags(modns: Dict[str, Any], make_weapon_ref, make_abd_option):
    describe_unit_option = modns["describe_unit_option"]

    opt = make_abd_option(
        name="SHUKRA",
        weapons=[
            make_weapon_ref(name="MULTI Rifle", mode="AP Mode"),
            make_weapon_ref(name="MULTI Rifle", mode="Shock Mode"),
            make_weapon_ref(name="Pistol"),
        ],
        skills=[abd.SkillRef(skill=NamedEntity(id=1, name="Chain of Command")),
                abd.SkillRef(skill=NamedEntity(id=2, name="NCO"))],
        points=26,
        swc=0.0,
    )

    s = describe_unit_option(opt)
    assert "'SHUKRA'" in s
    assert "Chain of Command" in s
    assert "NCO" in s
    # weapon list should include MULTI Rifle once + Pistol
    assert "MULTI Rifle" in s
    assert s.count("MULTI Rifle") == 1
    assert "Pistol" in s


def test_weapon_cell_true_when_no_metadata(modns: Dict[str, Any], make_weapon_ref):
    _weapon_cell = modns["_weapon_cell"]

    wr = make_weapon_ref(name="Combi Rifle", mode=None,
                   ammunition="N", properties=[])
    assert _weapon_cell(wr) is True


def test_weapon_cell_includes_mode_ammo_props(modns: Dict[str, Any], make_weapon_ref):
    _weapon_cell = modns["_weapon_cell"]

    wr =make_weapon_ref(name="MULTI Rifle", mode="AP Mode",
                   ammunition="AP", properties=["Suppressive Fire"])
    cell = _weapon_cell(wr)
    assert isinstance(cell, str)
    assert "mode=AP Mode" in cell
    assert "ammo=AP" in cell
    assert "props=Suppressive Fire" in cell


def test_iter_sectorials_filters_missing_keys(modns: Dict[str, Any]):
    iter_sectorials = modns["iter_sectorials"]

    sectorials = [
        {"name": "O-12 Vanilla", "parent_name": "O-12"},
        {"name": "BadMissingParent"},
        {"parent_name": "BadMissingName"},
    ]
    out = list(iter_sectorials(sectorials))
    assert len(out) == 1
    assert out[0]["name"] == "O-12 Vanilla"


def test_iter_units_expects_units_dict_values(modns: Dict[str, Any]):
    iter_units = modns["iter_units"]

    # iter_units uses: units_dict = sectorial.get("units", {}) and yields units_dict.values()
    u1 = SimpleNamespace(name="Unit1")
    u2 = SimpleNamespace(name="Unit2")
    sectorial = {"units": {1: u1, 2: u2}}
    out = list(iter_units(sectorial))
    assert [u.name for u in out] == ["Unit1", "Unit2"]


def test_iter_option_rows_yields_rows_and_includes_classification_id(modns: Dict[str, Any], make_abd_option):
    iter_option_rows_from_sectorials = modns["iter_option_rows_from_sectorials"]

    profile = SimpleNamespace(
        name="PROFILE",
        type="LI",
        move=[10, 10],
        cc=10, bs=10, ph=10, wip=10, arm=1, bts=0, w=1, s=2, ava=1,
        skills=[],
        equip=[],
        peripherals=[],
    )

    opt = make_abd_option(
        name="OPT",
        weapons=[],
        skills=[],
        equip=[],
        points=10,
        swc=0.0,
        peripherals=[],
    )

    pg = SimpleNamespace(category=3, profiles=[profile], options=[opt])
    unit = SimpleNamespace(name="UNIT", profile_groups=[pg])

    sectorial = {
        "name": "O-12 Vanilla",
        "parent_name": "O-12",
        "units": {1: unit},
    }

    base, s_map, e_map, w_map = next(
        iter_option_rows_from_sectorials([sectorial]))

    assert base["faction_name"] == "O-12"
    assert base["sectorial_name"] == "O-12 Vanilla"
    assert base["unit_name"] == "UNIT"
    assert base["classification_id"] == 3
    # depends on your formatting
    assert base["option_raw_name"] == "OPT" or base["option_name"]

# ----------------------------
# Minimal stub objects
# ----------------------------



@dataclass
class Profile:
    name: str = "PROFILE"
    type: str = "LI"
    move: list[int] = (10, 10)
    cc: int = 10
    bs: int = 10
    ph: int = 10
    wip: int = 10
    arm: int = 1
    bts: int = 0
    w: int = 1
    s: int = 2
    ava: int = 1
    skills: list[Any] = None
    equip: list[Any] = None
    peripherals: list[Any] = None


# ----------------------------
# Helpers to build fake dataset
# ----------------------------

def make_minimal_sectorial(make_abd_option, make_weapon_ref):
    profile = Profile(
        skills=[],
        equip=[],
        peripherals=[],
    )

    option = make_abd_option(
        name="OPT",
        weapons=[make_weapon_ref(name="Combi Rifle")],
        skills=[],
        equip=[],
        peripherals=[],
    )

    pg = SimpleNamespace(
        category=3,
        profiles=[profile],
        options=[option],
    )

    unit = SimpleNamespace(
        name="UNIT",
        profile_groups=[pg],
    )

    return {
        "name": "O-12 Vanilla",
        "parent_name": "O-12",
        "units": {1: unit},
    }


def test_iter_units_with_dict_units():
    u1 = SimpleNamespace(name="Unit1")
    u2 = SimpleNamespace(name="Unit2")

    sectorial = {"units": {1: u1, 2: u2}}

    out = list(m.iter_units(sectorial))

    assert out == [u1, u2]


def test_iter_units_with_list_units():
    u1 = {"id": 1, "name": "Unit1"}
    u2 = {"id": 2, "name": "Unit2"}

    sectorial = {"units": [u1, u2]}

    out = list(m.iter_units(sectorial))

    assert out == [u1, u2]


def test_iter_units_missing_units_key_yields_nothing():
    sectorial = {}
    out = list(m.iter_units(sectorial))
    assert out == []


def test_iter_units_units_none_yields_nothing():
    sectorial = {"units": None}
    out = list(m.iter_units(sectorial))
    assert out == []


def test_iter_units_unknown_units_type_yields_nothing():
    sectorial = {"units": "not-a-dict-or-list"}
    out = list(m.iter_units(sectorial))
    assert out == []


def test_build_option_row_base_fields_and_has_peripheral(monkeypatch, make_abd_option):
    """
    Validates:
      - base contains faction/sectorial/unit/classification_id + profile/option scalar fields
      - has_peripheral is True if either profile_has_peripheral or option_has_peripheral True
      - option_name uses describe_unit_option(option)
    """
    # Force describe_unit_option stable output
    monkeypatch.setattr(m, "describe_unit_option",
                        lambda opt: f"DESC({opt.name})")

    profile = Profile(peripherals=[object()])  # profile_has_peripheral True
    option = make_abd_option(
        name="SHUKRA",
        points=26,
        swc=0.0,
        peripherals=[],  # option_has_peripheral False
    )

    base, skill_map, equip_map, weapon_map = m.build_option_row(
        faction_name="Aleph",
        sectorial_name="Aleph Vanilla",
        unit_name="Shukra CONSULTANTS",
        classification_id=3,
        extras_lookup={},  
        profile=profile,
        option=option,
    )

    assert base["faction_name"] == "Aleph"
    assert base["sectorial_name"] == "Aleph Vanilla"
    assert base["unit_name"] == "Shukra CONSULTANTS"
    assert base["classification_id"] == 3

    assert base["profile_name"] == "PROFILE"
    assert base["unit_type"] == "LI"
    assert base["points"] == 26
    assert base["swc"] == 0.0
    assert base["option_raw_name"] == "SHUKRA"
    assert base["option_name"] == "DESC(SHUKRA)"

    # has_peripheral should be True because profile has peripherals
    assert base["profile_has_peripheral"] is True
    assert base["option_has_peripheral"] is False
    assert base["has_peripheral"] is True

    assert isinstance(skill_map, dict)
    assert isinstance(equip_map, dict)
    assert isinstance(weapon_map, dict)


def test_build_option_row_merges_skills_option_overrides_profile(monkeypatch, make_abd_option):
    """
    If the same skill key exists in profile and option, option should override.
    """
    # Use real helper functions; only need describe_unit_option deterministic
    monkeypatch.setattr(m, "describe_unit_option", lambda opt: "DESC")

    # Same skill name on profile and option, different extras
    profile = Profile(skills=[abd.SkillRef(NamedEntity(name="Mimetism"), extra=[3])])
    option = make_abd_option(
        name="OPT",
        skills=[abd.SkillRef(NamedEntity(name="Mimetism"), extra=[6])],
    )

    base, skill_map, equip_map, weapon_map = m.build_option_row(
        faction_name="O-12",
        sectorial_name="O-12 Vanilla",
        unit_name="Unit",
        classification_id=10,
        extras_lookup={}, 
        profile=profile,
        option=option,
    )

    # _skill_cell returns stringified extra when present (not True)
    # profile would be "3", option should override to "6"
    assert skill_map["skill::Mimetism"] == "6"


def test_build_option_row_merges_equip_option_overrides_profile(monkeypatch , make_abd_option):
    """
    If the same equip key exists in profile and option, option should override.
    """
    monkeypatch.setattr(m, "describe_unit_option", lambda opt: "DESC")

    profile = Profile(equip=[abd.EquipRef(NamedEntity(name="Hacking Device"), extra="A")])
    option = make_abd_option(
        name="OPT",
        equip=[abd.EquipRef(NamedEntity(name="Hacking Device"), extra="B")],
    )

    base, skill_map, equip_map, weapon_map = m.build_option_row(
        faction_name="Nomads",
        sectorial_name="Bakunin",
        unit_name="Unit",
        classification_id=5,
        extras_lookup={}, 
        profile=profile,
        option=option,
    )

    assert equip_map["equip::Hacking Device"] == "B"


def test_build_option_row_weapon_map_from_option_only(monkeypatch , make_abd_option, make_weapon_ref):
    """
    Weapon columns are derived from option weapons only.
    """
    monkeypatch.setattr(m, "describe_unit_option", lambda opt: "DESC")

    option = make_abd_option(
        name="OPT",
        weapons=[
            make_weapon_ref(name="MULTI Rifle", mode="AP Mode", ammunition="AP", properties=["Suppressive Fire"]),
            make_weapon_ref(name="Pistol"),
        ],
    )
    profile = Profile()

    base, skill_map, equip_map, weapon_map = m.build_option_row(
        faction_name="Aleph",
        sectorial_name="Steel Phalanx",
        unit_name="Unit",
        classification_id=1,
        extras_lookup={}, 
        profile=profile,
        option=option,
    )

    assert "weapon::MULTI Rifle" in weapon_map
    assert isinstance(weapon_map["weapon::MULTI Rifle"], (str, bool))
    assert "weapon::Pistol" in weapon_map


def test_build_options_df_from_sectorials_not_empty(make_abd_option, make_weapon_ref):
    sectorials = [make_minimal_sectorial(make_abd_option, make_weapon_ref)]

    df = m.build_options_df_from_sectorials(sectorials)

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == 1
    assert "unit_name" in df.columns
    assert "option_name" in df.columns


def test_build_options_df_all_sectorials_not_empty(make_abd_option, make_weapon_ref):
    sectorial = make_minimal_sectorial(make_abd_option, make_weapon_ref)

    class FakeArmies:
        armies_by_sectorial = {
            "O-12 Vanilla": [sectorial]
        }

    df = m.build_options_df_all_sectorials(FakeArmies())

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == 1


def test_build_options_df_all_sectorials_handles_dict_values(modns: Dict[str, Any], make_abd_option):
    build_options_df_all_sectorials = modns["build_options_df_all_sectorials"]

    # Minimal sectorial that yields at least one row:
    # units must be dict -> iter_units uses .values()
    profile = SimpleNamespace(
        name="PROFILE",
        type="LI",
        move=[10, 10],
        cc=10, bs=10, ph=10, wip=10, arm=1, bts=0, w=1, s=2, ava=1,
        skills=[],
        equip=[],
        peripherals=[],
    )
    opt = make_abd_option(
        name="OPT",
        weapons=[],
        skills=[],
        equip=[],
        points=10,
        swc=0.0,
        peripherals=[],
    )
    pg = SimpleNamespace(category=3, profiles=[profile], options=[opt])
    unit = SimpleNamespace(name="UNIT", profile_groups=[pg])

    sectorial = {"name": "O-12 Vanilla",
                 "parent_name": "O-12", "units": {1: unit}}

    class FakeArmies:
        # value is dict (new shape)
        armies_by_sectorial = {"O-12 Vanilla": sectorial}

    df = build_options_df_all_sectorials(FakeArmies())

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == 1
    assert df.loc[0, "sectorial_name"] == "O-12 Vanilla"
    assert df.loc[0, "faction_name"] == "O-12"


def make_object_model_sectorial_parent_key(make_abd_option, make_weapon_ref) -> dict:
    # Profile (object-model style)
    profile = SimpleNamespace(
        name="PROFILE",
        type="LI",
        move=[10, 10],
        cc=10,
        bs=11,
        ph=12,
        wip=13,
        arm=1,
        bts=0,
        w=1,
        s=2,
        ava=1,
        skills=[],
        equip=[],
        peripherals=[],
    )

    # Option (object-model style)
    opt = make_abd_option(
        name="OPT",
        weapons=[make_weapon_ref(name="Combi Rifle")],
        skills=[],
        equip=[],
        points=10,
        swc=0.0,
        peripherals=[],
    )

    # ProfileGroup (object-model style)
    pg = SimpleNamespace(category=3, profiles=[profile], options=[opt])

    # Unit (object-model style)
    unit = SimpleNamespace(name="UNIT", profile_groups=[pg])

    # Sectorial dict uses parsed key "parent"
    return {
        "name": "O-12 Vanilla",
        "parent": "O-12",
        "units": {1: unit},
    }


def test_build_options_df_from_sectorials_not_empty_with_parent_key(make_abd_option, make_weapon_ref):
    sectorial = make_object_model_sectorial_parent_key(make_abd_option, make_weapon_ref)

    df = m.build_options_df_from_sectorials([sectorial])

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == 1
    assert df.loc[0, "sectorial_name"] == "O-12 Vanilla"
    assert df.loc[0, "faction_name"] == "O-12"
    assert df.loc[0, "unit_name"] == "UNIT"
    assert df.loc[0, "points"] == 10


def test_build_options_df_all_sectorials_not_empty_for_dict_storage(make_abd_option, make_weapon_ref):
    sectorial = make_object_model_sectorial_parent_key(make_abd_option, make_weapon_ref)

    class FakeArmies:
        # common post-fix shape: dict[str, dict]
        armies_by_sectorial = {"O-12 Vanilla": sectorial}

    df = m.build_options_df_all_sectorials(FakeArmies())

    assert isinstance(df, pd.DataFrame)
    assert not df.empty
    assert len(df) == 1



# ---- Minimal object-model stubs matching what your iterators/extractors expect ----
@dataclass(frozen=True)
class NamedEntity:
    id: int = 0
    name: str
   


@dataclass(frozen=True)
class ProfileGroup:
    category: int = 1
    profiles: list[Profile] = field(default_factory=list)
    options: list[abd.Option] = field(default_factory=list)


@dataclass(frozen=True)
class Unit:
    name: str = "Test Unit"
    profile_groups: list[ProfileGroup] = field(default_factory=list)


def test_skill_extra_id_is_mapped_to_extras_name_in_dataframe(make_abd_option):
    # Sectorial JSON fragment with filters.extras mapping
    sectorial = {
        "name": "Test Sectorial",
        "parent_name": "Test Faction",
        "filters": {
            "extras": [
                {"id": 246, "name": "+1 Order", "type": "TEXT"},
                {"id": 6, "name": "-3", "type": "TEXT"},
            ]
        },
        # Parsed/object-model units (your iter_units supports dict[int, Unit])
        "units": {
            1: Unit(
                name="Test Unit",
                profile_groups=[
                    ProfileGroup(
                        category=123,
                        profiles=[
                            Profile(
                                name="Main",
                                skills=[
                                    # should map to "+1 Order"
                                    abd.SkillRef(skill=NamedEntity(
                                        name="NCO"), extra=246),
                                    # unmapped -> "999"
                                    abd.SkillRef(skill=NamedEntity(
                                        name="Foo"), extra=999),
                                    abd.SkillRef(skill=NamedEntity(name="Bar"),
                                             extra=None),  # no extra -> True
                                ],
                            )
                        ],
                        options=[make_abd_option(name="Rifle", points=10, swc=0.0)]
                    )
                ],
            )
        },
    }

    df = build_options_df_from_sectorials([sectorial])

    assert not df.empty
    assert "skill::NCO" in df.columns
    assert "skill::Foo" in df.columns
    assert "skill::Bar" in df.columns

    # Row 0 corresponds to (profile x option) with one of each => 1 row
    assert df.loc[0, "skill::NCO"] == "+1 Order"
    assert df.loc[0, "skill::Foo"] == "999"
    assert df.loc[0, "skill::Bar"] is True


def test_skill_extra_list_is_mapped_to_extras_names_and_stringified(make_abd_option):
    sectorial = {
        "name": "Test Sectorial",
        "parent_name": "Test Faction",
        "filters": {
            "extras": [
                {"id": 6, "name": "-3", "type": "TEXT"},
                {"id": 7, "name": "-6", "type": "TEXT"},
            ]
        },
        "units": {
            1: Unit(
                name="Test Unit",
                profile_groups=[
                    ProfileGroup(
                        profiles=[
                            Profile(
                                skills=[
                                    abd.SkillRef(skill=NamedEntity(
                                        name="Mimetism"), extra=[6, 7])
                                ]
                            )
                        ],
                        options=[make_abd_option(name="Rifle")],
                    )
                ],
            )
        },
    }

    df = build_options_df_from_sectorials([sectorial])

    # With your _stringify_extra: list len>1 => json.dumps
    assert df.loc[0, "skill::Mimetism"] == '["-3", "-6"]'
