"""Heuristic hacking value and risk scoring for Infinity N5."""

from __future__ import annotations

import copy
import json
import math
import re
from collections import Counter
from collections.abc import Mapping
from functools import cache
from itertools import combinations_with_replacement
from pathlib import Path
from typing import Any

from .firefight import RollResult, classify_d20, resolve_face_to_face
from .normalize import compact_json

HACKING_WEIGHT_CONFIG_FILENAME = "hacking_weight_config.json"

SCENARIOS = (
    "hacking_vs_tag",
    "hacking_vs_non_hackable_spotlight",
    "hacking_vs_hackable_best_oblivion_or_carbonite",
    "hacking_through_repeater",
    "hacking_vs_killer_hacker_aro",
    "killer_hacking_vs_hacker",
    "hacker_with_normal_programs_and_trinity",
)

STATE_KEYS = (
    "targeted",
    "immobilized_b",
    "isolated",
    "wounds_inflicted",
    "target_dead_or_unconscious",
    "attacker_wounded",
    "attacker_dead_or_unconscious",
    "attacker_stopped",
)


def default_hacking_weight_config_path() -> Path:
    return Path(__file__).resolve().parents[2] / HACKING_WEIGHT_CONFIG_FILENAME


def load_hacking_weight_config(
    config: Mapping[str, Any] | str | Path | None = None,
) -> dict[str, Any]:
    path = default_hacking_weight_config_path()
    if not path.exists():
        raise FileNotFoundError(f"missing default hacking weight config: {path}")
    with path.open("r", encoding="utf-8") as handle:
        loaded = json.load(handle)
    if not isinstance(loaded, Mapping):
        raise ValueError("hacking_weight_config must be a JSON object")
    resolved = copy.deepcopy(dict(loaded))
    if config is None:
        pass
    elif isinstance(config, str | Path):
        with Path(config).open("r", encoding="utf-8") as handle:
            override = json.load(handle)
        if not isinstance(override, Mapping):
            raise ValueError("hacking_weight_config override must be a JSON object")
        _deep_merge(resolved, override)
    else:
        _deep_merge(resolved, config)
    _validate_config(resolved)
    return resolved


def hacking_weight(
    attacker: Mapping[str, Any] | None,
    target: Mapping[str, Any] | None,
    config: Mapping[str, Any] | str | Path | None = None,
    *,
    scenario: str | None = None,
    return_details: bool = False,
    rng_seed: int | None = None,
) -> dict[str, Any]:
    resolved_config = load_hacking_weight_config(config)
    return hacking_weight_with_config(
        attacker,
        target,
        resolved_config,
        scenario=scenario,
        return_details=return_details,
        rng_seed=rng_seed,
    )


def hacking_weight_with_config(
    attacker: Mapping[str, Any] | None,
    target: Mapping[str, Any] | None,
    resolved_config: Mapping[str, Any],
    *,
    scenario: str | None = None,
    return_details: bool = False,
    rng_seed: int | None = None,
) -> dict[str, Any]:
    scenario_name = scenario or "hacking_vs_hackable_best_oblivion_or_carbonite"
    evaluated = _evaluate_hacking(
        attacker,
        target,
        resolved_config,
        scenario=scenario_name,
        rng_seed=rng_seed,
    )
    baseline = _evaluate_hacking(
        None,
        None,
        resolved_config,
        scenario=scenario_name,
        rng_seed=rng_seed,
    )
    raw_score = float(evaluated["raw_hacking_score"])
    baseline_score = max(1e-9, float(baseline["raw_hacking_score"]))
    normalized_score = raw_score / baseline_score
    score = (
        normalized_score
        if _to_bool(resolved_config["scoring"].get("normalize_against_baseline", True))
        else raw_score
    )
    result = {
        "hacking_score": score,
        "raw_hacking_score": raw_score,
        "baseline_raw_hacking_score": baseline["raw_hacking_score"],
        "relative_to_baseline": normalized_score,
        "best_program": evaluated["best_program"],
        "best_response": evaluated["best_response"],
        "program_scores": evaluated["program_scores"],
        "state_probabilities": evaluated["state_probabilities"],
        "expected_orders": evaluated["expected_orders"],
        "order_efficiency": evaluated["order_efficiency"],
        "scenario_results": {scenario_name: evaluated["scenario_result"]},
        "component_scores": evaluated["component_scores"],
        "explanation": evaluated["explanation"],
    }
    if return_details:
        result["details"] = evaluated["details"]
    return result


def generate_hacking_feature_weights(
    config: Mapping[str, Any] | str | Path | None = None,
    *,
    rng_seed: int | None = None,
) -> list[dict[str, Any]]:
    resolved_config = load_hacking_weight_config(config)
    rows: list[dict[str, Any]] = []
    for feature in _feature_test_specs(resolved_config):
        scenario = str(feature["scenario"])
        baseline = hacking_weight(None, None, resolved_config, scenario=scenario, rng_seed=rng_seed)
        attacker_override = feature.get("attacker") if isinstance(feature.get("attacker"), Mapping) else None
        target_override = feature.get("target") if isinstance(feature.get("target"), Mapping) else None
        modified = hacking_weight(
            attacker_override,
            target_override,
            resolved_config,
            scenario=scenario,
            rng_seed=rng_seed,
        )
        baseline_score = float(baseline["raw_hacking_score"])
        modified_score = float(modified["raw_hacking_score"])
        rows.append(
            {
                "feature": feature["feature"],
                "scenario": scenario,
                "baseline_score": baseline_score,
                "modified_score": modified_score,
                "absolute_delta": modified_score - baseline_score,
                "relative_multiplier": 0.0 if baseline_score <= 0 else modified_score / baseline_score,
                "main_effect": feature["main_effect"],
                "best_program": modified["best_program"],
                "best_response": modified["best_response"],
            }
        )
    return rows


def hacking_aro_probability(
    attacker: Mapping[str, Any] | None,
    target: Mapping[str, Any] | None,
    context: Mapping[str, Any] | str | None,
    config: Mapping[str, Any] | str | Path | None = None,
) -> float:
    resolved_config = load_hacking_weight_config(config)
    scenario_context = _context_from_input(context, resolved_config)
    attacker_profile = _normalized_profile(
        attacker,
        resolved_config,
        baseline_key=str(scenario_context.get("attacker_profile", "baseline_hacker")),
    )
    target_profile = _normalized_profile(
        target,
        resolved_config,
        baseline_key=str(scenario_context.get("target_profile", "baseline_hackable_target")),
    )
    return _hacking_aro_probability(attacker_profile, target_profile, scenario_context, resolved_config)


def _evaluate_hacking(
    attacker: Mapping[str, Any] | None,
    target: Mapping[str, Any] | None,
    config: Mapping[str, Any],
    *,
    scenario: str,
    rng_seed: int | None,
) -> dict[str, Any]:
    if rng_seed is not None:
        int(rng_seed)
    context = _scenario_context(scenario, config)
    attacker_profile = _scenario_profile(
        attacker,
        context,
        config,
        profile_key="attacker_profile",
        override_key="attacker_overrides",
    )
    target_profile = _scenario_profile(
        target,
        context,
        config,
        profile_key="target_profile",
        override_key="target_overrides",
    )
    program_scores: dict[str, dict[str, Any]] = {}
    for program_name in _available_attack_programs(attacker_profile, config):
        program = config["programs"].get(program_name)
        if not isinstance(program, Mapping) or program.get("category") == "defense":
            continue
        if not _program_valid_for_target(program_name, program, target_profile):
            continue
        program_scores[program_name] = _evaluate_program(
            program_name,
            program,
            attacker_profile,
            target_profile,
            context,
            config,
        )

    if not program_scores:
        empty_states = {key: 0.0 for key in STATE_KEYS}
        return {
            "raw_hacking_score": 0.0,
            "best_program": None,
            "best_response": None,
            "program_scores": {},
            "state_probabilities": empty_states,
            "expected_orders": float(context.get("order_cost", 1.0)),
            "order_efficiency": _order_efficiency(float(context.get("order_cost", 1.0)), config),
            "scenario_result": {"score": 0.0, "valid_program_count": 0},
            "component_scores": _component_scores(empty_states, {}, attacker_profile, context, config),
            "explanation": ["No valid hacking program for the target under this scenario."],
            "details": {
                "attacker": _serializable_profile(attacker_profile),
                "target": _serializable_profile(target_profile),
                "context": dict(context),
            },
        }

    best_program, best_record = max(
        program_scores.items(),
        key=lambda item: (float(item[1]["program_ev"]), float(item[1]["offensive_value"])),
    )
    state_probabilities = {
        key: float(best_record["state_probabilities"].get(key, 0.0))
        for key in STATE_KEYS
    }
    raw_score = max(0.0, float(best_record["program_ev"]))
    explanation = [
        f"Selected {best_program} because it has the highest configured EV.",
        f"Best response was {best_record['best_response']}.",
    ]
    if best_record.get("enemy_aro_program"):
        explanation.append(
            f"Enemy ARO risk included {best_record['enemy_aro_program']} at "
            f"{best_record['enemy_aro_probability']:.2f} probability."
        )
    return {
        "raw_hacking_score": raw_score,
        "best_program": best_program,
        "best_response": best_record["best_response"],
        "program_scores": program_scores,
        "state_probabilities": state_probabilities,
        "expected_orders": best_record["expected_orders"],
        "order_efficiency": best_record["order_efficiency"],
        "scenario_result": {
            "score": raw_score,
            "best_program": best_program,
            "best_response": best_record["best_response"],
            "remote_attack_value": best_record.get("remote_attack_value", 0.0),
            "enemy_khd_aro_risk": best_record.get("enemy_khd_aro_risk", 0.0),
            "net_repeater_hacking_value": best_record.get("net_repeater_hacking_value", raw_score),
            "valid_program_count": len(program_scores),
        },
        "component_scores": _component_scores(state_probabilities, best_record, attacker_profile, context, config),
        "explanation": explanation,
        "details": {
            "attacker": _serializable_profile(attacker_profile),
            "target": _serializable_profile(target_profile),
            "context": dict(context),
        },
    }


def _evaluate_program(
    program_name: str,
    program: Mapping[str, Any],
    attacker: Mapping[str, Any],
    target: Mapping[str, Any],
    context: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, Any]:
    response_records = []
    for response_name in _valid_response_options(program, target, config):
        response_records.append(
            _program_exchange(
                program_name,
                program,
                attacker,
                target,
                response_name,
                context,
                config,
            )
        )
    if not response_records:
        response_records.append(
            _program_exchange(
                program_name,
                program,
                attacker,
                target,
                "Reset",
                context,
                config,
            )
        )
    return min(response_records, key=lambda row: float(row["program_ev"]))


def _program_exchange(
    program_name: str,
    program: Mapping[str, Any],
    attacker: Mapping[str, Any],
    target: Mapping[str, Any],
    response_name: str,
    context: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, Any]:
    response = config["programs"][response_name]
    target_firewall = _defensive_mods(target, config)
    response_mods = _response_mods(response_name, response, target, config)
    active_target = _target_number(
        int(attacker.get(str(program.get("attack_attribute", "wip")), attacker.get("wip", 13)))
        + int(program.get("attack_wip_mod", 0))
        + int(attacker.get("hacking_attack_mod", 0))
        + int(_program_specific_mod(attacker, program_name, "attack_wip_mod"))
        + int(target_firewall["opponent_wip_mod"])
        + int(response_mods["opponent_wip_mod"])
        + int(target.get("ecm_hacking_mod", 0)),
        config,
    )
    active_burst = max(
        1,
        int(program.get("burst", 1))
        + int(attacker.get("hacking_burst_bonus", 0))
        + int(_program_specific_mod(attacker, program_name, "burst_bonus")),
    )
    reactive_target = _target_number(
        int(target.get("wip", 12))
        + int(response.get("wip_mod", response.get("attack_wip_mod", 0)))
        + int(target.get("hacking_defense_mod", 0))
        + int(_program_specific_mod(target, response_name, "attack_wip_mod")),
        config,
    )
    reactive_burst = max(
        1,
        int(response.get("burst", 1)) + int(_program_specific_mod(target, response_name, "burst_bonus")),
    )
    if response_name == "Trinity":
        attacker_firewall = _defensive_mods(attacker, config)
        reactive_target = _target_number(
            reactive_target
            + int(target.get("hacking_attack_mod", 0))
            + int(attacker_firewall["opponent_wip_mod"])
            + int(attacker.get("ecm_hacking_mod", 0)),
            config,
        )
        reactive_burst = max(1, reactive_burst + int(target.get("hacking_burst_bonus", 0)))

    ftf = _ftf_distribution(active_target, active_burst, reactive_target, reactive_burst)
    base_states = _state_probabilities_from_distribution(
        ftf,
        program_name,
        program,
        attacker,
        target,
        target_firewall["own_bts_bonus"] + response_mods["own_bts_bonus"],
        config,
        side="active",
    )
    response_risk = (
        _state_probabilities_from_distribution(
            ftf,
            response_name,
            response,
            target,
            attacker,
            _defensive_mods(attacker, config)["own_bts_bonus"],
            config,
            side="reactive",
            attacker_risk=True,
        )
        if response_name == "Trinity"
        else {key: 0.0 for key in STATE_KEYS}
    )
    state_probabilities = _merge_state_probabilities(base_states, response_risk)

    extra_risk = _enemy_killer_hacker_risk(attacker, target, context, config)
    if extra_risk["probability"] > 0:
        state_probabilities = _merge_state_probabilities(
            state_probabilities,
            _scale_state_probabilities(extra_risk["state_probabilities"], extra_risk["probability"]),
        )

    expected_orders = _expected_orders(context, config)
    offensive_value = _offensive_value(state_probabilities, target, config)
    self_risk = _self_risk_value(state_probabilities, config)
    order_penalty = float(config["scoring"]["order_penalty"]) * expected_orders
    program_ev = offensive_value - self_risk - order_penalty
    order_efficiency = _order_efficiency(expected_orders, config)
    remote_attack_value = offensive_value if _to_bool(context.get("through_repeater")) else 0.0
    enemy_khd_aro_risk = _self_risk_value(
        _scale_state_probabilities(extra_risk["state_probabilities"], extra_risk["probability"]),
        config,
    )
    return {
        "program": program_name,
        "program_ev": program_ev,
        "offensive_value": offensive_value,
        "self_risk_value": self_risk,
        "order_penalty": order_penalty,
        "best_response": response_name,
        "active_target_number": active_target,
        "active_burst": active_burst,
        "reactive_target_number": reactive_target,
        "reactive_burst": reactive_burst,
        "state_probabilities": state_probabilities,
        "expected_orders": expected_orders,
        "order_efficiency": order_efficiency,
        "enemy_aro_program": extra_risk["program"],
        "enemy_aro_probability": extra_risk["probability"],
        "probability_attacker_wounded": state_probabilities["attacker_wounded"],
        "probability_attacker_dead_or_unconscious": state_probabilities["attacker_dead_or_unconscious"],
        "net_hacking_ev_after_aro": program_ev,
        "remote_attack_value": remote_attack_value,
        "enemy_khd_aro_risk": enemy_khd_aro_risk,
        "net_repeater_hacking_value": program_ev if _to_bool(context.get("through_repeater")) else 0.0,
        "ftf": ftf["summary"],
    }


def _enemy_killer_hacker_risk(
    attacker: Mapping[str, Any],
    target: Mapping[str, Any],
    context: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, Any]:
    if not _to_bool(context.get("enemy_killer_hacker_present")):
        return {"program": None, "probability": 0.0, "state_probabilities": {key: 0.0 for key in STATE_KEYS}}
    probability = _hacking_aro_probability(attacker, target, context, config)
    if probability <= 0:
        return {"program": None, "probability": 0.0, "state_probabilities": {key: 0.0 for key in STATE_KEYS}}
    enemy = _normalized_profile(None, config, baseline_key="baseline_enemy_killer_hacker")
    response_name = _best_incoming_trinity_response(attacker, config)
    response = config["programs"][response_name]
    enemy_firewall_target_mod = _defensive_mods(attacker, config)["opponent_wip_mod"]
    response_mods = _response_mods(response_name, response, attacker, config)
    active_target = _target_number(
        int(enemy.get("wip", 13))
        + int(config["programs"]["Trinity"].get("attack_wip_mod", 0))
        + int(enemy.get("hacking_attack_mod", 0))
        + int(enemy_firewall_target_mod)
        + int(response_mods["opponent_wip_mod"])
        + int(attacker.get("ecm_hacking_mod", 0)),
        config,
    )
    active_burst = max(
        1,
        int(config["programs"]["Trinity"].get("burst", 3)) + int(enemy.get("hacking_burst_bonus", 0)),
    )
    reactive_target = _target_number(
        int(attacker.get("wip", 13))
        + int(response.get("wip_mod", response.get("attack_wip_mod", 0)))
        + int(attacker.get("hacking_defense_mod", 0)),
        config,
    )
    reactive_burst = max(1, int(response.get("burst", 1)))
    ftf = _ftf_distribution(active_target, active_burst, reactive_target, reactive_burst)
    states = _state_probabilities_from_distribution(
        ftf,
        "Trinity",
        config["programs"]["Trinity"],
        enemy,
        attacker,
        _defensive_mods(attacker, config)["own_bts_bonus"] + response_mods["own_bts_bonus"],
        config,
        side="active",
        attacker_risk=True,
    )
    return {
        "program": "Trinity",
        "probability": probability,
        "state_probabilities": states,
        "response": response_name,
    }


def _best_incoming_trinity_response(profile: Mapping[str, Any], config: Mapping[str, Any]) -> str:
    if _has_zero_pain(profile):
        return "Zero Pain"
    if "Trinity" in _available_attack_programs(profile, config):
        return "Trinity"
    return "Reset"


def _valid_response_options(
    program: Mapping[str, Any],
    target: Mapping[str, Any],
    config: Mapping[str, Any],
) -> list[str]:
    options: list[str] = []
    for option in program.get("defense_options", ["Reset"]) or ["Reset"]:
        name = str(option)
        if name == "Zero Pain" and not _has_zero_pain(target):
            continue
        if name == "Trinity" and "Trinity" not in _available_attack_programs(target, config):
            continue
        if name in config["programs"]:
            options.append(name)
    return options or ["Reset"]


def _state_probabilities_from_distribution(
    ftf: Mapping[str, Any],
    program_name: str,
    program: Mapping[str, Any],
    source: Mapping[str, Any],
    target: Mapping[str, Any],
    bts_bonus: float,
    config: Mapping[str, Any],
    *,
    side: str,
    attacker_risk: bool = False,
) -> dict[str, float]:
    states = {key: 0.0 for key in STATE_KEYS}
    if program_name not in config["programs"] or program.get("category") == "defense":
        return states
    hit_key = f"{side}_net_hits"
    effects = {_normalized_text(effect) for effect in program.get("effects", [])}
    saving_damage = program.get("saving_damage")
    p_failed_save = (
        _failed_save_probability(
            int(saving_damage)
            + int(source.get("hacking_saving_damage_bonus", 0))
            + int(_program_specific_mod(source, program_name, "saving_damage_bonus")),
            int(target.get("bts", 0)) + int(bts_bonus),
        )
        if saving_damage is not None and _to_bool(program.get("requires_save"))
        else 0.0
    )
    for outcome in ftf["outcomes"]:
        hits = int(outcome[hit_key])
        probability = float(outcome["probability"])
        if hits <= 0 or probability <= 0:
            continue
        if not _to_bool(program.get("requires_save")):
            p_effect = 1.0
            expected_failed = float(hits)
            p_dead = 0.0
        else:
            p_effect = 1.0 - ((1.0 - p_failed_save) ** hits)
            expected_failed = hits * p_failed_save
            p_dead = _probability_at_least_effective_failures(
                hits,
                p_failed_save,
                _effective_wounds(target, config),
            )
        if "targeted" in effects and not attacker_risk:
            states["targeted"] += probability * p_effect
        if "immobilized b" in effects and not attacker_risk and not _to_bool(target.get("immune_to_immobilized_b")):
            states["immobilized_b"] += probability * p_effect
        if "isolated" in effects and not attacker_risk and not _to_bool(target.get("immune_to_isolated")):
            states["isolated"] += probability * p_effect
        if _to_bool(program.get("causes_wounds")) or "wound" in effects:
            if attacker_risk:
                states["attacker_wounded"] += probability * (1.0 - ((1.0 - p_failed_save) ** hits))
                states["attacker_dead_or_unconscious"] += probability * p_dead
                states["attacker_stopped"] += probability * p_dead
            else:
                states["wounds_inflicted"] += probability * expected_failed
                states["target_dead_or_unconscious"] += probability * p_dead
    return {key: _clamp_probability(value) if key != "wounds_inflicted" else max(0.0, value) for key, value in states.items()}


def _offensive_value(states: Mapping[str, float], target: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    values = config["state_values"]
    immobilized_key = "immobilized_b_vs_tag" if _to_bool(target.get("is_tag")) else "immobilized_b"
    isolated_key = "isolated_vs_tag" if _to_bool(target.get("is_tag")) else "isolated"
    value = (
        float(states.get("targeted", 0.0)) * float(values["targeted"])
        + float(states.get("immobilized_b", 0.0)) * float(values[immobilized_key])
        + float(states.get("isolated", 0.0)) * float(values[isolated_key])
        + float(states.get("wounds_inflicted", 0.0)) * float(values["wound"])
        + float(states.get("target_dead_or_unconscious", 0.0)) * float(values["unconscious_or_dead"])
    )
    return min(float(config["scoring"]["target_state_cap"]), value)


def _self_risk_value(states: Mapping[str, float], config: Mapping[str, Any]) -> float:
    scoring = config["scoring"]
    return (
        float(states.get("attacker_wounded", 0.0)) * float(scoring["self_wound_penalty"])
        + float(states.get("attacker_dead_or_unconscious", 0.0)) * float(scoring["self_death_penalty"])
        + float(states.get("attacker_stopped", 0.0)) * float(scoring["self_stopped_penalty"])
    )


def _component_scores(
    states: Mapping[str, float],
    best_record: Mapping[str, Any],
    attacker: Mapping[str, Any],
    context: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, float]:
    firewall = _defensive_mods(attacker, config)
    program_mod = (
        max(0, int(attacker.get("hacking_attack_mod", 0))) / 6.0
        + max(0, int(attacker.get("hacking_burst_bonus", 0))) * 0.25
        + max(0, int(attacker.get("hacking_saving_damage_bonus", 0))) * 0.15
    )
    return {
        "offensive_state_value": _offensive_value(states, {}, config),
        "killer_hacking_value": (
            float(states.get("wounds_inflicted", 0.0)) * float(config["state_values"]["wound"])
            + float(states.get("target_dead_or_unconscious", 0.0))
        ),
        "defensive_risk": 1.0 - float(states.get("attacker_stopped", 0.0)),
        "firewall_value": min(1.0, (abs(float(firewall["opponent_wip_mod"])) + float(firewall["own_bts_bonus"])) / 12.0),
        "zero_pain_value": 1.0 if _has_zero_pain(attacker) else 0.0,
        "stealth_value": 1.0 - _hacking_aro_probability(attacker, {}, context, config) if _has_stealth(attacker) else 0.0,
        "ecm_value": min(1.0, abs(float(attacker.get("ecm_hacking_mod", 0))) / 6.0),
        "program_mod_value": min(1.0, program_mod + _program_specific_component(attacker)),
    }


def _program_specific_component(profile: Mapping[str, Any]) -> float:
    total = 0.0
    raw = profile.get("program_specific_mods", {})
    if isinstance(raw, Mapping):
        for mods in raw.values():
            if not isinstance(mods, Mapping):
                continue
            total += max(0, int(mods.get("attack_wip_mod", 0))) / 6.0
            total += max(0, int(mods.get("burst_bonus", 0))) * 0.25
            total += max(0, int(mods.get("saving_damage_bonus", 0))) * 0.15
    return min(1.0, total)


def _hacking_aro_probability(
    attacker: Mapping[str, Any],
    target: Mapping[str, Any],
    context: Mapping[str, Any],
    config: Mapping[str, Any],
) -> float:
    aro = config["hacking_aro_probability"]
    if not _to_bool(context.get("in_hacking_area")) and not _to_bool(context.get("through_repeater")):
        return 0.0
    if _to_bool(context.get("enemy_killer_hacker_present")):
        probability = float(aro["killer_hacker_aro_probability_if_enemy_present"])
    elif _to_bool(context.get("through_repeater")):
        probability = float(aro["through_repeater_enemy_hacker_probability"])
    else:
        probability = float(aro["base_when_in_hacking_area"])
    combat_instinct_cancels = _to_bool(aro.get("combat_instinct_cancels_stealth", True)) and (
        _has_combat_instinct(target) or _to_bool(context.get("enemy_has_combat_instinct"))
    )
    if _has_stealth(attacker) and not combat_instinct_cancels:
        probability *= float(aro["stealth_multiplier"])
    return _clamp_probability(probability)


def _ftf_distribution(
    active_target: int,
    active_burst: int,
    reactive_target: int,
    reactive_burst: int,
) -> dict[str, Any]:
    outcomes: list[dict[str, float | int]] = []
    active_win = 0.0
    reactive_win = 0.0
    tie = 0.0
    active_hit_ev = 0.0
    reactive_hit_ev = 0.0
    for active_rolls, active_probability in _roll_distribution(active_burst, active_target):
        for reactive_rolls, reactive_probability in _roll_distribution(reactive_burst, reactive_target):
            probability = active_probability * reactive_probability
            active_hits, reactive_hits = resolve_face_to_face(active_rolls, reactive_rolls)
            active_count = len(active_hits)
            reactive_count = len(reactive_hits)
            active_hit_ev += active_count * probability
            reactive_hit_ev += reactive_count * probability
            if active_count and not reactive_count:
                active_win += probability
            elif reactive_count and not active_count:
                reactive_win += probability
            else:
                tie += probability
            outcomes.append(
                {
                    "probability": probability,
                    "active_net_hits": active_count,
                    "reactive_net_hits": reactive_count,
                }
            )
    return {
        "outcomes": outcomes,
        "summary": {
            "active_win_probability": active_win,
            "reactive_win_probability": reactive_win,
            "tie_or_cancel_probability": tie,
            "active_expected_net_hits": active_hit_ev,
            "reactive_expected_net_hits": reactive_hit_ev,
        },
    }


@cache
def _roll_distribution(
    dice_count: int,
    success_value: int,
) -> tuple[tuple[tuple[RollResult, ...], float], ...]:
    if dice_count < 0:
        raise ValueError("dice_count cannot be negative")
    if dice_count == 0:
        return (((), 1.0),)
    counts: Counter[tuple[RollResult, ...]] = Counter()
    total = 20**dice_count
    total_permutations = math.factorial(dice_count)
    for dice in combinations_with_replacement(range(1, 21), dice_count):
        die_counts = Counter(dice)
        permutations = total_permutations
        for count in die_counts.values():
            permutations //= math.factorial(count)
        rolls = tuple(sorted((classify_d20(die, success_value) for die in dice), key=_roll_sort_key))
        counts[rolls] += permutations
    return tuple((rolls, count / total) for rolls, count in counts.items())


def _roll_sort_key(result: RollResult) -> tuple[int, int, int]:
    return (result.value, int(result.success), int(result.critical))


def _target_number(value: int, config: Mapping[str, Any]) -> int:
    simulation = config["simulation"]
    return max(int(simulation["min_target_number"]), min(int(simulation["max_target_number"]), int(value)))


def _failed_save_probability(saving_damage: int, effective_bts: int) -> float:
    return _clamp_probability(max(0.05, min(0.95, (saving_damage - effective_bts - 1) / 20.0)))


def _probability_at_least_failures(hits: int, fail_probability: float, threshold: int) -> float:
    if hits <= 0:
        return 0.0
    threshold = max(1, int(threshold))
    total = 0.0
    for failures in range(threshold, hits + 1):
        total += (
            math.comb(hits, failures)
            * (fail_probability**failures)
            * ((1.0 - fail_probability) ** (hits - failures))
        )
    return _clamp_probability(total)


def _probability_at_least_effective_failures(
    hits: int,
    fail_probability: float,
    threshold: float,
) -> float:
    bounded = max(1.0, float(threshold))
    lower = max(1, math.floor(bounded))
    upper = max(1, math.ceil(bounded))
    if lower == upper:
        return _probability_at_least_failures(hits, fail_probability, lower)
    upper_weight = bounded - lower
    lower_probability = _probability_at_least_failures(hits, fail_probability, lower)
    upper_probability = _probability_at_least_failures(hits, fail_probability, upper)
    return _clamp_probability(
        (lower_probability * (1.0 - upper_weight))
        + (upper_probability * upper_weight)
    )


def _has_dogged(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("dogged")) or "dogged" in " ".join(_profile_texts(profile))


def _effective_wounds(profile: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    wounds = float(max(1, max(int(profile.get("wounds", 1)), int(profile.get("structure", 0)))))
    if _has_nwi(profile):
        wounds += float(config["resilience"]["nwi_extra_wounds"])
    if _has_dogged(profile):
        wounds += float(config["resilience"].get("dogged_extra_wounds", 0.5))
    return wounds


def _expected_orders(context: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    orders = float(context.get("order_cost", 1.0))
    if _to_bool(context.get("through_repeater")) and _to_bool(config["repeater"]["enabled"]):
        orders += float(config["repeater"]["through_repeater_order_cost"])
    return orders


def _order_efficiency(expected_orders: float, config: Mapping[str, Any]) -> float:
    return 1.0 / (1.0 + (float(config["scoring"]["order_penalty"]) * expected_orders))


def _defensive_mods(profile: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, int]:
    firewall_keys: list[str] = []
    raw = profile.get("tinbot_firewall")
    if raw:
        firewall_keys.append(_firewall_key(raw))
    if _to_bool(profile.get("fairy_dust_firewall")):
        firewall_keys.append("fairy_dust_firewall_3")
    if _to_bool(profile.get("has_firewall")) and not firewall_keys:
        firewall_keys.append("tinbot_firewall_3")
    mods = [
        config["firewalls"].get(key)
        for key in firewall_keys
        if key in config["firewalls"]
    ]
    mods = [mod for mod in mods if isinstance(mod, Mapping)]
    if not mods:
        return {"opponent_wip_mod": 0, "own_bts_bonus": 0}
    if config["firewalls"].get("stacking_rule") == "additive":
        return {
            "opponent_wip_mod": sum(int(mod.get("opponent_wip_mod", 0)) for mod in mods),
            "own_bts_bonus": sum(int(mod.get("own_bts_bonus", 0)) for mod in mods),
        }
    best = max(mods, key=lambda mod: abs(int(mod.get("opponent_wip_mod", 0))) + int(mod.get("own_bts_bonus", 0)))
    return {
        "opponent_wip_mod": int(best.get("opponent_wip_mod", 0)),
        "own_bts_bonus": int(best.get("own_bts_bonus", 0)),
    }


def _response_mods(
    response_name: str,
    response: Mapping[str, Any],
    defender: Mapping[str, Any],
    config: Mapping[str, Any],
) -> dict[str, int]:
    mods = {
        "opponent_wip_mod": int(response.get("opponent_wip_mod", 0)),
        "own_bts_bonus": int(response.get("own_bts_bonus", 0)),
    }
    if response_name == "Zero Pain" and not _has_zero_pain(defender):
        return {"opponent_wip_mod": 0, "own_bts_bonus": 0}
    return mods


def _program_specific_mod(profile: Mapping[str, Any], program_name: str, key: str) -> int:
    raw = profile.get("program_specific_mods", {})
    if not isinstance(raw, Mapping):
        return 0
    program_mods = raw.get(program_name) or raw.get(program_name.casefold())
    if not isinstance(program_mods, Mapping):
        return 0
    return int(program_mods.get(key, 0))


def _available_attack_programs(profile: Mapping[str, Any], config: Mapping[str, Any]) -> tuple[str, ...]:
    raw_programs = profile.get("programs")
    if raw_programs is None:
        raw_programs = ["Trinity"] if _to_bool(profile.get("is_killer_hacker")) else ["Spotlight", "Carbonite", "Oblivion"]
    if isinstance(raw_programs, str):
        candidates = [raw_programs]
    else:
        candidates = [str(program) for program in raw_programs or []]
    if _to_bool(profile.get("is_killer_hacker")) and "Trinity" not in candidates:
        candidates.append("Trinity")
    valid = []
    known = {_normalized_text(name): name for name, program in config["programs"].items() if program.get("category") != "defense"}
    for candidate in candidates:
        canonical = known.get(_normalized_text(candidate))
        if canonical and canonical not in valid:
            valid.append(canonical)
    return tuple(valid)


def _program_valid_for_target(
    program_name: str,
    program: Mapping[str, Any],
    target: Mapping[str, Any],
) -> bool:
    if program_name == "Trinity" and not _to_bool(target.get("is_hacker")):
        return False
    target_types = _target_type_keys(target)
    valid_types = {_normalized_text(value) for value in program.get("valid_target_types", [])}
    return bool(target_types & valid_types)


def _target_type_keys(profile: Mapping[str, Any]) -> set[str]:
    keys = set()
    if _to_bool(profile.get("is_tag")):
        keys.add("tag")
    if _to_bool(profile.get("is_hacker")):
        keys.add("hacker")
    if _to_bool(profile.get("is_hackable")):
        keys.add("hackable")
    else:
        keys.add("non hackable")
    return keys


def _scenario_profile(
    override: Mapping[str, Any] | None,
    context: Mapping[str, Any],
    config: Mapping[str, Any],
    *,
    profile_key: str,
    override_key: str,
) -> dict[str, Any]:
    profile = _normalized_profile(None, config, baseline_key=str(context[profile_key]))
    scenario_override = context.get(override_key)
    if isinstance(scenario_override, Mapping):
        profile = _merge_profile(profile, scenario_override)
    if override:
        profile = _merge_profile(profile, override)
    return _apply_profile_aliases(profile)


def _normalized_profile(
    profile: Mapping[str, Any] | None,
    config: Mapping[str, Any],
    *,
    baseline_key: str,
) -> dict[str, Any]:
    base = copy.deepcopy(config["baseline_profiles"][baseline_key])
    if profile:
        base = _merge_profile(base, profile)
    return _apply_profile_aliases(base)


def _merge_profile(base: Mapping[str, Any], override: Mapping[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(dict(base))
    for key, value in override.items():
        if key in {"skills", "equipment"}:
            existing = list(merged.get(key, []))
            if isinstance(value, str):
                existing.append(value)
            else:
                existing.extend(value or [])
            merged[key] = existing
        elif isinstance(value, Mapping) and isinstance(merged.get(key), Mapping):
            nested = copy.deepcopy(dict(merged[key]))
            _deep_merge(nested, value)
            merged[key] = nested
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _apply_profile_aliases(profile: Mapping[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(dict(profile))
    texts = _profile_texts(result)
    joined = " ".join(texts)
    if "killer hacking device" in joined or re.search(r"\bkhd\b", joined):
        result["is_hacker"] = True
        result["is_killer_hacker"] = True
        result["is_hackable"] = True
        _add_program(result, "Trinity")
    if re.search(r"(?<!killer )(?<!evo )\bhacking device\b", joined) or "hacking device plus" in joined:
        result["is_hacker"] = True
        result["is_hackable"] = True
        for program in ("Spotlight", "Carbonite", "Oblivion"):
            _add_program(result, program)
    if "zero pain" in joined:
        result["has_zero_pain"] = True
    if "stealth" in joined:
        result["has_stealth"] = True
    if "combat instinct" in joined:
        result["has_combat_instinct"] = True
    if "no wound incapacitation" in joined or re.search(r"\bnwi\b", joined):
        result["no_wound_incapacitation"] = True
    if "immune imm b" in joined or "immune to immobilized b" in joined:
        result["immune_to_immobilized_b"] = True
    if "immune isolated" in joined or "immune to isolated" in joined:
        result["immune_to_isolated"] = True
    if "fairy dust" in joined:
        result["fairy_dust_firewall"] = True
    if firewall := _firewall_from_text(joined):
        result["tinbot_firewall"] = firewall
    if ecm := _ecm_from_text(joined):
        result["ecm_hacking_mod"] = ecm
    return result


def _profile_texts(profile: Mapping[str, Any]) -> list[str]:
    values: list[str] = []
    for key in ("skills", "equipment"):
        raw = profile.get(key, [])
        if isinstance(raw, str):
            values.append(raw)
        else:
            values.extend(str(item) for item in raw or [])
    for key in ("skill_names_json", "equipment_names_json"):
        values.extend(_json_names(profile, key))
    return [_normalized_text(value) for value in values]


def _add_program(profile: dict[str, Any], program: str) -> None:
    programs = list(profile.get("programs", []) or [])
    if program not in programs:
        programs.append(program)
    profile["programs"] = programs


def _firewall_from_text(text: str) -> str | None:
    if "firewall" not in text and "tinbot" not in text:
        return None
    if re.search(r"(?:-|minus\s*)6\b", text) or " 6" in text:
        return "tinbot_firewall_6"
    if re.search(r"(?:-|minus\s*)3\b", text) or " 3" in text:
        return "tinbot_firewall_3"
    return None


def _ecm_from_text(text: str) -> int | None:
    if "ecm" not in text:
        return None
    match = re.search(r"-\s*(\d+)", text)
    if match:
        return -int(match.group(1))
    return -3


def _firewall_key(value: Any) -> str:
    text = _normalized_text(value)
    if "6" in text:
        return "tinbot_firewall_6"
    if "fairy" in text:
        return "fairy_dust_firewall_3"
    return "tinbot_firewall_3"


def _has_zero_pain(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_zero_pain")) or "zero pain" in " ".join(_profile_texts(profile))


def _has_stealth(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_stealth")) or "stealth" in " ".join(_profile_texts(profile))


def _has_combat_instinct(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("has_combat_instinct")) or "combat instinct" in " ".join(_profile_texts(profile))


def _has_nwi(profile: Mapping[str, Any]) -> bool:
    return _to_bool(profile.get("no_wound_incapacitation")) or "no wound incapacitation" in " ".join(_profile_texts(profile))


def _scenario_context(scenario: str, config: Mapping[str, Any]) -> dict[str, Any]:
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown hacking scenario: {scenario}")
    context = copy.deepcopy(config["scenario_defaults"][scenario])
    context["scenario"] = scenario
    return context


def _context_from_input(context: Mapping[str, Any] | str | None, config: Mapping[str, Any]) -> dict[str, Any]:
    if context is None:
        return _scenario_context("hacking_vs_hackable_best_oblivion_or_carbonite", config)
    if isinstance(context, str):
        return _scenario_context(context, config)
    scenario_name = str(context.get("scenario", "hacking_vs_hackable_best_oblivion_or_carbonite"))
    resolved = _scenario_context(scenario_name, config)
    _deep_merge(resolved, context)
    return resolved


def _merge_state_probabilities(left: Mapping[str, float], right: Mapping[str, float]) -> dict[str, float]:
    merged = {key: float(left.get(key, 0.0)) for key in STATE_KEYS}
    for key in STATE_KEYS:
        value = float(right.get(key, 0.0))
        if key == "wounds_inflicted":
            merged[key] += value
        else:
            merged[key] = _combine_probabilities(merged[key], value)
    return merged


def _scale_state_probabilities(states: Mapping[str, float], scale: float) -> dict[str, float]:
    return {
        key: max(0.0, float(states.get(key, 0.0)) * float(scale))
        for key in STATE_KEYS
    }


def _feature_test_specs(config: Mapping[str, Any]) -> list[dict[str, Any]]:
    tests = config["feature_tests"]
    specs: list[dict[str, Any]] = []
    for value in tests.get("wip_values", []):
        specs.append(
            _feature(
                "WIP " + str(value),
                "hacking_vs_hackable_best_oblivion_or_carbonite",
                {"wip": value},
                {},
                "offensive_state_value",
            )
        )
    for value in tests.get("bts_values", []):
        specs.append(
            _feature(
                "BTS " + str(value),
                "hacking_vs_killer_hacker_aro",
                {"bts": value},
                {},
                "defensive_risk_reduction",
            )
        )
    for value in tests.get("wounds_values", []):
        specs.append(
            _feature(
                "Wounds " + str(value),
                "hacking_vs_killer_hacker_aro",
                {"wounds": value},
                {},
                "defensive_risk_reduction",
            )
        )
    for item in tests.get("defensive_equipment", []):
        specs.append(
            _feature(
                str(item),
                "hacking_vs_killer_hacker_aro",
                _profile_for_feature(str(item)),
                {},
                "defensive_risk_reduction",
            )
        )
    for item in tests.get("offensive_modifiers", []):
        specs.append(
            _feature(
                str(item),
                "hacking_vs_hackable_best_oblivion_or_carbonite",
                _profile_for_feature(str(item)),
                {},
                "program_mod_value",
            )
        )
    for item in tests.get("skills", []):
        feature_profile = _profile_for_feature(str(item))
        target = feature_profile if "Immune:" in str(item) else {}
        attacker = {} if target else feature_profile
        scenario = "hacking_vs_tag" if target else "hacking_vs_killer_hacker_aro"
        specs.append(_feature(str(item), scenario, attacker, target, "special_rule"))
    for item in tests.get("program_access", []):
        specs.append(
            _feature(
                str(item),
                "hacking_vs_hackable_best_oblivion_or_carbonite",
                _profile_for_feature(str(item)),
                {},
                "program_access",
            )
        )
    return specs


def _feature(
    label: str,
    scenario: str,
    attacker: Mapping[str, Any],
    target: Mapping[str, Any],
    effect: str,
) -> dict[str, Any]:
    return {
        "feature": label,
        "scenario": scenario,
        "attacker": dict(attacker),
        "target": dict(target),
        "main_effect": effect,
    }


def _profile_for_feature(feature: str) -> dict[str, Any]:
    normalized = _normalized_text(feature)
    if normalized.startswith("zero pain"):
        return {"has_zero_pain": True}
    if "tinbot" in normalized and "6" in normalized:
        return {"tinbot_firewall": "tinbot_firewall_6"}
    if "tinbot" in normalized or "firewall" in normalized:
        return {"tinbot_firewall": "tinbot_firewall_3"}
    if "fairy dust" in normalized:
        return {"fairy_dust_firewall": True}
    if "ecm" in normalized and "6" in normalized:
        return {"ecm_hacking_mod": -6}
    if "ecm" in normalized:
        return {"ecm_hacking_mod": -3}
    if "attack" in normalized and "6" in normalized:
        return {"hacking_attack_mod": 6}
    if "attack" in normalized and "3" in normalized:
        return {"hacking_attack_mod": 3}
    if "+1b" in normalized or "1b" in normalized:
        program = _program_from_feature(normalized)
        return {"program_specific_mods": {program: {"burst_bonus": 1}}} if program else {"hacking_burst_bonus": 1}
    if "+1sd" in normalized or "1sd" in normalized:
        program = _program_from_feature(normalized)
        return {"program_specific_mods": {program: {"saving_damage_bonus": 1}}} if program else {"hacking_saving_damage_bonus": 1}
    if "mod" in normalized and "3" in normalized:
        program = _program_from_feature(normalized)
        if program:
            return {"program_specific_mods": {program: {"attack_wip_mod": 3}}}
    if "stealth" in normalized:
        return {"has_stealth": True, "skills": ["Stealth"]}
    if "combat instinct" in normalized:
        return {"has_combat_instinct": True, "skills": ["Combat Instinct"]}
    if "nwi" in normalized or "no wound incapacitation" in normalized:
        return {"no_wound_incapacitation": True, "skills": ["No Wound Incapacitation"]}
    if "dogged" in normalized:
        return {"dogged": True, "skills": ["Dogged"]}
    if "imm b" in normalized:
        return {"immune_to_immobilized_b": True}
    if "isolated" in normalized and "immune" in normalized:
        return {"immune_to_isolated": True}
    if "spotlight only" in normalized:
        return {"programs": ["Spotlight"]}
    if "carbonite only" in normalized:
        return {"programs": ["Carbonite"]}
    if "oblivion only" in normalized:
        return {"programs": ["Oblivion"]}
    if "trinity only" in normalized:
        return {"is_killer_hacker": True, "programs": ["Trinity"]}
    if "carbonite oblivion" in normalized:
        return {"programs": ["Carbonite", "Oblivion"]}
    if "normal hacking suite trinity" in normalized:
        return {"is_killer_hacker": True, "programs": ["Spotlight", "Carbonite", "Oblivion", "Trinity"]}
    if "zero pain access" in normalized:
        return {"has_zero_pain": True}
    return {}


def _program_from_feature(normalized: str) -> str | None:
    for program in ("Carbonite", "Oblivion", "Trinity", "Spotlight"):
        if program.casefold() in normalized:
            return program
    return None


def _validate_config(config: Mapping[str, Any]) -> None:
    for key in ("simulation", "baseline_profiles", "scenario_defaults", "programs", "state_values", "scoring"):
        if key not in config or not isinstance(config[key], Mapping):
            raise ValueError(f"hacking_weight_config.{key} must be an object")
    for scenario in SCENARIOS:
        if scenario not in config["scenario_defaults"]:
            raise ValueError(f"hacking_weight_config.scenario_defaults.{scenario} is required")
    for program in ("Spotlight", "Carbonite", "Oblivion", "Trinity", "Reset", "Zero Pain"):
        if program not in config["programs"]:
            raise ValueError(f"hacking_weight_config.programs.{program} is required")


def _deep_merge(target: dict[str, Any], source: Mapping[str, Any]) -> None:
    for key, value in source.items():
        if isinstance(value, Mapping) and isinstance(target.get(key), dict):
            _deep_merge(target[key], value)
        else:
            target[key] = copy.deepcopy(value)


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


def _serializable_profile(profile: Mapping[str, Any]) -> dict[str, Any]:
    return json.loads(compact_json(dict(profile)))


def _normalized_text(value: Any) -> str:
    text = str(value or "").replace("\xa0", " ").casefold()
    text = re.sub(r"[\[\]()+,/_:-]+", " ", text)
    return " ".join(text.split())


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
