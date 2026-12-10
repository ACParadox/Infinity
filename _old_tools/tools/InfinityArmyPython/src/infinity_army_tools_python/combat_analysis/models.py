"""Shared data models, constants, and stable output schema names for combat analysis."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..config import (
    COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS,
    DEFAULT_COMBAT_RULES,
)
from ..firefight import (
    FighterProfile,
    FirefightResult,
    WeaponProfile,
)

ALL_WEAPON_RAW_SIMULATIONS_DIRNAME = "raw_simulations"


ALL_WEAPON_ANALYSIS_FILENAME = "all_weapon_analysis.parquet"


ALL_WEAPON_SCORES_DIRNAME = "weapon_analysis"


ALL_WEAPON_SCORES_FILENAME = "all_weapons_scores.parquet"


UNIT_WEAPON_BAND_SCORES_FILENAME = "unit_weapons_band_score_all.parquet"


SIMULATION_SCORES_FILENAME = "simulation_scores.parquet"


ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX = " [+1SD]"


ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX = " [suppressive]"


ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT = 25


ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT = 20


ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES = ("Grenades", "E/M Grenades")


SUPPRESSIVE_FIRE_RANGE_BANDS = ((8, 0), (16, 0), (24, -3))


SUPPRESSIVE_FIRE_MAX_RANGE = 24


SUPPRESSIVE_FIRE_ENEMY_MOD = -3


DIRECT_TEMPLATE_RANGE = 8


CLOSE_COMBAT_RANGE = 0


IMPACT_TEMPLATE_RANGE_BONUS = 2


BEST_RANGE_CONTEXT_MAX_DISTANCE = 32


DEFAULT_EXACT_COMBINATION_BUDGET = 20**4


DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET = 20**2


UNIT_WEAPON_RANGE_BANDS = (
    ("8", 8),
    ("16", 16),
    ("24", 24),
    ("32", 32),
    ("40", 40),
    ("48", 48),
    ("96", 96),
)


UNIT_WEAPON_BAND_SCORE_COLUMNS = tuple(f"weapon_band_score_{band_key}" for band_key, _ in UNIT_WEAPON_RANGE_BANDS)


UNIT_ROLE_SCORE_METRIC_COLUMNS = (
    "hit_probability",
    "opponent_hit_probability",
    "face_to_face_win_probability",
    "face_to_face_lose_probability",
    "face_to_face_tie_probability",
    "wounds_per_order",
    "opponent_wounds_per_order",
    "expected_wounds",
    "opponent_expected_wounds",
    "kill_probability",
    "expected_orders_spent",
    "no_wound_probability",
    "opponent_no_wound_probability",
)


ALL_WEAPON_SCORE_COLUMNS = (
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
)


ALL_WEAPON_RAW_SCORE_COLUMNS = tuple(score_column.replace("_score", "_raw_score") for score_column in ALL_WEAPON_SCORE_COLUMNS)


ALL_WEAPON_METRIC_PREFIXES = (
    "active_overall",
    "active_short_range",
    "active_medium_range",
    "active_long_range",
    "active_best",
    "aro_overall",
    "aro_short_range",
    "aro_medium_range",
    "aro_long_range",
    "aro_best",
)


ALL_WEAPON_METRIC_COLUMNS = (
    "hit_probability",
    "opponent_hit_probability",
    "face_to_face_win_probability",
    "face_to_face_lose_probability",
    "face_to_face_tie_probability",
    "wounds_per_order",
    "opponent_wounds_per_order",
    "expected_wounds",
    "opponent_expected_wounds",
    "no_wound_probability",
    "failure_probability",
    "opponent_no_wound_probability",
)


ALL_WEAPON_DISTRIBUTION_COLUMNS = (
    "wound_distribution_json",
    "opponent_wound_distribution_json",
)


WEAPON_TRAIT_WEIGHT_KEYS = (
    ("suppressive fire", "suppressive_fire_trait"),
    ("intuitive attack", "intuitive_attack"),
    ("speculative attack", "speculative_attack"),
    ("targetless", "targetless"),
    ("silent", "silent"),
)


WEAPON_TRAIT_FLAG_COLUMNS = {
    "suppressive_fire_trait": "has_suppressive_fire_trait",
    "intuitive_attack": "has_intuitive_attack",
    "speculative_attack": "has_speculative_attack",
    "targetless": "has_targetless",
    "silent": "has_silent",
}


EXCLUDED_WEAPON_TERMS = (
    "d-charge",
    "d-charges",
    "repeater",
    "smoke",
    "eclipse",
    "discoballer",
    "disco baller",
    "mine",
    "drop bear",
    "koala",
    "cybermine",
)


DEFAULT_PARTIAL_COVER_PROBABILITY = 0.8


SIMULATION_DERIVED_ROLE_KEYS = frozenset(
    {
        "msv_access",
        "albedo_shooter",
        "dz_defender",
        "midfield_defender",
        "midfield_ambusher",
        "fast_alpha_striker",
        "dz_alpha_striker",
        "network_projector",
        "tinbot_support",
        "fireteam_glue",
        "combat_instinct_hacker",
        "hacking_device_plus_or_white_noise_access",
        "order_generation",
        "bonus_orders_spender",
        "lieutenant",
        "chain_of_command",
        "lieutenant_decoy",
        "loss_of_lieutenant_resist",
        "ft_master",
        "baggage",
        "evo_hacker",
        "sensor",
        "guided_attack",
    }
)


SIMULATION_DZ_DEFENDER_MINE_TERMS = (
    "mine",
    "mines",
    "cybermine",
    "drop bear",
    "drop bears",
)


SIMULATION_DZ_DEFENDER_PERIMETER_TERMS = (
    "perimeter",
    "crazykoala",
    "crazy koala",
    "madtrap",
    "mad trap",
    "wildparrot",
    "wild parrot",
    "armed turret",
    "turret",
)


SIMULATION_MIDFIELD_PERIMETER_TERMS = (
    "perimeter",
    "crazykoala",
    "crazy koala",
    "madtrap",
    "mad trap",
    "wildparrot",
    "wild parrot",
)


SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS = (
    "deployable repeater",
    "fastpanda",
    "fast panda",
)


SIMULATION_MINE_DISPENSER_TERMS = ("mine dispenser",)


SIMULATION_DROP_BEAR_TERMS = (
    "drop bear",
    "drop bears",
)


SIMULATION_ARMED_TURRET_TERMS = (
    "armed turret",
    "turret",
)


SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS = (
    "dazer",
    "disco baller",
    "discoballer",
    "deployable",
)


SIMULATION_STOPPING_WEAPON_TERMS = (
    "e/m",
    "para",
    "adhesive",
    "stun",
    "stunned",
    "isolat",
    "jammer",
    "eraser",
    "blitzen",
)


SIMULATION_GUIDED_ATTACK_WEAPON_TERMS = (
    "guided missile launcher",
    "smart missile launcher",
    "missile launcher",
    "katyusha mrl",
    "uragan mrl",
)


SIMULATION_DISCOVER_TOOL_TERMS = (
    "sensor",
    "biovisor",
    "bio visor",
    "biometric visor",
)


SAFE_CALCULATE_CACHE_VERSION = 5
SAFE_CALCULATE_CACHE_MAX_ENTRIES = 50_000


SAFE_CALCULATE_CACHE: dict[tuple[Any, ...], tuple[FirefightResult, bool]] = {}


ALL_WEAPON_SCORE_OUTPUT_COLUMNS = (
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
)


@dataclass(frozen=True)
class TargetSpec:
    label: str
    unit: str | None = None
    option: str | None = None
    weapon: str | None = None
    sectorial: str | None = None
    stat_block: StatBlockSpec | None = None
    weight: float = 1.0
    id: str | None = None


@dataclass(frozen=True)
class StatBlockSpec:
    label: str
    bs: int = 12
    cc: int = 18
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
class WeaponCategory:
    key: str
    label: str
    name: tuple[str, ...] = ()
    match_direct_template: bool = False
    match_impact_template: bool = False
    stat_block: StatBlockSpec | None = None
    target_weight_multipliers: Mapping[str, float] | None = None
    active_target_weight_multipliers: Mapping[str, float] | None = None
    aro_target_weight_multipliers: Mapping[str, float] | None = None
    match_ammunition: tuple[str, ...] = ()
    exclude_close_combat: bool = False


@dataclass(frozen=True)
class Combatant:
    label: str
    row: Mapping[str, Any]
    profile: FighterProfile
    default_weapon: WeaponProfile
    traits: frozenset[str]
    can_fireteam: bool
    target_weight: float = 1.0
    target_id: str | None = None


@dataclass(frozen=True)
class AllWeaponAnalysisSummary:
    ok: bool
    output_dir: Path
    row_count: int
    parquet_path: Path | None = None
    raw_parquet_path: Path | None = None
    raw_row_count: int = 0
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProfileAttributeWeightOutputSummary:
    ok: bool
    output_dir: Path
    row_count: int
    detail_row_count: int = 0
    summary_row_count: int = 0
    excel_path: Path | None = None
    data_path: Path | None = None
    errors: tuple[str, ...] = ()


@dataclass(frozen=True)
class SimulationScoreRoleSpec:
    key: str
    label: str
    turn: str
    category_keys: tuple[str, ...]
    range_bands: tuple[str, ...]
    range_group: str
    hacking_scenario: str | None = None
    hacking_role: str | None = None
    specialist_role: str | None = None
    match_category_keys: tuple[str, ...] = ()
    match_ammunition: tuple[str, ...] = ()
    exclude_close_combat: bool = False
    active_target_weight_multipliers: Mapping[str, float] | None = None


@dataclass(frozen=True)
class ProfileAttributeWeightOutcome:
    probability: float = 1.0
    weapon_scope: str = "any"
    bs: int | None = None
    cc: int | None = None
    ph: int | None = None
    wip: int | None = None
    arm: int | None = None
    wounds: int | None = None
    skills: tuple[str, ...] = ()
    equipment: tuple[str, ...] = ()
    self_success_mod: int = 0
    enemy_success_mod: int = 0
    self_save_mod: int = 0
    enemy_save_mod: int = 0
    burst_bonus: int = 0
    special_dice_bonus: int = 0
    bonus_ammo: str | None = None


@dataclass(frozen=True)
class ProfileAttributeWeightFeature:
    key: str
    label: str
    feature_type: str
    value: Any
    outcomes: tuple[ProfileAttributeWeightOutcome, ...]
    heuristic: str | None = None


@dataclass(frozen=True)
class ProfileAttributeWeightArchetype:
    key: str
    label: str
    role: str
    stat_block: StatBlockSpec
    weapon_name: str
    target_weight: float = 1.0


DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES = tuple(range(10, 16))


DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES = tuple(range(10, 26))


DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES = tuple(range(11))


DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES = tuple(range(10, 18))


DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES = tuple(range(10, 18))


PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME = "profile_attribute_weight_config.json"


PROFILE_ATTRIBUTE_WEIGHTS_FILENAME = "profile_attribute_weights.xlsx"


PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME = "profile_attribute_weights_data.json"


DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE = {
    "bs": 10,
    "cc": 14,
    "arm": 0,
    "bts": 0,
    "vita": 1,
}


DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS = {
    "fight_win": 1.0,
    "kill": 1.25,
    "low_order_wounds": 2.0,
    "survival": 1.5,
}


DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS = {
    "triangulated_fire": 0.25,
}


DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING = {
    "p_attempt_recovery_default": 0.30,
    "p_attempt_recovery_backline": 0.60,
    "p_attempt_recovery_midfield": 0.25,
    "p_attempt_recovery_enemy_half": 0.10,
    "p_command_token_available_cheap": 0.20,
    "p_command_token_available_standard": 0.45,
    "p_command_token_available_expensive": 0.70,
    "p_command_token_available_centerpiece": 0.85,
    "failure_penalty_fraction": 0.35,
    "remote_presence_extra_unconscious_probability": 0.25,
    "remote_presence_failed_repair_buffer_probability": 0.15,
    "regeneration_states_phase_relevance": 0.35,
    "technorganic_recovery_coverage": 0.45,
    "engineer_state_clear_fraction": 0.35,
    "servant_reachability_bonus": 0.20,
    "support_role_reachability": 0.70,
    "guts_event_probability": 0.35,
    "target_reconstitution_scale": 4.0,
    "provider_reconstitution_scale": 4.0,
    "guts_positioning_scale": 3.0,
}


PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS = (
    "Camouflage",
    "Mimetism [-3]",
    "Hidden Deployment",
)


DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS = 3


DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX = 10.0


PROFILE_ATTRIBUTE_IMMUNITY_LABELS = {
    "immunity_arm": "Immunity [ARM]",
    "immunity_enhanced": "Immunity [Enhanced]",
    "immunity_critical": "Immunity [Critical]",
    "immunity_ap": "Immunity [AP]",
    "immunity_bts": "Immunity [BTS]",
    "immunity_continuous_damage": "Immunity [Continuous Damage]",
}


MARTIAL_ARTS_MODS_BY_LEVEL = {
    1: {"attack": 0, "opponent": -3, "burst": 0, "special_dice": 0},
    2: {"attack": 3, "opponent": -3, "burst": 0, "special_dice": 0},
    3: {"attack": 3, "opponent": -3, "burst": 0, "special_dice": 1},
    4: {"attack": 3, "opponent": -3, "burst": 1, "special_dice": 0},
    5: {"attack": 3, "opponent": -3, "burst": 1, "special_dice": 1},
}


__all__ = [
    "ALL_WEAPON_RAW_SIMULATIONS_DIRNAME",
    "ALL_WEAPON_ANALYSIS_FILENAME",
    "ALL_WEAPON_SCORES_DIRNAME",
    "ALL_WEAPON_SCORES_FILENAME",
    "UNIT_WEAPON_BAND_SCORES_FILENAME",
    "SIMULATION_SCORES_FILENAME",
    "ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX",
    "ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX",
    "ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT",
    "ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT",
    "ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES",
    "SUPPRESSIVE_FIRE_RANGE_BANDS",
    "SUPPRESSIVE_FIRE_MAX_RANGE",
    "SUPPRESSIVE_FIRE_ENEMY_MOD",
    "DIRECT_TEMPLATE_RANGE",
    "CLOSE_COMBAT_RANGE",
    "IMPACT_TEMPLATE_RANGE_BONUS",
    "BEST_RANGE_CONTEXT_MAX_DISTANCE",
    "DEFAULT_EXACT_COMBINATION_BUDGET",
    "DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET",
    "DEFAULT_COMBAT_RULES",
    "COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS",
    "UNIT_WEAPON_RANGE_BANDS",
    "UNIT_WEAPON_BAND_SCORE_COLUMNS",
    "UNIT_ROLE_SCORE_METRIC_COLUMNS",
    "ALL_WEAPON_SCORE_COLUMNS",
    "ALL_WEAPON_RAW_SCORE_COLUMNS",
    "ALL_WEAPON_METRIC_PREFIXES",
    "ALL_WEAPON_METRIC_COLUMNS",
    "ALL_WEAPON_DISTRIBUTION_COLUMNS",
    "WEAPON_TRAIT_WEIGHT_KEYS",
    "WEAPON_TRAIT_FLAG_COLUMNS",
    "EXCLUDED_WEAPON_TERMS",
    "DEFAULT_PARTIAL_COVER_PROBABILITY",
    "SIMULATION_DERIVED_ROLE_KEYS",
    "SIMULATION_DZ_DEFENDER_MINE_TERMS",
    "SIMULATION_DZ_DEFENDER_PERIMETER_TERMS",
    "SIMULATION_MIDFIELD_PERIMETER_TERMS",
    "SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS",
    "SIMULATION_MINE_DISPENSER_TERMS",
    "SIMULATION_DROP_BEAR_TERMS",
    "SIMULATION_ARMED_TURRET_TERMS",
    "SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS",
    "SIMULATION_STOPPING_WEAPON_TERMS",
    "SIMULATION_GUIDED_ATTACK_WEAPON_TERMS",
    "SIMULATION_DISCOVER_TOOL_TERMS",
    "SAFE_CALCULATE_CACHE_VERSION",
    "SAFE_CALCULATE_CACHE",
    "ALL_WEAPON_SCORE_OUTPUT_COLUMNS",
    "TargetSpec",
    "StatBlockSpec",
    "WeaponCategory",
    "Combatant",
    "AllWeaponAnalysisSummary",
    "ProfileAttributeWeightOutputSummary",
    "SimulationScoreRoleSpec",
    "ProfileAttributeWeightOutcome",
    "ProfileAttributeWeightFeature",
    "ProfileAttributeWeightArchetype",
    "DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES",
    "DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES",
    "DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES",
    "DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES",
    "DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES",
    "PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME",
    "PROFILE_ATTRIBUTE_WEIGHTS_FILENAME",
    "PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME",
    "DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE",
    "DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS",
    "DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS",
    "DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING",
    "PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS",
    "DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS",
    "DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX",
    "PROFILE_ATTRIBUTE_IMMUNITY_LABELS",
    "MARTIAL_ARTS_MODS_BY_LEVEL",
]
