from __future__ import annotations

import pytest

from infinity_army_tools_python.firefight import (
    FIREFIGHT_RESULT_HASH_TABLE,
    FighterProfile,
    RollResult,
    SideInput,
    WeaponProfile,
    apply_mod_cap,
    calculate_firefight,
    classify_d20,
    clear_firefight_hash_table,
    firefight_hash_key,
    firefight_mechanics_key,
    resolve_face_to_face,
    save_groups_for_hit,
    wound_distribution_for_hit,
    wound_distribution_for_hits,
)


def test_classify_d20_handles_criticals_and_success_values_above_20() -> None:
    assert classify_d20(13, 13) == RollResult(value=13, success=True, critical=True)
    assert classify_d20(14, 13) == RollResult(value=14, success=False, critical=False)
    assert classify_d20(1, 0) == RollResult(value=1, success=False, critical=False)
    assert classify_d20(1, 23) == RollResult(value=1, success=True, critical=True)
    assert classify_d20(4, 23) == RollResult(value=4, success=True, critical=False)
    assert classify_d20(20, 23) == RollResult(value=20, success=True, critical=True)


def test_mod_cap_applies_to_roll_mods_not_attribute() -> None:
    assert apply_mod_cap(13, 6, 6, 3) == 25
    assert apply_mod_cap(13, -6, -6, -3) == 1


def test_face_to_face_criticals_cancel_when_both_players_crit() -> None:
    active_hits, reactive_hits = resolve_face_to_face(
        (RollResult(13, True, True),),
        (RollResult(11, True, True),),
    )

    assert active_hits == ()
    assert reactive_hits == ()


def test_prompt_b3_vs_b1_face_to_face_hit_probabilities() -> None:
    weapon = WeaponProfile(None, "Test Rifle", burst=3, damage=7, saving="ARM")
    profile = FighterProfile("Trooper", arm=0, bts=0, ph=10)

    result = calculate_firefight(
        SideInput("active", profile, "attack", burst=3, success_value=13, weapon=weapon),
        SideInput("reactive", profile, "attack", burst=1, success_value=13, weapon=weapon),
    )

    assert result.active_hit_probability == pytest.approx(0.714, abs=0.001)
    assert result.reactive_hit_probability == pytest.approx(0.223, abs=0.001)
    assert result.active_expected_wounds > result.reactive_expected_wounds


def test_da_and_critical_extra_saves_are_reflected_in_wound_distribution() -> None:
    weapon = WeaponProfile(
        None,
        "DA Rifle",
        damage=7,
        ammunition=("DA",),
        saving="ARM",
        saving_num=2,
    )
    target = FighterProfile("Target", arm=0, bts=0, ph=10, wounds=3)

    normal_hit = wound_distribution_for_hit(RollResult(10, True, False), weapon, target)
    critical_hit = wound_distribution_for_hit(RollResult(13, True, True), weapon, target)

    assert sum(normal_hit.values()) == pytest.approx(1.0)
    assert sum(critical_hit.values()) == pytest.approx(1.0)
    assert normal_hit[2] > 0
    assert critical_hit[3] > 0
    assert sum(wounds * probability for wounds, probability in critical_hit.items()) > sum(
        wounds * probability for wounds, probability in normal_hit.items()
    )


def test_wound_distribution_caps_overkill_at_target_wounds() -> None:
    t2_weapon = WeaponProfile(
        None,
        "T2 Rifle",
        damage=1,
        ammunition=("T2",),
        saving="ARM",
        saving_num=1,
    )
    one_wound_target = FighterProfile("Target", arm=0, bts=0, ph=10, wounds=1)
    two_wound_target = FighterProfile("Heavy Target", arm=0, bts=0, ph=10, wounds=2)

    one_wound_hit = wound_distribution_for_hit(
        RollResult(10, True, False),
        t2_weapon,
        one_wound_target,
        max_bucket=3,
    )
    two_wound_hit = wound_distribution_for_hit(
        RollResult(10, True, False),
        t2_weapon,
        two_wound_target,
        max_bucket=3,
    )

    assert max(one_wound_hit) == 1
    assert one_wound_hit[1] == pytest.approx(two_wound_hit[2])
    assert max(two_wound_hit) == 2


def test_multiple_hits_and_orders_do_not_score_past_target_wounds() -> None:
    weapon = WeaponProfile(None, "Test Rifle", damage=1, saving="ARM", saving_num=1)
    active_profile = FighterProfile("Shooter", arm=0, bts=0, ph=10, wounds=1)
    target = FighterProfile("Target", arm=0, bts=0, ph=10, wounds=1)
    hits = (
        RollResult(10, True, False),
        RollResult(9, True, False),
    )

    hit_distribution = wound_distribution_for_hits(hits, weapon, target, max_bucket=3)
    result = calculate_firefight(
        SideInput("active", active_profile, "attack", burst=1, success_value=20, weapon=weapon),
        SideInput("reactive", target, "none", burst=0, success_value=0, weapon=None),
        orders=3,
        max_bucket=3,
    )

    assert max(hit_distribution) == 1
    assert sum(
        probability
        for wounds, probability in result.reactive_wound_distribution.items()
        if wounds > target.wounds
    ) == pytest.approx(0.0)
    assert result.reactive_expected_wounds <= 1


def test_four_wound_targets_are_not_capped_at_three_wounds() -> None:
    weapon = WeaponProfile(None, "Test Rifle", damage=1, saving="ARM")
    shooter = FighterProfile("Shooter")
    target = FighterProfile("Four wound target", wounds=4)

    hit_distribution = wound_distribution_for_hits(
        tuple(RollResult(10, True, False) for _ in range(4)),
        weapon,
        target,
        max_bucket=3,
    )
    result = calculate_firefight(
        SideInput("active", shooter, "attack", burst=1, success_value=20, weapon=weapon),
        SideInput("reactive", target, "none"),
        orders=4,
        max_bucket=3,
    )

    assert max(hit_distribution) == 4
    assert max(result.active_wound_distribution) == 4
    assert result.active_chance_3_plus_wounds == pytest.approx(
        sum(probability for wounds, probability in result.active_wound_distribution.items() if wounds >= 3)
    )


def test_immunities_adjust_ammunition_continuous_and_critical_save_effects() -> None:
    weapon = WeaponProfile(
        None,
        "AP EXP Continuous Rifle",
        damage=7,
        ammunition=("AP", "EXP"),
        saving="ARM/2",
        saving_num=3,
        properties=("Continuous Damage",),
    )
    normal_hit = RollResult(10, True, False)
    critical_hit = RollResult(13, True, True)

    arm_immune_groups = save_groups_for_hit(
        normal_hit,
        weapon,
        FighterProfile("ARM immune", immunity_arm=True),
    )
    assert [(group.saving, group.count, group.wounds_per_failed_save, group.continuous) for group in arm_immune_groups] == [
        ("ARM", 1, 1, False)
    ]

    ap_immune_group = save_groups_for_hit(
        normal_hit,
        weapon,
        FighterProfile("AP immune", immunity_ap=True),
    )[0]
    assert ap_immune_group.saving == "ARM"
    assert ap_immune_group.count == 3
    assert ap_immune_group.continuous is True

    continuous_immune_group = save_groups_for_hit(
        normal_hit,
        weapon,
        FighterProfile("Continuous immune", immunity_continuous_damage=True),
    )[0]
    assert continuous_immune_group.saving == "ARM/2"
    assert continuous_immune_group.continuous is False

    assert len(save_groups_for_hit(critical_hit, weapon, FighterProfile("Normal"))) == 2
    assert len(
        save_groups_for_hit(
            critical_hit,
            weapon,
            FighterProfile("Critical immune", immunity_critical=True),
        )
    ) == 1

    bts_weapon = WeaponProfile(None, "Viral Rifle", damage=7, saving="BTS", saving_num=2)
    bts_group = save_groups_for_hit(
        normal_hit,
        bts_weapon,
        FighterProfile("BTS immune", immunity_bts=True),
    )[0]
    assert (bts_group.saving, bts_group.count) == ("BTS", 1)


def test_isolated_immunity_makes_em_hits_have_no_effect() -> None:
    em_weapon = WeaponProfile(
        None,
        "E/Mitter",
        damage=7,
        ammunition=("E/M",),
        saving="BTS/2",
        properties=("State: Isolated",),
    )
    normal_weapon = WeaponProfile(None, "Combi Rifle", damage=7)
    target = FighterProfile("Isolated immune", immunity_isolated=True)
    hit = RollResult(10, True, False)

    assert em_weapon.is_em is True
    assert WeaponProfile(None, "E/Marat", ammunition=("N",)).is_em is True
    assert save_groups_for_hit(hit, em_weapon, target) == []
    assert wound_distribution_for_hit(hit, em_weapon, target) == {0: 1.0}
    assert save_groups_for_hit(hit, normal_weapon, target)


def test_continous_damage_typo_still_counts_as_continuous_damage() -> None:
    weapon = WeaponProfile(
        None,
        "Typo Rifle",
        damage=7,
        properties=("Continous Damage",),
    )

    assert weapon.is_continuous_damage


def test_firefight_hash_key_uses_mechanics_not_display_names() -> None:
    weapon = WeaponProfile(None, "Test Rifle", burst=2, damage=7, saving="ARM")
    profile = FighterProfile("Trooper", arm=0, bts=0, ph=10)
    active = SideInput(
        "active",
        profile,
        "attack",
        burst=2,
        special_dice=1,
        success_value=23,
        weapon=weapon,
    )
    reactive = SideInput("reactive", profile, "attack", burst=1, success_value=12, weapon=weapon)
    renamed_active = SideInput(
        "renamed active",
        profile,
        "attack",
        burst=2,
        special_dice=1,
        success_value=23,
        weapon=weapon,
    )
    changed_target = SideInput(
        "reactive",
        profile,
        "attack",
        burst=1,
        success_value=13,
        weapon=weapon,
    )

    assert firefight_hash_key(active, reactive, max_bucket=3, orders=1) == firefight_hash_key(
        renamed_active,
        reactive,
        max_bucket=3,
        orders=1,
    )
    assert firefight_hash_key(active, reactive, max_bucket=3, orders=1) != firefight_hash_key(
        active,
        changed_target,
        max_bucket=3,
        orders=1,
    )


def test_firefight_hash_ignores_unused_weapon_on_dodge() -> None:
    profile = FighterProfile("Dodger", ph=12)
    first_weapon = WeaponProfile(None, "Rifle", burst=3, damage=13)
    second_weapon = WeaponProfile(None, "Heavy Machine Gun", burst=4, damage=15)
    first = SideInput("First", profile, "dodge", burst=1, success_value=12, weapon=first_weapon)
    second = SideInput("Second", profile, "dodge", burst=1, success_value=12, weapon=second_weapon)
    opponent = SideInput("Opponent", profile, "none")

    assert firefight_hash_key(first, opponent, max_bucket=3, orders=1) == firefight_hash_key(
        second,
        opponent,
        max_bucket=3,
        orders=1,
    )
    assert firefight_mechanics_key(first, opponent, max_bucket=3, orders=1) == firefight_mechanics_key(
        second,
        opponent,
        max_bucket=3,
        orders=1,
    )


def test_firefight_hash_ignores_defense_when_opponent_does_not_attack() -> None:
    first_profile = FighterProfile("Light", arm=0, bts=0, ph=10)
    second_profile = FighterProfile("Heavy", arm=8, bts=9, ph=10, wounds=4)
    weapon = WeaponProfile(None, "Rifle", burst=3, damage=13)
    first = SideInput("First", first_profile, "attack", burst=3, success_value=12, weapon=weapon)
    second = SideInput("Second", second_profile, "attack", burst=3, success_value=12, weapon=weapon)
    dodger_profile = FighterProfile("Dodger", ph=11)
    dodger = SideInput("Dodger", dodger_profile, "dodge", burst=1, success_value=11)

    assert firefight_hash_key(first, dodger, max_bucket=4, orders=1) == firefight_hash_key(
        second,
        dodger,
        max_bucket=4,
        orders=1,
    )


def test_calculate_firefight_reuses_hashed_result_for_same_mechanics_with_new_names() -> None:
    clear_firefight_hash_table()
    weapon = WeaponProfile(None, "Test Rifle", burst=2, damage=7, saving="ARM")
    profile = FighterProfile("Trooper", arm=0, bts=0, ph=10)
    active = SideInput("active", profile, "attack", burst=2, success_value=13, weapon=weapon)
    reactive = SideInput("reactive", profile, "attack", burst=1, success_value=11, weapon=weapon)

    first = calculate_firefight(active, reactive, max_roll_combinations=20**3)

    assert len(FIREFIGHT_RESULT_HASH_TABLE) == 1

    renamed_active = SideInput(
        "renamed active",
        profile,
        "attack",
        burst=2,
        success_value=13,
        weapon=weapon,
    )
    renamed_reactive = SideInput(
        "renamed reactive",
        profile,
        "attack",
        burst=1,
        success_value=11,
        weapon=weapon,
    )
    second = calculate_firefight(
        renamed_active,
        renamed_reactive,
        max_roll_combinations=1,
    )

    assert len(FIREFIGHT_RESULT_HASH_TABLE) == 1
    assert second.active_name == "renamed active"
    assert second.reactive_name == "renamed reactive"
    assert second.active_hit_probability == first.active_hit_probability
    assert second.reactive_expected_wounds == first.reactive_expected_wounds
    clear_firefight_hash_table()
