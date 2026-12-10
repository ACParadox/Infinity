# Infinity Army Tools Python

Focused Python extractor for Corvus Belli Infinity Army N5 data.

The tool keeps two layers:

1. Raw JSON cache in `resources/`, matching the existing project layout.
2. A single `unit_profiles.parquet` file plus `unit_profiles.xlsx` in the configured output folder for analysis.

## Install

```powershell
python -m pip install -e .[dev]
```

## Commands

Default API and raw JSON output settings live in `infinity_army_tools_config.json`:

```json
{
  "api_base_url": "https://api.corvusbelli.com",
  "json_output_dir": "resources",
  "parquet_output_dir": "data/parquet",
  "scoring_weights_path": "scoring_weights.json",
  "weapon_scoring_weights": {
    "state": 0.35,
    "state_cap": 1.0,
    "non_lethal": 0.15,
    "direct_template": 0.35,
    "impact_template": 0.15,
    "suppressive_fire_trait": 0.2,
    "intuitive_attack": 0.2,
    "speculative_attack": 0.25,
    "targetless": 0.15,
    "silent": 0.2,
    "disposable_1": -0.8,
    "disposable_2": -0.55,
    "disposable_3": -0.35,
    "non_reloadable": -0.35
  },
  "fireteam_score_weights_path": "fireteam_score_weights.json"
}
```

`json_output_dir` and `parquet_output_dir` may be relative to the config file or absolute. Pass
`--config path/to/config.json` to use another config file, or pass `--output-dir` / `--input-dir` /
`--raw-dir` / `--parquet-dir` to override configured folders for a single command. Omit optional
`weapon_scoring_weights`, `fireteam_score_weights`, or `fireteam_category_caps` keys you do not
want to customize; defaults fill the rest.
Weapon scoring also accepts optional `trait:<property name>` and `ammo:<ammunition name>` entries,
for example `trait:suppressive fire` or `ammo:da`, to add custom score adjustments for specific
weapon properties or ammo labels.
All-weapon and unit-band result/range blends live in their respective `scoring_weights.json`
run sections. Simulation combat blends live per role under `simulation_scores.role_weights`;
the hacking, specialist, profile-attribute, and Fireteam simulators keep their weights in
their dedicated JSON files.

Download raw N5 metadata and unit JSON:

```powershell
python -m infinity_army_tools_python update --output-dir resources
```

Build the single Parquet and Excel files from the raw cache:

```powershell
python -m infinity_army_tools_python build-parquet --input-dir resources --output-dir data/parquet
```

Run both steps:

```powershell
python -m infinity_army_tools_python refresh --raw-dir resources --parquet-dir data/parquet
```

Score all usable metadata weapons against the configured target pool and write the 1-10 score parquet plus the raw simulation sidecar:

```powershell
python -m infinity_army_tools_python score-all-weapons --raw-dir resources --parquet-dir data/parquet
```

Score every unit profile/option's usable weapons at 8, 16, 24, 32, 40, 48, and 96 inches and write per-band unit scores:

```powershell
python -m infinity_army_tools_python score-unit-weapon-bands --raw-dir resources --parquet-dir data/parquet
```

Score every unique unit profile/option into practical combat roles and write one row per role:

```powershell
python -m infinity_army_tools_python score-simulation-scores --raw-dir resources --parquet-dir data/parquet
```

Score smoke/eclipse order-cost weights for common smoke weapons and write the workbook:

```powershell
python -m infinity_army_tools_python score-smoke-eclipse-order-weights --raw-dir resources
```

Batch weapon scoring uses a low exact-roll combination budget by default so large
full-army runs finish quickly; pass `--exact-combination-budget` for heavier exact
enumeration. `scoring_weights.json` assigns weapons to broad categories such as
super-premium, premium, sniper, close range, and direct-template/trade weapons. Each
category can provide a representative shooter stat block; `score-all-weapons` uses those
stat blocks by default. Both `score-all-weapons` and `score-unit-weapon-bands` read their
run settings and score blend from `all_weapon_scores`, including `use_category_stat_blocks`.
`score-all-weapons` ignores unit/profile
skills, equipment-derived traits, and Fireteam Special Dice so the output rates weapons
against stat lines rather than whole profile packages. The output places `weapon_variant`
immediately after `weapon_name`; it combines ammunition or property prefixes with bracketed
modifiers, such as `Continuous Damage AP [+1SD]` or `AP + DA [PS=4]`, while plain weapons
leave the field blank. Target specs can set a base `weight`, and weapon categories can add
active/ARO target-weight multipliers for target labels,
unit names, and broad types such as `TAG`, `HI`, `hackable`, or `heavy armor`; this lets
anti-armor weapons value armored targets more heavily than normal weapons. When a category
sets active target multipliers, unmatched configured targets receive active weight `0`, so
special categories can restrict active scoring to relevant targets. Hacking programs are
excluded from `score-all-weapons`; use `infinity_army_tools_python.hacking_weight` for
dedicated hacking program EV, repeater risk, and feature-weight analysis. Unit weapon-band
helpers still understand Hacking Device/KHD/EVO/upgrade access when profile-level program
availability is needed. `weapon_scoring_weights` controls bonuses and penalties for states,
non-lethal weapons, direct and impact templates, built-in traits such as Suppressive Fire,
Intuitive Attack, Speculative Attack, Targetless, and Silent, disposable weapons, custom
traits/ammo, and disposable limits. Run and role scoring sections control the result and range blends.
Weapons with the Suppressive Fire trait also get ARO-only
`[suppressive]` score rows using the B3 Suppressive Fire profile and its enemy -3 Face-to-Face
MOD; those rows do not get Fireteam `+1SD` variants. The default range weights make 8-inch
performance worth less than 24-inch and longer-range performance.

Estimate average points costs for chassis and same-unit loadout deltas, and compare SWC against explicit weapon/loadout heuristics:

```powershell
python -m infinity_army_tools_python analyze-costs --raw-dir resources --parquet-dir data/parquet
```

Simulate a specific active/reactive firefight from `unit_profiles.parquet`:

```powershell
python -m infinity_army_tools_python simulate-firefight --raw-dir resources --parquet-dir data/parquet --active-unit "Neoterra Bolts" --active-weapon "Combi Rifle" --reactive-unit "Orc Troops" --reactive-weapon "Combi Rifle"
```

Run the default randomized Face-to-Face batch, Fireflies Clandestine Demo Squad versus Fusilier/Fennec, Firefly, ORC Trooper, and Squalos targets, and write one Parquet summary row per target:

```powershell
python -m infinity_army_tools_python simulate-random-face-to-face --raw-dir resources --parquet-dir data/parquet --seed 42
```

Customize the main unit/weapon and repeat targets:

```powershell
python -m infinity_army_tools_python simulate-random-face-to-face --raw-dir resources --parquet-dir data/parquet --trials 500 --main-unit "Orc Troops" --main-option "ORC" --main-weapon "MULTI Rifle" --target-unit "Fennec Fusiliers" --target-option "FENNEC" --target-weapon "Combi Rifle" --target-unit "Squalos" --target-option "SQUALO" --target-weapon "Heavy Machine Gun"
```

Validate existing raw JSON:

```powershell
python -m infinity_army_tools_python validate --input-dir resources
```

List download targets:

```powershell
python -m infinity_army_tools_python list-targets --input-dir resources
```

## API Headers

The Corvus Belli endpoints require browser-like request context. Every API request sends:

```http
Origin: https://infinityuniverse.com
Referer: https://infinityuniverse.com/army/infinity
Accept: application/json
```

## Pandas Example

```python
import pandas as pd

profiles = pd.read_parquet("data/parquet/unit_profiles.parquet")

cheap_profiles = profiles[profiles["points"] <= 20]
combi_profiles = profiles[profiles["weapon_names_json"].str.contains("Combi Rifle", na=False)]
wildcard_profiles = profiles[profiles["fireteams_json"].str.contains("wildcard", na=False)]
```

Weapon analysis output defaults to `<raw-json-folder>/weapon_analysis`. Single-firefight output writes:

```text
firefight_result.json
```

Combat analysis is implemented as a layered `combat_analysis` package. Shared models and combat mechanics sit below profile-attribute, weapon-score, and simulation-role services; output orchestration is the top layer. `all_weapon_analysis.py` remains a compatibility facade for existing imports. See [Combat Analysis Architecture](docs/CombatAnalysisArchitecture.md) for module, class, dependency, and output diagrams.

Raw randomized and all-weapon simulation output defaults to `<raw-json-folder>/weapon_analysis/raw_simulations` and writes:

```text
all_weapon_analysis.parquet
face_to_face_simulation.parquet
face_to_face_simulation.xlsx
```

The all-weapon score output defaults to `<raw-json-folder>/weapon_analysis` and writes:

```text
all_weapons_scores.parquet
all_weapons_scores.xlsx
unit_weapons_band_score_all.parquet
unit_weapons_band_score_all.xlsx
simulation_scores.parquet
smoke_eclipse_order_weights.parquet
smoke_eclipse_order_weights.xlsx
```

`all_weapons_scores.parquet` has one row per `weapon_name`. If a weapon has multiple metadata modes, each mode is simulated against every target and the best mode for that target is kept before the target metrics are averaged into `target_*` summary columns. The scorer also adds `[+1SD]` variants for the baseline top 25 active weapons, top 20 ARO weapons, and disposable weapons, excluding direct templates, close-combat weapons, `Grenades`, and `E/M Grenades` from those variants. Wound output is capped at the target's effective VITA/STR so overkill damage does not add score. The final score columns are rounded to the nearest `0.5`; active short, active medium, active long, active best, and active overall appear immediately after `weapon_name`, followed by ARO short, ARO medium, ARO long, ARO best, and ARO overall. Mode/debug columns stay in the raw simulation sidecar, and deployable demolition entries such as D-Charges are excluded. The Excel sidecar keeps normal weapons on `All Weapons` and ranks close-combat weapons separately on `CC Weapons`.

`unit_weapons_band_score_all.parquet` remains a standalone weapon-analysis artifact. `build-parquet` does not copy range-band score columns into `unit_profiles.parquet` and no longer derives retired profile tactical score columns there.

`simulation_scores.parquet` scores each unique unit profile/option into Long Range Gunfighter, Armor Killer, Hacker, Killer Hacker, Specialist, Engineer/GizmoKit, Doctor/Paramedic, MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, Guided Attack, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template roles. Each weapon-combat role reads its result blend from `scoring_weights.json` under `simulation_scores.role_weights.<role_key>`. Long/medium/short Active and ARO roles are range-scored and do not use weapon category gates; when `all_weapons_scores.parquet` is available they require a usable score for the selected side/range. Armor Killer is active-turn only, matches `anti_armor_active` category weapons plus AP/K1/E/M non-CC weapons, and scores only against TAG and HI targets. Hacker and Killer Hacker rows use the dedicated `hacking_weight` simulator with each profile's available hacking programs; Dogged is treated as configurable fractional durability, defaulting to half of an extra wound, for incoming hacking damage risk. Specialist, Engineer/GizmoKit, and Doctor/Paramedic rows use the dedicated `specialist_weight` simulator with each profile's WIP, mobility, durability, marker/deployment traits, hacking exposure, Fireteam access, and specialist/support type; Dogged defaults to half of an extra temporary wound plus its arrival-quality penalty. MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack are configurable 0-10 heuristic roles from `scoring_weights.json` `simulation_scores.role_weights`; DZ Defender adds deployable/marker defense signals and clamps the total at the configured cap, Midfield Defender requires forward-positioning access before adding capped board-control, concealment, and deterrence subtotals, Midfield Ambusher requires midfield or airborne access before adding capped access and concealment subtotals, Fast Alpha Striker adds capped deployment/insertion value to a capped movement-to-enemy-DZ estimate based on starting position, safe-route distance, MOV, mobility skills, PH-adjusted Combat Jump/Infiltration, and airborne order tax, DZ Alpha Striker scores enemy-DZ insertion from Impersonation, enemy-DZ Parachutist, Combat Jump PH 13+, or Infiltration PH 13+ including `[PH=...]` overrides plus capped reliability from marker/stealth/hacking-access traits, and Network Projector takes the best capped Repeater, Deployable Repeater, FastPanda, or Pitcher projection method before adding capped redundancy for extra network tools, hacker access, or Minelayer plus Deployable Repeater. Combat Instinct Hacker is binary: a Hacker or Killer Hacker profile with Combat Instinct scores 10, otherwise 0. HD+/White Noise is binary: Hacking Device Plus or explicit White Noise access scores 10, otherwise 0. Cheap Order converts Regular, Impetuous, Tactical Awareness, NCO, and TA/NCO Fireteam synergy into effective order value, then scores points per effective order from 7 points/order = 10 to 30 points/order = 0. Bonus Orders Spender takes the best configured outlet from Mine Dispenser, long-range speculative-fire weapons, perimeter weapons/Drop Bears, mines/offensive deployables, Deployable Repeater/FastPanda/Pitcher, support tools, short-range grenades, Sensor, and Deactivator. Lieutenant adds capped command skill, cost/SWC efficiency, and safety subtotals, including WIP, Strategos/Inspiring Leadership, LT +Order/+Command Token, point cost, SWC rebate/surcharge versus equivalent non-LT loadouts, cheap same-loadout non-LT shells, same-sectorial same-WIP LT ambiguity, durability, marker state, ARM, Mimetism, Decoy, and Holo tools. Chain of Command adds capped cost, safety, and identity/opportunity-cost subtotals, including point cost, identical same-sectorial non-CoC profiles, durability, marker state, ARM, Mimetism, Decoy, and Holo tools. Lieutenant Decoy scores non-LT profiles that match a same-sectorial LT loadout; Loss of LT Resist adds capped Warhorse, Tactical Awareness, Impetuous, and Irregular resilience; FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack are binary 10/0 profile-loadout roles. Holoprojector is scored as a first-incoming-attack projection check, with the enemy targeting the projection `1/6` of the time for the first attack only. Direct Template uses only weapons in the configured `direct_template_trade` category. The export uses each profile's actual weapons, stats, skills, equipment, and Fireteam access, chooses the best legal weapon/range for each combat role, and uses `all_weapons_scores.parquet` when present to pick weapon variants such as Fireteam `+1SD`, Total Reaction, Neurocinetics, and suppressive ARO rows consistently with the weapon score table.

Numeric Transmutation/Transformation paired profiles are averaged after scoring. For example, a 3 VITA/STR unit with `Transmutation [2]` uses the stronger profile for `2/3` of each role score and the weaker paired profile for `1/3`; nonnumeric mode switches such as `Transmutation [Auto]` stay separate.

Weapon-combat roles use a configurable three-order kill horizon by default. They stop spending orders when either combatant reaches its effective VITA/STR limit, calculate wounds per order from the expected orders actually spent, and use target kill probability in the probability score component. NWI adds one effective wound, Dogged adds a configurable probabilistic wound, and terminal wound buckets expand for profiles above three wounds. Hidden Deployment never removes cover in active-turn gunfighter simulations and removes it for the first reactive attack at the configured probability, default `1.0`; Camouflaged State alone does not. Surprise Attack applies its opponent MOD only to the first Face-to-Face exchange. The shared `combat_rules` section in `scoring_weights.json` configures Holoprojector/Holoecho, Dogged, Berserk, Triangulated Fire, Active/ARO skill frequencies, out-of-cover chance, and wrong-facing PH Dodge chance. Nanoscreen and Sapper force cover; 360 Visor, Camouflage, and Impersonation prevent wrong-facing branches.

The long/medium/short Active and ARO roles use the same `combat_rules` section to average likely counters: MSV reducing Mimetism, Warhorse negating BS Attack -3, Combat Instinct/MSV3 negating Surprise Attack -3, and Albedo penalizing MSV or Marksmanship shooters. Active and ARO probabilities are configured separately. These matchup branches also feed profile-attribute weights, while generic weapon-only and unit-band tables remain role-neutral.

E/M attacks use a global fight-simulation matchup against Warhorse or `Immunity [Isolated]`, configured separately for Active (`1/12`) and ARO (`1/10`). An immune matchup can still cancel opposing Face-to-Face successes, but produces no wound, state, or positive weapon-trait score.

The simulation command also appends one nullable score column per `simulation_role_label` to `unit_profiles.parquet` and `unit_profiles.xlsx`. Long Range Gunfighter, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template use true 0-10 min-max normalization within each role; valid combat candidates can therefore appear as `0`. Non-applicable roles remain blank there; the detailed per-role rows remain in `simulation_scores.parquet`.

Fireteam Glue is also a configurable 0-10 simulation role. It uses the best single type signal from required normal Fireteam membership, wildcard glue, or Fireteam keywords, then adds a capped low-cost score from `simulation_scores.role_weights.fireteam_glue`.

For these role scores, Repeater checks also count TinBot Repeater entries such as `TinBot (Repeater)`, while TinBot Firewall entries stay separate.
TinBot Support scores TinBot Firewall support as `Firewall -3` = 4 and `Firewall -6` = 10 by default.

`smoke_eclipse_order_weights.xlsx` scores the expected order cost to land two valid smoke/eclipse placements at each of 8, 16, 24, and 32 inches with Eclipse Grenades, Disco Baller, Smoke Grenades, and Smoke Grenade Launcher. The full scenario therefore needs eight total placements, with a minimum of eight attack orders for B1 weapons and four for +1B. The model credits a 4-inch move before non-Triangulated attack orders, allows 8-inch move-only orders when moving closer lowers expected total orders, treats Triangulated Fire as a Long Skill with no range MODs and no move before the attack, and normalizes additive feature weights from 0 to 10 by order savings versus a BS/PH 11 baseline.

All Parquet and Excel table writers round floating-point columns to two decimal places before writing.

The cost-analysis output defaults to `<raw-json-folder>/cost_analysis` and writes:

```text
cost_feature_estimates.parquet
cost_feature_estimates.xlsx
unit_cost_profile_predictions.parquet
unit_cost_profile_predictions.xlsx
```

`cost_feature_estimates.parquet` estimates model-inferred average points contributions for visible profile features. Point fitting deduplicates repeated sectorial copies, excludes aggregate rows such as peripherals/pilots/transmutation/proxy subprofiles, fits chassis features separately from same-unit loadout deltas, and treats baseline weapons such as Pistol, CC Weapon, Combi Rifle, and Rifle as part of the chassis. Exact option-item features such as weapons, skills, and equipment are fit before broader backoff features such as weapon family, weapon role, ammo, skill role, skill level, and equipment role. Public weapon rows are displayed as `exact_weapon:<weapon name>` estimates that add the exact weapon, weapon bucket, family, role, trait, and ammo contributions for that weapon; simple modifier variants such as `[+1B]`, `[+1SD]`, `[PS=X]`, Shock wrappers, and similar display variants are merged into a canonical public weapon row. Component rows such as `primary_weapon:*` and `ammo:*` are hidden from the feature-estimate output. Public MOV estimates are level rows such as `attribute:move_first6` and `attribute:move_total10`, and public Mimetism estimates are only `skill_level_flag:mimetism_3` and `skill_level_flag:mimetism_6`. Protected point coefficients for attributes, Impetuous, equipment, weapons, ammo, and non-drawback skills are constrained to non-negative values. It does not use SWC as a points predictor and does not claim to reproduce the official Corvus Belli formula. Zero-point unit options are excluded from this table. Rare features with 10 or fewer occurrences are emitted as `0`; features with 11 to 30 occurrences are shrunk toward zero.

`unit_cost_profile_predictions.parquet` has one row per modeled profile with actual points, predicted points, residual, absolute residual percentage, below/near/above model-expectation label, confidence, estimated chassis value, estimated loadout value, same-unit pairwise prediction when available, model disagreement, unit-family residual, and loadout residual after family adjustment. Validation, pairwise-delta, residual-pattern, and exception tables are used internally by the estimator but are no longer exported as cost-analysis files.

SWC remains separate. SWC exceptions use deterministic rules for premium weapons including Plasma Sniper Rifle, TAG weapon packages, Hacking Device/EVO Hacking Device, Minelayer packages, and peripheral SWC added to the controller.

Attribute estimates use only values above baseline for BS, CC, PH, WIP, VITA/STR, ARM, and BTS, while MOV is modeled as first-MOV and total-MOV level buckets. Army Builder centimetre-style MOV and movement modifiers are converted to inches before scoring or estimating costs, so `20` becomes `8`, `15` becomes `6`, `10` becomes `4`, and `Super-Jump [+7.5]` becomes `Super-Jump [+3 in]`.

## Scope

This project implements data extraction, analysis-table generation, and local weapon/firefight analysis. It does not port the old GUI, Tabletop Simulator export, army-code decoder, decal downloader, or physical model catalogue tools.
