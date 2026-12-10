from __future__ import annotations

import json

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")

from infinity_army_tools_python.measurements import (  # noqa: E402
    weapon_range_centimeters_to_inches,
)
from infinity_army_tools_python.weapon_analysis import (  # noqa: E402
    resolve_weapon_profile,
    simulate_unit_option_firefight,
    weapon_profiles_from_metadata,
    write_firefight_result,
)


def metadata_payload() -> dict:
    return {
        "factions": [{"id": 101, "parent": 101, "name": "PanOceania"}],
        "ammunitions": [
            {"id": 2, "name": "N"},
            {"id": 3, "name": "AP"},
            {"id": 9, "name": "DA"},
        ],
        "weapons": [
            {
                "id": 33,
                "type": "WEAPON",
                "name": "Combi Rifle",
                "ammunition": 2,
                "burst": "3",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {
                    "short": {"max": 40, "mod": "+3"},
                    "med": {"max": 80, "mod": "-3"},
                },
            },
            {
                "id": 44,
                "type": "WEAPON",
                "name": "MULTI Rifle",
                "mode": "Anti-materiel Mode",
                "ammunition": 9,
                "burst": "1",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "2",
                "properties": ["Anti-materiel"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
        ],
        "skills": [],
        "equips": [],
    }


def unit_profiles_df():
    return pd.DataFrame(
        [
            {
                "sectorial": "Vanilla PanOceania",
                "unit_id": 4,
                "option_id": 2,
                "isc": "Neoterra Bolts",
                "unit_option_name": "'BOLT': [Combi Rifle]",
                "option_name": "BOLT",
                "weapon_names_json": json.dumps(["Combi Rifle", "CC Weapon"]),
                "bs": 13,
                "cc": 16,
                "arm": 2,
                "bts": 6,
                "ph": 11,
                "w": 1,
                "is_structure": False,
            },
            {
                "sectorial": "Vanilla PanOceania",
                "unit_id": 9,
                "option_id": 10,
                "isc": "Orc Troops",
                "unit_option_name": "'ORC': [Combi Rifle]",
                "option_name": "ORC",
                "weapon_names_json": json.dumps(["Combi Rifle", "CC Weapon"]),
                "bs": 14,
                "cc": 18,
                "arm": 4,
                "bts": 6,
                "ph": 14,
                "w": 2,
                "is_structure": False,
            },
        ]
    )


def test_resolve_weapon_profile_supports_display_ammo_prefix() -> None:
    weapon = resolve_weapon_profile(metadata_payload(), "AP Combi Rifle")

    assert weapon.name == "AP Combi Rifle"
    assert weapon.saving == "ARM/2"
    assert weapon.ammunition[:2] == ("AP", "N")


def test_resolve_weapon_profile_supports_continuous_damage_property_prefix() -> None:
    weapon = resolve_weapon_profile(metadata_payload(), "Continuous Damage AP Combi Rifle")

    assert weapon.display_name == "Continuous Damage AP Combi Rifle"
    assert weapon.saving == "ARM/2"
    assert weapon.ammunition[:2] == ("AP", "N")
    assert weapon.is_continuous_damage


def test_weapon_profile_display_normalizes_continous_damage_typo() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 44,
            "type": "WEAPON",
            "name": "Red Fury",
            "ammunition": 2,
            "burst": "4",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Continous Damage"],
            "distance": {
                "short": {"max": 40, "mod": "+3"},
                "med": {"max": 80, "mod": "0"},
            },
        }
    )

    red_fury = next(weapon for weapon in weapon_profiles_from_metadata(metadata) if weapon.name == "Red Fury")
    modified_combi = resolve_weapon_profile(metadata, "Combi Rifle [Continous Damage]")

    assert red_fury.properties == ("Continuous Damage",)
    assert red_fury.is_continuous_damage
    assert modified_combi.display_name == "Combi Rifle [Continuous Damage]"
    assert modified_combi.properties[-1] == "Continuous Damage"


def test_weapon_range_bands_are_converted_to_inches() -> None:
    weapon = resolve_weapon_profile(metadata_payload(), "Combi Rifle")

    assert weapon.range_bands == ((16, 3), (32, -3))


def test_weapon_range_conversion_uses_eight_inch_bands() -> None:
    assert weapon_range_centimeters_to_inches(0) == 0
    assert weapon_range_centimeters_to_inches(20) == 8
    assert weapon_range_centimeters_to_inches(40) == 16
    assert weapon_range_centimeters_to_inches(120) == 48
    assert weapon_range_centimeters_to_inches(240) == 96
    assert weapon_range_centimeters_to_inches(10) == 8
    assert weapon_range_centimeters_to_inches(30) == 16


def test_simulate_unit_option_firefight_writes_valid_json(tmp_path) -> None:
    profiles = unit_profiles_df()
    reinf = profiles.iloc[[0]].copy()
    reinf["option_name"] = "BOLT REINF"
    reinf["unit_option_name"] = "'BOLT REINF': [Combi Rifle]"
    profiles = pd.concat([reinf, profiles], ignore_index=True)

    result = simulate_unit_option_firefight(
        metadata_payload(),
        profiles,
        active_unit="Bolt",
        active_option="BOLT",
        reactive_unit="Orc",
        active_weapon="Combi Rifle",
        reactive_weapon="Combi Rifle",
        distance=15,
        active_in_cover=True,
        reactive_in_cover=True,
    )

    assert result["active"]["success_value"] == 13
    assert result["reactive"]["success_value"] == 14
    assert result["result"]["active_hit_probability"] > 0

    summary = write_firefight_result(tmp_path, result)

    assert summary.ok
    saved = json.loads((tmp_path / "firefight_result.json").read_text(encoding="utf-8"))
    assert saved["active"]["unit"] == "'BOLT': [Combi Rifle]"


def test_simulate_unit_option_allows_external_active_weapon() -> None:
    result = simulate_unit_option_firefight(
        metadata_payload(),
        unit_profiles_df(),
        active_unit="Bolt",
        reactive_unit="Orc",
        active_weapon="MULTI Rifle",
        reactive_weapon="Combi Rifle",
    )

    assert result["active"]["weapon"]["name"] == "MULTI Rifle"
    assert result["result"]["active_hit_probability"] > 0


def test_simulate_unit_option_applies_x_visor_to_negative_range_mods() -> None:
    profiles = unit_profiles_df()
    profiles["skill_names_json"] = json.dumps([])
    profiles["equipment_names_json"] = json.dumps([])
    profiles.loc[0, "equipment_names_json"] = json.dumps(["X-Visor"])

    result = simulate_unit_option_firefight(
        metadata_payload(),
        profiles,
        active_unit="Bolt",
        reactive_unit="Orc",
        active_weapon="Combi Rifle",
        reactive_weapon="Combi Rifle",
        distance=32,
    )

    assert result["active"]["success_value"] == 10
    assert result["reactive"]["success_value"] == 8


def test_simulate_unit_option_still_rejects_external_reactive_weapon() -> None:
    with pytest.raises(ValueError, match="not on selected option"):
        simulate_unit_option_firefight(
            metadata_payload(),
            unit_profiles_df(),
            active_unit="Bolt",
            reactive_unit="Orc",
            active_weapon="Combi Rifle",
            reactive_weapon="MULTI Rifle",
        )
