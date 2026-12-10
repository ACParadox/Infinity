# Profile Attribute Weight Heuristics

This document describes how `profile_attribute_weights` are generated and scored.

## Baseline Profiles

The fake active/reactive profiles keep their role, unit type, and weapon loadout, but their starting attributes are reset before feature testing:

- `BS 10`
- `CC 14`
- `ARM 0`
- `BTS 0`
- `VITA/STR 1`

Reactive profiles also include one skirmisher ARO profile with `Sniper Rifle`, `Camouflage`, `Mimetism [-3]`, and `Hidden Deployment`. This profile represents a hidden ARO piece revealing to shoot, while the original LI/MI/HI/WB reactive profiles remain plain baseline profiles.

The profile set also includes active and reactive LI `Grenades` profiles so PH-based thrown-weapon features can be measured through the same face-to-face and cover calculations as BS and CC attack features.

The feature being measured then replaces or modifies that baseline. For example, `BS 14` is evaluated as a BS 14 model, and `ARM 5` is evaluated as an ARM 5 model, rather than as a delta on top of an average HI or MI profile.

The default profile-attribute ladder evaluates:

- `BS 10` through `BS 15`
- `PH (grenade) 10` through `PH (grenade) 17`
- `WIP (Doc) 10` through `WIP (Doc) 17`
- `WIP (Eng) 10` through `WIP (Eng) 17`
- `CC 10` through `CC 25`
- `ARM 0` through `ARM 10`
- `VITA/STR 2 or NWI`, `VITA/STR 3 or 2 + NWI`, `VITA/STR 4 or 3 + NWI`, and `Dogged`
- BS Attack/support skills including `BS Attack +1SD` and `has_fireteam +1SD`

`PH (grenade)` only applies to weapons marked as `BS Weapon (PH)`, such as `Grenades`. `WIP (Doc)` and `WIP (Eng)` are provider-side recovery features, not generic WIP labels, so Doctor and Engineer value is not blended with unrelated WIP use.

`Dogged` is modeled as a configurable probability of gaining one effective wound, default `0.5`, so its combat-derived survival value lands halfway between a baseline one-wound profile and the two-wound/NWI durability row. NWI always adds one effective wound. Profiles with four or more effective wounds retain their full terminal wound count instead of being collapsed into the three-wound output bucket.

Close-combat feature weights are evaluated with the same relative scoring loop, but only against the close-combat fake profiles and `CC Weapon` exchanges. BS Attack-style features are scoped to non-CC weapons so ranged bonuses do not leak into close combat. The CC feature set includes Martial Arts Levels 1-5, Natural Born Warrior, known `CC Attack [...]` variants from unit profiles, and `Berserk [+X]` as a first-round target-number bonus. Berserk use is controlled by `combat_rules.berserk_first_attack_use_probability`, default `1.0`.

## Combat Orders

Profile attributes are evaluated over multiple orders so defensive attributes have room to show their survival value. The default order count is read from `profile_attribute_weight_config.json`.

## Partial Cover

Weapon simulations average covered and uncovered exchanges. The default `partial_cover_probability` is `0.8`, meaning Partial Cover applies 4/5 of the time. Partial Cover applies `-3` to the attack target number and `+3` to the target's saving value when it applies.

`Limited Cover` removes only the `-3` attack MOD. `No Cover` removes both Partial Cover benefits. `Nanoscreen` and `Sapper` force cover all the time. Hidden Deployment does not remove cover in active-turn simulations; in ARO it removes cover for the first attack with configured probability `1.0` by default. Camouflaged State alone does not remove cover. Impersonation removes cover for the first attack. Nanoscreen prevents Hidden Deployment from negating its cover. `Marksmanship` ignores only the negative BS MOD from Partial Cover or Nanoscreen; the target still keeps the saving bonus when cover applies.

The scored profile is out of cover with separate Active and ARO probabilities, both default `1/8`. Nanoscreen and Sapper suppress that uncovered branch. It can also begin the first exchange facing away and therefore Dodge on PH instead of attacking, default `1/20` Active and `1/8` ARO. Dodge `[PH=...]`, signed Dodge MODs, and Bangbomb MODs affect that roll. `360 Visor`, Camouflage, and Impersonation suppress the wrong-facing branch.

`Triangulated Fire` is treated as an active-turn BS Attack with no non-Burst roll MODs: no Range, Cover, Mimetism, positive weapon Attack MOD, or other target-number MODs. It never receives target-number bonuses and never suffers target-number penalties. Burst changes still apply normally. It is selected for a configurable fraction of valid uses, default `0.5`.

Profile-attribute fights use the same configurable skill-application rates as the six ranged profile-combat roles. Active defaults are MSV1 +3 at `1/2`; MSV2/3 +3 at `1/2` and +6 at `1/8`; Albedo -3/-6 at `1/6`; Surprise Attack -3 at `1/2`; Mimetism -3/-6 at `3/4`; Warhorse +3 at `1/12`; and no Sixth Sense or Combat Instinct attack bonus. ARO defaults are MSV1 +3 at `1/3`; MSV2/3 +3 at `1/3` and +6 at `1/10`; Albedo -3/-6 at `1/10`; Surprise Attack -3 and Mimetism -3/-6 at `1/2`; and Sixth Sense +6, Warhorse +3, and Combat Instinct +3 at `1/16`.

The same rules also average configurable counter-matchups for Mimetism versus MSV, BS Attack -3 versus Warhorse, Surprise Attack -3 versus Combat Instinct/MSV3, and MSV/Marksmanship versus Albedo -3/-6. Actual target traits replace the corresponding probability branch.

E/M weapons and ammunition also average a zero-effect matchup against Warhorse or `Immunity [Isolated]`, defaulting to `1/12` in Active and `1/10` in ARO. The attack can still cancel an opposing Face-to-Face roll, but contributes no wound or state effect in the immune branch.

Because `Triangulated Fire` is a Long Skill, its score contribution is heavily discounted by `feature_score_multipliers.triangulated_fire` in `profile_attribute_weight_config.json`. The default multiplier is `0.25`; raw probabilities and deltas stay unchanged, while the component weights and final `score_weight` are quartered.

`Holoprojector` and `Holoecho` are modeled as a first-incoming-attack projection check. When the tested profile is attacked, the enemy targets a projection with the configured probability, default `1/6`, for the first attack only; later orders proceed normally. This mostly contributes through survival and reduced opponent wounds, while still flowing through the same fight-win, kill, wound/order, and survival component calculations.

## Metrics

Each feature is compared against its baseline profile in the same target and range-weighted face-to-face scenarios. The output records these component weights:

- `fight_win_weight`: change in the chance that the tested profile ends the exchange ahead on wounds.
- `kill_weight`: change in the chance that the tested profile deals enough wounds to remove the opposing profile.
- `low_order_wounds_weight`: change in expected wounds dealt per order.
- `survival_weight`: change in expected remaining wound capacity after incoming wounds are applied across the multi-order exchange.

The survival capacity metric is:

```text
survival_capacity =
  max(subject_vita_or_str - expected_incoming_wounds, 0)
  / subject_vita_or_str
```

The survival weight is the modified survival capacity minus baseline survival capacity, scaled by `100`.

## Reconstitution And Guts

Recovery and Guts features are heuristic additions to the same component columns used by combat simulations.

Target-side reconstitution features are:

- `Cube`
- `Remote Presence`
- `Regeneration`
- `Technorganic`

These use the configured recovery attempt probabilities, command-token availability assumptions, target value, PH/WIP success rates, and failure penalties from `profile_attribute_weight_config.json`.

Provider-side support features are:

- `Doctor`
- `Doctor (2W)`
- `Doctor (ReRoll WIP=13)`
- `Paramedic / MediKit`
- `Engineer`
- `GizmoKit`
- `WIP (Doc) N`
- `WIP (Eng) N`

Doctor and Engineer provider value is scored separately from target-side value such as `Cube`, `Remote Presence`, `Technorganic`, or `Regeneration`. Engineer also includes state-clear value in addition to STR repair value.

Guts features are:

- `Courage`
- `Religious Troop`

The Guts heuristic assumes the unit is already in cover. It compares the role value of holding LoF against the value of ducking, going Prone, or leaving LoF. `Courage` is optional and therefore neutral or positive. `Religious Troop` can be negative for line troops or fragile specialists that usually prefer to duck, and positive for ARO or heavy pieces that prefer to hold.

## Main Score

The main score is `score_weight`. It is a weighted sum of the component weights:

```text
score_weight =
  fight_win_weight * fight_win
  + kill_weight * kill
  + low_order_wounds_weight * low_order_wounds
  + survival_weight * survival
```

The component multipliers and optional per-feature score multipliers are read from `profile_attribute_weight_config.json`.

## Normalization

Summary rows are normalized per role (`all`, `active`, `reactive`) from `0` to the configured `normalization_max`, currently `10`.

Only positive values participate in the role maximum. Negative or zero values normalize to `0`.

## Immunities

Immunity features are heuristic defensive features rather than direct weapon stat changes. They use the same profile role/type context and feed into `fight_win_weight` and `survival_weight`, then flow into `score_weight` through the configured component weights.
