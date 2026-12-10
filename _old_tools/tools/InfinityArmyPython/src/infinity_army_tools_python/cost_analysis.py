from __future__ import annotations

import json
import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .config import (
    DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS,
    DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS,
    DEFAULT_COST_FEATURE_MERGE_GROUPS,
)
from .display import normalize_display_text
from .measurements import movement_centimeters_to_inches, normalize_movement_extra
from .normalize import compact_json
from .parquet_io import write_parquet_atomic

COST_ANALYSIS_DIRNAME = "cost_analysis"
COST_FEATURE_ESTIMATES_FILENAME = "cost_feature_estimates.parquet"
COST_PROFILE_PREDICTIONS_FILENAME = "unit_cost_profile_predictions.parquet"
COST_PAIRWISE_DELTAS_FILENAME = "unit_cost_pairwise_deltas.parquet"
COST_VALIDATION_FILENAME = "cost_validation.parquet"
COST_RESIDUAL_PATTERNS_FILENAME = "cost_residual_patterns.parquet"
COST_POINT_EXCEPTIONS_FILENAME = "unit_cost_points_exceptions.parquet"
COST_SWC_EXCEPTIONS_FILENAME = "unit_cost_swc_exceptions.parquet"
COST_COMBINED_EXCEPTIONS_FILENAME = "unit_cost_combined_exceptions.parquet"
FIRETEAM_SCORE_INPUT_COLUMNS: dict[str, str] = {
    "best": "fireteam_score_best",
    "duo": "fireteam_score_duo",
    "haris": "fireteam_score_haris",
    "core": "fireteam_score_core",
}


@dataclass(frozen=True)
class MinelayerSWCResult:
    surcharge: float
    tags: tuple[str, ...] = ()
    suppressed: bool = False
    capped: bool = False


@dataclass(frozen=True)
class PeripheralSWC:
    value: float
    child_tags: tuple[str, ...] = ()
    highest_tag: str | None = None

    @property
    def tags(self) -> tuple[str, ...]:
        if self.highest_tag is None:
            return self.child_tags
        return (*self.child_tags, self.highest_tag)


CHASSIS_NUMERIC_FEATURE_COLUMNS = (
    "cc",
    "bs",
    "ph",
    "wip",
    "arm",
    "bts",
    "w",
)
MOVE_FIRST_OUTPUT_LEVELS = (4, 6, 8)
MOVE_TOTAL_OUTPUT_LEVELS = (0, 6, 8, 10, 12, 14, 16)
ATTRIBUTE_BASELINES = {
    "arm": 0.0,
    "bts": 0.0,
    "w": 1.0,
}
ATTRIBUTE_FEATURE_NAMES = {
    "cc": "cc_above_10",
    "bs": "bs_above_10",
    "ph": "ph_above_10",
    "wip": "wip_above_10",
    "arm": "arm",
    "bts": "bts_plus_1",
    "w": "vita_or_str_above_1",
}
ATTRIBUTE_TIER_THRESHOLDS = {
    "cc": tuple(range(11, 25)),
    "bs": tuple(range(11, 15)),
    "ph": tuple(range(11, 17)),
    "wip": tuple(range(11, 17)),
    "arm": tuple(range(1, 10)),
    "bts": tuple(range(1, 9)),
    "w": (2, 3),
}
ATTRIBUTE_LEVEL_OUTPUT_LABELS = {
    "cc": "CC",
    "bs": "BS",
    "ph": "PH",
    "wip": "WIP",
    "arm": "ARM",
    "bts": "BTS",
    "w": "VITA/STR",
}
ATTRIBUTE_LEVEL_OUTPUT_LEVELS = {
    "cc": tuple(range(18, 26)),
    "bs": tuple(range(11, 16)),
    "ph": tuple(range(11, 18)),
    "wip": tuple(range(11, 18)),
    "arm": tuple(range(1, 11)),
    "bts": tuple(range(1, 10)),
    "w": tuple(range(2, 5)),
}
POINT_HIGH_STAT_DIMINISHING_THRESHOLDS = {
    "ph": 15.0,
    "arm": 7.0,
    "bts": 6.0,
    "cc": 23.0,
    "wip": 15.0,
    "bs": 14.0,
}
MIMETISM_LEVEL_OUTPUT_COMPONENTS = {
    "skill_level_flag:mimetism_3": (
        ("skill:Mimetism [-3]", 1.0),
        ("skill_level:mimetism", 3.0),
        ("skill_level_flag:mimetism_3", 1.0),
    ),
    "skill_level_flag:mimetism_6": (
        ("skill:Mimetism [-6]", 1.0),
        ("skill_level:mimetism", 6.0),
        ("skill_level_flag:mimetism_6", 1.0),
    ),
}
DEFAULT_ATTRIBUTE_BASELINE = 10.0
POINT_EXPECTATION_THRESHOLD = 3.0
DEFAULT_POINT_TRAINING_OUTLIER_PERCENTAGE = 0.0
DEFAULT_COST_RIDGE_ALPHA = 10.0
DIRECT_POINT_MODEL_INTERCEPT_KEY = "model:intercept"
DIRECT_POINT_MODEL_RIDGE_ALPHA = 10.0
ROBUST_HUBER_C = 2.5
POINT_PAIRWISE_BLEND_SCALE = 1.75
POINT_FEATURE_COST_BANDS = (
    ("low_cost_units", 0.0, 15.0),
    ("medium_cost_units", 15.0, 40.0),
    ("high_cost_units", 40.0, math.inf),
)
POINT_SWC_EXCEPTION_FEATURE_LABELS = {
    "lt rebate": "LT_rebate",
    "lt super rebate": "LT_super_rebate",
    "lt surcharge": "LT_surcharge",
    "overcosted": "overcosted",
    "super rebate": "super_rebate",
    "undercosted": "undercosted",
}
POINT_PREMIUM_TYPE_FEATURES = {"HI", "TAG", "VH", "REM"}
POINT_OTHER_TYPE_FEATURE = "LI/MI/SK/WB"
TROOP_TYPE_RESIDUAL_CORRECTION_SHRINK_K = 50.0
TROOP_TYPE_RESIDUAL_CORRECTION_CAP = 1.0
POINT_RESIDUAL_CORRECTION_MIN_COUNT = 20
POINT_RESIDUAL_CORRECTION_SHRINK_K = 80.0
POINT_RESIDUAL_CORRECTION_CAP = 0.75
POINT_ERROR_BUCKET_FEATURE_NAMES = frozenset(
    {
        "dogged_or_nwi_on_cheap_trader",
        "non_fireteam_low_cost_profile",
        "s4_not_tag_not_rem_vehicle",
    }
)
POINT_LOW_POINT_PERCENTAGE_WEIGHTING = True
POINT_TARGETED_RESIDUAL_CONTEXT_FEATURE_NAMES = frozenset(
    {
        "multi_hmg_premium_platform",
        "arm8_plus_tag",
        "ph16_or_more",
        "berserk3_LI_TAG",
        "viral_ammo_discount_LI_MI",
    }
)
RESIDUAL_MINING_MIN_PROFILE_COUNT = 20
RESIDUAL_MINING_MIN_FAMILY_COUNT = 8
RESIDUAL_MINING_MIN_FACTION_COUNT = 3
RESIDUAL_MINING_MAX_FAMILY_SHARE = 0.35
RESIDUAL_MINING_MIN_AVERAGE_RESIDUAL = 0.35
RESIDUAL_MINING_MIN_MEDIAN_RESIDUAL = 0.25
RESIDUAL_MINED_PACKAGE_NAMES = frozenset(
    {
        "aro_core",
        "cheap_specialist",
        "infiltration_mimetism",
        "marker_template",
    }
)
RESIDUAL_MINING_COMBOS = (
    ("durable_template", ("durable", "template_weapon")),
    ("cheapish_template", ("cheapish", "template_weapon")),
    ("deployment_template", ("deployment", "template_weapon")),
    ("long_range_template", ("long_range_gun", "template_weapon")),
    ("marker_template", ("marker", "template_weapon")),
    ("infiltration_mimetism", ("infiltration", "mimetism")),
    ("forward_deployment_mimetism", ("forward_deployment", "mimetism")),
    ("cheapish_haris", ("cheapish", "fireteam_haris_access")),
    ("cheapish_core", ("cheapish", "fireteam_core_access")),
    ("aro_core", ("aro_piece", "fireteam_core_access")),
    ("doctor_durable_template", ("doctor_engineer", "durable", "template_weapon")),
    ("cheap_specialist", ("cheap", "specialist")),
)
VALIDATION_SPLIT_COUNT = 5
RANDOM_VALIDATION_SEED = 42
LEAVE_ONE_LARGE_FAMILY_MIN_PROFILE_COUNT = 10
LEAVE_ONE_LARGE_FAMILY_MAX_FAMILIES = 10
SWC_NEAR_ZERO_THRESHOLD = 0.1
RARE_ZERO_OCCURRENCE_THRESHOLD = 1
RARE_SHRINK_OCCURRENCE_THRESHOLD = 10
POINT_WEAPON_SCORE_COLUMNS: tuple[str, ...] = ()
POINT_SCORE_TIER_COLUMNS: tuple[str, ...] = ()
SAME_UNIT_SCORE_DELTA_COLUMNS: tuple[str, ...] = ()
BASELINE_WEAPON_NAMES = {
    "pistol",
    "cc weapon",
    "para cc weapon",
    "combi rifle",
    "rifle",
}
PRIMARY_WEAPON_ALIASES = (
    ("AP Spitfire", ("AP Spitfire", "MULTI Spitfire")),
    ("HMG", ("MULTI Heavy Machine Gun", "AP Heavy Machine Gun", "Heavy Machine Gun", "HMG")),
    ("Spitfire", ("Spitfire",)),
    ("Missile Launcher", ("Missile Launcher",)),
    ("Sniper Rifle", ("Sniper Rifle", "MULTI Sniper", "Viral Sniper", "Plasma Sniper Rifle")),
    ("Feuerbach", ("Feuerbach",)),
    ("Red Fury", ("AP Red Fury", "MULTI Red Fury", "Red Fury")),
    ("Hyper Rapid Magnetic Cannon", ("Hyper Rapid Magnetic Cannon", "HRMC")),
    ("Heavy Rocket Launcher", ("Heavy Rocket Launcher",)),
    ("Portable Autocannon", ("Portable Autocannon",)),
)
SECONDARY_WEAPON_ALIASES = (
    ("Panzerfaust", ("Panzerfaust",)),
    ("Blitzen", ("Blitzen",)),
    ("Pitcher", ("Pitcher",)),
    ("Drop Bears", ("Drop Bears", "Drop Bear")),
    ("Mines", ("Mine", "Mines", "Mine Dispenser", "Shock Mines", "E/M Mines", "Monofilament Mines")),
    ("D-Charges", ("D-Charges", "D-Charge")),
    ("Nanopulser", ("Nanopulser",)),
    ("Pulzar", ("Pulzar",)),
)
LOADOUT_SKILL_EXCLUDE_NAMES = {
    "regular",
    "irregular",
    "impetuous",
    "hacker",
    "shasvastii",
}
AGGREGATE_ROW_TERMS = (
    "peripheral",
    "pilot",
    "operator",
    "inactive symbiont",
    "g: jumper",
    "g jumper",
    "proxy subprofile",
)
SECONDARY_TRANSMUTATION_PROFILE_TERMS = (
    "battle ravaged",
)
EXPLICIT_ZERO_FEATURE_TERMS = (
    "symbiomate",
    "symbio mate",
    "inspiring leadership",
    "inspiring leader",
    "transmutation",
)
BAD_SKILL_TERMS = (
    "frenzy",
    "aerial",
    "religious troops",
    "religious",
    "no cover",
    "limited cover",
    "vulnerability",
    "exrah",
    "dodge [ph=9]",
    "dodge [ph=10]",
    "dodge [ph=11]",
    "dodge [ph=12]",
    "dodge [ph=13]",
)
NON_POSITIVE_POINT_FEATURE_PATTERNS = (
    "skill:Vulnerability [Viral]",
)
OUTPUT_EXCLUDED_FEATURE_KEYS = frozenset(
    {
        "equipment_role:area_control",
        "equipment_role:deployable_weapon",
        "equipment_role:firewall_support",
        "equipment_role:hacking_defense",
        "equipment_role:hacking_device",
        "equipment_role:mobility_equipment",
        "equipment_role:visibility_tool",
        "flag:two_phase",
        "hacking_package:hacker_forward_observer_overlap",
        "derived:bts_wounds",
        "interaction:mimetism_level_wounds",
        "negative_quality:impetuous_no_marker",
        "option_package:mimetism_msv_gun",
        "profile_role:hacker",
        "profile_role:tag_heavy",
        "quality_interaction:mimetism_6_high_quality",
        "skill_level:forward_deployment",
        "skill_level:martial_arts",
        "skill_level_flag:forward_deployment_l1_or_better",
        "skill_level_flag:forward_deployment_l2_or_better",
        "skill_level_flag:forward_deployment_l3_or_better",
        "skill_level_flag:forward_deployment_l4_or_better",
        "skill_level_flag:forward_deployment_l5_or_better",
        "skill_level_flag:forward_deployment_l6_or_better",
        "skill_level_flag:forward_deployment_l7_or_better",
        "skill_level_flag:forward_deployment_l8_or_better",
        "skill_level_flag:martial_arts_l1_or_better",
        "skill_level_flag:martial_arts_l2_or_better",
        "skill_level_flag:martial_arts_l3_or_better",
        "skill_level_flag:martial_arts_l4_or_better",
        "skill_level_flag:martial_arts_l5_or_better",
        "skill_role:defensive_modifier",
        "skill_role:deployment_skill",
        "skill_role:marker_state",
        "skill_role:melee_package",
        "skill_role:order_generation_or_use",
        "skill_role:specialist_tool",
        "weapon:+ CC Weapon",
    }
)
PUBLIC_OUTPUT_FEATURE_MERGE_GROUPS = (
    ("equipment:TinBot: ECM Guided [-6]", "equipment:TinBot: ECM Guided [-9]"),
    ("skill:Martial Arts L1", "skill:Martial Arts L2", "skill:Martial Arts L3"),
    ("type:VH", "skill:Aerial"),
)
WEAPON_OUTPUT_COMPONENT_FEATURE_KINDS = frozenset(
    {
        "exact_weapon",
        "primary_weapon",
        "secondary_weapon",
        "weapon",
        "weapon_family",
        "weapon_role",
        "weapon_trait",
        "ammo",
    }
)
WEAPON_OUTPUT_HIDDEN_FEATURE_KINDS = frozenset(
    {
        "exact_weapon",
        "primary_weapon",
        "secondary_weapon",
        "weapon",
        "weapon_family",
        "weapon_role",
        "weapon_trait",
        "ammo",
        "swc_weapon_class",
    }
)
SIMILAR_BACKOFF_FEATURE_KINDS = frozenset(
    {
        "primary_weapon",
        "secondary_weapon",
        "weapon",
        "weapon_family",
        "weapon_role",
        "weapon_trait",
        "ammo",
        "swc_weapon_class",
        "skill_level",
        "skill_level_flag",
        "skill_role",
        "equipment_role",
        "silhouette",
    }
)
AMMO_FEATURE_NAMES = (
    "AP",
    "Shock",
    "T2",
    "Viral",
    "E/M",
    "DA",
    "EXP",
    "PARA",
    "Stun",
    "MULTI",
)
WEAPON_ROLE_RULES = (
    (
        "active_turn_burst_weapon",
        (
            "spitfire",
            "heavy machine gun",
            "hmg",
            "red fury",
            "hrmc",
            "hyper rapid magnetic cannon",
            "chain rifle (+1b)",
            "+1b",
            "+2b",
        ),
    ),
    (
        "long_range_active_weapon",
        (
            "heavy machine gun",
            "hmg",
            "missile launcher",
            "sniper",
            "feuerbach",
            "rocket launcher",
            "autocannon",
            "hrmc",
            "hyper rapid magnetic cannon",
        ),
    ),
    (
        "premium_long_range_weapon",
        (
            "missile launcher",
            "multi sniper",
            "viral sniper",
            "plasma sniper",
            "heavy rocket launcher",
            "feuerbach",
            "portable autocannon",
            "autocannon",
            "hrmc",
        ),
    ),
    ("direct_template_weapon", ("chain rifle", "heavy flamethrower", "light flamethrower", "nanopulser", "pulzar")),
    ("impact_template_weapon", ("missile launcher", "rocket launcher", "grenade launcher", "thunderbolt", "mine dispenser")),
    ("anti_armor_weapon", ("ap ", " ap", "k1", "e/m", "e m", "missile launcher", "feuerbach", "autocannon", "d-charge")),
    ("anti_tag_weapon", ("monofilament", "e/m", "e m", "adhesive", "missile launcher", "feuerbach", "autocannon")),
    ("close_range_trading_weapon", ("chain rifle", "shotgun", "pistol", "cc weapon", "flamethrower", "nanopulser", "pulzar")),
    ("speculative_or_indirect_weapon", ("grenade launcher", "pitcher", "mine dispenser")),
    ("hacking_support_weapon", ("pitcher", "deployable repeater", "repeater")),
    ("minelaying_or_area_control_weapon", ("mine", "drop bear", "chest mine", "koala", "madtrap", "deployer")),
    ("peripheral_weapon", ("auxbot", "peripheral")),
)
WEAPON_FAMILY_RULES = (
    ("spitfire_family", ("spitfire",)),
    ("hmg_family", ("heavy machine gun", "hmg", "mhmg")),
    ("rifle_family", ("rifle", "carbine")),
    ("marksman_rifle_family", ("marksman rifle",)),
    ("sniper_family", ("sniper",)),
    ("rocket_launcher_family", ("rocket launcher",)),
    ("launcher_family", ("missile launcher", "grenade launcher", "rocket launcher", "panzerfaust")),
    ("shotgun_family", ("shotgun",)),
    ("template_family", ("chain rifle", "flamethrower", "nanopulser", "pulzar")),
)
SWC_POINT_TAXONOMY_PREMIUM_15_WEAPONS = (
    "missile launcher",
    "hyper rapid magnetic cannon",
    "hrmc",
    "portable autocannon",
    "heavy rocket launcher",
    "feuerbach",
    "multi red fury",
)
SWC_POINT_TAXONOMY_CONTEXT_15_WEAPONS = (
    "spitfire",
    "viral sniper rifle",
    "heavy machine gun",
    "hmg",
    "multi sniper rifle",
    "plasma sniper rifle",
)
SWC_POINT_TAXONOMY_MID_1_WEAPONS = (
    "red fury",
    "katyusha",
    "uragan",
    "k1 sniper rifle",
    "ap thunderbolt",
    "grenade launcher",
)
SWC_POINT_TAXONOMY_LOW_05_WEAPONS = (
    "marksman rifle",
    "sniper rifle",
    "t2 sniper rifle",
    "sepsitor plus",
    "light rocket launcher",
    "plasma rifle",
)
SWC_POINT_TAXONOMY_NOT_AUTO_SWC_WEAPONS = (
    "deployable repeater",
    "e/m mine",
    "para mine",
    "viral mine",
    "crazykoala",
    "dazer",
    "madtrap",
    "deployable cover",
    "mine dispenser",
    "smoke grenade",
    "eclipse grenade",
    "discoballer",
)
WEAPON_AS_EQUIPMENT_FEATURES = {
    "deployable repeater": "Deployable Repeater",
}
SKILL_AS_EQUIPMENT_FEATURE_PREFIXES = (
    ("bangbomb", "Bangbomb"),
    ("gizmokit", "GizmoKit"),
    ("medikit", "MediKit"),
)
EQUIPMENT_ROLE_RULES = (
    ("firewall_support", ("tinbot", "tin bot", "firewall")),
    ("area_control", ("mine", "mines", "koala", "madtrap", "deployable")),
    ("deployable_weapon", ("mine", "deployer", "deployable", "drop bear")),
    ("mobility_equipment", ("motorcycle", "moto", "climbing plus", "super jump")),
)
LEVEL_SKILL_NAMES = (
    "martial arts",
    "mimetism",
    "forward deployment",
    "immunity",
    "religious troop",
    "religious troops",
    "veteran",
    "terrain",
)
IDENTITY_COLUMNS = (
    "sectorial_id",
    "sectorial",
    "faction_id",
    "faction",
    "unit_id",
    "isc",
    "profile_id",
    "profile_name",
    "option_id",
    "option_name",
    "unit_option_name",
    "known_swc_exception",
    "type",
    "category",
)
PERIPHERAL_DISPLAY_SKILL_EXCLUDE_NAMES = frozenset(
    {
        "courage",
        "dodge",
        "mimetism",
        "peripheral",
        "specialist operative",
        "terrain",
    }
)
SWC_EXCEPTION_IDENTITY_COLUMNS = (
    "sectorial",
    "unit_option_name",
    "type",
    "category",
    "is_lieutenant",
    "is_irregular",
    "weapons",
    "skills",
    "equipment",
)
SWC_CATEGORY_COLUMNS = (
    "Premium Weapons",
    "Good Weapons",
    "Ok Weapons",
    "Ok Sniper Rifles",
    "Non-Standard Deployables",
    "Borderline Weapons",
    "Deployed",
    "Hidden",
    "Mobile",
    "Specialist",
    "High Martial Arts",
    "Vision Control",
    "Mimetism",
    "Basic Types",
    "Premium Types",
    "Minelayer",
    "Chain Of Command",
)


@dataclass(frozen=True)
class CostAnalysisSummary:
    ok: bool
    output_dir: Path
    feature_row_count: int
    exception_row_count: int
    feature_estimates_path: Path | None = None
    profile_predictions_path: Path | None = None
    pairwise_deltas_path: Path | None = None
    validation_path: Path | None = None
    residual_patterns_path: Path | None = None
    exceptions_path: Path | None = None
    profile_prediction_row_count: int = 0
    pairwise_delta_row_count: int = 0
    validation_row_count: int = 0
    residual_pattern_row_count: int = 0
    point_exception_row_count: int = 0
    swc_exception_row_count: int = 0
    combined_exception_row_count: int = 0
    point_exceptions_path: Path | None = None
    swc_exceptions_path: Path | None = None
    combined_exceptions_path: Path | None = None
    errors: tuple[str, ...] = ()


def default_cost_analysis_dir(raw_dir: Path) -> Path:
    return raw_dir / COST_ANALYSIS_DIRNAME


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _to_float(value: Any) -> float | None:
    if _is_missing(value):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _to_bool(value: Any) -> bool | None:
    if _is_missing(value):
        return None
    if isinstance(value, str):
        normalized = value.strip().casefold()
        if normalized in {"true", "1", "yes"}:
            return True
        if normalized in {"false", "0", "no"}:
            return False
    return bool(value)


def _attribute_delta(column: str, value: Any) -> float | None:
    number = _to_float(value)
    if number is None:
        return None
    baseline = ATTRIBUTE_BASELINES.get(column, DEFAULT_ATTRIBUTE_BASELINE)
    delta = number - baseline
    return delta if delta > 0 else None


def _zero_near_zero_swc(value: float | None) -> float | None:
    if value is None:
        return None
    if abs(value) < SWC_NEAR_ZERO_THRESHOLD:
        return 0.0
    return value


def _absolute_residual_percentage(residual: float | None, points: Any) -> float | None:
    if residual is None:
        return None
    point_value = _to_float(points)
    if point_value is None or point_value <= 0:
        return None
    return abs(float(residual)) / point_value * 100.0


def _json_list(value: Any) -> list[Any]:
    if _is_missing(value):
        return []
    if isinstance(value, list):
        return value
    try:
        loaded = json.loads(str(value))
    except (json.JSONDecodeError, TypeError, ValueError):
        return []
    return loaded if isinstance(loaded, list) else []


def _json_names(value: Any) -> list[str]:
    names: list[str] = []
    for item in _json_list(value):
        if isinstance(item, str) and item.strip():
            names.append(item.strip())
        elif isinstance(item, Mapping):
            for key in ("display_name", "name", "weapon_name", "skill_name", "equipment_name"):
                name = item.get(key)
                if isinstance(name, str) and name.strip():
                    names.append(name.strip())
                    break
    return names


def _fireteam_member_columns(fireteam_scores) -> list[str]:
    columns = [f"FT unit {index}" for index in range(1, 6)]
    return [column for column in columns if column in getattr(fireteam_scores, "columns", ())]


FIRETEAM_CONTRIBUTION_LABELS = {
    "active attack",
    "active attack piece",
    "cheap member",
    "cheap regularized order",
    "cheap support",
    "cheap utility specialist",
    "cheap vision control",
    "deployable defense",
    "doctor/paramedic",
    "duplicate premium weapon",
    "DZ defense",
    "elite active",
    "elite bodyguard",
    "elite VITA support",
    "engineer/gizmokit",
    "FT Bonus",
    "FT Master",
    "hacker",
    "hacker protection",
    "high-burst active",
    "HI protection",
    "long anchor",
    "long range",
    "LT duplicate",
    "LT/CoC shell",
    "LT/NCO shell",
    "medium range",
    "midfield assault",
    "minelayer",
    "mobility skill",
    "order bonus",
    "primary active",
    "primary ARO",
    "reactive attack",
    "redundant doctor/paramedic",
    "redundant engineer/gizmokit",
    "redundant hacker",
    "regularized order",
    "repeater plan",
    "sensor",
    "Chain of Command",
    "Counterintelligence",
    "secondary active",
    "short range",
    "short assault",
    "specialist",
    "specialist attacker",
    "support specialist",
    "TAG active",
    "TAG/REM support",
    "tinbot",
    "vision control",
}


def _strip_fireteam_contribution_suffix(text: str) -> str | None:
    if " - " not in text:
        return None
    base, suffix = text.rsplit(" - ", 1)
    labels = {label.strip() for label in suffix.split(",") if label.strip()}
    if labels and labels.issubset(FIRETEAM_CONTRIBUTION_LABELS):
        return base.strip()
    return None


def _unit_option_match_keys(value: Any) -> set[str]:
    text = str(value or "").strip()
    if not text:
        return set()
    candidates = [text]
    if stripped := _strip_fireteam_contribution_suffix(text):
        candidates.append(stripped)
    keys = {_normalize_text(candidate) for candidate in candidates}
    return {key for key in keys if key}


def _fireteam_score_lookup(fireteam_scores) -> dict[tuple[str, str], dict[str, float]]:
    if fireteam_scores is None or len(fireteam_scores) == 0:
        return {}
    member_columns = _fireteam_member_columns(fireteam_scores)
    if not member_columns:
        return {}

    lookup: dict[tuple[str, str], dict[str, float]] = {}
    for _, raw_row in fireteam_scores.iterrows():
        row = raw_row.to_dict()
        sectorial = _normalize_text(row.get("Sectorial name"))
        if not sectorial:
            continue
        score = _to_float(row.get("FT score"))
        if score is None:
            continue
        fireteam_type = _normalize_text(row.get("fireteam type"))
        for column in member_columns:
            for unit_option_key in _unit_option_match_keys(row.get(column)):
                scores = lookup.setdefault((sectorial, unit_option_key), {})
                scores["best"] = max(score, scores.get("best", -math.inf))
                for score_type in _fireteam_score_types(fireteam_type):
                    scores[score_type] = max(score, scores.get(score_type, -math.inf))
    return lookup


def _fireteam_score_types(value: Any) -> tuple[str, ...]:
    raw = str(value or "").replace("/", " ").replace("\\", " ")
    fireteam_type = _normalize_text(raw)
    if not fireteam_type:
        return ()
    types = tuple(part for part in fireteam_type.replace("_", " ").split() if part in {"duo", "haris", "core"})
    if types:
        return tuple(dict.fromkeys(types))
    return (fireteam_type,) if fireteam_type in {"duo", "haris", "core"} else ()


def attach_fireteam_recommendation_scores(unit_profiles, fireteam_scores):
    result = unit_profiles.copy()
    for column in FIRETEAM_SCORE_INPUT_COLUMNS.values():
        if column not in result.columns:
            result[column] = pd.NA

    lookup = _fireteam_score_lookup(fireteam_scores)
    if not lookup:
        return result

    for index, raw_row in result.iterrows():
        row = raw_row.to_dict()
        sectorial = _normalize_text(row.get("sectorial"))
        scores = next(
            (
                lookup[(sectorial, unit_option_key)]
                for unit_option_key in _unit_option_match_keys(row.get("unit_option_name"))
                if (sectorial, unit_option_key) in lookup
            ),
            None,
        )
        if not scores:
            continue
        for score_key, column in FIRETEAM_SCORE_INPUT_COLUMNS.items():
            score = scores.get(score_key)
            if score is not None and math.isfinite(score):
                result.at[index, column] = score
    return result


def _names_from_summary_items(value: Any) -> list[str]:
    names: list[str] = []
    for item in value if isinstance(value, list) else []:
        if isinstance(item, str) and item.strip():
            names.append(item.strip())
        elif isinstance(item, Mapping):
            for key in ("display_name", "name", "weapon_name", "skill_name", "equipment_name"):
                name = item.get(key)
                if isinstance(name, str) and name.strip():
                    names.append(name.strip())
                    break
    return names


def _summary_as_cost_row(summary: Mapping[str, Any]) -> dict[str, Any]:
    attributes = summary.get("attributes") if isinstance(summary.get("attributes"), Mapping) else {}
    move = attributes.get("move") if isinstance(attributes.get("move"), list) else []
    unit_type = attributes.get("type")
    return {
        "isc": summary.get("isc"),
        "profile_name": summary.get("name"),
        "points": summary.get("points"),
        "swc": summary.get("swc"),
        "type": attributes.get("type"),
        "move_first": movement_centimeters_to_inches(move[0]) if len(move) > 0 else None,
        "move_second": movement_centimeters_to_inches(move[1]) if len(move) > 1 else None,
        "cc": attributes.get("cc"),
        "bs": attributes.get("bs"),
        "ph": attributes.get("ph"),
        "wip": attributes.get("wip"),
        "arm": attributes.get("arm"),
        "bts": attributes.get("bts"),
        "w": attributes.get("w"),
        "weapon_names_json": compact_json(
            summary.get("weapon_names") or _names_from_summary_items(summary.get("weapons"))
        ),
        "skill_names_json": compact_json(_names_from_summary_items(summary.get("skills"))),
        "equipment_names_json": compact_json(_names_from_summary_items(summary.get("equipment"))),
        "peripherals_json": "[]",
        "category": summary.get("category"),
        "option_name": summary.get("option_name"),
        "unit_option_name": summary.get("option_name"),
        "is_peripheral": True,
        "is_hackable": _normalize_text(unit_type) in {"hi", "vh", "rem", "tag"},
        "is_specialist": any(
            _normalize_text(name)
            in {
                "doctor",
                "engineer",
                "forward observer",
                "hacker",
                "paramedic",
                "specialist operative",
                "chain of command",
            }
            for name in _names_from_summary_items(summary.get("skills"))
        ),
    }


def _normalize_text(value: Any) -> str:
    return " ".join(
        normalize_display_text(value or "").casefold().replace("-", " ").replace("_", " ").split()
    )


def _contains_phrase(values: Sequence[Any], phrase: str) -> bool:
    normalized_phrase = _normalize_text(phrase)
    return any(normalized_phrase in _normalize_text(value) for value in values)


def _numeric_at_least(value: Any, threshold: float) -> bool:
    number = _to_float(value)
    return number is not None and number >= threshold


def _row_search_values(row: Mapping[str, Any]) -> list[str]:
    values = [
        row.get("isc"),
        row.get("profile_name"),
        row.get("option_name"),
        row.get("unit_option_name"),
        row.get("type"),
        row.get("category"),
    ]
    values.extend(_json_names(row.get("weapon_names_json")))
    values.extend(_json_names(row.get("skill_names_json")))
    values.extend(_json_names(row.get("equipment_names_json")))
    return [str(value) for value in values if value is not None and str(value).strip()]


def _row_weapon_values(row: Mapping[str, Any]) -> list[str]:
    return _json_names(row.get("weapon_names_json"))


def _row_skill_values(row: Mapping[str, Any]) -> list[str]:
    values = _json_names(row.get("skill_names_json"))
    values.extend(
        str(value)
        for value in (row.get("option_name"), row.get("unit_option_name"))
        if value is not None and str(value).strip()
    )
    return values


def _row_equipment_values(row: Mapping[str, Any]) -> list[str]:
    return _json_names(row.get("equipment_names_json"))


def _has_weapon(row: Mapping[str, Any], *phrases: str) -> bool:
    values = _row_weapon_values(row)
    return any(_contains_phrase(values, phrase) for phrase in phrases)


def _value_contains_all(value: Any, *phrases: str) -> bool:
    normalized_value = _normalize_text(value)
    return all(_normalize_text(phrase) in normalized_value for phrase in phrases)


def _has_weapon_with_all(row: Mapping[str, Any], *phrases: str) -> bool:
    return any(_value_contains_all(value, *phrases) for value in _row_weapon_values(row))


def _loadout_text_values(row: Mapping[str, Any]) -> list[str]:
    values: list[str] = []
    values.extend(_json_names(row.get("weapon_names_json")))
    values.extend(_json_names(row.get("skill_names_json")))
    values.extend(_json_names(row.get("equipment_names_json")))
    return values


def _has_loadout_phrase(row: Mapping[str, Any], *phrases: str) -> bool:
    values = _loadout_text_values(row)
    return any(_contains_phrase(values, phrase) for phrase in phrases)


def _has_trait(row: Mapping[str, Any], *phrases: str) -> bool:
    values = _row_search_values(row)
    return any(_contains_phrase(values, phrase) for phrase in phrases)


def _has_standard_hacking_device(row: Mapping[str, Any]) -> bool:
    for value in _row_equipment_values(row):
        normalized = _normalize_text(value)
        if "killer hacking device" in normalized:
            continue
        if normalized in {"hacking device", "hacking device plus", "evo hacking device"}:
            return True
        if normalized.startswith("hacking device ") or normalized.startswith("evo hacking device "):
            return True
    return False


def _has_hacking_device_or_plus(row: Mapping[str, Any]) -> bool:
    for value in _row_equipment_values(row):
        normalized = _normalize_text(value)
        if "killer hacking device" in normalized or "evo hacking device" in normalized:
            continue
        if normalized in {"hacking device", "hacking device plus"}:
            return True
        if normalized.startswith("hacking device "):
            return True
    return False


def _is_tag(row: Mapping[str, Any]) -> bool:
    return _normalize_text(row.get("type")) == "tag"


def _is_low_swc_hmg_context(row: Mapping[str, Any]) -> bool:
    if _to_float(row.get("w")) != 1.0:
        return False
    unit_type = _normalize_text(row.get("type"))
    category = _normalize_text(row.get("category"))
    is_total_reaction_rem = unit_type == "rem" and _has_trait(row, "Total Reaction")
    is_garrison = category == "garrison troops"
    is_li = unit_type == "li"
    is_line_rem = category == "line troops" and unit_type == "rem"
    return is_total_reaction_rem or is_garrison or is_li or is_line_rem


def _has_ok_or_premium_swc_weapon(row: Mapping[str, Any]) -> bool:
    return _has_ok_weapon(row) or _has_premium_weapon_category(row)


def _rem_good_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    arm = _to_float(row.get("arm"))
    low_arm = arm is not None and arm <= 1
    return (
        (0.5, ["good_weapon_rem_arm_0_1_0_5"])
        if low_arm
        else (1.0, ["good_weapon_rem_arm_2_plus_1_0"])
    )


def _is_irregular_minelayer_mobile(row: Mapping[str, Any]) -> bool:
    return (
        bool(_to_bool(row.get("is_irregular")))
        and _has_minelayer(row)
        and _has_mobile(row)
    )


def _is_basic_type(row: Mapping[str, Any]) -> bool:
    return _normalize_text(row.get("type")) in {"li", "mi", "sk", "wb", "rem"}


def _is_premium_type(row: Mapping[str, Any]) -> bool:
    return _normalize_text(row.get("type")) in {"tag", "vh", "hi"}


def _is_line_basic_type(row: Mapping[str, Any]) -> bool:
    return _normalize_text(row.get("category")) == "line troops" and _is_basic_type(row)


def _is_line_li_or_rem(row: Mapping[str, Any]) -> bool:
    return (
        _normalize_text(row.get("category")) == "line troops"
        and _normalize_text(row.get("type")) in {"li", "rem"}
    )


def _has_hmg(row: Mapping[str, Any]) -> bool:
    return _has_weapon(
        row,
        "MULTI Heavy Machine Gun",
        "AP Heavy Machine Gun",
        "Heavy Machine Gun",
        "MHMG",
        "HMG",
    )


def _has_multi_hmg(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "MULTI Heavy Machine Gun", "MULTI HMG", "MHMG")


def _has_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "Sniper Rifle")


def _has_multi_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "MULTI Sniper Rifle", "Multi Sniper")


def _has_plasma_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "Plasma Sniper Rifle")


def _has_viral_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "Viral Sniper Rifle")


def _has_k1_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon_with_all(row, "K1", "Sniper Rifle")


def _has_t2_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon_with_all(row, "T2", "Sniper Rifle")


def _has_ap_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon_with_all(row, "AP", "Sniper Rifle")


def _has_non_smoke_grenade_launcher(row: Mapping[str, Any]) -> bool:
    return any(
        "grenade launcher" in (normalized := _normalize_text(value))
        and "smoke grenade launcher" not in normalized
        for value in _row_weapon_values(row)
    )


def _has_ok_sniper_rifle(row: Mapping[str, Any]) -> bool:
    return (
        _has_sniper_rifle(row)
        and not _has_multi_sniper_rifle(row)
        and not _has_plasma_sniper_rifle(row)
        and not _has_viral_sniper_rifle(row)
        and not _has_k1_sniper_rifle(row)
        and not _has_t2_sniper_rifle(row)
    )


def _has_msv(row: Mapping[str, Any], level: int | None = None) -> bool:
    for value in _row_search_values(row):
        normalized = _normalize_text(value)
        compact = normalized.replace(" ", "")
        if (
            "multispectral visor" not in normalized
            and "multi spectral visor" not in normalized
            and "msv" not in normalized
        ):
            continue
        if level is None:
            return True
        if (
            f"level {level}" in normalized
            or f"l{level}" in normalized.split()
            or f"msv{level}" in compact
            or f"msv {level}" in normalized
        ):
            return True
    return False


def _has_martial_arts_l5(row: Mapping[str, Any]) -> bool:
    for value in _json_names(row.get("skill_names_json")):
        normalized = _normalize_text(value)
        if "martial arts" in normalized and (
            "l5" in normalized.split() or "level 5" in normalized
        ):
            return True
    return False


def _has_martial_arts_l5_camouflage_or_fto(row: Mapping[str, Any]) -> bool:
    if not _has_martial_arts_l5(row):
        return False
    option_text = _normalize_text(row.get("option_name"))
    unit_option_text = _normalize_text(row.get("unit_option_name"))
    return _has_trait(row, "Camouflage") or "fto" in option_text.split() or "fto" in unit_option_text.split()


def _has_forward_deployment(row: Mapping[str, Any], inches: int | None = None) -> bool:
    for value in _row_search_values(row):
        normalized = _normalize_text(value)
        if "forward deployment" not in normalized:
            continue
        if inches is None:
            return True
        compact = normalized.replace(" ", "")
        if f"+{inches}" in compact or f"{inches}in" in compact:
            return True
    return False


def _has_deployed(row: Mapping[str, Any]) -> bool:
    return _has_forward_deployment(row) or _has_trait(row, "Infiltration")


def _has_hidden(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Camouflage", "Hidden Deployment")


def _has_mobile(row: Mapping[str, Any]) -> bool:
    return _has_forward_deployment(row, inches=8) or _has_trait(
        row,
        "Combat Jump",
        "Super Jump",
        "Super-Jump",
        "Tactical Awareness",
        "TacAware",
        "Tacware",
        "NCO",
    )


def _has_specialist(row: Mapping[str, Any], *, include_exported_status: bool = True) -> bool:
    return (
        (include_exported_status and bool(_to_bool(row.get("is_specialist"))))
        or _has_trait(row, "Forward Observer", "Specialist Operative")
    )


def _has_borderline_weapon(row: Mapping[str, Any]) -> bool:
    for weapon_name in _row_weapon_values(row):
        normalized = _normalize_text(weapon_name)
        if "marksman rifle" in normalized and any(
            token in normalized for token in ("multi", "k1", "viral", "ap", "t2")
        ):
            return True
        if "thunderbolt" in normalized and (
            "t2" in normalized or ("shock" in normalized and "+1b" in normalized)
        ):
            return True
        if (
            "light rocket launcher" in normalized
            or "plasma rifle" in normalized
            or "grenade launcher" in normalized
        ):
            return True
    return False


def _has_ap_thunderbolt_plus_2b(row: Mapping[str, Any]) -> bool:
    return any(
        _value_contains_all(value, "AP", "Thunderbolt")
        and ("+2b" in str(value).casefold() or "+2 b" in str(value).casefold())
        for value in _row_weapon_values(row)
    )


def _has_mimetism(row: Mapping[str, Any], modifier: str | None = None) -> bool:
    for value in _row_search_values(row):
        text = str(value)
        if "mimetism" not in text.casefold():
            continue
        if modifier is None or modifier in text:
            return True
    return False


def _has_impersonation_imp2(row: Mapping[str, Any]) -> bool:
    for value in _row_search_values(row):
        if "impersonation" not in str(value).casefold():
            continue
        normalized = _normalize_text(value)
        if "imp 2" in normalized or "imp2" in normalized:
            return True
    return False


def _has_killer_hacking_device(row: Mapping[str, Any]) -> bool:
    return any(
        "killer hacking device" in _normalize_text(value)
        for value in _row_equipment_values(row)
    )


def _has_deployable_repeater(row: Mapping[str, Any]) -> bool:
    return _has_loadout_phrase(row, "Deployable Repeater")


def _has_bs_attack_plus_1sd(row: Mapping[str, Any]) -> bool:
    return any(
        "bs attack" in (normalized := _normalize_text(value))
        and "+1sd" in normalized.replace(" ", "")
        for value in _row_skill_values(row)
    )


def _has_upgrade(row: Mapping[str, Any], *upgrade_names: str) -> bool:
    normalized_upgrade_names = tuple(_normalize_text(name) for name in upgrade_names)
    return any(
        "upgrade" in (normalized := _normalize_text(value))
        and any(upgrade_name in normalized for upgrade_name in normalized_upgrade_names)
        for value in _loadout_text_values(row)
    )


def _has_khd_upgrade_deployable_repeater_package(row: Mapping[str, Any]) -> bool:
    return (
        _has_killer_hacking_device(row)
        and _has_deployable_repeater(row)
        and _has_upgrade(row, "Oblivion", "Spotlight")
    )


def _has_marksman_msv2_mim3_package(row: Mapping[str, Any]) -> bool:
    if not (_has_msv(row, level=2) and _has_mimetism(row, "-3")):
        return False
    for weapon_name in _row_weapon_values(row):
        normalized = _normalize_text(weapon_name)
        if "marksman rifle" not in normalized:
            continue
        if "multi" in normalized or "k1" in normalized:
            return True
        if "shock" in normalized and "ap" in normalized:
            return True
    return False


def _has_light_rocket_launcher_nwi_mim3(row: Mapping[str, Any]) -> bool:
    return (
        _has_weapon(row, "Light Rocket Launcher", "Light Rocker Launcher")
        and _has_trait(row, "No Wound Incapacitation")
        and _has_mimetism(row, "-3")
    )


def _has_t2_marksman_rifle(row: Mapping[str, Any]) -> bool:
    return _has_weapon_with_all(row, "T2", "Marksman Rifle")


def _has_t2_thunderbolt(row: Mapping[str, Any]) -> bool:
    return _has_weapon_with_all(row, "T2", "Thunderbolt")


def _has_multi_marksman_grenade_launcher(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "MULTI Marksman Rifle") and _has_non_smoke_grenade_launcher(row)


def _has_hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher(row: Mapping[str, Any]) -> bool:
    return _has_hidden(row) and (
        _has_t2_thunderbolt(row) or _has_multi_marksman_grenade_launcher(row)
    )


def _has_non_smoke_grenade_launcher_deployed_hidden(row: Mapping[str, Any]) -> bool:
    return _has_non_smoke_grenade_launcher(row) and _has_deployed(row) and _has_hidden(row)


def _has_minelayer_infiltration_specialist_deployable_repeater(row: Mapping[str, Any]) -> bool:
    return (
        _has_minelayer(row)
        and _has_trait(row, "Infiltration")
        and _has_specialist(row)
        and _has_deployable_repeater(row)
    )


def _has_sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater(
    row: Mapping[str, Any],
) -> bool:
    unit_type = _normalize_text(row.get("type"))
    has_qualifying_chassis = unit_type == "hi" or (
        unit_type == "sk" and (_has_msv(row) or _has_bs_attack_plus_1sd(row))
    )
    return (
        has_qualifying_chassis
        and _has_minelayer(row)
        and _has_trait(row, "Camouflage")
        and _has_deployable_repeater(row)
    )


def _has_sk_infiltration_grenade_launcher_deployable_repeater(row: Mapping[str, Any]) -> bool:
    return (
        _normalize_text(row.get("type")) == "sk"
        and _has_trait(row, "Infiltration")
        and _has_non_smoke_grenade_launcher(row)
        and _has_deployable_repeater(row)
    )


def _is_hidden_borderline_free(row: Mapping[str, Any]) -> bool:
    return _has_borderline_weapon(row) and _has_hidden(row) and (
        (_to_float(row.get("points")) or 0.0) <= 20 or _has_t2_marksman_rifle(row)
    )


def _has_high_martial_arts(row: Mapping[str, Any]) -> bool:
    for value in _loadout_text_values(row):
        text = str(value)
        normalized = _normalize_text(text)
        if "martial" not in normalized:
            continue
        if re.search(r"\b(?:l|level\s*)[345]\b", text, flags=re.IGNORECASE):
            return True
        if re.search(r"\bmartial\s+level\s+[345]\b", text, flags=re.IGNORECASE):
            return True
    return False


def _has_vision_control(row: Mapping[str, Any]) -> bool:
    explicit_values = _json_names(row.get("has_vision_control"))
    if "has_vision_control" in row and not _is_missing(row.get("has_vision_control")):
        values = _loadout_text_values(row)
        return (
            bool(explicit_values)
            or _contains_phrase(values, "Discoballer")
            or _contains_phrase(values, "Disco Baller")
            or _contains_phrase(values, "Disco Ball")
        )

    values = _loadout_text_values(row)
    values.extend(explicit_values)
    return _contains_phrase(
        values,
        "Smoke Grenades",
    ) or _contains_phrase(
        values,
        "Smoke Grenade Launcher",
    ) or _contains_phrase(
        values,
        "Eclipse Grenades",
    ) or _contains_phrase(
        values,
        "Eclipse Grenade Launcher",
    ) or _contains_phrase(
        values,
        "Discoballer",
    ) or _contains_phrase(
        values,
        "Disco Baller",
    ) or _contains_phrase(
        values,
        "Disco Ball",
    )


def _has_motorcycle(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Motorcycle")


def _is_li_low_cost_grenade_launcher(row: Mapping[str, Any]) -> bool:
    return (
        _normalize_text(row.get("type")) == "li"
        and (_to_float(row.get("points")) or 0.0) <= 21
        and _has_non_smoke_grenade_launcher(row)
    )


def _is_hi_mobile_hidden_specialist(row: Mapping[str, Any]) -> bool:
    return (
        _normalize_text(row.get("type")) == "hi"
        and _has_mobile(row)
        and _has_hidden(row)
        and _has_specialist(row)
    )


def _has_non_standard_deployable(row: Mapping[str, Any]) -> bool:
    return _has_loadout_phrase(
        row,
        "E/M Mine",
        "EM Mine",
        "PARA Mine",
        "Viral Mine",
        "Deployable Repeater",
        "CrazyKoala",
        "Crazykoala",
        "Dazer",
        "MadTrap",
        "MadTraps",
    )


def _has_non_standard_mine(row: Mapping[str, Any]) -> bool:
    return _has_loadout_phrase(row, "E/M Mine", "EM Mine", "PARA Mine", "Viral Mine")


def _has_good_weapon(row: Mapping[str, Any]) -> bool:
    return (
        (_has_red_fury(row) and not _has_multi_red_fury(row))
        or _has_weapon(row, "Spitfire", "Katyusha MRL", "Uragan MRL")
        or _has_viral_sniper_rifle(row)
    )


def _has_ok_weapon(row: Mapping[str, Any]) -> bool:
    return (
        _has_loadout_phrase(row, "Sepsitor Plus")
        or _has_ap_thunderbolt_plus_2b(row)
        or _has_ok_sniper_rifle(row)
    )


def _has_premium_weapon_category(row: Mapping[str, Any]) -> bool:
    premium_value, _ = _premium_weapon_swc(row)
    return premium_value >= 1.5


def swc_weapon_type_label(row: Mapping[str, Any]) -> str:
    if _has_ok_sniper_rifle(row):
        return "Ok Sniper"
    if _has_hmg(row) or _has_premium_weapon_category(row):
        return "Premium Wpn"
    if _has_good_weapon(row):
        return "Good Wpn"
    if _has_ok_weapon(row):
        return "Ok Wpn"
    if _has_borderline_weapon(row):
        return "Borderline Wpn"
    return "Poor Weapon (any other weapon)"


def swc_profile_category_flags(row: Mapping[str, Any]) -> dict[str, bool]:
    return {
        "Deployed": _has_deployed(row),
        "Hidden": _has_hidden(row),
        "Mobile": _has_mobile(row),
        "Vision Control": _has_vision_control(row)
        or bool(_json_names(row.get("has_vision_control"))),
        "Minelayer": _has_minelayer(row),
    }


def _good_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    unit_type = _normalize_text(row.get("type"))
    if unit_type == "rem":
        return _rem_good_weapon_swc(row)
    if _has_red_fury(row) and unit_type in {"hi", "vh"}:
        upgrade_rule = _red_fury_hi_vh_upgrade_rule(row)
        if unit_type == "hi":
            base_rule = "red_fury_hi_1_0"
            if upgrade_rule and upgrade_rule != "red_fury_hi_vh_bs_attack_mobile_1_5":
                return 1.5, [base_rule, upgrade_rule]
            if upgrade_rule:
                return 1.5, [upgrade_rule]
            return 1.0, ["red_fury_hi_1_0"]
        if upgrade_rule:
            return 1.5, [upgrade_rule]
    if unit_type in {"hi", "vh"}:
        return 1.5, ["good_weapon_hi_vh_1_5"]
    return 1.0, ["good_weapon_1_0"]


def _multi_or_plasma_sniper_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if not (_has_multi_sniper_rifle(row) or _has_plasma_sniper_rifle(row)):
        return 0.0, []
    if _is_line_li_or_rem(row):
        return 1.0, ["multi_plasma_sniper_rifle_line_li_rem_1_0"]
    return 1.5, ["multi_plasma_sniper_rifle_1_5"]


def _t2_sniper_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if not _has_t2_sniper_rifle(row):
        return 0.0, []
    if (_to_float(row.get("arm")) or 0.0) >= 3:
        return 1.0, ["t2_sniper_rifle_arm_3_plus_1_0"]
    if _normalize_text(row.get("type")) == "li":
        return 1.0, ["t2_sniper_rifle_arm_0_2_li_1_0"]
    return 0.5, ["t2_sniper_rifle_arm_0_2_0_5"]


def _sniper_weapon_rule(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if not _has_sniper_rifle(row):
        return 0.0, []

    if _has_k1_sniper_rifle(row):
        return 1.0, ["k1_sniper_rifle_1_0"]
    if (
        _has_weapon_with_all(row, "AP", "T2", "Sniper Rifle")
        and _is_line_basic_type(row)
    ):
        return 1.0, ["sniper_line_good_weapon_1_0"]
    if _has_viral_sniper_rifle(row) and _has_msv(row):
        return 1.5, ["viral_sniper_msv_1_5"]
    contextual_sniper_swc, contextual_sniper_rules = _multi_or_plasma_sniper_swc(row)
    if contextual_sniper_swc:
        return contextual_sniper_swc, contextual_sniper_rules
    t2_sniper_swc, t2_sniper_rules = _t2_sniper_swc(row)
    if t2_sniper_swc:
        return t2_sniper_swc, t2_sniper_rules
    if _has_viral_sniper_rifle(row):
        return _good_weapon_swc(row)
    if _has_ok_sniper_rifle(row):
        return 0.5, ["ok_sniper_rifle_0_5"]
    return 0.0, []


def _spitfire_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if not _has_weapon(row, "Spitfire"):
        return 0.0, []
    if _has_hidden(row):
        if _has_deployed(row):
            return 1.5, ["spitfire_hidden_deployed_1_5"]
        return 1.0, ["spitfire_hidden_1_0"]
    if _has_mobile(row):
        return 1.5, ["spitfire_mobile_1_5"]
    if _is_basic_type(row):
        if _has_spitfire_basic_upgrade_package(row):
            return 1.5, ["spitfire_basic_type_1_0", "spitfire_basic_upgrade_1_5"]
        return 1.0, ["spitfire_basic_type_1_0"]
    return _good_weapon_swc(row)


def _has_multi_red_fury(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "MULTI Red Fury")


def _has_red_fury(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "Red Fury")


def _has_red_fury_continuous_damage(row: Mapping[str, Any]) -> bool:
    return any(
        "red fury" in (normalized := _normalize_text(value))
        and ("continuous damage" in normalized or "continous damage" in normalized)
        for value in _row_weapon_values(row)
    )


def _has_tacware(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Tactical Awareness", "TacAware", "Tacware")


def _has_bs_attack_swc_modifier(row: Mapping[str, Any]) -> bool:
    for value in _row_search_values(row):
        normalized = _normalize_text(value)
        if "bs attack" not in normalized:
            continue
        compact = normalized.replace(" ", "")
        if "+1sd" in compact or "continuous damage" in normalized or "continous damage" in normalized:
            return True
    return False


def _red_fury_hi_vh_upgrade_rule(row: Mapping[str, Any]) -> str | None:
    unit_type = _normalize_text(row.get("type"))
    if unit_type not in {"hi", "vh"}:
        return None
    if unit_type == "hi":
        if _has_red_fury_continuous_damage(row):
            return "red_fury_continuous_damage_1_5"
        if _has_tacware(row) and _has_msv(row):
            return "red_fury_hi_tacware_msv_1_5"
        if (_to_float(row.get("w")) or 0.0) >= 3:
            return "red_fury_hi_vita_3_1_5"
    if _has_mobile(row) and _has_bs_attack_swc_modifier(row):
        return "red_fury_hi_vh_bs_attack_mobile_1_5"
    return None


def _has_spitfire_basic_upgrade_package(row: Mapping[str, Any]) -> bool:
    return (
        (_has_trait(row, "Warhorse") and _has_trait(row, "Marksmanship"))
        or _has_trait(row, "AI Moto", "AI Motorcycle")
        or (_to_float(row.get("w")) or 0.0) >= 3
        or (_has_trait(row, "Warhorse") and _has_msv(row, level=2))
    )


def _has_special_deploy(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Forward Deployment", "Infiltration")


def _is_hiding(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Hidden Deployment", "Camouflage")


def _has_minelayer(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Minelayer")


def _premium_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    rules: list[str] = []
    if _has_weapon(
        row,
        "Missile Launcher",
        "Hyper Rapid Magnetic Cannon",
        "Portable Autocannon",
        "Heavy Rocket Launcher",
        "Feuerbach",
    ):
        rules.append("generic_premium_weapon_1_5")
        return 1.5, rules
    if (
        _has_multi_red_fury(row)
        or (
            _has_red_fury_continuous_damage(row)
            and _normalize_text(row.get("type")) != "hi"
        )
    ):
        rules.append("generic_premium_weapon_1_5")
        return 1.5, rules
    if _has_hmg(row):
        if _is_low_swc_hmg_context(row):
            rules.append("hmg_low_swc_context_1_0")
            return 1.0, rules
        rules.append("hmg_premium_context_1_5")
        return 1.5, rules
    sniper_swc, sniper_rules = _sniper_weapon_rule(row)
    if sniper_swc:
        return sniper_swc, sniper_rules
    spitfire_swc, spitfire_rules = _spitfire_weapon_swc(row)
    if spitfire_swc:
        return spitfire_swc, spitfire_rules
    if _has_weapon(row, "Katyusha MRL", "Uragan MRL"):
        return _good_weapon_swc(row)
    if _has_red_fury(row):
        return _good_weapon_swc(row)
    if _is_li_low_cost_grenade_launcher(row):
        if _normalize_text(row.get("category")) == "line troops":
            return 1.0, ["li_grenade_launcher_low_cost_0_5", "li_grenade_launcher_line_troops_1_0"]
        return 0.5, ["li_grenade_launcher_low_cost_0_5"]
    if (
        _normalize_text(row.get("type")) == "rem"
        and _has_trait(row, "Total Reaction")
        and _has_weapon(row, "Plasma Rifle")
    ):
        return 1.0, ["rem_total_reaction_plasma_rifle_1_0"]
    if _has_ap_thunderbolt_plus_2b(row):
        return 1.0, ["ap_thunderbolt_plus_2b_1_0"]
    if _has_loadout_phrase(row, "Sepsitor Plus"):
        return 0.5, ["ok_weapon_0_5"]
    return 0.0, rules


def _half_swc_package(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    rules: list[str] = []
    swc = 0.0
    if _has_impersonation_imp2(row):
        rules.append("impersonation_imp2_0_5")
        swc = max(swc, 0.5)
    if _has_khd_upgrade_deployable_repeater_package(row):
        rules.append("khd_upgrade_deployable_repeater_0_5")
        swc = max(swc, 0.5)
    if _has_marksman_msv2_mim3_package(row):
        rules.append("marksman_rifle_msv2_mim3_0_5")
        swc = max(swc, 0.5)
    if _has_light_rocket_launcher_nwi_mim3(row):
        rules.append("light_rocket_launcher_nwi_mim3_0_5")
        swc = max(swc, 0.5)
    if _has_minelayer_infiltration_specialist_deployable_repeater(row):
        rules.append("minelayer_infiltration_specialist_deployable_repeater_1_0")
        swc = max(swc, 1.0)
    elif _has_sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater(row):
        rules.append("sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5")
        swc = max(swc, 0.5)
    if _has_sk_infiltration_grenade_launcher_deployable_repeater(row):
        rules.append("sk_infiltration_grenade_launcher_deployable_repeater_0_5")
        swc = max(swc, 0.5)
    hidden_weapon_package_matched = False
    if _has_hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher(row):
        rules.append("hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5")
        swc = max(swc, 0.5)
        hidden_weapon_package_matched = True
    if _has_non_smoke_grenade_launcher_deployed_hidden(row):
        rules.append("non_smoke_grenade_launcher_deployed_hidden_0_5")
        swc = max(swc, 0.5)
        hidden_weapon_package_matched = True
    if not hidden_weapon_package_matched and _is_hidden_borderline_free(row):
        rules.append("borderline_weapon_hidden_free_0_0")
    elif not hidden_weapon_package_matched and (
        _has_borderline_weapon(row)
        and _has_hidden(row)
        and _normalize_text(row.get("type")) == "li"
    ):
        rules.append("borderline_weapon_hidden_0_5")
        swc = max(swc, 0.5)
    if _has_borderline_weapon(row) and _has_trait(row, "Marksmanship"):
        rules.append("borderline_weapon_marksmanship_0_5")
        swc = max(swc, 0.5)
    if _has_martial_arts_l5_camouflage_or_fto(row):
        rules.append("martial_arts_l5_camouflage_or_fto_0_5")
        swc = max(swc, 0.5)
    if _has_loadout_phrase(row, "Chain of Command") and _has_loadout_phrase(row, "SymbioMate"):
        rules.append("chain_of_command_symbiomate_0_5")
        swc = max(swc, 0.5)
    if _has_loadout_phrase(row, "Mirrorball"):
        rules.append("pt_mirrorball_0_5")
        swc = max(swc, 0.5)
    if (
        _has_trait(row, "Impersonation")
        and _has_weapon_with_all(row, "Monofilament", "CC Weapon")
        and not _has_minelayer(row)
    ):
        rules.append("impersonation_monofilament_cc_weapon_1_0")
        swc = max(swc, 1.0)
    return swc, rules


def _tag_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if not _is_tag(row):
        return 0.0, []

    rules: list[str] = []
    has_hrmc = _has_weapon(row, "Hyper Rapid Magnetic Cannon")
    has_hidden_or_camo = _is_hiding(row)

    if has_hidden_or_camo:
        return 2.0, ["tag_hidden_camo_2_0"]
    if has_hrmc and (_to_float(row.get("arm")) or 0.0) >= 8:
        return 2.0, ["tag_hrmc_2_0"]
    if (
        _has_multi_hmg(row)
        and (_to_float(row.get("arm")) or 0.0) >= 8
        and _has_trait(row, "Lieutenant")
    ):
        return 2.0, ["tag_multi_hmg_arm_8_plus_lieutenant_2_0"]
    if _has_hmg(row):
        return 1.5, ["tag_hmg_premium_context_1_5"]

    premium_value, premium_rules = _premium_weapon_swc(row)
    if premium_value >= 1.5:
        rules.extend(f"tag_{rule}" for rule in premium_rules)
        return 1.5, rules or ["tag_generic_premium_weapon_1_5"]
    if _has_weapon(row, "MULTI Marksman Rifle", "MMR", "Thunderbolt", "TB", "Mk12") or (
        _has_red_fury(row) and not _has_multi_red_fury(row)
    ):
        return 1.0, ["tag_mid_tier_weapon_1_0"]
    if premium_value > 0:
        rules.extend(f"tag_{rule}" for rule in premium_rules)
        return premium_value, rules
    return 0.0, []


def _basic_weapon_swc(row: Mapping[str, Any]) -> tuple[float, list[str]]:
    if _is_tag(row):
        return _tag_weapon_swc(row)

    return _premium_weapon_swc(row)


def _minelayer_swc_surcharge(
    row: Mapping[str, Any],
    base_swc: float,
    weapon_swc: float,
    weapon_rules: Sequence[str],
) -> MinelayerSWCResult:
    if not _has_minelayer(row):
        return MinelayerSWCResult(0.0)

    surcharge = 0.0
    rules: list[str] = []
    suppressed = False
    capped = False
    has_impersonation = _has_trait(row, "Impersonation")
    if _has_trait(row, "Impersonation"):
        surcharge = max(surcharge, max(0.0, 1.5 - base_swc))
        rules.append("minelayer_impersonation_1_5")
    has_hacking_device_minelayer = _has_hacking_device_or_plus(row)
    skip_deployed_minelayer = (
        has_hacking_device_minelayer
        or (_has_borderline_weapon(row) and _has_hidden(row))
        or (_has_non_standard_deployable(row) and not _has_non_standard_mine(row))
    )
    if _has_deployed(row) and not skip_deployed_minelayer:
        if "li_grenade_launcher_low_cost_0_5" in weapon_rules:
            surcharge = max(surcharge, max(0.0, 1.0 - base_swc))
        else:
            surcharge = max(surcharge, 0.5)
        rules.append("minelayer_deployed_0_5")
        if _is_hi_mobile_hidden_specialist(row):
            surcharge = max(surcharge, 0.5)
            rules.append("hi_mobile_hidden_specialist_minelayer_deployed_surcharge_0_5")
    if _is_irregular_minelayer_mobile(row):
        surcharge = max(surcharge, 0.5)
        rules.append("irregular_minelayer_mobile_0_5")
        if "minelayer_deployed_0_5" in rules:
            surcharge = max(surcharge, 1.0)
    if (
        _has_trait(row, "Infiltration")
        and _has_specialist(row)
        and not has_hacking_device_minelayer
        and not _has_minelayer_infiltration_specialist_deployable_repeater(row)
    ):
        rules.append("minelayer_infiltration_specialist_0_5")
        if "minelayer_deployed_0_5" in rules:
            surcharge = max(surcharge, 0.5)
        else:
            surcharge = max(surcharge, 0.5)
    if weapon_swc >= 1.0 and "good_weapon_1_0" not in weapon_rules and not has_impersonation:
        capped_surcharge = 0.0
        if capped_surcharge < surcharge:
            rules.append("minelayer_weapon_swc_only")
            capped = True
            suppressed = True
        surcharge = capped_surcharge
    return MinelayerSWCResult(surcharge, tuple(rules), suppressed=suppressed, capped=capped)


def _peripheral_swc_cost(row: Mapping[str, Any]) -> PeripheralSWC:
    highest = 0.0
    rules: list[str] = []
    for index, item in enumerate(_json_list(row.get("peripherals_json")), start=1):
        item_map = item if isinstance(item, Mapping) else {}
        if not item_map:
            continue
        peripheral_swc, peripheral_rules = swc_cost_heuristic(
            _summary_as_cost_row(item_map),
            include_peripherals=False,
        )
        if peripheral_swc:
            highest = max(highest, peripheral_swc)
            rules.append(f"peripheral_{index}_swc_{peripheral_swc:g}")
            rules.extend(f"peripheral_{index}:{rule}" for rule in peripheral_rules)
    highest_tag = f"peripheral_highest_swc_{highest:g}" if highest else None
    return PeripheralSWC(highest, tuple(rules), highest_tag)


def _has_parent_unit_value(row: Mapping[str, Any]) -> bool:
    value = row.get("parent_unit")
    if _is_missing(value):
        return False
    if isinstance(value, Mapping):
        return bool(value)
    text = str(value).strip()
    return text.casefold() not in {"", "null", "none", "[]", "{}"}


def _is_operator_with_parent(row: Mapping[str, Any]) -> bool:
    name_text = " ".join(
        _normalize_text(row.get(key))
        for key in ("option_name", "unit_option_name", "profile_name")
    )
    return "operator" in name_text and _has_parent_unit_value(row)


def _is_others_synchronized_peripheral(row: Mapping[str, Any]) -> bool:
    return (
        _normalize_text(row.get("category")) == "others"
        and _has_trait(row, "Peripheral [Synchronized]", "Peripheral Synchronized")
    )


def _zero_swc_override(row: Mapping[str, Any]) -> tuple[float, list[str]] | None:
    if _is_operator_with_parent(row):
        return 0.0, ["operator_with_parent_unit_0_0"]
    if _is_others_synchronized_peripheral(row):
        return 0.0, ["others_synchronized_peripheral_0_0"]
    return None


def swc_cost_heuristic(
    row: Mapping[str, Any],
    *,
    include_peripherals: bool = True,
) -> tuple[float, list[str]]:
    if (zero_override := _zero_swc_override(row)) is not None:
        return zero_override

    weapon_swc, weapon_rules = _basic_weapon_swc(row)
    hacking_swc = (
        0.5
        if _has_standard_hacking_device(row)
        and (not _has_minelayer(row) or _has_hacking_device_or_plus(row))
        and weapon_swc < 1.0
        else 0.0
    )
    package_swc, package_rules = _half_swc_package(row)
    rules = list(weapon_rules)
    if hacking_swc:
        rules.append(
            "hacking_device_minelayer_0_5"
            if _has_minelayer(row) and _has_hacking_device_or_plus(row)
            else "standard_or_evo_hacking_device_0_5"
        )
    rules.extend(package_rules)
    base_swc = max(weapon_swc, hacking_swc, package_swc)
    if _has_hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher(row) and (
        not weapon_rules or "li_grenade_launcher_low_cost_0_5" in weapon_rules
    ):
        base_swc = min(base_swc, 0.5) if base_swc else 0.5
    if (
        "li_grenade_launcher_low_cost_0_5" in rules
        and "borderline_weapon_hidden_0_5" in rules
    ):
        base_swc = max(base_swc, 1.0)
    if _has_weapon(row, "Missile Launcher") and _has_minelayer(row) and _has_hidden(row):
        base_swc = max(base_swc, 2.0)
        rules.append("missile_launcher_minelayer_hidden_2_0")
    minelayer_result = _minelayer_swc_surcharge(
        row,
        base_swc,
        weapon_swc,
        weapon_rules,
    )
    rules.extend(minelayer_result.tags)
    predicted = base_swc + minelayer_result.surcharge
    is_rem_peripheral = _to_bool(row.get("is_peripheral")) and _normalize_text(row.get("type")) == "rem"
    has_discounted_peripheral_weapon = _has_hmg(row)
    if is_rem_peripheral and weapon_swc > 0 and has_discounted_peripheral_weapon:
        predicted = max(0.0, predicted - 0.5)
        rules.append("rem_peripheral_heavy_weapon_minus_0_5")
    if predicted > 0 and weapon_swc > 0 and _to_bool(row.get("is_irregular")):
        has_generic_premium_rule = (
            "generic_premium_weapon_1_5" in rules
            or "tag_generic_premium_weapon_1_5" in rules
        )
        if _has_t2_sniper_rifle(row):
            discounted = max(1.0, predicted - 0.5)
            if discounted < predicted:
                predicted = discounted
                rules.append("irregular_positive_weapon_or_minelayer_swc_minus_0_5")
        elif _has_ap_sniper_rifle(row):
            predicted = max(0.5, predicted - 0.5)
            rules.append("irregular_positive_weapon_or_minelayer_swc_minus_0_5")
        elif (
            _has_ok_or_premium_swc_weapon(row)
            and not has_generic_premium_rule
            and "multi_plasma_sniper_rifle_1_5" not in rules
        ):
            predicted = max(0.0, predicted - 0.5)
            rules.append("irregular_positive_weapon_or_minelayer_swc_minus_0_5")
    if include_peripherals:
        peripheral_result = _peripheral_swc_cost(row)
        rules.extend(peripheral_result.tags)
        if peripheral_result.value > predicted:
            predicted = peripheral_result.value
            rules.append(f"peripheral_higher_than_controller_swc_{peripheral_result.value:g}")
    if predicted == 0 and not rules:
        rules.append("no_swc_heuristic_match_0_0")
    return round(predicted * 2) / 2, rules


def _feature_key(kind: str, name: Any) -> str:
    return f"{kind}:{str(name).strip()}"


def _scoped_feature_key(scope: str, kind: str, name: Any) -> str:
    return f"{scope}:{kind}:{str(name).strip()}"


def _split_feature_key(key: str) -> tuple[str, str]:
    kind, _, name = key.partition(":")
    return kind, name


def _unscoped_feature_kind(key: str) -> str:
    kind, _ = _split_feature_key(_unscoped_feature_key(key))
    return kind


def _unscoped_feature_key(key: str) -> str:
    scope, _, rest = str(key).partition(":")
    if scope in {"chassis", "loadout"} and rest:
        return rest
    return str(key)


def _strip_selected_weapon_modifiers(name: str) -> str:
    text = str(name or "").strip()
    if not text:
        return text

    def replace_match(match: re.Match[str]) -> str:
        content = match.group(1)
        normalized = _normalize_text(content)
        if (
            re.search(r"\+\s*[12]\s*b\b", content, flags=re.IGNORECASE)
            or re.search(r"\+\s*1\s*sd\b", content, flags=re.IGNORECASE)
            or re.search(r"\bps\s*=\s*\d+\b", content, flags=re.IGNORECASE)
            or "continuous damage" in normalized
            or "continous damage" in normalized
            or re.search(r"\barm\s*=\s*0\b", content, flags=re.IGNORECASE)
            or normalized == "ap"
            or normalized == "shock"
        ):
            return ""
        return match.group(0)

    return " ".join(re.sub(r"\s*\[([^\]]+)]", replace_match, text).split())


def _canonical_public_exact_weapon_name(name: str) -> str:
    text = " ".join(str(name or "").replace("\xa0", " ").split())
    if not text:
        return text
    normalized = _normalize_text(text)
    if normalized.startswith("armed turret ["):
        return "Armed Turret"
    if normalized.startswith("trench hammer"):
        return "Trench-Hammer"
    if normalized.startswith("tactical bow ["):
        return "Tactical Bow"
    if normalized == "sepsitor plus":
        return "Sepsitor"
    text = _strip_selected_weapon_modifiers(text)
    normalized = _normalize_text(text)
    if normalized.startswith("shock ap "):
        text = f"AP {text[len('Shock AP '):]}"
    elif normalized.startswith("shock "):
        text = text[len("Shock ") :]
    normalized = _normalize_text(text)
    if normalized.startswith("ap viral "):
        text = f"Viral {text[len('AP Viral '):]}"
    normalized = _normalize_text(text)
    if normalized.startswith("monofilament cc weapon") or normalized == "vorpal cc weapon":
        return "Monofilament CC Weapon"
    if normalized == "mine dispenser" or normalized.startswith("mine dispenser ["):
        return "Mine Dispenser"
    if normalized in {
        "ap + da cc weapon",
        "ap + exp cc weapon",
        "ap + shock cc weapon",
        "ap + t2 cc weapon",
    }:
        return "AP + DA CC Weapon"
    exact_weapon_aliases = {
        "AP Marksman Rifle": {
            "ap marksman rifle",
            "ap shock marksman rifle",
            "ap t2 marksman rifle",
            "t2 ap marksman rifle",
            "t2 marksman rifle",
        },
        "AP Submachine Gun": {"ap submachine gun", "t2 ap submachine gun"},
        "Boarding Pistol": {"ap boarding pistol", "boarding pistol"},
        "Flash Pulse": {"ap flash pulse", "flash pulse"},
        "Heavy Rocket Launcher": {"ap heavy rocket launcher", "heavy rocket launcher"},
        "Red Fury": {"ap red fury", "red fury"},
        "Silenced Pistol": {"ap silenced pistol", "silenced pistol"},
        "AP Sniper Rifle": {"ap sniper rifle", "ap t2 sniper rifle", "t2 sniper rifle"},
        "AP Heavy Pistol": {"ap heavy pistol", "t2 ap heavy pistol", "t2 heavy pistol"},
        "Boarding Shotgun": {"ap t2 boarding shotgun", "boarding shotgun", "t2 boarding shotgun"},
        "Chain-colt": {"t2 chain colt", "chain colt"},
        "AP Thunderbolt": {"ap thunderbolt", "t2 thunderbolt"},
    }
    for canonical_name, aliases in exact_weapon_aliases.items():
        if normalized in aliases:
            return canonical_name
    if normalized in {"ap ohotnik", "ohotnik"}:
        return "Ohotnik"
    if normalized in {"ap akrylat kanone", "akrylat kanone"}:
        return "Akrylat-Kanone"
    if normalized in {"ap chain rifle", "chain rifle"}:
        return "Chain Rifle"
    if normalized in {"ap chain colt", "chain colt"}:
        return "Chain-colt"
    if text.upper().startswith("VIRAL "):
        text = f"Viral {text[6:]}"
    return " ".join(text.split())


def _canonical_public_feature_key(key: str) -> str:
    kind, name = _split_feature_key(key)
    normalized_name = _normalize_text(name)
    if kind == "skill" and normalized_name.startswith("transmutation"):
        return _feature_key(kind, "Transmutation")
    return key


def _merge_match_text(value: str) -> str:
    return " ".join(normalize_display_text(value).replace("\xa0", " ").casefold().split())


def _matches_merge_pattern(feature_key: str, pattern: str) -> bool:
    cleaned_pattern = pattern.strip()
    normalized_key = _merge_match_text(feature_key)
    if cleaned_pattern.endswith("*"):
        return normalized_key.startswith(_merge_match_text(cleaned_pattern[:-1]))
    return normalized_key == _merge_match_text(cleaned_pattern)


def _merge_group_index(
    feature_key: str,
    merge_groups: Sequence[Sequence[str]],
) -> int | None:
    for group_index, group in enumerate(merge_groups):
        if any(_matches_merge_pattern(feature_key, pattern) for pattern in group):
            return group_index
    return None


def _merge_group_sort_key(
    feature_key: str,
    group: Sequence[str],
) -> tuple[int, str]:
    for pattern_index, pattern in enumerate(group):
        if _matches_merge_pattern(feature_key, pattern):
            return pattern_index, _merge_match_text(feature_key)
    return len(group), _merge_match_text(feature_key)


def _bracket_base_and_value(name: str) -> tuple[str, str] | None:
    text = name.replace("\xa0", " ").strip()
    if not text.endswith("]") or "[" not in text:
        return None
    base, _, bracket_value = text.rpartition("[")
    base = base.strip()
    bracket_value = bracket_value[:-1].strip()
    if not base or not bracket_value:
        return None
    return base, bracket_value


def _display_feature_name(names: Sequence[str]) -> str:
    unique_names = list(dict.fromkeys(normalize_display_text(name).replace("\xa0", " ") for name in names))
    if len(unique_names) == 1:
        return unique_names[0]

    bracket_parts = [_bracket_base_and_value(name) for name in unique_names]
    if all(part is not None for part in bracket_parts):
        bases = [part[0] for part in bracket_parts if part is not None]
        if len(set(bases)) == 1:
            values = [part[1] for part in bracket_parts if part is not None]
            return f"{bases[0]} [{' | '.join(values)}]"

    return " | ".join(unique_names)


def _display_feature_key(feature_keys: Sequence[str]) -> str:
    unique_keys = list(dict.fromkeys(normalize_display_text(key) for key in feature_keys))
    if len(unique_keys) == 1:
        return unique_keys[0]

    split_keys = [_split_feature_key(key) for key in unique_keys]
    kinds = [kind for kind, _ in split_keys]
    if len(set(kinds)) == 1:
        return f"{kinds[0]}:{_display_feature_name([name for _, name in split_keys])}"
    return " | ".join(unique_keys)


def _weighted_feature_estimate(
    rows: Sequence[Mapping[str, Any]],
    value_column: str,
    weight_column: str,
) -> float | None:
    weighted_sum = 0.0
    weight_sum = 0
    for row in rows:
        value = row.get(value_column)
        weight = int(row.get(weight_column, 0) or 0)
        if value is None or weight <= 0:
            continue
        weighted_sum += float(value) * weight
        weight_sum += weight
    if weight_sum <= 0:
        return None
    return weighted_sum / weight_sum


def _sum_feature_estimate(
    rows: Sequence[Mapping[str, Any]],
    value_column: str,
) -> float | None:
    values = [row.get(value_column) for row in rows if row.get(value_column) is not None]
    if not values:
        return None
    return sum(float(value) for value in values)


def _merge_unscoped_feature_rows(
    rows: Sequence[Mapping[str, Any]],
    feature_key: str,
) -> dict[str, Any]:
    occurrence_count = sum(int(row.get("occurrence_count", 0) or 0) for row in rows)
    fit_count = sum(int(row.get("fit_occurrence_count", 0) or 0) for row in rows)
    unique_count = sum(int(row.get("unique_isc_occurrence_count", 0) or 0) for row in rows)
    same_unit_delta_sample_count = sum(
        int(row.get("same_unit_delta_sample_count", 0) or 0)
        for row in rows
    )
    same_unit_delta_estimated_points = (
        sum(
            float(row.get("same_unit_delta_estimated_points", 0.0) or 0.0)
            * int(row.get("same_unit_delta_sample_count", 0) or 0)
            for row in rows
        )
        / same_unit_delta_sample_count
        if same_unit_delta_sample_count
        else None
    )
    return {
        "feature_key": feature_key,
        "feature_kind": _split_feature_key(feature_key)[0],
        "feature_name": _split_feature_key(feature_key)[1],
        "occurrence_count": occurrence_count,
        "fit_occurrence_count": fit_count,
        "unique_isc_occurrence_count": unique_count,
        "occurrence_validation": _occurrence_validation_status(fit_count, unique_count),
        "estimated_points_average": _weighted_feature_estimate(
            rows,
            "estimated_points_average",
            "average_cost_unit_occurrence_count",
        ),
        "estimated_points_low_cost_units": _weighted_feature_estimate(
            rows,
            "estimated_points_low_cost_units",
            "low_cost_unit_occurrence_count",
        ),
        "estimated_points_medium_cost_units": _weighted_feature_estimate(
            rows,
            "estimated_points_medium_cost_units",
            "medium_cost_unit_occurrence_count",
        ),
        "estimated_points_high_cost_units": _weighted_feature_estimate(
            rows,
            "estimated_points_high_cost_units",
            "high_cost_unit_occurrence_count",
        ),
        "point_coefficient": _weighted_feature_estimate(
            rows,
            "point_coefficient",
            "average_cost_unit_occurrence_count",
        ),
        "same_unit_delta_estimated_points": same_unit_delta_estimated_points,
        "same_unit_delta_sample_count": same_unit_delta_sample_count,
        "confidence": _sample_confidence(max(occurrence_count, same_unit_delta_sample_count)),
    }


def _exact_weapon_component_feature_keys(weapon_name: str) -> list[str]:
    row = {"weapon_names_json": compact_json([weapon_name])}
    return [
        _unscoped_feature_key(feature_key)
        for feature_key in _weapon_cost_features(row)
        if _unscoped_feature_kind(feature_key) in WEAPON_OUTPUT_COMPONENT_FEATURE_KINDS
    ]


def _weapon_feature_estimates_for_output(
    rows_by_feature_key: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    output_rows_by_key: dict[str, list[dict[str, Any]]] = {}
    exact_feature_keys = sorted(
        feature_key
        for feature_key in rows_by_feature_key
        if _split_feature_key(feature_key)[0] == "exact_weapon"
    )
    for feature_key in exact_feature_keys:
        _, weapon_name = _split_feature_key(feature_key)
        component_rows = [
            rows_by_feature_key[component_key]
            for component_key in _exact_weapon_component_feature_keys(weapon_name)
            if component_key in rows_by_feature_key
        ]
        exact_row = dict(rows_by_feature_key[feature_key])
        exact_row["estimated_points_average"] = _sum_feature_estimate(
            component_rows,
            "estimated_points_average",
        )
        exact_row["estimated_points_low_cost_units"] = _sum_feature_estimate(
            component_rows,
            "estimated_points_low_cost_units",
        )
        exact_row["estimated_points_medium_cost_units"] = _sum_feature_estimate(
            component_rows,
            "estimated_points_medium_cost_units",
        )
        exact_row["estimated_points_high_cost_units"] = _sum_feature_estimate(
            component_rows,
            "estimated_points_high_cost_units",
        )
        exact_row["same_unit_delta_estimated_points"] = _sum_feature_estimate(
            component_rows,
            "same_unit_delta_estimated_points",
        )
        exact_row["same_unit_delta_sample_count"] = sum(
            int(row.get("same_unit_delta_sample_count", 0) or 0)
            for row in component_rows
        )
        exact_row["confidence"] = _sample_confidence(
            max(
                int(exact_row.get("occurrence_count", 0) or 0),
                int(exact_row["same_unit_delta_sample_count"] or 0),
            )
        )
        public_weapon_name = _canonical_public_exact_weapon_name(weapon_name)
        public_feature_key = _feature_key("exact_weapon", public_weapon_name)
        exact_row["feature_key"] = public_feature_key
        exact_row["feature_kind"] = "exact_weapon"
        exact_row["feature_name"] = public_weapon_name
        occurrence_count = int(exact_row.get("occurrence_count", 0) or 0)
        exact_row["average_cost_unit_occurrence_count"] = occurrence_count
        if exact_row.get("estimated_points_low_cost_units") is not None:
            exact_row["low_cost_unit_occurrence_count"] = occurrence_count
        if exact_row.get("estimated_points_medium_cost_units") is not None:
            exact_row["medium_cost_unit_occurrence_count"] = occurrence_count
        if exact_row.get("estimated_points_high_cost_units") is not None:
            exact_row["high_cost_unit_occurrence_count"] = occurrence_count
        output_rows_by_key.setdefault(public_feature_key, []).append(exact_row)
    return [
        _merge_unscoped_feature_rows(rows, feature_key)
        for feature_key, rows in output_rows_by_key.items()
    ]


def _attribute_level_component_keys(column: str) -> tuple[str, ...]:
    keys = [f"attribute:{ATTRIBUTE_FEATURE_NAMES[column]}"]
    keys.extend(f"attribute:{column}_above_{threshold}" for threshold in ATTRIBUTE_TIER_THRESHOLDS.get(column, ()))
    return tuple(dict.fromkeys(keys))


def _attribute_level_component_value(column: str, level: int, feature_key: str) -> float:
    _, feature_name = _split_feature_key(feature_key)
    if feature_name == ATTRIBUTE_FEATURE_NAMES[column]:
        baseline = ATTRIBUTE_BASELINES.get(column, DEFAULT_ATTRIBUTE_BASELINE)
        return max(float(level) - float(baseline), 0.0)
    match = re.fullmatch(rf"{re.escape(column)}_above_(\d+)", feature_name)
    if not match:
        return 0.0
    return max(float(level) - float(match.group(1)), 0.0)


def _is_attribute_estimate_component_key(feature_key: str) -> bool:
    kind, name = _split_feature_key(feature_key)
    if kind == "attribute_raw":
        return True
    if kind != "attribute":
        return False
    for column in ATTRIBUTE_LEVEL_OUTPUT_LABELS:
        if name == ATTRIBUTE_FEATURE_NAMES[column] or re.fullmatch(rf"{re.escape(column)}_above_\d+", name):
            return True
    return False


def _is_mimetism_estimate_component_key(feature_key: str) -> bool:
    return feature_key in {
        component_key
        for components in MIMETISM_LEVEL_OUTPUT_COMPONENTS.values()
        for component_key, _ in components
    }


def _minimum_component_count(
    components: Sequence[tuple[Mapping[str, Any], float]],
    column: str,
) -> int:
    counts = [int(row.get(column, 0) or 0) for row, _ in components]
    return min(counts) if counts else 0


def _component_total(
    components: Sequence[tuple[Mapping[str, Any], float]],
    column: str,
) -> float | None:
    total = 0.0
    found = False
    for row, multiplier in components:
        value = row.get(column)
        if value is None or _is_missing(value):
            continue
        total += float(value) * multiplier
        found = True
    return total if found else None


def _mimetism_level_feature_estimates_for_output(
    rows_by_feature_key: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    output_rows: list[dict[str, Any]] = []
    for feature_key, component_specs in MIMETISM_LEVEL_OUTPUT_COMPONENTS.items():
        components = [
            (row, multiplier)
            for component_key, multiplier in component_specs
            if (row := rows_by_feature_key.get(component_key)) is not None
        ]
        if not components:
            continue
        kind, name = _split_feature_key(feature_key)
        occurrence_count = _minimum_component_count(components, "occurrence_count")
        fit_count = _minimum_component_count(components, "fit_occurrence_count")
        unique_count = _minimum_component_count(components, "unique_isc_occurrence_count")
        same_unit_count = _minimum_component_count(components, "same_unit_delta_sample_count")
        point_total = _component_total(components, "point_coefficient")
        same_unit_total = _component_total(
            components,
            "same_unit_delta_estimated_points",
        )
        total_estimate = point_total
        if same_unit_total is not None and (total_estimate is None or same_unit_total > total_estimate):
            total_estimate = same_unit_total
        output_rows.append(
            {
                "feature_key": feature_key,
                "feature_kind": kind,
                "feature_name": name,
                "occurrence_count": occurrence_count,
                "fit_occurrence_count": fit_count,
                "unique_isc_occurrence_count": unique_count,
                "occurrence_validation": _occurrence_validation_status(fit_count, unique_count),
                "estimated_points_average": total_estimate,
                "estimated_points_low_cost_units": None,
                "estimated_points_medium_cost_units": None,
                "estimated_points_high_cost_units": None,
                "same_unit_delta_estimated_points": same_unit_total,
                "same_unit_delta_sample_count": same_unit_count,
                "confidence": _sample_confidence(max(occurrence_count, same_unit_count)),
            }
        )
    return output_rows


def _is_zero_public_estimate(value: Any) -> bool:
    number = _to_float(value)
    return number is not None and abs(number) <= 1e-9


def _should_emit_public_feature_row(row: Mapping[str, Any]) -> bool:
    kind, _ = _split_feature_key(str(row.get("feature_key") or ""))
    if kind in {"derived", "equipment_role", "hacking_package"} and _is_zero_public_estimate(
        row.get("estimated_points_average")
    ):
        return False
    return True


def _attribute_level_feature_estimates_for_output(
    rows_by_feature_key: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    output_rows: list[dict[str, Any]] = []
    for column, levels in ATTRIBUTE_LEVEL_OUTPUT_LEVELS.items():
        label = ATTRIBUTE_LEVEL_OUTPUT_LABELS[column]
        component_keys = _attribute_level_component_keys(column)
        for level in levels:
            components = [
                (row, multiplier)
                for key in component_keys
                if (row := rows_by_feature_key.get(key)) is not None
                if (multiplier := _attribute_level_component_value(column, level, key)) > 0
            ]
            if not components:
                continue
            feature_name = f"{label}{level}"
            occurrence_count = _minimum_component_count(components, "occurrence_count")
            fit_count = _minimum_component_count(components, "fit_occurrence_count")
            unique_count = _minimum_component_count(components, "unique_isc_occurrence_count")
            same_unit_count = _minimum_component_count(components, "same_unit_delta_sample_count")
            output_rows.append(
                {
                    "feature_key": f"attribute:{feature_name}",
                    "feature_kind": "attribute",
                    "feature_name": feature_name,
                    "occurrence_count": occurrence_count,
                    "fit_occurrence_count": fit_count,
                    "unique_isc_occurrence_count": unique_count,
                    "occurrence_validation": _occurrence_validation_status(fit_count, unique_count),
                    "estimated_points_average": _component_total(components, "point_coefficient"),
                    "estimated_points_low_cost_units": _component_total(
                        components,
                        "estimated_points_low_cost_units",
                    ),
                    "estimated_points_medium_cost_units": _component_total(
                        components,
                        "estimated_points_medium_cost_units",
                    ),
                    "estimated_points_high_cost_units": _component_total(
                        components,
                        "estimated_points_high_cost_units",
                    ),
                    "same_unit_delta_estimated_points": _component_total(
                        components,
                        "same_unit_delta_estimated_points",
                    ),
                    "same_unit_delta_sample_count": same_unit_count,
                    "confidence": _sample_confidence(max(occurrence_count, same_unit_count)),
                }
            )
    return output_rows


def _merge_feature_estimates_for_output(
    feature_estimates: Sequence[Mapping[str, Any]],
    *,
    feature_merge_groups: Sequence[Sequence[str]] | None = None,
) -> list[dict[str, Any]]:
    merge_groups = tuple(
        tuple(group)
        for group in (
            feature_merge_groups
            if feature_merge_groups is not None
            else DEFAULT_COST_FEATURE_MERGE_GROUPS
        )
    )
    merge_groups = (*merge_groups, *PUBLIC_OUTPUT_FEATURE_MERGE_GROUPS)
    buckets: dict[tuple[str, int | str], list[dict[str, Any]]] = {}
    bucket_group_patterns: dict[tuple[str, int | str], Sequence[str]] = {}
    rows_by_unscoped_key: dict[str, list[dict[str, Any]]] = {}

    for row in feature_estimates:
        unscoped_key = _canonical_public_feature_key(_unscoped_feature_key(str(row.get("feature_key") or "")))
        if unscoped_key in OUTPUT_EXCLUDED_FEATURE_KEYS:
            continue
        rows_by_unscoped_key.setdefault(unscoped_key, []).append({**dict(row), "feature_key": unscoped_key})
        if _is_attribute_estimate_component_key(unscoped_key):
            continue
        if _is_mimetism_estimate_component_key(unscoped_key):
            continue
        if _split_feature_key(unscoped_key)[0] in WEAPON_OUTPUT_HIDDEN_FEATURE_KINDS:
            continue

        group_index = _merge_group_index(unscoped_key, merge_groups)
        if group_index is None:
            bucket_key: tuple[str, int | str] = ("feature", unscoped_key)
            bucket_group_patterns[bucket_key] = (unscoped_key,)
        else:
            bucket_key = ("group", group_index)
            bucket_group_patterns[bucket_key] = merge_groups[group_index]
        buckets.setdefault(bucket_key, []).append({**dict(row), "feature_key": unscoped_key})

    merged: list[dict[str, Any]] = []
    merged_by_unscoped_key = {
        feature_key: _merge_unscoped_feature_rows(rows, feature_key)
        for feature_key, rows in rows_by_unscoped_key.items()
    }
    merged.extend(_weapon_feature_estimates_for_output(merged_by_unscoped_key))
    merged.extend(_attribute_level_feature_estimates_for_output(merged_by_unscoped_key))
    merged.extend(_mimetism_level_feature_estimates_for_output(merged_by_unscoped_key))
    for bucket_key, rows in buckets.items():
        patterns = bucket_group_patterns[bucket_key]
        feature_keys = [
            str(row["feature_key"])
            for row in sorted(
                rows,
                key=lambda row: _merge_group_sort_key(str(row["feature_key"]), patterns),
            )
        ]
        display_key = _display_feature_key(feature_keys)
        kind, name = _split_feature_key(display_key)
        merged_row = _merge_unscoped_feature_rows(rows, display_key)
        merged.append(
            {
                "feature_key": display_key,
                "feature_kind": kind,
                "feature_name": name,
                "occurrence_count": merged_row["occurrence_count"],
                "fit_occurrence_count": merged_row["fit_occurrence_count"],
                "unique_isc_occurrence_count": merged_row["unique_isc_occurrence_count"],
                "occurrence_validation": merged_row["occurrence_validation"],
                "estimated_points_average": merged_row["estimated_points_average"],
                "estimated_points_low_cost_units": merged_row["estimated_points_low_cost_units"],
                "estimated_points_medium_cost_units": merged_row["estimated_points_medium_cost_units"],
                "estimated_points_high_cost_units": merged_row["estimated_points_high_cost_units"],
                "same_unit_delta_estimated_points": merged_row["same_unit_delta_estimated_points"],
                "same_unit_delta_sample_count": merged_row["same_unit_delta_sample_count"],
                "confidence": merged_row["confidence"],
            }
        )
    return [row for row in merged if _should_emit_public_feature_row(row)]


def _is_exact_baseline_weapon(name: str) -> bool:
    return _normalize_text(name) in BASELINE_WEAPON_NAMES


def _matching_alias(name: str, aliases: Sequence[tuple[str, Sequence[str]]]) -> str | None:
    values = [name]
    for canonical, phrases in aliases:
        if _contains_phrase(values, canonical) or any(_contains_phrase(values, phrase) for phrase in phrases):
            return canonical
    return None


def _canonical_generic_name(name: str) -> str:
    normalized = _normalize_text(name)
    if "sepsitor plus" in normalized:
        return "Sepsitor"
    if "ap red fury" in normalized or "multi red fury" in normalized:
        return "Red Fury"
    if "multi spitfire" in normalized:
        return "AP Spitfire"
    return name.strip()


def _equipment_name_from_weapon_feature(name: str) -> str | None:
    return WEAPON_AS_EQUIPMENT_FEATURES.get(_normalize_text(name))


def _equipment_name_from_skill_feature(name: str) -> str | None:
    normalized = _normalize_text(name)
    for prefix, canonical in SKILL_AS_EQUIPMENT_FEATURE_PREFIXES:
        if normalized.startswith(prefix):
            if canonical == "Bangbomb":
                match = re.search(r"\[[^\]]+]", str(name or ""))
                return f"{canonical} {match.group(0)}" if match else canonical
            return canonical
    return None


def _strip_display_modifiers(name: str) -> str:
    text = str(name or "")
    while "[" in text and "]" in text and text.index("[") < text.index("]"):
        start = text.index("[")
        end = text.index("]", start)
        text = f"{text[:start]} {text[end + 1:]}"
    return " ".join(text.split())


def _strip_ammo_terms(name: str) -> str:
    text = f" {_strip_display_modifiers(name)} "
    replacements = (
        "Plasma ",
        "Breaker ",
        "Shock ",
        "Viral ",
        "Stun ",
        "PARA ",
        "MULTI ",
        "AP ",
        "DA ",
        "EXP ",
        "T2 ",
        "K1 ",
        "E/M ",
    )
    for replacement in replacements:
        text = text.replace(f" {replacement}", " ")
    return " ".join(text.split())


def _is_ammo_ignored_weapon(name: str) -> bool:
    normalized = _normalize_text(name)
    ignored_terms = (
        "cc weapon",
        "pistol",
        "knife",
        "chest mine",
        "mine",
        "d charges",
        "d charge",
    )
    return any(term in normalized for term in ignored_terms)


def _ammo_feature_for_weapon(name: str) -> str | None:
    if _is_ammo_ignored_weapon(name):
        return None
    text = f" {str(name or '').casefold().replace('-', ' ')} "
    normalized = _normalize_text(name)
    if "viral" in normalized:
        return "Viral"
    if "multi" in normalized:
        return "MULTI"

    ammo: list[str] = []
    if " e/m " in text or " e m " in f" {normalized} ":
        ammo.append("E/M")
    for label in ("AP", "Shock", "T2", "DA", "EXP", "PARA", "Stun"):
        if f" {label.casefold()} " in text or label.casefold() in normalized.split():
            ammo.append(label)
    if not ammo:
        return None
    preferred = [label for label in AMMO_FEATURE_NAMES if label in ammo]
    return "+".join(preferred)


def _safe_feature_name(name: Any) -> str:
    return " ".join(str(name or "").replace("\xa0", " ").split())


def _contains_any_normalized(name: Any, phrases: Sequence[str]) -> bool:
    normalized = f" {_normalize_text(name)} "
    return any(f" {_normalize_text(phrase)} " in normalized or _normalize_text(phrase) in normalized for phrase in phrases)


def _weapon_family_features(weapon_name: str) -> dict[str, float]:
    features: dict[str, float] = {}
    for family, phrases in WEAPON_FAMILY_RULES:
        if _contains_any_normalized(weapon_name, phrases):
            features[_scoped_feature_key("loadout", "weapon_family", family)] = 1.0
    return features


def _weapon_role_features(weapon_name: str) -> dict[str, float]:
    features: dict[str, float] = {}
    normalized = f" {_normalize_text(weapon_name)} "
    for role, phrases in WEAPON_ROLE_RULES:
        if any(_normalize_text(phrase) in normalized for phrase in phrases):
            features[_scoped_feature_key("loadout", "weapon_role", role)] = 1.0
    ammo = _ammo_feature_for_weapon(weapon_name)
    if ammo is not None:
        for ammo_part in ammo.split("+"):
            features[_scoped_feature_key("loadout", "weapon_trait", f"{ammo_part.lower()}_trait")] = 1.0
    if "template" in normalized or "circular" in normalized or "teardrop" in normalized:
        features[_scoped_feature_key("loadout", "weapon_role", "blast_or_template_pressure")] = 1.0
    return features


def _equipment_role_features(equipment_name: str) -> dict[str, float]:
    features: dict[str, float] = {}
    for role, phrases in EQUIPMENT_ROLE_RULES:
        if _contains_any_normalized(equipment_name, phrases):
            features[_scoped_feature_key("loadout", "equipment_role", role)] = 1.0
    return features


def _skill_level_value(skill_name: str) -> int | None:
    normalized = _normalize_text(skill_name)
    level_match = re.search(r"\b(?:l|level)\s*(\d+)\b", normalized)
    if level_match:
        return int(level_match.group(1))
    mod_match = re.search(r"\[\s*[-+]?(\d+)", str(skill_name or ""))
    if mod_match and any(term in normalized for term in ("mimetism", "forward deployment", "immunity")):
        return int(mod_match.group(1))
    if "total immunity" in normalized:
        return 2
    return None


def _level_skill_base(skill_name: str) -> str | None:
    normalized = _normalize_text(skill_name)
    for base in LEVEL_SKILL_NAMES:
        if base in normalized:
            return base.replace(" ", "_")
    return None


def _skill_level_features(skill_name: str) -> dict[str, float]:
    base = _level_skill_base(skill_name)
    level = _skill_level_value(skill_name)
    if base is None or level is None:
        return {}
    if base == "mimetism":
        capped_level = 6 if level >= 6 else 3
    else:
        capped_level = min(level, 8)
    features = {
        _scoped_feature_key("loadout", "skill_level", base): float(capped_level),
    }
    if base == "mimetism":
        features[_scoped_feature_key("loadout", "skill_level_flag", f"mimetism_{capped_level}")] = 1.0
        return features
    for threshold in range(1, capped_level + 1):
        features[_scoped_feature_key("loadout", "skill_level_flag", f"{base}_l{threshold}_or_better")] = 1.0
    return features


def _skill_role_features(skill_name: str) -> dict[str, float]:
    normalized = _normalize_text(skill_name)
    features: dict[str, float] = {}
    if any(term in normalized for term in ("camouflage", "impersonation", "holoecho", "decoy")):
        features[_scoped_feature_key("loadout", "skill_role", "marker_state")] = 1.0
    if any(
        term in normalized
        for term in ("hidden deployment", "infiltration", "forward deployment", "combat jump", "parachutist")
    ):
        features[_scoped_feature_key("loadout", "skill_role", "deployment_skill")] = 1.0
    if any(term in normalized for term in ("tactical awareness", "nco", "lieutenant", "strategos", "counterintelligence")):
        features[_scoped_feature_key("loadout", "skill_role", "order_generation_or_use")] = 1.0
    if any(
        term in normalized
        for term in ("hacker", "forward observer", "specialist operative", "paramedic", "engineer", "doctor")
    ):
        features[_scoped_feature_key("loadout", "skill_role", "specialist_tool")] = 1.0
    if any(term in normalized for term in ("martial arts", "berserk", "natural born warrior", "protheion")):
        features[_scoped_feature_key("loadout", "skill_role", "melee_package")] = 1.0
    if any(
        term in normalized
        for term in (
            "mimetism",
            "camouflage",
            "holomask",
            "surprise attack",
            "no wound incapacitation",
            "total immunity",
        )
    ):
        features[_scoped_feature_key("loadout", "skill_role", "defensive_modifier")] = 1.0
    return features


def _weapon_cost_features(row: Mapping[str, Any]) -> dict[str, float]:
    features: dict[str, float] = {}
    for weapon_name in _json_names(row.get("weapon_names_json")):
        if equipment_name := _equipment_name_from_weapon_feature(weapon_name):
            features[_scoped_feature_key("loadout", "equipment", equipment_name)] = 1.0
        exact_weapon_name = _safe_feature_name(weapon_name)
        base_weapon_name = _strip_ammo_terms(weapon_name)
        ammo = _ammo_feature_for_weapon(weapon_name)
        if ammo is not None:
            features[_scoped_feature_key("loadout", "ammo", ammo)] = 1.0
        features.update(_weapon_family_features(weapon_name))
        features.update(_weapon_role_features(weapon_name))
        if equipment_name is not None:
            continue
        if _is_exact_baseline_weapon(base_weapon_name):
            continue
        if exact_weapon_name:
            features[_scoped_feature_key("loadout", "exact_weapon", exact_weapon_name)] = 1.0
        primary = _matching_alias(base_weapon_name, PRIMARY_WEAPON_ALIASES)
        if primary is not None:
            features[_scoped_feature_key("loadout", "primary_weapon", primary)] = 1.0
            continue
        secondary = _matching_alias(base_weapon_name, SECONDARY_WEAPON_ALIASES)
        if secondary is not None:
            features[_scoped_feature_key("loadout", "secondary_weapon", secondary)] = 1.0
            continue
        canonical = _canonical_generic_name(base_weapon_name)
        if canonical:
            features[_scoped_feature_key("loadout", "weapon", canonical)] = 1.0
    return features


def _skill_cost_features(row: Mapping[str, Any]) -> dict[str, float]:
    features: dict[str, float] = {}
    for raw_skill_name in _json_names(row.get("skill_names_json")):
        skill_name = _normalize_cost_skill_name(raw_skill_name)
        if equipment_name := _equipment_name_from_skill_feature(skill_name):
            features[_scoped_feature_key("loadout", "equipment", equipment_name)] = 1.0
            continue
        normalized = _normalize_text(skill_name)
        if normalized in LOADOUT_SKILL_EXCLUDE_NAMES:
            continue
        canonical = _canonical_generic_name(skill_name)
        if canonical:
            features[_scoped_feature_key("loadout", "skill", canonical)] = 1.0
        features.update(_skill_level_features(skill_name))
        features.update(_skill_role_features(skill_name))
    return features


def _equipment_cost_features(row: Mapping[str, Any]) -> dict[str, float]:
    features: dict[str, float] = {}
    for equipment_name in _json_names(row.get("equipment_names_json")):
        canonical = _canonical_generic_name(equipment_name)
        normalized = _normalize_text(canonical)
        if "killer hacking device" in normalized:
            canonical = "Killer Hacking Device"
        elif "evo hacking device" in normalized:
            canonical = "EVO Hacking Device"
        elif "hacking device plus" in normalized:
            canonical = "Hacking Device Plus"
        elif normalized == "hacking device" or normalized.startswith("hacking device "):
            canonical = "Hacking Device"
        elif normalized.startswith("gizmokit"):
            canonical = "GizmoKit"
        elif normalized.startswith("medikit"):
            canonical = "MediKit"
        if canonical:
            features[_scoped_feature_key("loadout", "equipment", canonical)] = 1.0
        features.update(_equipment_role_features(equipment_name))
    return features


def _normalize_cost_skill_name(skill_name: str) -> str:
    text = str(skill_name or "").strip()
    if not text:
        return text
    normalized = _normalize_text(text)
    if "super jump" not in normalized and "super-jump" not in normalized:
        return text
    match = re.fullmatch(r"(.+?)\s*\[(.+)]", text)
    if not match:
        return text
    extra = match.group(2).strip()
    if re.search(r"[A-Za-z]", extra) and not re.search(r"\b(?:cm|in|inch|inches)\b", extra, flags=re.IGNORECASE):
        return text
    normalized_extra = normalize_movement_extra(extra, force=True)
    if re.search(r"\bin\b", normalized_extra, flags=re.IGNORECASE) and not normalized_extra.startswith(("+", "-")):
        normalized_extra = f"+{normalized_extra}"
    return f"{match.group(1).strip()} [{normalized_extra}]"


def _loadout_interaction_feature(name: str) -> str:
    return _scoped_feature_key("loadout", "interaction", name)


def _loadout_profile_role_feature(name: str) -> str:
    return _scoped_feature_key("loadout", "profile_role", name)


def _loadout_package_feature(name: str) -> str:
    return _scoped_feature_key("loadout", "package", name)


def _has_hacking_device_equipment(row: Mapping[str, Any]) -> bool:
    return _contains_phrase(_json_names(row.get("equipment_names_json")), "hacking device")


def _has_visibility_equipment(row: Mapping[str, Any]) -> bool:
    equipment_names = _json_names(row.get("equipment_names_json"))
    return any(_contains_phrase(equipment_names, phrase) for phrase in ("multispectral visor", "msv", "visor"))


def _has_marker_state_feature(features: Mapping[str, float]) -> bool:
    return _has_feature(features, "loadout:skill_role:marker_state")


def _has_deployment_feature(features: Mapping[str, float]) -> bool:
    return _has_feature(features, "loadout:skill_role:deployment_skill")


def _has_mimetism_feature(features: Mapping[str, float]) -> bool:
    return bool(features.get("loadout:skill_level:mimetism"))


def _has_nwi_or_extra_wound(row: Mapping[str, Any]) -> bool:
    return (_to_float(row.get("w")) or 1.0) > 1 or _has_trait(row, "No Wound Incapacitation")


def _has_high_mobility(row: Mapping[str, Any]) -> bool:
    move_first = _to_float(row.get("move_first")) or 0.0
    move_second = _to_float(row.get("move_second")) or 0.0
    return move_first + move_second >= 10 or _has_trait(row, "Super-Jump", "Climbing Plus", "Motorcycle")


def _has_fireteam_type(row: Mapping[str, Any], fireteam_type: str) -> bool:
    wanted = _normalize_text(fireteam_type)
    for entry in _json_list(row.get("fireteams_json")):
        if not isinstance(entry, Mapping):
            continue
        for value in entry.get("fireteam_types") or ():
            if _normalize_text(value) == wanted:
                return True
        if _normalize_text(entry.get("fireteam_name")) == wanted:
            return True
    return False


def _fireteam_entries(row: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return [entry for entry in _json_list(row.get("fireteams_json")) if isinstance(entry, Mapping)]


def _fireteam_entry_counts_as_names(entry: Mapping[str, Any]) -> list[str]:
    names = _json_names(entry.get("counts_as_json"))
    if names:
        return names
    raw_counts_as = entry.get("counts_as")
    if isinstance(raw_counts_as, str) and raw_counts_as.strip():
        return [raw_counts_as.strip()]
    if isinstance(raw_counts_as, Sequence) and not isinstance(raw_counts_as, str):
        return [str(value).strip() for value in raw_counts_as if str(value).strip()]
    return []


def _has_feature(features: Mapping[str, float], key: str) -> bool:
    return bool(features.get(key))


def _add_bs_weapon_interactions(row: Mapping[str, Any], features: dict[str, float]) -> None:
    bs = _to_float(row.get("bs"))
    if bs is None:
        return
    active = _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
    long_range = _has_feature(features, "loadout:weapon_role:long_range_active_weapon")
    premium_long = _has_feature(features, "loadout:weapon_role:premium_long_range_weapon")
    visibility = _has_visibility_equipment(row)
    if active and bs > 11:
        features[_loadout_interaction_feature("bs_above_11_active_turn_burst_weapon")] = bs - 11
    if long_range and bs > 11:
        features[_loadout_interaction_feature("bs_above_11_long_range_active_weapon")] = bs - 11
    if premium_long and bs > 12:
        features[_loadout_interaction_feature("bs_above_12_premium_long_range_weapon")] = bs - 12
    if visibility and (long_range or premium_long) and bs > 12:
        features[_loadout_interaction_feature("bs_above_12_visibility_long_range_weapon")] = bs - 12


def _add_wip_specialist_interactions(row: Mapping[str, Any], features: dict[str, float]) -> None:
    wip = _to_float(row.get("wip"))
    if wip is None or wip <= 13:
        return
    equipment_names = _json_names(row.get("equipment_names_json"))
    hacking_device = _contains_phrase(equipment_names, "hacking device")
    killer_hacking = _contains_phrase(equipment_names, "killer hacking device")
    specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    if hacking_device:
        features[_loadout_interaction_feature("wip_above_13_hacking_device")] = wip - 13
    if killer_hacking:
        features[_loadout_interaction_feature("wip_above_13_killer_hacking_device")] = wip - 13
    if specialist:
        features[_loadout_interaction_feature("wip_above_13_specialist")] = wip - 13


def _add_profile_role_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    unit_type = _normalize_text(row.get("type"))
    bs = _to_float(row.get("bs")) or 0.0
    cc = _to_float(row.get("cc")) or 0.0
    active = _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
    premium_long = _has_feature(features, "loadout:weapon_role:premium_long_range_weapon")
    deployment = _has_feature(features, "loadout:skill_role:deployment_skill")
    marker = _has_feature(features, "loadout:skill_role:marker_state")
    hacking = _has_hacking_device_equipment(row)
    specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    melee = _has_feature(features, "loadout:skill_role:melee_package")
    order = _has_feature(features, "loadout:skill_role:order_generation_or_use")
    template = _has_feature(features, "loadout:weapon_role:direct_template_weapon")
    if active and bs >= 12:
        features[_loadout_profile_role_feature("active_gunfighter")] = 1.0
    if premium_long:
        features[_loadout_profile_role_feature("aro_piece")] = 1.0
    if deployment or marker:
        features[_loadout_profile_role_feature("skirmisher")] = 1.0
    if specialist and not hacking:
        features[_loadout_profile_role_feature("non_hacker_specialist")] = 1.0
    if melee and cc >= 20:
        features[_loadout_profile_role_feature("melee_threat")] = 1.0
    if order:
        features[_loadout_profile_role_feature("order_piece")] = 1.0
    if unit_type == "wb" or (_to_bool(row.get("is_irregular")) and _to_bool(row.get("is_impetuous")) and template):
        features[_loadout_profile_role_feature("warband_trader")] = 1.0


def _add_swc_weapon_taxonomy_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    weapon_text = [_normalize_text(weapon_name) for weapon_name in _json_names(row.get("weapon_names_json"))]
    buckets = (
        ("premium_1_5_anchor", SWC_POINT_TAXONOMY_PREMIUM_15_WEAPONS),
        ("contextual_1_5_or_1_anchor", SWC_POINT_TAXONOMY_CONTEXT_15_WEAPONS),
        ("mid_1_anchor", SWC_POINT_TAXONOMY_MID_1_WEAPONS),
        ("low_0_5_or_conditional", SWC_POINT_TAXONOMY_LOW_05_WEAPONS),
        ("not_automatic_swc_charge", SWC_POINT_TAXONOMY_NOT_AUTO_SWC_WEAPONS),
    )
    for bucket_name, terms in buckets:
        if any(any(term in weapon for term in terms) for weapon in weapon_text):
            features[_scoped_feature_key("loadout", "swc_weapon_class", bucket_name)] = 1.0


def _add_template_context_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    direct_template = bool(features.get("loadout:weapon_role:direct_template_weapon"))
    impact_template = bool(features.get("loadout:weapon_role:impact_template_weapon"))
    if not direct_template and not impact_template:
        return

    points = _to_float(row.get("points")) or 0.0
    active_gunfighter = bool(features.get("loadout:profile_role:active_gunfighter"))
    warband_trader = bool(features.get("loadout:profile_role:warband_trader"))
    deployment = bool(features.get("loadout:skill_role:deployment_skill"))
    template_kind = "direct" if direct_template else "impact"

    if points and points <= 15:
        features[_scoped_feature_key("loadout", "template_context", f"{template_kind}_cheap_trader")] = 1.0
    if points >= 30 or active_gunfighter:
        features[_scoped_feature_key("loadout", "template_context", f"{template_kind}_premium_platform")] = 1.0
    if warband_trader:
        features[_scoped_feature_key("loadout", "template_context", f"{template_kind}_warband_trader")] = 1.0
    if deployment:
        features[_scoped_feature_key("loadout", "template_context", f"{template_kind}_deployment")] = 1.0


def _add_peripheral_quality_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    peripherals = [item for item in _json_list(row.get("peripherals_json")) if isinstance(item, Mapping)]
    if not peripherals:
        return
    controller_specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    controller_hacker = _has_hacking_device_equipment(row)
    for peripheral in peripherals:
        weapon_names = _names_from_summary_items(peripheral.get("weapon_names") or peripheral.get("weapons"))
        equipment_names = _names_from_summary_items(peripheral.get("equipment"))
        skill_names = _names_from_summary_items(peripheral.get("skills"))
        values = [*weapon_names, *equipment_names, *skill_names]
        if any(_contains_phrase(values, phrase) for phrase in ("heavy flamethrower", "chain rifle", "nanopulser", "pulzar")):
            features[_loadout_package_feature("peripheral_template_weapon")] = 1.0
        if any(_contains_phrase(values, phrase) for phrase in ("repeater", "pitcher")):
            features[_loadout_package_feature("peripheral_repeater")] = 1.0
        if any(
            _contains_phrase(values, phrase)
            for phrase in ("heavy machine gun", "feuerbach", "rocket launcher", "missile launcher")
        ):
            features[_loadout_package_feature("peripheral_heavy_weapon")] = 1.0
    if controller_specialist:
        features[_loadout_interaction_feature("controller_specialist_with_peripheral")] = 1.0
    if controller_hacker:
        features[_loadout_interaction_feature("controller_hacker_with_peripheral")] = 1.0


def _add_peripheral_value_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    peripherals = [item for item in _json_list(row.get("peripherals_json")) if isinstance(item, Mapping)]
    if not peripherals:
        return

    combat_score = 0.0
    support_score = 0.0
    for peripheral in peripherals:
        weapon_names = _names_from_summary_items(peripheral.get("weapon_names") or peripheral.get("weapons"))
        values = [
            *weapon_names,
            *_names_from_summary_items(peripheral.get("equipment")),
            *_names_from_summary_items(peripheral.get("skills")),
        ]
        if weapon_names:
            combat_score += 0.5
        if any(_contains_phrase(values, phrase) for phrase in ("heavy flamethrower", "chain rifle", "nanopulser", "pulzar")):
            combat_score += 1.0
        if any(
            _contains_phrase(values, phrase)
            for phrase in ("heavy machine gun", "feuerbach", "rocket launcher", "missile launcher", "spitfire")
        ):
            combat_score += 1.5
        if any(_contains_phrase(values, phrase) for phrase in ("total reaction", "neurocinetics")):
            combat_score += 0.75
        if any(_contains_phrase(values, phrase) for phrase in ("repeater", "sensor", "flash pulse")):
            support_score += 0.5

    package_score = min(combat_score + support_score, 4.0)
    if package_score:
        features[_scoped_feature_key("loadout", "peripheral_value", "package_score")] = package_score
    features[_scoped_feature_key("loadout", "peripheral_value", "count")] = min(float(len(peripherals)), 3.0)


def _add_weapon_score_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    for column in POINT_WEAPON_SCORE_COLUMNS:
        score = _to_float(row.get(column))
        if score is None:
            continue
        features[_scoped_feature_key("loadout", "score", column)] = score / 10.0
        if score >= 8:
            features[_scoped_feature_key("loadout", "score_flag", f"high_{column}")] = 1.0


def _add_score_tier_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    for column in POINT_SCORE_TIER_COLUMNS:
        score = _to_float(row.get(column))
        if score is None:
            continue
        for threshold in (6.0, 8.0, 9.0):
            delta = score - threshold
            if delta > 0:
                features[_scoped_feature_key("loadout", "score_tier", f"{column}_above_{threshold:g}")] = delta / 10.0


def _add_fireteam_score_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    score = _to_float(row.get(FIRETEAM_SCORE_INPUT_COLUMNS["best"]))
    if score is None or score <= 0:
        return
    features[_scoped_feature_key("loadout", "fireteam_score", "best")] = score / 10.0


def _add_known_swc_exception_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    label = POINT_SWC_EXCEPTION_FEATURE_LABELS.get(_normalize_text(row.get("known_swc_exception")))
    if label is not None:
        features[_scoped_feature_key("loadout", "swc", label)] = 1.0


def _durability_values(row: Mapping[str, Any]) -> tuple[float, float, float]:
    wounds = _to_float(row.get("w")) or 1.0
    arm = _to_float(row.get("arm")) or 0.0
    bts = _to_float(row.get("bts")) or 0.0
    return wounds, arm, bts


def _durability_chassis_features(row: Mapping[str, Any]) -> dict[str, float]:
    wounds, arm, bts = _durability_values(row)
    return {
        _scoped_feature_key("chassis", "derived", "arm_wounds"): arm * wounds,
        _scoped_feature_key("chassis", "derived", "durability_index"): wounds * (1.0 + arm * 0.12 + bts * 0.05),
    }


def _movement_chassis_features(row: Mapping[str, Any]) -> dict[str, float]:
    move_first = _to_float(row.get("move_first"))
    move_second = _to_float(row.get("move_second"))
    features: dict[str, float] = {}
    if move_first is not None:
        first_level = int(round(move_first))
        if first_level in MOVE_FIRST_OUTPUT_LEVELS:
            features[_scoped_feature_key("chassis", "attribute", f"move_first{first_level}")] = 1.0
    if move_first is not None and move_second is not None:
        total_level = int(round(move_first + move_second))
        if total_level in MOVE_TOTAL_OUTPUT_LEVELS:
            features[_scoped_feature_key("chassis", "attribute", f"move_total{total_level}")] = 1.0
    return features


def _expected_silhouette(row: Mapping[str, Any]) -> float | None:
    unit_type = _normalize_text(row.get("type"))
    category = _normalize_text(row.get("classification") or row.get("category"))
    row_text = _normalize_text(
        " ".join(
            str(row.get(column) or "")
            for column in ("isc", "profile_name", "option_name", "unit_option_name")
        )
    )
    if unit_type == "vh":
        return 4.0
    if unit_type == "tag":
        return 7.0
    if unit_type == "rem":
        return 4.0 if "baggage" in category or "baggage" in row_text else 3.0
    return 2.0


def _silhouette_chassis_features(row: Mapping[str, Any]) -> dict[str, float]:
    silhouette = _to_float(row.get("s"))
    expected = _expected_silhouette(row)
    if silhouette is None or expected is None:
        return {}
    delta = silhouette - expected
    if abs(delta) <= 1e-9:
        return {}
    direction = "larger_than_expected" if delta > 0 else "smaller_than_expected"
    return {_scoped_feature_key("chassis", "silhouette", direction): abs(delta)}


def _high_stat_diminishing_chassis_features(row: Mapping[str, Any]) -> dict[str, float]:
    features: dict[str, float] = {}
    for column, threshold in POINT_HIGH_STAT_DIMINISHING_THRESHOLDS.items():
        value = _to_float(row.get(column))
        if value is not None and value > threshold:
            features[_scoped_feature_key("chassis", "stat_diminishing", f"{column}_above_{threshold:g}")] = (
                value - threshold
            )
    return features


def _add_durability_loadout_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    wounds, _, _ = _durability_values(row)
    if _has_feature(features, "loadout:skill_role:defensive_modifier"):
        features[_loadout_interaction_feature("defensive_modifier_wounds")] = wounds
    if _has_feature(features, "loadout:skill_role:marker_state"):
        features[_loadout_interaction_feature("marker_state_wounds")] = wounds


def _add_hacking_package_quality_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    if not _has_hacking_device_equipment(row):
        return
    equipment_names = _json_names(row.get("equipment_names_json"))
    weapon_names = _json_names(row.get("weapon_names_json"))
    skill_names = _json_names(row.get("skill_names_json"))
    wip = _to_float(row.get("wip")) or 0.0
    hacker_kinds = (
        ("killer_hacking_device", "killer hacking device"),
    )
    for key, phrase in hacker_kinds:
        if _contains_phrase(equipment_names, phrase):
            features[_scoped_feature_key("loadout", "hacking_package", key)] = 1.0
            if wip > 13:
                features[_loadout_interaction_feature(f"wip_above_13_{key}")] = wip - 13
    if _contains_phrase(weapon_names, "pitcher"):
        features[_scoped_feature_key("loadout", "hacking_package", "hacker_with_pitcher")] = 1.0
        if wip > 13:
            features[_loadout_interaction_feature("wip_above_13_hacker_with_pitcher")] = wip - 13
    if _contains_phrase(equipment_names, "deployable repeater") or _contains_phrase(weapon_names, "deployable repeater"):
        features[_scoped_feature_key("loadout", "hacking_package", "hacker_with_deployable_repeater")] = 1.0
    if _contains_phrase(equipment_names, "tinbot") or _contains_phrase(equipment_names, "firewall"):
        features[_scoped_feature_key("loadout", "hacking_package", "hacker_with_firewall_support")] = 1.0
    if _contains_phrase(skill_names, "forward observer"):
        features[_scoped_feature_key("loadout", "hacking_package", "hacker_forward_observer_overlap")] = 1.0


def _add_profile_option_package_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    active = _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
    marker = _has_feature(features, "loadout:skill_role:marker_state")
    deployment = _has_feature(features, "loadout:skill_role:deployment_skill")
    specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    deployable = _has_feature(features, "loadout:weapon_role:minelaying_or_area_control_weapon") or _has_feature(
        features,
        "loadout:equipment_role:deployable_weapon",
    )
    packages = {
        "gun_specialist": active and specialist,
        "gun_marker": active and marker,
        "gun_deployment": active and deployment,
        "specialist_deployable": specialist and deployable,
        "marker_deployment_deployable": marker and deployment and deployable,
    }
    for name, active_package in packages.items():
        if active_package:
            features[_scoped_feature_key("loadout", "option_package", name)] = 1.0


def _has_residual_template_weapon(row: Mapping[str, Any], features: Mapping[str, float]) -> bool:
    return (
        _has_feature(features, "loadout:weapon_role:direct_template_weapon")
        or _has_feature(features, "loadout:weapon_role:impact_template_weapon")
        or _has_weapon(row, "Shotgun")
    )


def _residual_mining_flags(row: Mapping[str, Any], features: Mapping[str, float]) -> dict[str, bool]:
    points = _to_float(row.get("points")) or 0.0
    is_specialist = _point_residual_is_specialist_support(row)
    is_marker = _point_residual_has_marker_state(row)
    is_forward_deployment = _has_trait(row, "Forward Deployment")
    is_infiltration = _has_trait(row, "Infiltration")
    is_deployment = is_marker or is_forward_deployment or is_infiltration
    is_template = _has_residual_template_weapon(row, features)
    is_durable = _has_nwi_or_extra_wound(row) or (_to_float(row.get("arm")) or 0.0) >= 3
    weapon_names = _json_names(row.get("weapon_names_json"))
    long_range_gun = _point_residual_is_pure_gunfighter(row) or _contains_phrase(
        weapon_names,
        "Sniper Rifle",
    ) or _contains_phrase(
        weapon_names,
        "Missile Launcher",
    ) or _contains_phrase(
        weapon_names,
        "Feuerbach",
    ) or _contains_phrase(
        weapon_names,
        "Heavy Rocket Launcher",
    )
    return {
        "aro_piece": _point_residual_is_aro_piece(row),
        "cheap": points <= 15,
        "cheapish": points <= 20,
        "deployment": is_deployment,
        "doctor_engineer": _has_trait(row, "Doctor", "Paramedic", "Engineer", "MediKit", "GizmoKit"),
        "durable": is_durable,
        "fireteam_core_access": _has_fireteam_type(row, "core"),
        "fireteam_haris_access": _has_fireteam_type(row, "haris"),
        "forward_deployment": is_forward_deployment,
        "infiltration": is_infiltration,
        "long_range_gun": long_range_gun,
        "marker": is_marker,
        "mimetism": _has_mimetism(row),
        "specialist": is_specialist,
        "template_weapon": is_template,
    }


def _add_residual_mined_package_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    flags = _residual_mining_flags(row, features)
    for package_name, flag_names in RESIDUAL_MINING_COMBOS:
        if package_name not in RESIDUAL_MINED_PACKAGE_NAMES:
            continue
        if all(flags.get(flag_name, False) for flag_name in flag_names):
            features[_scoped_feature_key("loadout", "option_package", f"residual_{package_name}")] = 1.0


def _has_utility_loadout(row: Mapping[str, Any]) -> bool:
    return _has_trait(
        row,
        "Forward Observer",
        "Specialist Operative",
        "Sensor",
        "Deactivator",
        "Deployable Repeater",
        "Repeater",
        "TinBot",
        "Flash Pulse",
        "Journalist",
    ) or _has_weapon(row, "Flash Pulse", "Deployable Repeater", "Pitcher")


def _has_discount_drawback_context(row: Mapping[str, Any]) -> bool:
    return bool(_to_bool(row.get("is_irregular"))) or bool(_to_bool(row.get("is_impetuous"))) or _has_trait(
        row,
        "No Cover",
        "Impetuous",
        "Frenzy",
        "Aerial",
    )


def _has_dogged_or_nwi(row: Mapping[str, Any]) -> bool:
    return _has_trait(row, "Dogged", "No Wound Incapacitation")


def _has_no_real_gun_context(features: Mapping[str, float]) -> bool:
    return not (
        _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
        or _has_feature(features, "loadout:weapon_role:long_range_active_weapon")
        or _has_feature(features, "loadout:weapon_role:premium_long_range_weapon")
        or _has_feature(features, "loadout:profile_role:active_gunfighter")
        or _has_feature(features, "loadout:profile_role:aro_piece")
    )


def _has_fireteam_access(row: Mapping[str, Any]) -> bool:
    score = _to_float(row.get("fireteam_score_best"))
    return bool(_fireteam_entries(row)) or (score is not None and score > 0)


def _add_error_bucket_candidate_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    points = _to_float(row.get("points")) or 0.0
    unit_type = _normalize_text(row.get("type"))
    silhouette = _to_float(row.get("s")) or 0.0
    cheap = points <= 15
    ultra_cheap = points <= 10
    cheapish = points <= 20
    no_real_gun = _has_no_real_gun_context(features)
    direct_template = _has_feature(features, "loadout:weapon_role:direct_template_weapon")
    template = direct_template or _has_feature(features, "loadout:weapon_role:impact_template_weapon")
    melee = _has_feature(features, "loadout:skill_role:melee_package") or _has_feature(
        features,
        "loadout:derived:cc_threat_score",
    )
    impetuous = bool(_to_bool(row.get("is_impetuous"))) or _has_trait(row, "Impetuous")
    irregular = bool(_to_bool(row.get("is_irregular")))
    no_cover = _has_trait(row, "No Cover", "Limited Cover")
    motorcycle = _has_trait(row, "Motorcycle", "AI Motorcycle")
    dogged_or_nwi = _has_dogged_or_nwi(row)
    utility = _has_utility_loadout(row)

    candidates = {
        "ultra_cheap_irregular_warband": ultra_cheap
        and (unit_type == "wb" or irregular or impetuous)
        and (no_cover or template or melee or dogged_or_nwi),
        "flash_pulse_journalist_observer": cheap
        and _has_trait(row, "Journalist")
        and _has_weapon(row, "Flash Pulse")
        and no_real_gun,
        "cheap_impetuous_motorcycle": cheapish and motorcycle and impetuous and no_cover,
        "cheap_remote_utility_platform": cheapish and unit_type == "rem" and utility and no_real_gun,
        "cheap_li_support_profile": cheapish and unit_type == "li" and utility and no_real_gun,
        "irregular_no_cover_impetuous": (irregular or impetuous) and no_cover,
        "dogged_or_nwi_on_cheap_trader": cheapish
        and dogged_or_nwi
        and (unit_type == "wb" or impetuous or template or melee),
        "non_fireteam_low_cost_profile": cheap and not _has_fireteam_access(row),
        "s4_not_tag_not_rem_vehicle": silhouette == 4 and unit_type not in {"tag", "rem"} and (motorcycle or unit_type == "vh"),
    }
    for name, active in candidates.items():
        if active and name in POINT_ERROR_BUCKET_FEATURE_NAMES:
            features[_scoped_feature_key("loadout", "discount_context", name)] = 1.0


def _add_targeted_residual_context_feature(
    features: dict[str, float],
    name: str,
    value: float = 1.0,
    *,
    scope: str = "loadout",
) -> None:
    if name not in POINT_TARGETED_RESIDUAL_CONTEXT_FEATURE_NAMES or not value:
        return
    features[_scoped_feature_key(scope, "residual_context", name)] = float(value)


def _add_targeted_residual_context_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    unit_type = _normalize_text(row.get("type"))
    arm = _to_float(row.get("arm")) or 0.0
    ph = _to_float(row.get("ph")) or 0.0
    has_peripheral = _has_feature(features, "loadout:peripheral:has_peripheral")
    has_combat_peripheral = _has_feature(features, "loadout:peripheral:peripheral_combat")

    if has_peripheral:
        features[_scoped_feature_key("loadout", "peripheral", "presence_context")] = 1.0
    if has_combat_peripheral:
        features[_scoped_feature_key("loadout", "peripheral", "combat_package_context")] = 1.0
    if _has_multi_hmg(row) and unit_type in {"hi", "tag", "vh"}:
        _add_targeted_residual_context_feature(features, "multi_hmg_premium_platform")
    if unit_type == "tag" and arm > 7:
        _add_targeted_residual_context_feature(features, "arm8_plus_tag", arm - 7, scope="chassis")
    if ph > 15:
        _add_targeted_residual_context_feature(features, "ph16_or_more", ph - 15, scope="chassis")
    if _has_trait(row, "Berserk [+3]") and unit_type in {"li", "tag"}:
        _add_targeted_residual_context_feature(features, "berserk3_LI_TAG")
    if unit_type in {"li", "mi"} and (
        _has_feature(features, "loadout:ammo:Viral") or _has_feature(features, "loadout:weapon_trait:viral_trait")
    ):
        _add_targeted_residual_context_feature(features, "viral_ammo_discount_LI_MI")


def _add_visible_quality_interaction_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    wounds, arm, bts = _durability_values(row)
    durability_index = wounds * (1.0 + arm * 0.12 + bts * 0.05)
    bs = _to_float(row.get("bs")) or 0.0
    wip = _to_float(row.get("wip")) or 0.0
    high_quality = durability_index >= 2.7 or bs >= 14 or (wounds >= 2 and arm >= 3)
    low_quality = wounds <= 1 and arm <= 1 and bs <= 11
    if high_quality and features.get("loadout:skill_level_flag:mimetism_6"):
        features[_scoped_feature_key("loadout", "quality_interaction", "mimetism_6_high_quality")] = 1.0
    if high_quality and _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon"):
        features[_scoped_feature_key("loadout", "quality_interaction", "active_weapon_high_quality")] = 1.0
    if high_quality and _has_feature(features, "loadout:weapon_role:premium_long_range_weapon"):
        features[_scoped_feature_key("loadout", "quality_interaction", "premium_long_high_quality")] = 1.0
    if low_quality and (
        _has_feature(features, "loadout:flag:specialist")
        or _has_feature(features, "loadout:skill_role:specialist_tool")
    ):
        features[_scoped_feature_key("loadout", "quality_interaction", "specialist_low_quality_chassis")] = 1.0
    if wip >= 14 and _has_hacking_device_equipment(row):
        features[_scoped_feature_key("loadout", "quality_interaction", "hacking_device_wip_14_plus")] = 1.0


def _add_negative_trait_quality_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    skill_names = _json_names(row.get("skill_names_json"))
    is_frenzy = _contains_phrase(skill_names, "frenzy")
    is_irregular = bool(_to_bool(row.get("is_irregular")))
    is_impetuous = bool(_to_bool(row.get("is_impetuous")))
    active_weapon = _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
    premium_long = _has_feature(features, "loadout:weapon_role:premium_long_range_weapon")
    marker = _has_feature(features, "loadout:skill_role:marker_state")
    specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    deployment = _has_feature(features, "loadout:skill_role:deployment_skill")
    wounds = _to_float(row.get("w")) or 1.0
    arm = _to_float(row.get("arm")) or 0.0
    wip = _to_float(row.get("wip")) or 0.0
    durable = wounds >= 2 or arm >= 3
    tags = {
        "frenzy_active_weapon": is_frenzy and active_weapon,
        "frenzy_durable": is_frenzy and durable,
        "irregular_premium_weapon": is_irregular and (active_weapon or premium_long),
        "irregular_specialist": is_irregular and specialist,
        "impetuous_no_marker": is_impetuous and not marker,
        "impetuous_premium_weapon": is_impetuous and (active_weapon or premium_long),
        "low_wip_specialist": specialist and bool(wip) and wip < 13,
        "low_wip_deploying_specialist": specialist and deployment and bool(wip) and wip < 13,
    }
    for tag, active in tags.items():
        if active:
            features[_scoped_feature_key("loadout", "negative_quality", tag)] = 1.0
    if specialist and wip and wip < 13:
        features[_scoped_feature_key("loadout", "negative_quality", "specialist_wip_below_13")] = 13 - wip


def _add_optional_candidate_point_features(row: Mapping[str, Any], features: dict[str, float]) -> None:
    entries = _fireteam_entries(row)
    has_fireteam = bool(entries)
    active = _has_feature(features, "loadout:weapon_role:active_turn_burst_weapon")
    long_range = _has_feature(features, "loadout:weapon_role:long_range_active_weapon")
    premium_long = _has_feature(features, "loadout:weapon_role:premium_long_range_weapon")
    template = _has_feature(features, "loadout:weapon_role:direct_template_weapon") or _has_feature(
        features,
        "loadout:weapon_role:impact_template_weapon",
    )
    deployable = _has_feature(features, "loadout:weapon_role:minelaying_or_area_control_weapon") or _has_feature(
        features,
        "loadout:equipment_role:deployable_weapon",
    )
    marker = _has_marker_state_feature(features)
    deployment = _has_deployment_feature(features)
    mimetism = _has_mimetism_feature(features)
    specialist = _has_feature(features, "loadout:flag:specialist") or _has_feature(
        features,
        "loadout:skill_role:specialist_tool",
    )
    melee = _has_feature(features, "loadout:skill_role:melee_package")
    wounds_or_nwi = _has_nwi_or_extra_wound(row)
    vision = _has_vision_control(row)
    msv = _has_visibility_equipment(row)
    bs = _to_float(row.get("bs")) or 0.0
    bts = _to_float(row.get("bts")) or 0.0
    cc = _to_float(row.get("cc")) or 0.0
    wip = _to_float(row.get("wip")) or 0.0
    points = _to_float(row.get("points")) or 0.0
    unit_type = _normalize_text(row.get("type"))

    if has_fireteam:
        for fireteam_type in ("duo", "haris", "core"):
            if _has_fireteam_type(row, fireteam_type):
                features[_scoped_feature_key("loadout", "fireteam", f"{fireteam_type}_available")] = 1.0
        if any(_to_bool(entry.get("wildcard")) or _normalize_text(entry.get("role")) == "wildcard" for entry in entries):
            features[_scoped_feature_key("loadout", "fireteam", "wildcard")] = 1.0
        if any(_fireteam_entry_counts_as_names(entry) for entry in entries):
            features[_scoped_feature_key("loadout", "fireteam", "counts_as")] = 1.0
        if _has_fireteam_type(row, "core") and not any(_to_bool(entry.get("wildcard")) for entry in entries):
            features[_scoped_feature_key("loadout", "fireteam", "pure_core_access")] = 1.0
        if (active or premium_long) and _has_fireteam_type(row, "core"):
            features[_scoped_feature_key("loadout", "fireteam", "premium_link_gun")] = 1.0
        if points and points <= 15:
            features[_scoped_feature_key("loadout", "fireteam", "cheap_link_filler")] = 1.0
        if (active or premium_long) and (mimetism or msv or bs >= 13):
            features[_scoped_feature_key("loadout", "fireteam", "fireteam_bonus_abuse_weapon")] = 1.0

    if specialist:
        if wip > 10:
            features[_scoped_feature_key("loadout", "derived", "specialist_wip_score")] = (wip - 10) / 10.0
        if marker:
            features[_scoped_feature_key("loadout", "derived", "specialist_with_marker_state")] = 1.0
        if _has_trait(row, "Forward Deployment"):
            features[_scoped_feature_key("loadout", "derived", "specialist_with_forward_deployment")] = 1.0
        if _has_trait(row, "Infiltration"):
            features[_scoped_feature_key("loadout", "derived", "specialist_with_infiltration")] = 1.0
        if _has_trait(row, "Hidden Deployment"):
            features[_scoped_feature_key("loadout", "derived", "specialist_with_hidden_deployment")] = 1.0
        if wounds_or_nwi:
            features[_scoped_feature_key("loadout", "derived", "specialist_with_extra_wound")] = 1.0
        if _has_high_mobility(row):
            features[_scoped_feature_key("loadout", "derived", "specialist_with_high_mobility")] = 1.0
        if _has_deployable_repeater(row) or _has_weapon(row, "Pitcher"):
            features[_scoped_feature_key("loadout", "derived", "specialist_with_repeater_network")] = 1.0

    if deployment:
        if active or long_range or premium_long or template:
            features[_scoped_feature_key("loadout", "derived", "deployment_attack_threat")] = 1.0
        if specialist:
            features[_scoped_feature_key("loadout", "derived", "deployment_specialist_threat")] = 1.0
        if deployable:
            features[_scoped_feature_key("loadout", "derived", "deployment_mine_threat")] = 1.0

    if active and bs > 10:
        features[_loadout_interaction_feature("bs_with_active_burst")] = (bs - 10) / 10.0
    if (long_range or premium_long) and bs > 10:
        features[_loadout_interaction_feature("bs_with_long_range")] = (bs - 10) / 10.0
    if template and bs > 10:
        features[_loadout_interaction_feature("bs_with_template")] = (bs - 10) / 10.0
    if mimetism and (long_range or premium_long):
        features[_loadout_interaction_feature("mimetism_with_long_range_weapon")] = 1.0
    if marker and deployable:
        features[_loadout_interaction_feature("marker_with_deployable_weapon")] = 1.0
    if _has_trait(row, "Total Reaction") and (long_range or premium_long):
        features[_loadout_interaction_feature("total_reaction_with_long_range_weapon")] = 1.0
    if vision and msv:
        features[_loadout_interaction_feature("smoke_with_msv")] = 1.0
    if unit_type in {"hi", "vh", "rem", "tag"} and bts > 0:
        features[_loadout_interaction_feature("bts_with_hackable")] = bts / 10.0
    if mimetism and wounds_or_nwi:
        features[_loadout_interaction_feature("mimetism_with_wounds")] = 1.0
    if marker and wounds_or_nwi:
        features[_loadout_interaction_feature("marker_state_with_wounds")] = 1.0

    if melee or cc >= 20:
        cc_weapon_quality = 0.0
        if _has_weapon(row, "Monofilament", "Vorpal"):
            cc_weapon_quality = 3.0
        elif _has_weapon(row, "EXP CC Weapon", "T2 CC Weapon", "AP + DA CC Weapon"):
            cc_weapon_quality = 2.0
        elif _has_weapon(row, "DA CC Weapon", "AP CC Weapon", "AP + Shock CC Weapon"):
            cc_weapon_quality = 1.0
        if cc > 15:
            features[_scoped_feature_key("loadout", "derived", "cc_threat_score")] = (cc - 15 + cc_weapon_quality) / 10.0
        if marker or deployment or vision or _has_high_mobility(row):
            features[_scoped_feature_key("loadout", "derived", "cc_delivery_score")] = 1.0
        if cc_weapon_quality:
            features[_scoped_feature_key("loadout", "derived", "cc_weapon_quality")] = cc_weapon_quality
        if marker:
            features[_scoped_feature_key("loadout", "derived", "cc_with_marker_state")] = 1.0
        if vision:
            features[_scoped_feature_key("loadout", "derived", "cc_with_smoke")] = 1.0
        if _has_trait(row, "Super-Jump", "Climbing Plus"):
            features[_scoped_feature_key("loadout", "derived", "cc_with_super_jump_or_climb")] = 1.0
        if _has_trait(row, "Berserk"):
            features[_scoped_feature_key("loadout", "derived", "cc_with_berserk")] = 1.0
        if _has_trait(row, "Martial Arts", "Natural Born Warrior"):
            features[_scoped_feature_key("loadout", "derived", "cc_with_ma_nbw")] = 1.0


def _attribute_tier_features(column: str, value: Any) -> dict[str, float]:
    number = _to_float(value)
    if number is None:
        return {}
    features: dict[str, float] = {}
    for threshold in ATTRIBUTE_TIER_THRESHOLDS.get(column, ()):
        delta = number - float(threshold)
        if delta > 0:
            features[_scoped_feature_key("chassis", "attribute", f"{column}_above_{threshold}")] = delta
    return features


def _point_type_feature_name(unit_type: Any) -> str | None:
    text = str(unit_type or "").strip().upper()
    if not text:
        return None
    if text in POINT_PREMIUM_TYPE_FEATURES:
        return text
    return POINT_OTHER_TYPE_FEATURE


def _chassis_features(row: Mapping[str, Any]) -> dict[str, float]:
    features: dict[str, float] = {}
    unit_type = _point_type_feature_name(row.get("type"))
    if unit_type is not None:
        features[_scoped_feature_key("chassis", "type", unit_type)] = 1.0
    features.update(_durability_chassis_features(row))
    features.update(_movement_chassis_features(row))
    features.update(_silhouette_chassis_features(row))
    features.update(_high_stat_diminishing_chassis_features(row))

    for column in CHASSIS_NUMERIC_FEATURE_COLUMNS:
        delta = _attribute_delta(column, row.get(column))
        if delta is not None:
            features[
                _scoped_feature_key(
                    "chassis",
                    "attribute",
                    ATTRIBUTE_FEATURE_NAMES.get(column, column),
                )
            ] = delta
        features.update(_attribute_tier_features(column, row.get(column)))

    if _to_bool(row.get("is_irregular")):
        features[_scoped_feature_key("chassis", "flag", "irregular")] = 1.0
    if _to_bool(row.get("is_impetuous")):
        features[_scoped_feature_key("chassis", "flag", "impetuous")] = 1.0
    return features


def _loadout_features(row: Mapping[str, Any]) -> dict[str, float]:
    features = _weapon_cost_features(row)
    features.update(_skill_cost_features(row))
    features.update(_equipment_cost_features(row))
    if _to_bool(row.get("is_specialist")):
        features[_scoped_feature_key("loadout", "flag", "specialist")] = 1.0
    peripherals = _json_list(row.get("peripherals_json"))
    if peripherals:
        features[_scoped_feature_key("loadout", "peripheral", "has_peripheral")] = 1.0
        for peripheral in peripherals:
            if not isinstance(peripheral, Mapping):
                continue
            peripheral_weapons = _names_from_summary_items(peripheral.get("weapon_names") or peripheral.get("weapons"))
            if peripheral_weapons:
                features[_scoped_feature_key("loadout", "peripheral", "peripheral_combat")] = 1.0
    _add_bs_weapon_interactions(row, features)
    _add_wip_specialist_interactions(row, features)
    _add_profile_role_features(row, features)
    _add_swc_weapon_taxonomy_features(row, features)
    _add_template_context_features(row, features)
    _add_peripheral_quality_features(row, features)
    _add_peripheral_value_features(row, features)
    _add_weapon_score_features(row, features)
    _add_score_tier_features(row, features)
    _add_fireteam_score_features(row, features)
    _add_known_swc_exception_features(row, features)
    _add_durability_loadout_features(row, features)
    _add_profile_option_package_features(row, features)
    _add_visible_quality_interaction_features(row, features)
    _add_negative_trait_quality_features(row, features)
    _add_optional_candidate_point_features(row, features)
    _add_error_bucket_candidate_features(row, features)
    _add_targeted_residual_context_features(row, features)
    _add_residual_mined_package_features(row, features)
    return features


def row_cost_features(row: Mapping[str, Any]) -> dict[str, float]:
    features = _chassis_features(row)
    features.update(_loadout_features(row))
    return features


def _canonical_public_cost_feature_key(key: str) -> str:
    unscoped_key = _canonical_public_feature_key(_unscoped_feature_key(key))
    kind, name = _split_feature_key(unscoped_key)
    if kind == "exact_weapon":
        return _feature_key(kind, _canonical_public_exact_weapon_name(name))
    return unscoped_key


def _display_feature_aliases(feature_key: Any) -> set[str]:
    key = _canonical_public_cost_feature_key(str(feature_key or ""))
    if not key:
        return set()
    aliases = {key}
    kind, name = _split_feature_key(key)
    bracket_parts = _bracket_base_and_value(name)
    if bracket_parts is not None and " | " in bracket_parts[1]:
        base, values = bracket_parts
        for value in values.split("|"):
            value = value.strip()
            if value:
                aliases.add(_feature_key(kind, f"{base} [{value}]"))
    elif " | " in name:
        for value in name.split("|"):
            value = value.strip()
            if value:
                aliases.add(_feature_key(kind, value))
    return aliases


def _feature_estimate_points_lookup(cost_feature_estimates) -> dict[str, float]:
    lookup: dict[str, float] = {}
    if cost_feature_estimates is None or len(cost_feature_estimates) == 0:
        return lookup
    for _, raw_row in cost_feature_estimates.iterrows():
        row = raw_row.to_dict()
        value = _to_float(row.get("estimated_points_average"))
        if value is None:
            continue
        for alias in _display_feature_aliases(row.get("feature_key")):
            current = lookup.get(alias)
            if current is None or value > current:
                lookup[alias] = value
    return lookup


def _feature_estimated_bloat_points(
    feature_key: str,
    value: float,
    estimate_lookup: Mapping[str, float],
    fraction: float,
) -> float:
    if fraction <= 0:
        return 0.0
    estimate = _to_float(estimate_lookup.get(_canonical_public_cost_feature_key(feature_key)))
    if estimate is None or estimate <= 0:
        return 0.0
    return float(value) * estimate * fraction


def _matches_bloat_pattern(feature_key: str, patterns: Sequence[str]) -> bool:
    public_key = _canonical_public_cost_feature_key(feature_key)
    return any(_matches_merge_pattern(public_key, pattern) for pattern in patterns)


def _has_dodge_bonus_skill(row: Mapping[str, Any]) -> bool:
    return any(
        "dodge" in _normalize_text(value) and "+" in str(value)
        for value in _row_skill_values(row)
    )


def _has_grenade_weapon(row: Mapping[str, Any]) -> bool:
    return any("grenade" in _normalize_text(value) for value in _row_weapon_values(row))


def _has_real_costed_gun(row: Mapping[str, Any]) -> bool:
    return (
        _has_borderline_weapon(row)
        or _has_good_weapon(row)
        or _has_ok_or_premium_swc_weapon(row)
        or _has_premium_weapon_category(row)
    )


def _has_bs_utility_weapon(row: Mapping[str, Any]) -> bool:
    return _has_weapon(row, "Smoke Grenade Launcher", "Discoballer", "Pitcher")


def _melee_bloat_exception(row: Mapping[str, Any]) -> bool:
    return (_to_float(row.get("cc")) or 0.0) >= 20 or _has_trait(row, "Martial Arts")


def _is_low_martial_arts_skill(name: str) -> bool:
    normalized = _normalize_text(name)
    if "martial arts" not in normalized:
        return False
    level = _skill_level_value(name)
    if level is None:
        return False
    return level <= 2


def _is_contextual_bloat_feature(feature_key: str, row: Mapping[str, Any]) -> bool:
    public_key = _canonical_public_cost_feature_key(feature_key)
    kind, name = _split_feature_key(public_key)
    if kind != "skill":
        return False
    normalized = _normalize_text(name)
    has_melee_exception = _melee_bloat_exception(row)
    if normalized == "sixth sense":
        return not _has_hacking_device_equipment(row)
    if normalized == "stealth":
        return not bool(_to_bool(row.get("is_hackable")))
    if normalized.startswith("natural born warrior"):
        return not has_melee_exception
    if _is_low_martial_arts_skill(name):
        return (_to_float(row.get("cc")) or 0.0) < 20
    if normalized.startswith("berserk"):
        return not has_melee_exception
    if normalized == "dodge [+3 in]":
        return not has_melee_exception
    if normalized.startswith("guard"):
        return not has_melee_exception
    return False


def _attribute_level_bloat_points(
    row: Mapping[str, Any],
    estimate_lookup: Mapping[str, float],
    column: str,
) -> float:
    value = _to_float(row.get(column))
    if value is None:
        return 0.0
    level = int(value)
    label = ATTRIBUTE_LEVEL_OUTPUT_LABELS[column]
    feature_key = _feature_key("attribute", f"{label}{level}")
    estimate = _to_float(estimate_lookup.get(feature_key))
    return max(0.0, estimate or 0.0)


def _contextual_attribute_bloat_points(
    row: Mapping[str, Any],
    features: Mapping[str, float],
    estimate_lookup: Mapping[str, float],
) -> float:
    total = 0.0
    if not (
        _has_trait(row, "Combat Jump", "Infiltration")
        or _has_grenade_weapon(row)
        or _has_dodge_bonus_skill(row)
    ):
        total += _attribute_level_bloat_points(row, estimate_lookup, "ph")

    if not (
        _has_hacking_device_equipment(row)
        or bool(_to_bool(row.get("is_specialist")))
        or _has_weapon(row, "Flash Pulse")
    ):
        total += _attribute_level_bloat_points(row, estimate_lookup, "wip")

    cc = _to_float(row.get("cc"))
    if cc in {18.0, 19.0}:
        total += _attribute_level_bloat_points(row, estimate_lookup, "cc")

    direct_template = _has_feature(features, "loadout:weapon_role:direct_template_weapon")
    if (
        (_to_float(row.get("bs")) or 0.0) > 10
        and not _has_real_costed_gun(row)
        and (direct_template or _has_bs_utility_weapon(row) or bool(_to_bool(row.get("is_specialist"))))
    ):
        total += _attribute_level_bloat_points(row, estimate_lookup, "bs")
    return total


def _cost_bloat_abs_for_row(
    row: Mapping[str, Any],
    estimate_lookup: Mapping[str, float],
    *,
    zero_feature_patterns: Sequence[str],
    half_feature_patterns: Sequence[str],
) -> float:
    features = row_cost_features(row)
    total = _contextual_attribute_bloat_points(row, features, estimate_lookup)
    counted_keys: set[str] = set()
    for raw_key, raw_value in features.items():
        feature_key = _canonical_public_cost_feature_key(raw_key)
        if feature_key in counted_keys:
            continue
        value = _to_float(raw_value)
        if value is None or value <= 0:
            continue
        if _matches_bloat_pattern(feature_key, zero_feature_patterns) or _is_contextual_bloat_feature(feature_key, row):
            total += _feature_estimated_bloat_points(feature_key, value, estimate_lookup, 1.0)
            counted_keys.add(feature_key)
        elif _matches_bloat_pattern(feature_key, half_feature_patterns):
            total += _feature_estimated_bloat_points(feature_key, value, estimate_lookup, 0.5)
            counted_keys.add(feature_key)
    return total


def attach_cost_bloat_scores(
    unit_profiles,
    cost_feature_estimates,
    *,
    zero_feature_patterns: Sequence[str] | None = None,
    half_feature_patterns: Sequence[str] | None = None,
):
    result = unit_profiles.copy()
    zero_patterns = (
        tuple(zero_feature_patterns)
        if zero_feature_patterns is not None
        else DEFAULT_COST_BLOAT_ZERO_FEATURE_PATTERNS
    )
    half_patterns = (
        tuple(half_feature_patterns)
        if half_feature_patterns is not None
        else DEFAULT_COST_BLOAT_HALF_FEATURE_PATTERNS
    )
    estimate_lookup = _feature_estimate_points_lookup(cost_feature_estimates)

    bloat_abs_values: list[float] = []
    bloat_rel_values: list[float | None] = []
    for _, raw_row in result.iterrows():
        row = raw_row.to_dict()
        bloat_abs = _cost_bloat_abs_for_row(
            row,
            estimate_lookup,
            zero_feature_patterns=zero_patterns,
            half_feature_patterns=half_patterns,
        )
        points = _to_float(row.get("points"))
        bloat_abs_values.append(bloat_abs)
        bloat_rel_values.append(None if points is None or points <= 0 else bloat_abs / points * 100.0)

    result["bloated_abs"] = bloat_abs_values
    result["bloated_rel"] = bloat_rel_values
    return result


def _family_indices(rows: Sequence[Mapping[str, Any]]) -> dict[tuple[Any, ...], list[int]]:
    family_indices: dict[tuple[Any, ...], list[int]] = {}
    for index, row in enumerate(rows):
        family_indices.setdefault(_family_key(row), []).append(index)
    return family_indices


def _shared_loadout_features(
    loadout_feature_rows: Sequence[Mapping[str, float]],
    indices: Sequence[int],
) -> dict[str, float]:
    if not indices:
        return {}
    shared_keys = set(loadout_feature_rows[indices[0]])
    for index in indices[1:]:
        shared_keys &= set(loadout_feature_rows[index])

    shared: dict[str, float] = {}
    for key in shared_keys:
        values = [float(loadout_feature_rows[index].get(key, 0.0)) for index in indices]
        if all(values):
            shared[key] = min(values)
    return shared


def _shared_loadout_chassis_key(key: str) -> str:
    if key.startswith("loadout:"):
        return f"chassis:{key.removeprefix('loadout:')}"
    return key


def _scoped_family_feature_rows(
    rows: Sequence[Mapping[str, Any]],
) -> tuple[
    list[dict[str, float]],
    list[dict[str, float]],
    dict[tuple[Any, ...], list[int]],
]:
    chassis_rows = [_chassis_features(row) for row in rows]
    loadout_rows = [_loadout_features(row) for row in rows]
    families = _family_indices(rows)
    shared_by_family = {
        family: _shared_loadout_features(loadout_rows, indices)
        for family, indices in families.items()
    }

    scoped_chassis_rows: list[dict[str, float]] = []
    option_loadout_rows: list[dict[str, float]] = []
    for row, chassis_features, loadout_features in zip(
        rows,
        chassis_rows,
        loadout_rows,
        strict=False,
    ):
        shared_features = shared_by_family.get(_family_key(row), {})
        scoped_chassis = dict(chassis_features)
        for key, value in shared_features.items():
            chassis_key = _shared_loadout_chassis_key(key)
            scoped_chassis[chassis_key] = max(float(scoped_chassis.get(chassis_key, 0.0)), float(value))
        scoped_chassis_rows.append(scoped_chassis)
        option_loadout_rows.append(
            _subtract_features(
                loadout_features,
                shared_features,
                positive_only=True,
            )
        )
    for indices in families.values():
        score_minima: dict[str, float] = {}
        for column in SAME_UNIT_SCORE_DELTA_COLUMNS:
            values = [
                value
                for index in indices
                if (value := _to_float(rows[index].get(column))) is not None
            ]
            if values:
                score_minima[column] = min(values)
        for index in indices:
            for column, minimum in score_minima.items():
                value = _to_float(rows[index].get(column))
                if value is None:
                    continue
                delta = value - minimum
                if delta > 0:
                    option_loadout_rows[index][_scoped_feature_key("loadout", "same_unit_score_delta", column)] = (
                        delta / 10.0
                    )
    return scoped_chassis_rows, option_loadout_rows, families


def _dedupe_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    return (
        row.get("unit_id"),
        row.get("profile_group_id"),
        row.get("profile_id"),
        row.get("option_id"),
        row.get("option_name"),
        row.get("unit_option_name"),
    )


def _family_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    return (
        row.get("unit_id"),
        row.get("profile_group_id"),
        row.get("profile_id"),
        row.get("type"),
        row.get("move_first"),
        row.get("move_second"),
        row.get("cc"),
        row.get("bs"),
        row.get("ph"),
        row.get("wip"),
        row.get("arm"),
        row.get("bts"),
        row.get("w"),
    )


def _has_json_parent(row: Mapping[str, Any]) -> bool:
    value = row.get("parent_unit")
    if _is_missing(value):
        return False
    if isinstance(value, Mapping):
        return True
    text = str(value).strip()
    return bool(text and text != "null")


def _has_transmutation(row: Mapping[str, Any]) -> bool:
    skill_names = _json_names(row.get("skill_names_json"))
    if _contains_phrase(skill_names, "Transmutation"):
        return True

    values = [
        row.get("profile_name"),
        row.get("option_name"),
        row.get("unit_option_name"),
    ]
    return _contains_phrase(values, "Transmutation")


def _is_transmutation_secondary_profile(row: Mapping[str, Any]) -> bool:
    values = [
        row.get("profile_name"),
        row.get("option_name"),
        row.get("unit_option_name"),
    ]
    normalized_values = [_normalize_text(value) for value in values if value is not None]
    return any(term in value for term in SECONDARY_TRANSMUTATION_PROFILE_TERMS for value in normalized_values)


def _is_aggregate_cost_row(row: Mapping[str, Any]) -> bool:
    if _to_bool(row.get("is_peripheral")) or _has_json_parent(row):
        return True
    if _is_transmutation_secondary_profile(row):
        return True
    values = [
        row.get("isc"),
        row.get("profile_name"),
        row.get("option_name"),
        row.get("unit_option_name"),
    ]
    values.extend(_json_names(row.get("skill_names_json")))
    normalized_values = [_normalize_text(value) for value in values if value is not None]
    return any(term in value for term in AGGREGATE_ROW_TERMS for value in normalized_values)


def _prepared_source_rows(unit_profiles, *, exclude_aggregate_rows: bool = True) -> list[Mapping[str, Any]]:
    source_rows: list[Mapping[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for _, row in unit_profiles.iterrows():
        row_map = row.to_dict()
        points = _to_float(row_map.get("points"))
        swc = _to_float(row_map.get("swc"))
        if points == 0:
            continue
        if points is None and swc is None:
            continue
        if exclude_aggregate_rows and _is_aggregate_cost_row(row_map):
            continue
        key = _dedupe_key(row_map)
        if key in seen:
            continue
        seen.add(key)
        source_rows.append(row_map)
    return source_rows


def _subtract_features(
    features: Mapping[str, float],
    baseline_features: Mapping[str, float],
    *,
    positive_only: bool = False,
) -> dict[str, float]:
    keys = set(features) | set(baseline_features)
    return {
        key: delta
        for key in keys
        if (delta := float(features.get(key, 0.0)) - float(baseline_features.get(key, 0.0)))
        and (not positive_only or delta > 0)
    }


def _feature_counter(feature_rows: Sequence[Mapping[str, float]]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for features in feature_rows:
        for key, value in features.items():
            if value:
                counts[key] += 1
    return counts


def _occurrence_unit_key(row: Mapping[str, Any]) -> tuple[Any, ...]:
    isc = row.get("isc")
    if not _is_missing(isc) and str(isc).strip():
        return ("isc", _normalize_text(isc))
    return ("row", *_dedupe_key(row))


def _unique_unit_feature_counter(
    rows: Sequence[Mapping[str, Any]],
    feature_rows: Sequence[Mapping[str, float]],
) -> Counter[str]:
    seen_by_feature: dict[str, set[tuple[Any, ...]]] = {}
    for row, features in zip(rows, feature_rows, strict=False):
        unit_key = _occurrence_unit_key(row)
        for key, value in features.items():
            if value:
                seen_by_feature.setdefault(key, set()).add(unit_key)
    return Counter({key: len(unit_keys) for key, unit_keys in seen_by_feature.items()})


def _validated_feature_counts(
    fit_counts: Mapping[str, int],
    unique_unit_counts: Mapping[str, int],
) -> Counter[str]:
    keys = set(fit_counts) | set(unique_unit_counts)
    return Counter(
        {
            key: max(int(fit_counts.get(key, 0)), int(unique_unit_counts.get(key, 0)))
            for key in keys
        }
    )


def _occurrence_validation_status(fit_count: int, unique_unit_count: int) -> str:
    if unique_unit_count > fit_count:
        return "unique_isc_above_fit_count"
    if fit_count > unique_unit_count:
        return "fit_count_above_unique_isc"
    return "ok"


def _is_explicit_zero_feature(key: str) -> bool:
    normalized = _normalize_text(key)
    return any(term in normalized for term in EXPLICIT_ZERO_FEATURE_TERMS)


def _zero_feature_keys(counts: Mapping[str, int]) -> set[str]:
    return {
        key
        for key, count in counts.items()
        if count <= RARE_ZERO_OCCURRENCE_THRESHOLD or _is_explicit_zero_feature(key)
    }


def _skill_can_be_negative(key: str) -> bool:
    normalized = _normalize_text(key)
    return any(term in normalized for term in BAD_SKILL_TERMS)


def _is_non_positive_point_feature(key: str) -> bool:
    unscoped_key = _unscoped_feature_key(key)
    return any(_matches_merge_pattern(unscoped_key, pattern) for pattern in NON_POSITIVE_POINT_FEATURE_PATTERNS)


def _clamped_point_feature_estimate(key: str, value: Any) -> float | None:
    number = _to_float(value)
    if number is None:
        return None
    if _is_non_positive_point_feature(key):
        return min(0.0, number)
    return number


def _is_impetuous_point_feature(key: str) -> bool:
    return key == "chassis:flag:impetuous" or key.startswith(
        ("chassis:negative_quality:impetuous_", "loadout:negative_quality:impetuous_")
    )


def _is_non_negative_point_feature(key: str) -> bool:
    if _is_impetuous_point_feature(key):
        return True
    if key.startswith("chassis:attribute:"):
        return True
    if key.startswith("chassis:attribute_raw:"):
        return True
    if key in {"chassis:flag:impetuous", "chassis:flag:specialist"}:
        return True
    if key.startswith("chassis:equipment:"):
        return True
    if key.startswith("chassis:equipment_role:"):
        return True
    if key.startswith("chassis:weapon:"):
        return True
    if key.startswith("chassis:exact_weapon:"):
        return True
    if key.startswith("chassis:primary_weapon:"):
        return True
    if key.startswith("chassis:secondary_weapon:"):
        return True
    if key.startswith("chassis:weapon_family:"):
        return True
    if key.startswith("chassis:weapon_role:"):
        return True
    if key.startswith("chassis:weapon_trait:"):
        return True
    if key.startswith("chassis:fireteam_score:"):
        return True
    if key.startswith("chassis:score_tier:fireteam_score_"):
        return True
    if key.startswith("chassis:ammo:"):
        return True
    if key.startswith("chassis:peripheral:"):
        return True
    if key.startswith("chassis:skill_level:") or key.startswith("chassis:skill_level_flag:"):
        return True
    if key.startswith("chassis:skill_role:"):
        return True
    if key.startswith("chassis:skill:"):
        return not _skill_can_be_negative(key)
    if key == "loadout:flag:specialist":
        return True
    if key.startswith("loadout:equipment:"):
        return True
    if key.startswith("loadout:equipment_role:"):
        return True
    if key.startswith("loadout:weapon:"):
        return True
    if key.startswith("loadout:exact_weapon:"):
        return True
    if key.startswith("loadout:primary_weapon:"):
        return True
    if key.startswith("loadout:secondary_weapon:"):
        return True
    if key.startswith("loadout:weapon_family:"):
        return True
    if key.startswith("loadout:weapon_role:"):
        return True
    if key.startswith("loadout:weapon_trait:"):
        return True
    if key.startswith("loadout:fireteam_score:"):
        return True
    if key.startswith("loadout:score_tier:fireteam_score_"):
        return True
    if key.startswith("loadout:ammo:"):
        return True
    if key.startswith("loadout:peripheral:"):
        return True
    if key.startswith("loadout:skill_level:") or key.startswith("loadout:skill_level_flag:"):
        return True
    if key.startswith("loadout:skill_role:"):
        return True
    if key.startswith("loadout:skill:"):
        return not _skill_can_be_negative(key)
    return False


def _fit_feature_model(
    feature_rows: Sequence[Mapping[str, float]],
    values: Sequence[float | None],
    *,
    feature_keys: Sequence[str],
    counts: Mapping[str, int],
    ridge_alpha: float,
    non_negative_keys: set[str] | None = None,
) -> dict[str, float]:
    if not feature_keys:
        return {}
    matrix = _design_matrix(feature_rows, feature_keys)
    coefficients, _ = _ridge_fit(
        matrix,
        values,
        ridge_alpha=ridge_alpha,
        non_negative_mask=[key in (non_negative_keys or set()) for key in feature_keys],
    )
    result: dict[str, float] = {}
    for index, key in enumerate(feature_keys):
        coefficient = float(coefficients[index])
        count = counts.get(key, 0)
        if count <= RARE_SHRINK_OCCURRENCE_THRESHOLD:
            coefficient *= max(0.0, count / RARE_SHRINK_OCCURRENCE_THRESHOLD)
        result[key] = coefficient
    return result


def _is_similar_backoff_point_feature(key: str) -> bool:
    return _unscoped_feature_kind(key) in SIMILAR_BACKOFF_FEATURE_KINDS


def _fit_feature_model_with_exact_first_backoff(
    feature_rows: Sequence[Mapping[str, float]],
    values: Sequence[float | None],
    *,
    feature_keys: Sequence[str],
    counts: Mapping[str, int],
    ridge_alpha: float,
    non_negative_keys: set[str],
) -> dict[str, float]:
    exact_first_keys = [key for key in feature_keys if not _is_similar_backoff_point_feature(key)]
    backoff_keys = [key for key in feature_keys if _is_similar_backoff_point_feature(key)]
    if not exact_first_keys or not backoff_keys:
        return _fit_feature_model(
            feature_rows,
            values,
            feature_keys=feature_keys,
            counts=counts,
            ridge_alpha=ridge_alpha,
            non_negative_keys=non_negative_keys,
        )

    exact_first_coefficients = _fit_feature_model(
        feature_rows,
        values,
        feature_keys=exact_first_keys,
        counts=counts,
        ridge_alpha=ridge_alpha,
        non_negative_keys={key for key in exact_first_keys if key in non_negative_keys},
    )
    exact_first_predictions = [
        _predict_from_coefficients(features, exact_first_coefficients)
        for features in feature_rows
    ]
    residual_values = [
        None if value is None else float(value) - float(prediction)
        for value, prediction in zip(values, exact_first_predictions, strict=False)
    ]
    backoff_coefficients = _fit_feature_model(
        feature_rows,
        residual_values,
        feature_keys=backoff_keys,
        counts=counts,
        ridge_alpha=ridge_alpha,
        non_negative_keys={key for key in backoff_keys if key in non_negative_keys},
    )
    return {**exact_first_coefficients, **backoff_coefficients}


def _predict_from_coefficients(
    features: Mapping[str, float],
    coefficients: Mapping[str, float],
) -> float:
    return sum(float(value) * coefficients.get(key, 0.0) for key, value in features.items())


def _point_cost_band(points: Any) -> str | None:
    value = _to_float(points)
    if value is None or value <= 0:
        return None
    for band_name, lower, upper in POINT_FEATURE_COST_BANDS:
        if value > lower and value <= upper:
            return band_name
    return None


def _attribute_feature_cost_band(row: Mapping[str, Any]) -> str:
    unit_type = _normalize_text(row.get("type"))
    classification = _normalize_text(row.get("classification") or row.get("category"))
    is_line_or_garrison = "line troop" in classification or "garrison" in classification
    if is_line_or_garrison or unit_type == "li":
        return "low_cost_units"
    if unit_type == "tag" or (unit_type == "hi" and not is_line_or_garrison):
        return "high_cost_units"
    return "medium_cost_units"


def _feature_estimate_band(row: Mapping[str, Any], feature_key: str) -> str | None:
    if _unscoped_feature_kind(feature_key) == "attribute":
        return _attribute_feature_cost_band(row)
    return _point_cost_band(row.get("points"))


def _feature_cost_band_count_key(band_name: str) -> str:
    if band_name == "average":
        return "average_cost_unit_occurrence_count"
    return f"{band_name.removesuffix('s')}_occurrence_count"


def _feature_cost_band_estimates(
    rows: Sequence[Mapping[str, Any]],
    feature_rows: Sequence[Mapping[str, float]],
    coefficients: Mapping[str, float],
) -> dict[str, dict[str, float | int | None]]:
    totals: dict[str, dict[str, float]] = {}
    counts: dict[str, dict[str, int]] = {}
    for row, features in zip(rows, feature_rows, strict=False):
        for feature_key, value in features.items():
            if not value:
                continue
            band = _feature_estimate_band(row, feature_key)
            contribution = float(value) * float(coefficients.get(feature_key, 0.0))
            totals.setdefault(feature_key, {}).setdefault("average", 0.0)
            counts.setdefault(feature_key, {}).setdefault("average", 0)
            totals[feature_key]["average"] += contribution
            counts[feature_key]["average"] += 1
            if band is None:
                continue
            totals[feature_key].setdefault(band, 0.0)
            counts[feature_key].setdefault(band, 0)
            totals[feature_key][band] += contribution
            counts[feature_key][band] += 1

    estimates: dict[str, dict[str, float | int | None]] = {}
    for feature_key, count_by_band in counts.items():
        row: dict[str, float | int | None] = {}
        for band_name in ("average", *(band[0] for band in POINT_FEATURE_COST_BANDS)):
            count = count_by_band.get(band_name, 0)
            row[_feature_cost_band_count_key(band_name)] = count
            row[f"estimated_points_{band_name}"] = None if count <= 0 else totals[feature_key][band_name] / count
        estimates[feature_key] = row
    return estimates


def _design_matrix(
    feature_rows: Sequence[Mapping[str, float]],
    feature_keys: Sequence[str],
) -> np.ndarray:
    matrix = np.zeros((len(feature_rows), len(feature_keys)), dtype=float)
    feature_index = {key: index for index, key in enumerate(feature_keys)}
    for row_index, features in enumerate(feature_rows):
        for key, value in features.items():
            column_index = feature_index.get(key)
            if column_index is not None:
                matrix[row_index, column_index] = float(value)
    return matrix


def _weighted_ridge_fit(
    matrix: np.ndarray,
    values: Sequence[float | None],
    *,
    ridge_alpha: float,
    weights: np.ndarray,
    non_negative: bool = False,
    non_negative_mask: Sequence[bool] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    y = np.asarray([np.nan if value is None else float(value) for value in values], dtype=float)
    valid = np.isfinite(y)
    coefficients = np.zeros(matrix.shape[1], dtype=float)
    predictions = np.full(matrix.shape[0], np.nan, dtype=float)
    if valid.sum() == 0 or matrix.shape[1] == 0:
        return coefficients, predictions

    x_valid = matrix[valid]
    y_valid = y[valid]
    weights_valid = weights[valid]
    sqrt_weights = np.sqrt(np.clip(weights_valid, 0.0, None))
    if non_negative_mask is None:
        active_non_negative_mask = np.full(matrix.shape[1], bool(non_negative), dtype=bool)
    else:
        active_non_negative_mask = np.asarray(list(non_negative_mask), dtype=bool)
        if active_non_negative_mask.shape[0] != matrix.shape[1]:
            raise ValueError("non_negative_mask length must match feature count")

    free_indices = np.arange(matrix.shape[1])
    fixed_zero: set[int] = set()
    while True:
        if len(free_indices) == 0:
            coefficients = np.zeros(matrix.shape[1], dtype=float)
            break
        x_free = x_valid[:, free_indices]
        x_free = x_free * sqrt_weights[:, None]
        y_weighted = y_valid * sqrt_weights
        regularization = np.eye(len(free_indices), dtype=float) * max(0.0, ridge_alpha)
        lhs = x_free.T @ x_free + regularization
        rhs = x_free.T @ y_weighted
        try:
            free_coefficients = np.linalg.solve(lhs, rhs)
        except np.linalg.LinAlgError:
            free_coefficients = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
        coefficients = np.zeros(matrix.shape[1], dtype=float)
        coefficients[free_indices] = free_coefficients
        constrained_negative = [
            index
            for index in free_indices
            if active_non_negative_mask[index] and coefficients[index] < 0
        ]
        if not constrained_negative:
            break
        fixed_zero.update(constrained_negative)
        free_indices = np.asarray(
            [index for index in range(matrix.shape[1]) if index not in fixed_zero],
            dtype=int,
        )
    coefficients[active_non_negative_mask & (coefficients < 0)] = 0.0
    predictions = matrix @ coefficients
    return coefficients, predictions


def _ridge_fit(
    matrix: np.ndarray,
    values: Sequence[float | None],
    *,
    ridge_alpha: float,
    non_negative: bool = False,
    non_negative_mask: Sequence[bool] | None = None,
    base_weights: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    if base_weights is None:
        base_weights = np.ones(matrix.shape[0], dtype=float)
    else:
        base_weights = np.asarray(base_weights, dtype=float)
        if base_weights.shape[0] != matrix.shape[0]:
            raise ValueError("base_weights length must match matrix row count")
        base_weights = np.clip(base_weights, 0.0, None)
    weights = base_weights.copy()
    coefficients, predictions = _weighted_ridge_fit(
        matrix,
        values,
        ridge_alpha=ridge_alpha,
        weights=weights,
        non_negative=non_negative,
        non_negative_mask=non_negative_mask,
    )
    y = np.asarray([np.nan if value is None else float(value) for value in values], dtype=float)
    valid = np.isfinite(y)
    for _ in range(3):
        residuals = y[valid] - predictions[valid]
        if residuals.size < 2:
            break
        scale = np.median(np.abs(residuals - np.median(residuals))) / 0.6745
        if not math.isfinite(scale) or scale <= 1e-9:
            break
        threshold = ROBUST_HUBER_C * scale
        updated_weights = np.ones_like(residuals)
        large = np.abs(residuals) > threshold
        updated_weights[large] = threshold / np.abs(residuals[large])
        weights = base_weights.copy()
        weights[valid] = updated_weights
        weights *= base_weights
        coefficients, predictions = _weighted_ridge_fit(
            matrix,
            values,
            ridge_alpha=ridge_alpha,
            weights=weights,
            non_negative=non_negative,
            non_negative_mask=non_negative_mask,
        )
    return coefficients, predictions


def _residual_std(actual: Sequence[float | None], predicted: np.ndarray) -> float:
    residuals = [
        float(value) - float(prediction)
        for value, prediction in zip(actual, predicted, strict=False)
        if value is not None and math.isfinite(float(prediction))
    ]
    if len(residuals) < 2:
        return 0.0
    mean = sum(residuals) / len(residuals)
    variance = sum((value - mean) ** 2 for value in residuals) / (len(residuals) - 1)
    return math.sqrt(variance)


def _cost_flag(residual: float | None, threshold: float) -> str:
    if residual is None:
        return "unknown"
    if residual >= threshold:
        return "over_expected"
    if residual <= -threshold:
        return "under_expected"
    return "near_expected"


def _known_swc_exception_label_value(row: Mapping[str, Any]) -> str:
    value = row.get("known_swc_exception")
    if _is_missing(value):
        return "N/A"
    text = str(value).strip()
    return text or "N/A"


def _swc_exception_point_context(label: Any) -> str:
    normalized = _normalize_text(label)
    if normalized in {"", "n/a", "na"}:
        return ""
    if normalized in {"undercosted", "under but fair"} or "rebate" in normalized:
        return "swc_under_or_rebate_context"
    if normalized in {"overcosted", "over but fair"} or "surcharge" in normalized:
        return "swc_over_or_surcharge_context"
    return "swc_exception_context"


def _identity_payload(row: Mapping[str, Any]) -> dict[str, Any]:
    payload = {column: row.get(column) for column in IDENTITY_COLUMNS}
    payload["option_name"] = _option_name_with_peripherals(row)
    payload["known_swc_exception"] = _known_swc_exception_label_value(row)
    return payload


def _summary_item_display_name(item: Any) -> str | None:
    if isinstance(item, str):
        text = normalize_display_text(item).strip()
        return text or None
    if not isinstance(item, Mapping):
        return None
    name = None
    for key in ("display_name", "name", "weapon_name", "skill_name", "equipment_name"):
        value = item.get(key)
        if isinstance(value, str) and value.strip():
            name = normalize_display_text(value).strip()
            break
    if not name:
        return None
    extras = [normalize_display_text(value).strip() for value in item.get("extra_names") or [] if str(value).strip()]
    if extras and "[" not in name:
        return f"{name} [{', '.join(extras)}]"
    return name


def _peripheral_main_weapon_names(peripheral: Mapping[str, Any]) -> list[str]:
    names = [
        name
        for item in peripheral.get("main_weapons") or []
        if (name := _summary_item_display_name(item)) is not None
    ]
    if not names:
        names = _names_from_summary_items(peripheral.get("weapon_names") or peripheral.get("weapons"))
    return [name for name in names if "cc weapon" not in _normalize_text(name)][:2]


def _peripheral_option_skill_names(peripheral: Mapping[str, Any]) -> list[str]:
    names = []
    for item in peripheral.get("skills") or []:
        name = _summary_item_display_name(item)
        if name is None:
            continue
        normalized_base = _normalize_text(str(name).split("[", 1)[0])
        if normalized_base in PERIPHERAL_DISPLAY_SKILL_EXCLUDE_NAMES:
            continue
        names.append(name)
    return list(dict.fromkeys(names))[:2]


def _peripheral_display_name(peripheral: Mapping[str, Any]) -> str | None:
    option_name = peripheral.get("option_name")
    if not isinstance(option_name, str) or not option_name.strip():
        return None
    details = [*_peripheral_main_weapon_names(peripheral), *_peripheral_option_skill_names(peripheral)]
    if details:
        return f"{option_name.strip()} [{', '.join(details)}]"
    return option_name.strip()


def _option_name_with_peripherals(row: Mapping[str, Any]) -> Any:
    option_name = row.get("option_name")
    displays = [
        display
        for item in _json_list(row.get("peripherals_json"))
        if isinstance(item, Mapping) and (display := _peripheral_display_name(item)) is not None
    ]
    if not displays:
        return option_name
    base = str(option_name or row.get("unit_option_name") or "").strip()
    if not base:
        return " + ".join(displays)
    return f"{base} + {' + '.join(displays)}"


def _without_peripheral_features(features: Mapping[str, float]) -> dict[str, float]:
    return {
        key: value
        for key, value in features.items()
        if not key.startswith("loadout:peripheral:")
    }


def _predict_standalone_points(
    row: Mapping[str, Any],
    point_coefficients: Mapping[str, float],
) -> float:
    return _predict_from_coefficients(row_cost_features(row), point_coefficients)


def _peripheral_package_estimate(
    row: Mapping[str, Any],
    *,
    predicted_points: float | None,
    parent_features: Mapping[str, float],
    point_coefficients: Mapping[str, float],
) -> dict[str, Any]:
    peripherals = [item for item in _json_list(row.get("peripherals_json")) if isinstance(item, Mapping)]
    if not peripherals:
        return {
            "peripheral_count": 0,
            "peripheral_actual_points_sum": None,
            "estimated_parent_without_peripherals": None,
            "estimated_peripherals_value": None,
            "estimated_parent_plus_peripherals": None,
            "peripheral_rebate_estimate": None,
            "actual_peripheral_rebate": None,
            "peripheral_estimates_json": "[]",
        }

    parent_without_peripherals = _predict_from_coefficients(
        _without_peripheral_features(parent_features),
        point_coefficients,
    )
    peripheral_rows = [_summary_as_cost_row(peripheral) for peripheral in peripherals]
    peripheral_estimates: list[dict[str, Any]] = []
    actual_point_values: list[float] = []
    for peripheral, peripheral_row in zip(peripherals, peripheral_rows, strict=False):
        estimated_points = _predict_standalone_points(peripheral_row, point_coefficients)
        actual_points = _to_float(peripheral.get("points"))
        if actual_points is not None:
            actual_point_values.append(actual_points)
        peripheral_estimates.append(
            {
                "option_name": peripheral.get("option_name"),
                "isc": peripheral.get("isc"),
                "actual_points": actual_points,
                "estimated_points": estimated_points,
                "type": peripheral_row.get("type"),
                "weapons": _json_names(peripheral_row.get("weapon_names_json")),
                "skills": _json_names(peripheral_row.get("skill_names_json")),
                "equipment": _json_names(peripheral_row.get("equipment_names_json")),
            }
        )

    estimated_peripherals_value = sum(float(item["estimated_points"]) for item in peripheral_estimates)
    estimated_parent_plus_peripherals = parent_without_peripherals + estimated_peripherals_value
    actual_points = _to_float(row.get("points"))
    actual_peripheral_points_sum = sum(actual_point_values) if actual_point_values else None
    return {
        "peripheral_count": len(peripherals),
        "peripheral_actual_points_sum": actual_peripheral_points_sum,
        "estimated_parent_without_peripherals": parent_without_peripherals,
        "estimated_peripherals_value": estimated_peripherals_value,
        "estimated_parent_plus_peripherals": estimated_parent_plus_peripherals,
        "peripheral_rebate_estimate": None
        if predicted_points is None
        else float(predicted_points) - estimated_parent_plus_peripherals,
        "actual_peripheral_rebate": None
        if actual_points is None
        else actual_points - estimated_parent_plus_peripherals,
        "peripheral_estimates_json": compact_json(peripheral_estimates),
    }


def _swc_identity_payload(row: Mapping[str, Any]) -> dict[str, Any]:
    return {
        **{column: row.get(column) for column in SWC_EXCEPTION_IDENTITY_COLUMNS},
        "is_lieutenant": _has_trait(row, "Lieutenant"),
        "is_irregular": bool(_to_bool(row.get("is_irregular"))),
        "weapons": compact_json(_json_names(row.get("weapon_names_json"))),
        "skills": compact_json(_json_names(row.get("skill_names_json"))),
        "equipment": compact_json(_json_names(row.get("equipment_names_json"))),
    }


def _swc_category_payload(row: Mapping[str, Any]) -> dict[str, bool]:
    return {
        "Premium Weapons": _has_premium_weapon_category(row),
        "Good Weapons": _has_good_weapon(row),
        "Ok Weapons": _has_ok_weapon(row),
        "Ok Sniper Rifles": _has_ok_sniper_rifle(row),
        "Non-Standard Deployables": _has_non_standard_deployable(row),
        "Borderline Weapons": _has_borderline_weapon(row),
        "Deployed": _has_deployed(row),
        "Hidden": _has_hidden(row),
        "Mobile": _has_mobile(row),
        "Specialist": _has_specialist(row),
        "High Martial Arts": _has_high_martial_arts(row),
        "Vision Control": _has_vision_control(row),
        "Mimetism": _has_mimetism(row),
        "Basic Types": _is_basic_type(row),
        "Premium Types": _is_premium_type(row),
        "Minelayer": _has_minelayer(row),
        "Chain Of Command": _has_loadout_phrase(row, "Chain of Command"),
    }


@dataclass(frozen=True)
class PointModelArtifacts:
    source_rows: list[Mapping[str, Any]]
    occurrence_rows: list[Mapping[str, Any]]
    training_outlier_keys: set[tuple[Any, ...]]
    points: list[float | None]
    chassis_feature_rows: list[dict[str, float]]
    loadout_feature_rows: list[dict[str, float]]
    family_indices: dict[tuple[Any, ...], list[int]]
    baseline_index_by_family: dict[tuple[Any, ...], int]
    baseline_points_by_family: dict[tuple[Any, ...], float | None]
    baseline_loadout_by_family: dict[tuple[Any, ...], Mapping[str, float]]
    loadout_delta_rows: list[dict[str, float]]
    combined_feature_rows: list[dict[str, float]]
    source_feature_rows: list[dict[str, float]]
    counts: Counter[str]
    fit_counts: Counter[str]
    unique_unit_counts: Counter[str]
    zero_feature_keys: set[str]
    chassis_coefficients: dict[str, float]
    loadout_coefficients: dict[str, float]
    point_coefficients: dict[str, float]
    predicted_chassis_values: np.ndarray
    predicted_loadout_values: np.ndarray
    predicted_points: np.ndarray


@dataclass(frozen=True)
class DirectPointModelArtifacts:
    feature_keys: tuple[str, ...]
    feature_scales: np.ndarray
    coefficients: np.ndarray


def _baseline_index_for_family(
    indices: Sequence[int],
    rows: Sequence[Mapping[str, Any]],
    loadout_feature_rows: Sequence[Mapping[str, float]],
    points: Sequence[float | None],
    *,
    excluded_indices: set[int] | None = None,
) -> int:
    candidate_indices = [
        index
        for index in indices
        if excluded_indices is None or index not in excluded_indices
    ]
    if not candidate_indices:
        candidate_indices = list(indices)
    return min(
        candidate_indices,
        key=lambda item_index: (
            math.inf if points[item_index] is None else float(points[item_index]),
            _baseline_feature_complexity(loadout_feature_rows[item_index]),
            str(rows[item_index].get("option_name") or ""),
        ),
    )


def _baseline_feature_complexity(features: Mapping[str, float]) -> float:
    return sum(
        abs(float(value))
        for key, value in features.items()
        if not key.startswith("loadout:fireteam_score:")
    )


def _fit_point_model_artifacts(
    source_rows: list[Mapping[str, Any]],
    occurrence_rows: list[Mapping[str, Any]],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    training_outlier_keys: set[tuple[Any, ...]] | None = None,
) -> PointModelArtifacts:
    active_training_outlier_keys = set(training_outlier_keys or set())
    chassis_feature_rows, loadout_feature_rows, family_indices = _scoped_family_feature_rows(source_rows)
    points = [_to_float(row.get("points")) for row in source_rows]
    training_outlier_indices = {
        index
        for index, row in enumerate(source_rows)
        if _dedupe_key(row) in active_training_outlier_keys
    }

    baseline_index_by_family: dict[tuple[Any, ...], int] = {
        family: _baseline_index_for_family(
            indices,
            source_rows,
            loadout_feature_rows,
            points,
            excluded_indices=training_outlier_indices,
        )
        for family, indices in family_indices.items()
    }
    baseline_points_by_family = {
        family: points[index]
        for family, index in baseline_index_by_family.items()
    }
    baseline_loadout_by_family = {
        family: loadout_feature_rows[index]
        for family, index in baseline_index_by_family.items()
    }
    loadout_delta_rows = [
        _subtract_features(
            loadout_feature_rows[index],
            baseline_loadout_by_family.get(_family_key(row), {}),
            positive_only=True,
        )
        for index, row in enumerate(source_rows)
    ]
    combined_feature_rows = [
        {**chassis_feature_rows[index], **loadout_delta_rows[index]}
        for index in range(len(source_rows))
    ]
    chassis_count_rows = [
        chassis_feature_rows[index]
        for index in baseline_index_by_family.values()
        if index not in training_outlier_indices
    ]
    loadout_count_rows = [
        loadout_delta_rows[index]
        for index in range(len(source_rows))
        if index not in training_outlier_indices
    ]
    fit_counts = _feature_counter([*chassis_count_rows, *loadout_count_rows])
    source_feature_rows = [
        {**chassis_feature_rows[index], **loadout_feature_rows[index]}
        for index in range(len(source_rows))
    ]
    source_feature_keys = set().union(*(features.keys() for features in source_feature_rows)) if source_feature_rows else set()
    occurrence_chassis_rows, occurrence_loadout_rows, _ = _scoped_family_feature_rows(occurrence_rows)
    occurrence_feature_rows = [
        {**chassis_features, **loadout_features}
        for chassis_features, loadout_features in zip(
            occurrence_chassis_rows,
            occurrence_loadout_rows,
            strict=False,
        )
    ]
    unique_unit_counts = Counter(
        {
            key: count
            for key, count in _unique_unit_feature_counter(occurrence_rows, occurrence_feature_rows).items()
            if key in source_feature_keys
        }
    )
    counts = _validated_feature_counts(fit_counts, unique_unit_counts)
    zero_feature_keys = _zero_feature_keys(counts)
    excluded_fit_indices = {
        index
        for index, features in enumerate(combined_feature_rows)
        if any(key in zero_feature_keys for key in features)
    }

    learned_chassis_keys = sorted(
        key
        for key, count in counts.items()
        if key.startswith("chassis:")
        and key not in zero_feature_keys
        and count >= min_feature_count
    )
    learned_loadout_keys = sorted(
        key
        for key, count in counts.items()
        if key.startswith("loadout:")
        and key not in zero_feature_keys
        and count >= min_feature_count
    )

    chassis_training_indices = [
        baseline_index
        for baseline_index in baseline_index_by_family.values()
        if baseline_index not in training_outlier_indices
        and baseline_index not in excluded_fit_indices
        and points[baseline_index] is not None
    ]
    chassis_non_negative_keys = {key for key in learned_chassis_keys if _is_non_negative_point_feature(key)}
    chassis_coefficients = _fit_feature_model_with_exact_first_backoff(
        [chassis_feature_rows[index] for index in chassis_training_indices],
        [points[index] for index in chassis_training_indices],
        feature_keys=learned_chassis_keys,
        counts=counts,
        ridge_alpha=ridge_alpha,
        non_negative_keys=chassis_non_negative_keys,
    )

    loadout_training_indices = [
        index
        for index, row in enumerate(source_rows)
        if index not in training_outlier_indices
        and index not in excluded_fit_indices
        and points[index] is not None
        and baseline_points_by_family.get(_family_key(row)) is not None
    ]
    loadout_values = [
        None
        if points[index] is None or baseline_points_by_family.get(_family_key(source_rows[index])) is None
        else points[index] - baseline_points_by_family[_family_key(source_rows[index])]
        for index in loadout_training_indices
    ]
    loadout_non_negative_keys = {key for key in learned_loadout_keys if _is_non_negative_point_feature(key)}
    loadout_coefficients = _fit_feature_model_with_exact_first_backoff(
        [loadout_delta_rows[index] for index in loadout_training_indices],
        loadout_values,
        feature_keys=learned_loadout_keys,
        counts=counts,
        ridge_alpha=ridge_alpha,
        non_negative_keys=loadout_non_negative_keys,
    )
    point_coefficients = {**chassis_coefficients, **loadout_coefficients}
    predicted_chassis_values = np.asarray(
        [
            _predict_from_coefficients(chassis_feature_rows[index], chassis_coefficients)
            for index in range(len(source_rows))
        ],
        dtype=float,
    )
    predicted_loadout_values = np.asarray(
        [
            _predict_from_coefficients(loadout_delta_rows[index], loadout_coefficients)
            for index in range(len(source_rows))
        ],
        dtype=float,
    )
    predicted_points = predicted_chassis_values + predicted_loadout_values
    return PointModelArtifacts(
        source_rows=source_rows,
        occurrence_rows=occurrence_rows,
        training_outlier_keys=active_training_outlier_keys,
        points=points,
        chassis_feature_rows=chassis_feature_rows,
        loadout_feature_rows=loadout_feature_rows,
        family_indices=family_indices,
        baseline_index_by_family=baseline_index_by_family,
        baseline_points_by_family=baseline_points_by_family,
        baseline_loadout_by_family=baseline_loadout_by_family,
        loadout_delta_rows=loadout_delta_rows,
        combined_feature_rows=combined_feature_rows,
        source_feature_rows=source_feature_rows,
        counts=counts,
        fit_counts=fit_counts,
        unique_unit_counts=unique_unit_counts,
        zero_feature_keys=zero_feature_keys,
        chassis_coefficients=chassis_coefficients,
        loadout_coefficients=loadout_coefficients,
        point_coefficients=point_coefficients,
        predicted_chassis_values=predicted_chassis_values,
        predicted_loadout_values=predicted_loadout_values,
        predicted_points=predicted_points,
    )


def _sample_confidence(sample_count: int) -> str:
    if sample_count < 5:
        return "low"
    if sample_count < 15:
        return "medium_low"
    if sample_count < 40:
        return "medium"
    return "strong"


def _downgrade_confidence(confidence: str) -> str:
    order = ["low", "medium_low", "medium", "medium_high", "strong"]
    try:
        index = order.index(confidence)
    except ValueError:
        return "low"
    return order[max(0, index - 1)]


def _expectation_label(residual: float | None, threshold: float = POINT_EXPECTATION_THRESHOLD) -> str:
    flag = _cost_flag(residual, threshold)
    if flag == "over_expected":
        return "above_model_expectation"
    if flag == "under_expected":
        return "below_model_expectation"
    if flag == "near_expected":
        return "near_model_expectation"
    return "unknown"


def _feature_delta_payload(feature_delta: Mapping[str, float]) -> str:
    return compact_json(
        [
            {
                "feature_key": _unscoped_feature_key(key),
                "delta": float(value),
            }
            for key, value in sorted(feature_delta.items())
            if value
        ]
    )


def _positive_delta_keys(feature_delta: Mapping[str, float], prefix: str) -> list[str]:
    return [
        key
        for key, value in feature_delta.items()
        if value > 0 and key.startswith(prefix)
    ]


def _negative_delta_keys(feature_delta: Mapping[str, float], prefix: str) -> list[str]:
    return [
        key
        for key, value in feature_delta.items()
        if value < 0 and key.startswith(prefix)
    ]


def _changed_delta_keys(feature_delta: Mapping[str, float], prefix: str) -> list[str]:
    return [
        key
        for key, value in feature_delta.items()
        if value and key.startswith(prefix)
    ]


def _pairwise_visible_change_count(feature_delta: Mapping[str, float]) -> int:
    positive_weapon_keys = _positive_delta_keys(feature_delta, "loadout:exact_weapon:")
    negative_weapon_keys = _negative_delta_keys(feature_delta, "loadout:exact_weapon:")
    weapon_count = max(len(positive_weapon_keys), len(negative_weapon_keys))
    if not weapon_count:
        weapon_count = len(
            [
                key
                for prefix in (
                    "loadout:primary_weapon:",
                    "loadout:secondary_weapon:",
                    "loadout:weapon:",
                )
                for key in _positive_delta_keys(feature_delta, prefix)
            ]
        )
    equipment_keys = _changed_delta_keys(feature_delta, "loadout:equipment:")
    skill_keys = _changed_delta_keys(feature_delta, "loadout:skill:")
    flag_keys = _changed_delta_keys(feature_delta, "loadout:flag:")
    peripheral_keys = [
        key
        for key in _changed_delta_keys(feature_delta, "loadout:peripheral:")
        if key.endswith(":has_peripheral")
    ]
    exact_change_count = (
        weapon_count
        + len(equipment_keys)
        + len(skill_keys)
        + len(flag_keys)
        + len(peripheral_keys)
    )
    if exact_change_count:
        return exact_change_count
    broad_positive_keys = [
        key
        for key, value in feature_delta.items()
        if value > 0
        and (
            key.startswith("loadout:ammo:")
            or key.startswith("loadout:weapon_role:")
            or key.startswith("loadout:weapon_family:")
            or key.startswith("loadout:equipment_role:")
            or key.startswith("loadout:skill_role:")
            or key.startswith("loadout:skill_level:")
            or key.startswith("loadout:skill_level_flag:")
        )
    ]
    return 1 if broad_positive_keys else 0


def _top_contributors(
    features: Mapping[str, float],
    coefficients: Mapping[str, float],
    *,
    positive: bool,
    limit: int = 5,
) -> str:
    contributions = [
        {
            "feature_key": _unscoped_feature_key(key),
            "points": float(value) * float(coefficients.get(key, 0.0)),
        }
        for key, value in features.items()
        if coefficients.get(key, 0.0)
    ]
    if positive:
        contributions = [row for row in contributions if row["points"] > 0]
        contributions.sort(key=lambda row: row["points"], reverse=True)
    else:
        contributions = [row for row in contributions if row["points"] < 0]
        contributions.sort(key=lambda row: row["points"])
    return compact_json(contributions[:limit])


def _model_disagreement(values: Sequence[float | None]) -> float | None:
    finite_values = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if len(finite_values) < 2:
        return None
    return max(finite_values) - min(finite_values)


def _pairwise_adjusted_point_predictions(
    rows: list[Mapping[str, Any]],
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
) -> np.ndarray:
    additive_predictions = _predict_rows_with_point_model(rows, point_model)
    if not pairwise_coefficients:
        return additive_predictions

    chassis_rows, loadout_rows, family_indices = _scoped_family_feature_rows(rows)
    empty_points: list[float | None] = [None] * len(rows)
    baseline_index_by_family = {
        family: _baseline_index_for_family(indices, rows, loadout_rows, empty_points)
        for family, indices in family_indices.items()
    }
    baseline_loadout_by_family = {
        family: loadout_rows[index]
        for family, index in baseline_index_by_family.items()
    }
    loadout_delta_rows = [
        _subtract_features(
            loadout_rows[index],
            baseline_loadout_by_family.get(_family_key(row), {}),
            positive_only=True,
        )
        for index, row in enumerate(rows)
    ]

    predictions: list[float] = []
    for index, row in enumerate(rows):
        family = _family_key(row)
        if len(family_indices.get(family, ())) < 2:
            predictions.append(float(additive_predictions[index]))
            continue
        baseline_index = baseline_index_by_family[family]
        baseline_prediction = _predict_from_coefficients(chassis_rows[baseline_index], point_model.chassis_coefficients)
        pairwise_delta = _predict_from_coefficients(loadout_delta_rows[index], pairwise_coefficients)
        predictions.append(baseline_prediction + pairwise_delta)
    return np.asarray(predictions, dtype=float)


def _pairwise_blend_weight(family_size: int, changed_feature_count: int) -> float:
    if family_size < 2:
        return 0.0
    if changed_feature_count <= 1 and family_size >= 4:
        return 0.50
    if changed_feature_count <= 1:
        return 0.40
    if changed_feature_count == 2:
        return 0.25
    return 0.10


def _pairwise_blend_weights(rows: list[Mapping[str, Any]]) -> np.ndarray:
    _, loadout_rows, family_indices = _scoped_family_feature_rows(rows)
    empty_points: list[float | None] = [None] * len(rows)
    baseline_index_by_family = {
        family: _baseline_index_for_family(indices, rows, loadout_rows, empty_points)
        for family, indices in family_indices.items()
    }
    baseline_loadout_by_family = {
        family: loadout_rows[index]
        for family, index in baseline_index_by_family.items()
    }
    weights: list[float] = []
    for index, row in enumerate(rows):
        family = _family_key(row)
        loadout_delta = _subtract_features(
            loadout_rows[index],
            baseline_loadout_by_family.get(family, {}),
            positive_only=True,
        )
        changed_count = _pairwise_visible_change_count(loadout_delta)
        weights.append(
            min(
                1.0,
                _pairwise_blend_weight(len(family_indices.get(family, ())), changed_count)
                * POINT_PAIRWISE_BLEND_SCALE,
            )
        )
    return np.asarray(weights, dtype=float)


def _base_blended_point_predictions(
    rows: list[Mapping[str, Any]],
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
) -> np.ndarray:
    additive_predictions = _predict_rows_with_point_model(rows, point_model)
    pairwise_predictions = _pairwise_adjusted_point_predictions(rows, point_model, pairwise_coefficients)
    weights = _pairwise_blend_weights(rows)
    return (1.0 - weights) * additive_predictions + weights * pairwise_predictions


def _residual_contains_phrase(values: Sequence[str], *phrases: str) -> bool:
    return any(_contains_phrase(values, phrase) for phrase in phrases)


def _point_residual_has_marker_state(row: Mapping[str, Any]) -> bool:
    skills = _json_names(row.get("skill_names_json"))
    return bool(_to_bool(row.get("deploys_as_marker"))) or _residual_contains_phrase(
        skills,
        "Camouflage",
        "Hidden Deployment",
        "Impersonation",
        "Decoy",
    )


def _point_residual_is_skirmisher(row: Mapping[str, Any]) -> bool:
    skills = _json_names(row.get("skill_names_json"))
    return _point_residual_has_marker_state(row) or _residual_contains_phrase(
        skills,
        "Infiltration",
        "Forward Deployment",
        "Minelayer",
    )


def _point_residual_is_specialist_support(row: Mapping[str, Any]) -> bool:
    values = [*_json_names(row.get("skill_names_json")), *_json_names(row.get("equipment_names_json"))]
    return bool(_to_bool(row.get("is_specialist"))) or _residual_contains_phrase(
        values,
        "Doctor",
        "Paramedic",
        "Engineer",
        "Forward Observer",
        "Specialist Operative",
        "Hacking Device",
        "Killer Hacking Device",
        "EVO Hacking Device",
        "MediKit",
        "GizmoKit",
        "Sensor",
        "TinBot",
    )


def _point_residual_is_aro_piece(row: Mapping[str, Any]) -> bool:
    values = [*_json_names(row.get("skill_names_json")), *_json_names(row.get("weapon_names_json"))]
    return _residual_contains_phrase(
        values,
        "Total Reaction",
        "Neurocinetics",
        "Missile Launcher",
        "Heavy Rocket Launcher",
        "MULTI Sniper",
        "Feuerbach",
        "Flash Pulse",
    )


def _point_residual_is_pure_gunfighter(row: Mapping[str, Any]) -> bool:
    weapons = _json_names(row.get("weapon_names_json"))
    return _residual_contains_phrase(
        weapons,
        "Heavy Machine Gun",
        "Spitfire",
        "Red Fury",
        "Mk12",
        "Feuerbach",
        "Sniper Rifle",
        "Missile Launcher",
    )


def _point_residual_is_basic_line_infantry(row: Mapping[str, Any]) -> bool:
    unit_type = str(row.get("type") or "").strip().upper()
    classification = _normalize_text(row.get("classification") or row.get("category"))
    return (
        unit_type == "LI"
        and ("line troop" in classification or "garrison" in classification)
        and not _point_residual_is_specialist_support(row)
        and not _point_residual_is_skirmisher(row)
    )


def _point_residual_correction_key(row: Mapping[str, Any]) -> tuple[str, str] | None:
    unit_type = str(row.get("type") or "").strip().upper()
    if unit_type in {"TAG", "REM", "HI", "VH"}:
        return ("type", unit_type)
    skills = _json_names(row.get("skill_names_json"))
    weapons = _json_names(row.get("weapon_names_json"))
    if _contains_phrase(skills, "Camouflage") or _contains_phrase(skills, "Infiltration"):
        return ("role", "marker_skirmisher")
    if _to_bool(row.get("is_irregular")) and _to_bool(row.get("is_impetuous")):
        return ("role", "warband_like")
    if _contains_phrase(weapons, "Heavy Machine Gun") or _contains_phrase(weapons, "Spitfire"):
        return ("role", "active_gun")
    if _point_residual_is_aro_piece(row):
        return ("profile_class", "aro_piece")
    if _point_residual_is_pure_gunfighter(row):
        return ("profile_class", "pure_gunfighter")
    if _point_residual_is_specialist_support(row):
        return ("profile_class", "specialist_support")
    if _point_residual_is_skirmisher(row):
        return ("profile_class", "skirmisher_marker")
    if _point_residual_is_basic_line_infantry(row):
        return ("profile_class", "basic_line_infantry")
    return None


def _point_residual_corrections(
    rows: Sequence[Mapping[str, Any]],
    actual_values: Sequence[float | None],
    predicted_values: Sequence[float],
) -> dict[tuple[str, str], float]:
    residuals_by_key: dict[tuple[str, str], list[float]] = {}
    for row, actual, predicted in zip(rows, actual_values, predicted_values, strict=False):
        key = _point_residual_correction_key(row)
        if key is None or actual is None or not math.isfinite(float(predicted)):
            continue
        residuals_by_key.setdefault(key, []).append(float(actual) - float(predicted))

    corrections: dict[tuple[str, str], float] = {}
    for key, residuals in residuals_by_key.items():
        if len(residuals) < POINT_RESIDUAL_CORRECTION_MIN_COUNT:
            continue
        median_residual = float(np.median(residuals))
        shrunk_residual = median_residual * (
            len(residuals) / (len(residuals) + POINT_RESIDUAL_CORRECTION_SHRINK_K)
        )
        corrections[key] = max(
            -POINT_RESIDUAL_CORRECTION_CAP,
            min(POINT_RESIDUAL_CORRECTION_CAP, shrunk_residual),
        )
    return corrections


def _apply_point_residual_corrections(
    rows: Sequence[Mapping[str, Any]],
    predicted_values: np.ndarray,
    corrections: Mapping[tuple[str, str], float],
) -> np.ndarray:
    if not corrections:
        return predicted_values
    return np.asarray(
        [
            float(value) + corrections.get(_point_residual_correction_key(row), 0.0)
            for row, value in zip(rows, predicted_values, strict=False)
        ],
        dtype=float,
    )


def _blended_point_predictions(
    rows: list[Mapping[str, Any]],
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
) -> np.ndarray:
    base_predictions = _base_blended_point_predictions(rows, point_model, pairwise_coefficients)
    training_predictions = _base_blended_point_predictions(
        list(point_model.source_rows),
        point_model,
        pairwise_coefficients,
    )
    corrections = _point_residual_corrections(
        point_model.source_rows,
        point_model.points,
        training_predictions,
    )
    return _apply_point_residual_corrections(rows, base_predictions, corrections)


def _troop_type_residual_correction_key(row: Mapping[str, Any]) -> tuple[Any, ...] | None:
    unit_type = row.get("type")
    if _is_missing(unit_type) or not str(unit_type).strip():
        return None
    silhouette = _to_float(row.get("s"))
    silhouette_bucket = "s3plus" if silhouette is not None and silhouette >= 3 else "s_lt3"
    return ("type_s3", str(unit_type).strip(), silhouette_bucket)


def _troop_type_residual_corrections(
    rows: Sequence[Mapping[str, Any]],
    actual_values: Sequence[float | None],
    predicted_values: Sequence[float | None],
) -> dict[tuple[Any, ...], float]:
    residuals_by_key: dict[tuple[Any, ...], list[float]] = {}
    for row, actual, predicted in zip(rows, actual_values, predicted_values, strict=False):
        key = _troop_type_residual_correction_key(row)
        if key is None or actual is None or predicted is None or not math.isfinite(float(predicted)):
            continue
        residuals_by_key.setdefault(key, []).append(float(actual) - float(predicted))

    corrections: dict[tuple[Any, ...], float] = {}
    for key, residuals in residuals_by_key.items():
        shrink = len(residuals) / (len(residuals) + TROOP_TYPE_RESIDUAL_CORRECTION_SHRINK_K)
        correction = float(np.mean(residuals)) * shrink
        corrections[key] = max(
            -TROOP_TYPE_RESIDUAL_CORRECTION_CAP,
            min(TROOP_TYPE_RESIDUAL_CORRECTION_CAP, correction),
        )
    return corrections


def _apply_troop_type_residual_corrections(
    rows: Sequence[Mapping[str, Any]],
    predicted_values: Sequence[float | None],
    corrections: Mapping[tuple[Any, ...], float],
) -> tuple[np.ndarray, np.ndarray]:
    adjusted: list[float] = []
    applied: list[float] = []
    for row, predicted in zip(rows, predicted_values, strict=False):
        predicted_value = 0.0 if predicted is None else float(predicted)
        key = _troop_type_residual_correction_key(row)
        correction = 0.0 if key is None else float(corrections.get(key, 0.0))
        adjusted.append(predicted_value + correction)
        applied.append(correction)
    return np.asarray(adjusted, dtype=float), np.asarray(applied, dtype=float)


def _profile_confidence(
    modeled_features: Sequence[str],
    counts: Mapping[str, int],
    *,
    same_unit_comparison_count: int,
    model_disagreement: float | None,
) -> str:
    sample_count = min((int(counts.get(key, 0)) for key in modeled_features), default=0)
    confidence = _sample_confidence(sample_count)
    if same_unit_comparison_count > 0 and confidence == "medium":
        confidence = "medium_high"
    if model_disagreement is not None and model_disagreement >= 5:
        confidence = _downgrade_confidence(confidence)
    if model_disagreement is not None and model_disagreement >= 8:
        confidence = _downgrade_confidence(confidence)
    return confidence


def _build_pairwise_delta_outputs(
    point_model: PointModelArtifacts,
    *,
    min_feature_count: int,
    ridge_alpha: float,
) -> tuple[pd.DataFrame, dict[str, float], Counter[str]]:
    raw_rows: list[dict[str, Any]] = []
    feature_rows: list[dict[str, float]] = []
    point_deltas: list[float | None] = []
    for family, indices in point_model.family_indices.items():
        valid_indices = [
            index
            for index in indices
            if point_model.points[index] is not None
            and _dedupe_key(point_model.source_rows[index]) not in point_model.training_outlier_keys
        ]
        for left_position, left_index in enumerate(valid_indices):
            for right_index in valid_indices[left_position + 1 :]:
                ordered = sorted(
                    (left_index, right_index),
                    key=lambda index: (
                        float(point_model.points[index] or 0.0),
                        str(point_model.source_rows[index].get("option_name") or ""),
                    ),
                )
                low_index, high_index = ordered
                low_points = point_model.points[low_index]
                high_points = point_model.points[high_index]
                if low_points is None or high_points is None:
                    continue
                feature_delta = _subtract_features(
                    point_model.loadout_feature_rows[high_index],
                    point_model.loadout_feature_rows[low_index],
                    positive_only=False,
                )
                if not feature_delta:
                    continue
                points_delta = float(high_points) - float(low_points)
                feature_rows.append(feature_delta)
                point_deltas.append(points_delta)
                raw_rows.append(
                    {
                        "_feature_delta": feature_delta,
                        "_family_size": len(indices),
                        "unit_family_key": compact_json(family),
                        "unit_id": point_model.source_rows[low_index].get("unit_id"),
                        "isc": point_model.source_rows[low_index].get("isc"),
                        "type": point_model.source_rows[low_index].get("type"),
                        "category": point_model.source_rows[low_index].get("category"),
                        "lower_option_id": point_model.source_rows[low_index].get("option_id"),
                        "lower_unit_option_name": point_model.source_rows[low_index].get("unit_option_name"),
                        "lower_points": low_points,
                        "higher_option_id": point_model.source_rows[high_index].get("option_id"),
                        "higher_unit_option_name": point_model.source_rows[high_index].get("unit_option_name"),
                        "higher_points": high_points,
                        "points_delta": points_delta,
                        "changed_feature_count": _pairwise_visible_change_count(feature_delta),
                        "feature_delta_json": _feature_delta_payload(feature_delta),
                    }
                )

    pairwise_counts = _feature_counter(feature_rows)
    learned_keys = sorted(
        key
        for key, count in pairwise_counts.items()
        if count >= min_feature_count
    )
    pairwise_coefficients = _fit_feature_model(
        feature_rows,
        point_deltas,
        feature_keys=learned_keys,
        counts=pairwise_counts,
        ridge_alpha=ridge_alpha,
        non_negative_keys={key for key in learned_keys if _is_non_negative_point_feature(key)},
    )
    rows: list[dict[str, Any]] = []
    for raw_row in raw_rows:
        feature_delta = raw_row.pop("_feature_delta")
        family_size = int(raw_row.pop("_family_size"))
        predicted_delta = _predict_from_coefficients(feature_delta, pairwise_coefficients)
        residual = float(raw_row["points_delta"]) - predicted_delta
        changed_feature_count = int(raw_row["changed_feature_count"])
        confidence = _sample_confidence(family_size)
        if changed_feature_count > 2:
            confidence = _downgrade_confidence(confidence)
        rows.append(
            {
                **raw_row,
                "pairwise_predicted_delta": predicted_delta,
                "pairwise_delta_residual": residual,
                "pairwise_confidence": confidence,
                "main_warning": "multiple_features_changed" if changed_feature_count > 2 else "",
            }
        )
    columns = [
        "unit_family_key",
        "unit_id",
        "isc",
        "type",
        "category",
        "lower_option_id",
        "lower_unit_option_name",
        "lower_points",
        "higher_option_id",
        "higher_unit_option_name",
        "higher_points",
        "points_delta",
        "pairwise_predicted_delta",
        "pairwise_delta_residual",
        "changed_feature_count",
        "feature_delta_json",
        "pairwise_confidence",
        "main_warning",
    ]
    return (
        pd.DataFrame(rows, columns=columns).sort_values(
            ["isc", "lower_unit_option_name", "higher_unit_option_name"],
            kind="stable",
        ),
        pairwise_coefficients,
        pairwise_counts,
    )


def _point_training_outlier_keys(
    source_rows: list[Mapping[str, Any]],
    occurrence_rows: list[Mapping[str, Any]],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    outlier_percentage: float,
) -> set[tuple[Any, ...]]:
    if outlier_percentage <= 0 or not source_rows:
        return set()

    initial_model = _fit_point_model_artifacts(
        source_rows,
        occurrence_rows,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
    )
    _, pairwise_coefficients, _ = _build_pairwise_delta_outputs(
        initial_model,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
    )
    predicted_points = _blended_point_predictions(
        list(initial_model.source_rows),
        initial_model,
        pairwise_coefficients,
    )
    candidates: list[tuple[float, str, tuple[Any, ...]]] = []
    for index, row in enumerate(initial_model.source_rows):
        actual_points = initial_model.points[index]
        predicted_value = float(predicted_points[index])
        if actual_points is None or actual_points <= 0 or not math.isfinite(predicted_value):
            continue
        absolute_residual_percentage = abs(float(actual_points) - predicted_value) / float(actual_points) * 100.0
        candidates.append(
            (
                absolute_residual_percentage,
                str(row.get("unit_option_name") or row.get("option_name") or ""),
                _dedupe_key(row),
            )
        )

    outlier_count = math.floor(len(candidates) * outlier_percentage / 100.0)
    if outlier_count <= 0:
        return set()

    candidates.sort(key=lambda item: (-item[0], item[1], compact_json(item[2])))
    return {key for _, _, key in candidates[:outlier_count]}


def _fit_point_model_with_outlier_filter(
    source_rows: list[Mapping[str, Any]],
    occurrence_rows: list[Mapping[str, Any]],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    point_training_outlier_percentage: float,
) -> PointModelArtifacts:
    outlier_keys = _point_training_outlier_keys(
        source_rows,
        occurrence_rows,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        outlier_percentage=point_training_outlier_percentage,
    )
    return _fit_point_model_artifacts(
        source_rows,
        occurrence_rows,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        training_outlier_keys=outlier_keys,
    )


def _direct_point_feature_rows(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, float]]:
    feature_rows: list[dict[str, float]] = []
    for row in rows:
        features = dict(row_cost_features(row))
        features[DIRECT_POINT_MODEL_INTERCEPT_KEY] = 1.0
        feature_rows.append(features)
    return feature_rows


def _fit_direct_point_model(
    rows: Sequence[Mapping[str, Any]],
    actual_values: Sequence[float | None] | None = None,
    *,
    ridge_alpha: float = DIRECT_POINT_MODEL_RIDGE_ALPHA,
) -> DirectPointModelArtifacts:
    feature_rows = _direct_point_feature_rows(rows)
    values = list(actual_values) if actual_values is not None else [_to_float(row.get("points")) for row in rows]
    training_feature_rows = [
        features
        for features, value in zip(feature_rows, values, strict=False)
        if value is not None
    ]
    training_values = [value for value in values if value is not None]
    if not training_feature_rows:
        return DirectPointModelArtifacts((), np.asarray([], dtype=float), np.asarray([], dtype=float))

    feature_keys = tuple(sorted(set().union(*(features.keys() for features in training_feature_rows))))
    matrix = _design_matrix(training_feature_rows, feature_keys)
    feature_scales = np.max(np.abs(matrix), axis=0) if matrix.shape[1] else np.asarray([], dtype=float)
    feature_scales[feature_scales == 0] = 1.0
    scaled_matrix = matrix / feature_scales if matrix.shape[1] else matrix
    coefficients, _ = _ridge_fit(
        scaled_matrix,
        training_values,
        ridge_alpha=ridge_alpha,
        non_negative=False,
        base_weights=_direct_point_training_weights(training_values),
    )
    return DirectPointModelArtifacts(feature_keys, feature_scales, coefficients)


def _direct_point_training_weights(values: Sequence[float | None]) -> np.ndarray:
    if not POINT_LOW_POINT_PERCENTAGE_WEIGHTING:
        return np.ones(len(values), dtype=float)
    weights: list[float] = []
    for value in values:
        point_value = 0.0 if value is None else float(value)
        if point_value <= 0:
            weights.append(1.0)
            continue
        weights.append(max(1.0, min(3.0, 20.0 / point_value)))
    return np.asarray(weights, dtype=float)


def _predict_with_direct_point_model(
    rows: Sequence[Mapping[str, Any]],
    model: DirectPointModelArtifacts,
) -> np.ndarray:
    if not model.feature_keys:
        return np.zeros(len(rows), dtype=float)
    feature_rows = _direct_point_feature_rows(rows)
    matrix = _design_matrix(feature_rows, model.feature_keys)
    scaled_matrix = matrix / model.feature_scales
    return np.clip(scaled_matrix @ model.coefficients, 0.0, None)


def _profile_prediction_rows(
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
    final_predictions: Sequence[float] | None = None,
) -> list[dict[str, Any]]:
    additive_predictions = point_model.predicted_points
    pairwise_adjusted_predictions = _pairwise_adjusted_point_predictions(
        list(point_model.source_rows),
        point_model,
        pairwise_coefficients,
    )
    pairwise_blend_weights = _pairwise_blend_weights(list(point_model.source_rows))
    if final_predictions is None:
        final_predictions = _blended_point_predictions(
            list(point_model.source_rows),
            point_model,
            pairwise_coefficients,
        )
    applied_residual_corrections = np.zeros(len(point_model.source_rows), dtype=float)
    residuals_by_family: dict[tuple[Any, ...], list[float]] = {}
    for index, row in enumerate(point_model.source_rows):
        actual_points = point_model.points[index]
        predicted_value = float(final_predictions[index])
        if actual_points is not None and math.isfinite(predicted_value):
            residuals_by_family.setdefault(_family_key(row), []).append(float(actual_points) - predicted_value)
    family_residuals = {
        family: sum(residuals) / len(residuals)
        for family, residuals in residuals_by_family.items()
        if residuals
    }

    rows: list[dict[str, Any]] = []
    for index, row in enumerate(point_model.source_rows):
        family = _family_key(row)
        actual_points = point_model.points[index]
        predicted_value = (
            None
            if not math.isfinite(float(final_predictions[index]))
            else float(final_predictions[index])
        )
        additive_prediction = (
            None
            if not math.isfinite(float(additive_predictions[index]))
            else float(additive_predictions[index])
        )
        pairwise_adjusted_prediction = (
            None
            if not math.isfinite(float(pairwise_adjusted_predictions[index]))
            else float(pairwise_adjusted_predictions[index])
        )
        residual = None if actual_points is None or predicted_value is None else float(actual_points) - predicted_value
        family_residual = family_residuals.get(family)
        loadout_residual = None if residual is None or family_residual is None else residual - family_residual
        modeled_features = [key for key in sorted(point_model.counts) if point_model.combined_feature_rows[index].get(key)]
        same_unit_comparison_count = max(0, len(point_model.family_indices.get(family, ())) - 1)
        pairwise_delta_prediction = (
            _predict_from_coefficients(point_model.loadout_delta_rows[index], pairwise_coefficients)
            if pairwise_coefficients and same_unit_comparison_count
            else None
        )
        baseline_points = point_model.baseline_points_by_family.get(family)
        pairwise_prediction = (
            None
            if pairwise_delta_prediction is None or baseline_points is None
            else float(baseline_points) + float(pairwise_delta_prediction)
        )
        disagreement = _model_disagreement([predicted_value, pairwise_prediction])
        rare_features = [
            _unscoped_feature_key(key)
            for key in modeled_features
            if point_model.counts.get(key, 0) < 15
        ][:5]
        warnings: list[str] = []
        if rare_features:
            warnings.append(f"rare_features:{', '.join(rare_features)}")
        if disagreement is not None and disagreement >= 5:
            warnings.append("model_disagreement_high")
        known_swc_exception = _known_swc_exception_label_value(row)
        peripheral_package = _peripheral_package_estimate(
            row,
            predicted_points=predicted_value,
            parent_features=point_model.combined_feature_rows[index],
            point_coefficients=point_model.point_coefficients,
        )
        rows.append(
            {
                **_identity_payload(row),
                "unit_family_key": compact_json(family),
                "point_training_outlier": _dedupe_key(row) in point_model.training_outlier_keys,
                "swc_exception_point_context": _swc_exception_point_context(known_swc_exception),
                "points": actual_points,
                "predicted_points": predicted_value,
                "additive_predicted_points": additive_prediction,
                "pairwise_adjusted_prediction": pairwise_adjusted_prediction,
                "pairwise_blend_weight": float(pairwise_blend_weights[index]),
                "troop_type_residual_correction": float(applied_residual_corrections[index]),
                **peripheral_package,
                "point_residual": residual,
                "absolute_residual": None if residual is None else abs(residual),
                "absolute_residual_percentage": _absolute_residual_percentage(residual, actual_points),
                "point_cost_flag": _cost_flag(residual, POINT_EXPECTATION_THRESHOLD),
                "point_expectation_label": _expectation_label(residual),
                "estimated_chassis_value": float(point_model.predicted_chassis_values[index]),
                "estimated_loadout_value": float(point_model.predicted_loadout_values[index]),
                "same_unit_pairwise_prediction": pairwise_prediction,
                "same_unit_pairwise_delta_prediction": pairwise_delta_prediction,
                "same_unit_comparison_count": same_unit_comparison_count,
                "unit_family_residual": family_residual,
                "loadout_residual_after_family_adjustment": loadout_residual,
                "model_disagreement": disagreement,
                "lowest_feature_sample_count": min(
                    (int(point_model.counts.get(key, 0)) for key in modeled_features),
                    default=0,
                ),
                "confidence": _profile_confidence(
                    modeled_features,
                    point_model.counts,
                    same_unit_comparison_count=same_unit_comparison_count,
                    model_disagreement=disagreement,
                ),
                "modeled_feature_count": len(modeled_features),
                "modeled_features_json": compact_json(modeled_features),
                "top_positive_contributors_json": _top_contributors(
                    point_model.combined_feature_rows[index],
                    point_model.point_coefficients,
                    positive=True,
                ),
                "top_negative_contributors_json": _top_contributors(
                    point_model.combined_feature_rows[index],
                    point_model.point_coefficients,
                    positive=False,
                ),
                "main_warning": "; ".join(warnings),
            }
        )
    return rows


def _build_profile_prediction_table(
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
    final_predictions: Sequence[float] | None = None,
) -> pd.DataFrame:
    columns = [
        "sectorial",
        "faction",
        "isc",
        "profile_name",
        "option_name",
        "unit_option_name",
        "points",
        "predicted_points",
        "point_residual",
        "absolute_residual",
        "absolute_residual_percentage",
        "point_expectation_label",
        "confidence",
        "known_swc_exception",
        "type",
        "category",
        "point_training_outlier",
        "estimated_chassis_value",
        "estimated_loadout_value",
        "additive_predicted_points",
        "pairwise_adjusted_prediction",
        "pairwise_blend_weight",
        "same_unit_pairwise_prediction",
        "same_unit_pairwise_delta_prediction",
        "same_unit_comparison_count",
        "model_disagreement",
        "peripheral_count",
        "peripheral_actual_points_sum",
        "estimated_parent_without_peripherals",
        "estimated_peripherals_value",
        "peripheral_rebate_estimate",
        "actual_peripheral_rebate",
        "peripheral_estimates_json",
        "unit_family_residual",
        "loadout_residual_after_family_adjustment",
        "lowest_feature_sample_count",
        "modeled_feature_count",
        "modeled_features_json",
        "top_positive_contributors_json",
        "top_negative_contributors_json",
        "main_warning",
    ]
    return pd.DataFrame(
        _profile_prediction_rows(point_model, pairwise_coefficients, final_predictions=final_predictions),
        columns=columns,
    ).sort_values(
        "absolute_residual",
        key=lambda series: series.fillna(0).abs(),
        ascending=False,
        kind="stable",
    )


def _predict_rows_with_point_model(
    rows: list[Mapping[str, Any]],
    point_model: PointModelArtifacts,
) -> np.ndarray:
    chassis_rows, loadout_rows, family_indices = _scoped_family_feature_rows(rows)
    empty_points: list[float | None] = [None] * len(rows)
    baseline_index_by_family = {
        family: _baseline_index_for_family(indices, rows, loadout_rows, empty_points)
        for family, indices in family_indices.items()
    }
    baseline_loadout_by_family = {
        family: loadout_rows[index]
        for family, index in baseline_index_by_family.items()
    }
    loadout_delta_rows = [
        _subtract_features(
            loadout_rows[index],
            baseline_loadout_by_family.get(_family_key(row), {}),
            positive_only=True,
        )
        for index, row in enumerate(rows)
    ]
    return np.asarray(
        [
            _predict_from_coefficients(chassis_rows[index], point_model.chassis_coefficients)
            + _predict_from_coefficients(loadout_delta_rows[index], point_model.loadout_coefficients)
            for index in range(len(rows))
        ],
        dtype=float,
    )


def _metric_payload(
    actual_values: Sequence[float | None],
    predicted_values: Sequence[float | None],
) -> dict[str, Any]:
    pairs = [
        (float(actual), float(predicted))
        for actual, predicted in zip(actual_values, predicted_values, strict=False)
        if actual is not None and predicted is not None and math.isfinite(float(predicted))
    ]
    if not pairs:
        return {
            "profile_count": 0,
            "mae": None,
            "rmse": None,
            "median_absolute_error": None,
            "average_accuracy_percentage": None,
            "within_1_point_accuracy": None,
            "within_2_points_accuracy": None,
            "within_3_points_accuracy": None,
        }
    absolute_errors = np.asarray([abs(actual - predicted) for actual, predicted in pairs], dtype=float)
    percentage_accuracies = np.asarray(
        [
            max(0.0, 100.0 - (abs(actual - predicted) / actual * 100.0))
            for actual, predicted in pairs
            if actual > 0
        ],
        dtype=float,
    )
    return {
        "profile_count": len(pairs),
        "mae": float(absolute_errors.mean()),
        "rmse": float(math.sqrt(float(np.mean(np.square(absolute_errors))))),
        "median_absolute_error": float(np.median(absolute_errors)),
        "average_accuracy_percentage": None
        if percentage_accuracies.size == 0
        else float(percentage_accuracies.mean()),
        "within_1_point_accuracy": float(np.mean(absolute_errors <= 1.0)),
        "within_2_points_accuracy": float(np.mean(absolute_errors <= 2.0)),
        "within_3_points_accuracy": float(np.mean(absolute_errors <= 3.0)),
    }


def _validation_row(
    validation_name: str,
    split_strategy: str,
    actual_values: Sequence[float | None],
    predicted_values: Sequence[float | None],
    *,
    split_count: int,
    warning: str = "",
) -> dict[str, Any]:
    return {
        "validation_name": validation_name,
        "split_strategy": split_strategy,
        "split_count": split_count,
        **_metric_payload(actual_values, predicted_values),
        "main_warning": warning,
    }


def _group_folds(groups: Sequence[tuple[Any, ...]], max_splits: int = 5) -> list[set[tuple[Any, ...]]]:
    group_counts = Counter(groups)
    split_count = min(max_splits, len(group_counts))
    if split_count < 2:
        return []
    fold_groups: list[set[tuple[Any, ...]]] = [set() for _ in range(split_count)]
    fold_sizes = [0 for _ in range(split_count)]
    for group, count in sorted(group_counts.items(), key=lambda item: (-item[1], compact_json(item[0]))):
        fold_index = min(range(split_count), key=lambda index: (fold_sizes[index], index))
        fold_groups[fold_index].add(group)
        fold_sizes[fold_index] += count
    return fold_groups


def _index_folds_from_groups(
    rows: Sequence[Mapping[str, Any]],
    group_key,
    *,
    max_splits: int = VALIDATION_SPLIT_COUNT,
) -> list[set[int]]:
    groups = [group_key(row) for row in rows]
    fold_groups = _group_folds(groups, max_splits=max_splits)
    return [
        {index for index, group in enumerate(groups) if group in test_groups}
        for test_groups in fold_groups
    ]


def _random_index_folds(row_count: int, *, max_splits: int = VALIDATION_SPLIT_COUNT) -> list[set[int]]:
    split_count = min(max_splits, row_count)
    if split_count < 2:
        return []
    rng = np.random.default_rng(RANDOM_VALIDATION_SEED)
    shuffled_indices = rng.permutation(row_count)
    return [
        {int(index) for index in split if len(split)}
        for split in np.array_split(shuffled_indices, split_count)
        if len(split)
    ]


def _identity_group_key(row: Mapping[str, Any], *columns: str) -> tuple[Any, ...]:
    values = tuple(row.get(column) for column in columns)
    if any(not _is_missing(value) and str(value).strip() for value in values):
        return values
    return ("missing", *columns)


def _large_family_leave_one_index_folds(rows: Sequence[Mapping[str, Any]]) -> list[set[int]]:
    families = [_family_key(row) for row in rows]
    family_counts = Counter(families)
    large_families = [
        family
        for family, count in sorted(
            family_counts.items(),
            key=lambda item: (-item[1], compact_json(item[0])),
        )
        if count >= LEAVE_ONE_LARGE_FAMILY_MIN_PROFILE_COUNT
    ][:LEAVE_ONE_LARGE_FAMILY_MAX_FAMILIES]
    return [
        {index for index, family in enumerate(families) if family == large_family}
        for large_family in large_families
    ]


def _cross_validated_point_predictions(
    source_rows: Sequence[Mapping[str, Any]],
    index_folds: Sequence[set[int]],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    point_training_outlier_percentage: float,
) -> tuple[list[float | None], list[float | None]]:
    all_actual: list[float | None] = []
    all_predicted: list[float | None] = []
    indexed_rows = list(enumerate(source_rows))
    for test_indices in index_folds:
        train_rows = [
            row
            for index, row in indexed_rows
            if index not in test_indices
        ]
        test_rows = [
            row
            for index, row in indexed_rows
            if index in test_indices
        ]
        if not train_rows or not test_rows:
            continue
        train_model = _fit_direct_point_model(
            train_rows,
            ridge_alpha=DIRECT_POINT_MODEL_RIDGE_ALPHA,
        )
        predicted = _predict_with_direct_point_model(test_rows, train_model)
        all_actual.extend(_to_float(row.get("points")) for row in test_rows)
        all_predicted.extend(float(value) for value in predicted)
    return all_actual, all_predicted


def _cross_validation_row_from_folds(
    validation_name: str,
    split_strategy: str,
    source_rows: Sequence[Mapping[str, Any]],
    index_folds: Sequence[set[int]],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    point_training_outlier_percentage: float,
    warning: str = "",
) -> dict[str, Any]:
    if not index_folds:
        return _validation_row(
            validation_name,
            split_strategy,
            [],
            [],
            split_count=0,
            warning=warning or "not_enough_validation_splits",
        )
    actual, predicted = _cross_validated_point_predictions(
        source_rows,
        index_folds,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        point_training_outlier_percentage=point_training_outlier_percentage,
    )
    return _validation_row(
        validation_name,
        split_strategy,
        actual,
        predicted,
        split_count=len(index_folds),
        warning=warning,
    )


def _build_validation_table(
    point_model: PointModelArtifacts,
    pairwise_coefficients: Mapping[str, float],
    *,
    min_feature_count: int,
    ridge_alpha: float,
    point_training_outlier_percentage: float,
    predicted_points: Sequence[float] | None = None,
) -> pd.DataFrame:
    if predicted_points is None:
        predicted_points = _blended_point_predictions(
            list(point_model.source_rows),
            point_model,
            pairwise_coefficients,
        )
    rows = [
        _validation_row(
            "profile_level_training_residual",
            "resubstitution",
            point_model.points,
            predicted_points,
            split_count=1,
            warning="optimistic_training_score",
        )
    ]
    source_rows = point_model.source_rows
    validation_specs = [
        (
            "random_split",
            "RandomKFold(profile)",
            _random_index_folds(len(source_rows)),
            "optimistic_random_profile_split",
        ),
        (
            "grouped_by_unit_family",
            "GroupKFold(unit_family)",
            _index_folds_from_groups(source_rows, _family_key),
            "",
        ),
        (
            "grouped_by_faction",
            "GroupKFold(faction)",
            _index_folds_from_groups(source_rows, lambda row: _identity_group_key(row, "faction_id", "faction")),
            "",
        ),
        (
            "grouped_by_sectorial",
            "GroupKFold(sectorial)",
            _index_folds_from_groups(source_rows, lambda row: _identity_group_key(row, "sectorial_id", "sectorial")),
            "",
        ),
        (
            "leave_one_large_unit_family_out",
            "LeaveOneGroupOut(large_unit_family)",
            _large_family_leave_one_index_folds(source_rows),
            (
                f"large_family_min_profiles={LEAVE_ONE_LARGE_FAMILY_MIN_PROFILE_COUNT};"
                f"max_families={LEAVE_ONE_LARGE_FAMILY_MAX_FAMILIES}"
            ),
        ),
    ]
    for validation_name, split_strategy, index_folds, warning in validation_specs:
        rows.append(
            _cross_validation_row_from_folds(
                validation_name,
                split_strategy,
                source_rows,
                index_folds,
                min_feature_count=min_feature_count,
                ridge_alpha=ridge_alpha,
                point_training_outlier_percentage=point_training_outlier_percentage,
                warning=warning,
            )
        )
    columns = [
        "validation_name",
        "split_strategy",
        "split_count",
        "profile_count",
        "mae",
        "rmse",
        "median_absolute_error",
        "average_accuracy_percentage",
        "within_1_point_accuracy",
        "within_2_points_accuracy",
        "within_3_points_accuracy",
        "main_warning",
    ]
    return pd.DataFrame(rows, columns=columns)


def _residual_pattern_columns() -> list[str]:
    return [
        "pattern_kind",
        "pattern_name",
        "feature_or_combo",
        "profile_count",
        "family_count",
        "faction_count",
        "max_family_share",
        "average_residual",
        "median_residual",
        "average_absolute_residual",
        "average_residual_after_family_adjustment",
        "cross_validated_stability",
        "confidence",
        "interpretation",
    ]


def _append_residual_combo_pattern_rows(
    rows: list[dict[str, Any]],
    source_rows: Sequence[Mapping[str, Any]],
    feature_rows: Sequence[Mapping[str, float]],
    predicted_points: Sequence[float],
) -> None:
    if not source_rows:
        return
    families = [_family_key(row) for row in source_rows]
    fold_groups = _group_folds(families)
    fold_by_family = {
        family: fold_index
        for fold_index, fold in enumerate(fold_groups)
        for family in fold
    }
    residual_rows: list[tuple[Mapping[str, Any], Mapping[str, bool], tuple[Any, ...], float]] = []
    for row, features, predicted in zip(source_rows, feature_rows, predicted_points, strict=False):
        actual = _to_float(row.get("points"))
        if actual is None or not math.isfinite(float(predicted)):
            continue
        residual_rows.append(
            (
                row,
                _residual_mining_flags(row, features),
                _family_key(row),
                float(actual) - float(predicted),
            )
        )

    for combo_name, flag_names in RESIDUAL_MINING_COMBOS:
        matches = [
            (row, family, residual)
            for row, flags, family, residual in residual_rows
            if all(flags.get(flag_name, False) for flag_name in flag_names)
        ]
        profile_count = len(matches)
        if profile_count < RESIDUAL_MINING_MIN_PROFILE_COUNT:
            continue
        residuals = [residual for _, _, residual in matches]
        average_residual = float(np.mean(residuals))
        median_residual = float(np.median(residuals))
        if (
            abs(average_residual) < RESIDUAL_MINING_MIN_AVERAGE_RESIDUAL
            or abs(median_residual) < RESIDUAL_MINING_MIN_MEDIAN_RESIDUAL
            or average_residual * median_residual <= 0
        ):
            continue
        family_counts = Counter(family for _, family, _ in matches)
        family_count = len(family_counts)
        faction_count = len({row.get("faction") for row, _, _ in matches if row.get("faction")})
        max_family_share = max(family_counts.values()) / profile_count
        if (
            family_count < RESIDUAL_MINING_MIN_FAMILY_COUNT
            or faction_count < RESIDUAL_MINING_MIN_FACTION_COUNT
            or max_family_share > RESIDUAL_MINING_MAX_FAMILY_SHARE
        ):
            continue
        sign = 1 if average_residual > 0 else -1
        fold_means = []
        for fold_index in range(len(fold_groups)):
            fold_residuals = [
                residual
                for _, family, residual in matches
                if fold_by_family.get(family) == fold_index
            ]
            if len(fold_residuals) >= 3:
                fold_means.append(float(np.mean(fold_residuals)))
        stable_fold_count = sum(1 for value in fold_means if value * sign > 0)
        if not fold_means or stable_fold_count != len(fold_means):
            continue
        interpretation = (
            "underpredicted_residual_combo"
            if average_residual > 0
            else "overpredicted_residual_combo"
        )
        rows.append(
            {
                "pattern_kind": "residual_combo",
                "pattern_name": combo_name,
                "feature_or_combo": "+".join(flag_names),
                "profile_count": profile_count,
                "family_count": family_count,
                "faction_count": faction_count,
                "max_family_share": max_family_share,
                "average_residual": average_residual,
                "median_residual": median_residual,
                "average_absolute_residual": float(np.mean(np.abs(residuals))),
                "average_residual_after_family_adjustment": None,
                "cross_validated_stability": f"{stable_fold_count}/{len(fold_means)}",
                "confidence": _sample_confidence(profile_count),
                "interpretation": interpretation,
            }
        )


def _build_residual_patterns_table(
    profile_predictions: pd.DataFrame,
    *,
    source_rows: Sequence[Mapping[str, Any]] | None = None,
    feature_rows: Sequence[Mapping[str, float]] | None = None,
    predicted_points: Sequence[float] | None = None,
) -> pd.DataFrame:
    if profile_predictions.empty:
        rows: list[dict[str, Any]] = []
        if source_rows is not None and feature_rows is not None and predicted_points is not None:
            _append_residual_combo_pattern_rows(rows, source_rows, feature_rows, predicted_points)
        return pd.DataFrame(rows, columns=_residual_pattern_columns())
    rows: list[dict[str, Any]] = []
    group_specs = [
        ("unit_family", "isc"),
        ("troop_type", "type"),
    ]
    for pattern_kind, column in group_specs:
        if column not in profile_predictions.columns:
            continue
        for pattern_name, group in profile_predictions.groupby(column, dropna=True, sort=True):
            residuals = pd.to_numeric(group["point_residual"], errors="coerce").dropna()
            family_adjusted = pd.to_numeric(
                group["loadout_residual_after_family_adjustment"],
                errors="coerce",
            ).dropna()
            if residuals.empty:
                continue
            average_residual = float(residuals.mean())
            average_family_adjusted = None if family_adjusted.empty else float(family_adjusted.mean())
            interpretation = "near_model_expectation"
            if average_residual <= -POINT_EXPECTATION_THRESHOLD:
                interpretation = "below_model_expectation_residual_pattern"
            elif average_residual >= POINT_EXPECTATION_THRESHOLD:
                interpretation = "above_model_expectation_residual_pattern"
            rows.append(
                {
                    "pattern_kind": pattern_kind,
                    "pattern_name": str(pattern_name),
                    "feature_or_combo": str(pattern_name),
                    "profile_count": int(len(group)),
                    "family_count": None,
                    "faction_count": None,
                    "max_family_share": None,
                    "average_residual": average_residual,
                    "median_residual": float(residuals.median()),
                    "average_absolute_residual": float(residuals.abs().mean()),
                    "average_residual_after_family_adjustment": average_family_adjusted,
                    "cross_validated_stability": None,
                    "confidence": _sample_confidence(int(len(group))),
                    "interpretation": interpretation,
                }
            )
    if source_rows is not None and feature_rows is not None and predicted_points is not None:
        _append_residual_combo_pattern_rows(rows, source_rows, feature_rows, predicted_points)
    return pd.DataFrame(
        rows,
        columns=_residual_pattern_columns(),
    ).sort_values(
        "average_absolute_residual",
        ascending=False,
        kind="stable",
    )


def _remove_generated_export(path: Path) -> None:
    for stale_path in (path, path.with_suffix(".xlsx")):
        stale_path.unlink(missing_ok=True)


def build_cost_analysis_tables(
    unit_profiles,
    *,
    fireteam_scores=None,
    min_feature_count: int = 1,
    ridge_alpha: float = DEFAULT_COST_RIDGE_ALPHA,
    point_training_outlier_percentage: float = DEFAULT_POINT_TRAINING_OUTLIER_PERCENTAGE,
    feature_merge_groups: Sequence[Sequence[str]] | None = None,
) -> dict[str, Any]:
    if min_feature_count < 1:
        raise ValueError("min_feature_count must be at least 1")
    if ridge_alpha < 0:
        raise ValueError("ridge_alpha cannot be negative")
    if point_training_outlier_percentage < 0 or point_training_outlier_percentage >= 100:
        raise ValueError("point_training_outlier_percentage must be at least 0 and less than 100")

    if fireteam_scores is not None:
        unit_profiles = attach_fireteam_recommendation_scores(unit_profiles, fireteam_scores)

    source_rows = _prepared_source_rows(unit_profiles)
    occurrence_rows = _prepared_source_rows(unit_profiles, exclude_aggregate_rows=False)
    point_model = _fit_point_model_with_outlier_filter(
        source_rows,
        occurrence_rows,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        point_training_outlier_percentage=point_training_outlier_percentage,
    )
    family_indices = point_model.family_indices
    points = point_model.points
    swc = [_to_float(row.get("swc")) for row in source_rows]
    baseline_points_by_family = point_model.baseline_points_by_family
    loadout_delta_rows = point_model.loadout_delta_rows
    combined_feature_rows = point_model.combined_feature_rows
    fit_counts = point_model.fit_counts
    unique_unit_counts = point_model.unique_unit_counts
    counts = point_model.counts
    zero_feature_keys = point_model.zero_feature_keys
    point_coefficients = point_model.point_coefficients
    effective_point_coefficients = {
        key: _clamped_point_feature_estimate(
            key,
            0.0 if key in zero_feature_keys else point_coefficients.get(key, 0.0),
        )
        or 0.0
        for key in counts
    }
    feature_cost_band_estimates = _feature_cost_band_estimates(
        source_rows,
        combined_feature_rows,
        effective_point_coefficients,
    )
    pairwise_delta_df, pairwise_coefficients, pairwise_counts = _build_pairwise_delta_outputs(
        point_model,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
    )
    additive_predicted_points = point_model.predicted_points
    pairwise_adjusted_points = _pairwise_adjusted_point_predictions(source_rows, point_model, pairwise_coefficients)
    pairwise_blend_weights = _pairwise_blend_weights(source_rows)
    direct_point_model = _fit_direct_point_model(
        source_rows,
        points,
        ridge_alpha=DIRECT_POINT_MODEL_RIDGE_ALPHA,
    )
    predicted_points = _predict_with_direct_point_model(source_rows, direct_point_model)
    applied_residual_corrections = np.zeros(len(source_rows), dtype=float)

    feature_estimates = []
    for feature_key in sorted(counts):
        kind, name = _split_feature_key(feature_key)
        band_estimates = feature_cost_band_estimates.get(feature_key, {})
        estimate_row = {
            "feature_key": feature_key,
            "feature_kind": kind,
            "feature_name": name,
            "occurrence_count": counts[feature_key],
            "fit_occurrence_count": fit_counts.get(feature_key, 0),
            "unique_isc_occurrence_count": unique_unit_counts.get(feature_key, 0),
            "occurrence_validation": _occurrence_validation_status(
                fit_counts.get(feature_key, 0),
                unique_unit_counts.get(feature_key, 0),
            ),
            "estimated_points_average": _clamped_point_feature_estimate(
                feature_key,
                band_estimates.get(
                    "estimated_points_average",
                    effective_point_coefficients.get(feature_key, 0.0),
                ),
            ),
            "estimated_points_low_cost_units": _clamped_point_feature_estimate(
                feature_key,
                band_estimates.get("estimated_points_low_cost_units"),
            ),
            "estimated_points_medium_cost_units": _clamped_point_feature_estimate(
                feature_key,
                band_estimates.get("estimated_points_medium_cost_units"),
            ),
            "estimated_points_high_cost_units": _clamped_point_feature_estimate(
                feature_key,
                band_estimates.get("estimated_points_high_cost_units"),
            ),
            "point_coefficient": effective_point_coefficients.get(feature_key, 0.0),
            "average_cost_unit_occurrence_count": band_estimates.get(
                "average_cost_unit_occurrence_count",
                counts[feature_key],
            ),
            "low_cost_unit_occurrence_count": band_estimates.get("low_cost_unit_occurrence_count", 0),
            "medium_cost_unit_occurrence_count": band_estimates.get("medium_cost_unit_occurrence_count", 0),
            "high_cost_unit_occurrence_count": band_estimates.get("high_cost_unit_occurrence_count", 0),
            "same_unit_delta_estimated_points": _clamped_point_feature_estimate(
                feature_key,
                pairwise_coefficients.get(feature_key),
            ),
            "same_unit_delta_sample_count": pairwise_counts.get(feature_key, 0),
            "confidence": _sample_confidence(max(counts[feature_key], pairwise_counts.get(feature_key, 0))),
        }
        feature_estimates.append(estimate_row)

    point_std = _residual_std(points, predicted_points)
    predicted_swc_values: list[float | None] = []
    heuristic_rules: list[list[str]] = []
    for row in source_rows:
        predicted_swc_value, swc_rules = swc_cost_heuristic(row)
        predicted_swc_values.append(predicted_swc_value)
        heuristic_rules.append(swc_rules)

    swc_std = _residual_std(swc, np.asarray(predicted_swc_values, dtype=float))
    combined_rows = []
    point_rows = []
    swc_rows = []
    point_columns = [
        *IDENTITY_COLUMNS,
        "point_training_outlier",
        "swc_exception_point_context",
        "points",
        "predicted_points",
        "additive_predicted_points",
        "pairwise_adjusted_prediction",
        "pairwise_blend_weight",
        "troop_type_residual_correction",
        "peripheral_count",
        "peripheral_actual_points_sum",
        "estimated_parent_without_peripherals",
        "estimated_peripherals_value",
        "estimated_parent_plus_peripherals",
        "peripheral_rebate_estimate",
        "actual_peripheral_rebate",
        "peripheral_estimates_json",
        "point_residual",
        "absolute_residual",
        "absolute_residual_percentage",
        "point_residual_z",
        "point_cost_flag",
        "point_expectation_label",
        "confidence",
        "modeled_feature_count",
        "modeled_features_json",
    ]
    swc_columns = [
        *SWC_EXCEPTION_IDENTITY_COLUMNS,
        "points",
        "swc",
        "predicted_swc",
        "delta_prediction",
        "swc_heuristic_rules_json",
        "valid_heuristic_occurence",
        *SWC_CATEGORY_COLUMNS,
    ]
    combined_columns = [
        *IDENTITY_COLUMNS,
        "point_training_outlier",
        "swc_exception_point_context",
        "points",
        "swc",
        "predicted_points",
        "additive_predicted_points",
        "pairwise_adjusted_prediction",
        "pairwise_blend_weight",
        "troop_type_residual_correction",
        "predicted_swc",
        "peripheral_count",
        "peripheral_actual_points_sum",
        "estimated_parent_without_peripherals",
        "estimated_peripherals_value",
        "estimated_parent_plus_peripherals",
        "peripheral_rebate_estimate",
        "actual_peripheral_rebate",
        "peripheral_estimates_json",
        "point_residual",
        "swc_residual",
        "point_residual_z",
        "swc_residual_z",
        "point_cost_flag",
        "point_expectation_label",
        "swc_cost_flag",
        "confidence",
        "cost_exception_score",
        "modeled_feature_count",
        "modeled_features_json",
        "swc_heuristic_rules_json",
        "valid_heuristic_occurence",
    ]
    heuristic_rule_json_values = [compact_json(rules) for rules in heuristic_rules]
    valid_heuristic_counts: dict[str, int] = {}
    for index, actual_swc in enumerate(swc):
        predicted_swc_value = _zero_near_zero_swc(predicted_swc_values[index])
        swc_residual = _zero_near_zero_swc(
            None if actual_swc is None or predicted_swc_value is None else actual_swc - predicted_swc_value
        )
        if _cost_flag(swc_residual, 0.25) == "near_expected":
            rule_json = heuristic_rule_json_values[index]
            valid_heuristic_counts[rule_json] = valid_heuristic_counts.get(rule_json, 0) + 1

    for index, row in enumerate(source_rows):
        actual_points = points[index]
        actual_swc = swc[index]
        predicted_point_value = (
            None if not math.isfinite(float(predicted_points[index])) else float(predicted_points[index])
        )
        additive_predicted_point_value = (
            None
            if not math.isfinite(float(additive_predicted_points[index]))
            else float(additive_predicted_points[index])
        )
        pairwise_adjusted_point_value = (
            None
            if not math.isfinite(float(pairwise_adjusted_points[index]))
            else float(pairwise_adjusted_points[index])
        )
        predicted_swc_value = predicted_swc_values[index]
        predicted_swc_value = _zero_near_zero_swc(predicted_swc_value)
        point_residual = (
            None
            if actual_points is None or predicted_point_value is None
            else actual_points - predicted_point_value
        )
        swc_residual = _zero_near_zero_swc(
            None if actual_swc is None or predicted_swc_value is None else actual_swc - predicted_swc_value
        )
        point_z = None if point_residual is None or point_std == 0 else point_residual / point_std
        swc_z = None if swc_residual is None or swc_std == 0 else swc_residual / swc_std
        point_flag = _cost_flag(point_residual, POINT_EXPECTATION_THRESHOLD)
        swc_flag = _cost_flag(swc_residual, 0.25)
        modeled_features = [key for key in sorted(counts) if combined_feature_rows[index].get(key)]
        family = _family_key(row)
        same_unit_comparison_count = max(0, len(family_indices.get(family, ())) - 1)
        pairwise_delta_prediction = (
            _predict_from_coefficients(loadout_delta_rows[index], pairwise_coefficients)
            if pairwise_coefficients and same_unit_comparison_count
            else None
        )
        pairwise_prediction = (
            None
            if pairwise_delta_prediction is None or baseline_points_by_family.get(family) is None
            else float(baseline_points_by_family[family]) + float(pairwise_delta_prediction)
        )
        disagreement = _model_disagreement([predicted_point_value, pairwise_prediction])
        confidence = _profile_confidence(
            modeled_features,
            counts,
            same_unit_comparison_count=same_unit_comparison_count,
            model_disagreement=disagreement,
        )
        known_swc_exception = _known_swc_exception_label_value(row)
        peripheral_package = _peripheral_package_estimate(
            row,
            predicted_points=predicted_point_value,
            parent_features=combined_feature_rows[index],
            point_coefficients=point_coefficients,
        )
        combined_row = {
            **_identity_payload(row),
            "point_training_outlier": _dedupe_key(row) in point_model.training_outlier_keys,
            "swc_exception_point_context": _swc_exception_point_context(known_swc_exception),
            "points": actual_points,
            "swc": actual_swc,
            "predicted_points": predicted_point_value,
            "additive_predicted_points": additive_predicted_point_value,
            "pairwise_adjusted_prediction": pairwise_adjusted_point_value,
            "pairwise_blend_weight": float(pairwise_blend_weights[index]),
            "troop_type_residual_correction": float(applied_residual_corrections[index]),
            "predicted_swc": predicted_swc_value,
            **peripheral_package,
            "point_residual": point_residual,
            "absolute_residual": None if point_residual is None else abs(point_residual),
            "absolute_residual_percentage": _absolute_residual_percentage(point_residual, actual_points),
            "swc_residual": swc_residual,
            "point_residual_z": point_z,
            "swc_residual_z": swc_z,
            "point_cost_flag": point_flag,
            "point_expectation_label": _expectation_label(point_residual),
            "swc_cost_flag": swc_flag,
            "confidence": confidence,
            "cost_exception_score": (abs(point_z or 0.0) + abs(swc_z or 0.0)),
            "modeled_feature_count": len(modeled_features),
            "modeled_features_json": compact_json(modeled_features),
            "swc_heuristic_rules_json": heuristic_rule_json_values[index],
            "valid_heuristic_occurence": valid_heuristic_counts.get(
                heuristic_rule_json_values[index],
                0,
            ),
        }
        if point_flag != "near_expected":
            point_rows.append({column: combined_row.get(column) for column in point_columns})
        if swc_flag != "near_expected":
            swc_row = {
                **_swc_identity_payload(row),
                "points": actual_points,
                "swc": actual_swc,
                "predicted_swc": predicted_swc_value,
                "delta_prediction": swc_residual,
                "swc_heuristic_rules_json": heuristic_rule_json_values[index],
                "valid_heuristic_occurence": valid_heuristic_counts.get(
                    heuristic_rule_json_values[index],
                    0,
                ),
                **_swc_category_payload(row),
                "_swc_residual_sort": abs(swc_residual or 0.0),
            }
            swc_rows.append(
                {
                    **{column: swc_row.get(column) for column in swc_columns},
                    "_swc_residual_sort": swc_row["_swc_residual_sort"],
                }
            )
        if point_flag != "near_expected" or swc_flag != "near_expected":
            combined_rows.append({column: combined_row.get(column) for column in combined_columns})

    feature_df = pd.DataFrame(
        _merge_feature_estimates_for_output(
            feature_estimates,
            feature_merge_groups=feature_merge_groups,
        ),
        columns=[
            "feature_key",
            "estimated_points_average",
            "estimated_points_low_cost_units",
            "estimated_points_medium_cost_units",
            "estimated_points_high_cost_units",
            "same_unit_delta_estimated_points",
            "occurrence_count",
            "same_unit_delta_sample_count",
            "confidence",
            "fit_occurrence_count",
            "unique_isc_occurrence_count",
            "occurrence_validation",
        ],
    ).sort_values(
        ["feature_key"],
        kind="stable",
    )
    point_exception_df = pd.DataFrame(point_rows, columns=point_columns).sort_values(
        "point_residual_z",
        key=lambda series: series.fillna(0).abs(),
        ascending=False,
        kind="stable",
    )
    swc_exception_df = pd.DataFrame(swc_rows, columns=[*swc_columns, "_swc_residual_sort"]).sort_values(
        "_swc_residual_sort",
        ascending=False,
        kind="stable",
    ).drop(columns=["_swc_residual_sort"], errors="ignore")
    combined_exception_df = pd.DataFrame(combined_rows, columns=combined_columns).sort_values(
        "cost_exception_score",
        ascending=False,
        kind="stable",
    )
    profile_prediction_df = _build_profile_prediction_table(
        point_model,
        pairwise_coefficients,
        final_predictions=predicted_points,
    )
    validation_df = _build_validation_table(
        point_model,
        pairwise_coefficients,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        point_training_outlier_percentage=point_training_outlier_percentage,
        predicted_points=predicted_points,
    )
    residual_patterns_df = _build_residual_patterns_table(
        profile_prediction_df,
        source_rows=source_rows,
        feature_rows=combined_feature_rows,
        predicted_points=predicted_points,
    )
    return {
        "cost_feature_estimates": feature_df,
        "unit_cost_profile_predictions": profile_prediction_df,
        "unit_cost_pairwise_deltas": pairwise_delta_df,
        "cost_validation": validation_df,
        "cost_residual_patterns": residual_patterns_df,
        "unit_cost_points_exceptions": point_exception_df,
        "unit_cost_swc_exceptions": swc_exception_df,
        "unit_cost_combined_exceptions": combined_exception_df,
    }


def write_cost_analysis_output(
    output_dir: Path,
    tables: Mapping[str, Any],
) -> CostAnalysisSummary:
    output_dir.mkdir(parents=True, exist_ok=True)
    feature_path = output_dir / COST_FEATURE_ESTIMATES_FILENAME
    profile_predictions_path = output_dir / COST_PROFILE_PREDICTIONS_FILENAME
    pairwise_deltas_path = output_dir / COST_PAIRWISE_DELTAS_FILENAME
    validation_path = output_dir / COST_VALIDATION_FILENAME
    residual_patterns_path = output_dir / COST_RESIDUAL_PATTERNS_FILENAME
    point_exception_path = output_dir / COST_POINT_EXCEPTIONS_FILENAME
    swc_exception_path = output_dir / COST_SWC_EXCEPTIONS_FILENAME
    combined_exception_path = output_dir / COST_COMBINED_EXCEPTIONS_FILENAME
    feature_df = tables["cost_feature_estimates"]
    profile_prediction_df = tables["unit_cost_profile_predictions"]
    write_parquet_atomic(feature_path, feature_df)
    write_parquet_atomic(profile_predictions_path, profile_prediction_df)
    _remove_generated_export(pairwise_deltas_path)
    _remove_generated_export(validation_path)
    _remove_generated_export(residual_patterns_path)
    _remove_generated_export(point_exception_path)
    _remove_generated_export(swc_exception_path)
    _remove_generated_export(combined_exception_path)
    return CostAnalysisSummary(
        ok=True,
        output_dir=output_dir,
        feature_row_count=len(feature_df),
        exception_row_count=0,
        feature_estimates_path=feature_path,
        profile_predictions_path=profile_predictions_path,
        pairwise_deltas_path=None,
        validation_path=None,
        residual_patterns_path=None,
        exceptions_path=None,
        profile_prediction_row_count=len(profile_prediction_df),
        pairwise_delta_row_count=0,
        validation_row_count=0,
        residual_pattern_row_count=0,
        point_exception_row_count=0,
        swc_exception_row_count=0,
        combined_exception_row_count=0,
        point_exceptions_path=None,
        swc_exceptions_path=None,
        combined_exceptions_path=None,
    )


def build_cost_analysis_to_output(
    unit_profiles,
    output_dir: Path,
    *,
    fireteam_scores=None,
    min_feature_count: int = 1,
    ridge_alpha: float = DEFAULT_COST_RIDGE_ALPHA,
    point_training_outlier_percentage: float = DEFAULT_POINT_TRAINING_OUTLIER_PERCENTAGE,
    feature_merge_groups: Sequence[Sequence[str]] | None = None,
) -> CostAnalysisSummary:
    tables = build_cost_analysis_tables(
        unit_profiles,
        fireteam_scores=fireteam_scores,
        min_feature_count=min_feature_count,
        ridge_alpha=ridge_alpha,
        point_training_outlier_percentage=point_training_outlier_percentage,
        feature_merge_groups=feature_merge_groups,
    )
    return write_cost_analysis_output(output_dir, tables)
