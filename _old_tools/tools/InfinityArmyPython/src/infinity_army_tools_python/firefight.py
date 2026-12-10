from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from functools import cache, cached_property
from itertools import combinations, combinations_with_replacement
from typing import Any, Literal

from .display import has_continuous_damage_text

ActionType = Literal["attack", "dodge", "none"]

FIREFIGHT_HASH_VERSION = 5
FIREFIGHT_RESULT_HASH_TABLE: dict[tuple[Any, ...], FirefightResult] = {}


@dataclass(frozen=True)
class RollResult:
    value: int
    success: bool
    critical: bool


@dataclass(frozen=True)
class WeaponProfile:
    weapon_id: int | None
    name: str
    mode: str | None = None
    burst: int = 1
    damage: int | None = None
    ammunition: tuple[str, ...] = ("N",)
    saving: str = "ARM"
    saving_num: int = 1
    properties: tuple[str, ...] = ()
    range_bands: tuple[tuple[int, int], ...] = ()

    @property
    def display_name(self) -> str:
        return f"{self.name} ({self.mode})" if self.mode else self.name

    @cached_property
    def is_direct_template(self) -> bool:
        return any("direct template" in prop.lower() for prop in self.properties)

    @cached_property
    def is_continuous_damage(self) -> bool:
        return any(has_continuous_damage_text(prop) for prop in self.properties)

    @cached_property
    def is_cc(self) -> bool:
        return (
            any(prop.lower() == "cc" for prop in self.properties)
            or "cc weapon" in self.name.lower()
        )

    @cached_property
    def is_em(self) -> bool:
        return (
            any(ammo.strip().upper() in {"E/M", "EM"} for ammo in self.ammunition)
            or "e/m" in self.display_name.casefold()
        )


@dataclass(frozen=True)
class FighterProfile:
    name: str
    arm: int = 0
    bts: int = 0
    ph: int = 10
    wounds: int = 1
    is_structure: bool = False
    cover_save_mod: int = 0
    other_save_mod: int = 0
    immunity_critical: bool = False
    immunity_arm: bool = False
    immunity_bts: bool = False
    immunity_ap: bool = False
    immunity_continuous_damage: bool = False
    immunity_isolated: bool = False
    nwi_extra_wounds: int = 0


@dataclass(frozen=True)
class SideInput:
    name: str
    profile: FighterProfile
    action_type: ActionType = "attack"
    burst: int = 1
    special_dice: int = 0
    success_value: int = 0
    weapon: WeaponProfile | None = None


@dataclass(frozen=True)
class SaveGroup:
    saving: str
    count: int
    wounds_per_failed_save: int = 1
    continuous: bool = False


@dataclass(frozen=True)
class FirefightResult:
    active_name: str
    reactive_name: str
    orders: int
    active_hit_probability: float
    reactive_hit_probability: float
    active_win_probability: float
    reactive_win_probability: float
    face_to_face_tie_probability: float
    active_expected_wounds: float
    reactive_expected_wounds: float
    active_chance_1_plus_wounds: float
    active_chance_2_plus_wounds: float
    active_chance_3_plus_wounds: float
    reactive_chance_1_plus_wounds: float
    reactive_chance_2_plus_wounds: float
    reactive_chance_3_plus_wounds: float
    neither_causes_wounds_probability: float
    active_wound_distribution: dict[int, float]
    reactive_wound_distribution: dict[int, float]
    joint_wound_distribution: dict[tuple[int, int], float]

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["active_wound_distribution"] = {
            str(key): value for key, value in self.active_wound_distribution.items()
        }
        payload["reactive_wound_distribution"] = {
            str(key): value for key, value in self.reactive_wound_distribution.items()
        }
        payload["joint_wound_distribution"] = {
            f"{active}:{reactive}": value
            for (active, reactive), value in self.joint_wound_distribution.items()
        }
        return payload


def apply_mod_cap(attribute: int, *mods: int) -> int:
    total_mod = max(-12, min(12, sum(mods)))
    return attribute + total_mod


def classify_d20(die: int, success_value: int) -> RollResult:
    if die < 1 or die > 20:
        raise ValueError("d20 results must be between 1 and 20")
    if success_value < 1:
        return RollResult(value=die, success=False, critical=False)
    if success_value <= 20:
        success = die <= success_value
        return RollResult(value=die, success=success, critical=success and die == success_value)

    excess = min(success_value - 20, 20)
    return RollResult(
        value=die,
        success=True,
        critical=die == 20 or die <= excess,
    )


def pass_probability(success_value: int) -> float:
    if success_value < 1:
        return 0.0
    if success_value >= 20:
        return 1.0
    return success_value / 20.0


def fail_probability(success_value: int) -> float:
    return 1.0 - pass_probability(success_value)


def surviving_hits(
    my_successes: tuple[RollResult, ...],
    enemy_successes: tuple[RollResult, ...],
) -> tuple[RollResult, ...]:
    enemy_has_crit = any(result.critical for result in enemy_successes)
    survivors: list[RollResult] = []
    for my_die in my_successes:
        if my_die.critical:
            if not enemy_has_crit:
                survivors.append(my_die)
            continue
        if enemy_has_crit:
            continue
        cancelled = any(
            enemy_die.success and not enemy_die.critical and enemy_die.value >= my_die.value
            for enemy_die in enemy_successes
        )
        if not cancelled:
            survivors.append(my_die)
    return tuple(survivors)


@cache
def resolve_face_to_face(
    active_rolls: tuple[RollResult, ...],
    reactive_rolls: tuple[RollResult, ...],
) -> tuple[tuple[RollResult, ...], tuple[RollResult, ...]]:
    active_successes = tuple(result for result in active_rolls if result.success)
    reactive_successes = tuple(result for result in reactive_rolls if result.success)
    if any(result.critical for result in active_successes) and any(
        result.critical for result in reactive_successes
    ):
        return (), ()
    return (
        surviving_hits(active_successes, reactive_successes),
        surviving_hits(reactive_successes, active_successes),
    )


def _roll_sort_key(result: RollResult) -> tuple[int, int, int]:
    return (result.value, int(result.success), int(result.critical))


@cache
def _roll_distribution(
    dice_count: int,
    success_value: int,
) -> tuple[tuple[tuple[RollResult, ...], float], ...]:
    if dice_count < 0:
        raise ValueError("dice_count cannot be negative")
    if dice_count == 0:
        return (((), 1.0),)

    counts: dict[tuple[RollResult, ...], int] = defaultdict(int)
    total = 20**dice_count
    total_permutations = math.factorial(dice_count)
    for dice in combinations_with_replacement(range(1, 21), dice_count):
        die_counts = Counter(dice)
        permutations = total_permutations
        for count in die_counts.values():
            permutations //= math.factorial(count)
        rolls = tuple(
            sorted((classify_d20(die, success_value) for die in dice), key=_roll_sort_key)
        )
        counts[rolls] += permutations
    return tuple((rolls, count / total) for rolls, count in counts.items())


@cache
def _kept_sets(
    raw_rolls: tuple[RollResult, ...],
    kept_count: int,
) -> tuple[tuple[RollResult, ...], ...]:
    if kept_count <= 0:
        return ((),)
    if kept_count >= len(raw_rolls):
        return (raw_rolls,)
    kept = {
        tuple(sorted(candidate, key=_roll_sort_key))
        for candidate in combinations(raw_rolls, kept_count)
    }
    return tuple(sorted(kept, key=lambda rolls: tuple(_roll_sort_key(roll) for roll in rolls)))


def _successes(rolls: tuple[RollResult, ...]) -> tuple[RollResult, ...]:
    return tuple(result for result in rolls if result.success)


def _template_hit() -> tuple[RollResult, ...]:
    return (RollResult(value=0, success=True, critical=False),)


def _side_roll_count(side: SideInput) -> int:
    if side.action_type == "none":
        return 0
    if side.action_type == "attack" and side.weapon and side.weapon.is_direct_template:
        return 0
    return max(0, side.burst + side.special_dice)


def _side_kept_count(side: SideInput) -> int:
    if side.action_type == "none":
        return 0
    if side.action_type == "attack" and side.weapon and side.weapon.is_direct_template:
        return 0
    return max(0, side.burst)


def clear_firefight_hash_table() -> None:
    FIREFIGHT_RESULT_HASH_TABLE.clear()
    firefight_hash_key.cache_clear()
    resolve_face_to_face.cache_clear()
    save_success_value.cache_clear()
    _has_ammo.cache_clear()
    _base_save_groups.cache_clear()
    _target_wound_bucket.cache_clear()
    wound_distribution_for_hit.cache_clear()
    wound_distribution_for_hits.cache_clear()


def _profile_hash_payload(profile: FighterProfile) -> dict[str, Any]:
    return {
        "arm": profile.arm,
        "bts": profile.bts,
        "ph": profile.ph,
        "wounds": profile.wounds,
        "is_structure": profile.is_structure,
        "cover_save_mod": profile.cover_save_mod,
        "other_save_mod": profile.other_save_mod,
        "immunity_critical": profile.immunity_critical,
        "immunity_arm": profile.immunity_arm,
        "immunity_bts": profile.immunity_bts,
        "immunity_ap": profile.immunity_ap,
        "immunity_continuous_damage": profile.immunity_continuous_damage,
        "immunity_isolated": profile.immunity_isolated,
        "nwi_extra_wounds": profile.nwi_extra_wounds,
    }


def _weapon_hash_payload(weapon: WeaponProfile | None) -> dict[str, Any] | None:
    if weapon is None:
        return None
    return {
        "burst": weapon.burst,
        "damage": weapon.damage,
        "ammunition": tuple(weapon.ammunition),
        "saving": weapon.saving,
        "saving_num": weapon.saving_num,
        "properties": tuple(sorted(weapon.properties)),
        "is_direct_template": weapon.is_direct_template,
        "is_continuous_damage": weapon.is_continuous_damage,
        "is_cc": weapon.is_cc,
        "is_em": weapon.is_em,
    }


def _profile_mechanics_key(profile: FighterProfile) -> tuple[Any, ...]:
    return (
        profile.arm,
        profile.bts,
        profile.ph,
        profile.wounds,
        profile.is_structure,
        profile.cover_save_mod,
        profile.other_save_mod,
        profile.immunity_critical,
        profile.immunity_arm,
        profile.immunity_bts,
        profile.immunity_ap,
        profile.immunity_continuous_damage,
        profile.immunity_isolated,
        profile.nwi_extra_wounds,
    )


def _weapon_mechanics_key(weapon: WeaponProfile | None) -> tuple[Any, ...] | None:
    if weapon is None:
        return None
    return (
        weapon.burst,
        weapon.damage,
        tuple(weapon.ammunition),
        weapon.saving,
        weapon.saving_num,
        tuple(sorted(weapon.properties)),
        weapon.is_direct_template,
        weapon.is_continuous_damage,
        weapon.is_cc,
        weapon.is_em,
    )


def _side_mechanics_key(side: SideInput, *, receives_attack: bool) -> tuple[Any, ...]:
    return (
        side.action_type,
        side.burst,
        side.special_dice,
        side.success_value,
        _side_roll_count(side),
        _side_kept_count(side),
        _profile_mechanics_key(side.profile) if receives_attack else None,
        _weapon_mechanics_key(side.weapon) if side.action_type == "attack" else None,
    )


def firefight_mechanics_key(
    active: SideInput,
    reactive: SideInput,
    *,
    max_bucket: int,
    orders: int,
) -> tuple[Any, ...]:
    return (
        FIREFIGHT_HASH_VERSION,
        orders,
        max_bucket,
        _side_mechanics_key(active, receives_attack=reactive.action_type == "attack"),
        _side_mechanics_key(reactive, receives_attack=active.action_type == "attack"),
    )


def _side_hash_payload(side: SideInput, *, receives_attack: bool) -> dict[str, Any]:
    return {
        "action_type": side.action_type,
        "burst": side.burst,
        "special_dice": side.special_dice,
        "success_value": side.success_value,
        "raw_roll_count": _side_roll_count(side),
        "kept_roll_count": _side_kept_count(side),
        "profile": _profile_hash_payload(side.profile) if receives_attack else None,
        "weapon": _weapon_hash_payload(side.weapon) if side.action_type == "attack" else None,
    }


def firefight_hash_payload(
    active: SideInput,
    reactive: SideInput,
    *,
    max_bucket: int,
    orders: int,
) -> dict[str, Any]:
    return {
        "version": FIREFIGHT_HASH_VERSION,
        "rules": {
            "critical_values": "success_value_above_20_crits_on_20_and_wrapped_low_values",
            "face_to_face": "criticals_beat_noncriticals_both_crit_ties_lower_or_equal_successes_cancel",
            "special_dice": "kept_rolls_chosen_from_raw_rolls_by_expected_wound_swing",
            "direct_template": "automatic_hit_unless_opposed_by_successful_dodge",
            "critical_save": "critical_adds_extra_save_unless_target_has_immunity_critical",
        },
        "orders": orders,
        "max_bucket": max_bucket,
        "active": _side_hash_payload(
            active,
            receives_attack=reactive.action_type == "attack",
        ),
        "reactive": _side_hash_payload(
            reactive,
            receives_attack=active.action_type == "attack",
        ),
    }


@cache
def firefight_hash_key(
    active: SideInput,
    reactive: SideInput,
    *,
    max_bucket: int,
    orders: int,
) -> str:
    payload = firefight_hash_payload(
        active,
        reactive,
        max_bucket=max_bucket,
        orders=orders,
    )
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _with_current_names(
    result: FirefightResult,
    active: SideInput,
    reactive: SideInput,
) -> FirefightResult:
    if result.active_name == active.name and result.reactive_name == reactive.name:
        return result
    return replace(result, active_name=active.name, reactive_name=reactive.name)


def _resolve_rolls(
    active: SideInput,
    reactive: SideInput,
    active_rolls: tuple[RollResult, ...],
    reactive_rolls: tuple[RollResult, ...],
) -> tuple[tuple[RollResult, ...], tuple[RollResult, ...]]:
    active_direct = (
        active.action_type == "attack" and active.weapon and active.weapon.is_direct_template
    )
    reactive_direct = (
        reactive.action_type == "attack" and reactive.weapon and reactive.weapon.is_direct_template
    )

    if active_direct or reactive_direct:
        active_hits: tuple[RollResult, ...] = ()
        reactive_hits: tuple[RollResult, ...] = ()
        if active_direct:
            active_hits = (
                ()
                if reactive.action_type == "dodge" and _successes(reactive_rolls)
                else _template_hit()
            )
        elif active.action_type == "attack":
            active_hits = _successes(active_rolls)
        if reactive_direct:
            reactive_hits = (
                ()
                if active.action_type == "dodge" and _successes(active_rolls)
                else _template_hit()
            )
        elif reactive.action_type == "attack":
            reactive_hits = _successes(reactive_rolls)
        return active_hits, reactive_hits

    if active.action_type == "attack" and reactive.action_type == "attack":
        return resolve_face_to_face(active_rolls, reactive_rolls)
    if active.action_type == "attack" and reactive.action_type == "dodge":
        active_hits, _ = resolve_face_to_face(active_rolls, reactive_rolls)
        return active_hits, ()
    if active.action_type == "dodge" and reactive.action_type == "attack":
        _, reactive_hits = resolve_face_to_face(active_rolls, reactive_rolls)
        return (), reactive_hits
    if active.action_type == "attack":
        return _successes(active_rolls), ()
    if reactive.action_type == "attack":
        return (), _successes(reactive_rolls)
    return (), ()


def _stat_for_saving(profile: FighterProfile, saving: str) -> int:
    normalized = saving.strip().upper()
    if normalized in {"ARM", "ARM AND BTS", "ARM+BTS"}:
        return profile.arm
    if normalized == "BTS":
        return profile.bts
    if normalized == "ARM/2":
        return max(1, math.ceil(profile.arm / 2)) if profile.arm > 0 else 0
    if normalized == "BTS/2":
        return max(1, math.ceil(profile.bts / 2)) if profile.bts > 0 else 0
    if normalized == "ARM=0":
        return 0
    if normalized == "BTS=0":
        return 0
    if normalized.startswith("PH"):
        modifier = 0
        suffix = normalized[2:]
        if suffix:
            try:
                modifier = int(suffix)
            except ValueError:
                modifier = 0
        return profile.ph + modifier
    return profile.arm


@cache
def save_success_value(profile: FighterProfile, weapon: WeaponProfile, saving: str) -> int:
    damage = weapon.damage or 0
    return (
        _stat_for_saving(profile, saving)
        + damage
        + profile.cover_save_mod
        + profile.other_save_mod
    )


@cache
def _has_ammo(weapon: WeaponProfile, *names: str) -> bool:
    wanted = {name.upper() for name in names}
    return any(ammo.upper() in wanted for ammo in weapon.ammunition)


@cache
def _base_save_groups(
    weapon: WeaponProfile,
    *,
    count_override: int | None = None,
    wounds_per_failed_save: int | None = None,
    continuous: bool | None = None,
) -> tuple[SaveGroup, ...]:
    saving = weapon.saving.strip()
    if not saving or saving in {"-", "*"} or weapon.damage is None:
        return ()
    count = count_override if count_override is not None else max(1, weapon.saving_num)
    wounds = wounds_per_failed_save if wounds_per_failed_save is not None else 1
    is_continuous = weapon.is_continuous_damage if continuous is None else continuous
    if _has_ammo(weapon, "T2") and wounds_per_failed_save is None:
        wounds = 2
    if saving.upper() in {"ARM AND BTS", "ARM+BTS"}:
        return (
            SaveGroup("ARM", 1, wounds, is_continuous),
            SaveGroup("BTS", 1, wounds, is_continuous),
        )
    return (SaveGroup(saving, count, wounds, is_continuous),)


def _weapon_is_comms_attack(weapon: WeaponProfile) -> bool:
    return any("comms attack" in prop.casefold() for prop in weapon.properties)


def _immunity_adjusted_save_group(
    group: SaveGroup,
    weapon: WeaponProfile,
    target: FighterProfile,
) -> SaveGroup:
    if _weapon_is_comms_attack(weapon):
        return group

    saving = group.saving.strip().upper()
    uses_arm = saving.startswith("ARM")
    uses_bts = saving.startswith("BTS")
    stat_immunity = (uses_arm and target.immunity_arm) or (uses_bts and target.immunity_bts)
    ap_immunity = target.immunity_ap and _has_ammo(weapon, "AP") and (uses_arm or uses_bts)

    if stat_immunity:
        return SaveGroup(
            "ARM" if uses_arm else "BTS",
            1,
            1,
            False,
        )

    adjusted_saving = group.saving
    if ap_immunity:
        adjusted_saving = "ARM" if uses_arm else "BTS"
    return SaveGroup(
        adjusted_saving,
        group.count,
        group.wounds_per_failed_save,
        False if target.immunity_continuous_damage else group.continuous,
    )


def save_groups_for_hit(
    hit: RollResult,
    weapon: WeaponProfile,
    target: FighterProfile,
) -> list[SaveGroup]:
    if weapon.is_em and target.immunity_isolated:
        return []
    groups = list(_base_save_groups(weapon))
    if hit.critical and not target.immunity_critical:
        critical_wounds = 1 if _has_ammo(weapon, "T2") else None
        groups.extend(
            _base_save_groups(
                weapon,
                count_override=1,
                wounds_per_failed_save=critical_wounds,
                continuous=False,
            )
        )
    return [_immunity_adjusted_save_group(group, weapon, target) for group in groups]


def _zero_distribution(max_bucket: int) -> dict[int, float]:
    return {bucket: 0.0 for bucket in range(max_bucket + 1)}


def _cap_bucket(value: int, max_bucket: int) -> int:
    return max_bucket if value >= max_bucket else value


@cache
def _target_wound_bucket(target: FighterProfile, max_bucket: int) -> int:
    return max(1, min(max_bucket, target.wounds))


def convolve_distribution(
    left: dict[int, float],
    right: dict[int, float],
    max_bucket: int,
) -> dict[int, float]:
    output = _zero_distribution(max_bucket)
    for left_wounds, left_probability in left.items():
        for right_wounds, right_probability in right.items():
            output[_cap_bucket(left_wounds + right_wounds, max_bucket)] += (
                left_probability * right_probability
            )
    return output


def _finite_save_group_distribution(
    group: SaveGroup,
    target: FighterProfile,
    weapon: WeaponProfile,
    max_bucket: int,
) -> dict[int, float]:
    save_sv = save_success_value(target, weapon, group.saving)
    fail = fail_probability(save_sv)
    pass_ = 1.0 - fail
    distribution = {0: 1.0}
    for _ in range(group.count):
        distribution = convolve_distribution(
            distribution,
            {0: pass_, group.wounds_per_failed_save: fail},
            max_bucket,
        )
    return distribution


def _continuous_save_distribution(
    group: SaveGroup,
    target: FighterProfile,
    weapon: WeaponProfile,
    max_bucket: int,
) -> dict[int, float]:
    save_sv = save_success_value(target, weapon, group.saving)
    fail = fail_probability(save_sv)
    pass_ = 1.0 - fail
    distribution = _zero_distribution(max_bucket)
    distribution[0] = pass_
    for wounds in range(1, max_bucket):
        distribution[wounds] = (fail**wounds) * pass_
    distribution[max_bucket] = fail**max_bucket
    return distribution


@cache
def wound_distribution_for_hit(
    hit: RollResult,
    weapon: WeaponProfile | None,
    target: FighterProfile,
    max_bucket: int = 3,
) -> dict[int, float]:
    if weapon is None:
        return {0: 1.0}
    max_bucket = max(max_bucket, target.wounds)
    target_max_bucket = _target_wound_bucket(target, max_bucket)
    distribution = {0: 1.0}
    for group in save_groups_for_hit(hit, weapon, target):
        group_distribution = (
            _continuous_save_distribution(group, target, weapon, target_max_bucket)
            if group.continuous
            else _finite_save_group_distribution(group, target, weapon, target_max_bucket)
        )
        distribution = convolve_distribution(distribution, group_distribution, target_max_bucket)
    return distribution


@cache
def wound_distribution_for_hits(
    hits: tuple[RollResult, ...],
    weapon: WeaponProfile | None,
    target: FighterProfile,
    max_bucket: int = 3,
) -> dict[int, float]:
    max_bucket = max(max_bucket, target.wounds)
    target_max_bucket = _target_wound_bucket(target, max_bucket)
    distribution = {0: 1.0}
    for hit in hits:
        distribution = convolve_distribution(
            distribution,
            wound_distribution_for_hit(hit, weapon, target, max_bucket),
            target_max_bucket,
        )
    return distribution


def _expected_wounds(distribution: dict[int, float]) -> float:
    return sum(wounds * probability for wounds, probability in distribution.items())


def _score_kept_pair(
    active: SideInput,
    reactive: SideInput,
    active_rolls: tuple[RollResult, ...],
    reactive_rolls: tuple[RollResult, ...],
    max_bucket: int,
    standard_face_to_face: bool,
) -> float:
    active_hits, reactive_hits = (
        resolve_face_to_face(active_rolls, reactive_rolls)
        if standard_face_to_face
        else _resolve_rolls(active, reactive, active_rolls, reactive_rolls)
    )
    active_wounds = wound_distribution_for_hits(
        active_hits, active.weapon, reactive.profile, max_bucket
    )
    reactive_wounds = wound_distribution_for_hits(
        reactive_hits, reactive.weapon, active.profile, max_bucket
    )
    return _expected_wounds(active_wounds) - _expected_wounds(reactive_wounds)


def _cached_kept_pair_score(
    score_cache: dict[
        tuple[tuple[RollResult, ...], tuple[RollResult, ...]],
        float,
    ],
    active: SideInput,
    reactive: SideInput,
    active_rolls: tuple[RollResult, ...],
    reactive_rolls: tuple[RollResult, ...],
    max_bucket: int,
    standard_face_to_face: bool,
) -> float:
    key = (active_rolls, reactive_rolls)
    try:
        return score_cache[key]
    except KeyError:
        score = _score_kept_pair(
            active,
            reactive,
            active_rolls,
            reactive_rolls,
            max_bucket,
            standard_face_to_face,
        )
        score_cache[key] = score
        return score


def _choose_kept_rolls(
    active: SideInput,
    reactive: SideInput,
    active_raw: tuple[RollResult, ...],
    reactive_raw: tuple[RollResult, ...],
    max_bucket: int,
    score_cache: dict[
        tuple[tuple[RollResult, ...], tuple[RollResult, ...]],
        float,
    ],
    standard_face_to_face: bool,
) -> tuple[tuple[RollResult, ...], tuple[RollResult, ...]]:
    active_candidates = _kept_sets(active_raw, _side_kept_count(active))
    reactive_candidates = _kept_sets(reactive_raw, _side_kept_count(reactive))
    if len(active_candidates) == 1 and len(reactive_candidates) == 1:
        return active_candidates[0], reactive_candidates[0]

    if len(active_candidates) > 1:
        best_active = active_candidates[0]
        best_reactive = reactive_candidates[0]
        best_score = -float("inf")
        for active_candidate in active_candidates:
            reactive_best = reactive_candidates[0]
            reactive_score = float("inf")
            for reactive_candidate in reactive_candidates:
                score = _cached_kept_pair_score(
                    score_cache,
                    active,
                    reactive,
                    active_candidate,
                    reactive_candidate,
                    max_bucket,
                    standard_face_to_face,
                )
                if score < reactive_score:
                    reactive_score = score
                    reactive_best = reactive_candidate
            if reactive_score > best_score:
                best_score = reactive_score
                best_active = active_candidate
                best_reactive = reactive_best
        return best_active, best_reactive

    best_reactive = reactive_candidates[0]
    best_score = float("inf")
    for reactive_candidate in reactive_candidates:
        score = _cached_kept_pair_score(
            score_cache,
            active,
            reactive,
            active_candidates[0],
            reactive_candidate,
            max_bucket,
            standard_face_to_face,
        )
        if score < best_score:
            best_score = score
            best_reactive = reactive_candidate
    return active_candidates[0], best_reactive


def _accumulate_dist(
    total: dict[int, float],
    distribution: dict[int, float],
    probability: float,
) -> None:
    for wounds, wound_probability in distribution.items():
        total[wounds] += probability * wound_probability


def _result_from_joint(
    *,
    active: SideInput,
    reactive: SideInput,
    orders: int,
    active_hit_probability: float,
    reactive_hit_probability: float,
    active_win_probability: float,
    reactive_win_probability: float,
    face_to_face_tie_probability: float,
    joint_distribution: dict[tuple[int, int], float],
    max_bucket: int,
) -> FirefightResult:
    active_distribution = _zero_distribution(max_bucket)
    reactive_distribution = _zero_distribution(max_bucket)
    for (active_wounds, reactive_wounds), probability in joint_distribution.items():
        active_distribution[active_wounds] += probability
        reactive_distribution[reactive_wounds] += probability

    return FirefightResult(
        active_name=active.name,
        reactive_name=reactive.name,
        orders=orders,
        active_hit_probability=active_hit_probability,
        reactive_hit_probability=reactive_hit_probability,
        active_win_probability=active_win_probability,
        reactive_win_probability=reactive_win_probability,
        face_to_face_tie_probability=face_to_face_tie_probability,
        active_expected_wounds=_expected_wounds(active_distribution),
        reactive_expected_wounds=_expected_wounds(reactive_distribution),
        active_chance_1_plus_wounds=1.0 - active_distribution.get(0, 0.0),
        active_chance_2_plus_wounds=sum(
            probability for wounds, probability in active_distribution.items() if wounds >= 2
        ),
        active_chance_3_plus_wounds=sum(
            probability for wounds, probability in active_distribution.items() if wounds >= 3
        ),
        reactive_chance_1_plus_wounds=1.0 - reactive_distribution.get(0, 0.0),
        reactive_chance_2_plus_wounds=sum(
            probability for wounds, probability in reactive_distribution.items() if wounds >= 2
        ),
        reactive_chance_3_plus_wounds=sum(
            probability for wounds, probability in reactive_distribution.items() if wounds >= 3
        ),
        neither_causes_wounds_probability=joint_distribution.get((0, 0), 0.0),
        active_wound_distribution=active_distribution,
        reactive_wound_distribution=reactive_distribution,
        joint_wound_distribution=joint_distribution,
    )


def _repeat_joint_distribution(
    joint_distribution: dict[tuple[int, int], float],
    orders: int,
    active_max_bucket: int,
    reactive_max_bucket: int,
) -> dict[tuple[int, int], float]:
    repeated = {(0, 0): 1.0}
    for _ in range(orders):
        next_dist: dict[tuple[int, int], float] = defaultdict(float)
        for (left_active, left_reactive), left_probability in repeated.items():
            for (right_active, right_reactive), right_probability in joint_distribution.items():
                next_dist[
                    (
                        _cap_bucket(left_active + right_active, active_max_bucket),
                        _cap_bucket(left_reactive + right_reactive, reactive_max_bucket),
                    )
                ] += left_probability * right_probability
        repeated = dict(next_dist)
    return repeated


def calculate_firefight(
    active: SideInput,
    reactive: SideInput,
    *,
    max_bucket: int = 3,
    orders: int = 1,
    max_roll_combinations: int = 5_000_000,
) -> FirefightResult:
    if orders < 1:
        raise ValueError("orders must be at least 1")
    max_bucket = max(max_bucket, active.profile.wounds, reactive.profile.wounds)
    cache_key = firefight_mechanics_key(
        active,
        reactive,
        max_bucket=max_bucket,
        orders=orders,
    )
    cached = FIREFIGHT_RESULT_HASH_TABLE.get(cache_key)
    if cached is not None:
        return _with_current_names(cached, active, reactive)

    active_roll_count = _side_roll_count(active)
    reactive_roll_count = _side_roll_count(reactive)
    roll_combinations = 20 ** (active_roll_count + reactive_roll_count)
    if roll_combinations > max_roll_combinations:
        raise ValueError(
            f"firefight requires {roll_combinations:,} raw roll combinations; "
            f"increase max_roll_combinations to run it"
        )

    active_distribution = _roll_distribution(active_roll_count, active.success_value)
    reactive_distribution = _roll_distribution(reactive_roll_count, reactive.success_value)
    active_wound_total = _zero_distribution(max_bucket)
    reactive_wound_total = _zero_distribution(max_bucket)
    joint_distribution: dict[tuple[int, int], float] = defaultdict(float)
    active_hit_probability = 0.0
    reactive_hit_probability = 0.0
    active_win_probability = 0.0
    reactive_win_probability = 0.0
    face_to_face_tie_probability = 0.0
    needs_kept_roll_selection = active.special_dice > 0 or reactive.special_dice > 0
    standard_face_to_face = (
        active.action_type == "attack"
        and reactive.action_type == "attack"
        and active.weapon is not None
        and reactive.weapon is not None
        and not active.weapon.is_direct_template
        and not reactive.weapon.is_direct_template
    )
    kept_pair_score_cache: dict[
        tuple[tuple[RollResult, ...], tuple[RollResult, ...]],
        float,
    ] = {}

    for active_raw, active_probability in active_distribution:
        for reactive_raw, reactive_probability in reactive_distribution:
            probability = active_probability * reactive_probability
            if needs_kept_roll_selection:
                active_rolls, reactive_rolls = _choose_kept_rolls(
                    active,
                    reactive,
                    active_raw,
                    reactive_raw,
                    max_bucket,
                    kept_pair_score_cache,
                    standard_face_to_face,
                )
            else:
                active_rolls, reactive_rolls = active_raw, reactive_raw
            active_hits, reactive_hits = (
                resolve_face_to_face(active_rolls, reactive_rolls)
                if standard_face_to_face
                else _resolve_rolls(
                    active,
                    reactive,
                    active_rolls,
                    reactive_rolls,
                )
            )
            if active_hits:
                active_hit_probability += probability
            if reactive_hits:
                reactive_hit_probability += probability
            if active_hits and not reactive_hits:
                active_win_probability += probability
            elif reactive_hits and not active_hits:
                reactive_win_probability += probability
            else:
                face_to_face_tie_probability += probability

            active_wounds = wound_distribution_for_hits(
                active_hits, active.weapon, reactive.profile, max_bucket
            )
            reactive_wounds = wound_distribution_for_hits(
                reactive_hits, reactive.weapon, active.profile, max_bucket
            )
            _accumulate_dist(active_wound_total, active_wounds, probability)
            _accumulate_dist(reactive_wound_total, reactive_wounds, probability)
            for active_bucket, active_bucket_probability in active_wounds.items():
                for reactive_bucket, reactive_bucket_probability in reactive_wounds.items():
                    joint_distribution[(active_bucket, reactive_bucket)] += (
                        probability * active_bucket_probability * reactive_bucket_probability
                    )

    del active_wound_total, reactive_wound_total
    if orders > 1:
        joint_distribution = defaultdict(
            float,
            _repeat_joint_distribution(
                dict(joint_distribution),
                orders,
                _target_wound_bucket(active.profile, max_bucket),
                _target_wound_bucket(reactive.profile, max_bucket),
            ),
        )
        active_hit_probability = 1.0 - ((1.0 - active_hit_probability) ** orders)
        reactive_hit_probability = 1.0 - ((1.0 - reactive_hit_probability) ** orders)
        active_win_probability = 1.0 - ((1.0 - active_win_probability) ** orders)
        reactive_win_probability = 1.0 - ((1.0 - reactive_win_probability) ** orders)
        face_to_face_tie_probability = face_to_face_tie_probability**orders

    result = _result_from_joint(
        active=active,
        reactive=reactive,
        orders=orders,
        active_hit_probability=active_hit_probability,
        reactive_hit_probability=reactive_hit_probability,
        active_win_probability=active_win_probability,
        reactive_win_probability=reactive_win_probability,
        face_to_face_tie_probability=face_to_face_tie_probability,
        joint_distribution=dict(joint_distribution),
        max_bucket=max_bucket,
    )
    FIREFIGHT_RESULT_HASH_TABLE[cache_key] = result
    return result
