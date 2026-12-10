# Python Infinity Army Data Extractor Software Requirements

## 1. Purpose

This document defines the requirements for a focused Python replacement for the data extraction portion of `Infinity-Army-Tools`.

The Python tool shall connect to the Corvus Belli Infinity Army API, download N5 metadata and unit-list data for all available factions and sectorials, write JSON files compatible with the current repository's `resources` output layout, and build pandas/Parquet datasets for analysis across all unit profiles and loadouts.

The first version is intentionally smaller than the existing Java/Kotlin project. It is a data acquisition and export tool only.

## 2. Goals

The tool shall:

1. Download Infinity N5 metadata from the Army API.
2. Download army/unit data for every N5 faction and sectorial.
3. Send the HTTP headers required by the API, including the `Origin` header that makes the endpoints work.
4. Write downloaded data as JSON files in the same style and location as the current project.
5. Provide repeatable command-line workflows for update, validation, and status reporting.
6. Build one analysis-oriented `unit_profiles.parquet` file and matching `unit_profiles.xlsx` file from the extracted JSON.
7. Support data analysis questions such as "which sectorials have weapon X?", "which units have skill Y?", "which profiles can join fireteam Z?", and "which options require another unit or peripheral?".
8. Avoid porting unused features from the existing application.

## 3. Non-Goals

The first Python version shall not implement:

1. JavaFX GUI screens.
2. Tabletop Simulator bag or model JSON generation.
3. Physical model catalogue management.
4. Missing model CSV generation or duplicate decal workflows.
5. Army code decoding.
6. Model equivalence mapping.
7. Decal image downloading.
8. CodeOne export, unless explicitly enabled later.

The existing repository contains these features, but they are outside the requested Python tool scope.

## 4. Existing Behavior To Preserve

The current Java/Kotlin updater performs two primary download tasks:

1. Metadata:
   - N5 endpoint: `https://api.corvusbelli.com/army/infinity/en/metadata`
   - Existing output file: `resources/metadata_n5.json`

2. Unit lists:
   - Endpoint format: `https://api.corvusbelli.com/army/units/en/{id}`
   - Existing output file format: `resources/{id}.json`
   - The API refers to both vanilla factions and sectorials as factions.
   - The current code treats vanilla factions as sectorials for output purposes.

The current Java updater also sends:

```http
Origin: https://infinityuniverse.com
Referer: https://infinityuniverse.com/army/infinity
```

The Python tool must preserve this network behavior.

## 5. Users

Primary user:

- A project maintainer who wants to refresh local Infinity Army API data without using the full Java/Kotlin project.

Secondary users:

- Automation scripts or CI jobs that need a deterministic data refresh command.
- Developers who want to consume raw N5 metadata and unit data in other tools.

## 6. Functional Requirements

### 6.1 Command-Line Interface

The tool shall expose a CLI entry point, proposed as:

```powershell
python -m infinity_army_tools_python update
```

Required commands:

1. `update`
   - Downloads metadata and all configured N5 faction/sectorial unit JSON files.
   - Writes files to the configured output directory.
   - Performs validation after download unless disabled.

2. `update-metadata`
   - Downloads only `metadata_n5.json`.

3. `update-units`
   - Downloads only faction/sectorial unit JSON files.
   - Uses local `metadata_n5.json` if available, or downloads metadata first if missing.

4. `validate`
   - Validates existing downloaded JSON files without network calls.

5. `list-targets`
   - Prints the faction/sectorial IDs and names that would be downloaded.

Required CLI options:

1. `--output-dir PATH`
   - Defaults to `resources`.

2. `--game N5`
   - Defaults to `N5`.
   - `CodeOne` may be added later, but is not required for version 1.

3. `--force`
   - Re-downloads files even if they already exist.

4. `--dry-run`
   - Shows intended downloads and output paths without writing files.

5. `--timeout SECONDS`
   - Default: 30 seconds per request.

6. `--retries COUNT`
   - Default: 3 attempts per request.

7. `--pretty`
   - Writes pretty-printed JSON.
   - Default may preserve compact API output to minimize diffs.

### 6.2 API Client

The tool shall implement an HTTP client responsible for all API access.

Required behavior:

1. Send the following headers on every API request:

```http
Origin: https://infinityuniverse.com
Referer: https://infinityuniverse.com/army/infinity
Accept: application/json
User-Agent: infinity-army-python-tool/{version}
```

2. Treat non-2xx responses as failures.
3. Retry transient failures:
   - HTTP 408
   - HTTP 429
   - HTTP 500
   - HTTP 502
   - HTTP 503
   - HTTP 504
   - connection timeouts
4. Use exponential backoff with jitter.
5. Log the URL path, target ID, attempt count, and final outcome.
6. Never log secrets. The current API requires no authentication.

### 6.3 Metadata Extraction

The tool shall download N5 metadata from:

```text
https://api.corvusbelli.com/army/infinity/en/metadata
```

The tool shall write the response to:

```text
resources/metadata_n5.json
```

The tool shall validate that the metadata JSON contains, at minimum, these top-level keys:

1. `factions`
2. `ammunitions`
3. `weapons`
4. `skills`
5. `equips`
6. `hack`
7. `martialArts`
8. `metachemistry`
9. `booty`

The tool shall preserve unknown fields rather than filtering or transforming them.

### 6.4 Faction And Sectorial Discovery

The tool shall support all N5 faction and sectorial IDs currently needed by the project.

The preferred source of truth shall be the downloaded `metadata_n5.json` `factions` list, because the current Java enum requires manual updates when Corvus Belli adds or removes entries.

The tool shall also include a checked-in fallback configuration for known N5 targets so that it can operate if metadata discovery changes or becomes incomplete.

The fallback list shall include the current project's N5 IDs, including vanilla factions and sectorials:

```text
101, 102, 103, 104, 105, 106, 107,
201, 202, 204, 205,
301, 302, 303, 304, 305, 306,
401, 402, 403, 404,
501, 502, 503, 504,
601, 602, 603, 604, 605,
701, 702, 703,
801,
902, 904, 905, 908, 909,
1001, 1002, 1003,
1101, 1102, 1103
```

The discovery layer shall exclude metadata/fallback targets that are containers, non-faction duplicates, or explicitly unwanted sectorials. Excluded names shall include `Code: Capital`, `Daebak Force`, `L'Équipe Argent`, `Melek Reaction Group`, `Vipera Pursuit Force`, `the Exrah Comissariat`, `Ank Program`, `Deras kaar`, `Contracted Back-up`, `CONTRACTED BACK-UP`, `Teams Gladius`, `Hayabusa`, `Spiral Corps`, `Japanese Secessionist Army`, and `Foreign Company`. Name matching shall tolerate case, spacing, apostrophe/accent, hyphen, and non-breaking-space differences.

The implementation shall be able to handle newly discovered IDs without code changes if the API exposes them in metadata.

### 6.5 Unit Data Extraction

For each discovered N5 faction or sectorial ID, the tool shall call:

```text
https://api.corvusbelli.com/army/units/en/{id}
```

For each successful response, the tool shall write:

```text
resources/{id}.json
```

The tool shall validate that each unit JSON contains, at minimum, these top-level keys:

1. `version`
2. `units`
3. `filters`

Optional top-level keys observed in existing data shall be preserved:

1. `reinforcements`
2. `resume`
3. `fireteams`
4. `relations`
5. `specops`
6. `fireteamChart`

The tool shall preserve the API response structure and unknown fields in raw JSON. Analysis products shall be derived from the saved JSON cache and shall not mutate or replace raw unit data.

### 6.5A Fireteam Construction

The tool shall include a pure-Python module that can build or reject a concrete valid Fireteam roster from a sectorial unit payload's `fireteamChart`.

Functional requirements:

1. The module shall parse each sectorial's `fireteamChart.spec` into per-type limits for `DUO`, `HARIS`, and `CORE`. `DUO` limits represented by Army data as large sentinel values such as `256` shall be treated as unlimited.
2. The module shall ignore Reinforcement Fireteams.
3. The module shall parse each named Fireteam chart table, its allowed Fireteam types, and its unit rows with `min`, `max`, `name`, `comment`, `required`, and `slug` fields when present.
4. The module shall append the Wildcard table rows to every non-wildcard Fireteam table during validation. Wildcard row `max` values shall still be enforced per Fireteam.
5. The module shall validate Fireteam size by type: `DUO` requires 2 troopers, `HARIS` requires 3 troopers, and `CORE` requires 3 to 5 troopers.
6. The module shall enforce per-sectorial Fireteam counts for each type against already-created Fireteams. Multiple Fireteams may be created from the same Fireteam table when the sectorial type limit allows it.
7. The module shall enforce per-row minimum and maximum counts. Rows marked with `required: true`, or with `*` in the minimum column, shall mean that at least one member must match one of the required rows even when their numeric minimum is zero.
8. Tables whose unit rows all have minimum zero and no required rows shall allow any legal combination of listed table rows, plus legal Wildcards, subject to row maxima and Fireteam size.
9. Chart entries that require `FTO` shall only match loadout options whose option display name includes `FTO`. Specific requirements such as `FTO-2` shall only match that specific FTO option.
10. The module shall reject Troopers that cannot be part of a Fireteam, including Peripherals, Peripheral Controllers, Troopers in Marker form, Troopers with Infiltration, Troopers with Airborne Deployment skills, Troopers in Suppressive Fire, Troopers deploying in Decoy State, Troopers in Isolated State, and Troopers in any Null State.
11. The module shall expose a result object containing either a valid built Fireteam with member-to-chart-row matches or a list of validation errors.
12. The module shall provide enough bonus identity metadata for later scoring, including same-unit and chart note/bracket keywords so a later scoring step can identify Fireteam Bonus Level 2 candidates.
13. The module shall build scored Fireteam recommendations from raw sectorial Fireteam charts plus `unit_profiles.parquet` rows.
14. Recommendation generation shall try `DUO`, `HARIS`, and `CORE` Fireteams for each compatible named table. It shall start from required/minimum chart rows when they exist, and otherwise try each listed table row, while appending legal Wildcards to each table. Bounded recommendation generation shall keep normal top-scoring rows and shall also add at least one low-score valid coverage Fireteam for each listed table row or Wildcard that can form a valid roster. Coverage shall be decided from the retained recommendation set, not from discarded generated combinations.
15. Recommendation generation shall respect profile AVA. The same unit/loadout shall not be selected more times than its AVA allows.
16. Recommendation scores shall use configurable `fireteam_score_weights` and `fireteam_category_caps`, including support from a separate `fireteam_score_weights_path` JSON file and a `score-fireteams --fireteam-score-weights-file` override. The separate file may be a flat weight object or a structured object with `fireteam_category_caps`, `primary_role_package_weights`, `fireteam_score_weights`, and `fireteam_efficiency_weights`. Positive weights shall be capped by category: structure, attack, range, support, mission utility, command, defense, movement support, role package, direct synergy, and efficiency. The capped positive score shall be normalized by Fireteam size so `HARIS` and `CORE` recommendations do not score higher than `DUO` recommendations merely because they can include more Troopers. Weighted advantages shall include small structure bonuses such as compatible MOV, Fireteam Bonus Level 2, resilient Fireteam Bonus Level 2, cheap members, and a slight negative score for four- or five-member Core Fireteams. Cheap-member score contribution shall scale by member cost under 20 points, with lower-cost members receiving more score and sub-10-point members receiving substantially more cheap-filler value than near-20-point members. High Fireteam scores shall normally require a coherent active attack, ARO/defense, TAG/elite support, hacking/repeater, command/LT safety, or smoke/eclipse/discoball assault plan.
17. For Fireteam recommendation scoring, `has_active_attack` and `has_reactive_attack` shall be derived from explicit weapon families and role gates rather than removed precomputed unit-profile offensive score columns. Candidate-pool ranking shall also value explicit active, ARO, high-burst, secondary active, range, and elite-trait signals so strong rows with missing precomputed tactical scores are still considered. Qualifying active weapons shall be limited to Heavy Machine Gun, AP Heavy Machine Gun, Spitfire, AP Spitfire, Red Fury, HRMC, and Portable Autocannon families, with extra active-piece credit for high-burst weapons in those families. Sniper Rifle, Marksman Rifle, and Plasma Rifle families shall receive smaller secondary active-piece and range credit without qualifying as primary active attack by themselves. MULTI Rifles and Mk12s may contribute medium range coverage but shall not qualify as primary active pieces. Qualifying ARO weapons shall include non-disposable Feuerbach, Missile Launcher, Heavy Rocket Launcher, MULTI Sniper Rifle, Sniper Rifle, Viral Sniper Rifle, Plasma Sniper Rifle, and Portable Autocannon. Disposable weapons such as Panzerfaust shall not qualify a unit for active attack, reactive attack, primary ARO, or long-range anchor roles by themselves. Ordinary Combi Rifles shall not qualify as Fireteam attack-piece weapons by themselves. Explicit active and ARO weapon families shall be gated by anchor quality scores so they are exposed as primary anchors, budget anchors, or weak anchors based on platform quality, modifiers, durability, point tier, order/assault utility, and line-troop tax. Short range, medium range, and long range shall be lower-weight coverage signals and shall only be counted from credible attack/ARO pieces, Close Combat, direct-template weapons, PH 13+ attack grenades, or eligible explicit weapons.
18. Recommendation scoring shall split generic signals into plan-aware sub-signals: Doctor/Paramedic presence versus support for another high-value VITA target, Engineer/GizmoKit presence versus support for another STR/REM/TAG target, TinBot presence versus protection for Hackers or expensive HI, standalone vision control versus the narrower Smoke-plus-MSV attack plan, mission utility from one specialist or distinct specialist types, deployable defense versus generic short-range coverage, TAG active and support packages, hacking/repeater packages, command-shell packages, assault packages, and support-efficiency packages. Hacking utility shall be weighted below cheap vision control, medical support, repair support, and cheap utility specialists. A generic Hacker shall not count as cheap DZ defense by itself and shall receive a payoff penalty unless it brings a good gun, Pitcher, FastPanda, deployable Repeater, repeater-network plan, TinBot/Firewall protection, or another direct plan-support role. Duplicate Hackers, duplicate Doctor/Paramedic support, duplicate Engineer/GizmoKit support, duplicate same-type vision-control tools, and duplicate non-disposable premium weapon families shall be penalized. ARO-piece scoring shall be lower than primary high-burst active-piece scoring so Feuerbach-style ARO packages do not outrank equivalent Heavy Machine Gun active plans by default. Elite active pieces shall receive a meaningful add-on weight, but shall remain below the primary active-piece score and subject to the attack category cap. Midfield assault shall be quality-gated into primary, budget, and weak tiers; a full `midfield_assault` plan shall require a primary midfield assault piece, while `budget_midfield_assault` shall require a budget midfield piece plus direct support. Distinct long-range ARO pieces added to short-range, medium-range, or midfield active plans, and long-range active guns dragged into a full midfield plan without supporting that plan, shall receive plan-mismatch penalties. Support-efficiency scoring shall reward cheap support around high-value anchors and shall penalize expensive support around cheap anchors, expensive utility without an elite/apex target, expensive medical support without an elite VITA target, expensive support in a Duo without an elite target, expensive short-range filler in ARO teams, static ARO pieces paired with forward assault pieces, and static long-range ARO pieces paired with mobile or order-hungry specialists. TAG support shall require members that enable the TAG, such as real Engineer/GizmoKit support, cheap Sensor specialist REMs, cheap repeater/specialist REMs, or cheap order/mission utility; fast REM active gunfighters, fast active REMs, Mimetism REM active gunfighters, and other non-TAG high-burst attackers shall be treated as competing second attackers. Command-shell scoring shall be strict: a command-shell primary plan shall require actual Lieutenant plus Decoy, actual Lieutenant plus Chain of Command protection, FT Master plus its bracket target, or a command piece plus two cheap defensive shell members. Standalone Chain of Command, Counterintelligence, Strategos, or NCO shall not create a command-shell primary plan by itself. FT Master regularization shall require an `FT Master [name]` profile linked with a matching irregular partner; if that partner costs 10 points or less, the recommendation shall receive a cheap-regularized-order signal, and FT Master profiles without their bracket target shall receive an opportunity-cost penalty. Fireteams shall receive penalties when they skip an expected Fireteam Bonus Level 2 identity while same-size alternatives from that table can retain the bonus, especially with elite anchors. Discoballs and Discoballers shall be treated as vision-control tools, not deployable defense. Cheap DZ defense shall require cheap defensive utility and shall not be satisfied by a long-range-only ARO weapon by itself. Disco Baller and Eclipse support shall receive reduced value in Fireteams whose main plan is a primary ARO piece and that lack an active or Eclipse close-assault vision-control plan; a direct-template fallback on the ARO piece shall not suppress this penalty. Duplicate broad vision-control capability shall be penalized instead of adding extra score. Fireteams costing 100+ points or containing multiple 50+ point models shall receive plain cost penalties. `expensive_team_has_coherent_plan` shall be an uncapped penalty reducer, not a normal capped bonus, and shall only apply when at least one cost penalty is active and an expensive member is actively enabled by a TAG/major STR plan, elite attack support plan, double-threat plan, command anchor plan, hacking protection/network plan, or smoke/eclipse/discoball assault plan.
19. Recommendation outputs shall be written as paired Parquet and Excel files in the configured unit output folder, defaulting to `_output/_units` when that is the configured Parquet folder. The files shall be named `optimal_fireteams.parquet` and `optimal_fireteams.xlsx`. A successful recommendation run shall also refresh `fireteam_score_best` in `unit_profiles.parquet` and `unit_profiles.xlsx` from the best scored Fireteam containing each exact unit option.
20. Recommendation output columns shall include `Sectorial name`, `fireteam table name`, `fireteam type`, `number of units in FT`, `FT score`, `FT Plan`, five `FT unit N` columns, and one boolean column per advantage or penalty. `FT Plan` shall be a single primary-purpose slug derived from existing scoring helpers and advantage flags, with supported values `tag_support`, `reactive_aro_anchor`, `long_range_active_gunfighting`, `command_shell`, `midfield_assault`, `short_range_assault`, `specialist_attack_package`, `budget_long_range_active_gunfighting`, `budget_reactive_aro_anchor`, `budget_midfield_assault`, `cheap_dz_defense`, `mixed_active_reactive_anchor`, `double_threat_gunfighting`, and `utility_delivery_package`, plus legacy specialist/vision/pitcher labels when older downstream consumers read previous outputs. Three-member recommendations from a Fireteam table that allows both Core and Haris shall be emitted once with `fireteam type` set to `core/haris`, and downstream score attachment shall treat that row as both Core and Haris access. Each populated `FT unit N` value shall append a contribution suffix after ` - `, for example ` - specialist, order bonus, primary active, deployable defense, FT Bonus`; speed shall not be listed in the per-unit contribution suffix, and suffix labels shall only describe contributions that the specific unit brings to that Fireteam.

### 6.6 Analysis Dataframe, Parquet Export, And Excel Export

The tool shall build one analysis-friendly pandas dataframe from the extracted JSON and save it as a single Parquet file with a matching Excel workbook sidecar.

Required analysis output:

```text
unit_profiles.parquet
unit_profiles.xlsx
```

The `unit_profiles.parquet` file shall contain one row per target/unit/profile/option loadout combination across all factions and sectorials. It shall be the only Parquet file written by `build-parquet`; stale Parquet files from older multi-table exports shall be removed from the configured output directory.

The `unit_profiles.xlsx` sidecar shall contain the same dataframe columns and row count as `unit_profiles.parquet`. Stale Excel files from older table exports shall be removed from the configured output directory.

Units whose raw `factions` property is empty, missing, or does not contain the current target/faction/sectorial ID shall be excluded before profile rows are generated.

Exact duplicate raw unit objects in a unit-list response shall be collapsed before profile rows are generated, so the same exact unit payload is not added multiple times.

The dataframe shall include:

1. Leading identity columns: `faction`, `sectorial`, `profile_name`, `unit_option_name`. Internal build steps may use `unit_id` and `option_name` for matching and de-duplication, but neither `unit_id` nor `option_name` shall be written to `unit_profiles.parquet` or `unit_profiles.xlsx`.
2. Profile attributes: `category`, `type`, `move_first`, `move_second`, `cc`, `bs`, `ph`, `wip`, `arm`, `bts`, `w`, `s`, `ava`, `is_structure`.
3. Option/loadout attributes: `points`, `swc`, `predicted_swc`, `delta_prediction`, `swc_heuristic_rules_json`, `known_swc_exception`, `is_irregular`, `is_impetuous`, `is_peripheral`, `has_cube`, `is_hackable`, `is_specialist`, `has_vision_control`, `fireteam_score_best`, plus spreadsheet helper columns `Weapon Type`, `Deployed`, `Hidden`, `Mobile`, `Vision Control`, `Minelayer`, `Leadership`, `Offense`, `Defense`, and `ARO`.

Column handling requirements:

1. Variable-length data shall be stored in one JSON-string column per concept, not as numbered slot columns or one-hot columns.
2. Direct weapons shall be stored as readable names in `weapon_names_json`. If a loadout has an ammo-changing `BS Attack` or `CC Attack` skill such as `AP`, prefix the affected non-deployable weapon display name, for example `AP Combi Rifle` or `AP CC Weapon`. Item-specific weapon extras shall be included as bracketed modifiers when not already represented by an ammo prefix.
3. Direct skills shall be stored as readable names in `skill_names_json`, including bracketed modifiers for skill extras such as `Mimetism [-3]`.
4. Direct equipment shall be stored as readable names in `equipment_names_json`, including bracketed modifiers for equipment extras.
5. Fireteam eligibility shall be stored in `fireteams_json`. If a unit is represented as a wildcard, the column shall include every fireteam the wildcard can join.
6. Peripheral details shall be stored in `peripherals_json`, including the peripheral unit's main attributes, skills, weapons, equipment, and first option where available.
7. If the current unit profile is itself a peripheral or a lower-cost member of a same-time required group, `parent_unit` shall summarize the main profile that grants or anchors it. If more than one parent could apply, the parent with the highest points value shall be used.
8. If the current unit or loadout must be bought with or requires another unit or profile to function, `required_units_json` shall summarize the related unit/profile's main attributes, skills, weapons, equipment, and first matching option where available.
9. Internal `option_name` shall use the raw option name as the base plus merged profile/option skill and equipment tags, including tags inherited from the profile. Exported `unit_option_name` shall use the same option base plus inherited profile skill tags, option skill tags, equipment tags such as `Multispectral Visor L2`, and one or two main weapons, without the legacy `weapons =` text. Deployable weapons shall always be appended to `unit_option_name` even when they fall outside the one-or-two-main-weapon display limit; this includes Mines, CrazyKoalas, Dazers, Drop Bears, Armed Turrets, WildParrots or WilParrots, and FastPandas.
10. Weapon and skill variant metadata shall remain inside relationship JSON objects where unit summaries are embedded, including weapon mode, ammunition, burst, damage, properties, and skill `extra` data.
11. Positive SWC bonuses from the API such as `+1` shall be written as negative values such as `-1`, because they reduce list SWC cost rather than spend SWC. API SWC placeholder values of `-` shall be written as `0`.
12. `predicted_swc`, `delta_prediction`, and `swc_heuristic_rules_json` shall apply the same SWC heuristic used by cost analysis directly to `unit_profiles.parquet` and `unit_profiles.xlsx`. `delta_prediction` shall be actual SWC minus predicted SWC. `known_swc_exception` shall be true when the configured `known_swc_exceptions` list matches the option name by partial text and all qualifiers: `Lieutenant` qualifiers require a Lieutenant option, and other qualifiers require matching displayed loadout text from weapons, skills, or equipment. The spreadsheet helper columns shall summarize broad SWC categories and compact trait groups: `Weapon Type` shall be one of `Premium Wpn`, `Good Wpn`, `Ok Wpn`, `Ok Sniper`, `Borderline Wpn`, or `Poor Weapon (any other weapon)`; `Leadership`, `Offense`, `Defense`, and `ARO` shall use comma-separated shorthand labels such as `LT`, `CoC`, `Tacaware`, `MSV2`, `mim3`, `2+ Wounds`, and `BS Attack [+1SD]`. The `Offense` column shall only include `BS Attack [-3]`, `BS Attack [+1B]`, `BS Attack [+1SD]`, and `BS Attack [Continuous Damage]`; other BS Attack variants such as `AP`, `T2`, or `SR-1` shall not be included. The `Defense` column shall include `2+ Wounds` when the profile has at least 2 VITA or at least 2 STR.
12. `category` shall map API classification IDs to display values: `Others`, `Garrison Troops`, `Line Troops`, `Spec. Trained Troops`, `Veteran Troops`, `Elite Troops`, `Headquarters Troops`, `Mechanized Troops`, `Support Troops`, `Character`, and `Mercenary Troops`. Classification IDs `1` and `12` shall both map to `Garrison Troops`. Missing category values shall be written as `Others`.
13. `has_cube` shall be derived from Army Builder characteristics. Profiles with `is_structure = true` shall always have `has_cube = false`; otherwise `Cube` or `Cube 2.0` characteristics shall set it true, while `No Cube` shall take precedence and set it false.
14. `is_hackable` shall be true for profile types `HI`, `VH`, `REM`, and `TAG`, and false for other profile types.
15. `is_peripheral` shall be true when the current unit is granted as a peripheral by another unit profile or option in the same faction/sectorial payload.
16. `is_specialist` shall be true when the profile or option has `Doctor`, `Engineer`, `Forward Observer`, `Hacker`, `Paramedic`, `Specialist Operative`, or `Chain of Command`. `Chain of Command` with the `Non Specialist` extra, displayed as `Chain of Command (Non Specialist)`, shall not count.
18. `has_vision_control` shall be a JSON-string list of loadout vision-control tools. It shall include `Smoke Grenades`, `Smoke Grenade Launcher`, `Eclipse Grenade`, `Eclipse Grenade Launcher`, and `White Noise` when detected from profile or option weapons, skills, or equipment. `White Noise` shall also be included when equipment or skills indicate Hacking Device Plus capability. Empty loadouts shall write `[]`.
The analysis export shall be reproducible from raw JSON only. It shall not depend on the legacy `_WebScrapper` pickle or CSV files, though those files may be used as reference material for expected display naming behavior.

### 6.7 Firefight Simulation And Weapon Analysis

The tool shall provide an N5 firefight simulator for weapon and unit-option analysis.

Functional requirements:

1. The firefight engine shall use exact d20 enumeration, not Monte Carlo sampling.
2. Rolls shall classify successes and Criticals using the final Success Value, including Success Values above 20.
3. Face to Face Rolls shall discard failures, cancel lower or tied successful rolls, allow Criticals to beat non-Critical successes, and treat Criticals by both sides as a tie with no effects.
4. Normal Rolls shall apply when only one side affects the other or when direct-template interactions require independent resolution.
5. Critical hits shall add one extra Saving Roll unless the target has Immunity (Critical).
6. Saving Roll resolution shall support at minimum Normal, AP, DA, EXP, T2, ARM and BTS, ARM/2, BTS/2, ARM=0, BTS=0, and Direct Template traits from the Army metadata.
7. The engine shall return wound distributions capped at a configurable `3+` bucket, expected wounds, chance of 1+, 2+, and 3+ wounds, hit probabilities, and chance neither side causes wounds.
8. A single-fight command shall simulate one or more repeated firefights between two specific unit/options from `unit_profiles.parquet`, using weapon metadata from the raw JSON cache.
9. The all-weapon score command shall run every usable non-hacking metadata weapon profile and mode against the configured target pool to support weapon comparison. Dedicated hacking program value shall be handled by the hacking-weight simulator instead of `all_weapons_scores`.
10. A randomized Face-to-Face command shall simulate one configurable active unit/option with one configurable weapon against one or more configurable reactive targets, each with one weapon, and write one Parquet summary row plus a matching Excel sidecar per target. The default active unit shall resolve ISC `Fireflies Clandestine Demo Squad`.
11. Special Dice from fireteam eligibility shall be handled by rolling the extra die, keeping Criticals first, then successful hits, and discarding the lowest non-Critical successful die; if every kept candidate is Critical, discard the lowest Critical die.
12. The randomized Face-to-Face command shall default to `500` trials per target so many scenarios can be run quickly.
13. The default randomized Face-to-Face targets shall be Fusilier/Fennec with `Combi Rifle`, Firefly, ORC Trooper with `MULTI Rifle`, and Squalos with `Heavy Machine Gun`.
14. Single-firefight outputs shall be written under `_output/weapon_analysis` by default when the configured raw JSON folder is `_output`. Raw randomized/all-weapon simulation files shall be written under `_output/weapon_analysis/raw_simulations`.
15. The all-weapons score command shall iterate all usable non-smoke, non-repeater, non-deployable, non-hacking metadata weapons, including CC weapons, against the representative target pool built from the top-level `targets` section in `scoring_weights.json`, excluding deployable demolition entries such as D-Charges. CC-only weapon modes shall be scored as range-0 weapons and shall report `range_0` in their best-range analysis fields. Zone of Control weapons that have no explicit range bands shall be scored as 8-inch short-range weapons. After baseline scoring, it shall add `[+1SD]` variants for baseline top-25 active weapons, baseline top-20 ARO weapons, and disposable weapons, excluding direct-template weapons, close-combat weapons, `Grenades`, and `E/M Grenades` from those variants. It shall also add ARO-only `Weapon Name [suppressive]` variants for weapons with the Suppressive Fire trait, using B3, range MODs `0` at 8 inches, `0` at 16 inches, `-3` at 24 inches, and a `-3` MOD to enemy Face-to-Face rolls inside 0-24 inches; suppressive variants shall not receive `[+1SD]` variants. It shall write `_output/weapon_analysis/all_weapons_scores.parquet` plus `_output/weapon_analysis/all_weapons_scores.xlsx`, and optionally write `_output/weapon_analysis/raw_simulations/all_weapon_analysis.parquet` from the same simulation pass. Summary output shall place `weapon_variant` immediately after `weapon_name`, combining prefixed ammunition/property labels and all bracketed modifiers while leaving plain weapons blank. The Excel sidecar shall keep non-CC rows on `All Weapons` and rank CC rows on a separate `CC Weapons` sheet. Configured targets shall have stable IDs and base weight `1` unless overridden, and category target-weight multipliers shall adjust effective target weights by matching those IDs. Active category target-weight multipliers shall define the complete configured active target distribution for that category, assigning active weight `0` to configured targets without a matching active key. All-weapon summary metrics and raw scores shall be averaged by effective target weight. Wound distributions and expected wounds shall cap at the target's effective VITA/STR capacity so overkill damage such as T2 against a one-wound target does not add extra score. All-weapon scoring shall use weapon rules, target stat lines, and the matching `weapon_categories.stat_block` shooter profile, ignoring unit/profile skills, equipment-derived traits, and Fireteam Special Dice for weapon-category stat blocks and targets. It shall not accept `all_weapon_scores.main_spec`. Best-range attack scoring shall use the highest range-band modifier available at or before 32 inches, selecting the farthest legal distance with that modifier. Overall active and ARO score calculations shall skip an 8-inch range context when that context has a negative MOD.
16. The unit weapon-band score command shall iterate every unit profile/option in `unit_profiles.parquet`, simulate every usable profile weapon and every hacking program available from its Hacking Device, Hacking Device Plus, Killer Hacking Device, EVO Hacking Device, or explicit program upgrade at 8, 16, 24, 32, 40, 48, and 96 inch bands against the representative target pool built from the top-level `targets` section in `scoring_weights.json`, and write `_output/weapon_analysis/unit_weapons_band_score_all.parquet` plus `_output/weapon_analysis/unit_weapons_band_score_all.xlsx` without per-band `weapon_band_stats_*_json` columns. Hacking programs shall roll on WIP, ignore cover and visual MODs, use BTS/BTS/2 and program ammunition for saves, be opposed by Reset by default, use Killer Hacking counterattacks when a KHD target can answer a hacker, and only score into legal target classes such as Hacker, HI, TAG, REM, VH, or unrestricted Spotlight targets. Unit-band candidate metrics shall be averaged by active-turn effective target weights. The command shall support optional configured weapon-category stat blocks so a weapon can be scored as if fired by the representative profile for that weapon category instead of the real unit profile. A full default run on the generated project dataset shall complete in under five minutes. The performance test shall run a deterministic fraction of the dataset, extrapolate the full-run time from the sampled row count, and fail when the estimate is 300 seconds or more.
16A. The simulation score command shall iterate every unique unit profile/option in `unit_profiles.parquet`, de-duplicating equivalent sectorial/profile rows before combat execution, and write `_output/weapon_analysis/simulation_scores.parquet`, not write a simulation-score Excel sidecar, and append one nullable score column per `simulation_role_label` to `unit_profiles.parquet` and `unit_profiles.xlsx`. Long Range Gunfighter, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template shall use true 0-10 min-max normalization within each role. It shall score Long Range Gunfighter, Armor Killer, Hacker, Killer Hacker, Specialist, Engineer/GizmoKit, Doctor/Paramedic, MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, Guided Attack, Medium Range Gunfighter, Short Range Assaulter, Close Combattant, Long Range ARO, Medium Range ARO, Short Range ARO, and Direct Template roles. Weapon-combat result blends shall be configured per role under `scoring_weights.json` `simulation_scores.role_weights`. Long/medium/short Active and ARO weapon-combat roles shall be constrained by legal range band and usable weapon score, not by weapon category gates; category gates shall remain for category-specific roles such as Close Combattant, Direct Template, and Armor Killer. Armor Killer shall be active-turn only, match weapons in the configured `anti_armor_active` category plus AP, K1, and E/M ammunition weapons, exclude close-combat weapons, and weight only TAG and HI targets. Direct Template shall be reactive-turn only and shall match only weapons in the configured `direct_template_trade` category. Hacker and Killer Hacker shall use the dedicated hacking-weight simulator, using each profile's available Hacking Device or Killer Hacking Device programs; Dogged shall count as configurable fractional durability, defaulting to `0.5` extra wounds, when estimating incoming hacking damage risk. Specialist, Engineer/GizmoKit, and Doctor/Paramedic shall use the dedicated specialist-weight simulator, using each profile's WIP, movement, durability, deployment/marker/mobility traits, hacking exposure, Fireteam access, and specialist or support type, and shall expose specialist diagnostic columns in the simulation score output. Dogged shall count as configurable fractional temporary durability, defaulting to `0.5` extra wounds, while still applying its arrival-quality penalty. Engineer/GizmoKit shall match Engineer and GizmoKit profiles, while Doctor/Paramedic shall match Doctor, Paramedic, MediKit, and Medi Kit profiles. MSV Access, Albedo Shooter, DZ Defender, Midfield Defender, Midfield Ambusher, Fast Alpha Striker, DZ Alpha Striker, Network Projector, TinBot Support, Combat Instinct Hacker, HD+/White Noise, Cheap Order, Bonus Orders Spender, Lieutenant, Chain of Command, Lieutenant Decoy, Loss of LT Resist, FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack shall use configurable profile-loadout role weights from `scoring_weights.json` `simulation_scores.role_weights`, defaulting to MSV1 5, MSV2 8, MSV3 1, Albedo -3 4, Albedo -6 10, binary score 10/0 for the hacking-access and utility roles, and a points-per-effective-order scale for Cheap Order. DZ Defender shall add configured Minelayer, Decoy, Repeater, non-Minelayer mine, perimeter weapon/CrazyKoala/MadTrap/armed turret, Deployable Repeater, Holomask, and Camouflage contributions, then clamp the total to the configured cap. Hidden Deployment shall not add DZ Defender score by default. Midfield Defender shall require Forward Deployment [4"], Forward Deployment [8"], Infiltration, or Strategic Deployment before scoring; Hidden Deployment alone shall not satisfy this access gate. Midfield Defender shall add capped access, board-control payload, concealment/durability, and reactive deterrence subtotals, then clamp the final score to the configured cap. Midfield Ambusher shall require Forward Deployment [4"], Forward Deployment [8"], Infiltration, Strategic Deployment, Parachutist, or Combat Jump before scoring; Hidden Deployment alone shall not satisfy this access gate. Midfield Ambusher shall add capped access and surprise/concealment subtotals, treating Parachutist and Combat Jump as one bucket, then clamp the final score to the configured cap. Fast Alpha Striker shall add capped deployment/insertion score to a capped movement-to-enemy-DZ score based on configurable DZ edges, starting positions, safe-route multiplier, MOV values, Climbing Plus, Super-Jump, Dodge movement bonuses, PH-adjusted Combat Jump/Infiltration values, and Combat Jump/Parachutist order tax. DZ Alpha Striker shall require Impersonation, enemy-DZ Parachutist, Combat Jump with effective PH at least 13, or Infiltration with effective PH at least 13, reading skill PH overrides such as `Infiltration [PH=18]` and `Combat Jump [PH=14]`; it shall add capped enemy-DZ insertion and reliability subtotals from Camouflage, Hidden Deployment, Impersonation, Killer Hacking Device/Cybermask access, and Stealth, then clamp the total to the configured cap. Network Projector shall score Repeater, Deployable Repeater, FastPanda, and Pitcher projection methods separately, choose the best capped method, then add a capped secondary-network bonus for additional Repeater-like tools, Hacker/Killer Hacker access, and Minelayer with Deployable Repeater before clamping the final role score to 10. Combat Instinct Hacker shall score 10 only for a Hacker or Killer Hacker profile with Combat Instinct and 0 otherwise. HD+/White Noise shall score 10 only for Hacking Device Plus or explicit White Noise access and 0 otherwise. Cheap Order shall sum effective order value from Regular Order 1.00, Impetuous Order 0.35, Tactical Awareness 0.75, NCO 0.55, Tactical Awareness plus Fireteam access 0.90, and NCO plus Fireteam access 0.75; it shall divide profile points by effective order value, score 7 points/order as 10 and 30 points/order or more as 0, and clamp the final score to 10. Bonus Orders Spender shall score the best configured outlet, defaulting to Mine Dispenser 10, long-range Speculative Fire weapon 9, perimeter weapon/CrazyKoala/MadTrap/Drop Bears 7, mines/offensive deployables 6, Deployable Repeater/FastPanda/Pitcher 5, Doctor/Paramedic/Engineer/GizmoKit 2, short-range Speculative Fire weapon/grenades 2, Sensor 2, and Deactivator 1. Lieutenant shall add capped command, cost/SWC efficiency, and safety subtotals from WIP, Strategos/Inspiring Leadership, Lieutenant +1 Order, Lieutenant +1 Command Token, points, SWC rebate/surcharge versus equivalent non-LT loadouts, cheap same-loadout non-LT shells, same-sectorial same-WIP LT ambiguity, wounds/NWI, Camouflage, Holomask/Holoprojector, ARM, Mimetism, and Decoy. Chain of Command shall add capped cost, safety, and identity/opportunity-cost subtotals from point cost, identical same-sectorial non-CoC profiles, wounds/NWI, Camouflage, Holomask/Holoprojector, ARM, Mimetism, and Decoy. Lieutenant Decoy shall score non-LT profiles that match a same-sectorial LT loadout; Loss of LT Resist shall add capped Warhorse, Tactical Awareness, Impetuous, and Irregular resilience; FT Master, Baggage, EVO Hacker, Sensor, and Guided Attack shall be binary 10/0 profile-loadout roles. Holoprojector shall be scored as a first-incoming-attack projection check in combat and specialist simulations, making the enemy target the projection `1/6` of the time for the first attack only. When `_output/weapon_analysis/all_weapons_scores.parquet` exists, it shall use that table's range/turn score columns to choose the best eligible weapon and variant for each weapon-combat role; range-only Active and ARO roles shall not use raw fallback for weapons missing a usable score row.
    Weapon-combat roles shall use a configurable maximum kill horizon, defaulting to three orders. They shall stop spending orders and accumulating wounds after either combatant reaches its effective VITA/STR limit, expose expected orders spent, calculate wounds per order from that expected cost, and use target kill probability for the configured probability score component. NWI shall add one effective wound, Dogged shall add a configurable probabilistic wound, and profiles with more than three terminal wounds shall retain their full wound capacity. Hidden Deployment shall never remove cover for active-turn attacks and shall remove cover only for the profile's first reactive attack at a configurable probability, defaulting to `1.0`; Camouflaged State alone shall not remove cover, and Nanoscreen shall prevent Hidden Deployment cover removal. Surprise Attack shall apply its opponent MOD only to the first Face-to-Face exchange. Triangulated Fire shall be used for a configurable fraction of valid active-turn uses, defaulting to `0.5`. Long/medium/short Active and ARO roles shall separately configure application probabilities for MSV, Albedo, Surprise Attack, Mimetism, Sixth Sense, Warhorse, and Combat Instinct, plus weighted encounter probabilities for MSV reducing Mimetism -3/-6, Warhorse negating BS Attack -3, Combat Instinct/MSV3 negating Surprise Attack -3, and Albedo -3/-6 penalizing MSV or Marksmanship attackers. Mutually exclusive alternatives shall total no more than one, actual target traits shall take precedence, and profile-attribute fights shall use the same rules. The scored profile shall have configurable Active/ARO out-of-cover and wrong-facing probabilities; Nanoscreen/Sapper shall force cover, wrong facing shall use PH Dodge with Dodge/Bangbomb MODs for the first exchange, and 360 Visor/Camouflage/Impersonation shall suppress wrong facing. Holoprojector/Holoecho and Berserk first-exchange use shall also be configurable. Generic all-weapon and unit-band outputs shall not add role-specific skill-matchup branches. Every fight simulation shall separately model an E/M weapon or ammunition meeting Warhorse or `Immunity [Isolated]`, defaulting to probability `1/12` Active and `1/10` ARO. The immune branch shall retain Face-to-Face cancellation but cause no wounds, states, or positive effect-dependent weapon score; actual Warhorse or Isolated immunity shall make the no-effect result deterministic.
    Numeric Transmutation or Transformation paired profiles shall be averaged after role scoring, weighted by the numeric threshold over the profile's VITA/STR capacity. For example, a 3 VITA/STR profile with `Transmutation [2]` shall use the stronger profile for `2/3` of each role score and the paired weaker profile for `1/3`; nonnumeric modes such as `Transmutation [Auto]`, `Transmutation [Hatching]`, or `Transmutation [WIP]` shall remain separate.

16A.1 Fireteam Glue shall use configurable profile-loadout role weights from `scoring_weights.json` `simulation_scores.role_weights.fireteam_glue`. It shall require at least one Fireteam entry, take the best non-additive type score from required normal Fireteam-table membership, wildcard glue, or Fireteam keywords, add a capped cost-efficiency score, and clamp the final role score to 10 by default.
    Repeater role checks shall count TinBot Repeater entries such as `TinBot (Repeater)`, while TinBot Firewall entries shall remain separate.
    TinBot Support shall score TinBot Firewall support as `Firewall -3` = 4 and `Firewall -6` = 10 by default.
16B. The smoke/eclipse order-weight command shall write `_output/weapon_analysis/smoke_eclipse_order_weights.parquet` and `_output/weapon_analysis/smoke_eclipse_order_weights.xlsx`. It shall estimate expected order cost to land two valid smoke/eclipse placements at 8, 16, 24, and 32 inches for Eclipse Grenades, Disco Baller, Smoke Grenades, and Smoke Grenade Launcher. It shall use BS or PH 11 as the baseline according to the weapon's roll attribute, then score BS/PH 12, 13, 14, and 15, BS Attack +1B, BS Attack +1SD or Fireteam access as +1 Special Die, BS Attack +1SD plus Fireteam access as +2 Special Dice, Triangulated Fire, and X-Visor. Non-Triangulated attack orders shall credit a 4-inch move before the attack; separate move-only orders shall count as 8 inches when moving closer makes the attack legal or lowers expected total order cost. Triangulated Fire shall be treated as a Long Skill: no move before the attack, no positive or negative range MODs, and weapon maximum range still applies. X-Visor shall remove negative range MODs for this order-cost model. The output shall include additive 0-10 weights normalized by mean order savings versus the BS/PH 11 baseline, with the best tested variable receiving 10, plus range-detail and assumptions sheets in the Excel workbook.
17. All firefight simulation paths shall apply X-Visor to negative range MODs by improving them by 3, so a `-6` range MOD becomes `-3` and a `-3` range MOD becomes `0`.
18. Exact Face to Face/firefight results shall be cached by a deterministic mechanics-only hash before rerolling or re-enumerating. The hash shall include roll counts, kept dice counts, Success Values, Special Dice, action type, profile save and durability fields, weapon save/damage traits, orders, wound bucket, and explicit rule-version descriptors for Criticals, cancellation, Special Dice retention, direct templates, and Critical Saving Rolls. It shall not include arbitrary scoring values, derived weapon scores, display names, or other non-mechanical analysis fields.
19. `all_weapons_scores.parquet` shall contain one row per `weapon_name`, including generated `Weapon Name [+1SD]` rows for selected non-direct-template, non-close-combat weapons and generated ARO-only `Weapon Name [suppressive]` rows for Suppressive Fire weapons. When the same weapon has multiple metadata modes, the scorer shall simulate every mode against every target and keep the best-scoring mode's metrics for that weapon-target pair before summarizing. Target-specific simulations shall be aggregated into `target_*` summary columns, and numeric result columns of the same metric type shall be averaged across targets. `orders`, `max_bucket`, `weapon_mode`, weapon-category JSON helper columns, reset/comms/debug bonus columns, disposable/trait bonus columns, `main_unit`, `main_profile_source`, `main_traits_json`, `main_can_fireteam`, `target_fireteam_rate`, `target_structure_rate`, `special_dice_assumed`, `special_dice_fallback_used`, and `weapon_display_name` shall remain raw simulation fields when needed and shall not be included in the summarized all-weapon score table. Score columns shall appear immediately after `weapon_name` in this order: `active_short_range_score`, `active_medium_range_score`, `active_long_range_score`, `active_best_score`, `active_overall_score`, `aro_short_range_score`, `aro_medium_range_score`, `aro_long_range_score`, `aro_best_score`, and `aro_overall_score`. Suppressive rows shall leave active score columns empty. Short range shall use 8 inches and direct-template weapons, plus range 0 for CC-only weapon modes; medium range shall use the best of 16 or 24 inches, and long range shall use 32 inches. `target_average_arm`, `target_average_bts`, and `target_average_wounds` shall be rounded to the nearest whole number. Final 1-10 score columns shall be rounded to the nearest `0.5`.
20. Batch weapon scorers shall default to a low exact-roll combination budget so full-dataset runs complete in practical time, while exposing `--exact-combination-budget` for callers that want more exact enumeration.
21. Batch weapon and unit shooting scores shall both use `all_weapon_scores.scoring_weights` for the raw metric blend and range-band weighting. Shared `weapon_scoring_weights` shall only control static weapon adjustments such as non-lethal and state effects, direct and impact template bonuses, built-in weapon trait adjustments for Suppressive Fire, Intuitive Attack, Speculative Attack, Targetless, and Silent, disposable and non-reloadable penalties, and custom weapon property or ammo adjustments. Default range-band weights shall value 8-inch performance less than 16, 24, 32, 40, 48, and 96 inch performance.
22. Weapon analysis configuration shall support top-level target definitions with non-empty `id`, display `label`, representative `weapon`, stat block, and optional base weight. It shall also support ordered weapon categories with exact weapon `name` matching, direct-template matching, impact-template matching, representative shooter stat blocks, and optional target-weight multipliers. Configured exact names shall be unique across categories. Multipliers may be general, active-turn only, or ARO-only and should use configured target IDs in the checked-in config. Output records shall include the primary category and all matching category labels, falling back to the configured `ok` category when no explicit matcher applies. The default categories shall include `long-range`, `long-range-aro`, `premium-aro`, `close-combat`, `premium-mid-range`, `sniper`, `pistols`, and `good` categories, plus an anti-armor active-weapon category that weights selected target IDs above base for AP Spitfire and MULTI Red Fury-style weapons.

Required weapon analysis output files:

```text
weapon_analysis/firefight_result.json
weapon_analysis/raw_simulations/all_weapon_analysis.parquet
weapon_analysis/raw_simulations/face_to_face_simulation.parquet
weapon_analysis/all_weapons_scores.parquet
weapon_analysis/unit_weapons_band_score_all.parquet
weapon_analysis/simulation_scores.parquet
```

The batch rating file shall include weapon identity, mode, ammunition, Burst, PS, Saving Roll attribute, target profile, distance, final Success Value, hit probability, expected wounds, and wound probability metrics.

### 6.7A Cost Analysis

The tool shall provide a cost-analysis command for estimating average points contributions from `unit_profiles.parquet` and comparing SWC against deterministic heuristics.

Functional requirements:

1. The cost-analysis command shall read `unit_profiles.parquet` and write Parquet outputs with matching Excel sidecars under `_output/cost_analysis` by default when the configured raw JSON folder is `_output`. When `optimal_fireteams.parquet` exists beside `unit_profiles.parquet`, the command shall attach the top scored Fireteam recommendation containing each exact unit option before point fitting.
2. Before point fitting, the model shall deduplicate repeated sectorial rows for the same unit/profile/option and exclude non-independent aggregate rows such as peripherals, pilots/operators, inactive symbiont states, transmutation secondary profiles, and G: Jumper proxy subprofiles.
3. The feature-estimate model shall be split into chassis and loadout stages. The chassis stage shall use a coarse type bucket (`HI`, `TAG`, `VH`, `REM`, or `LI/MI/SK/WB`), MOV, CC, BS, WIP, PH, ARM, BTS, VITA/STR, regular/irregular status, impetuous status, and any skill/equipment/weapon/loadout feature shared by every option in the same unit/profile family. The loadout stage shall estimate only option-specific deltas inside the same unit/profile family by comparing each option to that family's lowest-cost baseline option.
4. Loadout weapon features shall separate primary weapons, secondary weapons, baseline weapons, and ammunition traits. HMG, Spitfire, Missile Launcher, all Sniper Rifle variants, Feuerbach, Red Fury, HRMC, Heavy Rocket Launcher, and Portable Autocannon shall be primary cost drivers after stripping ammo and display modifiers. Panzerfaust, Blitzen, Pitcher, Drop Bears, Mines, D-Charges, Nanopulser, and Pulzar shall be secondary packages. Pistol, CC Weapon, PARA CC Weapon, Combi Rifle, and Rifle shall be treated as baseline weapons and not modeled as loadout add-ons.
5. The feature-estimate model shall estimate points contributions for chassis and loadout features including primary/secondary weapons, non-baseline skills, equipment, attributes, coarse type buckets, one-sided boolean flags, and the top valid Fireteam recommendation score for each exact unit option. It shall not use SWC as a points predictor.
6. The feature-estimate implementation shall use regularized least-squares fits so estimates account for features appearing together. Chassis features shall be fit from one baseline row per unit/profile family; loadout features shall be fit from within-family point deltas after shared family features have been promoted to `chassis:*` features. Exact option-item features such as `exact_weapon:*`, `skill:*`, and `equipment:*` shall be fit before broader backoff features such as weapon family, weapon role, ammo, skill role, skill level, and equipment role features; the broader features shall fit residual signal after exact option-item contributions.
7. The profile prediction output shall use a direct robust ridge model over the full visible point-feature set plus an intercept. The direct prediction model shall use capped extra training weight for low-cost profiles, shall include validated discount-context features for cheap trader durability, low-cost profiles without Fireteam access, and non-TAG/non-REM S4 vehicle contexts, shall use the same deduplicated modeled rows as the feature-estimate model, shall be evaluated with grouped validation views, and shall leave chassis/loadout and same-unit pairwise estimates available as diagnostic columns.
8. The feature-estimate output shall include feature kind, feature name, validated occurrence count, fit occurrence count, unique-ISC occurrence count, occurrence validation status, and average/low/medium/high estimated point contribution columns. Unique-ISC counts shall count each `isc` once for an internally scoped feature. The point model may keep `chassis:*` and `loadout:*` features separate for fitting, but `cost_feature_estimates.parquet` shall merge chassis/loadout entries for the same output feature and shall report configurable variant groups as a single row weighted by occurrence count. Weapon component rows such as `primary_weapon:*`, `weapon_family:*`, `weapon_role:*`, `weapon_trait:*`, and `ammo:*` shall not be displayed directly; public weapon feature estimates shall be displayed as `exact_weapon:<weapon name>` rows whose point contribution columns add the exact weapon, primary/secondary/generic weapon bucket, family, role, trait, and ammo contributions for that weapon. Public exact-weapon rows shall merge simple modifier variants such as `[+1B]`, `[+1SD]`, `[+2B]`, `[PS=X]`, `[Continuous Damage]`, `[ARM=0]`, and `[AP]` into their standard weapon, shall merge Shock wrappers into the non-Shock weapon, and shall merge AP Viral wrappers into the non-AP Viral weapon. Attribute hinge component rows such as `attribute:bs_above_10`, `attribute:cc_above_17`, and `attribute:vita_or_str_above_1` shall not be displayed directly; public attribute estimates shall be displayed as total level rows such as `attribute:BS13`, `attribute:CC21`, and `attribute:VITA/STR2`. Public MOV rows shall be emitted as observed `attribute:move_firstX` and `attribute:move_totalX` levels, not as `attribute:move_first` or `attribute:move_second`. Mimetism component rows such as `skill:Mimetism [-3]`, `skill_level:mimetism`, Mimetism package/quality-interaction rows, and `interaction:mimetism_level_wounds` shall not be displayed directly; public Mimetism estimates shall be displayed only as full-total `skill_level_flag:mimetism_3` and `skill_level_flag:mimetism_6` rows, using the same-unit full total when it is higher than the fitted coefficient total. Transmutation skill variants shall be bundled as `skill:Transmutation`, and `flag:two_phase` shall not be emitted. Merged non-weapon names shall join variant names with ` | `, for example `skill:BS Attack [AP | SR-2 | T2 | Continuous Damage]`. It shall not include learned SWC coefficients, raw attribute rows such as `attribute_raw:cc`, zero-valued public rows of kind `derived`, `equipment_role`, or `hacking_package`, or `weapon:+ CC Weapon`.
9. Internal validation, pairwise-delta, residual-pattern, and exception tables may be built for diagnostics, but the public writer shall remove stale diagnostic files and only export the required public cost-analysis files listed below.
10. The command shall allow a minimum feature occurrence threshold and regularization strength to be configured.
11. Attribute features shall be modeled as positive deltas above baselines, not raw values, except MOV which shall be modeled as level buckets. BS, CC, PH, and WIP shall use feature names `bs_above_10`, `cc_above_10`, `ph_above_10`, and `wip_above_10`, with additional high-stat hinge rows such as `bs_above_12` or `cc_above_18` used only for fitting and public level-total aggregation. VITA/STR shall use `vita_or_str_above_1`. MOV shall be converted from Army Builder centimetre-style values to inches before fitting, then emitted as `move_first4`, `move_first6`, `move_first8`, and observed total-MOV buckets from `move_total0`, `move_total6`, `move_total8`, `move_total10`, `move_total12`, `move_total14`, and `move_total16`. ARM shall use the feature name `arm`; BTS shall use `bts_plus_1`. Values at or below baseline shall not contribute an attribute feature.
12. Unit profile/options with `points = 0` shall be excluded from `cost_feature_estimates.parquet` and all cost exception files.
13. Features with 10 or fewer occurrences, plus explicit outliers such as SymbioMate, Inspiring Leadership, and Transmutation skill labels, shall not train coefficients and shall be emitted with `estimated_points = 0`. Rows containing those features shall be excluded from point fitting but still scored for exceptions using the learned non-rare features. Features with 11 to 30 occurrences shall be shrunk toward zero rather than taking raw fitted values.
14. Point coefficients for attributes, Impetuous status, equipment, weapons, weapon ammo, Fireteam score features, and skills shall be constrained to non-negative values, except bad-for-the-unit skills such as Frenzy, Aerial, Religious Troops, No Cover, Limited Cover, Vulnerability, Exrah, and low fixed-PH Dodge variants (`Dodge [PH=9]` through `Dodge [PH=13]`), which may be negative. Transmutation skill labels shall be treated as explicit zero-cost labels rather than positive-cost skills.
15. Ammo point features shall be emitted for AP, Shock, T2, Viral, E/M, DA, EXP, PARA, Stun, MULTI, and combinations such as AP+DA. A single weapon shall not double-count included ammo, for example Viral shall not also emit DA and Shock. Ammo features shall not be emitted for CC weapons, pistols, mines, D-Charges, or similar very low-cost/secondary weapons.
16. The feature-estimate output shall include average, low-cost-unit, medium-cost-unit, and high-cost-unit points contribution columns. It shall not include SWC, per-unit-type, observed mean-present, or mean-delta columns.
17. SWC prediction shall use deterministic rules instead of feature regression. The canonical rule list shall be `docs/swc_cost_heuristics.md`, and implementation tests shall fail when code-only legacy rules are reintroduced. The heuristic shall account for the TAG, premium weapon, good weapon, ok weapon, ok sniper, non-standard deployable, borderline weapon, high Martial Arts, vision-control, Mimetism, deployed, hidden, mobile, specialist, Minelayer, Irregular, hacking-device package, impersonation, operator, synchronized peripheral, and peripheral rules named there. REM good-weapon costs shall distinguish ARM 0-1 from ARM 2+, Heavy Rocket Launcher and Feuerbach shall use the generic `generic_premium_weapon_1_5` rule, MULTI and Plasma Sniper Rifles shall cost 1.5 SWC except LI Line Troops and REM Line Troops at 1 SWC, Irregular shall not discount the 1.5 SWC MULTI/Plasma Sniper context, K1 and T2 Sniper Rifles shall not be Ok Sniper Rifles, K1 Sniper Rifle shall cost 1 SWC, T2 Sniper Rifle shall cost 1 SWC at ARM 3+ or when the trooper is LI, and 0.5 SWC at ARM 0-2 on non-LI troopers, Red Fury on HI shall cost 1 SWC unless the HI/VH Red Fury Mobile BS Attack premium package, HI TacAware plus MSV package, Red Fury Continuous Damage package, or 3 VITA/STR package applies, HMG low-SWC context shall require exactly 1 VITA/STR, Martial Arts Level 5 shall cost 0.5 SWC only when paired with Camouflage or an FTO option name, low-cost LI Grenade Launcher plus hidden Borderline Weapon shall total 1 SWC, low-cost LI Grenade Launcher plus deployed Minelayer shall total 1 SWC, hidden Borderline Weapon plus non-standard mine Minelayer shall total 0.5 SWC through the hidden Borderline package, Hacking Device Minelayer plus non-standard mine shall total 0.5 SWC through the Hacking Device Minelayer package, non-standard mines shall not emit an independent SWC rule, deployed Minelayer plus infiltration specialist shall remain 0.5 SWC, deployed Minelayer plus non-standard deployables shall add no SWC, deployed Minelayer plus irregular mobile shall stack to 1 SWC, generic `generic_premium_weapon_1_5` shall not receive an Irregular discount, AP Sniper Rifle with the Irregular discount shall remain 0.5 SWC, Missile Launcher plus Minelayer plus Hidden shall be 2 SWC, hidden Spitfire shall be 1 SWC unless also Deployed, TAG HRMC shall be 2 SWC only at ARM 8 or higher and otherwise 1.5 SWC, TAG MULTI HMG with ARM 8 or higher shall be 2 SWC only when Lieutenant and 1.5 SWC otherwise, Operator rows with a parent unit shall predict 0 SWC, and Category Others with Peripheral [Synchronized] shall predict 0 SWC. Rules not listed there shall not contribute SWC.
18. SWC predicted values shall not be negative. Unit profile/options with negative actual SWC shall be retained in internal SWC exception diagnostics and flagged as under-expected SWC exceptions when their residual crosses the exception threshold.
19. When a loadout grants peripherals, SWC prediction shall use the higher of the controller SWC or the highest peripheral SWC, not the sum. REM peripherals with any Heavy Machine Gun type shall apply a `-0.5` adjustment to that peripheral weapon SWC before the higher-of comparison.
20. Cost feature merge groups shall be configurable with `cost_feature_merge_groups`, a JSON array of non-empty string arrays. Patterns are unscoped feature keys such as `skill:Combat Jump` or prefix wildcards such as `skill:Combat Jump*`.

Required cost-analysis output files:

```text
cost_analysis/cost_feature_estimates.parquet
cost_analysis/cost_feature_estimates.xlsx
cost_analysis/unit_cost_profile_predictions.parquet
cost_analysis/unit_cost_profile_predictions.xlsx
```

### 6.8 Output Compatibility

The Python tool shall write files compatible with the existing project's `resources` folder.

Required output paths for N5:

```text
resources/metadata_n5.json
resources/{sectorial_or_faction_id}.json
```

Output requirements:

1. Use UTF-8 encoding.
2. Write atomically:
   - Download to a temporary file in the same directory.
   - Validate JSON.
   - Replace the target file only after validation succeeds.
3. Create the output directory if it does not exist.
4. Preserve existing files when a download or validation fails.
5. Produce deterministic formatting when `--pretty` is enabled:
   - 2-space indentation.
   - Stable key order only if explicitly requested by a future option.
6. Numeric floating-point columns in Parquet and Excel table outputs shall be rounded to at most two decimal places before writing.

### 6.9 Validation

The tool shall validate downloaded files before replacing existing files.

Metadata validation shall check:

1. File is valid JSON.
2. Top-level object is a JSON object.
3. Required top-level keys exist.
4. `factions` is a non-empty list.

Unit-list validation shall check:

1. File is valid JSON.
2. Top-level object is a JSON object.
3. `version` exists and is a string.
4. `units` exists and is a list.
5. `filters` exists and is an object.

The tool should report warnings, not hard failures, for optional fields missing from an otherwise valid file.

### 6.9 Logging And Reporting

The CLI shall print concise progress output:

```text
Downloading metadata: resources/metadata_n5.json
Downloading units 101 PanOceania: resources/101.json
...
Updated 47 files. Failed 0 files.
```

The tool shall return process exit codes:

1. `0` for success.
2. `1` for one or more failed downloads or validation failures.
3. `2` for invalid CLI usage or configuration.

A verbose mode should be available:

```powershell
python -m infinity_army_tools_python update --verbose
```

Verbose mode shall include request attempts, retry delays, and validation details.

### 6.10 Configuration

The tool shall keep endpoint and header defaults centralized and shall allow runtime configuration from JSON.

Proposed defaults:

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

`json_output_dir` and `parquet_output_dir` may be relative to the config file location or absolute paths. CLI path options shall override configured directories for a single command. `weapon_scoring_weights`, `fireteam_score_weights`, and `fireteam_category_caps` may override any subset of the default weight or cap keys. `fireteam_score_weights_path` may point to a separate flat or structured Fireteam scoring JSON file; `score-fireteams --fireteam-score-weights-file` may override it for a single run. `weapon_scoring_weights` may also include optional `trait:<property name>` and `ammo:<ammunition name>` keys for specific weapon property or ammunition adjustments. Raw weapon-score blend weights such as `wounds_per_order` and range weights such as `range_band_24` belong under `all_weapon_scores.scoring_weights` in `scoring_weights.json`, which is shared by all-weapon and unit-band scoring. Simulation weapon-combat result blends shall live under the matching `simulation_scores.role_weights.<role_key>` entry; simulator-specific hacking, specialist, profile-attribute, and Fireteam weights shall remain in their dedicated JSON files.

### 6.11 Error Handling

The tool shall fail clearly and preserve prior data when:

1. The API is unreachable.
2. The API rejects a request because required headers are missing or invalid.
3. A response is not valid JSON.
4. A response has valid JSON but does not match the required shape.
5. The output directory cannot be created.
6. The target file cannot be written or replaced.

The tool shall continue downloading remaining unit files if one faction or sectorial fails, then report all failures at the end.

Metadata failure shall stop `update`, because unit target discovery depends on metadata unless the user explicitly selects fallback-only mode.

### 6.12 Testing Requirements

The Python project shall include automated tests.

Required unit tests:

1. API client sends the required `Origin` and `Referer` headers.
2. Metadata URL is constructed correctly.
3. Unit URL is constructed correctly for a sample ID.
4. Metadata validation accepts a valid fixture.
5. Metadata validation rejects missing required keys.
6. Unit validation accepts a valid fixture.
7. Unit validation rejects missing `version`, `units`, or `filters`.
8. Atomic write does not replace an existing file when validation fails.
9. Target discovery can use metadata.
10. Target discovery can fall back to checked-in IDs.

Required integration tests:

1. Mock HTTP server returns metadata and two unit files; `update` writes expected files.
2. Mock HTTP server verifies required headers.
3. Retry behavior succeeds after transient failures.
4. Partial unit failure returns exit code `1` and preserves successful downloads.

Live API tests should be optional and disabled by default.

Analysis tests shall include fixtures that cover:

1. A profile with multiple weapons.
2. A weapon with a mode or ammunition variant.
3. A skill with `extra` values.
4. A profile or option with a peripheral.
5. A sectorial with fireteam data or relation data.
6. A loadout that requires another unit, controller, pilot, servant, synchronized profile, or peripheral where that relation appears in source JSON.
7. Stable Parquet schema generation when a previously unseen weapon, skill, or equipment item appears.

### 6.13 Packaging Requirements

The project should use a modern Python package layout:

```text
pyproject.toml
src/
  infinity_army_tools_python/
    __init__.py
    __main__.py
    cli.py
    api.py
    analysis.py
    app_config.py
    config.py
    discovery.py
    json_io.py
    normalize.py
    parquet_io.py
    pipeline.py
    validation.py
tests/
```

Recommended dependencies:

1. `httpx` for HTTP requests.
2. `pandas` for dataframe construction and analysis.
3. `pyarrow` for Parquet output.
4. `typer` or `argparse` for CLI.
5. `pytest` for tests.
6. `pytest-cov` for coverage.
7. `respx` or a local HTTP mock server for HTTP tests if using `httpx`.

The tool should support Python 3.11 or newer.

### 6.14 Performance Requirements

The tool shall:

1. Complete a full N5 update in a reasonable time for all current targets.
2. Use bounded concurrency for unit downloads.
3. Default to conservative concurrency, proposed as 4 concurrent requests.
4. Allow sequential mode if concurrency causes API throttling.

The tool shall not use unbounded parallel requests.

### 6.15 Security And Compliance Requirements

The tool shall:

1. Use HTTPS endpoints only.
2. Avoid storing credentials.
3. Avoid scraping browser pages when API endpoints are available.
4. Make it clear in documentation that data comes from Corvus Belli's public Army API.
5. Respect API throttling responses and retry responsibly.

## 7. Proposed Architecture

### 7.1 Modules

`api.py`

- Owns HTTP session setup.
- Adds required headers.
- Implements retry behavior.
- Exposes `get_metadata()` and `get_units(target_id)`.

`discovery.py`

- Reads metadata.
- Extracts N5 faction and sectorial targets.
- Merges discovered targets with fallback targets when configured.

`validation.py`

- Validates metadata JSON.
- Validates unit-list JSON.
- Returns structured validation results.

`writer.py`

- Performs atomic writes.
- Controls compact or pretty JSON output.

`cli.py`

- Parses command-line arguments.
- Orchestrates update flows.
- Produces user-facing progress and exit codes.

`config.py`

- Stores endpoint constants, required headers, default output filenames, and fallback target IDs.

`analysis.py`

- Builds the derived `unit_profiles` dataframe from raw JSON.
- Owns column naming rules for stable scalar columns and JSON-string relationship columns.
- Keeps weapon, skill, equipment, peripheral, fireteam, and relation logic testable outside CLI code.

`fireteams.py`

- Parses sectorial `fireteamChart` payloads into typed Fireteam limits, tables, rules, and wildcard rows.
- Builds or rejects a concrete Fireteam roster from chart rules, sectorial type limits, FTO restrictions, unit minima/maxima, required rows, wildcard rows, and ineligible Trooper states.
- Builds scored optimal Fireteam recommendations from `unit_profiles.parquet` rows and writes `optimal_fireteams.parquet` plus `optimal_fireteams.xlsx`.
- Returns member-to-chart-row matches and bonus identity groups for Fireteam scoring.

### 7.2 Data Flow

```mermaid
flowchart TD
    CLI["CLI command"] --> MetadataRequest["Download metadata_n5.json"]
    MetadataRequest --> MetadataValidate["Validate metadata"]
    MetadataValidate --> MetadataWrite["Atomic write metadata_n5.json"]
    MetadataValidate --> DiscoverTargets["Discover faction and sectorial IDs"]
    DiscoverTargets --> UnitRequests["Download /army/units/en/{id}"]
    UnitRequests --> UnitValidate["Validate each unit JSON"]
    UnitValidate --> UnitWrite["Atomic write resources/{id}.json"]
    UnitWrite --> Summary["Print summary and exit code"]
    UnitWrite --> BuildParquet["Build unit_profiles.parquet"]
    BuildParquet --> Analysis["Profile/loadout analysis dataframe"]
```

## 8. Acceptance Criteria

The Python tool shall be considered complete for version 1 when:

1. Running `python -m infinity_army_tools_python update --output-dir resources` downloads N5 metadata and unit JSON files.
2. The request headers include `Origin: https://infinityuniverse.com`.
3. The request headers include `Referer: https://infinityuniverse.com/army/infinity`.
4. `resources/metadata_n5.json` is valid JSON and contains the required metadata keys.
5. Each downloaded `resources/{id}.json` is valid JSON and contains `version`, `units`, and `filters`.
6. Failed downloads do not corrupt or delete existing resource files.
7. `python -m infinity_army_tools_python validate --output-dir resources` validates existing output files.
8. Automated tests cover headers, validation, target discovery, retries, and atomic writes.
9. `build-parquet` writes the single `unit_profiles.parquet` analysis dataframe and matching `unit_profiles.xlsx` sidecar.
10. Analysis outputs can answer weapon, skill, faction/sectorial, peripheral, fireteam, and option-requirement queries without reparsing raw JSON.
11. Documentation explains the commands, endpoints, output files, and scope limitations.

## 9. Open Questions

1. Should version 1 include all IDs listed in the current `resources` folder, or strictly only IDs discovered from current N5 metadata?
2. Should existing CodeOne files remain untouched but unsupported, or should the Python tool provide a hidden experimental CodeOne option?
3. Should JSON output preserve the exact compact API response bytes, or should it always reserialize through Python's JSON module after validation?
4. Should the fallback target list include currently commented-out sectorials from the old Java enum if the files exist in `resources`?
5. Which API fields are the authoritative source for "must buy with", servant, synchronized, pilot, controller, and other relation semantics across all current unit files?

## 10. Initial Implementation Milestones

1. Create Python package skeleton and CLI.
2. Implement API client with required headers and retries.
3. Implement metadata download and validation.
4. Implement target discovery with fallback IDs.
5. Implement unit downloads and validation.
6. Implement atomic writer.
7. Implement single-file Parquet output.
8. Implement the profile/loadout analysis dataframe.
9. Add tests and fixtures.
10. Add user documentation.
11. Run a full update against the live API and compare output structure with existing `resources`.
