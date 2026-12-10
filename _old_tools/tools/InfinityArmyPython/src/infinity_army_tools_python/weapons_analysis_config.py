from __future__ import annotations

import copy
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .config import (
    COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS,
    DEFAULT_COMBAT_RULES,
    DEFAULT_WEAPON_RUN_SCORING_WEIGHTS,
    DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS,
)

DEFAULT_ALL_WEAPON_EXACT_COMBINATION_BUDGET = 20**4
DEFAULT_UNIT_WEAPON_EXACT_COMBINATION_BUDGET = 20**2
DEFAULT_PARTIAL_COVER_PROBABILITY = 0.8
DEFAULT_SIMULATION_SCORE_ORDERS = 3
DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS = {
    key: value
    for key, value in DEFAULT_WEAPON_RUN_SCORING_WEIGHTS.items()
    if not key.startswith("range_band_")
}
DEFAULT_SIMULATION_COMBAT_ROLE_KEYS = (
    "long_range_gunfighter",
    "medium_range_gunfighter",
    "short_range_assaulter",
    "close_combattant",
    "long_range_aro",
    "medium_range_aro",
    "short_range_aro",
    "direct_templater",
    "armor_killer",
)
DEFAULT_SIMULATION_ROLE_WEIGHTS: dict[str, dict[str, Any]] = {
    **{
        role_key: dict(DEFAULT_SIMULATION_COMBAT_SCORING_WEIGHTS)
        for role_key in DEFAULT_SIMULATION_COMBAT_ROLE_KEYS
    },
    "msv_access": {
        "MSV1": 5.0,
        "MSV2": 8.0,
        "MSV3": 1.0,
    },
    "albedo_shooter": {
        "Albedo -3": 4.0,
        "Albedo -6": 10.0,
    },
    "dz_defender": {
        "max_score": 10.0,
        "minelayer": 3.0,
        "decoy": 3.0,
        "repeater": 2.0,
        "non_minelayer_mine": 1.0,
        "perimeter_weapon": 1.5,
        "deployable_repeater": 1.0,
        "holomask": 1.0,
        "camouflage": 3.0,
    },
    "midfield_defender": {
        "max_score": 10.0,
        "access_max_score": 3.0,
        "payload_max_score": 4.0,
        "concealment_max_score": 3.0,
        "deterrence_max_score": 2.0,
        "forward_deployment_4": 1.0,
        "forward_deployment_8": 2.0,
        "infiltration": 3.0,
        "strategic_deployment": 1.0,
        "minelayer": 3.0,
        "repeater": 2.0,
        "deployable_repeater": 1.5,
        "perimeter_weapon": 1.5,
        "armed_turret": 1.0,
        "non_minelayer_mine": 1.0,
        "drop_bears": 1.0,
        "mine_dispenser": 1.0,
        "other_deployable_weapon": 1.0,
        "camouflage": 3.0,
        "decoy": 2.0,
        "holomask": 1.0,
        "holoecho_holoprojector": 1.0,
        "stopping_weapon": 1.0,
        "sensor_discover": 1.0,
        "sixth_sense_combat_instinct": 0.5,
    },
    "midfield_ambusher": {
        "max_score": 10.0,
        "access_max_score": 4.0,
        "concealment_max_score": 6.0,
        "forward_deployment_4": 2.0,
        "forward_deployment_8": 3.0,
        "infiltration": 4.0,
        "strategic_deployment": 2.0,
        "parachutist_combat_jump": 2.0,
        "camouflage": 3.0,
        "hidden_deployment": 3.0,
        "decoy": 1.0,
        "minelayer": 1.0,
    },
    "fast_alpha_striker": {
        "max_score": 10.0,
        "own_dz_edge": 12.0,
        "enemy_dz_edge": 36.0,
        "safe_route_multiplier": 1.25,
        "deployment_cap": 3.0,
        "movement_cap": 7.0,
        "combat_jump_or_parachutist_order_tax": 1.0,
        "normal_starting_position": 12.0,
        "forward_deployment_4_starting_position": 16.0,
        "forward_deployment_8_starting_position": 20.0,
        "infiltration_starting_position": 24.0,
        "impersonation_starting_position": 24.0,
        "strategic_deployment_starting_position": 16.0,
        "combat_jump_or_parachutist_starting_position": 24.0,
        "forward_deployment_4": 1.25,
        "forward_deployment_8": 2.5,
        "infiltration": 3.75,
        "combat_jump_or_parachutist": 2.5,
        "impersonation": 5.0,
        "strategic_deployment": 1.25,
        "combat_jump_ph_baseline": 13.0,
        "combat_jump_ph_min_multiplier": 0.6,
        "combat_jump_ph_max_multiplier": 1.15,
        "infiltration_ph_baseline": 13.0,
        "infiltration_ph_min_multiplier": 0.7,
        "infiltration_ph_max_multiplier": 1.1,
        "climbing_plus_effective_move_bonus": 0.5,
        "super_jump_effective_move_bonus": 0.5,
        "movement_order_score_base": 8.0,
        "movement_order_score_per_order": 1.5,
        "movement_order_score_min": 0.5,
        "move_first_5_bonus": 0.5,
        "move_first_6_bonus": 1.0,
        "move_first_8_bonus": 1.5,
        "move_total_10_bonus": 0.5,
        "move_total_12_bonus": 1.0,
        "move_total_14_bonus": 1.5,
        "climbing_plus_mobility_bonus": 0.75,
        "super_jump_mobility_bonus": 0.75,
        "dodge_2_bonus": 0.5,
        "dodge_3_bonus": 0.75,
        "dodge_4_bonus": 1.0,
    },
    "dz_alpha_striker": {
        "max_score": 10.0,
        "insertion_cap": 8.0,
        "reliability_cap": 2.5,
        "arrival_quality_cap": 2.5,
        "impersonation": 8.0,
        "parachutist_enemy_dz": 7.0,
        "combat_jump": 4.0,
        "combat_jump_min_ph": 13.0,
        "combat_jump_ph_baseline": 13.0,
        "combat_jump_ph_min_multiplier": 0.6,
        "combat_jump_ph_max_multiplier": 1.15,
        "infiltration": 5.0,
        "infiltration_min_ph": 13.0,
        "infiltration_ph_baseline": 15.0,
        "infiltration_ph_min_multiplier": 0.7,
        "infiltration_ph_max_multiplier": 1.1,
        "camouflage": 1.0,
        "hidden_deployment": 1.0,
        "impersonation_reliability": 2.0,
        "killer_hacking_device_cybermask": 1.0,
        "stealth": 0.5,
    },
    "network_projector": {
        "final_cap": 10.0,
        "repeater": {
            "base": 5.0,
            "cap": 5.0,
            "modifier_cap": 5.0,
            "move_first_6_plus": 1.0,
            "move_total_10_plus": 1.0,
            "climbing_plus_or_super_jump": 0.5,
            "cheap_platform_points_threshold": 18.0,
            "cheap_platform_bonus": 2.0,
            "fireteam_access_bonus": 2.0,
        },
        "deployable_repeater": {
            "base": 5.0,
            "cap": 5.0,
            "modifier_cap": 5.0,
            "move_first_6_plus": 1.0,
            "move_total_10_plus": 1.0,
            "climbing_plus_or_super_jump": 0.5,
            "cheap_platform_points_threshold": 18.0,
            "cheap_platform_bonus": 2.0,
            "fireteam_access_bonus": 2.0,
        },
        "fastpanda": {
            "base": 7.0,
            "cap": 7.0,
            "fireteam_modifier_cap": 3.0,
            "fireteam_access_bonus": 3.0,
        },
        "pitcher": {
            "base": 4.0,
            "cap": 10.0,
            "bs_reliability_cap": 1.0,
            "bs_reliability": {
                "12": 0.25,
                "13": 0.5,
                "14": 0.75,
                "15_plus": 1.0,
            },
            "attack_modifier_cap": 5.0,
            "bs_attack_plus_1b": 2.0,
            "bs_attack_plus_1sd": 2.5,
            "triangulated_fire": 3.0,
            "x_visor": 4.0,
            "fireteam_access": 2.0,
        },
        "secondary_bonus": {
            "cap": 3.0,
            "additional_repeater_like_tool": 1.0,
            "also_hacker_or_killer_hacker": 1.0,
            "minelayer_with_deployable_repeater": 3.0,
        },
    },
    "combat_instinct_hacker": {
        "score": 10.0,
    },
    "hacking_device_plus_or_white_noise_access": {
        "score": 10.0,
    },
    "tinbot_support": {
        "Firewall -3": 4.0,
        "Firewall -6": 10.0,
    },
    "fireteam_glue": {
        "max_score": 10.0,
        "type_cap": 6.0,
        "cost_cap": 4.0,
        "required_normal_1_table": 2.0,
        "required_normal_2_tables": 3.0,
        "required_normal_3_tables": 3.5,
        "wildcard_required": 4.0,
        "one_fireteam_keyword": 2.0,
        "two_fireteam_keywords": 3.0,
        "points_10_or_less": 4.0,
        "points_11_to_15": 3.5,
        "points_16_to_20": 2.75,
        "points_21_to_25": 2.0,
        "points_26_to_30": 1.0,
        "points_31_to_35": 0.5,
        "points_36_plus": 0.0,
    },
    "lieutenant_decoy": {
        "score": 10.0,
    },
    "loss_of_lieutenant_resist": {
        "max_score": 10.0,
        "warhorse": 10.0,
        "tactical_awareness": 5.0,
        "impetuous": 4.0,
        "irregular": 2.0,
    },
    "ft_master": {
        "score": 10.0,
    },
    "baggage": {
        "score": 10.0,
    },
    "evo_hacker": {
        "score": 10.0,
    },
    "sensor": {
        "score": 10.0,
    },
    "guided_attack": {
        "score": 10.0,
    },
    "order_generation": {
        "max_score": 10.0,
        "regular_order_value": 1.0,
        "impetuous_order_value": 0.35,
        "tactical_awareness_order_value": 0.75,
        "nco_order_value": 0.55,
        "tactical_awareness_fireteam_bonus": 0.9,
        "nco_fireteam_bonus": 0.75,
        "minimum_effective_order_value": 0.01,
        "zero_score_points_per_order": 30.0,
        "max_score_points_per_order": 7.0,
    },
    "bonus_orders_spender": {
        "max_score": 10.0,
        "mine_dispenser": 10.0,
        "long_range_speculative_fire": 9.0,
        "perimeter_weapon": 7.0,
        "mines_offensive_deployables": 6.0,
        "deployable_repeater_fastpanda_pitcher": 5.0,
        "support_tool": 2.0,
        "short_range_speculative_fire": 2.0,
        "sensor": 2.0,
        "deactivator": 1.0,
    },
    "lieutenant": {
        "max_score": 10.0,
        "command_cap": 4.0,
        "efficiency_cap": 3.0,
        "safety_cap": 3.0,
        "wip_14": 0.5,
        "wip_15": 0.75,
        "wip_16_plus": 1.0,
        "strategos_inspiring_leadership": 3.0,
        "lieutenant_plus_1_order": 3.0,
        "lieutenant_plus_1_command_token": 0.5,
        "points_15_or_less": 3.0,
        "points_16_to_22": 2.5,
        "points_23_to_30": 1.5,
        "points_31_to_40": 0.5,
        "points_41_plus": 0.0,
        "swc_rebate_0_5": 0.5,
        "swc_rebate_1_or_better": 1.0,
        "swc_surcharge_0_5": -0.5,
        "swc_surcharge_1_or_worse": -1.0,
        "cheap_non_lieutenant_points_max": 15.0,
        "cheap_non_lieutenant_same_loadout": 1.0,
        "same_wip_lieutenant_options": 0.5,
        "high_durability": 1.25,
        "camouflage": 1.0,
        "holomask_holoprojector": 0.5,
        "arm_5_plus": 0.75,
        "mimetism_minus_6": 0.75,
        "two_wounds_or_nwi": 0.75,
        "mimetism_minus_3": 0.5,
        "decoy": 0.5,
        "arm_3_to_4": 0.5,
    },
    "chain_of_command": {
        "max_score": 10.0,
        "cost_cap": 6.0,
        "safety_cap": 3.0,
        "identity_cap": 1.0,
        "points_15_or_less": 6.0,
        "points_16_to_22": 5.0,
        "points_23_to_30": 3.5,
        "points_31_to_40": 1.5,
        "points_41_plus": 0.0,
        "identical_non_chain_of_command_profile": 1.0,
        "high_durability": 1.5,
        "camouflage": 1.25,
        "holomask_holoprojector": 0.75,
        "arm_5_plus": 1.0,
        "mimetism_minus_6": 1.0,
        "two_wounds_or_nwi": 1.0,
        "mimetism_minus_3": 0.5,
        "decoy": 0.5,
        "arm_3_to_4": 0.5,
    },
}


@dataclass(frozen=True)
class WeaponAnalysisTargetSpec:
    label: str
    unit: str | None = None
    option: str | None = None
    weapon: str | None = None
    sectorial: str | None = None
    stat_block: WeaponStatBlockSpec | None = None
    weight: float = 1.0
    id: str | None = None


@dataclass(frozen=True)
class WeaponStatBlockSpec:
    label: str
    attacker_bs: int = 12
    attacker_cc: int = 18
    arm: int = 0
    bts: int = 0
    ph: int = 10
    wip: int = 12
    wounds: int = 1
    unit_type: str = "LI"
    is_structure: bool = False
    skills: tuple[str, ...] = ()
    equipment: tuple[str, ...] = ()
    can_fireteam: bool = False


@dataclass(frozen=True)
class WeaponCategorySpec:
    key: str
    label: str
    name: tuple[str, ...] = ()
    match_direct_template: bool = False
    match_impact_template: bool = False
    stat_block: WeaponStatBlockSpec | None = None
    target_weight_multipliers: dict[str, float] | None = None
    active_target_weight_multipliers: dict[str, float] | None = None
    aro_target_weight_multipliers: dict[str, float] | None = None


@dataclass(frozen=True)
class WeaponAnalysisRunConfig:
    orders: int = 1
    max_bucket: int = 3
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_EXACT_COMBINATION_BUDGET
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY
    scoring_weights: dict[str, float] = field(default_factory=dict)
    use_category_stat_blocks: bool = False
    write_raw_analysis: bool = False


@dataclass(frozen=True)
class SimulationScoreRunConfig:
    orders: int = DEFAULT_SIMULATION_SCORE_ORDERS
    max_bucket: int = 3
    exact_combination_budget: int = DEFAULT_UNIT_WEAPON_EXACT_COMBINATION_BUDGET
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY
    use_category_stat_blocks: bool = False
    role_weights: dict[str, dict[str, Any]] = field(
        default_factory=lambda: {role: copy.deepcopy(weights) for role, weights in DEFAULT_SIMULATION_ROLE_WEIGHTS.items()}
    )


@dataclass(frozen=True)
class WeaponsAnalysisConfig:
    all_weapon_scores: WeaponAnalysisRunConfig
    simulation_scores: SimulationScoreRunConfig
    combat_rules: dict[str, float]
    targets: tuple[WeaponAnalysisTargetSpec, ...]
    weapon_categories: tuple[WeaponCategorySpec, ...]
    weapon_scoring_weights: dict[str, float]
    path: Path | None = None


DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS: dict[str, dict[str, float]] = {
    "super_premium": {
        "TAG": 1.6,
        "HI": 1.45,
        "MI": 1.2,
        "LI": 1.0,
        "SK": 0.9,
        "WB": 0.8,
        "REM": 1.3,
    },
    "anti_armor_active": {
        "TAG": 1.8,
        "HI": 1.6,
        "MI": 1.1,
        "LI": 0.7,
        "SK": 0.7,
        "WB": 0.6,
        "REM": 1.4,
    },
    "long-range": {
        "TAG": 1.2,
        "HI": 1.4,
        "MI": 1.2,
        "LI": 1.1,
        "SK": 0.9,
        "WB": 0.8,
        "REM": 1.2,
    },
    "premium-mid-range": {
        "TAG": 1.0,
        "HI": 1.4,
        "MI": 1.4,
        "LI": 1.2,
        "SK": 1.1,
        "WB": 1.0,
        "REM": 1.1,
    },
    "premium-aro": {
        "TAG": 1.4,
        "HI": 1.3,
        "MI": 1.1,
        "LI": 0.9,
        "SK": 0.8,
        "WB": 0.7,
        "REM": 1.2,
    },
    "long-range-aro": {
        "TAG": 1.4,
        "HI": 1.3,
        "MI": 1.1,
        "LI": 0.9,
        "SK": 0.8,
        "WB": 0.7,
        "REM": 1.2,
    },
    "sniper": {
        "TAG": 0.6,
        "HI": 0.8,
        "MI": 1.2,
        "LI": 1.1,
        "SK": 1.5,
        "WB": 0.9,
        "REM": 0.8,
    },
    "direct_template_trade": {
        "TAG": 0.6,
        "HI": 0.8,
        "MI": 1.0,
        "LI": 1.3,
        "SK": 1.2,
        "WB": 1.4,
        "REM": 0.8,
    },
    "good": {
        "TAG": 0.7,
        "HI": 1.0,
        "MI": 1.3,
        "LI": 1.2,
        "SK": 1.1,
        "WB": 1.0,
        "REM": 0.9,
    },
    "pistols": {
        "TAG": 0.4,
        "HI": 0.7,
        "MI": 1.0,
        "LI": 1.2,
        "SK": 1.2,
        "WB": 1.1,
        "REM": 0.6,
    },
    "close_range": {"CC": 1.0},
    "close-combat": {"CC": 1.0},
    "ok": {
        "TAG": 0.5,
        "HI": 0.8,
        "MI": 1.1,
        "LI": 1.3,
        "SK": 1.0,
        "WB": 1.0,
        "REM": 0.8,
    },
}


DEFAULT_WEAPON_CATEGORIES = (
    WeaponCategorySpec(
        key="super_premium",
        label="Super-premium weapons",
        name=(
            "Hyper-Rapid Magnetic Cannon",
            "MULTI Heavy Machine Gun",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Super-premium gun platform",
            attacker_bs=15,
            attacker_cc=18,
            arm=6,
            bts=6,
            ph=14,
            wip=13,
            wounds=3,
            unit_type="TAG",
            is_structure=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["super_premium"],
    ),
    WeaponCategorySpec(
        key="anti_armor_active",
        label="Anti-armor active weapons",
        name=(
            "AP Heavy Machine Gun",
            "AP Thunderbolt",
            "AP Spitfire",
            "Spitfire MULTI",
            "MULTI Red Fury",
            "AP Red Fury",
            "Portable Autocannon",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Premium anti-armor gunfighter",
            attacker_bs=14,
            attacker_cc=17,
            arm=3,
            bts=3,
            ph=12,
            wip=13,
            wounds=2,
            unit_type="HI",
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["anti_armor_active"],
    ),
    WeaponCategorySpec(
        key="long-range",
        label="Active long-range weapons",
        name=(
            "Heavy Machine Gun",
            "Thunderbolt",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Active long-range gunfighter",
            attacker_bs=14,
            attacker_cc=17,
            arm=3,
            bts=3,
            ph=12,
            wip=13,
            wounds=2,
            unit_type="HI",
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["long-range"],
    ),
    WeaponCategorySpec(
        key="premium-mid-range",
        label="Premium mid-range weapons",
        name=(
            "Mk12",
            "Plasma Rifle",
            "Red Fury",
            "Spitfire",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Premium mid-range HI gunfighter",
            attacker_bs=14,
            attacker_cc=17,
            arm=3,
            bts=3,
            ph=12,
            wip=13,
            wounds=2,
            unit_type="HI",
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["premium-mid-range"],
    ),
    WeaponCategorySpec(
        key="premium-aro",
        label="Long-range ARO weapons",
        name=(
            "MULTI Sniper Rifle",
            "Plasma Sniper Rifle",
            "Missile Launcher",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Reactive long-range platform",
            attacker_bs=14,
            attacker_cc=17,
            arm=2,
            bts=3,
            ph=11,
            wip=13,
            wounds=2,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["premium-aro"],
    ),
    WeaponCategorySpec(
        key="long-range-aro",
        label="Long-range ARO weapons",
        name=(
            "Akrylat-Kanone",
            "Blitzen",
            "Contender",
            "E/M Grenade Launcher",
            "E/Mitter",
            "Feuerbach",
            "Flammenspeer",
            "Grenade Launcher",
            "Heavy Rocket Launcher",
            "Katyusha MRL",
            "Light Rocket Launcher",
            "Ohotnik",
            "Panzerfaust",
            "Uragan MRL",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Reactive long-range platform",
            attacker_bs=13,
            attacker_cc=15,
            arm=2,
            bts=3,
            ph=11,
            wounds=1,
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["long-range-aro"],
    ),
    WeaponCategorySpec(
        key="sniper",
        label="Skirmisher sniper weapons",
        name=(
            "AP Sniper Rifle",
            "K1 Sniper Rifle",
            "Sniper Rifle",
            "T2 Sniper Rifle",
            "VIRAL Sniper Rifle",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Skirmisher sniper",
            attacker_bs=12,
            attacker_cc=18,
            arm=1,
            bts=0,
            ph=11,
            wounds=1,
            unit_type="LI",
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["sniper"],
    ),
    WeaponCategorySpec(
        key="direct_template_trade",
        label="Direct-templates/trade weapon",
        name=(
            "Boarding Pistol",
            "Chain Rifle",
            "Chain-colt",
            "E/Marat",
            "Heavy Flamethrower",
            "Heavy Riotstopper",
            "Light Flamethrower",
            "Light Riotstopper",
            "Nanopulser",
            "Pulzar",
            "Sepsitor",
            "Sepsitor Plus",
            "Zapper",
        ),
        match_direct_template=True,
        stat_block=WeaponStatBlockSpec(
            label="Template trade piece",
            attacker_bs=10,
            attacker_cc=18,
            arm=1,
            bts=0,
            ph=13,
            wounds=1,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["direct_template_trade"],
    ),
    WeaponCategorySpec(
        key="good",
        label="Good weapons",
        name=(
            "AP Marksman Rifle",
            "AP Rifle",
            "Adhesive Launcher Rifle",
            "Breaker Combi Rifle",
            "Breaker Rifle",
            "E/M Carbine",
            "K1 Combi Rifle",
            "K1 Marksman Rifle",
            "Marksman Rifle",
            "MULTI Marksman Rifle",
            "MULTI Rifle",
            "Plasma Carbine",
            "Shock Marksman Rifle",
            "T2 Marksman Rifle",
            "T2 Rifle",
            "Viral Combi Rifle",
            "Viral Marksman Rifle",
            "Viral Rifle",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Good MI gunfighter",
            attacker_bs=12,
            attacker_cc=16,
            arm=2,
            bts=3,
            ph=11,
            wounds=1,
            unit_type="MI",
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["good"],
    ),
    WeaponCategorySpec(
        key="pistols",
        label="Pistols",
        name=(
            "AP Heavy Pistol",
            "Assault Pistol",
            "Breaker Pistol",
            "Heavy Pistol",
            "MULTI Pistol",
            "Pistol",
            "Silenced Pistol",
            "Stun Pistol",
            "Viral Pistol",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Average MI sidearm profile",
            attacker_bs=12,
            attacker_cc=16,
            arm=2,
            bts=3,
            ph=11,
            wounds=1,
            unit_type="MI",
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["pistols"],
    ),
    WeaponCategorySpec(
        key="close_range",
        label="Close range weapon",
        name=(
            "AP Submachine Gun",
            "Boarding Shotgun",
            "Heavy Shotgun",
            "Light Shotgun",
            "Submachine Gun",
            "T2 Boarding Shotgun",
            "Tactical Bow",
            "Viral Tactical Bow",
            "Vulkan Shotgun",
            "Grenades",
            "Jammer",
            "E/M Grenades",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Close-range assault profile",
            attacker_bs=12,
            attacker_cc=20,
            arm=2,
            bts=3,
            ph=13,
            wip=13,
            wounds=1,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["close_range"],
    ),
    WeaponCategorySpec(
        key="close-combat",
        label="Close-combat weapons",
        name=(
            "AP + DA CC Weapon",
            "AP + EXP CC Weapon",
            "AP + Shock CC Weapon",
            "AP + T2 CC Weapon",
            "AP CC Weapon",
            "CC Weapon",
            "DA CC Weapon",
            "E/M CC Weapon",
            "EXP CC Weapon",
            "Kobra Pistol",
            "Monofilament CC Weapon",
            "PARA CC Weapon",
            "Shock CC Weapon",
            "T2 CC Weapon",
            "Trench-Hammer",
            "Viral CC Weapon",
            "Vorpal CC Weapon",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Martial arts close-combat profile",
            attacker_bs=11,
            attacker_cc=23,
            arm=1,
            bts=0,
            ph=13,
            wounds=1,
            unit_type="LI",
            skills=("Martial Arts L3",),
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["close-combat"],
    ),
    WeaponCategorySpec(
        key="ok",
        label="Ok weapons",
        name=(
            "Combi Rifle",
            "PT: Endgame",
            "PT: Eraser",
            "Rifle",
            "Flash Pulse",
            "Forward Observer",
        ),
        stat_block=WeaponStatBlockSpec(
            label="Standard line gunfighter",
            attacker_bs=12,
            attacker_cc=14,
            arm=1,
            bts=3,
            ph=11,
            wounds=1,
            can_fireteam=True,
        ),
        active_target_weight_multipliers=DEFAULT_ACTIVE_TARGET_WEIGHT_MULTIPLIERS["ok"],
    ),
)

DEFAULT_WEAPON_TARGETS = (
    WeaponAnalysisTargetSpec(
        id="TAG",
        label="TAG",
        weapon="MULTI Heavy Machine Gun",
        stat_block=WeaponStatBlockSpec(
            label="Super-premium gun platform",
            attacker_bs=15,
            attacker_cc=18,
            arm=6,
            bts=6,
            ph=14,
            wip=13,
            wounds=3,
            unit_type="TAG",
            is_structure=True,
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="HI",
        label="HI",
        weapon="Heavy Machine Gun",
        stat_block=WeaponStatBlockSpec(
            label="Active long-range gunfighter",
            attacker_bs=14,
            attacker_cc=17,
            arm=3,
            bts=3,
            ph=12,
            wip=13,
            wounds=2,
            unit_type="HI",
            can_fireteam=True,
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="REM",
        label="REM",
        weapon="Missile Launcher",
        stat_block=WeaponStatBlockSpec(
            label="Reactive long-range platform",
            attacker_bs=13,
            attacker_cc=15,
            arm=0,
            bts=3,
            ph=10,
            wip=13,
            wounds=1,
            unit_type="REM",
            is_structure=True,
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="WB",
        label="WB",
        weapon="Chain Rifle",
        stat_block=WeaponStatBlockSpec(
            label="Template trade piece",
            attacker_bs=10,
            attacker_cc=18,
            arm=1,
            bts=0,
            ph=13,
            wip=12,
            wounds=1,
            unit_type="WB",
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="HACKER",
        label="Hacker",
        weapon="Trinity",
        stat_block=WeaponStatBlockSpec(
            label="Hacking attack platform",
            attacker_bs=10,
            attacker_cc=14,
            arm=1,
            bts=6,
            ph=11,
            wip=14,
            wounds=1,
            unit_type="HACKER",
            equipment=("Hacking Device",),
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="MI",
        label="MI",
        weapon="Marksman Rifle",
        stat_block=WeaponStatBlockSpec(
            label="Good MI gunfighter",
            attacker_bs=13,
            attacker_cc=16,
            arm=2,
            bts=3,
            ph=11,
            wip=12,
            wounds=1,
            unit_type="MI",
            can_fireteam=True,
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="SK",
        label="SK",
        weapon="Boarding Shotgun",
        stat_block=WeaponStatBlockSpec(
            label="Close-range assault profile",
            attacker_bs=12,
            attacker_cc=20,
            arm=2,
            bts=3,
            ph=13,
            wip=13,
            wounds=1,
            unit_type="SK",
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="CC",
        label="Close-combat",
        weapon="DA CC Weapon",
        stat_block=WeaponStatBlockSpec(
            label="Martial arts close-combat profile",
            attacker_bs=12,
            attacker_cc=21,
            arm=2,
            bts=0,
            ph=13,
            wip=13,
            wounds=1,
            unit_type="CC",
            skills=("Martial Arts L3",),
        ),
    ),
    WeaponAnalysisTargetSpec(
        id="LI",
        label="LI",
        weapon="Combi Rifle",
        stat_block=WeaponStatBlockSpec(
            label="Standard line gunfighter",
            attacker_bs=12,
            attacker_cc=14,
            arm=1,
            bts=3,
            ph=11,
            wip=12,
            wounds=1,
            unit_type="LI",
            can_fireteam=True,
        ),
    ),
)


def default_weapons_analysis_config(*, path: Path | None = None) -> WeaponsAnalysisConfig:
    all_weapon_scores = WeaponAnalysisRunConfig(
        exact_combination_budget=DEFAULT_UNIT_WEAPON_EXACT_COMBINATION_BUDGET,
        scoring_weights=dict(DEFAULT_WEAPON_RUN_SCORING_WEIGHTS),
        use_category_stat_blocks=True,
        write_raw_analysis=True,
    )
    simulation_scores = SimulationScoreRunConfig(
        exact_combination_budget=all_weapon_scores.exact_combination_budget,
        use_category_stat_blocks=all_weapon_scores.use_category_stat_blocks,
        role_weights={role: dict(weights) for role, weights in DEFAULT_SIMULATION_ROLE_WEIGHTS.items()},
    )
    return WeaponsAnalysisConfig(
        all_weapon_scores=all_weapon_scores,
        simulation_scores=simulation_scores,
        combat_rules=dict(DEFAULT_COMBAT_RULES),
        targets=DEFAULT_WEAPON_TARGETS,
        weapon_categories=DEFAULT_WEAPON_CATEGORIES,
        weapon_scoring_weights=dict(DEFAULT_WEAPON_STATIC_SCORING_WEIGHTS),
        path=path,
    )


def _require_mapping(value: Any, *, config_key: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{config_key} must be a JSON object")
    return value


def _string(value: Any, *, config_key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{config_key} must be a non-empty string")
    return value.strip()


def _optional_string(value: Any, *, config_key: str) -> str | None:
    if value is None:
        return None
    return _string(value, config_key=config_key)


def _int(value: Any, *, config_key: str, minimum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{config_key} must be an integer")
    if minimum is not None and value < minimum:
        raise ValueError(f"{config_key} must be at least {minimum}")
    return value


def _float(value: Any, *, config_key: str, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{config_key} must be a number")
    resolved = float(value)
    if minimum is not None and resolved < minimum:
        raise ValueError(f"{config_key} must be at least {minimum:g}")
    return resolved


def _probability(value: Any, *, config_key: str) -> float:
    resolved = _float(value, config_key=config_key, minimum=0.0)
    if resolved > 1.0:
        raise ValueError(f"{config_key} must be at most 1")
    return resolved


def _bool(value: Any, *, config_key: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{config_key} must be true or false")
    return value


def _string_tuple(value: Any, *, config_key: str, default: Sequence[str] = ()) -> tuple[str, ...]:
    if value is None:
        return tuple(default)
    if not isinstance(value, list):
        raise ValueError(f"{config_key} must be a JSON array")
    return tuple(_string(item, config_key=f"{config_key}[{index}]") for index, item in enumerate(value))


def _score_weights(
    value: Any,
    *,
    defaults: Mapping[str, float],
    config_key: str,
    allowed_prefixes: tuple[str, ...] = (),
) -> dict[str, float]:
    weights = dict(defaults)
    if value is None:
        return weights
    mapping = _require_mapping(value, config_key=config_key)
    for key, raw_weight in mapping.items():
        resolved_key = str(key)
        if resolved_key == "range_band_15" and "range_band_16" in weights:
            resolved_key = "range_band_16"
        if resolved_key not in weights and not any(resolved_key.casefold().startswith(prefix) for prefix in allowed_prefixes):
            raise ValueError(f"unknown {config_key} key: {key}")
        if isinstance(raw_weight, bool) or not isinstance(raw_weight, int | float):
            raise ValueError(f"{config_key}.{key} must be a number")
        weights[resolved_key] = float(raw_weight)
    return weights


def _simulation_role_weights(
    value: Any,
    *,
    defaults: Mapping[str, Mapping[str, Any]],
    config_key: str,
) -> dict[str, dict[str, Any]]:
    weights = {role_key: copy.deepcopy(role_weights) for role_key, role_weights in defaults.items()}
    if value is None:
        return weights
    mapping = _require_mapping(value, config_key=config_key)
    for raw_role_key, raw_role_weights in mapping.items():
        role_key = str(raw_role_key)
        if role_key not in weights:
            raise ValueError(f"unknown {config_key} role: {raw_role_key}")
        role_mapping = _require_mapping(
            raw_role_weights,
            config_key=f"{config_key}.{role_key}",
        )
        _merge_simulation_role_weight_mapping(
            weights[role_key],
            role_mapping,
            config_key=f"{config_key}.{role_key}",
        )
    return weights


def _merge_simulation_role_weight_mapping(
    defaults: dict[str, Any],
    overrides: Mapping[str, Any],
    *,
    config_key: str,
) -> None:
    for raw_weight_key, raw_weight in overrides.items():
        weight_key = str(raw_weight_key)
        if weight_key not in defaults:
            raise ValueError(f"unknown {config_key} key: {raw_weight_key}")
        default_value = defaults[weight_key]
        if isinstance(default_value, Mapping):
            nested_mapping = _require_mapping(
                raw_weight,
                config_key=f"{config_key}.{weight_key}",
            )
            nested_defaults = dict(default_value)
            _merge_simulation_role_weight_mapping(
                nested_defaults,
                nested_mapping,
                config_key=f"{config_key}.{weight_key}",
            )
            defaults[weight_key] = nested_defaults
            continue
        minimum = None if float(default_value) < 0.0 else 0.0
        defaults[weight_key] = _float(
            raw_weight,
            config_key=f"{config_key}.{weight_key}",
            minimum=minimum,
        )


def _weight_mapping(
    value: Any,
    *,
    config_key: str,
    default: Mapping[str, float] | None = None,
) -> dict[str, float] | None:
    if value is None:
        return dict(default) if default is not None else None
    mapping = _require_mapping(value, config_key=config_key)
    return {
        _string(key, config_key=f"{config_key} key"): _float(
            raw_weight,
            config_key=f"{config_key}.{key}",
            minimum=0.0,
        )
        for key, raw_weight in mapping.items()
    }


def _target_spec(
    value: Any,
    *,
    config_key: str,
    default: WeaponAnalysisTargetSpec | None = None,
    require_id: bool = False,
) -> WeaponAnalysisTargetSpec:
    if value is None:
        if default is None:
            raise ValueError(f"{config_key} is required")
        return default
    mapping = _require_mapping(value, config_key=config_key)
    stat_block = _stat_block(
        mapping.get("stat_block"),
        config_key=f"{config_key}.stat_block",
    )
    unit = _optional_string(mapping.get("unit"), config_key=f"{config_key}.unit")
    if unit is None and stat_block is None:
        raise ValueError(f"{config_key} must include either unit or stat_block")
    target_id = _optional_string(
        mapping.get("id", default.id if default else None),
        config_key=f"{config_key}.id",
    )
    if require_id and target_id is None:
        raise ValueError(f"{config_key}.id is required")
    return WeaponAnalysisTargetSpec(
        label=_string(mapping.get("label"), config_key=f"{config_key}.label"),
        unit=unit,
        option=_optional_string(mapping.get("option"), config_key=f"{config_key}.option"),
        weapon=_optional_string(mapping.get("weapon"), config_key=f"{config_key}.weapon"),
        sectorial=_optional_string(mapping.get("sectorial"), config_key=f"{config_key}.sectorial"),
        stat_block=stat_block,
        weight=_float(
            mapping.get("weight", default.weight if default else 1.0),
            config_key=f"{config_key}.weight",
            minimum=0.0001,
        ),
        id=target_id,
    )


def _target_specs(
    value: Any,
    *,
    config_key: str,
    default: Sequence[WeaponAnalysisTargetSpec],
    require_ids: bool = False,
) -> tuple[WeaponAnalysisTargetSpec, ...]:
    if value is None:
        targets = tuple(default)
        if require_ids:
            _validate_target_ids(targets, config_key=config_key)
        return targets
    if not isinstance(value, list) or not value:
        raise ValueError(f"{config_key} must be a non-empty JSON array")
    targets = tuple(
        _target_spec(
            item,
            config_key=f"{config_key}[{index}]",
            require_id=require_ids,
        )
        for index, item in enumerate(value)
    )
    if require_ids:
        _validate_target_ids(targets, config_key=config_key)
    return targets


def _validate_target_ids(
    targets: Sequence[WeaponAnalysisTargetSpec],
    *,
    config_key: str,
) -> None:
    seen: set[str] = set()
    for index, target in enumerate(targets):
        if target.id is None:
            raise ValueError(f"{config_key}[{index}].id is required")
        normalized = _normalized_weapon_category_name(target.id)
        if normalized in seen:
            raise ValueError(f"duplicate {config_key}.id entry: {target.id!r}")
        seen.add(normalized)


def _stat_block(
    value: Any,
    *,
    config_key: str,
    default: WeaponStatBlockSpec | None = None,
) -> WeaponStatBlockSpec | None:
    if value is None:
        return default
    mapping = _require_mapping(value, config_key=config_key)
    return WeaponStatBlockSpec(
        label=_string(
            mapping.get("label", default.label if default else None),
            config_key=f"{config_key}.label",
        ),
        attacker_bs=_int(
            mapping.get("bs", mapping.get("attacker_bs", default.attacker_bs if default else 12)),
            config_key=f"{config_key}.bs",
        ),
        attacker_cc=_int(
            mapping.get("cc", mapping.get("attacker_cc", default.attacker_cc if default else 18)),
            config_key=f"{config_key}.cc",
        ),
        arm=_int(mapping.get("arm", default.arm if default else 0), config_key=f"{config_key}.arm"),
        bts=_int(mapping.get("bts", default.bts if default else 0), config_key=f"{config_key}.bts"),
        ph=_int(mapping.get("ph", default.ph if default else 10), config_key=f"{config_key}.ph"),
        wip=_int(mapping.get("wip", default.wip if default else 12), config_key=f"{config_key}.wip"),
        wounds=_int(
            mapping.get("wounds", mapping.get("w", default.wounds if default else 1)),
            config_key=f"{config_key}.wounds",
            minimum=1,
        ),
        unit_type=_string(
            mapping.get("type", mapping.get("unit_type", default.unit_type if default else "LI")),
            config_key=f"{config_key}.type",
        ),
        is_structure=_bool(
            mapping.get("is_structure", default.is_structure if default else False),
            config_key=f"{config_key}.is_structure",
        ),
        skills=_string_tuple(
            mapping.get("skills", mapping.get("traits")),
            config_key=f"{config_key}.skills",
            default=default.skills if default else (),
        ),
        equipment=_string_tuple(
            mapping.get("equipment"),
            config_key=f"{config_key}.equipment",
            default=default.equipment if default else (),
        ),
        can_fireteam=_bool(
            mapping.get("can_fireteam", default.can_fireteam if default else False),
            config_key=f"{config_key}.can_fireteam",
        ),
    )


def _weapon_category(
    value: Any,
    *,
    config_key: str,
    default: WeaponCategorySpec | None = None,
) -> WeaponCategorySpec:
    mapping = _require_mapping(value, config_key=config_key)
    key = _string(mapping.get("key", default.key if default else None), config_key=f"{config_key}.key")
    return WeaponCategorySpec(
        key=key,
        label=_string(
            mapping.get("label", default.label if default else key),
            config_key=f"{config_key}.label",
        ),
        name=_string_tuple(
            mapping.get("name"),
            config_key=f"{config_key}.name",
            default=default.name if default else (),
        ),
        match_direct_template=_bool(
            mapping.get("match_direct_template", default.match_direct_template if default else False),
            config_key=f"{config_key}.match_direct_template",
        ),
        match_impact_template=_bool(
            mapping.get("match_impact_template", default.match_impact_template if default else False),
            config_key=f"{config_key}.match_impact_template",
        ),
        stat_block=_stat_block(
            mapping.get("stat_block"),
            config_key=f"{config_key}.stat_block",
            default=default.stat_block if default else None,
        ),
        target_weight_multipliers=_weight_mapping(
            mapping.get("target_weight_multipliers", mapping.get("target_weights")),
            config_key=f"{config_key}.target_weight_multipliers",
            default=default.target_weight_multipliers if default else None,
        ),
        active_target_weight_multipliers=_weight_mapping(
            mapping.get(
                "active_target_weight_multipliers",
                mapping.get("active_target_weights"),
            ),
            config_key=f"{config_key}.active_target_weight_multipliers",
            default=default.active_target_weight_multipliers if default else None,
        ),
        aro_target_weight_multipliers=_weight_mapping(
            mapping.get("aro_target_weight_multipliers", mapping.get("aro_target_weights")),
            config_key=f"{config_key}.aro_target_weight_multipliers",
            default=default.aro_target_weight_multipliers if default else None,
        ),
    )


def _weapon_categories(
    value: Any,
    *,
    default: Sequence[WeaponCategorySpec],
) -> tuple[WeaponCategorySpec, ...]:
    if value is None:
        categories = tuple(default)
        _validate_weapon_category_names(categories)
        return categories
    if not isinstance(value, list) or not value:
        raise ValueError("weapon_categories must be a non-empty JSON array")
    categories = tuple(_weapon_category(item, config_key=f"weapon_categories[{index}]") for index, item in enumerate(value))
    _validate_weapon_category_names(categories)
    return categories


def _normalized_weapon_category_name(value: str) -> str:
    return " ".join(value.replace("\xa0", " ").casefold().split())


def _validate_weapon_category_names(categories: Sequence[WeaponCategorySpec]) -> None:
    seen: dict[str, str] = {}
    for category in categories:
        for raw_name in category.name:
            normalized = _normalized_weapon_category_name(raw_name)
            if normalized in seen:
                raise ValueError(f"duplicate weapon_categories.name entry: {raw_name!r} is already listed in {seen[normalized]}")
            seen[normalized] = category.key


def _run_config(
    value: Any,
    *,
    config_key: str,
    default: WeaponAnalysisRunConfig,
) -> WeaponAnalysisRunConfig:
    if value is None:
        return default
    mapping = _require_mapping(value, config_key=config_key)
    if "target_specs" in mapping:
        raise ValueError(f"{config_key}.target_specs is no longer supported; use top-level targets")
    if "main_spec" in mapping:
        raise ValueError(f"{config_key}.main_spec is no longer supported; use weapon_categories.stat_block")
    return WeaponAnalysisRunConfig(
        orders=_int(
            mapping.get("orders", default.orders),
            config_key=f"{config_key}.orders",
            minimum=1,
        ),
        max_bucket=_int(
            mapping.get("max_bucket", default.max_bucket),
            config_key=f"{config_key}.max_bucket",
            minimum=1,
        ),
        exact_combination_budget=_int(
            mapping.get("exact_combination_budget", default.exact_combination_budget),
            config_key=f"{config_key}.exact_combination_budget",
            minimum=1,
        ),
        partial_cover_probability=_probability(
            mapping.get(
                "partial_cover_probability",
                mapping.get("partial_cover_ratio", default.partial_cover_probability),
            ),
            config_key=f"{config_key}.partial_cover_probability",
        ),
        scoring_weights=_score_weights(
            mapping.get("scoring_weights"),
            defaults=default.scoring_weights,
            config_key=f"{config_key}.scoring_weights",
        ),
        use_category_stat_blocks=_bool(
            mapping.get("use_category_stat_blocks", default.use_category_stat_blocks),
            config_key=f"{config_key}.use_category_stat_blocks",
        ),
        write_raw_analysis=_bool(
            mapping.get("write_raw_analysis", default.write_raw_analysis),
            config_key=f"{config_key}.write_raw_analysis",
        ),
    )


def _simulation_run_config(
    value: Any,
    *,
    default: SimulationScoreRunConfig,
) -> SimulationScoreRunConfig:
    mapping = _require_mapping(value, config_key="simulation_scores") if value is not None else {}
    if "scoring_weights" in mapping:
        raise ValueError(
            "simulation_scores.scoring_weights is no longer supported; "
            "configure each combat role under simulation_scores.role_weights"
        )
    return SimulationScoreRunConfig(
        orders=_int(
            mapping.get("orders", default.orders),
            config_key="simulation_scores.orders",
            minimum=1,
        ),
        max_bucket=_int(
            mapping.get("max_bucket", default.max_bucket),
            config_key="simulation_scores.max_bucket",
            minimum=1,
        ),
        exact_combination_budget=_int(
            mapping.get("exact_combination_budget", default.exact_combination_budget),
            config_key="simulation_scores.exact_combination_budget",
            minimum=1,
        ),
        partial_cover_probability=_probability(
            mapping.get(
                "partial_cover_probability",
                mapping.get("partial_cover_ratio", default.partial_cover_probability),
            ),
            config_key="simulation_scores.partial_cover_probability",
        ),
        use_category_stat_blocks=_bool(
            mapping.get("use_category_stat_blocks", default.use_category_stat_blocks),
            config_key="simulation_scores.use_category_stat_blocks",
        ),
        role_weights=_simulation_role_weights(
            mapping.get("role_weights"),
            defaults=default.role_weights,
            config_key="simulation_scores.role_weights",
        ),
    )


def _combat_rules(value: Any, *, defaults: Mapping[str, float]) -> dict[str, float]:
    mapping = _require_mapping(value, config_key="combat_rules") if value is not None else {}
    unknown = sorted(set(mapping) - set(defaults))
    if unknown:
        raise ValueError(f"unknown combat_rules key: {unknown[0]}")
    resolved = {
        key: _probability(
            mapping.get(key, default),
            config_key=f"combat_rules.{key}",
        )
        for key, default in defaults.items()
    }
    for group in COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS:
        if sum(resolved[key] for key in group) > 1.0 + 1e-12:
            raise ValueError("combat_rules mutually exclusive probabilities must total at most 1: " + ", ".join(group))
    return resolved


def load_weapons_analysis_config_file(path: Path) -> WeaponsAnalysisConfig:
    if not path.exists():
        raise ValueError(f"scoring_weights_path file does not exist: {path}")
    with path.open("r", encoding="utf-8") as handle:
        payload: Any = json.load(handle)
    payload = _require_mapping(payload, config_key="scoring_weights_path")
    if "unit_weapon_band_scores" in payload:
        raise ValueError(
            "unit_weapon_band_scores is no longer supported; "
            "score-all-weapons and score-unit-weapon-bands both use all_weapon_scores"
        )
    defaults = default_weapons_analysis_config(path=path)
    all_weapon_scores = _run_config(
        payload.get("all_weapon_scores"),
        config_key="all_weapon_scores",
        default=defaults.all_weapon_scores,
    )
    simulation_scores_default = SimulationScoreRunConfig(
        orders=defaults.simulation_scores.orders,
        max_bucket=all_weapon_scores.max_bucket,
        exact_combination_budget=all_weapon_scores.exact_combination_budget,
        partial_cover_probability=all_weapon_scores.partial_cover_probability,
        use_category_stat_blocks=all_weapon_scores.use_category_stat_blocks,
        role_weights={role: dict(weights) for role, weights in defaults.simulation_scores.role_weights.items()},
    )
    return WeaponsAnalysisConfig(
        all_weapon_scores=all_weapon_scores,
        simulation_scores=_simulation_run_config(
            payload.get("simulation_scores"),
            default=simulation_scores_default,
        ),
        combat_rules=_combat_rules(
            payload.get("combat_rules"),
            defaults=defaults.combat_rules,
        ),
        targets=_target_specs(
            payload.get("targets"),
            config_key="targets",
            default=defaults.targets,
            require_ids=True,
        ),
        weapon_categories=_weapon_categories(
            payload.get("weapon_categories"),
            default=defaults.weapon_categories,
        ),
        weapon_scoring_weights=_score_weights(
            payload.get("weapon_scoring_weights"),
            defaults=defaults.weapon_scoring_weights,
            config_key="weapon_scoring_weights",
            allowed_prefixes=("trait:", "ammo:"),
        ),
        path=path,
    )
