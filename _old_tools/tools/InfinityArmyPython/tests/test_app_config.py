from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pytest

import infinity_army_tools_python.all_weapon_analysis as awa
from infinity_army_tools_python.app_config import load_app_config
from infinity_army_tools_python.combat_analysis.role_specs import default_simulation_score_roles
from infinity_army_tools_python.config import (
    API_BASE_URL,
    DEFAULT_COMBAT_RULES,
    DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS,
    DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS,
    DEFAULT_COST_FEATURE_MERGE_GROUPS,
    DEFAULT_FIRETEAM_CATEGORY_CAPS,
    DEFAULT_FIRETEAM_QUALITY_WEIGHTS,
    DEFAULT_FIRETEAM_SCORE_WEIGHTS,
    DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS,
    DEFAULT_KNOWN_SWC_EXCEPTIONS,
    DEFAULT_WEAPON_RUN_SCORING_WEIGHTS,
    DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS,
    KNOWN_SWC_EXCEPTION_LABELS,
)
from infinity_army_tools_python.weapons_analysis_config import (
    DEFAULT_SIMULATION_COMBAT_ROLE_KEYS,
    DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS,
    DEFAULT_SIMULATION_ROLE_WEIGHTS,
    DEFAULT_SIMULATION_SCORE_ORDERS,
)

LATEST_MANUAL_SWC_EXCEPTIONS = {
    "KIEL-SAAN",
    "KNIGHT OF JUSTICE, Spitfire",
    "PUPPETBOT, Red Fury",
    "YÍN-SHÉ, K1 Sniper Rifle",
    "AÏDA SWANSON, Minelayer",
    "KOKRAM, Minelayer",
    "ZERAT, Minelayer",
    "SPEKTR, Minelayer",
    "GANGBUSTER, Killer Hacking Device",
    "HUNZAKUT, Sniper Rifle",
    "ZENIT-7, AP Sniper Rifle",
    "GAO-RAEL, Sniper Rifle",
    "MARAUDER, AP Spitfire",
    "ZONDNAUT-A, Spitfire",
    "HEXA, Spitfire",
    "ZULU-COBRA, Spitfire",
    "BRIGADIER BRUANT, Spitfire",
    "DRÃGAO, Hyper-Rapid Magnetic Cannon",
    "JACKAL, Infiltration, Minelayer",
    "CLIPSOS, Sniper Rifle",
    "DRUMMER",
    "SECURITATE, Feuerbach",
    "HAC TAO, Hacking Device [UPGRADE: Trinity]",
    "KAMAU, MULTI Sniper Rifle",
    "ACHILLES, Plasma Rifle",
    "PROXY",
    "MACHAON",
    "CORAX",
    "DĀTURAZI",
    "DYNAMO, Paramedic",
    "Zerat, MULTI Marksman Rifle",
    "Druze",
    "REVEREND MOIRA, MULTI Rifle",
    "KEMPEI, Shock Marksman Rifle",
    "APSARA, Killer Hacking Device",
    "KEISOTSU, Lieutenant",
    "SENKU, Lieutenant",
    "HÙNDÙN, MULTI Marksman Rifle",
    "HORTLAK, K1 Marksman Rifle",
    "HAIDUK, Shock AP Marksman Rifle",
    "EPSILON, Shock Marksman Rifle",
    "JACKAL, Minelayer, E/M Grenade Launcher",
    "DĀTURAZI, Smoke Grenade Launcher",
    "MUYIB, Grenade Launcher",
    "SHAOLIN, Smoke Grenade Launcher",
    "CELESTIAL GUARD, Smoke Grenade Launcher",
    "DRUMMER, Marksman Rifle",
    "TSYKLON, Feuerbach",
    "NIMROD, Shock Thunderbolt",
    "TÁOWÙ, Contender",
    "TOMCAT, Deployable Repeater",
    "BLACKHEART, Mine Dispenser [Viral]",
    "CASKUDA, MULTI Rifle",
    "AVATAR, MULTI Heavy Machine Gun",
    "JUGGERNAUT, Lieutenant, MULTI Heavy Machine Gun",
    "RAICHO, MULTI Heavy Machine Gun",
    "Q-DRONE",
    "UNIDRON",
    "MED-TECH OBSIDON",
    "EXO, Chain of Command",
    "ANATHEMATIC, Sepsitor",
    "SHROUDED, Minelayer",
    "KULAK, Chain of Command",
    "MAVERICK, Light Rocket Launcher",
    "GRUNT, Forward Deployment [+8 in]",
    "KǍNRÈN, Minelayer",
    "NINJA, Forward Observer",
    "RAINDANCER, Contender",
    "YAKSHA, Minelayer",
    "MYRMIDON OFFICER, Chain of Command",
}

REQUESTED_MANUAL_SWC_EXCEPTION_VARIANTS = (
    "ZERAT, MULTI Marksman Rifle",
    "HÙNDÙN, MULTI Marksman Rifle",
    "HORTLAK, K1 Marksman Rifle",
    "HAIDUK, Shock AP Marksman Rifle",
    "EPSILON, Shock Marksman Rifle",
    "KEMPEI, Shock Marksman Rifle",
    "JACKAL, Minelayer, E/M Grenade Launcher",
    "DĀTURAZI, Smoke Grenade Launcher",
    "REVEREND MOIRA, MULTI Rifle",
    "MUYIB, Grenade Launcher",
    "SHAOLIN, Smoke Grenade Launcher",
    "CELESTIAL GUARD, Smoke Grenade Launcher",
    "DRUMMER, Marksman Rifle",
    "TSYKLON, Feuerbach,",
    "SECURITATE, Feuerbach,",
    "JACKAL, Infiltration, Minelayer",
    "CLIPSOS, Sniper Rifle",
    "DRUMMER",
    "SECURITATE, Feuerbach",
    "HAC TAO, Hacking Device [UPGRADE:\xa0Trinity]",
    "KAMAU, MULTI Sniper Rifle",
    "ACHILLES, Plasma Rifle",
    "PROXY",
    "MACHAON",
    "CORAX",
    "DĀTURAZI",
    "DYNAMO, Paramedic",
    "Zerat, MULTI Marksman Rifle",
    "Druze",
    "REVEREND MOIRA, MULTI Rifle",
    "KEMPEI, Shock Marksman Rifle",
    "APSARA, Killer Hacking Device",
    "KEISOTSU, Lieutenant",
    "SENKU, Lieutenant",
    "NIMROD, Shock Thunderbolt",
    "TÁOWÙ, Contender",
    "TOMCAT, Deployable Repeater",
    "BLACKHEART, Mine Dispenser [Viral]",
    "CASKUDA, MULTI Rifle",
    "AVATAR, MULTI Heavy Machine Gun",
    "JUGGERNAUT, Lieutenant, MULTI Heavy Machine Gun",
    "RAICHO, MULTI Heavy Machine Gun",
    "Q-DRONE",
    "UNIDRON",
    "MED-TECH OBSIDON",
    "EXO, Chain of Command",
    "ANATHEMATIC, Sepsitor",
    "SHROUDED, Minelayer",
    "KULAK, Chain of Command",
    "MAVERICK, Light Rocket Launcher",
    "GRUNT, Forward Deployment [+8 in]",
    "KǍNRÈN, Minelayer",
    "NINJA, Forward Observer",
    "RAINDANCER, Contender",
    "YAKSHA, Minelayer",
    "MYRMIDON OFFICER, Chain of Command",
)


def swc_exception_key(value: str) -> str:
    cleaned = ", ".join(" ".join(part.replace("\xa0", " ").split()) for part in value.split(",") if part.strip())
    return unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii").casefold()


def swc_exception_keys(values) -> set[str]:
    return {swc_exception_key(value) for value in values}


def normalized_weapon_category_name(value: str) -> str:
    return " ".join(value.replace("\xa0", " ").casefold().split())


def base_scored_weapon_name(value: str) -> str:
    return value.removesuffix(" [+1SD]").removesuffix(" [suppressive]")


def base_configured_weapon_name(value: str) -> str:
    return re.sub(r"\s*\[[^\]]+\]\s*$", "", value).strip()


def write_config(path: Path, payload: dict[str, object]) -> None:
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_config_resolves_relative_json_output_dir_from_config_location(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "api_base_url": "https://api.example.test/",
            "json_output_dir": "raw-json",
            "parquet_output_dir": "parquet-units",
        },
    )

    config = load_app_config(config_path)

    assert config.api_base_url == "https://api.example.test"
    assert config.json_output_dir == (tmp_path / "raw-json").resolve()
    assert config.parquet_output_dir == (tmp_path / "parquet-units").resolve()


def test_config_keeps_absolute_json_output_dir(tmp_path) -> None:
    output_dir = tmp_path / "absolute-json"
    parquet_dir = tmp_path / "absolute-parquet"
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "api_base_url": "https://api.example.test",
            "json_output_dir": str(output_dir),
            "parquet_output_dir": str(parquet_dir),
        },
    )

    config = load_app_config(config_path)

    assert config.json_output_dir == output_dir
    assert config.parquet_output_dir == parquet_dir


def test_missing_config_uses_default_values(tmp_path) -> None:
    config = load_app_config(tmp_path / "missing.json")

    assert config.api_base_url == API_BASE_URL
    assert config.json_output_dir == (tmp_path / "resources").resolve()
    assert config.parquet_output_dir == (tmp_path / "data" / "parquet").resolve()
    assert config.weapon_scoring_weights == DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS
    assert config.weapons_analysis.all_weapon_scores.scoring_weights == DEFAULT_WEAPON_RUN_SCORING_WEIGHTS
    assert config.weapons_analysis.simulation_scores.role_weights == DEFAULT_SIMULATION_ROLE_WEIGHTS
    assert config.weapons_analysis.simulation_scores.orders == DEFAULT_SIMULATION_SCORE_ORDERS
    assert config.weapons_analysis.all_weapon_scores.partial_cover_probability == 0.8
    assert config.weapons_analysis.simulation_scores.partial_cover_probability == 0.8
    assert config.weapons_analysis.combat_rules == DEFAULT_COMBAT_RULES
    assert {category.key for category in config.weapons_analysis.weapon_categories} >= {
        "long-range",
        "long-range-aro",
        "premium-aro",
        "close-combat",
        "premium-mid-range",
        "sniper",
        "pistols",
        "good",
    }
    assert config.fireteam_score_weights == DEFAULT_FIRETEAM_SCORE_WEIGHTS
    assert config.fireteam_category_caps == DEFAULT_FIRETEAM_CATEGORY_CAPS
    assert config.fireteam_quality_weights == DEFAULT_FIRETEAM_QUALITY_WEIGHTS
    assert config.cost_feature_merge_groups == DEFAULT_COST_FEATURE_MERGE_GROUPS
    assert config.cost_bloat_zero_feature_patterns == DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS
    assert config.cost_bloat_half_feature_patterns == DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS
    assert config.known_swc_exceptions == DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS


def test_default_weapon_categories_place_premium_aro_weapons_in_own_bucket(tmp_path) -> None:
    config = load_app_config(tmp_path / "missing.json")
    categories = {category.key: category for category in config.weapons_analysis.weapon_categories}

    assert categories["premium-aro"].name == (
        "MULTI Sniper Rifle",
        "Plasma Sniper Rifle",
        "Missile Launcher",
    )
    assert categories["premium-aro"].stat_block.attacker_bs == 14
    assert categories["premium-aro"].stat_block.wounds == 2
    assert categories["premium-aro"].active_target_weight_multipliers == {
        "TAG": 1.4,
        "HI": 1.3,
        "MI": 1.1,
        "LI": 0.9,
        "SK": 0.8,
        "WB": 0.7,
        "REM": 1.2,
    }

    premium_names = set(categories["premium-aro"].name)
    assert premium_names.isdisjoint(categories["long-range-aro"].name)
    assert premium_names.isdisjoint(categories["sniper"].name)


def test_known_swc_exception_defaults_match_checked_in_config() -> None:
    checked_in_config = load_app_config(Path(__file__).resolve().parents[1] / "infinity_army_tools_config.json")

    assert tuple(checked_in_config.known_swc_exceptions) == KNOWN_SWC_EXCEPTION_LABELS
    assert checked_in_config.known_swc_exceptions == DEFAULT_KNOWN_SWC_EXCEPTION_GROUPS


def test_checked_in_scoring_weights_keep_combat_blends_under_role_weights() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    payload = json.loads((repo_root / "scoring_weights.json").read_text(encoding="utf-8"))
    simulation_scores = payload["simulation_scores"]

    assert "unit_weapon_band_scores" not in payload
    assert "scoring_weights" not in simulation_scores
    assert set(DEFAULT_SIMULATION_COMBAT_ROLE_KEYS) <= set(simulation_scores["role_weights"])
    for role_key in DEFAULT_SIMULATION_COMBAT_ROLE_KEYS:
        assert set(simulation_scores["role_weights"][role_key]) == set(DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS)


def test_every_simulation_role_without_a_dedicated_config_has_role_weights() -> None:
    dedicated_config_roles = {
        "hacker",
        "killer_hacker",
        "specialist",
        "engineer_gizmokit",
        "doctor_paramedic",
    }
    role_keys = {spec.key for spec in default_simulation_score_roles()}

    assert role_keys - dedicated_config_roles == set(DEFAULT_SIMULATION_ROLE_WEIGHTS)


def test_known_swc_exception_groups_do_not_contain_internal_duplicates() -> None:
    assert len(swc_exception_keys(DEFAULT_KNOWN_SWC_EXCEPTIONS)) == len(DEFAULT_KNOWN_SWC_EXCEPTIONS)

    checked_in_config = load_app_config(Path(__file__).resolve().parents[1] / "infinity_army_tools_config.json")
    for patterns in checked_in_config.known_swc_exceptions.values():
        assert len(swc_exception_keys(patterns)) == len(patterns)


def test_config_merges_weapon_scoring_weight_overrides(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "weapon_scoring_weights": {
                "direct_template": 2,
                "intuitive_attack": 1.1,
                "trait:suppressive fire": 0.5,
                "ammo:da": 0.75,
            },
        },
    )

    config = load_app_config(config_path)

    assert config.weapon_scoring_weights["direct_template"] == 2.0
    assert config.weapon_scoring_weights["intuitive_attack"] == 1.1
    assert config.weapon_scoring_weights["trait:suppressive fire"] == 0.5
    assert config.weapon_scoring_weights["ammo:da"] == 0.75
    assert "range_band_96" not in config.weapon_scoring_weights


def test_config_loads_scoring_weights_json_and_allows_inline_weight_overrides(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {
            "combat_rules": {
                "hidden_deployment_aro_cover_removal_probability": 0.25,
                "dogged_extra_wound_probability": 0.4,
                "triangulated_fire_use_probability": 0.6,
            },
            "all_weapon_scores": {
                "orders": 2,
                "max_bucket": 4,
                "exact_combination_budget": 25,
                "partial_cover_probability": 0.7,
                "scoring_weights": {
                    "wounds_per_order": 3.0,
                    "wound_probability": 1.7,
                    "range_band_8": 0.33,
                    "range_band_96": 1.9,
                },
                "use_category_stat_blocks": True,
                "write_raw_analysis": True,
            },
            "targets": [
                {
                    "id": "reference_target",
                    "label": "Reference target",
                    "weapon": "Combi Rifle",
                    "stat_block": {
                        "label": "Configured target",
                        "bs": 12,
                        "cc": 14,
                        "arm": 1,
                        "bts": 3,
                        "ph": 11,
                        "wounds": 1,
                    },
                }
            ],
            "simulation_scores": {
                "orders": 4,
                "max_bucket": 6,
                "exact_combination_budget": 49,
                "partial_cover_probability": 0.55,
                "use_category_stat_blocks": True,
                "role_weights": {
                    "long_range_gunfighter": {
                        "wounds_per_order": 2.5,
                    },
                    "msv_access": {
                        "MSV1": 6.0,
                    },
                    "albedo_shooter": {
                        "Albedo -3": 3.5,
                    },
                    "dz_defender": {
                        "max_score": 9.0,
                        "camouflage": 2.5,
                    },
                    "midfield_defender": {
                        "max_score": 8.0,
                        "forward_deployment_8": 2.5,
                        "payload_max_score": 3.5,
                    },
                    "midfield_ambusher": {
                        "max_score": 7.0,
                        "forward_deployment_4": 2.5,
                        "parachutist_combat_jump": 2.0,
                    },
                    "fast_alpha_striker": {
                        "max_score": 8.0,
                        "safe_route_multiplier": 1.1,
                        "movement_cap": 6.0,
                    },
                    "dz_alpha_striker": {
                        "max_score": 7.0,
                        "parachutist_enemy_dz": 6.0,
                        "reliability_cap": 1.5,
                    },
                    "network_projector": {
                        "final_cap": 9.0,
                        "repeater": {
                            "base": 4.0,
                        },
                        "pitcher": {
                            "attack_modifier_cap": 4.5,
                            "bs_reliability": {
                                "14": 0.8,
                            },
                        },
                    },
                    "combat_instinct_hacker": {
                        "score": 10.0,
                    },
                    "hacking_device_plus_or_white_noise_access": {
                        "score": 10.0,
                    },
                    "tinbot_support": {
                        "Firewall -3": 5.0,
                    },
                    "fireteam_glue": {
                        "required_normal_1_table": 2.5,
                        "points_10_or_less": 3.25,
                    },
                    "lieutenant_decoy": {
                        "score": 9.0,
                    },
                    "loss_of_lieutenant_resist": {
                        "max_score": 8.0,
                        "warhorse": 7.0,
                        "irregular": 3.0,
                    },
                    "ft_master": {
                        "score": 8.0,
                    },
                    "baggage": {
                        "score": 7.0,
                    },
                    "evo_hacker": {
                        "score": 6.0,
                    },
                    "sensor": {
                        "score": 5.0,
                    },
                    "guided_attack": {
                        "score": 4.0,
                    },
                    "order_generation": {
                        "max_score": 9.0,
                        "regular_order_value": 1.1,
                        "tactical_awareness_fireteam_bonus": 1.2,
                    },
                    "bonus_orders_spender": {
                        "max_score": 8.0,
                        "mine_dispenser": 9.0,
                        "deactivator": 2.0,
                    },
                    "lieutenant": {
                        "max_score": 9.0,
                        "wip_16_plus": 1.5,
                        "points_15_or_less": 2.75,
                        "cheap_non_lieutenant_points_max": 12.0,
                        "cheap_non_lieutenant_same_loadout": 1.25,
                        "same_wip_lieutenant_options": 0.75,
                    },
                    "chain_of_command": {
                        "max_score": 8.0,
                        "points_15_or_less": 5.5,
                        "identity_cap": 0.75,
                    },
                },
            },
            "weapon_categories": [
                {
                    "key": "premium",
                    "label": "Premium weapons",
                    "name": ["Spitfire"],
                    "stat_block": {
                        "label": "Configured premium shooter",
                        "bs": 14,
                        "cc": 18,
                        "arm": 3,
                        "bts": 3,
                        "ph": 12,
                        "wip": 13,
                        "wounds": 2,
                        "type": "HI",
                        "skills": ["Mimetism [-3]"],
                        "can_fireteam": True,
                    },
                    "target_weight_multipliers": {
                        "reference_target": 2.0,
                    },
                    "active_target_weight_multipliers": {
                        "reference_target": 1.5,
                    },
                    "aro_target_weights": {
                        "reference_target": 0.5,
                    },
                }
            ],
            "weapon_scoring_weights": {
                "trait:suppressive fire": 0.44,
            },
        },
    )
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "scoring_weights_path": "scoring_weights.json",
            "weapon_scoring_weights": {
                "direct_template": 0.55,
            },
        },
    )

    config = load_app_config(config_path)

    assert config.weapons_analysis.all_weapon_scores.orders == 2
    assert config.weapons_analysis.combat_rules["hidden_deployment_aro_cover_removal_probability"] == 0.25
    assert config.weapons_analysis.combat_rules["dogged_extra_wound_probability"] == 0.4
    assert config.weapons_analysis.combat_rules["triangulated_fire_use_probability"] == 0.6
    assert config.weapons_analysis.combat_rules["active_mimetism_minus6_vs_msv1_probability"] == pytest.approx(
        1.0 / 6.0
    )
    assert config.weapons_analysis.combat_rules[
        "active_em_vs_warhorse_or_isolated_immunity_probability"
    ] == pytest.approx(1.0 / 12.0)
    assert config.weapons_analysis.all_weapon_scores.partial_cover_probability == 0.7
    assert config.weapons_analysis.all_weapon_scores.write_raw_analysis is True
    assert config.weapons_analysis.targets[0].id == "reference_target"
    assert config.weapons_analysis.targets[0].stat_block.label == "Configured target"
    assert config.weapons_analysis.simulation_scores.orders == 4
    assert config.weapons_analysis.simulation_scores.max_bucket == 6
    assert config.weapons_analysis.simulation_scores.exact_combination_budget == 49
    assert config.weapons_analysis.simulation_scores.partial_cover_probability == 0.55
    assert config.weapons_analysis.simulation_scores.use_category_stat_blocks is True
    assert config.weapons_analysis.simulation_scores.role_weights["msv_access"]["MSV1"] == 6.0
    assert config.weapons_analysis.simulation_scores.role_weights["msv_access"]["MSV2"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["albedo_shooter"]["Albedo -3"] == 3.5
    assert config.weapons_analysis.simulation_scores.role_weights["dz_defender"]["max_score"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["dz_defender"]["camouflage"] == 2.5
    assert "hidden_deployment" not in config.weapons_analysis.simulation_scores.role_weights["dz_defender"]
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_defender"]["max_score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_defender"]["forward_deployment_8"] == 2.5
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_defender"]["payload_max_score"] == 3.5
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_defender"]["camouflage"] == 3.0
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_ambusher"]["max_score"] == 7.0
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_ambusher"]["forward_deployment_4"] == 2.5
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_ambusher"]["parachutist_combat_jump"] == 2.0
    assert config.weapons_analysis.simulation_scores.role_weights["midfield_ambusher"]["camouflage"] == 3.0
    assert config.weapons_analysis.simulation_scores.role_weights["fast_alpha_striker"]["max_score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["fast_alpha_striker"]["safe_route_multiplier"] == 1.1
    assert config.weapons_analysis.simulation_scores.role_weights["fast_alpha_striker"]["movement_cap"] == 6.0
    assert config.weapons_analysis.simulation_scores.role_weights["fast_alpha_striker"]["deployment_cap"] == 3.0
    assert config.weapons_analysis.simulation_scores.role_weights["dz_alpha_striker"]["max_score"] == 7.0
    assert config.weapons_analysis.simulation_scores.role_weights["dz_alpha_striker"]["parachutist_enemy_dz"] == 6.0
    assert config.weapons_analysis.simulation_scores.role_weights["dz_alpha_striker"]["reliability_cap"] == 1.5
    assert config.weapons_analysis.simulation_scores.role_weights["dz_alpha_striker"]["insertion_cap"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["network_projector"]["final_cap"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["network_projector"]["repeater"]["base"] == 4.0
    assert config.weapons_analysis.simulation_scores.role_weights["network_projector"]["repeater"]["cap"] == 5.0
    assert config.weapons_analysis.simulation_scores.role_weights["network_projector"]["pitcher"]["attack_modifier_cap"] == 4.5
    assert config.weapons_analysis.simulation_scores.role_weights["network_projector"]["pitcher"]["bs_reliability"]["14"] == 0.8
    assert (
        config.weapons_analysis.simulation_scores.role_weights["network_projector"]["pitcher"]["bs_reliability"]["15_plus"] == 1.0
    )
    assert config.weapons_analysis.simulation_scores.role_weights["combat_instinct_hacker"]["score"] == 10.0
    assert config.weapons_analysis.simulation_scores.role_weights["hacking_device_plus_or_white_noise_access"]["score"] == 10.0
    assert config.weapons_analysis.simulation_scores.role_weights["tinbot_support"]["Firewall -3"] == 5.0
    assert config.weapons_analysis.simulation_scores.role_weights["tinbot_support"]["Firewall -6"] == 10.0
    assert config.weapons_analysis.simulation_scores.role_weights["fireteam_glue"]["required_normal_1_table"] == 2.5
    assert config.weapons_analysis.simulation_scores.role_weights["fireteam_glue"]["points_10_or_less"] == 3.25
    assert config.weapons_analysis.simulation_scores.role_weights["fireteam_glue"]["wildcard_required"] == 4.0
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant_decoy"]["score"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["loss_of_lieutenant_resist"]["max_score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["loss_of_lieutenant_resist"]["warhorse"] == 7.0
    assert config.weapons_analysis.simulation_scores.role_weights["loss_of_lieutenant_resist"]["irregular"] == 3.0
    assert config.weapons_analysis.simulation_scores.role_weights["loss_of_lieutenant_resist"]["impetuous"] == 4.0
    assert config.weapons_analysis.simulation_scores.role_weights["ft_master"]["score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["baggage"]["score"] == 7.0
    assert config.weapons_analysis.simulation_scores.role_weights["evo_hacker"]["score"] == 6.0
    assert config.weapons_analysis.simulation_scores.role_weights["sensor"]["score"] == 5.0
    assert config.weapons_analysis.simulation_scores.role_weights["guided_attack"]["score"] == 4.0
    assert config.weapons_analysis.simulation_scores.role_weights["order_generation"]["max_score"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["order_generation"]["regular_order_value"] == 1.1
    assert config.weapons_analysis.simulation_scores.role_weights["order_generation"]["tactical_awareness_fireteam_bonus"] == 1.2
    assert config.weapons_analysis.simulation_scores.role_weights["order_generation"]["zero_score_points_per_order"] == 30.0
    assert config.weapons_analysis.simulation_scores.role_weights["bonus_orders_spender"]["max_score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["bonus_orders_spender"]["mine_dispenser"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["bonus_orders_spender"]["deactivator"] == 2.0
    assert config.weapons_analysis.simulation_scores.role_weights["bonus_orders_spender"]["long_range_speculative_fire"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["max_score"] == 9.0
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["wip_16_plus"] == 1.5
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["points_15_or_less"] == 2.75
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["cheap_non_lieutenant_points_max"] == 12.0
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["cheap_non_lieutenant_same_loadout"] == 1.25
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["same_wip_lieutenant_options"] == 0.75
    assert config.weapons_analysis.simulation_scores.role_weights["lieutenant"]["command_cap"] == 4.0
    assert config.weapons_analysis.simulation_scores.role_weights["chain_of_command"]["max_score"] == 8.0
    assert config.weapons_analysis.simulation_scores.role_weights["chain_of_command"]["points_15_or_less"] == 5.5
    assert config.weapons_analysis.simulation_scores.role_weights["chain_of_command"]["identity_cap"] == 0.75
    assert config.weapons_analysis.simulation_scores.role_weights["chain_of_command"]["safety_cap"] == 3.0
    assert config.weapons_analysis.weapon_categories[0].key == "premium"
    assert config.weapons_analysis.weapon_categories[0].stat_block.attacker_bs == 14
    assert config.weapons_analysis.weapon_categories[0].target_weight_multipliers == {"reference_target": 2.0}
    assert config.weapons_analysis.weapon_categories[0].active_target_weight_multipliers == {"reference_target": 1.5}
    assert config.weapons_analysis.weapon_categories[0].aro_target_weight_multipliers == {"reference_target": 0.5}
    assert config.weapon_scoring_weights["direct_template"] == 0.55
    assert config.weapon_scoring_weights["trait:suppressive fire"] == 0.44
    assert config.weapons_analysis.weapon_scoring_weights["direct_template"] == 0.55
    assert config.weapons_analysis.all_weapon_scores.scoring_weights["wounds_per_order"] == 3.0
    assert config.weapons_analysis.all_weapon_scores.scoring_weights["wound_probability"] == 1.7
    assert config.weapons_analysis.all_weapon_scores.scoring_weights["range_band_8"] == 0.33
    assert config.weapons_analysis.all_weapon_scores.scoring_weights["range_band_96"] == 1.9
    assert config.weapons_analysis.simulation_scores.role_weights["long_range_gunfighter"]["wounds_per_order"] == 2.5


def test_config_uses_scoring_weights_json_as_the_default_sidecar(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, {"json_output_dir": "raw-json"})
    write_config(tmp_path / "scoring_weights.json", {"simulation_scores": {"orders": 7}})

    config = load_app_config(config_path)

    assert config.weapons_analysis.path == (tmp_path / "scoring_weights.json").resolve()
    assert config.weapons_analysis.simulation_scores.orders == 7


def test_config_rejects_legacy_shared_simulation_scoring_weights(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "scoring_weights.json"
    write_config(weights_path, {"simulation_scores": {"scoring_weights": {"wounds_per_order": 3.0}}})
    write_config(config_path, {"scoring_weights_path": "scoring_weights.json"})

    with pytest.raises(ValueError, match="configure each combat role under simulation_scores.role_weights"):
        load_app_config(config_path)


@pytest.mark.parametrize(
    ("combat_rules", "message"),
    [
        ({"unknown_rule": 0.5}, "unknown combat_rules key"),
        ({"dogged_extra_wound_probability": True}, "must be a number"),
        ({"triangulated_fire_use_probability": 1.1}, "must be at most 1"),
        (
            {
                "active_albedo_minus6_probability": 0.6,
                "active_albedo_minus3_probability": 0.5,
            },
            "mutually exclusive probabilities must total at most 1",
        ),
    ],
)
def test_config_rejects_invalid_combat_rules(
    tmp_path,
    combat_rules: dict[str, object],
    message: str,
) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "scoring_weights.json"
    write_config(weights_path, {"combat_rules": combat_rules})
    write_config(config_path, {"scoring_weights_path": "scoring_weights.json"})

    with pytest.raises(ValueError, match=message):
        load_app_config(config_path)


def test_config_rejects_duplicate_unit_weapon_band_score_section(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "scoring_weights.json"
    write_config(weights_path, {"unit_weapon_band_scores": {"orders": 2}})
    write_config(config_path, {"scoring_weights_path": "scoring_weights.json"})

    with pytest.raises(ValueError, match="both use all_weapon_scores"):
        load_app_config(config_path)


def test_config_rejects_batch_weapon_target_specs(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {
            "all_weapon_scores": {
                "target_specs": [
                    {
                        "label": "Configured Target",
                        "unit": "Target Unit",
                    }
                ]
            }
        },
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    with pytest.raises(ValueError, match="all_weapon_scores.target_specs is no longer supported"):
        load_app_config(config_path)


def test_config_rejects_batch_weapon_main_spec(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {
            "all_weapon_scores": {
                "main_spec": {
                    "label": "Configured Main",
                    "unit": "Main Unit",
                }
            }
        },
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    with pytest.raises(ValueError, match="all_weapon_scores.main_spec is no longer supported"):
        load_app_config(config_path)


def test_config_rejects_duplicate_weapon_target_ids(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {
            "targets": [
                {
                    "id": "Reference",
                    "label": "Reference",
                    "stat_block": {"label": "Target"},
                },
                {
                    "id": " reference ",
                    "label": "Duplicate reference",
                    "stat_block": {"label": "Target"},
                },
            ]
        },
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    with pytest.raises(ValueError, match="duplicate targets.id entry"):
        load_app_config(config_path)


def test_config_rejects_duplicate_weapon_category_names(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {
            "weapon_categories": [
                {
                    "key": "first",
                    "label": "First",
                    "name": ["Spitfire"],
                },
                {
                    "key": "second",
                    "label": "Second",
                    "name": [" spitfire "],
                },
            ],
        },
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    with pytest.raises(ValueError, match="duplicate weapon_categories.name entry"):
        load_app_config(config_path)


def test_checked_in_unit_profile_weapons_have_scored_weapon_rows() -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    repo_root = Path(__file__).resolve().parents[1]
    metadata = json.loads((repo_root / "_output" / "metadata_n5.json").read_text(encoding="utf-8"))
    unit_profiles = pd.read_parquet(repo_root / "_output" / "_units" / "unit_profiles.parquet")
    all_weapon_scores = pd.read_parquet(repo_root / "_output" / "weapon_analysis" / "all_weapons_scores.parquet")
    score_index = awa._all_weapon_score_index(all_weapon_scores)
    weapon_profiles = awa.weapon_profiles_from_metadata(metadata)

    missing: dict[str, set[str]] = {}
    for row in awa._unit_profile_records(unit_profiles):
        for weapon in awa._unit_weapon_profiles(
            metadata,
            row,
            weapon_profiles=weapon_profiles,
            include_hacking_programs=False,
        ):
            score_row = score_index.get(awa._normalize_scoring_key(weapon.name))
            if score_row is None or not any(pd.notna(score_row.get(column)) for column in awa.ALL_WEAPON_SCORE_COLUMNS):
                missing.setdefault(weapon.name, set()).add(weapon.display_name)

    assert {name: sorted(display_names) for name, display_names in sorted(missing.items())} == {}


def test_checked_in_weapon_category_names_resolve_to_known_weapon_names() -> None:
    pd = pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    repo_root = Path(__file__).resolve().parents[1]
    config = load_app_config(repo_root / "infinity_army_tools_config.json")
    all_weapon_scores = pd.read_parquet(repo_root / "_output" / "weapon_analysis" / "all_weapons_scores.parquet")
    metadata = json.loads((repo_root / "_output" / "metadata_n5.json").read_text(encoding="utf-8"))

    configured_names = {name for category in config.weapons_analysis.weapon_categories for name in category.name}
    known_names = {
        normalized_weapon_category_name(base_scored_weapon_name(name))
        for name in all_weapon_scores["weapon_name"].dropna().astype(str)
    } | {
        normalized_weapon_category_name(str(weapon.get("name") or ""))
        for weapon in metadata.get("weapons", [])
        if isinstance(weapon, dict)
    }

    assert {
        name for name in configured_names if normalized_weapon_category_name(base_configured_weapon_name(name)) not in known_names
    } == set()


def test_config_accepts_legacy_range_band_15_alias_in_run_scoring_weights(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {"all_weapon_scores": {"scoring_weights": {"range_band_15": 0.5}}},
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    config = load_app_config(config_path)

    assert config.weapons_analysis.all_weapon_scores.scoring_weights["range_band_16"] == 0.5


def test_config_rejects_range_band_in_shared_weapon_scoring_weights(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "weapon_scoring_weights": {"range_band_8": 0.5},
        },
    )

    with pytest.raises(ValueError, match="unknown weapon_scoring_weights key"):
        load_app_config(config_path)


def test_config_rejects_invalid_partial_cover_probability(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weapons_path = tmp_path / "scoring_weights.json"
    write_config(
        weapons_path,
        {"all_weapon_scores": {"partial_cover_probability": 1.5}},
    )
    write_config(
        config_path,
        {"json_output_dir": "raw-json", "scoring_weights_path": "scoring_weights.json"},
    )

    with pytest.raises(ValueError, match="partial_cover_probability"):
        load_app_config(config_path)


def test_config_merges_fireteam_score_weight_overrides(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "fireteam_score_weights": {
                "same_speed": 2.0,
                "super_expensive_penalty": -4.5,
            },
            "fireteam_quality_weights": {
                "bs_attack_minus_3": 0.5,
            },
        },
    )

    config = load_app_config(config_path)

    assert config.fireteam_score_weights["same_speed"] == 2.0
    assert config.fireteam_score_weights["two_plus_super_expensive_units"] == -4.5
    assert config.fireteam_score_weights["tinbot_bonus"] == DEFAULT_FIRETEAM_SCORE_WEIGHTS["tinbot_bonus"]
    assert config.fireteam_quality_weights["bs_attack_minus_3"] == 0.5
    assert (
        config.fireteam_quality_weights["active_primary_threshold"]
        == DEFAULT_FIRETEAM_QUALITY_WEIGHTS["active_primary_threshold"]
    )


def test_config_merges_fireteam_score_weights_from_separate_json_file(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_dir = tmp_path / "weights"
    weights_dir.mkdir()
    weights_path = weights_dir / "fireteam.json"
    write_config(
        weights_path,
        {
            "fireteam_category_caps": {
                "range_score": 0.25,
            },
            "primary_role_package_weights": {
                "tag_support": 1.75,
            },
            "fireteam_score_weights": {
                "same_speed": 2.0,
                "super_expensive_penalty": -4.5,
            },
            "fireteam_efficiency_weights": {
                "primary_anchor_plus_two_cheap_supports": 1.25,
            },
            "fireteam_quality_weights": {
                "bs_attack_minus_3": 0.55,
                "midfield_primary_threshold": 1.9,
            },
        },
    )
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "fireteam_score_weights_path": "weights/fireteam.json",
            "fireteam_score_weights": {
                "same_speed": 3.0,
            },
            "fireteam_quality_weights": {
                "bs_attack_minus_3": 0.75,
            },
        },
    )

    config = load_app_config(config_path)

    assert config.fireteam_score_weights["same_speed"] == 3.0
    assert config.fireteam_score_weights["two_plus_super_expensive_units"] == -4.5
    assert config.fireteam_score_weights["role_package_tag_support"] == 1.75
    assert config.fireteam_score_weights["primary_anchor_plus_two_cheap_supports"] == 1.25
    assert config.fireteam_category_caps["range_score"] == 0.25
    assert config.fireteam_category_caps["attack_score"] == DEFAULT_FIRETEAM_CATEGORY_CAPS["attack_score"]
    assert config.fireteam_score_weights["tinbot_bonus"] == DEFAULT_FIRETEAM_SCORE_WEIGHTS["tinbot_bonus"]
    assert config.fireteam_quality_weights["bs_attack_minus_3"] == 0.75
    assert config.fireteam_quality_weights["midfield_primary_threshold"] == 1.9
    assert (
        config.fireteam_quality_weights["active_primary_threshold"]
        == DEFAULT_FIRETEAM_QUALITY_WEIGHTS["active_primary_threshold"]
    )


def test_config_accepts_nested_fireteam_score_weights_file(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "fireteam-weights.json"
    write_config(
        weights_path,
        {
            "fireteam_score_weights": {"same_speed": 2.25},
            "fireteam_quality_weights": {"bs_attack_minus_3": 0.65},
        },
    )
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "fireteam_score_weights_path": "fireteam-weights.json",
        },
    )

    config = load_app_config(config_path)

    assert config.fireteam_score_weights["same_speed"] == 2.25
    assert config.fireteam_score_weights["tinbot_bonus"] == DEFAULT_FIRETEAM_SCORE_WEIGHTS["tinbot_bonus"]
    assert config.fireteam_quality_weights["bs_attack_minus_3"] == 0.65


def test_config_accepts_cost_feature_merge_groups(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "cost_feature_merge_groups": [
                ["ammo:AP", "ammo:AP+Shock"],
                ["skill:Combat Jump*"],
            ],
        },
    )

    config = load_app_config(config_path)

    assert config.cost_feature_merge_groups == (
        ("ammo:AP", "ammo:AP+Shock"),
        ("skill:Combat Jump*",),
    )


def test_config_accepts_cost_bloat_feature_patterns(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "cost_bloat_zero_feature_patterns": ["skill:Courage", "skill:Terrain*"],
            "cost_bloat_half_feature_patterns": ["skill:Booty*"],
        },
    )

    config = load_app_config(config_path)

    assert config.cost_bloat_zero_feature_patterns == ("skill:Courage", "skill:Terrain*")
    assert config.cost_bloat_half_feature_patterns == ("skill:Booty*",)


def test_config_accepts_known_swc_exceptions(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "known_swc_exceptions": [
                "KUSANAGI, Lieutenant",
                "MOTORIZED BOUNTY HUNTER, Red Fury",
            ],
        },
    )

    config = load_app_config(config_path)

    assert config.known_swc_exceptions["over_but_fair"] == (
        "KUSANAGI, Lieutenant",
        "MOTORIZED BOUNTY HUNTER, Red Fury",
    )
    assert config.known_swc_exceptions["overcosted"] == ()


def test_config_ignores_duplicate_known_swc_exception_variants(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(
        config_path,
        {
            "json_output_dir": "raw-json",
            "known_swc_exceptions": [
                "TSYKLON, Feuerbach,",
                "tsyklon,  Feuerbach",
                "HAC TAO, Hacking Device [UPGRADE:\xa0Trinity]",
                "HAC TAO, Hacking Device [UPGRADE: Trinity]",
            ],
        },
    )

    config = load_app_config(config_path)

    assert config.known_swc_exceptions["over_but_fair"] == (
        "TSYKLON, Feuerbach",
        "HAC TAO, Hacking Device [UPGRADE: Trinity]",
    )


def test_config_accepts_known_swc_exception_label_lists(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    write_config(config_path, {"json_output_dir": "raw-json"})
    payload = json.loads(config_path.read_text(encoding="utf-8"))
    payload.update(
        {
            "known_swc_exception_NA": ["MAXIMUS OPTIMATE, TAG, without Transmutation skill"],
            "known_swc_exception_LT_super_rebate": ["HATAMOTO, Lieutenant"],
            "known_swc_exception_LT_rebate": ["JOAN OF ARC, Lieutenant"],
            "known_swc_exception_LT_surcharge": ["SENKU, Lieutenant"],
            "known_swc_exception_super_rebate": ["HANNIBAL"],
            "known_swc_exception_over_but_fair": ["ODALISQUES"],
            "known_swc_exception_overcosted": ["KUSANAGI, Lieutenant"],
            "known_swc_exception_undercosted": ["MAXIMUS"],
        }
    )
    config_path.write_text(json.dumps(payload), encoding="utf-8")

    config = load_app_config(config_path)

    assert config.known_swc_exceptions["NA"] == ("MAXIMUS OPTIMATE, TAG, without Transmutation skill",)
    assert config.known_swc_exceptions["LT_super_rebate"] == ("HATAMOTO, Lieutenant",)
    assert config.known_swc_exceptions["LT_rebate"] == ("JOAN OF ARC, Lieutenant",)
    assert config.known_swc_exceptions["LT_surcharge"] == ("SENKU, Lieutenant",)
    assert config.known_swc_exceptions["super_rebate"] == ("HANNIBAL",)
    assert config.known_swc_exceptions["over_but_fair"] == ("ODALISQUES",)
    assert config.known_swc_exceptions["overcosted"] == ("KUSANAGI, Lieutenant",)
    assert config.known_swc_exceptions["undercosted"] == ("MAXIMUS",)


def test_config_rejects_invalid_output_dir(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text('{"json_output_dir": 42}', encoding="utf-8")

    with pytest.raises(ValueError, match="json_output_dir"):
        load_app_config(config_path)


def test_config_rejects_invalid_parquet_output_dir(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text('{"parquet_output_dir": 42}', encoding="utf-8")

    with pytest.raises(ValueError, match="parquet_output_dir"):
        load_app_config(config_path)


def test_config_rejects_invalid_weapon_scoring_weight(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"weapon_scoring_weights": {"direct_template": "wide"}}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="weapon_scoring_weights.direct_template"):
        load_app_config(config_path)


def test_config_rejects_unknown_weapon_scoring_weight(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"weapon_scoring_weights": {"laser_pointer": 2}}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unknown weapon_scoring_weights key"):
        load_app_config(config_path)


def test_config_rejects_unknown_fireteam_score_weight(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"fireteam_score_weights": {"too_many_tags": -2}}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unknown fireteam_score_weights key"):
        load_app_config(config_path)


def test_config_rejects_unknown_fireteam_quality_weight(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"fireteam_quality_weights": {"bs_attack_minus_two": 0.5}}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unknown fireteam_quality_weights key"):
        load_app_config(config_path)


def test_config_rejects_unknown_fireteam_score_weight_from_separate_file(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    weights_path = tmp_path / "fireteam-weights.json"
    weights_path.write_text('{"too_many_tags": -2}', encoding="utf-8")
    config_path.write_text(
        '{"fireteam_score_weights_path": "fireteam-weights.json"}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unknown fireteam_score_weights_path key"):
        load_app_config(config_path)


def test_config_rejects_missing_fireteam_score_weight_file(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"fireteam_score_weights_path": "missing-fireteam-weights.json"}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="fireteam_score_weights_path file does not exist"):
        load_app_config(config_path)


def test_config_rejects_invalid_cost_feature_merge_groups(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"cost_feature_merge_groups": [["ammo:AP", ""]] }',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="cost_feature_merge_groups\\[0\\]\\[1\\]"):
        load_app_config(config_path)


def test_config_rejects_invalid_known_swc_exceptions(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text('{"known_swc_exceptions": ["KUSANAGI", ""]}', encoding="utf-8")

    with pytest.raises(ValueError, match="known_swc_exceptions\\[1\\]"):
        load_app_config(config_path)


def test_config_rejects_invalid_known_swc_exception_label_list(tmp_path) -> None:
    config_path = tmp_path / "tool-config.json"
    config_path.write_text(
        '{"known_swc_exception_overcosted": ["KUSANAGI", ""]}',
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="known_swc_exception_overcosted\\[1\\]"):
        load_app_config(config_path)
