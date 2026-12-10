from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import lru_cache, wraps
from itertools import combinations_with_replacement
from pathlib import Path
from typing import Any

from .config import (
    DEFAULT_FIRETEAM_CATEGORY_CAPS,
    DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
    DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    DEFAULT_FIRETEAM_QUALITY_WEIGHTS,
    DEFAULT_FIRETEAM_SCORE_WEIGHTS,
    FIRETEAM_SCORE_WEIGHT_ALIASES,
)
from .models import Target
from .parquet_io import write_parquet_atomic

FIRETEAM_SIZES: dict[str, tuple[int, int]] = {
    "DUO": (2, 2),
    "HARIS": (3, 3),
    "CORE": (3, 5),
}
UNLIMITED_FIRETEAM_LIMIT = 255
OPTIMAL_FIRETEAMS_FILENAME = "optimal_fireteams.parquet"
ADVANTAGE_COLUMNS: dict[str, str] = {
    "same_speed": "same speed",
    "bad_speed_mismatch": "bad speed mismatch",
    "ft_bonus_level_2": "FT Bonus Level 2",
    "resilient_ft_bonus_level_2": "resilient FT Bonus Level 2",
    "cheap_member": "cheap member",
    "four_plus_trooper_core": "4+ trooper Core",
    "attack_presence": "attack presence",
    "has_active_attack": "has_active_attack",
    "has_reactive_attack": "has_reactive_attack",
    "short_range": "short range",
    "medium_range": "medium range",
    "long_range": "long range",
    "cheap_support_active_attack": "cheap support active attack",
    "primary_active_piece": "primary active piece",
    "budget_active_piece": "budget active piece",
    "weak_active_piece": "weak active piece",
    "high_burst_active_piece": "high-burst active piece",
    "secondary_active_piece": "secondary active piece",
    "elite_active_piece": "elite active piece",
    "primary_aro_piece": "primary ARO piece",
    "budget_aro_piece": "budget ARO piece",
    "weak_aro_piece": "weak ARO piece",
    "midfield_assault_piece": "midfield assault piece",
    "primary_midfield_assault_piece": "primary midfield assault piece",
    "budget_midfield_assault_piece": "budget midfield assault piece",
    "weak_midfield_assault_piece": "weak midfield assault piece",
    "secondary_active_midfield_piece": "secondary active midfield piece",
    "short_range_assault_piece": "short range assault piece",
    "long_range_anchor": "long range anchor",
    "dual_range_threat": "dual range threat",
    "active_plus_aro_split_roles": "active plus ARO split roles",
    "active_and_reactive_same_piece": "active and reactive same piece",
    "doctor_paramedic_support": "doctor/paramedic support",
    "doctor_support_for_elite_vita": "doctor support for elite VITA",
    "engineer_gizmokit_support": "engineer/gizmokit support",
    "engineer_support_for_tag_or_rem": "engineer support for TAG/REM",
    "mission_utility_1_specialist": "mission utility: 1 specialist",
    "mission_utility_2_distinct_specialist_types": "mission utility: 2 distinct specialist types",
    "specialist_attacker": "specialist attacker",
    "support_specialist": "support specialist",
    "cheap_utility_specialist": "cheap utility specialist",
    "extra_specialists_cap": "extra specialists cap",
    "sensor": "sensor",
    "cheap_vision_control": "cheap vision control",
    "plan_command_shell": "plan: command shell",
    "command_piece": "command piece",
    "chain_of_command": "Chain of Command",
    "counterintelligence": "Counterintelligence",
    "ft_master_regularized_order": "FT Master regularized order",
    "cheap_regularized_order": "cheap regularized order",
    "order_bonus": "order bonus",
    "tinbot_bonus": "tinbot bonus",
    "vision_control": "vision control",
    "lt_duplicate": "LT duplicate",
    "all_superjump_climbing_plus": "all SuperJump/Climbing Plus",
    "deployable_defense": "deployable defense",
    "minelayer_or_mine_dispenser": "minelayer or mine dispenser",
    "aro_plus_deployable_defense": "ARO plus deployable defense",
    "cheap_dz_defense_shell": "cheap DZ defense shell",
    "number_two_or_link_resilience": "Number 2/link resilience",
    "tag_active_piece": "TAG active piece",
    "secondary_mixed_active_reactive": "secondary mixed active/reactive",
    "secondary_double_threat": "secondary double threat",
    "tag_support": "TAG support",
    "tag_plus_engineer": "TAG plus engineer",
    "tag_plus_real_engineer": "TAG plus real Engineer",
    "tag_plus_fast_remote": "TAG plus fast REM",
    "tag_plus_tacaware_specialist": "TAG plus TacAware/specialist",
    "tag_plus_elite_bodyguard": "TAG plus elite bodyguard",
    "pure_tag_duo": "pure TAG duo",
    "expensive_team_has_coherent_plan": "expensive team coherent plan",
    "hacker_present": "hacker present",
    "hacker_plus_pitcher_or_repeater": "hacker plus pitcher/repeater",
    "hacker_plus_firewall": "hacker plus firewall",
    "tinbot_protects_hi_or_hacker": "TinBot protects HI/hacker",
    "killer_hacker_attack_package": "killer hacker attack package",
    "repeater_remote_plus_hacker": "repeater REM plus hacker",
    "tinbot_protects_hacker": "TinBot protects hacker",
    "tinbot_protects_expensive_hi": "TinBot protects expensive HI",
    "tinbot_in_hacking_team": "TinBot in hacking team",
    "lt_plus_decoy": "LT plus Decoy",
    "lt_plus_coc": "LT plus Chain of Command",
    "lt_plus_nco": "LT plus NCO",
    "strategos_or_lt_plus_order": "Strategos/LT order",
    "cheap_command_shell": "cheap command shell",
    "smoke_or_eclipse_delivery": "smoke/eclipse delivery",
    "smoke_plus_msv_attack": "smoke plus MSV attack",
    "eclipse_plus_close_assault": "eclipse plus close assault",
    "discoball_plus_gunfighter": "discoball plus gunfighter",
    "vision_control_plus_midfield_attack": "vision control plus midfield attack",
    "aro_focused_disco_eclipse": "ARO-focused Disco/Eclipse",
    "long_range_aro_in_active_plan": "long-range ARO in active plan",
    "two_plus_super_expensive_units": "2+ super expensive units",
    "two_plus_60_point_tags": "2+ 60-point TAGs",
    "two_plus_70_point_tags": "2+ 70-point TAGs",
    "hundred_plus_total_points": "100+ total points",
    "redundant_vision_control": "redundant vision control",
    "redundant_hackers": "redundant hackers",
    "redundant_doctor_paramedic": "redundant doctor/paramedic",
    "redundant_engineer_gizmokit": "redundant engineer/gizmokit",
    "duplicate_premium_weapon": "duplicate premium weapon",
    "duplicate_premium_weapon_in_pure_tag_duo": "duplicate premium weapon in pure TAG Duo",
    "ft_master_non_target_member": "FT Master non-target member",
    "no_primary_plan": "no primary plan",
    "redundant_expensive_attackers_same_range": "redundant expensive attackers same range",
    "support_without_supported_target": "support without supported target",
    "slow_support_dragging_fast_team": "slow support dragging fast team",
    "role_package_tag_support": "role package: TAG support",
    "role_package_reactive_aro_anchor": "role package: reactive ARO anchor",
    "role_package_long_range_active_gunfighting": "role package: long range active gunfighting",
    "role_package_midfield_assault": "role package: midfield assault",
    "role_package_short_range_assault": "role package: short range assault",
    "role_package_specialist_attack_package": "role package: specialist attack package",
    "role_package_cheap_dz_defense": "role package: cheap DZ defense",
    "role_package_command_shell": "role package: command shell",
    "role_package_mixed_active_reactive_anchor": "role package: mixed active/reactive anchor",
    "role_package_double_threat_gunfighting": "role package: double threat gunfighting",
    "role_package_utility_delivery_package": "role package: utility delivery package",
    "role_package_budget_long_range_active_gunfighting": "role package: budget long range active gunfighting",
    "role_package_budget_reactive_aro_anchor": "role package: budget reactive ARO anchor",
    "role_package_budget_midfield_assault": "role package: budget midfield assault",
    "primary_anchor_plus_one_cheap_support": "primary anchor plus one cheap support",
    "primary_anchor_plus_two_cheap_supports": "primary anchor plus two cheap supports",
    "primary_anchor_plus_cheap_sensor_vision_specialist": "primary anchor plus cheap sensor/vision specialist",
    "primary_anchor_plus_cheap_paramedic_or_engineer": "primary anchor plus cheap paramedic/engineer",
    "primary_anchor_plus_cheap_minelayer_or_deployable": "primary anchor plus cheap minelayer/deployable",
    "strong_primary_anchor_plus_one_cheap_support": "strong primary anchor plus one cheap support",
    "strong_primary_anchor_plus_two_cheap_supports": "strong primary anchor plus two cheap supports",
    "strong_primary_anchor_plus_cheap_sensor_vision_specialist": "strong primary anchor plus cheap sensor/vision specialist",
    "strong_primary_anchor_plus_cheap_paramedic_or_engineer": "strong primary anchor plus cheap paramedic/engineer",
    "strong_primary_anchor_plus_cheap_minelayer_or_deployable": "strong primary anchor plus cheap minelayer/deployable",
    "budget_primary_anchor_plus_one_cheap_support": "budget primary anchor plus one cheap support",
    "budget_primary_anchor_plus_two_cheap_supports": "budget primary anchor plus two cheap supports",
    "budget_primary_anchor_plus_cheap_sensor_vision_specialist": "budget primary anchor plus cheap sensor/vision specialist",
    "budget_primary_anchor_plus_cheap_paramedic_or_engineer": "budget primary anchor plus cheap paramedic/engineer",
    "budget_primary_anchor_plus_cheap_minelayer_or_deployable": "budget primary anchor plus cheap minelayer/deployable",
    "aro_anchor_plus_one_cheap_defender": "ARO anchor plus one cheap defender",
    "aro_anchor_plus_two_cheap_defenders": "ARO anchor plus two cheap defenders",
    "aro_anchor_plus_minelayer": "ARO anchor plus minelayer",
    "aro_anchor_plus_sensor_or_decoy": "ARO anchor plus sensor/decoy",
    "strong_aro_anchor_plus_one_cheap_defender": "strong ARO anchor plus one cheap defender",
    "strong_aro_anchor_plus_two_cheap_defenders": "strong ARO anchor plus two cheap defenders",
    "strong_aro_anchor_plus_minelayer": "strong ARO anchor plus minelayer",
    "strong_aro_anchor_plus_sensor_or_decoy": "strong ARO anchor plus sensor/decoy",
    "budget_aro_anchor_plus_one_cheap_defender": "budget ARO anchor plus one cheap defender",
    "budget_aro_anchor_plus_two_cheap_defenders": "budget ARO anchor plus two cheap defenders",
    "budget_aro_anchor_plus_minelayer": "budget ARO anchor plus minelayer",
    "budget_aro_anchor_plus_sensor_or_decoy": "budget ARO anchor plus sensor/decoy",
    "midfield_anchor_plus_cheap_sensor_vision_specialist": "midfield anchor plus cheap sensor/vision specialist",
    "midfield_anchor_plus_cheap_hacker_or_repeater": "midfield anchor plus cheap hacker/repeater",
    "midfield_anchor_plus_cheap_paramedic_or_engineer": "midfield anchor plus cheap paramedic/engineer",
    "midfield_anchor_plus_deployable_support": "midfield anchor plus deployable support",
    "short_assault_plus_short_range_defense": "short assault plus short range defense",
    "midfield_assault_plus_short_range_defense": "midfield assault plus short range defense",
    "long_active_plus_short_or_mid_defense": "long active plus short/mid defense",
    "elite_vita_anchor_plus_doctor": "elite VITA anchor plus doctor",
    "elite_vita_anchor_plus_good_doctor": "elite VITA anchor plus good doctor",
    "elite_vita_anchor_plus_tacaware_doctor": "elite VITA anchor plus TacAware doctor",
    "tag_plus_cheap_sensor_specialist_fast_rem": "TAG plus cheap sensor specialist fast REM",
    "tag_plus_pathfinder_style_support": "TAG plus Pathfinder-style support",
    "tag_plus_cheap_repeater_specialist": "TAG plus cheap repeater specialist",
    "tag_plus_cheap_order_specialist": "TAG plus cheap order specialist",
    "ft_master_plus_bracket_target": "FT Master plus bracket target",
    "ft_master_plus_cheap_bracket_target": "FT Master plus cheap bracket target",
    "ft_master_plus_two_bracket_targets": "FT Master plus two bracket targets",
    "expensive_support_for_cheap_anchor": "expensive support for cheap anchor",
    "expensive_utility_for_cheap_anchor": "expensive utility for cheap anchor",
    "expensive_doctor_or_paramedic_for_nonelite_anchor": "expensive doctor/paramedic for non-elite anchor",
    "expensive_support_in_duo_without_elite_target": "expensive support in Duo without elite target",
    "expensive_support_member_over_22_without_target_35_plus": "expensive support member over 22 without 35+ target",
    "tag_plus_second_active_gunfighter": "TAG plus second active gunfighter",
    "tag_plus_non_tag_high_burst_attacker": "TAG plus non-TAG high-burst attacker",
    "tag_plus_fast_rem_active_gunfighter": "TAG plus fast REM active gunfighter",
    "tag_plus_competing_active_gunfighter": "TAG plus competing active gunfighter",
    "tag_plus_fast_active_rem_competitor": "TAG plus fast active REM competitor",
    "tag_plus_mimetism_rem_active_competitor": "TAG plus Mimetism REM active competitor",
    "tag_support_without_real_support": "TAG support without real support",
    "ft_master_without_bracket_target": "FT Master without bracket target",
    "ft_master_with_non_target_partner_only": "FT Master with non-target partner only",
    "command_piece_without_command_shell": "command piece without command shell",
    "dz_defense_from_long_range_weapon_only": "DZ defense from long-range weapon only",
    "weak_primary_active_anchor": "weak primary active anchor",
    "weak_primary_aro_anchor": "weak primary ARO anchor",
    "line_trooper_primary_active_anchor": "line trooper primary active anchor",
    "line_trooper_primary_aro_anchor": "line trooper primary ARO anchor",
    "missing_expected_ft_bonus_level_2": "missing expected FT Bonus Level 2",
    "missing_expected_ft_bonus_level_2_with_elite_anchor": "missing expected FT Bonus Level 2 with elite anchor",
    "missing_expected_ft_bonus_level_2_with_two_elite_anchors": "missing expected FT Bonus Level 2 with two elite anchors",
    "elite_non_bonus_pair": "elite non-bonus pair",
    "static_long_aro_plus_active_anchor": "static long ARO plus active anchor",
    "static_long_aro_plus_forward_active_conflict": "static long ARO plus forward active conflict",
    "static_aro_plus_mobile_order_piece": "static ARO plus mobile/order piece",
    "static_aro_plus_mobile_specialist": "static ARO plus mobile specialist",
    "short_assault_plus_static_long_aro": "short assault plus static long ARO",
    "long_range_aro_plus_mobile_specialist": "long-range ARO plus mobile specialist",
    "long_range_aro_plus_order_hungry_piece": "long-range ARO plus order-hungry piece",
    "mobile_specialist_with_static_aro_anchor": "mobile specialist with static ARO anchor",
    "weak_aro_anchor_plan_penalty": "weak ARO anchor plan penalty",
    "weak_active_anchor_plan_penalty": "weak active anchor plan penalty",
    "budget_aro_anchor_plan_penalty": "budget ARO anchor plan penalty",
    "budget_active_anchor_plan_penalty": "budget active anchor plan penalty",
    "static_aro_plus_midfield_assault_conflict": "static ARO plus midfield assault conflict",
    "static_aro_plus_forward_assault_duo": "static ARO plus forward assault Duo",
    "sniper_aro_plus_close_assault_without_shared_support": "sniper ARO plus close assault without shared support",
    "expensive_member_not_supporting_primary_plan": "expensive member not supporting primary plan",
    "command_piece_not_in_command_shell": "command piece not in command shell",
    "secondary_active_not_supporting_primary_plan": "secondary active not supporting primary plan",
    "extra_specialist_not_supporting_primary_plan": "extra specialist not supporting primary plan",
    "second_vision_control_same_type": "second vision control same type",
    "duplicate_same_vision_control_type": "duplicate same vision control type",
    "vision_control_without_active_or_specialist_plan": "vision control without active/specialist plan",
    "vision_control_in_static_aro_plan": "vision control in static ARO plan",
    "second_hacker_without_repeater_network_plan": "second hacker without repeater network plan",
    "hacker_in_fireteam_without_clear_payoff": "hacker in Fireteam without clear payoff",
    "hacker_without_good_gun_or_repeater_network": "hacker without good gun/repeater network",
    "hacker_only_gets_fireteam_sd": "hacker only gets Fireteam SD",
    "second_hacker_in_fireteam": "second hacker in Fireteam",
    "second_doctor_or_paramedic": "second doctor/paramedic",
    "second_engineer_or_gizmokit": "second engineer/gizmokit",
    "second_primary_active_same_range": "second primary active same range",
    "second_primary_aro_same_range": "second primary ARO same range",
    "expensive_support_without_target": "expensive support without target",
    "long_range_active_in_midfield_plan": "long-range active in midfield plan",
    "weak_long_range_active_in_midfield_plan": "weak long-range active in midfield plan",
    "nonelite_long_range_active_in_midfield_plan": "non-elite long-range active in midfield plan",
    "expensive_short_range_filler_in_aro_team": "expensive short-range filler in ARO team",
    "expensive_ft_bonus_only_member": "expensive FT Bonus-only member",
    "expensive_member_only_adds_short_range": "expensive member only adds short range",
    "long_range_aro_in_active_plan_without_defensive_role": "long-range ARO in active plan without defense",
    "active_piece_in_cheap_dz_defense_plan": "active piece in cheap DZ defense plan",
}
OPTIMAL_FIRETEAM_COLUMNS = [
    "Sectorial name",
    "fireteam table name",
    "fireteam type",
    "number of units in FT",
    "FT score",
    "FT Plan",
    "score_debug",
    "FT unit 1",
    "FT unit 2",
    "FT unit 3",
    "FT unit 4",
    "FT unit 5",
    *ADVANTAGE_COLUMNS.values(),
]
GOOD_FIRETEAM_ATTACK_SCORE = 6.0
GOOD_FIRETEAM_RANGE_SCORE = 6.0
FIRETEAM_ACTIVE_REACTIVE_BS_THRESHOLD = 12.0
FIRETEAM_RANGE_BS_THRESHOLD = 13.0
FIRETEAM_GRENADE_PH_THRESHOLD = 13.0
HIGH_VALUE_VITA_POINTS = 25
CHEAP_SUPPORT_POINTS = 15
ACTIVE_ATTACK_PIECE_POINTS = 25
FIRETEAM_SCORE_MEMBER_BASELINE = 2
FIRETEAM_SCORE_MEMBER_NORMALIZATION_EXPONENT = 0.35
SHORT_RANGE_BANDS = (8,)
MEDIUM_RANGE_BANDS = (16, 24)
LONG_RANGE_BANDS = (32, 40, 48, 96)
FIRETEAM_SCORE_CATEGORY_CAPS = dict(DEFAULT_FIRETEAM_CATEGORY_CAPS)
FIRETEAM_QUALITY_WEIGHTS = dict(DEFAULT_FIRETEAM_QUALITY_WEIGHTS)
FIRETEAM_SCORE_CATEGORIES = {
    "same_speed": "structure_score",
    "ft_bonus_level_2": "structure_score",
    "resilient_ft_bonus_level_2": "structure_score",
    "cheap_member": "structure_score",
    "cheap_regularized_order": "structure_score",
    "attack_presence": "attack_score",
    "has_active_attack": "attack_score",
    "has_reactive_attack": "attack_score",
    "cheap_support_active_attack": "attack_score",
    "primary_active_piece": "attack_score",
    "budget_active_piece": "attack_score",
    "weak_active_piece": "attack_score",
    "high_burst_active_piece": "attack_score",
    "secondary_active_piece": "attack_score",
    "elite_active_piece": "attack_score",
    "primary_aro_piece": "attack_score",
    "budget_aro_piece": "attack_score",
    "weak_aro_piece": "attack_score",
    "midfield_assault_piece": "attack_score",
    "primary_midfield_assault_piece": "attack_score",
    "budget_midfield_assault_piece": "attack_score",
    "weak_midfield_assault_piece": "attack_score",
    "secondary_active_midfield_piece": "attack_score",
    "short_range_assault_piece": "attack_score",
    "long_range_anchor": "attack_score",
    "dual_range_threat": "attack_score",
    "active_plus_aro_split_roles": "attack_score",
    "active_and_reactive_same_piece": "attack_score",
    "tag_active_piece": "attack_score",
    "secondary_mixed_active_reactive": "attack_score",
    "secondary_double_threat": "attack_score",
    "short_range": "range_score",
    "medium_range": "range_score",
    "long_range": "range_score",
    "doctor_paramedic_support": "support_score",
    "doctor_support_for_elite_vita": "support_score",
    "engineer_gizmokit_support": "support_score",
    "engineer_support_for_tag_or_rem": "support_score",
    "tag_support": "support_score",
    "tag_plus_engineer": "support_score",
    "tag_plus_real_engineer": "efficiency_score",
    "tag_plus_fast_remote": "direct_synergy_score",
    "tag_plus_tacaware_specialist": "support_score",
    "tag_plus_elite_bodyguard": "direct_synergy_score",
    "pure_tag_duo": "support_score",
    "mission_utility_1_specialist": "mission_utility_score",
    "mission_utility_2_distinct_specialist_types": "mission_utility_score",
    "specialist_attacker": "mission_utility_score",
    "support_specialist": "mission_utility_score",
    "cheap_utility_specialist": "mission_utility_score",
    "extra_specialists_cap": "mission_utility_score",
    "sensor": "mission_utility_score",
    "hacker_present": "mission_utility_score",
    "hacker_plus_pitcher_or_repeater": "mission_utility_score",
    "hacker_plus_firewall": "mission_utility_score",
    "killer_hacker_attack_package": "mission_utility_score",
    "repeater_remote_plus_hacker": "mission_utility_score",
    "order_bonus": "command_score",
    "plan_command_shell": "command_score",
    "command_piece": "command_score",
    "chain_of_command": "command_score",
    "counterintelligence": "command_score",
    "ft_master_regularized_order": "command_score",
    "lt_duplicate": "command_score",
    "lt_plus_decoy": "command_score",
    "lt_plus_coc": "command_score",
    "lt_plus_nco": "command_score",
    "strategos_or_lt_plus_order": "command_score",
    "cheap_command_shell": "command_score",
    "deployable_defense": "defense_score",
    "minelayer_or_mine_dispenser": "defense_score",
    "aro_plus_deployable_defense": "defense_score",
    "cheap_dz_defense_shell": "defense_score",
    "number_two_or_link_resilience": "defense_score",
    "tinbot_bonus": "defense_score",
    "tinbot_protects_hi_or_hacker": "defense_score",
    "tinbot_protects_hacker": "defense_score",
    "tinbot_protects_expensive_hi": "defense_score",
    "tinbot_in_hacking_team": "defense_score",
    "vision_control": "movement_support_score",
    "cheap_vision_control": "movement_support_score",
    "smoke_or_eclipse_delivery": "movement_support_score",
    "smoke_plus_msv_attack": "movement_support_score",
    "eclipse_plus_close_assault": "movement_support_score",
    "discoball_plus_gunfighter": "movement_support_score",
    "vision_control_plus_midfield_attack": "movement_support_score",
    "all_superjump_climbing_plus": "movement_support_score",
    "role_package_tag_support": "role_package_score",
    "role_package_reactive_aro_anchor": "role_package_score",
    "role_package_long_range_active_gunfighting": "role_package_score",
    "role_package_midfield_assault": "role_package_score",
    "role_package_short_range_assault": "role_package_score",
    "role_package_specialist_attack_package": "role_package_score",
    "role_package_cheap_dz_defense": "role_package_score",
    "role_package_command_shell": "role_package_score",
    "role_package_mixed_active_reactive_anchor": "role_package_score",
    "role_package_double_threat_gunfighting": "role_package_score",
    "role_package_utility_delivery_package": "role_package_score",
    "role_package_budget_long_range_active_gunfighting": "role_package_score",
    "role_package_budget_reactive_aro_anchor": "role_package_score",
    "role_package_budget_midfield_assault": "role_package_score",
    "primary_active_plus_cheap_specialist": "direct_synergy_score",
    "primary_active_plus_sensor": "direct_synergy_score",
    "primary_active_plus_vision_control": "direct_synergy_score",
    "primary_active_plus_deployable_defense": "direct_synergy_score",
    "primary_active_plus_doctor_if_vita_25_plus": "direct_synergy_score",
    "primary_active_plus_repair_if_str_tag_rem": "direct_synergy_score",
    "primary_active_plus_order_bonus": "direct_synergy_score",
    "aro_piece_plus_minelayer": "direct_synergy_score",
    "aro_piece_plus_deployable_defense": "direct_synergy_score",
    "aro_piece_plus_doctor_if_vita_25_plus": "direct_synergy_score",
    "aro_piece_plus_number_two": "direct_synergy_score",
    "aro_piece_plus_cheap_filler": "direct_synergy_score",
    "midfield_attacker_plus_vision_control": "direct_synergy_score",
    "midfield_attacker_plus_sensor": "direct_synergy_score",
    "midfield_attacker_plus_specialist": "direct_synergy_score",
    "midfield_attacker_plus_deployable_defense": "direct_synergy_score",
    "midfield_attacker_plus_hacker_repeater": "direct_synergy_score",
    "command_piece_plus_decoy": "direct_synergy_score",
    "command_piece_plus_coc_or_lt_pairing": "direct_synergy_score",
    "command_piece_plus_cheap_defense": "direct_synergy_score",
    "command_piece_plus_cheap_regularized_order": "direct_synergy_score",
    "command_piece_plus_minelayer": "direct_synergy_score",
    "command_piece_plus_hacker": "direct_synergy_score",
    "tag_plus_repeater_or_hacker": "direct_synergy_score",
    "tag_plus_elite_close_support": "efficiency_score",
    "tag_plus_specialist_order_support": "efficiency_score",
    "primary_anchor_plus_one_cheap_support": "efficiency_score",
    "primary_anchor_plus_two_cheap_supports": "efficiency_score",
    "primary_anchor_plus_cheap_sensor_vision_specialist": "efficiency_score",
    "primary_anchor_plus_cheap_paramedic_or_engineer": "efficiency_score",
    "primary_anchor_plus_cheap_minelayer_or_deployable": "efficiency_score",
    "strong_primary_anchor_plus_one_cheap_support": "efficiency_score",
    "strong_primary_anchor_plus_two_cheap_supports": "efficiency_score",
    "strong_primary_anchor_plus_cheap_sensor_vision_specialist": "efficiency_score",
    "strong_primary_anchor_plus_cheap_paramedic_or_engineer": "efficiency_score",
    "strong_primary_anchor_plus_cheap_minelayer_or_deployable": "efficiency_score",
    "budget_primary_anchor_plus_one_cheap_support": "efficiency_score",
    "budget_primary_anchor_plus_two_cheap_supports": "efficiency_score",
    "budget_primary_anchor_plus_cheap_sensor_vision_specialist": "efficiency_score",
    "budget_primary_anchor_plus_cheap_paramedic_or_engineer": "efficiency_score",
    "budget_primary_anchor_plus_cheap_minelayer_or_deployable": "efficiency_score",
    "aro_anchor_plus_one_cheap_defender": "efficiency_score",
    "aro_anchor_plus_two_cheap_defenders": "efficiency_score",
    "aro_anchor_plus_minelayer": "efficiency_score",
    "aro_anchor_plus_sensor_or_decoy": "efficiency_score",
    "strong_aro_anchor_plus_one_cheap_defender": "efficiency_score",
    "strong_aro_anchor_plus_two_cheap_defenders": "efficiency_score",
    "strong_aro_anchor_plus_minelayer": "efficiency_score",
    "strong_aro_anchor_plus_sensor_or_decoy": "efficiency_score",
    "budget_aro_anchor_plus_one_cheap_defender": "efficiency_score",
    "budget_aro_anchor_plus_two_cheap_defenders": "efficiency_score",
    "budget_aro_anchor_plus_minelayer": "efficiency_score",
    "budget_aro_anchor_plus_sensor_or_decoy": "efficiency_score",
    "midfield_anchor_plus_cheap_sensor_vision_specialist": "efficiency_score",
    "midfield_anchor_plus_cheap_hacker_or_repeater": "efficiency_score",
    "midfield_anchor_plus_cheap_paramedic_or_engineer": "efficiency_score",
    "midfield_anchor_plus_deployable_support": "efficiency_score",
    "elite_vita_anchor_plus_doctor": "efficiency_score",
    "elite_vita_anchor_plus_good_doctor": "efficiency_score",
    "elite_vita_anchor_plus_tacaware_doctor": "efficiency_score",
    "short_assault_plus_short_range_defense": "efficiency_score",
    "midfield_assault_plus_short_range_defense": "efficiency_score",
    "long_active_plus_short_or_mid_defense": "efficiency_score",
    "tag_plus_cheap_sensor_specialist_fast_rem": "efficiency_score",
    "tag_plus_pathfinder_style_support": "efficiency_score",
    "tag_plus_cheap_repeater_specialist": "efficiency_score",
    "tag_plus_cheap_order_specialist": "efficiency_score",
    "ft_master_plus_bracket_target": "efficiency_score",
    "ft_master_plus_cheap_bracket_target": "efficiency_score",
    "ft_master_plus_two_bracket_targets": "efficiency_score",
}
FIRETEAM_EXPENSIVE_PENALTY_KEYS = ("hundred_plus_total_points", "two_plus_super_expensive_units")
FIRETEAM_PENALTY_REDUCER_KEYS = {"expensive_team_has_coherent_plan"}
PLAN_PRIORITY = (
    "tag_support",
    "reactive_aro_anchor",
    "long_range_active_gunfighting",
    "command_shell",
    "midfield_assault",
    "short_range_assault",
    "specialist_attack_package",
    "budget_long_range_active_gunfighting",
    "budget_reactive_aro_anchor",
    "budget_midfield_assault",
    "cheap_dz_defense",
    "mixed_active_reactive_anchor",
    "double_threat_gunfighting",
    "utility_delivery_package",
)
HIGH_BURST_ACTIVE_WEAPON_TERMS = (
    "heavy machine gun",
    "multi heavy machine gun",
    "hmg",
    "spitfire",
    "red fury",
    "hrmc",
    "hyper rapid magnetic cannon",
    "portable autocannon",
)
ACTIVE_ONLY_REACTIVE_BLOCKER_WEAPON_TERMS = (
    "heavy machine gun",
    "multi heavy machine gun",
    "hmg",
    "spitfire",
    "red fury",
)
SECONDARY_ACTIVE_WEAPON_TERMS = (
    "marksman rifle",
    "sniper rifle",
    "plasma rifle",
)
PRIMARY_ACTIVE_WEAPON_TERMS = (
    *HIGH_BURST_ACTIVE_WEAPON_TERMS,
)
MID_RANGE_WEAPON_TERMS = (
    *PRIMARY_ACTIVE_WEAPON_TERMS,
    *SECONDARY_ACTIVE_WEAPON_TERMS,
    "mk12",
    "multi rifle",
    "ap submachine gun",
    "ap smg",
    "feuerbach",
)
LONG_RANGE_WEAPON_TERMS = (
    "heavy machine gun",
    "multi heavy machine gun",
    "hmg",
    "feuerbach",
    "missile launcher",
    "heavy rocket launcher",
    "multi sniper rifle",
    "sniper rifle",
    "viral sniper rifle",
    "plasma sniper rifle",
    "panzerfaust",
    "portable autocannon",
    "autocannon",
    "hrmc",
    "hyper rapid magnetic cannon",
)
PRIMARY_ARO_WEAPON_TERMS = (
    "feuerbach",
    "missile launcher",
    "heavy rocket launcher",
    "multi sniper rifle",
    "sniper rifle",
    "viral sniper rifle",
    "plasma sniper rifle",
    "panzerfaust",
    "portable autocannon",
    "autocannon",
)
BS_ATTACK_PLUS_ONE_SD_ARO_WEAPON_TERMS = (
    "feuerbach",
    "missile launcher",
    "heavy rocket launcher",
    "sniper rifle",
    "portable autocannon",
)
PREMIUM_FIRETEAM_WEAPON_BASE_TERMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("hyper rapid magnetic cannon", ("hyper rapid magnetic cannon", "hrmc")),
    ("portable autocannon", ("portable autocannon", "autocannon")),
    ("heavy machine gun", ("heavy machine gun", "hmg")),
    ("heavy rocket launcher", ("heavy rocket launcher",)),
    ("multi sniper rifle", ("multi sniper rifle",)),
    ("plasma sniper rifle", ("plasma sniper rifle",)),
    ("viral sniper rifle", ("viral sniper rifle",)),
    ("missile launcher", ("missile launcher",)),
    ("sniper rifle", ("sniper rifle",)),
    ("marksman rifle", ("marksman rifle",)),
    ("plasma rifle", ("plasma rifle",)),
    ("spitfire", ("spitfire",)),
    ("red fury", ("red fury",)),
    ("feuerbach", ("feuerbach",)),
)
KNOWN_DISPOSABLE_FIRETEAM_WEAPON_TERMS = (
    "panzerfaust",
    "blitzen",
    "flammenspeer",
)
_ROW_TEXT_CACHE: dict[int, str] = {}
_FIRETEAM_PLAN_CANDIDATES_CACHE: dict[
    tuple[tuple[int, str], ...],
    tuple[dict[str, Any], ...],
] = {}
_FIRETEAM_CANDIDATE_VALUE_CACHE: dict[tuple[str, tuple[int, str]], Any] = {}
_FIRETEAM_SCORING_CACHE_ENABLED = False


@dataclass(frozen=True)
class FireteamMember:
    label: str
    unit_name: str | None = None
    unit_slug: str | None = None
    profile_name: str | None = None
    option_name: str | None = None
    unit_option_name: str | None = None
    sectorial_id: int | None = None
    unit_id: int | None = None
    profile_id: int | None = None
    option_id: int | None = None
    skills: tuple[str, ...] = field(default_factory=tuple)
    equipment: tuple[str, ...] = field(default_factory=tuple)
    weapons: tuple[str, ...] = field(default_factory=tuple)
    fireteam_keywords: tuple[str, ...] = field(default_factory=tuple)
    is_peripheral: bool = False
    is_controller: bool = False
    deploys_as_marker: bool = False
    has_infiltration: bool = False
    has_airborne_deployment: bool = False
    in_suppressive_fire: bool = False
    deploys_in_decoy_state: bool = False
    is_isolated: bool = False
    is_null_state: bool = False


@dataclass(frozen=True)
class FireteamUnitRule:
    name: str | None
    slug: str | None
    min_count: int = 0
    max_count: int | None = None
    comment: str | None = None
    required: bool = False
    wildcard: bool = False
    source_index: int = 0
    payload: Mapping[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class FireteamTable:
    name: str
    allowed_types: tuple[str, ...]
    rules: tuple[FireteamUnitRule, ...]
    obs: str | None = None
    is_wildcard: bool = False
    payload: Mapping[str, Any] = field(default_factory=dict)

    def supports(self, fireteam_type: str) -> bool:
        return _fireteam_type(fireteam_type) in self.allowed_types


@dataclass(frozen=True)
class SectorialFireteamChart:
    sectorial_id: int | None
    limits: Mapping[str, int | None]
    tables: tuple[FireteamTable, ...]
    wildcard_rules: tuple[FireteamUnitRule, ...] = ()
    desc: str | None = None

    def limit_for(self, fireteam_type: str) -> int | None:
        return self.limits.get(_fireteam_type(fireteam_type))

    def candidate_tables(
        self,
        fireteam_type: str,
        table_name: str | None = None,
    ) -> tuple[FireteamTable, ...]:
        kind = _fireteam_type(fireteam_type)
        if table_name is not None:
            wanted = _normalize_text(table_name)
            return tuple(
                table
                for table in self.tables
                if not table.is_wildcard and _normalize_text(table.name) == wanted and table.supports(kind)
            )
        return tuple(
            table for table in self.tables if not table.is_wildcard and table.supports(kind)
        )


@dataclass(frozen=True)
class FireteamMemberMatch:
    member: FireteamMember
    rule: FireteamUnitRule


@dataclass(frozen=True)
class FireteamBonusGroup:
    label: str
    member_count: int
    member_labels: tuple[str, ...]


@dataclass(frozen=True)
class BuiltFireteam:
    sectorial_id: int | None
    fireteam_type: str
    table_name: str
    members: tuple[FireteamMember, ...]
    member_matches: tuple[FireteamMemberMatch, ...]
    bonus_groups: tuple[FireteamBonusGroup, ...]
    fireteam_bonus_level: int

    @property
    def has_fireteam_bonus_level_2(self) -> bool:
        return self.fireteam_bonus_level >= 2


@dataclass(frozen=True)
class FireteamBuildResult:
    ok: bool
    fireteam: BuiltFireteam | None = None
    errors: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class FireteamCandidate:
    row: Mapping[str, Any]
    member: FireteamMember
    unit_key: str
    display_name: str
    ava: int
    individual_score: float
    match_names: tuple[str, ...] = field(default_factory=tuple)
    match_slug: str | None = None
    fto_text: str = ""


@dataclass(frozen=True)
class FireteamScoreBreakdown:
    category_totals: Mapping[str, float]
    category_caps: Mapping[str, Mapping[str, float | bool]]
    post_cap_positive_score: float
    size_normalization_factor: float
    normalized_positive_score: float
    negative_contributions: Mapping[str, float]
    penalty_reducers: Mapping[str, float]
    final_score: float


@dataclass(frozen=True)
class ScoredFireteam:
    fireteam: BuiltFireteam
    candidates: tuple[FireteamCandidate, ...]
    score: float
    advantages: Mapping[str, bool | float]
    score_breakdown: FireteamScoreBreakdown


@dataclass(frozen=True)
class FireteamRecommendationOutputSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    errors: tuple[str, ...] = ()


def _clear_fireteam_scoring_caches() -> None:
    _ROW_TEXT_CACHE.clear()
    _FIRETEAM_PLAN_CANDIDATES_CACHE.clear()
    _FIRETEAM_CANDIDATE_VALUE_CACHE.clear()


def _candidate_cache_key(candidate: FireteamCandidate) -> tuple[int, str]:
    return (id(candidate.row), _candidate_instance_key(candidate))


def _candidate_roster_cache_key(
    candidates: Sequence[FireteamCandidate],
) -> tuple[tuple[int, str], ...]:
    return tuple(_candidate_cache_key(candidate) for candidate in candidates)


def _cached_candidate_value(name: str, candidate: FireteamCandidate, factory: Callable[[], Any]) -> Any:
    if not _FIRETEAM_SCORING_CACHE_ENABLED:
        return factory()
    cache_key = (name, _candidate_cache_key(candidate))
    if cache_key not in _FIRETEAM_CANDIDATE_VALUE_CACHE:
        _FIRETEAM_CANDIDATE_VALUE_CACHE[cache_key] = factory()
    return _FIRETEAM_CANDIDATE_VALUE_CACHE[cache_key]


def _cached_candidate_function(name: str, function: Callable[[FireteamCandidate], Any]):
    @wraps(function)
    def wrapped(candidate: FireteamCandidate):
        return _cached_candidate_value(name, candidate, lambda: function(candidate))

    return wrapped


def fireteam_member_from_profile_row(row: Mapping[str, Any], *, label: str | None = None) -> FireteamMember:
    skills = tuple(_json_string_items(row.get("skill_names_json")))
    equipment = tuple(_json_string_items(row.get("equipment_names_json")))
    weapons = tuple(_json_string_items(row.get("weapon_names_json")))
    peripherals = _json_items(row.get("peripherals_json"))
    parent_unit = _json_items(row.get("parent_unit"))
    text = _member_search_text(
        FireteamMember(
            label="",
            unit_name=_optional_text(row.get("isc") or row.get("unit_name")),
            profile_name=_optional_text(row.get("profile_name")),
            option_name=_optional_text(row.get("option_name")),
            unit_option_name=_optional_text(row.get("unit_option_name")),
            skills=skills,
            equipment=equipment,
            weapons=weapons,
        )
    )

    display_label = label or _optional_text(row.get("unit_option_name")) or _optional_text(row.get("option_name"))
    display_label = display_label or _optional_text(row.get("profile_name")) or "Unknown"
    return FireteamMember(
        label=display_label,
        unit_name=_optional_text(row.get("isc") or row.get("unit_name")),
        unit_slug=_optional_text(row.get("unit_slug") or row.get("slug")),
        profile_name=_optional_text(row.get("profile_name")),
        option_name=_optional_text(row.get("option_name")),
        unit_option_name=_optional_text(row.get("unit_option_name")),
        sectorial_id=_to_int(row.get("sectorial_id") or row.get("target_id")),
        unit_id=_to_int(row.get("unit_id")),
        profile_id=_to_int(row.get("profile_id")),
        option_id=_to_int(row.get("option_id")),
        skills=skills,
        equipment=equipment,
        weapons=weapons,
        fireteam_keywords=tuple(_json_string_items(row.get("fireteam_keywords_json"))),
        is_peripheral=_truthy(row.get("is_peripheral")) or _nonempty_parent_unit(parent_unit),
        is_controller=_truthy(row.get("is_controller")) or _has_fireteam_blocking_peripheral(peripherals),
        deploys_as_marker=_truthy(row.get("deploys_as_marker") or row.get("is_marker") or row.get("marker_state")),
        has_infiltration=_truthy(row.get("has_infiltration")) or "infiltration" in text,
        has_airborne_deployment=_truthy(row.get("has_airborne_deployment"))
        or any(term in text for term in ("airborne deployment", "combat jump", "parachutist", "drop troop")),
        in_suppressive_fire=_truthy(row.get("in_suppressive_fire") or row.get("suppressive_fire")),
        deploys_in_decoy_state=_truthy(row.get("deploys_in_decoy_state") or row.get("decoy_state"))
        or "decoy" in text,
        is_isolated=_truthy(row.get("is_isolated") or row.get("isolated_state")),
        is_null_state=_truthy(row.get("is_null_state") or row.get("null_state")),
    )


def parse_sectorial_fireteam_chart(
    payload: Mapping[str, Any],
    *,
    sectorial_id: int | None = None,
) -> SectorialFireteamChart:
    chart = _as_mapping(payload.get("fireteamChart")) if "fireteamChart" in payload else _as_mapping(payload)
    raw_spec = _as_mapping(chart.get("spec"))
    limits = {
        kind: _parse_fireteam_limit(_first_present(raw_spec, kind, kind.lower(), kind.title()))
        for kind in FIRETEAM_SIZES
        if _first_present(raw_spec, kind, kind.lower(), kind.title()) is not None
    }

    tables: list[FireteamTable] = []
    wildcard_rules: list[FireteamUnitRule] = []
    for table_index, raw_table in enumerate(_as_list(chart.get("teams")), start=1):
        table_map = _as_mapping(raw_table)
        if not table_map or _is_reinforcement_table(table_map):
            continue
        name = str(table_map.get("name") or table_map.get("label") or f"Fireteam {table_index}")
        allowed_types = tuple(
            kind for value in _as_list(table_map.get("type")) if (kind := _valid_fireteam_type(value)) is not None
        )
        is_wildcard = _is_wildcard_table(table_map, allowed_types)
        rules = tuple(
            _unit_rule_from_chart_unit(
                raw_unit,
                source_index=unit_index,
                wildcard=is_wildcard,
            )
            for unit_index, raw_unit in enumerate(_as_list(table_map.get("units")), start=1)
            if _as_mapping(raw_unit)
        )
        table = FireteamTable(
            name=name,
            allowed_types=allowed_types,
            rules=rules,
            obs=_optional_text(table_map.get("obs")),
            is_wildcard=is_wildcard,
            payload=table_map,
        )
        tables.append(table)
        if is_wildcard:
            wildcard_rules.extend(rules)

    return SectorialFireteamChart(
        sectorial_id=sectorial_id,
        limits=limits,
        tables=tuple(tables),
        wildcard_rules=tuple(wildcard_rules),
        desc=_optional_text(chart.get("desc")),
    )


def build_fireteam(
    chart: SectorialFireteamChart | Mapping[str, Any],
    *,
    fireteam_type: str,
    members: Sequence[FireteamMember | Mapping[str, Any]],
    table_name: str | None = None,
    existing_fireteams: Sequence[BuiltFireteam | Mapping[str, Any]] = (),
    sectorial_id: int | None = None,
) -> FireteamBuildResult:
    try:
        kind = _fireteam_type(fireteam_type)
    except ValueError as exc:
        return FireteamBuildResult(ok=False, errors=(str(exc),))

    parsed_chart = (
        chart
        if isinstance(chart, SectorialFireteamChart)
        else parse_sectorial_fireteam_chart(chart, sectorial_id=sectorial_id)
    )
    member_list = tuple(_coerce_member(member) for member in members)

    errors = list(_basic_roster_errors(parsed_chart, kind, member_list, existing_fireteams))
    if errors:
        return FireteamBuildResult(ok=False, errors=tuple(errors))

    candidates = parsed_chart.candidate_tables(kind, table_name=table_name)
    if not candidates:
        if table_name is None:
            errors.append(f"no fireteam table allows {kind}")
        else:
            errors.append(f"fireteam table {table_name!r} does not allow {kind} or was not found")
        return FireteamBuildResult(ok=False, errors=tuple(errors))

    attempted_errors: list[str] = []
    for table in candidates:
        result = _build_fireteam_for_table(parsed_chart, table, kind, member_list)
        if result.ok:
            return result
        attempted_errors.extend(result.errors)

    return FireteamBuildResult(ok=False, errors=tuple(dict.fromkeys(attempted_errors)))


def validate_fireteam(
    chart: SectorialFireteamChart | Mapping[str, Any],
    *,
    fireteam_type: str,
    members: Sequence[FireteamMember | Mapping[str, Any]],
    table_name: str | None = None,
    existing_fireteams: Sequence[BuiltFireteam | Mapping[str, Any]] = (),
    sectorial_id: int | None = None,
) -> FireteamBuildResult:
    return build_fireteam(
        chart,
        fireteam_type=fireteam_type,
        members=members,
        table_name=table_name,
        existing_fireteams=existing_fireteams,
        sectorial_id=sectorial_id,
    )


def resolve_fireteam_score_weights(weights: Mapping[str, float] | None = None) -> dict[str, float]:
    resolved = dict(DEFAULT_FIRETEAM_SCORE_WEIGHTS)
    if weights is None:
        return resolved
    canonical_weights = {FIRETEAM_SCORE_WEIGHT_ALIASES.get(str(key), str(key)): value for key, value in weights.items()}
    unknown = set(canonical_weights) - set(resolved)
    if unknown:
        key_list = ", ".join(sorted(unknown))
        raise ValueError(f"unknown fireteam_score_weights key(s): {key_list}")
    for key, value in canonical_weights.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"fireteam_score_weights.{key} must be a number")
        resolved[key] = float(value)
    return resolved


def resolve_fireteam_category_caps(caps: Mapping[str, float] | None = None) -> dict[str, float]:
    resolved = dict(DEFAULT_FIRETEAM_CATEGORY_CAPS)
    if caps is None:
        return resolved
    unknown = {str(key) for key in caps} - set(resolved)
    if unknown:
        key_list = ", ".join(sorted(unknown))
        raise ValueError(f"unknown fireteam_category_caps key(s): {key_list}")
    for key, value in caps.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"fireteam_category_caps.{key} must be a number")
        resolved[str(key)] = float(value)
    return resolved


def resolve_fireteam_quality_weights(
    weights: Mapping[str, float] | None = None,
) -> dict[str, float]:
    resolved = dict(DEFAULT_FIRETEAM_QUALITY_WEIGHTS)
    if weights is None:
        return resolved
    unknown = {str(key) for key in weights} - set(resolved)
    if unknown:
        key_list = ", ".join(sorted(unknown))
        raise ValueError(f"unknown fireteam_quality_weights key(s): {key_list}")
    for key, value in weights.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"fireteam_quality_weights.{key} must be a number")
        resolved[str(key)] = float(value)
    return resolved


def _quality_weight(key: str) -> float:
    return float(FIRETEAM_QUALITY_WEIGHTS[key])


def build_optimal_fireteams(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    unit_profiles,
    fireteam_score_weights: Mapping[str, float] | None = None,
    fireteam_category_caps: Mapping[str, float] | None = None,
    fireteam_quality_weights: Mapping[str, float] | None = None,
    max_results_per_table_type: int = DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    max_candidates_per_rule: int = DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    max_candidate_pool: int = DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    max_combinations_per_table_type: int = DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
    use_scoring_cache: bool = True,
) -> list[dict[str, Any]]:
    global FIRETEAM_QUALITY_WEIGHTS, _FIRETEAM_SCORING_CACHE_ENABLED
    previous_cache_enabled = _FIRETEAM_SCORING_CACHE_ENABLED
    _FIRETEAM_SCORING_CACHE_ENABLED = use_scoring_cache
    _clear_fireteam_scoring_caches()
    try:
        weights = resolve_fireteam_score_weights(fireteam_score_weights)
        category_caps = resolve_fireteam_category_caps(fireteam_category_caps)
        FIRETEAM_QUALITY_WEIGHTS = resolve_fireteam_quality_weights(fireteam_quality_weights)
        rows_by_sectorial = _profile_rows_by_sectorial(unit_profiles)
        records: list[dict[str, Any]] = []
        core_haris_table_keys: set[tuple[str, str]] = set()

        for target in targets:
            payload = unit_payloads.get(target.id)
            if payload is None:
                continue
            sectorial_name = _sectorial_display_name(metadata, target)
            source_rows = rows_by_sectorial.get(_normalize_text(sectorial_name), [])
            if not source_rows:
                continue
            candidates = _fireteam_candidates_from_rows(source_rows)
            if not candidates:
                continue
            chart = parse_sectorial_fireteam_chart(payload, sectorial_id=target.id)
            covered_rule_keys: set[tuple[str, ...]] = set()
            for table in chart.tables:
                if table.is_wildcard:
                    continue
                if {"CORE", "HARIS"}.issubset(set(table.allowed_types)):
                    core_haris_table_keys.add(_fireteam_table_output_key(sectorial_name, table.name))
                for fireteam_type in table.allowed_types:
                    scored = _score_table_fireteams(
                        chart=chart,
                        table=table,
                        fireteam_type=fireteam_type,
                        candidates=candidates,
                        weights=weights,
                        category_caps=category_caps,
                        max_results=max_results_per_table_type,
                        max_candidates_per_rule=max_candidates_per_rule,
                        max_candidate_pool=max_candidate_pool,
                        max_combinations=max_combinations_per_table_type,
                        covered_rule_keys=covered_rule_keys,
                    )
                    records.extend(
                        _scored_fireteam_record(sectorial_name, table.name, item)
                        for item in scored
                    )

        records = _merge_three_member_core_haris_records(records, core_haris_table_keys)
        records.sort(
            key=lambda record: (
                str(record["Sectorial name"]).casefold(),
                str(record["fireteam table name"]).casefold(),
                str(record["fireteam type"]).casefold(),
                -float(record["FT score"] or 0.0),
                str(record["FT unit 1"]).casefold(),
            )
        )
        return records
    finally:
        _clear_fireteam_scoring_caches()
        _FIRETEAM_SCORING_CACHE_ENABLED = previous_cache_enabled


def _merge_three_member_core_haris_records(
    records: Sequence[dict[str, Any]],
    core_haris_table_keys: set[tuple[str, str]],
) -> list[dict[str, Any]]:
    if not core_haris_table_keys:
        return list(records)

    merged: dict[tuple[str, str, tuple[str, ...]], dict[str, Any]] = {}
    passthrough: list[dict[str, Any]] = []
    for record in records:
        fireteam_type = _normalize_text(record.get("fireteam type"))
        table_key = _fireteam_table_output_key(record.get("Sectorial name"), record.get("fireteam table name"))
        if (
            table_key not in core_haris_table_keys
            or fireteam_type not in {"core", "haris", "core haris"}
            or _to_int(record.get("number of units in FT")) != 3
        ):
            passthrough.append(record)
            continue

        merge_key = _three_member_core_haris_record_key(record)
        existing = merged.get(merge_key)
        if existing is None:
            combined = dict(record)
            combined["fireteam type"] = "core/haris"
            merged[merge_key] = combined
            continue

        if float(record.get("FT score") or 0.0) > float(existing.get("FT score") or 0.0):
            replacement = dict(record)
            replacement["fireteam type"] = "core/haris"
            for column in ADVANTAGE_COLUMNS.values():
                replacement[column] = bool(replacement.get(column)) or bool(existing.get(column))
            merged[merge_key] = replacement
            continue

        for column in ADVANTAGE_COLUMNS.values():
            existing[column] = bool(existing.get(column)) or bool(record.get(column))

    return passthrough + list(merged.values())


def _fireteam_table_output_key(sectorial_name: Any, table_name: Any) -> tuple[str, str]:
    return (_normalize_text(sectorial_name), _normalize_text(table_name))


def _three_member_core_haris_record_key(record: Mapping[str, Any]) -> tuple[str, str, tuple[str, ...]]:
    member_keys = tuple(
        sorted(
            key
            for index in range(1, 6)
            if (key := _fireteam_record_member_key(record.get(f"FT unit {index}")))
        )
    )
    return (
        _normalize_text(record.get("Sectorial name")),
        _normalize_text(record.get("fireteam table name")),
        member_keys,
    )


def _fireteam_record_member_key(value: Any) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    return _normalize_text(text.split(" - ", 1)[0])


def build_optimal_fireteams_to_output(
    *,
    metadata: Mapping[str, Any],
    unit_payloads: Mapping[int, Mapping[str, Any]],
    targets: Sequence[Target],
    unit_profiles,
    output_dir: Path,
    fireteam_score_weights: Mapping[str, float] | None = None,
    fireteam_category_caps: Mapping[str, float] | None = None,
    fireteam_quality_weights: Mapping[str, float] | None = None,
    max_results_per_table_type: int = DEFAULT_FIRETEAM_MAX_RESULTS_PER_TABLE_TYPE,
    max_candidates_per_rule: int = DEFAULT_FIRETEAM_MAX_CANDIDATES_PER_RULE,
    max_candidate_pool: int = DEFAULT_FIRETEAM_MAX_CANDIDATE_POOL,
    max_combinations_per_table_type: int = DEFAULT_FIRETEAM_MAX_COMBINATIONS_PER_TABLE_TYPE,
) -> FireteamRecommendationOutputSummary:
    try:
        import pandas as pd

        records = build_optimal_fireteams(
            metadata=metadata,
            unit_payloads=unit_payloads,
            targets=targets,
            unit_profiles=unit_profiles,
            fireteam_score_weights=fireteam_score_weights,
            fireteam_category_caps=fireteam_category_caps,
            fireteam_quality_weights=fireteam_quality_weights,
            max_results_per_table_type=max_results_per_table_type,
            max_candidates_per_rule=max_candidates_per_rule,
            max_candidate_pool=max_candidate_pool,
            max_combinations_per_table_type=max_combinations_per_table_type,
        )
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / OPTIMAL_FIRETEAMS_FILENAME
        df = pd.DataFrame(records, columns=OPTIMAL_FIRETEAM_COLUMNS)
        write_parquet_atomic(path, df)
        return FireteamRecommendationOutputSummary(
            ok=True,
            output_dir=output_dir,
            row_count=len(df),
            parquet_path=path,
        )
    except Exception as exc:
        return FireteamRecommendationOutputSummary(
            ok=False,
            output_dir=output_dir,
            row_count=0,
            errors=(str(exc),),
        )


def _score_table_fireteams(
    *,
    chart: SectorialFireteamChart,
    table: FireteamTable,
    fireteam_type: str,
    candidates: Sequence[FireteamCandidate],
    weights: Mapping[str, float],
    category_caps: Mapping[str, float],
    max_results: int,
    max_candidates_per_rule: int,
    max_candidate_pool: int,
    max_combinations: int,
    covered_rule_keys: set[tuple[str, ...]] | None = None,
) -> list[ScoredFireteam]:
    base_pool = _candidate_pool_for_table(
        chart,
        table,
        candidates,
        max_candidates_per_rule=max_candidates_per_rule,
        max_candidate_pool=max_candidate_pool,
    )
    if not base_pool:
        return []

    scored_by_key: dict[tuple[str, ...], ScoredFireteam] = {}
    protected_roster_keys: set[tuple[str, ...]] = set()
    _score_candidate_pool_combinations(
        chart=chart,
        table=table,
        fireteam_type=fireteam_type,
        pool=base_pool,
        weights=weights,
        category_caps=category_caps,
        max_combinations=max_combinations,
        scored_by_key=scored_by_key,
    )
    _apply_expected_ft_bonus_penalties(scored_by_key, weights, category_caps)

    for coverage_key, seed in _coverage_seed_candidates(
        chart,
        table,
        candidates,
        max_candidates_per_rule=max_candidates_per_rule,
    ):
        if covered_rule_keys is not None and coverage_key in covered_rule_keys:
            continue
        if _candidate_is_covered(
            _selected_scored_fireteams(
                scored_by_key,
                protected_roster_keys=protected_roster_keys,
                max_results=max_results,
            ),
            seed,
        ):
            if covered_rule_keys is not None:
                covered_rule_keys.add(coverage_key)
            continue
        seed_pool = _candidate_pool_for_seed(
            chart,
            table,
            candidates,
            seed=seed,
            base_pool=base_pool,
            fireteam_type=fireteam_type,
            max_candidates_per_rule=max_candidates_per_rule,
            max_candidate_pool=max_candidate_pool,
        )
        _score_candidate_pool_combinations(
            chart=chart,
            table=table,
            fireteam_type=fireteam_type,
            pool=seed_pool,
            weights=weights,
            category_caps=category_caps,
            max_combinations=max_combinations,
            scored_by_key=scored_by_key,
            required_candidate=seed,
            protected_roster_keys=protected_roster_keys,
        )
        _apply_expected_ft_bonus_penalties(scored_by_key, weights, category_caps)
        if covered_rule_keys is not None and _candidate_is_covered(
            _selected_scored_fireteams(
                scored_by_key,
                protected_roster_keys=protected_roster_keys,
                max_results=max_results,
            ),
            seed,
        ):
            covered_rule_keys.add(coverage_key)

    _apply_expected_ft_bonus_penalties(scored_by_key, weights, category_caps)
    return _selected_scored_fireteams(
        scored_by_key,
        protected_roster_keys=protected_roster_keys,
        max_results=max_results,
    )


def _selected_scored_fireteams(
    scored_by_key: Mapping[tuple[str, ...], ScoredFireteam],
    *,
    protected_roster_keys: set[tuple[str, ...]],
    max_results: int,
) -> list[ScoredFireteam]:
    scored_entries = _sorted_scored_entries(scored_by_key)
    top_keys = {key for key, _ in scored_entries[:max(1, max_results)]}
    selected_keys = top_keys | protected_roster_keys
    return [scored for key, scored in scored_entries if key in selected_keys]


def _sorted_scored_entries(
    scored_by_key: Mapping[tuple[str, ...], ScoredFireteam],
) -> list[tuple[tuple[str, ...], ScoredFireteam]]:
    return sorted(
        scored_by_key.items(),
        key=lambda item: (
            -item[1].score,
            item[1].fireteam.fireteam_type,
            tuple(candidate.display_name.casefold() for candidate in item[1].candidates),
        ),
    )


def _score_candidate_pool_combinations(
    *,
    chart: SectorialFireteamChart,
    table: FireteamTable,
    fireteam_type: str,
    pool: Sequence[FireteamCandidate],
    weights: Mapping[str, float],
    category_caps: Mapping[str, float],
    max_combinations: int,
    scored_by_key: dict[tuple[str, ...], ScoredFireteam],
    required_candidate: FireteamCandidate | None = None,
    protected_roster_keys: set[tuple[str, ...]] | None = None,
) -> None:
    if not pool:
        return
    min_size, max_size = FIRETEAM_SIZES[fireteam_type]
    required_key = _candidate_instance_key(required_candidate) if required_candidate is not None else None
    for size in range(min_size, max_size + 1):
        attempted = 0
        for combo in combinations_with_replacement(pool, size):
            attempted += 1
            if attempted > max_combinations:
                break
            candidate_keys = tuple(_candidate_instance_key(candidate) for candidate in combo)
            if required_key is not None and required_key not in candidate_keys:
                continue
            if not _candidate_combination_respects_ava(combo):
                continue
            roster_key = tuple(sorted(candidate_keys))
            if roster_key in scored_by_key:
                if required_key is not None and protected_roster_keys is not None:
                    protected_roster_keys.add(roster_key)
                continue
            members = _members_for_candidate_combo(combo)
            result = build_fireteam(
                chart,
                fireteam_type=fireteam_type,
                table_name=table.name,
                members=members,
            )
            if not result.ok or result.fireteam is None:
                continue
            scored_by_key[roster_key] = _score_valid_fireteam(
                result.fireteam,
                combo,
                weights,
                category_caps,
            )
            if required_key is not None and protected_roster_keys is not None:
                protected_roster_keys.add(roster_key)


def _candidate_pool_for_table(
    chart: SectorialFireteamChart,
    table: FireteamTable,
    candidates: Sequence[FireteamCandidate],
    *,
    max_candidates_per_rule: int,
    max_candidate_pool: int,
) -> list[FireteamCandidate]:
    selected: dict[str, FireteamCandidate] = {}
    for rule in table.rules + chart.wildcard_rules:
        matches = [
            candidate
            for candidate in candidates
            if _candidate_matches_rule(candidate, rule)
        ]
        matches.sort(key=lambda candidate: (-candidate.individual_score, candidate.display_name.casefold()))
        for candidate in matches[:max(1, max_candidates_per_rule)]:
            selected.setdefault(_candidate_instance_key(candidate), candidate)
    pool = sorted(
        selected.values(),
        key=lambda candidate: (-candidate.individual_score, candidate.display_name.casefold()),
    )
    return pool[:max(1, max_candidate_pool)]


def _coverage_seed_candidates(
    chart: SectorialFireteamChart,
    table: FireteamTable,
    candidates: Sequence[FireteamCandidate],
    *,
    max_candidates_per_rule: int,
) -> list[tuple[tuple[str, ...], FireteamCandidate]]:
    selected: dict[tuple[str, ...], FireteamCandidate] = {}
    for rule in table.rules + chart.wildcard_rules:
        for candidate in _best_rule_matches(candidates, rule, limit=max(1, max_candidates_per_rule)):
            selected.setdefault(_coverage_rule_key(table, rule), candidate)
            break
    return list(selected.items())


def _coverage_rule_key(table: FireteamTable, rule: FireteamUnitRule) -> tuple[str, ...]:
    rule_identity = _normalize_slug(rule.slug) or _normalize_text(_strip_fto(rule.name))
    if rule.wildcard:
        return ("wildcard", str(rule.source_index), rule_identity)
    return ("table", _normalize_text(table.name), str(rule.source_index), rule_identity)


def _candidate_pool_for_seed(
    chart: SectorialFireteamChart,
    table: FireteamTable,
    candidates: Sequence[FireteamCandidate],
    *,
    seed: FireteamCandidate,
    base_pool: Sequence[FireteamCandidate],
    fireteam_type: str,
    max_candidates_per_rule: int,
    max_candidate_pool: int,
) -> list[FireteamCandidate]:
    selected: dict[str, FireteamCandidate] = {_candidate_instance_key(seed): seed}
    priority: dict[str, FireteamCandidate] = {}
    prioritized_rules = sorted(
        table.rules,
        key=lambda rule: (0 if rule.required or rule.min_count > 0 else 1, rule.source_index),
    )
    for rule in prioritized_rules:
        for candidate in _best_rule_matches(candidates, rule, limit=max(1, max_candidates_per_rule)):
            key = _candidate_instance_key(candidate)
            selected.setdefault(key, candidate)
            priority.setdefault(key, candidate)
    for rule in chart.wildcard_rules:
        for candidate in _best_rule_matches(candidates, rule, limit=max(1, max_candidates_per_rule)):
            selected.setdefault(_candidate_instance_key(candidate), candidate)
    for candidate in base_pool:
        selected.setdefault(_candidate_instance_key(candidate), candidate)

    seed_key = _candidate_instance_key(seed)
    priority_ranked = [candidate for key, candidate in priority.items() if key != seed_key]
    ranked = sorted(
        (
            candidate
            for key, candidate in selected.items()
            if key != seed_key and key not in priority
        ),
        key=lambda candidate: (-candidate.individual_score, candidate.display_name.casefold()),
    )
    pool_limit = max(max_candidate_pool, FIRETEAM_SIZES[fireteam_type][1])
    fillers = [*priority_ranked, *ranked]
    return [seed, *fillers[: max(0, pool_limit - 1)]]


def _best_rule_matches(
    candidates: Sequence[FireteamCandidate],
    rule: FireteamUnitRule,
    *,
    limit: int,
) -> list[FireteamCandidate]:
    matches = [candidate for candidate in candidates if _candidate_matches_rule(candidate, rule)]
    matches.sort(key=lambda candidate: (-candidate.individual_score, candidate.display_name.casefold()))
    return matches[:limit]


def _candidate_is_covered(
    scored_fireteams: Sequence[ScoredFireteam],
    candidate: FireteamCandidate,
) -> bool:
    seed_key = _candidate_instance_key(candidate)
    return any(
        any(_candidate_instance_key(member_candidate) == seed_key for member_candidate in scored.candidates)
        for scored in scored_fireteams
    )


def _candidate_matches_rule(candidate: FireteamCandidate, rule: FireteamUnitRule) -> bool:
    if not _candidate_matches_rule_identity(candidate, rule):
        return False
    requirement = _fto_requirement(rule)
    if requirement is None:
        return True
    return _candidate_satisfies_fto_requirement(candidate, requirement)


def _candidate_matches_rule_identity(candidate: FireteamCandidate, rule: FireteamUnitRule) -> bool:
    if rule.slug and candidate.match_slug and _normalize_slug(rule.slug) == candidate.match_slug:
        return True
    rule_name = _normalize_text(_strip_fto(rule.name))
    if not rule_name:
        return False
    rule_tokens = rule_name.split()
    for member_name in candidate.match_names:
        if member_name == rule_name:
            return True
        member_tokens = member_name.split()
        if len(rule_tokens) == 1 and any(_token_matches(rule_tokens[0], token) for token in member_tokens):
            return True
        if _tokens_are_ordered_subset(rule_tokens, member_tokens):
            return True
    return False


def _candidate_satisfies_fto_requirement(candidate: FireteamCandidate, requirement: str) -> bool:
    tokens = candidate.fto_text.split()
    if requirement == "FTO":
        return "fto" in tokens
    number = requirement.split("-", 1)[1]
    return any(token == "fto" and index + 1 < len(tokens) and tokens[index + 1] == number for index, token in enumerate(tokens))


def _score_valid_fireteam(
    fireteam: BuiltFireteam,
    candidates: Sequence[FireteamCandidate],
    weights: Mapping[str, float],
    category_caps: Mapping[str, float],
) -> ScoredFireteam:
    advantages = _fireteam_advantages(fireteam, candidates)
    score_breakdown = _score_advantage_breakdown(
        advantages,
        weights,
        category_caps=category_caps,
        member_count=len(candidates),
    )
    return ScoredFireteam(
        fireteam=fireteam,
        candidates=tuple(candidates),
        score=round(score_breakdown.final_score, 3),
        advantages=advantages,
        score_breakdown=score_breakdown,
    )


def _apply_expected_ft_bonus_penalties(
    scored_by_key: dict[tuple[str, ...], ScoredFireteam],
    weights: Mapping[str, float],
    category_caps: Mapping[str, float],
) -> None:
    sizes_with_bonus = {
        len(scored.candidates)
        for scored in scored_by_key.values()
        if scored.fireteam.has_fireteam_bonus_level_2
    }
    if not sizes_with_bonus:
        return
    for roster_key, scored in list(scored_by_key.items()):
        expected_level_2_available = len(scored.candidates) in sizes_with_bonus
        elite_anchor_count = sum(
            _candidate_is_elite_or_apex_anchor(candidate)
            for candidate in scored.candidates
        )
        missing_expected = (
            expected_level_2_available
            and not scored.fireteam.has_fireteam_bonus_level_2
        )
        expected_flags = {
            "missing_expected_ft_bonus_level_2": missing_expected,
            "missing_expected_ft_bonus_level_2_with_elite_anchor": missing_expected
            and elite_anchor_count >= 1,
            "missing_expected_ft_bonus_level_2_with_two_elite_anchors": missing_expected
            and elite_anchor_count >= 2,
            "elite_non_bonus_pair": (not scored.fireteam.has_fireteam_bonus_level_2)
            and elite_anchor_count >= 2,
        }
        if all(scored.advantages.get(key) == value for key, value in expected_flags.items()):
            continue
        advantages = dict(scored.advantages)
        advantages.update(expected_flags)
        score_breakdown = _score_advantage_breakdown(
            advantages,
            weights,
            category_caps=category_caps,
            member_count=len(scored.candidates),
        )
        scored_by_key[roster_key] = replace(
            scored,
            score=round(score_breakdown.final_score, 3),
            advantages=advantages,
            score_breakdown=score_breakdown,
        )


def _score_advantages(
    advantages: Mapping[str, bool | float],
    weights: Mapping[str, float],
    *,
    category_caps: Mapping[str, float] | None = None,
    member_count: int,
) -> float:
    return _score_advantage_breakdown(
        advantages,
        weights,
        category_caps=category_caps or FIRETEAM_SCORE_CATEGORY_CAPS,
        member_count=member_count,
    ).final_score


def _score_advantage_breakdown(
    advantages: Mapping[str, bool | float],
    weights: Mapping[str, float],
    *,
    category_caps: Mapping[str, float],
    member_count: int,
) -> FireteamScoreBreakdown:
    category_totals: dict[str, float] = {}
    negative_contributions: dict[str, float] = {}
    penalty_reducers: dict[str, float] = {}
    cost_penalty_active = any(
        advantages.get(key) and float(weights.get(key, 0.0)) < 0
        for key in FIRETEAM_EXPENSIVE_PENALTY_KEYS
    )
    for key, covered in advantages.items():
        if isinstance(covered, bool):
            if not covered:
                continue
            magnitude = 1.0
        elif isinstance(covered, int | float):
            magnitude = float(covered)
            if magnitude <= 0:
                continue
        else:
            if not covered:
                continue
            magnitude = 1.0
        if not magnitude:
            continue
        weight = float(weights.get(key, 0.0))
        if key in FIRETEAM_PENALTY_REDUCER_KEYS:
            if cost_penalty_active:
                penalty_reducers[key] = penalty_reducers.get(key, 0.0) + (weight * magnitude)
            continue
        if weight < 0:
            negative_contributions[key] = negative_contributions.get(key, 0.0) + (weight * magnitude)
            continue
        category = FIRETEAM_SCORE_CATEGORIES.get(key, "support_score")
        category_totals[category] = category_totals.get(category, 0.0) + weight * magnitude

    category_cap_breakdown: dict[str, dict[str, float | bool]] = {}
    capped_total = 0.0
    for category, total in category_totals.items():
        cap = category_caps.get(category, total)
        capped = min(total, cap)
        category_cap_breakdown[category] = {
            "raw": round(total, 6),
            "cap": round(cap, 6),
            "capped": round(capped, 6),
            "cap_applied": total > cap,
        }
        capped_total += capped
    size_factor = _fireteam_member_count_score_factor(member_count)
    normalized_positive = capped_total * size_factor
    final_score = (
        normalized_positive
        + sum(negative_contributions.values())
        + sum(penalty_reducers.values())
    )
    return FireteamScoreBreakdown(
        category_totals={key: round(value, 6) for key, value in category_totals.items()},
        category_caps=category_cap_breakdown,
        post_cap_positive_score=round(capped_total, 6),
        size_normalization_factor=round(size_factor, 6),
        normalized_positive_score=round(normalized_positive, 6),
        negative_contributions={
            key: round(value, 6) for key, value in negative_contributions.items()
        },
        penalty_reducers={key: round(value, 6) for key, value in penalty_reducers.items()},
        final_score=final_score,
    )


def _fireteam_member_count_score_factor(member_count: int) -> float:
    normalized_count = max(FIRETEAM_SCORE_MEMBER_BASELINE, member_count)
    return (FIRETEAM_SCORE_MEMBER_BASELINE / normalized_count) ** FIRETEAM_SCORE_MEMBER_NORMALIZATION_EXPONENT


def _fireteam_advantages(
    fireteam: BuiltFireteam,
    candidates: Sequence[FireteamCandidate],
) -> dict[str, bool | float]:
    total_points = sum(_row_points(candidate.row) for candidate in candidates)
    expensive_count = sum(_row_points(candidate.row) >= 50 for candidate in candidates)
    tag_60_count = sum(_is_tag_profile(candidate.row) and _row_points(candidate.row) >= 60 for candidate in candidates)
    tag_70_count = sum(_is_tag_profile(candidate.row) and _row_points(candidate.row) >= 70 for candidate in candidates)
    is_expensive_team = _is_expensive_team(total_points, expensive_count)
    coherent_plan = _has_coherent_expensive_plan(candidates)
    primary_plan = _primary_plan_from_candidates(candidates)
    has_primary_plan = bool(primary_plan)
    two_super_expensive = expensive_count >= 2
    duplicate_premium_weapon = _has_duplicate_premium_weapon(candidates)
    pure_tag_duo = _has_pure_tag_duo(candidates)
    return {
        "same_speed": _has_same_speed(candidates),
        "bad_speed_mismatch": _has_bad_speed_mismatch(candidates),
        "ft_bonus_level_2": fireteam.has_fireteam_bonus_level_2,
        "resilient_ft_bonus_level_2": _keeps_bonus_level_2_after_loss(fireteam),
        "cheap_member": _cheap_member_score_value(candidates),
        "four_plus_trooper_core": fireteam.fireteam_type == "CORE" and len(candidates) >= 4,
        "attack_presence": _has_attack_presence(candidates),
        "has_active_attack": _has_active_attack(candidates),
        "has_reactive_attack": _has_reactive_attack(candidates),
        "short_range": _has_short_range(candidates),
        "medium_range": _has_medium_range(candidates),
        "long_range": _has_long_range(candidates),
        "cheap_support_active_attack": _has_cheap_support_active_attack(candidates),
        "primary_active_piece": any(_candidate_is_primary_active_piece(candidate) for candidate in candidates),
        "budget_active_piece": any(_candidate_is_budget_active_piece(candidate) for candidate in candidates),
        "weak_active_piece": any(_candidate_is_weak_active_piece(candidate) for candidate in candidates),
        "high_burst_active_piece": any(_candidate_is_high_burst_active_piece(candidate) for candidate in candidates),
        "secondary_active_piece": any(_candidate_is_secondary_active_piece(candidate) for candidate in candidates),
        "elite_active_piece": any(_candidate_is_elite_active_piece(candidate) for candidate in candidates),
        "primary_aro_piece": any(_candidate_is_primary_aro_piece(candidate) for candidate in candidates),
        "budget_aro_piece": any(_candidate_is_budget_aro_piece(candidate) for candidate in candidates),
        "weak_aro_piece": any(_candidate_is_weak_aro_piece(candidate) for candidate in candidates),
        "midfield_assault_piece": any(_candidate_is_midfield_assault_piece(candidate) for candidate in candidates),
        "primary_midfield_assault_piece": any(
            _candidate_is_primary_midfield_assault_piece(candidate) for candidate in candidates
        ),
        "budget_midfield_assault_piece": any(
            _candidate_is_budget_midfield_assault_piece(candidate) for candidate in candidates
        ),
        "weak_midfield_assault_piece": any(
            _candidate_is_weak_midfield_assault_piece(candidate) for candidate in candidates
        ),
        "secondary_active_midfield_piece": any(
            _candidate_is_secondary_active_midfield_piece(candidate) for candidate in candidates
        ),
        "short_range_assault_piece": any(_candidate_is_short_range_assault_piece(candidate) for candidate in candidates),
        "long_range_anchor": any(_candidate_is_long_range_anchor(candidate) for candidate in candidates),
        "dual_range_threat": _has_dual_range_threat(candidates),
        "active_plus_aro_split_roles": _has_active_plus_aro_split_roles(candidates),
        "active_and_reactive_same_piece": any(
            _candidate_has_active_attack(candidate) and _candidate_has_reactive_attack(candidate)
            for candidate in candidates
        ),
        "doctor_paramedic_support": _has_doctor_paramedic_support(candidates),
        "doctor_support_for_elite_vita": _has_doctor_support_for_elite_vita(candidates),
        "engineer_gizmokit_support": _has_engineer_gizmokit_support(candidates),
        "engineer_support_for_tag_or_rem": _has_engineer_support_for_tag_or_rem(candidates),
        "mission_utility_1_specialist": _has_exactly_one_specialist(candidates),
        "mission_utility_2_distinct_specialist_types": _has_two_distinct_specialist_types(candidates),
        "specialist_attacker": any(
            _is_specialist_row(candidate.row) and _candidate_has_active_attack(candidate)
            for candidate in candidates
        ),
        "support_specialist": any(_is_support_specialist(candidate.row) for candidate in candidates),
        "cheap_utility_specialist": any(_is_cheap_utility_specialist(candidate.row) for candidate in candidates),
        "extra_specialists_cap": sum(_is_specialist_row(candidate.row) for candidate in candidates) >= 3,
        "sensor": any(_has_sensor(candidate.row) for candidate in candidates),
        "plan_command_shell": _has_command_shell_plan(candidates),
        "command_piece": any(_is_command_piece(candidate.row) for candidate in candidates),
        "chain_of_command": any(_has_chain_of_command(candidate.row) for candidate in candidates),
        "counterintelligence": any(_has_counterintelligence(candidate.row) for candidate in candidates),
        "ft_master_regularized_order": _has_ft_master_regularized_order(candidates),
        "cheap_regularized_order": _has_cheap_regularized_order(candidates),
        "order_bonus": any(_has_order_bonus(candidate.row) for candidate in candidates),
        "tinbot_bonus": any(_has_tinbot(candidate.row) for candidate in candidates),
        "vision_control": any(_has_vision_control(candidate.row) for candidate in candidates),
        "cheap_vision_control": any(_has_cheap_vision_control(candidate.row) for candidate in candidates),
        "lt_duplicate": _has_lieutenant_duplicate(candidates),
        "all_superjump_climbing_plus": _all_have_superjump_or_climbing(candidates),
        "deployable_defense": any(_has_deployable_defense(candidate.row) for candidate in candidates),
        "minelayer_or_mine_dispenser": any(_has_minelayer_or_mine_dispenser(candidate.row) for candidate in candidates),
        "aro_plus_deployable_defense": _has_reactive_attack(candidates)
        and any(_has_deployable_defense(candidate.row) for candidate in candidates),
        "cheap_dz_defense_shell": any(_is_cheap_dz_defense_shell(candidate) for candidate in candidates),
        "number_two_or_link_resilience": any(_has_number_two(candidate.row) for candidate in candidates)
        or _keeps_bonus_level_2_after_loss(fireteam),
        "tag_active_piece": any(_candidate_is_tag_active_piece(candidate) for candidate in candidates),
        "secondary_mixed_active_reactive": _has_active_plus_aro_split_roles(candidates),
        "secondary_double_threat": _has_double_threat_gunfighting_plan(candidates),
        "tag_support": _has_tag_support_plan(candidates),
        "tag_plus_engineer": _has_tag_plus_engineer(candidates),
        "tag_plus_real_engineer": _has_tag_plus_real_engineer(candidates),
        "tag_plus_fast_remote": _has_fast_remote_partner(candidates),
        "tag_plus_tacaware_specialist": _has_tag_plus_tacaware_specialist(candidates),
        "tag_plus_elite_bodyguard": _has_tag_plus_elite_bodyguard(candidates),
        "pure_tag_duo": pure_tag_duo,
        "expensive_team_has_coherent_plan": is_expensive_team and coherent_plan,
        "hacker_present": any(_is_hacker(candidate.row) for candidate in candidates),
        "hacker_plus_pitcher_or_repeater": _has_hacker_plus_pitcher_or_repeater(candidates),
        "hacker_plus_firewall": _has_hacker_plus_firewall(candidates),
        "tinbot_protects_hi_or_hacker": _has_tinbot_protects_hi_or_hacker(candidates),
        "killer_hacker_attack_package": _has_killer_hacker_attack_package(candidates),
        "repeater_remote_plus_hacker": _has_repeater_remote_plus_hacker(candidates),
        "tinbot_protects_hacker": _has_tinbot_protects_hacker(candidates),
        "tinbot_protects_expensive_hi": _has_tinbot_protects_expensive_hi(candidates),
        "tinbot_in_hacking_team": _has_tinbot_in_hacking_team(candidates),
        "lt_plus_decoy": _has_lt_plus_decoy(candidates),
        "lt_plus_coc": _has_lt_plus_coc(candidates),
        "lt_plus_nco": _has_lt_plus_nco(candidates),
        "strategos_or_lt_plus_order": _has_strategos_or_lt_plus_order(candidates),
        "cheap_command_shell": any(_is_cheap_command_shell(candidate.row) for candidate in candidates),
        "smoke_or_eclipse_delivery": any(_has_smoke_or_eclipse(candidate.row) for candidate in candidates),
        "smoke_plus_msv_attack": _has_smoke_plus_msv_attack(candidates),
        "eclipse_plus_close_assault": _has_eclipse_plus_close_assault(candidates),
        "discoball_plus_gunfighter": _has_discoball_plus_gunfighter(candidates),
        "vision_control_plus_midfield_attack": any(_has_vision_control(candidate.row) for candidate in candidates)
        and any(_candidate_is_midfield_assault_piece(candidate) for candidate in candidates),
        "aro_focused_disco_eclipse": _has_aro_focused_disco_eclipse(candidates),
        "long_range_aro_in_active_plan": _has_long_range_aro_in_active_plan(candidates),
        "two_plus_super_expensive_units": two_super_expensive,
        "two_plus_60_point_tags": tag_60_count >= 2 and tag_70_count < 2,
        "two_plus_70_point_tags": tag_70_count >= 2,
        "hundred_plus_total_points": total_points >= 100,
        "redundant_vision_control": _has_redundant_vision_control(candidates),
        "redundant_hackers": _has_redundant_hackers(candidates),
        "redundant_doctor_paramedic": _has_redundant_doctor_paramedic(candidates),
        "redundant_engineer_gizmokit": _has_redundant_engineer_gizmokit(candidates),
        "duplicate_premium_weapon": duplicate_premium_weapon and not pure_tag_duo,
        "duplicate_premium_weapon_in_pure_tag_duo": duplicate_premium_weapon and pure_tag_duo,
        "ft_master_non_target_member": _has_ft_master_non_target_member(candidates),
        "no_primary_plan": not has_primary_plan,
        "redundant_expensive_attackers_same_range": _has_redundant_expensive_attackers_same_range(candidates),
        "support_without_supported_target": _has_support_without_supported_target(candidates),
        "slow_support_dragging_fast_team": _has_slow_support_dragging_fast_team(candidates),
        "dz_defense_from_long_range_weapon_only": any(
            _candidate_is_long_range_only_aro(candidate) and _row_points(candidate.row) <= 18
            for candidate in candidates
        ),
        "weak_primary_active_anchor": any(_candidate_is_weak_active_piece(candidate) for candidate in candidates),
        "weak_primary_aro_anchor": any(_candidate_is_weak_aro_piece(candidate) for candidate in candidates),
        "line_trooper_primary_active_anchor": any(
            _candidate_is_primary_active_candidate(candidate) and _is_basic_line_trooper(candidate.row)
            for candidate in candidates
        ),
        "line_trooper_primary_aro_anchor": any(
            _candidate_is_primary_aro_candidate(candidate) and _is_basic_line_trooper(candidate.row)
            for candidate in candidates
        ),
        "missing_expected_ft_bonus_level_2": False,
        "missing_expected_ft_bonus_level_2_with_elite_anchor": False,
        "missing_expected_ft_bonus_level_2_with_two_elite_anchors": False,
        "elite_non_bonus_pair": False,
        **_primary_role_package_advantages(primary_plan),
        **_direct_synergy_advantages(candidates, primary_plan),
        **_support_efficiency_advantages(candidates, primary_plan),
        **_off_plan_penalty_advantages(candidates, primary_plan),
    }


def _scored_fireteam_record(
    sectorial_name: str,
    table_name: str,
    scored: ScoredFireteam,
) -> dict[str, Any]:
    selected_unit_names = [
        _candidate_display_with_contributions(scored, index)
        for index, _candidate in enumerate(scored.candidates)
    ]
    member_count_written = len(scored.candidates)
    _assert_scored_fireteam_output_integrity(
        scored,
        selected_unit_names,
        member_count_written,
    )
    plan = _fireteam_plan(scored)
    score_debug = _score_debug_json(
        scored,
        selected_unit_names,
        member_count_written=member_count_written,
        plan=plan,
    )
    unit_names = list(selected_unit_names)
    unit_names.extend([""] * (5 - len(unit_names)))
    record: dict[str, Any] = {
        "Sectorial name": sectorial_name,
        "fireteam table name": table_name,
        "fireteam type": scored.fireteam.fireteam_type.lower(),
        "number of units in FT": member_count_written,
        "FT score": scored.score,
        "FT Plan": plan,
        "score_debug": score_debug,
        "FT unit 1": unit_names[0],
        "FT unit 2": unit_names[1],
        "FT unit 3": unit_names[2],
        "FT unit 4": unit_names[3],
        "FT unit 5": unit_names[4],
    }
    for key, column in ADVANTAGE_COLUMNS.items():
        record[column] = bool(scored.advantages.get(key))
    return record


def _assert_scored_fireteam_output_integrity(
    scored: ScoredFireteam,
    selected_unit_names: Sequence[str],
    member_count_written: int,
) -> None:
    selected_members = scored.candidates
    _require_fireteam_output_integrity(
        len(selected_members) == member_count_written,
        "selected member count does not match written member count",
    )
    _require_fireteam_output_integrity(
        sum(1 for label in selected_unit_names if label) == member_count_written,
        "populated FT unit labels do not match written member count",
    )
    selected_display_names = [candidate.display_name for candidate in selected_members]
    written_display_names = [_ft_unit_label_base(label) for label in selected_unit_names if label]
    _require_fireteam_output_integrity(
        Counter(written_display_names) == Counter(selected_display_names),
        "selected members were dropped or changed in written FT unit labels",
    )
    selected_member_ids = [
        _debug_member_id(index, candidate)
        for index, candidate in enumerate(selected_members)
    ]
    _require_fireteam_output_integrity(
        len(selected_member_ids) == len(set(selected_member_ids)),
        "selected member ids were collapsed across duplicate profiles",
    )
    option_display_strings = [
        _optional_text(candidate.row.get("unit_option_name"))
        or _optional_text(candidate.row.get("option_name"))
        or candidate.display_name
        for candidate in selected_members
    ]
    _require_fireteam_output_integrity(
        len(option_display_strings) == member_count_written,
        "selected option display string count does not match written member count",
    )
    if len(set(selected_display_names)) < len(selected_display_names):
        _require_fireteam_output_integrity(
            len(written_display_names) == len(selected_display_names),
            "duplicate display names were collapsed in FT unit labels",
        )
    if len(set(option_display_strings)) < len(option_display_strings):
        _require_fireteam_output_integrity(
            len(selected_unit_names) == len(option_display_strings),
            "duplicate option display strings were collapsed in FT unit labels",
        )


def _require_fireteam_output_integrity(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def _ft_unit_label_base(label: str) -> str:
    return str(label).split(" - ", 1)[0]


def _score_debug_json(
    scored: ScoredFireteam,
    selected_unit_names: Sequence[str],
    *,
    member_count_written: int,
    plan: str,
) -> str:
    selected_display_names = [candidate.display_name for candidate in scored.candidates]
    populated_labels = [label for label in selected_unit_names if label]
    debug = {
        "selected_member_ids": [
            _debug_member_id(index, candidate)
            for index, candidate in enumerate(scored.candidates)
        ],
        "selected_option_ids": [
            _json_safe_value(candidate.row.get("option_id"))
            for candidate in scored.candidates
        ],
        "selected_display_names": selected_display_names,
        "member_count_from_selected_members": len(scored.candidates),
        "member_count_written_to_output": member_count_written,
        "all_ft_unit_labels_written_to_workbook": populated_labels,
        "team_flags": {
            key: _json_safe_value(value)
            for key, value in scored.advantages.items()
        },
        "per_member_flags": [
            _per_member_debug_flags(scored, index, selected_unit_names[index])
            for index, _candidate in enumerate(scored.candidates)
        ],
        "raw_category_scores_before_caps": scored.score_breakdown.category_totals,
        "category_caps_applied": scored.score_breakdown.category_caps,
        "post_cap_positive_score": scored.score_breakdown.post_cap_positive_score,
        "size_normalization_factor": scored.score_breakdown.size_normalization_factor,
        "uncapped_negative_contributions": scored.score_breakdown.negative_contributions,
        "expensive_team_penalty_reducers": scored.score_breakdown.penalty_reducers,
        "final_score": scored.score,
        "final_score_unrounded": round(scored.score_breakdown.final_score, 6),
        "FT Plan": plan,
        "plan_candidates": _fireteam_plan_candidates(scored),
    }
    return json.dumps(debug, ensure_ascii=False, sort_keys=True, default=str)


def _debug_member_id(index: int, candidate: FireteamCandidate) -> str:
    row = candidate.row
    raw_parts = [
        _optional_text(row.get("unit_id")),
        _optional_text(row.get("profile_id")),
        _optional_text(row.get("option_id")),
    ]
    if any(raw_parts):
        return f"{index}:" + ":".join(part or "" for part in raw_parts)
    return f"{index}:{_candidate_instance_key(candidate)}"


def _per_member_debug_flags(
    scored: ScoredFireteam,
    index: int,
    output_label: str,
) -> dict[str, Any]:
    candidate = scored.candidates[index]
    row = candidate.row
    primary_plan = _fireteam_plan(scored)
    return {
        "index": index,
        "member_id": _debug_member_id(index, candidate),
        "option_id": _json_safe_value(row.get("option_id")),
        "display_name": candidate.display_name,
        "output_label": output_label,
        "candidate_instance_key": _candidate_instance_key(candidate),
        "unit_key": candidate.unit_key,
        "points": _row_points(row),
        "ava": candidate.ava,
        "individual_score": round(candidate.individual_score, 6),
        "flags": {
            "specialist": _is_specialist_row(row),
            "doctor_or_paramedic": _has_doctor_or_paramedic(row),
            "engineer_or_gizmokit": _has_engineer_or_gizmokit(row),
            "active_attack": _candidate_has_active_attack(candidate),
            "reactive_attack": _candidate_has_reactive_attack(candidate),
            "active_anchor_quality": round(_candidate_active_anchor_quality(candidate), 3),
            "aro_anchor_quality": round(_candidate_aro_anchor_quality(candidate), 3),
            "primary_active_candidate": _candidate_is_primary_active_candidate(candidate),
            "primary_aro_candidate": _candidate_is_primary_aro_candidate(candidate),
            "primary_active": _candidate_is_primary_active_piece(candidate),
            "budget_active": _candidate_is_budget_active_piece(candidate),
            "weak_active": _candidate_is_weak_active_piece(candidate),
            "high_burst_active": _candidate_is_high_burst_active_piece(candidate),
            "secondary_active": _candidate_is_secondary_active_piece(candidate),
            "elite_active": _candidate_is_elite_active_piece(candidate),
            "primary_aro": _candidate_is_primary_aro_piece(candidate),
            "budget_aro": _candidate_is_budget_aro_piece(candidate),
            "weak_aro": _candidate_is_weak_aro_piece(candidate),
            "midfield_assault_quality": round(_candidate_midfield_assault_quality(candidate), 3),
            "midfield_assault_candidate": _candidate_is_midfield_assault_candidate(candidate),
            "midfield_assault": _candidate_is_midfield_assault_piece(candidate),
            "primary_midfield_assault": _candidate_is_primary_midfield_assault_piece(candidate),
            "budget_midfield_assault": _candidate_is_budget_midfield_assault_piece(candidate),
            "weak_midfield_assault": _candidate_is_weak_midfield_assault_piece(candidate),
            "short_range_assault": _candidate_is_short_range_assault_piece(candidate),
            "long_range_anchor": _candidate_is_long_range_anchor(candidate),
            "short_range": _candidate_has_short_range(candidate),
            "medium_range": _candidate_has_medium_range(candidate),
            "long_range": _candidate_has_long_range(candidate),
            "deployable_defense": _has_deployable_defense(row),
            "minelayer_or_mine_dispenser": _has_minelayer_or_mine_dispenser(row),
            "cheap_dz_defense_shell": _is_cheap_dz_defense_shell(candidate),
            "hacker": _is_hacker(row),
            "hacker_good_in_fireteam": _hacker_good_in_fireteam(scored.candidates, index, primary_plan),
            "hacker_only_gets_fireteam_sd": _is_hacker(row) and _hacker_only_gets_fireteam_sd(candidate),
            "pitcher_or_repeater": _has_pitcher_or_repeater(row),
            "deployable_repeater": _has_deployable_repeater(row),
            "tinbot": _has_tinbot(row),
            "vision_control": _has_vision_control(row),
            "vision_control_types": _vision_control_types(row),
            "cheap_vision_control": _has_cheap_vision_control(row),
            "sensor": _has_sensor(row),
            "expensive_short_range_filler": _candidate_is_expensive_short_range_filler(scored.candidates, index),
            "command_piece": _is_command_piece(row),
            "chain_of_command": _has_chain_of_command(row),
            "counterintelligence": _has_counterintelligence(row),
            "order_bonus": _has_order_bonus(row),
            "counts_for_ft_bonus": _candidate_counts_for_fireteam_bonus(scored, index),
            "supports_primary_plan": bool(primary_plan)
            and _candidate_supports_primary_plan(scored.candidates, index, primary_plan),
            "ft_master_enabler": _is_ft_master_enabler(scored.candidates, index),
            "ft_master_regularized_target": _is_ft_master_regularized_target(
                scored.candidates,
                index,
            ),
            "cheap_ft_master_regularized_target": _is_cheap_ft_master_regularized_target(
                scored.candidates,
                index,
            ),
            "duplicate_premium_weapon": _candidate_has_duplicate_premium_weapon(scored, index),
            "duplicate_premium_weapon_in_pure_tag_duo": _candidate_has_duplicate_premium_weapon(
                scored,
                index,
            )
            and _has_pure_tag_duo(scored.candidates),
        },
    }


def _json_safe_value(value: Any) -> Any:
    if _is_missing_value(value):
        return None
    if isinstance(value, bool | int | float | str):
        return value
    return str(value)


def _fireteam_plan(scored: ScoredFireteam) -> str:
    for candidate in _fireteam_plan_candidates(scored):
        if candidate["matched"]:
            return str(candidate["plan"])
    return ""


def _primary_plan_from_candidates(candidates: Sequence[FireteamCandidate]) -> str:
    for candidate in _fireteam_plan_candidates_for_candidates(candidates):
        if candidate["matched"]:
            return str(candidate["plan"])
    return ""


def _fireteam_plan_candidates(scored: ScoredFireteam) -> list[dict[str, Any]]:
    return _fireteam_plan_candidates_for_candidates(scored.candidates)


def _clone_plan_candidates(candidates: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    cloned: list[dict[str, Any]] = []
    for candidate in candidates:
        item = dict(candidate)
        reasons = item.get("reasons")
        if isinstance(reasons, tuple):
            item["reasons"] = list(reasons)
        elif isinstance(reasons, list):
            item["reasons"] = list(reasons)
        cloned.append(item)
    return cloned


def _freeze_plan_candidates(candidates: Sequence[Mapping[str, Any]]) -> tuple[dict[str, Any], ...]:
    frozen: list[dict[str, Any]] = []
    for candidate in candidates:
        item = dict(candidate)
        reasons = item.get("reasons")
        if isinstance(reasons, list):
            item["reasons"] = tuple(reasons)
        frozen.append(item)
    return tuple(frozen)


def _fireteam_plan_candidates_for_candidates(candidates: Sequence[FireteamCandidate]) -> list[dict[str, Any]]:
    cache_key = _candidate_roster_cache_key(candidates)
    if _FIRETEAM_SCORING_CACHE_ENABLED and cache_key in _FIRETEAM_PLAN_CANDIDATES_CACHE:
        return _clone_plan_candidates(_FIRETEAM_PLAN_CANDIDATES_CACHE[cache_key])
    candidate_by_plan = {
        "tag_support": _plan_candidate(
            "tag_support",
            _has_tag_support_plan(candidates),
            _tag_support_reasons(candidates),
        ),
        "reactive_aro_anchor": _plan_candidate(
            "reactive_aro_anchor",
            any(_candidate_is_primary_aro_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_primary_aro_piece),
        ),
        "long_range_active_gunfighting": _plan_candidate(
            "long_range_active_gunfighting",
            _has_long_range_active_gunfighting_plan(candidates),
            _long_range_active_reasons(candidates),
        ),
        "midfield_assault": _plan_candidate(
            "midfield_assault",
            any(_candidate_is_primary_midfield_assault_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_primary_midfield_assault_piece),
        ),
        "short_range_assault": _plan_candidate(
            "short_range_assault",
            any(_candidate_is_short_range_assault_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_short_range_assault_piece),
        ),
        "specialist_attack_package": _plan_candidate(
            "specialist_attack_package",
            _has_specialist_attack_package_plan(candidates),
            _specialist_attack_package_reasons(candidates),
        ),
        "cheap_dz_defense": _plan_candidate(
            "cheap_dz_defense",
            any(_is_cheap_dz_defense_shell(candidate) for candidate in candidates),
            _member_reasons(candidates, _is_cheap_dz_defense_shell),
        ),
        "command_shell": _plan_candidate(
            "command_shell",
            _has_command_shell_plan(candidates),
            _command_shell_reasons(candidates),
        ),
        "mixed_active_reactive_anchor": _plan_candidate(
            "mixed_active_reactive_anchor",
            _has_supported_mixed_active_reactive_anchor(candidates),
            _active_aro_split_reasons(candidates),
        ),
        "double_threat_gunfighting": _plan_candidate(
            "double_threat_gunfighting",
            _has_supported_double_threat_gunfighting_plan(candidates),
            _double_threat_reasons(candidates),
        ),
        "utility_delivery_package": _plan_candidate(
            "utility_delivery_package",
            _has_utility_delivery_package_plan(candidates),
            _utility_delivery_reasons(candidates),
        ),
        "budget_long_range_active_gunfighting": _plan_candidate(
            "budget_long_range_active_gunfighting",
            _has_budget_long_range_active_gunfighting_plan(candidates),
            _member_reasons(candidates, _candidate_is_budget_long_active_piece),
        ),
        "budget_reactive_aro_anchor": _plan_candidate(
            "budget_reactive_aro_anchor",
            any(_candidate_is_budget_aro_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_budget_aro_piece),
        ),
        "budget_midfield_assault": _plan_candidate(
            "budget_midfield_assault",
            _has_budget_midfield_assault_plan(candidates),
            _member_reasons(candidates, _candidate_is_budget_midfield_assault_piece),
        ),
    }
    result = [candidate_by_plan[plan] for plan in PLAN_PRIORITY]
    if _FIRETEAM_SCORING_CACHE_ENABLED:
        _FIRETEAM_PLAN_CANDIDATES_CACHE[cache_key] = _freeze_plan_candidates(result)
    return result


def _legacy_fireteam_plan_candidates(scored: ScoredFireteam) -> list[dict[str, Any]]:
    candidates = scored.candidates
    return [
        _plan_candidate(
            "long_range_active_gunfighting_specialist",
            _has_specialist_active_gunfighter_plan(candidates, "long"),
            _specialist_active_gunfighter_reasons(candidates, "long"),
        ),
        _plan_candidate(
            "medium_range_active_gunfighting_specialist",
            _has_specialist_active_gunfighter_plan(candidates, "medium"),
            _specialist_active_gunfighter_reasons(candidates, "medium"),
        ),
        _plan_candidate(
            "short_range_active_gunfighting_specialist",
            _has_specialist_active_gunfighter_plan(candidates, "short"),
            _specialist_active_gunfighter_reasons(candidates, "short"),
        ),
        _plan_candidate("tag_support", _has_tag_support_plan(candidates), _tag_support_reasons(candidates)),
        _plan_candidate(
            "command_shell",
            _has_command_shell_plan(candidates),
            _command_shell_reasons(candidates),
        ),
        _plan_candidate(
            "mixed_active_reactive_gunfighting",
            _has_active_plus_aro_split_roles(candidates),
            _active_aro_split_reasons(candidates),
        ),
        _plan_candidate(
            "double_threat_gunfighting",
            _has_double_threat_gunfighting_plan(candidates),
            _double_threat_reasons(candidates),
        ),
        _plan_candidate(
            "long_range_active_gunfighting",
            _has_long_range_active_gunfighting_plan(candidates),
            _long_range_active_reasons(candidates),
        ),
        _plan_candidate(
            "reactive_aro_anchor",
            any(_candidate_is_primary_aro_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_primary_aro_piece),
        ),
        _plan_candidate(
            "midfield_assault",
            any(_candidate_is_primary_midfield_assault_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_primary_midfield_assault_piece),
        ),
        _plan_candidate(
            "short_range_assault",
            any(_candidate_is_short_range_assault_piece(candidate) for candidate in candidates),
            _member_reasons(candidates, _candidate_is_short_range_assault_piece),
        ),
        _plan_candidate(
            "vision_control_duo",
            _has_vision_control_duo_plan(candidates),
            _duo_utility_reasons(candidates, _has_vision_control),
        ),
        _plan_candidate(
            "pitcher_duo",
            _has_pitcher_duo_plan(candidates),
            _duo_utility_reasons(candidates, _has_pitcher),
        ),
        _plan_candidate(
            "cheap_dz_defense",
            any(_is_cheap_dz_defense_shell(candidate) for candidate in candidates),
            _member_reasons(candidates, _is_cheap_dz_defense_shell),
        ),
    ]


def _plan_candidate(plan: str, matched: bool, reasons: Sequence[str]) -> dict[str, Any]:
    return {"plan": plan, "matched": bool(matched), "reasons": list(reasons)}


def _specialist_active_gunfighter_reasons(
    candidates: Sequence[FireteamCandidate],
    range_band: str,
) -> list[str]:
    return [
        f"{candidate.display_name}: specialist active {range_band}"
        for candidate in candidates
        if _has_specialist_active_gunfighter_candidate(candidate, range_band)
    ]


def _tag_support_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    reasons: list[str] = []
    if any(_candidate_is_tag_active_piece(candidate) or _is_tag_or_big_str(candidate.row) for candidate in candidates):
        reasons.append("TAG/big STR present")
    if _has_engineer_support_for_tag_or_rem(candidates):
        reasons.append("engineer support for TAG/REM")
    if any(_candidate_is_cheap_sensor_specialist_fast_rem(candidate) for candidate in candidates):
        reasons.append("cheap Sensor specialist fast REM")
    if _has_repeater_hacker_support(candidates):
        reasons.append("repeater/hacker support")
    if _has_tag_plus_elite_bodyguard(candidates):
        reasons.append("elite bodyguard")
    if _has_tag_plus_tacaware_specialist(candidates):
        reasons.append("TacAware specialist support")
    return reasons


def _command_shell_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    checks = (
        ("actual LT protected by Chain of Command or Decoy", _has_actual_lt_plus_coc_or_decoy_protection(candidates)),
        ("LT duplicate", _has_lieutenant_duplicate(candidates)),
        ("FT Master bracket target", _has_ft_master_with_bracket_target(candidates)),
        ("cheap regularized order", _has_cheap_regularized_order(candidates)),
        ("command piece plus two cheap defensive members", _has_command_piece_plus_two_cheap_defensive_members(candidates)),
    )
    if not any(_is_command_piece(candidate.row) for candidate in candidates):
        return []
    return [label for label, matched in checks if matched]


def _active_aro_split_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    active = [candidate.display_name for candidate in candidates if _candidate_is_primary_active_piece(candidate)]
    aro = [candidate.display_name for candidate in candidates if _candidate_is_primary_aro_piece(candidate)]
    return [f"active={active}", f"aro={aro}"] if active and aro else []


def _double_threat_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    return [
        candidate.display_name
        for candidate in candidates
        if _candidate_has_good_attack(candidate)
        or _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
    ]


def _long_range_active_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    return [
        candidate.display_name
        for candidate in candidates
        if _candidate_has_active_attack(candidate) and _candidate_has_long_range(candidate)
    ]


def _member_reasons(candidates: Sequence[FireteamCandidate], predicate) -> list[str]:
    return [candidate.display_name for candidate in candidates if predicate(candidate)]


def _duo_utility_reasons(candidates: Sequence[FireteamCandidate], utility_predicate) -> list[str]:
    if len(candidates) != 2:
        return []
    reasons: list[str] = []
    for utility_index, utility_candidate in enumerate(candidates):
        if not utility_predicate(utility_candidate.row):
            continue
        for partner_index, partner in enumerate(candidates):
            if partner_index != utility_index and _is_cheap_duo_utility_partner(partner):
                reasons.append(f"{utility_candidate.display_name} with {partner.display_name}")
    return reasons


def _has_specialist_active_gunfighter_plan(candidates: Sequence[FireteamCandidate], range_band: str) -> bool:
    return any(_has_specialist_active_gunfighter_candidate(candidate, range_band) for candidate in candidates)


def _has_tag_support_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _candidate_is_tag_active_piece(candidate) or _is_tag_or_big_str(candidate.row)
        for candidate in candidates
    ) and any(_candidate_is_tag_support_piece(candidate) for candidate in candidates)


def _has_command_shell_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_is_command_piece(candidate.row) for candidate in candidates):
        return False
    return (
        _has_actual_lt_plus_coc_or_decoy_protection(candidates)
        or _has_lieutenant_duplicate(candidates)
        or _has_ft_master_with_bracket_target(candidates)
        or _has_command_piece_plus_two_cheap_defensive_members(candidates)
    )


def _has_double_threat_gunfighting_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if _has_double_threat_plan(candidates):
        return True
    threats = [
        candidate
        for candidate in candidates
        if _candidate_has_good_attack(candidate)
        or _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
    ]
    if len(threats) < 2:
        return False
    range_keys = {_primary_attack_range_key(candidate.row) for candidate in threats}
    role_keys = {
        "aro" if _candidate_is_primary_aro_piece(candidate) else "active"
        for candidate in threats
        if _candidate_has_active_attack(candidate) or _candidate_has_reactive_attack(candidate)
    }
    return len(range_keys) >= 2 or len(role_keys) >= 2


def _has_long_range_active_gunfighting_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_is_primary_long_active_piece(candidate) for candidate in candidates)


def _has_budget_long_range_active_gunfighting_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return (
        not _has_long_range_active_gunfighting_plan(candidates)
        and any(_candidate_is_budget_long_active_piece(candidate) for candidate in candidates)
    )


def _has_budget_midfield_assault_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return (
        not any(_candidate_is_primary_midfield_assault_piece(candidate) for candidate in candidates)
        and any(_candidate_is_budget_midfield_assault_piece(candidate) for candidate in candidates)
        and _has_direct_midfield_support(candidates)
    )


def _has_direct_midfield_support(candidates: Sequence[FireteamCandidate]) -> bool:
    budget_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_budget_midfield_assault_piece(candidate)
    }
    return any(
        index not in budget_indexes
        and (
            _candidate_is_cheap_sensor_vision_specialist(candidate)
            or _candidate_has_cheap_minelayer_or_deployable(candidate)
            or _candidate_is_cheap_paramedic_or_engineer(candidate)
            or _is_cheap_specialist(candidate.row)
            or _has_sensor(candidate.row)
            or _has_vision_control(candidate.row)
            or _has_deployable_defense(candidate.row)
            or _has_pitcher_or_repeater(candidate.row)
            or _has_direct_template_weapon(candidate.row)
        )
        for index, candidate in enumerate(candidates)
    )


def _has_vision_control_duo_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return _has_duo_utility_plan(candidates, _has_vision_control)


def _has_pitcher_duo_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return _has_duo_utility_plan(candidates, _has_pitcher)


def _has_specialist_attack_package_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_specialist_attacker_candidate(candidate) for candidate in candidates)


def _is_specialist_attacker_candidate(candidate: FireteamCandidate) -> bool:
    return _is_specialist_row(candidate.row) and (
        _candidate_has_active_attack(candidate)
        or _candidate_is_secondary_active_piece(candidate)
        or _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
    )


def _specialist_attack_package_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    return [candidate.display_name for candidate in candidates if _is_specialist_attacker_candidate(candidate)]


def _has_supported_mixed_active_reactive_anchor(candidates: Sequence[FireteamCandidate]) -> bool:
    if _has_redundant_expensive_attackers_same_range(candidates):
        return False
    active_indexes = [
        index for index, candidate in enumerate(candidates) if _candidate_is_primary_active_piece(candidate)
    ]
    aro_indexes = [
        index for index, candidate in enumerate(candidates) if _candidate_is_primary_aro_piece(candidate)
    ]
    return any(
        active_index != aro_index
        and _candidate_has_supporting_partner(candidates, active_index, "long_range_active_gunfighting")
        and _candidate_has_supporting_partner(candidates, aro_index, "reactive_aro_anchor")
        for active_index in active_indexes
        for aro_index in aro_indexes
    )


def _has_supported_double_threat_gunfighting_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    threats = [
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_primary_active_piece(candidate)
        or _candidate_is_primary_aro_piece(candidate)
        or _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
    ]
    if len(threats) < 2:
        return False
    for left_position, left_index in enumerate(threats):
        for right_index in threats[left_position + 1 :]:
            if _threats_are_redundant(candidates[left_index], candidates[right_index]):
                continue
            if not _candidate_has_supporting_partner(
                candidates,
                left_index,
                _primary_plan_for_threat_candidate(candidates[left_index]),
            ):
                continue
            if not _candidate_has_supporting_partner(
                candidates,
                right_index,
                _primary_plan_for_threat_candidate(candidates[right_index]),
            ):
                continue
            return True
    return False


def _has_utility_delivery_package_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return _has_vision_control_duo_plan(candidates) or _has_pitcher_duo_plan(candidates) or (
        not _has_active_attack(candidates)
        and not _has_reactive_attack(candidates)
        and any(_has_vision_control(candidate.row) or _has_pitcher_or_repeater(candidate.row) for candidate in candidates)
        and any(_is_cheap_duo_utility_partner(candidate) for candidate in candidates)
    )


def _utility_delivery_reasons(candidates: Sequence[FireteamCandidate]) -> list[str]:
    reasons = _duo_utility_reasons(candidates, _has_vision_control)
    reasons.extend(_duo_utility_reasons(candidates, _has_pitcher))
    if reasons:
        return reasons
    return [
        candidate.display_name
        for candidate in candidates
        if _has_vision_control(candidate.row) or _has_pitcher_or_repeater(candidate.row)
    ]


def _primary_role_package_advantages(primary_plan: str) -> dict[str, bool]:
    return {f"role_package_{plan}": primary_plan == plan for plan in PLAN_PRIORITY}


def _direct_synergy_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
) -> dict[str, bool]:
    advantages = {
        "primary_active_plus_cheap_specialist": False,
        "primary_active_plus_sensor": False,
        "primary_active_plus_vision_control": False,
        "primary_active_plus_deployable_defense": False,
        "primary_active_plus_doctor_if_vita_25_plus": False,
        "primary_active_plus_repair_if_str_tag_rem": False,
        "primary_active_plus_order_bonus": False,
        "aro_piece_plus_minelayer": False,
        "aro_piece_plus_deployable_defense": False,
        "aro_piece_plus_doctor_if_vita_25_plus": False,
        "aro_piece_plus_number_two": False,
        "aro_piece_plus_cheap_filler": False,
        "midfield_attacker_plus_vision_control": False,
        "midfield_attacker_plus_sensor": False,
        "midfield_attacker_plus_specialist": False,
        "midfield_attacker_plus_deployable_defense": False,
        "midfield_attacker_plus_hacker_repeater": False,
        "command_piece_plus_decoy": False,
        "command_piece_plus_coc_or_lt_pairing": False,
        "command_piece_plus_cheap_defense": False,
        "command_piece_plus_cheap_regularized_order": False,
        "command_piece_plus_minelayer": False,
        "command_piece_plus_hacker": False,
        "tag_plus_repeater_or_hacker": False,
        "tag_plus_elite_close_support": False,
        "tag_plus_specialist_order_support": False,
    }
    if primary_plan in {
        "long_range_active_gunfighting",
        "short_range_assault",
        "specialist_attack_package",
    }:
        advantages.update(_primary_active_direct_synergies(candidates))
    if primary_plan == "reactive_aro_anchor":
        advantages.update(_reactive_aro_direct_synergies(candidates))
    if primary_plan == "midfield_assault":
        advantages.update(_midfield_direct_synergies(candidates))
    if primary_plan == "budget_midfield_assault":
        advantages.update(_midfield_direct_synergies(candidates))
    if primary_plan == "command_shell":
        advantages.update(_command_direct_synergies(candidates))
    if primary_plan == "tag_support":
        advantages.update(_tag_direct_synergies(candidates))
    return advantages


def _primary_active_direct_synergies(candidates: Sequence[FireteamCandidate]) -> dict[str, bool]:
    active_indexes = {
        index for index, candidate in enumerate(candidates) if _candidate_is_primary_active_piece(candidate)
    }
    return {
        "primary_active_plus_cheap_specialist": any(
            index not in active_indexes and _is_cheap_specialist(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "primary_active_plus_sensor": any(
            index not in active_indexes and _has_sensor(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "primary_active_plus_vision_control": any(
            index not in active_indexes and _has_vision_control(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "primary_active_plus_deployable_defense": any(
            index not in active_indexes and _has_deployable_defense(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "primary_active_plus_doctor_if_vita_25_plus": _has_doctor_support_for_elite_vita(candidates),
        "primary_active_plus_repair_if_str_tag_rem": _has_engineer_support_for_tag_or_rem(candidates),
        "primary_active_plus_order_bonus": any(_has_order_bonus(candidate.row) for candidate in candidates),
    }


def _reactive_aro_direct_synergies(candidates: Sequence[FireteamCandidate]) -> dict[str, bool]:
    aro_indexes = {
        index for index, candidate in enumerate(candidates) if _candidate_is_primary_aro_piece(candidate)
    }
    return {
        "aro_piece_plus_minelayer": any(
            index not in aro_indexes and _has_minelayer_or_mine_dispenser(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "aro_piece_plus_deployable_defense": any(
            index not in aro_indexes and _has_deployable_defense(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "aro_piece_plus_doctor_if_vita_25_plus": _has_doctor_support_for_elite_vita(candidates),
        "aro_piece_plus_number_two": any(
            index not in aro_indexes and _has_number_two(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "aro_piece_plus_cheap_filler": any(
            index not in aro_indexes and _is_cheap_filler(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
    }


def _midfield_direct_synergies(candidates: Sequence[FireteamCandidate]) -> dict[str, bool]:
    midfield_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_primary_midfield_assault_piece(candidate)
        or _candidate_is_budget_midfield_assault_piece(candidate)
    }
    return {
        "midfield_attacker_plus_vision_control": any(
            index not in midfield_indexes and _has_vision_control(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "midfield_attacker_plus_sensor": any(
            index not in midfield_indexes and _has_sensor(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "midfield_attacker_plus_specialist": any(_is_specialist_row(candidate.row) for candidate in candidates),
        "midfield_attacker_plus_deployable_defense": any(
            index not in midfield_indexes and _has_deployable_defense(candidate.row)
            for index, candidate in enumerate(candidates)
        ),
        "midfield_attacker_plus_hacker_repeater": _has_hacker_plus_pitcher_or_repeater(candidates)
        or _has_repeater_remote_plus_hacker(candidates),
    }


def _command_direct_synergies(candidates: Sequence[FireteamCandidate]) -> dict[str, bool]:
    return {
        "command_piece_plus_decoy": any(_has_decoy(candidate.row) for candidate in candidates),
        "command_piece_plus_coc_or_lt_pairing": _has_lt_plus_coc(candidates) or _has_lieutenant_duplicate(candidates),
        "command_piece_plus_cheap_defense": any(_is_cheap_dz_defense_shell(candidate) for candidate in candidates),
        "command_piece_plus_cheap_regularized_order": _has_cheap_regularized_order(candidates),
        "command_piece_plus_minelayer": any(_has_minelayer_or_mine_dispenser(candidate.row) for candidate in candidates),
        "command_piece_plus_hacker": any(_is_cheap_hacker(candidate.row) for candidate in candidates),
    }


def _tag_direct_synergies(candidates: Sequence[FireteamCandidate]) -> dict[str, bool]:
    return {
        "tag_plus_repeater_or_hacker": _has_repeater_hacker_support(candidates),
        "tag_plus_elite_close_support": any(
            not _is_tag_profile(candidate.row)
            and (
                _candidate_is_midfield_assault_piece(candidate)
                or _candidate_is_short_range_assault_piece(candidate)
                or _is_elite_body(candidate.row)
            )
            for candidate in candidates
        ),
        "tag_plus_specialist_order_support": any(
            not _is_tag_profile(candidate.row)
            and (_is_specialist_row(candidate.row) or _has_order_bonus(candidate.row))
            for candidate in candidates
        ),
    }


def _support_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
) -> dict[str, bool | int]:
    advantages: dict[str, bool | int] = {
        "primary_anchor_plus_one_cheap_support": False,
        "primary_anchor_plus_two_cheap_supports": False,
        "primary_anchor_plus_cheap_sensor_vision_specialist": False,
        "primary_anchor_plus_cheap_paramedic_or_engineer": False,
        "primary_anchor_plus_cheap_minelayer_or_deployable": False,
        "strong_primary_anchor_plus_one_cheap_support": False,
        "strong_primary_anchor_plus_two_cheap_supports": False,
        "strong_primary_anchor_plus_cheap_sensor_vision_specialist": False,
        "strong_primary_anchor_plus_cheap_paramedic_or_engineer": False,
        "strong_primary_anchor_plus_cheap_minelayer_or_deployable": False,
        "budget_primary_anchor_plus_one_cheap_support": False,
        "budget_primary_anchor_plus_two_cheap_supports": False,
        "budget_primary_anchor_plus_cheap_sensor_vision_specialist": False,
        "budget_primary_anchor_plus_cheap_paramedic_or_engineer": False,
        "budget_primary_anchor_plus_cheap_minelayer_or_deployable": False,
        "aro_anchor_plus_one_cheap_defender": False,
        "aro_anchor_plus_two_cheap_defenders": False,
        "aro_anchor_plus_minelayer": False,
        "aro_anchor_plus_sensor_or_decoy": False,
        "strong_aro_anchor_plus_one_cheap_defender": False,
        "strong_aro_anchor_plus_two_cheap_defenders": False,
        "strong_aro_anchor_plus_minelayer": False,
        "strong_aro_anchor_plus_sensor_or_decoy": False,
        "budget_aro_anchor_plus_one_cheap_defender": False,
        "budget_aro_anchor_plus_two_cheap_defenders": False,
        "budget_aro_anchor_plus_minelayer": False,
        "budget_aro_anchor_plus_sensor_or_decoy": False,
        "midfield_anchor_plus_cheap_sensor_vision_specialist": False,
        "midfield_anchor_plus_cheap_hacker_or_repeater": False,
        "midfield_anchor_plus_cheap_paramedic_or_engineer": False,
        "midfield_anchor_plus_deployable_support": False,
        "elite_vita_anchor_plus_doctor": False,
        "elite_vita_anchor_plus_good_doctor": False,
        "elite_vita_anchor_plus_tacaware_doctor": False,
        "short_assault_plus_short_range_defense": False,
        "midfield_assault_plus_short_range_defense": False,
        "long_active_plus_short_or_mid_defense": False,
        "tag_plus_cheap_sensor_specialist_fast_rem": False,
        "tag_plus_pathfinder_style_support": False,
        "tag_plus_real_engineer": False,
        "tag_plus_cheap_repeater_specialist": False,
        "tag_plus_cheap_order_specialist": False,
        "tag_plus_elite_close_support": False,
        "ft_master_plus_bracket_target": False,
        "ft_master_plus_cheap_bracket_target": False,
        "ft_master_plus_two_bracket_targets": False,
        "expensive_support_for_cheap_anchor": 0,
        "expensive_utility_for_cheap_anchor": 0,
        "expensive_doctor_or_paramedic_for_nonelite_anchor": 0,
        "expensive_support_in_duo_without_elite_target": 0,
        "expensive_support_member_over_22_without_target_35_plus": 0,
        "tag_plus_second_active_gunfighter": 0,
        "tag_plus_non_tag_high_burst_attacker": 0,
        "tag_plus_fast_rem_active_gunfighter": 0,
        "tag_plus_competing_active_gunfighter": 0,
        "tag_plus_fast_active_rem_competitor": 0,
        "tag_plus_mimetism_rem_active_competitor": 0,
        "tag_support_without_real_support": False,
        "ft_master_without_bracket_target": 0,
        "ft_master_with_non_target_partner_only": 0,
        "command_piece_without_command_shell": 0,
        "static_long_aro_plus_active_anchor": False,
        "static_long_aro_plus_forward_active_conflict": False,
        "static_aro_plus_mobile_order_piece": 0,
        "static_aro_plus_mobile_specialist": 0,
        "short_assault_plus_static_long_aro": False,
        "long_range_aro_plus_mobile_specialist": 0,
        "long_range_aro_plus_order_hungry_piece": 0,
        "mobile_specialist_with_static_aro_anchor": 0,
        "weak_aro_anchor_plan_penalty": False,
        "weak_active_anchor_plan_penalty": False,
        "budget_aro_anchor_plan_penalty": False,
        "budget_active_anchor_plan_penalty": False,
        "static_aro_plus_midfield_assault_conflict": False,
        "static_aro_plus_forward_assault_duo": False,
        "sniper_aro_plus_close_assault_without_shared_support": False,
        "hacker_in_fireteam_without_clear_payoff": 0,
        "hacker_without_good_gun_or_repeater_network": 0,
        "hacker_only_gets_fireteam_sd": 0,
        "second_hacker_in_fireteam": 0,
        "duplicate_same_vision_control_type": 0,
        "vision_control_in_static_aro_plan": False,
        "vision_control_without_active_or_specialist_plan": False,
        "expensive_short_range_filler_in_aro_team": 0,
        "expensive_ft_bonus_only_member": 0,
        "expensive_member_only_adds_short_range": 0,
    }
    _add_ft_master_efficiency_advantages(candidates, advantages)
    _add_posture_efficiency_advantages(candidates, advantages)
    _add_global_tag_pairing_advantages(candidates, advantages)
    _add_anchor_quality_plan_penalties(candidates, primary_plan, advantages)
    _add_hacker_efficiency_advantages(candidates, primary_plan, advantages)
    _add_vision_efficiency_advantages(candidates, primary_plan, advantages)
    _add_expensive_filler_efficiency_advantages(candidates, primary_plan, advantages)
    _add_elite_vita_doctor_efficiency_advantages(candidates, advantages)
    if primary_plan in {"long_range_active_gunfighting", "specialist_attack_package", "budget_long_range_active_gunfighting"}:
        _add_primary_anchor_efficiency_advantages(candidates, advantages)
    if primary_plan in {"reactive_aro_anchor", "budget_reactive_aro_anchor"}:
        _add_aro_anchor_efficiency_advantages(candidates, advantages)
    if primary_plan in {"midfield_assault", "budget_midfield_assault", "short_range_assault"}:
        _add_midfield_anchor_efficiency_advantages(candidates, advantages)
    if primary_plan == "tag_support":
        _add_tag_efficiency_advantages(candidates, advantages)
    if primary_plan != "command_shell":
        advantages["command_piece_without_command_shell"] = sum(
            _is_command_piece(candidate.row) for candidate in candidates
        )
    return advantages


def _add_primary_anchor_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    anchor = _best_primary_active_anchor(candidates)
    if anchor is None:
        return
    support_indexes = [
        index for index, candidate in enumerate(candidates) if candidate is not anchor
    ]
    support_candidates = [candidates[index] for index in support_indexes]
    cheap_support_count = sum(_candidate_is_cheap_support(candidate) for candidate in support_candidates)
    prefix = "strong_primary_anchor" if _candidate_is_primary_active_piece(anchor) else "budget_primary_anchor"
    advantages["primary_anchor_plus_one_cheap_support"] = cheap_support_count >= 1
    advantages[f"{prefix}_plus_one_cheap_support"] = cheap_support_count >= 1
    advantages["primary_anchor_plus_two_cheap_supports"] = cheap_support_count >= 2
    advantages[f"{prefix}_plus_two_cheap_supports"] = cheap_support_count >= 2
    cheap_sensor_vision_specialist = any(
        _candidate_is_cheap_sensor_vision_specialist(candidate) for candidate in support_candidates
    )
    advantages["primary_anchor_plus_cheap_sensor_vision_specialist"] = cheap_sensor_vision_specialist
    advantages[f"{prefix}_plus_cheap_sensor_vision_specialist"] = cheap_sensor_vision_specialist
    cheap_paramedic_or_engineer = any(
        _candidate_is_cheap_paramedic_or_engineer(candidate) for candidate in support_candidates
    )
    advantages["primary_anchor_plus_cheap_paramedic_or_engineer"] = cheap_paramedic_or_engineer
    advantages[f"{prefix}_plus_cheap_paramedic_or_engineer"] = cheap_paramedic_or_engineer
    cheap_minelayer_or_deployable = any(
        _candidate_has_cheap_minelayer_or_deployable(candidate) for candidate in support_candidates
    )
    advantages["primary_anchor_plus_cheap_minelayer_or_deployable"] = cheap_minelayer_or_deployable
    advantages[f"{prefix}_plus_cheap_minelayer_or_deployable"] = cheap_minelayer_or_deployable
    advantages["long_active_plus_short_or_mid_defense"] = any(
        _candidate_has_short_or_mid_defense(candidate) for candidate in support_candidates
    )
    _add_expensive_support_efficiency_penalties(anchor, support_candidates, advantages)


def _add_aro_anchor_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    anchor = _best_primary_aro_anchor(candidates)
    if anchor is None:
        return
    support_candidates = [candidate for candidate in candidates if candidate is not anchor]
    cheap_defender_count = sum(_candidate_is_cheap_defender(candidate) for candidate in support_candidates)
    prefix = "strong_aro_anchor" if _candidate_is_primary_aro_piece(anchor) else "budget_aro_anchor"
    advantages["aro_anchor_plus_one_cheap_defender"] = cheap_defender_count >= 1
    advantages[f"{prefix}_plus_one_cheap_defender"] = cheap_defender_count >= 1
    advantages["aro_anchor_plus_two_cheap_defenders"] = cheap_defender_count >= 2
    advantages[f"{prefix}_plus_two_cheap_defenders"] = cheap_defender_count >= 2
    cheap_minelayer = any(
        _row_points(candidate.row) <= 18 and _has_minelayer_or_mine_dispenser(candidate.row)
        for candidate in support_candidates
    )
    advantages["aro_anchor_plus_minelayer"] = cheap_minelayer
    advantages[f"{prefix}_plus_minelayer"] = cheap_minelayer
    cheap_sensor_or_decoy = any(
        _row_points(candidate.row) <= 18 and (_has_sensor(candidate.row) or _has_decoy(candidate.row))
        for candidate in support_candidates
    )
    advantages["aro_anchor_plus_sensor_or_decoy"] = cheap_sensor_or_decoy
    advantages[f"{prefix}_plus_sensor_or_decoy"] = cheap_sensor_or_decoy
    _add_expensive_support_efficiency_penalties(anchor, support_candidates, advantages)


def _add_midfield_anchor_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    anchor = _best_midfield_anchor(candidates)
    if anchor is None:
        return
    support_indexes = [
        index for index, candidate in enumerate(candidates) if candidate is not anchor
    ]
    support_candidates = [candidates[index] for index in support_indexes]
    advantages["midfield_anchor_plus_cheap_sensor_vision_specialist"] = any(
        _candidate_is_cheap_sensor_vision_specialist(candidate) for candidate in support_candidates
    )
    advantages["midfield_anchor_plus_cheap_hacker_or_repeater"] = any(
        _row_points(candidate.row) <= 18
        and (
            _has_pitcher_or_repeater(candidate.row)
            or _hacker_good_in_fireteam(candidates, index, "midfield_assault")
        )
        and not _candidate_is_primary_active_piece(candidate)
        for index, candidate in zip(support_indexes, support_candidates, strict=True)
    )
    advantages["midfield_anchor_plus_cheap_paramedic_or_engineer"] = any(
        _candidate_is_cheap_paramedic_or_engineer(candidate) for candidate in support_candidates
    )
    advantages["midfield_anchor_plus_deployable_support"] = any(
        _row_points(candidate.row) <= 18 and _has_deployable_defense(candidate.row)
        for candidate in support_candidates
    )
    advantages["short_assault_plus_short_range_defense"] = _candidate_is_short_range_assault_piece(anchor) and any(
        _candidate_has_short_or_mid_defense(candidate) for candidate in support_candidates
    )
    advantages["midfield_assault_plus_short_range_defense"] = _candidate_is_midfield_assault_piece(anchor) and any(
        _candidate_has_short_or_mid_defense(candidate) for candidate in support_candidates
    )
    _add_expensive_support_efficiency_penalties(anchor, support_candidates, advantages)


def _add_elite_vita_doctor_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    has_elite_vita = any(_candidate_is_elite_vita_anchor(candidate) for candidate in candidates)
    doctors = [candidate for candidate in candidates if _has_doctor_or_paramedic(candidate.row)]
    if not has_elite_vita or not doctors:
        return
    advantages["elite_vita_anchor_plus_doctor"] = True
    advantages["elite_vita_anchor_plus_good_doctor"] = any(
        _row_points(candidate.row) >= 18
        or "reroll" in _row_text(candidate.row)
        or "doctor plus" in _row_text(candidate.row)
        or "doctor 2w" in _row_text(candidate.row)
        for candidate in doctors
    )
    advantages["elite_vita_anchor_plus_tacaware_doctor"] = any(
        _has_tactical_awareness(candidate.row) for candidate in doctors
    )


def _add_tag_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    tag = _best_tag_anchor(candidates)
    if tag is None:
        return
    support_candidates = [candidate for candidate in candidates if candidate is not tag]
    support_piece_count = 0
    real_engineer_count = 0
    for candidate in support_candidates:
        if _candidate_is_tag_support_piece(candidate):
            support_piece_count += 1
        if _candidate_is_cheap_sensor_specialist_fast_rem(candidate):
            advantages["tag_plus_cheap_sensor_specialist_fast_rem"] = True
        if _candidate_is_pathfinder_style_tag_support(candidate):
            advantages["tag_plus_pathfinder_style_support"] = True
        if _has_real_engineer(candidate.row):
            real_engineer_count += 1
            advantages["tag_plus_real_engineer"] = True
        if _candidate_is_cheap_repeater_specialist(candidate):
            advantages["tag_plus_cheap_repeater_specialist"] = True
        if _candidate_is_cheap_order_specialist(candidate):
            advantages["tag_plus_cheap_order_specialist"] = True
        if _candidate_is_elite_close_support(candidate):
            advantages["tag_plus_elite_close_support"] = True
    advantages["tag_support_without_real_support"] = support_piece_count == 0 and real_engineer_count == 0


def _add_global_tag_pairing_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    if not any(_is_tag_profile(candidate.row) for candidate in candidates):
        return
    for candidate in candidates:
        if _is_tag_profile(candidate.row):
            continue
        if _candidate_is_competing_active_tag_partner(candidate):
            advantages["tag_plus_competing_active_gunfighter"] = (
                int(advantages["tag_plus_competing_active_gunfighter"]) + 1
            )
            advantages["tag_plus_second_active_gunfighter"] = (
                int(advantages["tag_plus_second_active_gunfighter"]) + 1
            )
        if _candidate_is_non_tag_high_burst_attacker(candidate):
            advantages["tag_plus_non_tag_high_burst_attacker"] = (
                int(advantages["tag_plus_non_tag_high_burst_attacker"]) + 1
            )
        if _has_fast_remote_partner_member(candidate) and _candidate_is_primary_active_candidate(candidate):
            advantages["tag_plus_fast_rem_active_gunfighter"] = (
                int(advantages["tag_plus_fast_rem_active_gunfighter"]) + 1
            )
            advantages["tag_plus_fast_active_rem_competitor"] = (
                int(advantages["tag_plus_fast_active_rem_competitor"]) + 1
            )
        if _candidate_is_mimetism_minus_6_rem(candidate) and _candidate_is_primary_active_candidate(candidate):
            advantages["tag_plus_mimetism_rem_active_competitor"] = (
                int(advantages["tag_plus_mimetism_rem_active_competitor"]) + 1
            )
        if _candidate_is_pathfinder_style_tag_support(candidate):
            advantages["tag_plus_pathfinder_style_support"] = True


def _add_ft_master_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    for master_index, master_candidate in enumerate(candidates):
        if not _ft_master_target_terms(master_candidate.row):
            continue
        target_indexes = _ft_master_bracket_target_indexes(candidates, master_index)
        if not target_indexes:
            advantages["ft_master_without_bracket_target"] = int(advantages["ft_master_without_bracket_target"]) + 1
            if len(candidates) > 1:
                advantages["ft_master_with_non_target_partner_only"] = (
                    int(advantages["ft_master_with_non_target_partner_only"]) + 1
                )
            continue
        advantages["ft_master_plus_bracket_target"] = True
        if any(0 < _row_points(candidates[target_index].row) <= 10 for target_index in target_indexes):
            advantages["ft_master_plus_cheap_bracket_target"] = True
        if len(target_indexes) >= 2:
            advantages["ft_master_plus_two_bracket_targets"] = True


def _add_posture_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    static_aros = [candidate for candidate in candidates if _candidate_is_static_aro(candidate)]
    static_long_aros = [candidate for candidate in candidates if _candidate_is_static_long_range_aro(candidate)]
    forward_assaults = [candidate for candidate in candidates if _candidate_is_forward_assault(candidate)]
    if static_aros and forward_assaults:
        if len(candidates) == 2:
            advantages["static_aro_plus_forward_assault_duo"] = True
        else:
            advantages["static_aro_plus_midfield_assault_conflict"] = True
    if static_long_aros and any(_candidate_is_primary_active_piece(candidate) for candidate in candidates):
        advantages["static_long_aro_plus_active_anchor"] = True
    if static_long_aros and any(_candidate_is_forward_active_piece(candidate) for candidate in candidates):
        advantages["static_long_aro_plus_forward_active_conflict"] = True
    if static_long_aros and any(_candidate_is_short_range_assault_piece(candidate) for candidate in candidates):
        advantages["short_assault_plus_static_long_aro"] = True
    for candidate in candidates:
        if any(candidate is static_candidate for static_candidate in static_aros):
            continue
        if static_aros and _candidate_is_mobile_order_piece(candidate):
            advantages["static_aro_plus_mobile_order_piece"] = (
                int(advantages["static_aro_plus_mobile_order_piece"]) + 1
            )
        if static_aros and _candidate_is_mobile_specialist(candidate):
            advantages["static_aro_plus_mobile_specialist"] = (
                int(advantages["static_aro_plus_mobile_specialist"]) + 1
            )
            advantages["mobile_specialist_with_static_aro_anchor"] = (
                int(advantages["mobile_specialist_with_static_aro_anchor"]) + 1
            )
        if static_long_aros and _candidate_is_mobile_specialist(candidate):
            advantages["long_range_aro_plus_mobile_specialist"] = (
                int(advantages["long_range_aro_plus_mobile_specialist"]) + 1
            )
        if static_long_aros and (_has_tactical_awareness(candidate.row) or _has_nco(candidate.row)):
            advantages["long_range_aro_plus_order_hungry_piece"] = (
                int(advantages["long_range_aro_plus_order_hungry_piece"]) + 1
            )
    if any(_candidate_has_sniper_family_weapon(candidate) for candidate in static_aros) and any(
        _candidate_is_short_range_assault_piece(candidate) for candidate in forward_assaults
    ):
        advantages["sniper_aro_plus_close_assault_without_shared_support"] = not any(
            _candidate_is_cheap_sensor_vision_specialist(candidate)
            or _candidate_has_cheap_minelayer_or_deployable(candidate)
            for candidate in candidates
            if candidate not in static_aros and candidate not in forward_assaults
        )


def _add_anchor_quality_plan_penalties(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
    advantages: dict[str, bool | int],
) -> None:
    advantages["weak_active_anchor_plan_penalty"] = primary_plan == "budget_long_range_active_gunfighting" and any(
        _candidate_is_weak_active_piece(candidate) for candidate in candidates
    )
    advantages["weak_aro_anchor_plan_penalty"] = primary_plan == "budget_reactive_aro_anchor" and any(
        _candidate_is_weak_aro_piece(candidate) for candidate in candidates
    )
    advantages["budget_active_anchor_plan_penalty"] = primary_plan == "budget_long_range_active_gunfighting"
    advantages["budget_aro_anchor_plan_penalty"] = primary_plan == "budget_reactive_aro_anchor"


def _add_hacker_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
    advantages: dict[str, bool | int],
) -> None:
    hacker_indexes = [
        index for index, candidate in enumerate(candidates) if _is_hacker(candidate.row)
    ]
    if len(hacker_indexes) >= 2:
        advantages["second_hacker_in_fireteam"] = len(hacker_indexes) - 1
    for index in hacker_indexes:
        if _hacker_good_in_fireteam(candidates, index, primary_plan):
            continue
        advantages["hacker_in_fireteam_without_clear_payoff"] = (
            int(advantages["hacker_in_fireteam_without_clear_payoff"]) + 1
        )
        if not _hacker_has_good_gun_or_repeater_network(candidates, index):
            advantages["hacker_without_good_gun_or_repeater_network"] = (
                int(advantages["hacker_without_good_gun_or_repeater_network"]) + 1
            )
        if _hacker_only_gets_fireteam_sd(candidates[index]):
            advantages["hacker_only_gets_fireteam_sd"] = (
                int(advantages["hacker_only_gets_fireteam_sd"]) + 1
            )


def _add_vision_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
    advantages: dict[str, bool | int],
) -> None:
    vision_type_counts: Counter[str] = Counter()
    for candidate in candidates:
        vision_type_counts.update(_vision_control_types(candidate.row))
    duplicate_count = sum(max(0, count - 1) for count in vision_type_counts.values())
    if duplicate_count:
        advantages["duplicate_same_vision_control_type"] = duplicate_count
    if not vision_type_counts:
        return
    active_or_specialist_plans = {
        "long_range_active_gunfighting",
        "budget_long_range_active_gunfighting",
        "midfield_assault",
        "budget_midfield_assault",
        "short_range_assault",
        "specialist_attack_package",
    }
    if primary_plan not in active_or_specialist_plans:
        advantages["vision_control_without_active_or_specialist_plan"] = True
    if primary_plan in {"reactive_aro_anchor", "budget_reactive_aro_anchor"}:
        advantages["vision_control_in_static_aro_plan"] = True


def _add_expensive_filler_efficiency_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
    advantages: dict[str, bool | int],
) -> None:
    for index, _candidate in enumerate(candidates):
        if primary_plan in {"reactive_aro_anchor", "budget_reactive_aro_anchor"} and (
            _candidate_is_expensive_short_range_filler(candidates, index)
        ):
            advantages["expensive_short_range_filler_in_aro_team"] = (
                int(advantages["expensive_short_range_filler_in_aro_team"]) + 1
            )
        if _candidate_is_expensive_ft_bonus_only_member(candidates, index, primary_plan):
            advantages["expensive_ft_bonus_only_member"] = (
                int(advantages["expensive_ft_bonus_only_member"]) + 1
            )
        if _candidate_is_expensive_member_only_adds_short_range(candidates, index, primary_plan):
            advantages["expensive_member_only_adds_short_range"] = (
                int(advantages["expensive_member_only_adds_short_range"]) + 1
            )


def _add_expensive_support_efficiency_penalties(
    anchor: FireteamCandidate,
    support_candidates: Sequence[FireteamCandidate],
    advantages: dict[str, bool | int],
) -> None:
    for candidate in support_candidates:
        if not _candidate_is_expensive_support(candidate):
            continue
        if _row_points(anchor.row) < 30:
            advantages["expensive_support_for_cheap_anchor"] = int(advantages["expensive_support_for_cheap_anchor"]) + 1
        if _row_points(anchor.row) < 30 and _candidate_has_utility_support(candidate):
            advantages["expensive_utility_for_cheap_anchor"] = (
                int(advantages["expensive_utility_for_cheap_anchor"]) + 1
            )
        if _has_doctor_or_paramedic(candidate.row) and not _candidate_is_elite_or_apex_anchor(anchor):
            advantages["expensive_doctor_or_paramedic_for_nonelite_anchor"] = (
                int(advantages["expensive_doctor_or_paramedic_for_nonelite_anchor"]) + 1
            )
        if not _candidate_is_elite_or_apex_anchor(anchor):
            advantages["expensive_support_member_over_22_without_target_35_plus"] = (
                int(advantages["expensive_support_member_over_22_without_target_35_plus"]) + 1
            )
        if len(support_candidates) == 1 and not _candidate_is_elite_or_apex_anchor(anchor):
            advantages["expensive_support_in_duo_without_elite_target"] = (
                int(advantages["expensive_support_in_duo_without_elite_target"]) + 1
            )


def _off_plan_penalty_advantages(
    candidates: Sequence[FireteamCandidate],
    primary_plan: str,
) -> dict[str, bool | float]:
    if not primary_plan:
        return {}
    unsupported_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if not _candidate_supports_primary_plan(candidates, index, primary_plan)
    }
    active_plan = primary_plan in {
        "long_range_active_gunfighting",
        "midfield_assault",
        "short_range_assault",
        "specialist_attack_package",
    }
    hacker_count = sum(_is_hacker(candidate.row) for candidate in candidates)
    midfield_plan_long_active_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if primary_plan == "midfield_assault"
        and _candidate_has_long_range_active_weapon(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
    }
    return {
        "expensive_member_not_supporting_primary_plan": sum(
            _row_points(candidate.row) >= 24 for index, candidate in enumerate(candidates) if index in unsupported_indexes
        ),
        "command_piece_not_in_command_shell": sum(
            primary_plan != "command_shell"
            and _is_command_piece(candidate.row)
            and index in unsupported_indexes
            for index, candidate in enumerate(candidates)
        ),
        "secondary_active_not_supporting_primary_plan": sum(
            _candidate_is_secondary_active_piece(candidate) and index in unsupported_indexes
            for index, candidate in enumerate(candidates)
        ),
        "extra_specialist_not_supporting_primary_plan": sum(
            _is_specialist_row(candidate.row) and index in unsupported_indexes
            for index, candidate in enumerate(candidates)
        ),
        "second_vision_control_same_type": _redundant_role_count(
            candidates,
            lambda candidate: _has_vision_control(candidate.row),
        ),
        "second_hacker_without_repeater_network_plan": (
            max(0, hacker_count - 1)
            if primary_plan not in {"utility_delivery_package", "tag_support", "midfield_assault"}
            else 0
        ),
        "second_doctor_or_paramedic": _redundant_role_count(
            candidates,
            lambda candidate: _has_doctor_or_paramedic(candidate.row),
        ),
        "second_engineer_or_gizmokit": _redundant_role_count(
            candidates,
            lambda candidate: _has_engineer_or_gizmokit(candidate.row),
        ),
        "second_primary_active_same_range": _duplicate_attack_range_count(
            candidates,
            _candidate_is_primary_active_piece,
        ),
        "second_primary_aro_same_range": _duplicate_attack_range_count(
            candidates,
            _candidate_is_primary_aro_piece,
        ),
        "expensive_support_without_target": _has_expensive_support_without_target(candidates),
        "long_range_aro_in_active_plan_without_defensive_role": (
            active_plan and _has_long_range_aro_in_active_plan_without_defensive_role(candidates)
        ),
        "long_range_active_in_midfield_plan": len(midfield_plan_long_active_indexes),
        "weak_long_range_active_in_midfield_plan": sum(
            _candidate_is_weak_active_piece(candidate)
            for index, candidate in enumerate(candidates)
            if index in midfield_plan_long_active_indexes
        ),
        "nonelite_long_range_active_in_midfield_plan": sum(
            not _candidate_is_elite_or_apex_anchor(candidate)
            for index, candidate in enumerate(candidates)
            if index in midfield_plan_long_active_indexes
        ),
        "active_piece_in_cheap_dz_defense_plan": primary_plan == "cheap_dz_defense"
        and any(_candidate_has_active_attack(candidate) for candidate in candidates),
    }


def _has_duo_utility_plan(
    candidates: Sequence[FireteamCandidate],
    utility_predicate,
) -> bool:
    if len(candidates) != 2:
        return False
    for utility_index, utility_candidate in enumerate(candidates):
        if not utility_predicate(utility_candidate.row):
            continue
        if any(
            partner_index != utility_index and _is_cheap_duo_utility_partner(partner)
            for partner_index, partner in enumerate(candidates)
        ):
            return True
    return False


def _is_cheap_duo_utility_partner(candidate: FireteamCandidate) -> bool:
    points = _row_points(candidate.row)
    return (
        0 < points <= 10
        or _is_cheap_dz_defense_shell(candidate)
        or (0 < points <= CHEAP_SUPPORT_POINTS and _is_specialist_row(candidate.row))
    )


def _candidate_has_supporting_partner(
    candidates: Sequence[FireteamCandidate],
    focal_index: int,
    primary_plan: str,
) -> bool:
    return any(
        index != focal_index and _candidate_supports_primary_plan(candidates, index, primary_plan)
        for index, _candidate in enumerate(candidates)
    )


def _candidate_supports_primary_plan(
    candidates: Sequence[FireteamCandidate],
    index: int,
    primary_plan: str,
) -> bool:
    candidate = candidates[index]
    row = candidate.row
    if primary_plan == "long_range_active_gunfighting":
        return (
            _candidate_is_primary_long_active_piece(candidate)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _has_sensor(row)
            or _has_vision_control(row)
            or _has_deployable_defense(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _candidate_is_engineer_support_for_anchor(candidates, index)
            or _has_order_bonus(row)
        )
    if primary_plan == "budget_long_range_active_gunfighting":
        return (
            _candidate_is_budget_long_active_piece(candidate)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _has_sensor(row)
            or _has_vision_control(row)
            or _has_deployable_defense(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _candidate_is_engineer_support_for_anchor(candidates, index)
        )
    if primary_plan == "midfield_assault":
        return (
            _candidate_is_midfield_assault_piece(candidate)
            or _is_specialist_attacker_candidate(candidate)
            or _has_vision_control(row)
            or _has_sensor(row)
            or _has_deployable_defense(row)
            or _is_cheap_specialist(row)
            or _candidate_is_repeater_or_hacker_support(candidates, index)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _candidate_is_engineer_support_for_anchor(candidates, index)
        )
    if primary_plan == "budget_midfield_assault":
        return (
            _candidate_is_budget_midfield_assault_piece(candidate)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _has_sensor(row)
            or _has_vision_control(row)
            or _has_deployable_defense(row)
            or _has_pitcher_or_repeater(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _candidate_is_engineer_support_for_anchor(candidates, index)
        )
    if primary_plan == "short_range_assault":
        return (
            _candidate_is_short_range_assault_piece(candidate)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _has_vision_control(row)
            or _has_smoke_or_eclipse(row)
            or _has_deployable_defense(row)
            or _has_sensor(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
        )
    if primary_plan == "reactive_aro_anchor":
        return (
            _candidate_is_primary_aro_piece(candidate)
            or _has_minelayer_or_mine_dispenser(row)
            or _has_deployable_defense(row)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _has_number_two(row)
            or _has_sensor(row)
        )
    if primary_plan == "budget_reactive_aro_anchor":
        return (
            _candidate_is_budget_aro_piece(candidate)
            or _has_minelayer_or_mine_dispenser(row)
            or _has_deployable_defense(row)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _has_number_two(row)
            or _has_sensor(row)
        )
    if primary_plan == "cheap_dz_defense":
        return (
            _is_cheap_filler(row)
            or _has_minelayer_or_mine_dispenser(row)
            or _has_deployable_defense(row)
            or _has_decoy(row)
            or _is_cheap_specialist(row)
            or _has_direct_template_weapon(row)
            or _candidate_is_low_cost_aro_piece(candidate)
        )
    if primary_plan == "command_shell":
        return (
            _is_command_piece(row)
            or _has_decoy(row)
            or _has_chain_of_command(row)
            or _is_ft_master_regularized_target(candidates, index)
            or _is_cheap_ft_master_regularized_target(candidates, index)
            or _is_ft_master_bracket_target(candidates, index)
            or _has_minelayer_or_mine_dispenser(row)
            or _hacker_good_in_fireteam(candidates, index, primary_plan)
            or _candidate_is_cheap_defender(candidate)
        )
    if primary_plan == "tag_support":
        return (
            _is_tag_or_big_str(row)
            or _has_real_engineer(row)
            or _candidate_is_tag_support_piece(candidate)
            or _candidate_is_repeater_or_hacker_support(candidates, index)
        )
    if primary_plan == "specialist_attack_package":
        return (
            _is_specialist_attacker_candidate(candidate)
            or _is_cheap_filler(row)
            or _is_cheap_specialist(row)
            or _has_sensor(row)
            or _has_vision_control(row)
            or _has_deployable_defense(row)
            or _candidate_is_doctor_support_for_anchor(candidates, index)
            or _candidate_is_engineer_support_for_anchor(candidates, index)
        )
    if primary_plan in {"mixed_active_reactive_anchor", "double_threat_gunfighting"}:
        return (
            _candidate_has_good_attack(candidate)
            or _candidate_is_midfield_assault_piece(candidate)
            or _candidate_is_short_range_assault_piece(candidate)
            or _candidate_has_generic_support_role(candidates, index)
        )
    if primary_plan == "utility_delivery_package":
        return (
            _has_vision_control(row)
            or _has_pitcher_or_repeater(row)
            or _hacker_good_in_fireteam(candidates, index, primary_plan)
            or _is_cheap_duo_utility_partner(candidate)
            or _is_cheap_specialist(row)
        )
    return False


def _candidate_has_generic_support_role(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    row = candidates[index].row
    return (
        _is_cheap_filler(row)
        or _is_cheap_specialist(row)
        or _has_sensor(row)
        or _has_vision_control(row)
        or _has_deployable_defense(row)
        or _has_minelayer_or_mine_dispenser(row)
        or _candidate_is_doctor_support_for_anchor(candidates, index)
        or _candidate_is_engineer_support_for_anchor(candidates, index)
        or _candidate_is_repeater_or_hacker_support(candidates, index)
        or _has_order_bonus(row)
    )


def _candidate_is_primary_long_active_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_active_piece(candidate) and _candidate_has_long_range(candidate)


def _candidate_is_budget_long_active_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_is_budget_active_piece(candidate) and _candidate_has_long_range(candidate)


def _candidate_is_doctor_support_for_anchor(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    provider = candidates[index]
    return _has_doctor_or_paramedic(provider.row) and any(
        target_index != index and _candidate_is_elite_vita_anchor(target)
        for target_index, target in enumerate(candidates)
    )


def _candidate_is_engineer_support_for_anchor(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    provider = candidates[index]
    return _has_engineer_or_gizmokit(provider.row) and any(
        target_index != index and _has_str_profile(target.row)
        for target_index, target in enumerate(candidates)
    )


def _candidate_is_repeater_or_hacker_support(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    row = candidates[index].row
    if not (_is_hacker(row) or _has_pitcher_or_repeater(row) or _is_repeater_remote(row)):
        return False
    return any(
        other_index != index and (_is_hacker(other.row) or _has_pitcher_or_repeater(other.row))
        for other_index, other in enumerate(candidates)
    )


def _hacker_good_in_fireteam(
    candidates: Sequence[FireteamCandidate],
    index: int,
    primary_plan: str,
) -> bool:
    candidate = candidates[index]
    row = candidate.row
    if not _is_hacker(row):
        return False
    if _hacker_has_good_gun_or_repeater_network(candidates, index):
        return True
    if (
        _candidate_is_primary_active_piece(candidate)
        or _candidate_is_budget_active_piece(candidate)
        or _candidate_is_primary_midfield_assault_piece(candidate)
        or _candidate_is_budget_midfield_assault_piece(candidate)
    ):
        return True
    if _has_tinbot_protects_hacker(candidates) or _has_hacker_plus_firewall(candidates):
        return True
    return primary_plan in {"utility_delivery_package", "tag_support"} and _candidate_is_repeater_or_hacker_support(
        candidates,
        index,
    )


def _hacker_has_good_gun_or_repeater_network(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    candidate = candidates[index]
    row = candidate.row
    return (
        _candidate_has_good_attack(candidate)
        or _has_pitcher(row)
        or _has_deployable_repeater(row)
        or _has_hacker_plus_pitcher_or_repeater(candidates)
        or _has_repeater_remote_plus_hacker(candidates)
    )


def _hacker_only_gets_fireteam_sd(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return not (
        _candidate_has_good_attack(candidate)
        or _has_pitcher(row)
        or _has_deployable_repeater(row)
        or _has_sensor(row)
        or _has_vision_control(row)
        or _has_deployable_defense(row)
        or _has_minelayer_or_mine_dispenser(row)
        or _has_tinbot(row)
        or _has_chain_of_command(row)
        or _has_counterintelligence(row)
        or _has_order_bonus(row)
    )


def _candidate_has_long_range_active_weapon(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return _has_primary_active_weapon(row) and _has_long_range_weapon(row)


def _vision_control_types(row: Mapping[str, Any]) -> tuple[str, ...]:
    types: list[str] = []
    if _has_smoke(row):
        types.append("smoke")
    if _has_eclipse(row):
        types.append("eclipse")
    if _has_discoball(row):
        types.append("discoball")
    if _has_hacking_device_plus(row):
        types.append("hacking_device_plus")
    return tuple(types)


def _candidate_is_doctor_or_engineer_supporting_anchor(
    candidates: Sequence[FireteamCandidate],
    index: int,
) -> bool:
    return _candidate_is_doctor_support_for_anchor(candidates, index) or _candidate_is_engineer_support_for_anchor(
        candidates,
        index,
    )


def _candidate_is_expensive_short_range_filler(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    candidate = candidates[index]
    row = candidate.row
    return (
        _row_points(row) >= 22
        and not _candidate_is_primary_active_piece(candidate)
        and not _candidate_is_primary_aro_piece(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
        and not _candidate_is_doctor_or_engineer_supporting_anchor(candidates, index)
        and not _has_minelayer_or_mine_dispenser(row)
        and not _has_sensor(row)
    )


def _candidate_is_expensive_ft_bonus_only_member(
    candidates: Sequence[FireteamCandidate],
    index: int,
    primary_plan: str,
) -> bool:
    candidate = candidates[index]
    row = candidate.row
    return (
        bool(primary_plan)
        and _row_points(row) >= 22
        and not _candidate_supports_primary_plan(candidates, index, primary_plan)
        and not _candidate_has_good_attack(candidate)
        and not _candidate_has_utility_support(candidate)
    )


def _candidate_is_expensive_member_only_adds_short_range(
    candidates: Sequence[FireteamCandidate],
    index: int,
    primary_plan: str,
) -> bool:
    candidate = candidates[index]
    row = candidate.row
    return (
        bool(primary_plan)
        and _row_points(row) >= 22
        and _candidate_has_short_range(candidate)
        and not _candidate_supports_primary_plan(candidates, index, primary_plan)
        and not _candidate_is_primary_active_piece(candidate)
        and not _candidate_is_budget_active_piece(candidate)
        and not _candidate_is_primary_aro_piece(candidate)
        and not _candidate_is_budget_aro_piece(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
        and not _candidate_is_budget_midfield_assault_piece(candidate)
    )


def _candidate_is_elite_bodyguard(candidate: FireteamCandidate) -> bool:
    return (
        not _is_tag_profile(candidate.row)
        and (
            _is_elite_body(candidate.row)
            or _candidate_is_primary_aro_piece(candidate)
            or _candidate_is_elite_active_piece(candidate)
            or _candidate_is_midfield_assault_piece(candidate)
            or _candidate_is_short_range_assault_piece(candidate)
        )
    )


def _candidate_is_specialist_order_support(candidate: FireteamCandidate) -> bool:
    return not _is_tag_profile(candidate.row) and (
        _is_specialist_row(candidate.row) or _has_order_bonus(candidate.row)
    )


def _candidate_is_low_cost_aro_piece(candidate: FireteamCandidate) -> bool:
    return 0 < _row_points(candidate.row) <= 18 and not _candidate_is_long_range_only_aro(candidate) and (
        _candidate_is_primary_aro_piece(candidate)
        or _candidate_is_budget_aro_piece(candidate)
        or _candidate_has_reactive_attack(candidate)
        or _has_direct_template_weapon(candidate.row)
    )


def _is_cheap_filler(row: Mapping[str, Any]) -> bool:
    points = _row_points(row)
    return 0 < points <= 10


def _cheap_filler_count(candidates: Sequence[FireteamCandidate]) -> int:
    return sum(_is_cheap_filler(candidate.row) for candidate in candidates)


def _cheap_defensive_member_count(candidates: Sequence[FireteamCandidate]) -> int:
    return sum(_is_cheap_dz_defense_shell(candidate) for candidate in candidates)


def _is_cheap_specialist(row: Mapping[str, Any]) -> bool:
    points = _row_points(row)
    return 0 < points <= CHEAP_SUPPORT_POINTS and _is_specialist_row(row)


def _is_cheap_hacker(row: Mapping[str, Any]) -> bool:
    points = _row_points(row)
    return 0 < points <= 20 and _is_hacker(row)


def _candidate_is_cheap_support(candidate: FireteamCandidate) -> bool:
    return (
        0 < _row_points(candidate.row) <= 18
        and not _candidate_is_primary_active_piece(candidate)
        and not _candidate_is_budget_active_piece(candidate)
        and not _candidate_is_primary_aro_piece(candidate)
        and not _candidate_is_budget_aro_piece(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
        and not _candidate_is_budget_midfield_assault_piece(candidate)
    )


def _candidate_is_elite_or_apex_anchor(candidate: FireteamCandidate) -> bool:
    return (
        _row_points(candidate.row) >= 32
        or _candidate_is_elite_active_piece(candidate)
        or _candidate_is_tag_active_piece(candidate)
        or (_candidate_is_primary_aro_piece(candidate) and _row_points(candidate.row) >= 25)
        or _candidate_is_primary_midfield_assault_piece(candidate)
    )


def _candidate_is_cheap_sensor_vision_specialist(candidate: FireteamCandidate) -> bool:
    return (
        0 < _row_points(candidate.row) <= 18
        and _is_specialist_row(candidate.row)
        and (_has_sensor(candidate.row) or _has_vision_control(candidate.row))
    )


def _candidate_is_expensive_support(candidate: FireteamCandidate) -> bool:
    return (
        _row_points(candidate.row) >= 23
        and not _candidate_is_primary_active_piece(candidate)
        and not _candidate_is_primary_aro_piece(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
        and not _candidate_is_budget_midfield_assault_piece(candidate)
        and not _candidate_is_tag_active_piece(candidate)
        and _candidate_has_utility_support(candidate)
    )


def _candidate_has_utility_support(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _is_specialist_row(row)
        or _has_doctor_or_paramedic(row)
        or _has_engineer_or_gizmokit(row)
        or _has_sensor(row)
        or _has_vision_control(row)
        or _has_pitcher_or_repeater(row)
        or _has_order_bonus(row)
        or _has_chain_of_command(row)
        or _has_counterintelligence(row)
        or _has_decoy(row)
    )


def _candidate_is_cheap_paramedic_or_engineer(candidate: FireteamCandidate) -> bool:
    return 0 < _row_points(candidate.row) <= 18 and (
        _has_doctor_or_paramedic(candidate.row) or _has_engineer_or_gizmokit(candidate.row)
    )


def _candidate_has_cheap_minelayer_or_deployable(candidate: FireteamCandidate) -> bool:
    return 0 < _row_points(candidate.row) <= 18 and (
        _has_minelayer_or_mine_dispenser(candidate.row) or _has_deployable_defense(candidate.row)
    )


def _candidate_is_cheap_defender(candidate: FireteamCandidate) -> bool:
    return 0 < _row_points(candidate.row) <= 18 and (
        _is_cheap_dz_defense_shell(candidate)
        or _has_minelayer_or_mine_dispenser(candidate.row)
        or _has_deployable_defense(candidate.row)
        or _has_direct_template_weapon(candidate.row)
        or _candidate_is_low_cost_aro_piece(candidate)
        or _has_sensor(candidate.row)
        or _has_decoy(candidate.row)
    )


def _best_primary_active_anchor(candidates: Sequence[FireteamCandidate]) -> FireteamCandidate | None:
    anchors = [
        candidate
        for candidate in candidates
        if _candidate_is_primary_active_piece(candidate)
        or _candidate_is_budget_active_piece(candidate)
        or _candidate_is_primary_long_active_piece(candidate)
    ]
    return _best_anchor_candidate(anchors)


def _best_primary_aro_anchor(candidates: Sequence[FireteamCandidate]) -> FireteamCandidate | None:
    return _best_anchor_candidate(
        [
            candidate
            for candidate in candidates
            if _candidate_is_primary_aro_piece(candidate)
            or _candidate_is_budget_aro_piece(candidate)
        ]
    )


def _best_midfield_anchor(candidates: Sequence[FireteamCandidate]) -> FireteamCandidate | None:
    return _best_anchor_candidate(
        [
            candidate
            for candidate in candidates
            if _candidate_is_primary_midfield_assault_piece(candidate)
            or _candidate_is_budget_midfield_assault_piece(candidate)
            or _candidate_is_short_range_assault_piece(candidate)
        ]
    )


def _best_tag_anchor(candidates: Sequence[FireteamCandidate]) -> FireteamCandidate | None:
    return _best_anchor_candidate(
        [candidate for candidate in candidates if _candidate_is_tag_active_piece(candidate) or _is_tag_or_big_str(candidate.row)]
    )


def _best_anchor_candidate(candidates: Sequence[FireteamCandidate]) -> FireteamCandidate | None:
    if not candidates:
        return None
    return max(
        candidates,
        key=lambda candidate: (
            _candidate_is_elite_or_apex_anchor(candidate),
            _candidate_is_primary_active_piece(candidate) or _candidate_is_primary_aro_piece(candidate),
            _candidate_active_anchor_quality(candidate),
            _candidate_aro_anchor_quality(candidate),
            _candidate_midfield_assault_quality(candidate),
            _candidate_is_high_burst_active_piece(candidate),
            _row_points(candidate.row),
        ),
    )


def _candidate_is_tag_support_piece(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return any(
        (
            _has_real_engineer(row),
            _has_sensor(row) and _is_specialist_row(row),
            _has_pitcher_or_repeater(row) and not _candidate_is_active_anchor_candidate(candidate),
            _is_hacker(row) and not _candidate_is_active_anchor_candidate(candidate),
            _has_fast_remote_partner_member(candidate) and not _candidate_is_active_anchor_candidate(candidate),
            _is_cheap_specialist(row) and not _candidate_is_active_anchor_candidate(candidate),
        )
    )


def _candidate_is_bad_tag_partner(candidate: FireteamCandidate) -> bool:
    return _candidate_is_competing_active_tag_partner(candidate)


def _candidate_is_competing_active_tag_partner(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_active_candidate(candidate)
        and _candidate_is_high_burst_active_piece(candidate)
    )


def _candidate_is_non_tag_high_burst_attacker(candidate: FireteamCandidate) -> bool:
    return (
        not _is_tag_profile(candidate.row)
        and _candidate_is_primary_active_candidate(candidate)
        and _candidate_is_high_burst_active_piece(candidate)
    )


def _candidate_is_cheap_sensor_specialist_fast_rem(candidate: FireteamCandidate) -> bool:
    return (
        0 < _row_points(candidate.row) <= 18
        and _has_fast_remote_partner_member(candidate)
        and _has_sensor(candidate.row)
        and _is_specialist_row(candidate.row)
        and not _candidate_is_active_anchor_candidate(candidate)
    )


def _candidate_is_pathfinder_style_tag_support(candidate: FireteamCandidate) -> bool:
    return (
        _is_sensor_specialist_rem(candidate)
        and not _candidate_is_active_anchor_candidate(candidate)
    )


def _is_sensor_specialist_rem(candidate: FireteamCandidate) -> bool:
    return (
        _is_rem_profile(candidate.row)
        and not _is_tag_or_big_str(candidate.row)
        and _has_sensor(candidate.row)
        and _is_specialist_row(candidate.row)
    )


def _candidate_is_mimetism_minus_6_rem(candidate: FireteamCandidate) -> bool:
    text = _row_text(candidate.row)
    return _is_rem_profile(candidate.row) and ("mimetism 6" in text or "mimetism -6" in text)


def _candidate_is_cheap_repeater_specialist(candidate: FireteamCandidate) -> bool:
    return (
        0 < _row_points(candidate.row) <= 18
        and _is_specialist_row(candidate.row)
        and _has_pitcher_or_repeater(candidate.row)
        and not _candidate_is_active_anchor_candidate(candidate)
    )


def _candidate_is_cheap_order_specialist(candidate: FireteamCandidate) -> bool:
    return (
        0 < _row_points(candidate.row) <= 18
        and _is_specialist_row(candidate.row)
        and _has_order_bonus(candidate.row)
    )


def _candidate_is_elite_close_support(candidate: FireteamCandidate) -> bool:
    return (
        not _is_tag_profile(candidate.row)
        and _row_points(candidate.row) >= 25
        and not _candidate_is_primary_active_piece(candidate)
        and not _candidate_is_budget_active_piece(candidate)
        and not _candidate_is_primary_midfield_assault_piece(candidate)
        and not _candidate_is_budget_midfield_assault_piece(candidate)
        and (
            _candidate_is_short_range_assault_piece(candidate)
            or _has_smoke_eclipse_discoball_or_plus(candidate.row)
            or _is_specialist_row(candidate.row)
            or _has_defensive_utility(candidate.row)
        )
    )


def _primary_plan_for_threat_candidate(candidate: FireteamCandidate) -> str:
    if _candidate_is_primary_aro_piece(candidate):
        return "reactive_aro_anchor"
    if _candidate_is_midfield_assault_piece(candidate):
        return "midfield_assault"
    if _candidate_is_short_range_assault_piece(candidate):
        return "short_range_assault"
    return "long_range_active_gunfighting"


def _threats_are_redundant(left: FireteamCandidate, right: FireteamCandidate) -> bool:
    if _primary_attack_range_key(left.row) != _primary_attack_range_key(right.row):
        return False
    if _candidate_is_primary_aro_piece(left) != _candidate_is_primary_aro_piece(right):
        return False
    return bool(_premium_fireteam_weapon_bases(left.row) & _premium_fireteam_weapon_bases(right.row)) or (
        _candidate_is_primary_active_piece(left) == _candidate_is_primary_active_piece(right)
    )


def _redundant_role_count(
    candidates: Sequence[FireteamCandidate],
    predicate,
) -> int:
    return max(0, sum(1 for candidate in candidates if predicate(candidate)) - 1)


def _duplicate_attack_range_count(
    candidates: Sequence[FireteamCandidate],
    predicate,
) -> int:
    counts: dict[str, int] = {}
    for candidate in candidates:
        if not predicate(candidate):
            continue
        key = _primary_attack_range_key(candidate.row)
        counts[key] = counts.get(key, 0) + 1
    return sum(max(0, count - 1) for count in counts.values())


def _has_expensive_support_without_target(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _row_points(candidate.row) >= 20
        and (
            (_has_doctor_or_paramedic(candidate.row) and not _candidate_is_doctor_support_for_anchor(candidates, index))
            or (
                _has_engineer_or_gizmokit(candidate.row)
                and not _candidate_is_engineer_support_for_anchor(candidates, index)
            )
        )
        for index, candidate in enumerate(candidates)
    )


def _has_long_range_aro_in_active_plan_without_defensive_role(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _candidate_is_primary_aro_piece(candidate)
        and _candidate_has_long_range(candidate)
        and not _has_deployable_defense(candidate.row)
        and not _has_minelayer_or_mine_dispenser(candidate.row)
        for candidate in candidates
    )


def _candidate_is_static_aro(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_aro_piece(candidate) and (
        _has_unrestricted_reactive_conversion_skill(candidate.row)
        or _candidate_has_sniper_family_weapon(candidate)
    )


def _candidate_is_static_long_range_aro(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_aro_piece(candidate)
        and _candidate_has_long_range(candidate)
        and (
            _candidate_has_sniper_family_weapon(candidate)
            or _candidate_has_missile_launcher(candidate)
            or _candidate_has_feuerbach(candidate)
            or _has_unrestricted_reactive_conversion_skill(candidate.row)
        )
    )


def _candidate_is_forward_assault(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
    ) and (
        _candidate_is_primary_active_piece(candidate)
        or _is_specialist_attacker_candidate(candidate)
    )


def _candidate_is_forward_active_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_active_piece(candidate) and (
        _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
        or not _candidate_has_long_range(candidate)
    )


def _candidate_has_sniper_family_weapon(candidate: FireteamCandidate) -> bool:
    return _row_weapon_has_any_term(
        candidate.row,
        ("sniper rifle",),
        include_disposable=False,
    )


def _candidate_has_missile_launcher(candidate: FireteamCandidate) -> bool:
    return _row_weapon_has_any_term(
        candidate.row,
        ("missile launcher",),
        include_disposable=False,
    )


def _candidate_has_feuerbach(candidate: FireteamCandidate) -> bool:
    return _row_weapon_has_any_term(
        candidate.row,
        ("feuerbach",),
        include_disposable=False,
    )


def _candidate_is_mobile_order_piece(candidate: FireteamCandidate) -> bool:
    return (
        _has_fast_remote_partner_member(candidate)
        or _has_tactical_awareness(candidate.row)
        or _has_nco(candidate.row)
        or _candidate_is_mobile_specialist(candidate)
    )


def _candidate_is_mobile_specialist(candidate: FireteamCandidate) -> bool:
    return _is_specialist_row(candidate.row) and (
        _row_score(candidate.row, "move_first") >= 6
        or _has_deployment_advantage(candidate.row)
        or _has_superjump_or_climbing(candidate.row)
        or _has_fast_remote_partner_member(candidate)
    )


def _candidate_has_short_or_mid_defense(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _has_direct_template_weapon(row)
        or _has_deployable_defense(row)
        or _has_minelayer_or_mine_dispenser(row)
        or _has_decoy(row)
        or _has_sensor(row)
        or _candidate_has_short_range(candidate)
        or _candidate_has_medium_range(candidate)
    )


def _candidate_display_with_contributions(scored: ScoredFireteam, index: int) -> str:
    candidate = scored.candidates[index]
    labels = _candidate_contribution_labels(scored, index)
    if not labels:
        return candidate.display_name
    return f"{candidate.display_name} - {', '.join(labels)}"


def _candidate_contribution_labels(scored: ScoredFireteam, index: int) -> list[str]:
    candidate = scored.candidates[index]
    row = candidate.row
    labels: list[str] = []
    if scored.advantages.get("mission_utility_1_specialist") and _is_specialist_row(row):
        labels.append("specialist")
    if scored.advantages.get("doctor_paramedic_support") and _has_doctor_or_paramedic(row):
        labels.append("doctor/paramedic")
    if scored.advantages.get("doctor_support_for_elite_vita") and _has_doctor_or_paramedic(row):
        labels.append("elite VITA support")
    if scored.advantages.get("engineer_gizmokit_support") and _has_engineer_or_gizmokit(row):
        labels.append("engineer/gizmokit")
    if scored.advantages.get("engineer_support_for_tag_or_rem") and _has_engineer_or_gizmokit(row):
        labels.append("TAG/REM support")
    if scored.advantages.get("has_active_attack") and _candidate_has_active_attack(candidate):
        labels.append("active attack")
    if scored.advantages.get("has_reactive_attack") and _candidate_has_reactive_attack(candidate):
        labels.append("reactive attack")
    if scored.advantages.get("primary_active_piece") and _candidate_is_primary_active_piece(candidate):
        labels.append("primary active")
    if scored.advantages.get("high_burst_active_piece") and _candidate_is_high_burst_active_piece(candidate):
        labels.append("high-burst active")
    if scored.advantages.get("secondary_active_piece") and _candidate_is_secondary_active_piece(candidate):
        labels.append("secondary active")
    if scored.advantages.get("elite_active_piece") and _candidate_is_elite_active_piece(candidate):
        labels.append("elite active")
    if scored.advantages.get("primary_aro_piece") and _candidate_is_primary_aro_piece(candidate):
        labels.append("primary ARO")
    if scored.advantages.get("midfield_assault_piece") and _candidate_is_midfield_assault_piece(candidate):
        labels.append("midfield assault")
    if scored.advantages.get("short_range_assault_piece") and _candidate_is_short_range_assault_piece(candidate):
        labels.append("short assault")
    if scored.advantages.get("long_range_anchor") and _candidate_is_long_range_anchor(candidate):
        labels.append("long anchor")
    if scored.advantages.get("short_range") and _candidate_has_short_range(candidate):
        labels.append("short range")
    if scored.advantages.get("medium_range") and _candidate_has_medium_range(candidate):
        labels.append("medium range")
    if scored.advantages.get("long_range") and _candidate_has_long_range(candidate):
        labels.append("long range")
    if scored.advantages.get("deployable_defense") and _has_deployable_defense(row):
        labels.append("deployable defense")
    if scored.advantages.get("minelayer_or_mine_dispenser") and _has_minelayer_or_mine_dispenser(row):
        labels.append("minelayer")
    if scored.advantages.get("cheap_dz_defense_shell") and _is_cheap_dz_defense_shell(candidate):
        labels.append("DZ defense")
    if _has_order_bonus(row):
        labels.append("order bonus")
    if _has_tinbot(row):
        labels.append("tinbot")
    if scored.advantages.get("tinbot_protects_hacker") and _has_tinbot(row):
        labels.append("hacker protection")
    if scored.advantages.get("tinbot_protects_expensive_hi") and _has_tinbot(row):
        labels.append("HI protection")
    if _has_vision_control(row):
        labels.append("vision control")
    if scored.advantages.get("cheap_vision_control") and _has_cheap_vision_control(row):
        labels.append("cheap vision control")
    if scored.advantages.get("hacker_present") and _is_hacker(row):
        labels.append("hacker")
    if scored.advantages.get("hacker_plus_pitcher_or_repeater") and (
        _is_hacker(row) or _has_pitcher_or_repeater(row)
    ):
        labels.append("repeater plan")
    if scored.advantages.get("redundant_hackers") and _is_hacker(row):
        labels.append("redundant hacker")
    if scored.advantages.get("redundant_doctor_paramedic") and _has_doctor_or_paramedic(row):
        labels.append("redundant doctor/paramedic")
    if scored.advantages.get("redundant_engineer_gizmokit") and _has_engineer_or_gizmokit(row):
        labels.append("redundant engineer/gizmokit")
    if (
        scored.advantages.get("duplicate_premium_weapon")
        or scored.advantages.get("duplicate_premium_weapon_in_pure_tag_duo")
    ) and _candidate_has_duplicate_premium_weapon(scored, index):
        labels.append("duplicate premium weapon")
    if scored.advantages.get("all_superjump_climbing_plus") and _has_superjump_or_climbing(row):
        labels.append("mobility skill")
    if scored.advantages.get("lt_duplicate") and _candidate_is_lieutenant_pair_member(scored, index):
        labels.append("LT duplicate")
    if scored.advantages.get("lt_plus_coc") and (_is_lieutenant_row(row) or _has_chain_of_command(row)):
        labels.append("LT/CoC shell")
    if scored.advantages.get("lt_plus_nco") and (_is_lieutenant_row(row) or _has_nco(row)):
        labels.append("LT/NCO shell")
    if scored.advantages.get("tag_active_piece") and _candidate_is_tag_active_piece(candidate):
        labels.append("TAG active")
    if scored.advantages.get("tag_support") and _is_tag_or_big_str(row):
        labels.append("TAG support")
    if scored.advantages.get("tag_plus_real_engineer") and _has_real_engineer(row):
        labels.append("real Engineer")
    if scored.advantages.get("tag_plus_fast_remote") and _has_fast_remote_partner_member(candidate):
        labels.append("fast REM support")
    if scored.advantages.get("tag_plus_elite_bodyguard") and _is_elite_body(row):
        labels.append("elite bodyguard")
    if scored.advantages.get("cheap_support_active_attack"):
        if _is_active_attack_piece(candidate):
            labels.append("active attack piece")
        elif _is_cheap_support_member(row):
            labels.append("cheap support")
    if scored.advantages.get("specialist_attacker") and _is_specialist_row(row) and _candidate_has_active_attack(candidate):
        labels.append("specialist attacker")
    if scored.advantages.get("support_specialist") and _is_support_specialist(row):
        labels.append("support specialist")
    if scored.advantages.get("cheap_utility_specialist") and _is_cheap_utility_specialist(row):
        labels.append("cheap utility specialist")
    if scored.advantages.get("sensor") and _has_sensor(row):
        labels.append("sensor")
    if scored.advantages.get("command_piece") and _is_command_piece(row):
        labels.append("command piece")
    if scored.advantages.get("chain_of_command") and _has_chain_of_command(row):
        labels.append("Chain of Command")
    if scored.advantages.get("counterintelligence") and _has_counterintelligence(row):
        labels.append("Counterintelligence")
    if scored.advantages.get("ft_master_regularized_order") and _is_ft_master_enabler(scored.candidates, index):
        labels.append("FT Master")
    if scored.advantages.get("ft_master_regularized_order") and _is_ft_master_regularized_target(
        scored.candidates,
        index,
    ):
        labels.append("regularized order")
    if scored.advantages.get("cheap_regularized_order") and _is_cheap_ft_master_regularized_target(
        scored.candidates,
        index,
    ):
        labels.append("cheap regularized order")
    if _candidate_counts_for_fireteam_bonus(scored, index):
        labels.append("FT Bonus")
    if scored.advantages.get("cheap_member") and 0 < _row_points(row) < 20:
        labels.append("cheap member")
    return labels


def _candidate_counts_for_fireteam_bonus(scored: ScoredFireteam, index: int) -> bool:
    member_label = scored.fireteam.members[index].label
    return any(member_label in group.member_labels for group in scored.fireteam.bonus_groups)


def _candidate_is_lieutenant_pair_member(scored: ScoredFireteam, index: int) -> bool:
    row = scored.candidates[index].row
    key = _lieutenant_pair_key(row)
    if not key:
        return False
    if _is_lieutenant_row(row):
        return any(
            other_index != index
            and not _is_lieutenant_row(other.row)
            and _lieutenant_pair_key(other.row) == key
            for other_index, other in enumerate(scored.candidates)
        )
    return any(
        other_index != index
        and _is_lieutenant_row(other.row)
        and _lieutenant_pair_key(other.row) == key
        for other_index, other in enumerate(scored.candidates)
    )


def _profile_rows_by_sectorial(unit_profiles) -> dict[str, list[Mapping[str, Any]]]:
    rows_by_sectorial: dict[str, list[Mapping[str, Any]]] = {}
    for row in _unit_profile_records(unit_profiles):
        sectorial = row.get("sectorial")
        if sectorial is None:
            continue
        rows_by_sectorial.setdefault(_normalize_text(sectorial), []).append(row)
    return rows_by_sectorial


def _unit_profile_records(unit_profiles) -> list[dict[str, Any]]:
    if isinstance(unit_profiles, Sequence) and not hasattr(unit_profiles, "to_dict"):
        return [dict(row) for row in unit_profiles]
    if hasattr(unit_profiles, "to_dict"):
        return [dict(row) for row in unit_profiles.to_dict("records")]
    return [raw_row.to_dict() for _, raw_row in unit_profiles.iterrows()]


def _fireteam_candidates_from_rows(rows: Sequence[Mapping[str, Any]]) -> list[FireteamCandidate]:
    candidates: list[FireteamCandidate] = []
    for row in rows:
        member = fireteam_member_from_profile_row(row)
        if _member_eligibility_errors(member):
            continue
        ava = _candidate_ava(row)
        if ava <= 0:
            continue
        display_name = _candidate_display_name(row, member)
        display_member = replace(member, label=display_name)
        candidates.append(
            FireteamCandidate(
                row=row,
                member=display_member,
                unit_key=_candidate_unit_key(row, member),
                display_name=display_name,
                ava=ava,
                individual_score=_individual_candidate_score(row),
                match_names=_candidate_match_names(display_member),
                match_slug=_normalize_slug(member.unit_slug) if member.unit_slug else None,
                fto_text=_candidate_fto_text(row, member, display_name),
            )
        )
    return candidates


def _candidate_match_names(member: FireteamMember) -> tuple[str, ...]:
    names: list[str] = []
    seen: set[str] = set()
    for name in _member_identity_names(member):
        normalized = _normalize_text(_strip_fto(name))
        if not normalized or normalized in seen:
            continue
        names.append(normalized)
        seen.add(normalized)
    return tuple(names)


def _candidate_fto_text(row: Mapping[str, Any], member: FireteamMember, display_name: str) -> str:
    return _normalize_text(
        " ".join(
            str(value or "")
            for value in (
                row.get("option_name"),
                row.get("unit_option_name"),
                row.get("profile_name"),
                member.option_name,
                member.unit_option_name,
                member.profile_name,
                display_name,
            )
        )
    )


def _candidate_combination_respects_ava(candidates: Sequence[FireteamCandidate]) -> bool:
    counts_by_unit: dict[str, int] = {}
    ava_by_unit: dict[str, int] = {}
    for candidate in candidates:
        counts_by_unit[candidate.unit_key] = counts_by_unit.get(candidate.unit_key, 0) + 1
        ava_by_unit[candidate.unit_key] = min(
            ava_by_unit.get(candidate.unit_key, candidate.ava),
            candidate.ava,
        )
    return all(count <= ava_by_unit[unit_key] for unit_key, count in counts_by_unit.items())


def _members_for_candidate_combo(candidates: Sequence[FireteamCandidate]) -> tuple[FireteamMember, ...]:
    label_counts: dict[str, int] = {}
    members: list[FireteamMember] = []
    for candidate in candidates:
        label_counts[candidate.display_name] = label_counts.get(candidate.display_name, 0) + 1
        count = label_counts[candidate.display_name]
        label = candidate.display_name if count == 1 else f"{candidate.display_name} #{count}"
        members.append(replace(candidate.member, label=label))
    return tuple(members)


def _candidate_instance_key(candidate: FireteamCandidate) -> str:
    return "|".join(
        [
            candidate.unit_key,
            _normalize_text(candidate.display_name),
            _normalize_text(candidate.row.get("option_name")),
            _normalize_text(candidate.row.get("unit_option_name")),
        ]
    )


def _candidate_unit_key(row: Mapping[str, Any], member: FireteamMember) -> str:
    return (
        _normalize_text(row.get("isc"))
        or _normalize_text(member.unit_name)
        or _normalize_text(member.profile_name)
        or _normalize_text(member.label)
    )


def _candidate_display_name(row: Mapping[str, Any], member: FireteamMember) -> str:
    return (
        _optional_text(row.get("unit_option_name"))
        or _optional_text(row.get("option_name"))
        or _optional_text(row.get("profile_name"))
        or member.label
    )


def _candidate_ava(row: Mapping[str, Any]) -> int:
    ava = _to_int(row.get("ava"))
    if ava is None:
        return FIRETEAM_SIZES["CORE"][1]
    return max(0, ava)


def _individual_candidate_score(row: Mapping[str, Any]) -> float:
    score = 0.0
    if _is_specialist_row(row):
        score += 1.0
    if _has_order_bonus(row):
        score += 0.5
    if _has_tinbot(row):
        score += 0.7
    if _has_vision_control(row):
        score += 1.2
    if _has_sensor(row):
        score += 0.5
    if _is_cheap_utility_specialist(row):
        score += 0.9
    if _has_doctor_or_engineer(row):
        score += 0.4
    if _has_primary_active_weapon(row) and _has_plausible_attack_platform(row):
        score += 2.0
    if _has_high_burst_active_weapon(row) and _has_plausible_attack_platform(row):
        score += 1.0
    if _has_primary_aro_weapon(row) and _has_plausible_attack_platform(row):
        score += 1.2
    if _has_secondary_active_weapon(row) and _has_plausible_attack_platform(row):
        score += 0.8
    if _has_medium_range_weapon(row) and _has_plausible_attack_platform(row):
        score += 0.4
    if _has_long_range_weapon(row) and _has_plausible_attack_platform(row):
        score += 0.3
    if _has_elite_attack_trait(row) and (
        _has_primary_active_weapon(row) or _has_primary_aro_weapon(row) or _has_secondary_active_weapon(row)
    ):
        score += 0.5
    return score


def _sectorial_display_name(metadata: Mapping[str, Any], target: Target) -> str:
    faction_names = _faction_names(metadata)
    faction_name = faction_names.get(target.parent_id or -1)
    if target.parent_id == target.id or (faction_name is not None and target.name == faction_name):
        return f"Vanilla {faction_name or target.name}"
    return target.name


def _faction_names(metadata: Mapping[str, Any]) -> dict[int, str]:
    names: dict[int, str] = {}
    for item in _as_list(metadata.get("factions")):
        item_map = _as_mapping(item)
        item_id = _to_int(item_map.get("id"))
        if item_id is not None:
            names[item_id] = str(item_map.get("name") or item_id)
    return names


def _has_same_speed(candidates: Sequence[FireteamCandidate]) -> bool:
    first_values = [_row_score(candidate.row, "move_first") for candidate in candidates]
    second_values = [_row_score(candidate.row, "move_second") for candidate in candidates]
    if not first_values or any(value <= 0 for value in first_values):
        return False
    return max(first_values) - min(first_values) <= 1 and max(second_values) - min(second_values) <= 1


def _has_bad_speed_mismatch(candidates: Sequence[FireteamCandidate]) -> bool:
    first_values = [_row_score(candidate.row, "move_first") for candidate in candidates]
    second_values = [_row_score(candidate.row, "move_second") for candidate in candidates]
    if not first_values or any(value <= 0 for value in first_values):
        return False
    return max(first_values) - min(first_values) >= 3 or max(second_values) - min(second_values) >= 3


def _has_exactly_one_specialist(candidates: Sequence[FireteamCandidate]) -> bool:
    return sum(_is_specialist_row(candidate.row) for candidate in candidates) == 1


def _has_attack_presence(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_attack_presence(candidate) for candidate in candidates)


def _has_active_attack(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_active_attack(candidate) for candidate in candidates)


def _has_reactive_attack(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_reactive_attack(candidate) for candidate in candidates)


def _has_short_range(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_short_range(candidate) for candidate in candidates)


def _has_medium_range(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_medium_range(candidate) for candidate in candidates)


def _has_long_range(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_has_long_range(candidate) for candidate in candidates)


def _candidate_has_attack_presence(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_has_active_attack(candidate)
        or _candidate_has_reactive_attack(candidate)
        or _candidate_is_secondary_active_piece(candidate)
        or _candidate_is_midfield_assault_piece(candidate)
        or _candidate_is_short_range_assault_piece(candidate)
        or _candidate_has_direct_template(candidate)
        or _candidate_has_ph_grenade_short_range(candidate)
    )


def _candidate_has_active_attack(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_active_candidate(candidate)


def _candidate_has_reactive_attack(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    if _has_active_only_reactive_blocker_weapon(row) and not _has_reactive_conversion_skill(row):
        return False
    return _candidate_is_primary_aro_candidate(candidate)


def _candidate_has_good_attack(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_has_active_attack(candidate)
        or _candidate_has_reactive_attack(candidate)
        or _candidate_is_secondary_active_piece(candidate)
    )


def _candidate_has_short_range(candidate: FireteamCandidate) -> bool:
    if not _candidate_has_attack_presence(candidate):
        return False
    row = candidate.row
    if _candidate_has_direct_template(candidate):
        return True
    if _candidate_has_ph_grenade_short_range(candidate):
        return True
    return _has_non_light_shotgun(row) and _has_plausible_attack_platform(row)


def _candidate_has_medium_range(candidate: FireteamCandidate) -> bool:
    if not _candidate_has_good_attack(candidate):
        return False
    row = candidate.row
    return _has_medium_range_weapon(row) and _has_plausible_attack_platform(row)


def _candidate_has_long_range(candidate: FireteamCandidate) -> bool:
    if not _candidate_has_good_attack(candidate):
        return False
    row = candidate.row
    return _has_long_range_weapon(row) and _has_plausible_attack_platform(row)


def _candidate_has_direct_template(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return _has_direct_template_weapon(row)


def _candidate_has_ph_grenade_short_range(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _row_score(row, "ph") >= FIRETEAM_GRENADE_PH_THRESHOLD
        and _has_attack_grenade_weapon(row)
    )


def _has_attack_fighter_weapon_access(row: Mapping[str, Any]) -> bool:
    return (
        _has_active_fireteam_weapon(row)
        or _has_quality_weapon(row, ("ok", "good", "premium"))
    )


def _has_bs_weapon_range_access(row: Mapping[str, Any]) -> bool:
    return (
        _row_score(row, "bs") >= FIRETEAM_RANGE_BS_THRESHOLD
        and (
            _has_non_light_shotgun(row)
            or _has_carbine(row)
            or _has_ap_submachine_gun(row)
            or _has_active_fireteam_weapon(row)
            or _has_borderline_or_better_weapon(row)
        )
    )


def _has_non_light_shotgun(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "boarding shotgun" in text or "heavy shotgun" in text or (
        "shotgun" in text and "light shotgun" not in text
    )


def _has_carbine(row: Mapping[str, Any]) -> bool:
    return "carbine" in _row_text(row)


def _has_ap_submachine_gun(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "ap submachine gun" in text or "ap smg" in text


def _has_active_fireteam_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, PRIMARY_ACTIVE_WEAPON_TERMS, include_disposable=False)


def _has_primary_active_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, PRIMARY_ACTIVE_WEAPON_TERMS, include_disposable=False)


def _has_high_burst_active_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, HIGH_BURST_ACTIVE_WEAPON_TERMS, include_disposable=False)


def _has_secondary_active_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, SECONDARY_ACTIVE_WEAPON_TERMS, include_disposable=False)


def _has_primary_aro_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, PRIMARY_ARO_WEAPON_TERMS, include_disposable=False)


def _has_medium_range_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, MID_RANGE_WEAPON_TERMS, include_disposable=False)


def _has_long_range_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(row, LONG_RANGE_WEAPON_TERMS, include_disposable=False)


def _row_has_any_term(row: Mapping[str, Any], terms: Sequence[str]) -> bool:
    text = _row_text(row)
    return any(term in text for term in terms)


def _row_weapon_has_any_term(
    row: Mapping[str, Any],
    terms: Sequence[str],
    *,
    include_disposable: bool,
) -> bool:
    weapon_texts = _row_weapon_texts(row)
    if not weapon_texts:
        weapon_texts = (_row_text(row),)
    for weapon_text in weapon_texts:
        if not include_disposable and _is_disposable_weapon_text(weapon_text):
            continue
        if any(term in weapon_text for term in terms):
            return True
    return False


def _row_weapon_texts(row: Mapping[str, Any]) -> tuple[str, ...]:
    cache_key = "__fireteam_weapon_texts_cache"
    if isinstance(row, dict) and cache_key in row:
        return row[cache_key]
    weapon_texts = tuple(
        text
        for item in _json_string_items(row.get("weapon_names_json"))
        if (text := _normalize_text(item))
    )
    if isinstance(row, dict):
        row[cache_key] = weapon_texts
    return weapon_texts


def _is_disposable_weapon_text(text: str) -> bool:
    return "disposable" in text or any(
        term in text for term in KNOWN_DISPOSABLE_FIRETEAM_WEAPON_TERMS
    )


def _has_plausible_attack_platform(row: Mapping[str, Any]) -> bool:
    bs = _row_score(row, "bs")
    return (
        bs >= FIRETEAM_ACTIVE_REACTIVE_BS_THRESHOLD
        or (_is_tag_profile(row) and bs >= 11)
        or (_is_hi_profile(row) and bs >= 11)
        or (_has_str_profile(row) and bs >= 11)
    )


def _has_quality_weapon(row: Mapping[str, Any], accepted_terms: Sequence[str]) -> bool:
    weapon_type_text = _normalize_text(
        " ".join(
            str(row.get(key) or "")
            for key in ("Weapon Type", "weapon_type", "weapon_quality", "best_weapon_type")
        )
    )
    if not weapon_type_text or "poor" in weapon_type_text:
        return False
    return any(term in weapon_type_text for term in accepted_terms)


def _has_borderline_or_better_weapon(row: Mapping[str, Any]) -> bool:
    if _has_quality_weapon(row, ("borderline", "ok", "good", "premium")):
        return True
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "adhesive launcher",
            "ap rifle",
            "ap marksman rifle",
            "ap thunderbolt",
            "autocannon",
            "blitzen",
            "breaker rifle",
            "contender",
            "feuerbach",
            "grenade launcher",
            "heavy machine gun",
            "heavy rocket launcher",
            "hmg",
            "hrmc",
            "hyper rapid magnetic cannon",
            "k1 marksman rifle",
            "k1 sniper rifle",
            "katyusha",
            "light rocket launcher",
            "marksman rifle",
            "missile launcher",
            "mk12",
            "multi heavy machine gun",
            "multi marksman rifle",
            "multi red fury",
            "multi rifle",
            "multi sniper rifle",
            "panzerfaust",
            "plasma sniper rifle",
            "plasma rifle",
            "portable autocannon",
            "red fury",
            "rocket launcher",
            "shock ap marksman rifle",
            "shock marksman rifle",
            "sniper rifle",
            "spitfire",
            "t2 rifle",
            "t2 sniper rifle",
            "thunderbolt",
            "uragan",
            "viral combi rifle",
            "viral rifle",
            "viral sniper rifle",
        )
    )


def _has_reactive_fireteam_tool(row: Mapping[str, Any]) -> bool:
    if _has_reactive_conversion_skill(row):
        return True
    return _row_weapon_has_any_term(row, PRIMARY_ARO_WEAPON_TERMS, include_disposable=False)


def _has_reactive_conversion_skill(row: Mapping[str, Any]) -> bool:
    return _has_unrestricted_reactive_conversion_skill(row) or _has_bs_attack_plus_one_sd_aro_weapon(row)


def _has_unrestricted_reactive_conversion_skill(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "neurocinetics",
            "neurokinetics",
            "total reaction",
        )
    )


def _has_bs_attack_plus_one_sd_aro_weapon(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    if (
        "bs attack 1sd" not in text
        and "bs attack 1 sd" not in text
        and "bs attack [+1sd]" not in text
        and "bs attack [+1 sd]" not in text
    ):
        return False
    return _row_weapon_has_any_term(
        row,
        BS_ATTACK_PLUS_ONE_SD_ARO_WEAPON_TERMS,
        include_disposable=False,
    )


def _has_active_only_reactive_blocker_weapon(row: Mapping[str, Any]) -> bool:
    return _row_weapon_has_any_term(
        row,
        ACTIVE_ONLY_REACTIVE_BLOCKER_WEAPON_TERMS,
        include_disposable=False,
    )


def _has_doctor_paramedic_support(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_doctor_or_paramedic(candidate.row) for candidate in candidates)


def _has_engineer_gizmokit_support(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_engineer_or_gizmokit(candidate.row) for candidate in candidates)


def _all_have_superjump_or_climbing(candidates: Sequence[FireteamCandidate]) -> bool:
    return bool(candidates) and all(_has_superjump_or_climbing(candidate.row) for candidate in candidates)


def _has_lieutenant_duplicate(candidates: Sequence[FireteamCandidate]) -> bool:
    lieutenant_keys = {
        _lieutenant_pair_key(candidate.row)
        for candidate in candidates
        if _is_lieutenant_row(candidate.row)
    }
    lieutenant_keys.discard("")
    if not lieutenant_keys:
        return False
    return any(
        not _is_lieutenant_row(candidate.row)
        and _lieutenant_pair_key(candidate.row) in lieutenant_keys
        for candidate in candidates
    )


def _has_cheap_support_active_attack(candidates: Sequence[FireteamCandidate]) -> bool:
    if len(candidates) < 2 or not _has_active_attack(candidates):
        return False
    for focal_index, focal in enumerate(candidates):
        if not _is_active_attack_piece(focal):
            continue
        if all(
            support_index == focal_index or _is_cheap_support_member(support.row)
            for support_index, support in enumerate(candidates)
        ):
            return True
    return False


def _candidate_is_primary_active_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_active_candidate(candidate)
        and _candidate_active_anchor_quality(candidate)
        >= _quality_weight("active_primary_threshold")
    )


def _candidate_is_budget_active_piece(candidate: FireteamCandidate) -> bool:
    if not _candidate_is_primary_active_candidate(candidate):
        return False
    quality = _candidate_active_anchor_quality(candidate)
    return _quality_weight("active_budget_threshold") <= quality < _quality_weight(
        "active_primary_threshold"
    )


def _candidate_is_weak_active_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_active_candidate(candidate)
        and _candidate_active_anchor_quality(candidate)
        < _quality_weight("active_budget_threshold")
    )


def _candidate_is_high_burst_active_piece(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return _has_high_burst_active_weapon(row) and _has_plausible_attack_platform(row)


def _candidate_is_secondary_active_piece(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return _has_secondary_active_weapon(row) and _has_plausible_attack_platform(row)


def _candidate_is_elite_active_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_active_piece(candidate) and _has_elite_attack_trait(candidate.row)


def _candidate_is_primary_aro_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_aro_candidate(candidate)
        and _candidate_aro_anchor_quality(candidate)
        >= _quality_weight("aro_primary_threshold")
    )


def _candidate_is_budget_aro_piece(candidate: FireteamCandidate) -> bool:
    if not _candidate_is_primary_aro_candidate(candidate):
        return False
    quality = _candidate_aro_anchor_quality(candidate)
    return _quality_weight("aro_budget_threshold") <= quality < _quality_weight(
        "aro_primary_threshold"
    )


def _candidate_is_weak_aro_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_primary_aro_candidate(candidate)
        and _candidate_aro_anchor_quality(candidate)
        < _quality_weight("aro_budget_threshold")
    )


def _candidate_is_primary_active_candidate(candidate: FireteamCandidate) -> bool:
    return _has_primary_active_weapon(candidate.row) and _has_plausible_attack_platform(candidate.row)


def _candidate_is_active_anchor_candidate(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_active_candidate(candidate)


def _candidate_is_primary_aro_candidate(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    if _has_active_only_reactive_blocker_weapon(row):
        if _has_unrestricted_reactive_conversion_skill(row) and _has_active_fireteam_weapon(row):
            return _has_plausible_attack_platform(row)
        if not _has_reactive_conversion_skill(row):
            return False
        return _has_primary_aro_weapon(row) and _has_plausible_attack_platform(row)
    if _has_unrestricted_reactive_conversion_skill(row) and _has_active_fireteam_weapon(row):
        return _has_plausible_attack_platform(row)
    if _has_bs_attack_plus_one_sd_text(row) and not _has_bs_attack_plus_one_sd_aro_weapon(row):
        return False
    return _has_primary_aro_weapon(row) and _has_plausible_attack_platform(row)


def _candidate_active_anchor_quality(candidate: FireteamCandidate) -> float:
    row = candidate.row
    score = 0.0
    if _has_primary_active_weapon(row):
        score += _quality_weight("primary_active_weapon")
    points = _row_points(row)
    if points >= 45:
        score += _quality_weight("points_45_plus")
    elif points >= 32:
        score += _quality_weight("points_32_plus")
    bs = _row_score(row, "bs")
    if bs >= 14:
        score += _quality_weight("active_bs_14_plus")
    elif bs >= 13:
        score += _quality_weight("active_bs_13_plus")
    if _has_offensive_or_defensive_mod(row):
        score += _quality_weight("offensive_or_defensive_mod")
    if _has_bs_attack_minus_three_text(row):
        score += _quality_weight("bs_attack_minus_3")
    if _has_albedo(row):
        score += _quality_weight("albedo")
    if _has_tactical_awareness(row) or _has_nco(row):
        score += _quality_weight("tactical_awareness_or_nco")
    if _has_warhorse(row):
        score += _quality_weight("warhorse")
    if _is_tag_profile(row) or _is_hi_profile(row):
        score += _quality_weight("tag_or_hi")
    if _has_regeneration_or_nwi(row):
        score += _quality_weight("regeneration_or_nwi")
    if _has_dogged(row):
        score += _quality_weight("dogged")
    if _has_str_profile(row):
        score += _quality_weight("str")
    if _has_deployable_defense(row):
        score += _quality_weight("deployable_defense")
    if _is_specialist_row(row) and _candidate_has_midfield_or_assault_role(candidate):
        score += _quality_weight("specialist_assault_utility")
    if points <= 20 and not _has_offensive_or_defensive_mod(row):
        score += _quality_weight("cheap_without_mod_penalty")
    if _is_basic_line_trooper(row) and not _has_special_attack_mods(row):
        score += _quality_weight("basic_line_without_special_mod_penalty")
    return score


def _candidate_aro_anchor_quality(candidate: FireteamCandidate) -> float:
    row = candidate.row
    score = 0.0
    if _has_primary_aro_weapon(row) or (
        _has_unrestricted_reactive_conversion_skill(row) and _has_active_fireteam_weapon(row)
    ):
        score += _quality_weight("primary_aro_weapon")
    if _has_unrestricted_reactive_conversion_skill(row):
        score += _quality_weight("unrestricted_reactive_conversion")
    if _has_bs_attack_plus_one_sd_text(row):
        score += _quality_weight("bs_attack_plus_one_sd")
    if _has_offensive_or_defensive_mod(row):
        score += _quality_weight("offensive_or_defensive_mod")
    if _has_bs_attack_minus_three_text(row):
        score += _quality_weight("bs_attack_minus_3")
    if _has_albedo(row):
        score += _quality_weight("albedo")
    if _has_warhorse(row):
        score += _quality_weight("warhorse")
    if _has_regeneration_or_nwi(row):
        score += _quality_weight("regeneration_or_nwi")
    if _is_tag_profile(row) or _is_hi_profile(row):
        score += _quality_weight("tag_or_hi")
    if _has_str_profile(row):
        score += _quality_weight("str")
    bs = _row_score(row, "bs")
    if bs >= 14:
        score += _quality_weight("aro_bs_14_plus")
    elif bs >= 13:
        score += _quality_weight("aro_bs_13_plus")
    if _row_points(row) >= 30:
        score += _quality_weight("aro_points_30_plus")
    if _is_elite_body(row):
        score += _quality_weight("elite_body")
    if _row_points(row) <= 20 and not _has_offensive_or_defensive_mod(row):
        score += _quality_weight("aro_cheap_without_mod_penalty")
    if _is_basic_line_trooper(row) and not _has_defensive_or_reactive_skill(row):
        score += _quality_weight("basic_line_without_defensive_reactive_penalty")
    return score


def _candidate_is_midfield_assault_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_is_primary_midfield_assault_piece(candidate)


def _candidate_is_primary_midfield_assault_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_midfield_assault_candidate(candidate)
        and _candidate_midfield_assault_quality(candidate)
        >= _quality_weight("midfield_primary_threshold")
    )


def _candidate_is_budget_midfield_assault_piece(candidate: FireteamCandidate) -> bool:
    if not _candidate_is_midfield_assault_candidate(candidate):
        return False
    quality = _candidate_midfield_assault_quality(candidate)
    return _quality_weight("midfield_budget_threshold") <= quality < _quality_weight(
        "midfield_primary_threshold"
    )


def _candidate_is_weak_midfield_assault_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_midfield_assault_candidate(candidate)
        and _candidate_midfield_assault_quality(candidate)
        < _quality_weight("midfield_budget_threshold")
    )


def _candidate_is_secondary_active_midfield_piece(candidate: FireteamCandidate) -> bool:
    return (
        _candidate_is_midfield_assault_candidate(candidate)
        and _candidate_is_secondary_active_piece(candidate)
        and not _candidate_is_primary_active_piece(candidate)
    )


def _candidate_is_midfield_assault_candidate(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    if not _candidate_has_midfield_or_short_range_fighting_tool(candidate):
        return False
    return (
        _is_specialist_row(row)
        or _has_deployable_defense(row)
        or _has_assault_skill(row)
        or _has_forward_role(row)
        or _has_primary_active_weapon(row)
    )


def _candidate_midfield_assault_quality(candidate: FireteamCandidate) -> float:
    if not _candidate_is_midfield_assault_candidate(candidate):
        return 0.0
    row = candidate.row
    score = 0.0
    if _has_medium_range_weapon(row):
        score += _quality_weight("midfield_medium_range_weapon")
    if _has_short_range_pressure(candidate):
        score += _quality_weight("midfield_short_range_pressure")
    if _has_primary_active_weapon(row):
        score += _quality_weight("midfield_primary_active_weapon")
    if _has_secondary_active_weapon(row):
        score += _quality_weight("midfield_secondary_active_weapon")
    if _is_specialist_row(row):
        score += _quality_weight("midfield_specialist")
    if _has_deployable_defense(row):
        score += _quality_weight("midfield_deployable_defense")
    if _has_midfield_assault_mod(row):
        score += _quality_weight("midfield_assault_mod")
    if _has_bs_attack_minus_three_text(row):
        score += _quality_weight("bs_attack_minus_3")
    if _has_forward_role(row):
        score += _quality_weight("midfield_forward_role")
    if _has_strong_cc_or_direct_template(candidate):
        score += _quality_weight("midfield_strong_cc_or_direct_template")
    if _row_points(row) >= 32:
        score += _quality_weight("midfield_points_32_plus")
    if (
        _candidate_is_secondary_active_piece(candidate)
        and not _candidate_is_primary_active_piece(candidate)
        and not _has_deployable_defense(row)
    ):
        score += _quality_weight("midfield_secondary_without_deployable_penalty")
    if (
        _row_points(row) >= 23
        and not _candidate_is_primary_active_piece(candidate)
        and not _has_deployable_defense(row)
    ):
        score += _quality_weight("midfield_expensive_nonprimary_without_deployable_penalty")
    if _has_long_range_weapon(row) and not _has_forward_role(row):
        score += _quality_weight("midfield_long_range_without_forward_role_penalty")
    return score


def _candidate_has_midfield_or_short_range_fighting_tool(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _has_medium_range_weapon(row)
        or _has_short_range_pressure(candidate)
    ) and (
        _has_plausible_attack_platform(row)
        or _has_deployable_defense(row)
        or _has_strong_cc_or_direct_template(candidate)
    )


def _has_short_range_pressure(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _candidate_has_direct_template(candidate)
        or _has_non_light_shotgun(row)
        or _has_attack_grenade_weapon(row)
        or _has_deployable_defense(row)
    )


def _has_midfield_assault_mod(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "mimetism" in text
        or _has_albedo(row)
        or _has_msv(row)
        or "marksmanship" in text
        or "stealth" in text
    )


def _has_assault_skill(row: Mapping[str, Any]) -> bool:
    return (
        _has_midfield_assault_mod(row)
        or _has_close_assault_delivery(row)
        or _has_drop_bears(row)
    )


def _has_forward_role(row: Mapping[str, Any]) -> bool:
    return _has_deployment_advantage(row)


def _has_strong_cc_or_direct_template(candidate: FireteamCandidate) -> bool:
    return _candidate_has_direct_template(candidate)


def _candidate_is_short_range_assault_piece(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _candidate_has_direct_template(candidate)
        or _candidate_has_ph_grenade_short_range(candidate)
        or (_has_non_light_shotgun(row) and _has_plausible_attack_platform(row))
    ) and (_has_close_assault_delivery(row) or _candidate_has_direct_template(candidate))


def _candidate_is_long_range_anchor(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return _has_long_range_weapon(row) and (
        _candidate_is_primary_active_piece(candidate)
        or _candidate_is_primary_aro_piece(candidate)
    )


def _has_dual_range_threat(candidates: Sequence[FireteamCandidate]) -> bool:
    for candidate in candidates:
        bands = sum(
            (
                _candidate_has_short_range(candidate),
                _candidate_has_medium_range(candidate),
                _candidate_has_long_range(candidate),
            )
        )
        if bands >= 2:
            return True
    return False


def _has_active_plus_aro_split_roles(candidates: Sequence[FireteamCandidate]) -> bool:
    active_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_primary_active_piece(candidate)
    }
    aro_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_primary_aro_piece(candidate)
    }
    return any(active_index != aro_index for active_index in active_indexes for aro_index in aro_indexes)


def _has_doctor_support_for_elite_vita(candidates: Sequence[FireteamCandidate]) -> bool:
    for provider_index, provider in enumerate(candidates):
        if not _has_doctor_or_paramedic(provider.row):
            continue
        if any(
            target_index != provider_index and _candidate_is_elite_vita_anchor(target)
            for target_index, target in enumerate(candidates)
        ):
            return True
    return False


def _has_engineer_support_for_tag_or_rem(candidates: Sequence[FireteamCandidate]) -> bool:
    for provider_index, provider in enumerate(candidates):
        if not _has_engineer_or_gizmokit(provider.row):
            continue
        if any(
            target_index != provider_index and _has_str_profile(target.row)
            for target_index, target in enumerate(candidates)
        ):
            return True
    return False


def _has_two_distinct_specialist_types(candidates: Sequence[FireteamCandidate]) -> bool:
    specialist_types: set[str] = set()
    for candidate in candidates:
        specialist_types.update(_specialist_types(candidate.row))
    return len(specialist_types) >= 2


def _specialist_types(row: Mapping[str, Any]) -> set[str]:
    if not _is_specialist_row(row):
        return set()
    text = _row_text(row)
    types: set[str] = set()
    if "doctor" in text or "paramedic" in text or "medikit" in text or "medi kit" in text:
        types.add("medical")
    if "engineer" in text or "gizmokit" in text or "gizmo kit" in text:
        types.add("engineer")
    if "hacking device" in text or "hacker" in text:
        types.add("hacker")
    if "forward observer" in text:
        types.add("forward observer")
    if "specialist operative" in text:
        types.add("specialist operative")
    if not types:
        types.add("specialist")
    return types


def _is_support_specialist(row: Mapping[str, Any]) -> bool:
    return _is_specialist_row(row) and (
        _has_doctor_or_paramedic(row)
        or _has_engineer_or_gizmokit(row)
        or _is_hacker(row)
        or _has_sensor(row)
        or _has_pitcher_or_repeater(row)
        or _has_chain_of_command(row)
        or _has_counterintelligence(row)
    )


def _has_deployable_defense(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    deployable_text = " ".join(
        weapon_text
        for weapon_text in _row_weapon_texts(row)
        if not _has_discoball_text(weapon_text)
    )
    searchable = _normalize_text(" ".join((deployable_text, _flatten_text(row.get("equipment_names_json")))))
    return any(
        term in text
        for term in (
            "mine",
            "minelayer",
            "drop bear",
            "dropbear",
            "madtrap",
            "koala",
            "perimeter",
            "deployable repeater",
            "crazykoala",
            "wildparrot",
            "cybermine",
        )
    ) and any(
        term in searchable
        for term in (
            "mine",
            "minelayer",
            "drop bear",
            "dropbear",
            "madtrap",
            "koala",
            "perimeter",
            "deployable repeater",
            "crazykoala",
            "wildparrot",
            "cybermine",
        )
    )


def _has_minelayer_or_mine_dispenser(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "minelayer" in text or "mine dispenser" in text


def _is_cheap_dz_defense_shell(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        0 < _row_points(row) <= 18
        and not _candidate_is_long_range_only_aro(candidate)
        and (
            _has_deployable_defense(row)
            or _candidate_has_direct_template(candidate)
            or _has_sensor(row)
            or _has_decoy(row)
            or _has_short_range_template(row)
        )
    )


def _candidate_is_long_range_only_aro(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _candidate_is_primary_aro_candidate(candidate)
        and _has_long_range_weapon(row)
        and not _has_minelayer_or_mine_dispenser(row)
        and not _has_deployable_defense(row)
        and not _has_direct_template_weapon(row)
        and not _has_decoy(row)
        and not _has_sensor(row)
    )


def _has_number_two(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "number 2" in text or "number two" in text


def _candidate_is_tag_active_piece(candidate: FireteamCandidate) -> bool:
    return _is_tag_profile(candidate.row) and _candidate_has_active_attack(candidate)


def _has_tag_plus_engineer(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _candidate_is_tag_active_piece(candidate) for candidate in candidates
    ) and _has_engineer_support_for_tag_or_rem(candidates)


def _has_tag_plus_real_engineer(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_candidate_is_tag_active_piece(candidate) for candidate in candidates) and any(
        not _is_tag_profile(candidate.row) and _has_real_engineer(candidate.row)
        for candidate in candidates
    )


def _has_fast_remote_partner_member(candidate: FireteamCandidate) -> bool:
    return (
        _is_rem_profile(candidate.row)
        and not _is_tag_or_big_str(candidate.row)
        and (
            _row_score(candidate.row, "move_first") >= 6
            or _candidate_has_active_attack(candidate)
            or _candidate_has_reactive_attack(candidate)
            or _has_pitcher_or_repeater(candidate.row)
        )
    )


def _has_tag_plus_tacaware_specialist(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _candidate_is_tag_active_piece(candidate) and _has_tactical_awareness(candidate.row)
        for candidate in candidates
    ) and any(
        _is_support_specialist(candidate.row) for candidate in candidates
    )


def _has_tag_plus_elite_bodyguard(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_candidate_is_tag_active_piece(candidate) for candidate in candidates):
        return False
    return any(_candidate_is_elite_close_support(candidate) for candidate in candidates)


def _has_pure_tag_duo(candidates: Sequence[FireteamCandidate]) -> bool:
    return len(candidates) == 2 and all(_is_tag_profile(candidate.row) for candidate in candidates)


def _has_hacker_plus_pitcher_or_repeater(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_hacker(candidate.row) for candidate in candidates) and any(
        _has_pitcher_or_repeater(candidate.row) for candidate in candidates
    )


def _has_hacker_plus_firewall(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_hacker(candidate.row) for candidate in candidates) and any(
        _has_tinbot(candidate.row) for candidate in candidates
    )


def _has_tinbot_protects_hi_or_hacker(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_tinbot(candidate.row) for candidate in candidates) and any(
        _is_hacker(candidate.row) or _is_hi_profile(candidate.row) for candidate in candidates
    )


def _has_killer_hacker_attack_package(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_killer_hacker(candidate.row) for candidate in candidates) and any(
        _has_pitcher_or_repeater(candidate.row) or _has_deployable_defense(candidate.row)
        for candidate in candidates
    )


def _has_repeater_remote_plus_hacker(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_hacker(candidate.row) for candidate in candidates) and any(
        _is_rem_profile(candidate.row) and _has_pitcher_or_repeater(candidate.row)
        for candidate in candidates
    )


def _has_tinbot_protects_hacker(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_tinbot(candidate.row) for candidate in candidates) and any(
        _is_hacker(candidate.row) for candidate in candidates
    )


def _has_tinbot_protects_expensive_hi(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_tinbot(candidate.row) for candidate in candidates) and any(
        _is_hi_profile(candidate.row) and _row_points(candidate.row) >= 35 for candidate in candidates
    )


def _has_tinbot_in_hacking_team(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_tinbot(candidate.row) for candidate in candidates) and (
        any(_is_hacker(candidate.row) for candidate in candidates)
        or _has_hacker_plus_pitcher_or_repeater(candidates)
    )


def _has_lt_plus_decoy(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_lieutenant_row(candidate.row) for candidate in candidates) and any(
        _has_decoy(candidate.row) for candidate in candidates
    )


def _has_lt_plus_coc(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_lieutenant_row(candidate.row) for candidate in candidates) and any(
        _has_chain_of_command(candidate.row) for candidate in candidates
    )


def _has_actual_lt_plus_coc_or_decoy_protection(candidates: Sequence[FireteamCandidate]) -> bool:
    return _has_lt_plus_coc(candidates) or _has_lt_plus_decoy(candidates)


def _has_ft_master_with_bracket_target(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _ft_master_target_terms(candidate.row)
        and _ft_master_bracket_target_indexes(candidates, index)
        for index, candidate in enumerate(candidates)
    )


def _has_command_piece_plus_two_cheap_defensive_members(
    candidates: Sequence[FireteamCandidate],
) -> bool:
    return any(_is_command_piece(candidate.row) for candidate in candidates) and sum(
        _candidate_is_cheap_defender(candidate) for candidate in candidates
    ) >= 2


def _has_lt_decoy_minelayer_shell(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _is_lieutenant_row(candidate.row) and _has_decoy(candidate.row)
        for candidate in candidates
    ) and any(_has_minelayer_or_mine_dispenser(candidate.row) for candidate in candidates)


def _has_lt_plus_nco(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_lieutenant_row(candidate.row) for candidate in candidates) and any(
        _has_nco(candidate.row) for candidate in candidates
    )


def _has_strategos_or_lt_plus_order(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_strategos(candidate.row) for candidate in candidates) or (
        any(_is_lieutenant_row(candidate.row) for candidate in candidates)
        and any(_has_order_bonus(candidate.row) for candidate in candidates)
    )


def _is_cheap_command_shell(row: Mapping[str, Any]) -> bool:
    return 0 < _row_points(row) <= 20 and (
        _is_lieutenant_row(row) or _has_chain_of_command(row) or _has_decoy(row)
    )


def _has_smoke_plus_msv_attack(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_smoke(candidate.row) for candidate in candidates) and any(
        _has_msv(candidate.row) and _candidate_has_active_attack(candidate)
        for candidate in candidates
    )


def _has_eclipse_plus_close_assault(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_eclipse(candidate.row) for candidate in candidates) and any(
        _candidate_is_short_range_assault_piece(candidate) for candidate in candidates
    )


def _has_discoball_plus_gunfighter(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_has_discoball(candidate.row) for candidate in candidates) and _has_active_attack(candidates)


def _has_aro_focused_disco_eclipse(candidates: Sequence[FireteamCandidate]) -> bool:
    return (
        any(_candidate_is_primary_aro_piece(candidate) for candidate in candidates)
        and any(_has_discoball_or_eclipse(candidate.row) for candidate in candidates)
        and not _has_active_attack(candidates)
        and not _has_eclipse_plus_close_assault(candidates)
    )


def _has_long_range_aro_in_active_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    aro_indexes = {
        index
        for index, candidate in enumerate(candidates)
        if _candidate_is_primary_aro_piece(candidate) and _candidate_has_long_range(candidate)
    }
    if not aro_indexes:
        return False
    return any(
        index not in aro_indexes
        and (
            _has_specialist_active_gunfighter_candidate(candidate, "medium")
            or _has_specialist_active_gunfighter_candidate(candidate, "short")
            or _candidate_is_midfield_assault_piece(candidate)
            or _candidate_is_short_range_assault_piece(candidate)
        )
        for index, candidate in enumerate(candidates)
    )


def _has_specialist_active_gunfighter_candidate(candidate: FireteamCandidate, range_band: str) -> bool:
    if not _is_specialist_row(candidate.row):
        return False
    if range_band == "long":
        return _candidate_has_active_attack(candidate) and _candidate_has_long_range(candidate)
    if range_band == "medium":
        return _candidate_has_active_attack(candidate) and _candidate_has_medium_range(candidate)
    if range_band == "short":
        return (
            _candidate_has_active_attack(candidate) and _candidate_has_short_range(candidate)
        ) or _candidate_is_short_range_assault_piece(candidate)
    return False


def _has_primary_fireteam_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return bool(_primary_plan_from_candidates(candidates))


def _has_command_specialist_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        _is_specialist_row(candidate.row)
        and (_has_chain_of_command(candidate.row) or _has_counterintelligence(candidate.row))
        for candidate in candidates
    )


def _is_expensive_team(total_points: float, expensive_count: int) -> bool:
    return total_points >= 100 or expensive_count >= 2


def _has_coherent_expensive_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if _has_redundant_expensive_attackers_same_range(candidates):
        return False
    return (
        _has_tag_plan(candidates)
        or _has_elite_attack_support_plan(candidates)
        or _has_double_threat_plan(candidates)
        or _has_command_anchor_plan(candidates)
        or _has_hacking_protection_plan(candidates)
        or _has_smoke_or_vision_assault_plan(candidates)
    )


def _has_tag_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_is_tag_or_big_str(candidate.row) for candidate in candidates):
        return False
    return (
        _has_engineer_support_for_tag_or_rem(candidates)
        or _has_fast_remote_partner(candidates)
        or _has_repeater_hacker_support(candidates)
        or _has_tag_plus_elite_bodyguard(candidates)
        or _has_pure_tag_duo(candidates)
    )


def _has_elite_attack_support_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_candidate_is_expensive_primary_active_or_aro_piece(candidate) for candidate in candidates):
        return False
    return (
        _has_doctor_support_for_elite_vita(candidates)
        or _has_engineer_support_for_tag_or_rem(candidates)
        or any(_has_tinbot(candidate.row) for candidate in candidates)
        or any(_has_smoke_eclipse_discoball_or_plus(candidate.row) for candidate in candidates)
        or any(_has_sensor_or_repeater_support(candidate.row) for candidate in candidates)
        or _has_cheap_support_members(candidates)
        or any(_has_order_bonus(candidate.row) for candidate in candidates)
    )


def _has_double_threat_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    threats = [
        candidate
        for candidate in candidates
        if (_row_points(candidate.row) >= 50 or _is_elite_body(candidate.row))
        and (_candidate_has_active_attack(candidate) or _candidate_has_reactive_attack(candidate))
    ]
    if len(threats) < 2:
        return False
    if _has_active_plus_aro_split_roles(threats):
        return True
    range_keys = {_primary_attack_range_key(candidate.row) for candidate in threats}
    return len(range_keys) >= 2


def _has_command_anchor_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_is_expensive_command_piece(candidate.row) for candidate in candidates):
        return False
    return (
        any(_has_chain_of_command(candidate.row) for candidate in candidates)
        or any(_has_decoy(candidate.row) for candidate in candidates)
        or any(_has_nco(candidate.row) for candidate in candidates)
        or _has_cheap_support_members(candidates)
        or _has_doctor_support_for_elite_vita(candidates)
        or any(_has_tinbot(candidate.row) for candidate in candidates)
    )


def _has_hacking_protection_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_is_expensive_hi_tag_or_hacker(candidate.row) for candidate in candidates):
        return False
    return (
        any(_has_tinbot(candidate.row) for candidate in candidates)
        or any(_is_killer_hacker(candidate.row) for candidate in candidates)
        or any(_has_pitcher(candidate.row) for candidate in candidates)
        or any(_is_repeater_remote(candidate.row) for candidate in candidates)
        or any(_has_hacking_device_plus(candidate.row) for candidate in candidates)
    )


def _has_smoke_or_vision_assault_plan(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_expensive_or_elite_attacker(candidate) for candidate in candidates) and any(
        _has_smoke_eclipse_discoball_or_plus(candidate.row) for candidate in candidates
    )


def _is_tag_or_big_str(row: Mapping[str, Any]) -> bool:
    return _is_tag_profile(row) or (
        _has_str_profile(row) and (_row_points(row) >= 50 or _row_score(row, "str") >= 2)
    )


def _has_fast_remote_partner(candidates: Sequence[FireteamCandidate]) -> bool:
    if not any(_is_tag_or_big_str(candidate.row) for candidate in candidates):
        return False
    return any(
        _has_fast_remote_partner_member(candidate) and _candidate_is_tag_support_piece(candidate)
        for candidate in candidates
    )


def _has_repeater_hacker_support(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_hacker(candidate.row) for candidate in candidates) and any(
        _has_pitcher_or_repeater(candidate.row) for candidate in candidates
    )


def _candidate_is_expensive_primary_active_or_aro_piece(candidate: FireteamCandidate) -> bool:
    return _row_points(candidate.row) >= 50 and (
        _candidate_is_primary_active_piece(candidate)
        or _candidate_is_primary_aro_piece(candidate)
        or _candidate_is_tag_active_piece(candidate)
    )


def _has_smoke_eclipse_discoball_or_plus(row: Mapping[str, Any]) -> bool:
    return _has_smoke_or_eclipse(row) or _has_discoball(row) or _has_hacking_device_plus(row)


def _has_sensor_or_repeater_support(row: Mapping[str, Any]) -> bool:
    return _has_sensor(row) or _has_pitcher_or_repeater(row)


def _has_cheap_support_members(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(_is_cheap_support_member(candidate.row) for candidate in candidates)


def _cheap_member_score_value(candidates: Sequence[FireteamCandidate]) -> float:
    return sum(
        1.0 + ((20.0 - points) / 10.0)
        for candidate in candidates
        if 0 < (points := _row_points(candidate.row)) < 20
    )


def _is_expensive_command_piece(row: Mapping[str, Any]) -> bool:
    return _row_points(row) >= 35 and (
        _is_lieutenant_row(row)
        or _has_strategos(row)
        or _has_chain_of_command(row)
    )


def _is_command_piece(row: Mapping[str, Any]) -> bool:
    return (
        _is_lieutenant_row(row)
        or _has_strategos(row)
        or _has_chain_of_command(row)
        or _has_counterintelligence(row)
        or _has_decoy(row)
        or bool(_ft_master_target_terms(row))
    )


def _is_expensive_hi_tag_or_hacker(row: Mapping[str, Any]) -> bool:
    return _row_points(row) >= 35 and (_is_hi_profile(row) or _is_tag_profile(row) or _is_hacker(row))


def _has_pitcher(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "pitcher" in text or "fastpanda" in text


def _is_repeater_remote(row: Mapping[str, Any]) -> bool:
    return _is_rem_profile(row) and _has_pitcher_or_repeater(row)


def _has_hacking_device_plus(row: Mapping[str, Any]) -> bool:
    return "hacking device plus" in _row_text(row)


def _is_expensive_or_elite_attacker(candidate: FireteamCandidate) -> bool:
    return (
        _row_points(candidate.row) >= 50
        or _candidate_is_elite_active_piece(candidate)
        or _candidate_is_primary_aro_piece(candidate)
    ) and (_candidate_has_active_attack(candidate) or _candidate_has_reactive_attack(candidate))


def _has_redundant_expensive_attackers_same_range(candidates: Sequence[FireteamCandidate]) -> bool:
    expensive_attackers = [
        candidate
        for candidate in candidates
        if _row_points(candidate.row) >= 50
        and (_candidate_is_primary_active_piece(candidate) or _candidate_is_primary_aro_piece(candidate))
    ]
    if len(expensive_attackers) < 2 or _has_active_plus_aro_split_roles(candidates) or _has_pure_tag_duo(candidates):
        return False
    range_keys = {_primary_attack_range_key(candidate.row) for candidate in expensive_attackers}
    return len(range_keys) == 1


def _primary_attack_range_key(row: Mapping[str, Any]) -> str:
    if _has_long_range_weapon(row):
        return "long"
    if _has_medium_range_weapon(row):
        return "medium"
    if _has_non_light_shotgun(row) or _has_direct_template_weapon(row):
        return "short"
    return "unknown"


def _has_support_without_supported_target(candidates: Sequence[FireteamCandidate]) -> bool:
    doctor_without_target = any(
        _has_doctor_or_paramedic(candidate.row) for candidate in candidates
    ) and not _has_doctor_support_for_elite_vita(candidates)
    engineer_without_target = any(
        _has_engineer_or_gizmokit(candidate.row) for candidate in candidates
    ) and not _has_engineer_support_for_tag_or_rem(candidates)
    return doctor_without_target or engineer_without_target


def _has_slow_support_dragging_fast_team(candidates: Sequence[FireteamCandidate]) -> bool:
    fast_attackers = [
        candidate
        for candidate in candidates
        if _candidate_has_active_attack(candidate) and _row_score(candidate.row, "move_first") >= 6
    ]
    if not fast_attackers:
        return False
    return any(
        (_has_doctor_or_paramedic(candidate.row) or _has_engineer_or_gizmokit(candidate.row))
        and 0 < _row_score(candidate.row, "move_first") <= 4
        for candidate in candidates
    )


def _is_active_attack_piece(candidate: FireteamCandidate) -> bool:
    return _candidate_has_active_attack(candidate) and _row_points(candidate.row) >= ACTIVE_ATTACK_PIECE_POINTS


def _is_cheap_support_member(row: Mapping[str, Any]) -> bool:
    points = _row_points(row)
    return 0 < points <= CHEAP_SUPPORT_POINTS


def _is_cheap_utility_specialist(row: Mapping[str, Any]) -> bool:
    return 0 < _row_points(row) <= CHEAP_SUPPORT_POINTS and _is_specialist_row(row) and (
        _has_vision_control(row)
        or _has_sensor(row)
        or _has_deployable_defense(row)
        or _has_direct_template_weapon(row)
        or _has_order_bonus(row)
        or _has_pitcher_or_repeater(row)
    )


def _has_cheap_vision_control(row: Mapping[str, Any]) -> bool:
    return 0 < _row_points(row) <= CHEAP_SUPPORT_POINTS and _has_vision_control(row)


def _has_redundant_vision_control(candidates: Sequence[FireteamCandidate]) -> bool:
    return sum(_has_vision_control(candidate.row) for candidate in candidates) >= 2


def _has_redundant_hackers(candidates: Sequence[FireteamCandidate]) -> bool:
    return sum(_is_hacker(candidate.row) for candidate in candidates) >= 2


def _has_redundant_doctor_paramedic(candidates: Sequence[FireteamCandidate]) -> bool:
    return sum(_has_doctor_or_paramedic(candidate.row) for candidate in candidates) >= 2


def _has_redundant_engineer_gizmokit(candidates: Sequence[FireteamCandidate]) -> bool:
    return sum(_has_engineer_or_gizmokit(candidate.row) for candidate in candidates) >= 2


def _has_duplicate_premium_weapon(candidates: Sequence[FireteamCandidate]) -> bool:
    return bool(_duplicate_premium_weapon_bases(candidates))


def _candidate_has_duplicate_premium_weapon(scored: ScoredFireteam, index: int) -> bool:
    duplicate_bases = _duplicate_premium_weapon_bases(scored.candidates)
    if not duplicate_bases:
        return False
    return bool(_premium_fireteam_weapon_bases(scored.candidates[index].row) & duplicate_bases)


def _duplicate_premium_weapon_bases(candidates: Sequence[FireteamCandidate]) -> set[str]:
    counts: dict[str, int] = {}
    for candidate in candidates:
        for base in _premium_fireteam_weapon_bases(candidate.row):
            counts[base] = counts.get(base, 0) + 1
    return {base for base, count in counts.items() if count >= 2}


def _premium_fireteam_weapon_bases(row: Mapping[str, Any]) -> set[str]:
    bases: set[str] = set()
    for weapon_text in _row_weapon_texts(row):
        if _is_disposable_weapon_text(weapon_text):
            continue
        for base, terms in PREMIUM_FIRETEAM_WEAPON_BASE_TERMS:
            if any(term in weapon_text for term in terms):
                bases.add(base)
                break
    return bases


def _has_ft_master_regularized_order(candidates: Sequence[FireteamCandidate]) -> bool:
    return bool(_ft_master_regularized_pair_indexes(candidates))


def _has_cheap_regularized_order(candidates: Sequence[FireteamCandidate]) -> bool:
    return any(
        0 < _row_points(candidates[target_index].row) <= 10
        for _, target_index in _ft_master_regularized_pair_indexes(candidates)
    )


def _has_ft_master_non_target_member(candidates: Sequence[FireteamCandidate]) -> bool:
    pairs = _ft_master_regularized_pair_indexes(candidates)
    if not pairs:
        return False
    protected_indexes = {index for pair in pairs for index in pair}
    return any(index not in protected_indexes for index, _candidate in enumerate(candidates))


def _is_ft_master_enabler(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    return any(master_index == index for master_index, _ in _ft_master_regularized_pair_indexes(candidates))


def _is_ft_master_regularized_target(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    return any(target_index == index for _, target_index in _ft_master_regularized_pair_indexes(candidates))


def _is_cheap_ft_master_regularized_target(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    return _is_ft_master_regularized_target(candidates, index) and 0 < _row_points(candidates[index].row) <= 10


def _is_ft_master_bracket_target(candidates: Sequence[FireteamCandidate], index: int) -> bool:
    return any(
        index in _ft_master_bracket_target_indexes(candidates, master_index)
        for master_index, master_candidate in enumerate(candidates)
        if _ft_master_target_terms(master_candidate.row)
    )


def _ft_master_bracket_target_indexes(
    candidates: Sequence[FireteamCandidate],
    master_index: int,
) -> tuple[int, ...]:
    target_terms = _ft_master_target_terms(candidates[master_index].row)
    if not target_terms:
        return ()
    return tuple(
        target_index
        for target_index, target_candidate in enumerate(candidates)
        if target_index != master_index and _ft_master_terms_match_row(target_terms, target_candidate.row)
    )


def _ft_master_regularized_pair_indexes(candidates: Sequence[FireteamCandidate]) -> tuple[tuple[int, int], ...]:
    pairs: list[tuple[int, int]] = []
    for master_index, master_candidate in enumerate(candidates):
        target_terms = _ft_master_target_terms(master_candidate.row)
        if not target_terms:
            continue
        for target_index, target_candidate in enumerate(candidates):
            if target_index == master_index or not _is_irregular_row(target_candidate.row):
                continue
            if _ft_master_terms_match_row(target_terms, target_candidate.row):
                pairs.append((master_index, target_index))
    return tuple(pairs)


def _ft_master_target_terms(row: Mapping[str, Any]) -> tuple[str, ...]:
    raw_values = [
        *_json_string_items(row.get("skill_names_json")),
        str(row.get("unit_option_name") or ""),
        str(row.get("option_name") or ""),
    ]
    terms: set[str] = set()
    for value in raw_values:
        for match in re.finditer(r"\bFT\s*Master\s*\[([^\]]+)\]", value, flags=re.IGNORECASE):
            for raw_term in re.split(r"[,;/]|\bor\b", match.group(1), flags=re.IGNORECASE):
                normalized = _normalize_text(raw_term)
                if not normalized:
                    continue
                terms.update(_ft_master_match_terms(normalized))
    return tuple(sorted(terms))


def _ft_master_terms_match_row(terms: Sequence[str], row: Mapping[str, Any]) -> bool:
    identity_text = _ft_master_identity_text(row)
    return any(term and term in identity_text for term in terms)


def _ft_master_identity_text(row: Mapping[str, Any]) -> str:
    return _normalize_text(
        " ".join(
            str(row.get(key) or "")
            for key in ("profile_name", "option_name", "unit_option_name")
        )
    )


def _ft_master_match_terms(term: str) -> set[str]:
    terms = {term}
    if term.endswith("ies") and len(term) > 3:
        terms.add(f"{term[:-3]}y")
    if term.endswith("s") and len(term) > 3:
        terms.add(term[:-1])
    return terms


def _is_irregular_row(row: Mapping[str, Any]) -> bool:
    return _truthy(row.get("is_irregular"))


def _has_doctor_or_engineer(row: Mapping[str, Any]) -> bool:
    return _has_doctor(row) or _has_engineer(row)


def _has_doctor_or_paramedic(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(term in text for term in ("doctor", "paramedic", "medikit", "medi kit"))


def _has_engineer_or_gizmokit(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(term in text for term in ("engineer", "gizmokit", "gizmo kit"))


def _has_real_engineer(row: Mapping[str, Any]) -> bool:
    return "engineer" in _row_text(row)


def _has_doctor(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(term in text for term in ("doctor", "paramedic", "medikit", "medi kit"))


def _has_engineer(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(term in text for term in ("engineer", "gizmokit", "gizmo kit", "deactivator"))


def _is_high_value_vita_unit(row: Mapping[str, Any]) -> bool:
    return (
        _row_points(row) >= HIGH_VALUE_VITA_POINTS
        and _row_score(row, "w") > 0
        and not _has_str_profile(row)
    )


def _candidate_is_elite_vita_anchor(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _row_score(row, "w") >= 2
        and not _has_str_profile(row)
        and (
            _row_points(row) >= 32
            or _candidate_is_primary_active_piece(candidate)
            or _candidate_is_primary_midfield_assault_piece(candidate)
            or _candidate_is_primary_aro_piece(candidate)
        )
    )


def _has_str_profile(row: Mapping[str, Any]) -> bool:
    profile_type = _normalize_text(row.get("type"))
    return _truthy(row.get("is_structure")) or profile_type in {"rem", "tag"}


def _has_superjump_or_climbing(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "super jump" in text or "superjump" in text or "climbing plus" in text


def _is_lieutenant_row(row: Mapping[str, Any]) -> bool:
    return "lieutenant" in _row_text(row) or _normalize_text(row.get("Leadership")) == "lt"


def _lieutenant_pair_key(row: Mapping[str, Any]) -> str:
    text = str(
        row.get("unit_option_name")
        or row.get("option_name")
        or row.get("profile_name")
        or ""
    )
    text = re.sub(r"\bLieutenant\b(?:\s*\[[^\]]*\])?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bLT\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+,", ",", text)
    text = re.sub(r",\s*,", ",", text)
    return _normalize_text(text)


def _has_direct_template_weapon(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "direct template",
            "chain rifle",
            "chain colt",
            "flamethrower",
            "nanopulser",
            "pulzar",
            "pistolero template",
            "light shotgun",
            "heavy shotgun",
            "boarding shotgun",
        )
    )


def _has_short_range_template(row: Mapping[str, Any]) -> bool:
    return _has_direct_template_weapon(row)


def _has_attack_grenade_weapon(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "grenade" in text
        and "grenade launcher" not in text
        and "smoke grenade" not in text
        and "eclipse grenade" not in text
    )


def _is_specialist_row(row: Mapping[str, Any]) -> bool:
    return _truthy(row.get("is_specialist"))


def _has_order_bonus(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "tactical awareness",
            "tacaware",
            "nco",
            "lieutenant 1 order",
            "lieutenant plus 1 order",
            "lt 1 order",
        )
    )


def _has_tactical_awareness(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "tactical awareness" in text or "tacaware" in text


def _has_nco(row: Mapping[str, Any]) -> bool:
    return "nco" in _row_text(row)


def _has_sensor(row: Mapping[str, Any]) -> bool:
    return "sensor" in _row_text(row)


def _has_tinbot(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "tinbot" in text or "firewall" in text


def _is_hacker(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "hacking device",
            "hacking device plus",
            "killer hacking device",
            "evo hacking device",
        )
    )


def _is_killer_hacker(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "killer hacking device" in text or "killer hacker" in text


def _has_pitcher_or_repeater(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "pitcher",
            "repeater",
            "deployable repeater",
            "fastpanda",
            "repeater network",
        )
    )


def _has_deployable_repeater(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(term in text for term in ("deployable repeater", "fastpanda", "fast panda"))


def _has_chain_of_command(row: Mapping[str, Any]) -> bool:
    return "chain of command" in _row_text(row)


def _has_counterintelligence(row: Mapping[str, Any]) -> bool:
    return "counterintelligence" in _row_text(row)


def _has_decoy(row: Mapping[str, Any]) -> bool:
    return "decoy" in _row_text(row)


def _has_strategos(row: Mapping[str, Any]) -> bool:
    return "strategos" in _row_text(row)


def _has_vision_control(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "smoke grenade",
            "smoke grenade launcher",
            "eclipse grenade",
            "eclipse grenade launcher",
            "disco ball",
            "disco baller",
            "discoball",
            "discoballer",
            "hacking device plus",
        )
    )


def _has_smoke_or_eclipse(row: Mapping[str, Any]) -> bool:
    return _has_smoke(row) or _has_eclipse(row)


def _has_smoke(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "smoke grenade" in text or "smoke grenade launcher" in text


def _has_eclipse(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "eclipse grenade" in text or "eclipse grenade launcher" in text


def _has_discoball_or_eclipse(row: Mapping[str, Any]) -> bool:
    return _has_discoball(row) or _has_eclipse(row)


def _has_discoball(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return _has_discoball_text(text)


def _has_discoball_text(text: str) -> bool:
    return (
        "discoball" in text
        or "discoballer" in text
        or "disco ball" in text
        or "disco baller" in text
    )


def _has_msv(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "multispectral visor" in text or "msv" in text


def _has_albedo(row: Mapping[str, Any]) -> bool:
    return "albedo" in _row_text(row)


def _has_drop_bears(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "drop bear" in text or "dropbear" in text


def _has_deployment_advantage(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return any(
        term in text
        for term in (
            "forward deployment",
            "infiltration",
            "scout",
            "mechanized deployment",
            "hidden deployment",
            "camouflage",
            "impersonation",
        )
    )


def _has_close_assault_delivery(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        _has_smoke_or_eclipse(row)
        or _has_deployment_advantage(row)
        or "berserk" in text
        or "martial arts" in text
        or "natural born warrior" in text
        or "dodge +3" in text
        or "dodge +6" in text
        or "super jump" in text
        or "superjump" in text
        or "climbing plus" in text
    )


def _has_elite_attack_trait(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "mimetism" in text
        or _has_msv(row)
        or "marksmanship" in text
        or _has_tactical_awareness(row)
        or _has_nco(row)
        or _row_score(row, "bs") >= 13
        or _is_elite_body(row)
    )


def _has_offensive_or_defensive_mod(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "mimetism" in text
        or "marksmanship" in text
        or _has_msv(row)
        or "bs attack" in text
        or "neurocinetics" in text
        or "neurokinetics" in text
        or "total reaction" in text
        or "immunity" in text
        or "remote presence" in text
        or "no wound incapacitation" in text
        or "dogged" in text
        or "regeneration" in text
        or "limited cover" in text
        or "sixth sense" in text
    )


def _has_special_attack_mods(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "mimetism" in text
        or "marksmanship" in text
        or _has_msv(row)
        or _has_albedo(row)
        or "bs attack" in text
        or _has_tactical_awareness(row)
        or _has_nco(row)
        or _has_deployment_advantage(row)
    )


def _has_defensive_utility(row: Mapping[str, Any]) -> bool:
    return (
        _has_deployable_defense(row)
        or _has_minelayer_or_mine_dispenser(row)
        or _has_decoy(row)
        or _has_tinbot(row)
        or _has_number_two(row)
        or _has_sensor(row)
        or _has_direct_template_weapon(row)
        or _has_offensive_or_defensive_mod(row)
    )


def _has_defensive_or_reactive_skill(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "mimetism" in text
        or "neurocinetics" in text
        or "neurokinetics" in text
        or "total reaction" in text
        or "bs attack 1sd" in text
        or "bs attack 1 sd" in text
        or "remote presence" in text
        or "no wound incapacitation" in text
        or "dogged" in text
        or "regeneration" in text
        or _has_msv(row)
    )


def _has_regeneration_or_nwi(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return "regeneration" in text or "no wound incapacitation" in text


def _has_dogged(row: Mapping[str, Any]) -> bool:
    return "dogged" in _row_text(row)


def _has_warhorse(row: Mapping[str, Any]) -> bool:
    return "warhorse" in _row_text(row)


def _has_bs_attack_plus_one_sd_text(row: Mapping[str, Any]) -> bool:
    text = _row_text(row)
    return (
        "bs attack 1sd" in text
        or "bs attack 1 sd" in text
        or "bs attack [+1sd]" in text
        or "bs attack [+1 sd]" in text
    )


def _has_bs_attack_minus_three_text(row: Mapping[str, Any]) -> bool:
    raw_text = _row_raw_text(row).casefold()
    return bool(re.search(r"\bbs\s*attack\s*\[\s*-\s*3\s*\]", raw_text))


def _candidate_has_midfield_or_assault_role(candidate: FireteamCandidate) -> bool:
    row = candidate.row
    return (
        _candidate_is_midfield_assault_candidate(candidate)
        or _has_forward_role(row)
        or _has_albedo(row)
        or _has_drop_bears(row)
        or _candidate_has_direct_template(candidate)
        or _candidate_has_ph_grenade_short_range(candidate)
        or _has_close_assault_delivery(row)
    )


def _is_basic_line_trooper(row: Mapping[str, Any]) -> bool:
    category_text = _normalize_text(row.get("category") or row.get("classification") or row.get("Classification"))
    if category_text:
        return "line troop" in category_text or "garrison" in category_text
    return False


def _is_elite_body(row: Mapping[str, Any]) -> bool:
    return (
        _is_tag_profile(row)
        or _is_hi_profile(row)
        or _row_points(row) >= 35
        or _row_score(row, "w") >= 2
        or _row_score(row, "str") >= 2
        or _row_score(row, "arm") >= 4
        or (_has_str_profile(row) and _row_score(row, "arm") >= 3)
    )


def _is_tag_profile(row: Mapping[str, Any]) -> bool:
    return _row_type(row) == "tag"


def _is_hi_profile(row: Mapping[str, Any]) -> bool:
    return _row_type(row) == "hi"


def _is_rem_profile(row: Mapping[str, Any]) -> bool:
    return _row_type(row) == "rem"


def _row_type(row: Mapping[str, Any]) -> str:
    return _normalize_text(row.get("type"))


def _has_fireteam_blocking_peripheral(peripherals: Sequence[Any]) -> bool:
    return any(not _is_ancillary_peripheral(peripheral) for peripheral in peripherals)


def _is_ancillary_peripheral(peripheral: Any) -> bool:
    text = _normalize_text(_flatten_text(peripheral))
    return "ancillary" in text or "crabbot" in text


def _keeps_bonus_level_2_after_loss(fireteam: BuiltFireteam) -> bool:
    if len(fireteam.member_matches) < 3:
        return False
    for index in range(len(fireteam.member_matches)):
        remaining = [
            match
            for match_index, match in enumerate(fireteam.member_matches)
            if match_index != index
        ]
        bonus_level = max(
            (group.member_count for group in _bonus_groups_for_matches(remaining)),
            default=1,
        )
        if bonus_level < 2:
            return False
    return True


def _row_points(row: Mapping[str, Any]) -> float:
    return _row_score(row, "points")


def _row_score(row: Mapping[str, Any], key: str) -> float:
    value = row.get(key)
    if _is_missing_value(value):
        return 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _row_text(row: Mapping[str, Any]) -> str:
    cache_key = id(row)
    cached = _ROW_TEXT_CACHE.get(cache_key)
    if cached is not None:
        return cached
    pieces: list[str] = []
    for key in (
        "profile_name",
        "option_name",
        "unit_option_name",
        "category",
        "type",
        "skill_names_json",
        "equipment_names_json",
        "weapon_names_json",
        "peripherals_json",
        "fireteams_json",
        "Leadership",
        "Offense",
        "Defense",
        "ARO",
    ):
        pieces.append(_flatten_text(row.get(key)))
    text = _normalize_text(" ".join(pieces))
    _ROW_TEXT_CACHE[cache_key] = text
    return text


def _row_raw_text(row: Mapping[str, Any]) -> str:
    return " ".join(
        _flatten_text(row.get(key))
        for key in (
            "profile_name",
            "option_name",
            "unit_option_name",
            "category",
            "type",
            "skill_names_json",
            "equipment_names_json",
            "weapon_names_json",
            "peripherals_json",
            "fireteams_json",
            "Leadership",
            "Offense",
            "Defense",
            "ARO",
        )
    )


def _flatten_text(value: Any) -> str:
    if _is_missing_value(value):
        return ""
    if isinstance(value, Mapping):
        return " ".join(_flatten_text(item) for item in value.values())
    if isinstance(value, Sequence) and not isinstance(value, str | bytes):
        return " ".join(_flatten_text(item) for item in value)
    try:
        loaded = json.loads(str(value))
    except (TypeError, ValueError, json.JSONDecodeError):
        return str(value or "")
    if isinstance(loaded, Mapping):
        return _flatten_text(loaded)
    if isinstance(loaded, list):
        return _flatten_text(loaded)
    return str(value or "")


def _build_fireteam_for_table(
    chart: SectorialFireteamChart,
    table: FireteamTable,
    kind: str,
    members: tuple[FireteamMember, ...],
) -> FireteamBuildResult:
    rules = table.rules + chart.wildcard_rules
    possible_rule_indexes: list[list[int]] = []
    errors: list[str] = []
    for member in members:
        possible = [
            index
            for index, rule in enumerate(rules)
            if _member_matches_rule(member, rule)
        ]
        if not possible:
            errors.append(
                f"{member.label!r} does not match any allowed unit row for {table.name!r}"
            )
        possible_rule_indexes.append(possible)
    if errors:
        return FireteamBuildResult(ok=False, errors=tuple(errors))

    assignment = _find_rule_assignment(possible_rule_indexes, rules, table)
    if assignment is None:
        return FireteamBuildResult(
            ok=False,
            errors=tuple(_constraint_diagnostics(members, possible_rule_indexes, rules, table)),
        )

    matches = tuple(
        FireteamMemberMatch(member=member, rule=rules[rule_index])
        for member, rule_index in zip(members, assignment, strict=True)
    )
    bonus_groups = _bonus_groups_for_matches(matches)
    fireteam_bonus_level = max((group.member_count for group in bonus_groups), default=1)
    built = BuiltFireteam(
        sectorial_id=chart.sectorial_id,
        fireteam_type=kind,
        table_name=table.name,
        members=members,
        member_matches=matches,
        bonus_groups=bonus_groups,
        fireteam_bonus_level=fireteam_bonus_level,
    )
    return FireteamBuildResult(ok=True, fireteam=built)


def _find_rule_assignment(
    possible_rule_indexes: Sequence[Sequence[int]],
    rules: Sequence[FireteamUnitRule],
    table: FireteamTable,
) -> tuple[int, ...] | None:
    order = sorted(range(len(possible_rule_indexes)), key=lambda index: len(possible_rule_indexes[index]))
    counts = [0] * len(rules)
    assignment = [-1] * len(possible_rule_indexes)

    def dfs(position: int) -> tuple[int, ...] | None:
        if position >= len(order):
            if _assignment_satisfies_constraints(counts, rules, table):
                return tuple(assignment)
            return None
        member_index = order[position]
        for rule_index in possible_rule_indexes[member_index]:
            maximum = rules[rule_index].max_count
            if maximum is not None and counts[rule_index] >= maximum:
                continue
            counts[rule_index] += 1
            assignment[member_index] = rule_index
            if result := dfs(position + 1):
                return result
            assignment[member_index] = -1
            counts[rule_index] -= 1
        return None

    return dfs(0)


def _assignment_satisfies_constraints(
    counts: Sequence[int],
    rules: Sequence[FireteamUnitRule],
    table: FireteamTable,
) -> bool:
    for count, rule in zip(counts, rules, strict=True):
        if count < rule.min_count:
            return False
    required_indexes = [
        index
        for index, rule in enumerate(rules)
        if not rule.wildcard and rule.required
    ]
    if required_indexes and not any(counts[index] > 0 for index in required_indexes):
        return False
    if table.rules and not any(counts[index] > 0 for index, rule in enumerate(rules) if not rule.wildcard):
        return False
    return True


def _constraint_diagnostics(
    members: Sequence[FireteamMember],
    possible_rule_indexes: Sequence[Sequence[int]],
    rules: Sequence[FireteamUnitRule],
    table: FireteamTable,
) -> list[str]:
    errors: list[str] = []
    for rule_index, rule in enumerate(rules):
        possible_count = sum(1 for possible in possible_rule_indexes if rule_index in possible)
        if rule.min_count > 0 and possible_count < rule.min_count:
            errors.append(
                f"{table.name!r} requires at least {rule.min_count} member(s) matching {_rule_label(rule)!r}"
            )
    required_rules = [
        rule
        for rule_index, rule in enumerate(rules)
        if not rule.wildcard and rule.required and any(rule_index in possible for possible in possible_rule_indexes)
    ]
    if any(rule.required for rule in table.rules) and not required_rules:
        required_labels = ", ".join(_rule_label(rule) for rule in table.rules if rule.required)
        errors.append(f"{table.name!r} requires at least one required chart row: {required_labels}")
    if not errors:
        member_labels = ", ".join(member.label for member in members)
        errors.append(
            f"{table.name!r} cannot assign [{member_labels}] while satisfying min/max and required chart rows"
        )
    return errors


def _basic_roster_errors(
    chart: SectorialFireteamChart,
    kind: str,
    members: Sequence[FireteamMember],
    existing_fireteams: Sequence[BuiltFireteam | Mapping[str, Any]],
) -> tuple[str, ...]:
    errors: list[str] = []
    min_size, max_size = FIRETEAM_SIZES[kind]
    if not min_size <= len(members) <= max_size:
        if min_size == max_size:
            errors.append(f"{kind} requires {min_size} trooper(s)")
        else:
            errors.append(f"{kind} requires {min_size}-{max_size} troopers")

    limit = chart.limit_for(kind)
    if limit == 0:
        errors.append(f"{kind} fireteams are not allowed in this sectorial")
    elif limit is not None and _existing_fireteam_count(existing_fireteams, kind, chart.sectorial_id) >= limit:
        errors.append(f"{kind} fireteam limit of {limit} has already been reached")

    chart_sectorial_id = chart.sectorial_id
    for member in members:
        if chart_sectorial_id is not None and member.sectorial_id is not None and member.sectorial_id != chart_sectorial_id:
            errors.append(f"{member.label!r} belongs to sectorial {member.sectorial_id}, not {chart_sectorial_id}")
        errors.extend(_member_eligibility_errors(member))
    return tuple(errors)


def _member_eligibility_errors(member: FireteamMember) -> list[str]:
    text = _member_search_text(member)
    errors: list[str] = []
    if member.is_peripheral:
        errors.append(f"{member.label!r} is a Peripheral and cannot join a Fireteam")
    if member.is_controller:
        errors.append(f"{member.label!r} is a Peripheral Controller and cannot join a Fireteam")
    if member.deploys_as_marker:
        errors.append(f"{member.label!r} is in Marker form and cannot join a Fireteam")
    if member.has_infiltration or "infiltration" in text:
        errors.append(f"{member.label!r} has Infiltration and cannot join a Fireteam")
    if member.has_airborne_deployment or any(
        term in text for term in ("airborne deployment", "combat jump", "parachutist", "drop troop")
    ):
        errors.append(f"{member.label!r} has an Airborne Deployment skill and cannot join a Fireteam")
    if member.in_suppressive_fire:
        errors.append(f"{member.label!r} is in Suppressive Fire State and cannot join a Fireteam")
    if member.deploys_in_decoy_state or "decoy" in text:
        errors.append(f"{member.label!r} deploys in Decoy State and cannot join a Fireteam")
    if member.is_isolated:
        errors.append(f"{member.label!r} is Isolated and cannot join a Fireteam")
    if member.is_null_state:
        errors.append(f"{member.label!r} is in a Null State and cannot join a Fireteam")
    return errors


def _existing_fireteam_count(
    existing_fireteams: Sequence[BuiltFireteam | Mapping[str, Any]],
    kind: str,
    sectorial_id: int | None,
) -> int:
    count = 0
    for fireteam in existing_fireteams:
        if isinstance(fireteam, BuiltFireteam):
            existing_kind = fireteam.fireteam_type
            existing_sectorial_id = fireteam.sectorial_id
        else:
            existing_kind = fireteam.get("fireteam_type") or fireteam.get("kind") or fireteam.get("type")
            existing_sectorial_id = _to_int(fireteam.get("sectorial_id") or fireteam.get("target_id"))
        if _valid_fireteam_type(existing_kind) != kind:
            continue
        if sectorial_id is not None and existing_sectorial_id not in (None, sectorial_id):
            continue
        count += 1
    return count


def _member_matches_rule(member: FireteamMember, rule: FireteamUnitRule) -> bool:
    if not _member_matches_rule_identity(member, rule):
        return False
    requirement = _fto_requirement(rule)
    if requirement is None:
        return True
    return _member_satisfies_fto_requirement(member, requirement)


def _member_matches_rule_identity(member: FireteamMember, rule: FireteamUnitRule) -> bool:
    if rule.slug and member.unit_slug and _normalize_slug(rule.slug) == _normalize_slug(member.unit_slug):
        return True
    rule_name = _normalize_text(_strip_fto(rule.name))
    if not rule_name:
        return False
    rule_tokens = rule_name.split()
    for name in _member_identity_names(member):
        member_name = _normalize_text(_strip_fto(name))
        if not member_name:
            continue
        if member_name == rule_name:
            return True
        member_tokens = member_name.split()
        if len(rule_tokens) == 1 and any(_token_matches(rule_tokens[0], token) for token in member_tokens):
            return True
        if _tokens_are_ordered_subset(rule_tokens, member_tokens):
            return True
    return False


def _member_identity_names(member: FireteamMember) -> tuple[str, ...]:
    return tuple(
        str(value)
        for value in (
            member.unit_name,
            member.profile_name,
            member.option_name,
            member.unit_option_name,
            member.label,
        )
        if value
    )


def _tokens_are_ordered_subset(needle: Sequence[str], haystack: Sequence[str]) -> bool:
    if not needle:
        return False
    position = 0
    for token in haystack:
        if _token_matches(needle[position], token):
            position += 1
            if position == len(needle):
                return True
    return False


def _token_matches(left: str, right: str) -> bool:
    return left == right or _singular_token(left) == _singular_token(right)


def _singular_token(value: str) -> str:
    if len(value) > 4 and value.endswith("ies"):
        return f"{value[:-3]}y"
    if len(value) > 3 and value.endswith("s"):
        return value[:-1]
    return value


def _fto_requirement(rule: FireteamUnitRule) -> str | None:
    text = " ".join(str(value or "") for value in (rule.name, rule.comment))
    match = re.search(r"\bFTO[-\s]*(\d+)\b", text, flags=re.IGNORECASE)
    if match:
        return f"FTO-{match.group(1)}"
    if re.search(r"\bFTO\b", text, flags=re.IGNORECASE):
        return "FTO"
    return None


def _member_satisfies_fto_requirement(member: FireteamMember, requirement: str) -> bool:
    text = " ".join(
        str(value or "")
        for value in (
            member.option_name,
            member.unit_option_name,
            member.profile_name,
            member.label,
        )
    )
    if requirement == "FTO":
        return re.search(r"\bFTO(?:[-\s]*\d+)?\b", text, flags=re.IGNORECASE) is not None
    number = re.escape(requirement.split("-", 1)[1])
    return re.search(rf"\bFTO[-\s]*{number}\b", text, flags=re.IGNORECASE) is not None


def _bonus_groups_for_matches(matches: Sequence[FireteamMemberMatch]) -> tuple[FireteamBonusGroup, ...]:
    members_by_label: dict[str, set[str]] = {}
    display_by_label: dict[str, str] = {}
    for match in matches:
        for raw_label in _bonus_labels(match):
            label = _normalize_bonus_label(raw_label)
            if not label:
                continue
            members_by_label.setdefault(label, set()).add(match.member.label)
            display_by_label.setdefault(label, _display_bonus_label(raw_label))
    groups = [
        FireteamBonusGroup(
            label=display_by_label[label],
            member_count=len(member_labels),
            member_labels=tuple(sorted(member_labels)),
        )
        for label, member_labels in members_by_label.items()
        if len(member_labels) >= 2
    ]
    return tuple(sorted(groups, key=lambda group: (-group.member_count, group.label.casefold())))


def _bonus_labels(match: FireteamMemberMatch) -> tuple[str, ...]:
    member = match.member
    rule = match.rule
    labels: list[str] = []
    labels.extend(
        str(value)
        for value in (
            member.unit_name,
            member.profile_name,
            rule.name,
            *member.fireteam_keywords,
        )
        if value
    )
    labels.extend(_bracket_keywords(rule.comment))
    return tuple(labels)


def _bracket_keywords(value: Any) -> tuple[str, ...]:
    text = str(value or "")
    keywords: list[str] = []
    for raw_group in re.findall(r"[\[(]([^\])]+)[\])]", text):
        for token in re.split(r"[,/;]", raw_group):
            cleaned = _strip_fto(token).strip()
            if cleaned:
                keywords.append(cleaned)
    return tuple(keywords)


def _normalize_bonus_label(value: Any) -> str:
    text = _normalize_text(_strip_fto(value))
    ignored = {"fireteam", "fireteams", "fto"}
    return "" if text in ignored else text


def _display_bonus_label(value: Any) -> str:
    text = str(_strip_fto(value)).strip()
    return re.sub(r"\s+", " ", text) or "Unknown"


def _unit_rule_from_chart_unit(
    item: Any,
    *,
    source_index: int,
    wildcard: bool,
) -> FireteamUnitRule:
    item_map = _as_mapping(item)
    raw_min = _first_present(item_map, "min", "minimum")
    required = _truthy(item_map.get("required")) or str(raw_min).strip() == "*"
    min_count = 0 if str(raw_min).strip() == "*" else (_to_int(raw_min) or 0)
    return FireteamUnitRule(
        name=_optional_text(item_map.get("name")),
        slug=_optional_text(item_map.get("slug")),
        min_count=min_count,
        max_count=_parse_max_count(_first_present(item_map, "max", "maximum")),
        comment=_optional_text(item_map.get("comment")),
        required=required,
        wildcard=wildcard,
        source_index=source_index,
        payload=item_map,
    )


def _is_wildcard_table(table: Mapping[str, Any], allowed_types: Sequence[str]) -> bool:
    name = _normalize_text(table.get("name") or table.get("label"))
    return "wildcard" in name or (not allowed_types and name in {"wildcards", "wildcard"})


def _is_reinforcement_table(table: Mapping[str, Any]) -> bool:
    text = _normalize_text(" ".join(str(table.get(key) or "") for key in ("name", "label", "obs", "desc")))
    return "reinforcement" in text or "reinforcements" in text


def _parse_fireteam_limit(value: Any) -> int | None:
    if value is None:
        return None
    text = str(value).strip().casefold()
    if text in {"unlimited", "infinite", "inf"}:
        return None
    parsed = _to_int(value)
    if parsed is None:
        return None
    return None if parsed >= UNLIMITED_FIRETEAM_LIMIT else max(parsed, 0)


def _parse_max_count(value: Any) -> int | None:
    if value is None:
        return None
    if str(value).strip() in {"*", ""}:
        return None
    parsed = _to_int(value)
    if parsed is None:
        return None
    return max(parsed, 0)


def _valid_fireteam_type(value: Any) -> str | None:
    try:
        return _fireteam_type(value)
    except ValueError:
        return None


def _fireteam_type(value: Any) -> str:
    kind = str(value or "").strip().upper()
    if kind not in FIRETEAM_SIZES:
        raise ValueError(f"unsupported fireteam type: {value!r}")
    return kind


def _coerce_member(member: FireteamMember | Mapping[str, Any]) -> FireteamMember:
    if isinstance(member, FireteamMember):
        return member
    return fireteam_member_from_profile_row(member)


def _member_search_text(member: FireteamMember) -> str:
    return _normalize_text(
        " ".join(
            [
                member.label,
                member.unit_name or "",
                member.profile_name or "",
                member.option_name or "",
                member.unit_option_name or "",
                " ".join(member.skills),
                " ".join(member.equipment),
                " ".join(member.weapons),
            ]
        )
    )


def _json_items(value: Any) -> list[Any]:
    if _is_missing_value(value):
        return []
    try:
        if value != value:
            return []
    except TypeError:
        pass
    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    try:
        loaded = json.loads(str(value))
    except (TypeError, ValueError, json.JSONDecodeError):
        return []
    if loaded is None:
        return []
    return loaded if isinstance(loaded, list) else [loaded]


def _json_string_items(value: Any) -> list[str]:
    return [str(item) for item in _json_items(value) if item is not None]


def _nonempty_parent_unit(parent_unit: Sequence[Any]) -> bool:
    return bool(parent_unit and any(item not in (None, "null") for item in parent_unit))


def _as_mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def _first_present(mapping: Mapping[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in mapping:
            return mapping[key]
    return None


def _to_int(value: Any) -> int | None:
    if _is_missing_value(value) or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _optional_text(value: Any) -> str | None:
    if _is_missing_value(value):
        return None
    text = str(value).strip()
    return text or None


def _truthy(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if _is_missing_value(value):
        return False
    text = str(value).strip().casefold()
    if text in {"", "0", "false", "no", "none", "nan", "null"}:
        return False
    return True


def _normalize_slug(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "-", _normalize_text(value)).strip("-")


def _normalize_text(value: Any) -> str:
    if _is_missing_value(value):
        return ""
    return _normalize_text_string(str(value or ""))


@lru_cache(maxsize=32768)
def _normalize_text_string(value: str) -> str:
    text = unicodedata.normalize("NFKD", value)
    text = "".join(char for char in text if not unicodedata.combining(char))
    text = text.replace("\xa0", " ")
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def _strip_fto(value: Any) -> str:
    return re.sub(r"\bFTO(?:[-\s]*\d+)?\b", "", str(value or ""), flags=re.IGNORECASE)


def _rule_label(rule: FireteamUnitRule) -> str:
    return rule.name or rule.slug or f"row {rule.source_index}"


def _is_missing_value(value: Any) -> bool:
    if value is None:
        return True
    if str(value) in {"<NA>", "NaT"}:
        return True
    try:
        return bool(value != value)
    except (TypeError, ValueError):
        return False


_CACHED_CANDIDATE_FUNCTION_NAMES = (
    "_candidate_is_primary_long_active_piece",
    "_candidate_is_budget_long_active_piece",
    "_candidate_has_long_range_active_weapon",
    "_candidate_is_elite_bodyguard",
    "_candidate_is_specialist_order_support",
    "_candidate_is_low_cost_aro_piece",
    "_candidate_is_cheap_support",
    "_candidate_is_elite_or_apex_anchor",
    "_candidate_is_cheap_sensor_vision_specialist",
    "_candidate_is_expensive_support",
    "_candidate_has_utility_support",
    "_candidate_is_cheap_paramedic_or_engineer",
    "_candidate_has_cheap_minelayer_or_deployable",
    "_candidate_is_cheap_defender",
    "_candidate_is_tag_support_piece",
    "_candidate_is_bad_tag_partner",
    "_candidate_is_competing_active_tag_partner",
    "_candidate_is_non_tag_high_burst_attacker",
    "_candidate_is_cheap_sensor_specialist_fast_rem",
    "_candidate_is_pathfinder_style_tag_support",
    "_candidate_is_mimetism_minus_6_rem",
    "_candidate_is_cheap_repeater_specialist",
    "_candidate_is_cheap_order_specialist",
    "_candidate_is_elite_close_support",
    "_candidate_is_static_aro",
    "_candidate_is_static_long_range_aro",
    "_candidate_is_forward_assault",
    "_candidate_is_forward_active_piece",
    "_candidate_has_sniper_family_weapon",
    "_candidate_has_missile_launcher",
    "_candidate_has_feuerbach",
    "_candidate_is_mobile_order_piece",
    "_candidate_is_mobile_specialist",
    "_candidate_has_short_or_mid_defense",
    "_candidate_has_attack_presence",
    "_candidate_has_active_attack",
    "_candidate_has_reactive_attack",
    "_candidate_has_good_attack",
    "_candidate_has_short_range",
    "_candidate_has_medium_range",
    "_candidate_has_long_range",
    "_candidate_has_direct_template",
    "_candidate_has_ph_grenade_short_range",
    "_candidate_is_primary_active_piece",
    "_candidate_is_budget_active_piece",
    "_candidate_is_weak_active_piece",
    "_candidate_is_high_burst_active_piece",
    "_candidate_is_secondary_active_piece",
    "_candidate_is_elite_active_piece",
    "_candidate_is_primary_aro_piece",
    "_candidate_is_budget_aro_piece",
    "_candidate_is_weak_aro_piece",
    "_candidate_is_primary_active_candidate",
    "_candidate_is_active_anchor_candidate",
    "_candidate_is_primary_aro_candidate",
    "_candidate_active_anchor_quality",
    "_candidate_aro_anchor_quality",
    "_candidate_is_midfield_assault_piece",
    "_candidate_is_primary_midfield_assault_piece",
    "_candidate_is_budget_midfield_assault_piece",
    "_candidate_is_weak_midfield_assault_piece",
    "_candidate_is_secondary_active_midfield_piece",
    "_candidate_is_midfield_assault_candidate",
    "_candidate_midfield_assault_quality",
    "_candidate_has_midfield_or_short_range_fighting_tool",
    "_candidate_is_short_range_assault_piece",
    "_candidate_is_long_range_anchor",
    "_candidate_is_long_range_only_aro",
    "_candidate_is_tag_active_piece",
    "_candidate_is_expensive_primary_active_or_aro_piece",
    "_candidate_is_elite_vita_anchor",
    "_candidate_has_midfield_or_assault_role",
)


def _install_candidate_scoring_caches() -> None:
    for function_name in _CACHED_CANDIDATE_FUNCTION_NAMES:
        globals()[function_name] = _cached_candidate_function(function_name, globals()[function_name])


_install_candidate_scoring_caches()
