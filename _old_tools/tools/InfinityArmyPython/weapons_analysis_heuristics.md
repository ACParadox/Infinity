# Weapons Analysis Heuristics

Weapon analysis has two related jobs:

1. Score weapon profiles from metadata against representative unit targets.
2. Score real unit options by simulating their weapons at fixed range bands and writing a standalone unit-band score table.

The assumptions live in `scoring_weights.json`. The main `infinity_army_tools_config.json` points to it with `scoring_weights_path`. Inline weight sections in the main config still override the JSON file, so temporary tuning can happen without editing the shared file.

## Weapon Categories

Weapons are matched against ordered categories before scoring. The default categories are:

- `super_premium`: HRMC, Portable Autocannon, MULTI HMG-style weapons.
- `anti_armor_active`: AP HMG, AP Spitfire, MULTI Red Fury, Portable Autocannon, and similar armor-cracking active guns.
- `long-range`: active-turn long-range weapons such as HMGs and Thunderbolts.
- `premium-mid-range`: Spitfires, Red Furies, Mk12s, Plasma Rifles, and similar high-quality mid-range weapons.
- `premium-aro`: premium long-range ARO weapons such as MULTI Sniper Rifles, Plasma Sniper Rifles, and Missile Launchers.
- `long-range-aro`: Heavy Rocket Launchers, Feuerbachs, Panzerfausts, and similar non-premium ARO weapons.
- `sniper`: sniper-rifle variants on skirmisher-style platforms.
- `good`: Marksman Rifle, Breaker/K1/T2/Viral rifle families, and similar above-line weapons.
- `pistols`: pistol and heavy-pistol variants.
- `close_range`: shotguns, SMGs, grenades, jammers, tactical bows, and similar close-range weapons.
- `direct_template_trade`: direct templates such as Chain Rifles, Chain-colts, Nanopulsers, Pulzars, and Flamethrowers.
- `close-combat`: CC weapon variants scored at range 0.
- `hacking_program`: Carbonite, Oblivion, Spotlight, Total Control, Trinity, and similar attack-capable hacking programs.
- `ok`: basic rifles, carbines, and similar line weapons.

Each category can define a representative shooter stat block. This avoids rating a weapon as though every weapon belongs on the same body. For example, a super-premium gun is scored with a TAG-like BS/body, while a template trade weapon is scored with a cheaper close-range body.

Categories can also define target-weight multipliers. A multiplier can be general, active-turn only, or ARO-only, and is matched against target labels, unit names, option names, troop types such as `TAG` or `HI`, and broad target tags such as `hackable`, `hacker`, `structure`, `multi_wound`, or `heavy armor`. This lets an anti-armor weapon category weight ORC/TAG-style targets more heavily without changing the global target pool for normal weapons.

Output rows include the primary category and all matching categories. The first matching configured category is primary.

## All-Weapon Scores

`score-all-weapons` compares every usable metadata weapon profile against representative real opponents. Deployable demolition entries such as D-Charges are excluded from this weapon-rating surface. Each target has a configurable base `weight` that represents how often it should be the thing being shot. Weapon categories can multiply that base weight for specific target types.

The command computes detailed per-target simulations once. If metadata has multiple modes for the same base weapon, every mode is run against every target. For each weapon-target pair, the scorer keeps the mode with the best combined active/ARO raw result, and those selected rows are the only ones used by the summary table.

From the same pass it writes:

- `all_weapons_scores.parquet`
- optionally `raw_simulations/all_weapon_analysis.parquet`

By default, all-weapon scoring uses the primary weapon category's stat block as the shooter. `all_weapon_scores.main_spec` is not supported; checked-in configuration should keep an `ok` category with a stat block so unmatched weapons still use the configured representative line profile.

All-weapon scoring strips unit/profile skills, equipment-derived traits, Fireteam access, and Fireteam Special Dice from the main profile, category stat-block shooter, and targets. Weapon traits such as Suppressive Fire, Intuitive Attack, Speculative Attack, Targetless, Silent, disposable status, ammo, and state properties still count because they are part of the weapon being rated.

For each weapon, the scorer evaluates all range contexts and a best-range context. The best-range context uses the highest range-band modifier available at or before 32 inches, choosing the farthest distance with that modifier. A longer band can only contribute at 32 inches if that band actually covers 32 inches. Overall active and ARO scores skip an 8-inch range context when that context has a negative MOD, so a bad close-range band does not drag down weapons that are normally used at longer ranges. It simulates both active-turn and ARO use:

- Active: the category/stat-block shooter attacks with the tested weapon, target reacts with its default weapon.
- ARO: target is active with its default weapon, the category/stat-block shooter reacts with the tested weapon.

The simulation includes target cover, Mimetism/MSV/Albedo visual mods, Marksmanship/no-cover interactions, and Total Reaction/Neurocinetics Burst behavior. Profile-aware runs also apply global BS Attack opponent, ammunition, Burst, Special Dice, and Saving Roll modifiers on top of weapon-specific modifiers. Fireteam Special Dice stack with a profile's own `BS Attack [+1SD]`. NWI adds one effective wound, Dogged adds a configurable probabilistic wound, and immunity variants adjust the affected saves/ammunition. All-weapon scoring strips Fireteam special dice so the table rates weapons rather than Fireteam packages.

Hidden Deployment does not remove cover for active-turn attacks. For ARO attacks it removes cover on the opening exchange with the probability configured by `combat_rules.hidden_deployment_aro_cover_removal_probability`, default `1.0`; Camouflaged State alone does not. Nanoscreen prevents that cover removal. Triangulated Fire is an active-turn Long Skill and is chosen for a configurable share of otherwise valid uses, default `0.5`; when chosen, all positive and negative target-number MODs are removed while Burst modifiers remain. Berserk's first-exchange target-number bonus is separately configurable and defaults to always applying.

The scored profile has a configurable chance to be out of cover, default `1/8` in both Active and ARO. Nanoscreen and Sapper force cover instead. It also has a configurable first-exchange wrong-facing chance, default `1/20` Active and `1/8` ARO; that branch uses PH Dodge with Dodge and Bangbomb MODs. `360 Visor`, Camouflage, and Impersonation prevent the wrong-facing branch.

The six ranged roles apply configurable feature frequencies in addition to opponent counters. Active defaults are MSV1 +3 at `1/2`; MSV2/3 +3 at `1/2` and +6 at `1/8`; Albedo -3/-6 at `1/6`; Surprise Attack -3 at `1/2`; Mimetism -3/-6 at `3/4`; and Warhorse +3 at `1/12`. Active Sixth Sense and Combat Instinct add no attack bonus. ARO defaults are MSV1 +3 at `1/3`; MSV2/3 +3 at `1/3` and +6 at `1/10`; Albedo -3/-6 at `1/10`; Surprise Attack -3 and Mimetism -3/-6 at `1/2`; and Sixth Sense +6, Warhorse +3, and Combat Instinct +3 at `1/16`.

The six long/medium/short Active and ARO profile-combat roles also average likely feature counters through `combat_rules`. Active defaults are: Mimetism -6 meets MSV1 at `1/6` and MSV2/3 at `1/10`; Mimetism -3 meets any MSV at `1/6`; BS Attack -3 is negated by Warhorse at `1/10`; Surprise Attack -3 is negated by Combat Instinct/MSV3 at `1/10`; and an MSV/Marksmanship attacker meets Albedo -6 and -3 at `1/12` each. ARO defaults are respectively `1/4`, `1/6`, `1/4`, `1/8`, `1/8`, `1/8`, and `1/10`. The MSV alternatives for Mimetism -6 are mutually exclusive, as are the Albedo alternatives. Actual opposing traits take precedence over the probabilistic matchup. Profile-attribute simulations use the same rules; generic all-weapon and unit-band tables do not add these role-specific matchup branches.

All fight simulations apply a separate E/M effectiveness branch. An E/M weapon or E/M ammunition encounters Warhorse or `Immunity [Isolated]` at the configured Active probability `1/12` or ARO probability `1/10`. In that branch the E/M attack still rolls and can cancel opposing Face-to-Face successes, but it causes no wounds or state/weapon-trait utility. A target that actually has Warhorse or `Immunity [Isolated]` is always immune instead of using the probabilistic branch.

All-weapon summary rows are one row per `weapon_name`. They average target metrics and raw scores with the effective target weights. The final score columns are placed immediately after `weapon_name`: active short range, active medium range, active long range, active best range, active overall, then ARO short range, ARO medium range, ARO long range, ARO best range, and ARO overall. Short range uses 8 inches and direct-template weapons, medium range uses the better of 16 or 24 inches, and long range uses 32 inches. Detailed rows include the selected mode/debug context, including fields such as `weapon_mode`, `weapon_display_name`, `target_weight`, `target_weight_active`, `target_weight_aro`, `orders`, and `max_bucket`. Summary rows omit raw mode/debug columns, including `weapon_mode`, weapon-category JSON helper columns, reset/comms flags, disposable and trait bonus columns, `main_unit`, `main_profile_source`, `main_traits_json`, `main_can_fireteam`, `target_fireteam_rate`, `target_structure_rate`, `special_dice_assumed`, `special_dice_fallback_used`, and `weapon_display_name`; they include `target_weights_json`, `active_target_weight_total`, and `aro_target_weight_total`. Summary `target_average_arm`, `target_average_bts`, and `target_average_wounds` values are rounded to whole numbers for easier scanning.

Hacking programs are scored as weapon-like profiles, but they use hacking mechanics:

- Program profiles come from the metadata `hack` table, with fallback defaults for older fixtures.
- Unit options gain programs from their Hacking Device, Hacking Device Plus, Killer Hacking Device, EVO Hacking Device, or explicit program upgrade text.
- Programs roll on WIP instead of BS, ignore cover and visual MODs, and do not receive Fireteam special dice.
- Saving Rolls use BTS or BTS/2 according to the program ammunition; state and non-lethal utility still feeds the normal weapon-score formula.
- Active hacking is opposed by Reset by default. If the target has a Killer Hacking Device and the attacker is a hacker, the target answers with Trinity.
- Program target classes are enforced before scoring: Trinity only targets hackers, Total Control targets TAGs, Carbonite/Oblivion target hackable classes or hackers, and Spotlight can target the configured pool broadly.

## Unit Weapon Band Scores

`score-unit-weapon-bands` scores every weapon and available hacking program on every unit option at fixed range bands:

- 8, 16, 24, 32, 40, 48, and 96 inches

Each unit/weapon/band candidate is simulated against the configured opponent pool. Candidate metrics are averaged with the active-turn target weights because this table represents the unit choosing what to attack with that weapon at that band. The best candidate per band becomes:

- `weapon_band_score_<range>`
- `weapon_band_best_weapon_<range>`
- per-band win/lose/wounds/failure stats

The exported unit-band table does not include per-band `weapon_band_stats_*_json` debug payloads.

All-weapon and unit-band scoring share the `all_weapon_scores` run configuration. When its `use_category_stat_blocks` setting is enabled, the unit-band output row still belongs to the real unit option, but the roll mechanics use the primary category's configured shooter stat block.

Hacking programs use a `0` range MOD at every fixed band. The band columns remain in `unit_weapons_band_score_all.parquet` as a standalone weapon-analysis output; they are not attached to `unit_profiles`.

## Weapon Score Formula

Raw weapon scores are weighted combinations of:

- wounds per order
- chance to cause at least one wound
- face-to-face win probability
- opponent wounds per order, as a penalty
- face-to-face loss probability, as a penalty
- state and non-lethal utility
- direct or impact template utility
- weapon traits such as Suppressive Fire, Intuitive Attack, Speculative Attack, Targetless, and Silent
- disposable and non-reloadable penalties
- range-band weighting

Raw scores are min-max scaled to 0-10 within their output scope. This keeps scores comparable inside a generated table without assuming a universal absolute value across every analysis mode.

## Configurable Inputs

`scoring_weights.json` is the shared place for assumptions that are likely to be tuned:

- weapon categories and category shooter stat blocks
- real opponent profiles and base target weights used by all-weapon and unit-band scoring
- category-specific target-weight multipliers for weapon types such as anti-armor active weapons
- whether shared all-weapon and unit-band scoring uses category stat blocks
- whether `score-all-weapons` writes the raw all-weapon analysis sidecar
- orders, max wound bucket, and exact-combination budget
- range bands and template notes
- per-role simulation combat blends under `simulation_scores.role_weights`
- shared combat probabilities under `combat_rules`
- `weapon_scoring_weights`

The `weapon_scoring_weights` map is where all-weapon bonuses and penalties such as state utility, non-lethal utility, template value, built-in weapon traits, dynamic `trait:` or `ammo:` adjustments, and disposable/non-reloadable penalties are tuned. The shared disposable defaults intentionally penalize `Disposable (1)` most heavily, then `Disposable (2)`, then `Disposable (3)`.

The app config also supports inline overrides for:

- `weapon_scoring_weights`

Unknown weight keys fail validation, except dynamic `trait:` and `ammo:` weapon scoring keys.

Long/medium/short Active and ARO, Direct Template, Close Combattant, and Armor Killer each own their
`wounds_per_order`, `wound_probability`, Face-to-Face, and opponent-wound blend under
`simulation_scores.role_weights`. Hacking, specialist/support, profile-attribute, and Fireteam scoring
keep their simulator-specific weights in their dedicated JSON files.
