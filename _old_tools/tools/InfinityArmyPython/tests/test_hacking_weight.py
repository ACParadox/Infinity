from __future__ import annotations

import pytest

from infinity_army_tools_python.hacking_weight import (
    generate_hacking_feature_weights,
    hacking_aro_probability,
    hacking_weight,
    load_hacking_weight_config,
)


def config(overrides: dict | None = None) -> dict:
    return load_hacking_weight_config(overrides or {})


def raw(
    attacker: dict | None = None,
    target: dict | None = None,
    *,
    scenario: str | None = None,
    cfg: dict | None = None,
) -> float:
    return float(
        hacking_weight(
            attacker,
            target,
            cfg or config(),
            scenario=scenario or "hacking_vs_hackable_best_oblivion_or_carbonite",
            return_details=True,
        )["raw_hacking_score"]
    )


def result(
    attacker: dict | None = None,
    target: dict | None = None,
    *,
    scenario: str | None = None,
    cfg: dict | None = None,
) -> dict:
    return hacking_weight(
        attacker,
        target,
        cfg or config(),
        scenario=scenario or "hacking_vs_hackable_best_oblivion_or_carbonite",
        return_details=True,
    )


def test_baseline_hacker_vs_hackable_target_returns_nonzero_score() -> None:
    output = result()

    assert output["raw_hacking_score"] > 0
    assert output["best_program"] in {"Carbonite", "Oblivion", "Spotlight"}
    assert output["expected_orders"] > 0
    assert set(output["component_scores"]) == {
        "offensive_state_value",
        "killer_hacking_value",
        "defensive_risk",
        "firewall_value",
        "zero_pain_value",
        "stealth_value",
        "ecm_value",
        "program_mod_value",
    }


def test_higher_wip_improves_offensive_hacking_score() -> None:
    assert raw({"wip": 15}) > raw({"wip": 10})


def test_higher_bts_reduces_incoming_hacking_risk() -> None:
    low = result({"bts": 0}, scenario="hacking_vs_killer_hacker_aro")
    high = result({"bts": 9}, scenario="hacking_vs_killer_hacker_aro")

    assert high["state_probabilities"]["attacker_dead_or_unconscious"] < low["state_probabilities"][
        "attacker_dead_or_unconscious"
    ]


def test_tinbot_firewall_6_protects_better_than_firewall_3() -> None:
    fw3 = result({"tinbot_firewall": "tinbot_firewall_3"}, scenario="hacking_vs_killer_hacker_aro")
    fw6 = result({"tinbot_firewall": "tinbot_firewall_6"}, scenario="hacking_vs_killer_hacker_aro")

    assert fw6["state_probabilities"]["attacker_wounded"] < fw3["state_probabilities"]["attacker_wounded"]
    assert fw6["component_scores"]["firewall_value"] > fw3["component_scores"]["firewall_value"]


def test_zero_pain_reduces_risk_versus_killer_hacking_aro() -> None:
    baseline = result({}, scenario="hacking_vs_killer_hacker_aro")
    zero_pain = result({"has_zero_pain": True}, scenario="hacking_vs_killer_hacker_aro")

    assert zero_pain["state_probabilities"]["attacker_wounded"] < baseline["state_probabilities"]["attacker_wounded"]
    assert zero_pain["component_scores"]["zero_pain_value"] == pytest.approx(1.0)


def test_carbonite_is_preferred_when_immobilized_has_higher_ev() -> None:
    cfg = config({"state_values": {"immobilized_b": 1.2, "isolated": 0.1}})

    assert result(cfg=cfg)["best_program"] == "Carbonite"


def test_oblivion_is_preferred_when_isolated_has_higher_ev() -> None:
    cfg = config({"state_values": {"immobilized_b": 0.1, "isolated": 1.2}})

    assert result(cfg=cfg)["best_program"] == "Oblivion"


def test_immune_to_immobilized_removes_carbonite_state_value() -> None:
    cfg = config({"state_values": {"immobilized_b": 1.2, "isolated": 0.1}})
    normal = result(cfg=cfg)
    immune = result(target={"immune_to_immobilized_b": True}, cfg=cfg)

    assert normal["program_scores"]["Carbonite"]["offensive_value"] > 0
    assert immune["program_scores"]["Carbonite"]["offensive_value"] == pytest.approx(0.0)
    assert immune["best_program"] != "Carbonite"


def test_immune_to_isolated_removes_oblivion_state_value() -> None:
    cfg = config({"state_values": {"immobilized_b": 0.1, "isolated": 1.2}})
    normal = result(cfg=cfg)
    immune = result(target={"immune_to_isolated": True}, cfg=cfg)

    assert normal["program_scores"]["Oblivion"]["offensive_value"] > 0
    assert immune["program_scores"]["Oblivion"]["offensive_value"] == pytest.approx(0.0)
    assert immune["best_program"] != "Oblivion"


def test_spotlight_is_valid_against_non_hackable_targets() -> None:
    output = result(scenario="hacking_vs_non_hackable_spotlight")

    assert output["best_program"] == "Spotlight"
    assert output["program_scores"]["Spotlight"]["state_probabilities"]["targeted"] > 0


def test_carbonite_and_oblivion_are_not_valid_against_non_hackable_targets() -> None:
    output = result(scenario="hacking_vs_non_hackable_spotlight")

    assert "Carbonite" not in output["program_scores"]
    assert "Oblivion" not in output["program_scores"]


def test_trinity_is_valid_only_against_hackers() -> None:
    non_hacker = result(
        {"is_killer_hacker": True, "programs": ["Trinity"]},
        {"is_hacker": False, "is_hackable": True},
    )
    hacker = result(
        {"is_killer_hacker": True, "programs": ["Trinity"]},
        {"is_hacker": True, "is_hackable": True},
    )

    assert non_hacker["program_scores"] == {}
    assert "Trinity" in hacker["program_scores"]


def test_killer_hacker_vs_hacker_chooses_trinity_by_default() -> None:
    output = result(scenario="killer_hacking_vs_hacker")

    assert output["best_program"] == "Trinity"
    assert output["state_probabilities"]["wounds_inflicted"] > 0


def test_hacker_with_normal_programs_and_trinity_evaluates_all_valid_programs() -> None:
    output = result(scenario="hacker_with_normal_programs_and_trinity")

    assert {"Spotlight", "Carbonite", "Oblivion", "Trinity"} <= set(output["program_scores"])


def test_stealth_reduces_hacking_aro_probability() -> None:
    baseline = hacking_aro_probability({}, {}, "hacking_vs_killer_hacker_aro")
    stealth = hacking_aro_probability({"skills": ["Stealth"]}, {}, "hacking_vs_killer_hacker_aro")

    assert stealth < baseline


def test_combat_instinct_cancels_stealth_reduction() -> None:
    baseline = hacking_aro_probability({}, {}, "hacking_vs_killer_hacker_aro")
    cancelled = hacking_aro_probability(
        {"skills": ["Stealth"]},
        {"skills": ["Combat Instinct"]},
        "hacking_vs_killer_hacker_aro",
    )

    assert cancelled == pytest.approx(baseline)


def test_nwi_improves_survival_against_killer_hacking_damage() -> None:
    baseline = result({}, scenario="hacking_vs_killer_hacker_aro")
    nwi = result({"skills": ["No Wound Incapacitation"]}, scenario="hacking_vs_killer_hacker_aro")

    assert nwi["state_probabilities"]["attacker_dead_or_unconscious"] < baseline["state_probabilities"][
        "attacker_dead_or_unconscious"
    ]


def test_dogged_counts_as_half_wound_against_killer_hacking_damage() -> None:
    baseline = result({}, scenario="hacking_vs_killer_hacker_aro")
    dogged = result({"skills": ["Dogged"]}, scenario="hacking_vs_killer_hacker_aro")
    nwi = result({"skills": ["No Wound Incapacitation"]}, scenario="hacking_vs_killer_hacker_aro")
    disabled = result(
        {"skills": ["Dogged"]},
        scenario="hacking_vs_killer_hacker_aro",
        cfg=config({"resilience": {"dogged_extra_wounds": 0.0}}),
    )
    full = result(
        {"skills": ["Dogged"]},
        scenario="hacking_vs_killer_hacker_aro",
        cfg=config({"resilience": {"dogged_extra_wounds": 1.0}}),
    )

    baseline_dead = baseline["state_probabilities"]["attacker_dead_or_unconscious"]
    dogged_dead = dogged["state_probabilities"]["attacker_dead_or_unconscious"]
    nwi_dead = nwi["state_probabilities"]["attacker_dead_or_unconscious"]

    assert dogged_dead < baseline_dead
    assert dogged_dead > nwi_dead
    assert disabled["state_probabilities"]["attacker_dead_or_unconscious"] == pytest.approx(
        baseline_dead
    )
    assert full["state_probabilities"]["attacker_dead_or_unconscious"] == pytest.approx(nwi_dead)


def test_repeater_context_allows_remote_hacking_and_introduces_khd_aro_risk() -> None:
    output = result(scenario="hacking_through_repeater")
    scenario = output["scenario_results"]["hacking_through_repeater"]

    assert scenario["remote_attack_value"] > 0
    assert scenario["enemy_khd_aro_risk"] > 0
    assert output["expected_orders"] > result(scenario="hacking_vs_tag")["expected_orders"]


def test_fixed_rng_seed_keeps_monte_carlo_mode_deterministic() -> None:
    cfg = config({"simulation": {"mode": "monte_carlo", "trials": 250, "rng_seed": 99}})

    first = hacking_weight({"skills": ["Stealth"]}, None, cfg, scenario="hacking_vs_killer_hacker_aro", rng_seed=99)
    second = hacking_weight({"skills": ["Stealth"]}, None, cfg, scenario="hacking_vs_killer_hacker_aro", rng_seed=99)

    assert first["raw_hacking_score"] == pytest.approx(second["raw_hacking_score"])
    assert first["state_probabilities"] == second["state_probabilities"]


def test_program_specific_mod_burst_and_saving_damage_affect_ev() -> None:
    base = result({"programs": ["Carbonite"]})["program_scores"]["Carbonite"]["program_ev"]
    mod = result({"programs": ["Carbonite"], "program_specific_mods": {"Carbonite": {"attack_wip_mod": 3}}})[
        "program_scores"
    ]["Carbonite"]["program_ev"]
    burst = result({"programs": ["Carbonite"], "program_specific_mods": {"Carbonite": {"burst_bonus": 1}}})[
        "program_scores"
    ]["Carbonite"]["program_ev"]
    damage = result({"programs": ["Carbonite"], "program_specific_mods": {"Carbonite": {"saving_damage_bonus": 1}}})[
        "program_scores"
    ]["Carbonite"]["program_ev"]

    assert mod > base
    assert burst > base
    assert damage > base


def test_generate_hacking_feature_weights_returns_marginal_rows() -> None:
    rows = generate_hacking_feature_weights(config())
    by_feature = {row["feature"]: row for row in rows}

    assert by_feature["WIP 16"]["modified_score"] > by_feature["WIP 16"]["baseline_score"]
    assert by_feature["TinBot Firewall -6"]["main_effect"] == "defensive_risk_reduction"
    assert by_feature["Dogged"]["main_effect"] == "special_rule"
