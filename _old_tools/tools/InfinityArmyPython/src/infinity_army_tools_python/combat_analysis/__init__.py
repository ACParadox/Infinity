"""Layered combat and role analysis services."""

from .core import (
    UNCATEGORIZED_WEAPON_CATEGORY as UNCATEGORIZED_WEAPON_CATEGORY,
)
from .core import (
    clear_all_weapon_analysis_caches as clear_all_weapon_analysis_caches,
)
from .core import (
    default_all_weapon_analysis_dir as default_all_weapon_analysis_dir,
)
from .core import (
    default_all_weapon_scores_dir as default_all_weapon_scores_dir,
)
from .core import (
    default_target_specs as default_target_specs,
)
from .models import (
    ALL_WEAPON_ANALYSIS_FILENAME as ALL_WEAPON_ANALYSIS_FILENAME,
)
from .models import (
    ALL_WEAPON_DISTRIBUTION_COLUMNS as ALL_WEAPON_DISTRIBUTION_COLUMNS,
)
from .models import (
    ALL_WEAPON_METRIC_COLUMNS as ALL_WEAPON_METRIC_COLUMNS,
)
from .models import (
    ALL_WEAPON_METRIC_PREFIXES as ALL_WEAPON_METRIC_PREFIXES,
)
from .models import (
    ALL_WEAPON_RAW_SCORE_COLUMNS as ALL_WEAPON_RAW_SCORE_COLUMNS,
)
from .models import (
    ALL_WEAPON_RAW_SIMULATIONS_DIRNAME as ALL_WEAPON_RAW_SIMULATIONS_DIRNAME,
)
from .models import (
    ALL_WEAPON_SCORE_COLUMNS as ALL_WEAPON_SCORE_COLUMNS,
)
from .models import (
    ALL_WEAPON_SCORE_OUTPUT_COLUMNS as ALL_WEAPON_SCORE_OUTPUT_COLUMNS,
)
from .models import (
    ALL_WEAPON_SCORES_DIRNAME as ALL_WEAPON_SCORES_DIRNAME,
)
from .models import (
    ALL_WEAPON_SCORES_FILENAME as ALL_WEAPON_SCORES_FILENAME,
)
from .models import (
    ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT as ALL_WEAPON_SPECIAL_DICE_ACTIVE_TOP_COUNT,
)
from .models import (
    ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT as ALL_WEAPON_SPECIAL_DICE_ARO_TOP_COUNT,
)
from .models import (
    ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES as ALL_WEAPON_SPECIAL_DICE_EXCLUDED_NAMES,
)
from .models import (
    ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX as ALL_WEAPON_SPECIAL_DICE_VARIANT_SUFFIX,
)
from .models import (
    ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX as ALL_WEAPON_SUPPRESSIVE_VARIANT_SUFFIX,
)
from .models import (
    BEST_RANGE_CONTEXT_MAX_DISTANCE as BEST_RANGE_CONTEXT_MAX_DISTANCE,
)
from .models import (
    CLOSE_COMBAT_RANGE as CLOSE_COMBAT_RANGE,
)
from .models import (
    DEFAULT_EXACT_COMBINATION_BUDGET as DEFAULT_EXACT_COMBINATION_BUDGET,
)
from .models import (
    DEFAULT_PARTIAL_COVER_PROBABILITY as DEFAULT_PARTIAL_COVER_PROBABILITY,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES as DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE as DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES as DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES as DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS as DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS as DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS as DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX as DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES as DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING as DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING,
)
from .models import (
    DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES as DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES,
)
from .models import (
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET as DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
)
from .models import (
    DIRECT_TEMPLATE_RANGE as DIRECT_TEMPLATE_RANGE,
)
from .models import (
    EXCLUDED_WEAPON_TERMS as EXCLUDED_WEAPON_TERMS,
)
from .models import (
    IMPACT_TEMPLATE_RANGE_BONUS as IMPACT_TEMPLATE_RANGE_BONUS,
)
from .models import (
    MARTIAL_ARTS_MODS_BY_LEVEL as MARTIAL_ARTS_MODS_BY_LEVEL,
)
from .models import (
    PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS as PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS,
)
from .models import (
    PROFILE_ATTRIBUTE_IMMUNITY_LABELS as PROFILE_ATTRIBUTE_IMMUNITY_LABELS,
)
from .models import (
    PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME as PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME,
)
from .models import (
    PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME as PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME,
)
from .models import (
    PROFILE_ATTRIBUTE_WEIGHTS_FILENAME as PROFILE_ATTRIBUTE_WEIGHTS_FILENAME,
)
from .models import (
    SAFE_CALCULATE_CACHE as SAFE_CALCULATE_CACHE,
)
from .models import (
    SAFE_CALCULATE_CACHE_VERSION as SAFE_CALCULATE_CACHE_VERSION,
)
from .models import (
    SIMULATION_ARMED_TURRET_TERMS as SIMULATION_ARMED_TURRET_TERMS,
)
from .models import (
    SIMULATION_DERIVED_ROLE_KEYS as SIMULATION_DERIVED_ROLE_KEYS,
)
from .models import (
    SIMULATION_DISCOVER_TOOL_TERMS as SIMULATION_DISCOVER_TOOL_TERMS,
)
from .models import (
    SIMULATION_DROP_BEAR_TERMS as SIMULATION_DROP_BEAR_TERMS,
)
from .models import (
    SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS as SIMULATION_DZ_DEFENDER_DEPLOYABLE_REPEATER_TERMS,
)
from .models import (
    SIMULATION_DZ_DEFENDER_MINE_TERMS as SIMULATION_DZ_DEFENDER_MINE_TERMS,
)
from .models import (
    SIMULATION_DZ_DEFENDER_PERIMETER_TERMS as SIMULATION_DZ_DEFENDER_PERIMETER_TERMS,
)
from .models import (
    SIMULATION_GUIDED_ATTACK_WEAPON_TERMS as SIMULATION_GUIDED_ATTACK_WEAPON_TERMS,
)
from .models import (
    SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS as SIMULATION_MIDFIELD_OTHER_DEPLOYABLE_TERMS,
)
from .models import (
    SIMULATION_MIDFIELD_PERIMETER_TERMS as SIMULATION_MIDFIELD_PERIMETER_TERMS,
)
from .models import (
    SIMULATION_MINE_DISPENSER_TERMS as SIMULATION_MINE_DISPENSER_TERMS,
)
from .models import (
    SIMULATION_SCORES_FILENAME as SIMULATION_SCORES_FILENAME,
)
from .models import (
    SIMULATION_STOPPING_WEAPON_TERMS as SIMULATION_STOPPING_WEAPON_TERMS,
)
from .models import (
    SUPPRESSIVE_FIRE_ENEMY_MOD as SUPPRESSIVE_FIRE_ENEMY_MOD,
)
from .models import (
    SUPPRESSIVE_FIRE_MAX_RANGE as SUPPRESSIVE_FIRE_MAX_RANGE,
)
from .models import (
    SUPPRESSIVE_FIRE_RANGE_BANDS as SUPPRESSIVE_FIRE_RANGE_BANDS,
)
from .models import (
    UNIT_ROLE_SCORE_METRIC_COLUMNS as UNIT_ROLE_SCORE_METRIC_COLUMNS,
)
from .models import (
    UNIT_WEAPON_BAND_SCORE_COLUMNS as UNIT_WEAPON_BAND_SCORE_COLUMNS,
)
from .models import (
    UNIT_WEAPON_BAND_SCORES_FILENAME as UNIT_WEAPON_BAND_SCORES_FILENAME,
)
from .models import (
    UNIT_WEAPON_RANGE_BANDS as UNIT_WEAPON_RANGE_BANDS,
)
from .models import (
    WEAPON_TRAIT_FLAG_COLUMNS as WEAPON_TRAIT_FLAG_COLUMNS,
)
from .models import (
    WEAPON_TRAIT_WEIGHT_KEYS as WEAPON_TRAIT_WEIGHT_KEYS,
)
from .models import (
    AllWeaponAnalysisSummary as AllWeaponAnalysisSummary,
)
from .models import (
    Combatant as Combatant,
)
from .models import (
    ProfileAttributeWeightArchetype as ProfileAttributeWeightArchetype,
)
from .models import (
    ProfileAttributeWeightFeature as ProfileAttributeWeightFeature,
)
from .models import (
    ProfileAttributeWeightOutcome as ProfileAttributeWeightOutcome,
)
from .models import (
    ProfileAttributeWeightOutputSummary as ProfileAttributeWeightOutputSummary,
)
from .models import (
    SimulationScoreRoleSpec as SimulationScoreRoleSpec,
)
from .models import (
    StatBlockSpec as StatBlockSpec,
)
from .models import (
    TargetSpec as TargetSpec,
)
from .models import (
    WeaponCategory as WeaponCategory,
)
from .output import (
    build_all_weapon_analysis_to_output as build_all_weapon_analysis_to_output,
)
from .output import (
    build_all_weapon_scores_to_output as build_all_weapon_scores_to_output,
)
from .output import (
    build_simulation_scores_to_output as build_simulation_scores_to_output,
)
from .output import (
    build_unit_weapon_band_scores_to_output as build_unit_weapon_band_scores_to_output,
)
from .output import (
    write_all_weapon_analysis_output as write_all_weapon_analysis_output,
)
from .output import (
    write_all_weapon_scores_output as write_all_weapon_scores_output,
)
from .output import (
    write_simulation_scores_output as write_simulation_scores_output,
)
from .output import (
    write_unit_weapon_band_scores_output as write_unit_weapon_band_scores_output,
)
from .profile_attributes import (
    PROFILE_ATTRIBUTE_METRIC_KEYS as PROFILE_ATTRIBUTE_METRIC_KEYS,
)
from .profile_attributes import (
    PROFILE_ATTRIBUTE_ROLE_SORT_ORDER as PROFILE_ATTRIBUTE_ROLE_SORT_ORDER,
)
from .profile_attributes import (
    PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE as PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE,
)
from .profile_attributes import (
    build_profile_attribute_weight_records as build_profile_attribute_weight_records,
)
from .profile_attributes import (
    build_profile_attribute_weight_summary_records as build_profile_attribute_weight_summary_records,
)
from .profile_attributes import (
    build_profile_attribute_weights_to_output as build_profile_attribute_weights_to_output,
)
from .profile_attributes import (
    default_profile_attribute_active_archetypes as default_profile_attribute_active_archetypes,
)
from .profile_attributes import (
    default_profile_attribute_reactive_archetypes as default_profile_attribute_reactive_archetypes,
)
from .profile_attributes import (
    default_profile_attribute_weight_config_path as default_profile_attribute_weight_config_path,
)
from .profile_attributes import (
    default_profile_attribute_weight_features as default_profile_attribute_weight_features,
)
from .profile_attributes import (
    load_profile_attribute_weight_config as load_profile_attribute_weight_config,
)
from .profile_attributes import (
    normalize_profile_attribute_weight_summary_records as normalize_profile_attribute_weight_summary_records,
)
from .simulation_roles import (
    DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS as DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS,
)
from .simulation_roles import (
    DOCTOR_PARAMEDIC_TYPE_LABELS as DOCTOR_PARAMEDIC_TYPE_LABELS,
)
from .simulation_roles import (
    ENGINEER_GIZMOKIT_TYPE_LABELS as ENGINEER_GIZMOKIT_TYPE_LABELS,
)
from .simulation_roles import (
    FIRETEAM_TYPE_NAMES as FIRETEAM_TYPE_NAMES,
)
from .simulation_roles import (
    MISSION_SPECIALIST_TYPE_LABELS as MISSION_SPECIALIST_TYPE_LABELS,
)
from .simulation_roles import (
    PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS as PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS,
)
from .simulation_roles import (
    SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS as SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS,
)
from .simulation_roles import (
    SIMULATION_PROFILE_DEDUPE_COLUMNS as SIMULATION_PROFILE_DEDUPE_COLUMNS,
)
from .simulation_roles import (
    SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS as SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS,
)
from .simulation_roles import (
    SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS as SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS,
)
from .simulation_roles import (
    attach_simulation_role_scores_to_profiles as attach_simulation_role_scores_to_profiles,
)
from .simulation_roles import (
    build_simulation_score_records as build_simulation_score_records,
)
from .simulation_roles import (
    build_unit_role_score_records as build_unit_role_score_records,
)
from .simulation_roles import (
    default_simulation_score_roles as default_simulation_score_roles,
)
from .weapon_scores import (
    build_all_weapon_analysis_records as build_all_weapon_analysis_records,
)
from .weapon_scores import (
    build_all_weapon_score_records as build_all_weapon_score_records,
)
from .weapon_scores import (
    build_unit_weapon_band_score_records as build_unit_weapon_band_score_records,
)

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
    "default_all_weapon_analysis_dir",
    "default_all_weapon_scores_dir",
    "default_target_specs",
    "UNCATEGORIZED_WEAPON_CATEGORY",
    "clear_all_weapon_analysis_caches",
    "default_profile_attribute_weight_config_path",
    "load_profile_attribute_weight_config",
    "default_profile_attribute_active_archetypes",
    "default_profile_attribute_reactive_archetypes",
    "default_profile_attribute_weight_features",
    "PROFILE_ATTRIBUTE_METRIC_KEYS",
    "build_profile_attribute_weight_records",
    "build_profile_attribute_weight_summary_records",
    "normalize_profile_attribute_weight_summary_records",
    "PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE",
    "PROFILE_ATTRIBUTE_ROLE_SORT_ORDER",
    "build_profile_attribute_weights_to_output",
    "build_all_weapon_analysis_records",
    "build_all_weapon_score_records",
    "build_unit_weapon_band_score_records",
    "default_simulation_score_roles",
    "build_unit_role_score_records",
    "SIMULATION_PROFILE_DEDUPE_COLUMNS",
    "SIMULATION_ROLE_SCORE_PROFILE_JOIN_COLUMNS",
    "DEPRECATED_SIMULATION_ROLE_PROFILE_COLUMNS",
    "PREFERRED_SIMULATION_ROLE_PROFILE_COLUMNS",
    "SIMULATION_COMBAT_ROLE_ZERO_TO_TEN_LABELS",
    "SIMULATION_RANGE_WEAPON_SCORE_ROLE_KEYS",
    "attach_simulation_role_scores_to_profiles",
    "FIRETEAM_TYPE_NAMES",
    "MISSION_SPECIALIST_TYPE_LABELS",
    "ENGINEER_GIZMOKIT_TYPE_LABELS",
    "DOCTOR_PARAMEDIC_TYPE_LABELS",
    "build_simulation_score_records",
    "write_all_weapon_analysis_output",
    "write_all_weapon_scores_output",
    "write_unit_weapon_band_scores_output",
    "write_simulation_scores_output",
    "build_all_weapon_analysis_to_output",
    "build_all_weapon_scores_to_output",
    "build_unit_weapon_band_scores_to_output",
    "build_simulation_scores_to_output",
]
