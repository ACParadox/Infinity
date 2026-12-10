from __future__ import annotations

import json

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")

from infinity_army_tools_python.all_weapon_analysis import TargetSpec  # noqa: E402
from infinity_army_tools_python.face_to_face_random import (  # noqa: E402
    DEFAULT_RANDOM_FACE_TO_FACE_TRIALS,
    _critical_values,
    default_face_to_face_output_dir,
    default_random_target_specs,
    roll_and_keep,
    simulate_random_face_to_face_record,
    simulate_random_face_to_face_records,
    write_random_face_to_face_parquet,
)


class FixedRng:
    def __init__(self, values: list[int]) -> None:
        self._values = iter(values)

    def randint(self, lower: int, upper: int) -> int:
        value = next(self._values)
        assert lower <= value <= upper
        return value


def test_default_face_to_face_output_dir_uses_weapon_raw_simulations(tmp_path) -> None:
    assert default_face_to_face_output_dir(tmp_path) == (
        tmp_path / "weapon_analysis" / "raw_simulations"
    )


def metadata_payload() -> dict:
    return {
        "factions": [{"id": 101, "parent": 101, "name": "PanOceania"}],
        "ammunitions": [{"id": 2, "name": "Normal"}],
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
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 44,
                "type": "WEAPON",
                "name": "MULTI Rifle",
                "ammunition": 2,
                "burst": "3",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 55,
                "type": "WEAPON",
                "name": "Heavy Machine Gun",
                "ammunition": 2,
                "burst": "4",
                "damage": "5",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {"med": {"max": 80, "mod": "+3"}},
            },
        ],
        "skills": [],
        "equips": [],
    }


def row(
    *,
    isc: str,
    option: str,
    unit_option: str,
    bs: int,
    arm: int,
    weapons: list[str] | None = None,
    type_: str = "LI",
    wounds: int = 1,
    fireteams: list[dict] | None = None,
) -> dict:
    return {
        "sectorial": "Vanilla PanOceania",
        "unit_id": abs(hash(unit_option)) % 10000,
        "option_id": abs(hash(option)) % 10000,
        "isc": isc,
        "option_name": option,
        "unit_option_name": unit_option,
        "type": type_,
        "bs": bs,
        "cc": 14,
        "arm": arm,
        "bts": 3,
        "ph": 11,
        "w": wounds,
        "is_structure": type_ == "TAG",
        "skill_names_json": json.dumps([]),
        "equipment_names_json": json.dumps([]),
        "weapon_names_json": json.dumps(weapons or ["Combi Rifle"]),
        "fireteams_json": json.dumps(fireteams or []),
    }


def unit_profiles_df():
    return pd.DataFrame(
        [
            row(
                isc="Fireflies Clandestine Demo Squad",
                option="FIREFLY",
                unit_option="'FIREFLY': [Combi Rifle]",
                bs=12,
                arm=2,
                fireteams=[{"fireteam_name": "Haris"}],
            ),
            row(
                isc="Fennec Fusiliers",
                option="FENNEC",
                unit_option="'FENNEC': [Combi Rifle]",
                bs=12,
                arm=0,
                fireteams=[{"fireteam_name": "Core"}],
            ),
            row(
                isc="Orc Troops",
                option="ORC",
                unit_option="'ORC': [MULTI Rifle]",
                weapons=["MULTI Rifle"],
                bs=14,
                arm=4,
                type_="HI",
                wounds=2,
                fireteams=[{"fireteam_name": "Core"}],
            ),
            row(
                isc="Squalos Mk-II",
                option="SQUALO",
                unit_option="'SQUALO': [Heavy Machine Gun]",
                weapons=["Heavy Machine Gun"],
                bs=15,
                arm=6,
                type_="TAG",
                wounds=3,
            ),
        ]
    )


def test_critical_values_above_twenty_wrap_to_twenty_and_low_values() -> None:
    assert _critical_values(13) == {13}
    assert _critical_values(23) == {1, 2, 3, 20}


def test_roll_and_keep_keeps_criticals_and_discards_special_die() -> None:
    raw, kept = roll_and_keep(FixedRng([13, 5, 19]), burst=2, special_dice=1, success_value=13)

    assert raw == (13, 5, 19)
    assert [(roll.value, roll.success, roll.critical) for roll in kept] == [
        (13, True, True),
        (5, True, False),
    ]


def test_roll_and_keep_discards_lowest_critical_when_every_die_is_critical() -> None:
    raw, kept = roll_and_keep(FixedRng([20, 1, 2]), burst=2, special_dice=1, success_value=23)

    assert raw == (20, 1, 2)
    assert [roll.value for roll in kept] == [20, 2]
    assert all(roll.critical for roll in kept)


def test_simulate_random_face_to_face_record_defaults_to_firefly_vs_fusilier() -> None:
    record = simulate_random_face_to_face_record(
        metadata_payload(),
        unit_profiles_df(),
        trials=20,
        seed=7,
    )

    assert record["main_isc"] == "Fireflies Clandestine Demo Squad"
    assert record["target_isc"] == "Fennec Fusiliers"
    assert record["main_weapon"] == "Combi Rifle"
    assert record["target_weapon"] == "Combi Rifle"
    assert record["main_special_dice"] == 1
    assert record["target_special_dice"] == 1
    assert 0 <= record["main_face_to_face_win_probability"] <= 1
    assert 0 <= record["target_face_to_face_win_probability"] <= 1


def test_default_random_face_to_face_records_use_four_target_profiles() -> None:
    records = simulate_random_face_to_face_records(
        metadata_payload(),
        unit_profiles_df(),
        trials=5,
        seed=7,
    )

    assert len(records) == 4
    assert [record["target_label"] for record in records] == [
        "Fusilier",
        "Firefly",
        "ORC Trooper",
        "Squalos",
    ]
    assert {record["target_isc"] for record in records} == {
        "Fennec Fusiliers",
        "Fireflies Clandestine Demo Squad",
        "Orc Troops",
        "Squalos Mk-II",
    }


def test_random_face_to_face_records_allow_custom_main_target_and_weapons() -> None:
    records = simulate_random_face_to_face_records(
        metadata_payload(),
        unit_profiles_df(),
        main_spec=TargetSpec("Main ORC", "Orc Troops", "ORC", "MULTI Rifle"),
        target_specs=(TargetSpec("Squalos HMG", "Squalos", "SQUALO", "Heavy Machine Gun"),),
        trials=5,
        seed=3,
    )

    assert len(records) == 1
    record = records[0]
    assert record["main_label"] == "Main ORC"
    assert record["main_isc"] == "Orc Troops"
    assert record["main_weapon"] == "MULTI Rifle"
    assert record["target_label"] == "Squalos HMG"
    assert record["target_isc"] == "Squalos Mk-II"
    assert record["target_weapon"] == "Heavy Machine Gun"


def test_random_face_to_face_allows_external_main_weapon() -> None:
    record = simulate_random_face_to_face_record(
        metadata_payload(),
        unit_profiles_df(),
        main_spec=TargetSpec("Main Firefly", "Fireflies Clandestine Demo Squad", "FIREFLY"),
        main_weapon="Heavy Machine Gun",
        target_spec=TargetSpec("Fusilier", "Fennec Fusiliers", "FENNEC", "Combi Rifle"),
        trials=5,
        seed=9,
    )

    assert record["main_isc"] == "Fireflies Clandestine Demo Squad"
    assert record["main_weapon"] == "Heavy Machine Gun"
    assert record["target_weapon"] == "Combi Rifle"


def test_default_random_face_to_face_trial_count_is_low_for_batches() -> None:
    assert DEFAULT_RANDOM_FACE_TO_FACE_TRIALS == 500


def test_default_random_face_to_face_targets_are_fusilier_firefly_orc_and_squalos() -> None:
    assert [spec.label for spec in default_random_target_specs()] == [
        "Fusilier",
        "Firefly",
        "ORC Trooper",
        "Squalos",
    ]


def test_simulate_random_face_to_face_rejects_zero_trials() -> None:
    with pytest.raises(ValueError, match="trials"):
        simulate_random_face_to_face_record(metadata_payload(), unit_profiles_df(), trials=0)


def test_write_random_face_to_face_parquet_creates_readable_file(tmp_path) -> None:
    records = simulate_random_face_to_face_records(
        metadata_payload(),
        unit_profiles_df(),
        trials=5,
        seed=3,
    )

    summary = write_random_face_to_face_parquet(tmp_path, records)

    assert summary.ok
    assert summary.row_count == 4
    assert summary.parquet_path == tmp_path / "face_to_face_simulation.parquet"
    loaded = pd.read_parquet(summary.parquet_path)
    assert len(loaded) == 4
    assert loaded.iloc[0]["main_isc"] == "Fireflies Clandestine Demo Squad"
