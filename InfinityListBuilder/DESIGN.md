# InfinityListBuilder — Product and Technical Design

Status: proposed design, 2026-12-10. Scope: a personal, web-based, modular Infinity army-list assistant with authoritative backend logic. This document specifies the product; it does not implement it or alter the existing tactical catalogs.

## 1. Product vision

Infinity Army is primarily a profile-based list editor. InfinityListBuilder should instead help the player decide **what battlefield packages to buy, why they belong together, and whether the resulting army has a coherent plan**. It should use the player's existing faction research, Fireteam recommendations, inventory and list-building preferences rather than producing generic lists from scratch.

The primary workflow is guided manual construction. The user remains in control of the Lieutenant, main attack pieces, Fireteam assignments, individual profiles and trade-offs. The application makes legal options easy to find, highlights useful combinations, and continuously evaluates the evolving list. It must not force every tactical category to be filled or optimize a single opaque list-quality score.

### Goals

- Start with Command and Cheerleaders slots, then freely add optional, repeatable role-based blocks.
- Select solo pieces, recommended Fireteams or non-Fireteam packages; group Fireteam alternatives around a key unit/profile rather than presenting hundreds of flat entries.
- Expand or customize a block with additions, removals, individual-trooper transfers, substitutions and legal formation changes. Move purchased troopers between blocks and Combat Groups without buying them again. Suggest slight upgrades/downgrades of individual profiles or similar units to spend remaining points/SWC or free budget while retaining the block's purpose.
- Recalculate costs, availability, Fireteam bonuses, orders, combat groups, capability coverage and recommendations after every change.
- Explain weaknesses and opportunities in actionable terms; distinguish legal constraints from personal preferences and tactical judgments.
- Keep roster and tactical catalog revisions traceable; save, compare and export lists.
- Support Vanilla as well as sectorials without assuming that their rules and available capabilities are identical.

Non-goals for the first release: complete automatic army optimization, a battle simulator, exhaustive Fireteam permutation catalog, live official Army synchronization, tournament win prediction, map/terrain simulation, or public multi-user hosting.

## 2. Existing repository sources and integration

Read [repository guidance](../AGENTS.md), [project guidance](AGENTS.md), [modular template](../notes/modular-list-building-template.md), [learning decisions](../notes/FT-listbuilding-learning.md), [sectorial reference design](../sectorials/REFERENCE_DESIGN.md), and [rules baseline](../rules/README.md) before implementing.

| Source | Purpose and precedence |
| --- | --- |
| `sectorials/<parent>/<slug>.md` | Roster, exact profiles, AVA, canonical Fireteam chart, source revisions and explicit overrides; canonical chart wins over reverse index. |
| `rules/` | Rules semantics; versioned N5.3/FAQ overrides win over older reference copies. |
| Exact pinned Army backup JSON and pinned InfinityDB | Audit shared/base skills, loadout identity and chart normalization in accordance with repository guidance. Never silently replace pinned sources with live data. |
| `notes/factions/<FactionFolder>/list-building/list-building-blocks.json` | Executable configuration authority for audited factions. Contains exact profile references, variants, roles, grades and status. |
| `notes/factions/<FactionFolder>/list-building/list-building-blocks.md` | Tactical rationale, historical evidence and fallback for unresolved definitions during the initial conversion. |
| `notes/factions/<FactionFolder>/list-building/` | Discover split catalogs as they are populated; support legacy root-level catalogs and older `fireteams/` locations for other factions, without inferring entries from empty folders. |
| Faction Fireteam guides, unit analyses and list-building notes | Tactical explanations, solo candidates and supplementary evidence, subject to catalog/learning decisions. |
| `notes/FT-listbuilding-learning.md` | Latest applicable user-confirmed preferences supersede older tactical recommendations, not official legality. |
| `notes/sectorial-capability-access-matrix-n5-3.md` | Availability and vocabulary of tactical answers, including turn-0 versus projected networks. |
| `inventory/` and faction inventory notes | Optional ownership and proxy filter, independent of game legality. |

The [Kestrel catalog](../notes/factions/Kestrel/list-building/list-building-blocks.md) and [Military Orders catalog](../notes/factions/MO/list-building/list-building-blocks.md) now reside in their faction `list-building/` directories; their former `fireteams/` directories have been removed. The respective `kestrel-fireteams.md` and `military-orders-fireteams.md` guides remain at faction root. The import layer must accept the current locations, legacy catalogs and later split files while preserving stable IDs and avoiding duplicate imports; navigation pointers are not catalogs. Other factions may have a guide, only a roster, or incomplete recommendations.

The local rules baseline is N5.3 + N5 FAQ v0.1. Both MO and Kestrel references are current against their respective pinned sources; Kestrel was reconciled against November `7.26329.478` and the December 10 Army screenshots. A partial/stale roster is not silently treated as fully verified. Track provenance at record/field level where overrides differ from the baseline.

## 3. User experience

### 3.1 New list and configuration

Choose army/sectorial, game format, points limit, mission (or all-comers), optional opponent/matchup and list name. Standard 300 points / 6 SWC / 15 troop slots with group capacities from the applicable rules is a convenient initial preset, not a universal hardcoded rule. Load faction-specific constraints and available formations; indicate source revision and data completeness.

Start with:
- One Command placeholder for the legal Lieutenant arrangement. It can be populated by a solo LT, a command package, or an active Fireteam containing the LT.
- One Cheerleaders placeholder in Group 1. This is an optional visual slot, not a required purchase; it can remain empty or be removed if other blocks already generate enough Orders. A user-approved catalog default is the exception: Steel Phalanx starts with `SPH-CH-03:base` (34 points, 0 SWC, five slots) exactly once when creating a new standard draft. Its purchases are editable/removable. Initial compatible miniature assignments are saved at revision zero. Imports, duplicates, history navigation, reopening and isolated analysis drafts must not instantiate defaults.
- An empty workspace for other blocks. Group 2 is available when supported by the format, with an optional second Cheerleaders placeholder offered when opened.

The user can begin with the primary attacker instead of filling Command first. Selecting an offensive LT in another category should populate or convert the Command block, preserving the offensive role and the actual trooper instance. There must be exactly one Command block in a complete list, with the legal LT arrangement; no duplicate LT purchase.

### 3.2 Main workspace

Desktop-first responsive layout; the same functions should remain accessible on smaller displays.

```text
 Military Orders | 300 pts | All-comers | Save | Compare | Export
 Points  .../300   SWC .../6    Slots .../15    Core ...   Haris ...
 ------------------------------------------------------------------
 GROUP 1   Slots .../limit   Regular ... | Restricted ...
   [Command]            Choose LT / package
   [Cheerleaders]       Add cheap Regular orders (optional)
   [Primary gunfighter] Key unit: ... | Solo / Duo / Haris / Core
   [+ Add block]        [Move / reorder / duplicate / remove]
 GROUP 2   Slots .../limit   Regular ... | Restricted ...
   [Cheerleaders]       Optional
   [+ Add block]
 ------------------------------------------------------------------
 Side panel: selected block editor or list diagnostics
 Coverage: Specialists | ARO | Anti-heavy | Vision | Network | ...
 Recommendations: ranked, legal next actions and expected deltas
```

Persistent totals include points used/remaining, SWC spent and adjusted allowance, troop slots, each group capacity, and Fireteam allowance usage including named/special formations. Show uncapped allowances as counts rather than artificial limits. The block card displays name, primary/secondary roles, rating, members, formation/family/level, points, SWC, slots, Orders, important tags and warnings. Expand for exact profiles and rationale.

Controls: add/remove/reorder, collapse, change role, switch profile, move whole block between groups, clone subject to limits, lock block/member, undo/redo. Each purchased trooper also has its own remove, detach, move-to-block and move-to-group actions (see Section 3.2.1), plus Upgrade slightly and Downgrade slightly when suitable alternatives exist (see Section 8.4). Empty placeholders cost nothing. Moving a whole Fireteam moves every member together; an explicit individual-trooper transfer first resolves any affected Fireteam membership. Never silently split a team to fit group capacity. A group change that would be invalid must explain why.

### 3.2.1 Individual trooper editing and transfers

Blocks are editable organizational units, not immutable bundles. The player can edit any individual purchased member, including base members of curated blocks, rather than having to delete and repurchase the entire package. A modified configuration may become a custom block; preserve the original catalog reference for provenance, but do not retain a reviewed grade as though it still applied unchanged.

Expose the following actions on each member row (e.g. a context menu):

| Action | Result |
| --- | --- |
| Remove from army | Delete only the selected trooper and any legally inseparable attachments, after showing effects on the block, Fireteam and list. Refund its actual points/SWC/slots and recalculate Orders and dependencies. |
| Detach / make independent | Remove the member from its current block/Fireteam while retaining the purchased profile in the same Combat Group, as a solo block or independent non-FT member. |
| Move to another block | Transfer the existing trooper instance to a chosen compatible existing block, or create a new block of a chosen category. The destination group is explicit. Moving a member into a block is not automatically a Fireteam join. |
| Move to Group 1 / Group 2 (or other supported group) | Transfer the trooper to the selected group. By default reuse the source block's primary category in that group, e.g. move a Cheerleader from Group 1 to the Cheerleaders block in Group 2. If no suitable block exists, offer to create one of the same category. |
| Move whole block | Retain the existing whole-block action; an intact Fireteam moves together with all its members. |

For a quick group transfer, prefer a compatible existing same-category non-FT block in the destination group. If more than one destination is suitable, let the player choose; if the only same-category block is a Fireteam, offer a new independent block by default or an explicit legal join preview. The player may override the default category/destination. Optional drag-and-drop may use the same backend commands, but menu actions must be sufficient for the MVP.

A pure transfer preserves the exact profile, trooper instance ID, total army points, SWC, slots, AVA usage and any assigned miniature. Recompute group-specific Order generation and conditional effects, capability distribution, source and destination roles, Fireteam allowances and levels, and tactical diagnostics. Do not duplicate a member, add a replacement escort, or charge the transferred profile a second time. The source block may remain partially populated or become a custom block; remove empty optional blocks or keep an explicit empty placeholder. If the key unit leaves, ask the player to choose a new anchor, recategorize the remaining package, or keep it as a custom block. The single Command block follows the legal Lieutenant arrangement; moving an LT may relocate or reconfigure that existing Command block, never create a second one. Removing the LT leaves an incomplete draft with the Command placeholder and a clear missing-LT diagnostic.

#### Fireteam-aware transfer behavior

A block and a Fireteam are distinct: moving a trooper between blocks does not silently add it to a Fireteam, and no Fireteam may span Combat Groups. When a member is removed from a linked configuration, preview the source team with its remaining members. If it is still a legal planned formation of the selected type, allow retaining it with recalculated bonuses. Otherwise offer explicit legal alternatives: choose another allowed formation (with allowance checks), dissolve the team and retain the remaining purchased members independently, or choose a compatible replacement member in the same atomic edit. A one-member remainder cannot remain a Fireteam. Do not automatically convert a reduced Haris to a Duo or delete the remaining troopers. When the destination is a Fireteam, require explicit membership selection and validate the final composition against its canonical chart. Preserve the ability to move a whole intact team instead.

Preview any changes to formation/type, key unit, command effects, required members, attached entities, locked members, restricted Orders, group capacity and capability dependencies before confirming. Controller/Peripheral and other inseparable relationships move or are removed together where required by the applicable rules. If a proposed edit violates a hard rule or requires an unresolved choice, do not commit it; show the reason and legal alternatives. All confirmed changes are a single undoable transaction. These are pre-game army construction edits, not in-game Combat Group transfers or Fireteam reformation actions.

### 3.3 Block categories

Use the shared template's names and vocabulary, allowing UI synonyms such as Active gunfighting for Primary gunfighter.

| Category | Typical selection |
| --- | --- |
| Command | LT, decoy, CoC, command Fireteam; exactly one completed arrangement |
| Chain of Command | Optional independent succession insurance or protected support/defensive Fireteam |
| Cheerleaders | Cheap Regular troops, flashbots, economical order modules; zero or more |
| Primary gunfighter | Apex/value active shooter, offensive Fireteam, TAG or VH |
| Secondary gunfighter | Independent backup, counterattack, complementary range band |
| ARO | Long-range reactive piece, TR REM, hidden threat, defensive Fireteam |
| Midfield defense / speed bumps | Camo, Minelayers, forward defenders |
| Specialist | Fast, durable, infiltrating, airborne or inexpensive scorer |
| Recovery | Doctor, Engineer, Paramedic, legal Servant support |
| Airborne | Combat Jump or Parachutist attacker/specialist |
| Assassin | Hidden, Impersonator or deep DZ attacker |
| Hacking | HD/HD+/KHD and cyber-defense packages |
| Network projection | Repeaters, Pitchers, deployable/mobile network (only where faction catalog enables it) |
| Assault / Warband | Close assault, template trading, smoke, CC |
| Indirect fire | Guided or other indirect attack package |
| Combat support | EVO, REMDriver, Sensor, visibility control, other enablers |

Except Command, categories are optional and repeatable. Per the latest universal template, DZ defense and Mission control are capability tags rather than selectable block categories; dedicated Network projection blocks are faction-specific. A block can appear under several categories for discovery, but is selected once and can cover multiple roles. The summary should show a role as fulfilled by an existing block, not encourage buying another merely because no separately labeled block exists.

Mission control is not a selectable block category for now; retain objective scoring and zone-control capability tracking. Kestrel uses DZ defense and network projection as capability tags rather than standalone selectable categories. CoC blocks are optional command insurance, not additional Lieutenant arrangements.

### 3.4 Selection flow: key unit first

1. Choose a block category.
2. Show available key units and role-appropriate profiles with a compact summary: price range, top available grade, distinctive roles, viable formations and remaining AVA. For packages without one natural anchor (e.g. cheerleader group), show named package families instead.
3. Choose a key unit, then a relevant loadout or browse its profile variants. A key unit is a tactical anchor/search index, not necessarily a mandatory chart anchor or designated in-game Fireteam Leader.
4. Show Solo, Duo, Haris, Core and any supported named formations as filters. Show only relevant tabs or explain why a formation is unavailable. Solo is a first-class option, including when the unit is commonly linked.
5. Display curated configurations grouped by purpose and ranked within the relevant profile/role. Each shows its current affordability, legality, member list, FT level, capability additions, limitations and contextual fit.
6. Select a base variant and optionally customize its members. Preview the **full** resulting costs and bonuses and the incremental changes from the current selection before applying.
7. Add the selected concrete block to a group, re-evaluating the entire list.

Search by unit name, weapon/loadout, role, tags (e.g. MSV2, Firewall, Doctor, Pitcher), points/SWC/slot range, movement, FT type/level, ownership, status or rating. Default to approved recommendations only. Offer a separate legal-only/manual mode for uncataloged options and an explicit opt-in filter for tentative, conditional or situational choices with reasons. Rejected/superseded examples are not normal selectable recommendations; their historical evidence remains accessible. Do not equate legal with recommended.

One canonical configuration can be indexed under multiple anchors. For example, the MO Joan/De Fersen package can be discovered from either Joan or De Fersen. Selecting it is one purchase, and its canonical ID remains the same. Allow explicit cross-references rather than duplicate entries or merging configurations merely because their display names match.

### 3.5 Example interaction: Military Orders

The following is an illustration from the committed catalogs, not a fresh profile or legality audit.

| Key unit / choice | Catalog example | Cost / formation |
| --- | --- | --- |
| Joan v2 LT | Solo alternative, with personal Order implications | 45/1; solo |
| Joan v2 LT | MO-FT-14: Hospitaller Doctor | 75/1 Crusade Duo FT2 |
| Joan v2 LT | MO-FT-13: Infirmarer BSG Doctor, conditional FT1 value | 62/1 Velox Duo FT1 |
| Joan v2 LT | MO-FT-11: Hospitaller Doctor + Santiago KHD | 106/1 Crusade Haris or Core FT2 |
| Joan v2 LT | MO-FT-12: De Fersen HD MULTI Rifle + Hospitaller TinBot | 114/1.5 Crusade Haris or Core FT3 |

When Joan is already selected, an upgrade replaces her existing block rather than purchasing her again. The assistant can suggest additional escorts or alternate command configurations, but should show command exposure, Order restrictions, cost and mobility implications. Another distinct example: the MO Crosier HMG/Paramedic/Blitzen three-body Core is the base (49/1, FT3); one or two eligible additional Combi bodies may raise its level to FT4/FT5 with their associated costs. More members are not automatically better.

### 3.6 Fireteam customization and extension

Offer curated variants first, then legal extensions evaluated by the backend:
- Switch exact loadouts, substitute permitted escorts, add/remove optional members, and change team family/type when actually supported.
- Show resulting FT level and exact bonuses, not just member count. A three-body FT2 is not FT3.
- Explicitly choose Haris or Core when the same members are legal in either. A team type is not inferred solely from number of members; a compact Core is valid where its rules permit. A Duo-to-Haris/Core upgrade is a list-edit transaction that releases/consumes the relevant allowances and checks the final configuration.
- Show compatible additions with incremental points, SWC, slots, Orders, tags, range/mobility, FT bonus change and the opportunity cost of consuming a scarce Core/Haris allowance.
- Do not assume every legal Duo can become a Haris, or that every Wildcard can satisfy a required native anchor.
- Validate exact FTO/profile restrictions, Counts-as per family, min/max/required members, special rules, unique troops and group membership for every candidate.
- An unreviewed generated variant has an estimated or no grade, with provenance; do not inherit a reviewed rating unchanged after changing members.
- Allow conversion to solo pieces or independent packages where legal; distinguish editing a planned list from in-game team cancellation and reformation.
- Prefer compact teams if they deliver the intended role. Apply the existing preference for FT2 minimum on newly recommended three-or-more-member teams as a recommendation filter, not official illegality. FT1 Duos remain useful when cataloged incremental capabilities justify them.

### 3.7 Live recommendations

Place short, contextual messages near the affected selection and in a next-actions panel. Examples:
- An expensive TAG without recovery may benefit from a compatible Engineer and reach-appropriate support.
- A Hacker without a network may benefit from Pitcher or Repeater; distinguish native from projected/conditional reach.
- Normal Smoke plus suitable MSV may enable smoke shooting; Eclipse/Disco cannot be substituted for normal Smoke in that synergy.
- An advancing HI team can benefit from Firewall, recovery and complementary range/vision tools; a stationary long-range ARO partner may instead conflict with its movement plan.
- An active LT who needs personal LT Orders may work better solo. Show the documented Fireteam integrity consequence of spending a personal LT Order.
- A Strategos-converted LT Order does not also need NCO to spend that same resource.
- A list with two premium active teams in different groups needs enough flexible Orders in each. Do not recommend more gunfighters merely because points remain.

Suggest specific compatible block/profile choices, not just generic advice. A suggestion includes reason, related providers, cost/slot/FT delta, predicted improvement and trade-off. Show existing providers if a synergy is already satisfied. Allow dismiss/mark intentional and retain the rationale on a saved list. Avoid repeating equivalent warnings across multiple roles.

## 4. Backend domain model and data contract

All calculation, eligibility, validation, ranking and analysis belong to the backend. The frontend renders the backend's state and issues editing commands. Backend logic is deterministic and testable without a browser.

| Entity | Important fields |
| --- | --- |
| Ruleset / Format | version, points/SWC formula, troop/group limits, group count, special modes, mission overrides |
| Army / RosterRevision | faction/sectorial ID and slug, roster source pins, local commit, current/partial/stale status, available profiles, FT chart, capability access |
| Unit / Profile | army/unit/profile-group/option identifiers, exact statline, base and option skills/equipment, weapons, AVA scope, cost, signed SWC, slot/order semantics, LT/FTO flags, ownership-independent |
| FireteamDefinition | stable family ID, supported types, chart allowance buckets, required/min/max/eligible members, profile restrictions, Wildcards, Counts-as, special conditions, bonus rules |
| BlockTemplate | stable ID, title, primary/secondary roles, key unit/profile references, base members, permitted types, optional additions/substitutions, purpose, grade/rank and scope, tags/relationships, recommendation status, notes/evidence/source |
| ConcreteBlock | list-local ID, template/variant reference or custom, member instance IDs, primary role, group preference, actual team reference or none, user locks and notes |
| TrooperInstance | unique list-local ID, exact roster profile, combat group, parent/controller links, flags and source revision |
| FireteamInstance | unique list-local ID, definition/family, chosen type, member instance IDs, calculated level and bonuses |
| CapabilityProvider | tag and parameters, providing trooper/team IDs, inherent/conditional/derived, scope, usable conditions, dependency IDs |
| RelationshipRule | ID, kind, applicability predicates, target block/profile/tag, condition, severity, explanation and evidence |
| ArmyList | schema version, roster/rules/catalog snapshot, format/mission, groups, purchased instances, blocks, teams, intentional omissions, notes and history |
| Diagnostic / Candidate | code, severity, message, relevant entities, sources, proposed edit, resulting legality and budget/coverage deltas |

Trooper instances are the sole source of purchased points, SWC, slot usage and order generation. Each purchased instance has one owning concrete block for editing and display; it may have multiple functional roles and be referenced by other blocks as a prerequisite without a second purchase. Block ownership, Combat Group assignment and Fireteam membership are separate relationships. An individual transfer changes ownership and, if requested, group and/or explicit Fireteam membership while preserving the original instance and profile. Recompute affected block configuration status, anchor, dependencies and collection assignment availability. A trooper cannot be assigned to two Fireteams or two groups at once. Deleting a block must not accidentally delete another block's referenced prerequisite without re-evaluating it. Distinguish list slots, physical bodies, pilots/ancillary entities, Peripherals and actual order generators.

Use stable composite identities, not names or row positions. Catalog shorthand such as unit/option ID must resolve unambiguously to an army-specific profile group and option. Retain original source identifiers when normalizing. Use integer scaled SWC (or exact decimal) rather than binary float arithmetic; apply signed bonuses according to the source convention and keep expenditure separate from allowance. Tags must have a canonical identifier and parameters, with aliases for display/search; never copy a tag from a different loadout just because its unit name matches.

### 4.1 Import and maintenance

Use the versioned JSON catalogs as the editable authority for executable MO, Kestrel, NCA, TAK, Caledonia, Steel Phalanx and White Company definitions; executable integration is separate from full release acceptance. Thirty-one further JSON catalogs are registered provisionally through the [expansion registry](backend/expansion.py); see [scope and evidence](EXPANSION.md). See the [catalog schema](schemas/block-catalog.schema.json), [block template](data/block-catalog.template.json), [unit/profile template](data/unit-profile.template.json) and [format documentation](data/README.md). Markdown supplies tactical rationale, historical evidence and migration material. See the [current acceptance status](IMPLEMENTATION_STATUS.md) before claiming complete validation. Resolve profile facts from pinned Army data and documented local corrections. Build the runtime snapshot offline and keep generated artifacts reproducible.

- Build an explicit faction mapping/manifest using exact folder casing and roster slug.
- Read schema-validated JSON configurations directly after Milestone 0.5; use Markdown catalog sections, tables, prose substitutions and cross-references only for migration, unresolved cases and tactical evidence. Retain reviewed mappings and diagnostics rather than parsing free prose at runtime. JSON configuration IDs, member IDs, full profile keys and explicit Fireteam membership must resolve consistently; independent support troopers and parent links must not be flattened into a team.
- Represent each variant as structured membership/changes, formation alternatives, status and sources. Recompute every cost and capability against exact profile data; preserve original textual totals/grades as audit evidence only.
- Resolve approved, conditional, tentative, rejected and historical-only states explicitly. Later learning decisions override older conflicting recommendations, including reinstated entries. Rejecting a configuration must not reject its constituent units.
- Validate against the canonical Fireteam chart and roster, resolving exact base skills plus option-specific additions/overrides as required by AGENTS.md. Preserve explicit local corrections and separately pinned source revisions.
- Where a skill or profile is ambiguous, or a partial/stale source cannot support a definitive result, quarantine unresolved configurations or mark them unverified. Never assume missing skills are absent, invent a rating, or silently correct an upstream source discrepancy.
- Generate an import report: unresolved identities, cost/FT level mismatches, unknown tags, conflicts, superseded recommendations, missing solo ratings and source completeness. Make findings traceable to source paths and IDs.
- On update, diff semantic changes (points/SWC, skills, availability, chart, ratings/status). Revalidate existing saved lists and show differences before migrating. Keep old snapshots for reproducibility where feasible.

Kestrel and MO are the initial adapters. A roster-only faction should still support manual solo and legal Fireteam construction, with visibly limited tactical recommendations. Catalog completeness is a separate metric from army-rule coverage.

## 5. Validation and accounting

### 5.1 Hard legality versus tactical advice

The backend evaluates a candidate atomically against the whole proposed list. Member-level remove, detach and transfer commands must preview and validate both the source and destination blocks/teams, update ownership and group membership consistently, preserve unrelated troopers and resolve all necessary formation changes in the same transaction. Drafts may be incomplete; invalid or unverified states must remain visible and cannot be presented as fully validated/export-ready. Normal add/upgrade actions must not commit an illegal final mutation. Allow explicit draft mode for planning temporary overages if implemented later; never silently bypass the validator.

| Area | Checks |
| --- | --- |
| Format | Correct army, roster pool/mode, points, net SWC and troop/group limits; applicable extras/restrictions |
| Profiles | Exact options, AVA, shared limits, unique characters and mutual exclusions |
| Command | Legal LT arrangement, applicable special cases, no duplicate LT; missing LT is an incomplete-draft diagnostic until completion |
| Fireteams | Family/type allowed, allocation limits including named teams, required members, min/max, FTO and option restrictions, correct Counts-as, groups, exclusivity, controller/Peripheral rules |
| Attachments | Controller relationships, legal quantities, costs, group/list slot treatment, pilots/ancillary bodies |
| Data | Resolved source/profile/chart and supported rules coverage; unknown must not be displayed as verified legal |

Severity: illegal/error, incomplete draft, unverified data, tactical warning, suggestion and informational note. Tactical warnings never make an otherwise legal list illegal. Include a structured diagnostic code, message, source, involved member(s) and candidate remedy.

### 5.2 Orders and Combat Groups

For each group show printed Regular/Irregular counts, expected flexible Regular pool, conditional Regular/Irregular, off-table/deployment-dependent Orders, personal LT Orders, Tactical Awareness, Impetuous and other restricted Orders. Show special command effects and how they change usable resources. Do not sum restricted Orders into the flexible pool.

Evaluate Order Count with declared assumptions about presence, Fireteam integrity and relevant skills (e.g. FT Master, Inspiring Leadership, Strategos). Preserve printed regularity for conditions that depend on it. Expose an order-loss scenario if the command/FT Master provider is lost. NCO is an eligible recipient/use of an LT resource, not an extra Order; mutually exclusive conversions/spending cannot be double-counted. A TA Order used by a Fireteam is subject to its actual leader/activation rules.

Group-specific analysis should compare available flexible Orders to the planned active pieces, identify stranded restricted Orders and suggest moving eligible blocks or adding cheap order generation. Keep total troop cap and per-group caps separate. Group assignment may be deliberate (e.g. low-order reactive group or airborne specialist); warn, do not dictate.

### 5.3 Fireteam accounting

Track declared team allocation by actual formation type and rule-defined allowance bucket. Core, Haris and Duo are separate where the chart says so; named/special teams may have additional or shared limits. Recompute bonus level from exact eligible Counts-as identities, not headcount or a single faction-global equivalence. Use the selected family and versioned rules to derive bonuses and display them with applicable conditions. Track FT state assumptions separately from actual list assignment.

Example regressions from Kestrel: FENNECS does not allow Duo; the Griffin HMG + Firefly HD Duo is KESTREL, not FENNECS. A legal optional upgrade must release the old allocation before checking the new one. Keep Main and Reinforcement charts separate; unsupported formats are explicitly labeled unsupported rather than approximated.

## 6. Ratings and recommendation engine

Keep three separate concepts:
1. **Catalog grade/rank:** curated tactical assessment, scoped to key profile, role and faction. Existing MO grades (A+, A, A−, B+, B etc.) retain their meaning; do not fabricate grades for unrated Kestrel entries.
2. **Contextual fit:** calculated recommendation for the current list, mission, group and remaining resources. Display reasons and deltas independently of the original grade.
3. **Evidence/status:** user-retained/conditional/tentative/rejected/historical, constructed versus observed, source and review date. A played formation is evidence of use, not automatic endorsement or a win-rate estimate.

Default sort: eligible and affordable retained options first, then catalog grade within its scope and contextual tie-breaks; conditional choices and unrated/manual options clearly separated. Offer alternative sorts (context fit, cost, SWC, slots, FT level, coverage gained). Cross-anchor grades are not calibrated probabilities. Show infeasible options optionally with the blocking constraint.

Use deterministic rules and explainable scoring, not an LLM dependency. Context fit may reward marginal capability coverage, mission suitability, group order support, complementary range/vision/network, recovery of valuable targets and economy. Penalize unnecessary role duplication, scarce FT slot consumption, movement mismatch, command concentration and redundancy that shares the same failure mode. Preserve independent backup routes; do not penalize all redundancy. Tune weights with the user after testing; no fixed global numeric weights in this design. Tactical preferences live in versioned faction-scoped data/rules instead of UI code. Allow manual override of advice, not official legality.

Relationships follow the modular template: requires, recommends, synergizes, substitutes, conflicts. Shared cross-block predicates, target selectors and effects are centrally authored in [tactical-rules.json](data/tactical-rules.json), not independently copied into each block. Evaluate only resolved predicates; do not infer official restrictions from tactical rules. Distinguish hard prerequisites from tactical ones. Recommendations can operate on exact profile, block ID, capability tag, group or state; conditional dependencies need explicit predicates. Produce actionable alternatives such as replace an escort, downgrade Core to Haris, choose a solo option, move a block, or add a cheap order generator. An optional future bounded search can propose small sets of complementary edits to finish a budget while respecting locks, without attempting exhaustive list generation.

## 7. Live and final list assessment

Every mutation updates the summary; final review is a richer presentation of the same backend analysis. Provide both numeric counts and named providers, with drill-down to affected blocks.

| Section | Coverage |
| --- | --- |
| Legality and budget | Complete/illegal/unverified; totals/remaining, AVA, FT allocations, groups and source revision |
| Order economy | Flexible/restricted/conditional Orders per group, active demands, regularization assumptions, ineffective resource warnings |
| Command | LT safety/exposure, succession, usable LT Orders, consequences of losing command |
| Attack | Primary/backup independent gunfighters, range bands, opening tools, close assault, anti-heavy and counter-Mimetism options |
| Defense | Dedicated versus disposable ARO, DZ protection, midfield denial, deployables, enemy DZ intrusion exposure |
| Scoring | Unique Specialists and type breakdown, independent scoring routes, mobility, deployment, mission/classified eligibility, late-game reach and zone control |
| Technical coverage | MSV levels, Smoke/Eclipse/Disco/White Noise separately, Albedo, anti-heavy ammo, hacking devices, Firewall, network access, Sensor, recovery and other canonical tags |
| Robustness | Concentration of points/roles in one team, overlapping activation demands, lack of backup or alternative response, exposure of critical providers |
| Recommendations | Prioritized next edits with reasons and incremental costs, deliberate omissions and remaining trade-offs |

Count each unique Specialist once even if it has multiple qualifying skills; separate type counts from unique counts. ARO count should separate genuinely dedicated reactive pieces from merely having a weapon usable in ARO; likewise distinguish an independent active gun from a secondary weapon in the same link. Do not equate two members of one team with two independent attack routes. List providers and whether capabilities are available immediately, require Orders/setup, depend on other units, or are restricted to a condition. A member's capability is not automatically transferred to other members.

Coverage status: covered, thin/dependent, missing, unavailable to faction, unknown, or deliberately omitted. Zero MSV may be a meaningful anti-Mimetism gap, but if the faction lacks it, suggest other available tools or explain the trade-off. Never mark absence based on incomplete source data as certain. Distinguish ARO absence from a deliberate null-deployment plan. Prioritize mission requirements and the user's stated game plan instead of requiring every tag.

Suggested configurable heuristics: insufficient flexible Orders for a group's active pieces; high unconverted Irregular proportion; multiple expensive attackers competing for one pool; no viable scoring route; no credible anti-heavy answer; no independent backup attacker; excessive points concentrated in a single failure domain; lack of recovery for valuable recoverable troops; passive LT sharing an assault team; no useful recipient for restricted Orders. Avoid universal thresholds unless supported by game rules; tune tactical thresholds by faction, points and mission.

### 7.1 Resilience and turn plans (proposed enhancement)

Show what changes if the primary attacker, LT, key Specialist, Hacker, Repeater or order-engine provider is removed. Recalculate surviving provider counts, order assumptions, remaining independent attack/scoring routes and relevant FT bonus degradation under explicitly modeled conditions. This is a hypothetical stress test, not an in-game simulator. Provide a short first-turn attack plan and second-player defense plan as user notes with structured prompts, not a promise of optimal play. Flag when the list has only one route to a critical objective.

## 8. Additional features and priorities

The following features are accepted product scope (2026-12-10). Priority indicates delivery order, not whether a feature is approved. Implement the basic marginal-capability and Fireteam-opportunity-cost model in the playable MVP; expand contextual analysis and collection support in Milestone 2.

| Feature | Priority | Purpose |
| --- | --- | --- |
| Save/load named drafts, autosave, undo/redo | MVP | Experiment without losing work; version stored data and preserve user notes. |
| Manual custom blocks and unrestricted legal solo selection | MVP | Avoid being constrained by incomplete tactical catalogs. |
| Lock key units/blocks and preview swaps | MVP | Build around a preferred centerpiece; show consequences before applying. |
| Individual trooper removal and transfers | MVP | Remove, detach, redistribute and move individual members to another block or group, with same-category destinations and explicit Fireteam repair options. |
| Marginal capability analysis | MVP basics; Next advanced | Rank candidates by what they add to the existing list rather than static strength alone; show coverage gained/lost and independent redundancy. |
| Fireteam opportunity cost | MVP basics; Next advanced | Compare solo, Duo, Haris and Core alternatives; account for scarce FT allowances, points, SWC, troop slots, Orders and competing teams. |
| Compare alternatives | Next | Compare two blocks or two cloned army lists side by side: costs, orders, FT use, capabilities and trade-offs. |
| Collection-aware list building | Next | Owned-only / owned-or-approved-proxy / unrestricted modes, model quantities, conflict-free proxy assignment, missing models and a miniature checklist. Ownership never changes official legality. |
| Mission presets | Next | Weight Specialists, scoring, zones, deployment and combat roles based on sourced mission requirements; all-comers remains available. |
| Saved reusable personal blocks and favorites | Next | Promote a user-created block locally without editing curated notes automatically; record scope/rating rationale. |
| Army export/import | Text/JSON MVP; Army code next | Produce readable grouped roster and versioned portable JSON. Investigate official Army code compatibility against real exports; never claim compatibility until round-trip tested. Final official Army validation remains available. |
| Slight profile/unit upgrades and downgrades | MVP basics; Next advanced | Suggest small, role-preserving substitutions using points and/or SWC; spend surplus or release the budget needed for another selection. |
| List completion suggestions | Next | Find legal, affordable one- or two-step changes for a specific gap or leftover budget. |
| Resilience / turn plans | Next | Identify dependence on critical providers and support first/second-turn planning. |
| Catalog feedback and update reports | Next | Rate favorites, hide rejected personal variants, record lessons; keep user-confirmed catalog edits explicit and versioned. |
| Tournament/list evidence and post-game notes | Later | Track actual use, mission, match outcomes and observed strengths without treating small samples as statistical rankings. |

### 8.1 Marginal capability analysis

A candidate's value depends on the army it joins. Preserve the original catalog grade; calculate a separate contextual fit from the difference between the current list and the complete hypothetical edited list. Run this analysis for additions, removals, substitutions, group moves and formation changes.

- Compare unique capability providers, their conditions, mission relevance, independence, group accessibility and usable Orders before and after the edit.
- Distinguish a first provider that closes a gap, an independent backup that improves resilience, a provider that enables a synergy, and redundant capability that adds little. Two Specialists in the same Fireteam may both count for scoring while still sharing a failure domain.
- Include lost capabilities and newly created dependencies on replacement, not only benefits. Account for points, SWC, troop slots, group capacity and FT allowances consumed or released.
- Rank by relevant marginal benefit and costs using explainable, faction- and mission-sensitive rules. Do not require every tag or impose a universal numerical threshold. Treat unknown source data separately from absent capability.
- Show a concise candidate explanation, e.g. "Adds the first Pitcher and enables existing Hackers; adds one independent scoring route; costs 18 pts/0.5 SWC." Only display numbers derived from verified candidate data.
- A highly rated additional Hacker can rank below a cheaper network provider when the army already has sufficient hacking but lacks projection. Conversely, another gunfighter or Specialist can be valuable when it creates a genuinely independent route or protects against losing the sole existing provider.

MVP: provider counts, before/after coverage, basic deterministic ranking and explanations. Next: conditional synergies, dependency-aware redundancy, mission weighting, group-specific reach and resilience scenarios. Never replace a curated grade with an opaque contextual score.

### 8.2 Fireteam opportunity cost

For every key profile with legal formation alternatives, compare the solo piece against useful Duos, Haris, Core and any relevant named team. The goal is not to maximize FT level or membership; it is to maximize the useful value of the complete army given limited resources.

- Present both the complete cost and incremental cost above the solo or currently selected configuration: points, SWC, troop slots, Orders and FT allowance deltas.
- Distinguish formation type, family and bonus level; show actual bonuses and their applicability. A legal team upgrade with no useful new benefit is not automatically desirable.
- Assess escorts' added range coverage, protection, recovery, Specialist tools, vision/network support, independent versus shared activations and movement compatibility.
- Consider lost solo advantages: independent placement, eligible personal LT Orders, applicable Impetuous activations, Peripheral access, suppression and other profile-dependent restrictions. Resolve these through the pinned rules and exact profile, not blanket assumptions.
- Treat scarce Core/Haris allowances as resources. Show which existing or preferred candidate teams an upgrade would displace, and whether a compact Duo or solo alternative preserves those options. Where a shared roster limit applies, identify it too.
- Compare alternative uses of the saved points and slots, such as an independent attacker, defensive piece or Specialist. A lower-ranked standalone team may be the better overall choice.
- Honor the latest personal tactical decisions, including compact Core preference, the three-or-more-member FT2 recommendation threshold and documented FT1 Duo exceptions. Legal manual options remain available.

MVP: exact formation alternatives, budget/allowance deltas and basic opportunity-cost warnings, with no automatic replacement of a locked team. Next: contextual comparisons of competing Fireteams and explicit alternative edits with their full-list consequences.

### 8.3 Collection-aware list building

Use the repository's [inventory directory](../inventory/), faction inventory notes and [miniature proxy guidelines](../notes/miniature-proxy-guidelines.md). The collection layer is independent of official list legality and tactical ratings.

Offer three selectable modes at list creation and during editing:
- **Owned only:** include only selections that can be represented by available owned miniatures.
- **Owned or approved proxy:** include owned miniatures and documented/user-approved proxies, with their assignment visible.
- **Unrestricted:** allow all otherwise legal profiles; show missing models as informational warnings.

Normalize inventory entries with stable model identities, quantities, silhouettes and unit associations where verified. Track actual assignments across the entire list, not independently for each block: one miniature cannot be assigned to two simultaneous troopers. Include required Peripheral/ancillary models in the physical checklist where applicable without treating them as extra list slots. Where model allocation is ambiguous, allow a manual assignment and flag unresolved ownership rather than guessing.

Prefer exact owned models, then documented acceptable proxies. Follow the repository's same-silhouette/base/height and visual-archetype preferences, avoid donors that are themselves selectable in the target sectorial where possible, and distinguish user-approved proxies from merely suggested ones. Never change physical ownership totals because a model is assigned as a proxy.

Show availability on candidate cards, including quantity remaining, suggested proxy, conflict or missing model. Filter or warn according to selected mode; an otherwise legal but unowned army remains officially legal. A collection-aware swap preview must re-evaluate assignments for the complete list, not greedily assign the same donor twice. Provide a final miniature checklist with actual model, represented profile, quantity, group and any missing items. A saved list should preserve its assignment decisions and report changes if inventory is refreshed.

Implement the inventory adapter and assignment engine in Milestone 2. The MVP domain must leave room for stable model references and a separate collection diagnostic channel; it need not implement ownership matching yet.

### 8.4 Slight upgrades and downgrades — budget adjustment

A player who has nearly completed an army should be able to improve selected units with the last few points or SWC, or recover a small amount of budget to afford a more important block, without rebuilding the army. This is a guided substitution of an already selected trooper, not an automatic purchase, mandatory optimization or Fireteam-size upgrade.

#### User interface

- Provide **Upgrade slightly** and **Downgrade slightly** actions on eligible member rows. Show only actions with relevant candidates, or explain why no suitable option exists.
- Provide a global budget-adjustment view in the live totals/remaining-budget panel, aggregating eligible substitutions across all unlocked troopers and blocks. Let the player choose a target such as spend up to 5 remaining points, save at least 3 points, free 0.5 SWC, or trade SWC for points.
- Support independent filters for points and SWC (including adjusted SWC allowance); both are resources, not a single interchangeable currency. Show signed deltas and the resulting total and remaining budget. Include points-only, SWC-only and mixed-resource changes, e.g. spending more points to free SWC or spending SWC to save points.
- Prefer small changes by default; configurable point/SWC ranges and minimum savings targets let the player widen the search. An illustrative initial range is within 5 points and 0.5 SWC, not a fixed rule or a restriction on larger manual substitutions. For a requested savings target, show the nearest feasible options meeting it, with smaller partial savings clearly marked if helpful.
- List each alternative with exact old/new profile or unit, net points/SWC/allowance/slot and Order deltas, capabilities gained and lost, impact on block role and Fireteam, contextual value, and resulting affordability. Preview, confirm and undo each edit. No automatic spending of all available points.

#### Candidate generation and tactical similarity

Search only explicitly curated alternatives: documented alternate profiles, hand-authored substitutions and similar-unit replacement edges in the catalog or reviewed faction data. The backend calculates exact costs, validates the resulting roster and ranks eligible alternatives, but must not automatically generate new Fireteam profile substitutions merely because they are legal. Broader similar-unit suggestions also require curated edges. Manual legal-only editing remains available and is not a recommendation. Price proximity alone is insufficient.

For example, the existing Kestrel Hetkari/Pathfinder Duo notes offer Pathfinder with Tactical Awareness (17 pts/0 SWC) or the standard Pathfinder (14 pts/0 SWC). Upgrading costs 3 points for the additional restricted TA Order; downgrading releases 3 points while preserving the basic support role, with the loss of that restricted activation clearly shown. The MO Crosier Combi + Blitzen (12/0) versus ordinary Combi (11/0) is a smaller budget trade: saving 1 point loses the Blitzen/E/M capability and may therefore be undesirable if it is the army's only relevant anti-heavy answer. These are catalog/learning examples, not a new audit or a universal recommendation to make either change.

An upgrade should add a meaningful capability, improve the intended role or enable an existing synergy; a more expensive profile is not intrinsically an upgrade. A downgrade should prioritize the least tactical loss for the requested savings, preserving the member's main job and critical list dependencies. Equal-price or mixed-resource alternatives may still be useful when they improve the actual budget or tactical fit. Keep catalog grades separate from calculated contextual value and distinguish approved from tentative curated substitutions; do not generate uncurated member substitutions.

#### Validation and ranking

- Generate a hypothetical replacement of one purchased trooper, not an addition followed by an unrelated removal. Retain its block and Combat Group by default, preserve the player's selected formation where legal, and recompute the exact final list from authoritative profile data. Explicitly preview a different-unit substitution and any required anchor/formation change; do not silently replace a different member or buy an escort.
- Validate AVA, unique characters, exact FTO/profile restrictions, chart anchors and Counts-as, Fireteam level/allowances, command legality, slot limits and controller/Peripheral dependencies. If the exact replacement cannot preserve a legal intended formation, do not present it as a straightforward swap; offer separately labeled reconfiguration only when explicitly previewed.
- Respect locked units, members, blocks and user-selected must-keep capabilities. Preserve the single Lieutenant arrangement. Do not recommend sacrificing a required role or the only critical provider without a prominent trade-off and explicit user choice. Re-evaluate inventory/proxy feasibility once collection-aware mode is implemented.
- Use the full before/after list's actual budget, including signed SWC allowance effects and any legally inseparable attachment costs. Reject an applied edit if it creates an illegal state under the existing draft/validation policy. If the list is valid but the player needs to fund a hypothetical additional block, calculate the savings target against the proposed purchase without committing it. A partial saving is not represented as fully funding that block.
- Rank upgrades by meaningful marginal benefit within the available budget and downgrades by minimum loss while freeing the requested resource. Include independent redundancy, group Orders, Fireteam benefits and opportunity cost; prefer a minor role-preserving change over a disruptive alternative. Display relevant benefits and losses instead of treating grade or cost as the sole score.
- Use bounded single-member substitutions first. Multiple small changes may be combined in the later list-completion engine, with the complete joint result validated and ranked; avoid exhaustive search or automatically consuming the budget. Reuse the same candidate generation, preview/apply, diagnostic and undo infrastructure.

MVP: member actions, global budget-adjustment suggestions, same-unit alternatives and curated role-preserving substitutions, exact deltas, affordability filters and atomic preview/apply. Milestone 2: more manually curated similar-unit replacements, mission/dependency-aware ranking and collection constraints. Later: bounded combinations of multiple swaps to reach a specific points/SWC target.

Optional future export modes: public list versus private list (LT/Hidden Deployment/other private information), printable roster with selected team plan and owned model checklist. Public export must apply the applicable information rules; defer until explicitly implemented and tested.

## 9. Technical architecture

Proposed local-first single-user web app served by a backend. Technology choice is reversible and **not yet approved**. Suggested small stack: Python/FastAPI backend with typed models, pytest, SQLite for saved lists; a TypeScript/React frontend for block interactions. Reuse existing repository tooling if inspection finds a better fit. No framework version is mandated here, no cloud account required for MVP, and no live GitHub dependency for routine list editing.

```text
 Browser UI
    | JSON edit commands, candidate queries, state and diagnostics
 Backend API
    |-- application service: atomic edits, list lifecycle, undo/redo
    |-- domain: profiles, groups, Fireteams, cost, order accounting
    |-- rules/validator: legality, eligibility and supported modes
    |-- tactical analysis: tags, relationships, ratings, recommendations
    |-- import/export: snapshot adapters, provenance, audit reports
    |-- persistence: saved lists and versioned catalog/roster snapshots
 Repository Markdown + pinned source data -> import/validate -> snapshot
```

Proposed folder layout (create only as implementation needs it):

```text
 InfinityListBuilder/
   AGENTS.md
   DESIGN.md
   backend/
     domain/
     rules/
     catalog/
     analysis/
     api/
     persistence/
   frontend/
   tests/
   data/          # versioned schemas, curated mappings, snapshot metadata
```

Do not duplicate the repository's existing rules, rosters or tactical prose into hand-maintained application files. Keep normalized read models and generated artifacts separate. The backend should load a consistent immutable snapshot per session/list; only an explicit refresh/migration replaces it. Avoid network requests per click and keep secrets out of the repo.

Indicative API contract (names are proposals):
- GET /armies, /armies/{id}/catalog: available rosters, metadata, categories, keys, coverage.
- GET /lists/{id}/candidates: role/key/profile/formation filters, current eligibility and context-ranked options.
- POST /lists: create a draft.
- POST /lists/{id}/preview: simulate an edit; return proposed canonical state, totals, diagnostics and deltas without persistence.
- POST /lists/{id}/edits: apply a validated edit atomically with expected state revision; return updated state and analysis. Invalid edit leaves prior state unchanged.
- GET /lists/{id}/analysis: full list assessment; POST /lists/{id}/compare: compare hypothetical changes or saved versions.
- POST /lists/{id}/export, POST /lists/import: supported text/JSON formats with validation and version metadata.
- GET /catalog/import-report: unresolved issues and provenance. Catalog rebuild is an explicit maintenance action, not a per-request public mutation.

Backend domain services should be pure where possible. Derived state is recalculated from concrete selections rather than independently stored totals. Deterministic ordering, stable diagnostic IDs, schema migrations and transactional writes prevent drift. Validate all incoming IDs and edit commands server-side. The UI may optimistically show pending edits but must reconcile with authoritative results. Use a revision check to avoid stale concurrent edits; keep saved-list backups and no silent migration.

## 10. Implementation plan

### Milestone 0 — Data and rules foundation

Inspect relevant older tools, verify representative roster/rule semantics and choose stack. Define schemas and source mapping, import MO and Kestrel representative blocks, add provenance and coverage flags. Implement exact profile/slot/SWC/AVA and Fireteam validation. Test data adapters and the canonical backend before building broad UI. The initial Kestrel partial status has been resolved for its pinned standard roster; continue to isolate any newly discovered source ambiguity.

### Milestone 0.5 — Structured catalog migration

The JSON template, schema and initial MO/Kestrel conversions are committed. Extend the existing backend to consume full JSON configurations, exact profile keys, multiple/optional teams, independent required support, parent links, aliases and role-specific discovery. Validate the schema and every concrete configuration against the rules engine, compare original catalog quotes and current personal selection policies, and reconcile unresolved mappings without inventing or silently promoting alternatives. Make JSON authoritative for executable configurations only when semantic validation, deterministic import and regression parity are demonstrated. Keep Markdown as tactical documentation and evidence. Kestrel has since been reconciled against the November pin and five December 10 Army screenshots; its reference is current against that pin. Full backend semantic and official Army validation remain separate.

### Milestone 1 — Playable vertical slice

Build a local browser workspace for standard-format MO first, with default Command/Cheerleaders, Group 1/2, role selection, solo and curated key-unit Fireteam chooser, legal customization, individual-trooper remove/detach/transfer and same-category group shortcuts, slight profile/unit upgrade and downgrade suggestions with exact budget deltas, live totals/orders/validation, basic coverage, ranked options with marginal coverage and FT opportunity-cost deltas, save/load and text/JSON export. Add Kestrel as second faction through the same interfaces with explicit data status. No reliance on hardcoded MO rules. Target a full legal draft that can be compared against Infinity Army.

### Milestone 2 — Tactical advisor

Add detailed tags/providers, advanced marginal capability analysis, contextual Fireteam opportunity-cost comparisons, broader manually curated role-preserving budget substitutions, mission-aware priorities, synergies, negative interactions, next edits, compare/locks, independent scoring/attack routes, resilience checks, collection-aware model assignment and filters, personal favorites and richer import reports. Extend faction coverage incrementally based on validated source data; retain manual mode where recommendations are incomplete.

### Milestone 3 — Integration and iteration

Investigate official Army import/export and public/private roster formats; add bounded completion suggestions, refined mission rules, further faction catalogs and playtest feedback. Revisit data/stack decisions only where needed. No auto-generated commits to tactical notes or automatic promotion of experimental configurations.

### Milestone 7 — Advanced tactical intelligence

M7A implements a bounded, deterministic shooting model on pinned profile and weapon-chart data. Evaluate active/reactive rolled BS duels over explicit fictional archetypes, show raw probability and cost-efficiency details, include independent primary/backup and dedicated ARO quality in the existing tactical scoring, and preserve unsupported-rule warnings. Confirm math with an independent dice oracle and rerun the all-army benchmark before acceptance. Do not interpret simulated wound exhaustion as actual state removal or claim competitive optimality.

Proposed subsequent work (not part of M7A): M7B explicit Combat Group and Order allocation, M7C deeper Fireteam tactical opportunity cost, M7D deployment/game-plan support, M7E opponent-specific optimization, M7F actual playtest feedback. Each requires separate review and acceptance evidence.

## 11. Test and acceptance criteria

Use unit tests for domain functions, schema/import tests for every supported catalog format, integration tests for preview/apply/persistence, and browser tests for the core workflow. Cross-check representative complete lists in official Army before claiming full compatibility.

- New draft contains one empty Command and optional Cheerleaders, costing zero unless an explicit faction catalog default applies (Steel Phalanx: 34/0); can start with any block; finished list requires the legal LT arrangement.
- An offensive LT discovered under an attack role can become the existing Command block without double-charging.
- Key-unit search retrieves retained alternatives and cross-indexed blocks once; rejected/superseded options are absent from default recommendations, reinstated ones are available, and unrated entries have no invented grade.
- MO-FT-11/12/13/14 use the committed IDs and catalog costs; actual profile and chart validation agrees or produces an explicit data discrepancy. Duplicate Joan and incompatible unique choices are rejected.
- MO-FT-01 three-body Core, and optional fourth/fifth-member changes, recompute full costs and FT level; a Haris/Core alternative consumes only its chosen allowance.
- Kestrel Griffin/Firefly KESTREL Duo is distinguished from illegal FENNECS Duo; required anchors, FTO, family Counts-as and group constraints are enforced.
- Illegal or over-budget edit cannot mutate the previously valid draft; undo restores exact prior state; switching a team releases old membership/allowance before rechecking the proposed final state.
- A profile with a shared/base skill and empty option skills still retains the applicable base skill. Conflicting source records are flagged, not guessed.
- Exact SWC bonuses, AVA scopes, controller/Peripheral/ancillary slots and group capacity are accounted once. Move whole FT or reject if destination is full.
- Moving a Cheerleader from Group 1 to Group 2 reuses the eligible same-category block, or explicitly creates one if absent; total army points/SWC/slots/AVA and the trooper ID are unchanged, while both groups' Orders and capacities update. Multiple compatible destinations require a choice; no automatic Fireteam join.
- Removing a member from the army refunds only that member and required dependent entities; detaching or transferring it does not refund or repurchase it. No unrelated member is deleted. Empty optional blocks and the Command placeholder behave as specified.
- Removing or transferring a linked member recalculates the source team. Illegal residual teams require an explicit legal reconfiguration or dissolution that preserves remaining troopers. A valid destination FT join is explicit; illegal joins, full groups and locked-member edits leave the prior state unchanged. Undo restores both blocks, the group allocation and the team exactly.
- Moving a Lieutenant preserves exactly one Command arrangement; removing the Lieutenant produces an incomplete draft rather than silently selecting another profile. Removing a key unit prompts a new anchor or custom block rather than misrepresenting the original catalog grade.
- Kestrel FT Master and MO command-related order cases are tested for correct conditional regularity, restricted Order accounting, no NCO/Strategos double-count and leader restrictions. Document assumptions for off-table and disrupted providers.
- Smoke versus Eclipse/Disco, MSV levels, network turn-0 versus projected, distinct Specialist count, unique provider count and shared FT dependency are preserved.
- Tactical gaps never make an otherwise legal list illegal. Missing faction-inaccessible and unknown tags are distinguished; intentional omissions can be saved.
- Marginal analysis distinguishes closing a gap, enabling a synergy and adding independent redundancy from duplicated capabilities; substitutions report both gained and lost coverage. An expensive extra Hacker can rank below a useful network provider without changing either catalog grade.
- Solo/Duo/Haris/Core previews report exact incremental resources and scarce allowance changes; a competing team is identified rather than silently removed, and locked selections are preserved.
- Collection-aware modes distinguish owned, approved proxy, missing and unknown models; simultaneous assignments never exceed physical inventory quantity, including shared proxy donors. The miniature checklist and assignment warnings do not alter official legality.
- Slight-upgrade/downgrade suggestions include same-unit loadouts and curated similar-unit replacements, preserve block/group and validate the final roster. Pathfinder standard/TA swaps report exact +/−3 point and restricted TA Order deltas; no duplicated trooper or automatic additional purchase.
- Budget adjustment handles points-only, SWC-only and mixed-resource changes, including signed SWC allowance changes; a savings target is not shown as satisfied unless the full proposed result meets it. Global suggestions respect locks and highlight capability/Order/FT-level losses; illegal or role-incompatible replacements are not presented as straightforward swaps. Preview and undo cover the full substitution.
- Preview and applied result agree; repeated import/edit/analysis is deterministic; portable JSON round-trips with schema and source revisions.
- Unsupported rules/format and partial/stale data never produce a false fully-verified badge. Text export represents the selected list accurately; official code export requires separate verified round-trip tests.

## 12. Decisions and open questions

### 12.1 User-confirmed catalog decisions (2026-12-10)

- Retire the nine obsolete block IDs from executable JSON entirely; keep their historical/rejection evidence in Markdown. Rejected units remain legally selectable in manual mode if permitted by the official roster.
- Offer both Haris and Core for an approved three-member team whenever the exact composition is legal in the relevant canonical family. If another family is needed, show its distinct legal formation and bonus, without altering members. Do not invent new profile substitutions: all recommended replacement profiles and units must be manually authored and committed to the catalog. Apply legality and budget validation at runtime. User-requested Joan CoC adaptations are explicit stored alternatives with independent Warcor removed; require a separate LT. Do not apply LT effects to CoC.
- Griffin Feuerbach and MULTI Rifle recommendations are link-only, but legal manual solo profiles remain available.
- Conditional/situational and tentative alternatives are opt-in and hidden by default. Approved is default; rejected/superseded are historical only. Preserve scope-specific ratings and selection policy.
- Automatically propose optional fourth/fifth Core members only if the final team is legal and the addition produces a meaningful capability or FT bonus. Never add automatically; preview exact resource delta and require explicit confirmation. This is distinct from generating uncurated member/profile replacements.
- Store shared tactical synergies centrally in structured JSON, with separate typed facts/predicates, targets, effects and explanatory messages. Hard legality remains in the rules engine. Kestrel's Drummer active-gun and Sforza independent options are approved situational choices.


Requirements established by the request: web UI, backend game/tactical logic, role-based blocks, default Command and Cheerleaders slots, optional repeatable roles, key-unit-based Fireteam alternatives and extension, ratings/synergy messages, live cost/FT/group tracking and a final strengths/weaknesses assessment. Individual troopers must also be removable, detachable and transferable between blocks/groups, with a same-category group-transfer shortcut. Slight upgrades/downgrades must suggest alternative profiles or similar units in the same block, using points and/or SWC to spend a surplus or free budget. The initial search window and exact ranking weights are implementation proposals, not fixed user decisions. Existing template and learning decisions remain binding for tactical semantics. User-approved additions: the full Section 8 feature roadmap, explicitly including marginal capability analysis, Fireteam opportunity cost and collection-aware list building. Delivery priorities remain staged rather than requiring every feature in the first coding milestone.

Proposals requiring implementation review:
- Local-first single-user deployment, suggested stack, SQLite and normalized JSON adapters rather than a second hand-maintained catalog.
- Standard 300-point all-comers initial preset; supported game modes and exact validation coverage are to be confirmed in the foundation milestone.
- MO as first full vertical slice and Kestrel as second (both pinned references are now current; sequencing preserves the original rollout); no restriction on future factions.
- Rating sort policy and tactical warning thresholds; the user can tune them after seeing real candidate rankings.
- Whether saved lists/snapshots should live entirely locally, be portable files, or later be optionally synced to GitHub. Do not commit personal drafts automatically.
- Official Army import/export feasibility and mission rule source coverage remain unverified.

No existing tactical catalog, roster, rules file or AGENTS.md is changed by this design. Any later change to a user-confirmed recommendation, schema authority or rule baseline must be explicit, traceable and separately reviewed.
