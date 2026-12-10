Relevant Rules Quoted

The uploaded N5 rules define Rolls as d20 rolls against a Success Value: “Any result that is equal to or lower than the Success Value means that the Skill was successful,” and total MODs are capped at ±12. Criticals occur “when the result on the die matches the Success Value,” SV below 1 fails automatically, and SV above 20 adds extra Critical results such as 20 plus 1–3 for SV 23.

For Burst and weapon profile data, the rules say Burst is the number of dice rolled, PS is weapon lethality, ammunition defines effects, Save Attribute defines ARM/BTS/PH/etc., and Save Rolls is the number of rolls per hit. In ARO, Burst is normally 1 unless modified. Special Dice are not Burst: “+1 SD” means roll one extra die, then discard one die; it applies in Active and Reactive turns, but not to Direct Templates or other no-roll effects.

For Face to Face Rolls, both actions must affect each other directly; failures are discarded, successes are compared, higher successful rolls cancel lower enemy successes, ties cancel, Criticals beat non-critical results, and if both players roll Criticals then both fail. Dodge/Reset success only protects the Dodging/Resetting Trooper, not other targets of a multi-target attack.

For Saving Rolls, the SR Success Value is: ARM or BTS + PS + Partial Cover + other MODs. A failed Saving Roll is a result higher than the Saving Roll SV. Normal ammo causes one save and one Wound per failed save; DA causes two saves; EXP causes three; T2 causes one save for 2 Wounds, with a special Critical extra save that inflicts only 1 Wound. Plasma uses Normal Ammunition but forces ARM + BTS rolls. Immunity (Critical) removes the additional Saving Roll caused by Critical hits.

Direct Template Weapons do not roll to hit. Dodging a Direct Template is a Normal PH or PH-3 roll; if the affected Trooper attacks the template user, that attack is also a Normal Roll, not Face to Face. Continuous Damage means that after failing a save, the target takes a Wound and keeps making saves until it passes or enters Dead State; the Critical extra save does not itself apply Continuous Damage.

Simplified Explanation

An Infinity-the-Calculator-style engine should be an exact enumerator, not a Monte Carlo simulator. For ordinary B3 vs B1, enumerate all 20^(3+1) = 160,000 possible attack dice combinations, classify every die as fail/success/critical, resolve the Face to Face, then apply save probabilities to uncancelled hits.

The engine has three layers:

Attack roll layer: decide which dice become uncancelled hits or Critical hits.
Saving roll layer: convert each hit into a probability distribution of 0, 1, 2, 3+ Wounds or States.
Aggregation layer: sum probabilities into UI outputs: active win/hit chance, reactive win/hit chance, expected wounds/order, chance of 1+ wounds, 2+ wounds, 3+ wounds, and chance no player causes wounds.
Step-by-Step Resolution / Interaction
Data Model
SideInput:
    name: "active" | "reactive"
    action_type: "attack" | "dodge" | "none"
    burst: integer              # actual kept Burst, normally B for active, 1 for ARO
    special_dice: integer       # +SD count, usually 0 or 1
    success_value: integer      # final SV after range/cover/mimetism/etc.
    direct_template: boolean    # true = no attack roll
    weapon_ps: integer | null
    ammo: set                   # {"N"}, {"DA"}, {"EXP"}, {"T2"}, {"PLASMA"}, etc.
    save_attr: "ARM" | "BTS" | "ARM/2" | "BTS/2" | "ARM+BTS" | "PH-6" | ...
    continuous_damage: boolean
    target_has_immunity_critical: boolean
    target_arm: integer
    target_bts: integer
    target_ph: integer
    target_cover_save_mod: integer  # usually 0 or +3
    other_save_mod: integer

For the calculator UI in your screenshot, the core inputs are basically:

active:
    burst = 3
    special_dice = 0
    success_value = 13
    weapon_ps = 7
    target_arm_or_bts = 0
    ammo = {"N"}

reactive:
    burst = 1
    special_dice = 0
    success_value = 13
    weapon_ps = 7
    target_arm_or_bts = 0
    ammo = {"N"}
Roll Classification
function classify_d20(die, sv):
    if sv < 1:
        return {success:false, critical:false, value:die}

    if sv <= 20:
        success = die <= sv
        critical = success and die == sv
        return {success, critical, value:die}

    # SV above 20: every d20 result succeeds.
    # Criticals are 20 plus the excess range 1..(SV-20).
    excess = min(sv - 20, 20)
    success = true
    critical = (die == 20) or (die <= excess)
    return {success, critical, value:die}

For Saving Rolls, Critical status usually does not matter. A save passes on die <= save_sv; it fails on die > save_sv.

function pass_probability(save_sv):
    if save_sv < 1:
        return 0.0
    if save_sv >= 20:
        return 1.0
    return save_sv / 20.0

function fail_probability(save_sv):
    return 1.0 - pass_probability(save_sv)
Face to Face Cancellation

This is the most important part.

function resolve_face_to_face(active_rolls, reactive_rolls):
    A = [r for r in active_rolls if r.success]
    R = [r for r in reactive_rolls if r.success]

    A_has_crit = any(r.critical for r in A)
    R_has_crit = any(r.critical for r in R)

    # Both players rolled at least one Critical: full tie, no effects.
    if A_has_crit and R_has_crit:
        return {active_hits:[], reactive_hits:[]}

    active_hits = surviving_hits(A, R)
    reactive_hits = surviving_hits(R, A)

    return {active_hits, reactive_hits}


function surviving_hits(my_successes, enemy_successes):
    enemy_has_crit = any(e.critical for e in enemy_successes)
    survivors = []

    for my_die in my_successes:
        if my_die.critical:
            if not enemy_has_crit:
                survivors.append(my_die)
            continue

        # Non-critical success is cancelled by any enemy Critical.
        if enemy_has_crit:
            continue

        # Ties cancel, and higher enemy successes cancel lower successes.
        cancelled = any(
            (not e.critical) and e.success and e.value >= my_die.value
            for e in enemy_successes
        )

        if not cancelled:
            survivors.append(my_die)

    return survivors
Normal Rolls

Use Normal Rolls when only one side’s action affects the other, or when a Direct Template is involved.

function resolve_normal_attack(side_rolls):
    return [r for r in side_rolls if r.success]

A Dodge that is not Face to Face, such as Dodging a Direct Template, is just:

function dodge_avoids_template(dodge_die, dodge_sv):
    result = classify_d20(dodge_die, dodge_sv)
    return result.success
Direct Template Handling
function resolve_direct_template(attacker, defender):
    # Attacker rolls no attack dice.
    # Defender may Dodge with Normal PH/PH-3.
    if defender.action_type == "dodge":
        if defender_dodge_success:
            return {template_hits_defender:false}
        else:
            return {template_hits_defender:true}

    # If defender attacks the template user, defender attack is Normal,
    # and template still affects defender.
    if defender.action_type == "attack":
        defender_hits_attacker = resolve_normal_attack(defender.rolls)
        return {
            template_hits_defender:true,
            defender_hits_attacker:defender_hits_attacker
        }

    return {template_hits_defender:true}
Special Dice (+SD)

Implement Special Dice by brute force. Roll burst + special_dice, then choose which dice to keep. In a Face to Face Roll, selection happens after both players roll; Active selects/discards first if both must discard.

function possible_kept_sets(raw_dice, kept_count):
    return all_combinations(raw_dice, kept_count)

function choose_best_kept_set(side, raw_dice, opponent_info, objective):
    best = null
    best_score = -infinity

    for kept in possible_kept_sets(raw_dice, side.burst):
        score = evaluate_expected_utility(kept, opponent_info, objective)
        if score > best_score:
            best = kept
            best_score = score

    return best

For a neutral calculator, define utility as:

utility = expected_wounds_caused - expected_wounds_received

For exact UI reproduction, keep the utility policy deterministic and document tie-breakers, such as:

tie_breakers:
    1. maximize own probability of causing 1+ wound
    2. minimize enemy probability of causing 1+ wound
    3. maximize expected wounds caused
    4. keep highest successful die
    5. keep Criticals
Saving Roll Engine
function save_success_value(target, weapon, save_attr):
    if save_attr == "ARM":
        stat = target.arm
    if save_attr == "BTS":
        stat = target.bts
    if save_attr == "ARM/2":
        stat = ceil(target.arm / 2)
        if target.arm > 0:
            stat = max(stat, 1)
    if save_attr == "BTS/2":
        stat = ceil(target.bts / 2)
        if target.bts > 0:
            stat = max(stat, 1)
    if save_attr == "ARM=0":
        stat = 0
    if save_attr == "BTS=0":
        stat = 0

    return stat + weapon.ps + target.cover_save_mod + target.other_save_mod
Ammo → Save Groups

Represent each hit as one or more save groups.

SaveGroup:
    attr: "ARM" | "BTS" | "PH"
    modifier: integer
    count: integer
    wounds_per_failed_save: integer
    causes_state: optional
    continuous: boolean
function save_groups_for_hit(hit, weapon, target):
    groups = []

    if weapon.ammo contains "PLASMA" or weapon.save_attr == "ARM+BTS":
        groups.append(SaveGroup("ARM", 0, 1, 1, continuous=weapon.continuous_damage))
        groups.append(SaveGroup("BTS", 0, 1, 1, continuous=weapon.continuous_damage))

    else if weapon.ammo contains "EXP":
        groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 3, 1, continuous=weapon.continuous_damage))

    else if weapon.ammo contains "DA":
        groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 2, 1, continuous=weapon.continuous_damage))

    else if weapon.ammo contains "T2":
        groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 1, 2, continuous=weapon.continuous_damage))

    else:
        # N, AP, Shock, Stun damage shell, etc.
        groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 1, 1, continuous=weapon.continuous_damage))

    # Critical adds one extra save unless Immunity (Critical).
    if hit.critical and not target.immunity_critical:
        if weapon.ammo contains "T2":
            groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 1, 1, continuous=false))
        else:
            groups.append(SaveGroup(base_attr(weapon), ap_mod(weapon), 1, 1, continuous=false))

    return groups
Wound Distribution From Saves

Use a distribution instead of only an expected value.

function convolve_dist(a, b, max_bucket):
    out = empty_distribution()
    for wounds_a, prob_a in a:
        for wounds_b, prob_b in b:
            total = wounds_a + wounds_b
            if total >= max_bucket:
                total = max_bucket   # max_bucket means "max_bucket or more"
            out[total] += prob_a * prob_b
    return out

Normal finite save group:

function distribution_for_save_group(group, target, weapon, max_bucket):
    save_sv = save_success_value(target, weapon, group.attr)
    q = fail_probability(save_sv)
    p = 1 - q

    dist = {0:1.0}

    repeat group.count times:
        one_save = {
            0: p,
            group.wounds_per_failed_save: q
        }
        dist = convolve_dist(dist, one_save, max_bucket)

    return dist

Continuous Damage save:

function continuous_one_save_distribution(save_sv, max_bucket):
    q = fail_probability(save_sv)
    p = 1 - q

    # 0 wounds if first save passes.
    dist = {0: p}

    # exactly k wounds means fail k times, then pass.
    for k in 1 to max_bucket - 1:
        dist[k] = (q ^ k) * p

    # max_bucket means max_bucket or more.
    dist[max_bucket] = q ^ max_bucket

    return dist

Whole hit distribution:

function wound_distribution_for_hit(hit, weapon, target, max_bucket=3):
    groups = save_groups_for_hit(hit, weapon, target)
    dist = {0:1.0}

    for group in groups:
        if group.continuous:
            group_dist = continuous_one_save_distribution(
                save_success_value(target, weapon, group.attr),
                max_bucket
            )
        else:
            group_dist = distribution_for_save_group(group, target, weapon, max_bucket)

        dist = convolve_dist(dist, group_dist, max_bucket)

    return dist

Whole side’s hits:

function wound_distribution_for_hits(hits, weapon, target, max_bucket=3):
    dist = {0:1.0}

    for hit in hits:
        hit_dist = wound_distribution_for_hit(hit, weapon, target, max_bucket)
        dist = convolve_dist(dist, hit_dist, max_bucket)

    return dist
Main Exact Enumeration
function calculate_firefight(active, reactive, max_bucket=3):
    totals = {
        active_wound_dist: zero_dist(max_bucket),
        reactive_wound_dist: zero_dist(max_bucket),
        joint_dist: {},
        active_expected_wounds: 0,
        reactive_expected_wounds: 0,
        active_hit_ftf_probability: 0,
        reactive_hit_ftf_probability: 0,
        neither_causes_wounds_probability: 0
    }

    active_raw_count = active.burst + active.special_dice
    reactive_raw_count = reactive.burst + reactive.special_dice

    for active_raw in all_d20_tuples(active_raw_count):
        for reactive_raw in all_d20_tuples(reactive_raw_count):
            combo_prob = 1 / (20 ^ (active_raw_count + reactive_raw_count))

            active_kept, reactive_kept = apply_special_dice_policy(
                active, active_raw,
                reactive, reactive_raw
            )

            active_rolls = [classify_d20(d, active.success_value) for d in active_kept]
            reactive_rolls = [classify_d20(d, reactive.success_value) for d in reactive_kept]

            if active.direct_template or reactive.direct_template:
                result = resolve_template_case(active, reactive, active_rolls, reactive_rolls)

            else if active.action_type == "dodge" or reactive.action_type == "dodge":
                result = resolve_dodge_case(active, reactive, active_rolls, reactive_rolls)

            else:
                result = resolve_face_to_face(active_rolls, reactive_rolls)

            active_hits = result.active_hits       # hits active causes to reactive
            reactive_hits = result.reactive_hits   # hits reactive causes to active

            active_wounds_dist = wound_distribution_for_hits(
                active_hits, active.weapon, reactive.target_profile, max_bucket
            )

            reactive_wounds_dist = wound_distribution_for_hits(
                reactive_hits, reactive.weapon, active.target_profile, max_bucket
            )

            accumulate(totals, active_wounds_dist, reactive_wounds_dist, combo_prob)

    return format_calculator_output(totals)
Output Formatting
function format_calculator_output(totals):
    return {
        active_expected_wounds:
            sum(k * P[k] for k in wound_buckets_active, using max_bucket as capped bucket),

        reactive_expected_wounds:
            sum(k * P[k] for k in wound_buckets_reactive, using max_bucket as capped bucket),

        active_chance_1_or_more_wounds:
            1 - active_wound_dist[0],

        active_chance_2_or_more_wounds:
            sum(active_wound_dist[k] for k >= 2),

        active_chance_3_or_more_wounds:
            active_wound_dist[3],

        reactive_chance_1_or_more_wounds:
            1 - reactive_wound_dist[0],

        neither_player_causes_wounds:
            joint_probability(active_wounds == 0 and reactive_wounds == 0)
    }
Tactical Notes and Examples

Use the screenshot as a regression test: B3 SV13 PS7 Normal versus B1 SV13 PS7 Normal with ARM0 should enumerate 160,000 attack-roll combinations before saves. The displayed face-to-face numbers around Active 71.4% and Reactive 22.3% are the kind of pre-save hit-result output your engine should be able to reproduce.

The highest-risk coding mistakes are: treating 20 as auto-fail, forgetting Criticals add saves instead of auto-wounding, applying AP to cover, making Direct Templates Face to Face, treating Special Dice as Burst, and letting a successful Dodge cancel attacks against other models. The uploaded rules/prompt also emphasize that this should be N5-only.