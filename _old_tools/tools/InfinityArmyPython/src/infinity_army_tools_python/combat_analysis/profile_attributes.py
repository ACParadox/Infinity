"""Profile attribute and skill weight simulation and workbook generation."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..firefight import (
    FirefightResult,
    SideInput,
    WeaponProfile,
)
from ..normalize import compact_json
from ..parquet_io import (
    _excel_temp_path,
    _format_excel_worksheet,
    _replace_generated_output,
    _rounded_parquet_dataframe,
)
from ..weapon_analysis import (
    _to_int,
    attack_attribute_for_weapon,
    is_hacking_program,
    profile_from_row,
    weapon_profiles_from_metadata,
    weapon_with_bonus_ammo,
)
from .core import (
    _clamp_probability,
    _combatant_from_stat_block,
    _evaluate_scenario_result,
    _is_hackable_combatant,
    _json_names,
    _mean_number,
    _metadata_weapon_by_name,
    _normalized_traits,
    _overall_range_contexts,
    _range_contexts,
    _range_weight_for_context,
    _resolve_weapon_scoring_weights,
    _row_text,
    _scenario_side_variants,
    _shooting_outcome,
    _target_weight_for_weapon,
    _to_float,
    _weapon_category_matches_for,
)
from .models import (
    COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS,
    DEFAULT_COMBAT_RULES,
    DEFAULT_PARTIAL_COVER_PROBABILITY,
    DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES,
    DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE,
    DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES,
    DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES,
    DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS,
    DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS,
    DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS,
    DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX,
    DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES,
    DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING,
    DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES,
    DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
    PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS,
    PROFILE_ATTRIBUTE_IMMUNITY_LABELS,
    PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME,
    PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME,
    PROFILE_ATTRIBUTE_WEIGHTS_FILENAME,
    Combatant,
    ProfileAttributeWeightArchetype,
    ProfileAttributeWeightFeature,
    ProfileAttributeWeightOutcome,
    ProfileAttributeWeightOutputSummary,
    StatBlockSpec,
    WeaponCategory,
)


def default_profile_attribute_weight_config_path() -> Path:
    return Path(__file__).resolve().parents[2] / PROFILE_ATTRIBUTE_WEIGHT_CONFIG_FILENAME


def _default_profile_attribute_weight_config() -> dict[str, Any]:
    return {
        "baseline_profile": dict(DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE),
        "combat_orders": DEFAULT_PROFILE_ATTRIBUTE_COMBAT_ORDERS,
        "normalization_max": DEFAULT_PROFILE_ATTRIBUTE_NORMALIZATION_MAX,
        "exact_combination_budget": DEFAULT_UNIT_WEAPON_BAND_EXACT_COMBINATION_BUDGET,
        "score_component_weights": dict(DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS),
        "feature_score_multipliers": dict(DEFAULT_PROFILE_ATTRIBUTE_FEATURE_SCORE_MULTIPLIERS),
        "reconstitution_scoring": dict(DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING),
        "partial_cover_probability": DEFAULT_PARTIAL_COVER_PROBABILITY,
        "combat_rules": dict(DEFAULT_COMBAT_RULES),
    }


def load_profile_attribute_weight_config(path: Path | str | None = None) -> dict[str, Any]:
    config = _default_profile_attribute_weight_config()
    config_path = Path(path) if path is not None else default_profile_attribute_weight_config_path()
    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        if not isinstance(payload, Mapping):
            raise ValueError("profile_attribute_weight_config must be a JSON object")
        for key, value in payload.items():
            if isinstance(value, Mapping) and isinstance(config.get(key), Mapping):
                config[key] = {**dict(config[key]), **dict(value)}
            else:
                config[key] = value
    _validate_profile_attribute_weight_config(config)
    return config


def _validate_profile_attribute_weight_config(config: Mapping[str, Any]) -> None:
    baseline = config.get("baseline_profile")
    if not isinstance(baseline, Mapping):
        raise ValueError("profile_attribute_weight_config.baseline_profile must be an object")
    for key in ("bs", "arm", "bts", "vita", "cc"):
        if key == "cc" and key not in baseline:
            baseline[key] = DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE["cc"]
        value = baseline.get(key)
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"profile_attribute_weight_config.baseline_profile.{key} must be an integer")
        if value < 0:
            raise ValueError(f"profile_attribute_weight_config.baseline_profile.{key} must be non-negative")

    combat_orders = config.get("combat_orders")
    if isinstance(combat_orders, bool) or not isinstance(combat_orders, int) or combat_orders < 1:
        raise ValueError("profile_attribute_weight_config.combat_orders must be a positive integer")

    exact_combination_budget = config.get("exact_combination_budget")
    if (
        isinstance(exact_combination_budget, bool)
        or not isinstance(exact_combination_budget, int)
        or exact_combination_budget < 1
    ):
        raise ValueError("profile_attribute_weight_config.exact_combination_budget must be a positive integer")

    normalization_max = config.get("normalization_max")
    if isinstance(normalization_max, bool) or not isinstance(normalization_max, int | float):
        raise ValueError("profile_attribute_weight_config.normalization_max must be a number")
    if float(normalization_max) <= 0.0:
        raise ValueError("profile_attribute_weight_config.normalization_max must be positive")

    partial_cover_probability = config.get("partial_cover_probability")
    if (
        isinstance(partial_cover_probability, bool)
        or not isinstance(partial_cover_probability, int | float)
        or not 0.0 <= float(partial_cover_probability) <= 1.0
    ):
        raise ValueError("profile_attribute_weight_config.partial_cover_probability must be between 0 and 1")

    combat_rules = config.get("combat_rules")
    if not isinstance(combat_rules, Mapping):
        raise ValueError("profile_attribute_weight_config.combat_rules must be an object")
    unknown_combat_rules = sorted(set(combat_rules) - set(DEFAULT_COMBAT_RULES))
    if unknown_combat_rules:
        raise ValueError(f"unknown profile_attribute_weight_config.combat_rules key: {unknown_combat_rules[0]}")
    for key, default in DEFAULT_COMBAT_RULES.items():
        value = combat_rules.get(key, default)
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"profile_attribute_weight_config.combat_rules.{key} must be between 0 and 1")
    for group in COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS:
        if sum(float(combat_rules.get(key, DEFAULT_COMBAT_RULES[key])) for key in group) > 1.0 + 1e-12:
            raise ValueError(
                "profile_attribute_weight_config.combat_rules mutually exclusive probabilities "
                "must total at most 1: " + ", ".join(group)
            )

    weights = config.get("score_component_weights")
    if not isinstance(weights, Mapping):
        raise ValueError("profile_attribute_weight_config.score_component_weights must be an object")
    expected_keys = set(DEFAULT_PROFILE_ATTRIBUTE_COMPONENT_WEIGHTS)
    unknown_keys = set(map(str, weights)) - expected_keys
    if unknown_keys:
        raise ValueError("unknown profile_attribute_weight_config.score_component_weights: " + ", ".join(sorted(unknown_keys)))
    for key in expected_keys:
        value = weights.get(key)
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"profile_attribute_weight_config.score_component_weights.{key} must be a number")

    feature_score_multipliers = config.get("feature_score_multipliers")
    if not isinstance(feature_score_multipliers, Mapping):
        raise ValueError("profile_attribute_weight_config.feature_score_multipliers must be an object")
    for key, value in feature_score_multipliers.items():
        if not str(key).strip():
            raise ValueError("profile_attribute_weight_config.feature_score_multipliers keys must be non-empty")
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"profile_attribute_weight_config.feature_score_multipliers.{key} must be between 0 and 1")

    reconstitution = config.get("reconstitution_scoring", {})
    if not isinstance(reconstitution, Mapping):
        raise ValueError("profile_attribute_weight_config.reconstitution_scoring must be an object")
    for key, value in reconstitution.items():
        if str(key) not in DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING:
            raise ValueError(f"unknown profile_attribute_weight_config.reconstitution_scoring: {key}")
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"profile_attribute_weight_config.reconstitution_scoring.{key} must be a number")


def _profile_attribute_baseline_profile(config: Mapping[str, Any] | None = None) -> Mapping[str, int]:
    loaded = config or load_profile_attribute_weight_config()
    baseline = loaded["baseline_profile"]
    return {
        "bs": int(baseline["bs"]),
        "cc": int(baseline.get("cc", DEFAULT_PROFILE_ATTRIBUTE_BASELINE_PROFILE["cc"])),
        "arm": int(baseline["arm"]),
        "bts": int(baseline["bts"]),
        "wounds": int(baseline["vita"]),
    }


def _profile_attribute_configured_orders(config: Mapping[str, Any] | None = None) -> int:
    loaded = config or load_profile_attribute_weight_config()
    return int(loaded["combat_orders"])


def _profile_attribute_configured_normalization_max(config: Mapping[str, Any] | None = None) -> float:
    loaded = config or load_profile_attribute_weight_config()
    return float(loaded["normalization_max"])


def _profile_attribute_configured_partial_cover_probability(
    config: Mapping[str, Any] | None = None,
) -> float:
    loaded = config or load_profile_attribute_weight_config()
    return float(loaded.get("partial_cover_probability", DEFAULT_PARTIAL_COVER_PROBABILITY))


def _profile_attribute_configured_combat_rules(config: Mapping[str, Any] | None = None) -> dict[str, float]:
    loaded = config or load_profile_attribute_weight_config()
    configured = loaded.get("combat_rules")
    mapping = configured if isinstance(configured, Mapping) else {}
    return {key: float(mapping.get(key, default)) for key, default in DEFAULT_COMBAT_RULES.items()}


def _profile_attribute_reconstitution_scoring(
    config: Mapping[str, Any] | None = None,
) -> dict[str, float]:
    loaded = config or load_profile_attribute_weight_config()
    configured = loaded.get("reconstitution_scoring") or {}
    return {
        key: float(configured.get(key, default_value))
        for key, default_value in DEFAULT_PROFILE_ATTRIBUTE_RECONSTITUTION_SCORING.items()
    }


def _resolve_profile_attribute_feature_score_multipliers(
    multipliers: Mapping[str, float] | None = None,
    *,
    config: Mapping[str, Any] | None = None,
) -> dict[str, float]:
    loaded = config or load_profile_attribute_weight_config()
    resolved = {str(key): float(value) for key, value in dict(loaded.get("feature_score_multipliers") or {}).items()}
    if multipliers is None:
        return resolved
    for key, value in multipliers.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"profile attribute feature score multiplier {key!r} must be a number")
        resolved[str(key)] = max(0.0, min(1.0, float(value)))
    return resolved


def default_profile_attribute_active_archetypes() -> tuple[ProfileAttributeWeightArchetype, ...]:
    baseline = _profile_attribute_baseline_profile()
    return (
        ProfileAttributeWeightArchetype(
            key="active_li_combi",
            label="Active LI Combi Rifle",
            role="active",
            stat_block=_profile_attribute_stat_block("Active LI", unit_type="LI", **baseline),
            weapon_name="Combi Rifle",
        ),
        ProfileAttributeWeightArchetype(
            key="active_li_grenades",
            label="Active LI Grenades",
            role="active",
            stat_block=_profile_attribute_stat_block("Active LI Grenades", unit_type="LI", **baseline),
            weapon_name="Grenades",
        ),
        ProfileAttributeWeightArchetype(
            key="active_mi_marksman_rifle",
            label="Active MI Marksman Rifle",
            role="active",
            stat_block=_profile_attribute_stat_block("Active MI", unit_type="MI", **baseline),
            weapon_name="Marksman Rifle",
        ),
        ProfileAttributeWeightArchetype(
            key="active_hi_hmg",
            label="Active HI Heavy Machine Gun",
            role="active",
            stat_block=_profile_attribute_stat_block("Active HI", unit_type="HI", **baseline),
            weapon_name="Heavy Machine Gun",
        ),
        ProfileAttributeWeightArchetype(
            key="active_cc_weapon",
            label="Active CC Weapon",
            role="active",
            stat_block=_profile_attribute_stat_block("Active CC", unit_type="WB", **baseline),
            weapon_name="CC Weapon",
        ),
    )


def default_profile_attribute_reactive_archetypes() -> tuple[ProfileAttributeWeightArchetype, ...]:
    baseline = _profile_attribute_baseline_profile()
    return (
        ProfileAttributeWeightArchetype(
            key="reactive_li_thunderbolt",
            label="Reactive LI Thunderbolt",
            role="reactive",
            stat_block=_profile_attribute_stat_block("Reactive LI", unit_type="LI", **baseline),
            weapon_name="Thunderbolt",
        ),
        ProfileAttributeWeightArchetype(
            key="reactive_li_grenades",
            label="Reactive LI Grenades",
            role="reactive",
            stat_block=_profile_attribute_stat_block("Reactive LI Grenades", unit_type="LI", **baseline),
            weapon_name="Grenades",
        ),
        ProfileAttributeWeightArchetype(
            key="reactive_mi_heavy_rocket_launcher",
            label="Reactive MI Heavy Rocket Launcher",
            role="reactive",
            stat_block=_profile_attribute_stat_block("Reactive MI", unit_type="MI", **baseline),
            weapon_name="Heavy Rocket Launcher",
        ),
        ProfileAttributeWeightArchetype(
            key="reactive_hi_missile_launcher",
            label="Reactive HI Missile Launcher",
            role="reactive",
            stat_block=_profile_attribute_stat_block("Reactive HI", unit_type="HI", **baseline),
            weapon_name="Missile Launcher",
        ),
        ProfileAttributeWeightArchetype(
            key="reactive_sk_camo_sniper_rifle",
            label="Reactive SK Camo Sniper Rifle",
            role="reactive",
            stat_block=_profile_attribute_stat_block(
                "Reactive SK Camo",
                unit_type="SK",
                skills=PROFILE_ATTRIBUTE_HIDDEN_DEPLOYMENT_ARO_SKILLS,
                **baseline,
            ),
            weapon_name="Sniper Rifle",
        ),
        ProfileAttributeWeightArchetype(
            key="reactive_cc_weapon",
            label="Reactive CC Weapon",
            role="reactive",
            stat_block=_profile_attribute_stat_block("Reactive CC", unit_type="WB", **baseline),
            weapon_name="CC Weapon",
        ),
    )


def _profile_attribute_stat_block(
    label: str,
    *,
    bs: int,
    cc: int,
    arm: int,
    bts: int,
    wounds: int,
    unit_type: str,
    skills: Sequence[str] = (),
    equipment: Sequence[str] = (),
) -> StatBlockSpec:
    return StatBlockSpec(
        label=label,
        bs=bs,
        cc=cc,
        arm=arm,
        bts=bts,
        ph=12 if unit_type == "HI" else 11,
        wip=12,
        wounds=wounds,
        unit_type=unit_type,
        skills=tuple(skills),
        equipment=tuple(equipment),
    )


def _cc_outcome(**kwargs: Any) -> ProfileAttributeWeightOutcome:
    return ProfileAttributeWeightOutcome(weapon_scope="cc", **kwargs)


def default_profile_attribute_weight_features(
    *,
    bs_values: Sequence[int] = DEFAULT_PROFILE_ATTRIBUTE_BS_VALUES,
    cc_values: Sequence[int] = DEFAULT_PROFILE_ATTRIBUTE_CC_VALUES,
    arm_values: Sequence[int] = DEFAULT_PROFILE_ATTRIBUTE_ARM_VALUES,
    wip_values: Sequence[int] = DEFAULT_PROFILE_ATTRIBUTE_WIP_VALUES,
    ph_grenade_values: Sequence[int] = DEFAULT_PROFILE_ATTRIBUTE_PH_GRENADE_VALUES,
) -> tuple[ProfileAttributeWeightFeature, ...]:
    features: list[ProfileAttributeWeightFeature] = []
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"bs_{value}",
            label=f"BS {value}",
            feature_type="bs",
            value=value,
            outcomes=(_shooting_outcome(bs=int(value)),),
        )
        for value in bs_values
    )
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"ph_grenade_{value}",
            label=f"PH (grenade) {value}",
            feature_type="ph_grenade",
            value=value,
            outcomes=(ProfileAttributeWeightOutcome(ph=int(value), weapon_scope="attack_ph"),),
        )
        for value in ph_grenade_values
    )
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"wip_doc_{value}",
            label=f"WIP (Doc) {value}",
            feature_type="wip_doc",
            value=value,
            outcomes=(),
            heuristic="wip_doctor",
        )
        for value in wip_values
    )
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"wip_eng_{value}",
            label=f"WIP (Eng) {value}",
            feature_type="wip_eng",
            value=value,
            outcomes=(),
            heuristic="wip_engineer",
        )
        for value in wip_values
    )
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"cc_{value}",
            label=f"CC {value}",
            feature_type="cc",
            value=value,
            outcomes=(_cc_outcome(cc=int(value)),),
        )
        for value in cc_values
    )
    features.extend(
        ProfileAttributeWeightFeature(
            key=f"arm_{value}",
            label=f"ARM {value}",
            feature_type="arm",
            value=value,
            outcomes=(ProfileAttributeWeightOutcome(arm=int(value)),),
        )
        for value in arm_values
    )
    features.extend(
        (
            ProfileAttributeWeightFeature(
                key="vita_str_2_or_nwi",
                label="VITA/STR 2 or NWI",
                feature_type="durability",
                value=2,
                outcomes=(ProfileAttributeWeightOutcome(wounds=2),),
            ),
            ProfileAttributeWeightFeature(
                key="dogged",
                label="Dogged",
                feature_type="durability",
                value="Dogged",
                outcomes=(ProfileAttributeWeightOutcome(skills=("Dogged",)),),
            ),
            ProfileAttributeWeightFeature(
                key="vita_str_3_or_2_nwi",
                label="VITA/STR 3 or 2 + NWI",
                feature_type="durability",
                value=3,
                outcomes=(ProfileAttributeWeightOutcome(wounds=3),),
            ),
            ProfileAttributeWeightFeature(
                key="vita_str_4_or_3_nwi",
                label="VITA/STR 4 or 3 + NWI",
                feature_type="durability",
                value=4,
                outcomes=(ProfileAttributeWeightOutcome(wounds=4),),
            ),
            ProfileAttributeWeightFeature(
                key="msv1",
                label="MSV1",
                feature_type="skill",
                value="MSV1",
                outcomes=(_shooting_outcome(skills=("Multispectral Visor L1",)),),
            ),
            ProfileAttributeWeightFeature(
                key="msv2_msv3",
                label="MSV2/MSV3",
                feature_type="skill",
                value="MSV2/MSV3",
                outcomes=(_shooting_outcome(skills=("Multispectral Visor L2",)),),
            ),
            ProfileAttributeWeightFeature(
                key="albedo_3",
                label="Albedo -3",
                feature_type="skill",
                value="Albedo -3",
                outcomes=(_shooting_outcome(skills=("Albedo [-3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="albedo_6",
                label="Albedo -6",
                feature_type="skill",
                value="Albedo -6",
                outcomes=(_shooting_outcome(skills=("Albedo [-6]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="marksmanship",
                label="Marksmanship",
                feature_type="skill",
                value="Marksmanship",
                outcomes=(_shooting_outcome(skills=("Marksmanship",)),),
            ),
            ProfileAttributeWeightFeature(
                key="bs_attack_minus_3",
                label="BS Attack (-3)",
                feature_type="skill",
                value="BS Attack (-3)",
                outcomes=(_shooting_outcome(enemy_success_mod=-3),),
            ),
            *(
                ProfileAttributeWeightFeature(
                    key=f"bs_attack_ammo_{ammo.casefold()}",
                    label=f"BS Attack [{ammo}]",
                    feature_type="skill",
                    value=f"BS Attack [{ammo}]",
                    outcomes=(_shooting_outcome(bonus_ammo=ammo),),
                )
                for ammo in ("T2", "AP", "Viral", "DA", "EXP")
            ),
            ProfileAttributeWeightFeature(
                key="bs_attack_plus_1sd",
                label="BS Attack +1SD",
                feature_type="skill",
                value="BS Attack +1SD",
                outcomes=(_shooting_outcome(special_dice_bonus=1),),
            ),
            ProfileAttributeWeightFeature(
                key="has_fireteam_plus_1sd",
                label="has_fireteam +1SD",
                feature_type="fireteam",
                value="has_fireteam +1SD",
                outcomes=(_shooting_outcome(special_dice_bonus=1),),
            ),
            ProfileAttributeWeightFeature(
                key="bs_attack_plus_1b",
                label="BS Attack +1B",
                feature_type="skill",
                value="BS Attack +1B",
                outcomes=(_shooting_outcome(burst_bonus=1),),
            ),
            ProfileAttributeWeightFeature(
                key="bs_attack_sr_1",
                label="BS Attack SR-1",
                feature_type="skill",
                value="BS Attack SR-1",
                outcomes=(_shooting_outcome(enemy_save_mod=-1),),
            ),
            ProfileAttributeWeightFeature(
                key="surprise_attack_minus_3",
                label="Surprise Attack (-3)",
                feature_type="skill",
                value="Surprise Attack (-3)",
                outcomes=(_shooting_outcome(skills=("Surprise Attack [-3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="mimetism_minus_3",
                label="Mimetism (-3)",
                feature_type="skill",
                value="Mimetism (-3)",
                outcomes=(_shooting_outcome(skills=("Mimetism [-3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="mimetism_minus_6",
                label="Mimetism (-6)",
                feature_type="skill",
                value="Mimetism (-6)",
                outcomes=(_shooting_outcome(skills=("Mimetism [-6]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="nanoscreen",
                label="Nanoscreen",
                feature_type="skill",
                value="Nanoscreen",
                outcomes=(ProfileAttributeWeightOutcome(equipment=("Nanoscreen",)),),
            ),
            ProfileAttributeWeightFeature(
                key="holoprojector",
                label="Holoprojector",
                feature_type="skill",
                value="Holoprojector",
                outcomes=(ProfileAttributeWeightOutcome(skills=("Holoprojector",)),),
            ),
            ProfileAttributeWeightFeature(
                key="triangulated_fire",
                label="Triangulated Fire",
                feature_type="skill",
                value="Triangulated Fire",
                outcomes=(_shooting_outcome(skills=("Triangulated Fire",)),),
            ),
            ProfileAttributeWeightFeature(
                key="sixth_sense",
                label="Sixth Sense",
                feature_type="skill",
                value="Sixth Sense",
                outcomes=(_shooting_outcome(skills=("Sixth Sense",)),),
            ),
            ProfileAttributeWeightFeature(
                key="warhorse",
                label="Warhorse",
                feature_type="skill",
                value="Warhorse",
                outcomes=(_shooting_outcome(skills=("Warhorse",)),),
            ),
            ProfileAttributeWeightFeature(
                key="combat_instinct",
                label="Combat Instinct",
                feature_type="skill",
                value="Combat Instinct",
                outcomes=(_shooting_outcome(skills=("Combat Instinct",)),),
            ),
            ProfileAttributeWeightFeature(
                key="hidden_deployment",
                label="Hidden Deployment",
                feature_type="skill",
                value="Hidden Deployment",
                outcomes=(_shooting_outcome(skills=("Hidden Deployment",)),),
            ),
            ProfileAttributeWeightFeature(
                key="impersonation",
                label="Impersonation",
                feature_type="skill",
                value="Impersonation",
                outcomes=(_shooting_outcome(skills=("Impersonation",)),),
            ),
            ProfileAttributeWeightFeature(
                key="sapper",
                label="Sapper",
                feature_type="skill",
                value="Sapper",
                outcomes=(ProfileAttributeWeightOutcome(skills=("Sapper",)),),
            ),
            ProfileAttributeWeightFeature(
                key="limited_cover",
                label="Limited Cover",
                feature_type="skill",
                value="Limited Cover",
                outcomes=(ProfileAttributeWeightOutcome(skills=("Limited Cover",)),),
            ),
            ProfileAttributeWeightFeature(
                key="no_cover",
                label="No Cover",
                feature_type="skill",
                value="No Cover",
                outcomes=(ProfileAttributeWeightOutcome(skills=("No Cover",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cube",
                label="Cube",
                feature_type="reconstitution",
                value="Cube",
                outcomes=(),
                heuristic="cube",
            ),
            ProfileAttributeWeightFeature(
                key="remote_presence",
                label="Remote Presence",
                feature_type="reconstitution",
                value="Remote Presence",
                outcomes=(),
                heuristic="remote_presence",
            ),
            ProfileAttributeWeightFeature(
                key="regeneration",
                label="Regeneration",
                feature_type="reconstitution",
                value="Regeneration",
                outcomes=(),
                heuristic="regeneration",
            ),
            ProfileAttributeWeightFeature(
                key="technorganic",
                label="Technorganic",
                feature_type="reconstitution",
                value="Technorganic",
                outcomes=(),
                heuristic="technorganic",
            ),
            ProfileAttributeWeightFeature(
                key="doctor",
                label="Doctor",
                feature_type="support",
                value="Doctor",
                outcomes=(),
                heuristic="doctor",
            ),
            ProfileAttributeWeightFeature(
                key="doctor_2w",
                label="Doctor (2W)",
                feature_type="support",
                value="Doctor (2W)",
                outcomes=(),
                heuristic="doctor_2w",
            ),
            ProfileAttributeWeightFeature(
                key="doctor_reroll_wip_13",
                label="Doctor (ReRoll WIP=13)",
                feature_type="support",
                value="Doctor (ReRoll WIP=13)",
                outcomes=(),
                heuristic="doctor_reroll_wip_13",
            ),
            ProfileAttributeWeightFeature(
                key="paramedic_medikit",
                label="Paramedic / MediKit",
                feature_type="support",
                value="Paramedic / MediKit",
                outcomes=(),
                heuristic="paramedic_medikit",
            ),
            ProfileAttributeWeightFeature(
                key="engineer",
                label="Engineer",
                feature_type="support",
                value="Engineer",
                outcomes=(),
                heuristic="engineer",
            ),
            ProfileAttributeWeightFeature(
                key="gizmokit",
                label="GizmoKit",
                feature_type="support",
                value="GizmoKit",
                outcomes=(),
                heuristic="gizmokit",
            ),
            ProfileAttributeWeightFeature(
                key="courage",
                label="Courage",
                feature_type="guts",
                value="Courage",
                outcomes=(),
                heuristic="courage",
            ),
            ProfileAttributeWeightFeature(
                key="religious_troop",
                label="Religious Troop",
                feature_type="guts",
                value="Religious Troop",
                outcomes=(),
                heuristic="religious_troop",
            ),
            *(
                ProfileAttributeWeightFeature(
                    key=f"martial_arts_l{level}",
                    label=f"Martial Arts L{level}",
                    feature_type="skill",
                    value=f"Martial Arts L{level}",
                    outcomes=(_cc_outcome(skills=(f"Martial Arts L{level}",)),),
                )
                for level in range(1, 6)
            ),
            ProfileAttributeWeightFeature(
                key="natural_born_warrior",
                label="Natural Born Warrior",
                feature_type="skill",
                value="Natural Born Warrior",
                outcomes=(_cc_outcome(skills=("Natural Born Warrior",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_plus_1b",
                label="CC Attack [+1B]",
                feature_type="skill",
                value="CC Attack [+1B]",
                outcomes=(_cc_outcome(skills=("CC Attack [+1B]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_plus_3",
                label="CC Attack [+3]",
                feature_type="skill",
                value="CC Attack [+3]",
                outcomes=(_cc_outcome(skills=("CC Attack [+3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_plus_9",
                label="CC Attack [+9]",
                feature_type="skill",
                value="CC Attack [+9]",
                outcomes=(_cc_outcome(skills=("CC Attack [+9]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_minus_3",
                label="CC Attack [-3]",
                feature_type="skill",
                value="CC Attack [-3]",
                outcomes=(_cc_outcome(skills=("CC Attack [-3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_minus_6",
                label="CC Attack [-6]",
                feature_type="skill",
                value="CC Attack [-6]",
                outcomes=(_cc_outcome(skills=("CC Attack [-6]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_antimaterial",
                label="CC Attack [Antimaterial]",
                feature_type="skill",
                value="CC Attack [Antimaterial]",
                outcomes=(_cc_outcome(skills=("CC Attack [Antimaterial]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_ap",
                label="CC Attack [AP]",
                feature_type="skill",
                value="CC Attack [AP]",
                outcomes=(_cc_outcome(bonus_ammo="AP", skills=("CC Attack [AP]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_continuous_damage",
                label="CC Attack [Continuous Damage]",
                feature_type="skill",
                value="CC Attack [Continuous Damage]",
                outcomes=(
                    _cc_outcome(
                        bonus_ammo="Continuous Damage",
                        skills=("CC Attack [Continuous Damage]",),
                    ),
                ),
            ),
            ProfileAttributeWeightFeature(
                key="cc_attack_shock",
                label="CC Attack [Shock]",
                feature_type="skill",
                value="CC Attack [Shock]",
                outcomes=(_cc_outcome(bonus_ammo="Shock", skills=("CC Attack [Shock]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="berserk_plus_3",
                label="Berserk [+3]",
                feature_type="skill",
                value="Berserk [+3]",
                outcomes=(_cc_outcome(skills=("Berserk [+3]",)),),
            ),
            ProfileAttributeWeightFeature(
                key="berserk_plus_6",
                label="Berserk [+6]",
                feature_type="skill",
                value="Berserk [+6]",
                outcomes=(_cc_outcome(skills=("Berserk [+6]",)),),
            ),
            *(
                ProfileAttributeWeightFeature(
                    key=key,
                    label=label,
                    feature_type="immunity",
                    value=label,
                    outcomes=(),
                    heuristic=key,
                )
                for key, label in PROFILE_ATTRIBUTE_IMMUNITY_LABELS.items()
            ),
        )
    )
    return tuple(features)


PROFILE_ATTRIBUTE_METRIC_KEYS = (
    "fight_win_probability",
    "kill_probability",
    "low_order_wounds_per_order",
    "survival_capacity",
    "face_to_face_win_probability",
    "opponent_wounds_per_order",
)


def _resolve_profile_attribute_component_weights(
    weights: Mapping[str, float] | None = None,
) -> dict[str, float]:
    resolved = dict(load_profile_attribute_weight_config()["score_component_weights"])
    if weights is None:
        return resolved
    for key, value in weights.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"profile_attribute_component_weights.{key} must be a number")
        if key not in resolved:
            raise ValueError(f"unknown profile attribute component weight: {key}")
        resolved[str(key)] = float(value)
    return resolved


def _clamp_profile_attribute_weight(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _profile_attribute_unit_type(subject: Combatant) -> str:
    return str(subject.row.get("type") or "").strip().upper()


def _profile_attribute_exposure_multiplier(subject: Combatant, *, subject_role: str) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type == "TAG":
        return 1.60
    if subject_role == "reactive":
        return 1.35
    if unit_type == "HI":
        return 1.40
    if subject_role == "active":
        return 1.20
    if unit_type == "MI":
        return 1.15
    return 1.00


def _profile_attribute_relevance_multiplier(
    subject: Combatant,
    *,
    include_hackable: bool = False,
) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    wounds = max(1, _to_int(subject.row.get("w"), 1) or 1)
    if include_hackable and _is_hackable_combatant(subject):
        return 1.60
    if unit_type == "TAG" or wounds >= 3:
        return 1.50
    if unit_type == "HI":
        return 1.35
    if wounds >= 2:
        return 1.15
    if unit_type == "MI":
        return 1.00
    return 0.80


def _profile_attribute_ap_immunity_cap(subject: Combatant, *, subject_role: str) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type == "TAG":
        return 0.85
    if unit_type == "HI":
        return 0.60
    if subject_role == "reactive" and (_to_int(subject.row.get("arm"), 0) or 0) >= 5:
        return 0.85
    return 0.35


def _profile_attribute_arm_immunity_cap(subject: Combatant, *, subject_role: str) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type == "TAG":
        return 1.25
    if unit_type == "HI":
        return 1.15
    if unit_type == "MI":
        return 0.95
    if subject_role == "reactive" and (_to_int(subject.row.get("arm"), 0) or 0) >= 5:
        return 1.25
    return 0.75


def _profile_attribute_bts_immunity_cap(subject: Combatant) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type == "TAG":
        return 1.25
    if unit_type in {"HI", "REM", "VH"}:
        return 1.10
    if unit_type == "MI":
        return 0.90
    return 0.65


def _profile_attribute_enhanced_immunity_cap(subject: Combatant) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type == "TAG":
        return 2.25
    if unit_type == "HI":
        return 1.90 if _is_hackable_combatant(subject) else 1.60
    if unit_type == "MI":
        return 1.35
    return 1.10


def _profile_attribute_critical_immunity_cap(subject: Combatant) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    wounds = max(1, _to_int(subject.row.get("w"), 1) or 1)
    if unit_type == "TAG":
        return 0.65
    if unit_type == "HI" or wounds >= 2:
        return 0.55
    if wounds <= 1 and unit_type == "LI":
        return 0.25
    return 0.40


def _profile_attribute_continuous_immunity_cap(subject: Combatant) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    wounds = max(1, _to_int(subject.row.get("w"), 1) or 1)
    if unit_type == "TAG":
        return 0.90
    if unit_type == "HI" or wounds >= 2:
        return 0.75
    if unit_type == "MI":
        return 0.55
    return 0.35


def _profile_attribute_immunity_ap_weight(subject: Combatant, *, subject_role: str) -> float:
    arm = max(0, _to_int(subject.row.get("arm"), 0) or 0)
    restored_arm = arm - math.floor(arm / 2)
    exposure = _profile_attribute_exposure_multiplier(subject, subject_role=subject_role)
    relevance = _profile_attribute_relevance_multiplier(subject)
    value = 0.45 * restored_arm * 0.125 * exposure * relevance
    return _clamp_profile_attribute_weight(
        value,
        0.0,
        _profile_attribute_ap_immunity_cap(subject, subject_role=subject_role),
    )


def _profile_attribute_immunity_arm_weight(subject: Combatant, *, subject_role: str) -> float:
    arm = max(0, _to_int(subject.row.get("arm"), 0) or 0)
    wounds = max(1, _to_int(subject.row.get("w"), 1) or 1)
    restored_arm = arm - math.floor(arm / 2)
    ap_component = 0.45 * restored_arm * 0.125
    shock_relevance = 0.15 if wounds <= 1 else 0.10
    raw = 0.35 + ap_component + shock_relevance + 0.25 + 0.20 + 0.30
    exposure = _profile_attribute_exposure_multiplier(subject, subject_role=subject_role)
    relevance = _profile_attribute_relevance_multiplier(subject)
    return _clamp_profile_attribute_weight(
        raw * exposure * relevance,
        0.35,
        _profile_attribute_arm_immunity_cap(subject, subject_role=subject_role),
    )


def _profile_attribute_immunity_bts_weight(subject: Combatant, *, subject_role: str) -> float:
    bts = max(0, _to_int(subject.row.get("bts"), 0) or 0)
    restored_bts = bts - math.floor(bts / 2)
    bts_halving_component = 0.22 * restored_bts * 0.125
    raw = 0.35 + bts_halving_component + 0.40 + 0.75 + 0.30
    if _is_hackable_combatant(subject):
        raw += 0.30
    exposure = _profile_attribute_exposure_multiplier(subject, subject_role=subject_role)
    relevance = _profile_attribute_relevance_multiplier(subject, include_hackable=True)
    return _clamp_profile_attribute_weight(
        raw * exposure * relevance,
        0.35,
        _profile_attribute_bts_immunity_cap(subject),
    )


def _profile_attribute_immunity_enhanced_weight(subject: Combatant, *, subject_role: str) -> float:
    arm_weight = _profile_attribute_immunity_arm_weight(subject, subject_role=subject_role)
    bts_weight = _profile_attribute_immunity_bts_weight(subject, subject_role=subject_role)
    value = (0.85 * (arm_weight + bts_weight)) + 0.20
    return _clamp_profile_attribute_weight(
        value,
        1.10,
        _profile_attribute_enhanced_immunity_cap(subject),
    )


def _profile_attribute_immunity_critical_weight(subject: Combatant, *, subject_role: str) -> float:
    exposure = _profile_attribute_exposure_multiplier(subject, subject_role=subject_role)
    relevance = _profile_attribute_relevance_multiplier(subject)
    return _clamp_profile_attribute_weight(
        0.20 * exposure * relevance,
        0.15,
        _profile_attribute_critical_immunity_cap(subject),
    )


def _profile_attribute_immunity_continuous_damage_weight(
    subject: Combatant,
    *,
    subject_role: str,
) -> float:
    exposure = _profile_attribute_exposure_multiplier(subject, subject_role=subject_role)
    relevance = _profile_attribute_relevance_multiplier(subject)
    value = 0.35 + (0.20 * exposure) + (0.15 * relevance)
    return _clamp_profile_attribute_weight(
        value,
        0.35,
        _profile_attribute_continuous_immunity_cap(subject),
    )


def _profile_attribute_immunity_weight(
    heuristic: str,
    subject: Combatant,
    *,
    subject_role: str,
) -> float:
    if heuristic == "immunity_ap":
        return _profile_attribute_immunity_ap_weight(subject, subject_role=subject_role)
    if heuristic == "immunity_arm":
        return _profile_attribute_immunity_arm_weight(subject, subject_role=subject_role)
    if heuristic == "immunity_bts":
        return _profile_attribute_immunity_bts_weight(subject, subject_role=subject_role)
    if heuristic == "immunity_enhanced":
        return _profile_attribute_immunity_enhanced_weight(subject, subject_role=subject_role)
    if heuristic == "immunity_critical":
        return _profile_attribute_immunity_critical_weight(subject, subject_role=subject_role)
    if heuristic == "immunity_continuous_damage":
        return _profile_attribute_immunity_continuous_damage_weight(subject, subject_role=subject_role)
    return 0.0


def _profile_attribute_heuristic_components(
    *,
    fight_win: float = 0.0,
    kill: float = 0.0,
    low_order_wounds: float = 0.0,
    survival: float = 0.0,
    heuristic_weight: float | None = None,
) -> dict[str, float]:
    components = (float(fight_win), float(kill), float(low_order_wounds), float(survival))
    inferred_heuristic_weight = max(components, key=lambda value: abs(value))
    return {
        "fight_win": components[0],
        "kill": components[1],
        "low_order_wounds": components[2],
        "survival": components[3],
        "heuristic_weight": (float(heuristic_weight) if heuristic_weight is not None else inferred_heuristic_weight),
    }


def _profile_attribute_roll_success(attribute_value: Any) -> float:
    value = _to_int(attribute_value, 0) or 0
    return _clamp_profile_attribute_weight(value / 20.0, 0.0, 0.95)


def _profile_attribute_recovered_value(subject: Combatant, *, subject_role: str) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    value = {
        "WB": 0.80,
        "LI": 1.00,
        "SK": 1.20,
        "MI": 1.25,
        "REM": 1.35,
        "HI": 1.80,
        "VH": 2.00,
        "TAG": 3.00,
    }.get(unit_type, 1.00)
    wounds = max(1, _to_int(subject.row.get("w"), 1) or 1)
    value *= 1.0 + (0.22 * max(0, wounds - 1))
    weapon_name = subject.default_weapon.display_name.casefold()
    if subject_role == "reactive" and any(
        term in weapon_name for term in ("sniper", "missile launcher", "rocket launcher", "thunderbolt")
    ):
        value += 0.35
    if subject_role == "active" and subject.default_weapon.burst >= 3 and not subject.default_weapon.is_cc:
        value += 0.25
    if subject.default_weapon.is_cc:
        value += 0.10
    return value


def _profile_attribute_recovery_attempt_probability(
    subject: Combatant,
    *,
    subject_role: str,
    scoring: Mapping[str, float],
) -> float:
    unit_type = _profile_attribute_unit_type(subject)
    if unit_type in {"TAG", "REM"}:
        return float(scoring["p_attempt_recovery_backline"])
    if subject_role == "reactive":
        return float(scoring["p_attempt_recovery_backline"])
    if unit_type == "WB":
        return float(scoring["p_attempt_recovery_enemy_half"])
    if unit_type in {"SK", "LI", "MI"}:
        return float(scoring["p_attempt_recovery_midfield"])
    return float(scoring["p_attempt_recovery_default"])


def _profile_attribute_command_token_availability(
    target_value: float,
    scoring: Mapping[str, float],
) -> float:
    if target_value < 1.10:
        return float(scoring["p_command_token_available_cheap"])
    if target_value < 1.80:
        return float(scoring["p_command_token_available_standard"])
    if target_value < 2.60:
        return float(scoring["p_command_token_available_expensive"])
    return float(scoring["p_command_token_available_centerpiece"])


def _profile_attribute_success_with_weighted_reroll(
    base_success: float,
    reroll_success: float,
    reroll_availability: float,
) -> float:
    rerolled = 1.0 - ((1.0 - base_success) * (1.0 - reroll_success))
    return base_success + (reroll_availability * (rerolled - base_success))


def _profile_attribute_target_reconstitution_components(
    feature: ProfileAttributeWeightFeature,
    subject: Combatant,
    *,
    subject_role: str,
    scoring: Mapping[str, float],
) -> dict[str, float]:
    target_value = _profile_attribute_recovered_value(subject, subject_role=subject_role)
    attempt = _profile_attribute_recovery_attempt_probability(
        subject,
        subject_role=subject_role,
        scoring=scoring,
    )
    scale = float(scoring["target_reconstitution_scale"])
    target_ph_success = _profile_attribute_roll_success(subject.row.get("ph"))
    doctor_success = 13.0 / 20.0
    engineer_success = 13.0 / 20.0
    command_token = _profile_attribute_command_token_availability(target_value, scoring)
    failure_penalty = float(scoring["failure_penalty_fraction"]) * target_value
    value = 0.0

    if feature.heuristic == "cube":
        success_with_ct = _profile_attribute_success_with_weighted_reroll(
            doctor_success,
            doctor_success,
            command_token,
        )
        value = attempt * (success_with_ct - doctor_success) * target_value * scale
    elif feature.heuristic == "remote_presence":
        success_with_ct = _profile_attribute_success_with_weighted_reroll(
            engineer_success,
            engineer_success,
            command_token,
        )
        extra_level = float(scoring["remote_presence_extra_unconscious_probability"]) * target_value
        repair_reroll = attempt * (success_with_ct - engineer_success) * target_value
        repair_buffer = (
            float(scoring["remote_presence_failed_repair_buffer_probability"]) * (1.0 - engineer_success) * target_value
        )
        value = (extra_level + repair_reroll + repair_buffer) * scale
    elif feature.heuristic == "regeneration":
        relevance = float(scoring["regeneration_states_phase_relevance"])
        expected = (target_ph_success * target_value) - ((1.0 - target_ph_success) * failure_penalty)
        value = max(0.0, attempt * relevance * expected * scale)
    elif feature.heuristic == "technorganic":
        best_success = max(doctor_success, engineer_success, target_ph_success)
        value = attempt * float(scoring["technorganic_recovery_coverage"]) * best_success * target_value * scale
    else:
        return _profile_attribute_heuristic_components()

    return _profile_attribute_heuristic_components(
        fight_win=value * 0.30,
        survival=value,
        heuristic_weight=value,
    )


def _profile_attribute_provider_reachability(subject: Combatant, scoring: Mapping[str, float]) -> float:
    reachability = float(scoring["support_role_reachability"])
    if subject.can_fireteam:
        reachability += 0.05
    if "peripheral" in _row_text(subject.row) or "servant" in _row_text(subject.row):
        reachability += float(scoring["servant_reachability_bonus"])
    return _clamp_profile_attribute_weight(reachability, 0.0, 1.0)


def _profile_attribute_provider_components(
    feature: ProfileAttributeWeightFeature,
    subject: Combatant,
    *,
    subject_role: str,
    scoring: Mapping[str, float],
) -> dict[str, float]:
    del subject_role
    scale = float(scoring["provider_reconstitution_scale"])
    reachability = _profile_attribute_provider_reachability(subject, scoring)
    recovered_value = 1.55
    medikit_baseline = 11.0 / 20.0
    gizmokit_baseline = 11.0 / 20.0
    row_wip_success = _profile_attribute_roll_success(subject.row.get("wip"))
    row_ph_success = _profile_attribute_roll_success(subject.row.get("ph"))
    value = 0.0

    if feature.heuristic == "wip_doctor":
        value = (float(feature.value) / 20.0 - medikit_baseline) * reachability * recovered_value * scale
    elif feature.heuristic == "wip_engineer":
        state_clear = float(scoring["engineer_state_clear_fraction"]) * recovered_value
        value = (((float(feature.value) / 20.0 - gizmokit_baseline) * recovered_value) + state_clear) * reachability * scale
    elif feature.heuristic == "doctor":
        value = max(0.0, (row_wip_success - medikit_baseline) * recovered_value) * reachability * scale
    elif feature.heuristic == "doctor_2w":
        value = row_wip_success * 0.40 * recovered_value * reachability * scale
    elif feature.heuristic == "doctor_reroll_wip_13":
        reroll_success = 13.0 / 20.0
        improved = 1.0 - ((1.0 - row_wip_success) * (1.0 - reroll_success))
        value = (improved - row_wip_success) * recovered_value * reachability * scale
    elif feature.heuristic == "paramedic_medikit":
        value = row_ph_success * 0.30 * recovered_value * reachability * scale
    elif feature.heuristic == "engineer":
        repair_delta = max(0.0, row_wip_success - gizmokit_baseline) * recovered_value
        state_clear = float(scoring["engineer_state_clear_fraction"]) * recovered_value
        value = (repair_delta + state_clear) * reachability * scale
    elif feature.heuristic == "gizmokit":
        value = row_ph_success * 0.22 * recovered_value * reachability * scale
    else:
        return _profile_attribute_heuristic_components()

    return _profile_attribute_heuristic_components(
        fight_win=value * 0.20,
        survival=value,
        heuristic_weight=value,
    )


def _profile_attribute_guts_utilities(subject: Combatant, *, subject_role: str) -> tuple[float, float]:
    unit_type = _profile_attribute_unit_type(subject)
    weapon_name = subject.default_weapon.display_name.casefold()
    if subject_role == "reactive" and any(
        term in weapon_name for term in ("sniper", "missile launcher", "rocket launcher", "thunderbolt")
    ):
        return 1.20, 0.20
    if unit_type in {"TAG", "HI", "VH"}:
        return 1.00, 0.40
    if subject_role == "active" and not subject.default_weapon.is_cc and subject.default_weapon.burst >= 3:
        return 0.90, 0.30
    if unit_type == "SK":
        return 0.20, 1.00
    if unit_type in {"LI", "MI"}:
        return 0.30, 0.80
    return 0.30, 0.60


def _profile_attribute_normal_guts_expected(
    *,
    hold_utility: float,
    duck_utility: float,
    wip_success: float,
) -> float:
    if duck_utility >= hold_utility:
        return duck_utility
    return (wip_success * hold_utility) + ((1.0 - wip_success) * duck_utility)


def _profile_attribute_guts_components(
    feature: ProfileAttributeWeightFeature,
    subject: Combatant,
    *,
    subject_role: str,
    scoring: Mapping[str, float],
) -> dict[str, float]:
    hold_utility, duck_utility = _profile_attribute_guts_utilities(subject, subject_role=subject_role)
    wip_success = _profile_attribute_roll_success(subject.row.get("wip"))
    normal = _profile_attribute_normal_guts_expected(
        hold_utility=hold_utility,
        duck_utility=duck_utility,
        wip_success=wip_success,
    )
    if feature.heuristic == "courage":
        skilled = max(hold_utility, duck_utility)
        delta = max(0.0, skilled - normal) + 0.05
    elif feature.heuristic == "religious_troop":
        if hold_utility >= duck_utility:
            skilled = hold_utility
        else:
            skilled = (wip_success * duck_utility) + ((1.0 - wip_success) * hold_utility)
        delta = skilled - normal
    else:
        return _profile_attribute_heuristic_components()
    value = float(scoring["guts_event_probability"]) * delta * float(scoring["guts_positioning_scale"])
    return _profile_attribute_heuristic_components(
        fight_win=value * 0.45,
        survival=value * 0.75,
        heuristic_weight=value,
    )


def _profile_attribute_heuristic_component_weights(
    feature: ProfileAttributeWeightFeature,
    subject: Combatant,
    *,
    subject_role: str,
    scoring: Mapping[str, float],
) -> dict[str, float]:
    heuristic = feature.heuristic or ""
    if heuristic.startswith("immunity_"):
        weight = _profile_attribute_immunity_weight(
            heuristic,
            subject,
            subject_role=subject_role,
        )
        return _profile_attribute_heuristic_components(
            fight_win=weight,
            survival=weight,
            heuristic_weight=weight,
        )
    if heuristic in {"cube", "remote_presence", "regeneration", "technorganic"}:
        return _profile_attribute_target_reconstitution_components(
            feature,
            subject,
            subject_role=subject_role,
            scoring=scoring,
        )
    if heuristic in {
        "wip_doctor",
        "wip_engineer",
        "doctor",
        "doctor_2w",
        "doctor_reroll_wip_13",
        "paramedic_medikit",
        "engineer",
        "gizmokit",
    }:
        return _profile_attribute_provider_components(
            feature,
            subject,
            subject_role=subject_role,
            scoring=scoring,
        )
    if heuristic in {"courage", "religious_troop"}:
        return _profile_attribute_guts_components(
            feature,
            subject,
            subject_role=subject_role,
            scoring=scoring,
        )
    return _profile_attribute_heuristic_components()


def _profile_attribute_combatants(
    archetypes: Sequence[ProfileAttributeWeightArchetype],
    weapon_profiles: Sequence[WeaponProfile],
) -> tuple[Combatant, ...]:
    return tuple(
        _combatant_from_stat_block(
            archetype.stat_block,
            label=archetype.label,
            default_weapon=_metadata_weapon_by_name(weapon_profiles, archetype.weapon_name),
            target_weight=archetype.target_weight,
        )
        for archetype in archetypes
    )


def _profile_attribute_contexts(weapon: WeaponProfile) -> list[dict[str, Any]]:
    contexts = _overall_range_contexts(weapon)
    if contexts:
        return contexts
    return _range_contexts(weapon, best_only=True)


def _profile_attribute_weapon_with_bonus_ammo(
    weapon: WeaponProfile,
    ammo: str | None,
) -> WeaponProfile:
    return weapon_with_bonus_ammo(weapon, ammo)


def _profile_attribute_combatant_with_outcome(
    combatant: Combatant,
    outcome: ProfileAttributeWeightOutcome,
) -> Combatant:
    outcome_applies = _profile_attribute_outcome_applies_to_weapon(
        outcome,
        combatant.default_weapon,
    )
    if not outcome_applies:
        return combatant
    row = dict(combatant.row)
    if outcome.bs is not None:
        row["bs"] = int(outcome.bs)
    if outcome.cc is not None:
        row["cc"] = int(outcome.cc)
    if outcome.ph is not None:
        row["ph"] = int(outcome.ph)
    if outcome.wip is not None:
        row["wip"] = int(outcome.wip)
    if outcome.arm is not None:
        row["arm"] = int(outcome.arm)
    if outcome.wounds is not None:
        row["w"] = int(outcome.wounds)
    if outcome.skills:
        row["skill_names_json"] = compact_json([*_json_names(row, "skill_names_json"), *outcome.skills])
    if outcome.equipment:
        row["equipment_names_json"] = compact_json([*_json_names(row, "equipment_names_json"), *outcome.equipment])
    weapon = _profile_attribute_weapon_with_bonus_ammo(combatant.default_weapon, outcome.bonus_ammo)
    return replace(
        combatant,
        row=row,
        profile=profile_from_row(row, cover_save_mod=combatant.profile.cover_save_mod),
        default_weapon=weapon,
        traits=_normalized_traits(row),
    )


def _profile_attribute_outcome_applies_to_weapon(
    outcome: ProfileAttributeWeightOutcome,
    weapon: WeaponProfile | None,
) -> bool:
    scope = str(outcome.weapon_scope or "any").casefold()
    is_cc = bool(weapon and weapon.is_cc)
    if scope == "any":
        return True
    if scope == "cc":
        return is_cc
    if scope == "non_cc":
        return bool(weapon) and not is_cc
    if scope == "attack_ph":
        return bool(weapon) and attack_attribute_for_weapon(weapon) == "ph"
    if scope == "attack_wip":
        return bool(weapon) and attack_attribute_for_weapon(weapon) == "wip"
    if scope.startswith("attack_"):
        _, _, attribute = scope.partition("_")
        return bool(weapon) and attack_attribute_for_weapon(weapon) == attribute
    raise ValueError(f"unknown profile attribute outcome weapon_scope: {outcome.weapon_scope}")


def _profile_attribute_side_profile(
    side: SideInput,
    *,
    save_mod: int,
) -> SideInput:
    if save_mod == 0:
        return side
    return replace(side, profile=replace(side.profile, other_save_mod=side.profile.other_save_mod + save_mod))


def _profile_attribute_sides_with_outcome(
    active: SideInput,
    reactive: SideInput,
    *,
    scored_side: str,
    outcome: ProfileAttributeWeightOutcome,
) -> tuple[SideInput, SideInput]:
    subject_is_active = scored_side == "active"
    subject_side = active if subject_is_active else reactive
    outcome_applies = _profile_attribute_outcome_applies_to_weapon(
        outcome,
        subject_side.weapon,
    )
    active_success_mod = (outcome.self_success_mod if subject_is_active else outcome.enemy_success_mod) if outcome_applies else 0
    reactive_success_mod = (
        (outcome.enemy_success_mod if subject_is_active else outcome.self_success_mod) if outcome_applies else 0
    )
    active_burst_bonus = outcome.burst_bonus if outcome_applies and subject_is_active else 0
    reactive_burst_bonus = outcome.burst_bonus if outcome_applies and not subject_is_active else 0
    active_special_bonus = outcome.special_dice_bonus if outcome_applies and subject_is_active else 0
    reactive_special_bonus = outcome.special_dice_bonus if outcome_applies and not subject_is_active else 0
    active_save_mod = (outcome.self_save_mod if subject_is_active else outcome.enemy_save_mod) if outcome_applies else 0
    reactive_save_mod = (outcome.enemy_save_mod if subject_is_active else outcome.self_save_mod) if outcome_applies else 0

    active = replace(
        active,
        burst=max(0, active.burst + active_burst_bonus),
        special_dice=max(0, active.special_dice + active_special_bonus),
        success_value=active.success_value + active_success_mod,
    )
    reactive = replace(
        reactive,
        burst=max(0, reactive.burst + reactive_burst_bonus),
        special_dice=max(0, reactive.special_dice + reactive_special_bonus),
        success_value=reactive.success_value + reactive_success_mod,
    )
    return (
        _profile_attribute_side_profile(active, save_mod=active_save_mod),
        _profile_attribute_side_profile(reactive, save_mod=reactive_save_mod),
    )


def _profile_attribute_metrics_for_result(
    result: FirefightResult,
    *,
    scored_side: str,
    subject_wounds: int,
    target_wounds: int,
) -> dict[str, float]:
    threshold = max(1, min(target_wounds, max(result.active_wound_distribution)))
    if scored_side == "active":
        subject_distribution = result.active_wound_distribution
        opponent_distribution = result.reactive_wound_distribution
        fight_win = sum(
            probability
            for (subject_wounds, opponent_wounds), probability in result.joint_wound_distribution.items()
            if subject_wounds > opponent_wounds
        )
        face_to_face_win = result.active_win_probability
    else:
        subject_distribution = result.reactive_wound_distribution
        opponent_distribution = result.active_wound_distribution
        fight_win = sum(
            probability
            for (opponent_wounds, subject_wounds), probability in result.joint_wound_distribution.items()
            if subject_wounds > opponent_wounds
        )
        face_to_face_win = result.reactive_win_probability
    incoming_expected_wounds = sum(wounds * probability for wounds, probability in opponent_distribution.items())
    wound_capacity = max(1, subject_wounds)
    return {
        "fight_win_probability": fight_win,
        "kill_probability": sum(probability for wounds, probability in subject_distribution.items() if wounds >= threshold),
        "low_order_wounds_per_order": (
            sum(wounds * probability for wounds, probability in subject_distribution.items()) / result.orders
        ),
        "survival_capacity": max(0.0, wound_capacity - incoming_expected_wounds) / wound_capacity,
        "face_to_face_win_probability": face_to_face_win,
        "opponent_wounds_per_order": (incoming_expected_wounds / result.orders),
    }


def _profile_attribute_metrics_for_outcome(
    subject: Combatant,
    opponents: Sequence[Combatant],
    *,
    subject_is_active: bool,
    outcome: ProfileAttributeWeightOutcome,
    weapon_categories: Sequence[WeaponCategory] | None,
    scoring_weights: Mapping[str, float],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    partial_cover_probability: float,
    combat_rules: Mapping[str, float],
) -> dict[str, Any]:
    modified_subject = _profile_attribute_combatant_with_outcome(subject, outcome)
    weapon = modified_subject.default_weapon
    category_matches = _weapon_category_matches_for(weapon, weapon_categories)
    mode = "active" if subject_is_active else "aro"
    totals = {key: 0.0 for key in PROFILE_ATTRIBUTE_METRIC_KEYS}
    total_weight = 0.0
    scenario_count = 0
    fallback_count = 0
    for context in _profile_attribute_contexts(weapon):
        context_weight = max(0.0, _range_weight_for_context(context, scoring_weights))
        for opponent in opponents:
            target_weight = _target_weight_for_weapon(opponent, category_matches, mode=mode)
            weight = context_weight * target_weight
            if weight <= 0.0:
                continue
            for (
                active_side,
                reactive_side,
                first_active_side,
                first_reactive_side,
                scored_side,
                cover_weight,
                holoprojector_nullified_sides,
            ) in _scenario_side_variants(
                main=modified_subject,
                target=opponent,
                weapon=weapon,
                target_weapon=opponent.default_weapon,
                range_context=context,
                main_is_active=subject_is_active,
                orders=orders,
                partial_cover_probability=partial_cover_probability,
                combat_rules=combat_rules,
            ):
                active_side, reactive_side = _profile_attribute_sides_with_outcome(
                    active_side,
                    reactive_side,
                    scored_side=scored_side,
                    outcome=outcome,
                )
                first_active_side, first_reactive_side = _profile_attribute_sides_with_outcome(
                    first_active_side,
                    first_reactive_side,
                    scored_side=scored_side,
                    outcome=outcome,
                )
                result, fallback = _evaluate_scenario_result(
                    active_side,
                    reactive_side,
                    first_active=first_active_side,
                    first_reactive=first_reactive_side,
                    holoprojector_nullified_sides=holoprojector_nullified_sides,
                    holoprojector_wrong_target_probability=combat_rules[
                        "holoprojector_wrong_target_probability"
                    ],
                    orders=orders,
                    max_bucket=max_bucket,
                    exact_combination_budget=exact_combination_budget,
                )
                subject_wounds = active_side.profile.wounds if scored_side == "active" else reactive_side.profile.wounds
                target_wounds = reactive_side.profile.wounds if scored_side == "active" else active_side.profile.wounds
                metrics = _profile_attribute_metrics_for_result(
                    result,
                    scored_side=scored_side,
                    subject_wounds=subject_wounds,
                    target_wounds=target_wounds,
                )
                scenario_weight = weight * cover_weight
                for key in PROFILE_ATTRIBUTE_METRIC_KEYS:
                    totals[key] += metrics[key] * scenario_weight
                total_weight += scenario_weight
                scenario_count += 1
                fallback_count += int(fallback)
    if total_weight <= 0.0:
        averaged = {key: 0.0 for key in PROFILE_ATTRIBUTE_METRIC_KEYS}
    else:
        averaged = {key: totals[key] / total_weight for key in PROFILE_ATTRIBUTE_METRIC_KEYS}
    averaged["target_weight_total"] = total_weight
    averaged["scenario_count"] = scenario_count
    averaged["fallback_count"] = fallback_count
    return averaged


def _profile_attribute_metrics_with_heuristic(
    metrics: Mapping[str, Any],
    *,
    component_weights: Mapping[str, float],
) -> dict[str, Any]:
    adjusted = dict(metrics)
    fight_win_delta = float(component_weights.get("fight_win", 0.0)) / 100.0
    kill_delta = float(component_weights.get("kill", 0.0)) / 100.0
    low_order_wounds_delta = float(component_weights.get("low_order_wounds", 0.0)) / 100.0
    survival_delta = float(component_weights.get("survival", 0.0)) / 100.0
    adjusted["fight_win_probability"] = _clamp_profile_attribute_weight(
        float(metrics.get("fight_win_probability", 0.0)) + fight_win_delta,
        0.0,
        1.0,
    )
    adjusted["face_to_face_win_probability"] = _clamp_profile_attribute_weight(
        float(metrics.get("face_to_face_win_probability", 0.0)) + fight_win_delta,
        0.0,
        1.0,
    )
    adjusted["kill_probability"] = _clamp_profile_attribute_weight(
        float(metrics.get("kill_probability", 0.0)) + kill_delta,
        0.0,
        1.0,
    )
    adjusted["low_order_wounds_per_order"] = max(
        0.0,
        float(metrics.get("low_order_wounds_per_order", 0.0)) + low_order_wounds_delta,
    )
    adjusted["survival_capacity"] = _clamp_profile_attribute_weight(
        float(metrics.get("survival_capacity", 0.0)) + survival_delta,
        0.0,
        1.0,
    )
    adjusted["opponent_wounds_per_order"] = max(
        0.0,
        float(metrics.get("opponent_wounds_per_order", 0.0)) - survival_delta,
    )
    adjusted["profile_attribute_heuristic_weight"] = float(component_weights.get("heuristic_weight", 0.0))
    return adjusted


def _profile_attribute_metrics_for_feature(
    baseline_metrics: Mapping[str, Any],
    subject: Combatant,
    opponents: Sequence[Combatant],
    *,
    subject_is_active: bool,
    feature: ProfileAttributeWeightFeature,
    weapon_categories: Sequence[WeaponCategory] | None,
    scoring_weights: Mapping[str, float],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    partial_cover_probability: float,
    combat_rules: Mapping[str, float],
    heuristic_scoring: Mapping[str, float],
) -> dict[str, Any]:
    probability_total = sum(max(0.0, float(outcome.probability)) for outcome in feature.outcomes)
    if probability_total > 1.000001:
        raise ValueError(f"profile attribute feature {feature.key!r} outcomes exceed probability 1")
    combined = {key: float(baseline_metrics[key]) * max(0.0, 1.0 - probability_total) for key in PROFILE_ATTRIBUTE_METRIC_KEYS}
    scenario_count = int(baseline_metrics.get("scenario_count", 0))
    fallback_count = 0
    for outcome in feature.outcomes:
        probability = max(0.0, float(outcome.probability))
        if probability <= 0.0:
            continue
        metrics = _profile_attribute_metrics_for_outcome(
            subject,
            opponents,
            subject_is_active=subject_is_active,
            outcome=outcome,
            weapon_categories=weapon_categories,
            scoring_weights=scoring_weights,
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
            partial_cover_probability=partial_cover_probability,
            combat_rules=combat_rules,
        )
        for key in PROFILE_ATTRIBUTE_METRIC_KEYS:
            combined[key] += float(metrics[key]) * probability
        scenario_count += int(metrics.get("scenario_count", 0))
        fallback_count += int(metrics.get("fallback_count", 0))
    combined["target_weight_total"] = baseline_metrics.get("target_weight_total", 0.0)
    combined["scenario_count"] = scenario_count
    combined["fallback_count"] = fallback_count
    if feature.heuristic:
        subject_role = "active" if subject_is_active else "reactive"
        heuristic_component_weights = _profile_attribute_heuristic_component_weights(
            feature,
            subject,
            subject_role=subject_role,
            scoring=heuristic_scoring,
        )
        combined = _profile_attribute_metrics_with_heuristic(
            combined,
            component_weights=heuristic_component_weights,
        )
    return combined


def _profile_attribute_weight_record(
    *,
    feature_index: int,
    feature: ProfileAttributeWeightFeature,
    subject: Combatant,
    subject_role: str,
    baseline_metrics: Mapping[str, Any],
    modified_metrics: Mapping[str, Any],
    component_weights: Mapping[str, float],
    feature_score_multipliers: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    score_multiplier = max(
        0.0,
        min(1.0, float((feature_score_multipliers or {}).get(feature.key, 1.0))),
    )
    fight_win_delta = float(modified_metrics["fight_win_probability"]) - float(baseline_metrics["fight_win_probability"])
    kill_delta = float(modified_metrics["kill_probability"]) - float(baseline_metrics["kill_probability"])
    low_order_wounds_delta = float(modified_metrics["low_order_wounds_per_order"]) - float(
        baseline_metrics["low_order_wounds_per_order"]
    )
    survival_delta = float(modified_metrics["survival_capacity"]) - float(baseline_metrics["survival_capacity"])
    fight_win_weight = 100.0 * fight_win_delta * score_multiplier
    kill_weight = 100.0 * kill_delta * score_multiplier
    low_order_wounds_weight = 100.0 * low_order_wounds_delta * score_multiplier
    survival_weight = 100.0 * survival_delta * score_multiplier
    score_weight = (
        (float(component_weights["fight_win"]) * fight_win_weight)
        + (float(component_weights["kill"]) * kill_weight)
        + (float(component_weights["low_order_wounds"]) * low_order_wounds_weight)
        + (float(component_weights["survival"]) * survival_weight)
    )
    return {
        "feature_index": feature_index,
        "feature_key": feature.key,
        "feature_label": feature.label,
        "feature_type": feature.feature_type,
        "feature_value": feature.value,
        "subject_role": subject_role,
        "subject": subject.label,
        "subject_weapon": subject.default_weapon.display_name,
        "subject_bs": _to_int(subject.row.get("bs")),
        "subject_cc": _to_int(subject.row.get("cc")),
        "subject_ph": _to_int(subject.row.get("ph")),
        "subject_wip": _to_int(subject.row.get("wip")),
        "subject_arm": _to_int(subject.row.get("arm")),
        "subject_bts": _to_int(subject.row.get("bts")),
        "subject_wounds": _to_int(subject.row.get("w")),
        "heuristic_weight": modified_metrics.get("profile_attribute_heuristic_weight"),
        "feature_score_multiplier": score_multiplier,
        "baseline_fight_win_probability": baseline_metrics["fight_win_probability"],
        "modified_fight_win_probability": modified_metrics["fight_win_probability"],
        "fight_win_delta": fight_win_delta,
        "fight_win_weight": fight_win_weight,
        "baseline_kill_probability": baseline_metrics["kill_probability"],
        "modified_kill_probability": modified_metrics["kill_probability"],
        "kill_delta": kill_delta,
        "kill_weight": kill_weight,
        "baseline_low_order_wounds_per_order": baseline_metrics["low_order_wounds_per_order"],
        "modified_low_order_wounds_per_order": modified_metrics["low_order_wounds_per_order"],
        "low_order_wounds_delta": low_order_wounds_delta,
        "low_order_wounds_weight": low_order_wounds_weight,
        "baseline_survival_capacity": baseline_metrics["survival_capacity"],
        "modified_survival_capacity": modified_metrics["survival_capacity"],
        "survival_delta": survival_delta,
        "survival_weight": survival_weight,
        "score_weight": score_weight,
        "total_weight": score_weight,
        "baseline_face_to_face_win_probability": baseline_metrics["face_to_face_win_probability"],
        "modified_face_to_face_win_probability": modified_metrics["face_to_face_win_probability"],
        "baseline_opponent_wounds_per_order": baseline_metrics["opponent_wounds_per_order"],
        "modified_opponent_wounds_per_order": modified_metrics["opponent_wounds_per_order"],
        "target_weight_total": baseline_metrics.get("target_weight_total", 0.0),
        "scenario_count": baseline_metrics.get("scenario_count", 0),
        "feature_scenario_count": modified_metrics.get("scenario_count", 0),
        "fallback_count": modified_metrics.get("fallback_count", 0),
    }


def build_profile_attribute_weight_records(
    metadata: Mapping[str, Any],
    *,
    active_archetypes: Sequence[ProfileAttributeWeightArchetype] | None = None,
    reactive_archetypes: Sequence[ProfileAttributeWeightArchetype] | None = None,
    features: Sequence[ProfileAttributeWeightFeature] | None = None,
    weapon_categories: Sequence[WeaponCategory] | None = None,
    orders: int | None = None,
    max_bucket: int = 3,
    exact_combination_budget: int | None = None,
    weapon_scoring_weights: Mapping[str, float] | None = None,
    component_weights: Mapping[str, float] | None = None,
    partial_cover_probability: float | None = None,
    feature_score_multipliers: Mapping[str, float] | None = None,
) -> list[dict[str, Any]]:
    config = load_profile_attribute_weight_config()
    resolved_orders = _profile_attribute_configured_orders(config) if orders is None else orders
    resolved_exact_combination_budget = (
        int(config["exact_combination_budget"]) if exact_combination_budget is None else exact_combination_budget
    )
    scoring_weights = _resolve_weapon_scoring_weights(weapon_scoring_weights)
    resolved_component_weights = _resolve_profile_attribute_component_weights(component_weights)
    resolved_feature_score_multipliers = _resolve_profile_attribute_feature_score_multipliers(
        feature_score_multipliers,
        config=config,
    )
    resolved_heuristic_scoring = _profile_attribute_reconstitution_scoring(config)
    resolved_partial_cover_probability = (
        _profile_attribute_configured_partial_cover_probability(config)
        if partial_cover_probability is None
        else _clamp_probability(partial_cover_probability)
    )
    resolved_combat_rules = _profile_attribute_configured_combat_rules(config)
    weapon_profiles = [weapon for weapon in weapon_profiles_from_metadata(metadata) if not is_hacking_program(weapon)]
    active_combatants = _profile_attribute_combatants(
        active_archetypes or default_profile_attribute_active_archetypes(),
        weapon_profiles,
    )
    reactive_combatants = _profile_attribute_combatants(
        reactive_archetypes or default_profile_attribute_reactive_archetypes(),
        weapon_profiles,
    )
    resolved_features = tuple(features or default_profile_attribute_weight_features())
    records: list[dict[str, Any]] = []
    for subject_role, subjects, opponents, subject_is_active in (
        ("active", active_combatants, reactive_combatants, True),
        ("reactive", reactive_combatants, active_combatants, False),
    ):
        for subject in subjects:
            baseline_metrics = _profile_attribute_metrics_for_outcome(
                subject,
                opponents,
                subject_is_active=subject_is_active,
                outcome=ProfileAttributeWeightOutcome(),
                weapon_categories=weapon_categories,
                scoring_weights=scoring_weights,
                orders=resolved_orders,
                max_bucket=max_bucket,
                exact_combination_budget=resolved_exact_combination_budget,
                partial_cover_probability=resolved_partial_cover_probability,
                combat_rules=resolved_combat_rules,
            )
            for feature_index, feature in enumerate(resolved_features):
                modified_metrics = _profile_attribute_metrics_for_feature(
                    baseline_metrics,
                    subject,
                    opponents,
                    subject_is_active=subject_is_active,
                    feature=feature,
                    weapon_categories=weapon_categories,
                    scoring_weights=scoring_weights,
                    orders=resolved_orders,
                    max_bucket=max_bucket,
                    exact_combination_budget=resolved_exact_combination_budget,
                    partial_cover_probability=resolved_partial_cover_probability,
                    combat_rules=resolved_combat_rules,
                    heuristic_scoring=resolved_heuristic_scoring,
                )
                records.append(
                    _profile_attribute_weight_record(
                        feature_index=feature_index,
                        feature=feature,
                        subject=subject,
                        subject_role=subject_role,
                        baseline_metrics=baseline_metrics,
                        modified_metrics=modified_metrics,
                        component_weights=resolved_component_weights,
                        feature_score_multipliers=resolved_feature_score_multipliers,
                    )
                )
    return records


def build_profile_attribute_weight_summary_records(
    records: Sequence[Mapping[str, Any]],
    *,
    component_weights: Mapping[str, float] | None = None,
    include_role_breakdowns: bool = True,
) -> list[dict[str, Any]]:
    resolved_component_weights = _resolve_profile_attribute_component_weights(component_weights)
    grouped: dict[tuple[str, str], list[Mapping[str, Any]]] = {}
    for record in records:
        feature_key = str(record.get("feature_key") or "")
        if not feature_key:
            continue
        grouped.setdefault((feature_key, "all"), []).append(record)
        if include_role_breakdowns:
            grouped.setdefault((feature_key, str(record.get("subject_role") or "")), []).append(record)

    summaries: list[dict[str, Any]] = []
    role_order = {"all": 0, "active": 1, "reactive": 2}
    for (feature_key, subject_role), rows in sorted(
        grouped.items(),
        key=lambda item: (
            min(_to_int(row.get("feature_index"), 0) or 0 for row in item[1]),
            role_order.get(item[0][1], 99),
            item[0][1],
        ),
    ):
        first = rows[0]
        fight_win_weight = _mean_number(rows, "fight_win_weight") or 0.0
        kill_weight = _mean_number(rows, "kill_weight") or 0.0
        low_order_wounds_weight = _mean_number(rows, "low_order_wounds_weight") or 0.0
        survival_weight = _mean_number(rows, "survival_weight") or 0.0
        score_weight = (
            (resolved_component_weights["fight_win"] * fight_win_weight)
            + (resolved_component_weights["kill"] * kill_weight)
            + (resolved_component_weights["low_order_wounds"] * low_order_wounds_weight)
            + (resolved_component_weights["survival"] * survival_weight)
        )
        summaries.append(
            {
                "feature_index": first.get("feature_index"),
                "feature_key": feature_key,
                "feature_label": first.get("feature_label"),
                "feature_type": first.get("feature_type"),
                "feature_value": first.get("feature_value"),
                "subject_role": subject_role,
                "profile_count": len(rows),
                "heuristic_weight": _mean_number(rows, "heuristic_weight"),
                "feature_score_multiplier": _mean_number(rows, "feature_score_multiplier") or 1.0,
                "fight_win_weight": fight_win_weight,
                "kill_weight": kill_weight,
                "low_order_wounds_weight": low_order_wounds_weight,
                "survival_weight": survival_weight,
                "score_weight": score_weight,
                "total_weight": score_weight,
                "fight_win_delta": _mean_number(rows, "fight_win_delta") or 0.0,
                "kill_delta": _mean_number(rows, "kill_delta") or 0.0,
                "low_order_wounds_delta": _mean_number(rows, "low_order_wounds_delta") or 0.0,
                "survival_delta": _mean_number(rows, "survival_delta") or 0.0,
                "baseline_fight_win_probability": (_mean_number(rows, "baseline_fight_win_probability") or 0.0),
                "modified_fight_win_probability": (_mean_number(rows, "modified_fight_win_probability") or 0.0),
                "baseline_kill_probability": _mean_number(rows, "baseline_kill_probability") or 0.0,
                "modified_kill_probability": _mean_number(rows, "modified_kill_probability") or 0.0,
                "baseline_low_order_wounds_per_order": (_mean_number(rows, "baseline_low_order_wounds_per_order") or 0.0),
                "modified_low_order_wounds_per_order": (_mean_number(rows, "modified_low_order_wounds_per_order") or 0.0),
                "baseline_survival_capacity": _mean_number(rows, "baseline_survival_capacity") or 0.0,
                "modified_survival_capacity": _mean_number(rows, "modified_survival_capacity") or 0.0,
            }
        )
    return summaries


def normalize_profile_attribute_weight_summary_records(
    records: Sequence[Mapping[str, Any]],
    *,
    role_column: str = "subject_role",
    scale_max: float | None = None,
) -> list[dict[str, Any]]:
    resolved_scale_max = _profile_attribute_configured_normalization_max() if scale_max is None else float(scale_max)
    normalized_records = [dict(record) for record in records]
    score_columns = (
        "fight_win_weight",
        "kill_weight",
        "low_order_wounds_weight",
        "survival_weight",
        "score_weight",
    )
    records_by_role: dict[str, list[dict[str, Any]]] = {}
    for record in normalized_records:
        records_by_role.setdefault(str(record.get(role_column) or ""), []).append(record)

    for rows in records_by_role.values():
        maxima = {
            column: max(
                (max(0.0, float(value)) for row in rows if (value := _to_float(row.get(column))) is not None),
                default=0.0,
            )
            for column in score_columns
        }
        for row in rows:
            for column in score_columns:
                output_column = column.replace("_weight", "_normalized_0_10")
                value = _to_float(row.get(column)) or 0.0
                maximum = maxima[column]
                row[output_column] = (
                    0.0 if maximum <= 0.0 else max(0.0, min(resolved_scale_max, (resolved_scale_max * value / maximum)))
                )
            row["total_normalized_0_10"] = row.get("score_normalized_0_10", 0.0)
    return normalized_records


PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE = 12


PROFILE_ATTRIBUTE_ROLE_SORT_ORDER = {"all": 0, "active": 1, "reactive": 2}


def _profile_attribute_summary_display_records(
    records: Sequence[Mapping[str, Any]],
    *,
    score_column_label: str,
) -> list[dict[str, Any]]:
    return [
        {
            "Feature Index": record.get("feature_index"),
            "Role": record.get("subject_role"),
            "Feature": record.get("feature_label"),
            score_column_label: record.get("score_normalized_0_10"),
            "Type": record.get("feature_type"),
            "Value": record.get("feature_value"),
            "Profiles": record.get("profile_count"),
            "Heuristic": record.get("heuristic_weight"),
            "Multiplier": record.get("feature_score_multiplier"),
            "Fight Win 0-10": record.get("fight_win_normalized_0_10"),
            "Kill 0-10": record.get("kill_normalized_0_10"),
            "Wounds/Order 0-10": record.get("low_order_wounds_normalized_0_10"),
            "Survive 0-10": record.get("survival_normalized_0_10"),
            "Score Weight": record.get("score_weight"),
            "Fight Win Weight": record.get("fight_win_weight"),
            "Kill Weight": record.get("kill_weight"),
            "Wounds/Order Weight": record.get("low_order_wounds_weight"),
            "Survival Weight": record.get("survival_weight"),
            "Fight Win Delta": record.get("fight_win_delta"),
            "Kill Delta": record.get("kill_delta"),
            "Wounds/Order Delta": record.get("low_order_wounds_delta"),
            "Survival Delta": record.get("survival_delta"),
            "Baseline Fight Win": record.get("baseline_fight_win_probability"),
            "Modified Fight Win": record.get("modified_fight_win_probability"),
            "Baseline Kill": record.get("baseline_kill_probability"),
            "Modified Kill": record.get("modified_kill_probability"),
            "Baseline Wounds/Order": record.get("baseline_low_order_wounds_per_order"),
            "Modified Wounds/Order": record.get("modified_low_order_wounds_per_order"),
            "Baseline Survival": record.get("baseline_survival_capacity"),
            "Modified Survival": record.get("modified_survival_capacity"),
        }
        for record in records
    ]


def _profile_attribute_top_weight_records(
    summary_records: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    display_records = _profile_attribute_summary_display_records(
        summary_records,
        score_column_label="Score 0-10",
    )
    output: list[dict[str, Any]] = []
    roles = sorted(
        {str(record.get("Role") or "") for record in display_records},
        key=lambda role: (PROFILE_ATTRIBUTE_ROLE_SORT_ORDER.get(role, 99), role),
    )
    for role in roles:
        role_records = [record for record in display_records if str(record.get("Role") or "") == role]
        output.extend(
            sorted(
                role_records,
                key=lambda record: float(record.get("Score 0-10") or 0.0),
                reverse=True,
            )[:PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE]
        )
    for record in output:
        record["Raw Score Weight"] = record.pop("Score Weight")
        record.pop("Feature Index", None)
        record.pop("Profiles", None)
        record.pop("Fight Win Weight", None)
        record.pop("Kill Weight", None)
        record.pop("Wounds/Order Weight", None)
        record.pop("Survival Weight", None)
        record.pop("Baseline Fight Win", None)
        record.pop("Modified Fight Win", None)
        record.pop("Baseline Kill", None)
        record.pop("Modified Kill", None)
        record.pop("Baseline Wounds/Order", None)
        record.pop("Modified Wounds/Order", None)
        record.pop("Baseline Survival", None)
        record.pop("Modified Survival", None)
    columns = (
        "Role",
        "Feature",
        "Score 0-10",
        "Type",
        "Value",
        "Heuristic",
        "Multiplier",
        "Fight Win 0-10",
        "Kill 0-10",
        "Wounds/Order 0-10",
        "Survive 0-10",
        "Raw Score Weight",
        "Fight Win Delta",
        "Kill Delta",
        "Wounds/Order Delta",
        "Survival Delta",
    )
    return [{column: record.get(column) for column in columns} for record in output]


def _profile_attribute_detail_display_records(
    records: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    return [
        {
            "Role": record.get("subject_role"),
            "Subject": record.get("subject"),
            "Weapon": record.get("subject_weapon"),
            "Feature": record.get("feature_label"),
            "Score Weight": record.get("score_weight"),
            "Type": record.get("feature_type"),
            "BS": record.get("subject_bs"),
            "CC": record.get("subject_cc"),
            "ARM": record.get("subject_arm"),
            "BTS": record.get("subject_bts"),
            "Wounds": record.get("subject_wounds"),
            "Heuristic Weight": record.get("heuristic_weight"),
            "Multiplier": record.get("feature_score_multiplier"),
            "Fight Win Weight": record.get("fight_win_weight"),
            "Kill Weight": record.get("kill_weight"),
            "Wounds/Order Weight": record.get("low_order_wounds_weight"),
            "Survival Weight": record.get("survival_weight"),
            "Fight Win Delta": record.get("fight_win_delta"),
            "Kill Delta": record.get("kill_delta"),
            "Wounds/Order Delta": record.get("low_order_wounds_delta"),
            "Survival Delta": record.get("survival_delta"),
            "Opponent Wounds Baseline": record.get("baseline_opponent_wounds_per_order"),
            "Opponent Wounds Modified": record.get("modified_opponent_wounds_per_order"),
            "Survival Baseline": record.get("baseline_survival_capacity"),
            "Survival Modified": record.get("modified_survival_capacity"),
            "Scenarios": record.get("feature_scenario_count"),
            "Fallbacks": record.get("fallback_count"),
        }
        for record in records
    ]


def _profile_attribute_assumption_records(
    *,
    generated_at: str,
    metadata_path: Path,
    config_path: Path,
    config: Mapping[str, Any],
    feature_count: int,
    detail_count: int,
    summary_count: int,
    active_archetypes: Sequence[ProfileAttributeWeightArchetype],
    reactive_archetypes: Sequence[ProfileAttributeWeightArchetype],
) -> list[dict[str, Any]]:
    component_weights = config["score_component_weights"]
    feature_multipliers = config["feature_score_multipliers"]
    rows: list[dict[str, Any]] = [
        {"Kind": "Configuration", "Field": "Generated At", "Value": generated_at},
        {"Kind": "Configuration", "Field": "Source Metadata", "Value": str(metadata_path)},
        {"Kind": "Configuration", "Field": "Config", "Value": str(config_path)},
        {
            "Kind": "Configuration",
            "Field": "Exact Combination Budget",
            "Value": config["exact_combination_budget"],
        },
        {"Kind": "Configuration", "Field": "Combat Orders", "Value": config["combat_orders"]},
        {
            "Kind": "Configuration",
            "Field": "Normalization Max",
            "Value": config["normalization_max"],
        },
        {
            "Kind": "Configuration",
            "Field": "Partial Cover Probability",
            "Value": config["partial_cover_probability"],
        },
        {
            "Kind": "Configuration",
            "Field": "Triangulated Fire Score Multiplier",
            "Value": feature_multipliers.get("triangulated_fire"),
        },
        {"Kind": "Configuration", "Field": "Feature Count", "Value": feature_count},
        {"Kind": "Configuration", "Field": "Detail Rows", "Value": detail_count},
        {"Kind": "Configuration", "Field": "Summary Rows", "Value": summary_count},
        {
            "Kind": "Configuration",
            "Field": "Fight Win Component Weight",
            "Value": component_weights["fight_win"],
        },
        {
            "Kind": "Configuration",
            "Field": "Kill Component Weight",
            "Value": component_weights["kill"],
        },
        {
            "Kind": "Configuration",
            "Field": "Low Orders Component Weight",
            "Value": component_weights["low_order_wounds"],
        },
        {
            "Kind": "Configuration",
            "Field": "Survival Component Weight",
            "Value": component_weights["survival"],
        },
    ]
    for archetype in [*active_archetypes, *reactive_archetypes]:
        stat_block = archetype.stat_block
        rows.append(
            {
                "Kind": "Archetype",
                "Field": archetype.label,
                "Role": archetype.role,
                "Unit Type": stat_block.unit_type,
                "Weapon": archetype.weapon_name,
                "BS": stat_block.bs,
                "CC": stat_block.cc,
                "ARM": stat_block.arm,
                "BTS": stat_block.bts,
                "VITA/STR": stat_block.wounds,
                "Skills": ", ".join(stat_block.skills) or None,
                "Equipment": ", ".join(stat_block.equipment) or None,
            }
        )
    columns = (
        "Kind",
        "Field",
        "Value",
        "Role",
        "Unit Type",
        "Weapon",
        "BS",
        "CC",
        "ARM",
        "BTS",
        "VITA/STR",
        "Skills",
        "Equipment",
    )
    return [{column: row.get(column) for column in columns} for row in rows]


def _profile_attribute_write_excel(
    path: Path,
    *,
    top_records: Sequence[Mapping[str, Any]],
    summary_records: Sequence[Mapping[str, Any]],
    detail_records: Sequence[Mapping[str, Any]],
    assumption_records: Sequence[Mapping[str, Any]],
) -> None:
    import pandas as pd

    temp_path = _excel_temp_path(path)
    sheets = (
        ("Top Weights", top_records),
        ("Role Summary", summary_records),
        ("Profile Detail", detail_records),
        ("Assumptions", assumption_records),
    )
    with pd.ExcelWriter(temp_path, engine="openpyxl") as writer:
        for sheet_name, sheet_records in sheets:
            df = pd.DataFrame(sheet_records)
            _rounded_parquet_dataframe(df).to_excel(writer, sheet_name=sheet_name, index=False)
            _format_excel_worksheet(writer.sheets[sheet_name])
    _replace_generated_output(temp_path, path)


def _profile_attribute_json_safe(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    return value


def build_profile_attribute_weights_to_output(
    output_dir: Path,
    *,
    metadata_path: Path | None = None,
) -> ProfileAttributeWeightOutputSummary:
    resolved_metadata_path = metadata_path or output_dir.parent / "metadata_n5.json"
    config_path = default_profile_attribute_weight_config_path()
    try:
        metadata = json.loads(resolved_metadata_path.read_text(encoding="utf-8"))
        config = load_profile_attribute_weight_config(config_path)
        active_archetypes = default_profile_attribute_active_archetypes()
        reactive_archetypes = default_profile_attribute_reactive_archetypes()
        features = default_profile_attribute_weight_features()
        details = build_profile_attribute_weight_records(
            metadata,
            active_archetypes=active_archetypes,
            reactive_archetypes=reactive_archetypes,
            features=features,
        )
        summary = normalize_profile_attribute_weight_summary_records(
            build_profile_attribute_weight_summary_records(details),
        )
        generated_at = f"UTC {datetime.now(UTC).replace(tzinfo=None)}"
        assumption_records = _profile_attribute_assumption_records(
            generated_at=generated_at,
            metadata_path=resolved_metadata_path,
            config_path=config_path,
            config=config,
            feature_count=len(features),
            detail_count=len(details),
            summary_count=len(summary),
            active_archetypes=active_archetypes,
            reactive_archetypes=reactive_archetypes,
        )
        top_records = _profile_attribute_top_weight_records(summary)
        summary_records = _profile_attribute_summary_display_records(
            summary,
            score_column_label="Score 0-10",
        )
        detail_records = _profile_attribute_detail_display_records(details)
        output_dir.mkdir(parents=True, exist_ok=True)
        excel_path = output_dir / PROFILE_ATTRIBUTE_WEIGHTS_FILENAME
        data_path = output_dir / PROFILE_ATTRIBUTE_WEIGHTS_DATA_FILENAME
        data_temp_path = data_path.with_name(f".{data_path.name}.tmp")
        payload = {
            "generated_at": generated_at,
            "source_metadata": str(resolved_metadata_path),
            "profile_attribute_weight_config": str(config_path),
            "exact_combination_budget": config["exact_combination_budget"],
            "combat_orders": config["combat_orders"],
            "normalization_max": config["normalization_max"],
            "partial_cover_probability": config["partial_cover_probability"],
            "baseline_profile": config["baseline_profile"],
            "component_weights": config["score_component_weights"],
            "feature_score_multipliers": config["feature_score_multipliers"],
            "feature_count": len(features),
            "detail_count": len(details),
            "summary_count": len(summary),
            "active_archetypes": [asdict(archetype) for archetype in active_archetypes],
            "reactive_archetypes": [asdict(archetype) for archetype in reactive_archetypes],
            "features": [asdict(feature) for feature in features],
            "details": list(details),
            "summary": list(summary),
        }
        data_temp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, default=_profile_attribute_json_safe),
            encoding="utf-8",
        )
        _replace_generated_output(data_temp_path, data_path)
        _profile_attribute_write_excel(
            excel_path,
            top_records=top_records,
            summary_records=summary_records,
            detail_records=detail_records,
            assumption_records=assumption_records,
        )
        return ProfileAttributeWeightOutputSummary(
            ok=True,
            output_dir=output_dir,
            row_count=len(summary),
            detail_row_count=len(details),
            summary_row_count=len(summary),
            excel_path=excel_path,
            data_path=data_path,
        )
    except Exception as exc:
        return ProfileAttributeWeightOutputSummary(
            ok=False,
            output_dir=output_dir,
            row_count=0,
            errors=(str(exc),),
        )


__all__ = [
    "default_profile_attribute_weight_config_path",
    "_default_profile_attribute_weight_config",
    "load_profile_attribute_weight_config",
    "_validate_profile_attribute_weight_config",
    "_profile_attribute_baseline_profile",
    "_profile_attribute_configured_orders",
    "_profile_attribute_configured_normalization_max",
    "_profile_attribute_configured_partial_cover_probability",
    "_profile_attribute_reconstitution_scoring",
    "_resolve_profile_attribute_feature_score_multipliers",
    "default_profile_attribute_active_archetypes",
    "default_profile_attribute_reactive_archetypes",
    "_profile_attribute_stat_block",
    "_cc_outcome",
    "default_profile_attribute_weight_features",
    "PROFILE_ATTRIBUTE_METRIC_KEYS",
    "_resolve_profile_attribute_component_weights",
    "_clamp_profile_attribute_weight",
    "_profile_attribute_unit_type",
    "_profile_attribute_exposure_multiplier",
    "_profile_attribute_relevance_multiplier",
    "_profile_attribute_ap_immunity_cap",
    "_profile_attribute_arm_immunity_cap",
    "_profile_attribute_bts_immunity_cap",
    "_profile_attribute_enhanced_immunity_cap",
    "_profile_attribute_critical_immunity_cap",
    "_profile_attribute_continuous_immunity_cap",
    "_profile_attribute_immunity_ap_weight",
    "_profile_attribute_immunity_arm_weight",
    "_profile_attribute_immunity_bts_weight",
    "_profile_attribute_immunity_enhanced_weight",
    "_profile_attribute_immunity_critical_weight",
    "_profile_attribute_immunity_continuous_damage_weight",
    "_profile_attribute_immunity_weight",
    "_profile_attribute_heuristic_components",
    "_profile_attribute_roll_success",
    "_profile_attribute_recovered_value",
    "_profile_attribute_recovery_attempt_probability",
    "_profile_attribute_command_token_availability",
    "_profile_attribute_success_with_weighted_reroll",
    "_profile_attribute_target_reconstitution_components",
    "_profile_attribute_provider_reachability",
    "_profile_attribute_provider_components",
    "_profile_attribute_guts_utilities",
    "_profile_attribute_normal_guts_expected",
    "_profile_attribute_guts_components",
    "_profile_attribute_heuristic_component_weights",
    "_profile_attribute_combatants",
    "_profile_attribute_contexts",
    "_profile_attribute_weapon_with_bonus_ammo",
    "_profile_attribute_combatant_with_outcome",
    "_profile_attribute_outcome_applies_to_weapon",
    "_profile_attribute_side_profile",
    "_profile_attribute_sides_with_outcome",
    "_profile_attribute_metrics_for_result",
    "_profile_attribute_metrics_for_outcome",
    "_profile_attribute_metrics_with_heuristic",
    "_profile_attribute_metrics_for_feature",
    "_profile_attribute_weight_record",
    "build_profile_attribute_weight_records",
    "build_profile_attribute_weight_summary_records",
    "normalize_profile_attribute_weight_summary_records",
    "PROFILE_ATTRIBUTE_TOP_WEIGHT_COUNT_PER_ROLE",
    "PROFILE_ATTRIBUTE_ROLE_SORT_ORDER",
    "_profile_attribute_summary_display_records",
    "_profile_attribute_top_weight_records",
    "_profile_attribute_detail_display_records",
    "_profile_attribute_assumption_records",
    "_profile_attribute_write_excel",
    "_profile_attribute_json_safe",
    "build_profile_attribute_weights_to_output",
]
