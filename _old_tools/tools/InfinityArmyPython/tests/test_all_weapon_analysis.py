from __future__ import annotations

import json

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")

import infinity_army_tools_python.all_weapon_analysis as awa  # noqa: E402
from infinity_army_tools_python.all_weapon_analysis import (  # noqa: E402
    ALL_WEAPON_SCORES_FILENAME,
    SIMULATION_SCORES_FILENAME,
    UNIT_WEAPON_BAND_SCORE_COLUMNS,
    UNIT_WEAPON_BAND_SCORES_FILENAME,
    StatBlockSpec,
    WeaponCategory,
    build_all_weapon_analysis_records,
    build_all_weapon_analysis_to_output,
    build_all_weapon_score_records,
    build_all_weapon_scores_to_output,
    build_simulation_score_records,
    build_simulation_scores_to_output,
    build_unit_weapon_band_score_records,
    build_unit_weapon_band_scores_to_output,
    clear_all_weapon_analysis_caches,
    default_all_weapon_analysis_dir,
    default_all_weapon_scores_dir,
    default_simulation_score_roles,
)
from infinity_army_tools_python.combat_analysis import core as combat_core  # noqa: E402
from infinity_army_tools_python.combat_analysis import support_roles, weapon_scores  # noqa: E402
from infinity_army_tools_python.firefight import (  # noqa: E402
    FighterProfile,
    FirefightResult,
    SideInput,
    WeaponProfile,
    clear_firefight_hash_table,
)
from infinity_army_tools_python.weapon_analysis import resolve_row_weapon  # noqa: E402


def metadata_payload() -> dict:
    return {
        "factions": [{"id": 101, "parent": 101, "name": "PanOceania"}],
        "ammunitions": [
            {"id": 2, "name": "N"},
            {"id": 3, "name": "AP"},
            {"id": 9, "name": "DA"},
            {"id": 21, "name": "Smoke"},
            {"id": 22, "name": "PARA"},
            {"id": 23, "name": "E/M"},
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
                "id": 2,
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
            {
                "id": 22,
                "type": "WEAPON",
                "name": "AP Heavy Machine Gun",
                "ammunition": 3,
                "burst": "4",
                "damage": "5",
                "saving": "ARM/2",
                "savingNum": "1",
                "properties": ["Suppressive Fire"],
                "distance": {"med": {"max": 80, "mod": "+3"}},
            },
            {
                "id": 44,
                "type": "WEAPON",
                "name": "MULTI Rifle",
                "mode": "Anti-Materiel Mode",
                "ammunition": 9,
                "burst": "1",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "2",
                "properties": ["Impact Template (Circular)", "State: Stunned"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 99,
                "type": "WEAPON",
                "name": "Smoke Grenade",
                "ammunition": 21,
                "burst": "1",
                "damage": "-",
                "saving": "-",
                "savingNum": "-",
                "properties": ["Targetless"],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 5,
                "type": "WEAPON",
                "name": "CC Weapon",
                "ammunition": 2,
                "burst": "1",
                "damage": "2",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["CC"],
                "distance": None,
            },
            {
                "id": 101,
                "type": "WEAPON",
                "name": "Adhesive Launcher Rifle",
                "ammunition": 22,
                "burst": "2",
                "damage": "-",
                "saving": "PH-6",
                "savingNum": "1",
                "properties": ["Non-lethal"],
                "distance": {
                    "short": {"max": 40, "mod": "+3"},
                    "med": {"max": 80, "mod": "-3"},
                },
            },
        ],
        "skills": [],
        "equips": [],
        "hack": [
            {
                "name": "Carbonite",
                "burst": "2",
                "damage": "7",
                "attack": "0",
                "special": "DA Ammo. State: IMM-B. Non-Lethal.",
                "devices": [100, 101],
                "target": ["TAG", "HI", "REM", "Hacker", "VH"],
                "extra": 13,
            },
            {
                "name": "Oblivion",
                "burst": "2",
                "damage": "4",
                "attack": "0",
                "special": "AP Ammo. Non-Lethal. State: ISOLATED.",
                "devices": [100, 101],
                "target": ["TAG", "HI", "REM", "Hacker", "VH"],
                "extra": 21,
            },
            {
                "name": "Spotlight",
                "burst": "2",
                "damage": "5",
                "attack": "0",
                "special": "AP Ammo. State: TARGETED. Non-Lethal.",
                "devices": [100, 101],
                "target": [],
                "extra": 14,
            },
            {
                "name": "Trinity",
                "burst": "3",
                "damage": "6",
                "attack": "+3",
                "special": "Target suffers 1 Wound for each failed SR.",
                "devices": [145],
                "target": ["Hacker"],
                "extra": 12,
            },
        ],
    }


def profile_attribute_metadata_payload() -> dict:
    payload = metadata_payload()
    payload["weapons"] = [
        *payload["weapons"],
        {
            "id": 84,
            "type": "WEAPON",
            "name": "Marksman Rifle",
            "ammunition": 2,
            "burst": "3",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Suppressive Fire"],
            "distance": {
                "short": {"max": 20, "mod": "-3"},
                "med": {"max": 60, "mod": "+3"},
                "long": {"max": 100, "mod": "-3"},
            },
        },
        {
            "id": 207,
            "type": "WEAPON",
            "name": "Thunderbolt",
            "ammunition": 2,
            "burst": "2",
            "damage": "6",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {
                "short": {"max": 20, "mod": "-3"},
                "med": {"max": 40, "mod": "0"},
                "long": {"max": 80, "mod": "+3"},
            },
        },
        {
            "id": 89,
            "type": "WEAPON",
            "name": "Heavy Rocket Launcher",
            "mode": "Hit Mode",
            "ammunition": 2,
            "burst": "2",
            "damage": "5",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Continous Damage"],
            "distance": {
                "short": {"max": 20, "mod": "-3"},
                "med": {"max": 40, "mod": "0"},
                "long": {"max": 80, "mod": "+3"},
            },
        },
        {
            "id": 58,
            "type": "WEAPON",
            "name": "Missile Launcher",
            "mode": "Hit Mode",
            "ammunition": 3,
            "burst": "1",
            "damage": "6",
            "saving": "ARM/2",
            "savingNum": "3",
            "properties": ["Anti-materiel"],
            "distance": {
                "short": {"max": 20, "mod": "-3"},
                "med": {"max": 60, "mod": "0"},
                "long": {"max": 100, "mod": "+3"},
            },
        },
        {
            "id": 166,
            "type": "WEAPON",
            "name": "Sniper Rifle",
            "ammunition": 8,
            "burst": "2",
            "damage": "5",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {
                "short": {"max": 8, "mod": "-3"},
                "med": {"max": 16, "mod": "0"},
                "long": {"max": 48, "mod": "+3"},
                "max": {"max": 96, "mod": "-3"},
            },
        },
        {
            "id": 411,
            "type": "WEAPON",
            "name": "Grenades",
            "ammunition": 2,
            "burst": "1",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Speculative Attack", "BS Weapon (PH)", "Impact Template (Circular)"],
            "distance": {
                "short": {"max": 8, "mod": "+3"},
                "med": {"max": 16, "mod": "-3"},
            },
        },
    ]
    return payload


def row(
    *,
    isc: str,
    option: str,
    unit_option: str,
    weapons: list[str],
    bs: int,
    arm: int,
    bts: int,
    wounds: int,
    type_: str = "LI",
    skills: list[str] | None = None,
    equipment: list[str] | None = None,
    fireteams: list[dict] | None = None,
) -> dict:
    return {
        "sectorial_id": 101,
        "sectorial": "Vanilla PanOceania",
        "faction_id": 101,
        "faction": "PanOceania",
        "unit_id": abs(hash(unit_option)) % 10000,
        "profile_id": abs(hash(f"{unit_option}:profile")) % 10000,
        "option_id": abs(hash(option)) % 10000,
        "isc": isc,
        "option_name": option,
        "unit_option_name": unit_option,
        "type": type_,
        "bs": bs,
        "cc": 14,
        "arm": arm,
        "bts": bts,
        "ph": 11,
        "wip": 12,
        "w": wounds,
        "is_structure": type_ == "TAG",
        "skill_names_json": json.dumps(skills or []),
        "equipment_names_json": json.dumps(equipment or []),
        "weapon_names_json": json.dumps(weapons),
        "fireteams_json": json.dumps(fireteams or []),
    }


def dummy_firefight_result(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    active_expected_wounds: float = 0.5,
    reactive_expected_wounds: float = 0.25,
) -> FirefightResult:
    return FirefightResult(
        active_name=active.name,
        reactive_name=reactive.name,
        orders=orders,
        active_hit_probability=0.4,
        reactive_hit_probability=0.2,
        active_win_probability=0.3,
        reactive_win_probability=0.1,
        face_to_face_tie_probability=0.6,
        active_expected_wounds=active_expected_wounds,
        reactive_expected_wounds=reactive_expected_wounds,
        active_chance_1_plus_wounds=min(1.0, active_expected_wounds),
        active_chance_2_plus_wounds=0.1 if active_expected_wounds >= 1.0 else 0.0,
        active_chance_3_plus_wounds=0.0,
        reactive_chance_1_plus_wounds=min(1.0, reactive_expected_wounds),
        reactive_chance_2_plus_wounds=0.1 if reactive_expected_wounds >= 1.0 else 0.0,
        reactive_chance_3_plus_wounds=0.0,
        neither_causes_wounds_probability=0.5,
        active_wound_distribution={0: 0.6, 1: 0.4},
        reactive_wound_distribution={0: 0.8, 1: 0.2},
        joint_wound_distribution={(0, 0): 0.5},
    )


def weapon_score_row(
    weapon_name: str,
    *,
    active: float,
    aro: float,
    active_short: float | None = None,
    active_medium: float | None = None,
    active_long: float | None = None,
    aro_short: float | None = None,
    aro_medium: float | None = None,
    aro_long: float | None = None,
) -> dict:
    return {
        "weapon_name": weapon_name,
        "active_short_range_score": active if active_short is None else active_short,
        "active_medium_range_score": active if active_medium is None else active_medium,
        "active_long_range_score": active if active_long is None else active_long,
        "aro_short_range_score": aro if aro_short is None else aro_short,
        "aro_medium_range_score": aro if aro_medium is None else aro_medium,
        "aro_long_range_score": aro if aro_long is None else aro_long,
    }


def unit_profiles_df():
    return pd.DataFrame(
        [
            row(
                isc="Orc Troops",
                option="ORC",
                unit_option="'ORC': [MULTI Rifle]",
                weapons=["MULTI Rifle", "CC Weapon"],
                bs=14,
                arm=4,
                bts=3,
                wounds=2,
                type_="HI",
                skills=["Marksmanship"],
                fireteams=[{"fireteam_name": "Core"}],
            ),
            row(
                isc="Fennec Fusiliers",
                option="FENNEC",
                unit_option="'FENNEC': [Combi Rifle]",
                weapons=["Combi Rifle", "CC Weapon"],
                bs=12,
                arm=0,
                bts=3,
                wounds=1,
                fireteams=[{"fireteam_name": "Core"}],
            ),
            row(
                isc="Fireflies Clandestine Demo Squad",
                option="FIREFLY",
                unit_option="'FIREFLY': [Combi Rifle]",
                weapons=["Combi Rifle", "CC Weapon"],
                bs=12,
                arm=2,
                bts=3,
                wounds=1,
                skills=["Mimetism"],
            ),
            row(
                isc="Squalos Mk-II",
                option="SQUALO",
                unit_option="'SQUALO': [Heavy Machine Gun]",
                weapons=["Heavy Machine Gun", "CC Weapon"],
                bs=15,
                arm=6,
                bts=6,
                wounds=3,
                type_="TAG",
            ),
        ]
    )


def test_default_profile_attribute_archetypes_match_requested_fake_profiles() -> None:
    active = awa.default_profile_attribute_active_archetypes()
    reactive = awa.default_profile_attribute_reactive_archetypes()

    assert [(item.role, item.stat_block.unit_type, item.weapon_name) for item in active] == [
        ("active", "LI", "Combi Rifle"),
        ("active", "LI", "Grenades"),
        ("active", "MI", "Marksman Rifle"),
        ("active", "HI", "Heavy Machine Gun"),
        ("active", "WB", "CC Weapon"),
    ]
    assert [(item.role, item.stat_block.unit_type, item.weapon_name) for item in reactive] == [
        ("reactive", "LI", "Thunderbolt"),
        ("reactive", "LI", "Grenades"),
        ("reactive", "MI", "Heavy Rocket Launcher"),
        ("reactive", "HI", "Missile Launcher"),
        ("reactive", "SK", "Sniper Rifle"),
        ("reactive", "WB", "CC Weapon"),
    ]
    assert {
        (
            item.stat_block.bs,
            item.stat_block.cc,
            item.stat_block.arm,
            item.stat_block.bts,
            item.stat_block.wounds,
        )
        for item in [*active, *reactive]
    } == {(10, 14, 0, 0, 1)}
    camo_aro = next(item for item in reactive if item.key == "reactive_sk_camo_sniper_rifle")
    plain_archetypes = [*active, *(item for item in reactive if item is not camo_aro)]
    assert all(not item.stat_block.skills and not item.stat_block.equipment for item in plain_archetypes)
    assert camo_aro.stat_block.skills == ("Camouflage", "Mimetism [-3]", "Hidden Deployment")
    assert not camo_aro.stat_block.equipment


def test_profile_attribute_weight_config_loads_score_weights(tmp_path) -> None:
    config_path = tmp_path / "profile_attribute_weight_config.json"
    config_path.write_text(
        json.dumps(
            {
                "baseline_profile": {"bs": 11, "cc": 16, "arm": 1, "bts": 2, "vita": 2},
                "combat_orders": 4,
                "normalization_max": 8,
                "partial_cover_probability": 0.6,
                "combat_rules": {
                    "hidden_deployment_aro_cover_removal_probability": 0.25,
                    "holoprojector_wrong_target_probability": 0.2,
                    "dogged_extra_wound_probability": 0.4,
                    "berserk_first_attack_use_probability": 0.7,
                    "triangulated_fire_use_probability": 0.6,
                    "active_albedo_minus3_plus3_probability": 0.3,
                },
                "exact_combination_budget": 123,
                "score_component_weights": {
                    "fight_win": 2.0,
                    "kill": 3.0,
                    "low_order_wounds": 4.0,
                    "survival": 5.0,
                },
                "feature_score_multipliers": {
                    "triangulated_fire": 0.25,
                    "marksmanship": 0.75,
                },
                "reconstitution_scoring": {
                    "p_attempt_recovery_default": 0.4,
                    "guts_event_probability": 0.25,
                },
            }
        ),
        encoding="utf-8",
    )

    config = awa.load_profile_attribute_weight_config(config_path)

    assert config["baseline_profile"] == {"bs": 11, "cc": 16, "arm": 1, "bts": 2, "vita": 2}
    assert config["combat_orders"] == 4
    assert config["normalization_max"] == 8
    assert config["partial_cover_probability"] == 0.6
    assert config["combat_rules"]["hidden_deployment_aro_cover_removal_probability"] == 0.25
    assert config["combat_rules"]["holoprojector_wrong_target_probability"] == 0.2
    assert config["combat_rules"]["dogged_extra_wound_probability"] == 0.4
    assert config["combat_rules"]["berserk_first_attack_use_probability"] == 0.7
    assert config["combat_rules"]["triangulated_fire_use_probability"] == 0.6
    assert config["combat_rules"]["active_albedo_minus3_plus3_probability"] == 0.3
    assert config["combat_rules"]["aro_bs_attack_minus3_vs_warhorse_probability"] == pytest.approx(1.0 / 8.0)
    assert config["exact_combination_budget"] == 123
    assert config["score_component_weights"]["survival"] == 5.0
    assert config["feature_score_multipliers"]["triangulated_fire"] == 0.25
    assert config["feature_score_multipliers"]["marksmanship"] == 0.75
    assert config["reconstitution_scoring"]["p_attempt_recovery_default"] == 0.4
    assert config["reconstitution_scoring"]["p_attempt_recovery_backline"] == pytest.approx(0.6)
    assert config["reconstitution_scoring"]["guts_event_probability"] == 0.25


def test_profile_attribute_feature_score_multiplier_discounts_weights() -> None:
    feature = awa.ProfileAttributeWeightFeature(
        key="triangulated_fire",
        label="Triangulated Fire",
        feature_type="skill",
        value="Triangulated Fire",
        outcomes=(awa.ProfileAttributeWeightOutcome(skills=("Triangulated Fire",)),),
    )
    subject_row = row(
        isc="Triangulators",
        option="TRIANGULATOR",
        unit_option="'TRIANGULATOR': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
    )
    subject_weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    subject = awa.Combatant(
        "Triangulator",
        subject_row,
        awa.profile_from_row(subject_row),
        subject_weapon,
        frozenset(),
        False,
    )
    baseline_metrics = {
        "fight_win_probability": 0.20,
        "kill_probability": 0.10,
        "low_order_wounds_per_order": 0.30,
        "survival_capacity": 0.40,
        "face_to_face_win_probability": 0.20,
        "opponent_wounds_per_order": 0.30,
    }
    modified_metrics = {
        "fight_win_probability": 0.30,
        "kill_probability": 0.20,
        "low_order_wounds_per_order": 0.50,
        "survival_capacity": 0.50,
        "face_to_face_win_probability": 0.30,
        "opponent_wounds_per_order": 0.20,
    }
    component_weights = {
        "fight_win": 1.0,
        "kill": 1.0,
        "low_order_wounds": 1.0,
        "survival": 1.0,
    }

    full = awa._profile_attribute_weight_record(
        feature_index=1,
        feature=feature,
        subject=subject,
        subject_role="active",
        baseline_metrics=baseline_metrics,
        modified_metrics=modified_metrics,
        component_weights=component_weights,
    )
    discounted = awa._profile_attribute_weight_record(
        feature_index=1,
        feature=feature,
        subject=subject,
        subject_role="active",
        baseline_metrics=baseline_metrics,
        modified_metrics=modified_metrics,
        component_weights=component_weights,
        feature_score_multipliers={"triangulated_fire": 0.25},
    )

    assert discounted["feature_score_multiplier"] == 0.25
    assert discounted["fight_win_delta"] == pytest.approx(full["fight_win_delta"])
    assert discounted["kill_delta"] == pytest.approx(full["kill_delta"])
    assert discounted["low_order_wounds_delta"] == pytest.approx(full["low_order_wounds_delta"])
    assert discounted["survival_delta"] == pytest.approx(full["survival_delta"])
    assert discounted["fight_win_weight"] == pytest.approx(full["fight_win_weight"] * 0.25)
    assert discounted["kill_weight"] == pytest.approx(full["kill_weight"] * 0.25)
    assert discounted["low_order_wounds_weight"] == pytest.approx(full["low_order_wounds_weight"] * 0.25)
    assert discounted["survival_weight"] == pytest.approx(full["survival_weight"] * 0.25)
    assert discounted["score_weight"] == pytest.approx(full["score_weight"] * 0.25)


def test_metadata_weapon_by_name_prefers_exact_weapon_over_ammo_prefix_match() -> None:
    weapon = awa._metadata_weapon_by_name(awa.weapon_profiles_from_metadata(metadata_payload()), "Heavy Machine Gun")

    assert weapon.name == "Heavy Machine Gun"
    assert weapon.ammunition == ("N",)


def test_default_profile_attribute_features_include_requested_skill_models() -> None:
    features = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}

    assert {
        "bs_10",
        "bs_15",
        "ph_grenade_10",
        "ph_grenade_17",
        "wip_doc_10",
        "wip_doc_17",
        "wip_eng_10",
        "wip_eng_17",
        "cc_10",
        "cc_25",
        "arm_0",
        "arm_10",
    } <= set(features)
    assert "bs_16" not in features
    assert features["ph_grenade_13"].label == "PH (grenade) 13"
    assert features["ph_grenade_13"].outcomes[0].ph == 13
    assert features["ph_grenade_13"].outcomes[0].weapon_scope == "attack_ph"
    assert features["wip_doc_15"].label == "WIP (Doc) 15"
    assert features["wip_doc_15"].heuristic == "wip_doctor"
    assert features["wip_eng_15"].label == "WIP (Eng) 15"
    assert features["wip_eng_15"].heuristic == "wip_engineer"
    assert features["cc_25"].label == "CC 25"
    assert features["cc_25"].outcomes[0].cc == 25
    assert features["cc_25"].outcomes[0].weapon_scope == "cc"
    assert features["arm_10"].label == "ARM 10"
    assert features["dogged"].label == "Dogged"
    assert features["dogged"].outcomes[0].skills == ("Dogged",)
    assert features["vita_str_4_or_3_nwi"].label == "VITA/STR 4 or 3 + NWI"
    assert features["vita_str_4_or_3_nwi"].outcomes[0].wounds == 4
    assert features["msv1"].outcomes[0].skills == ("Multispectral Visor L1",)
    assert features["msv2_msv3"].outcomes[0].skills == ("Multispectral Visor L2",)
    assert features["albedo_3"].outcomes[0].skills == ("Albedo [-3]",)
    assert features["mimetism_minus_6"].outcomes[0].skills == ("Mimetism [-6]",)
    assert features["marksmanship"].outcomes[0].skills == ("Marksmanship",)
    assert features["nanoscreen"].outcomes[0].equipment == ("Nanoscreen",)
    assert features["triangulated_fire"].outcomes[0].skills == ("Triangulated Fire",)
    assert {
        "bs_attack_ammo_t2",
        "bs_attack_ammo_ap",
        "bs_attack_ammo_viral",
        "bs_attack_ammo_da",
        "bs_attack_ammo_exp",
    } <= set(features)
    assert features["bs_attack_plus_1b"].outcomes[0].weapon_scope == "non_cc"
    assert {
        "martial_arts_l1",
        "martial_arts_l2",
        "martial_arts_l3",
        "martial_arts_l4",
        "martial_arts_l5",
        "natural_born_warrior",
        "cc_attack_plus_1b",
        "cc_attack_plus_3",
        "cc_attack_plus_9",
        "cc_attack_minus_3",
        "cc_attack_minus_6",
        "cc_attack_antimaterial",
        "cc_attack_ap",
        "cc_attack_continuous_damage",
        "cc_attack_shock",
        "berserk_plus_3",
        "berserk_plus_6",
        "hidden_deployment",
        "impersonation",
        "holoprojector",
        "sapper",
        "limited_cover",
        "no_cover",
        "cube",
        "remote_presence",
        "regeneration",
        "technorganic",
        "doctor",
        "doctor_2w",
        "doctor_reroll_wip_13",
        "paramedic_medikit",
        "engineer",
        "gizmokit",
        "courage",
        "religious_troop",
    } <= set(features)
    assert features["martial_arts_l5"].outcomes[0].skills == ("Martial Arts L5",)
    assert features["cc_attack_ap"].outcomes[0].bonus_ammo == "AP"
    assert features["cc_attack_ap"].outcomes[0].weapon_scope == "cc"
    assert features["cc_attack_continuous_damage"].outcomes[0].bonus_ammo == "Continuous Damage"
    assert features["berserk_plus_3"].outcomes[0].probability == pytest.approx(1.0)
    assert features["berserk_plus_3"].outcomes[0].skills == ("Berserk [+3]",)
    assert {
        "immunity_arm",
        "immunity_enhanced",
        "immunity_critical",
        "immunity_ap",
        "immunity_bts",
        "immunity_continuous_damage",
    } <= set(features)
    assert features["immunity_enhanced"].feature_type == "immunity"
    assert features["immunity_enhanced"].outcomes == ()
    assert features["immunity_enhanced"].heuristic == "immunity_enhanced"
    assert features["remote_presence"].feature_type == "reconstitution"
    assert features["remote_presence"].heuristic == "remote_presence"
    assert features["religious_troop"].feature_type == "guts"
    assert features["religious_troop"].heuristic == "religious_troop"
    assert features["holoprojector"].label == "Holoprojector"
    assert features["holoprojector"].outcomes[0].skills == ("Holoprojector",)


def test_triangulated_fire_uses_flat_attribute_without_non_burst_mods() -> None:
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    shooter_row = row(
        isc="Triangulator",
        option="TRI",
        unit_option="'TRI': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
        skills=["Triangulated Fire"],
    )
    target_row = row(
        isc="Mimetism Target",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
        skills=["Mimetism [-6]"],
    )
    shooter = awa.Combatant(
        "Triangulator",
        shooter_row,
        awa.profile_from_row(shooter_row),
        weapon,
        awa._normalized_traits(shooter_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )

    assert awa._success_value(shooter, target, weapon, 3, target_in_cover=True) == 12
    assert awa._special_dice_for(shooter, weapon) == 0


def test_profile_attribute_triangulated_fire_never_uses_target_number_mods() -> None:
    weapon_profiles = awa.weapon_profiles_from_metadata(profile_attribute_metadata_payload())
    weapon = awa._metadata_weapon_by_name(weapon_profiles, "Marksman Rifle")
    target_weapon = awa._metadata_weapon_by_name(weapon_profiles, "Combi Rifle")
    shooter_row = row(
        isc="Triangulators",
        option="TRIANGULATOR",
        unit_option="'TRIANGULATOR': [Marksman Rifle]",
        weapons=["Marksman Rifle"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
        fireteams=[{"fireteam_name": "Core"}],
    )
    target_row = row(
        isc="Mimetism Targets",
        option="MIMETIC",
        unit_option="'MIMETIC': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
        skills=["Mimetism [-6]"],
    )
    shooter = awa.Combatant(
        "Triangulator",
        shooter_row,
        awa.profile_from_row(shooter_row),
        weapon,
        awa._normalized_traits(shooter_row),
        True,
    )
    target = awa.Combatant(
        "Mimetic target",
        target_row,
        awa.profile_from_row(target_row),
        target_weapon,
        awa._normalized_traits(target_row),
        False,
    )
    triangulated = awa._profile_attribute_combatant_with_outcome(
        shooter,
        awa.ProfileAttributeWeightOutcome(skills=("Triangulated Fire",)),
    )

    success_values: list[int] = []
    for context in awa._profile_attribute_contexts(weapon):
        assert int(context["range_mod"]) in {-3, 3}
        for (
            active_side,
            _reactive_side,
            _first_active_side,
            _first_reactive_side,
            scored_side,
            _cover_weight,
            _nullified,
        ) in awa._scenario_side_variants(
            main=triangulated,
            target=target,
            weapon=weapon,
            target_weapon=target_weapon,
            range_context=context,
            main_is_active=True,
            partial_cover_probability=1.0,
            orders=3,
            combat_rules={"triangulated_fire_use_probability": 1.0},
        ):
            assert scored_side == "active"
            success_values.append(active_side.success_value)
            assert active_side.special_dice == 0

    assert success_values
    assert set(success_values) == {10}


def test_profile_attribute_weight_records_rate_offense_and_defense() -> None:
    features = (
        awa.ProfileAttributeWeightFeature(
            key="bs_13",
            label="BS 13",
            feature_type="bs",
            value=13,
            outcomes=(awa.ProfileAttributeWeightOutcome(bs=13),),
        ),
        awa.ProfileAttributeWeightFeature(
            key="arm_9",
            label="ARM 9",
            feature_type="arm",
            value=9,
            outcomes=(awa.ProfileAttributeWeightOutcome(arm=9),),
        ),
        awa.ProfileAttributeWeightFeature(
            key="mimetism_minus_3",
            label="Mimetism (-3)",
            feature_type="skill",
            value="Mimetism (-3)",
            outcomes=(awa.ProfileAttributeWeightOutcome(probability=0.5, enemy_success_mod=-3),),
        ),
    )

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=features,
        exact_combination_budget=20**2,
    )
    active_li_bs = next(
        record for record in records if record["feature_key"] == "bs_13" and record["subject"] == "Active LI Combi Rifle"
    )
    reactive_hi_arm = next(
        record for record in records if record["feature_key"] == "arm_9" and record["subject"] == "Reactive HI Missile Launcher"
    )

    assert active_li_bs["low_order_wounds_delta"] > 0
    assert active_li_bs["kill_delta"] > 0
    assert "survival_weight" in active_li_bs
    assert "score_weight" in active_li_bs
    assert reactive_hi_arm["fight_win_delta"] > 0
    assert reactive_hi_arm["survival_delta"] > 0
    assert reactive_hi_arm["modified_opponent_wounds_per_order"] < reactive_hi_arm["baseline_opponent_wounds_per_order"]

    summary = awa.build_profile_attribute_weight_summary_records(records)
    mimetism_all = next(
        record for record in summary if record["feature_key"] == "mimetism_minus_3" and record["subject_role"] == "all"
    )
    assert mimetism_all["profile_count"] == 11
    assert mimetism_all["fight_win_weight"] > 0
    assert mimetism_all["score_weight"] > 0

    normalized = awa.normalize_profile_attribute_weight_summary_records(summary)
    active_rows = [record for record in normalized if record["subject_role"] == "active"]
    assert max(record["score_normalized_0_10"] for record in active_rows) == pytest.approx(10.0)
    assert all(0.0 <= record["score_normalized_0_10"] <= 10.0 for record in normalized)


def test_profile_attribute_dogged_counts_as_half_vita_str_2() -> None:
    default_features = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}
    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=(
            default_features["dogged"],
            default_features["vita_str_2_or_nwi"],
        ),
        exact_combination_budget=20**2,
    )

    def find(feature_key: str) -> dict:
        return next(
            record for record in records if record["feature_key"] == feature_key and record["subject"] == "Active LI Combi Rifle"
        )

    dogged = find("dogged")
    vita_2 = find("vita_str_2_or_nwi")

    assert dogged["survival_delta"] == pytest.approx(vita_2["survival_delta"] * 0.5)
    assert dogged["survival_weight"] == pytest.approx(vita_2["survival_weight"] * 0.5)


def test_profile_attribute_weight_records_include_camo_aro_piece() -> None:
    feature = awa.ProfileAttributeWeightFeature(
        key="bs_13",
        label="BS 13",
        feature_type="bs",
        value=13,
        outcomes=(awa.ProfileAttributeWeightOutcome(bs=13, weapon_scope="non_cc"),),
    )

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=(feature,),
        exact_combination_budget=20**2,
    )
    camo_aro = next(
        record for record in records if record["feature_key"] == "bs_13" and record["subject"] == "Reactive SK Camo Sniper Rifle"
    )

    assert camo_aro["subject_role"] == "reactive"
    assert camo_aro["subject_weapon"] == "Sniper Rifle"
    assert camo_aro["fight_win_delta"] > 0
    assert camo_aro["feature_scenario_count"] > 0

    summary = awa.build_profile_attribute_weight_summary_records(records)
    all_bs = next(record for record in summary if record["feature_key"] == "bs_13" and record["subject_role"] == "all")
    reactive_bs = next(record for record in summary if record["feature_key"] == "bs_13" and record["subject_role"] == "reactive")
    assert all_bs["profile_count"] == 11
    assert reactive_bs["profile_count"] == 6


def test_holoprojector_reduces_first_incoming_attack_in_combat() -> None:
    attacker_row = row(
        isc="Attackers",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    aro_row = row(
        isc="ARO",
        option="THUNDERBOLT",
        unit_option="'THUNDERBOLT': [Thunderbolt]",
        weapons=["Thunderbolt"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    holo_aro_row = {**aro_row, "skill_names_json": json.dumps(["Holoprojector"])}
    combi = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    thunderbolt = WeaponProfile(None, "Thunderbolt", burst=2, damage=6)
    attacker = awa.Combatant(
        "Attacker",
        attacker_row,
        awa.profile_from_row(attacker_row),
        combi,
        awa._normalized_traits(attacker_row),
        False,
    )
    aro = awa.Combatant(
        "ARO",
        aro_row,
        awa.profile_from_row(aro_row),
        thunderbolt,
        awa._normalized_traits(aro_row),
        False,
    )
    holo_aro = awa.Combatant(
        "Holo ARO",
        holo_aro_row,
        awa.profile_from_row(holo_aro_row),
        thunderbolt,
        awa._normalized_traits(holo_aro_row),
        False,
    )
    context = {"range_mod": 0, "distance": 16, "range_label": "range_16"}

    normal, _ = awa._scenario(
        main=aro,
        target=attacker,
        weapon=thunderbolt,
        target_weapon=combi,
        range_context=context,
        main_is_active=False,
        orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
    )
    holo, _ = awa._scenario(
        main=holo_aro,
        target=attacker,
        weapon=thunderbolt,
        target_weapon=combi,
        range_context=context,
        main_is_active=False,
        orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
    )
    holo_disabled, _ = awa._scenario(
        main=holo_aro,
        target=attacker,
        weapon=thunderbolt,
        target_weapon=combi,
        range_context=context,
        main_is_active=False,
        orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
        combat_rules={"holoprojector_wrong_target_probability": 0.0},
    )
    holo_certain, _ = awa._scenario(
        main=holo_aro,
        target=attacker,
        weapon=thunderbolt,
        target_weapon=combi,
        range_context=context,
        main_is_active=False,
        orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
        combat_rules={"holoprojector_wrong_target_probability": 1.0},
    )

    assert holo["opponent_expected_wounds"] < normal["opponent_expected_wounds"]
    assert holo["opponent_wounds_per_order"] < normal["opponent_wounds_per_order"]
    assert holo_disabled["opponent_expected_wounds"] == pytest.approx(normal["opponent_expected_wounds"])
    assert holo_certain["opponent_expected_wounds"] < holo["opponent_expected_wounds"]


def test_profile_attribute_weight_records_rate_holoprojector_survival() -> None:
    features = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=(features["holoprojector"],),
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
    )
    reactive_holo = next(
        record
        for record in records
        if record["feature_key"] == "holoprojector" and record["subject"] == "Reactive LI Thunderbolt"
    )

    assert reactive_holo["survival_delta"] > 0
    assert reactive_holo["survival_weight"] > 0
    assert reactive_holo["modified_opponent_wounds_per_order"] < reactive_holo["baseline_opponent_wounds_per_order"]

    summary = awa.build_profile_attribute_weight_summary_records(records)
    reactive_summary = next(
        record for record in summary if record["feature_key"] == "holoprojector" and record["subject_role"] == "reactive"
    )
    assert reactive_summary["score_weight"] > 0


def test_profile_attribute_fireteam_special_die_matches_bs_attack_special_die() -> None:
    features_by_key = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}
    bs_attack = features_by_key["bs_attack_plus_1sd"]
    fireteam = features_by_key["has_fireteam_plus_1sd"]

    assert fireteam.label == "has_fireteam +1SD"
    assert fireteam.feature_type == "fireteam"
    assert fireteam.outcomes == bs_attack.outcomes

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=(bs_attack, fireteam),
        exact_combination_budget=20**2,
    )
    summary = awa.build_profile_attribute_weight_summary_records(records)

    for role in ("all", "active", "reactive"):
        bs_row = next(
            record for record in summary if record["feature_key"] == "bs_attack_plus_1sd" and record["subject_role"] == role
        )
        fireteam_row = next(
            record for record in summary if record["feature_key"] == "has_fireteam_plus_1sd" and record["subject_role"] == role
        )
        assert fireteam_row["score_weight"] == pytest.approx(bs_row["score_weight"])
        assert fireteam_row["fight_win_weight"] == pytest.approx(bs_row["fight_win_weight"])
        assert fireteam_row["kill_weight"] == pytest.approx(bs_row["kill_weight"])
        assert fireteam_row["low_order_wounds_weight"] == pytest.approx(bs_row["low_order_wounds_weight"])
        assert fireteam_row["survival_weight"] == pytest.approx(bs_row["survival_weight"])


def test_profile_attribute_weight_records_rate_grenade_recovery_and_guts_features() -> None:
    default_features = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}
    features = (
        default_features["ph_grenade_13"],
        default_features["wip_doc_15"],
        default_features["wip_eng_15"],
        default_features["cube"],
        default_features["remote_presence"],
        default_features["regeneration"],
        default_features["technorganic"],
        default_features["doctor"],
        default_features["engineer"],
        default_features["courage"],
        default_features["religious_troop"],
    )

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=features,
        exact_combination_budget=20**2,
    )

    def find(feature_key: str, subject: str) -> dict:
        return next(record for record in records if record["feature_key"] == feature_key and record["subject"] == subject)

    grenade_ph = find("ph_grenade_13", "Active LI Grenades")
    combi_ph = find("ph_grenade_13", "Active LI Combi Rifle")
    doctor_wip = find("wip_doc_15", "Active LI Combi Rifle")
    engineer_wip = find("wip_eng_15", "Active LI Combi Rifle")
    cube = find("cube", "Active HI Heavy Machine Gun")
    remote_presence = find("remote_presence", "Active HI Heavy Machine Gun")
    regeneration = find("regeneration", "Active LI Combi Rifle")
    technorganic = find("technorganic", "Active LI Combi Rifle")
    doctor = find("doctor", "Active LI Combi Rifle")
    engineer = find("engineer", "Active LI Combi Rifle")
    courage_aro = find("courage", "Reactive SK Camo Sniper Rifle")
    religious_line = find("religious_troop", "Active LI Grenades")

    assert grenade_ph["subject_ph"] == 11
    assert grenade_ph["fight_win_delta"] > 0
    assert grenade_ph["low_order_wounds_delta"] > 0
    assert combi_ph["fight_win_delta"] == pytest.approx(0.0)
    assert doctor_wip["feature_label"] == "WIP (Doc) 15"
    assert doctor_wip["survival_weight"] > 0
    assert engineer_wip["feature_label"] == "WIP (Eng) 15"
    assert engineer_wip["survival_weight"] > doctor_wip["survival_weight"]
    assert cube["survival_weight"] > 0
    assert remote_presence["survival_weight"] > cube["survival_weight"]
    assert regeneration["survival_weight"] > 0
    assert technorganic["survival_weight"] > regeneration["survival_weight"]
    assert doctor["survival_weight"] > 0
    assert engineer["survival_weight"] > doctor["survival_weight"]
    assert courage_aro["heuristic_weight"] > 0
    assert courage_aro["fight_win_weight"] > 0
    assert religious_line["heuristic_weight"] < 0


def test_profile_attribute_weight_records_rate_close_combat_features() -> None:
    default_features = {feature.key: feature for feature in awa.default_profile_attribute_weight_features()}
    features = (
        default_features["cc_20"],
        default_features["martial_arts_l2"],
        default_features["cc_attack_minus_6"],
        default_features["cc_attack_ap"],
        default_features["cc_attack_continuous_damage"],
        default_features["berserk_plus_3"],
        default_features["bs_attack_plus_1b"],
    )

    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=features,
        exact_combination_budget=20**2,
    )

    def find(feature_key: str, subject: str) -> dict:
        return next(record for record in records if record["feature_key"] == feature_key and record["subject"] == subject)

    cc_20 = find("cc_20", "Active CC Weapon")
    martial_arts = find("martial_arts_l2", "Active CC Weapon")
    cc_attack = find("cc_attack_minus_6", "Active CC Weapon")
    cc_ap = find("cc_attack_ap", "Active CC Weapon")
    cc_continuous = find("cc_attack_continuous_damage", "Active CC Weapon")
    berserk = find("berserk_plus_3", "Active CC Weapon")
    ranged_bs_attack = find("bs_attack_plus_1b", "Active LI Combi Rifle")
    cc_bs_attack = find("bs_attack_plus_1b", "Active CC Weapon")
    ranged_cc_attack = find("cc_attack_minus_6", "Active LI Combi Rifle")

    assert cc_20["subject_cc"] == 14
    assert cc_20["fight_win_delta"] > 0
    assert cc_20["kill_delta"] > 0
    assert martial_arts["fight_win_delta"] > 0
    assert cc_attack["fight_win_delta"] > 0
    assert cc_ap["low_order_wounds_delta"] >= 0
    assert cc_continuous["low_order_wounds_delta"] == pytest.approx(0.0)
    assert berserk["fight_win_delta"] > 0
    assert ranged_bs_attack["fight_win_delta"] > 0
    assert cc_bs_attack["fight_win_delta"] == pytest.approx(0.0)
    assert ranged_cc_attack["fight_win_delta"] == pytest.approx(0.0)


def test_profile_attribute_immunity_weights_use_dynamic_heuristics() -> None:
    features_by_key = {
        feature.key: feature for feature in awa.default_profile_attribute_weight_features() if feature.feature_type == "immunity"
    }
    records = awa.build_profile_attribute_weight_records(
        profile_attribute_metadata_payload(),
        features=tuple(features_by_key.values()),
        exact_combination_budget=20**2,
    )

    def find(feature_key: str, subject: str) -> dict:
        return next(record for record in records if record["feature_key"] == feature_key and record["subject"] == subject)

    active_li_ap = find("immunity_ap", "Active LI Combi Rifle")
    active_hi_ap = find("immunity_ap", "Active HI Heavy Machine Gun")
    active_hi_arm = find("immunity_arm", "Active HI Heavy Machine Gun")
    active_hi_bts = find("immunity_bts", "Active HI Heavy Machine Gun")
    active_hi_enhanced = find("immunity_enhanced", "Active HI Heavy Machine Gun")
    active_li_continuous = find("immunity_continuous_damage", "Active LI Combi Rifle")

    assert active_li_ap["heuristic_weight"] == pytest.approx(0.0)
    assert active_hi_ap["heuristic_weight"] == pytest.approx(0.0)
    assert active_li_ap["fight_win_weight"] == pytest.approx(active_li_ap["heuristic_weight"])
    assert active_li_ap["survival_weight"] == pytest.approx(active_li_ap["heuristic_weight"])
    assert active_li_ap["kill_weight"] == pytest.approx(0.0)
    assert active_li_ap["low_order_wounds_weight"] == pytest.approx(0.0)
    assert active_hi_enhanced["heuristic_weight"] > active_hi_arm["heuristic_weight"]
    assert active_hi_enhanced["heuristic_weight"] > active_hi_bts["heuristic_weight"]
    assert active_hi_enhanced["heuristic_weight"] <= 1.90
    assert active_li_continuous["heuristic_weight"] == pytest.approx(0.35)

    summary = awa.build_profile_attribute_weight_summary_records(records)
    enhanced_all = next(
        record for record in summary if record["feature_key"] == "immunity_enhanced" and record["subject_role"] == "all"
    )
    assert enhanced_all["heuristic_weight"] > 1.0
    assert enhanced_all["fight_win_weight"] == pytest.approx(enhanced_all["heuristic_weight"])
    assert enhanced_all["survival_weight"] == pytest.approx(enhanced_all["heuristic_weight"])


def test_build_all_weapon_analysis_records_scores_and_filters_weapons() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )

    assert records
    weapon_names = {record["weapon_name"] for record in records}
    assert "Combi Rifle" in weapon_names
    assert "Smoke Grenade" not in weapon_names
    assert "CC Weapon" in weapon_names
    cc_record = next(record for record in records if record["weapon_name"] == "CC Weapon")
    assert cc_record["best_range_label"] == "range_0"
    assert cc_record["best_range_mod"] == 0
    assert cc_record["range_scope_count"] == 1
    assert cc_record["active_short_range_raw_score"] is not None
    assert cc_record["active_medium_range_raw_score"] is None
    assert cc_record["active_long_range_raw_score"] is None
    assert {record["target_label"] for record in records} == {
        "Combi rifle Fusilier",
        "Firefly",
        "ORC Trooper",
        "Squalos TAG HMG",
    }
    first = records[0]
    assert 1 <= first["active_overall_score"] <= 10
    assert 1 <= first["active_short_range_score"] <= 10
    assert 1 <= first["active_medium_range_score"] <= 10
    assert 1 <= first["active_long_range_score"] <= 10
    assert 1 <= first["active_best_score"] <= 10
    assert 1 <= first["aro_overall_score"] <= 10
    assert 1 <= first["aro_short_range_score"] <= 10
    assert 1 <= first["aro_medium_range_score"] <= 10
    assert 1 <= first["aro_long_range_score"] <= 10
    assert 1 <= first["aro_best_score"] <= 10
    assert "active_best_wound_distribution_json" in first
    assert "active_best_face_to_face_win_probability" in first
    assert "active_best_face_to_face_lose_probability" in first


def test_all_weapon_score_wounds_do_not_count_overkill_against_one_wound_target() -> None:
    metadata = metadata_payload()
    metadata["ammunitions"].append({"id": 24, "name": "T2"})
    metadata["weapons"].append(
        {
            "id": 182,
            "type": "WEAPON",
            "name": "T2 Test Rifle",
            "ammunition": 24,
            "burst": "1",
            "damage": "1",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {"short": {"max": 40, "mod": "+3"}},
        }
    )
    target_specs = [awa.TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC")]

    records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        target_specs=target_specs,
        exact_combination_budget=20**2,
    )

    t2_record = next(record for record in records if record["weapon_name"] == "T2 Test Rifle")
    wound_distribution = json.loads(t2_record["active_best_wound_distribution_json"])

    assert t2_record["target_wounds"] == 1
    assert t2_record["active_best_expected_wounds"] <= 1
    assert sum(
        probability for wounds, probability in wound_distribution.items() if int(wounds) > t2_record["target_wounds"]
    ) == pytest.approx(0.0)


def test_all_weapon_scores_include_short_range_for_zone_of_control_weapons() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 124,
            "type": "WEAPON",
            "name": "Jammer",
            "ammunition": 2,
            "burst": "1",
            "damage": "7",
            "saving": "BTS",
            "savingNum": "1",
            "properties": [
                "BS Weapon (WIP)",
                "Comms. Attack",
                "State: Isolated",
                "Non-lethal",
                "No LoF",
                "Zone of Control",
            ],
            "distance": None,
        }
    )

    detailed = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )
    jammer_detail = next(record for record in detailed if record["weapon_name"] == "Jammer")

    assert jammer_detail["best_range_label"] == "zone_of_control_8"
    assert jammer_detail["active_short_range_raw_score"] is not None
    assert jammer_detail["active_medium_range_raw_score"] is None
    assert jammer_detail["active_long_range_raw_score"] is None
    assert jammer_detail["aro_short_range_raw_score"] is not None
    assert jammer_detail["aro_medium_range_raw_score"] is None
    assert jammer_detail["aro_long_range_raw_score"] is None

    scores = build_all_weapon_score_records(detailed)
    jammer_score = next(record for record in scores if record["weapon_name"] == "Jammer")

    assert jammer_score["active_short_range_score"] is not None
    assert jammer_score["active_medium_range_score"] is None
    assert jammer_score["active_long_range_score"] is None
    assert jammer_score["active_best_score"] is not None
    assert jammer_score["active_overall_score"] is not None
    assert jammer_score["aro_short_range_score"] is not None
    assert jammer_score["aro_medium_range_score"] is None
    assert jammer_score["aro_long_range_score"] is None
    assert jammer_score["aro_best_score"] is not None
    assert jammer_score["aro_overall_score"] is not None


def test_all_weapon_scores_include_profile_weapon_variants() -> None:
    variant_profile = row(
        isc="Variant Gunners",
        option="COMBI",
        unit_option="'COMBI': [Combi Rifle [+1B]]",
        weapons=["Combi Rifle [+1B]"],
        bs=12,
        arm=1,
        bts=0,
        wounds=1,
    )

    detailed = build_all_weapon_analysis_records(
        metadata_payload(),
        pd.concat([unit_profiles_df(), pd.DataFrame([variant_profile])], ignore_index=True),
        exact_combination_budget=20**2,
    )
    variant_detail = next(record for record in detailed if record["weapon_name"] == "Combi Rifle [+1B]")
    summaries = build_all_weapon_score_records(detailed)
    summary_names = {record["weapon_name"] for record in summaries}
    variant_summary = next(record for record in summaries if record["weapon_name"] == "Combi Rifle [+1B]")

    assert variant_detail["burst"] == 4
    assert variant_detail["active_short_range_raw_score"] is not None
    assert "Combi Rifle [+1B]" in summary_names
    assert variant_summary["weapon_variant"] == "[+1B]"


@pytest.mark.parametrize(
    ("weapon_name", "expected_variant"),
    [
        ("Combi Rifle", None),
        ("AP Heavy Machine Gun [+1SD]", "AP [+1SD]"),
        (
            "Continuous Damage AP Spitfire [+1B] [+1SD]",
            "Continuous Damage AP [+1B] [+1SD]",
        ),
        ("AP + DA CC Weapon [PS=4]", "AP + DA [PS=4]"),
        ("Shock AP Marksman Rifle", "Shock AP"),
        ("MULTI Rifle [PS=6]", "MULTI [PS=6]"),
        ("Viral Pistol", "Viral"),
        ("Combi Rifle [suppressive]", "[suppressive]"),
    ],
)
def test_weapon_variant_label_combines_prefixes_and_modifiers(
    weapon_name: str,
    expected_variant: str | None,
) -> None:
    assert weapon_scores._weapon_variant_label(weapon_name) == expected_variant


def test_all_weapon_scores_add_special_dice_variants_for_top_and_disposable_weapons() -> None:
    metadata = metadata_payload()
    for weapon in metadata["weapons"]:
        if weapon.get("name") == "Grenades":
            weapon["properties"] = [*weapon.get("properties", []), "Disposable (1)"]
    metadata["weapons"].extend(
        [
            {
                "id": 202,
                "type": "WEAPON",
                "name": "Disposable Test Rifle",
                "ammunition": 2,
                "burst": "1",
                "damage": "6",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Disposable (1)"],
                "distance": {"short": {"max": 40, "mod": "+0"}},
            },
            {
                "id": 203,
                "type": "WEAPON",
                "name": "Chain Rifle",
                "ammunition": 2,
                "burst": "1",
                "damage": "7",
                "saving": "ARM",
                "savingNum": "1",
                "properties": ["Direct Template"],
                "distance": None,
            },
            {
                "id": 204,
                "type": "WEAPON",
                "name": "E/M Grenades",
                "ammunition": 23,
                "burst": "1",
                "damage": "7",
                "saving": "BTS/2",
                "savingNum": "2",
                "properties": [
                    "Speculative Attack",
                    "BS Weapon (PH)",
                    "Impact Template (Circular)",
                    "Non-Lethal",
                    "Disposable (1)",
                ],
                "distance": {
                    "short": {"max": 8, "mod": "+3"},
                    "med": {"max": 16, "mod": "-3"},
                },
            },
        ]
    )

    detailed = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )
    names = {record["weapon_name"] for record in detailed}

    assert "Combi Rifle [+1SD]" in names
    assert "Disposable Test Rifle [+1SD]" in names
    assert "Grenades [+1SD]" not in names
    assert "E/M Grenades [+1SD]" not in names
    assert "CC Weapon [+1SD]" not in names
    assert "Chain Rifle [+1SD]" not in names
    assert "Combi Rifle [suppressive] [+1SD]" not in names

    base_combi = next(record for record in detailed if record["weapon_name"] == "Combi Rifle")
    variant_combi = next(record for record in detailed if record["weapon_name"] == "Combi Rifle [+1SD]")
    assert variant_combi["special_dice_assumed"] is True
    assert variant_combi["active_overall_raw_score"] > base_combi["active_overall_raw_score"]

    summaries = build_all_weapon_score_records(detailed)
    summary_names = {record["weapon_name"] for record in summaries}
    assert "Combi Rifle [+1SD]" in summary_names
    assert "Disposable Test Rifle [+1SD]" in summary_names
    assert "Grenades [+1SD]" not in summary_names
    assert "E/M Grenades [+1SD]" not in summary_names
    assert "Combi Rifle [suppressive] [+1SD]" not in summary_names
    assert next(
        record["weapon_variant"]
        for record in summaries
        if record["weapon_name"] == "Combi Rifle [+1SD]"
    ) == "[+1SD]"


def test_all_weapon_scores_add_suppressive_fire_aro_variants() -> None:
    detailed = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )
    names = {record["weapon_name"] for record in detailed}

    assert "Combi Rifle [suppressive]" in names
    assert "Heavy Machine Gun [suppressive]" in names
    assert "Sniper Rifle [suppressive]" not in names
    assert "CC Weapon [suppressive]" not in names
    assert "Combi Rifle [suppressive] [+1SD]" not in names

    suppressive_combi = next(record for record in detailed if record["weapon_name"] == "Combi Rifle [suppressive]")

    assert suppressive_combi["burst"] == 3
    assert json.loads(suppressive_combi["range_bands_json"]) == [[8, 0], [16, 0], [24, -3]]
    assert suppressive_combi["active_short_range_raw_score"] is None
    assert suppressive_combi["active_medium_range_raw_score"] is None
    assert suppressive_combi["active_long_range_raw_score"] is None
    assert suppressive_combi["active_overall_raw_score"] is None
    assert suppressive_combi["active_best_raw_score"] is None
    assert suppressive_combi["aro_short_range_raw_score"] is not None
    assert suppressive_combi["aro_medium_range_raw_score"] is not None
    assert suppressive_combi["aro_long_range_raw_score"] is None
    assert suppressive_combi["special_dice_assumed"] is False

    summary = build_all_weapon_score_records(detailed)
    suppressive_summary = next(record for record in summary if record["weapon_name"] == "Combi Rifle [suppressive]")

    assert suppressive_summary["active_short_range_score"] is None
    assert suppressive_summary["active_medium_range_score"] is None
    assert suppressive_summary["active_long_range_score"] is None
    assert suppressive_summary["active_best_score"] is None
    assert suppressive_summary["active_overall_score"] is None
    assert suppressive_summary["aro_short_range_score"] is not None
    assert suppressive_summary["aro_medium_range_score"] is not None
    assert suppressive_summary["aro_long_range_score"] is None
    assert suppressive_summary["aro_best_score"] is not None
    assert suppressive_summary["aro_overall_score"] is not None


def test_suppressive_fire_variants_keep_original_weapon_category() -> None:
    categories = (
        WeaponCategory(
            key="good",
            label="Good weapons",
            name=("Combi Rifle",),
        ),
    )

    detailed = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        exact_combination_budget=20**2,
    )

    suppressive_combi = next(record for record in detailed if record["weapon_name"] == "Combi Rifle [suppressive]")

    assert suppressive_combi["weapon_category"] == "good"
    assert suppressive_combi["weapon_category_label"] == "Good weapons"
    assert json.loads(suppressive_combi["weapon_categories_json"]) == ["good"]


def test_suppressive_fire_state_penalizes_enemy_face_to_face_rolls() -> None:
    main_row = row(
        isc="Suppressive Gunners",
        option="SUPPRESSIVE",
        unit_option="'SUPPRESSIVE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
    )
    weapon = WeaponProfile(
        None,
        "Combi Rifle [suppressive]",
        burst=3,
        damage=7,
        properties=("Suppressive Fire", "Suppressive Fire Mode"),
        range_bands=((8, 0), (16, 0), (24, -3)),
    )
    target_weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main = awa.Combatant(
        "Suppressive Shooter",
        main_row,
        awa.profile_from_row(main_row),
        weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        target_weapon,
        awa._normalized_traits(target_row),
        False,
    )
    context = {"range_mod": 0, "distance": 16, "range_label": "fixed_range_16"}

    normal_active, normal_reactive, normal_scored = awa._scenario_sides(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context=context,
        main_is_active=False,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    suppressive_active, suppressive_reactive, suppressive_scored = awa._scenario_sides(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context=context,
        main_is_active=False,
        active_in_cover=False,
        reactive_in_cover=False,
        suppressive_fire_state=True,
    )

    assert normal_scored == "reactive"
    assert suppressive_scored == "reactive"
    assert suppressive_reactive.burst == 3
    assert suppressive_reactive.success_value == normal_reactive.success_value
    assert suppressive_active.success_value == normal_active.success_value - 3


def test_suppressive_fire_state_does_not_penalize_enemy_beyond_24_inches() -> None:
    main_row = row(
        isc="Suppressive Gunners",
        option="SUPPRESSIVE",
        unit_option="'SUPPRESSIVE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
    )
    weapon = WeaponProfile(
        None,
        "Combi Rifle [suppressive]",
        burst=3,
        damage=7,
        properties=("Suppressive Fire", "Suppressive Fire Mode"),
        range_bands=((8, 0), (16, 0), (24, -3)),
    )
    target_weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main = awa.Combatant(
        "Suppressive Shooter",
        main_row,
        awa.profile_from_row(main_row),
        weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        target_weapon,
        awa._normalized_traits(target_row),
        False,
    )
    context = {"range_mod": -6, "distance": 32, "range_label": "fixed_range_32"}

    normal_active, normal_reactive, normal_scored = awa._scenario_sides(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context=context,
        main_is_active=False,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    suppressive_active, suppressive_reactive, suppressive_scored = awa._scenario_sides(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context=context,
        main_is_active=False,
        active_in_cover=False,
        reactive_in_cover=False,
        suppressive_fire_state=True,
    )

    assert normal_scored == "reactive"
    assert suppressive_scored == "reactive"
    assert suppressive_reactive.burst == 3
    assert suppressive_reactive.success_value == normal_reactive.success_value
    assert suppressive_active.success_value == normal_active.success_value


def test_all_weapon_analysis_ignores_profile_traits_and_fireteam_special_dice() -> None:
    profiles_with_context = unit_profiles_df()
    profiles_without_context = profiles_with_context.copy()
    for column in ("skill_names_json", "equipment_names_json", "fireteams_json"):
        profiles_without_context[column] = json.dumps([])
    target_specs = [awa.TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC")]

    context_records = build_all_weapon_analysis_records(
        metadata_payload(),
        profiles_with_context,
        target_specs=target_specs,
        exact_combination_budget=20**2,
    )
    plain_records = build_all_weapon_analysis_records(
        metadata_payload(),
        profiles_without_context,
        target_specs=target_specs,
        exact_combination_budget=20**2,
    )

    context_combi = next(record for record in context_records if record["weapon_name"] == "Combi Rifle")
    plain_combi = next(record for record in plain_records if record["weapon_name"] == "Combi Rifle")

    assert context_combi["main_traits_json"] == "[]"
    assert context_combi["target_traits_json"] == "[]"
    assert context_combi["main_can_fireteam"] is False
    assert context_combi["target_can_fireteam"] is False
    assert context_combi["special_dice_assumed"] is False
    assert context_combi["active_overall_raw_score"] == pytest.approx(plain_combi["active_overall_raw_score"])
    assert context_combi["aro_overall_raw_score"] == pytest.approx(plain_combi["aro_overall_raw_score"])


def test_weapon_scoring_weights_adjust_rule_stats_for_templates_traits_and_ammo() -> None:
    weights = awa._resolve_weapon_scoring_weights(
        {
            "state": 0.5,
            "state_cap": 2.0,
            "non_lethal": 0.25,
            "direct_template": 1.5,
            "impact_template": 0.75,
            "disposable_2": -1.2,
            "suppressive_fire_trait": 0.2,
            "intuitive_attack": 0.4,
            "speculative_attack": 0.5,
            "targetless": 0.6,
            "silent": 0.8,
            "trait:Suppressive Fire": 0.3,
            "ammo:DA": 0.7,
        }
    )
    weapon = WeaponProfile(
        99,
        "Test Template",
        burst=1,
        damage=13,
        ammunition=("DA",),
        properties=(
            "State: IMM-B",
            "Non-lethal",
            "Direct Template",
            "Impact Template",
            "Disposable (2)",
            "Suppressive Fire",
            "Intuitive Attack",
            "Speculative Attack",
            "Targetless",
            "Silent",
        ),
    )

    stats = awa._weapon_rule_stats(weapon, weights)

    assert stats["state_bonus"] == pytest.approx(0.75)
    assert stats["template_bonus"] == pytest.approx(1.5)
    assert stats["disposable_penalty"] == pytest.approx(-1.2)
    assert stats["trait_bonus"] == pytest.approx(3.5)
    assert stats["has_suppressive_fire_trait"] is True
    assert stats["has_intuitive_attack"] is True
    assert stats["has_speculative_attack"] is True
    assert stats["has_targetless"] is True
    assert stats["has_silent"] is True


def test_weapon_scoring_weights_boost_para_non_lethal_control_weapons() -> None:
    weights = awa._resolve_weapon_scoring_weights(
        {
            "state": 0.45,
            "state_cap": 1.4,
            "non_lethal": 0.25,
            "ammo:PARA": 0.35,
        }
    )
    weapon = WeaponProfile(
        172,
        "Adhesive Launcher Rifle",
        burst=2,
        damage=-6,
        ammunition=("PARA",),
        saving="PH",
        properties=("Non-lethal",),
    )

    stats = awa._weapon_rule_stats(weapon, weights)

    assert stats["state_bonus"] == pytest.approx(0.70)
    assert stats["trait_bonus"] == pytest.approx(0.35)


def test_best_range_context_uses_farthest_best_modifier_capped_at_32() -> None:
    weapon = WeaponProfile(
        120,
        "Long Gun",
        range_bands=((16, -3), (32, 3), (48, 3), (96, -3)),
    )

    context = awa._range_contexts(weapon, best_only=True)[0]

    assert context["distance"] == 32
    assert context["range_label"] == "<= 32"
    assert context["range_mod"] == 3


def test_best_range_context_does_not_use_band_that_starts_after_32() -> None:
    weapon = WeaponProfile(
        121,
        "Too Far Gun",
        range_bands=((32, 0), (48, 3), (96, -3)),
    )

    context = awa._range_contexts(weapon, best_only=True)[0]

    assert context["distance"] == 32
    assert context["range_label"] == "<= 32"
    assert context["range_mod"] == 0


def test_close_combat_weapon_uses_range_zero_context() -> None:
    weapon = WeaponProfile(
        123,
        "DA CC Weapon",
        damage=8,
        ammunition=("DA",),
        saving_num=2,
        properties=("Anti-materiel", "CC"),
    )

    context = awa._range_contexts(weapon, best_only=True)[0]
    score_contexts = awa._range_score_contexts(weapon)

    assert context["range_label"] == "range_0"
    assert context["distance"] == 0
    assert context["range_mod"] == 0
    assert score_contexts["short_range"] == [context]
    assert score_contexts["medium_range"] == []
    assert score_contexts["long_range"] == []


def test_zone_of_control_weapon_uses_short_range_context() -> None:
    weapon = WeaponProfile(
        124,
        "Jammer",
        burst=1,
        damage=7,
        saving="BTS",
        properties=(
            "BS Weapon (WIP)",
            "Comms. Attack",
            "State: Isolated",
            "Zone of Control",
        ),
    )

    context = awa._range_contexts(weapon, best_only=True)[0]
    score_contexts = awa._range_score_contexts(weapon)

    assert context["range_label"] == "zone_of_control_8"
    assert context["distance"] == 8
    assert context["range_mod"] == 0
    assert score_contexts["short_range"] == [context]
    assert score_contexts["medium_range"] == []
    assert score_contexts["long_range"] == []


def test_overall_range_contexts_skip_negative_8_inch_band() -> None:
    weapon = WeaponProfile(
        122,
        "Close Penalty Gun",
        range_bands=((8, -3), (16, 0), (32, 3)),
    )

    contexts = awa._overall_range_contexts(weapon)

    assert [(context["distance"], context["range_mod"]) for context in contexts] == [
        (16, 0),
        (32, 3),
    ]


def test_all_weapon_overall_scores_skip_negative_8_inch_band() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 150,
            "type": "WEAPON",
            "name": "Close Penalty Rifle",
            "ammunition": 2,
            "burst": "3",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Suppressive Fire"],
            "distance": {
                "short": {"max": 20, "mod": "-3"},
                "med": {"max": 40, "mod": "0"},
                "long": {"max": 80, "mod": "+3"},
            },
        }
    )

    records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )
    record = next(item for item in records if item["weapon_display_name"] == "Close Penalty Rifle")

    assert record["range_scope_count"] == 2
    assert record["best_range_label"] == "<= 32"
    assert record["best_range_mod"] == 3


def test_all_weapon_analysis_keeps_best_mode_per_weapon_and_target() -> None:
    metadata = metadata_payload()
    metadata["weapons"].extend(
        [
            {
                "id": 160,
                "type": "WEAPON",
                "name": "Mode Test Rifle",
                "mode": "Low Power Mode",
                "ammunition": 2,
                "burst": "1",
                "damage": "1",
                "saving": "ARM",
                "savingNum": "1",
                "properties": [],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
            {
                "id": 161,
                "type": "WEAPON",
                "name": "Mode Test Rifle",
                "mode": "High Power Mode",
                "ammunition": 2,
                "burst": "4",
                "damage": "9",
                "saving": "ARM",
                "savingNum": "1",
                "properties": [],
                "distance": {"short": {"max": 40, "mod": "+3"}},
            },
        ]
    )

    records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        target_specs=[awa.TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC")],
        exact_combination_budget=20**2,
    )
    mode_records = [record for record in records if record["weapon_name"] == "Mode Test Rifle"]
    summary = build_all_weapon_score_records(records)
    summary_record = next(record for record in summary if record["weapon_name"] == "Mode Test Rifle")

    assert len(mode_records) == 1
    assert mode_records[0]["weapon_mode"] == "High Power Mode"
    assert summary_record["damage"] == 9
    assert "weapon_mode" not in summary_record


def test_d_charges_are_excluded_from_weapon_scoring() -> None:
    d_charges = WeaponProfile(
        170,
        "D-Charges",
        burst=1,
        damage=14,
        ammunition=("AP", "EXP"),
        properties=("Anti-materiel", "Disposable (3)"),
        range_bands=((8, 0),),
    )
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 170,
            "type": "WEAPON",
            "name": "D-Charges",
            "ammunition": 3,
            "burst": "1",
            "damage": "14",
            "saving": "ARM/2",
            "savingNum": "3",
            "properties": ["Anti-materiel", "Disposable (3)"],
            "distance": {"short": {"max": 20, "mod": "0"}},
        }
    )

    records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )

    assert awa._is_excluded_weapon(d_charges)
    assert "D-Charges" not in {record["weapon_name"] for record in records}


def test_build_all_weapon_analysis_records_applies_trait_and_ammo_weights() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        exact_combination_budget=20**2,
        weapon_scoring_weights={
            "trait:Suppressive Fire": 1.25,
            "ammo:N": 0.5,
        },
    )

    combi = next(record for record in records if record["weapon_display_name"] == "Combi Rifle")

    assert combi["trait_bonus"] == pytest.approx(1.95)
    assert combi["has_suppressive_fire_trait"] is True
    assert combi["active_overall_raw_score"] > 0


def test_all_weapon_raw_scores_use_configured_disposable_penalty() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 181,
            "type": "WEAPON",
            "name": "Disposable Test Rifle",
            "ammunition": 2,
            "burst": "3",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Disposable (1)"],
            "distance": {
                "short": {"max": 40, "mod": "+3"},
                "med": {"max": 80, "mod": "-3"},
            },
        }
    )
    target_specs = [awa.TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC")]

    light_penalty_records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        target_specs=target_specs,
        exact_combination_budget=20**2,
        weapon_scoring_weights={"disposable_1": -0.1},
    )
    harsh_penalty_records = build_all_weapon_analysis_records(
        metadata,
        unit_profiles_df(),
        target_specs=target_specs,
        exact_combination_budget=20**2,
        weapon_scoring_weights={"disposable_1": -1.1},
    )

    light = next(record for record in light_penalty_records if record["weapon_name"] == "Disposable Test Rifle")
    harsh = next(record for record in harsh_penalty_records if record["weapon_name"] == "Disposable Test Rifle")

    assert light["disposable_penalty"] == pytest.approx(-0.1)
    assert harsh["disposable_penalty"] == pytest.approx(-1.1)
    assert harsh["active_overall_raw_score"] == pytest.approx(light["active_overall_raw_score"] - 1.0)


def test_build_all_weapon_score_records_outputs_one_row_per_weapon_name() -> None:
    detailed = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )

    records = build_all_weapon_score_records(detailed)

    assert len(records) == len({record["weapon_name"] for record in detailed})
    assert len(records) == len({record["weapon_name"] for record in records})
    first = records[0]
    assert list(first)[:13] == [
        "weapon_id",
        "weapon_name",
        "weapon_variant",
        "active_short_range_score",
        "active_medium_range_score",
        "active_long_range_score",
        "active_best_score",
        "active_overall_score",
        "aro_short_range_score",
        "aro_medium_range_score",
        "aro_long_range_score",
        "aro_best_score",
        "aro_overall_score",
    ]
    assert "target_label" not in first
    assert "orders" not in first
    assert "max_bucket" not in first
    removed_columns = {
        "weapon_mode",
        "weapon_categories_json",
        "weapon_category_labels_json",
        "is_reset",
        "disposable_count",
        "state_bonus",
        "template_bonus",
        "disposable_penalty",
        "trait_bonus",
        "main_unit",
        "main_profile_source",
        "main_traits_json",
        "main_can_fireteam",
        "weapon_display_name",
        "is_comms_attack",
        "target_fireteam_rate",
        "target_structure_rate",
        "special_dice_assumed",
        "special_dice_fallback_used",
    }
    assert not removed_columns & set(first)
    assert "target_labels_json" in first
    assert first["target_count"] == 4
    assert first["target_average_bs"] > 0
    assert first["active_overall_score"] * 2 == int(first["active_overall_score"] * 2)
    hmg = next(record for record in records if record["weapon_name"] == "Heavy Machine Gun")
    assert hmg["active_short_range_score"] is not None
    assert hmg["active_medium_range_score"] is not None
    assert hmg["active_long_range_score"] is not None
    assert hmg["aro_short_range_score"] is not None
    assert hmg["aro_medium_range_score"] is not None
    assert hmg["aro_long_range_score"] is not None


def test_all_weapon_score_records_use_configured_target_weights() -> None:
    detailed = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(
            awa.TargetSpec(
                "Combi rifle Fusilier",
                "Fennec Fusiliers",
                "FENNEC",
                "Combi Rifle",
                weight=1.0,
            ),
            awa.TargetSpec(
                "Squalos TAG HMG",
                "Squalos",
                "SQUALO",
                "Heavy Machine Gun",
                weight=3.0,
            ),
        ),
        exact_combination_budget=20**2,
    )

    records = build_all_weapon_score_records(detailed)
    hmg = next(record for record in records if record["weapon_name"] == "Heavy Machine Gun")
    target_weights = json.loads(hmg["target_weights_json"])

    assert hmg["target_count"] == 2
    assert json.loads(hmg["target_ids_json"]) == []
    assert hmg["target_average_arm"] == 5
    assert isinstance(hmg["target_average_bts"], int)
    assert isinstance(hmg["target_average_wounds"], int)
    assert hmg["active_target_weight_total"] == pytest.approx(4.0)
    assert {item["label"]: item["base"] for item in target_weights} == {
        "Combi rifle Fusilier": 1.0,
        "Squalos TAG HMG": 3.0,
    }


def test_weapon_category_target_multipliers_bias_active_target_weights() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(
            awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle", id="orc"),
            awa.TargetSpec(
                "Squalos TAG HMG",
                "Squalos",
                "SQUALO",
                "Heavy Machine Gun",
                id="squalos",
            ),
        ),
        weapon_categories=(
            WeaponCategory(
                key="anti_armor",
                label="Anti-armor",
                name=("AP Heavy Machine Gun",),
                active_target_weight_multipliers={"orc": 2.0, "squalos": 3.0},
            ),
        ),
        exact_combination_budget=20**2,
    )

    ap_orc = next(
        record
        for record in records
        if record["weapon_display_name"] == "AP Heavy Machine Gun" and record["target_label"] == "ORC Trooper"
    )
    ap_squalo = next(
        record
        for record in records
        if record["weapon_display_name"] == "AP Heavy Machine Gun" and record["target_label"] == "Squalos TAG HMG"
    )
    normal_squalo = next(
        record
        for record in records
        if record["weapon_display_name"] == "Heavy Machine Gun" and record["target_label"] == "Squalos TAG HMG"
    )

    assert ap_orc["target_weight_active"] == pytest.approx(2.0)
    assert ap_squalo["target_weight_active"] == pytest.approx(3.0)
    assert ap_squalo["target_weight_aro"] == pytest.approx(1.0)
    assert normal_squalo["target_weight_active"] == pytest.approx(1.0)


def test_active_target_multipliers_exclude_unmatched_targets() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(
            awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle", id="orc"),
            awa.TargetSpec(
                "Squalos TAG HMG",
                "Squalos",
                "SQUALO",
                "Heavy Machine Gun",
                id="squalos",
            ),
        ),
        weapon_categories=(
            WeaponCategory(
                key="anti_armor",
                label="Anti-armor",
                name=("AP Heavy Machine Gun",),
                active_target_weight_multipliers={"orc": 2.0},
            ),
        ),
        exact_combination_budget=20**2,
    )

    ap_orc = next(
        record
        for record in records
        if record["weapon_display_name"] == "AP Heavy Machine Gun" and record["target_label"] == "ORC Trooper"
    )
    ap_squalo = next(
        record
        for record in records
        if record["weapon_display_name"] == "AP Heavy Machine Gun" and record["target_label"] == "Squalos TAG HMG"
    )

    assert ap_orc["target_weight_active"] == pytest.approx(2.0)
    assert ap_squalo["target_weight_active"] == pytest.approx(0.0)
    assert ap_squalo["target_weight_aro"] == pytest.approx(1.0)


def test_all_weapon_analysis_uses_explicit_stat_block_targets() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(
            awa.TargetSpec(
                "Good weapons",
                stat_block=StatBlockSpec("Good MI target", bs=12, arm=2, bts=3, unit_type="MI"),
                weapon="Combi Rifle",
                id="good",
            ),
            awa.TargetSpec(
                "Long-range ARO weapons",
                stat_block=StatBlockSpec("ARO target", bs=13, arm=2, bts=3),
                weapon="Heavy Machine Gun",
                id="long_range_aro",
            ),
        ),
        weapon_categories=(
            WeaponCategory(
                key="good",
                label="Good weapons",
                name=("Combi Rifle",),
                stat_block=StatBlockSpec("Good MI target", bs=12, arm=2, bts=3, unit_type="MI"),
            ),
            WeaponCategory(
                key="long-range-aro",
                label="Long-range ARO weapons",
                name=("Heavy Machine Gun",),
                stat_block=StatBlockSpec("ARO target", bs=13, arm=2, bts=3),
            ),
        ),
        exact_combination_budget=20**2,
    )

    hmg_targets = [record for record in records if record["weapon_display_name"] == "Heavy Machine Gun"]

    assert {record["target_label"] for record in hmg_targets} == {
        "Good weapons",
        "Long-range ARO weapons",
    }
    assert {record["target_id"] for record in hmg_targets} == {
        "good",
        "long_range_aro",
    }
    assert {record["target_default_weapon"] for record in hmg_targets} == {
        "Combi Rifle",
        "Heavy Machine Gun",
    }
    assert {record["target_unit_option"] for record in hmg_targets} == {
        "Good MI target",
        "ARO target",
    }


def test_weapon_category_fallback_uses_configured_ok_bucket() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target")),),
        weapon_categories=(
            WeaponCategory(
                key="ok",
                label="Ok weapons",
                name=("Combi Rifle",),
                stat_block=StatBlockSpec("Line shooter"),
            ),
        ),
        exact_combination_budget=20**2,
    )

    hmg = next(record for record in records if record["weapon_display_name"] == "Heavy Machine Gun")

    assert hmg["weapon_category"] == "ok"
    assert hmg["weapon_category_label"] == "Ok weapons"


def test_weapon_category_name_matching_requires_exact_weapon_name() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=(awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target")),),
        weapon_categories=(
            WeaponCategory(
                key="rifle_substring",
                label="Rifle substring",
                name=("Rifle",),
                stat_block=StatBlockSpec("Substring shooter"),
            ),
            WeaponCategory(
                key="ok",
                label="Ok weapons",
                name=("Combi Rifle",),
                stat_block=StatBlockSpec("Line shooter"),
            ),
        ),
        exact_combination_budget=20**2,
    )

    adhesive = next(record for record in records if record["weapon_display_name"] == "Adhesive Launcher Rifle")

    assert adhesive["weapon_category"] == "ok"


def test_all_weapon_analysis_uses_category_stat_block_for_matching_weapons() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        weapon_categories=(
            WeaponCategory(
                key="premium",
                label="Premium weapons",
                name=("Heavy Machine Gun",),
                stat_block=StatBlockSpec("Premium shooter", bs=15, arm=4, wounds=2),
            ),
        ),
        use_category_stat_blocks=True,
        exact_combination_budget=20**2,
    )

    hmg = next(record for record in records if record["weapon_display_name"] == "Heavy Machine Gun")
    assert hmg["weapon_category"] == "premium"
    assert hmg["main_profile_source"] == "weapon_category_stat_block"
    assert hmg["main_unit"] == "Premium shooter"
    assert hmg["main_bs"] == 15


def test_hacking_program_profiles_are_loaded_from_metadata_hack_table() -> None:
    programs = {
        weapon.name: weapon for weapon in awa.weapon_profiles_from_metadata(metadata_payload()) if awa.is_hacking_program(weapon)
    }

    assert {"Carbonite", "Oblivion", "Spotlight", "Trinity"} <= set(programs)
    assert programs["Carbonite"].saving == "BTS"
    assert programs["Carbonite"].saving_num == 2
    assert programs["Oblivion"].saving == "BTS/2"
    assert "State: ISOLATED" in programs["Oblivion"].properties
    assert awa.attack_mod_for_weapon(programs["Trinity"]) == 3


def test_weapon_profiles_normalize_metadata_weapon_name_spaces() -> None:
    payload = metadata_payload()
    payload["weapons"] = [
        {
            "id": 2001,
            "type": "WEAPON",
            "name": "Plasma\xa0Sniper Rifle",
            "ammunition": 2,
            "burst": "2",
            "damage": "6",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {"med": {"max": 80, "mod": "+3"}},
        }
    ]

    [weapon] = [weapon for weapon in awa.weapon_profiles_from_metadata(payload) if weapon.weapon_id == 2001]

    assert weapon.name == "Plasma Sniper Rifle"


def test_success_value_uses_bs_weapon_attribute_override() -> None:
    shooter_row = row(
        isc="Attribute Testers",
        option="ATTRIBUTE TESTER",
        unit_option="'ATTRIBUTE TESTER': [Grenades]",
        weapons=["Grenades"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
    )
    shooter_row["ph"] = 14
    shooter_row["wip"] = 15
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
    )
    combi = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    shooter = awa.Combatant(
        "Attribute tester",
        shooter_row,
        awa.profile_from_row(shooter_row, cover_save_mod=3),
        combi,
        frozenset(),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row, cover_save_mod=3),
        combi,
        frozenset(),
        False,
    )
    grenades = WeaponProfile(
        None,
        "Grenades",
        burst=1,
        damage=7,
        properties=("BS Weapon (PH)", "Impact Template (Circular)"),
    )
    flash_pulse = WeaponProfile(
        None,
        "Flash Pulse",
        burst=1,
        damage=7,
        saving="BTS",
        properties=("BS Weapon (WIP)", "State: Stunned", "Non-lethal"),
    )
    jammer = WeaponProfile(
        None,
        "Jammer",
        burst=1,
        damage=7,
        saving="BTS",
        properties=("BS Weapon (WIP)", "Comms. Attack", "State: Isolated"),
    )

    assert awa.attack_attribute_for_weapon(grenades) == "ph"
    assert awa._success_value(shooter, target, grenades, 0, target_in_cover=False) == 14
    assert awa.attack_attribute_for_weapon(flash_pulse) == "wip"
    assert awa._success_value(shooter, target, flash_pulse, 0, target_in_cover=False) == 15
    assert awa.is_comms_attack_weapon(jammer)
    assert awa._success_value(shooter, target, jammer, 0, target_in_cover=False) == 15


def test_triangulated_fire_ignores_non_burst_roll_mods() -> None:
    shooter_row = row(
        isc="Triangulators",
        option="TRIANGULATOR",
        unit_option="'TRIANGULATOR': [Test Rifle]",
        weapons=["Test Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Triangulated Fire"],
    )
    target_row = row(
        isc="Targets",
        option="MIMETIC",
        unit_option="'MIMETIC': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Mimetism [-6]"],
    )
    weapon = WeaponProfile(
        None,
        "Test Rifle",
        burst=3,
        damage=7,
        properties=("Attack MOD +3",),
    )
    shooter = awa.Combatant(
        "Triangulator",
        shooter_row,
        awa.profile_from_row(shooter_row),
        weapon,
        awa._normalized_traits(shooter_row),
        True,
    )
    plain = awa.Combatant(
        "Plain shooter",
        {**shooter_row, "skill_names_json": json.dumps([])},
        awa.profile_from_row(shooter_row),
        weapon,
        frozenset(),
        False,
    )
    target = awa.Combatant(
        "Mimetic target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )

    assert awa._success_value(shooter, target, weapon, 3, target_in_cover=True) == 12
    assert awa._success_value(plain, target, weapon, 3, target_in_cover=True) == 6
    assert awa._special_dice_for(shooter, weapon) == 0
    assert awa._burst_for_side(shooter, weapon, active_turn=True) == 3


def test_partial_cover_skill_exceptions_and_marksmanship() -> None:
    shooter_row = row(
        isc="Shooters",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    marksman_row = row(
        isc="Shooters",
        option="MARKSMAN",
        unit_option="'MARKSMAN': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Marksmanship"],
    )
    limited_row = row(
        isc="Targets",
        option="LIMITED",
        unit_option="'LIMITED': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Limited Cover"],
    )
    no_cover_row = {**limited_row, "skill_names_json": json.dumps(["No Cover"])}
    plain_target_row = {**limited_row, "skill_names_json": json.dumps([])}
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)

    shooter = awa.Combatant(
        "Shooter",
        shooter_row,
        awa.profile_from_row(shooter_row),
        weapon,
        awa._normalized_traits(shooter_row),
        False,
    )
    marksman = awa.Combatant(
        "Marksman",
        marksman_row,
        awa.profile_from_row(marksman_row),
        weapon,
        awa._normalized_traits(marksman_row),
        False,
    )
    limited = awa.Combatant(
        "Limited cover",
        limited_row,
        awa.profile_from_row(limited_row),
        weapon,
        awa._normalized_traits(limited_row),
        False,
    )
    no_cover = awa.Combatant(
        "No cover",
        no_cover_row,
        awa.profile_from_row(no_cover_row),
        weapon,
        awa._normalized_traits(no_cover_row),
        False,
    )
    plain_target = awa.Combatant(
        "Plain target",
        plain_target_row,
        awa.profile_from_row(plain_target_row),
        weapon,
        awa._normalized_traits(plain_target_row),
        False,
    )

    assert awa._success_value(shooter, plain_target, weapon, 0, target_in_cover=True) == 9
    assert awa._success_value(marksman, plain_target, weapon, 0, target_in_cover=True) == 12
    assert awa._profile_against(plain_target, marksman, weapon, target_in_cover=True).cover_save_mod == 3
    assert awa._success_value(shooter, limited, weapon, 0, target_in_cover=True) == 12
    assert awa._profile_against(limited, shooter, weapon, target_in_cover=True).cover_save_mod == 3
    assert awa._success_value(shooter, no_cover, weapon, 0, target_in_cover=True) == 12
    assert awa._profile_against(no_cover, shooter, weapon, target_in_cover=True).cover_save_mod == 0


def test_partial_cover_probability_and_first_attack_cover_rules() -> None:
    attacker_row = row(
        isc="Shooters",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    hidden_row = {
        **attacker_row,
        "skill_names_json": json.dumps(["Hidden Deployment", "Surprise Attack [-3]"]),
    }
    camo_state_row = {
        **attacker_row,
        "skill_names_json": json.dumps(["Camouflage", "Mimetism [-3]", "Camouflaged State"]),
    }
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
    )
    nanoscreen_row = {**target_row, "equipment_names_json": json.dumps(["Nanoscreen"])}
    sapper_row = {**target_row, "skill_names_json": json.dumps(["Sapper"])}
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)

    attacker = awa.Combatant(
        "Attacker",
        attacker_row,
        awa.profile_from_row(attacker_row),
        weapon,
        awa._normalized_traits(attacker_row),
        False,
    )
    hidden = awa.Combatant(
        "Hidden attacker",
        hidden_row,
        awa.profile_from_row(hidden_row),
        weapon,
        awa._normalized_traits(hidden_row),
        False,
    )
    camo_state = awa.Combatant(
        "Camo ARO",
        camo_state_row,
        awa.profile_from_row(camo_state_row),
        weapon,
        awa._normalized_traits(camo_state_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )
    nanoscreen = awa.Combatant(
        "Nanoscreen",
        nanoscreen_row,
        awa.profile_from_row(nanoscreen_row),
        weapon,
        awa._normalized_traits(nanoscreen_row),
        False,
    )
    sapper = awa.Combatant(
        "Sapper",
        sapper_row,
        awa.profile_from_row(sapper_row),
        weapon,
        awa._normalized_traits(sapper_row),
        False,
    )

    assert awa._partial_cover_probability_for_attack(
        attacker=attacker,
        target=target,
        weapon=weapon,
        base_probability=0.8,
    ) == pytest.approx(0.8)
    assert awa._partial_cover_probability_for_attack(
        attacker=attacker,
        target=nanoscreen,
        weapon=weapon,
        base_probability=0.0,
    ) == pytest.approx(1.0)
    assert awa._partial_cover_probability_for_attack(
        attacker=attacker,
        target=sapper,
        weapon=weapon,
        base_probability=0.0,
    ) == pytest.approx(1.0)
    assert awa._partial_cover_probability_for_attack(
        attacker=hidden,
        target=nanoscreen,
        weapon=weapon,
        base_probability=1.0,
    ) == pytest.approx(1.0)
    assert awa._partial_cover_probability_for_attack(
        attacker=camo_state,
        target=target,
        weapon=weapon,
        base_probability=0.8,
    ) == pytest.approx(0.8)
    assert (
        awa._removes_enemy_cover_on_first_attack(
            hidden.traits,
            attacker_is_reactive=False,
        )
        is False
    )
    assert (
        awa._removes_enemy_cover_on_first_attack(
            hidden.traits,
            attacker_is_reactive=True,
        )
        is True
    )
    assert (
        awa._removes_enemy_cover_on_first_attack(
            camo_state.traits,
            attacker_is_reactive=True,
        )
        is False
    )
    assert combat_core._enemy_cover_removal_probability(
        frozenset({"hidden deployment", "camouflaged state"}),
        attacker_is_reactive=True,
        hidden_deployment_aro_probability=0.25,
    ) == pytest.approx(0.25)
    assert awa._success_value(target, camo_state, weapon, 0, target_in_cover=False) == 7

    active_variant = awa._scenario_side_variants(
        main=hidden,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": 0, "distance": 16},
        main_is_active=True,
        partial_cover_probability=1.0,
        orders=3,
        combat_rules={
            "active_surprise_attack_minus3_application_probability": 1.0,
            "active_surprise_attack_minus3_negated_probability": 0.0,
            "active_unit_out_of_cover_probability": 0.0,
            "active_unit_wrong_facing_dodge_probability": 0.0,
        },
    )[0]
    (
        active_side,
        reactive_side,
        first_active_side,
        first_reactive_side,
        scored_side,
        _weight,
        _nullified,
    ) = active_variant
    assert scored_side == "active"
    assert first_active_side.success_value == active_side.success_value
    assert first_reactive_side.success_value == reactive_side.success_value - 3

    reactive_variants = awa._scenario_side_variants(
        main=hidden,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": 0, "distance": 16},
        main_is_active=False,
        partial_cover_probability=1.0,
        orders=3,
        combat_rules={
            "hidden_deployment_aro_cover_removal_probability": 0.5,
            "aro_surprise_attack_minus3_application_probability": 1.0,
            "aro_surprise_attack_minus3_negated_probability": 0.0,
            "aro_unit_out_of_cover_probability": 0.0,
            "aro_unit_wrong_facing_dodge_probability": 0.0,
        },
    )
    assert sum(variant[5] for variant in reactive_variants) == pytest.approx(1.0)
    assert all(variant[5] == pytest.approx(0.5) for variant in reactive_variants)
    assert {variant[4] for variant in reactive_variants} == {"reactive"}
    assert {
        first_reactive_side.success_value - reactive_side.success_value
        for _, reactive_side, _, first_reactive_side, *_ in reactive_variants
    } == {0, 3}


def test_global_bs_attack_modifiers_stack_with_weapon_and_fireteam_bonuses() -> None:
    attacker_row = row(
        isc="Attackers",
        option="SHOTGUN",
        unit_option="'SHOTGUN': [AP Boarding Shotgun [+1B] [+1SD]]",
        weapons=["AP Boarding Shotgun [+1B] [+1SD]"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=[
            "BS Attack [-3]",
            "BS Attack [T2]",
            "BS Attack [+1B]",
            "BS Attack [+1SD]",
            "BS Attack [SR-1]",
        ],
        fireteams=[{"fireteam_name": "Core"}],
    )
    target_row = row(
        isc="Targets",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=3,
        bts=3,
        wounds=1,
    )
    weapon = WeaponProfile(
        None,
        "AP Boarding Shotgun [+1B] [+1SD]",
        burst=3,
        damage=7,
        ammunition=("AP",),
        saving="ARM/2",
        properties=("Burst Bonus +1", "Special Dice +1", "SR-1"),
    )
    target_weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    attacker = awa.Combatant(
        "Attacker",
        attacker_row,
        awa.profile_from_row(attacker_row),
        weapon,
        awa._normalized_traits(attacker_row),
        True,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        target_weapon,
        awa._normalized_traits(target_row),
        False,
    )

    active_side, reactive_side, _ = combat_core._scenario_sides(
        main=attacker,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context={"range_mod": 0, "distance": 8},
        main_is_active=True,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    assert active_side.burst == 4
    assert active_side.special_dice == 3
    assert set(active_side.weapon.ammunition) == {"AP", "T2"}
    assert reactive_side.success_value == 9
    assert reactive_side.profile.other_save_mod == -2

    active_target_side, reactive_attacker_side, _ = combat_core._scenario_sides(
        main=attacker,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context={"range_mod": 0, "distance": 8},
        main_is_active=False,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    assert active_target_side.success_value == 9
    assert reactive_attacker_side.burst == 3
    assert reactive_attacker_side.special_dice == 3

    sd_row = {
        **attacker_row,
        "weapon_names_json": json.dumps(["Combi Rifle [+1SD]"]),
    }
    resolved_sd_weapon = resolve_row_weapon(
        metadata_payload(),
        sd_row,
        "Combi Rifle [+1SD]",
    )
    assert resolved_sd_weapon.saving_num == 1
    assert combat_core._weapon_special_dice_bonus(resolved_sd_weapon) == 1


@pytest.mark.parametrize(
    ("ammo", "saving", "saving_num"),
    [
        ("AP", "ARM/2", 1),
        ("T2", "ARM", 1),
        ("Viral", "BTS", 2),
        ("DA", "ARM", 2),
        ("EXP", "ARM", 3),
    ],
)
def test_global_bs_attack_ammunition_variants_apply_to_the_weapon(
    ammo: str,
    saving: str,
    saving_num: int,
) -> None:
    shooter_row = row(
        isc="Shooters",
        option=ammo,
        unit_option=f"'{ammo}': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=[f"BS Attack [{ammo}]"],
    )
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    shooter = awa.Combatant(
        "Shooter",
        shooter_row,
        awa.profile_from_row(shooter_row),
        weapon,
        awa._normalized_traits(shooter_row),
        False,
    )

    modified = combat_core._weapon_with_global_attack_ammo(shooter, weapon)

    assert ammo in modified.ammunition
    assert modified.saving == saving
    assert modified.saving_num == saving_num


def test_nwi_dogged_shock_cc_ammo_berserk_and_albedo_rules() -> None:
    nwi_row = row(
        isc="Survivors",
        option="NWI",
        unit_option="'NWI': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
        skills=["No Wound Incapacitation"],
    )
    assert awa.profile_from_row(nwi_row).wounds == 2
    assert awa.profile_from_row(nwi_row).nwi_extra_wounds == 1

    immunity_row = {
        **nwi_row,
        "skill_names_json": json.dumps(
            [
                "Immunity [ARM]",
                "Immunity [BTS]",
                "Immunity [AP]",
                "Immunity [Critical]",
                "Immunity [Continuous Damage]",
            ]
        ),
    }
    immunity_profile = awa.profile_from_row(immunity_row)
    assert immunity_profile.immunity_arm
    assert immunity_profile.immunity_bts
    assert immunity_profile.immunity_ap
    assert immunity_profile.immunity_critical
    assert immunity_profile.immunity_continuous_damage

    cc_weapon = WeaponProfile(
        None,
        "CC Weapon",
        burst=1,
        damage=7,
        saving="ARM",
        properties=("CC",),
    )
    berserker_row = {
        **nwi_row,
        "skill_names_json": json.dumps(
            ["Dogged", "Berserk [+6]", "CC Attack [AP]", "CC Attack [Continuous Damage]", "CC Attack [Shock]"]
        ),
    }
    target_row = {
        **nwi_row,
        "unit_option_name": "'TARGET': [CC Weapon]",
        "skill_names_json": "[]",
    }
    berserker = awa.Combatant(
        "Berserker",
        berserker_row,
        awa.profile_from_row(berserker_row),
        cc_weapon,
        awa._normalized_traits(berserker_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        cc_weapon,
        awa._normalized_traits(target_row),
        False,
    )
    variants = combat_core._scenario_side_variants(
        main=berserker,
        target=target,
        weapon=cc_weapon,
        target_weapon=cc_weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
        partial_cover_probability=0.0,
        orders=3,
        combat_rules={
            "dogged_extra_wound_probability": 0.5,
            "active_unit_wrong_facing_dodge_probability": 0.0,
        },
    )

    assert len(variants) == 2
    assert {variant[0].profile.wounds for variant in variants} == {1, 2}
    assert all(variant[5] == pytest.approx(0.5) for variant in variants)
    for active_side, _, first_active_side, _, *_ in variants:
        assert first_active_side.success_value == active_side.success_value + 6
        assert active_side.weapon.saving == "ARM/2"
        assert "Shock" in active_side.weapon.ammunition
        assert active_side.weapon.is_continuous_damage

    berserk_disabled = combat_core._scenario_side_variants(
        main=berserker,
        target=target,
        weapon=cc_weapon,
        target_weapon=cc_weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
        partial_cover_probability=0.0,
        orders=3,
        combat_rules={
            "berserk_first_attack_use_probability": 0.0,
            "dogged_extra_wound_probability": 0.0,
            "active_unit_wrong_facing_dodge_probability": 0.0,
        },
    )
    assert len(berserk_disabled) == 1
    assert berserk_disabled[0][2].success_value == berserk_disabled[0][0].success_value

    nwi_target = awa.Combatant(
        "NWI target",
        nwi_row,
        awa.profile_from_row(nwi_row),
        cc_weapon,
        awa._normalized_traits(nwi_row),
        False,
    )
    _, shocked_target_side, _ = combat_core._scenario_sides(
        main=berserker,
        target=nwi_target,
        weapon=cc_weapon,
        target_weapon=cc_weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    assert shocked_target_side.profile.wounds == 1

    enhanced_nwi_row = {
        **nwi_row,
        "skill_names_json": json.dumps(["No Wound Incapacitation", "Immunity [Enhanced]"]),
    }
    enhanced_nwi_target = awa.Combatant(
        "Enhanced NWI target",
        enhanced_nwi_row,
        awa.profile_from_row(enhanced_nwi_row),
        cc_weapon,
        awa._normalized_traits(enhanced_nwi_row),
        False,
    )
    _, immune_target_side, _ = combat_core._scenario_sides(
        main=berserker,
        target=enhanced_nwi_target,
        weapon=cc_weapon,
        target_weapon=cc_weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
        active_in_cover=False,
        reactive_in_cover=False,
    )
    assert immune_target_side.profile.wounds == 2

    assert combat_core._berserk_attack_mod(frozenset({"berserk [+3]"})) == 3
    assert combat_core._berserk_attack_mod(frozenset({"berserk [+6]"})) == 6
    assert combat_core._visual_mod(
        frozenset({"multispectral visor l1"}),
        frozenset({"albedo [-3]"}),
    ) == -3
    assert combat_core._visual_mod(
        frozenset({"multispectral visor l1"}),
        frozenset({"albedo [-6]"}),
    ) == -6


def test_dogged_probability_and_triangulated_fire_probability_are_configurable() -> None:
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main_row = row(
        isc="Shooters",
        option="TRIANGULATED",
        unit_option="'TRIANGULATED': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
        skills=["Triangulated Fire", "Dogged"],
        fireteams=[{"fireteam_name": "Core"}],
    )
    target_row = row(
        isc="Targets",
        option="MIMETIC",
        unit_option="'MIMETIC': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
        skills=["Mimetism [-6]"],
    )
    main = awa.Combatant(
        "Main",
        main_row,
        awa.profile_from_row(main_row),
        weapon,
        awa._normalized_traits(main_row),
        True,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )
    variants = combat_core._scenario_side_variants(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": -3, "distance": 32},
        main_is_active=True,
        partial_cover_probability=1.0,
        orders=3,
        combat_rules={
            "triangulated_fire_use_probability": 0.5,
            "dogged_extra_wound_probability": 0.25,
            "active_unit_out_of_cover_probability": 0.0,
            "active_unit_wrong_facing_dodge_probability": 0.0,
        },
    )

    assert sum(variant[5] for variant in variants) == pytest.approx(1.0)
    assert {variant[0].success_value for variant in variants} == {-2, 10}
    assert {variant[0].special_dice for variant in variants} == {0, 1}
    assert {variant[0].profile.wounds for variant in variants} == {1, 2}
    assert sum(variant[5] for variant in variants if variant[0].profile.wounds == 2) == pytest.approx(0.25)

    reactive_variants = combat_core._scenario_side_variants(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": -3, "distance": 32},
        main_is_active=False,
        partial_cover_probability=1.0,
        orders=3,
        combat_rules={
            "triangulated_fire_use_probability": 1.0,
            "dogged_extra_wound_probability": 0.0,
            "aro_unit_out_of_cover_probability": 0.0,
            "aro_unit_wrong_facing_dodge_probability": 0.0,
        },
    )
    assert len(reactive_variants) == 1
    assert reactive_variants[0][1].special_dice == 1


def _ranged_interaction_variants(
    *,
    main_skills: list[str],
    main_is_active: bool,
    target_skills: list[str] | None = None,
    apply_feature_interactions: bool = True,
    weapon: WeaponProfile | None = None,
    combat_rules: dict[str, float] | None = None,
    partial_cover_probability: float = 0.0,
) -> tuple:
    weapon = weapon or WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main_row = row(
        isc="Interaction Main",
        option="RIFLE",
        unit_option="'INTERACTION MAIN': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
        skills=main_skills,
    )
    target_row = row(
        isc="Interaction Target",
        option="RIFLE",
        unit_option="'INTERACTION TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
        skills=target_skills,
    )
    main = awa.Combatant(
        "Main",
        main_row,
        awa.profile_from_row(main_row),
        weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )
    isolated_rules = {
        "active_msv1_plus3_probability": 0.0,
        "active_msv2_msv3_plus3_probability": 0.0,
        "active_msv2_msv3_plus6_probability": 0.0,
        "active_albedo_minus3_plus3_probability": 0.0,
        "active_albedo_minus6_plus6_probability": 0.0,
        "active_surprise_attack_minus3_application_probability": 1.0,
        "active_mimetism_minus3_application_probability": 1.0,
        "active_mimetism_minus6_application_probability": 1.0,
        "active_sixth_sense_plus6_probability": 0.0,
        "active_warhorse_plus3_probability": 0.0,
        "active_combat_instinct_plus3_probability": 0.0,
        "active_unit_out_of_cover_probability": 1.0,
        "active_unit_wrong_facing_dodge_probability": 0.0,
        "active_mimetism_minus6_vs_msv1_probability": 0.0,
        "active_mimetism_minus6_vs_msv2_or_msv3_probability": 0.0,
        "active_mimetism_minus3_vs_any_msv_probability": 0.0,
        "active_bs_attack_minus3_vs_warhorse_probability": 0.0,
        "active_surprise_attack_minus3_negated_probability": 0.0,
        "active_albedo_minus6_probability": 0.0,
        "active_albedo_minus3_probability": 0.0,
        "active_em_vs_warhorse_or_isolated_immunity_probability": 0.0,
        "aro_msv1_plus3_probability": 0.0,
        "aro_msv2_msv3_plus3_probability": 0.0,
        "aro_msv2_msv3_plus6_probability": 0.0,
        "aro_albedo_minus3_plus3_probability": 0.0,
        "aro_albedo_minus6_plus6_probability": 0.0,
        "aro_surprise_attack_minus3_application_probability": 1.0,
        "aro_mimetism_minus3_application_probability": 1.0,
        "aro_mimetism_minus6_application_probability": 1.0,
        "aro_sixth_sense_plus6_probability": 0.0,
        "aro_warhorse_plus3_probability": 0.0,
        "aro_combat_instinct_plus3_probability": 0.0,
        "aro_unit_out_of_cover_probability": 1.0,
        "aro_unit_wrong_facing_dodge_probability": 0.0,
        "aro_mimetism_minus6_vs_msv1_probability": 0.0,
        "aro_mimetism_minus6_vs_msv2_or_msv3_probability": 0.0,
        "aro_mimetism_minus3_vs_any_msv_probability": 0.0,
        "aro_bs_attack_minus3_vs_warhorse_probability": 0.0,
        "aro_surprise_attack_minus3_negated_probability": 0.0,
        "aro_albedo_minus6_probability": 0.0,
        "aro_albedo_minus3_probability": 0.0,
        "aro_em_vs_warhorse_or_isolated_immunity_probability": 0.0,
    }
    isolated_rules.update(combat_rules or {})
    return combat_core._scenario_side_variants(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": 0, "distance": 16},
        main_is_active=main_is_active,
        partial_cover_probability=partial_cover_probability,
        orders=3,
        apply_feature_interactions=apply_feature_interactions,
        combat_rules=isolated_rules,
    )


def _weighted_variant_values(variants: tuple, side_index: int) -> dict[int, float]:
    values: dict[int, float] = {}
    for variant in variants:
        success_value = variant[side_index].success_value
        values[success_value] = values.get(success_value, 0.0) + variant[5]
    return values


def _no_positional_variance_rules() -> dict[str, float]:
    return {
        "active_unit_out_of_cover_probability": 1.0,
        "active_unit_wrong_facing_dodge_probability": 0.0,
        "aro_unit_out_of_cover_probability": 1.0,
        "aro_unit_wrong_facing_dodge_probability": 0.0,
    }


@pytest.mark.parametrize(
    ("skill", "main_is_active", "rule_key", "probability", "bonus"),
    [
        ("Multispectral Visor L1", True, "active_msv1_plus3_probability", 0.5, 3),
        ("Multispectral Visor L1", False, "aro_msv1_plus3_probability", 1.0 / 3.0, 3),
        ("Albedo [-6]", True, "active_albedo_minus6_plus6_probability", 1.0 / 6.0, 6),
        ("Albedo [-3]", False, "aro_albedo_minus3_plus3_probability", 0.1, 3),
        ("Warhorse", True, "active_warhorse_plus3_probability", 1.0 / 12.0, 3),
        ("Sixth Sense", False, "aro_sixth_sense_plus6_probability", 1.0 / 16.0, 6),
        ("Combat Instinct", False, "aro_combat_instinct_plus3_probability", 1.0 / 16.0, 3),
    ],
)
def test_active_and_aro_self_bonus_probabilities_are_configurable(
    skill: str,
    main_is_active: bool,
    rule_key: str,
    probability: float,
    bonus: int,
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=[skill],
        main_is_active=main_is_active,
        combat_rules={rule_key: probability},
    )
    main_side_index = 0 if main_is_active else 1
    actual = _weighted_variant_values(variants, main_side_index)

    assert actual[12] == pytest.approx(1.0 - probability)
    assert actual[12 + bonus] == pytest.approx(probability)


@pytest.mark.parametrize(
    ("main_is_active", "plus3_probability", "plus6_probability"),
    [(True, 0.5, 0.125), (False, 1.0 / 3.0, 0.1)],
)
def test_msv2_probability_branches_are_mutually_exclusive(
    main_is_active: bool,
    plus3_probability: float,
    plus6_probability: float,
) -> None:
    prefix = "active" if main_is_active else "aro"
    variants = _ranged_interaction_variants(
        main_skills=["Multispectral Visor L2"],
        main_is_active=main_is_active,
        combat_rules={
            f"{prefix}_msv2_msv3_plus3_probability": plus3_probability,
            f"{prefix}_msv2_msv3_plus6_probability": plus6_probability,
        },
    )
    main_side_index = 0 if main_is_active else 1
    actual = _weighted_variant_values(variants, main_side_index)

    assert actual == pytest.approx(
        {
            12: 1.0 - plus3_probability - plus6_probability,
            15: plus3_probability,
            18: plus6_probability,
        }
    )


@pytest.mark.parametrize(
    ("skill", "main_is_active", "rule_key", "probability", "penalty"),
    [
        ("Mimetism [-3]", True, "active_mimetism_minus3_application_probability", 0.75, 3),
        ("Mimetism [-6]", False, "aro_mimetism_minus6_application_probability", 0.5, 6),
    ],
)
def test_mimetism_application_probability_is_configurable(
    skill: str,
    main_is_active: bool,
    rule_key: str,
    probability: float,
    penalty: int,
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=[skill],
        main_is_active=main_is_active,
        combat_rules={rule_key: probability},
    )
    opponent_side_index = 1 if main_is_active else 0
    actual = _weighted_variant_values(variants, opponent_side_index)

    assert actual[12] == pytest.approx(1.0 - probability)
    assert actual[12 - penalty] == pytest.approx(probability)


@pytest.mark.parametrize("main_is_active", [True, False])
def test_surprise_attack_application_probability_is_configurable(main_is_active: bool) -> None:
    prefix = "active" if main_is_active else "aro"
    variants = _ranged_interaction_variants(
        main_skills=["Surprise Attack [-3]"],
        main_is_active=main_is_active,
        combat_rules={f"{prefix}_surprise_attack_minus3_application_probability": 0.4},
    )
    first_opponent_side_index = 3 if main_is_active else 2
    actual = _weighted_variant_values(variants, first_opponent_side_index)

    assert actual == pytest.approx({9: 0.4, 12: 0.6})


@pytest.mark.parametrize("main_is_active", [True, False])
def test_scored_unit_out_of_cover_probability_is_configurable(main_is_active: bool) -> None:
    prefix = "active" if main_is_active else "aro"
    variants = _ranged_interaction_variants(
        main_skills=[],
        main_is_active=main_is_active,
        combat_rules={f"{prefix}_unit_out_of_cover_probability": 0.25},
    )
    opponent_side_index = 1 if main_is_active else 0
    actual = _weighted_variant_values(variants, opponent_side_index)

    assert actual == pytest.approx({9: 0.75, 12: 0.25})

    for cover_skill in ("Nanoscreen", "Sapper"):
        forced_cover = _ranged_interaction_variants(
            main_skills=[cover_skill],
            main_is_active=main_is_active,
            combat_rules={f"{prefix}_unit_out_of_cover_probability": 1.0},
        )
        assert _weighted_variant_values(forced_cover, opponent_side_index) == pytest.approx({9: 1.0})


def test_hidden_deployment_aro_cover_removal_is_first_attack_only_and_nanoscreen_blocks_it() -> None:
    hidden = _ranged_interaction_variants(
        main_skills=["Hidden Deployment"],
        main_is_active=False,
        partial_cover_probability=1.0,
        combat_rules={"hidden_deployment_aro_cover_removal_probability": 1.0},
    )
    assert len(hidden) == 1
    assert hidden[0][1].success_value == 9
    assert hidden[0][3].success_value == 12

    nanoscreen = _ranged_interaction_variants(
        main_skills=["Hidden Deployment"],
        target_skills=["Nanoscreen"],
        main_is_active=False,
        partial_cover_probability=1.0,
        combat_rules={"hidden_deployment_aro_cover_removal_probability": 1.0},
    )
    assert len(nanoscreen) == 1
    assert nanoscreen[0][1].success_value == 9
    assert nanoscreen[0][3].success_value == 9


@pytest.mark.parametrize("main_is_active", [True, False])
def test_wrong_facing_uses_configured_ph_dodge_on_first_exchange(main_is_active: bool) -> None:
    prefix = "active" if main_is_active else "aro"
    variants = _ranged_interaction_variants(
        main_skills=["Dodge [PH=13]", "Dodge [+3]", "Bangbomb [+4]"],
        main_is_active=main_is_active,
        combat_rules={f"{prefix}_unit_wrong_facing_dodge_probability": 0.25},
    )
    first_main_side_index = 2 if main_is_active else 3
    main_side_index = 0 if main_is_active else 1
    dodge_weight = sum(variant[5] for variant in variants if variant[first_main_side_index].action_type == "dodge")

    assert dodge_weight == pytest.approx(0.25)
    assert {
        variant[first_main_side_index].success_value
        for variant in variants
        if variant[first_main_side_index].action_type == "dodge"
    } == {20}
    assert all(variant[main_side_index].action_type == "attack" for variant in variants)


@pytest.mark.parametrize("protection", ["360 Visor", "Camouflage", "Impersonation"])
def test_facing_protection_suppresses_wrong_facing_branch(protection: str) -> None:
    variants = _ranged_interaction_variants(
        main_skills=[protection],
        main_is_active=False,
        combat_rules={"aro_unit_wrong_facing_dodge_probability": 1.0},
    )

    assert len(variants) == 1
    assert variants[0][3].action_type == "attack"


@pytest.mark.parametrize(
    ("skill", "main_is_active", "expected"),
    [
        ("Mimetism [-6]", True, {6: 11.0 / 15.0, 9: 1.0 / 6.0, 12: 1.0 / 10.0}),
        ("Mimetism [-6]", False, {6: 7.0 / 12.0, 9: 1.0 / 4.0, 12: 1.0 / 6.0}),
        ("Mimetism [-3]", True, {9: 5.0 / 6.0, 12: 1.0 / 6.0}),
        ("Mimetism [-3]", False, {9: 3.0 / 4.0, 12: 1.0 / 4.0}),
    ],
)
def test_mimetism_counter_matchups_are_weighted_by_active_and_aro_role(
    skill: str,
    main_is_active: bool,
    expected: dict[int, float],
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=[skill],
        main_is_active=main_is_active,
        combat_rules=(
            {
                "active_mimetism_minus6_vs_msv1_probability": 1.0 / 6.0,
                "active_mimetism_minus6_vs_msv2_or_msv3_probability": 1.0 / 10.0,
                "active_mimetism_minus3_vs_any_msv_probability": 1.0 / 6.0,
            }
            if main_is_active
            else {
                "aro_mimetism_minus6_vs_msv1_probability": 1.0 / 4.0,
                "aro_mimetism_minus6_vs_msv2_or_msv3_probability": 1.0 / 6.0,
                "aro_mimetism_minus3_vs_any_msv_probability": 1.0 / 4.0,
            }
        ),
    )
    shooting_side_index = 1 if main_is_active else 0
    actual = _weighted_variant_values(variants, shooting_side_index)

    assert actual.keys() == expected.keys()
    for success_value, weight in expected.items():
        assert actual[success_value] == pytest.approx(weight)

    actual_msv_variants = _ranged_interaction_variants(
        main_skills=[skill],
        main_is_active=main_is_active,
        target_skills=["Multispectral Visor L1"],
    )
    assert len(actual_msv_variants) == 1


def test_feature_interactions_can_be_disabled_for_generic_weapon_band_scoring() -> None:
    variants = _ranged_interaction_variants(
        main_skills=["Mimetism [-6]", "BS Attack [-3]"],
        main_is_active=True,
        apply_feature_interactions=False,
    )

    assert len(variants) == 1
    assert variants[0][1].success_value == 3


@pytest.mark.parametrize(
    ("main_is_active", "counter_probability"),
    [(True, 1.0 / 12.0), (False, 1.0 / 10.0)],
)
def test_em_attacks_are_weighted_against_warhorse_or_isolated_immunity(
    main_is_active: bool,
    counter_probability: float,
) -> None:
    em_weapon = WeaponProfile(
        None,
        "E/Mitter",
        burst=2,
        damage=7,
        ammunition=("E/M",),
        saving="BTS/2",
        properties=("State: Isolated",),
    )
    variants = _ranged_interaction_variants(
        main_skills=[],
        main_is_active=main_is_active,
        apply_feature_interactions=False,
        weapon=em_weapon,
        combat_rules={
            (
                "active_em_vs_warhorse_or_isolated_immunity_probability"
                if main_is_active
                else "aro_em_vs_warhorse_or_isolated_immunity_probability"
            ): counter_probability
        },
    )
    target_side_index = 1 if main_is_active else 0
    immune_weight = sum(
        variant[5]
        for variant in variants
        if variant[target_side_index].profile.immunity_isolated
    )

    assert sum(variant[5] for variant in variants) == pytest.approx(1.0)
    assert immune_weight == pytest.approx(counter_probability)

    actual_warhorse = _ranged_interaction_variants(
        main_skills=[],
        main_is_active=main_is_active,
        target_skills=["Warhorse"],
        apply_feature_interactions=False,
        weapon=em_weapon,
    )
    assert len(actual_warhorse) == 1
    assert actual_warhorse[0][target_side_index].profile.immunity_isolated is True


def test_em_immunity_probability_removes_effect_but_preserves_face_to_face_roll() -> None:
    em_weapon = WeaponProfile(
        None,
        "E/M Carbine",
        burst=3,
        damage=7,
        ammunition=("E/M",),
        saving="BTS/2",
        properties=("State: Isolated",),
    )
    main_row = row(
        isc="E/M Main",
        option="CARBINE",
        unit_option="'E/M MAIN': [E/M Carbine]",
        weapons=["E/M Carbine"],
        bs=12,
        arm=0,
        bts=0,
        wounds=1,
    )
    target_row = row(
        isc="E/M Target",
        option="RIFLE",
        unit_option="'E/M TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=0,
        bts=0,
        wounds=1,
    )
    target_weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main = awa.Combatant(
        "E/M Main",
        main_row,
        awa.profile_from_row(main_row),
        em_weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "E/M Target",
        target_row,
        awa.profile_from_row(target_row),
        target_weapon,
        awa._normalized_traits(target_row),
        False,
    )
    scenario_kwargs = {
        "main": main,
        "target": target,
        "weapon": em_weapon,
        "target_weapon": target_weapon,
        "range_context": {"range_mod": 0, "distance": 16},
        "main_is_active": True,
        "partial_cover_probability": 0.0,
        "orders": 1,
        "max_bucket": 3,
        "exact_combination_budget": 20**2,
    }
    effective, _ = awa._scenario(
        **scenario_kwargs,
        combat_rules={"active_em_vs_warhorse_or_isolated_immunity_probability": 0.0},
    )
    immune, _ = awa._scenario(
        **scenario_kwargs,
        combat_rules={"active_em_vs_warhorse_or_isolated_immunity_probability": 1.0},
    )

    assert effective["expected_wounds"] > 0.0
    assert immune["expected_wounds"] == pytest.approx(0.0)
    assert immune["weapon_effect_probability"] == pytest.approx(0.0)
    assert immune["face_to_face_win_probability"] == pytest.approx(
        effective["face_to_face_win_probability"]
    )


def test_em_no_effect_probability_scales_state_and_trait_score() -> None:
    weapon = WeaponProfile(
        None,
        "E/M Template",
        damage=7,
        ammunition=("E/M",),
        properties=("Direct Template", "State: Isolated"),
    )
    weights = combat_core._resolve_weapon_scoring_weights()
    metrics = {
        "no_wound_probability": 1.0,
        "wounds_per_order": 0.0,
        "face_to_face_win_probability": 0.0,
        "opponent_wounds_per_order": 0.0,
        "face_to_face_lose_probability": 0.0,
    }
    effective_score = weapon_scores._raw_score(
        {**metrics, "weapon_effect_probability": 1.0},
        weapon,
        weights,
    )
    immune_score = weapon_scores._raw_score(
        {**metrics, "weapon_effect_probability": 0.0},
        weapon,
        weights,
    )

    assert effective_score > immune_score
    assert immune_score == pytest.approx(weapon_scores._disposable_penalty(weapon, weights))


@pytest.mark.parametrize(
    ("main_is_active", "counter_probability"),
    [(True, 1.0 / 10.0), (False, 1.0 / 8.0)],
)
def test_warhorse_probabilistically_negates_bs_attack_minus_three(
    main_is_active: bool,
    counter_probability: float,
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=["BS Attack [-3]"],
        main_is_active=main_is_active,
        combat_rules={
            (
                "active_bs_attack_minus3_vs_warhorse_probability"
                if main_is_active
                else "aro_bs_attack_minus3_vs_warhorse_probability"
            ): counter_probability
        },
    )
    opponent_side_index = 1 if main_is_active else 0
    actual = _weighted_variant_values(variants, opponent_side_index)

    assert actual[9] == pytest.approx(1.0 - counter_probability)
    assert actual[12] == pytest.approx(counter_probability)

    actual_warhorse = _ranged_interaction_variants(
        main_skills=["BS Attack [-3]"],
        main_is_active=main_is_active,
        target_skills=["Warhorse"],
    )
    assert len(actual_warhorse) == 1
    assert actual_warhorse[0][opponent_side_index].success_value == 12


@pytest.mark.parametrize(
    ("main_is_active", "counter_probability"),
    [(True, 1.0 / 10.0), (False, 1.0 / 8.0)],
)
def test_combat_instinct_or_msv3_probabilistically_negates_surprise_attack(
    main_is_active: bool,
    counter_probability: float,
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=["Surprise Attack [-3]"],
        main_is_active=main_is_active,
        combat_rules={
            (
                "active_surprise_attack_minus3_negated_probability"
                if main_is_active
                else "aro_surprise_attack_minus3_negated_probability"
            ): counter_probability
        },
    )
    first_opponent_side_index = 3 if main_is_active else 2
    actual = _weighted_variant_values(variants, first_opponent_side_index)

    assert actual[9] == pytest.approx(1.0 - counter_probability)
    assert actual[12] == pytest.approx(counter_probability)

    actual_counter = _ranged_interaction_variants(
        main_skills=["Surprise Attack [-3]"],
        main_is_active=main_is_active,
        target_skills=["Multispectral Visor L3"],
    )
    assert len(actual_counter) == 1
    assert actual_counter[0][first_opponent_side_index].success_value == 12


@pytest.mark.parametrize(
    ("vision_skill", "main_is_active", "minus6_probability", "minus3_probability"),
    [
        ("Multispectral Visor L1", True, 1.0 / 12.0, 1.0 / 12.0),
        ("Marksmanship", False, 1.0 / 8.0, 1.0 / 10.0),
    ],
)
def test_msv_and_marksmanship_probabilistically_encounter_albedo(
    vision_skill: str,
    main_is_active: bool,
    minus6_probability: float,
    minus3_probability: float,
) -> None:
    variants = _ranged_interaction_variants(
        main_skills=[vision_skill],
        main_is_active=main_is_active,
        combat_rules=(
            {
                "active_albedo_minus6_probability": minus6_probability,
                "active_albedo_minus3_probability": minus3_probability,
            }
            if main_is_active
            else {
                "aro_albedo_minus6_probability": minus6_probability,
                "aro_albedo_minus3_probability": minus3_probability,
            }
        ),
    )
    shooter_side_index = 0 if main_is_active else 1
    actual = _weighted_variant_values(variants, shooter_side_index)

    assert actual[6] == pytest.approx(minus6_probability)
    assert actual[9] == pytest.approx(minus3_probability)
    assert actual[12] == pytest.approx(1.0 - minus6_probability - minus3_probability)
    assert combat_core._visual_mod(
        frozenset({"marksmanship"}),
        frozenset({"albedo [-6]"}),
    ) == -6


def test_scenario_averages_configured_partial_cover_probability() -> None:
    main_row = row(
        isc="Shooters",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
    )
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
    )
    weapon = WeaponProfile(None, "Combi Rifle", burst=3, damage=7)
    main = awa.Combatant(
        "Shooter",
        main_row,
        awa.profile_from_row(main_row),
        weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )
    context = {"range_mod": 0, "distance": 8, "range_label": "range_8"}

    uncovered, _ = awa._scenario(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context=context,
        main_is_active=True,
        orders=1,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.0,
    )
    mixed, _ = awa._scenario(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context=context,
        main_is_active=True,
        orders=1,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=0.5,
    )
    covered, _ = awa._scenario(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context=context,
        main_is_active=True,
        orders=1,
        max_bucket=3,
        exact_combination_budget=20**2,
        partial_cover_probability=1.0,
    )

    assert uncovered["wounds_per_order"] > mixed["wounds_per_order"] > covered["wounds_per_order"]


def test_until_kill_simulation_stops_spending_orders_when_target_dies() -> None:
    weapon = WeaponProfile(
        None,
        "Certain Template",
        burst=1,
        damage=0,
        saving="ARM",
        properties=("Direct Template",),
    )
    attacker_profile = FighterProfile("Attacker", wounds=1)
    one_wound_target = FighterProfile("One-wound target", wounds=1)
    three_wound_target = FighterProfile("Three-wound target", wounds=3)
    active = SideInput(
        "Attacker",
        attacker_profile,
        "attack",
        burst=1,
        success_value=10,
        weapon=weapon,
    )

    one_wound_reactive = SideInput("Target", one_wound_target, "none")
    one_wound_result, fallback, one_wound_orders = awa._evaluate_until_kill_result(
        active,
        one_wound_reactive,
        first_active=active,
        first_reactive=one_wound_reactive,
        holoprojector_nullified_sides=frozenset(),
        max_orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
    )
    assert fallback is False
    assert one_wound_orders == pytest.approx(1.0)
    assert one_wound_result.active_expected_wounds == pytest.approx(1.0)

    three_wound_reactive = SideInput("Target", three_wound_target, "none")
    three_wound_result, fallback, three_wound_orders = awa._evaluate_until_kill_result(
        active,
        three_wound_reactive,
        first_active=active,
        first_reactive=three_wound_reactive,
        holoprojector_nullified_sides=frozenset(),
        max_orders=3,
        max_bucket=3,
        exact_combination_budget=20**2,
    )
    assert fallback is False
    assert three_wound_orders == pytest.approx(3.0)
    assert three_wound_result.active_expected_wounds == pytest.approx(3.0)


def test_close_combat_martial_arts_mods_and_reactive_full_burst() -> None:
    main_row = row(
        isc="Close Combatants",
        option="MA L5",
        unit_option="'MA L5': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Martial Arts L5"],
    )
    main_row["cc"] = 20
    target_row = row(
        isc="Reactive Duelists",
        option="DUELIST",
        unit_option="'DUELIST': [Test CC Weapon]",
        weapons=["Test CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
    )
    target_row["cc"] = 18
    active_weapon = WeaponProfile(
        None,
        "CC Weapon",
        burst=1,
        damage=2,
        properties=("CC",),
    )
    reactive_weapon = WeaponProfile(
        None,
        "Test CC Weapon",
        burst=2,
        damage=2,
        properties=("CC",),
    )
    main = awa.Combatant(
        "MA L5",
        main_row,
        awa.profile_from_row(main_row, cover_save_mod=3),
        active_weapon,
        awa._normalized_traits(main_row),
        False,
    )
    target = awa.Combatant(
        "Duelist",
        target_row,
        awa.profile_from_row(target_row, cover_save_mod=3),
        reactive_weapon,
        awa._normalized_traits(target_row),
        False,
    )

    active_side, reactive_side, scored_side = awa._scenario_sides(
        main=main,
        target=target,
        weapon=active_weapon,
        target_weapon=reactive_weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
    )

    assert scored_side == "active"
    assert active_side.success_value == 23
    assert active_side.burst == 2
    assert active_side.special_dice == 1
    assert reactive_side.success_value == 15
    assert reactive_side.burst == 2
    assert reactive_side.special_dice == 0


def test_natural_born_warrior_ignores_enemy_close_combat_negative_mods() -> None:
    shooter_row = row(
        isc="Warriors",
        option="NBW",
        unit_option="'NBW': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Natural Born Warrior"],
    )
    shooter_row["cc"] = 18
    plain_row = dict(shooter_row)
    plain_row["skill_names_json"] = json.dumps([])
    target_row = row(
        isc="Debuff Duelists",
        option="MA CC ATTACK",
        unit_option="'MA CC ATTACK': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Martial Arts L2", "CC Attack [-6]"],
    )
    target_row["cc"] = 18
    weapon = WeaponProfile(None, "CC Weapon", burst=1, damage=2, properties=("CC",))
    shooter = awa.Combatant(
        "NBW",
        shooter_row,
        awa.profile_from_row(shooter_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(shooter_row),
        False,
    )
    plain = awa.Combatant(
        "Plain",
        plain_row,
        awa.profile_from_row(plain_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(plain_row),
        False,
    )
    target = awa.Combatant(
        "Debuff duelist",
        target_row,
        awa.profile_from_row(target_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )

    assert awa._success_value(shooter, target, weapon, 0, target_in_cover=False) == 18
    assert awa._success_value(plain, target, weapon, 0, target_in_cover=False) == 9


def test_close_combat_cc_attack_positive_mods_and_burst_bonus() -> None:
    shooter_row = row(
        isc="Attack Duelists",
        option="CC ATTACKER",
        unit_option="'CC ATTACKER': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=["CC Attack [+9]", "CC Attack [+1B]"],
    )
    shooter_row["cc"] = 14
    target_row = row(
        isc="Targets",
        option="TARGET",
        unit_option="'TARGET': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
    )
    target_row["cc"] = 14
    weapon = WeaponProfile(None, "CC Weapon", burst=1, damage=2, properties=("CC",))
    shooter = awa.Combatant(
        "CC attacker",
        shooter_row,
        awa.profile_from_row(shooter_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(shooter_row),
        False,
    )
    target = awa.Combatant(
        "Target",
        target_row,
        awa.profile_from_row(target_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(target_row),
        False,
    )

    active_side, _, _ = awa._scenario_sides(
        main=shooter,
        target=target,
        weapon=weapon,
        target_weapon=weapon,
        range_context={"range_mod": 0, "distance": 0},
        main_is_active=True,
    )

    assert active_side.success_value == 23
    assert active_side.burst == 2


def test_all_weapon_neutralization_preserves_only_close_combat_skills() -> None:
    combatant_row = row(
        isc="Context Fighters",
        option="CONTEXT",
        unit_option="'CONTEXT': [CC Weapon]",
        weapons=["CC Weapon"],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        skills=[
            "Martial Arts L3",
            "Natural Born Warrior",
            "CC Attack [-3]",
            "Berserk [+3]",
            "Mimetism [-3]",
        ],
    )
    weapon = WeaponProfile(None, "CC Weapon", burst=1, damage=2, properties=("CC",))
    combatant = awa.Combatant(
        "Context fighter",
        combatant_row,
        awa.profile_from_row(combatant_row, cover_save_mod=3),
        weapon,
        awa._normalized_traits(combatant_row),
        True,
    )

    neutralized = awa._all_weapon_score_combatant(combatant)

    assert json.loads(neutralized.row["skill_names_json"]) == [
        "Martial Arts L3",
        "Natural Born Warrior",
        "CC Attack [-3]",
        "Berserk [+3]",
    ]
    assert "martial arts l3" in neutralized.traits
    assert "natural born warrior" in neutralized.traits
    assert "cc attack [-3]" in neutralized.traits
    assert "berserk [+3]" in neutralized.traits
    assert "mimetism [-3]" not in neutralized.traits
    assert neutralized.can_fireteam is False


def test_hacking_programs_are_excluded_from_all_weapon_scoring() -> None:
    records = build_all_weapon_analysis_records(
        metadata_payload(),
        unit_profiles_df(),
        exact_combination_budget=20**2,
    )

    weapon_names = {record["weapon_display_name"] for record in records}

    assert "Carbonite" not in weapon_names
    assert "Oblivion" not in weapon_names
    assert "Spotlight" not in weapon_names
    assert "Trinity" not in weapon_names


def test_build_all_weapon_analysis_to_output_writes_parquet(tmp_path) -> None:
    summary = build_all_weapon_analysis_to_output(
        metadata_payload(),
        unit_profiles_df(),
        tmp_path,
        exact_combination_budget=20**2,
    )

    assert summary.ok
    assert summary.row_count > 0
    path = tmp_path / "all_weapon_analysis.parquet"
    assert path.exists()
    loaded = pd.read_parquet(path)
    assert len(loaded) == summary.row_count
    assert "active_overall_score" in loaded.columns
    assert default_all_weapon_analysis_dir(tmp_path) == (tmp_path / "weapon_analysis" / "raw_simulations")


def test_build_all_weapon_scores_to_output_writes_requested_parquet(tmp_path) -> None:
    summary = build_all_weapon_scores_to_output(
        metadata_payload(),
        unit_profiles_df(),
        tmp_path,
        exact_combination_budget=20**2,
        write_raw_analysis=True,
    )

    assert summary.ok
    assert summary.row_count > 0
    assert summary.parquet_path == tmp_path / ALL_WEAPON_SCORES_FILENAME
    assert summary.raw_parquet_path == tmp_path / "raw_simulations" / "all_weapon_analysis.parquet"
    assert summary.raw_row_count > summary.row_count
    assert default_all_weapon_scores_dir(tmp_path) == tmp_path / "weapon_analysis"
    loaded = pd.read_parquet(summary.parquet_path)
    assert len(loaded) == summary.row_count
    assert len(loaded) == loaded["weapon_name"].nunique()
    assert list(loaded.columns[:13]) == [
        "weapon_id",
        "weapon_name",
        "weapon_variant",
        "active_short_range_score",
        "active_medium_range_score",
        "active_long_range_score",
        "active_best_score",
        "active_overall_score",
        "aro_short_range_score",
        "aro_medium_range_score",
        "aro_long_range_score",
        "aro_best_score",
        "aro_overall_score",
    ]
    assert (
        loaded.loc[
            loaded["weapon_name"] == "AP Heavy Machine Gun",
            "weapon_variant",
        ].iloc[0]
        == "AP"
    )
    assert "target_label" not in loaded.columns
    assert "weapon_display_name" not in loaded.columns
    assert "weapon_mode" not in loaded.columns
    assert "target_labels_json" in loaded.columns
    assert "target_average_bs" in loaded.columns
    expected_scores = {
        "active_short_range_score",
        "active_medium_range_score",
        "active_long_range_score",
        "active_overall_score",
        "active_best_score",
        "aro_short_range_score",
        "aro_medium_range_score",
        "aro_long_range_score",
        "aro_overall_score",
        "aro_best_score",
    }
    assert expected_scores <= set(loaded.columns)
    for column in expected_scores:
        assert all((value * 2).is_integer() for value in loaded[column].dropna())
    assert summary.raw_parquet_path.exists()


def test_write_all_weapon_scores_output_splits_close_combat_excel_sheet(tmp_path) -> None:
    openpyxl = pytest.importorskip("openpyxl")
    records = [
        {
            "weapon_id": 1,
            "weapon_name": "Combi Rifle",
            "weapon_category": "good",
            "properties_json": "[]",
            "best_range_label": "<= 16",
            "active_overall_score": 7.0,
            "aro_overall_score": 4.0,
        },
        {
            "weapon_id": 2,
            "weapon_name": "Knife",
            "weapon_category": "close-combat",
            "properties_json": '["CC"]',
            "best_range_label": "range_0",
            "active_overall_score": 3.0,
            "aro_overall_score": 5.0,
        },
        {
            "weapon_id": 3,
            "weapon_name": "DA CC Weapon",
            "weapon_category": "close-combat",
            "properties_json": '["CC"]',
            "best_range_label": "range_0",
            "active_overall_score": 9.0,
            "aro_overall_score": 6.0,
        },
    ]

    summary = awa.write_all_weapon_scores_output(tmp_path, records)

    assert summary.ok
    workbook = openpyxl.load_workbook(tmp_path / "all_weapons_scores.xlsx")
    assert workbook.sheetnames == ["All Weapons", "CC Weapons"]

    all_sheet = workbook["All Weapons"]
    cc_sheet = workbook["CC Weapons"]
    assert all_sheet.freeze_panes == "A2"
    assert cc_sheet.freeze_panes == "A2"
    assert all_sheet.auto_filter.ref == all_sheet.dimensions
    assert cc_sheet.auto_filter.ref == cc_sheet.dimensions
    assert all_sheet["A1"].font.bold
    assert all_sheet["A1"].fill.fgColor.rgb == "00D9D9D9"
    assert cc_sheet["A1"].font.bold
    assert cc_sheet["A1"].fill.fgColor.rgb == "00D9D9D9"

    all_headers = [cell.value for cell in all_sheet[1]]
    cc_headers = [cell.value for cell in cc_sheet[1]]
    all_weapon_name_column = all_headers.index("weapon_name") + 1
    cc_weapon_name_column = cc_headers.index("weapon_name") + 1
    assert [
        row[0]
        for row in all_sheet.iter_rows(
            min_row=2,
            min_col=all_weapon_name_column,
            max_col=all_weapon_name_column,
            values_only=True,
        )
    ] == ["Combi Rifle"]
    assert [
        row[0]
        for row in cc_sheet.iter_rows(
            min_row=2,
            min_col=cc_weapon_name_column,
            max_col=cc_weapon_name_column,
            values_only=True,
        )
    ] == ["DA CC Weapon", "Knife"]


def test_build_unit_weapon_band_score_records_scores_each_band_and_x_visor() -> None:
    profiles = unit_profiles_df()
    firefly_mask = profiles["isc"] == "Fireflies Clandestine Demo Squad"
    profiles.loc[firefly_mask, "equipment_names_json"] = json.dumps(["X-Visor"])

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        profiles,
        exact_combination_budget=20**2,
    )

    assert len(records) == len(profiles)
    assert set(UNIT_WEAPON_BAND_SCORE_COLUMNS) <= set(records[0])
    firefly = next(record for record in records if record["isc"] == "Fireflies Clandestine Demo Squad")
    assert 1 <= firefly["weapon_band_score_16"] <= 10
    assert not any(key.startswith("weapon_band_stats_") for key in firefly)

    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        exact_combination_budget=20**2,
    )
    stats = next(
        candidate
        for candidate in candidates
        if candidate["isc"] == "Fireflies Clandestine Demo Squad"
        and candidate["range_band"] == "32"
        and candidate["weapon_display_name"] == "Combi Rifle"
    )
    assert stats["range_mod"] == -3
    assert stats["range_mod_after_x_visor"] == 0
    assert "face_to_face_win_probability" in stats
    assert "wounds_per_order" in stats


def test_build_unit_weapon_band_score_records_preserves_repeated_partial_ids() -> None:
    profiles = unit_profiles_df().iloc[[0, 0, 1]].copy().reset_index(drop=True)
    profiles["profile_name"] = profiles["isc"]
    profiles["option_id"] = 1
    profiles = profiles.drop(columns=["sectorial_id", "unit_id", "profile_id", "isc", "option_name"])

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        exact_combination_budget=20**2,
    )

    assert len(records) == len(profiles)
    orc_records = [record for record in records if record["unit_option_name"] == "'ORC': [MULTI Rifle]"]
    assert len(orc_records) == 2
    assert all(record["weapon_band_score_16"] is not None for record in orc_records)


def test_unit_weapon_band_scores_include_hacking_programs_from_devices() -> None:
    hacker = row(
        isc="Test Hackers",
        option="TEST HACKER",
        unit_option="'TEST HACKER': [Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device"],
    )
    hacker["wip"] = 14
    profiles = pd.concat([unit_profiles_df(), pd.DataFrame([hacker])], ignore_index=True)

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle")],
        exact_combination_budget=20**2,
    )

    hacker_record = next(record for record in records if record["isc"] == "Test Hackers")
    assert hacker_record["weapon_band_best_weapon_16"] in {"Carbonite", "Oblivion", "Spotlight"}
    assert not any(key.startswith("weapon_band_stats_") for key in hacker_record)
    assert hacker_record["weapon_band_score_96"] is not None
    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle")],
        exact_combination_budget=20**2,
    )
    stats = next(
        candidate
        for candidate in candidates
        if candidate["isc"] == "Test Hackers"
        and candidate["range_band"] == "16"
        and candidate["weapon_display_name"] == hacker_record["weapon_band_best_weapon_16"]
    )
    assert stats["is_hacking_program"] is True
    assert stats["range_mod"] == 0
    assert stats["target_count"] == 1


def test_unit_weapon_band_scores_use_category_target_weight_multipliers() -> None:
    ap_hmg_row = row(
        isc="Anti Armor Testers",
        option="AP HMG",
        unit_option="'AP HMG': [AP Heavy Machine Gun]",
        weapons=["AP Heavy Machine Gun"],
        bs=14,
        arm=3,
        bts=3,
        wounds=2,
        type_="HI",
    )
    profiles = pd.concat([unit_profiles_df(), pd.DataFrame([ap_hmg_row])], ignore_index=True)

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        profiles,
        target_specs=(
            awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle", id="orc"),
            awa.TargetSpec(
                "Squalos TAG HMG",
                "Squalos",
                "SQUALO",
                "Heavy Machine Gun",
                id="squalos",
            ),
        ),
        weapon_categories=(
            WeaponCategory(
                key="anti_armor",
                label="Anti-armor",
                name=("AP Heavy Machine Gun",),
                active_target_weight_multipliers={"orc": 2.0, "squalos": 3.0},
            ),
        ),
        exact_combination_budget=20**2,
    )

    ap_hmg = next(record for record in records if record["isc"] == "Anti Armor Testers")
    assert not any(key.startswith("weapon_band_stats_") for key in ap_hmg)
    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        target_specs=(
            awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle", id="orc"),
            awa.TargetSpec(
                "Squalos TAG HMG",
                "Squalos",
                "SQUALO",
                "Heavy Machine Gun",
                id="squalos",
            ),
        ),
        weapon_categories=(
            WeaponCategory(
                key="anti_armor",
                label="Anti-armor",
                name=("AP Heavy Machine Gun",),
                active_target_weight_multipliers={"orc": 2.0, "squalos": 3.0},
            ),
        ),
        exact_combination_budget=20**2,
    )
    stats = next(
        candidate
        for candidate in candidates
        if candidate["isc"] == "Anti Armor Testers"
        and candidate["range_band"] == "16"
        and candidate["weapon_display_name"] == "AP Heavy Machine Gun"
    )
    target_weights = json.loads(stats["target_weights_json"])

    assert stats["weapon_display_name"] == "AP Heavy Machine Gun"
    assert stats["target_weight_total"] == pytest.approx(5.0)
    assert {item["id"]: item["weight"] for item in target_weights} == {
        "orc": 2.0,
        "squalos": 3.0,
    }
    assert {item["label"]: item["weight"] for item in target_weights} == {
        "ORC Trooper": 2.0,
        "Squalos TAG HMG": 3.0,
    }


def test_hacking_programs_use_reset_and_killer_hacking_defense() -> None:
    active_hacker = row(
        isc="Test Hackers",
        option="TEST HACKER",
        unit_option="'TEST HACKER': [Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device"],
    )
    active_hacker["wip"] = 14
    killer_hacker = row(
        isc="Enemy Hackers",
        option="ENEMY KHD",
        unit_option="'ENEMY KHD': [Killer Hacking Device, Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Killer Hacking Device"],
    )
    killer_hacker["wip"] = 13
    profiles = pd.concat(
        [unit_profiles_df(), pd.DataFrame([active_hacker, killer_hacker])],
        ignore_index=True,
    )

    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        unit_profile_rows=[active_hacker],
        target_specs=[awa.TargetSpec("Enemy KHD", "Enemy Hackers", "ENEMY KHD")],
        exact_combination_budget=20**2,
    )
    carbonite = next(
        candidate
        for candidate in candidates
        if candidate["weapon_display_name"] == "Carbonite" and candidate["range_band"] == "16"
    )

    assert carbonite["hit_probability"] > 0
    assert carbonite["opponent_hit_probability"] > 0
    assert carbonite["opponent_wounds_per_order"] > 0
    assert carbonite["range_mod"] == 0


def test_killer_hacking_programs_only_score_into_hacker_targets() -> None:
    killer_hacker = row(
        isc="Test Killer Hackers",
        option="TEST KHD",
        unit_option="'TEST KHD': [Killer Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Killer Hacking Device"],
    )
    killer_hacker["wip"] = 14
    enemy_hacker = row(
        isc="Enemy Hackers",
        option="ENEMY HACKER",
        unit_option="'ENEMY HACKER': [Hacking Device, Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device"],
    )
    profiles = pd.concat(
        [unit_profiles_df(), pd.DataFrame([killer_hacker, enemy_hacker])],
        ignore_index=True,
    )

    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        unit_profile_rows=[killer_hacker],
        target_specs=[
            awa.TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle"),
            awa.TargetSpec("Enemy Hacker", "Enemy Hackers", "ENEMY HACKER"),
        ],
        exact_combination_budget=20**2,
    )
    trinity = [candidate for candidate in candidates if candidate["weapon_display_name"] == "Trinity"]

    assert trinity
    assert {candidate["target_count"] for candidate in trinity} == {1}


def test_evo_support_programs_are_not_scored_as_attack_weapons() -> None:
    evo_hacker = row(
        isc="EVO Hackers",
        option="EVO HACKER",
        unit_option="'EVO HACKER': [EVO Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["EVO Hacking Device"],
    )

    weapons = awa._unit_weapon_profiles(metadata_payload(), evo_hacker)

    assert weapons == []


def test_unit_weapon_band_scores_can_use_category_stat_block() -> None:
    profiles = unit_profiles_df()
    firefly_mask = profiles["isc"] == "Fireflies Clandestine Demo Squad"
    profiles.loc[firefly_mask, "bs"] = 9

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        profiles,
        weapon_categories=(
            WeaponCategory(
                key="ok",
                label="Ok weapons",
                name=("Combi Rifle",),
                stat_block=StatBlockSpec("Configured line shooter", bs=13, can_fireteam=True),
            ),
        ),
        use_category_stat_blocks=True,
        exact_combination_budget=20**2,
    )

    firefly = next(record for record in records if record["isc"] == "Fireflies Clandestine Demo Squad")
    assert firefly["unit_option_name"] == "'FIREFLY': [Combi Rifle]"
    assert firefly["weapon_band_best_weapon_16"] == "Combi Rifle"
    assert not any(key.startswith("weapon_band_stats_") for key in firefly)
    candidates = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        weapon_categories=(
            WeaponCategory(
                key="ok",
                label="Ok weapons",
                name=("Combi Rifle",),
                stat_block=StatBlockSpec("Configured line shooter", bs=13, can_fireteam=True),
            ),
        ),
        use_category_stat_blocks=True,
        exact_combination_budget=20**2,
    )
    stats = next(
        candidate
        for candidate in candidates
        if candidate["isc"] == "Fireflies Clandestine Demo Squad"
        and candidate["range_band"] == "16"
        and candidate["weapon_display_name"] == "Combi Rifle"
    )
    assert stats["weapon_category"] == "ok"
    assert stats["main_profile_source"] == "weapon_category_stat_block"
    assert stats["main_unit"] == "Configured line shooter"
    assert stats["main_bs"] == 13


def test_unit_weapon_band_records_resolve_display_weapon_modifiers() -> None:
    profiles = pd.DataFrame(
        [
            row(
                isc="Squalos Mk-II",
                option="SQUALO",
                unit_option="'SQUALO': [Heavy Machine Gun [+1B]]",
                weapons=["Heavy Machine Gun [+1B]"],
                bs=15,
                arm=6,
                bts=6,
                wounds=3,
                type_="TAG",
            ),
            row(
                isc="Orc Troops",
                option="ORC",
                unit_option="'ORC': [MULTI Rifle [PS=6]]",
                weapons=["MULTI Rifle [PS=6]"],
                bs=14,
                arm=4,
                bts=3,
                wounds=2,
                type_="HI",
            ),
            row(
                isc="RacerBots",
                option="RACERBOT",
                unit_option="'RACERBOT': [Adhesive Launcher Rifle]",
                weapons=["Adhesive Launcher Rifle"],
                bs=11,
                arm=0,
                bts=3,
                wounds=1,
                type_="REM",
            ),
        ]
    )

    hmg = resolve_row_weapon(
        metadata_payload(),
        profiles.iloc[0].to_dict(),
        "Heavy Machine Gun [+1B]",
    )
    multi_rifle = resolve_row_weapon(
        metadata_payload(),
        profiles.iloc[1].to_dict(),
        "MULTI Rifle [PS=6]",
    )
    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        pd.concat([unit_profiles_df(), profiles], ignore_index=True),
        exact_combination_budget=20**2,
    )
    modified_records = [
        record
        for record in records
        if record["unit_option_name"]
        in {
            "'SQUALO': [Heavy Machine Gun [+1B]]",
            "'ORC': [MULTI Rifle [PS=6]]",
            "'RACERBOT': [Adhesive Launcher Rifle]",
        }
    ]

    assert hmg.burst == 5
    assert hmg.display_name == "Heavy Machine Gun [+1B]"
    assert multi_rifle.display_name == "MULTI Rifle [PS=6] (Anti-Materiel Mode)"
    assert len(modified_records) == 3
    assert all(record["weapon_band_score_16"] is not None for record in modified_records)
    assert not any(key.startswith("weapon_band_stats_") for record in modified_records for key in record)
    assert {record["weapon_band_best_weapon_16"] for record in modified_records} == {
        "Adhesive Launcher Rifle",
        "Heavy Machine Gun [+1B]",
        "MULTI Rifle [PS=6] (Anti-Materiel Mode)",
    }


def test_build_unit_role_score_records_scores_profiles_by_weapon_category_role() -> None:
    categories = (
        WeaponCategory(
            key="long-range",
            label="Active long-range weapons",
            name=("Heavy Machine Gun",),
            stat_block=StatBlockSpec("Long Range Active Gunfighter", bs=14),
        ),
        WeaponCategory(
            key="ok",
            label="Ok weapons",
            name=("Combi Rifle",),
            stat_block=StatBlockSpec("Short Range Active Gunfighter", bs=12),
        ),
        WeaponCategory(
            key="close-combat",
            label="Close-combat weapons",
            name=("CC Weapon",),
            stat_block=StatBlockSpec("Close-combat role", cc=20),
        ),
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        unit_profiles_df(),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range", "ok", "close-combat"),
        exact_combination_budget=20**2,
    )

    assert len(records) == len(unit_profiles_df()) * 3
    squalos_long = next(
        record for record in records if record["isc"] == "Squalos Mk-II" and record["role_key"] == "active_long-range"
    )
    squalos_cc = next(
        record for record in records if record["isc"] == "Squalos Mk-II" and record["role_key"] == "active_close-combat"
    )
    fennec_long = next(
        record for record in records if record["isc"] == "Fennec Fusiliers" and record["role_key"] == "active_long-range"
    )
    fennec_ok = next(record for record in records if record["isc"] == "Fennec Fusiliers" and record["role_key"] == "active_ok")

    assert squalos_long["role_label"] == "Long Range Active Gunfighter"
    assert squalos_long["role_best_weapon"] == "Heavy Machine Gun"
    assert 0.0 < squalos_long["role_score"] <= 10.0
    assert squalos_cc["role_best_weapon"] == "CC Weapon"
    assert squalos_cc["role_best_range_band"] == "0"
    assert fennec_long["role_has_candidate"] is False
    assert fennec_long["role_score"] == 0.0
    assert fennec_ok["role_has_candidate"] is True
    assert fennec_ok["role_best_weapon"] == "Combi Rifle"
    assert 0.0 < fennec_ok["role_score"] <= 10.0


def test_unit_role_score_uses_actual_profile_stats_for_role_score() -> None:
    low_bs = row(
        isc="Low BS Gunner",
        option="LOW",
        unit_option="'LOW': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=10,
        arm=1,
        bts=0,
        wounds=1,
    )
    high_bs = row(
        isc="High BS Gunner",
        option="HIGH",
        unit_option="'HIGH': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=15,
        arm=1,
        bts=0,
        wounds=1,
    )
    profiles = pd.DataFrame([low_bs, high_bs])
    categories = (
        WeaponCategory(
            key="long-range",
            label="Active long-range weapons",
            name=("Heavy Machine Gun",),
        ),
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range",),
        exact_combination_budget=20**2,
    )

    low = next(record for record in records if record["isc"] == "Low BS Gunner")
    high = next(record for record in records if record["isc"] == "High BS Gunner")

    assert high["role_raw_score"] > low["role_raw_score"]
    assert high["role_score"] > low["role_score"]
    assert high["role_score"] == pytest.approx(10.0)


def test_simulation_combat_role_scores_normalize_from_zero_to_ten() -> None:
    low_bs = row(
        isc="Low BS Gunner",
        option="LOW",
        unit_option="'LOW': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=10,
        arm=1,
        bts=0,
        wounds=1,
    )
    high_bs = row(
        isc="High BS Gunner",
        option="HIGH",
        unit_option="'HIGH': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=15,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_spec = next(role for role in default_simulation_score_roles() if role.label == "Long Range Gunfighter")

    records = awa.build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([low_bs, high_bs]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=(
            WeaponCategory(
                key="long-range",
                label="Long range",
                name=("Heavy Machine Gun",),
            ),
        ),
        all_weapon_scores=[
            weapon_score_row("Heavy Machine Gun", active=8.0, aro=6.0, active_long=9.0),
        ],
        role_specs=(role_spec,),
        exact_combination_budget=20**2,
    )
    low = next(record for record in records if record["isc"] == "Low BS Gunner")
    high = next(record for record in records if record["isc"] == "High BS Gunner")

    assert high["role_raw_score"] > low["role_raw_score"]
    assert low["simulation_role_label"] == "Long Range Gunfighter"
    assert low["role_score"] == pytest.approx(0.0)
    assert high["role_score"] == pytest.approx(10.0)


def test_simulation_scores_keep_duplicate_exported_loadouts_for_each_option(
    monkeypatch,
) -> None:
    first = row(
        isc="Duplicate Gunners",
        option="DUPLICATE",
        unit_option="'DUPLICATE GUNNER': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=0,
        wounds=1,
    )
    second = dict(first)
    for profile, option_id in ((first, 1), (second, 2)):
        profile.update(
            {
                "sectorial_id": None,
                "unit_id": None,
                "profile_id": None,
                "profile_name": "DUPLICATE GUNNERS",
                "option_name": None,
                "option_id": option_id,
            }
        )

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=1.0,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")
    profiles = pd.DataFrame([first, second])

    records = build_simulation_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[weapon_score_row("Combi Rifle", active=5.0, aro=3.0)],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    assert len(records) == 2
    assert all(record["role_has_candidate"] for record in records)

    enriched = awa.attach_simulation_role_scores_to_profiles(
        profiles,
        pd.DataFrame(records),
    )
    assert enriched["Medium Range Gunfighter"].notna().all()


def test_simulation_scores_weight_numeric_transmutation_profiles_by_vita_str(
    monkeypatch,
) -> None:
    full = row(
        isc="Transforming Gunner",
        option="FULL POWER",
        unit_option="'TRANSFORMER' [Transmutation [2]]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=14,
        arm=5,
        bts=3,
        wounds=3,
        type_="TAG",
        skills=["Transmutation [2]"],
    )
    weak = row(
        isc="Transforming Gunner",
        option="BATTLE-RAVAGED",
        unit_option="'TRANSFORMER': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=2,
        bts=0,
        wounds=3,
        type_="TAG",
    )
    for profile in (full, weak):
        profile["option_id"] = 4242

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        expected = 1.0 if "Transmutation [2]" in active.name else 0.1
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=expected,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([full, weak]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[weapon_score_row("Combi Rifle", active=5.0, aro=3.0)],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    by_profile = {str(record["option_name"]): record for record in records}
    full_record = by_profile["FULL POWER"]
    weak_record = by_profile["BATTLE-RAVAGED"]

    assert full_record["role_score"] == pytest.approx((10.0 * 2.0 / 3.0) + 0.0)
    assert weak_record["role_score"] == pytest.approx(full_record["role_score"])
    assert full_record["role_transformation_weighted"] is True
    assert full_record["role_transformation_threshold"] == 2
    assert full_record["role_transformation_total_vita_str"] == 3
    assert full_record["role_transformation_high_weight"] == pytest.approx(2.0 / 3.0)
    assert full_record["role_transformation_low_weight"] == pytest.approx(1.0 / 3.0)
    assert full_record["role_transformation_high_score"] == pytest.approx(10.0)
    assert full_record["role_transformation_low_score"] == pytest.approx(0.0)


def test_simulation_scores_pair_escape_system_with_matching_operator_only(
    monkeypatch,
) -> None:
    optimate = row(
        isc="Maximus Optimate",
        option="OPTIMATE",
        unit_option="'MAXIMUS OPTIMATE' [Transmutation [Escape System -3]]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=14,
        arm=6,
        bts=6,
        wounds=4,
        type_="TAG",
        skills=["Transmutation [Escape System -3]"],
    )
    operator = row(
        isc="Operator Maximus",
        option="OPERATOR",
        unit_option="'OPERATOR MAXIMUS': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=3,
        bts=3,
        wounds=4,
    )
    agent = row(
        isc="Maximus Agent",
        option="AGENT",
        unit_option="'MAXIMUS AGENT': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=13,
        arm=3,
        bts=3,
        wounds=1,
    )
    for profile in (optimate, operator, agent):
        profile["sectorial"] = "Same Sectorial"
        profile["option_id"] = 9001

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        if "MAXIMUS OPTIMATE" in active.name:
            expected = 1.0
        elif "OPERATOR MAXIMUS" in active.name:
            expected = 0.1
        else:
            expected = 0.8
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=expected,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([optimate, operator, agent]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[weapon_score_row("Combi Rifle", active=5.0, aro=3.0)],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    by_option = {str(record["option_name"]): record for record in records}

    assert by_option["OPTIMATE"]["role_score"] == pytest.approx(7.5)
    assert by_option["OPERATOR"]["role_score"] == pytest.approx(7.5)
    assert by_option["OPTIMATE"]["role_transformation_high_weight"] == pytest.approx(0.75)
    assert by_option["OPTIMATE"]["role_transformation_low_weight"] == pytest.approx(0.25)
    assert "role_transformation_weighted" not in by_option["AGENT"]
    assert by_option["AGENT"]["role_score"] != pytest.approx(7.5)


def test_simulation_scores_pair_escape_system_with_single_family_operator(
    monkeypatch,
) -> None:
    anaconda = row(
        isc="Anaconda TAG",
        option="TAG HMG",
        unit_option="'ANACONDA' [Transmutation [Escape System -2]]: [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=7,
        bts=6,
        wounds=3,
        type_="TAG",
        skills=["Transmutation [Escape System -2]"],
    )
    operator = row(
        isc="Anaconda Operator",
        option="OPERATOR",
        unit_option="'OPERATOR': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=3,
    )
    unrelated_operator = row(
        isc="Other Operator",
        option="OTHER",
        unit_option="'OTHER OPERATOR': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=12,
        arm=1,
        bts=3,
        wounds=3,
    )
    anaconda["sectorial"] = "Same Sectorial"
    anaconda["profile_name"] = "ANACONDA, Mercenary TAG Squad"
    anaconda["option_id"] = 2002
    operator["sectorial"] = "Same Sectorial"
    operator["profile_name"] = "ANACONDA OPERATOR"
    operator["option_id"] = 1001
    unrelated_operator["sectorial"] = "Same Sectorial"
    unrelated_operator["profile_name"] = "OTHER OPERATOR"
    unrelated_operator["option_id"] = 1001

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        expected = 1.0 if "ANACONDA" in active.name else 0.1
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=expected,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([anaconda, operator, unrelated_operator]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[
            weapon_score_row("Heavy Machine Gun", active=7.0, aro=4.0),
            weapon_score_row("Combi Rifle", active=5.0, aro=3.0),
        ],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    by_option = {str(record["option_name"]): record for record in records}

    assert by_option["TAG HMG"]["role_score"] == pytest.approx(10.0 * 2.0 / 3.0)
    assert by_option["OPERATOR"]["role_score"] == pytest.approx(10.0 * 2.0 / 3.0)
    assert by_option["TAG HMG"]["role_transformation_high_weight"] == pytest.approx(2.0 / 3.0)
    assert "role_transformation_weighted" not in by_option["OTHER"]


def test_simulation_scores_do_not_weight_nonnumeric_transmutation_modes(
    monkeypatch,
) -> None:
    mounted = row(
        isc="Mode Switch Gunner",
        option="MOUNTED",
        unit_option="'MODE SWITCH' [Transmutation [Auto]]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=14,
        arm=2,
        bts=0,
        wounds=1,
        skills=["Transmutation [Auto]"],
    )
    dismounted = row(
        isc="Mode Switch Gunner",
        option="DISMOUNTED",
        unit_option="'MODE SWITCH': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=10,
        arm=1,
        bts=0,
        wounds=1,
    )
    for profile in (mounted, dismounted):
        profile["option_id"] = 5151

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        expected = 1.0 if "Transmutation [Auto]" in active.name else 0.1
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=expected,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([mounted, dismounted]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[weapon_score_row("Combi Rifle", active=5.0, aro=3.0)],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    by_profile = {str(record["option_name"]): record for record in records}

    assert by_profile["MOUNTED"]["role_score"] == pytest.approx(10.0)
    assert by_profile["DISMOUNTED"]["role_score"] == pytest.approx(0.0)
    assert "role_transformation_weighted" not in by_profile["MOUNTED"]


def test_medium_range_gunfighter_uses_scored_weapons_without_category_gates(
    monkeypatch,
) -> None:
    metadata = metadata_payload()
    metadata["weapons"] = [
        *metadata["weapons"],
        {
            "id": 210,
            "type": "WEAPON",
            "name": "AP Spitfire",
            "ammunition": 3,
            "burst": "4",
            "damage": "5",
            "saving": "ARM/2",
            "savingNum": "1",
            "properties": ["Suppressive Fire"],
            "distance": {
                "short": {"max": 8, "mod": "-3"},
                "med": {"max": 24, "mod": "+3"},
                "long": {"max": 32, "mod": "-3"},
            },
        },
        {
            "id": 211,
            "type": "WEAPON",
            "name": "Spitfire MULTI",
            "mode": "Anti-Material Mode",
            "ammunition": 3,
            "burst": "4",
            "damage": "5",
            "saving": "ARM/2",
            "savingNum": "1",
            "properties": ["Suppressive Fire"],
            "distance": {
                "short": {"max": 8, "mod": "-3"},
                "med": {"max": 24, "mod": "+3"},
                "long": {"max": 32, "mod": "-3"},
            },
        },
        {
            "id": 212,
            "type": "WEAPON",
            "name": "Thunderbolt",
            "ammunition": 2,
            "burst": "2",
            "damage": "6",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {
                "short": {"max": 8, "mod": "-3"},
                "med": {"max": 24, "mod": "0"},
                "long": {"max": 48, "mod": "+3"},
            },
        },
    ]
    profiles = pd.DataFrame(
        [
            row(
                isc="Armor Spitfires",
                option="AP",
                unit_option="'AP': [AP Spitfire]",
                weapons=["AP Spitfire"],
                bs=13,
                arm=3,
                bts=3,
                wounds=2,
                type_="HI",
            ),
            row(
                isc="Multi Spitfires",
                option="MULTI",
                unit_option="'MULTI': [Spitfire MULTI]",
                weapons=["Spitfire MULTI"],
                bs=13,
                arm=3,
                bts=3,
                wounds=2,
                type_="HI",
            ),
            row(
                isc="Thunderbolt Gunners",
                option="THUNDERBOLT",
                unit_option="'THUNDERBOLT': [Thunderbolt]",
                weapons=["Thunderbolt"],
                bs=13,
                arm=2,
                bts=3,
                wounds=1,
            ),
            row(
                isc="Continuous Spitfires",
                option="CONTINUOUS AP",
                unit_option="'CONTINUOUS AP': [Continuous Damage AP Spitfire]",
                weapons=["Continuous Damage AP Spitfire"],
                bs=13,
                arm=3,
                bts=3,
                wounds=2,
                type_="HI",
                skills=["BS Attack [Continuous Damage]"],
            ),
        ]
    )
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=1.0,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = build_simulation_score_records(
        metadata,
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[
            weapon_score_row("AP Spitfire", active=7.0, aro=3.0, active_medium=8.5),
            weapon_score_row("Spitfire MULTI", active=7.0, aro=3.0, active_medium=8.5),
            weapon_score_row("Thunderbolt", active=5.0, aro=2.0, active_medium=5.5),
        ],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    records_by_isc = {str(record["isc"]): record for record in records}

    for isc, weapon_name, score_value in (
        ("Armor Spitfires", "AP Spitfire", 8.5),
        ("Multi Spitfires", "Spitfire MULTI", 8.5),
        ("Thunderbolt Gunners", "Thunderbolt", 5.5),
        ("Continuous Spitfires", "Continuous Damage AP Spitfire", 8.5),
    ):
        record = records_by_isc[isc]
        assert record["simulation_role_label"] == "Medium Range Gunfighter"
        assert record["role_has_candidate"] is True
        assert str(record["role_best_weapon"]).startswith(weapon_name)
        assert record["role_best_range_band"] in {"16", "24"}
        expected_score_name = "AP Spitfire" if isc == "Continuous Spitfires" else weapon_name
        assert record["role_weapon_score_name"] == expected_score_name
        assert record["role_weapon_score_column"] == "active_medium_range_score"
        assert record["role_weapon_score_value"] == pytest.approx(score_value)


def test_range_simulation_roles_skip_weapons_without_score_rows(monkeypatch) -> None:
    metadata = metadata_payload()
    metadata["weapons"] = [
        *metadata["weapons"],
        {
            "id": 213,
            "type": "WEAPON",
            "name": "Prototype Rifle",
            "ammunition": 2,
            "burst": "3",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": [],
            "distance": {"med": {"max": 24, "mod": "+3"}},
        },
    ]
    profile = row(
        isc="Unscored Gunners",
        option="PROTOTYPE",
        unit_option="'PROTOTYPE': [Prototype Rifle]",
        weapons=["Prototype Rifle"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    role_spec = next(role for role in default_simulation_score_roles() if role.key == "medium_range_gunfighter")

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=1.0,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = build_simulation_score_records(
        metadata,
        pd.DataFrame([profile]),
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        all_weapon_scores=[weapon_score_row("Combi Rifle", active=4.0, aro=3.0)],
        role_specs=(role_spec,),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    record = records[0]

    assert record["simulation_role_label"] == "Medium Range Gunfighter"
    assert record["role_has_candidate"] is False
    assert record["role_score"] == pytest.approx(0.0)


def test_unit_role_score_can_score_reactive_roles() -> None:
    aro_piece = row(
        isc="ARO Gunners",
        option="HMG",
        unit_option="'HMG': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([aro_piece])
    categories = (
        WeaponCategory(
            key="long-range-aro",
            label="Long-range ARO weapons",
            name=("Heavy Machine Gun",),
        ),
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range-aro",),
        role_turns=("reactive",),
        exact_combination_budget=20**2,
    )

    record = records[0]

    assert record["role_key"] == "reactive_long-range-aro"
    assert record["role_turn"] == "reactive"
    assert record["role_best_weapon"] == "Heavy Machine Gun"
    assert record["role_has_candidate"] is True
    assert record["role_score"] == pytest.approx(10.0)


def test_unit_role_score_selects_weapon_from_all_weapon_scores(monkeypatch) -> None:
    hybrid = row(
        isc="Hybrid Gunners",
        option="HYBRID",
        unit_option="'HYBRID': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([hybrid])
    categories = (
        WeaponCategory(
            key="hybrid",
            label="Hybrid gunfighter",
            name=("Combi Rifle", "Heavy Machine Gun"),
        ),
    )

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        active_wounds = 2.0 if active.weapon.name == "Heavy Machine Gun" else 0.1
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=active_wounds,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=[
            weapon_score_row("Combi Rifle", active=10.0, aro=10.0),
            weapon_score_row("Heavy Machine Gun", active=1.0, aro=1.0),
        ],
        role_category_keys=("hybrid",),
        partial_cover_probability=0.0,
    )

    record = records[0]

    assert record["role_best_weapon"] == "Combi Rifle"
    assert record["role_weapon_score_source"] == "all_weapon_scores"
    assert record["role_weapon_score_name"] == "Combi Rifle"
    assert record["role_weapon_score_value"] == pytest.approx(10.0)


def test_unit_role_score_selects_range_specific_all_weapon_score_column() -> None:
    hmg = row(
        isc="Range Pickers",
        option="HMG",
        unit_option="'HMG': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([hmg])
    categories = (
        WeaponCategory(
            key="long-range",
            label="Long-range weapons",
            name=("Heavy Machine Gun",),
        ),
    )
    all_weapon_scores = pd.DataFrame(
        [
            weapon_score_row(
                "Heavy Machine Gun",
                active=1.0,
                aro=1.0,
                active_short=2.0,
                active_medium=4.0,
                active_long=9.0,
            ),
        ]
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=all_weapon_scores,
        role_category_keys=("long-range",),
        partial_cover_probability=0.0,
    )

    record = records[0]

    assert record["role_best_weapon"] == "Heavy Machine Gun"
    assert record["role_weapon_score_source"] == "all_weapon_scores"
    assert record["role_weapon_score_column"] == "active_long_range_score"
    assert record["role_weapon_score_range"] == "long_range"
    assert record["role_weapon_score_value"] == pytest.approx(9.0)


def test_unit_role_score_falls_back_to_raw_score_when_all_weapon_score_is_missing(
    monkeypatch,
) -> None:
    hybrid = row(
        isc="Fallback Gunners",
        option="HYBRID",
        unit_option="'HYBRID': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([hybrid])
    categories = (
        WeaponCategory(
            key="hybrid",
            label="Hybrid gunfighter",
            name=("Combi Rifle", "Heavy Machine Gun"),
        ),
    )

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        active_wounds = 2.0 if active.weapon.name == "Heavy Machine Gun" else 0.1
        return (
            dummy_firefight_result(
                active,
                reactive,
                orders=orders,
                active_expected_wounds=active_wounds,
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=[weapon_score_row("Sniper Rifle", active=10.0, aro=10.0)],
        role_category_keys=("hybrid",),
        partial_cover_probability=0.0,
    )

    record = records[0]

    assert record["role_has_candidate"] is True
    assert record["role_best_weapon"] == "Heavy Machine Gun"
    assert record["role_weapon_score_source"] == "all_weapon_scores"
    assert record["role_weapon_score_name"] == "Heavy Machine Gun"
    assert record["role_weapon_score_value"] is None


def test_unit_role_score_uses_special_dice_score_variant_only_for_fireteam_non_tags() -> None:
    fireteam_unit = row(
        isc="Fireteam Gunners",
        option="FT",
        unit_option="'FT': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
        fireteams=[{"fireteam_name": "Core"}],
    )
    tag = row(
        isc="Fireteam TAG",
        option="TAG",
        unit_option="'TAG': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=13,
        arm=7,
        bts=6,
        wounds=3,
        type_="TAG",
        fireteams=[{"fireteam_name": "Core"}],
    )
    profiles = pd.DataFrame([fireteam_unit, tag])
    categories = (
        WeaponCategory(
            key="hybrid",
            label="Hybrid gunfighter",
            name=("Combi Rifle", "Heavy Machine Gun"),
        ),
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=[
            weapon_score_row("Combi Rifle", active=1.0, aro=1.0),
            weapon_score_row("Combi Rifle [+1SD]", active=10.0, aro=10.0),
            weapon_score_row("Heavy Machine Gun", active=5.0, aro=5.0),
        ],
        role_category_keys=("hybrid",),
        partial_cover_probability=0.0,
    )

    fireteam_record = next(record for record in records if record["isc"] == "Fireteam Gunners")
    tag_record = next(record for record in records if record["isc"] == "Fireteam TAG")

    assert fireteam_record["role_best_weapon"] == "Combi Rifle"
    assert fireteam_record["role_weapon_score_name"] == "Combi Rifle [+1SD]"
    assert fireteam_record["role_weapon_score_uses_special_dice_variant"] is True
    assert tag_record["role_best_weapon"] == "Heavy Machine Gun"
    assert tag_record["role_weapon_score_name"] == "Heavy Machine Gun"
    assert tag_record["role_weapon_score_uses_special_dice_variant"] is False


def test_unit_role_score_swaps_all_weapon_score_side_for_neurocinetics() -> None:
    neuro = row(
        isc="Neuro Gunners",
        option="NEURO",
        unit_option="'NEURO': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
        skills=["Neurocinetics"],
    )
    total_reaction = row(
        isc="TR Gunners",
        option="TR",
        unit_option="'TR': [Combi Rifle, Heavy Machine Gun]",
        weapons=["Combi Rifle", "Heavy Machine Gun"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Total Reaction"],
    )
    profiles = pd.DataFrame([neuro, total_reaction])
    categories = (
        WeaponCategory(
            key="hybrid",
            label="Hybrid gunfighter",
            name=("Combi Rifle", "Heavy Machine Gun"),
        ),
    )

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=[
            weapon_score_row("Combi Rifle", active=1.0, aro=10.0),
            weapon_score_row("Heavy Machine Gun", active=10.0, aro=1.0),
        ],
        role_category_keys=("hybrid",),
        role_turns=("active", "reactive"),
        partial_cover_probability=0.0,
    )

    neuro_active = next(record for record in records if record["isc"] == "Neuro Gunners" and record["role_turn"] == "active")
    neuro_reactive = next(record for record in records if record["isc"] == "Neuro Gunners" and record["role_turn"] == "reactive")
    total_reaction_reactive = next(
        record for record in records if record["isc"] == "TR Gunners" and record["role_turn"] == "reactive"
    )

    assert neuro_active["role_best_weapon"] == "Combi Rifle"
    assert neuro_active["role_weapon_score_side"] == "aro"
    assert neuro_reactive["role_best_weapon"] == "Heavy Machine Gun"
    assert neuro_reactive["role_weapon_score_side"] == "active"
    assert total_reaction_reactive["role_best_weapon"] == "Heavy Machine Gun"
    assert total_reaction_reactive["role_weapon_score_side"] == "active"


def test_unit_role_score_uses_full_burst_active_and_burst_one_reactive(monkeypatch) -> None:
    unit_option_name = "'HMG': [Heavy Machine Gun]"
    hmg = row(
        isc="Burst Testers",
        option="HMG",
        unit_option=unit_option_name,
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([hmg])
    categories = (
        WeaponCategory(
            key="long-range",
            label="Active long-range weapons",
            name=("Heavy Machine Gun",),
        ),
    )
    captured_sides: list[tuple[SideInput, SideInput]] = []

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        captured_sides.append((active, reactive))
        return (
            FirefightResult(
                active_name=active.name,
                reactive_name=reactive.name,
                orders=orders,
                active_hit_probability=0.4,
                reactive_hit_probability=0.2,
                active_win_probability=0.3,
                reactive_win_probability=0.1,
                face_to_face_tie_probability=0.6,
                active_expected_wounds=0.5,
                reactive_expected_wounds=0.25,
                active_chance_1_plus_wounds=0.4,
                active_chance_2_plus_wounds=0.1,
                active_chance_3_plus_wounds=0.0,
                reactive_chance_1_plus_wounds=0.2,
                reactive_chance_2_plus_wounds=0.0,
                reactive_chance_3_plus_wounds=0.0,
                neither_causes_wounds_probability=0.5,
                active_wound_distribution={0: 0.6, 1: 0.4},
                reactive_wound_distribution={0: 0.8, 1: 0.2},
                joint_wound_distribution={(0, 0): 0.5},
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range",),
        role_turns=("active", "reactive"),
        partial_cover_probability=0.0,
    )

    active_bursts = [
        active.burst
        for active, _ in captured_sides
        if active.name == unit_option_name and active.action_type == "attack"
    ]
    reactive_bursts = [
        reactive.burst
        for _, reactive in captured_sides
        if reactive.name == unit_option_name and reactive.action_type == "attack"
    ]

    assert {record["role_key"] for record in records} == {
        "active_long-range",
        "reactive_long-range",
    }
    assert active_bursts
    assert set(active_bursts) == {4}
    assert reactive_bursts
    assert set(reactive_bursts) == {1}
    assert all(record["role_best_weapon"] == "Heavy Machine Gun" for record in records)


def test_unit_role_score_total_reaction_keeps_full_burst_in_reactive_role(monkeypatch) -> None:
    unit_option_name = "'TR HMG': [Heavy Machine Gun]"
    total_reaction_hmg = row(
        isc="Total Reaction Testers",
        option="TR HMG",
        unit_option=unit_option_name,
        weapons=["Heavy Machine Gun"],
        bs=12,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Total Reaction"],
    )
    profiles = pd.DataFrame([total_reaction_hmg])
    categories = (
        WeaponCategory(
            key="long-range",
            label="Active long-range weapons",
            name=("Heavy Machine Gun",),
        ),
    )
    captured_reactive_bursts: list[int] = []

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        if reactive.name == unit_option_name and reactive.action_type == "attack":
            captured_reactive_bursts.append(reactive.burst)
        return (
            FirefightResult(
                active_name=active.name,
                reactive_name=reactive.name,
                orders=orders,
                active_hit_probability=0.4,
                reactive_hit_probability=0.2,
                active_win_probability=0.3,
                reactive_win_probability=0.1,
                face_to_face_tie_probability=0.6,
                active_expected_wounds=0.5,
                reactive_expected_wounds=0.25,
                active_chance_1_plus_wounds=0.4,
                active_chance_2_plus_wounds=0.1,
                active_chance_3_plus_wounds=0.0,
                reactive_chance_1_plus_wounds=0.2,
                reactive_chance_2_plus_wounds=0.0,
                reactive_chance_3_plus_wounds=0.0,
                neither_causes_wounds_probability=0.5,
                active_wound_distribution={0: 0.6, 1: 0.4},
                reactive_wound_distribution={0: 0.8, 1: 0.2},
                joint_wound_distribution={(0, 0): 0.5},
            ),
            False,
        )

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    records = awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range",),
        role_turns=("reactive",),
        partial_cover_probability=0.0,
    )

    assert captured_reactive_bursts
    assert set(captured_reactive_bursts) == {4}
    assert records[0]["role_key"] == "reactive_long-range"
    assert records[0]["role_best_weapon"] == "Heavy Machine Gun"


def test_unit_role_score_neurocinetics_caps_active_burst_and_keeps_full_reactive(
    monkeypatch,
) -> None:
    unit_option_name = "'NEURO HMG': [Heavy Machine Gun]"
    neuro_hmg = row(
        isc="Neurocinetics Testers",
        option="NEURO HMG",
        unit_option=unit_option_name,
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Neurocinetics"],
    )
    profiles = pd.DataFrame([neuro_hmg])
    categories = (
        WeaponCategory(
            key="long-range",
            label="Active long-range weapons",
            name=("Heavy Machine Gun",),
        ),
    )
    captured_sides: list[tuple[SideInput, SideInput]] = []

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        captured_sides.append((active, reactive))
        return dummy_firefight_result(active, reactive, orders=orders), False

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)

    awa.build_unit_role_score_records(
        metadata_payload(),
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        role_category_keys=("long-range",),
        role_turns=("active", "reactive"),
        partial_cover_probability=0.0,
    )

    active_bursts = [
        active.burst
        for active, _ in captured_sides
        if active.name == unit_option_name and active.action_type == "attack"
    ]
    reactive_bursts = [
        reactive.burst
        for _, reactive in captured_sides
        if reactive.name == unit_option_name and reactive.action_type == "attack"
    ]

    assert active_bursts
    assert set(active_bursts) == {1}
    assert reactive_bursts
    assert set(reactive_bursts) == {4}


def test_build_simulation_score_records_outputs_requested_roles_and_dedupes() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 202,
            "type": "WEAPON",
            "name": "Chain Rifle",
            "ammunition": 2,
            "burst": "1",
            "damage": "7",
            "saving": "ARM",
            "savingNum": "1",
            "properties": ["Direct Template"],
            "distance": {"short": {"max": 20, "mod": "0"}},
        }
    )
    templater = row(
        isc="Template Testers",
        option="CHAIN",
        unit_option="'CHAIN': [Chain Rifle]",
        weapons=["Chain Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    profiles = pd.concat(
        [unit_profiles_df(), unit_profiles_df().iloc[[1]], pd.DataFrame([templater])],
        ignore_index=True,
    )
    categories = (
        WeaponCategory("long-range", "Long range weapons", ("Heavy Machine Gun",)),
        WeaponCategory("good", "Good weapons", ("Combi Rifle", "MULTI Rifle")),
        WeaponCategory("ok", "Ok weapons", ("Combi Rifle", "MULTI Rifle")),
        WeaponCategory("close_range", "Close range weapons", ("Combi Rifle", "Chain Rifle")),
        WeaponCategory("close-combat", "Close combat weapons", ("CC Weapon",)),
        WeaponCategory(
            "direct_template_trade",
            "Direct templates",
            ("Chain Rifle",),
            match_direct_template=True,
        ),
    )

    records = build_simulation_score_records(
        metadata,
        profiles,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        all_weapon_scores=[
            weapon_score_row("Combi Rifle", active=4.0, aro=3.0, active_medium=7.0),
            weapon_score_row("Heavy Machine Gun", active=8.0, aro=6.0, active_long=9.0),
            weapon_score_row("CC Weapon", active=5.0, aro=5.0),
            weapon_score_row("Chain Rifle", active=6.0, aro=6.0),
        ],
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    role_labels = {role.label for role in default_simulation_score_roles()}
    direct_template_role = next(role for role in default_simulation_score_roles() if role.key == "direct_templater")
    assert len(records) == (len(unit_profiles_df()) + 1) * len(role_labels)
    assert {record["simulation_role_label"] for record in records} == role_labels
    assert direct_template_role.label == "Direct Template"
    assert direct_template_role.category_keys == ("direct_template_trade",)

    squalos_long = next(
        record
        for record in records
        if record["isc"] == "Squalos Mk-II" and record["simulation_role_key"] == "long_range_gunfighter"
    )
    fennec_medium = next(
        record
        for record in records
        if record["isc"] == "Fennec Fusiliers" and record["simulation_role_key"] == "medium_range_gunfighter"
    )
    fennec_cc = next(
        record
        for record in records
        if record["isc"] == "Fennec Fusiliers" and record["simulation_role_key"] == "close_combattant"
    )
    templater_record = next(
        record
        for record in records
        if record["isc"] == "Template Testers" and record["simulation_role_key"] == "direct_templater"
    )
    fennec_template = next(
        record
        for record in records
        if record["isc"] == "Fennec Fusiliers" and record["simulation_role_key"] == "direct_templater"
    )

    assert squalos_long["role_best_weapon"] == "Heavy Machine Gun"
    assert squalos_long["role_best_range_band"] in {"32", "40", "48", "96"}
    assert fennec_medium["role_best_weapon"] == "Combi Rifle"
    assert fennec_medium["role_best_range_band"] in {"16", "24"}
    assert fennec_cc["role_best_weapon"] == "CC Weapon"
    assert fennec_cc["role_best_range_band"] == "0"
    assert templater_record["role_turn"] == "reactive"
    assert templater_record["role_best_weapon"] == "Chain Rifle"
    assert templater_record["role_best_range_band"] == "8"
    assert "direct_template_trade" in json.loads(templater_record["weapon_categories_json"])
    assert fennec_template["role_has_candidate"] is False


def test_derived_simulation_roles_score_msv_albedo_and_dz_defense() -> None:
    msv2 = row(
        isc="MSV Shooters",
        option="MSV2",
        unit_option="'MSV2': [Multispectral Visor L2]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["Multispectral Visor L2"],
    )
    msv3 = row(
        isc="MSV Shooters",
        option="MSV3",
        unit_option="'MSV3': [MSV3]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["MSV3"],
    )
    albedo_minus_3 = row(
        isc="Albedo Shooters",
        option="ALBEDO -3",
        unit_option="'ALBEDO -3': [Albedo -3]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Albedo -3"],
    )
    albedo_minus_6 = row(
        isc="Albedo Shooters",
        option="ALBEDO -6",
        unit_option="'ALBEDO -6': [Albedo -6]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Albedo -6"],
    )
    defender = row(
        isc="DZ Shells",
        option="DEFENDER",
        unit_option="'DEFENDER': [Minelayer, Decoy, Deployable Repeater]",
        weapons=["Shock Mines"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Minelayer", "Decoy", "Camouflage", "Hidden Deployment", "Holomask"],
        equipment=["Deployable Repeater", "CrazyKoala"],
    )
    tinbot_repeater = row(
        isc="DZ Shells",
        option="TINBOT REPEATER",
        unit_option="'TINBOT REPEATER': [Tinbot (Repeater)]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["Tinbot (Repeater)"],
    )
    hidden_only = row(
        isc="Hidden Shells",
        option="HIDDEN",
        unit_option="'HIDDEN': [Hidden Deployment]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Hidden Deployment"],
    )
    plain = row(
        isc="Line Troopers",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_specs = tuple(
        role for role in default_simulation_score_roles() if role.key in {"msv_access", "albedo_shooter", "dz_defender"}
    )

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(
            [
                msv2,
                msv3,
                albedo_minus_3,
                albedo_minus_6,
                defender,
                tinbot_repeater,
                hidden_only,
                plain,
            ]
        ),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_unit_role = {(record["option_name"], record["simulation_role_key"]): record for record in records}

    assert len(records) == 8 * 3
    assert by_unit_role[("MSV2", "msv_access")]["role_score"] == pytest.approx(8.0)
    assert by_unit_role[("MSV2", "msv_access")]["role_best_weapon"] == "MSV2"
    assert by_unit_role[("MSV3", "msv_access")]["role_score"] == pytest.approx(1.0)
    assert by_unit_role[("ALBEDO -3", "albedo_shooter")]["role_score"] == pytest.approx(4.0)
    assert by_unit_role[("ALBEDO -6", "albedo_shooter")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("DEFENDER", "dz_defender")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("DEFENDER", "dz_defender")]["role_has_candidate"] is True
    assert by_unit_role[("TINBOT REPEATER", "dz_defender")]["role_score"] == pytest.approx(2.0)
    assert "Minelayer" in by_unit_role[("DEFENDER", "dz_defender")]["role_derived_score_breakdown_json"]
    assert "Hidden Deployment" not in by_unit_role[("DEFENDER", "dz_defender")]["role_derived_score_breakdown_json"]
    assert by_unit_role[("HIDDEN", "dz_defender")]["role_score"] == 0.0
    assert by_unit_role[("RIFLE", "msv_access")]["role_score"] == 0.0
    assert by_unit_role[("RIFLE", "albedo_shooter")]["role_score"] == 0.0
    assert by_unit_role[("RIFLE", "dz_defender")]["role_score"] == 0.0


def test_derived_simulation_roles_use_configured_role_weights() -> None:
    msv1 = row(
        isc="Config Shooters",
        option="MSV1",
        unit_option="'MSV1': [MSV1]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["MSV1"],
    )
    albedo = row(
        isc="Config Shooters",
        option="ALBEDO",
        unit_option="'ALBEDO': [Albedo -3]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Albedo -3"],
    )
    defender = row(
        isc="Config Shells",
        option="MINE",
        unit_option="'MINE': [Shock Mines]",
        weapons=["Shock Mines"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_specs = tuple(
        role for role in default_simulation_score_roles() if role.key in {"msv_access", "albedo_shooter", "dz_defender"}
    )

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([msv1, albedo, defender]),
        role_specs=role_specs,
        simulation_role_weights={
            "msv_access": {"MSV1": 6.5},
            "albedo_shooter": {"Albedo -3": 2.5},
            "dz_defender": {"non_minelayer_mine": 4.0, "max_score": 3.0},
        },
        exact_combination_budget=20**2,
    )
    by_unit_role = {(record["option_name"], record["simulation_role_key"]): record for record in records}

    assert by_unit_role[("MSV1", "msv_access")]["role_score"] == pytest.approx(6.5)
    assert by_unit_role[("ALBEDO", "albedo_shooter")]["role_score"] == pytest.approx(2.5)
    assert by_unit_role[("MINE", "dz_defender")]["role_score"] == pytest.approx(3.0)


def test_midfield_defender_scores_access_payload_concealment_and_deterrence() -> None:
    full_defender = row(
        isc="Midfield Shells",
        option="FULL",
        unit_option="'FULL': [Forward Deployment, Minelayer, CrazyKoala]",
        weapons=[
            "Shock Mines",
            "Adhesive Launcher Rifle",
            "Drop Bears",
            "Mine Dispenser",
            "Armed Turret",
        ],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=[
            "Forward Deployment [+8 in]",
            "Strategic Deployment",
            "Minelayer",
            "Camouflage",
            "Sixth Sense",
        ],
        equipment=["Repeater", "Deployable Repeater", "CrazyKoala", "Sensor"],
    )
    hidden_only = row(
        isc="Hidden Shells",
        option="HIDDEN",
        unit_option="'HIDDEN': [Hidden Deployment, Minelayer]",
        weapons=["Shock Mines"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Hidden Deployment", "Minelayer", "Camouflage"],
    )
    infiltration_mine = row(
        isc="Mine Shells",
        option="INFILTRATION MINE",
        unit_option="'INFILTRATION MINE': [Infiltration, Shock Mines]",
        weapons=["Shock Mines"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration"],
    )
    tinbot_repeater = row(
        isc="Midfield Shells",
        option="TINBOT REPEATER",
        unit_option="'TINBOT REPEATER': [Forward Deployment, Tinbot (Repeater)]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Forward Deployment [+4 in]"],
        equipment=["Tinbot (Repeater)"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "midfield_defender")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([full_defender, hidden_only, infiltration_mine, tinbot_repeater]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    full_breakdown = json.loads(by_option["FULL"]["role_derived_score_breakdown_json"])
    full_components = {component["component"] for component in full_breakdown}
    mine_breakdown = json.loads(by_option["INFILTRATION MINE"]["role_derived_score_breakdown_json"])
    mine_components = {component["component"] for component in mine_breakdown}
    tinbot_breakdown = json.loads(by_option["TINBOT REPEATER"]["role_derived_score_breakdown_json"])
    tinbot_components = {component["component"] for component in tinbot_breakdown}

    assert by_option["FULL"]["role_score"] == pytest.approx(10.0)
    assert by_option["FULL"]["role_has_candidate"] is True
    assert 'Forward Deployment [8"]' in full_components
    assert "Strategic Deployment" in full_components
    assert "payload subtotal" in full_components
    assert "deterrence subtotal" in full_components
    assert "non-Minelayer mine" not in full_components
    assert "Armed Turret" in full_components
    assert "perimeter weapon / CrazyKoala / MadTrap" in full_components
    assert by_option["HIDDEN"]["role_score"] == 0.0
    assert by_option["HIDDEN"]["role_has_candidate"] is False
    assert by_option["INFILTRATION MINE"]["role_score"] == pytest.approx(4.0)
    assert "non-Minelayer mine" in mine_components
    assert by_option["TINBOT REPEATER"]["role_score"] == pytest.approx(3.0)
    assert "Repeater" in tinbot_components


def test_midfield_defender_uses_configured_role_weights() -> None:
    defender = row(
        isc="Config Midfield Shells",
        option="CUSTOM",
        unit_option="'CUSTOM': [Forward Deployment, Camouflage]",
        weapons=["Shock Mines"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Forward Deployment [+4 in]", "Camouflage"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "midfield_defender")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([defender]),
        role_specs=role_specs,
        simulation_role_weights={
            "midfield_defender": {
                "max_score": 6.0,
                "forward_deployment_4": 2.0,
                "access_max_score": 2.0,
                "camouflage": 5.0,
                "concealment_max_score": 5.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(6.0)


def test_midfield_ambusher_scores_access_and_concealment_with_gate() -> None:
    capped_ambusher = row(
        isc="Ambushers",
        option="CAPPED",
        unit_option="'CAPPED': [Infiltration, Hidden Deployment]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=[
            "Forward Deployment [+8 in]",
            "Infiltration",
            "Camouflage",
            "Hidden Deployment",
            "Decoy",
            "Minelayer",
        ],
    )
    hidden_only = row(
        isc="Ambushers",
        option="HIDDEN",
        unit_option="'HIDDEN': [Hidden Deployment, Camouflage]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Hidden Deployment", "Camouflage"],
    )
    airborne = row(
        isc="Ambushers",
        option="AIRBORNE",
        unit_option="'AIRBORNE': [Parachutist, Combat Jump, Decoy]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Parachutist", "Combat Jump", "Decoy"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "midfield_ambusher")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([capped_ambusher, hidden_only, airborne]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    capped_breakdown = json.loads(by_option["CAPPED"]["role_derived_score_breakdown_json"])
    capped_components = {component["component"] for component in capped_breakdown}
    airborne_breakdown = json.loads(by_option["AIRBORNE"]["role_derived_score_breakdown_json"])
    airborne_components = [component["component"] for component in airborne_breakdown if component["category"] == "access"]

    assert by_option["CAPPED"]["role_score"] == pytest.approx(10.0)
    assert 'Forward Deployment [8"]' in capped_components
    assert "Infiltration" in capped_components
    assert "Hidden Deployment" in capped_components
    assert "access subtotal" in capped_components
    assert "concealment subtotal" in capped_components
    assert by_option["HIDDEN"]["role_score"] == 0.0
    assert by_option["HIDDEN"]["role_has_candidate"] is False
    assert by_option["AIRBORNE"]["role_score"] == pytest.approx(3.0)
    assert airborne_components == ["Parachutist / Combat Jump"]


def test_midfield_ambusher_uses_configured_role_weights() -> None:
    ambusher = row(
        isc="Config Ambushers",
        option="CUSTOM AMBUSHER",
        unit_option="'CUSTOM AMBUSHER': [Forward Deployment, Camouflage]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Forward Deployment [+4 in]", "Camouflage"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "midfield_ambusher")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([ambusher]),
        role_specs=role_specs,
        simulation_role_weights={
            "midfield_ambusher": {
                "max_score": 5.0,
                "forward_deployment_4": 3.0,
                "camouflage": 4.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(5.0)


def test_fast_alpha_striker_scores_deployment_distance_mobility_and_airborne_tax() -> None:
    sprinter = row(
        isc="Alpha Runners",
        option="SPRINTER",
        unit_option="'SPRINTER': [MOV 4-4]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=[],
    )
    sprinter["move_first"] = 4
    sprinter["move_second"] = 4
    infiltrator = row(
        isc="Alpha Runners",
        option="INFILTRATOR",
        unit_option="'INFILTRATOR': [Infiltration, Super-Jump]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration", "Super-Jump", 'Dodge [+4"]'],
    )
    infiltrator["ph"] = 13
    infiltrator["move_first"] = 6
    infiltrator["move_second"] = 4
    airborne = row(
        isc="Alpha Runners",
        option="AIRBORNE",
        unit_option="'AIRBORNE': [Parachutist, Combat Jump]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Parachutist", "Combat Jump"],
    )
    airborne["ph"] = 13
    airborne["move_first"] = 4
    airborne["move_second"] = 4
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "fast_alpha_striker")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([sprinter, infiltrator, airborne]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    infiltrator_breakdown = json.loads(by_option["INFILTRATOR"]["role_derived_score_breakdown_json"])
    airborne_breakdown = json.loads(by_option["AIRBORNE"]["role_derived_score_breakdown_json"])
    airborne_deployment_components = [
        component["component"] for component in airborne_breakdown if component["category"] == "deployment"
    ]
    airborne_diagnostics = {
        component["component"]: component["score"] for component in airborne_breakdown if component["category"] == "diagnostic"
    }

    assert by_option["SPRINTER"]["role_score"] == pytest.approx(2.0)
    assert by_option["SPRINTER"]["role_has_candidate"] is True
    assert by_option["INFILTRATOR"]["role_score"] == pytest.approx(10.0)
    assert {component["component"] for component in infiltrator_breakdown} >= {
        "Infiltration",
        "Super-Jump",
        "Dodge movement bonus",
        "deployment subtotal",
        "movement subtotal",
    }
    assert by_option["AIRBORNE"]["role_score"] == pytest.approx(6.0)
    assert airborne_deployment_components == ["Combat Jump / Parachutist"]
    assert airborne_diagnostics["orders to enemy DZ"] == pytest.approx(3.0)


def test_fast_alpha_striker_uses_configured_role_weights() -> None:
    alpha = row(
        isc="Config Alpha Runners",
        option="CONFIG ALPHA",
        unit_option="'CONFIG ALPHA': [Infiltration]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration"],
    )
    alpha["ph"] = 10
    alpha["move_first"] = 4
    alpha["move_second"] = 4
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "fast_alpha_striker")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([alpha]),
        role_specs=role_specs,
        simulation_role_weights={
            "fast_alpha_striker": {
                "max_score": 2.5,
                "deployment_cap": 1.0,
                "movement_cap": 2.0,
                "safe_route_multiplier": 1.0,
                "infiltration": 4.0,
                "infiltration_ph_baseline": 10.0,
                "infiltration_ph_min_multiplier": 1.0,
                "infiltration_ph_max_multiplier": 1.0,
                "movement_order_score_base": 4.0,
                "movement_order_score_per_order": 1.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(2.5)


def test_dz_alpha_striker_scores_enemy_dz_insertion_and_reliability() -> None:
    impersonator = row(
        isc="DZ Alpha Runners",
        option="IMPERSONATOR",
        unit_option="'IMPERSONATOR': [Impersonation, Camouflage]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=[
            "Impersonation",
            "Camouflage",
            "Hidden Deployment",
            "Killer Hacking Device",
            "Stealth",
        ],
    )
    infiltrator_override = row(
        isc="DZ Alpha Runners",
        option="INFILTRATION PH18",
        unit_option="'INFILTRATION PH18': [Infiltration [PH=18]]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration [PH=18]"],
    )
    infiltrator_ph13 = row(
        isc="DZ Alpha Runners",
        option="INFILTRATION PH13",
        unit_option="'INFILTRATION PH13': [Infiltration]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration"],
    )
    infiltrator_ph13["ph"] = 13
    infiltrator_ph11 = row(
        isc="DZ Alpha Runners",
        option="INFILTRATION PH11",
        unit_option="'INFILTRATION PH11': [Infiltration]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Infiltration"],
    )
    infiltrator_ph11["ph"] = 11
    combat_jump_override = row(
        isc="DZ Alpha Runners",
        option="COMBAT JUMP PH14",
        unit_option="'COMBAT JUMP PH14': [Combat Jump [PH=14]]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Combat Jump [PH=14]"],
    )
    combat_jump_ph10 = row(
        isc="DZ Alpha Runners",
        option="COMBAT JUMP PH10",
        unit_option="'COMBAT JUMP PH10': [Combat Jump]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Combat Jump"],
    )
    combat_jump_ph10["ph"] = 10
    cybermask_jump = row(
        isc="DZ Alpha Runners",
        option="CYBERMASK JUMP",
        unit_option="'CYBERMASK JUMP': [Combat Jump, Hacking Device Plus]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Combat Jump"],
        equipment=["Hacking Device Plus"],
    )
    cybermask_jump["ph"] = 13
    parachutist = row(
        isc="DZ Alpha Runners",
        option="PARACHUTIST",
        unit_option="'PARACHUTIST': [Parachutist [Enemy Deployment Zone], Stealth]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Parachutist [Enemy Deployment Zone]", "Stealth"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "dz_alpha_striker")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(
            [
                impersonator,
                infiltrator_override,
                infiltrator_ph13,
                infiltrator_ph11,
                combat_jump_override,
                combat_jump_ph10,
                cybermask_jump,
                parachutist,
            ]
        ),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    impersonator_components = {
        component["component"] for component in json.loads(by_option["IMPERSONATOR"]["role_derived_score_breakdown_json"])
    }
    combat_jump_components = {
        component["component"] for component in json.loads(by_option["COMBAT JUMP PH14"]["role_derived_score_breakdown_json"])
    }

    assert by_option["IMPERSONATOR"]["role_score"] == pytest.approx(10.0)
    assert "Impersonation" in impersonator_components
    assert "reliability subtotal" in impersonator_components
    assert by_option["INFILTRATION PH18"]["role_score"] == pytest.approx(5.5)
    assert by_option["INFILTRATION PH13"]["role_score"] == pytest.approx(5.0 * 13.0 / 15.0)
    assert by_option["INFILTRATION PH11"]["role_score"] == pytest.approx(0.0)
    assert by_option["INFILTRATION PH11"]["role_has_candidate"] is False
    assert by_option["COMBAT JUMP PH14"]["role_score"] == pytest.approx(4.0 * 14.0 / 13.0)
    assert "Combat Jump PH 14" in combat_jump_components
    assert by_option["COMBAT JUMP PH10"]["role_score"] == pytest.approx(0.0)
    assert by_option["CYBERMASK JUMP"]["role_score"] == pytest.approx(5.0)
    assert by_option["PARACHUTIST"]["role_score"] == pytest.approx(7.5)


def test_dz_alpha_striker_uses_configured_role_weights() -> None:
    alpha = row(
        isc="Config DZ Alpha Runners",
        option="CONFIG DZ ALPHA",
        unit_option="'CONFIG DZ ALPHA': [Parachutist [Enemy Deployment Zone], Camouflage]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Parachutist [Enemy Deployment Zone]", "Camouflage", "Stealth"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "dz_alpha_striker")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([alpha]),
        role_specs=role_specs,
        simulation_role_weights={
            "dz_alpha_striker": {
                "max_score": 5.0,
                "insertion_cap": 4.0,
                "parachutist_enemy_dz": 4.0,
                "camouflage": 2.0,
                "stealth": 1.0,
                "reliability_cap": 1.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(5.0)


def test_network_projector_scores_projection_methods_redundancy_and_caps() -> None:
    def network_row(
        option: str,
        *,
        weapons: list[str] | None = None,
        skills: list[str] | None = None,
        equipment: list[str] | None = None,
        bs: int = 11,
        points: int = 30,
        fireteam: bool = False,
    ) -> dict:
        result = row(
            isc="Network Projectors",
            option=option,
            unit_option=f"'{option}': network tools",
            weapons=weapons or [],
            bs=bs,
            arm=1,
            bts=0,
            wounds=1,
            skills=skills or [],
            equipment=equipment or [],
            fireteams=[{"fireteam_name": "Core"}] if fireteam else [],
        )
        result["points"] = points
        return result

    profiles = [
        network_row("NONE"),
        network_row("REPEATER", equipment=["Repeater"]),
        network_row("TINBOT REPEATER", equipment=["TinBot (Repeater)"]),
        network_row("TINBOT FIREWALL", equipment=["TinBot: Firewall [-3]"]),
        network_row("DEPLOYABLE", equipment=["Deployable Repeater"]),
        network_row(
            "MOBILE REPEATER",
            equipment=["Repeater"],
            skills=["Climbing Plus"],
            points=12,
            fireteam=True,
        ),
        network_row("FASTPANDA", equipment=["FastPanda"]),
        network_row("FASTPANDA FIRETEAM", equipment=["FastPanda"], fireteam=True),
        network_row("PITCHER BS12", weapons=["Pitcher"], bs=12),
        network_row("PITCHER BS13", weapons=["Pitcher"], bs=13),
        network_row("PITCHER BS14", weapons=["Pitcher"], bs=14),
        network_row("PITCHER BS15", weapons=["Pitcher"], bs=15),
        network_row("PITCHER +1B", weapons=["Pitcher"], skills=["BS Attack [+1B]"], bs=12),
        network_row("PITCHER +1SD", weapons=["Pitcher"], skills=["BS Attack [+1SD]"], bs=12),
        network_row("PITCHER TRIANGULATED", weapons=["Pitcher"], skills=["Triangulated Fire"], bs=12),
        network_row("PITCHER XVISOR", weapons=["Pitcher"], equipment=["X-Visor"], bs=12),
        network_row(
            "PITCHER MOD CAP",
            weapons=["Pitcher [+1B]", "Pitcher [+1SD]"],
            skills=["Triangulated Fire"],
            equipment=["X-Visor"],
            bs=15,
            fireteam=True,
        ),
        network_row("PITCHER REPEATER", weapons=["Pitcher"], equipment=["Repeater"], bs=12),
        network_row("HACKER REPEATER", equipment=["Repeater", "Hacking Device"]),
        network_row("MINELAYER DEPLOYABLE", skills=["Minelayer"], equipment=["Deployable Repeater"]),
        network_row(
            "SECONDARY CAP",
            weapons=["Pitcher"],
            skills=["Minelayer"],
            equipment=["Deployable Repeater", "Hacking Device"],
            bs=12,
        ),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "network_projector")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    mobile_breakdown = json.loads(by_option["MOBILE REPEATER"]["role_derived_score_breakdown_json"])
    mod_cap_breakdown = json.loads(by_option["PITCHER MOD CAP"]["role_derived_score_breakdown_json"])
    secondary_cap_breakdown = json.loads(by_option["SECONDARY CAP"]["role_derived_score_breakdown_json"])

    assert by_option["NONE"]["role_score"] == pytest.approx(0.0)
    assert by_option["NONE"]["role_has_candidate"] is False
    assert by_option["REPEATER"]["role_score"] == pytest.approx(5.0)
    assert by_option["TINBOT REPEATER"]["role_score"] == pytest.approx(5.0)
    assert by_option["TINBOT FIREWALL"]["role_score"] == pytest.approx(0.0)
    assert by_option["DEPLOYABLE"]["role_score"] == pytest.approx(5.0)
    assert by_option["MOBILE REPEATER"]["role_score"] == pytest.approx(5.0)
    assert any(component["component"] == "cheap platform" for component in mobile_breakdown)
    assert any(component["component"] == "Fireteam access" for component in mobile_breakdown)
    assert by_option["FASTPANDA"]["role_score"] == pytest.approx(7.0)
    assert by_option["FASTPANDA FIRETEAM"]["role_score"] == pytest.approx(7.0)
    assert by_option["PITCHER BS12"]["role_score"] == pytest.approx(4.25)
    assert by_option["PITCHER BS13"]["role_score"] == pytest.approx(4.5)
    assert by_option["PITCHER BS14"]["role_score"] == pytest.approx(4.75)
    assert by_option["PITCHER BS15"]["role_score"] == pytest.approx(5.0)
    assert by_option["PITCHER +1B"]["role_score"] == pytest.approx(6.25)
    assert by_option["PITCHER +1SD"]["role_score"] == pytest.approx(6.75)
    assert by_option["PITCHER TRIANGULATED"]["role_score"] == pytest.approx(7.25)
    assert by_option["PITCHER XVISOR"]["role_score"] == pytest.approx(8.25)
    assert by_option["PITCHER MOD CAP"]["role_score"] == pytest.approx(10.0)
    assert any(
        component["component"] == "Pitcher attack modifier subtotal" and component["score"] == pytest.approx(5.0)
        for component in mod_cap_breakdown
    )
    assert by_option["PITCHER REPEATER"]["role_score"] == pytest.approx(6.0)
    assert by_option["HACKER REPEATER"]["role_score"] == pytest.approx(6.0)
    assert by_option["MINELAYER DEPLOYABLE"]["role_score"] == pytest.approx(8.0)
    assert by_option["SECONDARY CAP"]["role_score"] == pytest.approx(8.0)
    assert any(
        component["component"] == "secondary network bonus subtotal" and component["score"] == pytest.approx(3.0)
        for component in secondary_cap_breakdown
    )


def test_network_projector_uses_configured_nested_role_weights() -> None:
    projector = row(
        isc="Config Network Projectors",
        option="CONFIG NETWORK",
        unit_option="'CONFIG NETWORK': [Repeater, Hacking Device]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["Repeater", "Hacking Device"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "network_projector")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([projector]),
        role_specs=role_specs,
        simulation_role_weights={
            "network_projector": {
                "final_cap": 6.0,
                "repeater": {
                    "base": 4.0,
                    "cap": 4.0,
                },
                "secondary_bonus": {
                    "also_hacker_or_killer_hacker": 2.0,
                },
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(6.0)


def test_binary_hacking_access_derived_roles_score_exact_matches() -> None:
    combat_instinct_hacker = row(
        isc="Binary Hackers",
        option="COMBAT INSTINCT HACKER",
        unit_option="'COMBAT INSTINCT HACKER': [Hacking Device, Combat Instinct]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Combat Instinct"],
        equipment=["Hacking Device"],
    )
    combat_instinct_only = row(
        isc="Binary Hackers",
        option="COMBAT INSTINCT ONLY",
        unit_option="'COMBAT INSTINCT ONLY': [Combat Instinct]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        skills=["Combat Instinct"],
    )
    hacker_only = row(
        isc="Binary Hackers",
        option="HACKER ONLY",
        unit_option="'HACKER ONLY': [Hacking Device]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device"],
    )
    hacking_device_plus = row(
        isc="Binary Hackers",
        option="HD PLUS",
        unit_option="'HD PLUS': [Hacking Device Plus]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device Plus"],
    )
    white_noise = row(
        isc="Binary Hackers",
        option="WHITE NOISE",
        unit_option="'WHITE NOISE': [White Noise]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["White Noise"],
    )
    role_specs = tuple(
        role
        for role in default_simulation_score_roles()
        if role.key
        in {
            "combat_instinct_hacker",
            "hacking_device_plus_or_white_noise_access",
        }
    )

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(
            [
                combat_instinct_hacker,
                combat_instinct_only,
                hacker_only,
                hacking_device_plus,
                white_noise,
            ]
        ),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_unit_role = {(record["option_name"], record["simulation_role_key"]): record for record in records}

    assert by_unit_role[("COMBAT INSTINCT HACKER", "combat_instinct_hacker")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("COMBAT INSTINCT HACKER", "combat_instinct_hacker")]["role_has_candidate"] is True
    assert by_unit_role[("COMBAT INSTINCT ONLY", "combat_instinct_hacker")]["role_score"] == pytest.approx(0.0)
    assert by_unit_role[("HACKER ONLY", "combat_instinct_hacker")]["role_score"] == pytest.approx(0.0)
    assert by_unit_role[("HD PLUS", "hacking_device_plus_or_white_noise_access")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("WHITE NOISE", "hacking_device_plus_or_white_noise_access")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("HACKER ONLY", "hacking_device_plus_or_white_noise_access")]["role_score"] == pytest.approx(0.0)


def test_binary_utility_derived_roles_score_exact_matches() -> None:
    lieutenant = row(
        isc="Decoy Unit",
        option="DECOY LT",
        unit_option="'DECOY' [Lieutenant]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Lieutenant"],
    )
    lieutenant["profile_name"] = "Decoy Unit"
    lieutenant_decoy = row(
        isc="Decoy Unit",
        option="DECOY STANDARD",
        unit_option="'DECOY': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    lieutenant_decoy["profile_name"] = "Decoy Unit"
    ft_master = row(
        isc="Fireteam Master",
        option="FT MASTER",
        unit_option="'FT MASTER': [FT Master [Jackals], Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["FT Master [Jackals]"],
    )
    baggage = row(
        isc="Baggage Bot",
        option="BAGGAGE",
        unit_option="'BAGGAGE': [Baggage, Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["Baggage"],
    )
    evo_hacker = row(
        isc="EVO Hackers",
        option="EVO",
        unit_option="'EVO': [EVO Hacking Device]",
        weapons=[],
        bs=11,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["EVO Hacking Device"],
    )
    tinbot_firewall_3 = row(
        isc="TinBot Teams",
        option="FIREWALL -3",
        unit_option="'FIREWALL -3': [TinBot: Firewall [-3]]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["TinBot: Firewall [-3]"],
    )
    tinbot_firewall_6 = row(
        isc="TinBot Teams",
        option="FIREWALL -6",
        unit_option="'FIREWALL -6': [TinBot: Firewall [-6]]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["TinBot: Firewall [-6]"],
    )
    tinbot_repeater = row(
        isc="TinBot Teams",
        option="TINBOT REPEATER",
        unit_option="'TINBOT REPEATER': [TinBot (Repeater)]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["TinBot (Repeater)"],
    )
    sensor = row(
        isc="Sensor Tools",
        option="SENSOR",
        unit_option="'SENSOR': [Sensor, Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Sensor"],
    )
    guided_attack = row(
        isc="Guided Attackers",
        option="MISSILE",
        unit_option="'MISSILE': [Missile Launcher]",
        weapons=["Missile Launcher"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    ecm_guided = row(
        isc="Guided Defense",
        option="ECM GUIDED",
        unit_option="'ECM GUIDED': [ECM Guided [-6], Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["ECM Guided [-6]"],
    )
    blank = row(
        isc="Plain Utility",
        option="PLAIN",
        unit_option="'PLAIN': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_keys = {
        "lieutenant_decoy",
        "ft_master",
        "baggage",
        "evo_hacker",
        "tinbot_support",
        "sensor",
        "guided_attack",
    }
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key in role_keys)

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(
            [
                lieutenant,
                lieutenant_decoy,
                ft_master,
                baggage,
                evo_hacker,
                tinbot_firewall_3,
                tinbot_firewall_6,
                tinbot_repeater,
                sensor,
                guided_attack,
                ecm_guided,
                blank,
            ]
        ),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_unit_role = {(record["option_name"], record["simulation_role_key"]): record for record in records}

    assert by_unit_role[("DECOY STANDARD", "lieutenant_decoy")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("DECOY LT", "lieutenant_decoy")]["role_score"] == pytest.approx(0.0)
    assert by_unit_role[("FT MASTER", "ft_master")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("BAGGAGE", "baggage")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("EVO", "evo_hacker")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("FIREWALL -3", "tinbot_support")]["role_score"] == pytest.approx(4.0)
    assert by_unit_role[("FIREWALL -6", "tinbot_support")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("TINBOT REPEATER", "tinbot_support")]["role_score"] == pytest.approx(0.0)
    assert by_unit_role[("SENSOR", "sensor")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("MISSILE", "guided_attack")]["role_score"] == pytest.approx(10.0)
    assert by_unit_role[("ECM GUIDED", "guided_attack")]["role_score"] == pytest.approx(0.0)
    assert all(by_unit_role[("PLAIN", role_key)]["role_score"] == pytest.approx(0.0) for role_key in role_keys)


def test_tinbot_support_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config TinBot Teams",
        option="CONFIG FIREWALL",
        unit_option="'CONFIG FIREWALL': [TinBot: Firewall [-3]]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["TinBot: Firewall [-3]"],
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "tinbot_support")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "tinbot_support": {
                "Firewall -3": 6.5,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(6.5)


def test_fireteam_glue_scores_required_wildcard_keywords_and_cost() -> None:
    def fireteam_row(
        option: str,
        *,
        points: int,
        fireteams: list[dict],
    ) -> dict:
        result = row(
            isc="Fireteam Shells",
            option=option,
            unit_option=f"'{option}': [Combi Rifle]",
            weapons=["Combi Rifle"],
            bs=11,
            arm=1,
            bts=0,
            wounds=1,
            fireteams=fireteams,
        )
        result["points"] = points
        return result

    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "fireteam_glue")
    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(
            [
                fireteam_row(
                    "REQUIRED ONE",
                    points=12,
                    fireteams=[
                        {
                            "fireteam_name": "Core A",
                            "requirement_json": json.dumps({"required": True}),
                        }
                    ],
                ),
                fireteam_row(
                    "REQUIRED TWO",
                    points=18,
                    fireteams=[
                        {
                            "fireteam_name": "Core A",
                            "requirement_json": json.dumps({"required": True}),
                        },
                        {
                            "fireteam_name": "Core B",
                            "requirement_json": json.dumps({"required": True}),
                        },
                    ],
                ),
                fireteam_row(
                    "REQUIRED THREE",
                    points=24,
                    fireteams=[
                        {
                            "fireteam_name": "Core A",
                            "requirement_json": json.dumps({"required": True}),
                        },
                        {
                            "fireteam_name": "Core B",
                            "requirement_json": json.dumps({"required": True}),
                        },
                        {
                            "fireteam_name": "Core C",
                            "requirement_json": json.dumps({"required": True}),
                        },
                    ],
                ),
                fireteam_row(
                    "WILDCARD",
                    points=8,
                    fireteams=[
                        {
                            "fireteam_name": "Wildcards",
                            "wildcard": True,
                            "match_reason": "wildcard_unit",
                        }
                    ],
                ),
                fireteam_row(
                    "KEYWORDS",
                    points=30,
                    fireteams=[
                        {
                            "fireteam_name": "Core A",
                            "role": "(Orc, Helot)",
                        }
                    ],
                ),
                fireteam_row(
                    "NON REQUIRED",
                    points=9,
                    fireteams=[
                        {
                            "fireteam_name": "Core A",
                            "requirement_json": json.dumps({"required": False}),
                        }
                    ],
                ),
                fireteam_row("NO FIRETEAM", points=5, fireteams=[]),
            ]
        ),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}

    assert by_option["REQUIRED ONE"]["role_score"] == pytest.approx(5.5)
    assert by_option["REQUIRED TWO"]["role_score"] == pytest.approx(5.75)
    assert by_option["REQUIRED THREE"]["role_score"] == pytest.approx(5.5)
    assert by_option["WILDCARD"]["role_score"] == pytest.approx(8.0)
    assert by_option["KEYWORDS"]["role_score"] == pytest.approx(4.0)
    assert by_option["NON REQUIRED"]["role_score"] == pytest.approx(4.0)
    assert by_option["NO FIRETEAM"]["role_score"] == pytest.approx(0.0)
    assert "Wildcard required to complete a Fireteam" in by_option["WILDCARD"]["role_derived_score_breakdown_json"]
    assert "two Fireteam keywords" in by_option["KEYWORDS"]["role_derived_score_breakdown_json"]


def test_fireteam_glue_uses_best_type_score_instead_of_stacking() -> None:
    profile = row(
        isc="Fireteam Shells",
        option="MIXED GLUE",
        unit_option="'MIXED GLUE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        fireteams=[
            {
                "fireteam_name": "Core A",
                "requirement_json": json.dumps(
                    {
                        "required": True,
                        "comment": "(Orc, Helot)",
                    }
                ),
            },
            {
                "fireteam_name": "Wildcards",
                "wildcard": True,
                "match_reason": "wildcard_unit",
            },
        ],
    )
    profile["points"] = 10
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "fireteam_glue")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    breakdown = json.loads(records[0]["role_derived_score_breakdown_json"])
    components = {component["component"] for component in breakdown}

    assert records[0]["role_score"] == pytest.approx(8.0)
    assert "Wildcard required to complete a Fireteam" in components
    assert "Required normal member in 1 Fireteam table" not in components
    assert "two Fireteam keywords" not in components


def test_fireteam_glue_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config Fireteam Shells",
        option="CONFIG GLUE",
        unit_option="'CONFIG GLUE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        fireteams=[
            {
                "fireteam_name": "Core A",
                "requirement_json": json.dumps({"required": True}),
            }
        ],
    )
    profile["points"] = 10
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "fireteam_glue")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "fireteam_glue": {
                "required_normal_1_table": 4.5,
                "points_10_or_less": 2.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(6.5)


def test_order_generation_scores_points_per_effective_order_and_fireteam_synergy() -> None:
    def order_row(
        option: str,
        *,
        points: int,
        skills: list[str] | None = None,
        irregular: bool = False,
        impetuous: bool = False,
        fireteam: bool = False,
    ) -> dict:
        result = row(
            isc="Order Shells",
            option=option,
            unit_option=f"'{option}': order utility",
            weapons=[],
            bs=11,
            arm=1,
            bts=0,
            wounds=1,
            skills=skills or [],
            fireteams=[{"fireteam_name": "Core"}] if fireteam else [],
        )
        result["points"] = points
        result["is_irregular"] = irregular
        result["is_impetuous"] = impetuous
        return result

    profiles = [
        order_row("REGULAR 10", points=10),
        order_row("REGULAR 30", points=30),
        order_row("IRREGULAR NO ORDER", points=5, irregular=True),
        order_row("IMPETUOUS", points=5, irregular=True, impetuous=True),
        order_row("TA", points=20, skills=["Tactical Awareness"]),
        order_row("TA FIRETEAM", points=20, skills=["Tactical Awareness"], fireteam=True),
        order_row("NCO", points=20, skills=["NCO"]),
        order_row("NCO FIRETEAM", points=20, skills=["NCO"], fireteam=True),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "order_generation")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    ta_fireteam_breakdown = json.loads(by_option["TA FIRETEAM"]["role_derived_score_breakdown_json"])
    nco_fireteam_breakdown = json.loads(by_option["NCO FIRETEAM"]["role_derived_score_breakdown_json"])

    assert by_option["REGULAR 10"]["role_score"] == pytest.approx(10.0 * (30.0 - 10.0) / 23.0)
    assert by_option["REGULAR 30"]["role_score"] == pytest.approx(0.0)
    assert by_option["REGULAR 30"]["role_has_candidate"] is False
    assert by_option["IRREGULAR NO ORDER"]["role_score"] == pytest.approx(0.0)
    assert by_option["IMPETUOUS"]["role_score"] == pytest.approx(10.0 * (30.0 - (5.0 / 0.35)) / 23.0)
    assert by_option["TA"]["role_score"] == pytest.approx(10.0 * (30.0 - (20.0 / 1.75)) / 23.0)
    assert by_option["TA FIRETEAM"]["role_score"] == pytest.approx(10.0 * (30.0 - (20.0 / 2.65)) / 23.0)
    assert by_option["NCO"]["role_score"] == pytest.approx(10.0 * (30.0 - (20.0 / 1.55)) / 23.0)
    assert by_option["NCO FIRETEAM"]["role_score"] == pytest.approx(10.0 * (30.0 - (20.0 / 2.3)) / 23.0)
    assert any(component["component"] == "Tactical Awareness + Fireteam access" for component in ta_fireteam_breakdown)
    assert any(component["component"] == "NCO + Fireteam access" for component in nco_fireteam_breakdown)


def test_loss_of_lieutenant_resist_scores_order_state_traits() -> None:
    def loss_resist_row(
        option: str,
        *,
        skills: list[str] | None = None,
        irregular: bool = False,
        impetuous: bool = False,
    ) -> dict:
        result = row(
            isc="Loss Resist",
            option=option,
            unit_option=f"'{option}': loss of lieutenant utility",
            weapons=[],
            bs=11,
            arm=1,
            bts=0,
            wounds=1,
            skills=skills or [],
        )
        result["is_irregular"] = irregular
        result["is_impetuous"] = impetuous
        return result

    profiles = [
        loss_resist_row("WARHORSE", skills=["Warhorse"]),
        loss_resist_row("TACTICAL AWARENESS", skills=["Tactical Awareness"]),
        loss_resist_row("IMPETUOUS IRREGULAR", irregular=True, impetuous=True),
        loss_resist_row("IRREGULAR SKILL", skills=["Irregular"]),
        loss_resist_row(
            "STACKED",
            skills=["Tactical Awareness"],
            irregular=True,
            impetuous=True,
        ),
        row(
            isc="Loss Resist",
            option="IRREGULAR DISPLAY ONLY",
            unit_option="'IRREGULAR DISPLAY ONLY': no actual order trait",
            weapons=[],
            bs=11,
            arm=1,
            bts=0,
            wounds=1,
        ),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "loss_of_lieutenant_resist")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    stacked_breakdown = json.loads(by_option["STACKED"]["role_derived_score_breakdown_json"])

    assert by_option["WARHORSE"]["role_score"] == pytest.approx(10.0)
    assert by_option["TACTICAL AWARENESS"]["role_score"] == pytest.approx(5.0)
    assert by_option["IMPETUOUS IRREGULAR"]["role_score"] == pytest.approx(6.0)
    assert by_option["IRREGULAR SKILL"]["role_score"] == pytest.approx(2.0)
    assert by_option["STACKED"]["role_score"] == pytest.approx(10.0)
    assert by_option["IRREGULAR DISPLAY ONLY"]["role_score"] == pytest.approx(0.0)
    assert any(
        component["component"] == "Loss of LT Resist final score" and component["score"] == pytest.approx(10.0)
        for component in stacked_breakdown
    )


def test_order_generation_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config Order Shells",
        option="CONFIG ORDER",
        unit_option="'CONFIG ORDER': [Tactical Awareness]",
        weapons=[],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Tactical Awareness"],
        fireteams=[{"fireteam_name": "Core"}],
    )
    profile["points"] = 20
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "order_generation")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "order_generation": {
                "max_score": 8.0,
                "tactical_awareness_order_value": 1.0,
                "tactical_awareness_fireteam_bonus": 1.0,
                "zero_score_points_per_order": 25.0,
                "max_score_points_per_order": 5.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(8.0 * (25.0 - (20.0 / 3.0)) / 20.0)


def test_bonus_orders_spender_scores_best_extra_order_outlet() -> None:
    def bonus_row(
        option: str,
        *,
        weapons: list[str] | None = None,
        skills: list[str] | None = None,
        equipment: list[str] | None = None,
    ) -> dict:
        return row(
            isc="Bonus Order Users",
            option=option,
            unit_option=f"'{option}': bonus order utility",
            weapons=weapons or [],
            bs=11,
            arm=1,
            bts=0,
            wounds=1,
            skills=skills or [],
            equipment=equipment or [],
        )

    profiles = [
        bonus_row("MINE DISPENSER", weapons=["Mine Dispenser [Shock]"]),
        bonus_row("GRENADE LAUNCHER", weapons=["Grenade Launcher"]),
        bonus_row("DROP BEARS", weapons=["Drop Bears"]),
        bonus_row("MINE", weapons=["Shock Mine"]),
        bonus_row("PITCHER", weapons=["Pitcher"]),
        bonus_row("DOCTOR", skills=["Doctor"]),
        bonus_row("GRENADES", weapons=["Grenades"]),
        bonus_row("SENSOR", equipment=["Sensor"]),
        bonus_row("DEACTIVATOR", equipment=["Deactivator"]),
        bonus_row("LINE TROOPER"),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "bonus_orders_spender")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    mine_breakdown = json.loads(by_option["MINE DISPENSER"]["role_derived_score_breakdown_json"])

    assert by_option["MINE DISPENSER"]["role_score"] == pytest.approx(10.0)
    assert by_option["MINE DISPENSER"]["role_best_weapon"] == "Mine Dispenser"
    assert by_option["GRENADE LAUNCHER"]["role_score"] == pytest.approx(9.0)
    assert by_option["DROP BEARS"]["role_score"] == pytest.approx(7.0)
    assert by_option["MINE"]["role_score"] == pytest.approx(6.0)
    assert by_option["PITCHER"]["role_score"] == pytest.approx(5.0)
    assert by_option["DOCTOR"]["role_score"] == pytest.approx(2.0)
    assert by_option["GRENADES"]["role_score"] == pytest.approx(2.0)
    assert by_option["SENSOR"]["role_score"] == pytest.approx(2.0)
    assert by_option["DEACTIVATOR"]["role_score"] == pytest.approx(1.0)
    assert by_option["LINE TROOPER"]["role_score"] == pytest.approx(0.0)
    assert by_option["LINE TROOPER"]["role_has_candidate"] is False
    assert any(component["component"] == "Bonus Orders Spender final score" for component in mine_breakdown)


def test_bonus_orders_spender_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config Bonus Order Users",
        option="CONFIG MINE DISPENSER",
        unit_option="'CONFIG MINE DISPENSER': bonus order utility",
        weapons=["Mine Dispenser [Viral]"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "bonus_orders_spender")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "bonus_orders_spender": {
                "max_score": 6.0,
                "mine_dispenser": 8.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(6.0)


def test_lieutenant_role_scores_command_efficiency_safety_and_swc_delta() -> None:
    def lieutenant_row(
        option: str,
        *,
        unit_option: str,
        skills: list[str],
        points: int,
        swc: float,
        wip: int = 13,
        arm: int = 1,
        wounds: int = 1,
        profile_name: str = "Command Unit",
    ) -> dict:
        result = row(
            isc=profile_name,
            option=option,
            unit_option=unit_option,
            weapons=["Combi Rifle"],
            bs=11,
            arm=arm,
            bts=0,
            wounds=wounds,
            skills=skills,
        )
        result["profile_name"] = profile_name
        result["points"] = points
        result["swc"] = swc
        result["wip"] = wip
        return result

    profiles = [
        lieutenant_row(
            "BASIC NON LT",
            unit_option="'BASIC': [Combi Rifle]",
            skills=[],
            points=10,
            swc=0.0,
        ),
        lieutenant_row(
            "BASIC LT",
            unit_option="'BASIC' [Lieutenant]: [Combi Rifle]",
            skills=["Lieutenant"],
            points=10,
            swc=0.0,
            wip=12,
        ),
        lieutenant_row(
            "COMMAND LT",
            unit_option="'COMMAND' [Lieutenant [+1 Order], Lieutenant [+1 Command Token], Strategos L1]: [Combi Rifle]",
            skills=["Lieutenant [+1 Order]", "Lieutenant [+1 Command Token]", "Strategos L1"],
            points=18,
            swc=0.0,
            wip=15,
            profile_name="Command Skills",
        ),
        lieutenant_row(
            "SAFE LT",
            unit_option="'SAFE' [Lieutenant, No Wound Incapacitation, Camouflage, Mimetism [-6], Holomask, Decoy]: [Combi Rifle]",
            skills=[
                "Lieutenant",
                "No Wound Incapacitation",
                "Camouflage",
                "Mimetism [-6]",
                "Holomask",
                "Decoy",
            ],
            points=45,
            swc=0.0,
            wip=11,
            arm=5,
            wounds=2,
            profile_name="Safe Command",
        ),
        lieutenant_row(
            "REBATE NON LT",
            unit_option="'REBATE': [Combi Rifle]",
            skills=[],
            points=25,
            swc=1.5,
            profile_name="Rebate Command",
        ),
        lieutenant_row(
            "REBATE LT",
            unit_option="'REBATE' [Lieutenant]: [Combi Rifle]",
            skills=["Lieutenant"],
            points=25,
            swc=0.5,
            wip=10,
            profile_name="Rebate Command",
        ),
        lieutenant_row(
            "SURCHARGE NON LT",
            unit_option="'SURCHARGE': [Combi Rifle]",
            skills=[],
            points=35,
            swc=0.0,
            profile_name="Surcharge Command",
        ),
        lieutenant_row(
            "SURCHARGE LT",
            unit_option="'SURCHARGE' [Lieutenant]: [Combi Rifle]",
            skills=["Lieutenant"],
            points=35,
            swc=1.0,
            wip=9,
            profile_name="Surcharge Command",
        ),
        lieutenant_row(
            "WIP TIE A",
            unit_option="'WIP TIE A' [Lieutenant]: [Combi Rifle]",
            skills=["Lieutenant"],
            points=45,
            swc=0.0,
            wip=14,
            profile_name="WIP Tie A",
        ),
        lieutenant_row(
            "WIP TIE B",
            unit_option="'WIP TIE B' [Lieutenant]: [Combi Rifle]",
            skills=["Lieutenant"],
            points=45,
            swc=0.0,
            wip=14,
            profile_name="WIP Tie B",
        ),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "lieutenant")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    basic_breakdown = json.loads(by_option["BASIC LT"]["role_derived_score_breakdown_json"])
    rebate_breakdown = json.loads(by_option["REBATE LT"]["role_derived_score_breakdown_json"])
    command_breakdown = json.loads(by_option["COMMAND LT"]["role_derived_score_breakdown_json"])
    tie_breakdown = json.loads(by_option["WIP TIE A"]["role_derived_score_breakdown_json"])

    assert by_option["BASIC NON LT"]["role_score"] == pytest.approx(0.0)
    assert by_option["BASIC NON LT"]["role_has_candidate"] is False
    assert by_option["BASIC LT"]["role_score"] == pytest.approx(4.0)
    assert by_option["COMMAND LT"]["role_score"] == pytest.approx(6.5)
    assert by_option["SAFE LT"]["role_score"] == pytest.approx(3.0)
    assert by_option["REBATE LT"]["role_score"] == pytest.approx(2.5)
    assert by_option["SURCHARGE LT"]["role_score"] == pytest.approx(0.0)
    assert by_option["WIP TIE A"]["role_score"] == pytest.approx(1.0)
    assert by_option["WIP TIE B"]["role_score"] == pytest.approx(1.0)
    assert any(
        component["component"] == "cheap non-LT with same loadout" and component["score"] == pytest.approx(1.0)
        for component in basic_breakdown
    )
    assert any(
        component["component"] == "multiple same-WIP LT options in sectorial" and component["score"] == pytest.approx(0.5)
        for component in tie_breakdown
    )
    assert any(
        component["component"] == "SWC rebate / surcharge" and component["score"] == pytest.approx(1.0)
        for component in rebate_breakdown
    )
    assert any(
        component["component"] == "command subtotal" and component["score"] == pytest.approx(4.0)
        for component in command_breakdown
    )


def test_lieutenant_role_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config Command",
        option="CONFIG LT",
        unit_option="'CONFIG LT' [Lieutenant]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Lieutenant"],
    )
    profile["points"] = 10
    profile["wip"] = 14
    profile["swc"] = 0.0
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "lieutenant")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "lieutenant": {
                "max_score": 5.0,
                "wip_14": 2.0,
                "points_15_or_less": 4.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(5.0)


def test_chain_of_command_role_scores_cost_safety_and_identical_profile() -> None:
    def chain_of_command_row(
        option: str,
        *,
        unit_option: str,
        skills: list[str],
        points: int,
        arm: int = 1,
        wounds: int = 1,
        profile_name: str = "Command Backup",
    ) -> dict:
        result = row(
            isc=profile_name,
            option=option,
            unit_option=unit_option,
            weapons=["Combi Rifle"],
            bs=11,
            arm=arm,
            bts=0,
            wounds=wounds,
            skills=skills,
        )
        result["profile_name"] = profile_name
        result["points"] = points
        result["swc"] = 0.0
        return result

    profiles = [
        chain_of_command_row(
            "BASIC STANDARD",
            unit_option="'BASIC': [Combi Rifle]",
            skills=[],
            points=10,
        ),
        chain_of_command_row(
            "BASIC CHAIN",
            unit_option="'BASIC' [Chain of Command]: [Combi Rifle]",
            skills=["Chain of Command"],
            points=10,
            profile_name="Command Backup, Chain of Command",
        ),
        chain_of_command_row(
            "MID CHAIN",
            unit_option="'MID' [Chain of Command]: [Combi Rifle]",
            skills=["Chain of Command"],
            points=25,
            profile_name="Mid Backup",
        ),
        chain_of_command_row(
            "SAFE CHAIN",
            unit_option=(
                "'SAFE' [Chain of Command, No Wound Incapacitation, Camouflage, Mimetism [-6], Holomask, Decoy]: [Combi Rifle]"
            ),
            skills=[
                "Chain of Command",
                "No Wound Incapacitation",
                "Camouflage",
                "Mimetism [-6]",
                "Holomask",
                "Decoy",
            ],
            points=45,
            arm=5,
            wounds=2,
            profile_name="Safe Backup",
        ),
        chain_of_command_row(
            "EXPENSIVE CHAIN",
            unit_option="'EXPENSIVE' [Chain of Command]: [Combi Rifle]",
            skills=["Chain of Command"],
            points=45,
            profile_name="Expensive Backup",
        ),
    ]
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "chain_of_command")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame(profiles),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )
    by_option = {record["option_name"]: record for record in records}
    basic_breakdown = json.loads(by_option["BASIC CHAIN"]["role_derived_score_breakdown_json"])
    safe_breakdown = json.loads(by_option["SAFE CHAIN"]["role_derived_score_breakdown_json"])

    assert by_option["BASIC STANDARD"]["role_score"] == pytest.approx(0.0)
    assert by_option["BASIC STANDARD"]["role_has_candidate"] is False
    assert by_option["BASIC CHAIN"]["role_score"] == pytest.approx(7.0)
    assert by_option["MID CHAIN"]["role_score"] == pytest.approx(3.5)
    assert by_option["SAFE CHAIN"]["role_score"] == pytest.approx(3.0)
    assert by_option["EXPENSIVE CHAIN"]["role_score"] == pytest.approx(0.0)
    assert by_option["EXPENSIVE CHAIN"]["role_has_candidate"] is False
    assert any(
        component["component"] == "identical non-Chain of Command profile" and component["score"] == pytest.approx(1.0)
        for component in basic_breakdown
    )
    assert any(
        component["component"] == "safety subtotal" and component["score"] == pytest.approx(3.0) for component in safe_breakdown
    )


def test_chain_of_command_role_uses_configured_role_weights() -> None:
    profile = row(
        isc="Config Backup",
        option="CONFIG CHAIN",
        unit_option="'CONFIG' [Chain of Command]: [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Chain of Command"],
    )
    profile["points"] = 10
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "chain_of_command")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([profile]),
        role_specs=role_specs,
        simulation_role_weights={
            "chain_of_command": {
                "max_score": 5.0,
                "points_15_or_less": 7.0,
            }
        },
        exact_combination_budget=20**2,
    )

    assert records[0]["role_score"] == pytest.approx(5.0)


def test_armor_killer_role_matches_anti_armor_ammo_and_tag_hi_targets() -> None:
    metadata = metadata_payload()
    metadata["weapons"].append(
        {
            "id": 203,
            "type": "WEAPON",
            "name": "AP CC Weapon",
            "ammunition": 3,
            "burst": "1",
            "damage": "2",
            "saving": "ARM/2",
            "savingNum": "1",
            "properties": ["CC"],
            "distance": None,
        }
    )
    category_hmg = row(
        isc="Category Armor Killers",
        option="HMG",
        unit_option="'HMG': [Heavy Machine Gun]",
        weapons=["Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    ap_hmg = row(
        isc="Ammo Armor Killers",
        option="AP HMG",
        unit_option="'AP HMG': [AP Heavy Machine Gun]",
        weapons=["AP Heavy Machine Gun"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    ap_cc = row(
        isc="CC Armor Killers",
        option="AP CC",
        unit_option="'AP CC': [AP CC Weapon]",
        weapons=["AP CC Weapon"],
        bs=13,
        arm=2,
        bts=3,
        wounds=1,
    )
    profiles = pd.DataFrame([category_hmg, ap_hmg, ap_cc])

    records = build_simulation_score_records(
        metadata,
        profiles,
        target_specs=[
            awa.TargetSpec("TAG", stat_block=StatBlockSpec("TAG", unit_type="TAG"), id="TAG"),
            awa.TargetSpec("HI", stat_block=StatBlockSpec("HI", unit_type="HI"), id="HI"),
            awa.TargetSpec("LI", stat_block=StatBlockSpec("LI", unit_type="LI"), id="LI"),
        ],
        weapon_categories=(
            WeaponCategory(
                "anti_armor_active",
                "Anti-armor active weapons",
                ("Heavy Machine Gun",),
            ),
        ),
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    category_record = next(
        record
        for record in records
        if record["isc"] == "Category Armor Killers" and record["simulation_role_key"] == "armor_killer"
    )
    ammo_record = next(
        record for record in records if record["isc"] == "Ammo Armor Killers" and record["simulation_role_key"] == "armor_killer"
    )
    cc_record = next(
        record for record in records if record["isc"] == "CC Armor Killers" and record["simulation_role_key"] == "armor_killer"
    )
    target_ids = {item["id"] for item in json.loads(ammo_record["role_target_weights_json"])}

    assert category_record["role_best_weapon"] == "Heavy Machine Gun"
    assert ammo_record["role_best_weapon"] == "AP Heavy Machine Gun"
    assert cc_record["role_has_candidate"] is False
    assert target_ids == {"TAG", "HI"}
    assert "LI" not in ammo_record["role_target_weights_json"]


def test_hacker_simulation_roles_use_hacking_weight_scores() -> None:
    hacker = row(
        isc="Normal Hackers",
        option="HD",
        unit_option="'HD': [Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Hacking Device"],
    )
    hacker["wip"] = 14
    killer_hacker = row(
        isc="Killer Hackers",
        option="KHD",
        unit_option="'KHD': [Killer Hacking Device]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["Killer Hacking Device"],
    )
    killer_hacker["wip"] = 14
    line_trooper = row(
        isc="Line Troopers",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key in {"hacker", "killer_hacker"})

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([hacker, killer_hacker, line_trooper]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )

    normal_hacker = next(
        record for record in records if record["isc"] == "Normal Hackers" and record["simulation_role_key"] == "hacker"
    )
    normal_killer = next(
        record for record in records if record["isc"] == "Normal Hackers" and record["simulation_role_key"] == "killer_hacker"
    )
    killer_hacker_record = next(
        record for record in records if record["isc"] == "Killer Hackers" and record["simulation_role_key"] == "killer_hacker"
    )
    killer_normal = next(
        record for record in records if record["isc"] == "Killer Hackers" and record["simulation_role_key"] == "hacker"
    )
    line_hacker = next(
        record for record in records if record["isc"] == "Line Troopers" and record["simulation_role_key"] == "hacker"
    )

    assert {role.label for role in role_specs} == {"Hacker", "Killer Hacker"}
    assert normal_hacker["role_has_candidate"] is True
    assert normal_hacker["role_weapon_score_source"] == "hacking_weight"
    assert normal_hacker["role_best_weapon"] in {"Spotlight", "Carbonite", "Oblivion"}
    assert normal_hacker["role_hacking_score"] > 0
    assert "Trinity" not in json.loads(normal_hacker["role_hacking_programs_json"])
    assert normal_killer["role_has_candidate"] is False
    assert killer_hacker_record["role_has_candidate"] is True
    assert killer_hacker_record["role_best_weapon"] == "Trinity"
    assert json.loads(killer_hacker_record["role_hacking_programs_json"]) == ["Trinity"]
    assert killer_normal["role_has_candidate"] is False
    assert line_hacker["role_has_candidate"] is False


def test_specialist_simulation_role_uses_specialist_weight_scores(monkeypatch) -> None:
    config = awa.load_specialist_weight_config({"simulation": {"mode": "deterministic"}})
    monkeypatch.setattr(support_roles, "load_specialist_weight_config", lambda: config)
    forward_observer = row(
        isc="Forward Observers",
        option="FO",
        unit_option="'FO': [Forward Observer, Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Forward Observer", "Camouflage"],
    )
    forward_observer["is_specialist"] = True
    forward_observer["wip"] = 14
    forward_observer["move_first"] = 6
    forward_observer["move_second"] = 2
    line_trooper = row(
        isc="Line Troopers",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    line_trooper["is_specialist"] = False
    role_specs = tuple(role for role in default_simulation_score_roles() if role.key == "specialist")

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([forward_observer, line_trooper]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )

    specialist_record = next(
        record for record in records if record["isc"] == "Forward Observers" and record["simulation_role_key"] == "specialist"
    )
    line_record = next(
        record for record in records if record["isc"] == "Line Troopers" and record["simulation_role_key"] == "specialist"
    )

    assert {role.label for role in role_specs} == {"Specialist"}
    assert specialist_record["role_has_candidate"] is True
    assert specialist_record["role_weapon_score_source"] == "specialist_weight"
    assert specialist_record["role_best_weapon"] == "Forward Observer"
    assert specialist_record["role_specialist_score"] > 0
    assert specialist_record["role_specialist_reach_objective_probability"] > 0
    assert "wip" in json.loads(specialist_record["role_specialist_component_scores_json"])
    assert json.loads(specialist_record["role_specialist_types_json"]) == ["Forward Observer"]
    assert line_record["role_has_candidate"] is False
    assert line_record["role_score"] == 0.0


def test_support_simulation_roles_match_doctor_paramedic_and_engineer_gizmokit(monkeypatch) -> None:
    config = awa.load_specialist_weight_config({"simulation": {"mode": "deterministic"}})
    monkeypatch.setattr(support_roles, "load_specialist_weight_config", lambda: config)
    gizmokit = row(
        isc="Repair Bots",
        option="GIZMO",
        unit_option="'GIZMO': [GizmoKit]",
        weapons=[],
        bs=10,
        arm=1,
        bts=3,
        wounds=1,
        equipment=["GizmoKit"],
    )
    gizmokit["is_specialist"] = False
    gizmokit["wip"] = 13
    doctor = row(
        isc="Doctors",
        option="DOC",
        unit_option="'DOC': [Doctor]",
        weapons=[],
        bs=10,
        arm=1,
        bts=0,
        wounds=1,
        skills=["Doctor"],
    )
    doctor["is_specialist"] = True
    doctor["wip"] = 15
    paramedic = row(
        isc="Paramedics",
        option="MEDIKIT",
        unit_option="'MEDIKIT': [MediKit]",
        weapons=[],
        bs=10,
        arm=1,
        bts=0,
        wounds=1,
        equipment=["MediKit"],
    )
    paramedic["is_specialist"] = True
    paramedic["wip"] = 13
    line_trooper = row(
        isc="Line Troopers",
        option="RIFLE",
        unit_option="'RIFLE': [Combi Rifle]",
        weapons=["Combi Rifle"],
        bs=11,
        arm=1,
        bts=0,
        wounds=1,
    )
    line_trooper["is_specialist"] = False
    role_specs = tuple(
        role for role in default_simulation_score_roles() if role.key in {"specialist", "engineer_gizmokit", "doctor_paramedic"}
    )

    records = build_simulation_score_records(
        metadata_payload(),
        pd.DataFrame([gizmokit, doctor, paramedic, line_trooper]),
        role_specs=role_specs,
        exact_combination_budget=20**2,
    )

    by_unit_role = {(record["isc"], record["simulation_role_key"]): record for record in records}

    assert by_unit_role[("Repair Bots", "engineer_gizmokit")]["role_has_candidate"] is True
    assert by_unit_role[("Repair Bots", "engineer_gizmokit")]["role_best_weapon"] == "GizmoKit"
    assert by_unit_role[("Repair Bots", "engineer_gizmokit")]["role_best_range_band"] == "support_target"
    assert json.loads(by_unit_role[("Repair Bots", "engineer_gizmokit")]["role_specialist_types_json"]) == ["GizmoKit"]
    assert by_unit_role[("Repair Bots", "specialist")]["role_has_candidate"] is False
    assert by_unit_role[("Doctors", "doctor_paramedic")]["role_has_candidate"] is True
    assert by_unit_role[("Doctors", "doctor_paramedic")]["role_best_weapon"] == "Doctor"
    assert by_unit_role[("Paramedics", "doctor_paramedic")]["role_has_candidate"] is True
    assert by_unit_role[("Paramedics", "doctor_paramedic")]["role_best_weapon"] == "Paramedic"
    assert by_unit_role[("Doctors", "engineer_gizmokit")]["role_has_candidate"] is False
    assert by_unit_role[("Line Troopers", "engineer_gizmokit")]["role_has_candidate"] is False
    assert by_unit_role[("Line Troopers", "doctor_paramedic")]["role_has_candidate"] is False


def test_attach_simulation_role_scores_to_profiles_adds_label_columns_and_blanks_zero_scores() -> None:
    profiles = pd.DataFrame(
        [
            {
                "sectorial": "Sectorial A",
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "Cheap Order / Extra Order": 9.0,
            },
            {
                "sectorial": "Sectorial B",
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "Cheap Order / Extra Order": 9.0,
            },
            {
                "sectorial": "Sectorial C",
                "isc": "Plain Troopers",
                "profile_name": "PLAIN TROOPERS",
                "option_id": 2,
                "unit_option_name": "'PLAIN TROOPER': [Combi Rifle]",
                "Cheap Order / Extra Order": 9.0,
            },
        ]
    )
    simulation_scores = pd.DataFrame(
        [
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Cheap Order",
                "role_score": 0.0,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Armor Killer",
                "role_score": 6.0,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "HD+/White Noise",
                "role_score": 3.0,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Short Range ARO",
                "role_score": 4.0,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Medium Range Gunfighter",
                "role_score": 5.0,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Long Range Gunfighter",
                "role_score": 7.5,
            },
            {
                "isc": "Line Troopers",
                "profile_name": "LINE TROOPERS",
                "option_id": 1,
                "unit_option_name": "'LINE TROOPER': [Combi Rifle]",
                "simulation_role_label": "Hacker",
                "role_score": 2.0,
            },
            {
                "isc": "Plain Troopers",
                "profile_name": "PLAIN TROOPERS",
                "option_id": 2,
                "unit_option_name": "'PLAIN TROOPER': [Combi Rifle]",
                "simulation_role_label": "Long Range Gunfighter",
                "role_score": 0.0,
                "role_has_candidate": True,
            },
        ]
    )
    profiles = profiles.drop(columns=["isc"])

    enriched = awa.attach_simulation_role_scores_to_profiles(profiles, simulation_scores)
    expected_role_columns = [
        "Long Range Gunfighter",
        "Medium Range Gunfighter",
        "Short Range ARO",
        "Hacker",
        "HD+/White Noise",
        "Armor Killer",
        "Cheap Order",
    ]

    assert "Cheap Order / Extra Order" not in enriched.columns
    assert list(enriched.columns[-len(expected_role_columns) :]) == expected_role_columns
    assert list(enriched["Long Range Gunfighter"])[:2] == [pytest.approx(7.5), pytest.approx(7.5)]
    assert list(enriched["HD+/White Noise"])[:2] == [pytest.approx(3.0), pytest.approx(3.0)]
    assert enriched["Long Range Gunfighter"].iloc[2] == pytest.approx(0.0)
    assert enriched["Cheap Order"].isna().all()


def test_attach_simulation_role_scores_fills_duplicate_combat_loadouts_only() -> None:
    shared_identity = {
        "isc": "Duplicate Troopers",
        "profile_name": "DUPLICATE TROOPERS",
        "unit_option_name": "'DUPLICATE TROOPER': [Combi Rifle]",
    }
    profiles = pd.DataFrame(
        [
            {**shared_identity, "option_id": 1},
            {**shared_identity, "option_id": 2},
        ]
    )
    simulation_scores = pd.DataFrame(
        [
            {
                **shared_identity,
                "option_id": 1,
                "simulation_role_label": "Medium Range Gunfighter",
                "role_score": 6.5,
                "role_has_candidate": True,
            },
            {
                **shared_identity,
                "option_id": 1,
                "simulation_role_label": "Cheap Order",
                "role_score": 4.0,
                "role_has_candidate": True,
            },
        ]
    )

    enriched = awa.attach_simulation_role_scores_to_profiles(profiles, simulation_scores)

    assert list(enriched["Medium Range Gunfighter"]) == [
        pytest.approx(6.5),
        pytest.approx(6.5),
    ]
    assert enriched["Cheap Order"].iloc[0] == pytest.approx(4.0)
    assert pd.isna(enriched["Cheap Order"].iloc[1])


def test_build_simulation_scores_to_output_writes_parquet_without_excel(tmp_path) -> None:
    metadata = metadata_payload()
    categories = (
        WeaponCategory("long-range", "Long range weapons", ("Heavy Machine Gun",)),
        WeaponCategory("good", "Good weapons", ("Combi Rifle",)),
        WeaponCategory("close-combat", "Close combat weapons", ("CC Weapon",)),
    )
    stale_excel_path = (tmp_path / SIMULATION_SCORES_FILENAME).with_suffix(".xlsx")
    stale_excel_path.write_bytes(b"stale")

    summary = build_simulation_scores_to_output(
        metadata,
        unit_profiles_df().iloc[[1]],
        tmp_path,
        target_specs=[awa.TargetSpec("Reference target", stat_block=StatBlockSpec("Target"))],
        weapon_categories=categories,
        partial_cover_probability=0.0,
        exact_combination_budget=20**2,
    )

    parquet_path = tmp_path / SIMULATION_SCORES_FILENAME
    excel_path = parquet_path.with_suffix(".xlsx")
    output = pd.read_parquet(parquet_path)

    assert summary.ok
    assert summary.parquet_path == parquet_path
    assert summary.row_count == len(default_simulation_score_roles())
    assert len(output) == summary.row_count
    assert not excel_path.exists()
    assert "HD+/White Noise" in set(output["simulation_role_label"])
    assert "Cheap Order" in set(output["simulation_role_label"])
    assert "Hacking Device Plus / White Noise Access" not in set(output["simulation_role_label"])
    assert "Cheap Order / Extra Order" not in set(output["simulation_role_label"])


def test_unit_weapon_band_records_reuse_precomputed_weapon_catalog(monkeypatch) -> None:
    calls = 0
    original = awa.weapon_profiles_from_metadata

    def counted_weapon_profiles(metadata):
        nonlocal calls
        calls += 1
        return original(metadata)

    monkeypatch.setattr(weapon_scores, "weapon_profiles_from_metadata", counted_weapon_profiles)

    records = build_unit_weapon_band_score_records(
        metadata_payload(),
        pd.concat([unit_profiles_df()] * 3, ignore_index=True),
        exact_combination_budget=20**2,
    )

    assert records
    assert calls == 1


def test_unit_weapon_band_records_deduplicate_matching_scenarios(monkeypatch) -> None:
    calls = 0

    def fake_safe_calculate(active, reactive, *, orders, max_bucket, exact_combination_budget):
        nonlocal calls
        calls += 1
        return FirefightResult(
            active_name=active.name,
            reactive_name=reactive.name,
            orders=orders,
            active_hit_probability=0.4,
            reactive_hit_probability=0.2,
            active_win_probability=0.3,
            reactive_win_probability=0.1,
            face_to_face_tie_probability=0.6,
            active_expected_wounds=0.5,
            reactive_expected_wounds=0.25,
            active_chance_1_plus_wounds=0.4,
            active_chance_2_plus_wounds=0.1,
            active_chance_3_plus_wounds=0.0,
            reactive_chance_1_plus_wounds=0.2,
            reactive_chance_2_plus_wounds=0.0,
            reactive_chance_3_plus_wounds=0.0,
            neither_causes_wounds_probability=0.5,
            active_wound_distribution={0: 0.6, 1: 0.4},
            reactive_wound_distribution={0: 0.8, 1: 0.2},
            joint_wound_distribution={(0, 0): 0.5},
        ), False

    monkeypatch.setattr(combat_core, "_safe_calculate", fake_safe_calculate)
    profiles = pd.concat([unit_profiles_df().iloc[[1]]] * 2, ignore_index=True)

    records = awa._unit_weapon_band_candidate_records(
        metadata_payload(),
        profiles,
        unit_profile_rows=[row.to_dict() for _, row in profiles.iterrows()],
        target_specs=[awa.TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC", "Combi Rifle")],
        exact_combination_budget=1,
        combat_rules=_no_positional_variance_rules(),
    )

    assert len(records) == 8
    assert calls == 4


def test_safe_calculate_reuses_fallback_by_mechanics_hash(monkeypatch) -> None:
    clear_firefight_hash_table()
    clear_all_weapon_analysis_caches()
    calls = 0

    def fallback(active, reactive, *, orders, max_bucket):
        nonlocal calls
        calls += 1
        return FirefightResult(
            active_name=active.name,
            reactive_name=reactive.name,
            orders=orders,
            active_hit_probability=0.4,
            reactive_hit_probability=0.2,
            active_win_probability=0.3,
            reactive_win_probability=0.1,
            face_to_face_tie_probability=0.6,
            active_expected_wounds=0.5,
            reactive_expected_wounds=0.25,
            active_chance_1_plus_wounds=0.4,
            active_chance_2_plus_wounds=0.1,
            active_chance_3_plus_wounds=0.0,
            reactive_chance_1_plus_wounds=0.2,
            reactive_chance_2_plus_wounds=0.0,
            reactive_chance_3_plus_wounds=0.0,
            neither_causes_wounds_probability=0.5,
            active_wound_distribution={0: 0.6, 1: 0.4},
            reactive_wound_distribution={0: 0.8, 1: 0.2},
            joint_wound_distribution={(0, 0): 0.5},
        )

    monkeypatch.setattr(combat_core, "_independent_fallback", fallback)
    weapon = WeaponProfile(None, "Test Rifle", burst=4, damage=7, saving="ARM")
    profile = FighterProfile("Trooper", arm=0, bts=0, ph=10)
    active = SideInput(
        "active",
        profile,
        "attack",
        burst=4,
        special_dice=1,
        success_value=13,
        weapon=weapon,
    )
    reactive = SideInput(
        "reactive",
        profile,
        "attack",
        burst=1,
        special_dice=1,
        success_value=11,
        weapon=weapon,
    )

    first, first_fallback = awa._safe_calculate(
        active,
        reactive,
        orders=1,
        max_bucket=3,
        exact_combination_budget=1,
    )
    renamed, renamed_fallback = awa._safe_calculate(
        SideInput(
            "renamed active",
            profile,
            "attack",
            burst=4,
            special_dice=1,
            success_value=13,
            weapon=weapon,
        ),
        SideInput(
            "renamed reactive",
            profile,
            "attack",
            burst=1,
            special_dice=1,
            success_value=11,
            weapon=weapon,
        ),
        orders=1,
        max_bucket=3,
        exact_combination_budget=1,
    )

    assert first_fallback is True
    assert renamed_fallback is True
    assert calls == 1
    assert first.active_name == "active"
    assert renamed.active_name == "renamed active"
    assert renamed.reactive_name == "renamed reactive"
    assert renamed.active_expected_wounds == first.active_expected_wounds


def test_independent_fallback_caps_overkill_at_target_wounds() -> None:
    clear_all_weapon_analysis_caches()
    weapon = WeaponProfile(
        None,
        "T2 Rifle",
        burst=5,
        damage=1,
        ammunition=("T2",),
        saving="ARM",
    )
    active = SideInput(
        "active",
        FighterProfile("Shooter", arm=0, bts=0, ph=10, wounds=1),
        "attack",
        burst=5,
        success_value=20,
        weapon=weapon,
    )
    reactive = SideInput(
        "reactive",
        FighterProfile("Target", arm=0, bts=0, ph=10, wounds=1),
        "attack",
        burst=5,
        success_value=20,
        weapon=weapon,
    )

    result = awa._independent_fallback(active, reactive, orders=3, max_bucket=3)

    assert result.active_expected_wounds <= 1
    assert result.reactive_expected_wounds <= 1
    assert sum(
        probability for wounds, probability in result.active_wound_distribution.items() if wounds > reactive.profile.wounds
    ) == pytest.approx(0.0)
    assert sum(
        probability for wounds, probability in result.reactive_wound_distribution.items() if wounds > active.profile.wounds
    ) == pytest.approx(0.0)


def test_build_unit_weapon_band_scores_to_output_writes_requested_parquet(tmp_path) -> None:
    summary = build_unit_weapon_band_scores_to_output(
        metadata_payload(),
        unit_profiles_df(),
        tmp_path,
        exact_combination_budget=20**2,
    )

    assert summary.ok
    assert summary.row_count == len(unit_profiles_df())
    assert summary.parquet_path == tmp_path / UNIT_WEAPON_BAND_SCORES_FILENAME
    loaded = pd.read_parquet(summary.parquet_path)
    assert set(UNIT_WEAPON_BAND_SCORE_COLUMNS) <= set(loaded.columns)
    assert not any(column.startswith("weapon_band_stats_") for column in loaded.columns)
