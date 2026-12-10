"""Configurable probability branches shared by combat simulations."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import replace
from functools import cache

from ..display import normalize_display_text
from ..firefight import FighterProfile, SideInput, WeaponProfile
from ..weapon_analysis import (
    _to_int,
    is_comms_attack_weapon,
    is_reset_weapon,
    weapon_with_bonus_ammo,
)
from .models import (
    COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS,
    DEFAULT_COMBAT_RULES,
    Combatant,
)


def _clamp_probability(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def resolved_combat_rules(combat_rules: Mapping[str, float] | None = None) -> dict[str, float]:
    resolved = dict(DEFAULT_COMBAT_RULES)
    if combat_rules is None:
        return resolved
    for key, value in combat_rules.items():
        if key not in resolved:
            raise ValueError(f"unknown combat rule: {key}")
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"combat_rules.{key} must be a number")
        resolved[key] = _clamp_probability(float(value))
    for group in COMBAT_RULE_EXCLUSIVE_PROBABILITY_GROUPS:
        if sum(resolved[key] for key in group) > 1.0 + 1e-12:
            raise ValueError("combat_rules mutually exclusive probabilities must total at most 1: " + ", ".join(group))
    return resolved


def boolean_probability_options(probability: float) -> tuple[tuple[bool, float], ...]:
    enabled_probability = _clamp_probability(probability)
    options: list[tuple[bool, float]] = []
    if enabled_probability < 1.0:
        options.append((False, 1.0 - enabled_probability))
    if enabled_probability > 0.0:
        options.append((True, enabled_probability))
    return tuple(options) or ((False, 1.0),)


def cover_state_options(probability: float) -> tuple[tuple[bool, float], ...]:
    return tuple(boolean_probability_options(probability))


def _has_trait(traits: frozenset[str], text: str) -> bool:
    wanted = text.casefold()
    return any(wanted in trait for trait in traits)


@cache
def mimetism_mod(traits: frozenset[str]) -> int:
    for trait in traits:
        if "mimetism" not in trait:
            continue
        match = re.search(r"-\s*(\d+)", trait)
        return -int(match.group(1)) if match else -3
    return 0


@cache
def msv_level(traits: frozenset[str]) -> int:
    level = 0
    for trait in traits:
        if "multispectral visor l3" in trait:
            level = max(level, 3)
        elif "multispectral visor l2" in trait:
            level = max(level, 2)
        elif "multispectral visor l1" in trait:
            level = max(level, 1)
    return level


@cache
def albedo_mod(traits: frozenset[str]) -> int:
    mods: list[int] = []
    for trait in traits:
        if "albedo" not in trait:
            continue
        match = re.search(r"-\s*(\d+)", trait)
        mods.append(-int(match.group(1)) if match else -6)
    return min(mods, default=0)


@cache
def visual_mod(attacker_traits: frozenset[str], target_traits: frozenset[str]) -> int:
    attacker_msv = msv_level(attacker_traits)
    mimetism = mimetism_mod(target_traits)
    if mimetism < 0:
        mimetism = min(0, mimetism + (3 * attacker_msv))
    sees_albedo = attacker_msv > 0 or _has_trait(attacker_traits, "Marksmanship")
    return mimetism + (albedo_mod(target_traits) if sees_albedo else 0)


def _has_exact_negative_trait(traits: frozenset[str], name: str, modifier: int) -> bool:
    pattern = re.compile(rf"^{re.escape(name)}\s*[\[(]\s*-\s*{modifier}\s*[\])]$")
    return any(pattern.search(trait.strip()) for trait in traits)


def _combatant_with_trait(combatant: Combatant, trait: str) -> Combatant:
    return replace(combatant, traits=frozenset((*combatant.traits, trait.casefold())))


def _combatant_without_trait(combatant: Combatant, trait_text: str) -> Combatant:
    wanted = trait_text.casefold()
    return replace(
        combatant,
        traits=frozenset(trait for trait in combatant.traits if wanted not in trait),
    )


def _weighted_trait_options(
    combatant: Combatant,
    weighted_traits: tuple[tuple[str, float], ...],
) -> tuple[tuple[Combatant, float], ...]:
    positive = tuple(
        (trait, _clamp_probability(probability))
        for trait, probability in weighted_traits
        if probability > 0.0
    )
    remaining = max(0.0, 1.0 - sum(probability for _, probability in positive))
    options: list[tuple[Combatant, float]] = []
    if remaining > 0.0:
        options.append((combatant, remaining))
    options.extend((_combatant_with_trait(combatant, trait), probability) for trait, probability in positive)
    return tuple(options) or ((combatant, 1.0),)


def _trait_application_options(
    combatant: Combatant,
    trait_text: str,
    probability: float,
) -> tuple[tuple[Combatant, float], ...]:
    return tuple(
        (
            combatant if applies else _combatant_without_trait(combatant, trait_text),
            weight,
        )
        for applies, weight in boolean_probability_options(probability)
    )


def _attack_mod_trait(modifier: int, source: str) -> str:
    return f"Simulation Attack MOD [{modifier:+d}] [{source}]"


@cache
def simulation_attack_mod(traits: frozenset[str]) -> int:
    return sum(
        int(match.group(1))
        for trait in traits
        if (match := re.match(r"simulation attack mod\s*\[\s*([+-]?\d+)\s*\]", trait.strip()))
    )


@cache
def dodge_success_value(row_ph: int, traits: frozenset[str]) -> int:
    ph = row_ph
    modifiers: list[int] = []
    for trait in traits:
        if match := re.search(r"dodge\s*\[[^\]]*ph\s*=\s*(\d+)", trait):
            ph = int(match.group(1))
        if match := re.fullmatch(r"dodge\s*\[\s*([+-]\s*\d+)\s*\]", trait.strip()):
            modifiers.append(int(match.group(1).replace(" ", "")))
        if match := re.search(r"bangbomb\s*\[\s*([+-]\s*\d+)\s*\]", trait):
            modifiers.append(int(match.group(1).replace(" ", "")))
    return ph + max(-12, min(12, sum(modifiers)))


def side_as_dodge(side: SideInput, combatant: Combatant) -> SideInput:
    return replace(
        side,
        action_type="dodge",
        burst=1,
        special_dice=0,
        success_value=dodge_success_value(
            _to_int(combatant.row.get("ph"), combatant.profile.ph) or combatant.profile.ph,
            combatant.traits,
        ),
    )


def ignores_wrong_facing(traits: frozenset[str]) -> bool:
    has_360_visor = any("360" in trait and "visor" in trait for trait in traits)
    return has_360_visor or _has_trait(traits, "Camouflage") or _has_trait(traits, "Impersonation")


def triangulated_fire_options(
    combatant: Combatant,
    weapon: WeaponProfile,
    probability: float,
) -> tuple[tuple[Combatant, float], ...]:
    uses_skill = (
        _has_trait(combatant.traits, "Triangulated Fire")
        and not weapon.is_cc
        and not weapon.is_direct_template
        and not is_comms_attack_weapon(weapon)
        and not is_reset_weapon(weapon)
    )
    if not uses_skill:
        return ((combatant, 1.0),)
    return tuple(
        (
            combatant if enabled else _combatant_without_trait(combatant, "Triangulated Fire"),
            weight,
        )
        for enabled, weight in boolean_probability_options(probability)
    )


def dogged_wound_options(
    combatant: Combatant,
    probability: float,
    incoming_weapon: WeaponProfile,
) -> tuple[tuple[int, float], ...]:
    if not _has_trait(combatant.traits, "Dogged") or weapon_effectively_has_shock(
        incoming_weapon,
        combatant.profile,
    ):
        return ((0, 1.0),)
    return tuple((int(enabled), weight) for enabled, weight in boolean_probability_options(probability))


def side_with_extra_wound(side: SideInput, extra_wounds: int) -> SideInput:
    if extra_wounds <= 0:
        return side
    return replace(side, profile=replace(side.profile, wounds=side.profile.wounds + extra_wounds))


def _expand_main_options(
    variants: tuple[tuple[Combatant, Combatant, float], ...],
    option_builder: Callable[[Combatant, Combatant], tuple[tuple[Combatant, float], ...]],
) -> tuple[tuple[Combatant, Combatant, float], ...]:
    expanded: list[tuple[Combatant, Combatant, float]] = []
    for main, target, weight in variants:
        for main_variant, option_weight in option_builder(main, target):
            expanded.append((main_variant, target, weight * option_weight))
    return tuple(expanded)


def _expand_target_options(
    variants: tuple[tuple[Combatant, Combatant, float], ...],
    option_builder: Callable[[Combatant, Combatant], tuple[tuple[Combatant, float], ...]],
) -> tuple[tuple[Combatant, Combatant, float], ...]:
    expanded: list[tuple[Combatant, Combatant, float]] = []
    for main, target, weight in variants:
        for target_variant, option_weight in option_builder(main, target):
            expanded.append((main, target_variant, weight * option_weight))
    return tuple(expanded)


def fight_interaction_variants(
    main: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    *,
    main_is_active: bool,
    combat_rules: Mapping[str, float],
    include_role_matchups: bool = True,
) -> tuple[tuple[Combatant, Combatant, float], ...]:
    mode = "active" if main_is_active else "aro"
    variants = ((main, target, 1.0),)
    target_ignores_em = _has_trait(target.traits, "Warhorse") or _has_trait(
        target.traits,
        "Immunity [Isolated]",
    )
    if weapon.is_em and not target_ignores_em:
        variants = _expand_target_options(
            variants,
            lambda _main, current: _weighted_trait_options(
                current,
                (
                    (
                        "Immunity [Isolated]",
                        combat_rules[f"{mode}_em_vs_warhorse_or_isolated_immunity_probability"],
                    ),
                ),
            ),
        )

    if not include_role_matchups or not attack_uses_bs_skill(weapon) or weapon.is_direct_template:
        return variants

    main_msv = msv_level(main.traits)
    if main_msv == 1:
        variants = _expand_main_options(
            variants,
            lambda current, _target: _weighted_trait_options(
                current,
                ((_attack_mod_trait(3, "MSV1"), combat_rules[f"{mode}_msv1_plus3_probability"]),),
            ),
        )
    elif main_msv >= 2:
        variants = _expand_main_options(
            variants,
            lambda current, _target: _weighted_trait_options(
                current,
                (
                    (_attack_mod_trait(3, "MSV2/MSV3"), combat_rules[f"{mode}_msv2_msv3_plus3_probability"]),
                    (_attack_mod_trait(6, "MSV2/MSV3"), combat_rules[f"{mode}_msv2_msv3_plus6_probability"]),
                ),
            ),
        )

    main_albedo = albedo_mod(main.traits)
    if main_albedo in {-3, -6}:
        bonus = abs(main_albedo)
        variants = _expand_main_options(
            variants,
            lambda current, _target: _weighted_trait_options(
                current,
                (
                    (
                        _attack_mod_trait(bonus, f"Albedo -{bonus}"),
                        combat_rules[f"{mode}_albedo_minus{bonus}_plus{bonus}_probability"],
                    ),
                ),
            ),
        )

    if _has_exact_negative_trait(main.traits, "surprise attack", 3):
        variants = _expand_main_options(
            variants,
            lambda current, _target: _trait_application_options(
                current,
                "Surprise Attack",
                combat_rules[f"{mode}_surprise_attack_minus3_application_probability"],
            ),
        )

    main_mimetism = mimetism_mod(main.traits)
    if main_mimetism in {-3, -6}:
        mimetism = abs(main_mimetism)
        variants = _expand_main_options(
            variants,
            lambda current, _target: _trait_application_options(
                current,
                "Mimetism",
                combat_rules[f"{mode}_mimetism_minus{mimetism}_application_probability"],
            ),
        )

    for trait, modifier in (("Sixth Sense", 6), ("Warhorse", 3), ("Combat Instinct", 3)):
        if not _has_trait(main.traits, trait):
            continue
        key = trait.casefold().replace(" ", "_")
        variants = _expand_main_options(
            variants,
            lambda current, _target, *, key=key, modifier=modifier, trait=trait: _weighted_trait_options(
                current,
                (
                    (
                        _attack_mod_trait(modifier, trait),
                        combat_rules[f"{mode}_{key}_plus{modifier}_probability"],
                    ),
                ),
            ),
        )

    def mimetism_counter_options(current_main: Combatant, current_target: Combatant):
        current_mimetism = mimetism_mod(current_main.traits)
        if current_mimetism == -6 and msv_level(current_target.traits) == 0:
            return _weighted_trait_options(
                current_target,
                (
                    ("Multispectral Visor L1", combat_rules[f"{mode}_mimetism_minus6_vs_msv1_probability"]),
                    (
                        "Multispectral Visor L2",
                        combat_rules[f"{mode}_mimetism_minus6_vs_msv2_or_msv3_probability"],
                    ),
                ),
            )
        if current_mimetism == -3 and msv_level(current_target.traits) == 0:
            return _weighted_trait_options(
                current_target,
                (("Multispectral Visor L1", combat_rules[f"{mode}_mimetism_minus3_vs_any_msv_probability"]),),
            )
        return ((current_target, 1.0),)

    variants = _expand_target_options(variants, mimetism_counter_options)

    def warhorse_counter_options(current_main: Combatant, current_target: Combatant):
        if _has_exact_negative_trait(current_main.traits, "bs attack", 3) and not _has_trait(
            current_target.traits,
            "Warhorse",
        ):
            return _weighted_trait_options(
                current_target,
                (("Warhorse", combat_rules[f"{mode}_bs_attack_minus3_vs_warhorse_probability"]),),
            )
        return ((current_target, 1.0),)

    variants = _expand_target_options(variants, warhorse_counter_options)

    def surprise_counter_options(current_main: Combatant, current_target: Combatant):
        surprise_is_countered = _has_trait(current_target.traits, "Combat Instinct") or msv_level(
            current_target.traits
        ) >= 3
        if _has_exact_negative_trait(current_main.traits, "surprise attack", 3) and not surprise_is_countered:
            return _weighted_trait_options(
                current_target,
                (("Combat Instinct", combat_rules[f"{mode}_surprise_attack_minus3_negated_probability"]),),
            )
        return ((current_target, 1.0),)

    variants = _expand_target_options(variants, surprise_counter_options)

    def albedo_counter_options(current_main: Combatant, current_target: Combatant):
        sees_albedo = msv_level(current_main.traits) > 0 or _has_trait(current_main.traits, "Marksmanship")
        if sees_albedo and albedo_mod(current_target.traits) == 0:
            return _weighted_trait_options(
                current_target,
                (
                    ("Albedo [-6]", combat_rules[f"{mode}_albedo_minus6_probability"]),
                    ("Albedo [-3]", combat_rules[f"{mode}_albedo_minus3_probability"]),
                ),
            )
        return ((current_target, 1.0),)

    return _expand_target_options(variants, albedo_counter_options)


def attack_uses_bs_skill(weapon: WeaponProfile) -> bool:
    return not weapon.is_cc and not is_comms_attack_weapon(weapon) and not is_reset_weapon(weapon)


@cache
def bs_attack_opponent_mod(traits: frozenset[str], weapon: WeaponProfile) -> int:
    if not attack_uses_bs_skill(weapon):
        return 0
    mods = [
        -int(match.group(1))
        for trait in traits
        if (match := re.search(r"^bs attack\s*[\[(]\s*-\s*(\d+)\s*[\])]$", trait.strip()))
    ]
    return min(mods, default=0)


@cache
def bs_attack_burst_bonus(traits: frozenset[str], weapon: WeaponProfile) -> int:
    if not attack_uses_bs_skill(weapon):
        return 0
    return int(any(re.search(r"^bs attack\s*[\[(]\s*\+\s*1\s*b\s*[\])]$", trait.strip()) for trait in traits))


@cache
def bs_attack_special_dice_bonus(traits: frozenset[str], weapon: WeaponProfile) -> int:
    if not attack_uses_bs_skill(weapon):
        return 0
    return int(any(re.search(r"^bs attack\s*[\[(]\s*\+\s*1\s*sd\s*[\])]$", trait.strip()) for trait in traits))


@cache
def weapon_special_dice_bonus(weapon: WeaponProfile) -> int:
    bonuses: list[int] = []
    for value in (weapon.name, *weapon.properties):
        normalized = normalize_display_text(value).casefold()
        bonuses.extend(int(match) for match in re.findall(r"\+\s*(\d+)\s*sd\b", normalized))
        bonuses.extend(int(match) for match in re.findall(r"special dice\s*\+\s*(\d+)", normalized))
    return max(bonuses, default=0)


@cache
def weapon_burst_bonus(weapon: WeaponProfile) -> int:
    bonuses: list[int] = []
    for value in (weapon.name, *weapon.properties):
        normalized = normalize_display_text(value).casefold()
        bonuses.extend(int(match) for match in re.findall(r"\+\s*(\d+)\s*b\b", normalized))
        bonuses.extend(int(match) for match in re.findall(r"burst bonus\s*\+\s*(\d+)", normalized))
    return max(bonuses, default=0)


@cache
def bs_attack_save_mod(traits: frozenset[str], weapon: WeaponProfile) -> int:
    if not attack_uses_bs_skill(weapon):
        return 0
    mods = [
        -int(match.group(1))
        for trait in traits
        if (match := re.search(r"^bs attack\s*[\[(]\s*sr\s*-\s*(\d+)\s*[\])]$", trait.strip()))
    ]
    return min(mods, default=0)


@cache
def weapon_save_mod(weapon: WeaponProfile) -> int:
    mods = [
        -int(match.group(1))
        for value in (weapon.name, *weapon.properties)
        if (match := re.search(r"\bsr\s*-\s*(\d+)\b", normalize_display_text(value).casefold()))
    ]
    return min(mods, default=0)


@cache
def weapon_has_ammunition(weapon: WeaponProfile, ammunition: str) -> bool:
    wanted = normalize_display_text(ammunition).casefold()
    return any(normalize_display_text(ammo).casefold() == wanted for ammo in weapon.ammunition)


@cache
def weapon_effectively_has_shock(weapon: WeaponProfile, target: FighterProfile) -> bool:
    if not weapon_has_ammunition(weapon, "Shock"):
        return False
    saving = weapon.saving.strip().upper()
    return not (
        (saving.startswith("ARM") and target.immunity_arm)
        or (saving.startswith("BTS") and target.immunity_bts)
    )


@cache
def global_attack_ammo(traits: frozenset[str], *, prefix: str) -> tuple[str, ...]:
    supported = {
        "ap": "AP",
        "t2": "T2",
        "viral": "Viral",
        "da": "DA",
        "exp": "EXP",
        "shock": "Shock",
        "continuous damage": "Continuous Damage",
    }
    found: set[str] = set()
    pattern = re.compile(rf"^{re.escape(prefix)}\s*[\[(]\s*([^)\]]+?)\s*[\])]$")
    for trait in traits:
        match = pattern.search(trait.strip())
        if match and match.group(1).casefold() in supported:
            found.add(supported[match.group(1).casefold()])
    order = ("Viral", "AP", "T2", "DA", "EXP", "Shock", "Continuous Damage")
    return tuple(ammo for ammo in order if ammo in found)


@cache
def weapon_with_global_attack_ammo_for_traits(
    traits: frozenset[str],
    weapon: WeaponProfile,
) -> WeaponProfile:
    prefix = "cc attack" if weapon.is_cc else "bs attack"
    if not weapon.is_cc and not attack_uses_bs_skill(weapon):
        return weapon
    resolved = weapon
    for ammo in global_attack_ammo(traits, prefix=prefix):
        resolved = weapon_with_bonus_ammo(resolved, ammo)
    return resolved


def clear_combat_rule_caches() -> None:
    for function in (
        bs_attack_opponent_mod,
        bs_attack_burst_bonus,
        bs_attack_special_dice_bonus,
        weapon_special_dice_bonus,
        weapon_burst_bonus,
        bs_attack_save_mod,
        weapon_save_mod,
        weapon_has_ammunition,
        weapon_effectively_has_shock,
        global_attack_ammo,
        simulation_attack_mod,
        dodge_success_value,
        weapon_with_global_attack_ammo_for_traits,
        mimetism_mod,
        msv_level,
        albedo_mod,
        visual_mod,
    ):
        function.cache_clear()


__all__ = [
    "attack_uses_bs_skill",
    "boolean_probability_options",
    "bs_attack_burst_bonus",
    "bs_attack_opponent_mod",
    "bs_attack_save_mod",
    "bs_attack_special_dice_bonus",
    "clear_combat_rule_caches",
    "cover_state_options",
    "dogged_wound_options",
    "global_attack_ammo",
    "fight_interaction_variants",
    "dodge_success_value",
    "ignores_wrong_facing",
    "mimetism_mod",
    "msv_level",
    "albedo_mod",
    "resolved_combat_rules",
    "simulation_attack_mod",
    "side_as_dodge",
    "side_with_extra_wound",
    "triangulated_fire_options",
    "weapon_burst_bonus",
    "weapon_effectively_has_shock",
    "weapon_has_ammunition",
    "weapon_save_mod",
    "weapon_special_dice_bonus",
    "weapon_with_global_attack_ammo_for_traits",
    "visual_mod",
]
