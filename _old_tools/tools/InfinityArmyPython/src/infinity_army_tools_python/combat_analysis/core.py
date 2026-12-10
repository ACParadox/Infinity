"""Shared combat scenario construction, target resolution, and deterministic simulation mechanics."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any

from ..config import (
    DEFAULT_COMBAT_RULES,
    DEFAULT_WEAPON_SCORING_WEIGHTS,
)
from ..display import normalize_display_text
from ..firefight import (
    FighterProfile,
    FirefightResult,
    RollResult,
    SideInput,
    WeaponProfile,
    _target_wound_bucket,
    calculate_firefight,
    classify_d20,
    clear_firefight_hash_table,
    convolve_distribution,
    firefight_mechanics_key,
    wound_distribution_for_hit,
)
from ..normalize import compact_json
from ..weapon_analysis import (
    RESET_WEAPON_PROFILE,
    _display_weapon_matches,
    _load_weapon_names,
    _to_bool,
    _to_int,
    attack_attribute_for_weapon,
    attack_mod_for_weapon,
    hacking_program_profiles_from_metadata,
    is_comms_attack_weapon,
    is_hacking_program,
    is_reset_weapon,
    profile_from_row,
    range_mod_for_weapon,
    range_mod_with_x_visor,
    resolve_row_weapon,
    weapon_profiles_from_metadata,
)
from .combat_rules import (
    boolean_probability_options as _boolean_probability_options,
)
from .combat_rules import bs_attack_burst_bonus as _bs_attack_burst_bonus
from .combat_rules import bs_attack_opponent_mod as _bs_attack_opponent_mod
from .combat_rules import bs_attack_save_mod as _bs_attack_save_mod
from .combat_rules import (
    bs_attack_special_dice_bonus as _bs_attack_special_dice_bonus,
)
from .combat_rules import clear_combat_rule_caches
from .combat_rules import cover_state_options as _cover_state_options
from .combat_rules import dogged_wound_options as _dogged_wound_options
from .combat_rules import fight_interaction_variants as _fight_interaction_variants
from .combat_rules import ignores_wrong_facing as _ignores_wrong_facing
from .combat_rules import mimetism_mod as _mimetism_mod
from .combat_rules import msv_level as _msv_level
from .combat_rules import resolved_combat_rules as _resolved_combat_rules
from .combat_rules import side_as_dodge as _side_as_dodge
from .combat_rules import side_with_extra_wound as _side_with_extra_wound
from .combat_rules import simulation_attack_mod as _simulation_attack_mod
from .combat_rules import triangulated_fire_options as _triangulated_fire_options
from .combat_rules import visual_mod as _visual_mod
from .combat_rules import weapon_burst_bonus as _weapon_burst_bonus
from .combat_rules import weapon_effectively_has_shock as _weapon_effectively_has_shock
from .combat_rules import weapon_save_mod as _weapon_save_mod
from .combat_rules import weapon_special_dice_bonus as _weapon_special_dice_bonus
from .combat_rules import (
    weapon_with_global_attack_ammo_for_traits as _weapon_with_global_attack_ammo_for_traits,
)
from .models import (
    ALL_WEAPON_RAW_SIMULATIONS_DIRNAME,
    ALL_WEAPON_SCORES_DIRNAME,
    BEST_RANGE_CONTEXT_MAX_DISTANCE,
    CLOSE_COMBAT_RANGE,
    DEFAULT_PARTIAL_COVER_PROBABILITY,
    DIRECT_TEMPLATE_RANGE,
    EXCLUDED_WEAPON_TERMS,
    IMPACT_TEMPLATE_RANGE_BONUS,
    MARTIAL_ARTS_MODS_BY_LEVEL,
    SAFE_CALCULATE_CACHE,
    SAFE_CALCULATE_CACHE_MAX_ENTRIES,
    SAFE_CALCULATE_CACHE_VERSION,
    SUPPRESSIVE_FIRE_ENEMY_MOD,
    SUPPRESSIVE_FIRE_MAX_RANGE,
    UNIT_WEAPON_RANGE_BANDS,
    Combatant,
    ProfileAttributeWeightOutcome,
    StatBlockSpec,
    TargetSpec,
    WeaponCategory,
)


def default_all_weapon_analysis_dir(raw_dir: Path) -> Path:
    return default_all_weapon_scores_dir(raw_dir) / ALL_WEAPON_RAW_SIMULATIONS_DIRNAME


def default_all_weapon_scores_dir(raw_dir: Path) -> Path:
    return raw_dir / ALL_WEAPON_SCORES_DIRNAME


def default_target_specs() -> list[TargetSpec]:
    return [
        TargetSpec("Combi rifle Fusilier", "Fennec Fusiliers", "FENNEC", "Combi Rifle"),
        TargetSpec("Firefly", "Fireflies", "FIREFLY"),
        TargetSpec("ORC Trooper", "Orc Troops", "ORC", "MULTI Rifle"),
        TargetSpec("Squalos TAG HMG", "Squalos", "SQUALO", "Heavy Machine Gun"),
    ]


def _shooting_outcome(**kwargs: Any) -> ProfileAttributeWeightOutcome:
    return ProfileAttributeWeightOutcome(weapon_scope="non_cc", **kwargs)


UNCATEGORIZED_WEAPON_CATEGORY = WeaponCategory(
    key="uncategorized",
    label="Uncategorized weapon",
)


def _json_names(row: Mapping[str, Any], column: str) -> list[str]:
    raw = row.get(column)
    if raw is None:
        return []
    try:
        loaded = json.loads(str(raw))
    except json.JSONDecodeError:
        return []
    return [str(item) for item in loaded if item is not None]


def _normalized_traits(row: Mapping[str, Any]) -> frozenset[str]:
    names = _json_names(row, "skill_names_json") + _json_names(row, "equipment_names_json")
    return frozenset(name.replace("\xa0", " ").casefold() for name in names)


@cache
def _has_trait(traits: frozenset[str], text: str) -> bool:
    wanted = text.casefold()
    return any(wanted in trait for trait in traits)


@cache
def _martial_arts_level(traits: frozenset[str]) -> int:
    level = 0
    for trait in traits:
        if "martial arts" not in trait:
            continue
        match = re.search(r"martial arts[^\d]*([1-5])", trait)
        level = max(level, int(match.group(1)) if match else 1)
    return level


def _martial_arts_mod(traits: frozenset[str], key: str) -> int:
    level = _martial_arts_level(traits)
    if level <= 0:
        return 0
    return int(MARTIAL_ARTS_MODS_BY_LEVEL[level][key])


@cache
def _cc_attack_opponent_mod(traits: frozenset[str]) -> int:
    mods = []
    for trait in traits:
        if "cc attack" not in trait:
            continue
        if match := re.search(r"cc attack\s*[\[(]\s*-\s*(\d+)\s*[\])]", trait):
            mods.append(-int(match.group(1)))
    return min(mods) if mods else 0


@cache
def _cc_attack_self_mod(traits: frozenset[str]) -> int:
    mods = []
    for trait in traits:
        if "cc attack" not in trait:
            continue
        if match := re.search(r"cc attack\s*[\[(]\s*\+\s*(\d+)\s*[\])]", trait):
            mods.append(int(match.group(1)))
    return max(mods) if mods else 0


@cache
def _cc_attack_burst_bonus(traits: frozenset[str]) -> int:
    return 1 if any("cc attack" in trait and "+1b" in trait.replace(" ", "") for trait in traits) else 0


@cache
def _berserk_attack_mod(traits: frozenset[str]) -> int:
    mods: list[int] = []
    for trait in traits:
        if "berserk" not in trait:
            continue
        if match := re.search(r"berserk\s*[\[(]\s*\+\s*(\d+)\s*[\])]", trait):
            mods.append(int(match.group(1)))
    return max(mods) if mods else 0


def _weapon_with_global_attack_ammo(
    combatant: Combatant,
    weapon: WeaponProfile,
) -> WeaponProfile:
    return _weapon_with_global_attack_ammo_for_traits(combatant.traits, weapon)


def _has_natural_born_warrior(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Natural Born Warrior")


def _cc_self_attack_mod(traits: frozenset[str]) -> int:
    return _martial_arts_mod(traits, "attack") + _cc_attack_self_mod(traits)


def _cc_opponent_mod_for(shooter_traits: frozenset[str], target_traits: frozenset[str]) -> int:
    if _has_natural_born_warrior(shooter_traits):
        return 0
    return _martial_arts_mod(target_traits, "opponent") + _cc_attack_opponent_mod(target_traits)


def _cc_burst_bonus(traits: frozenset[str]) -> int:
    return _martial_arts_mod(traits, "burst") + _cc_attack_burst_bonus(traits)


def _cc_special_dice_bonus(traits: frozenset[str]) -> int:
    return _martial_arts_mod(traits, "special_dice")


def _is_close_combat_skill(name: str) -> bool:
    normalized = name.replace("\xa0", " ").casefold()
    return (
        "martial arts" in normalized
        or "natural born warrior" in normalized
        or "cc attack" in normalized
        or "berserk" in normalized
    )


def _row_text(row: Mapping[str, Any]) -> str:
    parts: list[str] = []
    for column in (
        "skill_names_json",
        "equipment_names_json",
        "weapon_names_json",
        "peripherals_json",
        "isc",
        "profile_name",
        "option_name",
        "unit_option_name",
        "type",
    ):
        value = row.get(column)
        if value is None:
            continue
        if column.endswith("_json"):
            parts.extend(_json_names(row, column))
        else:
            parts.append(str(value))
    return " ".join(parts).replace("\xa0", " ").casefold()


def _has_regular_hacking_device_text(text: str) -> bool:
    return "hacking device plus" in text or bool(re.search(r"(?<!killer )(?<!evo )\bhacking device\b", text))


def _has_killer_hacking_device_text(text: str) -> bool:
    return "killer hacking device" in text


def _is_hacker_combatant(combatant: Combatant) -> bool:
    text = _row_text(combatant.row)
    return (
        _has_regular_hacking_device_text(text)
        or _has_killer_hacking_device_text(text)
        or "evo hacking device" in text
        or "hacker" in text
        or any(program in text for program in ("trinity", "oblivion", "carbonite", "spotlight"))
    )


def _is_hackable_combatant(combatant: Combatant) -> bool:
    unit_type = str(combatant.row.get("type") or "").strip().upper()
    return (
        unit_type in {"TAG", "HI", "REM", "VH"}
        or _to_bool(combatant.row.get("is_hackable"))
        or _has_trait(combatant.traits, "Hackable")
        or _is_hacker_combatant(combatant)
    )


def _hacking_program_targets(weapon: WeaponProfile) -> set[str]:
    targets: set[str] = set()
    for prop in weapon.properties:
        if not prop.casefold().startswith("target:"):
            continue
        _, _, target = prop.partition(":")
        normalized = target.strip().upper()
        if normalized:
            targets.add(normalized)
    return targets


def _hacking_program_devices(weapon: WeaponProfile) -> set[str]:
    devices: set[str] = set()
    for prop in weapon.properties:
        if not prop.casefold().startswith("device:"):
            continue
        _, _, device = prop.partition(":")
        normalized = " ".join(device.strip().casefold().split())
        if normalized:
            devices.add(normalized)
    return devices


def _weapon_can_target(weapon: WeaponProfile, target: Combatant) -> bool:
    if not is_hacking_program(weapon):
        return True
    targets = _hacking_program_targets(weapon)
    if not targets:
        return True
    unit_type = str(target.row.get("type") or "").strip().upper()
    if unit_type in targets:
        return True
    if "HACKER" in targets and _is_hacker_combatant(target):
        return True
    return "HACKABLE" in targets and _is_hackable_combatant(target)


@cache
def _weapon_has_property(weapon: WeaponProfile, text: str) -> bool:
    wanted = normalize_display_text(text).casefold()
    return any(wanted in normalize_display_text(prop).casefold() for prop in weapon.properties)


def _has_marksmanship(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Marksmanship")


def _has_no_cover(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "No Cover")


def _has_limited_cover(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Limited Cover")


def _has_forced_cover(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Nanoscreen") or _has_trait(traits, "Sapper")


def _has_holoprojector(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Holoprojector") or _has_trait(traits, "Holoecho")


def _removes_enemy_cover_on_first_attack(
    traits: frozenset[str],
    *,
    attacker_is_reactive: bool,
) -> bool:
    return _has_trait(traits, "Impersonation") or (
        attacker_is_reactive and _has_trait(traits, "Hidden Deployment")
    )


def _enemy_cover_removal_probability(
    traits: frozenset[str],
    *,
    target_traits: frozenset[str] = frozenset(),
    attacker_is_reactive: bool,
    hidden_deployment_aro_probability: float,
) -> float:
    if _has_trait(traits, "Impersonation"):
        return 1.0
    if not attacker_is_reactive:
        return 0.0
    if _has_trait(traits, "Hidden Deployment"):
        if _has_trait(target_traits, "Nanoscreen"):
            return 0.0
        return _clamp_probability(hidden_deployment_aro_probability)
    return 0.0


def _surprise_attack_opponent_mod(traits: frozenset[str]) -> int:
    mods: list[int] = []
    for trait in traits:
        if "surprise attack" not in trait:
            continue
        if match := re.search(r"surprise attack\s*[\[(]\s*-\s*(\d+)\s*[\])]", trait):
            mods.append(-int(match.group(1)))
    return min(mods) if mods else 0


def _has_triangulated_fire(traits: frozenset[str]) -> bool:
    return _has_trait(traits, "Triangulated Fire")


def _uses_triangulated_fire(combatant: Combatant, weapon: WeaponProfile) -> bool:
    return (
        _has_triangulated_fire(combatant.traits)
        and not weapon.is_cc
        and not weapon.is_direct_template
        and not is_comms_attack_weapon(weapon)
        and not is_reset_weapon(weapon)
    )


def _weapon_ignores_partial_cover(weapon: WeaponProfile) -> bool:
    return _weapon_has_property(weapon, "No Cover")


@cache
def _partial_cover_can_affect_save(
    target_traits: frozenset[str],
    weapon: WeaponProfile,
) -> bool:
    return (
        not weapon.is_cc
        and not is_comms_attack_weapon(weapon)
        and not is_reset_weapon(weapon)
        and not _weapon_ignores_partial_cover(weapon)
        and not _has_no_cover(target_traits)
    )


@cache
def _partial_cover_can_affect_attack_roll(
    attacker_traits: frozenset[str],
    target_traits: frozenset[str],
    weapon: WeaponProfile,
) -> bool:
    return (
        not weapon.is_cc
        and not weapon.is_direct_template
        and not is_comms_attack_weapon(weapon)
        and not is_reset_weapon(weapon)
        and not _weapon_ignores_partial_cover(weapon)
        and not _has_no_cover(target_traits)
        and not _has_limited_cover(target_traits)
        and not _has_marksmanship(attacker_traits)
    )


@cache
def _partial_cover_can_affect_attack(
    attacker_traits: frozenset[str],
    target_traits: frozenset[str],
    weapon: WeaponProfile,
) -> bool:
    return _partial_cover_can_affect_attack_roll(
        attacker_traits,
        target_traits,
        weapon,
    ) or _partial_cover_can_affect_save(target_traits, weapon)


def _clamp_probability(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def _partial_cover_probability_for_attack(
    *,
    attacker: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    base_probability: float,
) -> float:
    if not _partial_cover_can_affect_attack(attacker.traits, target.traits, weapon):
        return 0.0
    probability = 1.0 if _has_forced_cover(target.traits) else _clamp_probability(base_probability)
    return _clamp_probability(probability)


@cache
def _cover_attack_mod(
    attacker_traits: frozenset[str],
    target_traits: frozenset[str],
    weapon: WeaponProfile,
    *,
    target_in_cover: bool,
) -> int:
    if not target_in_cover or not _partial_cover_can_affect_attack_roll(
        attacker_traits,
        target_traits,
        weapon,
    ):
        return 0
    return -3


@cache
def _cover_save_mod(
    attacker_traits: frozenset[str],
    target_traits: frozenset[str],
    weapon: WeaponProfile,
    *,
    target_in_cover: bool,
) -> int:
    if not target_in_cover or not _partial_cover_can_affect_save(target_traits, weapon):
        return 0
    return 3


def _is_tag(row: Mapping[str, Any]) -> bool:
    return str(row.get("type") or "").casefold() == "tag"


def _unit_family_label(row: Mapping[str, Any]) -> str:
    for key in ("isc", "profile_name", "unit_option_name", "option_name"):
        value = str(row.get(key) or "").strip()
        if value:
            return value.casefold()
    return ""


def _can_fireteam(row: Mapping[str, Any], unit_profiles) -> bool:
    if _is_tag(row):
        return False
    family_label = _unit_family_label(row)
    if not family_label:
        return _row_has_fireteam_access(row)
    if "isc" in unit_profiles.columns:
        family_series = unit_profiles["isc"].fillna("").astype(str).str.casefold()
    else:
        family_series = unit_profiles.get("profile_name", "").fillna("").astype(str).str.casefold()
    rows = unit_profiles[family_series == family_label]
    for raw in rows["fireteams_json"].dropna():
        try:
            if json.loads(str(raw)):
                return True
        except json.JSONDecodeError:
            continue
    return _row_has_fireteam_access(row)


def _unit_profile_records(unit_profiles) -> list[dict[str, Any]]:
    if isinstance(unit_profiles, Sequence) and not hasattr(unit_profiles, "to_dict"):
        return [dict(row) for row in unit_profiles]
    if hasattr(unit_profiles, "to_dict"):
        return [dict(row) for row in unit_profiles.to_dict("records")]
    return [raw_row.to_dict() for _, raw_row in unit_profiles.iterrows()]


def _row_has_fireteam_access(row: Mapping[str, Any]) -> bool:
    raw = row.get("fireteams_json")
    if raw is None:
        return False
    try:
        return bool(json.loads(str(raw)))
    except json.JSONDecodeError:
        return False


def _json_sequence(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, Sequence) and not isinstance(value, str):
        return list(value)
    try:
        loaded = json.loads(str(value))
    except json.JSONDecodeError:
        return []
    return list(loaded) if isinstance(loaded, Sequence) and not isinstance(loaded, str) else []


def _fireteam_entries(row: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return [entry for entry in _json_sequence(row.get("fireteams_json")) if isinstance(entry, Mapping)]


def _fireteam_access_by_isc(unit_profiles) -> dict[str, bool]:
    access: dict[str, bool] = {}
    for row in _unit_profile_records(unit_profiles):
        family_label = _unit_family_label(row)
        if not family_label or _is_tag(row):
            continue
        access[family_label] = access.get(family_label, False) or _row_has_fireteam_access(row)
    return access


def _can_fireteam_from_map(
    row: Mapping[str, Any],
    fireteam_access_by_isc: Mapping[str, bool] | None,
    unit_profiles,
) -> bool:
    if fireteam_access_by_isc is None:
        return _can_fireteam(row, unit_profiles)
    if _is_tag(row):
        return False
    family_label = _unit_family_label(row)
    return bool(family_label and fireteam_access_by_isc.get(family_label, False))


def _has_weapon(row: Mapping[str, Any], weapon_name: str | None) -> bool:
    if not weapon_name:
        return True
    return any(_display_weapon_matches(name, weapon_name) for name in _load_weapon_names(row))


def _stat_block_row(
    stat_block: StatBlockSpec,
    *,
    weapon_names: Sequence[str] = (),
) -> dict[str, Any]:
    return {
        "sectorial_id": None,
        "sectorial": "Stat block",
        "faction_id": None,
        "faction": "Stat block",
        "unit_id": None,
        "profile_id": None,
        "option_id": None,
        "isc": stat_block.label,
        "option_name": stat_block.label,
        "unit_option_name": stat_block.label,
        "type": stat_block.unit_type,
        "bs": stat_block.bs,
        "cc": stat_block.cc,
        "arm": stat_block.arm,
        "bts": stat_block.bts,
        "ph": stat_block.ph,
        "wip": stat_block.wip,
        "w": stat_block.wounds,
        "is_structure": stat_block.is_structure,
        "skill_names_json": compact_json(list(stat_block.skills)),
        "equipment_names_json": compact_json(list(stat_block.equipment)),
        "weapon_names_json": compact_json(list(weapon_names)),
        "fireteams_json": compact_json([{"fireteam_name": "Configured stat block"}] if stat_block.can_fireteam else []),
    }


def _metadata_weapon_by_name(
    weapon_profiles: Sequence[WeaponProfile],
    weapon_name: str,
) -> WeaponProfile:
    matches = [
        weapon
        for weapon in weapon_profiles
        if _display_weapon_matches(weapon.display_name, weapon_name) or _display_weapon_matches(weapon.name, weapon_name)
    ]
    if not matches:
        raise ValueError(f"no weapon matched {weapon_name!r}")

    def score(weapon: WeaponProfile) -> tuple[int, str, str]:
        requested = weapon_name.casefold()
        exact = weapon.display_name.casefold() == requested or weapon.name.casefold() == requested
        return (0 if exact else 1, weapon.display_name.casefold(), weapon.mode or "")

    return sorted(matches, key=score)[0]


def _combatant_from_stat_block(
    stat_block: StatBlockSpec,
    *,
    label: str | None = None,
    default_weapon: WeaponProfile | None = None,
    target_weight: float = 1.0,
    target_id: str | None = None,
) -> Combatant:
    weapon_names = [default_weapon.display_name] if default_weapon is not None else []
    row = _stat_block_row(stat_block, weapon_names=weapon_names)
    return Combatant(
        label=label or stat_block.label,
        row=row,
        profile=profile_from_row(row, cover_save_mod=3),
        default_weapon=default_weapon or WeaponProfile(None, "No Weapon", damage=None),
        traits=_normalized_traits(row),
        can_fireteam=stat_block.can_fireteam,
        target_weight=target_weight,
        target_id=target_id,
    )


def _all_weapon_score_combatant(combatant: Combatant) -> Combatant:
    row = dict(combatant.row)
    for column in (
        "skill_names_json",
        "equipment_names_json",
        "peripherals_json",
        "fireteams_json",
    ):
        if column in row:
            row[column] = (
                compact_json(_hacking_device_equipment_names(row))
                if column == "equipment_names_json"
                else compact_json(_close_combat_skill_names(row))
                if column == "skill_names_json"
                else compact_json([])
            )
    return replace(
        combatant,
        row=row,
        profile=profile_from_row(row, cover_save_mod=3),
        traits=_normalized_traits(row),
        can_fireteam=False,
    )


def _hacking_device_equipment_names(row: Mapping[str, Any]) -> list[str]:
    return [name for name in _json_names(row, "equipment_names_json") if "hacking device" in name.replace("\xa0", " ").casefold()]


def _close_combat_skill_names(row: Mapping[str, Any]) -> list[str]:
    return [name for name in _json_names(row, "skill_names_json") if _is_close_combat_skill(name)]


def _candidate_rows(unit_profiles, spec: TargetSpec):
    if spec.unit is None:
        raise ValueError(f"profile target {spec.label!r} must include a unit or stat block")
    df = unit_profiles
    unit_key = re.escape(spec.unit.casefold())
    mask = df["unit_option_name"].fillna("").astype(str).str.casefold().str.contains(unit_key)
    for column in ("isc", "profile_name", "option_name"):
        if column in df.columns:
            mask = mask | df[column].fillna("").astype(str).str.casefold().str.contains(unit_key)
    if spec.option:
        option_key = spec.option.casefold()
        option_mask = df["unit_option_name"].fillna("").astype(str).str.casefold().str.contains(option_key)
        if "option_name" in df.columns:
            option_mask = option_mask | df["option_name"].fillna("").astype(str).str.casefold().str.contains(option_key)
        mask = mask & option_mask
    if spec.sectorial:
        sectorial_key = spec.sectorial.casefold()
        mask = mask & (df["sectorial"].fillna("").astype(str).str.casefold().str.contains(sectorial_key))
    matches = df[mask].copy()
    if spec.weapon:
        matches = matches[matches.apply(lambda row: _has_weapon(row, spec.weapon), axis=1)]
    return matches


def _resolve_combatant(
    metadata: Mapping[str, Any],
    unit_profiles,
    spec: TargetSpec,
    *,
    weapon_profiles: Sequence[WeaponProfile] | None = None,
    fireteam_access_by_isc: Mapping[str, bool] | None = None,
) -> Combatant:
    profiles = weapon_profiles if weapon_profiles is not None else weapon_profiles_from_metadata(metadata)
    if spec.stat_block is not None:
        default_weapon = (
            _metadata_weapon_by_name(profiles, spec.weapon)
            if spec.weapon is not None
            else WeaponProfile(None, "No Weapon", damage=None)
        )
        return _combatant_from_stat_block(
            spec.stat_block,
            label=spec.label,
            default_weapon=default_weapon,
            target_weight=spec.weight,
            target_id=spec.id,
        )
    matches = _candidate_rows(unit_profiles, spec)
    if matches.empty:
        raise ValueError(f"no profile matched {spec}")

    def score(row: Mapping[str, Any]) -> int:
        value = 0
        if str(row.get("isc") or "").casefold() == spec.unit.casefold():
            value += 100
        if spec.option and str(row.get("option_name") or "").casefold() == spec.option.casefold():
            value += 40
        if spec.weapon and _has_weapon(row, spec.weapon):
            value += 20
        return value

    matches["_match_score"] = matches.apply(score, axis=1)
    sort_columns = [
        column for column in ("_match_score", "sectorial", "unit_id", "option_id", "option_name") if column in matches.columns
    ]
    matches = matches.sort_values(
        sort_columns,
        ascending=[False] + [True] * (len(sort_columns) - 1),
    )
    row = matches.iloc[0].drop(labels=["_match_score"])
    weapon = resolve_row_weapon(metadata, row, spec.weapon, weapon_profiles=profiles)
    traits = _normalized_traits(row)
    return Combatant(
        label=spec.label,
        row=row,
        profile=profile_from_row(row, cover_save_mod=3),
        default_weapon=weapon,
        traits=traits,
        can_fireteam=_can_fireteam_from_map(row, fireteam_access_by_isc, unit_profiles),
        target_weight=spec.weight,
        target_id=spec.id,
    )


def _is_excluded_weapon(weapon: WeaponProfile) -> bool:
    text = " ".join([weapon.name, weapon.mode or "", *weapon.ammunition, *weapon.properties]).casefold()
    if weapon.damage is None and not _state_properties(weapon):
        return True
    if any(term in text for term in EXCLUDED_WEAPON_TERMS):
        return True
    if _weapon_has_property(weapon, "Deployable") or _weapon_has_property(weapon, "Targetless"):
        return True
    return False


def _normalized_category_text(value: Any) -> str:
    return " ".join(str(value).casefold().replace("_", " ").split())


def _weapon_category_matches(weapon: WeaponProfile, category: WeaponCategory) -> bool:
    if category.exclude_close_combat and weapon.is_cc:
        return False
    if category.match_direct_template and weapon.is_direct_template:
        return True
    if category.match_impact_template and _is_impact_template(weapon):
        return True
    if category.match_ammunition:
        weapon_ammunition = {_normalized_category_text(ammunition) for ammunition in weapon.ammunition}
        if any(_normalized_category_text(ammunition) in weapon_ammunition for ammunition in category.match_ammunition):
            return True
    weapon_names = {
        _normalized_category_text(weapon.name),
        _normalized_category_text(weapon.display_name),
    }
    return any(_normalized_category_text(name) in weapon_names for name in category.name)


def _weapon_category_matches_for(
    weapon: WeaponProfile,
    categories: Sequence[WeaponCategory] | None,
) -> tuple[WeaponCategory, ...]:
    matches = tuple(category for category in (categories or ()) if _weapon_category_matches(weapon, category))
    if matches:
        return matches
    ok_category = next(
        (category for category in (categories or ()) if category.key == "ok"),
        None,
    )
    return (ok_category,) if ok_category is not None else (UNCATEGORIZED_WEAPON_CATEGORY,)


def _weapon_category_fields(categories: Sequence[WeaponCategory]) -> dict[str, Any]:
    primary = categories[0] if categories else UNCATEGORIZED_WEAPON_CATEGORY
    return {
        "weapon_category": primary.key,
        "weapon_category_label": primary.label,
        "weapon_categories_json": compact_json([category.key for category in categories]),
        "weapon_category_labels_json": compact_json([category.label for category in categories]),
    }


def _target_weight_key(value: Any) -> str:
    if value is None:
        return ""
    return _normalized_category_text(value)


def _target_weight_keys(target: Combatant) -> set[str]:
    keys = {
        _target_weight_key(target.target_id),
        _target_weight_key(target.label),
        _target_weight_key(target.row.get("unit_option_name")),
        _target_weight_key(target.row.get("isc")),
        _target_weight_key(target.row.get("profile_name")),
        _target_weight_key(target.row.get("option_name")),
        _target_weight_key(target.row.get("type")),
    }
    unit_type = str(target.row.get("type") or "").strip().upper()
    if unit_type:
        keys.add(_target_weight_key(unit_type))
    if _to_bool(target.row.get("is_structure")):
        keys.add("structure")
    if _is_hackable_combatant(target):
        keys.add("hackable")
    if _is_hacker_combatant(target):
        keys.add("hacker")
    if (_to_int(target.row.get("w")) or 1) > 1:
        keys.add("multi wound")
        keys.add("multi_wound")
    if (_to_int(target.row.get("arm")) or 0) >= 4:
        keys.add("arm 4 plus")
        keys.add("arm4plus")
    if (_to_int(target.row.get("arm")) or 0) >= 6:
        keys.add("arm 6 plus")
        keys.add("arm6plus")
        keys.add("heavy armor")
    return {key for key in keys if key}


def _target_multiplier_from_mapping(
    mapping: Mapping[str, float] | None,
    target: Combatant,
    *,
    unmatched_multiplier: float = 1.0,
) -> float:
    if not mapping:
        return 1.0
    keys = _target_weight_keys(target)
    multiplier = 1.0
    matched = False
    for raw_key, raw_value in mapping.items():
        if _target_weight_key(raw_key) in keys:
            matched = True
            multiplier *= max(0.0, float(raw_value))
    return multiplier if matched else unmatched_multiplier


def _target_weight_for_weapon(
    target: Combatant,
    categories: Sequence[WeaponCategory],
    *,
    mode: str,
) -> float:
    weight = max(0.0, float(target.target_weight))
    for category in categories:
        weight *= _target_multiplier_from_mapping(
            category.target_weight_multipliers,
            target,
        )
        if mode == "active":
            weight *= _target_multiplier_from_mapping(
                category.active_target_weight_multipliers,
                target,
                unmatched_multiplier=0.0,
            )
        elif mode == "aro":
            weight *= _target_multiplier_from_mapping(
                category.aro_target_weight_multipliers,
                target,
            )
    return weight


def _target_weight_payload(
    targets: Sequence[Combatant],
    weights: Sequence[float],
) -> str:
    return compact_json(
        [
            {
                "id": target.target_id,
                "label": target.label,
                "weight": round(float(weight), 4),
            }
            for target, weight in zip(targets, weights, strict=True)
        ]
    )


def _category_stat_block_combatant(
    base: Combatant,
    category: WeaponCategory,
    weapon: WeaponProfile,
    *,
    use_category_stat_blocks: bool,
) -> Combatant:
    if not use_category_stat_blocks or category.stat_block is None:
        return base
    return _combatant_from_stat_block(
        category.stat_block,
        label=category.stat_block.label,
        default_weapon=weapon,
    )


def _resolved_weapon_analysis_targets(
    metadata: Mapping[str, Any],
    unit_profiles,
    *,
    target_specs: Sequence[TargetSpec] | None,
    weapon_categories: Sequence[WeaponCategory] | None,
    weapon_profiles: Sequence[WeaponProfile],
    fireteam_access_by_isc: Mapping[str, bool] | None,
    all_weapon_score: bool,
) -> tuple[Combatant, ...]:
    targets = tuple(
        _resolve_combatant(
            metadata,
            unit_profiles,
            spec,
            weapon_profiles=weapon_profiles,
            fireteam_access_by_isc=fireteam_access_by_isc,
        )
        for spec in (target_specs or default_target_specs())
    )
    if all_weapon_score:
        return tuple(_all_weapon_score_combatant(target) for target in targets)
    return targets


def _is_impact_template(weapon: WeaponProfile) -> bool:
    return _weapon_has_property(weapon, "Impact Template")


def _state_properties(weapon: WeaponProfile) -> list[str]:
    states = [prop for prop in weapon.properties if prop.casefold().startswith("state:")]
    if any(ammo.casefold() == "para" for ammo in weapon.ammunition):
        states.append("State: PARA")
    return states


def _disposable_count(weapon: WeaponProfile) -> int | None:
    text = " ".join(weapon.properties)
    match = re.search(r"Disposable\s*\((\d+)\)", text, flags=re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None


def _normalize_scoring_key(value: Any) -> str:
    return " ".join(normalize_display_text(value).strip().casefold().replace("_", " ").split())


def _normalized_text_has_phrase(text: str, phrase: str) -> bool:
    normalized_phrase = _normalize_scoring_key(phrase)
    return re.search(rf"(?:^| ){re.escape(normalized_phrase)}(?: |$)", text) is not None


def _resolve_weapon_scoring_weights(
    weights: Mapping[str, float] | None = None,
) -> dict[str, float]:
    resolved = dict(DEFAULT_WEAPON_SCORING_WEIGHTS)
    if weights is None:
        return resolved
    for key, value in weights.items():
        if isinstance(value, bool) or not isinstance(value, int | float):
            raise ValueError(f"weapon_scoring_weights.{key} must be a number")
        raw_key = str(key)
        normalized_key = raw_key
        if raw_key.casefold().startswith(("trait:", "ammo:")):
            prefix, _, suffix = raw_key.partition(":")
            normalized_key = f"{prefix.casefold()}:{_normalize_scoring_key(suffix)}"
        elif normalized_key not in resolved:
            if raw_key == "range_band_15" and "range_band_16" in resolved:
                normalized_key = "range_band_16"
            else:
                raise ValueError(f"unknown weapon_scoring_weights key: {key}")
        resolved[normalized_key] = float(value)
    return resolved


def _range_contexts(weapon: WeaponProfile, *, best_only: bool) -> list[dict[str, Any]]:
    if weapon.is_cc:
        return [
            {
                "range_label": "range_0",
                "distance": CLOSE_COMBAT_RANGE,
                "range_mod": 0,
                "range_extension": 0,
            }
        ]
    if weapon.is_direct_template:
        return [
            {
                "range_label": "direct_template_8in",
                "distance": DIRECT_TEMPLATE_RANGE,
                "range_mod": 0,
                "range_extension": 0,
            }
        ]
    if not weapon.range_bands:
        return [_no_range_band_context(weapon)]

    contexts = []
    extension = IMPACT_TEMPLATE_RANGE_BONUS if _is_impact_template(weapon) else 0
    for max_range, mod in weapon.range_bands:
        contexts.append(
            {
                "range_label": f"<= {max_range + extension}",
                "distance": max_range,
                "range_mod": mod,
                "range_extension": extension,
            }
        )
    if best_only:
        return [_best_range_context(contexts)]
    return contexts


def _fixed_range_context(weapon: WeaponProfile, distance: int) -> dict[str, Any] | None:
    if weapon.is_cc:
        if distance != CLOSE_COMBAT_RANGE:
            return None
        return {
            "range_label": "range_0",
            "distance": CLOSE_COMBAT_RANGE,
            "range_mod": 0,
            "range_extension": 0,
        }
    if weapon.is_direct_template:
        if distance != DIRECT_TEMPLATE_RANGE:
            return None
        return {
            "range_label": "short_range_8",
            "distance": DIRECT_TEMPLATE_RANGE,
            "range_mod": 0,
            "range_extension": 0,
        }
    if not weapon.range_bands:
        context = _no_range_band_context(weapon)
        return context if context["distance"] == distance else None
    extension = IMPACT_TEMPLATE_RANGE_BONUS if _is_impact_template(weapon) else 0
    previous_max = 0
    for max_range, mod in weapon.range_bands:
        effective_max = max_range + extension
        if previous_max < distance <= effective_max:
            return {
                "range_label": f"fixed_range_{distance}",
                "distance": distance,
                "range_mod": mod,
                "range_extension": extension,
            }
        previous_max = max(previous_max, effective_max)
    return None


def _no_range_band_context(weapon: WeaponProfile) -> dict[str, Any]:
    if _uses_zone_of_control_range(weapon):
        return {
            "range_label": "zone_of_control_8",
            "distance": DIRECT_TEMPLATE_RANGE,
            "range_mod": 0,
            "range_extension": 0,
        }
    return {
        "range_label": "no_range_band",
        "distance": None,
        "range_mod": 0,
        "range_extension": 0,
    }


def _uses_zone_of_control_range(weapon: WeaponProfile) -> bool:
    return any("zone of control" in str(prop).replace("\xa0", " ").casefold() for prop in weapon.properties)


def _range_score_contexts(weapon: WeaponProfile) -> dict[str, list[dict[str, Any]]]:
    if weapon.is_cc:
        cc_context = _fixed_range_context(weapon, CLOSE_COMBAT_RANGE)
        return {
            "short_range": [cc_context] if cc_context is not None else [],
            "medium_range": [],
            "long_range": [],
        }
    return {
        "short_range": [context for context in (_fixed_range_context(weapon, DIRECT_TEMPLATE_RANGE),) if context is not None],
        "medium_range": [
            context
            for context in (
                _fixed_range_context(weapon, 16),
                _fixed_range_context(weapon, 24),
            )
            if context is not None
        ],
        "long_range": [context for context in (_fixed_range_context(weapon, 32),) if context is not None],
    }


def _overall_range_contexts(weapon: WeaponProfile) -> list[dict[str, Any]]:
    contexts = _range_contexts(weapon, best_only=False)
    return [context for context in contexts if not _skip_context_for_overall_score(context)]


def _skip_context_for_overall_score(context: Mapping[str, Any]) -> bool:
    return _range_band_key_for_distance(context.get("distance")) == "8" and _to_int(context.get("range_mod"), 0) < 0


def _best_range_context(contexts: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    candidates: list[dict[str, Any]] = []
    previous_max = 0
    for context in contexts:
        distance = _to_int(context.get("distance"))
        if distance is None:
            continue
        capped_distance = min(distance, BEST_RANGE_CONTEXT_MAX_DISTANCE)
        if capped_distance > previous_max:
            candidate = dict(context)
            candidate["distance"] = capped_distance
            candidate["range_label"] = f"<= {capped_distance}"
            candidates.append(candidate)
        previous_max = max(previous_max, distance)
    if not candidates:
        return dict(contexts[0])
    best_mod = max(int(context["range_mod"]) for context in candidates)
    return max(
        (context for context in candidates if int(context["range_mod"]) == best_mod),
        key=lambda context: int(context["distance"]),
    )


def _success_value(
    shooter: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    range_mod: int,
    *,
    target_in_cover: bool,
) -> int:
    if is_comms_attack_weapon(weapon) or is_reset_weapon(weapon):
        attribute = _to_int(shooter.row.get("wip"), 0) or 0
        return attribute + max(-12, min(12, range_mod + attack_mod_for_weapon(weapon)))

    attribute = _to_int(shooter.row.get(attack_attribute_for_weapon(weapon)), 0) or 0
    if _uses_triangulated_fire(shooter, weapon):
        return attribute
    if weapon.is_cc:
        return attribute + max(
            -12,
            min(
                12,
                range_mod + _cc_self_attack_mod(shooter.traits) + _cc_opponent_mod_for(shooter.traits, target.traits),
            ),
        )
    range_mod = range_mod_with_x_visor(
        range_mod,
        has_x_visor=_has_trait(shooter.traits, "X-Visor"),
    )
    return attribute + max(
        -12,
        min(
            12,
            range_mod
            + _cover_attack_mod(
                shooter.traits,
                target.traits,
                weapon,
                target_in_cover=target_in_cover,
            )
            + _visual_mod(shooter.traits, target.traits)
            + _simulation_attack_mod(shooter.traits),
        ),
    )


def _burst_for_side(combatant: Combatant, weapon: WeaponProfile, *, active_turn: bool) -> int:
    if weapon.is_cc or _has_trait(combatant.traits, "Total Reaction") or _weapon_has_property(weapon, "Suppressive Fire Mode"):
        burst = weapon.burst
    elif _has_trait(combatant.traits, "Neurocinetics"):
        burst = weapon.burst if not active_turn else 1
    elif active_turn:
        burst = weapon.burst
    else:
        burst = 1 + _weapon_burst_bonus(weapon)
    if weapon.is_cc:
        burst += _cc_burst_bonus(combatant.traits)
    else:
        burst += _bs_attack_burst_bonus(combatant.traits, weapon)
    return max(0, burst)


def _special_dice_for(combatant: Combatant, weapon: WeaponProfile) -> int:
    if is_comms_attack_weapon(weapon) or is_reset_weapon(weapon):
        return 0
    if _uses_triangulated_fire(combatant, weapon):
        return 0
    if weapon.is_cc:
        return _cc_special_dice_bonus(combatant.traits)
    return (
        int(combatant.can_fireteam)
        + _weapon_special_dice_bonus(weapon)
        + _bs_attack_special_dice_bonus(combatant.traits, weapon)
    )


def _profile_against(
    target: Combatant,
    attacker: Combatant,
    weapon: WeaponProfile,
    *,
    target_in_cover: bool,
) -> FighterProfile:
    profile = target.profile
    if profile.nwi_extra_wounds and _weapon_effectively_has_shock(weapon, profile):
        profile = replace(
            profile,
            wounds=max(1, profile.wounds - profile.nwi_extra_wounds),
            nwi_extra_wounds=0,
        )
    return replace(
        profile,
        cover_save_mod=_cover_save_mod(
            attacker.traits,
            target.traits,
            weapon,
            target_in_cover=target_in_cover,
        ),
        other_save_mod=(
            target.profile.other_save_mod
            + _weapon_save_mod(weapon)
            + _bs_attack_save_mod(attacker.traits, weapon)
        ),
        immunity_isolated=(
            profile.immunity_isolated
            or _has_trait(target.traits, "Warhorse")
            or _has_trait(target.traits, "Immunity [Isolated]")
        ),
    )


def _trinity_profile() -> WeaponProfile:
    for program in hacking_program_profiles_from_metadata({}):
        if program.name.casefold() == "trinity":
            return program
    return WeaponProfile(
        weapon_id=None,
        name="Trinity",
        burst=3,
        damage=6,
        ammunition=("N",),
        saving="BTS",
        properties=(
            "Hacking Program",
            "Comms Attack",
            "No Cover",
            "Target: HACKER",
            "Device: Killer Hacking Device",
            "Attack MOD +3",
            "Killer Hacking",
        ),
    )


def _hacking_reactive_weapon(
    *,
    attacker: Combatant,
    defender: Combatant,
    active_weapon: WeaponProfile,
) -> WeaponProfile:
    if not is_comms_attack_weapon(active_weapon):
        return defender.default_weapon
    defender_text = _row_text(defender.row)
    if _has_killer_hacking_device_text(defender_text) and (_is_hacker_combatant(attacker) or is_hacking_program(active_weapon)):
        return _trinity_profile()
    return RESET_WEAPON_PROFILE


def _safe_calculate(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
) -> tuple[FirefightResult, bool]:
    max_bucket = _effective_max_bucket(active, reactive, max_bucket)
    cache_key = (
        firefight_mechanics_key(active, reactive, max_bucket=max_bucket, orders=orders),
        int(exact_combination_budget),
        SAFE_CALCULATE_CACHE_VERSION,
    )
    cached = SAFE_CALCULATE_CACHE.get(cache_key)
    if cached is not None:
        result, fallback = cached
        return _result_with_current_names(result, active, reactive), fallback
    try:
        result = calculate_firefight(
            active,
            reactive,
            orders=orders,
            max_bucket=max_bucket,
            max_roll_combinations=exact_combination_budget,
        )
        fallback = False
    except ValueError:
        result = _independent_fallback(active, reactive, orders=orders, max_bucket=max_bucket)
        fallback = True
    if len(SAFE_CALCULATE_CACHE) >= SAFE_CALCULATE_CACHE_MAX_ENTRIES:
        clear_all_weapon_analysis_caches()
    SAFE_CALCULATE_CACHE[cache_key] = (result, fallback)
    return _result_with_current_names(result, active, reactive), fallback


def _effective_max_bucket(active: SideInput, reactive: SideInput, configured_max_bucket: int) -> int:
    return max(
        1,
        int(configured_max_bucket),
        int(active.profile.wounds),
        int(reactive.profile.wounds),
    )


def _result_with_current_names(
    result: FirefightResult,
    active: SideInput,
    reactive: SideInput,
) -> FirefightResult:
    if result.active_name == active.name and result.reactive_name == reactive.name:
        return result
    return replace(result, active_name=active.name, reactive_name=reactive.name)


def _side_targeted_projection(side: SideInput) -> SideInput:
    if side.action_type != "attack":
        return side
    return replace(
        side,
        action_type="none",
        burst=0,
        special_dice=0,
        success_value=0,
        weapon=None,
    )


def _holoprojector_nullified_sides(
    active_combatant: Combatant,
    reactive_combatant: Combatant,
) -> frozenset[str]:
    sides: set[str] = set()
    if _has_holoprojector(reactive_combatant.traits):
        sides.add("active")
    if _has_holoprojector(active_combatant.traits):
        sides.add("reactive")
    return frozenset(sides)


def _holoprojector_projection_branches(
    nullified_sides: frozenset[str],
    probability: float = DEFAULT_COMBAT_RULES["holoprojector_wrong_target_probability"],
) -> tuple[tuple[frozenset[str], float], ...]:
    probability = _clamp_probability(probability)
    if not nullified_sides or probability <= 0.0:
        return ((frozenset(), 1.0),)
    branches: list[tuple[frozenset[str], float]] = [(frozenset(), 1.0)]
    for side in sorted(nullified_sides):
        next_branches: list[tuple[frozenset[str], float]] = []
        for branch_sides, branch_weight in branches:
            next_branches.append((branch_sides, branch_weight * (1.0 - probability)))
            next_branches.append((branch_sides | {side}, branch_weight * probability))
        branches = next_branches
    return tuple((sides, weight) for sides, weight in branches if weight > 0.0)


def _firefight_result_from_joint(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    max_bucket: int,
    active_hit_probability: float,
    reactive_hit_probability: float,
    active_win_probability: float,
    reactive_win_probability: float,
    face_to_face_tie_probability: float,
    joint_distribution: Mapping[tuple[int, int], float],
) -> FirefightResult:
    active_distribution = {bucket: 0.0 for bucket in range(max_bucket + 1)}
    reactive_distribution = {bucket: 0.0 for bucket in range(max_bucket + 1)}
    normalized_joint: dict[tuple[int, int], float] = {}
    for (active_wounds, reactive_wounds), probability in joint_distribution.items():
        active_bucket = max(0, min(max_bucket, int(active_wounds)))
        reactive_bucket = max(0, min(max_bucket, int(reactive_wounds)))
        normalized_joint[(active_bucket, reactive_bucket)] = normalized_joint.get((active_bucket, reactive_bucket), 0.0) + float(
            probability
        )
        active_distribution[active_bucket] += float(probability)
        reactive_distribution[reactive_bucket] += float(probability)

    return FirefightResult(
        active_name=active.name,
        reactive_name=reactive.name,
        orders=orders,
        active_hit_probability=_clamp_probability(active_hit_probability),
        reactive_hit_probability=_clamp_probability(reactive_hit_probability),
        active_win_probability=_clamp_probability(active_win_probability),
        reactive_win_probability=_clamp_probability(reactive_win_probability),
        face_to_face_tie_probability=_clamp_probability(face_to_face_tie_probability),
        active_expected_wounds=sum(wounds * probability for wounds, probability in active_distribution.items()),
        reactive_expected_wounds=sum(wounds * probability for wounds, probability in reactive_distribution.items()),
        active_chance_1_plus_wounds=1.0 - active_distribution.get(0, 0.0),
        active_chance_2_plus_wounds=sum(probability for wounds, probability in active_distribution.items() if wounds >= 2),
        active_chance_3_plus_wounds=active_distribution.get(max_bucket, 0.0),
        reactive_chance_1_plus_wounds=1.0 - reactive_distribution.get(0, 0.0),
        reactive_chance_2_plus_wounds=sum(probability for wounds, probability in reactive_distribution.items() if wounds >= 2),
        reactive_chance_3_plus_wounds=reactive_distribution.get(max_bucket, 0.0),
        neither_causes_wounds_probability=normalized_joint.get((0, 0), 0.0),
        active_wound_distribution=active_distribution,
        reactive_wound_distribution=reactive_distribution,
        joint_wound_distribution=normalized_joint,
    )


def _combine_any_probability(first: float, second: float) -> float:
    return _clamp_probability(1.0 - ((1.0 - float(first)) * (1.0 - float(second))))


def _sequential_firefight_result(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    max_bucket: int,
    first_result: FirefightResult,
    remaining_result: FirefightResult,
) -> FirefightResult:
    joint: dict[tuple[int, int], float] = {}
    for (first_active, first_reactive), first_probability in first_result.joint_wound_distribution.items():
        for (
            remaining_active,
            remaining_reactive,
        ), remaining_probability in remaining_result.joint_wound_distribution.items():
            key = (
                min(max_bucket, first_active + remaining_active),
                min(max_bucket, first_reactive + remaining_reactive),
            )
            joint[key] = joint.get(key, 0.0) + (first_probability * remaining_probability)
    return _firefight_result_from_joint(
        active,
        reactive,
        orders=orders,
        max_bucket=max_bucket,
        active_hit_probability=_combine_any_probability(
            first_result.active_hit_probability,
            remaining_result.active_hit_probability,
        ),
        reactive_hit_probability=_combine_any_probability(
            first_result.reactive_hit_probability,
            remaining_result.reactive_hit_probability,
        ),
        active_win_probability=_combine_any_probability(
            first_result.active_win_probability,
            remaining_result.active_win_probability,
        ),
        reactive_win_probability=_combine_any_probability(
            first_result.reactive_win_probability,
            remaining_result.reactive_win_probability,
        ),
        face_to_face_tie_probability=(first_result.face_to_face_tie_probability * remaining_result.face_to_face_tie_probability),
        joint_distribution=joint,
    )


def _weighted_firefight_result(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    max_bucket: int,
    weighted_results: Sequence[tuple[FirefightResult, float]],
) -> FirefightResult:
    total_weight = sum(max(0.0, float(weight)) for _, weight in weighted_results)
    if total_weight <= 0.0:
        return _firefight_result_from_joint(
            active,
            reactive,
            orders=orders,
            max_bucket=max_bucket,
            active_hit_probability=0.0,
            reactive_hit_probability=0.0,
            active_win_probability=0.0,
            reactive_win_probability=0.0,
            face_to_face_tie_probability=1.0,
            joint_distribution={(0, 0): 1.0},
        )
    joint: dict[tuple[int, int], float] = {}
    active_hit = 0.0
    reactive_hit = 0.0
    active_win = 0.0
    reactive_win = 0.0
    tie = 0.0
    for result, raw_weight in weighted_results:
        weight = max(0.0, float(raw_weight)) / total_weight
        active_hit += result.active_hit_probability * weight
        reactive_hit += result.reactive_hit_probability * weight
        active_win += result.active_win_probability * weight
        reactive_win += result.reactive_win_probability * weight
        tie += result.face_to_face_tie_probability * weight
        for wounds, probability in result.joint_wound_distribution.items():
            joint[wounds] = joint.get(wounds, 0.0) + (probability * weight)
    return _firefight_result_from_joint(
        active,
        reactive,
        orders=orders,
        max_bucket=max_bucket,
        active_hit_probability=active_hit,
        reactive_hit_probability=reactive_hit,
        active_win_probability=active_win,
        reactive_win_probability=reactive_win,
        face_to_face_tie_probability=tie,
        joint_distribution=joint,
    )


def _first_exchange_result(
    active: SideInput,
    reactive: SideInput,
    *,
    first_active: SideInput,
    first_reactive: SideInput,
    nullified_sides: frozenset[str],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
) -> tuple[FirefightResult, bool]:
    evaluated_first_active = _side_targeted_projection(first_active) if "active" in nullified_sides else first_active
    evaluated_first_reactive = _side_targeted_projection(first_reactive) if "reactive" in nullified_sides else first_reactive
    first_result, first_fallback = _safe_calculate(
        evaluated_first_active,
        evaluated_first_reactive,
        orders=1,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
    )
    if orders <= 1:
        return _result_with_current_names(first_result, active, reactive), first_fallback
    remaining_result, remaining_fallback = _safe_calculate(
        active,
        reactive,
        orders=orders - 1,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
    )
    return (
        _sequential_firefight_result(
            active,
            reactive,
            orders=orders,
            max_bucket=max_bucket,
            first_result=first_result,
            remaining_result=remaining_result,
        ),
        first_fallback or remaining_fallback,
    )


def _evaluate_scenario_result(
    active: SideInput,
    reactive: SideInput,
    *,
    first_active: SideInput | None = None,
    first_reactive: SideInput | None = None,
    holoprojector_nullified_sides: frozenset[str],
    holoprojector_wrong_target_probability: float = DEFAULT_COMBAT_RULES[
        "holoprojector_wrong_target_probability"
    ],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
) -> tuple[FirefightResult, bool]:
    max_bucket = _effective_max_bucket(active, reactive, max_bucket)
    opening_active = first_active or active
    opening_reactive = first_reactive or reactive
    opening_differs = opening_active != active or opening_reactive != reactive
    weighted_results: list[tuple[FirefightResult, float]] = []
    fallback_used = False
    for nullified_sides, weight in _holoprojector_projection_branches(
        holoprojector_nullified_sides,
        holoprojector_wrong_target_probability,
    ):
        if nullified_sides or opening_differs:
            result, fallback = _first_exchange_result(
                active,
                reactive,
                first_active=opening_active,
                first_reactive=opening_reactive,
                nullified_sides=nullified_sides,
                orders=orders,
                max_bucket=max_bucket,
                exact_combination_budget=exact_combination_budget,
            )
        else:
            result, fallback = _safe_calculate(
                active,
                reactive,
                orders=orders,
                max_bucket=max_bucket,
                exact_combination_budget=exact_combination_budget,
            )
        weighted_results.append((result, weight))
        fallback_used = fallback_used or fallback
    if len(weighted_results) == 1:
        return weighted_results[0][0], fallback_used
    return (
        _weighted_firefight_result(
            active,
            reactive,
            orders=orders,
            max_bucket=max_bucket,
            weighted_results=weighted_results,
        ),
        fallback_used,
    )


def _is_terminal_wound_state(
    state: tuple[int, int],
    *,
    active_wound_limit: int,
    reactive_wound_limit: int,
) -> bool:
    active_inflicted, reactive_inflicted = state
    return active_inflicted >= reactive_wound_limit or reactive_inflicted >= active_wound_limit


def _probability_after_expected_trials(
    first_probability: float,
    repeated_probability: float,
    expected_orders_spent: float,
) -> float:
    repeated_trials = max(0.0, expected_orders_spent - 1.0)
    return _clamp_probability(
        1.0
        - ((1.0 - _clamp_probability(first_probability)) * ((1.0 - _clamp_probability(repeated_probability)) ** repeated_trials))
    )


def _evaluate_until_kill_result(
    active: SideInput,
    reactive: SideInput,
    *,
    first_active: SideInput | None,
    first_reactive: SideInput | None,
    holoprojector_nullified_sides: frozenset[str],
    holoprojector_wrong_target_probability: float = DEFAULT_COMBAT_RULES[
        "holoprojector_wrong_target_probability"
    ],
    max_orders: int,
    max_bucket: int,
    exact_combination_budget: int,
) -> tuple[FirefightResult, bool, float]:
    max_bucket = _effective_max_bucket(active, reactive, max_bucket)
    opening_active = first_active or active
    opening_reactive = first_reactive or reactive
    first_result, first_fallback = _evaluate_scenario_result(
        active,
        reactive,
        first_active=opening_active,
        first_reactive=opening_reactive,
        holoprojector_nullified_sides=holoprojector_nullified_sides,
        holoprojector_wrong_target_probability=holoprojector_wrong_target_probability,
        orders=1,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
    )
    repeated_result, repeated_fallback = _safe_calculate(
        active,
        reactive,
        orders=1,
        max_bucket=max_bucket,
        exact_combination_budget=exact_combination_budget,
    )
    if not math.isclose(
        sum(first_result.joint_wound_distribution.values()),
        1.0,
        abs_tol=1e-9,
    ) or not math.isclose(
        sum(repeated_result.joint_wound_distribution.values()),
        1.0,
        abs_tol=1e-9,
    ):
        fallback_result, fallback_used = _evaluate_scenario_result(
            active,
            reactive,
            first_active=opening_active,
            first_reactive=opening_reactive,
            holoprojector_nullified_sides=holoprojector_nullified_sides,
            holoprojector_wrong_target_probability=holoprojector_wrong_target_probability,
            orders=max_orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
        )
        return fallback_result, fallback_used, float(max(1, max_orders))
    active_wound_limit = _target_wound_bucket(active.profile, max_bucket)
    reactive_wound_limit = _target_wound_bucket(reactive.profile, max_bucket)
    state_distribution: dict[tuple[int, int], float] = {(0, 0): 1.0}
    expected_orders_spent = 0.0

    for order_index in range(max(1, max_orders)):
        ongoing_probability = sum(
            probability
            for state, probability in state_distribution.items()
            if not _is_terminal_wound_state(
                state,
                active_wound_limit=active_wound_limit,
                reactive_wound_limit=reactive_wound_limit,
            )
        )
        expected_orders_spent += ongoing_probability
        if ongoing_probability <= 0.0:
            break
        exchange = first_result if order_index == 0 else repeated_result
        next_distribution: dict[tuple[int, int], float] = {}
        for state, state_probability in state_distribution.items():
            if _is_terminal_wound_state(
                state,
                active_wound_limit=active_wound_limit,
                reactive_wound_limit=reactive_wound_limit,
            ):
                next_distribution[state] = next_distribution.get(state, 0.0) + state_probability
                continue
            for (active_wounds, reactive_wounds), exchange_probability in exchange.joint_wound_distribution.items():
                next_state = (
                    min(reactive_wound_limit, state[0] + active_wounds),
                    min(active_wound_limit, state[1] + reactive_wounds),
                )
                next_distribution[next_state] = next_distribution.get(next_state, 0.0) + (
                    state_probability * exchange_probability
                )
        state_distribution = next_distribution

    active_hit_probability = _probability_after_expected_trials(
        first_result.active_hit_probability,
        repeated_result.active_hit_probability,
        expected_orders_spent,
    )
    reactive_hit_probability = _probability_after_expected_trials(
        first_result.reactive_hit_probability,
        repeated_result.reactive_hit_probability,
        expected_orders_spent,
    )
    active_win_probability = _probability_after_expected_trials(
        first_result.active_win_probability,
        repeated_result.active_win_probability,
        expected_orders_spent,
    )
    reactive_win_probability = _probability_after_expected_trials(
        first_result.reactive_win_probability,
        repeated_result.reactive_win_probability,
        expected_orders_spent,
    )
    repeated_trials = max(0.0, expected_orders_spent - 1.0)
    tie_probability = _clamp_probability(
        first_result.face_to_face_tie_probability * (repeated_result.face_to_face_tie_probability**repeated_trials)
    )
    result = _firefight_result_from_joint(
        active,
        reactive,
        orders=max(1, max_orders),
        max_bucket=max_bucket,
        active_hit_probability=active_hit_probability,
        reactive_hit_probability=reactive_hit_probability,
        active_win_probability=active_win_probability,
        reactive_win_probability=reactive_win_probability,
        face_to_face_tie_probability=tie_probability,
        joint_distribution=state_distribution,
    )
    return result, first_fallback or repeated_fallback, expected_orders_spent


def clear_all_weapon_analysis_caches() -> None:
    SAFE_CALCULATE_CACHE.clear()
    clear_combat_rule_caches()
    _independent_fallback.cache_clear()
    _normal_roll_result.cache_clear()
    _normal_roll_hit_and_wound_distribution_cached.cache_clear()
    clear_firefight_hash_table()


def _scenario_sides(
    *,
    main: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    target_weapon: WeaponProfile,
    range_context: Mapping[str, Any],
    main_is_active: bool,
    main_special_dice_bonus: int = 0,
    active_in_cover: bool = True,
    reactive_in_cover: bool = True,
    suppressive_fire_state: bool = False,
) -> tuple[SideInput, SideInput, str]:
    (
        active_combatant,
        active_weapon,
        reactive_combatant,
        reactive_weapon,
        scored_side,
    ) = _scenario_participants(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        main_is_active=main_is_active,
    )
    active_weapon = _weapon_with_global_attack_ammo(active_combatant, active_weapon)
    reactive_weapon = _weapon_with_global_attack_ammo(reactive_combatant, reactive_weapon)
    active_range_mod = (
        int(range_context["range_mod"]) if main_is_active else range_mod_for_weapon(active_weapon, range_context["distance"]) or 0
    )
    reactive_range_mod = (
        int(range_context["range_mod"])
        if not main_is_active
        else range_mod_for_weapon(reactive_weapon, range_context["distance"]) or 0
    )
    active_side = SideInput(
        name=active_combatant.label,
        profile=_profile_against(
            active_combatant,
            reactive_combatant,
            reactive_weapon,
            target_in_cover=active_in_cover,
        ),
        action_type="attack",
        burst=_burst_for_side(active_combatant, active_weapon, active_turn=True),
        special_dice=_special_dice_for(active_combatant, active_weapon),
        success_value=_success_value(
            active_combatant,
            reactive_combatant,
            active_weapon,
            int(active_range_mod),
            target_in_cover=reactive_in_cover,
        ),
        weapon=active_weapon,
    )
    reactive_side = SideInput(
        name=reactive_combatant.label,
        profile=_profile_against(
            reactive_combatant,
            active_combatant,
            active_weapon,
            target_in_cover=reactive_in_cover,
        ),
        action_type="attack",
        burst=_burst_for_side(reactive_combatant, reactive_weapon, active_turn=False),
        special_dice=_special_dice_for(reactive_combatant, reactive_weapon),
        success_value=_success_value(
            reactive_combatant,
            active_combatant,
            reactive_weapon,
            int(reactive_range_mod),
            target_in_cover=active_in_cover,
        ),
        weapon=reactive_weapon,
    )
    if main_special_dice_bonus > 0:
        if scored_side == "active":
            active_side = replace(
                active_side,
                special_dice=active_side.special_dice + main_special_dice_bonus,
            )
        else:
            reactive_side = replace(
                reactive_side,
                special_dice=reactive_side.special_dice + main_special_dice_bonus,
            )
    if suppressive_fire_state and _to_int(range_context.get("distance"), 0) <= SUPPRESSIVE_FIRE_MAX_RANGE:
        if scored_side == "active":
            reactive_side = replace(
                reactive_side,
                success_value=reactive_side.success_value + SUPPRESSIVE_FIRE_ENEMY_MOD,
            )
        else:
            active_side = replace(
                active_side,
                success_value=active_side.success_value + SUPPRESSIVE_FIRE_ENEMY_MOD,
            )
    if not _uses_triangulated_fire(reactive_combatant, reactive_weapon) and not _has_trait(
        reactive_combatant.traits,
        "Warhorse",
    ):
        reactive_side = replace(
            reactive_side,
            success_value=(
                reactive_side.success_value
                + _bs_attack_opponent_mod(active_combatant.traits, active_weapon)
            ),
        )
    if not _uses_triangulated_fire(active_combatant, active_weapon) and not _has_trait(
        active_combatant.traits,
        "Warhorse",
    ):
        active_side = replace(
            active_side,
            success_value=(
                active_side.success_value
                + _bs_attack_opponent_mod(reactive_combatant.traits, reactive_weapon)
            ),
        )
    return active_side, reactive_side, scored_side


def _scenario_participants(
    *,
    main: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    target_weapon: WeaponProfile,
    main_is_active: bool,
) -> tuple[Combatant, WeaponProfile, Combatant, WeaponProfile, str]:
    if main_is_active:
        active_combatant = main
        active_weapon = weapon
        reactive_combatant = target
        reactive_weapon = _hacking_reactive_weapon(
            attacker=main,
            defender=target,
            active_weapon=weapon,
        )
        scored_side = "active"
    else:
        active_combatant = target
        active_weapon = target_weapon
        reactive_combatant = main
        reactive_weapon = weapon
        scored_side = "reactive"
    return active_combatant, active_weapon, reactive_combatant, reactive_weapon, scored_side


def _scenario_side_variants(
    *,
    main: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    target_weapon: WeaponProfile,
    range_context: Mapping[str, Any],
    main_is_active: bool,
    main_special_dice_bonus: int = 0,
    suppressive_fire_state: bool = False,
    partial_cover_probability: float,
    orders: int,
    combat_rules: Mapping[str, float] | None = None,
    apply_feature_interactions: bool = True,
) -> tuple[
    tuple[
        SideInput,
        SideInput,
        SideInput,
        SideInput,
        str,
        float,
        frozenset[str],
    ],
    ...,
]:
    rules = _resolved_combat_rules(combat_rules)
    variants: list[
        tuple[
            SideInput,
            SideInput,
            SideInput,
            SideInput,
            str,
            float,
            frozenset[str],
        ]
    ] = []
    triangulated_probability = rules["triangulated_fire_use_probability"]
    hidden_probability = rules["hidden_deployment_aro_cover_removal_probability"]
    dogged_probability = rules["dogged_extra_wound_probability"]
    berserk_probability = rules["berserk_first_attack_use_probability"]
    mode = "active" if main_is_active else "aro"
    main_cover_probability = 1.0 - rules[f"{mode}_unit_out_of_cover_probability"]
    main_wrong_facing_probability = (
        0.0
        if _ignores_wrong_facing(main.traits)
        else rules[f"{mode}_unit_wrong_facing_dodge_probability"]
    )
    main_triangulated_probability = triangulated_probability if main_is_active else 0.0
    target_triangulated_probability = triangulated_probability if not main_is_active else 0.0
    interaction_options = _fight_interaction_variants(
        main,
        target,
        weapon,
        main_is_active=main_is_active,
        combat_rules=rules,
        include_role_matchups=apply_feature_interactions,
    )
    main_rule_options = tuple(
        (main_variant, interaction_target, interaction_weight * triangulated_weight)
        for interaction_main, interaction_target, interaction_weight in interaction_options
        for main_variant, triangulated_weight in _triangulated_fire_options(
            interaction_main,
            weapon,
            main_triangulated_probability,
        )
    )
    for main_variant, interaction_target, main_rule_weight in main_rule_options:
        for target_variant, target_rule_weight in _triangulated_fire_options(
            interaction_target,
            target_weapon,
            target_triangulated_probability,
        ):
            (
                active_combatant,
                active_weapon,
                reactive_combatant,
                reactive_weapon,
                _,
            ) = _scenario_participants(
                main=main_variant,
                target=target_variant,
                weapon=weapon,
                target_weapon=target_weapon,
                main_is_active=main_is_active,
            )
            active_incoming_weapon = _weapon_with_global_attack_ammo(
                reactive_combatant,
                reactive_weapon,
            )
            reactive_incoming_weapon = _weapon_with_global_attack_ammo(
                active_combatant,
                active_weapon,
            )
            holoprojector_nullified_sides = _holoprojector_nullified_sides(
                active_combatant,
                reactive_combatant,
            )
            active_cover_probability = _partial_cover_probability_for_attack(
                attacker=reactive_combatant,
                target=active_combatant,
                weapon=reactive_weapon,
                base_probability=(main_cover_probability if main_is_active else partial_cover_probability),
            )
            reactive_cover_probability = _partial_cover_probability_for_attack(
                attacker=active_combatant,
                target=reactive_combatant,
                weapon=active_weapon,
                base_probability=(partial_cover_probability if main_is_active else main_cover_probability),
            )
            active_removal_probability = _enemy_cover_removal_probability(
                active_combatant.traits,
                target_traits=reactive_combatant.traits,
                attacker_is_reactive=False,
                hidden_deployment_aro_probability=hidden_probability,
            )
            reactive_removal_probability = _enemy_cover_removal_probability(
                reactive_combatant.traits,
                target_traits=active_combatant.traits,
                attacker_is_reactive=True,
                hidden_deployment_aro_probability=hidden_probability,
            )
            for active_in_cover, active_cover_weight in _cover_state_options(active_cover_probability):
                for reactive_in_cover, reactive_cover_weight in _cover_state_options(reactive_cover_probability):
                    active_side, reactive_side, scored_side = _scenario_sides(
                        main=main_variant,
                        target=target_variant,
                        weapon=weapon,
                        target_weapon=target_weapon,
                        range_context=range_context,
                        main_is_active=main_is_active,
                        main_special_dice_bonus=main_special_dice_bonus,
                        active_in_cover=active_in_cover,
                        reactive_in_cover=reactive_in_cover,
                        suppressive_fire_state=suppressive_fire_state,
                    )
                    for active_removes_cover, active_removal_weight in _boolean_probability_options(
                        active_removal_probability,
                    ):
                        for reactive_removes_cover, reactive_removal_weight in _boolean_probability_options(
                            reactive_removal_probability,
                        ):
                            first_active_in_cover = active_in_cover and not reactive_removes_cover
                            first_reactive_in_cover = reactive_in_cover and not active_removes_cover
                            if first_active_in_cover == active_in_cover and first_reactive_in_cover == reactive_in_cover:
                                first_active_side = active_side
                                first_reactive_side = reactive_side
                            else:
                                first_active_side, first_reactive_side, _ = _scenario_sides(
                                    main=main_variant,
                                    target=target_variant,
                                    weapon=weapon,
                                    target_weapon=target_weapon,
                                    range_context=range_context,
                                    main_is_active=main_is_active,
                                    main_special_dice_bonus=main_special_dice_bonus,
                                    active_in_cover=first_active_in_cover,
                                    reactive_in_cover=first_reactive_in_cover,
                                    suppressive_fire_state=suppressive_fire_state,
                                )
                            surprise_mod = (
                                0
                                if active_weapon.is_direct_template
                                or _uses_triangulated_fire(reactive_combatant, reactive_weapon)
                                or _has_trait(reactive_combatant.traits, "Combat Instinct")
                                or _msv_level(reactive_combatant.traits) >= 3
                                else _surprise_attack_opponent_mod(active_combatant.traits)
                            )
                            if surprise_mod:
                                first_reactive_side = replace(
                                    first_reactive_side,
                                    success_value=first_reactive_side.success_value + surprise_mod,
                                )
                            reactive_surprise_mod = (
                                0
                                if reactive_weapon.is_direct_template
                                or _uses_triangulated_fire(active_combatant, active_weapon)
                                or _has_trait(active_combatant.traits, "Combat Instinct")
                                or _msv_level(active_combatant.traits) >= 3
                                else _surprise_attack_opponent_mod(reactive_combatant.traits)
                            )
                            if reactive_surprise_mod:
                                first_active_side = replace(
                                    first_active_side,
                                    success_value=first_active_side.success_value + reactive_surprise_mod,
                                )
                            for main_wrong_facing, wrong_facing_weight in _boolean_probability_options(
                                main_wrong_facing_probability,
                            ):
                                opening_active_side = first_active_side
                                opening_reactive_side = first_reactive_side
                                if main_wrong_facing:
                                    if main_is_active:
                                        opening_active_side = _side_as_dodge(opening_active_side, active_combatant)
                                    else:
                                        opening_reactive_side = _side_as_dodge(
                                            opening_reactive_side,
                                            reactive_combatant,
                                        )
                                active_berserk_probability = (
                                    berserk_probability
                                    if active_weapon.is_cc
                                    and _berserk_attack_mod(active_combatant.traits)
                                    and not (main_wrong_facing and main_is_active)
                                    else 0.0
                                )
                                reactive_berserk_probability = (
                                    berserk_probability
                                    if reactive_weapon.is_cc
                                    and _berserk_attack_mod(reactive_combatant.traits)
                                    and not (main_wrong_facing and not main_is_active)
                                    else 0.0
                                )
                                for active_uses_berserk, active_berserk_weight in _boolean_probability_options(
                                    active_berserk_probability,
                                ):
                                    berserk_active_side = opening_active_side
                                    if active_uses_berserk:
                                        berserk_active_side = replace(
                                            berserk_active_side,
                                            success_value=(
                                                berserk_active_side.success_value
                                                + _berserk_attack_mod(active_combatant.traits)
                                            ),
                                        )
                                    for (
                                        reactive_uses_berserk,
                                        reactive_berserk_weight,
                                    ) in _boolean_probability_options(reactive_berserk_probability):
                                        berserk_reactive_side = opening_reactive_side
                                        if reactive_uses_berserk:
                                            berserk_reactive_side = replace(
                                                berserk_reactive_side,
                                                success_value=(
                                                    berserk_reactive_side.success_value
                                                    + _berserk_attack_mod(reactive_combatant.traits)
                                                ),
                                            )
                                        for (
                                            active_dogged_wounds,
                                            active_dogged_weight,
                                        ) in _dogged_wound_options(
                                            active_combatant,
                                            dogged_probability,
                                            active_incoming_weapon,
                                        ):
                                            for (
                                                reactive_dogged_wounds,
                                                reactive_dogged_weight,
                                            ) in _dogged_wound_options(
                                                reactive_combatant,
                                                dogged_probability,
                                                reactive_incoming_weapon,
                                            ):
                                                variants.append(
                                                    (
                                                        _side_with_extra_wound(
                                                            active_side,
                                                            active_dogged_wounds,
                                                        ),
                                                        _side_with_extra_wound(
                                                            reactive_side,
                                                            reactive_dogged_wounds,
                                                        ),
                                                        _side_with_extra_wound(
                                                            berserk_active_side,
                                                            active_dogged_wounds,
                                                        ),
                                                        _side_with_extra_wound(
                                                            berserk_reactive_side,
                                                            reactive_dogged_wounds,
                                                        ),
                                                        scored_side,
                                                        (
                                                            main_rule_weight
                                                            * target_rule_weight
                                                            * active_cover_weight
                                                            * reactive_cover_weight
                                                            * active_removal_weight
                                                            * reactive_removal_weight
                                                            * wrong_facing_weight
                                                            * active_berserk_weight
                                                            * reactive_berserk_weight
                                                            * active_dogged_weight
                                                            * reactive_dogged_weight
                                                        ),
                                                        holoprojector_nullified_sides,
                                                    )
                                                )
    return tuple(variants)


def _scenario_evaluation_key(
    active: SideInput,
    reactive: SideInput,
    *,
    first_active: SideInput,
    first_reactive: SideInput,
    scored_side: str,
    holoprojector_nullified_sides: frozenset[str] = frozenset(),
    holoprojector_wrong_target_probability: float = DEFAULT_COMBAT_RULES[
        "holoprojector_wrong_target_probability"
    ],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
) -> tuple[Any, ...]:
    if orders <= 1:
        repeated_mechanics = firefight_mechanics_key(
            first_active,
            first_reactive,
            max_bucket=max_bucket,
            orders=1,
        )
        opening_mechanics = None
    else:
        repeated_mechanics = firefight_mechanics_key(
            active,
            reactive,
            max_bucket=max_bucket,
            orders=orders,
        )
        opening_mechanics = (
            None
            if first_active == active and first_reactive == reactive
            else firefight_mechanics_key(
                first_active,
                first_reactive,
                max_bucket=max_bucket,
                orders=1,
            )
        )
    return (
        repeated_mechanics,
        opening_mechanics,
        orders,
        max_bucket,
        int(exact_combination_budget),
        SAFE_CALCULATE_CACHE_VERSION,
        scored_side,
        tuple(sorted(holoprojector_nullified_sides)),
        round(
            holoprojector_wrong_target_probability if holoprojector_nullified_sides else 0.0,
            8,
        ),
    )


def _evaluate_scenario_sides(
    active: SideInput,
    reactive: SideInput,
    *,
    first_active: SideInput | None = None,
    first_reactive: SideInput | None = None,
    scored_side: str,
    holoprojector_nullified_sides: frozenset[str] = frozenset(),
    holoprojector_wrong_target_probability: float = DEFAULT_COMBAT_RULES[
        "holoprojector_wrong_target_probability"
    ],
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    stop_on_kill: bool = False,
) -> tuple[dict[str, Any], bool]:
    if stop_on_kill:
        result, fallback, expected_orders_spent = _evaluate_until_kill_result(
            active,
            reactive,
            first_active=first_active,
            first_reactive=first_reactive,
            holoprojector_nullified_sides=holoprojector_nullified_sides,
            holoprojector_wrong_target_probability=holoprojector_wrong_target_probability,
            max_orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
        )
    else:
        result, fallback = _evaluate_scenario_result(
            active,
            reactive,
            first_active=first_active,
            first_reactive=first_reactive,
            holoprojector_nullified_sides=holoprojector_nullified_sides,
            holoprojector_wrong_target_probability=holoprojector_wrong_target_probability,
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
        )
        expected_orders_spent = float(result.orders)
    return (
        _metrics_for_result(
            result,
            active=active,
            reactive=reactive,
            scored_side=scored_side,
            orders_spent=expected_orders_spent,
        ),
        fallback,
    )


@cache
def _independent_fallback(
    active: SideInput,
    reactive: SideInput,
    *,
    orders: int,
    max_bucket: int,
) -> FirefightResult:
    none_against_active = SideInput(
        name=reactive.name,
        profile=reactive.profile,
        action_type="none",
    )
    none_against_reactive = SideInput(
        name=active.name,
        profile=active.profile,
        action_type="none",
    )
    active_result = _normal_roll_result(active, none_against_active, orders, max_bucket)
    reactive_as_active = SideInput(
        name=reactive.name,
        profile=reactive.profile,
        action_type=reactive.action_type,
        burst=reactive.burst,
        special_dice=reactive.special_dice,
        success_value=reactive.success_value,
        weapon=reactive.weapon,
    )
    reactive_result = _normal_roll_result(
        reactive_as_active,
        none_against_reactive,
        orders,
        max_bucket,
    )
    active_dist = active_result.active_wound_distribution
    reactive_dist = reactive_result.active_wound_distribution
    joint = {
        (active_wounds, reactive_wounds): active_probability * reactive_probability
        for active_wounds, active_probability in active_dist.items()
        for reactive_wounds, reactive_probability in reactive_dist.items()
    }
    active_hit = active_result.active_hit_probability
    reactive_hit = reactive_result.active_hit_probability
    active_win = active_hit * (1.0 - reactive_hit)
    reactive_win = reactive_hit * (1.0 - active_hit)
    return FirefightResult(
        active_name=active.name,
        reactive_name=reactive.name,
        orders=orders,
        active_hit_probability=active_hit,
        reactive_hit_probability=reactive_hit,
        active_win_probability=active_win,
        reactive_win_probability=reactive_win,
        face_to_face_tie_probability=max(0.0, 1.0 - active_win - reactive_win),
        active_expected_wounds=active_result.active_expected_wounds,
        reactive_expected_wounds=reactive_result.active_expected_wounds,
        active_chance_1_plus_wounds=active_result.active_chance_1_plus_wounds,
        active_chance_2_plus_wounds=active_result.active_chance_2_plus_wounds,
        active_chance_3_plus_wounds=active_result.active_chance_3_plus_wounds,
        reactive_chance_1_plus_wounds=reactive_result.active_chance_1_plus_wounds,
        reactive_chance_2_plus_wounds=reactive_result.active_chance_2_plus_wounds,
        reactive_chance_3_plus_wounds=reactive_result.active_chance_3_plus_wounds,
        neither_causes_wounds_probability=joint.get((0, 0), 0.0),
        active_wound_distribution=active_dist,
        reactive_wound_distribution=reactive_dist,
        joint_wound_distribution=joint,
    )


@cache
def _normal_roll_result(
    attacker: SideInput,
    defender_none: SideInput,
    orders: int,
    max_bucket: int,
) -> FirefightResult:
    hit_probability, distribution = _normal_roll_hit_and_wound_distribution(
        attacker,
        defender_none.profile,
        orders=orders,
        max_bucket=max_bucket,
    )
    expected_wounds = sum(wounds * probability for wounds, probability in distribution.items())
    joint_distribution = {(wounds, 0): probability for wounds, probability in distribution.items()}
    return FirefightResult(
        active_name=attacker.name,
        reactive_name=defender_none.name,
        orders=orders,
        active_hit_probability=hit_probability,
        reactive_hit_probability=0.0,
        active_win_probability=hit_probability,
        reactive_win_probability=0.0,
        face_to_face_tie_probability=max(0.0, 1.0 - hit_probability),
        active_expected_wounds=expected_wounds,
        reactive_expected_wounds=0.0,
        active_chance_1_plus_wounds=1.0 - distribution.get(0, 0.0),
        active_chance_2_plus_wounds=sum(probability for wounds, probability in distribution.items() if wounds >= 2),
        active_chance_3_plus_wounds=distribution.get(max_bucket, 0.0),
        reactive_chance_1_plus_wounds=0.0,
        reactive_chance_2_plus_wounds=0.0,
        reactive_chance_3_plus_wounds=0.0,
        neither_causes_wounds_probability=distribution.get(0, 0.0),
        active_wound_distribution=distribution,
        reactive_wound_distribution={0: 1.0},
        joint_wound_distribution=joint_distribution,
    )


def _normal_roll_hit_and_wound_distribution(
    attacker: SideInput,
    target: FighterProfile,
    *,
    orders: int,
    max_bucket: int,
) -> tuple[float, dict[int, float]]:
    return _normal_roll_hit_and_wound_distribution_cached(
        attacker.action_type,
        attacker.burst,
        attacker.special_dice,
        attacker.success_value,
        attacker.weapon,
        target,
        orders,
        max_bucket,
    )


@cache
def _normal_roll_hit_and_wound_distribution_cached(
    action_type: str,
    burst: int,
    special_dice: int,
    success_value: int,
    weapon: WeaponProfile | None,
    target: FighterProfile,
    orders: int,
    max_bucket: int,
) -> tuple[float, dict[int, float]]:
    if action_type != "attack" or weapon is None:
        return 0.0, {0: 1.0}
    target_max_bucket = _target_wound_bucket(target, max_bucket)
    if weapon.is_direct_template:
        distribution = wound_distribution_for_hit(
            RollResult(value=0, success=True, critical=False),
            weapon,
            target,
            max_bucket,
        )
        return 1.0, _repeat_distribution(distribution, orders, target_max_bucket)

    dice_count = min(max(0, burst + special_dice), 5)
    if dice_count <= 0:
        return 0.0, {0: 1.0}

    per_die_distribution: dict[int, float] = {}
    success_probability = 0.0
    for die in range(1, 21):
        result = classify_d20(die, success_value)
        if result.success:
            success_probability += 1.0 / 20.0
            wound_distribution = wound_distribution_for_hit(
                result,
                weapon,
                target,
                max_bucket,
            )
        else:
            wound_distribution = {0: 1.0}
        for wounds, probability in wound_distribution.items():
            per_die_distribution[wounds] = per_die_distribution.get(wounds, 0.0) + (probability / 20.0)

    distribution = {0: 1.0}
    for _ in range(dice_count):
        distribution = convolve_distribution(distribution, per_die_distribution, target_max_bucket)
    return (
        1.0 - ((1.0 - success_probability) ** (dice_count * orders)),
        _repeat_distribution(distribution, orders, target_max_bucket),
    )


def _repeat_distribution(
    distribution: dict[int, float],
    orders: int,
    max_bucket: int,
) -> dict[int, float]:
    repeated = {0: 1.0}
    for _ in range(max(1, orders)):
        repeated = convolve_distribution(repeated, distribution, max_bucket)
    return repeated


def _metrics_for_result(
    result: FirefightResult,
    *,
    active: SideInput,
    reactive: SideInput,
    scored_side: str,
    orders_spent: float,
) -> dict[str, Any]:
    if scored_side == "active":
        wound_dist = result.active_wound_distribution
        opponent_dist = result.reactive_wound_distribution
        expected = result.active_expected_wounds
        opponent_expected = result.reactive_expected_wounds
        win = result.active_win_probability
        lose = result.reactive_win_probability
        hit = result.active_hit_probability
        opponent_hit = result.reactive_hit_probability
        target_wounds = _target_wound_bucket(reactive.profile, max(wound_dist))
        scored_weapon = active.weapon
        scored_target = reactive.profile
    else:
        wound_dist = result.reactive_wound_distribution
        opponent_dist = result.active_wound_distribution
        expected = result.reactive_expected_wounds
        opponent_expected = result.active_expected_wounds
        win = result.reactive_win_probability
        lose = result.active_win_probability
        hit = result.reactive_hit_probability
        opponent_hit = result.active_hit_probability
        target_wounds = _target_wound_bucket(active.profile, max(wound_dist))
        scored_weapon = reactive.weapon
        scored_target = active.profile
    order_cost = max(0.000001, float(orders_spent))
    return {
        "hit_probability": hit,
        "opponent_hit_probability": opponent_hit,
        "face_to_face_win_probability": win,
        "face_to_face_lose_probability": lose,
        "face_to_face_tie_probability": result.face_to_face_tie_probability,
        "wounds_per_order": expected / order_cost,
        "opponent_wounds_per_order": opponent_expected / order_cost,
        "expected_wounds": expected,
        "opponent_expected_wounds": opponent_expected,
        "kill_probability": sum(probability for wounds, probability in wound_dist.items() if wounds >= target_wounds),
        "expected_orders_spent": order_cost,
        "no_wound_probability": wound_dist.get(0, 0.0),
        "failure_probability": wound_dist.get(0, 0.0),
        "opponent_no_wound_probability": opponent_dist.get(0, 0.0),
        "weapon_effect_probability": float(
            not (scored_weapon is not None and scored_weapon.is_em and scored_target.immunity_isolated)
        ),
        "wound_distribution_json": compact_json({str(k): v for k, v in wound_dist.items()}),
        "opponent_wound_distribution_json": compact_json({str(k): v for k, v in opponent_dist.items()}),
    }


def _average_metrics(
    metrics: Sequence[Mapping[str, Any]],
    weights: Sequence[float] | None = None,
) -> dict[str, Any]:
    keys = [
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
        "failure_probability",
        "opponent_no_wound_probability",
        "weapon_effect_probability",
    ]
    if not metrics:
        averaged: dict[str, Any] = {key: 0.0 for key in keys}
        averaged["wound_distribution_json"] = compact_json({})
        averaged["opponent_wound_distribution_json"] = compact_json({})
        return averaged
    metric_weights = list(weights) if weights is not None else [1.0 for _ in metrics]
    if len(metric_weights) != len(metrics):
        raise ValueError("metrics and weights must have the same length")
    total_weight = sum(metric_weights) or 1.0
    averaged = {
        key: (
            sum(float(metric.get(key, 0.0)) * weight for metric, weight in zip(metrics, metric_weights, strict=True))
            / total_weight
        )
        for key in keys
    }
    for source_key in ["wound_distribution_json", "opponent_wound_distribution_json"]:
        buckets: dict[str, float] = {}
        for metric, weight in zip(metrics, metric_weights, strict=True):
            try:
                distribution = json.loads(str(metric.get(source_key) or "{}"))
            except json.JSONDecodeError:
                distribution = {}
            for bucket, probability in distribution.items():
                buckets[str(bucket)] = buckets.get(str(bucket), 0.0) + (float(probability) * weight)
        averaged[source_key] = compact_json({bucket: probability / total_weight for bucket, probability in buckets.items()})
    return averaged


def _scenario(
    *,
    main: Combatant,
    target: Combatant,
    weapon: WeaponProfile,
    target_weapon: WeaponProfile,
    range_context: Mapping[str, Any],
    main_is_active: bool,
    orders: int,
    max_bucket: int,
    exact_combination_budget: int,
    partial_cover_probability: float = DEFAULT_PARTIAL_COVER_PROBABILITY,
    main_special_dice_bonus: int = 0,
    suppressive_fire_state: bool = False,
    combat_rules: Mapping[str, float] | None = None,
) -> tuple[dict[str, Any], bool]:
    resolved_combat_rules = _resolved_combat_rules(combat_rules)
    metrics_by_variant = []
    variant_weights = []
    fallback_used = False
    for (
        active_side,
        reactive_side,
        first_active_side,
        first_reactive_side,
        scored_side,
        cover_weight,
        holoprojector_nullified_sides,
    ) in _scenario_side_variants(
        main=main,
        target=target,
        weapon=weapon,
        target_weapon=target_weapon,
        range_context=range_context,
        main_is_active=main_is_active,
        main_special_dice_bonus=main_special_dice_bonus,
        suppressive_fire_state=suppressive_fire_state,
        orders=orders,
        partial_cover_probability=partial_cover_probability,
        combat_rules=resolved_combat_rules,
    ):
        metrics, fallback = _evaluate_scenario_sides(
            active_side,
            reactive_side,
            first_active=first_active_side,
            first_reactive=first_reactive_side,
            scored_side=scored_side,
            holoprojector_nullified_sides=holoprojector_nullified_sides,
            holoprojector_wrong_target_probability=resolved_combat_rules[
                "holoprojector_wrong_target_probability"
            ],
            orders=orders,
            max_bucket=max_bucket,
            exact_combination_budget=exact_combination_budget,
        )
        metrics_by_variant.append(metrics)
        variant_weights.append(cover_weight)
        fallback_used = fallback_used or fallback
    return _average_metrics(metrics_by_variant, variant_weights), fallback_used


def _range_band_key_for_distance(distance: Any) -> str:
    try:
        value = int(distance)
    except (TypeError, ValueError):
        return "96"
    if value <= 8:
        return "8"
    if value <= 16:
        return "16"
    if value <= 24:
        return "24"
    if value <= 32:
        return "32"
    if value <= 40:
        return "40"
    if value <= 48:
        return "48"
    return "96"


def _range_weight_for_context(
    context: Mapping[str, Any],
    weights: Mapping[str, float],
) -> float:
    range_label = str(context.get("range_label") or "")
    for band_key, _ in UNIT_WEAPON_RANGE_BANDS:
        if range_label == band_key:
            return float(weights[f"range_band_{band_key}"])
    band_key = _range_band_key_for_distance(context.get("distance"))
    return float(weights[f"range_band_{band_key}"])


def _json_string_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        try:
            loaded = json.loads(value)
        except json.JSONDecodeError:
            return []
    else:
        loaded = value
    if not isinstance(loaded, Sequence) or isinstance(loaded, str | bytes):
        return []
    return [str(item) for item in loaded if item is not None]


def _to_float(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _mean_number(
    rows: Sequence[Mapping[str, Any]],
    column: str,
    *,
    weight_column: str | None = None,
) -> float | None:
    values: list[float] = []
    weights: list[float] = []
    for row in rows:
        value = row.get(column)
        if value is None or isinstance(value, bool):
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            values.append(number)
            weight = 1.0
            if weight_column is not None:
                try:
                    weight = max(0.0, float(row.get(weight_column, 1.0)))
                except (TypeError, ValueError):
                    weight = 1.0
            weights.append(weight)
    if not values:
        return None
    total_weight = sum(weights)
    if total_weight <= 0:
        return 0.0
    return sum(value * weight for value, weight in zip(values, weights, strict=True)) / total_weight


__all__ = [
    "default_all_weapon_analysis_dir",
    "default_all_weapon_scores_dir",
    "default_target_specs",
    "_shooting_outcome",
    "UNCATEGORIZED_WEAPON_CATEGORY",
    "_json_names",
    "_normalized_traits",
    "_has_trait",
    "_martial_arts_level",
    "_martial_arts_mod",
    "_cc_attack_opponent_mod",
    "_cc_attack_self_mod",
    "_cc_attack_burst_bonus",
    "_has_natural_born_warrior",
    "_cc_self_attack_mod",
    "_cc_opponent_mod_for",
    "_cc_burst_bonus",
    "_cc_special_dice_bonus",
    "_is_close_combat_skill",
    "_row_text",
    "_has_regular_hacking_device_text",
    "_has_killer_hacking_device_text",
    "_is_hacker_combatant",
    "_is_hackable_combatant",
    "_hacking_program_targets",
    "_hacking_program_devices",
    "_weapon_can_target",
    "_mimetism_mod",
    "_msv_level",
    "_visual_mod",
    "_weapon_has_property",
    "_has_marksmanship",
    "_has_no_cover",
    "_has_limited_cover",
    "_has_forced_cover",
    "_has_holoprojector",
    "_removes_enemy_cover_on_first_attack",
    "_surprise_attack_opponent_mod",
    "_has_triangulated_fire",
    "_uses_triangulated_fire",
    "_weapon_ignores_partial_cover",
    "_partial_cover_can_affect_save",
    "_partial_cover_can_affect_attack_roll",
    "_partial_cover_can_affect_attack",
    "_clamp_probability",
    "_partial_cover_probability_for_attack",
    "_cover_attack_mod",
    "_cover_save_mod",
    "_is_tag",
    "_unit_family_label",
    "_can_fireteam",
    "_unit_profile_records",
    "_row_has_fireteam_access",
    "_json_sequence",
    "_fireteam_entries",
    "_fireteam_access_by_isc",
    "_can_fireteam_from_map",
    "_has_weapon",
    "_stat_block_row",
    "_metadata_weapon_by_name",
    "_combatant_from_stat_block",
    "_all_weapon_score_combatant",
    "_hacking_device_equipment_names",
    "_close_combat_skill_names",
    "_candidate_rows",
    "_resolve_combatant",
    "_is_excluded_weapon",
    "_normalized_category_text",
    "_weapon_category_matches",
    "_weapon_category_matches_for",
    "_weapon_category_fields",
    "_target_weight_key",
    "_target_weight_keys",
    "_target_multiplier_from_mapping",
    "_target_weight_for_weapon",
    "_target_weight_payload",
    "_category_stat_block_combatant",
    "_resolved_weapon_analysis_targets",
    "_is_impact_template",
    "_state_properties",
    "_disposable_count",
    "_normalize_scoring_key",
    "_normalized_text_has_phrase",
    "_resolve_weapon_scoring_weights",
    "_range_contexts",
    "_fixed_range_context",
    "_no_range_band_context",
    "_uses_zone_of_control_range",
    "_range_score_contexts",
    "_overall_range_contexts",
    "_skip_context_for_overall_score",
    "_best_range_context",
    "_success_value",
    "_burst_for_side",
    "_special_dice_for",
    "_profile_against",
    "_trinity_profile",
    "_hacking_reactive_weapon",
    "_safe_calculate",
    "_result_with_current_names",
    "_side_targeted_projection",
    "_holoprojector_nullified_sides",
    "_holoprojector_projection_branches",
    "_firefight_result_from_joint",
    "_combine_any_probability",
    "_sequential_firefight_result",
    "_weighted_firefight_result",
    "_first_exchange_result",
    "_evaluate_scenario_result",
    "_is_terminal_wound_state",
    "_probability_after_expected_trials",
    "_evaluate_until_kill_result",
    "clear_all_weapon_analysis_caches",
    "_scenario_sides",
    "_scenario_participants",
    "_cover_state_options",
    "_scenario_side_variants",
    "_scenario_evaluation_key",
    "_evaluate_scenario_sides",
    "_independent_fallback",
    "_normal_roll_result",
    "_normal_roll_hit_and_wound_distribution",
    "_normal_roll_hit_and_wound_distribution_cached",
    "_repeat_distribution",
    "_metrics_for_result",
    "_average_metrics",
    "_scenario",
    "_range_band_key_for_distance",
    "_range_weight_for_context",
    "_json_string_list",
    "_to_float",
    "_mean_number",
]
