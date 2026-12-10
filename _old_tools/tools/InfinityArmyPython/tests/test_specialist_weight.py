from __future__ import annotations

import pytest

from infinity_army_tools_python.specialist_weight import (
    generate_specialist_feature_weights,
    load_specialist_weight_config,
    specialist_weight,
)


def deterministic_config(overrides: dict | None = None) -> dict:
    config = load_specialist_weight_config({"simulation": {"mode": "deterministic"}})
    if overrides:
        config = load_specialist_weight_config({**config, **overrides})
    return config


def score(profile: dict | None = None, *, config: dict | None = None) -> dict:
    return specialist_weight(profile or {}, config or deterministic_config(), return_details=True)


def raw(profile: dict | None = None, *, config: dict | None = None) -> float:
    return float(score(profile, config=config)["raw_specialist_score"])


def test_baseline_specialist_returns_stable_nonzero_score() -> None:
    result = score({})

    assert result["specialist_score"] == pytest.approx(1.0)
    assert result["raw_specialist_score"] > 0
    assert result["objective_success_probability"] > 0
    assert result["reach_objective_probability"] > 0
    assert set(result["component_scores"]) == {
        "deployment",
        "movement",
        "survivability",
        "wip",
        "weapon_range",
        "hacking",
        "peripheral_specialist",
        "special_rules",
    }
    assert {"light_midfield", "contested_midfield", "hot_midfield"} <= set(result["scenario_results"])


def test_wip_13_scores_higher_than_wip_10() -> None:
    assert raw({"wip": 13}) > raw({"wip": 10})


def test_infiltration_scores_higher_than_normal_deployment() -> None:
    infiltrator = score({"skills": ["Infiltration"]})
    baseline = score({})

    assert infiltrator["raw_specialist_score"] > baseline["raw_specialist_score"]
    assert infiltrator["expected_orders"] < baseline["expected_orders"]


def test_forward_deployment_8_scores_higher_than_forward_deployment_4() -> None:
    fd4 = score({"skills": ["Forward Deployment [4in]"]})
    fd8 = score({"skills": ["Forward Deployment [8in]"]})

    assert fd8["raw_specialist_score"] > fd4["raw_specialist_score"]
    assert fd8["details"]["deployment"]["starting_position_inches"] > fd4["details"]["deployment"]["starting_position_inches"]


def test_camouflage_improves_access_and_survival() -> None:
    baseline = score({})
    camo = score({"skills": ["Camouflage"]})

    assert camo["reach_objective_probability"] > baseline["reach_objective_probability"]
    assert camo["death_or_stopped_probability"] < baseline["death_or_stopped_probability"]


def test_holoprojector_reduces_first_attack_stop_risk() -> None:
    baseline = score({})
    holoprojector = score({"skills": ["Holoprojector"]})
    holoecho = score({"skills": ["Holoecho"]})

    baseline_midfield = baseline["scenario_results"]["contested_midfield"]
    holo_midfield = holoprojector["scenario_results"]["contested_midfield"]
    assert holo_midfield["holoprojector_wrong_target_probability"] == pytest.approx(1 / 6)
    assert baseline_midfield["holoprojector_wrong_target_probability"] == pytest.approx(0.0)
    assert holo_midfield["first_exposure_stop_probability"] < holo_midfield["per_exposure_stop_probability"]
    assert baseline_midfield["first_exposure_stop_probability"] == pytest.approx(
        baseline_midfield["per_exposure_stop_probability"]
    )
    assert holoprojector["reach_objective_probability"] > baseline["reach_objective_probability"]
    assert holoprojector["death_or_stopped_probability"] < baseline["death_or_stopped_probability"]
    assert holoecho["reach_objective_probability"] == pytest.approx(holoprojector["reach_objective_probability"])

    disabled = score(
        {"skills": ["Holoprojector"]},
        config=deterministic_config({"aro": {"holoprojector_wrong_target_probability": 0.0}}),
    )
    assert disabled["reach_objective_probability"] == pytest.approx(baseline["reach_objective_probability"])


def test_larger_silhouette_modestly_increases_aro_risk() -> None:
    s2 = score({"silhouette": 2})
    s5 = score({"silhouette": 5})

    assert s5["details"]["movement"]["aro_probability_per_order"] > s2["details"]["movement"]["aro_probability_per_order"]
    assert s5["death_or_stopped_probability"] > s2["death_or_stopped_probability"]


def test_nwi_improves_survival() -> None:
    baseline = score({})
    nwi = score({"skills": ["No Wound Incapacitation"]})

    assert nwi["reach_objective_probability"] > baseline["reach_objective_probability"]
    assert nwi["death_or_stopped_probability"] < baseline["death_or_stopped_probability"]


def test_dogged_can_improve_completion_but_has_arrival_quality_penalty() -> None:
    baseline = score({})
    dogged = score({"skills": ["Dogged"]})
    nwi = score({"skills": ["No Wound Incapacitation"]})

    assert dogged["overall_objective_success_probability"] > baseline["overall_objective_success_probability"]
    assert dogged["overall_objective_success_probability"] < nwi["overall_objective_success_probability"]
    assert dogged["death_or_stopped_probability"] < baseline["death_or_stopped_probability"]
    assert dogged["death_or_stopped_probability"] > nwi["death_or_stopped_probability"]
    assert dogged["scenario_results"]["contested_midfield"]["arrival_quality"] < nwi["scenario_results"]["contested_midfield"][
        "arrival_quality"
    ]


def test_dogged_extra_wound_fraction_is_configurable() -> None:
    baseline = score({})
    disabled = score(
        {"skills": ["Dogged"]},
        config=deterministic_config({"resilience": {"dogged_extra_wounds": 0.0}}),
    )
    full = score(
        {"skills": ["Dogged"]},
        config=deterministic_config({"resilience": {"dogged_extra_wounds": 1.0}}),
    )

    assert disabled["reach_objective_probability"] == pytest.approx(
        baseline["reach_objective_probability"]
    )
    assert full["reach_objective_probability"] > score({"skills": ["Dogged"]})[
        "reach_objective_probability"
    ]


def test_hidden_deployment_costs_order_but_reduces_aro_probability() -> None:
    infiltrator = score({"skills": ["Infiltration"]})
    hidden = score({"skills": ["Hidden Deployment"]})

    assert hidden["details"]["deployment"]["extra_order_cost"] == pytest.approx(1.0)
    assert hidden["details"]["deployment"]["starting_position_inches"] == pytest.approx(
        infiltrator["details"]["deployment"]["starting_position_inches"]
    )
    assert hidden["details"]["movement"]["aro_probability_per_order"] < infiltrator["details"]["movement"][
        "aro_probability_per_order"
    ]


def test_parachutist_uses_forward_deployment_8_position_but_costs_order() -> None:
    parachutist = score({"skills": ["Parachutist"]})

    assert parachutist["details"]["deployment"]["starting_position_inches"] == pytest.approx(20)
    assert parachutist["details"]["deployment"]["extra_order_cost"] == pytest.approx(1.0)


def test_hackable_non_stealth_target_suffers_hacking_aro() -> None:
    baseline = score({})
    hackable = score({"is_hackable": True})

    assert hackable["scenario_results"]["contested_midfield"]["hacking_stop_probability"] > 0
    assert hackable["death_or_stopped_probability"] > baseline["death_or_stopped_probability"]


def test_stealth_reduces_hacking_aro_impact() -> None:
    hackable = score({"is_hackable": True})
    stealth = score({"is_hackable": True, "skills": ["Stealth"]})

    assert stealth["scenario_results"]["contested_midfield"]["hacking_stop_probability"] < hackable["scenario_results"][
        "contested_midfield"
    ]["hacking_stop_probability"]
    assert stealth["death_or_stopped_probability"] < hackable["death_or_stopped_probability"]


def test_killer_hacking_device_uses_impersonation_2_behavior_when_configured() -> None:
    hackable = score({"is_hackable": True})
    khd = score({"has_killer_hacking_device": True})

    assert "killer_hacking_device_impersonation_2" in khd["details"]["deployment"]["matched_rules"]
    assert khd["details"]["deployment"]["extra_order_cost"] == pytest.approx(1.0)
    assert khd["details"]["movement"]["aro_probability_per_order"] < hackable["details"]["movement"][
        "aro_probability_per_order"
    ]


def test_peripheral_specialist_improves_objective_success_without_doubling_score() -> None:
    baseline = score({})
    peripheral = score({"peripheral_is_specialist": True})

    assert peripheral["objective_success_probability"] > baseline["objective_success_probability"]
    assert peripheral["raw_specialist_score"] > baseline["raw_specialist_score"]
    assert peripheral["raw_specialist_score"] < baseline["raw_specialist_score"] * 2


def test_short_medium_and_long_weapons_produce_different_aro_response_values() -> None:
    short = score({"weapons": [{"name": "short", "range_band": "short", "damage": 13, "burst_active": 3}]})
    medium = score({"weapons": [{"name": "medium", "range_band": "medium", "damage": 13, "burst_active": 3}]})
    long = score({"weapons": [{"name": "long", "range_band": "long", "damage": 13, "burst_active": 3}]})

    response_modes = {
        short["details"]["aro_response"]["range_mod"],
        medium["details"]["aro_response"]["range_mod"],
        long["details"]["aro_response"]["range_mod"],
    }
    assert len(response_modes) > 1
    assert medium["raw_specialist_score"] != short["raw_specialist_score"]


def test_dodge_and_bangbomb_modifiers_improve_dodge_response() -> None:
    baseline = score({})
    dodge = score({"skills": ["Dodge +3"]})
    bangbomb = score({"equipment": ["Bangbomb [+4]"]})

    assert dodge["details"]["aro_response"]["dodge"]["dodge_success_value"] == 13
    assert bangbomb["details"]["aro_response"]["dodge"]["dodge_success_value"] == 14
    assert (
        dodge["details"]["aro_response"]["dodge"]["dodge_success_probability"]
        > baseline["details"]["aro_response"]["dodge"]["dodge_success_probability"]
    )
    assert bangbomb["details"]["aro_response"]["dodge"]["progress_inches"] > baseline["details"]["aro_response"][
        "dodge"
    ]["progress_inches"]


def test_high_burst_response_is_bounded_by_roll_combination_budget() -> None:
    config = load_specialist_weight_config(
        {"simulation": {"mode": "deterministic", "max_roll_combinations": 20**5}}
    )

    result = score(
        {
            "has_fireteam": True,
            "weapons": [
                {
                    "name": "high burst weapon",
                    "range_band": "long",
                    "damage": 15,
                    "burst_active": 5,
                }
            ],
        },
        config=config,
    )

    assert result["raw_specialist_score"] > 0
    assert result["details"]["aro_response"]["mode"] in {"bs_attack", "dodge"}


def test_monte_carlo_mode_is_deterministic_with_fixed_seed() -> None:
    config = load_specialist_weight_config({"simulation": {"mode": "monte_carlo", "trials": 250, "rng_seed": 99}})

    first = specialist_weight({"skills": ["Camouflage"]}, config, rng_seed=99)
    second = specialist_weight({"skills": ["Camouflage"]}, config, rng_seed=99)

    assert first["raw_specialist_score"] == pytest.approx(second["raw_specialist_score"])
    assert first["reach_objective_probability"] == pytest.approx(second["reach_objective_probability"])


def test_generate_specialist_feature_weights_returns_marginal_rows() -> None:
    rows = generate_specialist_feature_weights(deterministic_config())
    by_feature = {row["feature"]: row for row in rows}

    assert by_feature["WIP 13"]["absolute_delta"] > 0
    assert by_feature["Camouflage"]["component"] == "survivability"
    assert by_feature["Holoprojector"]["component"] == "survivability"
    assert by_feature["Holoprojector"]["absolute_delta"] > 0
    assert by_feature["Infiltration"]["relative_multiplier"] > 1
