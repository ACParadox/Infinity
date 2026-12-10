"""Heuristic objective-access scoring for Infinity specialists.

This module intentionally models specialist value as an explainable heuristic,
not as a complete Infinity N5 rules engine. It reuses the existing firefight
calculator for representative ARO exchanges and keeps the scenario assumptions
in ``specialist_weight_config.json`` so the weights can be tuned.
"""

from __future__ import annotations

import copy
import json
import math
import random
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from .firefight import (
    FighterProfile,
    SideInput,
    WeaponProfile,
    calculate_firefight,
    fail_probability,
    pass_probability,
)
from .normalize import compact_json

SPECIALIST_WEIGHT_CONFIG_FILENAME = "specialist_weight_config.json"
HOLOPROJECTOR_WRONG_TARGET_PROBABILITY = 1.0 / 6.0


DEFAULT_SPECIALIST_WEIGHT_CONFIG: dict[str, Any] = {
    "simulation": {
        "mode": "monte_carlo",
        "trials": 5000,
        "rng_seed": 12345,
        "max_roll_combinations": 5_000_000,
        "max_active_response_rolls": 3,
        "clamp_probabilities": True,
    },
    "board": {
        "dz_edge_inches": 12,
        "objective_position_inches": 28,
        "objective_interaction_range_inches": 4,
    },
    "baseline_profile": {
        "move_first": 4,
        "move_second": 4,
        "silhouette": 2,
        "bs": 10,
        "cc": 10,
        "wip": 10,
        "ph": 10,
        "arm": 0,
        "bts": 0,
        "wounds": 1,
        "structure": 0,
        "skills": [],
        "equipment": [],
        "weapons": [
            {
                "name": "baseline_rifle",
                "range_band": "medium",
                "damage": 13,
                "burst_active": 3,
                "burst_reactive": 1,
                "traits": [],
            }
        ],
        "is_specialist": True,
        "has_fireteam": False,
        "is_hackable": False,
        "has_stealth": False,
        "has_killer_hacking_device": False,
        "has_zero_pain": False,
        "has_firewall": False,
        "peripheral_is_specialist": False,
    },
    "deployment_start_positions": {
        "normal": 12,
        "forward_deployment_4": 16,
        "forward_deployment_8": 20,
        "infiltration": 24,
        "impersonation": 24,
        "parachutist": 20,
        "hidden_deployment": 24,
    },
    "deployment_order_costs": {
        "normal": 0,
        "forward_deployment_4": 0,
        "forward_deployment_8": 0,
        "infiltration": 0,
        "impersonation": 0,
        "parachutist": 1,
        "hidden_deployment": 1,
    },
    "deployment_modifiers": {
        "strategic_deployment_bonus_inches": 2,
        "marker_state_aro_probability_multiplier": 0.75,
        "impersonation_aro_probability_multiplier": 0.5,
        "camouflage_aro_probability_multiplier": 0.8,
    },
    "movement": {
        "safe_route_distance_multiplier_base": 1.15,
        "safe_route_distance_multiplier_per_8_inches": 0.08,
        "climbing_plus_bonus_inches": 0.5,
        "super_jump_first_move_bonus_inches": 2.0,
        "successful_dodge_bonus_inches": 2.0,
        "move_move_order_uses_first_and_second_move": True,
        "aro_order_uses_move_dodge_or_move_reset": True,
    },
    "aro": {
        "base_aro_probability_per_order": 0.25,
        "extra_aro_probability_per_8_inches_travel": 0.06,
        "extra_aro_probability_per_silhouette_above_2": 0.04,
        "max_aro_probability_per_order": 0.75,
        "min_aro_probability_per_order": 0.05,
        "expected_aro_count_soft_cap": 2,
        "out_of_cover_fraction": 0.5,
        "holoprojector_wrong_target_probability": HOLOPROJECTOR_WRONG_TARGET_PROBABILITY,
        "hidden_deployment_aro_probability_multiplier": 0.5,
        "nanoscreen_counts_as_cover_when_out_of_cover": True,
    },
    "enemy_aro": {
        "bs": 11,
        "wip": 13,
        "ph": 10,
        "arm": 1,
        "bts": 0,
        "damage": 13,
        "burst": 1,
        "range_band": "medium",
        "has_mimetism": False,
        "in_cover_probability": 0.5,
    },
    "aro_response": {
        "prefer_bs_attack_if_within_probability_delta": 0.08,
        "allow_cc_response": False,
        "dodge_success_movement_bonus_default": 2,
    },
    "weapon_range_bands": {
        "short": {"good_range_max": 8, "bad_beyond": 16, "default_mod": 0, "response_mod": -1},
        "medium": {"good_range_min": 8, "good_range_max": 24, "default_mod": 0, "response_mod": 2},
        "long": {"good_range_min": 16, "good_range_max": 32, "default_mod": 0, "response_mod": 1},
    },
    "objective": {
        "attempts_budget": 2,
        "wip_modifier": 0,
        "order_cost_per_attempt": 1,
        "peripheral_specialist_can_attempt": True,
    },
    "peripheral": {
        "specialist_sync_factor": 0.8,
        "specialist_extra_attempts": 1,
        "use_controller_wip_if_peripheral_wip_missing": True,
    },
    "hacking": {
        "enabled": True,
        "additional_hacking_aro_probability": 0.5,
        "enemy_hacker_wip": 14,
        "enemy_carbonite_burst": 2,
        "enemy_carbonite_damage": 13,
        "immobilized_counts_as_dead": True,
        "killer_hacking_device_can_use_trinity": True,
        "zero_pain_available_if_skill_or_program_present": True,
        "stealth_hacking_aro_multiplier": 0.1,
        "firewall_bts_bonus": 3,
        "firewall_opponent_wip_mod": -3,
    },
    "killer_hacking_device": {
        "spend_order_for_impersonation_2": True,
        "impersonation_2_order_cost": 1,
        "impersonation_2_aro_mode": "discover_only",
        "impersonation_2_aro_probability_multiplier": 0.5,
    },
    "fireteam": {
        "has_fireteam_sd_bonus": 1,
        "apply_to_dodge": True,
        "apply_to_bs_attack_if_existing_weapon_sim_supports_it": True,
    },
    "resilience": {
        "nwi_extra_wounds": 1,
        "dogged_counts_as_temporary_success": True,
        "dogged_extra_wounds": 0.5,
        "dogged_arrival_quality_multiplier": 0.75,
        "regeneration_recovery_probability": 0.35,
        "regeneration_applies_during_run": False,
    },
    "scenarios": {
        "light_midfield": {
            "weight": 0.4,
            "mine_or_template_probability": 0.1,
            "repeater_zone_probability": 0.15,
            "enemy_aro_multiplier": 0.8,
            "arrival_quality_multiplier": 1.0,
        },
        "contested_midfield": {
            "weight": 0.45,
            "mine_or_template_probability": 0.3,
            "repeater_zone_probability": 0.35,
            "enemy_aro_multiplier": 1.0,
            "arrival_quality_multiplier": 1.0,
        },
        "hot_midfield": {
            "weight": 0.15,
            "mine_or_template_probability": 0.5,
            "repeater_zone_probability": 0.5,
            "enemy_aro_multiplier": 1.25,
            "arrival_quality_multiplier": 0.85,
        },
    },
    "scoring": {
        "order_penalty_per_order": 0.18,
        "death_penalty": 1.0,
        "stopped_penalty": 1.0,
        "arrival_quality_in_cover": 1.0,
        "arrival_quality_marker_state": 1.2,
        "arrival_quality_impersonation_state": 1.3,
        "arrival_quality_wounded": 0.75,
        "arrival_quality_exposed": 0.55,
        "normalize_against_baseline": True,
    },
    "feature_tests": {
        "wip_values": [11, 12, 13, 14, 15],
        "ph_values": [11, 12, 13, 14],
        "bs_values": [11, 12, 13, 14],
        "arm_values": [1, 2, 3, 5],
        "bts_values": [3, 6],
        "wounds_values": [2],
        "silhouette_values": [3, 4, 5, 6],
        "weapon_range_bands": ["short", "medium", "long"],
        "skills": [
            "Camouflage",
            "Climbing Plus",
            "Forward Deployment [4in]",
            "Forward Deployment [8in]",
            "Infiltration",
            "Impersonation",
            "Hidden Deployment",
            "Parachutist",
            "No Wound Incapacitation",
            "Dogged",
            "Regeneration",
            "Strategic Deployment",
            "Super-Jump",
            "Dodge +3",
            "Bangbomb [+4]",
            "Nanoscreen",
            "Holoprojector",
            "Stealth",
            "Killer Hacking Device",
        ],
        "booleans": [
            "has_fireteam",
            "is_hackable",
            "has_stealth",
            "has_killer_hacking_device",
            "has_zero_pain",
            "has_firewall",
            "peripheral_is_specialist",
        ],
    },
}


def default_specialist_weight_config_path() -> Path:
    return Path(__file__).resolve().parents[2] / SPECIALIST_WEIGHT_CONFIG_FILENAME


def load_specialist_weight_config(
    config: Mapping[str, Any] | str | Path | None = None,
) -> dict[str, Any]:
    resolved = copy.deepcopy(DEFAULT_SPECIALIST_WEIGHT_CONFIG)
    if config is None:
        path = default_specialist_weight_config_path()
        if path.exists():
            with path.open("r", encoding="utf-8") as handle:
                loaded = json.load(handle)
            if not isinstance(loaded, Mapping):
                raise ValueError("specialist_weight_config must be a JSON object")
            _deep_merge(resolved, loaded)
    elif isinstance(config, str | Path):
        with Path(config).open("r", encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, Mapping):
            raise ValueError("specialist_weight_config must be a JSON object")
        _deep_merge(resolved, loaded)
    else:
        _deep_merge(resolved, config)
    _validate_config(resolved)
    return resolved


def specialist_weight(
    profile: Mapping[str, Any] | None,
    config: Mapping[str, Any] | str | Path | None = None,
    *,
    return_details: bool = False,
    rng_seed: int | None = None,
    include_marginal_weights: bool = False,
) -> dict[str, Any]:
    resolved_config = load_specialist_weight_config(config)
    return specialist_weight_with_config(
        profile,
        resolved_config,
        return_details=return_details,
        rng_seed=rng_seed,
        include_marginal_weights=include_marginal_weights,
    )


def specialist_weight_with_config(
    profile: Mapping[str, Any] | None,
    resolved_config: Mapping[str, Any],
    *,
    return_details: bool = False,
    rng_seed: int | None = None,
    include_marginal_weights: bool = False,
    baseline_result: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    normalized_profile = _normalized_profile(profile, resolved_config)
    evaluated = _evaluate_profile(normalized_profile, resolved_config, rng_seed=rng_seed)
    if baseline_result is None:
        baseline_profile = _normalized_profile(resolved_config["baseline_profile"], resolved_config)
        baseline = _evaluate_profile(baseline_profile, resolved_config, rng_seed=rng_seed)
    else:
        baseline = baseline_result
    raw_score = float(evaluated["raw_specialist_score"])
    baseline_raw = max(1e-9, float(baseline["raw_specialist_score"]))
    normalized_score = raw_score / baseline_raw
    score = normalized_score if _to_bool(resolved_config["scoring"]["normalize_against_baseline"]) else raw_score
    result = {
        "specialist_score": score,
        "raw_specialist_score": raw_score,
        "baseline_raw_specialist_score": float(baseline["raw_specialist_score"]),
        "relative_to_baseline": normalized_score,
        "objective_success_probability": evaluated["objective_success_probability"],
        "overall_objective_success_probability": evaluated["overall_objective_success_probability"],
        "reach_objective_probability": evaluated["reach_objective_probability"],
        "death_or_stopped_probability": evaluated["death_or_stopped_probability"],
        "expected_orders": evaluated["expected_orders"],
        "objective_attempt_probability": evaluated["objective_attempt_probability"],
        "component_scores": evaluated["component_scores"],
        "marginal_feature_weights": {},
        "scenario_results": evaluated["scenario_results"] if return_details else {},
    }
    if return_details:
        result["details"] = evaluated["details"]
    if include_marginal_weights:
        result["marginal_feature_weights"] = generate_specialist_feature_weights(
            resolved_config,
            rng_seed=rng_seed,
        )
    return result


def specialist_weight_baseline_with_config(
    resolved_config: Mapping[str, Any],
    *,
    rng_seed: int | None = None,
) -> dict[str, Any]:
    baseline_profile = _normalized_profile(resolved_config["baseline_profile"], resolved_config)
    return _evaluate_profile(baseline_profile, resolved_config, rng_seed=rng_seed)


def generate_specialist_feature_weights(
    config: Mapping[str, Any] | str | Path | None = None,
    *,
    rng_seed: int | None = None,
) -> list[dict[str, Any]]:
    resolved_config = load_specialist_weight_config(config)
    baseline_profile = _normalized_profile(resolved_config["baseline_profile"], resolved_config)
    baseline_result = _evaluate_profile(baseline_profile, resolved_config, rng_seed=rng_seed)
    baseline_score = float(baseline_result["raw_specialist_score"])
    rows: list[dict[str, Any]] = []

    def add_feature(feature: str, modified: Mapping[str, Any], component: str) -> None:
        profile = _normalized_profile(modified, resolved_config)
        result = _evaluate_profile(profile, resolved_config, rng_seed=rng_seed)
        modified_score = float(result["raw_specialist_score"])
        rows.append(
            {
                "feature": feature,
                "baseline_score": baseline_score,
                "modified_score": modified_score,
                "absolute_delta": modified_score - baseline_score,
                "relative_multiplier": 0.0 if baseline_score <= 0 else modified_score / baseline_score,
                "component": component,
                "reach_objective_probability": result["reach_objective_probability"],
                "objective_success_probability": result["objective_success_probability"],
                "expected_orders": result["expected_orders"],
            }
        )

    tests = resolved_config["feature_tests"]
    for key, component in (
        ("wip", "wip"),
        ("ph", "movement"),
        ("bs", "weapon_range"),
        ("arm", "survivability"),
        ("bts", "hacking"),
        ("wounds", "survivability"),
        ("silhouette", "survivability"),
    ):
        for value in tests.get(f"{key}_values", []):
            modified = copy.deepcopy(baseline_profile)
            modified[key] = value
            label = "S" if key == "silhouette" else key.upper()
            add_feature(f"{label} {value}", modified, component)

    for band in tests.get("weapon_range_bands", []):
        modified = copy.deepcopy(baseline_profile)
        modified["weapons"] = [dict(modified["weapons"][0], range_band=band)]
        add_feature(f"Weapon range {band}", modified, "weapon_range")

    for skill in tests.get("skills", []):
        modified = copy.deepcopy(baseline_profile)
        modified.setdefault("skills", [])
        modified["skills"] = [*modified["skills"], skill]
        if _normalized_text(skill) in {"killer hacking device", "khd"}:
            modified["has_killer_hacking_device"] = True
            modified["is_hackable"] = True
        if _normalized_text(skill) == "stealth":
            modified["has_stealth"] = True
        component = _feature_component(skill)
        add_feature(skill, modified, component)

    for key in tests.get("booleans", []):
        modified = copy.deepcopy(baseline_profile)
        modified[key] = True
        if key == "has_killer_hacking_device":
            modified["is_hackable"] = True
        add_feature(key, modified, _boolean_feature_component(key))

    return rows


def _evaluate_profile(
    profile: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    rng_seed: int | None = None,
) -> dict[str, Any]:
    deployment = _deployment_details(profile, config)
    movement = _movement_details(profile, deployment, config)
    objective = _objective_details(profile, config)
    base_arrival_quality = _arrival_quality(profile, config)
    response = _best_aro_response(profile, config)
    scenario_results = {}
    for scenario_name, scenario in config["scenarios"].items():
        scenario_results[scenario_name] = _scenario_result(
            profile,
            deployment=deployment,
            movement=movement,
            objective=objective,
            response=response,
            scenario=scenario,
            base_arrival_quality=base_arrival_quality,
            config=config,
        )
    aggregate = _aggregate_scenarios(scenario_results, config, rng_seed=rng_seed)
    component_scores = _component_scores(
        profile,
        deployment=deployment,
        movement=movement,
        objective=objective,
        response=response,
        aggregate=aggregate,
        scenario_results=scenario_results,
        config=config,
    )
    return {
        **aggregate,
        "component_scores": component_scores,
        "scenario_results": scenario_results,
        "details": {
            "deployment": deployment,
            "movement": movement,
            "objective": objective,
            "aro_response": response,
            "profile": _serializable_profile(profile),
            "simulation_mode": config["simulation"]["mode"],
        },
    }


def _scenario_result(
    profile: Mapping[str, Any],
    *,
    deployment: Mapping[str, Any],
    movement: Mapping[str, Any],
    objective: Mapping[str, Any],
    response: Mapping[str, Any],
    scenario: Mapping[str, Any],
    base_arrival_quality: float,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    scenario_aro_probability = _clamp_probability(
        float(movement["aro_probability_per_order"])
        * float(scenario.get("enemy_aro_multiplier", 1.0))
    )
    expected_aros = min(
        float(config["aro"]["expected_aro_count_soft_cap"]),
        float(movement["movement_orders"]) * scenario_aro_probability,
    )
    shooting_stop = float(response["stop_probability"])
    mine_stop = _mine_or_template_stop_probability(profile, scenario, config)
    hacking = _hacking_details(profile, scenario, config)
    per_exposure_stop = _combine_probabilities(
        shooting_stop,
        mine_stop,
        float(hacking["stop_probability"]),
    )
    holoprojector_wrong_target = _holoprojector_wrong_target_probability(profile, config)
    first_shooting_stop = shooting_stop * (1.0 - holoprojector_wrong_target)
    first_exposure_stop = _combine_probabilities(
        first_shooting_stop,
        mine_stop,
        float(hacking["stop_probability"]),
    )
    stopped_probability = _stopped_probability_for_exposures(
        per_exposure_stop,
        first_exposure_stop=first_exposure_stop,
        expected_exposures=expected_aros,
    )
    if _has_trait(profile, "Regeneration") and _to_bool(config["resilience"]["regeneration_applies_during_run"]):
        stopped_probability *= 1.0 - float(config["resilience"]["regeneration_recovery_probability"])
    reach_probability = _clamp_probability(1.0 - stopped_probability)
    objective_attempt_probability = reach_probability if _to_bool(profile.get("is_specialist", True)) else 0.0
    objective_success = float(objective["success_probability"]) if objective_attempt_probability > 0 else 0.0
    expected_orders = (
        float(deployment["extra_order_cost"])
        + float(movement["movement_orders"])
        + (float(objective["expected_orders"]) * objective_attempt_probability)
        + float(hacking["expected_order_tax"])
    )
    arrival_quality = (
        base_arrival_quality
        * float(scenario.get("arrival_quality_multiplier", 1.0))
        * (1.0 - (stopped_probability * 0.15))
    )
    order_efficiency = 1.0 / (1.0 + (float(config["scoring"]["order_penalty_per_order"]) * expected_orders))
    score = reach_probability * objective_success * arrival_quality * order_efficiency
    return {
        "weight": max(0.0, float(scenario.get("weight", 1.0))),
        "reach_probability": reach_probability,
        "objective_success_probability": objective_success,
        "overall_objective_success_probability": reach_probability * objective_success,
        "death_or_stopped_probability": stopped_probability,
        "expected_orders": expected_orders,
        "score": score,
        "expected_aro_count": expected_aros,
        "aro_probability_per_order": scenario_aro_probability,
        "per_exposure_stop_probability": per_exposure_stop,
        "first_exposure_stop_probability": first_exposure_stop,
        "holoprojector_wrong_target_probability": holoprojector_wrong_target,
        "mine_or_template_stop_probability": mine_stop,
        "hacking_stop_probability": hacking["stop_probability"],
        "arrival_quality": arrival_quality,
        "order_efficiency": order_efficiency,
    }


def _holoprojector_wrong_target_probability(
    profile: Mapping[str, Any],
    config: Mapping[str, Any],
) -> float:
    if not (_has_trait(profile, "Holoprojector") or _has_trait(profile, "Holoecho")):
        return 0.0
    return _clamp_probability(
        float(
            config["aro"].get(
                "holoprojector_wrong_target_probability",
                HOLOPROJECTOR_WRONG_TARGET_PROBABILITY,
            )
        )
    )


def _stopped_probability_for_exposures(
    per_exposure_stop: float,
    *,
    first_exposure_stop: float,
    expected_exposures: float,
) -> float:
    if expected_exposures <= 0.0:
        return 0.0
    protected_exposures = min(1.0, float(expected_exposures))
    remaining_exposures = max(0.0, float(expected_exposures) - protected_exposures)
    survival_probability = (
        (1.0 - _clamp_probability(first_exposure_stop)) ** protected_exposures
    ) * ((1.0 - _clamp_probability(per_exposure_stop)) ** remaining_exposures)
    return _clamp_probability(1.0 - survival_probability)


def _aggregate_scenarios(
    scenario_results: Mapping[str, Mapping[str, Any]],
    config: Mapping[str, Any],
    *,
    rng_seed: int | None,
) -> dict[str, Any]:
    mode = str(config["simulation"].get("mode", "deterministic")).casefold()
    if mode == "monte_carlo":
        return _monte_carlo_aggregate(scenario_results, config, rng_seed=rng_seed)
    return _deterministic_aggregate(scenario_results)


def _deterministic_aggregate(scenario_results: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    total_weight = sum(float(row.get("weight", 0.0)) for row in scenario_results.values())
    if total_weight <= 0:
        total_weight = 1.0

    def weighted(key: str) -> float:
        return sum(float(row.get(key, 0.0)) * float(row.get("weight", 0.0)) for row in scenario_results.values()) / total_weight

    return {
        "raw_specialist_score": weighted("score"),
        "objective_success_probability": weighted("objective_success_probability"),
        "overall_objective_success_probability": weighted("overall_objective_success_probability"),
        "reach_objective_probability": weighted("reach_probability"),
        "death_or_stopped_probability": weighted("death_or_stopped_probability"),
        "expected_orders": weighted("expected_orders"),
        "objective_attempt_probability": weighted("reach_probability"),
    }


def _monte_carlo_aggregate(
    scenario_results: Mapping[str, Mapping[str, Any]],
    config: Mapping[str, Any],
    *,
    rng_seed: int | None,
) -> dict[str, Any]:
    trials = max(1, int(config["simulation"].get("trials", 1)))
    seed = int(rng_seed if rng_seed is not None else config["simulation"].get("rng_seed", 0))
    rng = random.Random(seed)
    rows = list(scenario_results.values())
    total_weight = sum(float(row.get("weight", 0.0)) for row in rows) or 1.0
    cumulative: list[tuple[float, Mapping[str, Any]]] = []
    running = 0.0
    for row in rows:
        running += max(0.0, float(row.get("weight", 0.0))) / total_weight
        cumulative.append((running, row))
    score_total = 0.0
    reach_total = 0.0
    objective_total = 0.0
    stopped_total = 0.0
    orders_total = 0.0
    for _ in range(trials):
        roll = rng.random()
        scenario = cumulative[-1][1]
        for threshold, candidate in cumulative:
            if roll <= threshold:
                scenario = candidate
                break
        reached = rng.random() < float(scenario["reach_probability"])
        objective_success = reached and rng.random() < float(scenario["objective_success_probability"])
        stopped = not reached
        reach_total += float(reached)
        objective_total += float(objective_success)
        stopped_total += float(stopped)
        orders_total += float(scenario["expected_orders"])
        order_efficiency = float(scenario["order_efficiency"])
        arrival_quality = float(scenario["arrival_quality"])
        score_total += float(objective_success) * order_efficiency * arrival_quality
    return {
        "raw_specialist_score": score_total / trials,
        "objective_success_probability": objective_total / max(1.0, reach_total),
        "overall_objective_success_probability": objective_total / trials,
        "reach_objective_probability": reach_total / trials,
        "death_or_stopped_probability": stopped_total / trials,
        "expected_orders": orders_total / trials,
        "objective_attempt_probability": reach_total / trials,
    }


def _deployment_details(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    positions = config["deployment_start_positions"]
    costs = config["deployment_order_costs"]
    start = float(positions["normal"])
    matched = ["normal"]
    extra_order_cost = 0.0
    aro_multiplier = 1.0
    marker_state = False
    impersonation_state = False

    def apply(key: str) -> None:
        nonlocal start, extra_order_cost
        start = max(start, float(positions[key]))
        extra_order_cost += float(costs.get(key, 0))
        matched.append(key)

    if _has_forward_deployment(profile, 4):
        apply("forward_deployment_4")
    if _has_forward_deployment(profile, 8):
        apply("forward_deployment_8")
    if _has_trait(profile, "Infiltration"):
        apply("infiltration")
    if _has_trait(profile, "Impersonation"):
        apply("impersonation")
        marker_state = True
        impersonation_state = True
        aro_multiplier *= float(config["deployment_modifiers"]["impersonation_aro_probability_multiplier"])
    if _has_trait(profile, "Parachutist"):
        apply("parachutist")
    if _has_trait(profile, "Hidden Deployment"):
        apply("hidden_deployment")
        marker_state = True
        aro_multiplier *= float(config["aro"]["hidden_deployment_aro_probability_multiplier"])
    if _has_trait(profile, "Camouflage"):
        marker_state = True
        aro_multiplier *= float(config["deployment_modifiers"]["camouflage_aro_probability_multiplier"])
    if _has_trait(profile, "Strategic Deployment"):
        start += float(config["deployment_modifiers"]["strategic_deployment_bonus_inches"])
        matched.append("strategic_deployment")
    if _has_killer_hacking_device(profile) and _to_bool(config["killer_hacking_device"]["spend_order_for_impersonation_2"]):
        extra_order_cost += float(config["killer_hacking_device"]["impersonation_2_order_cost"])
        aro_multiplier *= float(config["killer_hacking_device"]["impersonation_2_aro_probability_multiplier"])
        marker_state = True
        impersonation_state = True
        matched.append("killer_hacking_device_impersonation_2")

    board = config["board"]
    travel_distance = max(
        0.0,
        float(board["objective_position_inches"])
        - float(board["objective_interaction_range_inches"])
        - start,
    )
    return {
        "starting_position_inches": start,
        "travel_distance_inches": travel_distance,
        "extra_order_cost": extra_order_cost,
        "aro_probability_multiplier": aro_multiplier,
        "marker_state": marker_state,
        "impersonation_state": impersonation_state,
        "matched_rules": matched,
    }


def _movement_details(
    profile: Mapping[str, Any],
    deployment: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, Any]:
    movement = config["movement"]
    travel_distance = float(deployment["travel_distance_inches"])
    safe_multiplier = float(movement["safe_route_distance_multiplier_base"]) + (
        float(movement["safe_route_distance_multiplier_per_8_inches"]) * (travel_distance / 8.0)
    )
    safe_distance = travel_distance * safe_multiplier
    move_first = float(profile.get("move_first", 4))
    move_second = float(profile.get("move_second", 4))
    climbing_bonus = float(movement["climbing_plus_bonus_inches"]) if _has_trait(profile, "Climbing Plus") else 0.0
    super_jump_bonus = (
        float(movement["super_jump_first_move_bonus_inches"]) if _has_trait(profile, "Super-Jump") else 0.0
    )
    move_move = move_first + (move_second if _to_bool(movement["move_move_order_uses_first_and_second_move"]) else 0.0)
    move_move += climbing_bonus + super_jump_bonus
    response = _best_aro_response(profile, config)
    aro_progress = float(response["progress_inches"])
    aro_probability = _aro_probability_per_order(profile, travel_distance, config) * float(
        deployment["aro_probability_multiplier"]
    )
    expected_progress = ((1.0 - aro_probability) * move_move) + (aro_probability * aro_progress)
    movement_orders = 0.0 if safe_distance <= 0 else safe_distance / max(0.1, expected_progress)
    return {
        "safe_route_distance_inches": safe_distance,
        "safe_route_multiplier": safe_multiplier,
        "move_move_progress_inches": move_move,
        "aro_progress_inches": aro_progress,
        "expected_progress_inches_per_order": expected_progress,
        "aro_probability_per_order": aro_probability,
        "movement_orders": movement_orders,
    }


def _objective_details(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    objective = config["objective"]
    attempts = max(1, int(objective["attempts_budget"]))
    modifier = int(objective.get("wip_modifier", 0))
    controller_success = _objective_success_for_attempts(int(profile.get("wip", 10)) + modifier, attempts)
    combined_success = controller_success
    peripheral_success = 0.0
    if _to_bool(profile.get("peripheral_is_specialist")) and _to_bool(objective["peripheral_specialist_can_attempt"]):
        peripheral = config["peripheral"]
        peripheral_wip = profile.get("peripheral_wip")
        if peripheral_wip is None and _to_bool(peripheral["use_controller_wip_if_peripheral_wip_missing"]):
            peripheral_wip = profile.get("wip", 10)
        peripheral_attempts = max(1, int(peripheral["specialist_extra_attempts"]))
        peripheral_success = _objective_success_for_attempts(int(peripheral_wip) + modifier, peripheral_attempts)
        combined_success = 1.0 - (
            (1.0 - controller_success)
            * (1.0 - (peripheral_success * float(peripheral["specialist_sync_factor"])))
        )
    expected_attempts = _expected_attempts_until_success(int(profile.get("wip", 10)) + modifier, attempts)
    if peripheral_success:
        expected_attempts += (1.0 - controller_success) * float(config["peripheral"]["specialist_extra_attempts"])
    return {
        "success_probability": _clamp_probability(combined_success),
        "controller_success_probability": controller_success,
        "peripheral_success_probability": peripheral_success,
        "expected_orders": expected_attempts * float(objective["order_cost_per_attempt"]),
        "attempts_budget": attempts,
    }


def _best_aro_response(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    bs = _bs_attack_response(profile, config)
    dodge = _dodge_response(profile, config)
    delta = float(config["aro_response"]["prefer_bs_attack_if_within_probability_delta"])
    if dodge["stop_probability"] + delta < bs["stop_probability"]:
        chosen = dodge
    else:
        chosen = bs
    return {
        **chosen,
        "bs_attack": bs,
        "dodge": dodge,
    }


def _bs_attack_response(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    weapon = _primary_weapon(profile)
    weapon_profile = WeaponProfile(
        None,
        str(weapon.get("name", "specialist_weapon")),
        burst=max(1, int(weapon.get("burst_active", 3))),
        damage=int(weapon.get("damage", 13)),
    )
    range_mod = _weapon_range_response_mod(str(weapon.get("range_band", "medium")), config)
    fireteam_sd = _fireteam_special_dice(profile, config, applies_to="bs")
    stop, wound = _average_firefight_stop_probability(
        profile,
        config,
        active_action="attack",
        active_success=int(profile.get("bs", 10)) + range_mod,
        active_burst=max(1, int(weapon.get("burst_active", 3))),
        active_special_dice=fireteam_sd,
        active_weapon=weapon_profile,
    )
    progress = float(profile.get("move_first", 4))
    return {
        "mode": "bs_attack",
        "stop_probability": stop,
        "wound_probability": wound,
        "progress_inches": progress,
        "range_band": str(weapon.get("range_band", "medium")),
        "range_mod": range_mod,
    }


def _dodge_response(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    dodge_bonus = _dodge_movement_bonus(profile, config)
    fireteam_sd = _fireteam_special_dice(profile, config, applies_to="dodge")
    dodge_success_value = int(profile.get("ph", 10)) + _dodge_roll_mod(profile)
    stop, _ = _average_firefight_stop_probability(
        profile,
        config,
        active_action="dodge",
        active_success=dodge_success_value,
        active_burst=1,
        active_special_dice=fireteam_sd,
        active_weapon=None,
    )
    success_probability = _clamp_probability(pass_probability(dodge_success_value))
    progress = float(profile.get("move_first", 4)) + (success_probability * dodge_bonus)
    return {
        "mode": "dodge",
        "stop_probability": stop,
        "wound_probability": 0.0,
        "progress_inches": progress,
        "dodge_success_probability": success_probability,
        "dodge_success_value": dodge_success_value,
        "dodge_bonus_inches": dodge_bonus,
    }


def _average_firefight_stop_probability(
    profile: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    active_action: str,
    active_success: int,
    active_burst: int,
    active_special_dice: int,
    active_weapon: WeaponProfile | None,
) -> tuple[float, float]:
    aro = config["aro"]
    enemy = config["enemy_aro"]
    out_of_cover = float(aro["out_of_cover_fraction"])
    active_cover_options = [(False, out_of_cover), (True, 1.0 - out_of_cover)]
    if _has_trait(profile, "Nanoscreen") and _to_bool(aro["nanoscreen_counts_as_cover_when_out_of_cover"]):
        active_cover_options = [(True, 1.0)]
    enemy_cover = _clamp_probability(float(enemy.get("in_cover_probability", 0.5)))
    enemy_cover_options = [(False, 1.0 - enemy_cover), (True, enemy_cover)]
    total_stop = 0.0
    total_wound = 0.0
    total_weight = 0.0
    for active_in_cover, active_weight in active_cover_options:
        for enemy_in_cover, enemy_weight in enemy_cover_options:
            weight = active_weight * enemy_weight
            active_cover_mod = -3 if active_in_cover else 0
            mimetism_mod = _mimetism_mod(profile)
            enemy_success = int(enemy["bs"]) + active_cover_mod + mimetism_mod
            enemy_weapon = WeaponProfile(
                None,
                "enemy_aro_weapon",
                burst=max(1, int(enemy.get("burst", 1))),
                damage=int(enemy.get("damage", 13)),
            )
            active_profile = _fighter_profile(
                profile,
                config,
                cover_save_mod=3 if active_in_cover else 0,
            )
            enemy_profile = FighterProfile(
                name="Enemy ARO",
                arm=int(enemy.get("arm", 1)),
                bts=int(enemy.get("bts", 0)),
                ph=int(enemy.get("ph", 10)),
                wounds=1,
                cover_save_mod=3 if enemy_in_cover else 0,
            )
            adjusted_active_success = active_success - (3 if enemy_in_cover and active_action == "attack" else 0)
            enemy_burst = max(1, int(enemy.get("burst", 1)))
            bounded_active_burst, bounded_active_special_dice = _bounded_active_rolls_for_budget(
                active_burst,
                active_special_dice,
                enemy_burst,
                int(config["simulation"]["max_roll_combinations"]),
                int(config["simulation"].get("max_active_response_rolls", 3)),
            )
            result = calculate_firefight(
                SideInput(
                    name="Specialist",
                    profile=active_profile,
                    action_type="attack" if active_action == "attack" else "dodge",
                    burst=bounded_active_burst,
                    special_dice=bounded_active_special_dice,
                    success_value=adjusted_active_success,
                    weapon=active_weapon,
                ),
                SideInput(
                    name="Enemy ARO",
                    profile=enemy_profile,
                    action_type="attack",
                    burst=enemy_burst,
                    success_value=enemy_success,
                    weapon=enemy_weapon,
                ),
                max_roll_combinations=int(config["simulation"]["max_roll_combinations"]),
                max_bucket=3,
            )
            stop_probability = _stop_probability_for_wound_distribution(
                result.reactive_wound_distribution,
                _effective_stop_capacity(profile, config),
            )
            total_stop += stop_probability * weight
            total_wound += result.reactive_chance_1_plus_wounds * weight
            total_weight += weight
    if total_weight <= 0:
        return 0.0, 0.0
    return _clamp_probability(total_stop / total_weight), _clamp_probability(total_wound / total_weight)


def _bounded_active_rolls_for_budget(
    active_burst: int,
    active_special_dice: int,
    reactive_burst: int,
    max_roll_combinations: int,
    max_active_response_rolls: int,
) -> tuple[int, int]:
    active_burst = max(1, int(active_burst))
    active_special_dice = max(0, int(active_special_dice))
    reactive_burst = max(1, int(reactive_burst))
    max_rolls = 1
    while 20 ** (max_rolls + 1) <= max(20, int(max_roll_combinations)):
        max_rolls += 1
    allowed_active_rolls = min(
        max(1, int(max_active_response_rolls)),
        max(1, max_rolls - reactive_burst),
    )
    while active_burst + active_special_dice > allowed_active_rolls:
        if active_special_dice > 0:
            active_special_dice -= 1
        elif active_burst > 1:
            active_burst -= 1
        else:
            break
    return active_burst, active_special_dice


def _hacking_details(
    profile: Mapping[str, Any],
    scenario: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, float]:
    hacking = config["hacking"]
    if not _to_bool(hacking["enabled"]) or not _is_hackable(profile):
        return {"stop_probability": 0.0, "expected_order_tax": 0.0}
    probability = float(hacking["additional_hacking_aro_probability"]) * float(
        scenario.get("repeater_zone_probability", 0.0)
    )
    if _has_stealth(profile):
        probability *= float(hacking["stealth_hacking_aro_multiplier"])
    enemy_wip = int(hacking["enemy_hacker_wip"])
    bts = int(profile.get("bts", 0))
    if _has_firewall(profile):
        enemy_wip += int(hacking["firewall_opponent_wip_mod"])
        bts += int(hacking["firewall_bts_bonus"])
    enemy_success = 1.0 - ((1.0 - pass_probability(enemy_wip)) ** int(hacking["enemy_carbonite_burst"]))
    save_fail = fail_probability(bts + int(hacking["enemy_carbonite_damage"]))
    response_reduction = 0.0
    if _has_zero_pain(profile):
        response_reduction = max(response_reduction, pass_probability(int(profile.get("wip", 10)) + 3) * 0.55)
    if _has_killer_hacking_device(profile) and _to_bool(hacking["killer_hacking_device_can_use_trinity"]):
        response_reduction = max(response_reduction, pass_probability(int(profile.get("wip", 10)) + 3) * 0.45)
    reset_reduction = pass_probability(int(profile.get("wip", 10))) * 0.25
    response_reduction = max(response_reduction, reset_reduction)
    stop = probability * enemy_success * save_fail * (1.0 - response_reduction)
    return {
        "stop_probability": _clamp_probability(stop),
        "expected_order_tax": probability * (1.0 - stop) * 0.2,
    }


def _component_scores(
    profile: Mapping[str, Any],
    *,
    deployment: Mapping[str, Any],
    movement: Mapping[str, Any],
    objective: Mapping[str, Any],
    response: Mapping[str, Any],
    aggregate: Mapping[str, Any],
    scenario_results: Mapping[str, Mapping[str, Any]],
    config: Mapping[str, Any],
) -> dict[str, float]:
    normal_start = float(config["deployment_start_positions"]["normal"])
    deployment_score = max(0.0, float(deployment["starting_position_inches"]) - normal_start) / 12.0
    baseline_move = float(config["baseline_profile"]["move_first"]) + float(config["baseline_profile"]["move_second"])
    movement_score = float(movement["expected_progress_inches_per_order"]) / max(0.1, baseline_move)
    peripheral_delta = max(
        0.0,
        float(objective["success_probability"]) - float(objective["controller_success_probability"]),
    )
    hacking_score = 1.0
    if _is_hackable(profile):
        scenario_hacking = [
            row.get("hacking_stop_probability", 0.0)
            for row in scenario_results.values()
        ]
        hacking_score = 1.0 - (max(scenario_hacking) if scenario_hacking else 0.0)
    return {
        "deployment": deployment_score,
        "movement": movement_score,
        "survivability": float(aggregate["reach_objective_probability"]),
        "wip": float(objective["success_probability"]),
        "weapon_range": 1.0 - float(response["stop_probability"]),
        "hacking": _clamp_probability(hacking_score),
        "peripheral_specialist": peripheral_delta,
        "special_rules": _arrival_quality(profile, config),
    }


def _mine_or_template_stop_probability(
    profile: Mapping[str, Any],
    scenario: Mapping[str, Any],
    config: Mapping[str, Any],
) -> float:
    probability = float(scenario.get("mine_or_template_probability", 0.0))
    damage = int(config["enemy_aro"]["damage"])
    arm = int(profile.get("arm", 0))
    if _has_trait(profile, "Nanoscreen"):
        arm += 3
    save_fail = fail_probability(arm + damage)
    wound_stop = _single_exposure_stop_probability(
        save_fail,
        _effective_stop_capacity(profile, config),
    )
    return _clamp_probability(probability * wound_stop)


def _arrival_quality(profile: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    scoring = config["scoring"]
    quality = float(scoring["arrival_quality_in_cover"])
    if _has_trait(profile, "Camouflage") or _has_trait(profile, "Hidden Deployment"):
        quality *= float(scoring["arrival_quality_marker_state"])
    if _has_trait(profile, "Impersonation") or _has_killer_hacking_device(profile):
        quality *= float(scoring["arrival_quality_impersonation_state"])
    if _has_trait(profile, "Dogged"):
        quality *= float(config["resilience"]["dogged_arrival_quality_multiplier"])
    if _has_trait(profile, "Nanoscreen"):
        quality *= 1.05
    return quality


def _aro_probability_per_order(
    profile: Mapping[str, Any],
    travel_distance: float,
    config: Mapping[str, Any],
) -> float:
    aro = config["aro"]
    value = (
        float(aro["base_aro_probability_per_order"])
        + (float(aro["extra_aro_probability_per_8_inches_travel"]) * (travel_distance / 8.0))
        + (
            float(aro["extra_aro_probability_per_silhouette_above_2"])
            * max(0.0, float(profile.get("silhouette", 2)) - 2.0)
        )
    )
    return _clamp_probability(
        max(
            float(aro["min_aro_probability_per_order"]),
            min(float(aro["max_aro_probability_per_order"]), value),
        )
    )


def _objective_success_for_attempts(success_value: int, attempts: int) -> float:
    single = _clamp_probability(max(0.05, min(0.95, success_value / 20.0)))
    return 1.0 - ((1.0 - single) ** max(1, attempts))


def _expected_attempts_until_success(success_value: int, attempts: int) -> float:
    single = _clamp_probability(max(0.05, min(0.95, success_value / 20.0)))
    expected = 0.0
    fail = 1.0
    for attempt in range(1, attempts + 1):
        success_probability = fail * single
        expected += attempt * success_probability
        fail *= 1.0 - single
    expected += attempts * fail
    return expected


def _fireteam_special_dice(profile: Mapping[str, Any], config: Mapping[str, Any], *, applies_to: str) -> int:
    if not _to_bool(profile.get("has_fireteam")):
        return 0
    fireteam = config["fireteam"]
    if applies_to == "dodge" and not _to_bool(fireteam["apply_to_dodge"]):
        return 0
    if applies_to == "bs" and not _to_bool(fireteam["apply_to_bs_attack_if_existing_weapon_sim_supports_it"]):
        return 0
    return max(0, int(fireteam["has_fireteam_sd_bonus"]))


def _effective_stop_capacity(profile: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    wounds = float(int(profile.get("wounds", 1)) + int(profile.get("structure", 0)))
    if _has_trait(profile, "No Wound Incapacitation") or _has_trait(profile, "NWI"):
        wounds += float(config["resilience"]["nwi_extra_wounds"])
    if _has_trait(profile, "Dogged") and _to_bool(config["resilience"]["dogged_counts_as_temporary_success"]):
        wounds += float(config["resilience"].get("dogged_extra_wounds", 0.5))
    return max(1.0, wounds)


def _interpolated_thresholds(capacity: float) -> tuple[tuple[int, float], ...]:
    bounded = max(1.0, float(capacity))
    lower = max(1, math.floor(bounded))
    upper = max(1, math.ceil(bounded))
    if lower == upper:
        return ((lower, 1.0),)
    upper_weight = bounded - lower
    return ((lower, 1.0 - upper_weight), (upper, upper_weight))


def _stop_probability_for_wound_distribution(
    wound_distribution: Mapping[int, float],
    capacity: float,
) -> float:
    stop_probability = 0.0
    for threshold, threshold_weight in _interpolated_thresholds(capacity):
        threshold_stop = sum(
            probability
            for wounds, probability in wound_distribution.items()
            if wounds >= threshold
        )
        stop_probability += threshold_stop * threshold_weight
    return _clamp_probability(stop_probability)


def _single_exposure_stop_probability(save_fail: float, capacity: float) -> float:
    stop_probability = 0.0
    for threshold, threshold_weight in _interpolated_thresholds(capacity):
        threshold_stop = save_fail if threshold <= 1 else save_fail * 0.35
        stop_probability += threshold_stop * threshold_weight
    return _clamp_probability(stop_probability)


def _effective_stop_threshold(profile: Mapping[str, Any], config: Mapping[str, Any]) -> int:
    return max(1, math.ceil(_effective_stop_capacity(profile, config)))


def _fighter_profile(
    profile: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    cover_save_mod: int,
) -> FighterProfile:
    return FighterProfile(
        name="Specialist",
        arm=int(profile.get("arm", 0)),
        bts=int(profile.get("bts", 0)),
        ph=int(profile.get("ph", 10)),
        wounds=_effective_stop_threshold(profile, config),
        is_structure=int(profile.get("structure", 0)) > 0,
        cover_save_mod=cover_save_mod,
    )


def _primary_weapon(profile: Mapping[str, Any]) -> Mapping[str, Any]:
    weapons = profile.get("weapons")
    if isinstance(weapons, Sequence) and not isinstance(weapons, str) and weapons:
        first = weapons[0]
        if isinstance(first, Mapping):
            return first
    return DEFAULT_SPECIALIST_WEIGHT_CONFIG["baseline_profile"]["weapons"][0]


def _weapon_range_response_mod(range_band: str, config: Mapping[str, Any]) -> int:
    band = str(range_band or "medium").casefold()
    spec = config["weapon_range_bands"].get(band) or config["weapon_range_bands"]["medium"]
    return int(spec.get("response_mod", spec.get("default_mod", 0)))


def _dodge_movement_bonus(profile: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    for text in _trait_texts(profile):
        if "dodge" not in text:
            continue
        numbers = _numbers_in_text(text)
        if numbers:
            return float(max(numbers))
    return float(config["aro_response"]["dodge_success_movement_bonus_default"])


def _dodge_roll_mod(profile: Mapping[str, Any]) -> int:
    modifier = 0
    for text in _trait_texts(profile):
        if "dodge" in text or "bangbomb" in text:
            numbers = _numbers_in_text(text)
            if numbers:
                modifier = max(modifier, max(numbers))
    return modifier


def _mimetism_mod(profile: Mapping[str, Any]) -> int:
    for text in _trait_texts(profile):
        if "mimetism" not in text:
            continue
        match = re.search(r"-\s*(\d+)", text)
        return -int(match.group(1)) if match else -3
    if _has_trait(profile, "Camouflage"):
        return -3
    return 0


def _is_hackable(profile: Mapping[str, Any]) -> bool:
    unit_type = str(profile.get("type") or "").strip().upper()
    return (
        _to_bool(profile.get("is_hackable"))
        or unit_type in {"HI", "TAG", "REM", "VH"}
        or _has_trait(profile, "Hackable")
        or _has_killer_hacking_device(profile)
    )


def _has_stealth(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_stealth")) or _has_trait(profile, "Stealth")


def _has_killer_hacking_device(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_killer_hacking_device")) or _has_trait(profile, "Killer Hacking Device") or _has_trait(
        profile,
        "KHD",
    )


def _has_zero_pain(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_zero_pain")) or _has_trait(profile, "Zero Pain")


def _has_firewall(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_firewall")) or _has_trait(profile, "Firewall") or _has_trait(profile, "TinBot")


def _has_forward_deployment(profile: Mapping[str, Any], inches: int) -> bool:
    for text in _trait_texts(profile):
        if "fd" in text and str(inches) in text:
            return True
        if "forward deployment" in text and str(inches) in text:
            return True
    return False


def _has_trait(profile: Mapping[str, Any], name: str) -> bool:
    wanted = _normalized_text(name)
    return any(wanted in text for text in _trait_texts(profile))


def _trait_texts(profile: Mapping[str, Any]) -> tuple[str, ...]:
    values: list[str] = []
    for key in ("skills", "equipment"):
        raw = profile.get(key, [])
        if isinstance(raw, str):
            values.append(raw)
        else:
            values.extend(str(value) for value in raw or [])
    for key in ("skill_names_json", "equipment_names_json", "weapon_names_json"):
        values.extend(_json_names(profile, key))
    return tuple(_normalized_text(value) for value in values)


def _normalized_profile(
    profile: Mapping[str, Any] | None,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    merged = copy.deepcopy(config["baseline_profile"])
    if profile:
        for key, value in profile.items():
            if key in {"skills", "equipment"}:
                existing = list(merged.get(key, []))
                if isinstance(value, str):
                    existing.append(value)
                else:
                    existing.extend(value or [])
                merged[key] = existing
            elif key == "weapons" and value:
                merged[key] = copy.deepcopy(value)
            elif key == "w":
                merged["wounds"] = value
            elif key == "s":
                merged["silhouette"] = value
            else:
                merged[key] = value
    if _has_killer_hacking_device(merged):
        merged["has_killer_hacking_device"] = True
        merged["is_hackable"] = True
    if _has_stealth(merged):
        merged["has_stealth"] = True
    if _has_zero_pain(merged):
        merged["has_zero_pain"] = True
    if _has_firewall(merged):
        merged["has_firewall"] = True
    return merged


def _serializable_profile(profile: Mapping[str, Any]) -> dict[str, Any]:
    return json.loads(compact_json(dict(profile)))


def _feature_component(feature: str) -> str:
    normalized = _normalized_text(feature)
    if any(term in normalized for term in ("deployment", "infiltration", "impersonation", "parachutist")):
        return "deployment"
    if any(term in normalized for term in ("climbing", "super jump", "dodge", "bangbomb")):
        return "movement"
    if any(term in normalized for term in ("hacking", "stealth", "firewall", "zero pain")):
        return "hacking"
    if any(
        term in normalized
        for term in (
            "nwi",
            "wound",
            "dogged",
            "regeneration",
            "nanoscreen",
            "camouflage",
            "holoprojector",
        )
    ):
        return "survivability"
    return "special_rules"


def _boolean_feature_component(key: str) -> str:
    if key == "peripheral_is_specialist":
        return "peripheral_specialist"
    if key in {"is_hackable", "has_stealth", "has_killer_hacking_device", "has_zero_pain", "has_firewall"}:
        return "hacking"
    if key == "has_fireteam":
        return "weapon_range"
    return "special_rules"


def _deep_merge(target: dict[str, Any], source: Mapping[str, Any]) -> None:
    for key, value in source.items():
        if isinstance(value, Mapping) and isinstance(target.get(key), dict):
            _deep_merge(target[key], value)
        else:
            target[key] = copy.deepcopy(value)


def _validate_config(config: Mapping[str, Any]) -> None:
    if not isinstance(config.get("baseline_profile"), Mapping):
        raise ValueError("specialist_weight_config.baseline_profile must be an object")
    scenarios = config.get("scenarios")
    if not isinstance(scenarios, Mapping) or not scenarios:
        raise ValueError("specialist_weight_config.scenarios must be a non-empty object")
    for section, key in (
        ("board", "objective_position_inches"),
        ("movement", "safe_route_distance_multiplier_base"),
        ("aro", "base_aro_probability_per_order"),
        ("objective", "attempts_budget"),
        ("scoring", "order_penalty_per_order"),
    ):
        if section not in config or key not in config[section]:
            raise ValueError(f"specialist_weight_config.{section}.{key} is required")


def _json_names(row: Mapping[str, Any], column: str) -> list[str]:
    raw = row.get(column)
    if raw is None:
        return []
    try:
        loaded = json.loads(str(raw))
    except json.JSONDecodeError:
        return []
    if isinstance(loaded, list):
        return [str(value) for value in loaded]
    return []


def _normalized_text(value: Any) -> str:
    text = str(value or "").replace("\xa0", " ").casefold()
    text = text.replace('"', " in ")
    text = re.sub(r"[\[\]()+,/_-]+", " ", text)
    return " ".join(text.split())


def _numbers_in_text(text: str) -> list[int]:
    return [int(value) for value in re.findall(r"\d+", text)]


def _to_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return False
    if isinstance(value, int | float):
        return bool(value)
    return str(value).strip().casefold() in {"1", "true", "yes", "y"}


def _clamp_probability(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _combine_probabilities(*probabilities: float) -> float:
    remaining = 1.0
    for probability in probabilities:
        remaining *= 1.0 - _clamp_probability(probability)
    return _clamp_probability(1.0 - remaining)
