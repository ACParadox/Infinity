from __future__ import annotations

import json
import math
from collections import Counter

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
pytest.importorskip("openpyxl")

from infinity_army_tools_python.cost_analysis import (  # noqa: E402
    COST_COMBINED_EXCEPTIONS_FILENAME,
    COST_FEATURE_ESTIMATES_FILENAME,
    COST_PAIRWISE_DELTAS_FILENAME,
    COST_POINT_EXCEPTIONS_FILENAME,
    COST_PROFILE_PREDICTIONS_FILENAME,
    COST_RESIDUAL_PATTERNS_FILENAME,
    COST_SWC_EXCEPTIONS_FILENAME,
    COST_VALIDATION_FILENAME,
    DEFAULT_COST_RIDGE_ALPHA,
    DEFAULT_POINT_TRAINING_OUTLIER_PERCENTAGE,
    POINT_PAIRWISE_BLEND_SCALE,
    ROBUST_HUBER_C,
    _blended_point_predictions,
    _build_pairwise_delta_outputs,
    _clamped_point_feature_estimate,
    _dedupe_key,
    _direct_point_training_weights,
    _display_feature_key,
    _family_key,
    _feature_cost_band_estimates,
    _fit_feature_model_with_exact_first_backoff,
    _fit_point_model_artifacts,
    _is_non_negative_point_feature,
    _is_non_positive_point_feature,
    _merge_feature_estimates_for_output,
    _point_residual_corrections,
    _point_training_outlier_keys,
    _prepared_source_rows,
    attach_cost_bloat_scores,
    attach_fireteam_recommendation_scores,
    build_cost_analysis_tables,
    build_cost_analysis_to_output,
    row_cost_features,
    swc_cost_heuristic,
    swc_profile_category_flags,
)


def test_cost_feature_display_normalizes_continous_damage_typo() -> None:
    assert _display_feature_key(["skill:BS Attack [Continous Damage]"]) == (
        "skill:BS Attack [Continuous Damage]"
    )
    assert _display_feature_key(
        ["skill:BS Attack [AP]", "skill:BS Attack [Continous Damage]"]
    ) == "skill:BS Attack [AP | Continuous Damage]"


def unit_profiles_df():
    return pd.DataFrame(
        [
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 1,
                "isc": "Fusiliers",
                "profile_id": 10,
                "profile_name": "Fusilier",
                "option_id": 100,
                "option_name": "FUSILIER",
                "unit_option_name": "FUSILIER [Combi Rifle]",
                "type": "LI",
                "category": "Line Troops",
                "move_first": 4,
                "move_second": 4,
                "cc": 13,
                "bs": 12,
                "ph": 10,
                "wip": 12,
                "arm": 0,
                "bts": 0,
                "w": 1,
                "s": 2,
                "ava": 5,
                "points": 10,
                "swc": 0.0,
                "is_structure": False,
                "is_irregular": False,
                "is_impetuous": False,
                "has_cube": True,
                "is_hackable": False,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps([]),
                "fireteams_json": json.dumps([{"fireteam_name": "Core"}]),
            },
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 2,
                "isc": "Orc Troops",
                "profile_id": 20,
                "profile_name": "ORC",
                "option_id": 200,
                "option_name": "ORC Hacker",
                "unit_option_name": "ORC Hacker [Combi Rifle]",
                "type": "HI",
                "category": "Heavy Infantry",
                "move_first": 4,
                "move_second": 4,
                "cc": 16,
                "bs": 14,
                "ph": 14,
                "wip": 13,
                "arm": 4,
                "bts": 3,
                "w": 2,
                "s": 2,
                "ava": 2,
                "points": 36,
                "swc": 0.5,
                "is_structure": False,
                "is_irregular": False,
                "is_impetuous": False,
                "has_cube": True,
                "is_hackable": True,
                "is_specialist": True,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular", "Hacker"]),
                "equipment_names_json": json.dumps(["Hacking Device"]),
                "has_vision_control": json.dumps([]),
                "fireteams_json": json.dumps([{"fireteam_name": "Core"}]),
            },
            {
                "sectorial_id": 301,
                "sectorial": "Vanilla Ariadna",
                "faction_id": 301,
                "faction": "Ariadna",
                "unit_id": 3,
                "isc": "Veteran Kazaks",
                "profile_id": 30,
                "profile_name": "Veteran Kazak",
                "option_id": 300,
                "option_name": "AP HMG",
                "unit_option_name": "Veteran Kazak [AP Heavy Machine Gun]",
                "type": "HI",
                "category": "Veteran Troops",
                "move_first": 4,
                "move_second": 4,
                "cc": 17,
                "bs": 13,
                "ph": 13,
                "wip": 13,
                "arm": 4,
                "bts": 3,
                "w": 2,
                "s": 2,
                "ava": 1,
                "points": 42,
                "swc": 1.5,
                "is_structure": False,
                "is_irregular": True,
                "is_impetuous": True,
                "has_cube": False,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["AP Heavy Machine Gun"]),
                "skill_names_json": json.dumps(["Veteran"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps(["Smoke Grenades"]),
                "fireteams_json": json.dumps([]),
            },
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 4,
                "isc": "Squalos",
                "profile_id": 40,
                "profile_name": "Squalo",
                "option_id": 400,
                "option_name": "SQUALO HMG",
                "unit_option_name": "SQUALO HMG [Heavy Machine Gun]",
                "type": "TAG",
                "category": "Mechanized Troops",
                "move_first": 6,
                "move_second": 4,
                "cc": 18,
                "bs": 15,
                "ph": 17,
                "wip": 12,
                "arm": 8,
                "bts": 6,
                "w": 3,
                "s": 7,
                "ava": 1,
                "points": 78,
                "swc": 2.0,
                "is_structure": True,
                "is_irregular": False,
                "is_impetuous": False,
                "has_cube": False,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
                "skill_names_json": json.dumps(["Tactical Awareness"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps([]),
                "fireteams_json": json.dumps([]),
            },
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 5,
                "isc": "Zero Cost Peripheral",
                "profile_id": 50,
                "profile_name": "Zero Cost Peripheral",
                "option_id": 500,
                "option_name": "ZERO COST",
                "unit_option_name": "ZERO COST [Unique Free Rifle]",
                "type": "REM",
                "category": "Support Troops",
                "move_first": 4,
                "move_second": 4,
                "cc": 10,
                "bs": 10,
                "ph": 10,
                "wip": 10,
                "arm": 0,
                "bts": 0,
                "w": 1,
                "s": 1,
                "ava": 1,
                "points": 0,
                "swc": 0.0,
                "is_structure": True,
                "is_irregular": True,
                "is_impetuous": True,
                "has_cube": False,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Unique Free Rifle"]),
                "skill_names_json": json.dumps(["Unique Free Skill"]),
                "equipment_names_json": json.dumps(["Unique Free Gear"]),
                "has_vision_control": json.dumps(["White Noise"]),
                "fireteams_json": json.dumps([]),
            },
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 2,
                "isc": "Orc Troops",
                "profile_id": 20,
                "profile_name": "ORC",
                "option_id": 201,
                "option_name": "ORC",
                "unit_option_name": "ORC [Combi Rifle]",
                "type": "HI",
                "category": "Heavy Infantry",
                "move_first": 4,
                "move_second": 4,
                "cc": 16,
                "bs": 14,
                "ph": 14,
                "wip": 13,
                "arm": 4,
                "bts": 3,
                "w": 2,
                "s": 2,
                "ava": 2,
                "points": 32,
                "swc": 0.0,
                "is_structure": False,
                "is_irregular": False,
                "is_impetuous": False,
                "has_cube": True,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps([]),
                "fireteams_json": json.dumps([{"fireteam_name": "Core"}]),
            },
            {
                "sectorial_id": 101,
                "sectorial": "Vanilla PanOceania",
                "faction_id": 101,
                "faction": "PanOceania",
                "unit_id": 2,
                "isc": "Orc Troops",
                "profile_id": 20,
                "profile_name": "ORC",
                "option_id": 202,
                "option_name": "ORC HMG",
                "unit_option_name": "ORC HMG [Heavy Machine Gun]",
                "type": "HI",
                "category": "Heavy Infantry",
                "move_first": 4,
                "move_second": 4,
                "cc": 16,
                "bs": 14,
                "ph": 14,
                "wip": 13,
                "arm": 4,
                "bts": 3,
                "w": 2,
                "s": 2,
                "ava": 2,
                "points": 42,
                "swc": 1.5,
                "is_structure": False,
                "is_irregular": False,
                "is_impetuous": False,
                "has_cube": True,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps([]),
                "fireteams_json": json.dumps([{"fireteam_name": "Core"}]),
            },
        ]
    )


def test_row_cost_features_extracts_profile_option_and_context_features() -> None:
    features = row_cost_features(unit_profiles_df().iloc[1].to_dict())

    assert "loadout:weapon:Combi Rifle" not in features
    assert "loadout:skill:Hacker" not in features
    assert features["loadout:equipment:Hacking Device"] == 1.0
    assert features["loadout:flag:specialist"] == 1.0
    assert features["chassis:type:HI"] == 1.0
    assert features["chassis:attribute:bs_above_10"] == 4
    assert features["chassis:attribute:cc_above_10"] == 6
    assert features["chassis:attribute:ph_above_10"] == 4
    assert features["chassis:attribute:wip_above_10"] == 3
    assert features["chassis:attribute:arm"] == 4
    assert features["chassis:attribute:bts_plus_1"] == 3
    assert features["chassis:attribute:vita_or_str_above_1"] == 1
    assert features["chassis:attribute:move_first4"] == 1.0
    assert features["chassis:attribute:move_total8"] == 1.0
    assert "chassis:attribute:move_first" not in features
    assert "chassis:attribute:move_second" not in features
    assert not any(key.startswith("chassis:attribute_raw:") for key in features)
    assert "chassis:attribute:ava" not in features
    assert "base:intercept" not in features
    assert "chassis:flag:hackable" not in features
    assert "chassis:flag:cube" not in features
    assert not any(key.startswith("chassis:category:") for key in features)
    assert not any(key.startswith("fireteam:") for key in features)
    assert not any(key.startswith("vision_control:") for key in features)
    assert not any(key.startswith("faction:") for key in features)
    assert not any(key.startswith("sectorial:") for key in features)


def test_silhouette_features_emit_only_when_unusual_for_type() -> None:
    tag = unit_profiles_df().iloc[3].to_dict()
    tag["type"] = "TAG"
    tag["s"] = 6
    assert row_cost_features(tag)["chassis:silhouette:smaller_than_expected"] == 1.0

    standard_tag = dict(tag)
    standard_tag["s"] = 7
    assert not any(key.startswith("chassis:silhouette:") for key in row_cost_features(standard_tag))

    vh = unit_profiles_df().iloc[3].to_dict()
    vh["type"] = "VH"
    vh["s"] = 4
    assert not any(key.startswith("chassis:silhouette:") for key in row_cost_features(vh))

    rem = unit_profiles_df().iloc[3].to_dict()
    rem["type"] = "REM"
    rem["category"] = "Remote"
    rem["s"] = 3
    assert not any(key.startswith("chassis:silhouette:") for key in row_cost_features(rem))

    baggage = dict(rem)
    baggage["category"] = "Baggage Remote"
    baggage["s"] = 4
    assert not any(key.startswith("chassis:silhouette:") for key in row_cost_features(baggage))


def test_fireteam_recommendation_scores_attach_to_matching_unit_profiles() -> None:
    unit_profiles = unit_profiles_df().iloc[:2].copy()
    fireteam_scores = pd.DataFrame(
        [
            {
                "Sectorial name": "Vanilla PanOceania",
                "fireteam type": "duo",
                "FT score": 5.5,
                "FT unit 1": "FUSILIER [Combi Rifle] - FT Bonus, cheap support",
                "FT unit 2": "ORC Hacker [Combi Rifle] - specialist, tinbot",
            },
            {
                "Sectorial name": "Vanilla PanOceania",
                "fireteam type": "core",
                "FT score": 8.25,
                "FT unit 1": "FUSILIER [Combi Rifle] - FT Bonus",
                "FT unit 2": "FUSILIER [Combi Rifle] - FT Bonus",
                "FT unit 3": (
                    "ORC Hacker [Combi Rifle] - specialist, tinbot, active attack piece, "
                    "high-burst active, secondary active, cheap utility specialist, "
                    "cheap vision control, sensor"
                ),
            },
            {
                "Sectorial name": "Vanilla PanOceania",
                "fireteam type": "core/haris",
                "FT score": 7.75,
                "FT unit 1": "FUSILIER [Combi Rifle] - FT Bonus",
                "FT unit 2": "FUSILIER [Combi Rifle] - FT Bonus",
                "FT unit 3": "ORC Hacker [Combi Rifle] - specialist, tinbot",
            },
        ]
    )

    attached = attach_fireteam_recommendation_scores(unit_profiles, fireteam_scores)

    fusilier = attached[attached["unit_option_name"] == "FUSILIER [Combi Rifle]"].iloc[0]
    assert fusilier["fireteam_score_best"] == pytest.approx(8.25)
    assert fusilier["fireteam_score_duo"] == pytest.approx(5.5)
    assert fusilier["fireteam_score_core"] == pytest.approx(8.25)
    assert fusilier["fireteam_score_haris"] == pytest.approx(7.75)


def test_row_cost_features_include_attached_fireteam_scores() -> None:
    row = {
        **unit_profiles_df().iloc[0].to_dict(),
        "fireteam_score_best": 8.25,
        "fireteam_score_duo": 5.5,
        "fireteam_score_core": 8.25,
    }

    features = row_cost_features(row)

    assert features["loadout:fireteam_score:best"] == pytest.approx(0.825)
    assert "loadout:fireteam_score:duo" not in features
    assert "loadout:fireteam_score:core" not in features
    assert "loadout:fireteam_score:haris" not in features
    assert "loadout:score_tier:fireteam_score_best_above_6" not in features


def test_row_cost_features_buckets_non_premium_types_without_categories() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["type"] = "SK"
    row["category"] = "Mercenary Troops"

    features = row_cost_features(row)

    assert features["chassis:type:LI/MI/SK/WB"] == 1.0
    assert not any(key.startswith("chassis:category:") for key in features)


def test_row_cost_features_keeps_irregular_and_impetuous_flags_without_vision_control() -> None:
    features = row_cost_features(unit_profiles_df().iloc[2].to_dict())

    assert features["chassis:flag:irregular"] == 1.0
    assert features["chassis:flag:impetuous"] == 1.0
    assert "loadout:skill:Impetuous" not in features
    assert not any(key.startswith("vision_control:") for key in features)


def test_move_attribute_features_use_profile_inches() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["move_first"] = 6
    row["move_second"] = 4

    features = row_cost_features(row)

    assert features["chassis:attribute:move_first6"] == 1.0
    assert features["chassis:attribute:move_total10"] == 1.0
    assert "chassis:attribute:move_first" not in features
    assert "chassis:attribute:move_second" not in features


def test_known_swc_exception_labels_emit_point_features() -> None:
    for label in (
        "LT_rebate",
        "LT_super_rebate",
        "LT_surcharge",
        "overcosted",
        "super_rebate",
        "undercosted",
    ):
        row = unit_profiles_df().iloc[1].to_dict()
        row["known_swc_exception"] = label
        features = row_cost_features(row)

        assert features[f"loadout:swc:{label}"] == 1.0

    for label in ("N/A", "NA", "over_but_fair", "", None):
        row = unit_profiles_df().iloc[1].to_dict()
        row["known_swc_exception"] = label

        assert not any(feature_key.startswith("loadout:swc:") for feature_key in row_cost_features(row))


def test_duplicate_item_representations_use_equipment_features() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["weapon_names_json"] = json.dumps(["Deployable Repeater"])
    row["skill_names_json"] = json.dumps(["Bangbomb [+4]", "Gizmokit [PH=13]", "MediKit [PH=12]"])
    row["equipment_names_json"] = json.dumps(["Killer Hacking Device"])

    features = row_cost_features(row)

    assert features["loadout:equipment:Deployable Repeater"] == 1.0
    assert features["loadout:equipment:Bangbomb [+4]"] == 1.0
    assert features["loadout:equipment:GizmoKit"] == 1.0
    assert features["loadout:equipment:MediKit"] == 1.0
    assert features["loadout:equipment:Killer Hacking Device"] == 1.0
    assert "loadout:exact_weapon:Deployable Repeater" not in features
    assert "loadout:skill:Bangbomb [+4]" not in features
    assert "loadout:skill:Gizmokit [PH=13]" not in features
    assert "loadout:skill:MediKit [PH=12]" not in features
    assert not any(feature_key.startswith("loadout:hacking_package:") for feature_key in features)


def test_optional_candidate_point_features_emit_from_unit_context() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row.update(
        {
            "bs": 14,
            "cc": 23,
            "wip": 15,
            "bts": 6,
            "w": 2,
            "points": 14,
            "is_specialist": True,
            "weapon_names_json": json.dumps(
                ["AP Spitfire", "MULTI Sniper Rifle", "Heavy Flamethrower", "Shock Mines", "Monofilament CC Weapon"]
            ),
            "skill_names_json": json.dumps(
                [
                    "Camouflage",
                    "Forward Deployment [+4 in]",
                    "Mimetism [-3]",
                    "Martial Arts L3",
                    "Berserk",
                    "Climbing Plus",
                    "Specialist Operative",
                    "Total Reaction",
                ]
            ),
            "equipment_names_json": json.dumps(["Multispectral Visor L2", "Deployable Repeater"]),
            "has_vision_control": json.dumps(["Smoke Grenades"]),
            "fireteams_json": json.dumps(
                [
                    {
                        "fireteam_name": "Mobile Team",
                        "fireteam_types": ["Duo", "Haris", "Core"],
                        "wildcard": True,
                        "counts_as_json": json.dumps(["Line Team"]),
                    }
                ]
            ),
        }
    )

    features = row_cost_features(row)

    assert features["loadout:fireteam:duo_available"] == 1.0
    assert features["loadout:fireteam:haris_available"] == 1.0
    assert features["loadout:fireteam:core_available"] == 1.0
    assert features["loadout:fireteam:wildcard"] == 1.0
    assert features["loadout:fireteam:counts_as"] == 1.0
    assert features["loadout:fireteam:premium_link_gun"] == 1.0
    assert features["loadout:fireteam:cheap_link_filler"] == 1.0
    assert features["loadout:fireteam:fireteam_bonus_abuse_weapon"] == 1.0
    assert features["loadout:derived:specialist_wip_score"] == pytest.approx(0.5)
    assert features["loadout:derived:specialist_with_marker_state"] == 1.0
    assert features["loadout:derived:specialist_with_forward_deployment"] == 1.0
    assert features["loadout:derived:specialist_with_extra_wound"] == 1.0
    assert features["loadout:derived:specialist_with_high_mobility"] == 1.0
    assert features["loadout:derived:specialist_with_repeater_network"] == 1.0
    assert features["loadout:derived:deployment_attack_threat"] == 1.0
    assert features["loadout:derived:deployment_specialist_threat"] == 1.0
    assert features["loadout:derived:deployment_mine_threat"] == 1.0
    assert features["loadout:option_package:residual_aro_core"] == 1.0
    assert features["loadout:option_package:residual_cheap_specialist"] == 1.0
    assert features["loadout:option_package:residual_marker_template"] == 1.0
    assert "loadout:option_package:residual_infiltration_mimetism" not in features
    assert features["loadout:interaction:bs_with_active_burst"] == pytest.approx(0.4)
    assert features["loadout:interaction:bs_with_long_range"] == pytest.approx(0.4)
    assert features["loadout:interaction:bs_with_template"] == pytest.approx(0.4)
    assert features["loadout:interaction:mimetism_with_long_range_weapon"] == 1.0
    assert features["loadout:interaction:marker_with_deployable_weapon"] == 1.0
    assert features["loadout:interaction:total_reaction_with_long_range_weapon"] == 1.0
    assert features["loadout:interaction:smoke_with_msv"] == 1.0
    assert features["loadout:interaction:bts_with_hackable"] == pytest.approx(0.6)
    assert features["loadout:interaction:mimetism_with_wounds"] == 1.0
    assert features["loadout:interaction:marker_state_with_wounds"] == 1.0
    assert features["loadout:derived:cc_threat_score"] == pytest.approx(1.1)
    assert features["loadout:derived:cc_delivery_score"] == 1.0
    assert features["loadout:derived:cc_weapon_quality"] == 3.0
    assert features["loadout:derived:cc_with_marker_state"] == 1.0
    assert features["loadout:derived:cc_with_smoke"] == 1.0
    assert features["loadout:derived:cc_with_super_jump_or_climb"] == 1.0
    assert features["loadout:derived:cc_with_berserk"] == 1.0
    assert features["loadout:derived:cc_with_ma_nbw"] == 1.0
    assert not any(feature_key.startswith("loadout:hacking_package:") for feature_key in features)
    assert not any("hackable_with_" in feature_key for feature_key in features)


def test_error_bucket_discount_context_features_emit_for_kept_patterns() -> None:
    cheap_trader = unit_profiles_df().iloc[2].to_dict()
    cheap_trader.update(
        {
            "type": "WB",
            "points": 8,
            "s": 2,
            "is_impetuous": True,
            "skill_names_json": json.dumps(["Dogged", "No Cover", "Impetuous"]),
            "weapon_names_json": json.dumps(["Chain Rifle"]),
            "fireteams_json": json.dumps([]),
        }
    )

    cheap_trader_features = row_cost_features(cheap_trader)

    assert cheap_trader_features["loadout:discount_context:dogged_or_nwi_on_cheap_trader"] == 1.0
    assert cheap_trader_features["loadout:discount_context:non_fireteam_low_cost_profile"] == 1.0

    s4_vehicle = unit_profiles_df().iloc[3].to_dict()
    s4_vehicle.update(
        {
            "type": "VH",
            "points": 28,
            "s": 4,
            "skill_names_json": json.dumps(["Motorcycle"]),
            "fireteams_json": json.dumps([]),
        }
    )

    s4_features = row_cost_features(s4_vehicle)

    assert s4_features["loadout:discount_context:s4_not_tag_not_rem_vehicle"] == 1.0


def test_direct_point_training_weights_emphasize_low_cost_profiles_with_cap() -> None:
    weights = _direct_point_training_weights([5, 10, 20, 40])

    assert weights.tolist() == pytest.approx([3.0, 2.0, 1.0, 1.0])


def test_targeted_residual_context_features_emit_for_error_bucket_patterns() -> None:
    row = unit_profiles_df().iloc[3].to_dict()
    row.update(
        {
            "type": "TAG",
            "arm": 8,
            "ph": 16,
            "weapon_names_json": json.dumps(["MULTI Heavy Machine Gun"]),
            "skill_names_json": json.dumps(["Berserk [+3]", "Chain of Command", "Neurocinetics"]),
            "equipment_names_json": json.dumps(["360º Visor"]),
            "peripherals_json": json.dumps(
                [
                    {
                        "display_name": "Auxbot",
                        "weapon_names": ["Heavy Flamethrower"],
                    }
                ]
            ),
        }
    )

    features = row_cost_features(row)

    assert features["loadout:peripheral:presence_context"] == 1.0
    assert features["loadout:peripheral:combat_package_context"] == 1.0
    assert features["loadout:residual_context:multi_hmg_premium_platform"] == 1.0
    assert features["chassis:residual_context:arm8_plus_tag"] == 1.0
    assert any(key.startswith("loadout:equipment:360") and "Visor" in key for key in features)
    assert features["loadout:skill:Chain of Command"] == 1.0
    assert features["loadout:skill:Neurocinetics"] == 1.0
    assert features["chassis:residual_context:ph16_or_more"] == 1.0
    assert features["loadout:residual_context:berserk3_LI_TAG"] == 1.0
    assert "loadout:residual_context:visor_360" not in features
    assert "loadout:residual_context:chain_of_command" not in features
    assert "loadout:residual_context:neurocinetics_aro" not in features

    viral_row = unit_profiles_df().iloc[0].to_dict()
    viral_row.update(
        {
            "type": "LI",
            "weapon_names_json": json.dumps(["Viral Rifle"]),
        }
    )

    viral_features = row_cost_features(viral_row)

    assert viral_features["loadout:residual_context:viral_ammo_discount_LI_MI"] == 1.0


def test_peripheral_value_features_score_combat_and_support_packages() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["peripherals_json"] = json.dumps(
        [
            {
                "display_name": "Auxbot",
                "weapon_names": ["Heavy Flamethrower"],
                "skills": ["Neurocinetics"],
                "equipment": ["Repeater"],
            }
        ]
    )

    features = row_cost_features(row)

    assert features["loadout:peripheral_value:package_score"] == pytest.approx(2.75)
    assert features["loadout:peripheral_value:count"] == 1.0


def test_high_stat_diminishing_features_emit_above_tail_thresholds() -> None:
    row = unit_profiles_df().iloc[3].to_dict()
    row.update(
        {
            "ph": 16,
            "arm": 8,
            "bts": 7,
            "cc": 24,
            "wip": 16,
            "bs": 15,
        }
    )

    features = row_cost_features(row)

    assert features["chassis:stat_diminishing:ph_above_15"] == 1.0
    assert features["chassis:stat_diminishing:arm_above_7"] == 1.0
    assert features["chassis:stat_diminishing:bts_above_6"] == 1.0
    assert features["chassis:stat_diminishing:cc_above_23"] == 1.0
    assert features["chassis:stat_diminishing:wip_above_15"] == 1.0
    assert features["chassis:stat_diminishing:bs_above_14"] == 1.0


def test_attribute_feature_estimate_bands_use_classification_and_type() -> None:
    rows = [
        {"type": "LI", "category": "Skirmishers", "points": 80},
        {"type": "MI", "category": "Line Troops", "points": 80},
        {"type": "HI", "category": "Garrison Troops", "points": 80},
        {"type": "TAG", "category": "Tactical Armored Gear", "points": 10},
        {"type": "HI", "category": "Heavy Infantry", "points": 10},
        {"type": "MI", "category": "Skirmishers", "points": 20},
    ]
    feature_rows = [
        {"chassis:attribute:bs_above_10": 2.0, "loadout:skill:Test Skill": 1.0}
        for _ in rows
    ]
    estimates = _feature_cost_band_estimates(
        rows,
        feature_rows,
        {
            "chassis:attribute:bs_above_10": 1.0,
            "loadout:skill:Test Skill": 10.0,
        },
    )

    attribute = estimates["chassis:attribute:bs_above_10"]
    assert attribute["low_cost_unit_occurrence_count"] == 3
    assert attribute["medium_cost_unit_occurrence_count"] == 1
    assert attribute["high_cost_unit_occurrence_count"] == 2
    assert attribute["estimated_points_low_cost_units"] == pytest.approx(2.0)
    assert attribute["estimated_points_medium_cost_units"] == pytest.approx(2.0)
    assert attribute["estimated_points_high_cost_units"] == pytest.approx(2.0)

    non_attribute = estimates["loadout:skill:Test Skill"]
    assert non_attribute["low_cost_unit_occurrence_count"] == 2
    assert non_attribute["medium_cost_unit_occurrence_count"] == 1
    assert non_attribute["high_cost_unit_occurrence_count"] == 3


def test_cost_feature_estimates_include_known_swc_exception_features() -> None:
    labels = (
        "LT_rebate",
        "LT_super_rebate",
        "LT_surcharge",
        "overcosted",
        "super_rebate",
        "undercosted",
        "over_but_fair",
        "N/A",
    )
    rows = []
    for index, label in enumerate(labels):
        row = unit_profiles_df().iloc[0].to_dict()
        row.update(
            {
                "unit_id": 300 + index,
                "isc": f"SWC TEST {index}",
                "profile_id": 3000 + index,
                "option_id": 30000 + index,
                "option_name": f"SWC TEST {index}",
                "unit_option_name": f"SWC TEST {index}",
                "points": 10 + index,
                "known_swc_exception": label,
            }
        )
        rows.append(row)

    estimates = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.5)["cost_feature_estimates"]
    feature_keys = set(estimates["feature_key"])

    assert {
        "swc:LT_rebate",
        "swc:LT_super_rebate",
        "swc:LT_surcharge",
        "swc:overcosted",
        "swc:super_rebate",
        "swc:undercosted",
    } <= feature_keys
    assert "swc:over_but_fair" not in feature_keys
    assert "swc:N/A" not in feature_keys


def test_weapon_variants_are_merged_and_ammo_features_are_separate() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["weapon_names_json"] = json.dumps(
        [
            "Viral Sniper Rifle",
            "AP DA Sniper Rifle",
            "MULTI Sniper Rifle",
            "DA CC Weapon",
        ]
    )

    features = row_cost_features(row)

    assert features["loadout:primary_weapon:Sniper Rifle"] == 1.0
    assert features["loadout:ammo:Viral"] == 1.0
    assert features["loadout:ammo:AP+DA"] == 1.0
    assert features["loadout:ammo:MULTI"] == 1.0
    assert "loadout:primary_weapon:MULTI Sniper Rifle" not in features
    assert "loadout:ammo:DA" not in features
    assert "loadout:ammo:Shock" not in features


def test_cost_features_emit_exact_grouped_level_and_role_backoff_features() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row.update(
        {
            "bs": 14,
            "w": 3,
            "s": 5,
            "weapon_names_json": json.dumps(["AP Spitfire", "Heavy Rocket Launcher", "Combi Rifle"]),
            "skill_names_json": json.dumps(
                [
                    "Martial Arts L3",
                    "Mimetism [-3]",
                    "Forward Deployment [+8 in]",
                    "Tactical Awareness",
                ]
            ),
            "equipment_names_json": json.dumps(["TinBot: Firewall [-3]", "Mines"]),
        }
    )

    features = row_cost_features(row)

    assert features["loadout:exact_weapon:AP Spitfire"] == 1.0
    assert features["loadout:primary_weapon:Spitfire"] == 1.0
    assert features["loadout:weapon_family:spitfire_family"] == 1.0
    assert features["loadout:weapon_role:active_turn_burst_weapon"] == 1.0
    assert features["loadout:weapon_trait:ap_trait"] == 1.0
    assert features["loadout:primary_weapon:Heavy Rocket Launcher"] == 1.0
    assert features["loadout:weapon_role:impact_template_weapon"] == 1.0
    assert features["loadout:weapon_role:premium_long_range_weapon"] == 1.0
    assert features["loadout:swc_weapon_class:premium_1_5_anchor"] == 1.0
    assert features["loadout:swc_weapon_class:contextual_1_5_or_1_anchor"] == 1.0
    assert features["loadout:template_context:impact_premium_platform"] == 1.0
    assert features["loadout:template_context:impact_deployment"] == 1.0
    assert features["loadout:skill_level:martial_arts"] == 3.0
    assert features["loadout:skill_level_flag:martial_arts_l3_or_better"] == 1.0
    assert features["loadout:skill_level:mimetism"] == 3.0
    assert features["loadout:skill_level_flag:mimetism_3"] == 1.0
    assert "loadout:skill_level_flag:mimetism_l2_or_better" not in features
    assert features["loadout:skill_level:forward_deployment"] == 8.0
    assert features["loadout:skill_role:deployment_skill"] == 1.0
    assert features["loadout:skill_role:order_generation_or_use"] == 1.0
    assert features["loadout:equipment_role:firewall_support"] == 1.0
    assert features["loadout:equipment_role:area_control"] == 1.0
    assert "loadout:equipment_role:hacking_defense" not in features
    assert "loadout:equipment_role:hacking_device" not in features
    assert "loadout:equipment_role:visibility_tool" not in features
    assert features["chassis:silhouette:larger_than_expected"] == 3.0
    assert features["chassis:attribute:bs_above_11"] == 3
    assert features["chassis:attribute:bs_above_12"] == 2
    assert features["chassis:attribute:bs_above_13"] == 1
    assert features["chassis:attribute:w_above_2"] == 1
    assert "loadout:weapon:Combi Rifle" not in features


def test_mimetism_point_features_are_exact_three_or_six() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["skill_names_json"] = json.dumps(["Mimetism [-6]"])

    features = row_cost_features(row)

    assert features["loadout:skill_level:mimetism"] == 6.0
    assert features["loadout:skill_level_flag:mimetism_6"] == 1.0
    assert "loadout:skill_level_flag:mimetism_l4_or_better" not in features
    assert "loadout:skill_level_flag:mimetism_l5_or_better" not in features
    assert "loadout:skill_level_flag:mimetism_l6_or_better" not in features


def test_super_jump_cost_skill_modifier_uses_rounded_inches() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row["skill_names_json"] = json.dumps(["Super-Jump [+7.5]", "Super-Jump [7.5]", "Super-Jump [Jet Propulsion]"])

    features = row_cost_features(row)

    assert features["loadout:skill:Super-Jump [+3 in]"] == 1.0
    assert features["loadout:skill:Super-Jump [Jet Propulsion]"] == 1.0
    assert "loadout:skill:Super-Jump [+7.5]" not in features
    assert "loadout:skill:Super-Jump [7.5]" not in features


def test_cost_features_emit_interaction_role_and_peripheral_quality_features() -> None:
    row = unit_profiles_df().iloc[1].to_dict()
    row.update(
        {
            "bs": 14,
            "cc": 22,
            "wip": 15,
            "arm": 3,
            "bts": 6,
            "w": 2,
            "is_specialist": True,
            "is_irregular": True,
            "is_impetuous": True,
            "weapon_names_json": json.dumps(["AP Spitfire", "MULTI Sniper Rifle", "Pitcher", "Shock Mines"]),
            "skill_names_json": json.dumps(
                [
                    "Camouflage",
                    "Forward Deployment [+8 in]",
                    "Martial Arts L3",
                    "Mimetism [-3]",
                    "NCO",
                    "Frenzy",
                    "Specialist Operative",
                ]
            ),
            "equipment_names_json": json.dumps(
                ["Killer Hacking Device", "Multispectral Visor L2", "Deployable Repeater"]
            ),
            "peripherals_json": json.dumps(
                [
                    {
                        "option_name": "AUXBOT",
                        "weapon_names": ["Heavy Flamethrower", "Heavy Machine Gun"],
                        "skills": ["Peripheral [Synchronized]"],
                        "equipment": ["Repeater"],
                    }
                ]
            ),
        }
    )

    features = row_cost_features(row)

    assert features["loadout:interaction:bs_above_11_active_turn_burst_weapon"] == 3
    assert features["loadout:interaction:bs_above_11_long_range_active_weapon"] == 3
    assert features["loadout:interaction:bs_above_12_premium_long_range_weapon"] == 2
    assert features["loadout:interaction:bs_above_12_visibility_long_range_weapon"] == 2
    assert features["loadout:interaction:wip_above_13_hacking_device"] == 2
    assert features["loadout:interaction:wip_above_13_killer_hacking_device"] == 2
    assert features["loadout:interaction:wip_above_13_specialist"] == 2
    assert features["loadout:profile_role:active_gunfighter"] == 1.0
    assert features["loadout:profile_role:aro_piece"] == 1.0
    assert features["loadout:profile_role:skirmisher"] == 1.0
    assert "loadout:profile_role:hacker" not in features
    assert "loadout:profile_role:tag_heavy" not in features
    assert features["loadout:profile_role:melee_threat"] == 1.0
    assert features["loadout:profile_role:order_piece"] == 1.0
    assert "loadout:profile_role:non_hacker_specialist" not in features
    assert features["loadout:package:peripheral_template_weapon"] == 1.0
    assert features["loadout:package:peripheral_heavy_weapon"] == 1.0
    assert features["loadout:package:peripheral_repeater"] == 1.0
    assert features["loadout:interaction:controller_specialist_with_peripheral"] == 1.0
    assert features["loadout:interaction:controller_hacker_with_peripheral"] == 1.0
    assert not any(key.startswith("loadout:score:") for key in features)
    assert not any(key.startswith("loadout:score_flag:") for key in features)
    assert not any(key.startswith("loadout:weapon_band_score:") for key in features)
    assert not any(key.startswith("loadout:score_tier:") for key in features)
    assert features["chassis:derived:arm_wounds"] == 6
    assert "chassis:derived:bts_wounds" not in features
    assert features["chassis:derived:durability_index"] == pytest.approx(2 * (1 + 3 * 0.12 + 6 * 0.05))
    assert features["loadout:interaction:defensive_modifier_wounds"] == 2
    assert "loadout:interaction:mimetism_level_wounds" not in features
    assert features["loadout:interaction:marker_state_wounds"] == 2
    assert not any(key.startswith("loadout:hacking_package:") for key in features)
    assert features["loadout:interaction:wip_above_13_killer_hacking_device"] == 2
    assert "loadout:interaction:wip_above_13_evo_hacking_device" not in features
    assert "loadout:interaction:wip_above_13_hacking_device_plus" not in features
    assert "loadout:interaction:wip_above_13_standard_hacking_device" not in features
    assert "loadout:interaction:wip_above_13_hacker_with_pitcher" not in features
    assert features["loadout:option_package:gun_specialist"] == 1.0
    assert features["loadout:option_package:gun_marker"] == 1.0
    assert features["loadout:option_package:gun_deployment"] == 1.0
    assert features["loadout:option_package:specialist_deployable"] == 1.0
    assert features["loadout:option_package:marker_deployment_deployable"] == 1.0
    assert "loadout:option_package:premium_long_msv" not in features
    assert "loadout:option_package:mimetism_msv_gun" not in features
    assert "loadout:option_package:cc_marker_deployment" not in features
    assert "loadout:option_package:hacker_repeater_network" not in features
    assert "loadout:option_package:template_deployment" not in features
    assert features["loadout:quality_interaction:active_weapon_high_quality"] == 1.0
    assert features["loadout:quality_interaction:premium_long_high_quality"] == 1.0
    assert features["loadout:quality_interaction:hacking_device_wip_14_plus"] == 1.0
    assert features["loadout:swc_weapon_class:contextual_1_5_or_1_anchor"] == 1.0
    assert features["loadout:swc_weapon_class:low_0_5_or_conditional"] == 1.0
    assert features["loadout:negative_quality:frenzy_active_weapon"] == 1.0
    assert features["loadout:negative_quality:frenzy_durable"] == 1.0
    assert features["loadout:negative_quality:irregular_premium_weapon"] == 1.0
    assert features["loadout:negative_quality:irregular_specialist"] == 1.0
    assert features["loadout:negative_quality:impetuous_premium_weapon"] == 1.0


def test_point_feature_extraction_ignores_swc_values() -> None:
    row = unit_profiles_df().iloc[2].to_dict()
    high_swc_row = dict(row)
    high_swc_row["swc"] = 99.0

    assert row_cost_features(row) == row_cost_features(high_swc_row)


def test_point_residual_corrections_are_conservative_and_sample_gated() -> None:
    rows = [
        {
            "type": "TAG",
            "skill_names_json": json.dumps([]),
            "weapon_names_json": json.dumps(["Combi Rifle"]),
        }
        for _ in range(25)
    ]
    rows.extend(
        {
            "type": "LI",
            "skill_names_json": json.dumps([]),
            "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
        }
        for _ in range(19)
    )
    rows.extend(
        {
            "type": "LI",
            "category": "Support Troops",
            "is_specialist": True,
            "skill_names_json": json.dumps(["Specialist Operative"]),
            "weapon_names_json": json.dumps(["Combi Rifle"]),
        }
        for _ in range(25)
    )
    actual = [11.0 for _ in range(25)] + [13.0 for _ in range(19)] + [9.0 for _ in range(25)]
    predicted = [10.0 for _ in range(25)] + [10.0 for _ in range(19)] + [10.0 for _ in range(25)]

    corrections = _point_residual_corrections(rows, actual, predicted)

    assert corrections[("type", "TAG")] == pytest.approx(25 / (25 + 80))
    assert corrections[("profile_class", "specialist_support")] == pytest.approx(-25 / (25 + 80))
    assert ("role", "active_gun") not in corrections


def test_cost_analysis_flags_configured_training_outliers() -> None:
    tables = build_cost_analysis_tables(
        unit_profiles_df(),
        ridge_alpha=0.5,
        point_training_outlier_percentage=50.0,
    )

    predictions = tables["unit_cost_profile_predictions"]

    assert predictions["point_training_outlier"].sum() == math.floor(len(predictions) * 0.5)


def test_cost_analysis_training_outliers_are_highest_residual_percentages() -> None:
    unit_profiles = unit_profiles_df()
    source_rows = _prepared_source_rows(unit_profiles)
    occurrence_rows = _prepared_source_rows(unit_profiles, exclude_aggregate_rows=False)
    selected_keys = _point_training_outlier_keys(
        source_rows,
        occurrence_rows,
        min_feature_count=1,
        ridge_alpha=0.5,
        outlier_percentage=50.0,
    )

    initial_model = _fit_point_model_artifacts(
        source_rows,
        occurrence_rows,
        min_feature_count=1,
        ridge_alpha=0.5,
    )
    _, pairwise_coefficients, _ = _build_pairwise_delta_outputs(
        initial_model,
        min_feature_count=1,
        ridge_alpha=0.5,
    )
    predicted_points = _blended_point_predictions(
        list(initial_model.source_rows),
        initial_model,
        pairwise_coefficients,
    )
    residual_percentages_by_key = {}
    for index, row in enumerate(initial_model.source_rows):
        actual_points = initial_model.points[index]
        if actual_points is None or actual_points <= 0:
            continue
        residual_percentages_by_key[_dedupe_key(row)] = abs(
            actual_points - predicted_points[index],
        ) / actual_points * 100.0

    selected_percentages = [
        percentage
        for key, percentage in residual_percentages_by_key.items()
        if key in selected_keys
    ]
    unselected_percentages = [
        percentage
        for key, percentage in residual_percentages_by_key.items()
        if key not in selected_keys
    ]

    assert selected_percentages
    assert len(selected_keys) == math.floor(len(residual_percentages_by_key) * 0.5)
    assert min(selected_percentages) >= max(unselected_percentages)


def test_cost_analysis_outlier_baseline_does_not_suppress_family_loadout_training() -> None:
    source_rows = _prepared_source_rows(unit_profiles_df())
    occurrence_rows = _prepared_source_rows(unit_profiles_df(), exclude_aggregate_rows=False)
    outlier_row = next(row for row in source_rows if row["unit_option_name"] == "ORC [Combi Rifle]")

    model = _fit_point_model_artifacts(
        source_rows,
        occurrence_rows,
        min_feature_count=1,
        ridge_alpha=0.5,
        training_outlier_keys={_dedupe_key(outlier_row)},
    )

    family = _family_key(outlier_row)
    baseline_row = model.source_rows[model.baseline_index_by_family[family]]

    assert _dedupe_key(baseline_row) != _dedupe_key(outlier_row)
    assert model.fit_counts["loadout:exact_weapon:Heavy Machine Gun"] >= 1


def test_cost_analysis_default_outlier_filter_does_not_drop_tiny_fixture_rows() -> None:
    tables = build_cost_analysis_tables(unit_profiles_df(), ridge_alpha=0.5)

    predictions = tables["unit_cost_profile_predictions"]

    assert predictions["point_training_outlier"].sum() == 0


def test_cost_analysis_default_training_outlier_percentage_is_zero_for_large_dataset() -> None:
    template = unit_profiles_df().iloc[0].to_dict()
    rows = []
    for index in range(100):
        row = dict(template)
        row.update(
            {
                "unit_id": 10_000 + index,
                "profile_id": 20_000 + index,
                "option_id": 30_000 + index,
                "option_name": f"FUSILIER {index}",
                "unit_option_name": f"FUSILIER {index} [Combi Rifle]",
                "points": 9 + (index % 7),
            }
        )
        rows.append(row)

    source_rows = _prepared_source_rows(pd.DataFrame(rows))
    occurrence_rows = _prepared_source_rows(pd.DataFrame(rows), exclude_aggregate_rows=False)
    selected_with_one_percent = _point_training_outlier_keys(
        source_rows,
        occurrence_rows,
        min_feature_count=1,
        ridge_alpha=0.5,
        outlier_percentage=1.0,
    )
    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.5)
    predictions = tables["unit_cost_profile_predictions"]

    assert DEFAULT_POINT_TRAINING_OUTLIER_PERCENTAGE == 0.0
    assert len(selected_with_one_percent) == 1
    assert predictions["point_training_outlier"].sum() == 0


def test_cost_analysis_keeps_impetuous_point_features_non_negative() -> None:
    assert _is_non_negative_point_feature("chassis:flag:impetuous")
    assert _is_non_negative_point_feature("chassis:negative_quality:impetuous_no_marker")
    assert _is_non_negative_point_feature("loadout:negative_quality:impetuous_no_marker")
    assert _is_non_negative_point_feature("loadout:negative_quality:impetuous_premium_weapon")

    template = unit_profiles_df().iloc[0].to_dict()
    rows = []
    for index in range(12):
        base_row = dict(template)
        base_row.update(
            {
                "unit_id": 40_000 + index,
                "profile_id": 50_000 + index,
                "isc": f"Impetuous Test {index}",
                "option_id": 60_000 + index * 2,
                "option_name": "BASE",
                "unit_option_name": f"IMPETUOUS TEST {index} [Combi Rifle]",
                "points": 10,
                "is_impetuous": False,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
            }
        )
        impetuous_row = dict(base_row)
        impetuous_row.update(
            {
                "option_id": 60_001 + index * 2,
                "option_name": "IMPETUOUS HMG",
                "unit_option_name": f"IMPETUOUS TEST {index} [AP Heavy Machine Gun]",
                "points": 18,
                "is_impetuous": True,
                "weapon_names_json": json.dumps(["AP Heavy Machine Gun"]),
            }
        )
        rows.extend([base_row, impetuous_row])

    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]
    rows_by_key = {row["feature_key"]: row for row in estimates.to_dict("records")}

    for feature_key in ("flag:impetuous", "negative_quality:impetuous_premium_weapon"):
        assert rows_by_key[feature_key]["occurrence_count"] >= 12
        assert rows_by_key[feature_key]["estimated_points_average"] >= 0.0
        if rows_by_key[feature_key]["same_unit_delta_sample_count"] > 0:
            assert rows_by_key[feature_key]["same_unit_delta_estimated_points"] >= 0.0
        else:
            assert pd.isna(rows_by_key[feature_key]["same_unit_delta_estimated_points"])
    assert "negative_quality:impetuous_no_marker" not in rows_by_key

    assert rows_by_key["exact_weapon:AP Heavy Machine Gun"]["estimated_points_average"] > 0


def test_cost_analysis_uses_grid_search_winning_defaults() -> None:
    assert DEFAULT_COST_RIDGE_ALPHA == 10.0
    assert ROBUST_HUBER_C == 2.5
    assert POINT_PAIRWISE_BLEND_SCALE == 1.75


def test_cost_analysis_rejects_invalid_training_outlier_percentage() -> None:
    with pytest.raises(ValueError, match="point_training_outlier_percentage"):
        build_cost_analysis_tables(unit_profiles_df(), point_training_outlier_percentage=100.0)


def test_cost_feature_estimate_output_merges_scopes_and_configured_groups() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "chassis:skill:BS Attack [AP]",
                "occurrence_count": 1,
                "fit_occurrence_count": 1,
                "unique_isc_occurrence_count": 1,
                "estimated_points_average": 6.0,
                "average_cost_unit_occurrence_count": 5,
            },
            {
                "feature_key": "loadout:skill:BS Attack [SR-2]",
                "occurrence_count": 1,
                "fit_occurrence_count": 1,
                "unique_isc_occurrence_count": 1,
                "estimated_points_average": 8.0,
                "average_cost_unit_occurrence_count": 2,
            },
            {
                "feature_key": "loadout:skill:BS Attack [Continous Damage]",
                "occurrence_count": 1,
                "fit_occurrence_count": 1,
                "unique_isc_occurrence_count": 1,
                "estimated_points_average": 9.0,
                "average_cost_unit_occurrence_count": 2,
            },
            {
                "feature_key": "chassis:weapon:+ CC Weapon",
                "occurrence_count": 99,
                "fit_occurrence_count": 99,
                "unique_isc_occurrence_count": 99,
                "estimated_points_average": 99.0,
                "average_cost_unit_occurrence_count": 1,
            },
            {
                "feature_key": "chassis:equipment:ECM:\xa0Guided [-3]",
                "occurrence_count": 1,
                "fit_occurrence_count": 1,
                "unique_isc_occurrence_count": 1,
                "estimated_points_average": 3.0,
                "average_cost_unit_occurrence_count": 1,
            },
            {
                "feature_key": "loadout:equipment:ECM: Guided [-6]",
                "occurrence_count": 2,
                "fit_occurrence_count": 2,
                "unique_isc_occurrence_count": 2,
                "estimated_points_average": 6.0,
                "average_cost_unit_occurrence_count": 2,
            },
            {
                "feature_key": "loadout:exact_weapon:AP Spitfire",
                "occurrence_count": 4,
                "fit_occurrence_count": 4,
                "unique_isc_occurrence_count": 4,
                "estimated_points_average": 1.0,
                "estimated_points_low_cost_units": 0.5,
                "average_cost_unit_occurrence_count": 4,
                "low_cost_unit_occurrence_count": 2,
                "same_unit_delta_estimated_points": 2.0,
                "same_unit_delta_sample_count": 2,
            },
            {
                "feature_key": "loadout:primary_weapon:Spitfire",
                "occurrence_count": 7,
                "fit_occurrence_count": 7,
                "unique_isc_occurrence_count": 7,
                "estimated_points_average": 5.0,
                "estimated_points_low_cost_units": 2.0,
                "average_cost_unit_occurrence_count": 7,
                "low_cost_unit_occurrence_count": 3,
                "same_unit_delta_estimated_points": 6.0,
                "same_unit_delta_sample_count": 4,
            },
            {
                "feature_key": "loadout:weapon_family:spitfire_family",
                "occurrence_count": 8,
                "fit_occurrence_count": 8,
                "unique_isc_occurrence_count": 8,
                "estimated_points_average": 0.5,
                "average_cost_unit_occurrence_count": 8,
            },
            {
                "feature_key": "loadout:weapon_role:active_turn_burst_weapon",
                "occurrence_count": 20,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 20,
                "estimated_points_average": 0.25,
                "average_cost_unit_occurrence_count": 20,
            },
            {
                "feature_key": "loadout:weapon_trait:ap_trait",
                "occurrence_count": 12,
                "fit_occurrence_count": 12,
                "unique_isc_occurrence_count": 12,
                "estimated_points_average": 0.75,
                "average_cost_unit_occurrence_count": 12,
            },
            {
                "feature_key": "loadout:ammo:AP",
                "occurrence_count": 12,
                "fit_occurrence_count": 12,
                "unique_isc_occurrence_count": 12,
                "estimated_points_average": 2.0,
                "estimated_points_low_cost_units": 1.0,
                "average_cost_unit_occurrence_count": 12,
                "low_cost_unit_occurrence_count": 12,
            },
            {
                "feature_key": "loadout:swc_weapon_class:mid_1_anchor",
                "occurrence_count": 12,
                "fit_occurrence_count": 12,
                "unique_isc_occurrence_count": 12,
                "estimated_points_average": 99.0,
                "average_cost_unit_occurrence_count": 12,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert "weapon:+ CC Weapon" not in rows_by_key
    assert "primary_weapon:Spitfire" not in rows_by_key
    assert "weapon_family:spitfire_family" not in rows_by_key
    assert "weapon_role:active_turn_burst_weapon" not in rows_by_key
    assert "weapon_trait:ap_trait" not in rows_by_key
    assert "ammo:AP" not in rows_by_key
    assert "swc_weapon_class:mid_1_anchor" not in rows_by_key
    ap_spitfire = rows_by_key["exact_weapon:AP Spitfire"]
    assert ap_spitfire["feature_kind"] == "exact_weapon"
    assert ap_spitfire["feature_name"] == "AP Spitfire"
    assert ap_spitfire["occurrence_count"] == 4
    assert ap_spitfire["estimated_points_average"] == pytest.approx(9.5)
    assert ap_spitfire["estimated_points_low_cost_units"] == pytest.approx(3.5)
    assert ap_spitfire["same_unit_delta_estimated_points"] == pytest.approx(8.0)
    assert ap_spitfire["same_unit_delta_sample_count"] == 6
    assert ap_spitfire["confidence"] == "medium_low"
    bs_attack = rows_by_key["skill:BS Attack [AP | SR-2 | Continuous Damage]"]
    assert bs_attack["feature_kind"] == "skill"
    assert bs_attack["feature_name"] == "BS Attack [AP | SR-2 | Continuous Damage]"
    ecm_guided = rows_by_key["equipment:ECM: Guided [-3 | -6]"]
    assert ecm_guided["occurrence_count"] == 3


def test_cost_feature_estimate_output_reports_attribute_level_totals() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "chassis:attribute:bs_above_10",
                "occurrence_count": 100,
                "fit_occurrence_count": 90,
                "unique_isc_occurrence_count": 100,
                "point_coefficient": 1.0,
                "estimated_points_low_cost_units": 10.0,
                "estimated_points_medium_cost_units": 1.0,
                "estimated_points_high_cost_units": 100.0,
                "average_cost_unit_occurrence_count": 100,
                "low_cost_unit_occurrence_count": 1,
                "medium_cost_unit_occurrence_count": 1,
                "high_cost_unit_occurrence_count": 1,
            },
            {
                "feature_key": "chassis:attribute:bs_above_11",
                "occurrence_count": 80,
                "fit_occurrence_count": 70,
                "unique_isc_occurrence_count": 80,
                "point_coefficient": 0.5,
                "estimated_points_low_cost_units": 20.0,
                "estimated_points_medium_cost_units": 2.0,
                "estimated_points_high_cost_units": 200.0,
                "average_cost_unit_occurrence_count": 80,
                "low_cost_unit_occurrence_count": 1,
                "medium_cost_unit_occurrence_count": 1,
                "high_cost_unit_occurrence_count": 1,
            },
            {
                "feature_key": "chassis:attribute:bs_above_12",
                "occurrence_count": 60,
                "fit_occurrence_count": 50,
                "unique_isc_occurrence_count": 60,
                "point_coefficient": 0.25,
                "estimated_points_low_cost_units": 30.0,
                "estimated_points_medium_cost_units": 3.0,
                "estimated_points_high_cost_units": 300.0,
                "average_cost_unit_occurrence_count": 60,
                "low_cost_unit_occurrence_count": 1,
                "medium_cost_unit_occurrence_count": 1,
                "high_cost_unit_occurrence_count": 1,
                "same_unit_delta_estimated_points": 0.1,
                "same_unit_delta_sample_count": 30,
            },
            {
                "feature_key": "chassis:attribute_raw:cc",
                "occurrence_count": 120,
                "fit_occurrence_count": 100,
                "unique_isc_occurrence_count": 120,
                "point_coefficient": 99.0,
                "average_cost_unit_occurrence_count": 120,
            },
            {
                "feature_key": "chassis:attribute:cc_above_10",
                "occurrence_count": 100,
                "fit_occurrence_count": 90,
                "unique_isc_occurrence_count": 100,
                "point_coefficient": 0.2,
                "average_cost_unit_occurrence_count": 100,
            },
            {
                "feature_key": "chassis:attribute:cc_above_17",
                "occurrence_count": 40,
                "fit_occurrence_count": 30,
                "unique_isc_occurrence_count": 40,
                "point_coefficient": 1.5,
                "average_cost_unit_occurrence_count": 40,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert "attribute:bs_above_10" not in rows_by_key
    assert "attribute_raw:cc" not in rows_by_key
    assert rows_by_key["attribute:BS11"]["estimated_points_average"] == pytest.approx(1.0)
    assert rows_by_key["attribute:BS13"]["estimated_points_average"] == pytest.approx(3 * 1.0 + 2 * 0.5 + 0.25)
    assert rows_by_key["attribute:BS13"]["estimated_points_low_cost_units"] == pytest.approx(3 * 10.0 + 2 * 20.0 + 30.0)
    assert rows_by_key["attribute:BS13"]["estimated_points_medium_cost_units"] == pytest.approx(3 * 1.0 + 2 * 2.0 + 3.0)
    assert rows_by_key["attribute:BS13"]["estimated_points_high_cost_units"] == pytest.approx(3 * 100.0 + 2 * 200.0 + 300.0)
    assert rows_by_key["attribute:BS13"]["occurrence_count"] == 60
    assert rows_by_key["attribute:BS13"]["same_unit_delta_estimated_points"] == pytest.approx(0.1)
    assert rows_by_key["attribute:CC18"]["estimated_points_average"] == pytest.approx(8 * 0.2 + 1.5)


def test_cost_feature_estimate_output_reports_mimetism_level_totals() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "loadout:skill:Mimetism [-3]",
                "occurrence_count": 70,
                "fit_occurrence_count": 60,
                "unique_isc_occurrence_count": 70,
                "point_coefficient": 0.0,
                "average_cost_unit_occurrence_count": 70,
            },
            {
                "feature_key": "loadout:skill:Mimetism [-6]",
                "occurrence_count": 30,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 30,
                "point_coefficient": 2.0,
                "average_cost_unit_occurrence_count": 30,
            },
            {
                "feature_key": "loadout:skill_level:mimetism",
                "occurrence_count": 100,
                "fit_occurrence_count": 80,
                "unique_isc_occurrence_count": 100,
                "point_coefficient": 0.0,
                "average_cost_unit_occurrence_count": 100,
                "same_unit_delta_estimated_points": 0.1,
                "same_unit_delta_sample_count": 50,
            },
            {
                "feature_key": "loadout:skill_level_flag:mimetism_3",
                "occurrence_count": 70,
                "fit_occurrence_count": 60,
                "unique_isc_occurrence_count": 70,
                "point_coefficient": 0.0,
                "average_cost_unit_occurrence_count": 70,
            },
            {
                "feature_key": "loadout:skill_level_flag:mimetism_6",
                "occurrence_count": 30,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 30,
                "point_coefficient": 0.75,
                "average_cost_unit_occurrence_count": 30,
            },
            {
                "feature_key": "loadout:interaction:mimetism_level_wounds",
                "occurrence_count": 90,
                "fit_occurrence_count": 80,
                "unique_isc_occurrence_count": 90,
                "point_coefficient": 99.0,
                "average_cost_unit_occurrence_count": 90,
            },
            {
                "feature_key": "loadout:option_package:mimetism_msv_gun",
                "occurrence_count": 90,
                "fit_occurrence_count": 80,
                "unique_isc_occurrence_count": 90,
                "point_coefficient": 99.0,
                "average_cost_unit_occurrence_count": 90,
            },
            {
                "feature_key": "loadout:quality_interaction:mimetism_6_high_quality",
                "occurrence_count": 30,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 30,
                "point_coefficient": 99.0,
                "average_cost_unit_occurrence_count": 30,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert "skill:Mimetism [-3]" not in rows_by_key
    assert "skill:Mimetism [-6]" not in rows_by_key
    assert "skill_level:mimetism" not in rows_by_key
    assert "interaction:mimetism_level_wounds" not in rows_by_key
    assert "option_package:mimetism_msv_gun" not in rows_by_key
    assert "quality_interaction:mimetism_6_high_quality" not in rows_by_key
    assert rows_by_key["skill_level_flag:mimetism_3"]["estimated_points_average"] == pytest.approx(3 * 0.1)
    assert rows_by_key["skill_level_flag:mimetism_3"]["occurrence_count"] == 70
    assert rows_by_key["skill_level_flag:mimetism_3"]["same_unit_delta_estimated_points"] == pytest.approx(3 * 0.1)
    assert rows_by_key["skill_level_flag:mimetism_6"]["estimated_points_average"] == pytest.approx(2.0 + 0.75)
    assert rows_by_key["skill_level_flag:mimetism_6"]["occurrence_count"] == 30


def test_cost_feature_estimate_output_hides_and_merges_public_rows() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "loadout:exact_weapon:Chain Rifle",
                "occurrence_count": 10,
                "fit_occurrence_count": 10,
                "unique_isc_occurrence_count": 10,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 10,
            },
            {
                "feature_key": "loadout:exact_weapon:AP Chain Rifle [+1B]",
                "occurrence_count": 2,
                "fit_occurrence_count": 2,
                "unique_isc_occurrence_count": 2,
                "estimated_points_average": 2.0,
                "average_cost_unit_occurrence_count": 2,
            },
            {
                "feature_key": "loadout:exact_weapon:Shock AP Marksman Rifle [PS=6]",
                "occurrence_count": 4,
                "fit_occurrence_count": 4,
                "unique_isc_occurrence_count": 4,
                "estimated_points_average": 3.0,
                "average_cost_unit_occurrence_count": 4,
            },
            {
                "feature_key": "loadout:exact_weapon:Mine Dispenser",
                "occurrence_count": 6,
                "fit_occurrence_count": 6,
                "unique_isc_occurrence_count": 6,
                "estimated_points_average": 1.5,
                "average_cost_unit_occurrence_count": 6,
            },
            {
                "feature_key": "loadout:exact_weapon:Mine Dispenser [Shock]",
                "occurrence_count": 4,
                "fit_occurrence_count": 4,
                "unique_isc_occurrence_count": 4,
                "estimated_points_average": 0.5,
                "average_cost_unit_occurrence_count": 4,
            },
            {
                "feature_key": "loadout:skill:Transmutation [2]",
                "occurrence_count": 3,
                "fit_occurrence_count": 3,
                "unique_isc_occurrence_count": 3,
                "estimated_points_average": 0.0,
                "average_cost_unit_occurrence_count": 3,
            },
            {
                "feature_key": "loadout:skill:Transmutation [Auto]",
                "occurrence_count": 5,
                "fit_occurrence_count": 5,
                "unique_isc_occurrence_count": 5,
                "estimated_points_average": 0.0,
                "average_cost_unit_occurrence_count": 5,
            },
            {
                "feature_key": "chassis:flag:two_phase",
                "occurrence_count": 8,
                "fit_occurrence_count": 8,
                "unique_isc_occurrence_count": 8,
                "estimated_points_average": 99.0,
                "average_cost_unit_occurrence_count": 8,
            },
            {
                "feature_key": "loadout:skill:Martial Arts L1",
                "occurrence_count": 7,
                "fit_occurrence_count": 7,
                "unique_isc_occurrence_count": 7,
                "estimated_points_average": 0.5,
                "average_cost_unit_occurrence_count": 7,
            },
            {
                "feature_key": "loadout:skill:Martial Arts L2",
                "occurrence_count": 3,
                "fit_occurrence_count": 3,
                "unique_isc_occurrence_count": 3,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 3,
            },
            {
                "feature_key": "chassis:type:VH",
                "occurrence_count": 6,
                "fit_occurrence_count": 6,
                "unique_isc_occurrence_count": 6,
                "estimated_points_average": 2.0,
                "average_cost_unit_occurrence_count": 6,
            },
            {
                "feature_key": "loadout:skill:Aerial",
                "occurrence_count": 4,
                "fit_occurrence_count": 4,
                "unique_isc_occurrence_count": 4,
                "estimated_points_average": 4.0,
                "average_cost_unit_occurrence_count": 4,
            },
            {
                "feature_key": "chassis:derived:zero_context",
                "occurrence_count": 20,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 20,
                "estimated_points_average": 0.0,
                "average_cost_unit_occurrence_count": 20,
            },
            {
                "feature_key": "loadout:equipment_role:mobility_equipment",
                "occurrence_count": 20,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 20,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 20,
            },
            {
                "feature_key": "loadout:hacking_package:hacker_forward_observer_overlap",
                "occurrence_count": 20,
                "fit_occurrence_count": 20,
                "unique_isc_occurrence_count": 20,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 20,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert rows_by_key["exact_weapon:Chain Rifle"]["occurrence_count"] == 12
    assert rows_by_key["exact_weapon:Chain Rifle"]["estimated_points_average"] == pytest.approx((10 * 1.0 + 2 * 2.0) / 12)
    assert "exact_weapon:AP Chain Rifle [+1B]" not in rows_by_key
    assert "exact_weapon:Shock AP Marksman Rifle [PS=6]" not in rows_by_key
    assert "exact_weapon:AP Marksman Rifle" in rows_by_key
    assert rows_by_key["exact_weapon:Mine Dispenser"]["occurrence_count"] == 10
    assert "exact_weapon:Mine Dispenser [Shock]" not in rows_by_key
    assert rows_by_key["skill:Transmutation"]["occurrence_count"] == 8
    assert "skill:Transmutation [2]" not in rows_by_key
    assert "flag:two_phase" not in rows_by_key
    assert "skill:Martial Arts L1 | Martial Arts L2" in rows_by_key
    assert "type:VH | skill:Aerial" in rows_by_key
    assert "derived:zero_context" not in rows_by_key
    assert "equipment_role:mobility_equipment" not in rows_by_key
    assert "hacking_package:hacker_forward_observer_overlap" not in rows_by_key


def test_cost_feature_estimate_output_merges_named_public_weapon_and_equipment_families() -> None:
    feature_rows = []
    for occurrence_count, feature_key in enumerate(
        [
            "loadout:equipment:TinBot: ECM Guided [-6]",
            "loadout:equipment:TinBot: ECM Guided [-9]",
            "loadout:exact_weapon:Monofilament CC Weapon",
            "loadout:exact_weapon:Monofilament CC Weapon [-3]",
            "loadout:exact_weapon:Vorpal CC Weapon",
            "loadout:exact_weapon:Mine Dispenser [Cybermines]",
            "loadout:exact_weapon:Mine Dispenser [PARA]",
            "loadout:exact_weapon:Mine Dispenser [Viral]",
            "loadout:exact_weapon:AP + DA CC Weapon",
            "loadout:exact_weapon:AP + EXP CC Weapon",
            "loadout:exact_weapon:AP + Shock CC Weapon",
            "loadout:exact_weapon:AP + T2 CC Weapon",
            "loadout:exact_weapon:AP Shock Marksman Rifle",
            "loadout:exact_weapon:AP T2 Marksman Rifle",
            "loadout:exact_weapon:T2 AP Marksman Rifle",
            "loadout:exact_weapon:T2 Marksman Rifle",
            "loadout:exact_weapon:T2 AP Submachine Gun",
            "loadout:exact_weapon:AP Boarding Pistol",
            "loadout:exact_weapon: Boarding Pistol",
            "loadout:exact_weapon:AP Flash Pulse",
            "loadout:exact_weapon:AP Heavy Rocket Launcher",
            "loadout:exact_weapon:AP Red Fury",
            "loadout:exact_weapon:AP Silenced Pistol",
            "loadout:exact_weapon:AP T2 Sniper Rifle",
            "loadout:exact_weapon:T2 Sniper Rifle",
            "loadout:exact_weapon:T2 AP Heavy Pistol",
            "loadout:exact_weapon:T2 Heavy Pistol",
            "loadout:exact_weapon:AP T2 Boarding Shotgun",
            "loadout:exact_weapon:T2 Chain-colt",
            "loadout:exact_weapon:T2 Thunderbolt",
        ],
        start=1,
    ):
        feature_rows.append(
            {
                "feature_key": feature_key,
                "occurrence_count": occurrence_count,
                "fit_occurrence_count": occurrence_count,
                "unique_isc_occurrence_count": occurrence_count,
                "estimated_points_average": float(occurrence_count),
                "average_cost_unit_occurrence_count": occurrence_count,
            }
        )

    estimates = _merge_feature_estimates_for_output(feature_rows)
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert rows_by_key["equipment:TinBot: ECM Guided [-6 | -9]"]["occurrence_count"] == 3
    assert rows_by_key["exact_weapon:Monofilament CC Weapon"]["occurrence_count"] == 12
    assert rows_by_key["exact_weapon:Mine Dispenser"]["occurrence_count"] == 21
    assert rows_by_key["exact_weapon:AP + DA CC Weapon"]["occurrence_count"] == 42
    assert rows_by_key["exact_weapon:AP Marksman Rifle"]["occurrence_count"] == 58
    assert rows_by_key["exact_weapon:AP Submachine Gun"]["occurrence_count"] == 17
    assert rows_by_key["exact_weapon:Boarding Pistol"]["occurrence_count"] == 37
    assert rows_by_key["exact_weapon:Flash Pulse"]["occurrence_count"] == 20
    assert rows_by_key["exact_weapon:Heavy Rocket Launcher"]["occurrence_count"] == 21
    assert rows_by_key["exact_weapon:Red Fury"]["occurrence_count"] == 22
    assert rows_by_key["exact_weapon:Silenced Pistol"]["occurrence_count"] == 23
    assert rows_by_key["exact_weapon:AP Sniper Rifle"]["occurrence_count"] == 49
    assert rows_by_key["exact_weapon:AP Heavy Pistol"]["occurrence_count"] == 53
    assert rows_by_key["exact_weapon:Boarding Shotgun"]["occurrence_count"] == 28
    assert rows_by_key["exact_weapon:Chain-colt"]["occurrence_count"] == 29
    assert rows_by_key["exact_weapon:AP Thunderbolt"]["occurrence_count"] == 30
    assert "exact_weapon:Vorpal CC Weapon" not in rows_by_key
    assert "exact_weapon:Mine Dispenser [Cybermines]" not in rows_by_key
    assert "exact_weapon:T2 Thunderbolt" not in rows_by_key


def test_cost_feature_estimate_output_merges_t2_boarding_shotgun_into_boarding_shotgun() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "loadout:exact_weapon:Boarding Shotgun",
                "occurrence_count": 3,
                "fit_occurrence_count": 3,
                "unique_isc_occurrence_count": 3,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 3,
            },
            {
                "feature_key": "loadout:exact_weapon:T2 Boarding Shotgun",
                "occurrence_count": 5,
                "fit_occurrence_count": 5,
                "unique_isc_occurrence_count": 5,
                "estimated_points_average": 2.0,
                "average_cost_unit_occurrence_count": 5,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    assert rows_by_key["exact_weapon:Boarding Shotgun"]["occurrence_count"] == 8
    assert rows_by_key["exact_weapon:Boarding Shotgun"]["estimated_points_average"] == pytest.approx(13 / 8)
    assert "exact_weapon:T2 Boarding Shotgun" not in rows_by_key


def test_cost_feature_estimate_output_merges_super_jump_variants() -> None:
    estimates = _merge_feature_estimates_for_output(
        [
            {
                "feature_key": "loadout:skill:Super-Jump",
                "occurrence_count": 2,
                "fit_occurrence_count": 2,
                "unique_isc_occurrence_count": 2,
                "estimated_points_average": 1.0,
                "average_cost_unit_occurrence_count": 2,
            },
            {
                "feature_key": "loadout:skill:Super-Jump [+3 in]",
                "occurrence_count": 3,
                "fit_occurrence_count": 3,
                "unique_isc_occurrence_count": 3,
                "estimated_points_average": 2.0,
                "average_cost_unit_occurrence_count": 3,
            },
            {
                "feature_key": "loadout:skill:Super-Jump [Jet Propulsion]",
                "occurrence_count": 5,
                "fit_occurrence_count": 5,
                "unique_isc_occurrence_count": 5,
                "estimated_points_average": 4.0,
                "average_cost_unit_occurrence_count": 5,
            },
        ]
    )
    rows_by_key = {row["feature_key"]: row for row in estimates}

    merged_key = "skill:Super-Jump | Super-Jump [+3 in] | Super-Jump [Jet Propulsion]"
    assert rows_by_key[merged_key]["occurrence_count"] == 10
    assert rows_by_key[merged_key]["estimated_points_average"] == pytest.approx(28 / 10)
    assert "skill:Super-Jump [+3 in]" not in rows_by_key


def test_low_ph_dodge_point_features_can_be_negative() -> None:
    assert not _is_non_negative_point_feature("loadout:skill:Dodge [PH=10]")
    assert not _is_non_negative_point_feature("chassis:skill:Dodge [PH=13]")
    assert _is_non_negative_point_feature("loadout:skill:Dodge [+3]")


def test_viral_vulnerability_point_feature_is_never_positive() -> None:
    assert _is_non_positive_point_feature("loadout:skill:Vulnerability [Viral]")
    assert _clamped_point_feature_estimate("loadout:skill:Vulnerability [Viral]", 1.5) == 0.0
    assert _clamped_point_feature_estimate("loadout:skill:Vulnerability [Viral]", -0.75) == -0.75


def test_attach_cost_bloat_scores_counts_configured_and_contextual_bloat() -> None:
    profiles = pd.DataFrame(
        [
            {
                "unit_option_name": "BLOAT TEST",
                "points": 20,
                "type": "LI",
                "category": "Line Troops",
                "cc": 18,
                "bs": 12,
                "ph": 13,
                "wip": 13,
                "arm": 0,
                "bts": 0,
                "w": 1,
                "move_first": 4,
                "move_second": 4,
                "s": 2,
                "is_irregular": False,
                "is_impetuous": False,
                "is_hackable": False,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Chain Rifle"]),
                "skill_names_json": json.dumps(
                    [
                        "Courage",
                        "Booty",
                        "Sixth Sense",
                        "Stealth",
                        "Natural Born Warrior",
                        "Berserk [+3]",
                        "Dodge [+3 in]",
                        "Guard",
                    ]
                ),
                "equipment_names_json": json.dumps([]),
                "peripherals_json": json.dumps([]),
                "fireteams_json": json.dumps([]),
            },
            {
                "unit_option_name": "EXCEPTION TEST",
                "points": 20,
                "type": "HI",
                "category": "Heavy Infantry",
                "cc": 21,
                "bs": 10,
                "ph": 10,
                "wip": 10,
                "arm": 3,
                "bts": 6,
                "w": 2,
                "move_first": 4,
                "move_second": 4,
                "s": 2,
                "is_irregular": False,
                "is_impetuous": False,
                "is_hackable": True,
                "is_specialist": False,
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(
                    [
                        "Sixth Sense",
                        "Stealth",
                        "Natural Born Warrior",
                        "Martial Arts L1",
                        "Berserk [+3]",
                        "Guard",
                    ]
                ),
                "equipment_names_json": json.dumps(["Hacking Device"]),
                "peripherals_json": json.dumps([]),
                "fireteams_json": json.dumps([]),
            },
        ]
    )
    cost_feature_estimates = pd.DataFrame(
        [
            {"feature_key": "skill:Courage", "estimated_points_average": 1.5},
            {"feature_key": "skill:Booty", "estimated_points_average": 4.0},
            {"feature_key": "skill:Sixth Sense", "estimated_points_average": 1.0},
            {"feature_key": "skill:Stealth", "estimated_points_average": 1.0},
            {"feature_key": "skill:Natural Born Warrior", "estimated_points_average": 1.0},
            {"feature_key": "skill:Berserk [+3]", "estimated_points_average": 1.0},
            {"feature_key": "skill:Dodge [+1SD | +3 in | ARM +3]", "estimated_points_average": 0.6},
            {"feature_key": "skill:Guard", "estimated_points_average": 0.5},
            {"feature_key": "skill:Martial Arts L1 | Martial Arts L2", "estimated_points_average": 2.0},
            {"feature_key": "attribute:PH13", "estimated_points_average": 3.0},
            {"feature_key": "attribute:WIP13", "estimated_points_average": 2.0},
            {"feature_key": "attribute:CC18", "estimated_points_average": 1.0},
            {"feature_key": "attribute:BS12", "estimated_points_average": 2.0},
        ]
    )

    enriched = attach_cost_bloat_scores(profiles, cost_feature_estimates)

    assert enriched.loc[0, "bloated_abs"] == pytest.approx(13.6)
    assert enriched.loc[0, "bloated_rel"] == pytest.approx(68.0)
    assert enriched.loc[1, "bloated_abs"] == pytest.approx(0.0)
    assert enriched.loc[1, "bloated_rel"] == pytest.approx(0.0)


def test_exact_option_features_are_fit_before_similar_backoff_features() -> None:
    feature_rows = [
        {
            "loadout:exact_weapon:Test Rifle": 1.0,
            "loadout:weapon_role:active_turn_burst_weapon": 1.0,
        }
        for _ in range(20)
    ]
    feature_keys = [
        "loadout:exact_weapon:Test Rifle",
        "loadout:weapon_role:active_turn_burst_weapon",
    ]

    coefficients = _fit_feature_model_with_exact_first_backoff(
        feature_rows,
        [5.0 for _ in feature_rows],
        feature_keys=feature_keys,
        counts=Counter({key: len(feature_rows) for key in feature_keys}),
        ridge_alpha=0.01,
        non_negative_keys=set(feature_keys),
    )

    assert coefficients["loadout:exact_weapon:Test Rifle"] > 4.9
    assert coefficients["loadout:weapon_role:active_turn_burst_weapon"] < 0.05


def test_cost_analysis_deduplicates_sectorial_repeats() -> None:
    rows = unit_profiles_df().to_dict("records")
    repeated_orc = dict(rows[1])
    repeated_orc.update(
        {
            "sectorial_id": 102,
            "sectorial": "Neoterra Capitaline Army",
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, repeated_orc]), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]

    hacking_device = estimates[estimates["feature_key"] == "equipment:Hacking Device"].iloc[0]
    hi_type = estimates[estimates["feature_key"] == "type:HI"].iloc[0]
    assert hacking_device["occurrence_count"] == 1
    assert hi_type["occurrence_count"] == 2


def test_cost_analysis_validates_feature_occurrences_by_unique_isc() -> None:
    rows = []
    base = unit_profiles_df().iloc[0].to_dict()
    for unit_index in range(2):
        for option_index, points in enumerate([20, 24]):
            rows.append(
                {
                    **base,
                    "unit_id": 100 + unit_index,
                    "isc": f"Camo Unit {unit_index}",
                    "profile_id": 1000 + unit_index,
                    "option_id": 10000 + unit_index * 10 + option_index,
                    "option_name": f"CAMO {option_index}",
                    "unit_option_name": f"CAMO {option_index}",
                    "points": points,
                    "skill_names_json": json.dumps(["Camouflage", "Mimetism [-3]"]),
                    "weapon_names_json": json.dumps(
                        ["Combi Rifle"] if option_index == 0 else ["Combi Rifle", "Panzerfaust"]
                    ),
                }
            )

    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]

    for feature_key in ("skill:Camouflage", "skill_level_flag:mimetism_3"):
        feature = estimates[estimates["feature_key"] == feature_key].iloc[0]
        assert feature["fit_occurrence_count"] == 2
        assert feature["unique_isc_occurrence_count"] == 2
        assert feature["occurrence_count"] == 2
        assert feature["occurrence_validation"] == "ok"

    assert "secondary_weapon:Panzerfaust" not in set(estimates["feature_key"])
    panzerfaust = estimates[estimates["feature_key"] == "exact_weapon:Panzerfaust"].iloc[0]
    assert panzerfaust["fit_occurrence_count"] == 2
    assert panzerfaust["unique_isc_occurrence_count"] == 2
    assert panzerfaust["occurrence_count"] == 2


def test_cost_analysis_excludes_aggregate_rows_from_point_model() -> None:
    rows = unit_profiles_df().to_dict("records")
    aggregate_row = dict(rows[0])
    aggregate_row.update(
        {
            "unit_id": 7,
            "isc": "TAG Pilot",
            "profile_id": 70,
            "option_id": 700,
            "option_name": "PILOT",
            "unit_option_name": "PILOT [Combi Rifle]",
            "points": 12,
            "is_peripheral": True,
            "weapon_names_json": json.dumps(["Unique Aggregate Gun"]),
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, aggregate_row]), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]
    combined_exceptions = tables["unit_cost_combined_exceptions"]

    assert "weapon:Unique Aggregate Gun" not in set(estimates["feature_key"])
    assert 7 not in set(combined_exceptions["unit_id"])


def test_cost_analysis_keeps_transmutation_primary_and_excludes_secondary_state() -> None:
    rows = unit_profiles_df().to_dict("records")
    full_power = dict(rows[3])
    full_power.update(
        {
            "unit_id": 81,
            "isc": "Triphammer",
            "profile_id": 810,
            "profile_name": "FULL POWER",
            "option_id": 8100,
            "option_name": "TRIPHAMMER",
            "unit_option_name": "TRIPHAMMER [AP Spitfire]",
            "points": 53,
            "swc": 1.5,
            "skill_names_json": json.dumps(["Tactical Awareness", "Transmutation [2]"]),
            "weapon_names_json": json.dumps(["AP Spitfire", "Heavy Flamethrower"]),
        }
    )
    battle_ravaged = dict(full_power)
    battle_ravaged.update(
        {
            "profile_id": 811,
            "profile_name": "BATTLE-RAVAGED",
            "option_id": 8101,
            "option_name": "TRIPHAMMER BATTLE-RAVAGED",
            "unit_option_name": "TRIPHAMMER BATTLE-RAVAGED [AP Spitfire]",
            "skill_names_json": json.dumps(["Tactical Awareness"]),
            "weapon_names_json": json.dumps(["Unique Battle-Ravaged Gun"]),
        }
    )

    tables = build_cost_analysis_tables(
        pd.DataFrame([*rows, full_power, battle_ravaged]),
        ridge_alpha=0.5,
    )
    estimates = tables["cost_feature_estimates"]
    predictions = tables["unit_cost_profile_predictions"]

    assert "flag:two_phase" not in set(estimates["feature_key"])
    assert "weapon:Unique Battle-Ravaged Gun" not in set(estimates["feature_key"])
    assert "TRIPHAMMER [AP Spitfire]" in set(predictions["unit_option_name"])
    assert "TRIPHAMMER BATTLE-RAVAGED [AP Spitfire]" not in set(predictions["unit_option_name"])

    triphammer = predictions[predictions["unit_option_name"] == "TRIPHAMMER [AP Spitfire]"].iloc[0]
    assert "chassis:flag:two_phase" not in set(json.loads(triphammer["modeled_features_json"]))


def test_profile_predictions_estimate_peripheral_packages_and_display_details() -> None:
    rows = unit_profiles_df().to_dict("records")
    controller = dict(rows[0])
    controller.update(
        {
            "unit_id": 80,
            "isc": "Auxilia Controller",
            "profile_id": 800,
            "option_id": 8000,
            "option_name": "CONTROLLER",
            "unit_option_name": "CONTROLLER [Combi Rifle + AUXBOT]",
            "points": 18,
            "known_swc_exception": "undercosted",
            "peripherals_json": json.dumps(
                [
                    {
                        "isc": "Auxbot",
                        "option_name": "AUXBOT",
                        "points": 4,
                        "swc": "0",
                        "attributes": {
                            "move": [15, 10],
                            "cc": 8,
                            "bs": 10,
                            "ph": 10,
                            "wip": 10,
                            "arm": 0,
                            "bts": 0,
                            "w": 1,
                            "s": 1,
                            "type": "REM",
                        },
                        "main_weapons": [{"name": "Heavy Flamethrower"}],
                        "weapon_names": ["Heavy Flamethrower"],
                        "skills": [
                            {"skill_name": "Peripheral [Synchronized]"},
                            {"skill_name": "Neurocinetics"},
                        ],
                        "equipment": [],
                    }
                ]
            ),
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, controller]), ridge_alpha=0.5)
    prediction = tables["unit_cost_profile_predictions"][
        tables["unit_cost_profile_predictions"]["unit_option_name"]
        == "CONTROLLER [Combi Rifle + AUXBOT]"
    ].iloc[0]
    peripheral_estimates = json.loads(prediction["peripheral_estimates_json"])

    assert prediction["known_swc_exception"] == "undercosted"
    assert prediction["option_name"] == "CONTROLLER + AUXBOT [Heavy Flamethrower, Neurocinetics]"
    assert prediction["peripheral_count"] == 1
    assert prediction["peripheral_actual_points_sum"] == 4
    estimated_parent_plus_peripherals = (
        prediction["estimated_parent_without_peripherals"] + prediction["estimated_peripherals_value"]
    )
    assert prediction["peripheral_rebate_estimate"] == pytest.approx(
        prediction["predicted_points"] - estimated_parent_plus_peripherals
    )
    assert prediction["actual_peripheral_rebate"] == pytest.approx(
        prediction["points"] - estimated_parent_plus_peripherals
    )
    assert peripheral_estimates[0]["option_name"] == "AUXBOT"
    assert peripheral_estimates[0]["actual_points"] == 4
    assert peripheral_estimates[0]["type"] == "REM"
    assert peripheral_estimates[0]["weapons"] == ["Heavy Flamethrower"]


def test_cost_analysis_occurrence_validation_counts_deduped_iscs_before_aggregate_exclusion() -> None:
    rows = []
    base = unit_profiles_df().iloc[0].to_dict()
    for option_index, points in enumerate([20, 24]):
        rows.append(
            {
                **base,
                "unit_id": 300,
                "isc": "Karhu Special Group",
                "profile_id": 3000,
                "option_id": 30000 + option_index,
                "option_name": f"KARHU {option_index}",
                "unit_option_name": f"KARHU {option_index}",
                "points": points,
                "skill_names_json": json.dumps(["Mimetism [-3]"]),
                "weapon_names_json": json.dumps(
                    ["Combi Rifle"] if option_index == 0 else ["Combi Rifle", "Panzerfaust"]
                ),
            }
        )

    aggregate_mimetism_row = dict(base)
    aggregate_mimetism_row.update(
        {
            "unit_id": 310,
            "isc": "Black A.I.R.",
            "profile_id": 3100,
            "option_id": 31000,
            "option_name": "BLACK A.I.R.",
            "unit_option_name": "BLACK A.I.R.",
            "points": 18,
            "is_peripheral": True,
            "skill_names_json": json.dumps(["Mimetism [-3]"]),
            "weapon_names_json": json.dumps(["Unique Aggregate Gun"]),
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, aggregate_mimetism_row]), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]

    mimetism = estimates[estimates["feature_key"] == "skill_level_flag:mimetism_3"].iloc[0]
    assert mimetism["fit_occurrence_count"] == 1
    assert mimetism["unique_isc_occurrence_count"] == 2
    assert mimetism["occurrence_count"] == 2
    assert mimetism["occurrence_validation"] == "unique_isc_above_fit_count"
    assert "skill:Mimetism [-3]" not in set(estimates["feature_key"])
    assert "weapon:Unique Aggregate Gun" not in set(estimates["feature_key"])


def test_removed_and_rare_features_are_zeroed_instead_of_learned() -> None:
    rows = unit_profiles_df().to_dict("records")
    symbiomate_row = dict(rows[0])
    symbiomate_row.update(
        {
            "option_id": 101,
            "option_name": "SYMBIO",
            "unit_option_name": "SYMBIO [SymbioMate]",
            "points": 25,
            "equipment_names_json": json.dumps(["SymbioMate"]),
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, symbiomate_row]), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]

    symbiomate_feature = estimates[
        estimates["feature_key"] == "equipment:SymbioMate"
    ].iloc[0]
    assert symbiomate_feature["occurrence_count"] == 1
    assert symbiomate_feature["estimated_points_average"] == 0.0


def test_transmutation_skill_point_features_are_zeroed() -> None:
    rows = []
    base = unit_profiles_df().iloc[0].to_dict()
    for index in range(12):
        rows.append(
            {
                **base,
                "unit_id": 500 + index,
                "isc": f"Transmutation Unit {index}",
                "profile_id": 5000 + index,
                "option_id": 50000 + index,
                "option_name": f"TRANSMUTATION {index}",
                "unit_option_name": f"TRANSMUTATION {index}",
                "points": 35,
                "skill_names_json": json.dumps(["Transmutation [Auto]"]),
            }
        )

    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.01)
    estimates = tables["cost_feature_estimates"]

    transmutation = estimates[estimates["feature_key"] == "skill:Transmutation"].iloc[0]
    assert transmutation["occurrence_count"] == 12
    assert transmutation["estimated_points_average"] == 0.0


def test_removed_point_features_are_not_modeled() -> None:
    rows = []
    base = unit_profiles_df().iloc[0].to_dict()
    for index in range(12):
        rows.append(
            {
                **base,
                "unit_id": 200 + index,
                "isc": f"No Cube Unit {index}",
                "profile_id": 2000 + index,
                "option_id": 20000 + index,
                "option_name": f"NO CUBE {index}",
                "unit_option_name": f"NO CUBE {index}",
                "points": 30,
                "has_cube": False,
                "is_hackable": True,
                "skill_names_json": json.dumps(["Shasvastii"]),
                "peripherals_json": json.dumps(
                    [
                        {
                            "option_name": "AUXBOT",
                            "weapon_names": ["Heavy Flamethrower"],
                            "skills": ["Peripheral [Synchronized]"],
                        }
                    ]
                ),
            }
        )
        rows.append(
            {
                **base,
                "unit_id": 300 + index,
                "isc": f"Cube Unit {index}",
                "profile_id": 3000 + index,
                "option_id": 30000 + index,
                "option_name": f"CUBE {index}",
                "unit_option_name": f"CUBE {index}",
                "points": 10,
                "has_cube": True,
                "is_hackable": True,
            }
        )

    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.01)
    estimates = tables["cost_feature_estimates"]
    feature_keys = set(estimates["feature_key"])

    assert "flag:cube" not in feature_keys
    assert "flag:hackable" not in feature_keys
    assert "skill:Shasvastii" not in feature_keys
    assert "peripheral:peripheral_count" not in feature_keys
    assert "peripheral:peripheral_order_efficiency" not in feature_keys


def test_protected_point_features_are_not_negative() -> None:
    rows = [
        {
            **unit_profiles_df().iloc[0].to_dict(),
            "unit_id": 20,
            "profile_id": 200,
            "option_id": 2000,
            "option_name": "BASE",
            "unit_option_name": "BASE [Combi Rifle]",
            "points": 10,
            "skill_names_json": json.dumps(["Regular"]),
            "equipment_names_json": json.dumps([]),
        }
    ]
    for index in range(12):
        rows.append(
            {
                **rows[0],
                "option_id": 2100 + index,
                "option_name": f"FRENZY {index}",
                "unit_option_name": f"FRENZY {index}",
                "points": 20,
                "skill_names_json": json.dumps(["Frenzy"]),
            }
        )
        rows.append(
            {
                **rows[0],
                "option_id": 2200 + index,
                "option_name": f"GEAR {index}",
                "unit_option_name": f"GEAR {index}",
                "points": 11,
                "skill_names_json": json.dumps(["Frenzy"]),
                "equipment_names_json": json.dumps(["Discount Gear"]),
            }
        )

    tables = build_cost_analysis_tables(pd.DataFrame(rows), ridge_alpha=0.01)
    estimates = tables["cost_feature_estimates"]
    gear_feature = estimates[
        estimates["feature_key"] == "equipment:Discount Gear"
    ].iloc[0]

    assert gear_feature["occurrence_count"] == 12
    assert gear_feature["estimated_points_average"] >= 0


def test_build_cost_analysis_tables_estimates_features_and_exceptions() -> None:
    tables = build_cost_analysis_tables(unit_profiles_df(), ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]
    point_exceptions = tables["unit_cost_points_exceptions"]
    swc_exceptions = tables["unit_cost_swc_exceptions"]
    combined_exceptions = tables["unit_cost_combined_exceptions"]

    assert {
        "cost_feature_estimates",
        "unit_cost_profile_predictions",
        "unit_cost_pairwise_deltas",
        "cost_validation",
        "cost_residual_patterns",
        "unit_cost_points_exceptions",
        "unit_cost_swc_exceptions",
        "unit_cost_combined_exceptions",
    } == set(tables)
    assert "weapon:Combi Rifle" not in set(estimates["feature_key"])
    assert "equipment:Hacking Device" in set(estimates["feature_key"])
    assert "equipment_role:hacking_defense" not in set(estimates["feature_key"])
    assert "equipment_role:hacking_device" not in set(estimates["feature_key"])
    assert "equipment_role:visibility_tool" not in set(estimates["feature_key"])
    assert "derived:bts_wounds" not in set(estimates["feature_key"])
    assert "profile_role:hacker" not in set(estimates["feature_key"])
    assert "profile_role:tag_heavy" not in set(estimates["feature_key"])
    assert not any(estimates["feature_key"].str.startswith("hacking_package:"))
    assert "attribute:BS11" in set(estimates["feature_key"])
    assert "attribute:VITA/STR2" in set(estimates["feature_key"])
    assert "attribute:move_first4" in set(estimates["feature_key"])
    assert "attribute:move_total8" in set(estimates["feature_key"])
    assert not any(estimates["feature_key"].str.startswith("attribute_raw:"))
    assert not any(estimates["feature_key"].str.match(r"attribute:.*_above_"))
    assert "attribute:move_first" not in set(estimates["feature_key"])
    assert "attribute:move_second" not in set(estimates["feature_key"])
    assert "skill_level:mimetism" not in set(estimates["feature_key"])
    assert "skill:Mimetism [-3]" not in set(estimates["feature_key"])
    assert "interaction:mimetism_level_wounds" not in set(estimates["feature_key"])
    assert "type:HI" in set(estimates["feature_key"])
    assert "type:LI/MI/SK/WB" in set(estimates["feature_key"])
    assert not {"type:LI", "type:MI", "type:SK", "type:WB"} & set(estimates["feature_key"])
    assert "flag:irregular" in set(estimates["feature_key"])
    assert "flag:impetuous" in set(estimates["feature_key"])
    assert not any(estimates["feature_key"].str.startswith("vision_control:"))
    assert not any(estimates["feature_key"].str.startswith("faction:"))
    assert not any(estimates["feature_key"].str.startswith("sectorial:"))
    assert not any(estimates["feature_key"].str.startswith("silhouette:"))
    assert "category:line_troops" not in set(estimates["feature_key"])
    assert "swc_weapon_class:contextual_1_5_or_1_anchor" not in set(estimates["feature_key"])
    assert "attribute:ava" not in set(estimates["feature_key"])
    assert "base:intercept" not in set(estimates["feature_key"])
    assert "weapon:Unique Free Rifle" not in set(estimates["feature_key"])
    assert "skill:Unique Free Skill" not in set(estimates["feature_key"])
    assert "equipment:Unique Free Gear" not in set(estimates["feature_key"])
    assert {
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
    } == set(estimates.columns)
    assert "estimated_swc" not in estimates.columns
    assert {
        "estimated_points",
        "estimated_points_TAG",
        "estimated_swc_TAG",
        "estimated_points_HI",
        "estimated_swc_HI",
        "estimated_points_LOW_POINTS",
        "estimated_swc_LOW_POINTS",
        "estimated_points_MEDIUM_POINTS",
        "estimated_swc_MEDIUM_POINTS",
        "estimated_points_HIGH_POINTS",
        "estimated_swc_HIGH_POINTS",
    }.isdisjoint(estimates.columns)
    assert not {
        "mean_points_when_present",
        "mean_swc_when_present",
        "mean_points_delta",
        "mean_swc_delta",
    } & set(estimates.columns)
    arm_feature = estimates[estimates["feature_key"] == "attribute:ARM1"].iloc[0]
    assert pd.notna(arm_feature["estimated_points_average"])
    assert arm_feature["estimated_points_average"] >= 0.0
    assert "primary_weapon:HMG" not in set(estimates["feature_key"])
    hmg_feature = estimates[estimates["feature_key"] == "exact_weapon:Heavy Machine Gun"].iloc[0]
    assert pd.notna(hmg_feature["estimated_points_average"])
    assert 5 not in set(combined_exceptions["unit_id"])
    assert {
        "predicted_points",
        "point_residual",
        "confidence",
        "modeled_features_json",
    } <= set(point_exceptions.columns)
    assert "predicted_swc" not in point_exceptions.columns
    assert {
        "predicted_swc",
        "delta_prediction",
        "points",
        "swc_heuristic_rules_json",
        "valid_heuristic_occurence",
        "is_lieutenant",
        "is_irregular",
        "skills",
        "equipment",
        "weapons",
    } <= set(swc_exceptions.columns)
    swc_category_columns = [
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
    ]
    assert list(swc_exceptions.columns[-len(swc_category_columns) :]) == swc_category_columns
    assert "predicted_points" not in swc_exceptions.columns
    assert not {
        "sectorial_id",
        "faction_id",
        "faction",
        "unit_id",
        "profile_id",
        "profile_name",
        "isc",
        "unit_name",
        "option_id",
        "option_name",
        "swc_residual",
        "swc_residual_z",
        "swc_cost_flag",
        "Special_deploy",
        "is_hiding",
    } & set(swc_exceptions.columns)
    assert {
        "predicted_points",
        "predicted_swc",
        "point_residual",
        "swc_residual",
        "confidence",
        "cost_exception_score",
        "modeled_features_json",
        "swc_heuristic_rules_json",
        "valid_heuristic_occurence",
    } <= set(combined_exceptions.columns)
    squalo = swc_exceptions[
        swc_exceptions["unit_option_name"] == "SQUALO HMG [Heavy Machine Gun]"
    ].iloc[0]
    assert squalo["predicted_swc"] == 1.5
    assert squalo["delta_prediction"] == 0.5
    assert squalo["points"] == 78
    assert not bool(squalo["is_lieutenant"])
    assert not bool(squalo["is_irregular"])
    assert bool(squalo["Premium Weapons"])
    assert not bool(squalo["Good Weapons"])
    assert bool(squalo["Mobile"])
    assert not bool(squalo["Minelayer"])
    assert not bool(squalo["Chain Of Command"])
    assert bool(squalo["Premium Types"])
    assert json.loads(squalo["skills"]) == ["Tactical Awareness"]
    assert json.loads(squalo["equipment"]) == []
    assert json.loads(squalo["weapons"]) == ["Heavy Machine Gun"]
    assert "tag_hmg_premium_context_1_5" in json.loads(squalo["swc_heuristic_rules_json"])
    for modeled_features in combined_exceptions["modeled_features_json"]:
        feature_keys = set(json.loads(modeled_features))
        assert "chassis:attribute:ava" not in feature_keys
        assert "base:intercept" not in feature_keys
        assert not any(key in {"swc", "predicted_swc", "delta_prediction"} for key in feature_keys)
        assert not any(key.startswith("type:") for key in feature_keys)
        assert not any(key.startswith("vision_control:") for key in feature_keys)
        assert not any(key.startswith("faction:") for key in feature_keys)
        assert not any(key.startswith("sectorial:") for key in feature_keys)
        assert not any(key.startswith("chassis:silhouette:") for key in feature_keys)

    profile_predictions = tables["unit_cost_profile_predictions"]
    pairwise_deltas = tables["unit_cost_pairwise_deltas"]
    validation = tables["cost_validation"]
    residual_patterns = tables["cost_residual_patterns"]
    assert {
        "predicted_points",
        "point_training_outlier",
        "additive_predicted_points",
        "pairwise_adjusted_prediction",
        "pairwise_blend_weight",
        "point_expectation_label",
        "estimated_chassis_value",
        "estimated_loadout_value",
        "same_unit_pairwise_prediction",
        "unit_family_residual",
        "loadout_residual_after_family_adjustment",
        "confidence",
        "absolute_residual_percentage",
    } <= set(profile_predictions.columns)
    prediction_columns = list(profile_predictions.columns)
    option_index = prediction_columns.index("unit_option_name")
    assert prediction_columns[option_index + 1 : option_index + 8] == [
        "points",
        "predicted_points",
        "point_residual",
        "absolute_residual",
        "absolute_residual_percentage",
        "point_expectation_label",
        "confidence",
    ]
    assert (
        prediction_columns.index("absolute_residual_percentage")
        == prediction_columns.index("absolute_residual") + 1
    )
    assert not {
        "sectorial_id",
        "faction_id",
        "unit_id",
        "profile_id",
        "option_id",
        "unit_family_key",
        "swc_exception_point_context",
        "troop_type_residual_correction",
        "estimated_parent_plus_peripherals",
        "point_cost_flag",
    } & set(profile_predictions.columns)
    percentage_rows = profile_predictions[
        profile_predictions["absolute_residual"].notna() & profile_predictions["points"].gt(0)
    ]
    assert not percentage_rows.empty
    for _, prediction_row in percentage_rows.iterrows():
        assert prediction_row["absolute_residual_percentage"] == pytest.approx(
            prediction_row["absolute_residual"] / prediction_row["points"] * 100.0
        )
    assert "ORC HMG [Heavy Machine Gun]" in set(pairwise_deltas["higher_unit_option_name"])
    orc_hmg_delta = pairwise_deltas[
        (pairwise_deltas["lower_unit_option_name"] == "ORC [Combi Rifle]")
        & (pairwise_deltas["higher_unit_option_name"] == "ORC HMG [Heavy Machine Gun]")
    ].iloc[0]
    assert orc_hmg_delta["changed_feature_count"] == 1
    assert orc_hmg_delta["main_warning"] == ""
    assert orc_hmg_delta["points_delta"] == 10
    assert any(
        row["feature_key"] == "exact_weapon:Heavy Machine Gun"
        for row in json.loads(orc_hmg_delta["feature_delta_json"])
    )
    bundled_hacker_swap = pairwise_deltas[
        (pairwise_deltas["lower_unit_option_name"] == "ORC Hacker [Combi Rifle]")
        & (pairwise_deltas["higher_unit_option_name"] == "ORC HMG [Heavy Machine Gun]")
    ].iloc[0]
    assert bundled_hacker_swap["changed_feature_count"] > 2
    assert bundled_hacker_swap["main_warning"] == "multiple_features_changed"
    assert {
        "profile_level_training_residual",
        "random_split",
        "grouped_by_unit_family",
        "grouped_by_faction",
        "grouped_by_sectorial",
        "leave_one_large_unit_family_out",
    } <= set(validation["validation_name"])
    random_validation = validation[validation["validation_name"] == "random_split"].iloc[0]
    assert random_validation["split_strategy"] == "RandomKFold(profile)"
    grouped_validation = validation[validation["validation_name"] == "grouped_by_unit_family"].iloc[0]
    assert grouped_validation["split_strategy"] == "GroupKFold(unit_family)"
    faction_validation = validation[validation["validation_name"] == "grouped_by_faction"].iloc[0]
    assert faction_validation["split_strategy"] == "GroupKFold(faction)"
    sectorial_validation = validation[validation["validation_name"] == "grouped_by_sectorial"].iloc[0]
    assert sectorial_validation["split_strategy"] == "GroupKFold(sectorial)"
    large_family_validation = validation[validation["validation_name"] == "leave_one_large_unit_family_out"].iloc[0]
    assert large_family_validation["split_strategy"] == "LeaveOneGroupOut(large_unit_family)"
    assert grouped_validation["mae"] >= 0
    assert 0 <= grouped_validation["average_accuracy_percentage"] <= 100
    assert {
        "feature_or_combo",
        "family_count",
        "faction_count",
        "max_family_share",
        "cross_validated_stability",
    } <= set(residual_patterns.columns)
    assert {"unit_family", "troop_type"} <= set(residual_patterns["pattern_kind"])
    assert not {"faction", "sectorial", "silhouette"} & set(residual_patterns["pattern_kind"])
    assert "silhouette" not in set(profile_predictions.columns)
    blended_rows = profile_predictions[
        profile_predictions["additive_predicted_points"].notna()
        & profile_predictions["pairwise_adjusted_prediction"].notna()
    ]
    assert not blended_rows.empty
    legacy_blend_deltas = []
    for _, prediction_row in blended_rows.head(10).iterrows():
        assert 0 <= prediction_row["pairwise_blend_weight"] <= 0.50 * POINT_PAIRWISE_BLEND_SCALE
        legacy_blend = (
            prediction_row["additive_predicted_points"] * (1 - prediction_row["pairwise_blend_weight"])
            + prediction_row["pairwise_adjusted_prediction"] * prediction_row["pairwise_blend_weight"]
        )
        assert math.isfinite(legacy_blend)
        assert prediction_row["predicted_points"] == pytest.approx(
            prediction_row["points"] - prediction_row["point_residual"]
        )
        legacy_blend_deltas.append(abs(prediction_row["predicted_points"] - legacy_blend))
    assert max(legacy_blend_deltas) > 0
    assert (
        blended_rows["predicted_points"] - blended_rows["additive_predicted_points"]
    ).abs().max() > 0


def test_swc_exception_counts_valid_rows_with_matching_heuristic_rules() -> None:
    rows = unit_profiles_df().to_dict("records")
    valid_squalo = dict(rows[3])
    valid_squalo.update(
        {
            "option_id": 401,
            "option_name": "SQUALO HMG VALID",
            "unit_option_name": "SQUALO HMG VALID [Heavy Machine Gun]",
            "swc": 1.5,
        }
    )

    tables = build_cost_analysis_tables(pd.DataFrame([*rows, valid_squalo]), ridge_alpha=0.5)
    swc_exceptions = tables["unit_cost_swc_exceptions"]
    combined_exceptions = tables["unit_cost_combined_exceptions"]
    squalo = swc_exceptions[
        swc_exceptions["unit_option_name"] == "SQUALO HMG [Heavy Machine Gun]"
    ].iloc[0]
    combined_squalo = combined_exceptions[
        combined_exceptions["unit_option_name"] == "SQUALO HMG [Heavy Machine Gun]"
    ].iloc[0]

    assert squalo["predicted_swc"] == 1.5
    assert squalo["delta_prediction"] == 0.5
    assert json.loads(squalo["swc_heuristic_rules_json"]) == ["tag_hmg_premium_context_1_5"]
    assert squalo["valid_heuristic_occurence"] == 1
    assert combined_squalo["valid_heuristic_occurence"] == 1
    assert "SQUALO HMG VALID [Heavy Machine Gun]" not in set(swc_exceptions["unit_option_name"])


def test_swc_mobile_category_requires_forward_deployment_8_not_4() -> None:
    base = unit_profiles_df().iloc[0].to_dict()

    knight_of_justice = dict(base)
    knight_of_justice.update(
        {
            "type": "HI",
            "profile_name": "KNIGHT OF JUSTICE",
            "option_name": "KNIGHT OF JUSTICE",
            "unit_option_name": "KNIGHT OF JUSTICE [Forward Deployment [+4 in]]",
            "weapon_names_json": json.dumps(["Red Fury"]),
            "skill_names_json": json.dumps(["Forward Deployment [+4 in]", "BS Attack [+1SD]"]),
        }
    )

    flags = swc_profile_category_flags(knight_of_justice)
    swc, rules = swc_cost_heuristic(knight_of_justice)
    assert bool(flags["Deployed"])
    assert not bool(flags["Mobile"])
    assert swc == 1.0
    assert "red_fury_hi_1_0" in rules
    assert "red_fury_hi_vh_bs_attack_mobile_1_5" not in rules

    forward_deployment_8 = dict(knight_of_justice)
    forward_deployment_8["skill_names_json"] = json.dumps(
        ["Forward Deployment [+8 in]", "BS Attack [+1SD]"]
    )

    flags = swc_profile_category_flags(forward_deployment_8)
    swc, rules = swc_cost_heuristic(forward_deployment_8)
    assert bool(flags["Deployed"])
    assert bool(flags["Mobile"])
    assert swc == 1.5
    assert "red_fury_hi_vh_bs_attack_mobile_1_5" in rules


def test_swc_vision_control_trusts_explicit_empty_export_detail() -> None:
    row = unit_profiles_df().iloc[0].to_dict()
    row.update(
        {
            "weapon_names_json": json.dumps(
                ["Rifle", "Grenade Launcher", "Smoke Grenade Launcher"]
            ),
            "has_vision_control": json.dumps([]),
        }
    )

    flags = swc_profile_category_flags(row)
    legacy_row = dict(row)
    legacy_row.pop("has_vision_control")
    legacy_flags = swc_profile_category_flags(legacy_row)

    assert not bool(flags["Vision Control"])
    assert bool(legacy_flags["Vision Control"])


def test_spaced_disco_baller_counts_for_cost_features_and_vision_control() -> None:
    row = unit_profiles_df().iloc[0].to_dict()
    row.update(
        {
            "weapon_names_json": json.dumps(["Combi Rifle", "Flash Pulse", "Disco Baller"]),
            "has_vision_control": json.dumps([]),
        }
    )

    features = row_cost_features(row)
    flags = swc_profile_category_flags(row)

    assert features["loadout:exact_weapon:Disco Baller"] == 1.0
    assert bool(flags["Vision Control"])


def test_swc_cost_heuristic_uses_weapon_tag_hacking_and_minelayer_rules() -> None:
    rows = unit_profiles_df().to_dict("records")

    orc_swc, orc_rules = swc_cost_heuristic(rows[1])
    assert orc_swc == 0.5
    assert "standard_or_evo_hacking_device_0_5" in orc_rules

    kazak_swc, kazak_rules = swc_cost_heuristic(rows[2])
    assert kazak_swc == 1.0
    assert "hmg_premium_context_1_5" in kazak_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" in kazak_rules

    tr_rem_hmg = dict(rows[0])
    tr_rem_hmg.update(
        {
            "type": "REM",
            "category": "Support Troops",
            "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
            "skill_names_json": json.dumps(["Total Reaction"]),
        }
    )
    assert swc_cost_heuristic(tr_rem_hmg) == (
        1.0,
        ["hmg_low_swc_context_1_0"],
    )
    tr_rem_hmg_two_wounds = dict(tr_rem_hmg)
    tr_rem_hmg_two_wounds["w"] = 2
    tr_rem_hmg_two_wounds_swc, tr_rem_hmg_two_wounds_rules = swc_cost_heuristic(
        tr_rem_hmg_two_wounds
    )
    assert tr_rem_hmg_two_wounds_swc == 1.5
    assert "hmg_premium_context_1_5" in tr_rem_hmg_two_wounds_rules
    assert "hmg_low_swc_context_1_0" not in tr_rem_hmg_two_wounds_rules

    elite_li_hmg = dict(rows[0])
    elite_li_hmg.update(
        {
            "type": "LI",
            "category": "Veteran Troops",
            "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
        }
    )
    elite_li_hmg_swc, elite_li_hmg_rules = swc_cost_heuristic(elite_li_hmg)
    assert elite_li_hmg_swc == 1.0
    assert "hmg_low_swc_context_1_0" in elite_li_hmg_rules
    assert "hmg_premium_context_1_5" not in elite_li_hmg_rules

    line_li_hmg = dict(elite_li_hmg)
    line_li_hmg["category"] = "Line Troops"
    assert swc_cost_heuristic(line_li_hmg) == (
        1.0,
        ["hmg_low_swc_context_1_0"],
    )

    garrison_mi_hmg = dict(elite_li_hmg)
    garrison_mi_hmg.update({"type": "MI", "category": "Garrison Troops"})
    assert swc_cost_heuristic(garrison_mi_hmg) == (
        1.0,
        ["hmg_low_swc_context_1_0"],
    )

    li_sniper = dict(rows[0])
    li_sniper["weapon_names_json"] = json.dumps(["Sniper Rifle"])
    li_sniper_swc, li_sniper_rules = swc_cost_heuristic(li_sniper)
    assert li_sniper_swc == 0.5
    assert "ok_sniper_rifle_0_5" in li_sniper_rules

    li_viral_sniper = dict(li_sniper)
    li_viral_sniper["weapon_names_json"] = json.dumps(["Viral Sniper Rifle"])
    li_viral_sniper_swc, li_viral_sniper_rules = swc_cost_heuristic(li_viral_sniper)
    assert li_viral_sniper_swc == 1.0
    assert "good_weapon_1_0" in li_viral_sniper_rules

    li_viral_sniper_msv = dict(li_viral_sniper)
    li_viral_sniper_msv["equipment_names_json"] = json.dumps(["Multispectral Visor L2"])
    li_viral_msv_swc, li_viral_msv_rules = swc_cost_heuristic(li_viral_sniper_msv)
    assert li_viral_msv_swc == 1.5
    assert "viral_sniper_msv_1_5" in li_viral_msv_rules

    mi_sniper = dict(li_sniper)
    mi_sniper["type"] = "MI"
    mi_sniper_swc, mi_sniper_rules = swc_cost_heuristic(mi_sniper)
    assert mi_sniper_swc == 0.5
    assert "ok_sniper_rifle_0_5" in mi_sniper_rules

    mi_viral_sniper = dict(mi_sniper)
    mi_viral_sniper["weapon_names_json"] = json.dumps(["Viral Sniper Rifle"])
    mi_viral_sniper_swc, mi_viral_sniper_rules = swc_cost_heuristic(mi_viral_sniper)
    assert mi_viral_sniper_swc == 1.0
    assert "good_weapon_1_0" in mi_viral_sniper_rules

    li_multi_sniper = dict(li_sniper)
    li_multi_sniper["weapon_names_json"] = json.dumps(["MULTI Sniper Rifle"])
    li_multi_sniper_swc, li_multi_sniper_rules = swc_cost_heuristic(li_multi_sniper)
    assert li_multi_sniper_swc == 1.0
    assert "multi_plasma_sniper_rifle_line_li_rem_1_0" in li_multi_sniper_rules

    li_plasma_sniper = dict(li_sniper)
    li_plasma_sniper["weapon_names_json"] = json.dumps(["Plasma Sniper Rifle"])
    li_plasma_sniper_swc, li_plasma_sniper_rules = swc_cost_heuristic(li_plasma_sniper)
    assert li_plasma_sniper_swc == 1.0
    assert "multi_plasma_sniper_rifle_line_li_rem_1_0" in li_plasma_sniper_rules

    line_rem_plasma_sniper = dict(li_plasma_sniper)
    line_rem_plasma_sniper["type"] = "REM"
    line_rem_plasma_swc, line_rem_plasma_rules = swc_cost_heuristic(line_rem_plasma_sniper)
    assert line_rem_plasma_swc == 1.0
    assert "multi_plasma_sniper_rifle_line_li_rem_1_0" in line_rem_plasma_rules

    non_line_multi_sniper = dict(li_multi_sniper)
    non_line_multi_sniper["category"] = "Veteran Troops"
    non_line_multi_swc, non_line_multi_rules = swc_cost_heuristic(non_line_multi_sniper)
    assert non_line_multi_swc == 1.5
    assert "multi_plasma_sniper_rifle_1_5" in non_line_multi_rules

    irregular_multi_sniper = dict(non_line_multi_sniper)
    irregular_multi_sniper["is_irregular"] = True
    irregular_multi_swc, irregular_multi_rules = swc_cost_heuristic(irregular_multi_sniper)
    assert irregular_multi_swc == 1.5
    assert "multi_plasma_sniper_rifle_1_5" in irregular_multi_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" not in irregular_multi_rules

    premium_sniper = dict(li_sniper)
    premium_sniper.update({"type": "HI", "weapon_names_json": json.dumps(["T2 Sniper Rifle"])})
    premium_sniper_swc, premium_sniper_rules = swc_cost_heuristic(premium_sniper)
    assert premium_sniper_swc == 0.5
    assert "t2_sniper_rifle_arm_0_2_0_5" in premium_sniper_rules

    low_arm_li_t2_sniper = dict(li_sniper)
    low_arm_li_t2_sniper.update(
        {"type": "LI", "arm": 1, "weapon_names_json": json.dumps(["T2 Sniper Rifle"])}
    )
    low_arm_li_t2_swc, low_arm_li_t2_rules = swc_cost_heuristic(low_arm_li_t2_sniper)
    assert low_arm_li_t2_swc == 1.0
    assert "t2_sniper_rifle_arm_0_2_li_1_0" in low_arm_li_t2_rules

    armoured_t2_sniper = dict(premium_sniper)
    armoured_t2_sniper["arm"] = 3
    armoured_t2_swc, armoured_t2_rules = swc_cost_heuristic(armoured_t2_sniper)
    assert armoured_t2_swc == 1.0
    assert "t2_sniper_rifle_arm_3_plus_1_0" in armoured_t2_rules

    low_type_ap_t2_sniper = dict(li_sniper)
    low_type_ap_t2_sniper.update({"type": "SK", "weapon_names_json": json.dumps(["AP T2 Sniper Rifle"])})
    low_type_ap_t2_swc, low_type_ap_t2_rules = swc_cost_heuristic(low_type_ap_t2_sniper)
    assert low_type_ap_t2_swc == 1.0
    assert "sniper_line_good_weapon_1_0" in low_type_ap_t2_rules

    low_type_k1_sniper = dict(li_sniper)
    low_type_k1_sniper.update({"type": "MI", "weapon_names_json": json.dumps(["K1 Sniper Rifle"])})
    low_type_k1_swc, low_type_k1_rules = swc_cost_heuristic(low_type_k1_sniper)
    assert low_type_k1_swc == 1.0
    assert "k1_sniper_rifle_1_0" in low_type_k1_rules

    k1_sniper_nwi = dict(low_type_k1_sniper)
    k1_sniper_nwi["skill_names_json"] = json.dumps(["No Wound Incapacitation"])
    k1_nwi_swc, k1_nwi_rules = swc_cost_heuristic(k1_sniper_nwi)
    assert k1_nwi_swc == 1.0
    assert "k1_sniper_rifle_1_0" in k1_nwi_rules

    hi_ap_t2_sniper = dict(li_sniper)
    hi_ap_t2_sniper.update({"type": "HI", "weapon_names_json": json.dumps(["AP T2 Sniper Rifle"])})
    hi_ap_t2_swc, hi_ap_t2_rules = swc_cost_heuristic(hi_ap_t2_sniper)
    assert hi_ap_t2_swc == 0.5
    assert "t2_sniper_rifle_arm_0_2_0_5" in hi_ap_t2_rules

    hi_ap_sniper = dict(li_sniper)
    hi_ap_sniper.update({"type": "HI", "weapon_names_json": json.dumps(["AP Sniper Rifle"])})
    hi_ap_swc, hi_ap_rules = swc_cost_heuristic(hi_ap_sniper)
    assert hi_ap_swc == 0.5
    assert "ok_sniper_rifle_0_5" in hi_ap_rules

    irregular_ap_sniper = dict(li_sniper)
    irregular_ap_sniper.update(
        {
            "is_irregular": True,
            "weapon_names_json": json.dumps(["AP Sniper Rifle"]),
        }
    )
    irregular_ap_swc, irregular_ap_rules = swc_cost_heuristic(irregular_ap_sniper)
    assert irregular_ap_swc == 0.5
    assert "ok_sniper_rifle_0_5" in irregular_ap_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" in irregular_ap_rules

    irregular_t2_sniper = dict(li_sniper)
    irregular_t2_sniper.update(
        {
            "is_irregular": True,
            "weapon_names_json": json.dumps(["T2 Sniper Rifle"]),
        }
    )
    irregular_t2_swc, irregular_t2_rules = swc_cost_heuristic(irregular_t2_sniper)
    assert irregular_t2_swc == 1.0
    assert "t2_sniper_rifle_arm_0_2_li_1_0" in irregular_t2_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" not in irregular_t2_rules

    not_a_sniper = dict(rows[0])
    not_a_sniper.update(
        {
            "type": "MI",
            "option_name": "SNIPER BAIT",
            "unit_option_name": "SNIPER BAIT [No Sniper Rifle Here]",
            "weapon_names_json": json.dumps(["Combi Rifle"]),
        }
    )
    not_a_sniper_swc, not_a_sniper_rules = swc_cost_heuristic(not_a_sniper)
    assert not_a_sniper_swc == 0.0
    assert "non_multi_plasma_sniper_rifle_non_li_1_5" not in not_a_sniper_rules

    li_spitfire = dict(rows[0])
    li_spitfire.update({"weapon_names_json": json.dumps(["Spitfire"]), "bs": 13})
    li_spitfire_swc, li_spitfire_rules = swc_cost_heuristic(li_spitfire)
    assert li_spitfire_swc == 1.0
    assert "spitfire_basic_type_1_0" in li_spitfire_rules

    for unit_type in ("LI", "MI", "SK", "WB", "REM"):
        low_type_spitfire = dict(li_spitfire)
        low_type_spitfire.update(
            {
                "type": unit_type,
                "weapon_names_json": json.dumps(["AP Spitfire"]),
                "bs": 14,
            }
        )
        low_type_swc, low_type_rules = swc_cost_heuristic(low_type_spitfire)
        assert low_type_swc == 1.0
        assert "spitfire_basic_type_1_0" in low_type_rules

    hi_bs12_spitfire = dict(li_spitfire)
    hi_bs12_spitfire.update({"type": "HI", "bs": 12})
    hi_bs12_swc, hi_bs12_rules = swc_cost_heuristic(hi_bs12_spitfire)
    assert hi_bs12_swc == 1.5
    assert "good_weapon_hi_vh_1_5" in hi_bs12_rules
    assert "spitfire_premium_type_bs12_1_0" not in hi_bs12_rules

    hi_bs13_spitfire = dict(li_spitfire)
    hi_bs13_spitfire.update({"type": "HI", "bs": 13})
    hi_bs13_swc, hi_bs13_rules = swc_cost_heuristic(hi_bs13_spitfire)
    assert hi_bs13_swc == 1.5
    assert "good_weapon_hi_vh_1_5" in hi_bs13_rules

    li_forward_deploy_spitfire = dict(li_spitfire)
    li_forward_deploy_spitfire["skill_names_json"] = json.dumps(["Forward Deployment [+4 in]"])
    li_forward_deploy_swc, li_forward_deploy_rules = swc_cost_heuristic(li_forward_deploy_spitfire)
    assert li_forward_deploy_swc == 1.0
    assert "spitfire_basic_type_1_0" in li_forward_deploy_rules
    assert "spitfire_mobile_1_5" not in li_forward_deploy_rules

    li_forward_deploy_8_spitfire = dict(li_spitfire)
    li_forward_deploy_8_spitfire["skill_names_json"] = json.dumps(["Forward Deployment [+8 in]"])
    li_forward_deploy_8_swc, li_forward_deploy_8_rules = swc_cost_heuristic(
        li_forward_deploy_8_spitfire
    )
    assert li_forward_deploy_8_swc == 1.5
    assert "spitfire_mobile_1_5" in li_forward_deploy_8_rules

    li_hidden_spitfire = dict(li_spitfire)
    li_hidden_spitfire["skill_names_json"] = json.dumps(["Camouflage"])
    li_hidden_swc, li_hidden_rules = swc_cost_heuristic(li_hidden_spitfire)
    assert li_hidden_swc == 1.0
    assert "spitfire_hidden_1_0" in li_hidden_rules

    li_hidden_deployed_spitfire = dict(li_spitfire)
    li_hidden_deployed_spitfire["skill_names_json"] = json.dumps(
        ["Camouflage", "Forward Deployment [+4 in]"]
    )
    li_hidden_deployed_swc, li_hidden_deployed_rules = swc_cost_heuristic(
        li_hidden_deployed_spitfire
    )
    assert li_hidden_deployed_swc == 1.5
    assert "spitfire_hidden_deployed_1_5" in li_hidden_deployed_rules

    li_nwi_ap_spitfire = dict(li_spitfire)
    li_nwi_ap_spitfire.update(
        {
            "weapon_names_json": json.dumps(["AP Spitfire"]),
            "skill_names_json": json.dumps(["No Wound Incapacitation"]),
        }
    )
    li_nwi_ap_swc, li_nwi_ap_rules = swc_cost_heuristic(li_nwi_ap_spitfire)
    assert li_nwi_ap_swc == 1.0
    assert "spitfire_basic_type_1_0" in li_nwi_ap_rules

    for skills, equipment in [
        (["Warhorse", "Marksmanship"], []),
        (["AI Moto"], []),
        (["Warhorse"], ["Multispectral Visor L2"]),
    ]:
        upgraded_spitfire = dict(li_spitfire)
        upgraded_spitfire["skill_names_json"] = json.dumps(skills)
        upgraded_spitfire["equipment_names_json"] = json.dumps(equipment)
        upgraded_swc, upgraded_rules = swc_cost_heuristic(upgraded_spitfire)
        assert upgraded_swc == 1.5
        assert "spitfire_basic_type_1_0" in upgraded_rules
        assert "spitfire_basic_upgrade_1_5" in upgraded_rules

    vita_3_spitfire = dict(li_spitfire)
    vita_3_spitfire["w"] = 3
    vita_3_spitfire_swc, vita_3_spitfire_rules = swc_cost_heuristic(vita_3_spitfire)
    assert vita_3_spitfire_swc == 1.5
    assert "spitfire_basic_upgrade_1_5" in vita_3_spitfire_rules

    mi_ap_spitfire_tac_msv = dict(li_spitfire)
    mi_ap_spitfire_tac_msv.update(
        {
            "type": "MI",
            "weapon_names_json": json.dumps(["AP Spitfire"]),
            "skill_names_json": json.dumps(["No Wound Incapacitation", "Tactical Awareness"]),
            "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
        }
    )
    mi_ap_tac_msv_swc, mi_ap_tac_msv_rules = swc_cost_heuristic(mi_ap_spitfire_tac_msv)
    assert mi_ap_tac_msv_swc == 1.5
    assert "spitfire_mobile_1_5" in mi_ap_tac_msv_rules

    mi_ap_spitfire_tac = dict(mi_ap_spitfire_tac_msv)
    mi_ap_spitfire_tac["equipment_names_json"] = json.dumps([])
    mi_ap_tac_swc, mi_ap_tac_rules = swc_cost_heuristic(mi_ap_spitfire_tac)
    assert mi_ap_tac_swc == 1.5
    assert "spitfire_mobile_1_5" in mi_ap_tac_rules

    hi_ap_spitfire_nwi = dict(li_nwi_ap_spitfire)
    hi_ap_spitfire_nwi.update({"type": "HI", "bs": 13})
    hi_ap_spitfire_nwi_swc, hi_ap_spitfire_nwi_rules = swc_cost_heuristic(hi_ap_spitfire_nwi)
    assert hi_ap_spitfire_nwi_swc == 1.5
    assert "good_weapon_hi_vh_1_5" in hi_ap_spitfire_nwi_rules

    spitfire_msv = dict(li_spitfire)
    spitfire_msv["equipment_names_json"] = json.dumps(["Multispectral Visor L1"])
    spitfire_msv_swc, spitfire_msv_rules = swc_cost_heuristic(spitfire_msv)
    assert spitfire_msv_swc == 1.0
    assert "spitfire_basic_type_1_0" in spitfire_msv_rules

    li_forward_nco_spitfire = dict(li_forward_deploy_spitfire)
    li_forward_nco_spitfire["skill_names_json"] = json.dumps(["Forward Deployment [+4 in]", "NCO"])
    li_forward_nco_swc, li_forward_nco_rules = swc_cost_heuristic(li_forward_nco_spitfire)
    assert li_forward_nco_swc == 1.5
    assert "spitfire_mobile_1_5" in li_forward_nco_rules

    dodge_spitfire = dict(li_spitfire)
    dodge_spitfire["skill_names_json"] = json.dumps(["Dodge [+2 in]"])
    _, dodge_spitfire_rules = swc_cost_heuristic(dodge_spitfire)
    assert "spitfire_dodge_plus_2_in_1_5" not in dodge_spitfire_rules

    red_fury = dict(rows[0])
    red_fury["weapon_names_json"] = json.dumps(["Red Fury"])
    red_fury_swc, red_fury_rules = swc_cost_heuristic(red_fury)
    assert red_fury_swc == 1.0
    assert "good_weapon_1_0" in red_fury_rules

    red_fury_msv = dict(red_fury)
    red_fury_msv["equipment_names_json"] = json.dumps(["Multispectral Visor L2"])
    red_fury_msv_swc, red_fury_msv_rules = swc_cost_heuristic(red_fury_msv)
    assert red_fury_msv_swc == 1.0
    assert "good_weapon_1_0" in red_fury_msv_rules

    red_fury_msv1 = dict(red_fury)
    red_fury_msv1["equipment_names_json"] = json.dumps(["Multispectral Visor L1"])
    red_fury_msv1_swc, red_fury_msv1_rules = swc_cost_heuristic(red_fury_msv1)
    assert red_fury_msv1_swc == 1.0
    assert "good_weapon_1_0" in red_fury_msv1_rules

    hi_red_fury = dict(red_fury)
    hi_red_fury["type"] = "HI"
    hi_red_fury_swc, hi_red_fury_rules = swc_cost_heuristic(hi_red_fury)
    assert hi_red_fury_swc == 1.0
    assert "red_fury_hi_1_0" in hi_red_fury_rules

    hi_red_fury_plus_sd_mobile = dict(hi_red_fury)
    hi_red_fury_plus_sd_mobile["skill_names_json"] = json.dumps(
        ["BS Attack [+1SD]", "Tactical Awareness"]
    )
    hi_plus_sd_swc, hi_plus_sd_rules = swc_cost_heuristic(hi_red_fury_plus_sd_mobile)
    assert hi_plus_sd_swc == 1.5
    assert "red_fury_hi_vh_bs_attack_mobile_1_5" in hi_plus_sd_rules

    hi_red_fury_tacware_msv = dict(hi_red_fury)
    hi_red_fury_tacware_msv.update(
        {
            "skill_names_json": json.dumps(["Tactical Awareness"]),
            "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
        }
    )
    hi_tacware_msv_swc, hi_tacware_msv_rules = swc_cost_heuristic(
        hi_red_fury_tacware_msv
    )
    assert hi_tacware_msv_swc == 1.5
    assert "red_fury_hi_1_0" in hi_tacware_msv_rules
    assert "red_fury_hi_tacware_msv_1_5" in hi_tacware_msv_rules

    hi_red_fury_continuous = dict(hi_red_fury)
    hi_red_fury_continuous["weapon_names_json"] = json.dumps(["Red Fury [Continous Damage]"])
    hi_continuous_swc, hi_continuous_rules = swc_cost_heuristic(hi_red_fury_continuous)
    assert hi_continuous_swc == 1.5
    assert "red_fury_hi_1_0" in hi_continuous_rules
    assert "red_fury_continuous_damage_1_5" in hi_continuous_rules

    hi_red_fury_w3 = dict(hi_red_fury)
    hi_red_fury_w3["w"] = 3
    hi_w3_swc, hi_w3_rules = swc_cost_heuristic(hi_red_fury_w3)
    assert hi_w3_swc == 1.5
    assert "red_fury_hi_1_0" in hi_w3_rules
    assert "red_fury_hi_vita_3_1_5" in hi_w3_rules

    vh_red_fury_continuous_mobile = dict(red_fury)
    vh_red_fury_continuous_mobile.update(
        {
            "type": "VH",
            "skill_names_json": json.dumps(["BS Attack [Continuous Damage]", "NCO"]),
        }
    )
    vh_continuous_swc, vh_continuous_rules = swc_cost_heuristic(
        vh_red_fury_continuous_mobile
    )
    assert vh_continuous_swc == 1.5
    assert "red_fury_hi_vh_bs_attack_mobile_1_5" in vh_continuous_rules

    red_fury_continuous = dict(red_fury)
    red_fury_continuous["weapon_names_json"] = json.dumps(["Red Fury [Continous Damage]"])
    red_fury_continuous_swc, red_fury_continuous_rules = swc_cost_heuristic(red_fury_continuous)
    assert red_fury_continuous_swc == 1.5
    assert "generic_premium_weapon_1_5" in red_fury_continuous_rules

    multi_red_fury = dict(red_fury)
    multi_red_fury["weapon_names_json"] = json.dumps(["MULTI Red Fury"])
    multi_red_fury_swc, multi_red_fury_rules = swc_cost_heuristic(multi_red_fury)
    assert multi_red_fury_swc == 1.5
    assert "generic_premium_weapon_1_5" in multi_red_fury_rules

    for weapon_name, expected_rule in [
        ("Missile Launcher", "generic_premium_weapon_1_5"),
        ("Hyper Rapid Magnetic Cannon", "generic_premium_weapon_1_5"),
        ("Portable Autocannon", "generic_premium_weapon_1_5"),
        ("MULTI Red Fury", "generic_premium_weapon_1_5"),
        ("Heavy Rocket Launcher", "generic_premium_weapon_1_5"),
        ("Feuerbach", "generic_premium_weapon_1_5"),
    ]:
        premium_weapon = dict(rows[0])
        premium_weapon.update(
            {
                "type": "LI",
                "category": "Line Troops",
                "weapon_names_json": json.dumps([weapon_name]),
            }
        )
        premium_swc, premium_rules = swc_cost_heuristic(premium_weapon)
        assert premium_swc == 1.5
        assert expected_rule in premium_rules

    irregular_missile_launcher = dict(rows[0])
    irregular_missile_launcher.update(
        {
            "is_irregular": True,
            "weapon_names_json": json.dumps(["Missile Launcher"]),
        }
    )
    irregular_missile_swc, irregular_missile_rules = swc_cost_heuristic(
        irregular_missile_launcher
    )
    assert irregular_missile_swc == 1.5
    assert "generic_premium_weapon_1_5" in irregular_missile_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" not in irregular_missile_rules

    hidden_minelayer_missile = dict(rows[0])
    hidden_minelayer_missile.update(
        {
            "weapon_names_json": json.dumps(["Missile Launcher"]),
            "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
        }
    )
    hidden_minelayer_missile_swc, hidden_minelayer_missile_rules = swc_cost_heuristic(
        hidden_minelayer_missile
    )
    assert hidden_minelayer_missile_swc == 2.0
    assert "generic_premium_weapon_1_5" in hidden_minelayer_missile_rules
    assert "missile_launcher_minelayer_hidden_2_0" in hidden_minelayer_missile_rules

    katyusha = dict(rows[0])
    katyusha["weapon_names_json"] = json.dumps(["Katyusha MRL"])
    katyusha_swc, katyusha_rules = swc_cost_heuristic(katyusha)
    assert katyusha_swc == 1.0
    assert "good_weapon_1_0" in katyusha_rules

    tag_mhmg = dict(rows[3])
    tag_mhmg.update(
        {
            "weapon_names_json": json.dumps(["MULTI Heavy Machine Gun"]),
            "skill_names_json": json.dumps(["Tactical Awareness"]),
            "arm": 8,
        }
    )
    tag_swc, tag_rules = swc_cost_heuristic(tag_mhmg)
    assert tag_swc == 1.5
    assert "tag_hmg_premium_context_1_5" in tag_rules
    assert "tag_multi_hmg_arm_8_plus_lieutenant_2_0" not in tag_rules

    tag_arm10 = dict(tag_mhmg)
    tag_arm10["arm"] = 10
    tag_arm10_swc, tag_arm10_rules = swc_cost_heuristic(tag_arm10)
    assert tag_arm10_swc == 1.5
    assert "tag_hmg_premium_context_1_5" in tag_arm10_rules
    assert "tag_multi_hmg_arm_8_plus_lieutenant_2_0" not in tag_arm10_rules

    tag_lieutenant_mhmg = dict(tag_mhmg)
    tag_lieutenant_mhmg["skill_names_json"] = json.dumps(["Lieutenant"])
    tag_lieutenant_swc, tag_lieutenant_rules = swc_cost_heuristic(tag_lieutenant_mhmg)
    assert tag_lieutenant_swc == 2.0
    assert "tag_multi_hmg_arm_8_plus_lieutenant_2_0" in tag_lieutenant_rules

    tag_hrmc_arm8 = dict(rows[3])
    tag_hrmc_arm8.update(
        {
            "weapon_names_json": json.dumps(["Hyper Rapid Magnetic Cannon"]),
            "arm": 8,
        }
    )
    tag_hrmc_arm8_swc, tag_hrmc_arm8_rules = swc_cost_heuristic(tag_hrmc_arm8)
    assert tag_hrmc_arm8_swc == 2.0
    assert "tag_hrmc_2_0" in tag_hrmc_arm8_rules

    tag_hrmc_arm7 = dict(tag_hrmc_arm8)
    tag_hrmc_arm7["arm"] = 7
    tag_hrmc_arm7_swc, tag_hrmc_arm7_rules = swc_cost_heuristic(tag_hrmc_arm7)
    assert tag_hrmc_arm7_swc == 1.5
    assert "tag_generic_premium_weapon_1_5" in tag_hrmc_arm7_rules
    assert "tag_hrmc_2_0" not in tag_hrmc_arm7_rules

    tag_heavy_rocket_launcher = dict(rows[3])
    tag_heavy_rocket_launcher["weapon_names_json"] = json.dumps(["Heavy Rocket Launcher"])
    tag_hrl_swc, tag_hrl_rules = swc_cost_heuristic(tag_heavy_rocket_launcher)
    assert tag_hrl_swc == 1.5
    assert "tag_generic_premium_weapon_1_5" in tag_hrl_rules
    assert "tag_mid_tier_weapon_1_0" not in tag_hrl_rules
    assert "tag_heavy_rocket_launcher_or_feuerbach_1_0" not in tag_hrl_rules

    tag_k1_marksman = dict(rows[3])
    tag_k1_marksman["weapon_names_json"] = json.dumps(["K1 Marksman Rifle"])
    tag_k1_swc, tag_k1_rules = swc_cost_heuristic(tag_k1_marksman)
    assert tag_k1_swc == 0.0
    assert "tag_k1_marksman_rifle_0_5" not in tag_k1_rules

    tag_spitfire_hidden = dict(rows[3])
    tag_spitfire_hidden.update(
        {
            "weapon_names_json": json.dumps(["Spitfire"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    tag_spitfire_hidden_swc, tag_spitfire_hidden_rules = swc_cost_heuristic(tag_spitfire_hidden)
    assert tag_spitfire_hidden_swc == 2.0
    assert "tag_hidden_camo_2_0" in tag_spitfire_hidden_rules

    hidden_lt_tag = dict(tag_mhmg)
    hidden_lt_tag.update(
        {
            "skill_names_json": json.dumps(["Lieutenant", "Camouflage"]),
        }
    )
    hidden_swc, hidden_rules = swc_cost_heuristic(hidden_lt_tag)
    assert hidden_swc == 2.0
    assert "tag_hidden_camo_2_0" in hidden_rules

    minelayer = dict(rows[0])
    minelayer.update(
        {
            "swc": 0.5,
            "skill_names_json": json.dumps(["Minelayer", "Infiltration", "Camouflage"]),
            "weapon_names_json": json.dumps(["Combi Rifle", "Mine"]),
        }
    )
    minelayer_swc, minelayer_rules = swc_cost_heuristic(minelayer)
    assert minelayer_swc == 0.5
    assert "minelayer_deployed_0_5" in minelayer_rules

    specialist_minelayer = dict(minelayer)
    specialist_minelayer["is_specialist"] = True
    specialist_minelayer_swc, specialist_minelayer_rules = swc_cost_heuristic(specialist_minelayer)
    assert specialist_minelayer_swc == 0.5
    assert "minelayer_deployed_0_5" in specialist_minelayer_rules
    assert "minelayer_infiltration_specialist_0_5" in specialist_minelayer_rules

    forward_deploy_minelayer = dict(rows[0])
    forward_deploy_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Forward Deployment [+4 in]"])
    forward_deploy_swc, forward_deploy_rules = swc_cost_heuristic(forward_deploy_minelayer)
    assert forward_deploy_swc == 0.5
    assert "minelayer_deployed_0_5" in forward_deploy_rules

    forward_observer_minelayer = dict(rows[0])
    forward_observer_minelayer["skill_names_json"] = json.dumps(
        ["Minelayer", "Infiltration", "Forward Observer"]
    )
    forward_observer_minelayer_swc, forward_observer_minelayer_rules = swc_cost_heuristic(
        forward_observer_minelayer
    )
    assert forward_observer_minelayer_swc == 0.5
    assert "minelayer_deployed_0_5" in forward_observer_minelayer_rules
    assert "minelayer_infiltration_specialist_0_5" in forward_observer_minelayer_rules

    specialist_operative_minelayer = dict(rows[0])
    specialist_operative_minelayer["skill_names_json"] = json.dumps(
        ["Minelayer", "Infiltration", "Specialist Operative"]
    )
    specialist_operative_swc, specialist_operative_rules = swc_cost_heuristic(
        specialist_operative_minelayer
    )
    assert specialist_operative_swc == 0.5
    assert "minelayer_deployed_0_5" in specialist_operative_rules
    assert "minelayer_infiltration_specialist_0_5" in specialist_operative_rules

    hacking_device_minelayer = dict(rows[0])
    hacking_device_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Hacker"])
    hacking_device_minelayer["equipment_names_json"] = json.dumps(["Hacking Device"])
    hacking_device_minelayer_swc, hacking_device_minelayer_rules = swc_cost_heuristic(
        hacking_device_minelayer
    )
    assert hacking_device_minelayer_swc == 0.5
    assert "hacking_device_minelayer_0_5" in hacking_device_minelayer_rules
    assert "standard_or_evo_hacking_device_0_5" not in hacking_device_minelayer_rules
    assert "minelayer_no_surcharge_0_0" not in hacking_device_minelayer_rules

    hacking_device_plus_minelayer = dict(hacking_device_minelayer)
    hacking_device_plus_minelayer["equipment_names_json"] = json.dumps(["Hacking Device Plus"])
    hacking_device_plus_swc, hacking_device_plus_rules = swc_cost_heuristic(
        hacking_device_plus_minelayer
    )
    assert hacking_device_plus_swc == 0.5
    assert "hacking_device_minelayer_0_5" in hacking_device_plus_rules

    hacking_device_em_mine_minelayer = dict(hacking_device_minelayer)
    hacking_device_em_mine_minelayer["weapon_names_json"] = json.dumps(["E/M Mine"])
    hacking_device_em_mine_swc, hacking_device_em_mine_rules = swc_cost_heuristic(
        hacking_device_em_mine_minelayer
    )
    assert hacking_device_em_mine_swc == 0.5
    assert "hacking_device_minelayer_0_5" in hacking_device_em_mine_rules
    assert "minelayer_non_standard_mine_0_5" not in hacking_device_em_mine_rules

    killer_hacking_device_minelayer = dict(rows[0])
    killer_hacking_device_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Hacker"])
    killer_hacking_device_minelayer["equipment_names_json"] = json.dumps(["Killer Hacking Device"])
    killer_hacking_minelayer_swc, killer_hacking_minelayer_rules = swc_cost_heuristic(
        killer_hacking_device_minelayer
    )
    assert killer_hacking_minelayer_swc == 0.0
    assert "minelayer_no_surcharge_0_0" not in killer_hacking_minelayer_rules
    assert "minelayer_killer_hacking_device_0_0" not in killer_hacking_minelayer_rules

    strategic_minelayer = dict(rows[0])
    strategic_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Strategic Deployment"])
    strategic_minelayer_swc, strategic_minelayer_rules = swc_cost_heuristic(strategic_minelayer)
    assert strategic_minelayer_swc == 0.0
    assert "minelayer_strategic_deployment_0_5" not in strategic_minelayer_rules

    deprep_minelayer = dict(rows[0])
    deprep_minelayer["skill_names_json"] = json.dumps(["Minelayer"])
    deprep_minelayer["equipment_names_json"] = json.dumps(["Deployable Repeater"])
    deprep_minelayer_swc, deprep_minelayer_rules = swc_cost_heuristic(deprep_minelayer)
    assert deprep_minelayer_swc == 0.0
    assert "minelayer_no_surcharge_0_0" not in deprep_minelayer_rules

    forward_deploy_deprep_minelayer = dict(rows[0])
    forward_deploy_deprep_minelayer["skill_names_json"] = json.dumps(
        ["Minelayer", "Forward Deployment [+4 in]"]
    )
    forward_deploy_deprep_minelayer["equipment_names_json"] = json.dumps(["Deployable Repeater"])
    forward_deploy_deprep_swc, forward_deploy_deprep_rules = swc_cost_heuristic(
        forward_deploy_deprep_minelayer
    )
    assert forward_deploy_deprep_swc == 0.0
    assert "minelayer_deployed_0_5" not in forward_deploy_deprep_rules

    forward_deploy_em_mine_minelayer = dict(rows[0])
    forward_deploy_em_mine_minelayer["skill_names_json"] = json.dumps(
        ["Minelayer", "Forward Deployment [+4 in]"]
    )
    forward_deploy_em_mine_minelayer["weapon_names_json"] = json.dumps(["E/M Mine"])
    em_mine_swc, em_mine_rules = swc_cost_heuristic(forward_deploy_em_mine_minelayer)
    assert em_mine_swc == 0.5
    assert "minelayer_deployed_0_5" in em_mine_rules
    assert "minelayer_non_standard_mine_0_5" not in em_mine_rules

    em_mine_minelayer = dict(rows[0])
    em_mine_minelayer["skill_names_json"] = json.dumps(["Minelayer"])
    em_mine_minelayer["weapon_names_json"] = json.dumps(["E/M Mine"])
    em_mine_only_swc, em_mine_only_rules = swc_cost_heuristic(em_mine_minelayer)
    assert em_mine_only_swc == 0.0
    assert "minelayer_non_standard_mine_0_5" not in em_mine_only_rules

    hidden_borderline_em_mine_minelayer = dict(rows[0])
    hidden_borderline_em_mine_minelayer.update(
        {
            "points": 25,
            "weapon_names_json": json.dumps(["Shock AP Marksman Rifle", "E/M Mine"]),
            "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
        }
    )
    hidden_borderline_mine_swc, hidden_borderline_mine_rules = swc_cost_heuristic(
        hidden_borderline_em_mine_minelayer
    )
    assert hidden_borderline_mine_swc == 0.5
    assert "borderline_weapon_hidden_0_5" in hidden_borderline_mine_rules
    assert "minelayer_non_standard_mine_0_5" not in hidden_borderline_mine_rules

    rem_forward_deploy_minelayer_spitfire = dict(rows[0])
    rem_forward_deploy_minelayer_spitfire.update(
        {
                "type": "REM",
                "weapon_names_json": json.dumps(["Spitfire"]),
                "skill_names_json": json.dumps(["Minelayer", "Forward Deployment [+8 in]"]),
            }
        )
    rem_forward_deploy_swc, rem_forward_deploy_rules = swc_cost_heuristic(
        rem_forward_deploy_minelayer_spitfire
    )
    assert rem_forward_deploy_swc == 1.5
    assert {
        "spitfire_mobile_1_5",
        "minelayer_deployed_0_5",
        "minelayer_weapon_swc_only",
    }.issubset(rem_forward_deploy_rules)

    hacking_device_deprep_minelayer = dict(hacking_device_minelayer)
    hacking_device_deprep_minelayer["equipment_names_json"] = json.dumps(
        ["Hacking Device", "Deployable Repeater"]
    )
    hacking_device_deprep_swc, hacking_device_deprep_rules = swc_cost_heuristic(
        hacking_device_deprep_minelayer
    )
    assert hacking_device_deprep_swc == 0.5
    assert "hacking_device_minelayer_0_5" in hacking_device_deprep_rules
    assert "minelayer_no_surcharge_0_0" not in hacking_device_deprep_rules
    assert "standard_or_evo_hacking_device_0_5" not in hacking_device_deprep_rules

    impersonation_minelayer = dict(rows[0])
    impersonation_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Impersonation"])
    impersonation_minelayer_swc, impersonation_minelayer_rules = swc_cost_heuristic(impersonation_minelayer)
    assert impersonation_minelayer_swc == 1.5
    assert "minelayer_impersonation_1_5" in impersonation_minelayer_rules

    impersonation_mono_minelayer = dict(rows[0])
    impersonation_mono_minelayer["skill_names_json"] = json.dumps(["Minelayer", "Impersonation"])
    impersonation_mono_minelayer["weapon_names_json"] = json.dumps(["Monofilament CC Weapon"])
    impersonation_mono_swc, impersonation_mono_rules = swc_cost_heuristic(impersonation_mono_minelayer)
    assert impersonation_mono_swc == 1.5
    assert "minelayer_impersonation_1_5" in impersonation_mono_rules
    assert "impersonation_monofilament_cc_weapon_1_0" not in impersonation_mono_rules

    premium_minelayer = dict(specialist_minelayer)
    premium_minelayer.update(
        {
            "type": "HI",
            "category": "Heavy Infantry",
            "weapon_names_json": json.dumps(["Plasma Sniper Rifle", "Mine"]),
        }
    )
    premium_minelayer_swc, premium_minelayer_rules = swc_cost_heuristic(premium_minelayer)
    assert premium_minelayer_swc == 1.5
    assert "multi_plasma_sniper_rifle_1_5" in premium_minelayer_rules
    assert "minelayer_weapon_swc_only" in premium_minelayer_rules

    irregular_minelayer = dict(minelayer)
    irregular_minelayer["is_irregular"] = True
    irregular_minelayer["skill_names_json"] = json.dumps(
        ["Minelayer", "Infiltration", "Camouflage", "NCO"]
    )
    irregular_minelayer_swc, irregular_minelayer_rules = swc_cost_heuristic(irregular_minelayer)
    assert irregular_minelayer_swc == 1.0
    assert "minelayer_deployed_0_5" in irregular_minelayer_rules
    assert "irregular_minelayer_mobile_0_5" in irregular_minelayer_rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" not in irregular_minelayer_rules

    forward_observer_package = dict(rows[0])
    forward_observer_package["skill_names_json"] = json.dumps(
        ["Hidden Deployment", "Camouflage", "Infiltration", "Forward Observer"]
    )
    forward_observer_swc, forward_observer_rules = swc_cost_heuristic(forward_observer_package)
    assert forward_observer_swc == 0.0
    assert "hidden_camo_infiltration_forward_observer_0_5" not in forward_observer_rules

    impersonation = dict(rows[0])
    impersonation["skill_names_json"] = json.dumps(["Impersonation"])
    impersonation_swc, impersonation_rules = swc_cost_heuristic(impersonation)
    assert impersonation_swc == 0.0
    assert "impersonation_1_0" not in impersonation_rules
    assert "no_swc_heuristic_match_0_0" in impersonation_rules

    plasma_sniper = dict(rows[0])
    plasma_sniper.update(
        {
            "type": "HI",
            "category": "Heavy Infantry",
            "weapon_names_json": json.dumps(["Plasma Sniper Rifle"]),
        }
    )
    plasma_swc, plasma_rules = swc_cost_heuristic(plasma_sniper)
    assert plasma_swc == 1.5
    assert "multi_plasma_sniper_rifle_1_5" in plasma_rules


def test_swc_cost_heuristic_uses_half_swc_package_rules() -> None:
    base = unit_profiles_df().iloc[0].to_dict()
    cases = [
        (
            {"skill_names_json": json.dumps(["Martial Arts L5", "Camouflage"])},
            "martial_arts_l5_camouflage_or_fto_0_5",
        ),
        (
            {
                "skill_names_json": json.dumps(["Chain of Command"]),
                "equipment_names_json": json.dumps(["SymbioMate"]),
            },
            "chain_of_command_symbiomate_0_5",
        ),
        (
            {"equipment_names_json": json.dumps(["PT:Mirrorball"])},
            "pt_mirrorball_0_5",
        ),
        (
            {
                "skill_names_json": json.dumps(["Camouflage", "Hidden Deployment"]),
                "weapon_names_json": json.dumps(["T2 Thunderbolt"]),
            },
            "hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5",
        ),
    ]

    for updates, expected_rule in cases:
        row = dict(base)
        row.update(
            {
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
            }
        )
        row.update(updates)
        swc, rules = swc_cost_heuristic(row)
        assert swc == 0.5
        assert expected_rule in rules

    multi_marksman_msv2 = dict(base)
    multi_marksman_msv2.update(
        {
            "weapon_names_json": json.dumps(["MULTI Marksman Rifle"]),
            "skill_names_json": json.dumps(["Regular"]),
            "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
        }
    )
    multi_marksman_swc, multi_marksman_rules = swc_cost_heuristic(multi_marksman_msv2)
    assert multi_marksman_swc == 0.0
    assert "borderline_weapon_msv2_0_5" not in multi_marksman_rules

    martial_arts_l5_without_camouflage_or_fto = dict(base)
    martial_arts_l5_without_camouflage_or_fto.update(
        {
            "weapon_names_json": json.dumps(["Combi Rifle"]),
            "skill_names_json": json.dumps(["Martial Arts L5"]),
            "equipment_names_json": json.dumps([]),
            "option_name": "WARRIOR",
        }
    )
    swc, rules = swc_cost_heuristic(martial_arts_l5_without_camouflage_or_fto)
    assert swc == 0.0
    assert "martial_arts_l5_camouflage_or_fto_0_5" not in rules

    martial_arts_l5_fto = dict(martial_arts_l5_without_camouflage_or_fto)
    martial_arts_l5_fto["option_name"] = "WARRIOR FTO"
    swc, rules = swc_cost_heuristic(martial_arts_l5_fto)
    assert swc == 0.5
    assert "martial_arts_l5_camouflage_or_fto_0_5" in rules

    removed_rule_cases = [
        (
            {"weapon_names_json": json.dumps(["Eclipse Grenades"])},
            "eclipse_grenades_0_5",
        ),
        (
            {
                "skill_names_json": json.dumps(["Infiltration", "Mimetism [-6]"]),
                "weapon_names_json": json.dumps(["MULTI Marksman Rifle"]),
            },
            "infiltration_mimetism_6_multi_marksman_rifle_0_5",
        ),
        (
            {
                "skill_names_json": json.dumps(["Hidden Deployment", "Forward Observer"]),
                "weapon_names_json": json.dumps(["Shock AP Marksman Rifle"]),
            },
            "hidden_forward_observer_shock_ap_marksman_rifle_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["K1 Marksman Rifle"]),
                "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
            },
            "borderline_weapon_msv2_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Plasma Rifle"]),
                "skill_names_json": json.dumps(["Mimetism [-6]", "NCO"]),
                "equipment_names_json": json.dumps(["Multispectral Visor L1"]),
            },
            "borderline_weapon_msv_mimetism_mobile_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Martial Arts L3", "Mimetism [-3]"]),
                "has_vision_control": json.dumps(["Smoke Grenades"]),
            },
            "high_martial_arts_mimetism_vision_control_0_5",
        ),
        (
            {"skill_names_json": json.dumps(["Chain of Command", "NCO"])},
            "chain_of_command_mobile_0_5",
        ),
        (
            {
                "type": "HI",
                "is_specialist": True,
                "skill_names_json": json.dumps(["NCO", "Camouflage"]),
            },
            "hi_mobile_hidden_specialist_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Eclipse Grenades"]),
                "skill_names_json": json.dumps(["Motorcycle"]),
            },
            "motorcycle_vision_control_0_5",
        ),
        (
            {
                "type": "HI",
                "bs": 12,
                "weapon_names_json": json.dumps(["Spitfire"]),
            },
            "spitfire_premium_type_bs12_1_0",
        ),
        (
            {
                "skill_names_json": json.dumps(["Minelayer"]),
                "equipment_names_json": json.dumps(["Deployable Repeater"]),
            },
            "minelayer_no_surcharge_0_0",
        ),
    ]
    for updates, removed_rule in removed_rule_cases:
        row = dict(base)
        row.update(
            {
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
            }
        )
        row.update(updates)
        _, rules = swc_cost_heuristic(row)
        assert removed_rule not in rules

    hidden_borderline_minelayer = dict(base)
    hidden_borderline_minelayer.update(
        {
            "weapon_names_json": json.dumps(["T2 Thunderbolt"]),
            "skill_names_json": json.dumps(["Minelayer", "Camouflage", "Forward Deployment [+4 in]"]),
        }
    )
    swc, rules = swc_cost_heuristic(hidden_borderline_minelayer)
    assert swc == 0.5
    assert "hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5" in rules
    assert "minelayer_deployed_0_5" not in rules

    free_hidden_borderline = dict(base)
    free_hidden_borderline.update(
        {
            "points": 20,
            "weapon_names_json": json.dumps(["Shock AP Marksman Rifle"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    swc, rules = swc_cost_heuristic(free_hidden_borderline)
    assert swc == 0.0
    assert "borderline_weapon_hidden_free_0_0" in rules
    assert "borderline_weapon_hidden_0_5" not in rules

    free_hidden_t2_marksman = dict(base)
    free_hidden_t2_marksman.update(
        {
            "points": 30,
            "weapon_names_json": json.dumps(["T2 Marksman Rifle"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    swc, rules = swc_cost_heuristic(free_hidden_t2_marksman)
    assert swc == 0.0
    assert "borderline_weapon_hidden_free_0_0" in rules

    li_hidden_borderline = dict(base)
    li_hidden_borderline.update(
        {
            "points": 25,
            "weapon_names_json": json.dumps(["Shock AP Marksman Rifle"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    swc, rules = swc_cost_heuristic(li_hidden_borderline)
    assert swc == 0.5
    assert "borderline_weapon_hidden_0_5" in rules

    hidden_multi_marksman_grenade_launcher = dict(base)
    hidden_multi_marksman_grenade_launcher.update(
        {
            "points": 10,
            "weapon_names_json": json.dumps(["MULTI Marksman Rifle", "Grenade Launcher"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    swc, rules = swc_cost_heuristic(hidden_multi_marksman_grenade_launcher)
    assert swc == 0.5
    assert "hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5" in rules


def test_swc_cost_heuristic_uses_new_ok_borderline_and_synergy_rules() -> None:
    base = unit_profiles_df().iloc[0].to_dict()
    cases = [
        (
            {"weapon_names_json": json.dumps(["Sepsitor Plus"])},
            0.5,
            "ok_weapon_0_5",
        ),
        (
            {"weapon_names_json": json.dumps(["AP Thunderbolt [+2B]"])},
            1.0,
            "ap_thunderbolt_plus_2b_1_0",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Light Grenade Launcher"]),
                "type": "LI",
                "category": "Garrison Troops",
                "points": 15,
            },
            0.5,
            "li_grenade_launcher_low_cost_0_5",
        ),
        (
            {
                "type": "REM",
                "weapon_names_json": json.dumps(["Plasma Rifle"]),
                "skill_names_json": json.dumps(["Total Reaction"]),
            },
            1.0,
            "rem_total_reaction_plasma_rifle_1_0",
        ),
        (
            {"skill_names_json": json.dumps(["Impersonation [IMP-2]"])},
            0.5,
            "impersonation_imp2_0_5",
        ),
        (
            {
                "equipment_names_json": json.dumps(
                    ["Killer Hacking Device", "Deployable Repeater"]
                ),
                "skill_names_json": json.dumps(["Hacker [UPGRADE: Oblivion]"]),
            },
            0.5,
            "khd_upgrade_deployable_repeater_0_5",
        ),
        (
            {
                "equipment_names_json": json.dumps(
                    ["Killer Hacking Device [UPGRADE: Spotlight]", "Deployable Repeater"]
                ),
                "skill_names_json": json.dumps(["Hacker"]),
            },
            0.5,
            "khd_upgrade_deployable_repeater_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["MULTI Marksman Rifle"]),
                "skill_names_json": json.dumps(["Mimetism [-3]"]),
                "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
            },
            0.5,
            "marksman_rifle_msv2_mim3_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["K1 Marksman Rifle"]),
                "skill_names_json": json.dumps(["Mimetism [-3]"]),
                "equipment_names_json": json.dumps(["Multispectral Visor Level 2"]),
            },
            0.5,
            "marksman_rifle_msv2_mim3_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Shock AP Marksman Rifle"]),
                "skill_names_json": json.dumps(["Mimetism [-3]"]),
                "equipment_names_json": json.dumps(["MSV2"]),
            },
            0.5,
            "marksman_rifle_msv2_mim3_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Light Rocket Launcher"]),
                "skill_names_json": json.dumps(["No Wound Incapacitation", "Mimetism [-3]"]),
            },
            0.5,
            "light_rocket_launcher_nwi_mim3_0_5",
        ),
        (
            {
                "type": "SK",
                "is_specialist": True,
                "skill_names_json": json.dumps(["Minelayer", "Infiltration"]),
                "equipment_names_json": json.dumps(["Deployable Repeater"]),
            },
            1.0,
            "minelayer_infiltration_specialist_deployable_repeater_1_0",
        ),
        (
            {
                "type": "SK",
                "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
                "equipment_names_json": json.dumps(["Multispectral Visor L1", "Deployable Repeater"]),
            },
            0.5,
            "sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5",
        ),
        (
            {
                "type": "SK",
                "skill_names_json": json.dumps(["Minelayer", "Camouflage", "BS Attack [+1SD]"]),
                "equipment_names_json": json.dumps(["Deployable Repeater"]),
            },
            0.5,
            "sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5",
        ),
        (
            {
                "type": "HI",
                "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
                "equipment_names_json": json.dumps(["Deployable Repeater"]),
            },
            0.5,
            "sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5",
        ),
        (
            {
                "type": "SK",
                "weapon_names_json": json.dumps(["Grenade Launcher"]),
                "skill_names_json": json.dumps(["Infiltration"]),
                "equipment_names_json": json.dumps(["Deployable Repeater"]),
            },
            0.5,
            "sk_infiltration_grenade_launcher_deployable_repeater_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Light Rocket Launcher"]),
                "skill_names_json": json.dumps(["Marksmanship"]),
            },
            0.5,
            "borderline_weapon_marksmanship_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Red Fury"]),
                "type": "REM",
                "arm": 0,
            },
            0.5,
            "good_weapon_rem_arm_0_1_0_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Red Fury"]),
                "type": "REM",
                "arm": 2,
            },
            1.0,
            "good_weapon_rem_arm_2_plus_1_0",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Red Fury"]),
                "type": "HI",
            },
            1.0,
            "red_fury_hi_1_0",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Red Fury"]),
                "type": "HI",
                "skill_names_json": json.dumps(["BS Attack [+1SD]", "NCO"]),
            },
            1.5,
            "red_fury_hi_vh_bs_attack_mobile_1_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Viral Sniper Rifle"]),
                "type": "VH",
            },
            1.5,
            "good_weapon_hi_vh_1_5",
        ),
        (
            {
                "weapon_names_json": json.dumps(["Combi Rifle", "Mine"]),
                "type": "HI",
                "is_specialist": True,
                "skill_names_json": json.dumps(
                    ["Minelayer", "Forward Deployment [+4 in]", "NCO", "Camouflage"]
                ),
            },
            0.5,
            "hi_mobile_hidden_specialist_minelayer_deployed_surcharge_0_5",
        ),
    ]

    for updates, expected_swc, expected_rule in cases:
        row = dict(base)
        row.update(
            {
                "weapon_names_json": json.dumps(["Combi Rifle"]),
                "skill_names_json": json.dumps(["Regular"]),
                "equipment_names_json": json.dumps([]),
                "has_vision_control": json.dumps([]),
                "points": 10,
            }
        )
        row.update(updates)
        swc, rules = swc_cost_heuristic(row)
        assert swc == expected_swc
        assert expected_rule in rules

    mi_minelayer_camouflage_deployable_repeater = dict(base)
    mi_minelayer_camouflage_deployable_repeater.update(
        {
            "type": "MI",
            "weapon_names_json": json.dumps(["Combi Rifle"]),
            "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
            "equipment_names_json": json.dumps(["Deployable Repeater"]),
        }
    )
    swc, rules = swc_cost_heuristic(mi_minelayer_camouflage_deployable_repeater)
    assert swc == 0.0
    assert "sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5" not in rules

    sk_minelayer_camouflage_deployable_repeater = dict(base)
    sk_minelayer_camouflage_deployable_repeater.update(
        {
            "type": "SK",
            "weapon_names_json": json.dumps(["Combi Rifle"]),
            "skill_names_json": json.dumps(["Minelayer", "Camouflage"]),
            "equipment_names_json": json.dumps(["Deployable Repeater"]),
        }
    )
    swc, rules = swc_cost_heuristic(sk_minelayer_camouflage_deployable_repeater)
    assert swc == 0.0
    assert "sk_msv_or_bs_attack_plus_1sd_or_hi_minelayer_camouflage_deployable_repeater_0_5" not in rules

    mine_dispenser_plus_1b_deployable_repeater = dict(base)
    mine_dispenser_plus_1b_deployable_repeater.update(
        {
            "weapon_names_json": json.dumps(["Mine Dispenser"]),
            "skill_names_json": json.dumps(["BS Attack [+1B]"]),
            "equipment_names_json": json.dumps(["Deployable Repeater"]),
        }
    )
    swc, rules = swc_cost_heuristic(mine_dispenser_plus_1b_deployable_repeater)
    assert swc == 0.0
    assert "mine_dispenser_bs_attack_plus_1b_deployable_repeater_0_5" not in rules

    points_19_parachutist_deployable_repeater = dict(base)
    points_19_parachutist_deployable_repeater.update(
        {
            "points": 19,
            "weapon_names_json": json.dumps(["Combi Rifle"]),
            "skill_names_json": json.dumps(["Parachutist"]),
            "equipment_names_json": json.dumps(["Deployable Repeater"]),
        }
    )
    swc, rules = swc_cost_heuristic(points_19_parachutist_deployable_repeater)
    assert swc == 0.0
    assert "low_cost_parachutist_deployable_repeater_0_5" not in rules

    points_20_parachutist_deployable_repeater = dict(base)
    points_20_parachutist_deployable_repeater.update(
        {
            "points": 20,
            "weapon_names_json": json.dumps(["Combi Rifle"]),
            "skill_names_json": json.dumps(["Parachutist"]),
            "equipment_names_json": json.dumps(["Deployable Repeater"]),
        }
    )
    swc, rules = swc_cost_heuristic(points_20_parachutist_deployable_repeater)
    assert swc == 0.0
    assert "low_cost_parachutist_deployable_repeater_0_5" not in rules

    low_cost_21_li_grenade_launcher = dict(base)
    low_cost_21_li_grenade_launcher.update(
        {
            "type": "LI",
            "points": 21,
            "weapon_names_json": json.dumps(["Light Grenade Launcher"]),
            "skill_names_json": json.dumps(["Regular"]),
        }
    )
    swc, rules = swc_cost_heuristic(low_cost_21_li_grenade_launcher)
    assert swc == 1.0
    assert "li_grenade_launcher_low_cost_0_5" in rules
    assert "li_grenade_launcher_line_troops_1_0" in rules

    garrison_low_cost_li_grenade_launcher = dict(low_cost_21_li_grenade_launcher)
    garrison_low_cost_li_grenade_launcher["category"] = "Garrison Troops"
    swc, rules = swc_cost_heuristic(garrison_low_cost_li_grenade_launcher)
    assert swc == 0.5
    assert "li_grenade_launcher_low_cost_0_5" in rules
    assert "li_grenade_launcher_line_troops_1_0" not in rules

    others_low_cost_li_grenade_launcher = dict(low_cost_21_li_grenade_launcher)
    others_low_cost_li_grenade_launcher["category"] = "Others"
    swc, rules = swc_cost_heuristic(others_low_cost_li_grenade_launcher)
    assert swc == 0.5
    assert "li_grenade_launcher_low_cost_0_5" in rules

    smoke_grenade_launcher = dict(low_cost_21_li_grenade_launcher)
    smoke_grenade_launcher["weapon_names_json"] = json.dumps(["Smoke Grenade Launcher"])
    swc, rules = swc_cost_heuristic(smoke_grenade_launcher)
    assert swc == 0.0
    assert "li_grenade_launcher_low_cost_0_5" not in rules

    expensive_li_grenade_launcher = dict(base)
    expensive_li_grenade_launcher.update(
        {
            "type": "LI",
            "points": 22,
            "weapon_names_json": json.dumps(["Light Grenade Launcher"]),
            "skill_names_json": json.dumps(["Regular"]),
        }
    )
    swc, rules = swc_cost_heuristic(expensive_li_grenade_launcher)
    assert swc == 0.0
    assert "li_grenade_launcher_low_cost_0_5" not in rules

    multi_marksman_msv2_without_mim3 = dict(base)
    multi_marksman_msv2_without_mim3.update(
        {
            "weapon_names_json": json.dumps(["MULTI Marksman Rifle"]),
            "skill_names_json": json.dumps(["Regular"]),
            "equipment_names_json": json.dumps(["Multispectral Visor L2"]),
        }
    )
    swc, rules = swc_cost_heuristic(multi_marksman_msv2_without_mim3)
    assert swc == 0.0
    assert "marksman_rifle_msv2_mim3_0_5" not in rules

    irregular_hidden_borderline = dict(base)
    irregular_hidden_borderline.update(
        {
            "weapon_names_json": json.dumps(["T2 Thunderbolt"]),
            "skill_names_json": json.dumps(["Camouflage"]),
            "is_irregular": True,
        }
    )
    swc, rules = swc_cost_heuristic(irregular_hidden_borderline)
    assert swc == 0.5
    assert "hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5" in rules
    assert "irregular_positive_weapon_or_minelayer_swc_minus_0_5" not in rules

    low_cost_li_hidden_grenade_launcher = dict(base)
    low_cost_li_hidden_grenade_launcher.update(
        {
            "type": "LI",
            "points": 21,
            "weapon_names_json": json.dumps(["Light Grenade Launcher"]),
            "skill_names_json": json.dumps(["Camouflage"]),
        }
    )
    swc, rules = swc_cost_heuristic(low_cost_li_hidden_grenade_launcher)
    assert swc == 1.0
    assert "li_grenade_launcher_low_cost_0_5" in rules
    assert "borderline_weapon_hidden_0_5" in rules

    non_smoke_grenade_launcher_deployed_hidden = dict(base)
    non_smoke_grenade_launcher_deployed_hidden.update(
        {
            "type": "SK",
            "points": 28,
            "weapon_names_json": json.dumps(["Grenade Launcher"]),
            "skill_names_json": json.dumps(["Camouflage", "Infiltration"]),
        }
    )
    swc, rules = swc_cost_heuristic(non_smoke_grenade_launcher_deployed_hidden)
    assert swc == 0.5
    assert "non_smoke_grenade_launcher_deployed_hidden_0_5" in rules

    smoke_grenade_launcher_deployed_hidden = dict(non_smoke_grenade_launcher_deployed_hidden)
    smoke_grenade_launcher_deployed_hidden["weapon_names_json"] = json.dumps(
        ["Smoke Grenade Launcher"]
    )
    swc, rules = swc_cost_heuristic(smoke_grenade_launcher_deployed_hidden)
    assert swc == 0.0
    assert "non_smoke_grenade_launcher_deployed_hidden_0_5" not in rules

    low_cost_li_minelayer_grenade_launcher = dict(base)
    low_cost_li_minelayer_grenade_launcher.update(
        {
            "type": "LI",
            "category": "Garrison Troops",
            "points": 21,
            "weapon_names_json": json.dumps(["Light Grenade Launcher"]),
            "skill_names_json": json.dumps(["Minelayer", "Forward Deployment [+4 in]"]),
        }
    )
    swc, rules = swc_cost_heuristic(low_cost_li_minelayer_grenade_launcher)
    assert swc == 1.0
    assert "li_grenade_launcher_low_cost_0_5" in rules
    assert "minelayer_deployed_0_5" in rules

    line_low_cost_li_minelayer_grenade_launcher = dict(low_cost_21_li_grenade_launcher)
    line_low_cost_li_minelayer_grenade_launcher["skill_names_json"] = json.dumps(
        ["Minelayer", "Forward Deployment [+4 in]"]
    )
    swc, rules = swc_cost_heuristic(line_low_cost_li_minelayer_grenade_launcher)
    assert swc == 1.0
    assert "li_grenade_launcher_low_cost_0_5" in rules
    assert "li_grenade_launcher_line_troops_1_0" in rules
    assert "minelayer_deployed_0_5" in rules

    good_weapon_deployed_minelayer = dict(base)
    good_weapon_deployed_minelayer.update(
        {
            "weapon_names_json": json.dumps(["Red Fury"]),
            "skill_names_json": json.dumps(["Minelayer", "Forward Deployment [+4 in]"]),
        }
    )
    swc, rules = swc_cost_heuristic(good_weapon_deployed_minelayer)
    assert swc == 1.5
    assert "good_weapon_1_0" in rules
    assert "minelayer_deployed_0_5" in rules
    assert "minelayer_weapon_swc_only" not in rules


def test_swc_cost_heuristic_forces_zero_for_operator_and_synchronized_others() -> None:
    base = unit_profiles_df().iloc[0].to_dict()

    operator = dict(base)
    operator.update(
        {
            "option_name": "TAG OPERATOR",
            "unit_option_name": "'TAG OPERATOR': [Heavy Machine Gun]",
            "parent_unit": json.dumps({"option_name": "TAG"}),
            "weapon_names_json": json.dumps(["Heavy Machine Gun"]),
        }
    )
    swc, rules = swc_cost_heuristic(operator)
    assert swc == 0.0
    assert rules == ["operator_with_parent_unit_0_0"]

    synchronized_other = dict(base)
    synchronized_other.update(
        {
            "category": "Others",
            "skill_names_json": json.dumps(["Peripheral [Synchronized]"]),
            "weapon_names_json": json.dumps(["Missile Launcher"]),
        }
    )
    swc, rules = swc_cost_heuristic(synchronized_other)
    assert swc == 0.0
    assert rules == ["others_synchronized_peripheral_0_0"]


def test_swc_heuristic_uses_peripheral_swc_when_higher_than_controller() -> None:
    row = unit_profiles_df().iloc[0].to_dict()
    row["peripherals_json"] = json.dumps(
        [
            {
                "option_name": "BOT",
                "attributes": {"type": "REM", "bs": 11, "arm": 0},
                "weapon_names": ["Heavy Rocket Launcher"],
                "skills": [],
                "equipment": [],
            }
        ]
    )

    swc, rules = swc_cost_heuristic(row)

    assert swc == 1.5
    assert "peripheral_1_swc_1.5" in rules
    assert "peripheral_1:generic_premium_weapon_1_5" in rules
    assert "peripheral_1:heavy_rocket_launcher_or_feuerbach_1_0" not in rules
    assert "peripheral_higher_than_controller_swc_1.5" in rules


def test_swc_heuristic_uses_higher_of_controller_and_peripheral_swc() -> None:
    row = unit_profiles_df().iloc[0].to_dict()
    row["type"] = "HI"
    row["category"] = "Veteran Troops"
    row["weapon_names_json"] = json.dumps(["Heavy Machine Gun"])
    row["peripherals_json"] = json.dumps(
        [
            {
                "option_name": "AUXBOT",
                "attributes": {"type": "REM", "bs": 11, "arm": 0},
                "weapon_names": ["Heavy Machine Gun"],
                "skills": [],
                "equipment": [],
            }
        ]
    )

    swc, rules = swc_cost_heuristic(row)

    assert swc == 1.5
    assert "hmg_premium_context_1_5" in rules
    assert "peripheral_1_swc_1" in rules
    assert "peripheral_1:hmg_premium_context_1_5" in rules
    assert "peripheral_1:rem_peripheral_heavy_weapon_minus_0_5" in rules
    assert "peripheral_higher_than_controller_swc_1" not in rules


def test_swc_heuristic_keeps_negative_swc_as_exception() -> None:
    rows = unit_profiles_df().to_dict("records")
    negative_swc_row = dict(rows[0])
    negative_swc_row.update(
        {
            "unit_id": 1,
            "isc": "Hatamoto Imperial Guard",
            "profile_id": 10,
            "profile_name": "HATAMOTO",
            "option_id": 101,
            "option_name": "HATAMOTO",
            "unit_option_name": "HATAMOTO [Lieutenant (+1 Order)]",
            "points": 36,
            "swc": -1.0,
            "is_irregular": True,
            "skill_names_json": json.dumps(["Lieutenant (+1 Order)"]),
            "fireteams_json": json.dumps([]),
        }
    )
    unit_profiles = pd.DataFrame([*rows, negative_swc_row])

    tables = build_cost_analysis_tables(unit_profiles, ridge_alpha=0.5)
    estimates = tables["cost_feature_estimates"]
    swc_exceptions = tables["unit_cost_swc_exceptions"]

    assert "estimated_swc" not in estimates.columns
    lieutenant_feature = estimates[
        estimates["feature_key"] == "skill:Lieutenant (+1 Order)"
    ].iloc[0]
    assert pd.notna(lieutenant_feature["estimated_points_average"])

    hatamoto = swc_exceptions[
        swc_exceptions["unit_option_name"] == "HATAMOTO [Lieutenant (+1 Order)]"
    ].iloc[0]
    assert hatamoto["swc"] == -1.0
    assert hatamoto["predicted_swc"] >= 0
    assert bool(hatamoto["is_lieutenant"])
    assert bool(hatamoto["is_irregular"])
    assert json.loads(hatamoto["skills"]) == ["Lieutenant (+1 Order)"]


def test_build_cost_analysis_to_output_writes_parquets(tmp_path) -> None:
    stale_pairwise_deltas_path = tmp_path / COST_PAIRWISE_DELTAS_FILENAME
    stale_validation_path = tmp_path / COST_VALIDATION_FILENAME
    stale_residual_patterns_path = tmp_path / COST_RESIDUAL_PATTERNS_FILENAME
    stale_point_exceptions_path = tmp_path / COST_POINT_EXCEPTIONS_FILENAME
    stale_swc_exceptions_path = tmp_path / COST_SWC_EXCEPTIONS_FILENAME
    stale_combined_exceptions_path = tmp_path / COST_COMBINED_EXCEPTIONS_FILENAME
    stale_export_paths = (
        stale_pairwise_deltas_path,
        stale_validation_path,
        stale_residual_patterns_path,
        stale_point_exceptions_path,
        stale_swc_exceptions_path,
        stale_combined_exceptions_path,
    )
    for stale_path in [path for path in stale_export_paths for path in (path, path.with_suffix(".xlsx"))]:
        stale_path.write_bytes(b"stale")

    summary = build_cost_analysis_to_output(unit_profiles_df(), tmp_path, ridge_alpha=0.5)

    assert summary.ok
    assert summary.feature_row_count > 0
    assert summary.exception_row_count == 0
    assert summary.feature_estimates_path == tmp_path / COST_FEATURE_ESTIMATES_FILENAME
    assert summary.profile_predictions_path == tmp_path / COST_PROFILE_PREDICTIONS_FILENAME
    assert summary.pairwise_deltas_path is None
    assert summary.validation_path is None
    assert summary.residual_patterns_path is None
    assert summary.point_exceptions_path is None
    assert summary.swc_exceptions_path is None
    assert summary.combined_exceptions_path is None
    assert summary.exceptions_path is None
    for stale_path in stale_export_paths:
        assert not stale_path.exists()
        assert not stale_path.with_suffix(".xlsx").exists()
    estimates = pd.read_parquet(summary.feature_estimates_path)
    profile_predictions = pd.read_parquet(summary.profile_predictions_path)
    excel_estimates = pd.read_excel(summary.feature_estimates_path.with_suffix(".xlsx"))
    excel_profile_predictions = pd.read_excel(summary.profile_predictions_path.with_suffix(".xlsx"))
    assert len(estimates) == summary.feature_row_count
    assert len(profile_predictions) == summary.profile_prediction_row_count
    assert summary.pairwise_delta_row_count == 0
    assert summary.validation_row_count == 0
    assert summary.residual_pattern_row_count == 0
    assert summary.point_exception_row_count == 0
    assert summary.swc_exception_row_count == 0
    assert summary.combined_exception_row_count == 0
    assert len(excel_estimates) == summary.feature_row_count
    assert len(excel_profile_predictions) == summary.profile_prediction_row_count
    assert list(excel_estimates.columns) == list(estimates.columns)
    assert list(excel_profile_predictions.columns) == list(profile_predictions.columns)
