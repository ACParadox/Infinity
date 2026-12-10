from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

import pytest

pytest.importorskip("pandas")

from infinity_army_tools_python.analysis import build_analysis_tables
from infinity_army_tools_python.config import (
    DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS,
)
from infinity_army_tools_python.discovery import targets_from_metadata

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(name: str):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def analysis_fixture_payloads():
    metadata = fixture("metadata_n5_minimal.json")
    units = fixture("units_101_minimal.json")

    metadata["weapons"][0].update(
        {
            "mode": "Shock Mode",
            "ammunition": "Shock",
            "burst": 3,
            "damage": 13,
            "saving": "ARM",
            "properties": ["Suppressive Fire"],
        }
    )
    metadata["weapons"].extend(
        [
            {
                "id": 5,
                "name": "CC Weapon",
                "properties": ["CC"],
            },
            {
                "id": 200,
                "name": "Mine",
                "properties": ["Deployable"],
            },
            {
                "id": 210,
                "name": "Smoke Grenades",
            },
            {
                "id": 211,
                "name": "Smoke Grenade Launcher",
            },
            {
                "id": 212,
                "name": "Eclipse Grenade",
            },
            {
                "id": 213,
                "name": "Eclipse Grenade Launcher",
            },
            {
                "id": 220,
                "name": "Pitcher",
            },
            {
                "id": 230,
                "name": "DA CC Weapon",
                "ammunition": "DA",
                "damage": 14,
                "properties": ["CC", "AP"],
            },
        ]
    )
    metadata["skills"].extend(
        [
            {"id": 201, "name": "BS Attack"},
            {"id": 240, "name": "CC Attack"},
            {"id": 300, "name": "Hackable"},
            {"id": 26, "name": "Chain of Command"},
            {"id": 49, "name": "Engineer"},
            {"id": 53, "name": "Doctor"},
            {"id": 59, "name": "Forward Observer"},
            {"id": 64, "name": "Paramedic"},
            {"id": 189, "name": "Specialist Operative"},
            {"id": 1000, "name": "Hacker"},
            {"id": 401, "name": "Super Jump"},
            {"id": 402, "name": "Climbing Plus"},
            {"id": 403, "name": "Parachutist"},
            {"id": 404, "name": "Combat Jump"},
            {"id": 405, "name": "Infiltration"},
            {"id": 406, "name": "Forward Deployment"},
            {"id": 501, "name": "No Wound Incapacitation"},
            {"id": 502, "name": "Dogged"},
            {"id": 503, "name": "Immunity"},
            {"id": 504, "name": "Mimetism"},
            {"id": 505, "name": "Camouflage"},
            {"id": 506, "name": "Sapper"},
            {"id": 507, "name": "Stealth"},
            {"id": 508, "name": "Natural Born Warrior"},
            {"id": 509, "name": "Remote Presence"},
            {"id": 510, "name": "Holoprojector"},
            {"id": 511, "name": "Tech-Recovery"},
            {"id": 512, "name": "Dodge"},
            {"id": 513, "name": "No Cover"},
            {"id": 514, "name": "Limited Cover"},
            {"id": 515, "name": "Exrah"},
            {"id": 516, "name": "Warhorse"},
            {"id": 517, "name": "Oblivion"},
            {"id": 518, "name": "Spotlight"},
            {"id": 519, "name": "Carbonite"},
            {"id": 520, "name": "Total Control"},
            {"id": 521, "name": "Trinity"},
            {"id": 522, "name": "Cybermask"},
            {"id": 523, "name": "Zero Pain"},
            {"id": 524, "name": "White Noise"},
            {"id": 525, "name": "Berserk"},
            {"id": 526, "name": "Martial Arts L3"},
        ]
    )
    metadata["equips"].append({"id": 101, "name": "Cube 2.0"})
    metadata["equips"].append({"id": 301, "name": "Hacking Device Plus"})
    metadata["equips"].append({"id": 302, "name": "Nanoscreen"})
    metadata["equips"].append({"id": 303, "name": "TinBot: Firewall (-3)"})
    metadata["equips"].append({"id": 304, "name": "ECM: Hacking (-3)"})
    metadata["equips"].append({"id": 305, "name": "Repeater"})
    metadata["equips"].append({"id": 306, "name": "Deployable Repeater"})
    metadata["equips"].append({"id": 307, "name": "Hacking Device"})
    metadata["equips"].append({"id": 308, "name": "Killer Hacking Device"})
    metadata["equips"].append({"id": 309, "name": "EVO Hacking Device"})
    units["filters"]["extras"] = [
        {"id": 249, "name": "AP", "type": "TEXT"},
        {"id": 375, "name": "Non Specialist", "type": "TEXT"},
    ]
    units["filters"]["chars"] = [
        {"id": 1, "name": "Cube"},
        {"id": 2, "name": "No Cube"},
        {"id": 20, "name": "Cube 2.0"},
        {"id": 21, "name": "Hackable"},
    ]

    option = units["units"][0]["profileGroups"][0]["options"][0]
    option["equip"] = [{"id": 100, "q": 1}, {"id": 101, "q": 1}]
    option["skills"] = [{"id": 162, "q": 1}, {"id": 201, "q": 1, "extra": [249]}, {"id": 300, "q": 1}]
    option["weapons"].append({"id": 200, "order": 2})
    option["swc"] = "+1"
    option["peripheral"] = [{"id": 8, "required": True, "q": 1, "item_kind": "unit"}]
    option["includes"] = [{"unit": 8, "required": True, "quantity": 1, "item_kind": "unit"}]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    profile["skills"].append({"id": 240, "q": 1, "extra": [249]})
    profile["weapons"] = [{"id": 5, "order": 1}]
    units["fireteams"] = [
        {
            "id": 1,
            "name": "Core",
            "unit": 4,
            "role": "member",
            "wildcard": True,
            "min": 1,
            "max": 5,
        },
        {
            "id": 2,
            "name": "Haris",
            "unit": 8,
            "role": "member",
            "wildcard": False,
            "min": 1,
            "max": 3,
        }
    ]
    units["units"][0]["relations"] = [
        {"unit": 8, "required": True, "quantity": 1, "item_kind": "unit"}
    ]
    peripheral_unit = deepcopy(units["units"][0])
    peripheral_unit.update(
        {
            "id": 8,
            "idArmy": 8,
            "canonical": 8,
            "isc": "FastPanda",
            "name": "FASTPANDA",
            "slug": "fastpanda",
            "factions": [101],
            "relations": [],
        }
    )
    peripheral_unit["profileGroups"][0]["id"] = 2
    peripheral_unit["profileGroups"][0]["profiles"][0].update(
        {
            "id": 2,
            "name": "FASTPANDA",
            "move": [15, 15],
            "bs": 0,
            "wip": 0,
            "str": True,
            "type": 5,
        }
    )
    peripheral_unit["profileGroups"][0]["options"][0].update(
        {
            "id": 8,
            "name": "FASTPANDA",
            "points": 0,
            "swc": "0",
            "peripheral": [],
            "includes": [],
        }
    )
    units["units"].append(peripheral_unit)

    return metadata, units


def test_build_analysis_tables_creates_profile_analysis_and_features() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    analysis = tables["unit_profiles"]
    assert len(analysis) == 2
    assert list(analysis.columns[:10]) == [
        "unit_id",
        "faction",
        "sectorial",
        "profile_name",
        "option_name",
        "unit_option_name",
        "option_id",
        "category",
        "type",
        "move_first",
    ]

    row = analysis[analysis["unit_id"] == 4].iloc[0]
    assert row["sectorial"] == "Vanilla PanOceania"
    assert row["faction"] == "PanOceania"
    assert row["unit_id"] == 4
    assert row["category"] == "Veteran Troops"
    assert row["type"] == "MI"
    assert (
        row["option_name"]
        == "BOLT [Regular, CC Attack [AP], BS Attack [AP], Hackable, MediKit, Cube 2.0]"
    )
    assert (
        row["unit_option_name"]
        == "'BOLT' [Regular, BS Attack [AP], Hackable, MediKit, Cube 2.0]: [AP Combi Rifle, Mine]"
    )
    assert row["swc"] == "-1"
    swc_index = list(analysis.columns).index("swc")
    assert list(analysis.columns)[swc_index + 1: swc_index + 5] == [
        "predicted_swc",
        "delta_prediction",
        "swc_heuristic_rules_json",
        "known_swc_exception",
    ]
    assert row["predicted_swc"] == pytest.approx(0.0)
    assert row["delta_prediction"] == pytest.approx(-1.0)
    assert json.loads(row["swc_heuristic_rules_json"]) == ["no_swc_heuristic_match_0_0"]
    assert row["known_swc_exception"] == "N/A"
    assert not bool(row["is_irregular"])
    assert not bool(row["is_impetuous"])
    assert not bool(row["is_peripheral"])
    assert list(analysis.columns)[list(analysis.columns).index("is_impetuous") + 1] == "is_peripheral"
    assert bool(row["has_cube"])
    assert not bool(row["is_hackable"])
    removed_score_columns = {
        "mobility_score",
        "survivability_score",
        "network_projection_score",
        "hacking_score",
        "killer_hacking_score",
        "close_combat",
        "specialist_score",
        "order_generation_score",
        "offensive_active_score",
        "offensive_aro_score",
        "shooting_score",
    }
    removed_band_columns = {
        "weapon_band_score_8",
        "weapon_band_score_16",
        "weapon_band_score_24",
        "weapon_band_score_32",
        "weapon_band_score_40",
        "weapon_band_score_48",
        "weapon_band_score_96",
    }
    assert removed_score_columns.isdisjoint(analysis.columns)
    assert removed_band_columns.isdisjoint(analysis.columns)
    assert "network" not in analysis.columns
    assert "Weapon Type" not in analysis.columns
    assert not bool(row["Deployed"])
    assert not bool(row["Hidden"])
    assert not bool(row["Mobile"])
    assert not bool(row["Vision Control"])
    assert not bool(row["Minelayer"])
    assert row["Leadership"] == ""
    assert row["Offense"] == ""
    assert row["Defense"] == ""
    assert row["ARO"] == ""

    assert "game" not in analysis.columns
    assert "source_file" not in analysis.columns
    assert "api_version" not in analysis.columns
    assert "id_army" not in analysis.columns
    assert "canonical" not in analysis.columns
    assert "slug" not in analysis.columns
    assert "name" not in analysis.columns
    assert "option_scope" not in analysis.columns
    assert "minis" not in analysis.columns
    assert "disabled" not in analysis.columns
    assert "skills_json" not in analysis.columns
    assert "equipment_json" not in analysis.columns
    assert "weapons_json" not in analysis.columns
    assert "orders_json" not in analysis.columns
    assert "has_peripheral" not in analysis.columns
    assert "has_fireteam_entry" not in analysis.columns
    assert "has_required_relation" not in analysis.columns
    assert "main_unit_json" not in analysis.columns
    assert "sectorial_id" not in analysis.columns
    assert "faction_id" not in analysis.columns
    assert "profile_group_id" not in analysis.columns
    assert "profile_id" not in analysis.columns
    assert "isc" not in analysis.columns
    assert "unit_factions_json" not in analysis.columns
    assert row["option_id"] == 2

    assert json.loads(row["weapon_names_json"]) == ["AP CC Weapon", "AP Combi Rifle", "Mine"]
    assert json.loads(row["skill_names_json"]) == [
        "Regular",
        "CC Attack [AP]",
        "Regular",
        "BS Attack [AP]",
        "Hackable",
    ]
    assert json.loads(row["equipment_names_json"]) == ["MediKit", "Cube 2.0"]
    assert json.loads(row["has_vision_control"]) == []

    peripherals = json.loads(row["peripherals_json"])
    assert peripherals[0]["unit_id"] == 8
    assert peripherals[0]["attributes"]["move"] == [15, 15]
    assert any(
        weapon["weapon_variant_key"].startswith("weapon:33|mode:shock_mode")
        for weapon in peripherals[0]["weapons"]
    )

    required_units = json.loads(row["required_units_json"])
    assert required_units[0]["unit_id"] == 8

    fireteams = json.loads(row["fireteams_json"])
    assert {item["fireteam_name"] for item in fireteams} == {"Core", "Haris"}
    assert all(item["match_reason"] == "wildcard_unit" for item in fireteams)

    peripheral_row = analysis[analysis["unit_id"] == 8].iloc[0]
    assert peripheral_row["type"] == "REM"
    assert bool(peripheral_row["is_structure"])
    assert bool(peripheral_row["is_peripheral"])
    assert not bool(peripheral_row["has_cube"])
    assert bool(peripheral_row["is_hackable"])
    parent_unit = json.loads(peripheral_row["parent_unit"])
    assert parent_unit["unit_id"] == 4


def test_unit_profile_swc_prediction_and_summary_columns() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["weapons"].extend(
        [
            {"id": 9101, "name": "Red Fury"},
            {"id": 9102, "name": "Smoke Grenades"},
        ]
    )
    metadata["skills"].extend(
        [
            {"id": 9103, "name": "Minelayer"},
            {"id": 9104, "name": "Tactical Awareness"},
            {"id": 9105, "name": "Lieutenant"},
            {"id": 9106, "name": "NCO"},
            {"id": 9107, "name": "Strategos L1"},
            {"id": 9108, "name": "Inspiring Leadership"},
            {"id": 9109, "name": "Counterintelligence"},
            {"id": 9110, "name": "Marksmanship"},
            {"id": 9111, "name": "Regeneration"},
            {"id": 9112, "name": "Neurocinetics"},
            {"id": 9113, "name": "Total Reaction"},
        ]
    )
    metadata["equips"].append({"id": 9114, "name": "Multispectral Visor L2"})
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["skills"] = [
        {
            "id": 201,
            "q": 1,
            "extra": [
                {"name": "-3"},
                {"name": "+1B"},
                {"name": "+1SD"},
                {"name": "Continous Damage"},
                {"name": "AP"},
                {"name": "T2"},
                {"name": "SR-1"},
            ],
        },
        {"id": 504, "q": 1, "extra": [{"name": "-3"}, {"name": "-6"}]},
        {
            "id": 503,
            "q": 1,
            "extra": [{"name": "ARM"}, {"name": "Enhanced"}, {"name": "AP"}],
        },
        {"id": 501, "q": 1},
        {"id": 502, "q": 1},
        {"id": 505, "q": 1},
        {"id": 509, "q": 1},
        {"id": 9111, "q": 1},
        {"id": 506, "q": 1},
        {"id": 9112, "q": 1},
        {"id": 9113, "q": 1},
    ]
    option["skills"] = [
        {"id": 9103, "q": 1},
        {"id": 406, "q": 1},
        {"id": 9104, "q": 1},
        {"id": 9105, "q": 1},
        {"id": 26, "q": 1},
        {"id": 516, "q": 1},
        {"id": 9106, "q": 1},
        {"id": 9107, "q": 1},
        {"id": 9108, "q": 1},
        {"id": 9109, "q": 1},
        {"id": 9110, "q": 1},
    ]
    option["equip"] = [{"id": 9114, "q": 1}, {"id": 302, "q": 1}]
    option["weapons"] = [{"id": 9101, "order": 1}, {"id": 9102, "order": 2}]
    option["swc"] = "1.5"

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert row["predicted_swc"] == pytest.approx(1.5)
    assert row["delta_prediction"] == pytest.approx(0.0)
    assert "generic_premium_weapon_1_5" in json.loads(row["swc_heuristic_rules_json"])
    assert "Weapon Type" not in tables["unit_profiles"].columns
    assert bool(row["Deployed"])
    assert bool(row["Hidden"])
    assert bool(row["Mobile"])
    assert bool(row["Vision Control"])
    assert bool(row["Minelayer"])
    assert (
        row["Leadership"]
        == "LT, CoC, Warhorse, NCO, Tacaware, Strategos, Inspiring Leadership, Counterintelligence"
    )
    expected_offense = (
        "MSV2, Marksmanship, BS Attack [-3], BS Attack [+1B], "
        "BS Attack [+1SD], BS Attack [Continuous Damage]"
    )
    assert row["Offense"] == expected_offense
    assert "BS Attack [AP]" not in row["Offense"]
    assert "BS Attack [T2]" not in row["Offense"]
    assert "BS Attack [SR-1]" not in row["Offense"]
    expected_defense = (
        "mim3, mim6, nanoscreen, Immunity (ARM), Immunity (Enhanced), "
        "Immunity (AP), Remote Presence, Regeneration, Camouflage, "
        "No Wound Incapacitation, Dogged"
    )
    assert row["Defense"] == expected_defense
    assert row["ARO"] == "Neurocinetics, Total Reaction, Sapper, BS Attack [+1SD]"


def test_missing_category_defaults_to_others() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    units_without_category = deepcopy(units)
    units_without_category["units"][0]["profileGroups"][0].pop("category")

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units_without_category},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert row["category"] == "Others"


def test_wulver_unit_info_does_not_inherit_hacking_device_from_wildcard_fireteam() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)

    wulver = deepcopy(units["units"][0])
    wulver.update(
        {
            "id": 253,
            "idArmy": 253,
            "canonical": 253,
            "isc": "9th Wulver Grenadiers",
            "name": "9th WULVER Grenadiers Reg.",
            "slug": "9th-wulver-grenadiers",
            "factions": [101],
            "relations": [],
        }
    )
    wulver_group = wulver["profileGroups"][0]
    wulver_group.update({"id": 1, "isc": "9th Wulver Grenadiers", "category": 2})
    wulver_profile = wulver_group["profiles"][0]
    wulver_profile.update(
        {
            "id": 1,
            "name": "9th WULVER Grenadiers Reg.",
            "equip": [],
            "skills": [],
            "weapons": [],
        }
    )
    wulver_option = wulver_group["options"][0]
    wulver_option.update(
        {
            "id": 1,
            "name": "WULVER",
            "equip": [],
            "skills": [],
            "weapons": [{"id": 33, "order": 1}],
            "points": 30,
            "swc": "0",
            "peripheral": [],
            "includes": [],
        }
    )

    isobel = deepcopy(wulver)
    isobel.update(
        {
            "id": 264,
            "idArmy": 264,
            "canonical": 264,
            "isc": "Volunteer Intel Isobel McGregor",
            "name": "VOLUNTEER INTEL ISOBEL McGREGOR",
            "slug": "volunteer-intel-isobel-mcgregor",
        }
    )
    isobel_group = isobel["profileGroups"][0]
    isobel_group.update({"id": 2, "isc": "Volunteer Intel Isobel McGregor"})
    isobel_group["profiles"][0].update({"id": 2, "name": "VOLUNTEER INTEL ISOBEL McGREGOR"})
    isobel_option = isobel_group["options"][0]
    isobel_option.update(
        {
            "id": 2,
            "name": "ISOBEL McGREGOR",
            "equip": [{"id": 307, "order": 1}],
            "skills": [{"id": 1000, "order": 1}],
            "points": 22,
            "swc": "0.5",
        }
    )

    units["units"] = [wulver, isobel]
    units["fireteams"] = []
    units["fireteamChart"] = {
        "teams": [
            {
                "name": "Caledonian Volunteers Fireteams",
                "type": ["CORE"],
                "units": [
                    {
                        "min": 0,
                        "max": 1,
                        "name": "ISOBEL McGREGOR",
                        "comment": " (Volunteer, Wulver)",
                        "slug": "volunteer-intel-isobel-mcgregor",
                    },
                    {
                        "min": 1,
                        "max": 5,
                        "name": "WULVER",
                        "comment": "",
                        "slug": "9th-wulver-grenadiers",
                    },
                ],
            }
        ]
    }

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )
    analysis = tables["unit_profiles"]
    wulver_row = analysis[analysis["profile_name"] == "9th WULVER Grenadiers Reg."].iloc[0]
    isobel_row = analysis[analysis["profile_name"] == "VOLUNTEER INTEL ISOBEL McGREGOR"].iloc[0]

    assert "Hacking Device" not in json.loads(wulver_row["equipment_names_json"])
    assert "Hacker" not in json.loads(wulver_row["skill_names_json"])
    assert "Hacking Device" in json.loads(isobel_row["equipment_names_json"])
    assert any("Wulver" in json.dumps(item) for item in json.loads(isobel_row["fireteams_json"]))


def test_same_unit_includes_populate_peripherals_required_parent_and_fireteams() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    main_unit = units["units"][0]
    main_unit["id"] = 1452
    main_unit["isc"] = "Team Sirius"
    main_unit["name"] = "TEAM SIRIUS"
    main_unit["slug"] = "team-sirius"
    main_group = main_unit["profileGroups"][0]
    main_group["isc"] = "Team Sirius"
    child_group = deepcopy(main_group)
    child_group["id"] = 2
    child_group["category"] = 2
    child_group["profiles"][0].update(
        {
            "id": 1,
            "name": "SIRIUSBOT",
            "type": 5,
            "str": True,
            "move": [15, 15],
        }
    )
    child_group["options"][0].update(
        {
            "id": 1,
            "name": "SIRIUSBOT",
            "points": 7,
            "weapons": [{"id": 33, "order": 1}],
            "peripheral": [],
            "includes": [],
        }
    )
    main_group["options"][0].update(
        {
            "id": 1,
            "name": "SIRIUS",
            "points": 20,
            "peripheral": [{"id": 233}],
            "includes": [{"q": 1, "group": 2, "option": 1}],
        }
    )
    main_unit["profileGroups"] = [main_group, child_group]
    units["units"] = [main_unit]
    units["fireteamChart"] = {
        "teams": [
            {
                "name": "Sirius Fireteams",
                "type": ["DUO", "HARIS"],
                "units": [
                    {
                        "min": 1,
                        "max": 2,
                        "name": "SIRIUS",
                        "comment": "",
                        "required": False,
                        "slug": "team-sirius",
                    }
                ],
            }
        ]
    }

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    analysis = tables["unit_profiles"]
    main_row = analysis[analysis["option_name"].str.startswith("SIRIUS [", na=False)].iloc[0]
    peripheral_row = analysis[
        analysis["option_name"].str.startswith("SIRIUSBOT [", na=False)
    ].iloc[0]

    peripherals = json.loads(main_row["peripherals_json"])
    required_units = json.loads(main_row["required_units_json"])
    fireteams = json.loads(main_row["fireteams_json"])
    parent_unit = json.loads(peripheral_row["parent_unit"])

    assert peripherals[0]["option_name"] == "SIRIUSBOT"
    assert required_units[0]["option_name"] == "SIRIUSBOT"
    assert parent_unit["option_name"] == "SIRIUS"
    assert json.loads(main_row["parent_unit"]) is None
    assert not bool(main_row["is_peripheral"])
    assert bool(peripheral_row["is_peripheral"])
    assert fireteams[0]["fireteam_name"] == "Sirius Fireteams"
    assert fireteams[0]["match_reason"] == "direct"


def test_top_level_required_relation_uses_highest_points_parent() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)

    main_option = units["units"][0]["profileGroups"][0]["options"][0]
    main_option["points"] = 24
    main_option["peripheral"] = []
    main_option["includes"] = []
    units["units"][0]["relations"] = []

    required_unit = units["units"][1]
    required_option = required_unit["profileGroups"][0]["options"][0]
    required_option["points"] = 6
    required_option["peripheral"] = []
    required_option["includes"] = []
    required_unit["relations"] = []

    units["relations"] = [{"units": [{"unit": 4}, {"unit": 8}], "min": 1, "max": 1, "group": False}]

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    analysis = tables["unit_profiles"]
    main_row = analysis[analysis["unit_id"] == 4].iloc[0]
    required_row = analysis[analysis["unit_id"] == 8].iloc[0]
    required_units = json.loads(required_row["required_units_json"])
    parent_unit = json.loads(required_row["parent_unit"])

    assert json.loads(main_row["parent_unit"]) is None
    assert parent_unit["unit_id"] == 4
    assert parent_unit["points"] == 24
    assert required_units[0]["unit_id"] == 4


def test_unit_profile_display_names_include_modifiers_and_dash_swc_is_zero() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    units["filters"]["extras"].extend(
        [
            {"id": 376, "name": "-3", "type": "TEXT"},
        ]
    )
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    metadata["equips"].append({"id": 310, "name": "Multispectral Visor L2"})
    profile["skills"] = [{"id": 504, "q": 1, "extra": [376]}]
    profile["weapons"] = []
    option["skills"] = [{"id": 505, "q": 1, "extra": [{"name": "State"}]}]
    option["equip"] = [
        {"id": 100, "q": 1, "extra": [{"name": "-3"}]},
        {"id": 310, "q": 1},
    ]
    option["weapons"] = [{"id": 33, "order": 1, "extra": [{"name": "+1B"}]}]
    option["swc"] = "-"

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert row["swc"] == "0"
    assert (
        row["unit_option_name"]
        == "'BOLT' [Mimetism [-3], Camouflage [State], MediKit [-3], Multispectral Visor L2]: [Combi Rifle [+1B]]"
    )
    assert json.loads(row["skill_names_json"]) == ["Mimetism [-3]", "Camouflage [State]"]
    assert json.loads(row["equipment_names_json"]) == ["MediKit [-3]", "Multispectral Visor L2"]
    assert json.loads(row["weapon_names_json"]) == ["Combi Rifle [+1B]"]


def test_unit_profile_name_strips_outer_spaces() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    profile["name"] = "  NEOTERRA BOLTS  "

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert row["profile_name"] == "NEOTERRA BOLTS"


def test_unit_option_name_always_includes_meaningful_non_sidearm_weapons() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["weapons"].extend(
        [
            {"id": 3401, "name": "Boarding Shotgun"},
            {"id": 3402, "name": "Pistol"},
            {"id": 3403, "name": "Drop Bears", "properties": ["Deployable"]},
            {"id": 3404, "name": "CrazyKoalas"},
            {"id": 3405, "name": "FastPandas"},
            {"id": 3406, "name": "Disco Baller"},
            {"id": 3407, "name": "Heavy Pistol"},
            {"id": 3408, "name": "Monofilament CC Weapon"},
            {"id": 3409, "name": "Chain Rifle", "properties": ["Direct Template"]},
            {"id": 3410, "name": "Shock Mines"},
            {"id": 3411, "name": "Dazer"},
            {"id": 3412, "name": "MadTraps"},
            {"id": 3413, "name": "Deployable Repeater"},
            {"id": 3414, "name": "WildParrot"},
            {"id": 3415, "name": "Jammer"},
        ]
    )
    option = units["units"][0]["profileGroups"][0]["options"][0]
    option["weapons"] = [
        {"id": 33, "order": 1},
        {"id": 3401, "order": 2},
        {"id": 3402, "order": 3},
        {"id": 3403, "order": 4},
        {"id": 3404, "order": 5},
        {"id": 3405, "order": 6},
        {"id": 220, "order": 7},
        {"id": 3406, "order": 8},
        {"id": 3407, "order": 9},
        {"id": 3408, "order": 10},
        {"id": 3409, "order": 11},
        {"id": 3410, "order": 12},
        {"id": 3411, "order": 13},
        {"id": 3412, "order": 14},
        {"id": 3413, "order": 15},
        {"id": 3414, "order": 16},
        {"id": 3415, "order": 17},
    ]

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert "Combi Rifle" in row["unit_option_name"]
    assert "Boarding Shotgun" in row["unit_option_name"]
    assert "Drop Bears" in row["unit_option_name"]
    assert "CrazyKoalas" in row["unit_option_name"]
    assert "FastPandas" in row["unit_option_name"]
    assert "Pitcher" in row["unit_option_name"]
    assert "Disco Baller" in row["unit_option_name"]
    assert "Heavy Pistol" in row["unit_option_name"]
    assert "Monofilament CC Weapon" in row["unit_option_name"]
    assert "Chain Rifle" in row["unit_option_name"]
    assert "Shock Mines" in row["unit_option_name"]
    assert "Dazer" in row["unit_option_name"]
    assert "MadTraps" in row["unit_option_name"]
    assert "Deployable Repeater" in row["unit_option_name"]
    assert "WildParrot" in row["unit_option_name"]
    assert "Jammer" in row["unit_option_name"]
    displayed_weapons = row["unit_option_name"].split(": [", 1)[1].rsplit("]", 1)[0].split(", ")
    assert "Pistol" not in displayed_weapons


def test_unit_option_name_includes_plain_parent_profile_skills() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["skills"].append({"id": 9110, "name": "Marksmanship"})
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    profile["skills"].append({"id": 9110, "q": 1})
    profile["skills"].append({"id": 516, "q": 1})

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert "Marksmanship" in row["option_name"]
    assert "Warhorse" in row["option_name"]
    assert "Marksmanship" in row["unit_option_name"]
    assert "Warhorse" not in row["unit_option_name"]


def test_unit_option_name_filters_parent_profile_skill_tags_without_option_skills() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["skills"].append({"id": 9110, "name": "Marksmanship"})
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["skills"] = [{"id": 9110, "q": 1}, {"id": 516, "q": 1}]
    option["skills"] = []

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert "Marksmanship" in row["unit_option_name"]
    assert "Warhorse" not in row["unit_option_name"]


def test_known_swc_exception_column_matches_configured_name_and_qualifiers() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["skills"].append({"id": 4607, "name": "Lieutenant (+1 Order)"})
    metadata["weapons"].append({"id": 4707, "name": "Red Fury"})
    metadata["skills"].append({"id": 4608, "name": "Minelayer"})
    metadata["weapons"].append({"id": 4708, "name": "Viral Pistol"})

    unit = units["units"][0]
    unit.update(
        {
            "id": 9001,
            "isc": "MOTORIZED BOUNTY HUNTER",
            "name": "MOTORIZED BOUNTY HUNTER",
            "factions": [101],
        }
    )
    profile = unit["profileGroups"][0]["profiles"][0]
    profile["name"] = "MOTORIZED BOUNTY HUNTER"
    option = unit["profileGroups"][0]["options"][0]
    option.update(
        {
            "name": "MOTORIZED BOUNTY HUNTER",
            "skills": [{"id": 4607, "q": 1, "order": 1}, {"id": 1000, "q": 1, "order": 2}],
            "orders": [{"type": "LIEUTENANT", "list": 0, "total": 1}],
            "weapons": [{"id": 4707, "order": 1}],
        }
    )

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions=(
            "MOTORIZED BOUNTY HUNTER, Red Fury",
            "MOTORIZED BOUNTY HUNTER, Lieutenant",
        ),
    )

    row = tables["unit_profiles"].iloc[0]
    assert row["known_swc_exception"] == "over_but_fair"

    for label in (
        "NA",
        "LT_super_rebate",
        "LT_rebate",
        "LT_surcharge",
        "super_rebate",
        "over_but_fair",
        "overcosted",
        "undercosted",
    ):
        labeled_tables = build_analysis_tables(
            metadata=metadata,
            unit_payloads={101: units},
            targets=targets,
            known_swc_exceptions={label: ("MOTORIZED BOUNTY HUNTER, Red Fury",)},
        )
        assert labeled_tables["unit_profiles"].iloc[0]["known_swc_exception"] == label

    skill_qualifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions=("MOTORIZED BOUNTY HUNTER, Hacker",),
    )
    assert skill_qualifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "over_but_fair"

    sectorial_qualifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={
            "overcosted": ("MOTORIZED BOUNTY HUNTER, Red Fury, in Vanilla PanOceania",)
        },
    )
    assert sectorial_qualifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "overcosted"

    bare_sectorial_qualifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={
            "overcosted": ("MOTORIZED BOUNTY HUNTER, Red Fury, Vanilla PanOceania",)
        },
    )
    assert bare_sectorial_qualifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "overcosted"

    sectorial_identifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={"overcosted": ("Vanilla PanOceania, Red Fury",)},
    )
    assert sectorial_identifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "overcosted"

    faction_identifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={"overcosted": ("PanOceania, Red Fury",)},
    )
    assert faction_identifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "N/A"

    profile["type"] = 4
    without_skill_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={
            "NA": ("MOTORIZED BOUNTY HUNTER, TAG, without Transmutation skill",)
        },
    )
    assert without_skill_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "NA"

    metadata["skills"].append({"id": 4609, "name": "Transmutation"})
    option["skills"].append({"id": 4609, "q": 1, "order": 3})
    with_skill_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={
            "NA": ("MOTORIZED BOUNTY HUNTER, TAG, without Transmutation skill",)
        },
    )
    assert with_skill_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "N/A"

    wrong_sectorial_qualifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={
            "overcosted": ("MOTORIZED BOUNTY HUNTER, Red Fury, in Vanilla Combined Army",)
        },
    )
    assert wrong_sectorial_qualifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "N/A"

    unit.update({"isc": "MOWANG", "name": "MOWANG"})
    profile["name"] = "MOWANG"
    option.update(
        {
            "name": "MOWANG",
            "skills": [{"id": 4607, "q": 1, "order": 1}],
            "orders": [{"type": "LIEUTENANT", "list": 0, "total": 1}],
            "weapons": [{"id": 4707, "order": 1}],
        }
    )
    accented_name_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions=("MÓWÁNG, Lieutenant, Red Fury",),
    )
    assert accented_name_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "over_but_fair"

    unit.update({"isc": "DRAAL", "name": "DRAAL"})
    profile["name"] = "DRAAL"
    option.update(
        {
            "name": "DRAAL",
            "skills": [{"id": 4608, "q": 1, "order": 1}],
            "orders": [],
            "weapons": [{"id": 4708, "order": 1}],
        }
    )
    compact_qualifier_tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions=("DRAAL, Mine Layer, Viral Pistol",),
    )
    assert compact_qualifier_tables["unit_profiles"].iloc[0]["known_swc_exception"] == "over_but_fair"


def test_inactive_symbiont_armor_profiles_hide_cost_and_swc_values() -> None:
    import pandas as pd

    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)

    unit = units["units"][0]
    profile = unit["profileGroups"][0]["profiles"][0]
    profile["name"] = "Inactive Symbiont Armor"
    option = unit["profileGroups"][0]["options"][0]
    option.update(
        {
            "name": "Inactive Symbiont Armor",
            "points": 12,
            "swc": "1",
            "weapons": [{"id": 33, "order": 1}],
        }
    )

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions={"overcosted": ("Inactive Symbiont Armor, AP Combi Rifle",)},
    )

    row = tables["unit_profiles"].iloc[0]
    assert row["profile_name"] == "Inactive Symbiont Armor"
    assert pd.isna(row["points"])
    assert row["swc"] == "N/A"
    assert pd.isna(row["predicted_swc"])
    assert pd.isna(row["delta_prediction"])
    assert row["swc_heuristic_rules_json"] == "N/A"
    assert row["known_swc_exception"] == "N/A"


def _default_known_swc_exception_cases() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    seen: set[str] = set()
    for label, patterns in DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS.items():
        for pattern in patterns:
            key = pattern.casefold()
            if key in seen:
                continue
            seen.add(key)
            cases.append((label, pattern))
    return cases


@pytest.mark.parametrize(("label", "pattern"), _default_known_swc_exception_cases())
def test_known_swc_exception_defaults_mark_matching_profiles(
    label: str,
    pattern: str,
) -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    unit_name, *qualifiers = [part.strip() for part in pattern.split(",") if part.strip()]
    unit = units["units"][0]
    unit.update({"id": 9801, "isc": unit_name, "name": unit_name, "factions": [101]})
    profile = unit["profileGroups"][0]["profiles"][0]
    profile["name"] = unit_name
    if any(qualifier.casefold() == "tag" for qualifier in qualifiers):
        profile["type"] = 4
    option = unit["profileGroups"][0]["options"][0]
    has_lieutenant_order = any(qualifier.casefold() == "lieutenant" for qualifier in qualifiers)
    option.update(
        {
            "name": unit_name,
            "weapons": [],
            "skills": [],
            "equip": [],
            "orders": [
                {
                    "type": "LIEUTENANT" if has_lieutenant_order else "REGULAR",
                    "list": 1,
                    "total": 1,
                }
            ],
        }
    )

    for index, qualifier in enumerate(qualifiers, start=1):
        if qualifier.casefold() == "lieutenant":
            continue
        if qualifier.casefold() == "tag":
            continue
        if qualifier.casefold().startswith("without "):
            continue
        weapon_id = 9800 + index
        metadata["weapons"].append({"id": weapon_id, "name": qualifier})
        option["weapons"].append({"id": weapon_id, "order": index})

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
        known_swc_exceptions=DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS,
    )

    row = tables["unit_profiles"].iloc[0]
    assert row["known_swc_exception"] == label, row["unit_option_name"]


def test_unit_profile_measurements_are_converted_to_inches() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    metadata["skills"].extend(
        [
            {"id": 4701, "name": "Forward Deployment"},
            {"id": 4702, "name": "Dodge"},
            {"id": 4703, "name": "Jump"},
            {"id": 4704, "name": "Combat Jump"},
            {"id": 4709, "name": "Climb"},
        ]
    )
    units["filters"]["extras"].extend(
        [
            {"id": 4705, "name": "20", "type": "TEXT"},
            {"id": 4706, "name": "+5 cm", "type": "TEXT"},
            {"id": 4707, "name": "+10", "type": "TEXT"},
            {"id": 4708, "name": "PH=15", "type": "TEXT"},
            {"id": 4711, "name": "+7.5", "type": "TEXT"},
            {"id": 4712, "name": "+3 in.5", "type": "TEXT"},
            {"id": 4713, "name": "PH=10", "type": "TEXT"},
        ]
    )
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["move"] = [20, 10]
    profile["skills"] = [
        {"id": 4701, "q": 1, "extra": [4705]},
        {"id": 4703, "q": 1, "extra": [4707]},
        {"id": 4704, "q": 1, "extra": [4708]},
        {"id": 4709, "q": 1, "extra": [4711]},
    ]
    option["skills"] = [
        {"id": 4702, "q": 1, "extra": [4706]},
        {"id": 4702, "q": 1, "extra": [4712]},
        {"id": 4702, "q": 1, "extra": [4713]},
    ]

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    skill_names = json.loads(row["skill_names_json"])
    assert row["move_first"] == 8
    assert row["move_second"] == 4
    assert "Forward Deployment [8 in]" in skill_names
    assert "Dodge [+2 in]" in skill_names
    assert "Dodge [+3 in]" in skill_names
    assert "Dodge [PH=10]" in skill_names
    assert "Jump [+4 in]" in skill_names
    assert "Climb [+3 in]" in skill_names
    assert "Combat Jump [PH=15]" in skill_names
    assert "in.5" not in json.dumps(skill_names)


def test_hatamoto_lieutenant_plus_order_swc_bonus_is_negative() -> None:
    metadata = fixture("metadata_n5_minimal.json")
    units = fixture("units_101_minimal.json")
    metadata["skills"].append({"id": 4607, "name": "Lieutenant (+1 Order)"})

    unit = units["units"][0]
    unit.update(
        {
            "id": 110201,
            "idArmy": 110201,
            "canonical": 110201,
            "isc": "Hatamoto Imperial Guard",
            "name": "HATAMOTO Imperial Guard",
            "slug": "hatamoto-imperial-guard",
            "factions": [101],
        }
    )
    profile_group = unit["profileGroups"][0]
    profile_group["isc"] = "Hatamoto Imperial Guard"
    profile = profile_group["profiles"][0]
    profile["id"] = 1102011
    profile["name"] = "HATAMOTO"
    option = profile_group["options"][0]
    option.update(
        {
            "id": 4,
            "name": "HATAMOTO",
            "points": 36,
            "swc": "+1",
            "orders": [
                {"type": "REGULAR", "list": 1, "total": 1},
                {"type": "LIEUTENANT", "list": 0, "total": 2},
            ],
            "skills": [{"id": 4607, "q": 1, "order": 1}],
            "weapons": [{"id": 33, "order": 1}],
        }
    )
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    rows = tables["unit_profiles"][
        tables["unit_profiles"]["profile_name"].eq("HATAMOTO")
        & tables["unit_profiles"]["unit_option_name"].str.contains("Lieutenant", na=False)
    ]
    assert len(rows) == 1
    row = rows.iloc[0]
    assert row["unit_option_name"] == "'HATAMOTO' [Lieutenant (+1 Order)]: [Combi Rifle]"
    assert row["points"] == 36
    assert row["swc"] == "-1"


def test_duplicate_raw_units_are_only_added_once() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    units_with_duplicate = deepcopy(units)
    units_with_duplicate["units"].append(deepcopy(units_with_duplicate["units"][0]))

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units_with_duplicate},
        targets=targets,
    )

    analysis = tables["unit_profiles"]
    assert len(analysis) == 2
    assert len(analysis[analysis["unit_id"] == 4]) == 1


def test_units_without_current_target_in_factions_are_filtered() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    units_with_strays = deepcopy(units)
    empty_factions_unit = deepcopy(units_with_strays["units"][0])
    empty_factions_unit["id"] = 9001
    empty_factions_unit["isc"] = "Empty Factions Stray"
    empty_factions_unit["factions"] = []
    wrong_factions_unit = deepcopy(units_with_strays["units"][0])
    wrong_factions_unit["id"] = 9002
    wrong_factions_unit["isc"] = "Wrong Factions Stray"
    wrong_factions_unit["factions"] = [1102]
    units_with_strays["units"].extend([empty_factions_unit, wrong_factions_unit])

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units_with_strays},
        targets=targets,
    )

    analysis = tables["unit_profiles"]
    assert set(analysis["unit_id"]) == {4, 8}


def test_classification_12_maps_to_garrison_troops() -> None:
    metadata, units = analysis_fixture_payloads()
    targets = targets_from_metadata(metadata, include_discontinued=False)
    units_with_classification_12 = deepcopy(units)
    units_with_classification_12["units"][0]["profileGroups"][0]["category"] = 12

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units_with_classification_12},
        targets=targets,
    )

    row = tables["unit_profiles"][tables["unit_profiles"]["unit_id"] == 4].iloc[0]
    assert row["category"] == "Garrison Troops"


@pytest.mark.parametrize(
    ("profile_type_id", "expected"),
    [
        (1, False),
        (2, False),
        (3, True),
        (4, True),
        (5, True),
        (6, False),
        (7, False),
        (8, True),
    ],
)
def test_is_hackable_is_derived_from_profile_type(profile_type_id: int, expected: bool) -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    profile["type"] = profile_type_id
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert bool(row["is_hackable"]) is expected


@pytest.mark.parametrize(
    ("skill_id", "location"),
    [
        (53, "profile"),
        (49, "option"),
        (59, "profile"),
        (1000, "option"),
        (64, "profile"),
        (189, "option"),
        (26, "profile"),
    ],
)
def test_is_specialist_is_true_for_specialist_profile_or_option_skill(
    skill_id: int,
    location: str,
) -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["skills"] = []
    option["skills"] = []
    if location == "profile":
        profile["skills"] = [{"id": skill_id, "q": 1}]
    else:
        option["skills"] = [{"id": skill_id, "q": 1}]
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert bool(row["is_specialist"]) is True


def test_chain_of_command_non_specialist_extra_does_not_count_as_specialist() -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["skills"] = []
    option["skills"] = [{"id": 26, "q": 1, "extra": [375]}]
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert bool(row["is_specialist"]) is False


def test_has_vision_control_lists_smoke_eclipse_and_white_noise_tools() -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["weapons"] = [{"id": 210, "order": 1}, {"id": 212, "order": 2}]
    option["weapons"] = [{"id": 211, "order": 1}, {"id": 213, "order": 2}]
    option["equip"] = [{"id": 301, "q": 1}]
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert json.loads(row["has_vision_control"]) == [
        "Smoke Grenades",
        "Smoke Grenade Launcher",
        "Eclipse Grenade",
        "Eclipse Grenade Launcher",
        "Hacking Device Plus",
        "White Noise",
    ]


def test_has_vision_control_uses_display_weapon_names_not_raw_payload_text() -> None:
    metadata, units = analysis_fixture_payloads()
    metadata["weapons"].append(
        {
            "id": 9901,
            "name": "Grenade Launcher",
            "properties": ["Smoke Grenade Launcher metadata noise"],
        }
    )
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["weapons"] = []
    option["weapons"] = [{"id": 9901, "order": 1}]
    option["equip"] = []
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert json.loads(row["weapon_names_json"]) == ["AP Grenade Launcher"]
    assert json.loads(row["has_vision_control"]) == []
    assert not bool(row["Vision Control"])


def test_has_vision_control_counts_displayed_third_smoke_launcher() -> None:
    metadata, units = analysis_fixture_payloads()
    metadata["weapons"].extend(
        [
            {"id": 9910, "name": "Rifle"},
            {"id": 9911, "name": "Grenade Launcher"},
            {"id": 9912, "name": "Smoke Grenade Launcher"},
        ]
    )
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["weapons"] = []
    option["weapons"] = [
        {"id": 9910, "order": 1},
        {"id": 9911, "order": 2},
        {"id": 9912, "order": 3},
    ]
    option["equip"] = []
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert "Smoke Grenade Launcher" in row["unit_option_name"]
    assert json.loads(row["has_vision_control"]) == ["Smoke Grenade Launcher"]
    assert bool(row["Vision Control"])


def test_has_vision_control_flags_spaced_disco_baller_and_displays_it() -> None:
    metadata, units = analysis_fixture_payloads()
    metadata["weapons"].append({"id": 9920, "name": "Disco Baller"})
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["weapons"] = []
    option["weapons"] = [
        {"id": 33, "order": 1},
        {"id": 34, "order": 2},
        {"id": 9920, "order": 3},
    ]
    option["equip"] = []
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert "Disco Baller" in row["unit_option_name"]
    assert json.loads(row["weapon_names_json"]) == [
        "AP Combi Rifle",
        "AP Disco Baller",
    ]
    assert json.loads(row["has_vision_control"]) == ["Disco Baller"]
    assert bool(row["Vision Control"])


def test_has_vision_control_flags_smoke_grenade_launcher_display_name() -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    profile = units["units"][0]["profileGroups"][0]["profiles"][0]
    option = units["units"][0]["profileGroups"][0]["options"][0]
    profile["weapons"] = []
    option["weapons"] = [{"id": 211, "order": 1}]
    option["equip"] = []
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert json.loads(row["weapon_names_json"]) == ["AP Smoke Grenade Launcher"]
    assert json.loads(row["has_vision_control"]) == ["Smoke Grenade Launcher"]
    assert bool(row["Vision Control"])


def test_has_cube_uses_characteristics_with_no_cube_precedence() -> None:
    metadata, units = analysis_fixture_payloads()
    units["units"] = units["units"][:1]
    unit = units["units"][0]
    profile = unit["profileGroups"][0]["profiles"][0]
    unit["filters"]["chars"] = [1, 2]
    profile["chars"] = [1, 2]
    profile["str"] = False
    targets = targets_from_metadata(metadata, include_discontinued=False)

    tables = build_analysis_tables(
        metadata=metadata,
        unit_payloads={101: units},
        targets=targets,
    )

    row = tables["unit_profiles"].iloc[0]
    assert not bool(row["has_cube"])
