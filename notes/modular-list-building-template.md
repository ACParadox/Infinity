# Modular List-Building Template

*Established 2026-12-09. Applies to all standard Vanilla and sectorial armies, subject to their roster and Fireteam restrictions.*

## Purpose and selection rules

Build an army by combining reusable, faction-specific **blocks**, rather than selecting a fixed list or filling every battlefield role with a separate trooper.

- A block is a solo trooper, a legal Fireteam, or a package of complementary troopers. It has one primary category, optional secondary roles, and capability tags.
- Select exactly **one Command block** containing the army's legal Lieutenant arrangement. It may include CoC, decoys, NCO or other support.
- Every other category is optional and repeatable (zero, one or multiple blocks), subject to army legality and the available budget.
- **Core default:** three troopers in every sectorial. A fourth or fifth is an explicit optional expansion only, never a default or separate recommended Fireteam; obey faction caps. Duos stay two and Haris three. Recalculate the base and each selected expansion independently.
- Select a base configuration and then optional additions or substitutions. A Fireteam can provide several roles at once: a gunfighter, Specialist and Disco Baller in one team are not three separate purchases.
- A block may be registered under alternate categories for discovery, but each selected instance is purchased and counted only once.
- Do not force a faction to provide capabilities it lacks, or treat every uncovered capability as a defect.
- Block catalogs contain recommended configurations, not exhaustive permutations of every legal profile.

## Universal block categories

| Category | Typical block composition | Selection |
| --- | --- | --- |
| Cheerleaders | Cheap Regular troops, Flashbot, cheap Regular Baggage bot, DZ guards; optional extra bodies | 0+ |
| Command | Solo LT, LT + decoy, LT + optional CoC, command FT | Exactly 1 |
| Chain of Command | Optional independent CoC or protected support/defensive FT; reuse existing provider if present | 0+ |
| Primary gunfighter | Solo apex/value attacker, offensive FT, TAG or VH; optionally a Specialist | 0+ |
| Secondary gunfighter | Independent backup gun, counterattack piece, inexpensive or complementary range-band attacker | 0+ |
| ARO | Solo sniper, TR bot, hidden missile, disposable ARO, defensive FT | 0+ |
| Midfield defense / speed bumps | Forward-deployed troops, infiltrators, Minelayers, Camo, deployables | 0+ |
| Specialist | Forward-deployed, infiltrating, motorcycle, fast, airborne, durable or very cheap Specialist; solo or FT | 0+ |
| Recovery | Doctor/Engineer with optional Servants; inexpensive Paramedic/GizmoKit alternative | 0+ |
| Airborne | Combat Jump or Parachutist attacker or Specialist | 0+ |
| Assassin | Hidden attacker, Impersonator, concealed or deep DZ striker | 0+ |
| Hacking | Solo HD/HD+/KHD, hybrid Hacker, linked Hacker or cyber-defense package | 0+ |
| Network projection | Pitcher, infiltrating Repeater, FastPanda, deployable or mobile Repeater package | 0+ |
| Assault / Warband | CC fighter, template trader, smoke provider, aggressive midfield attacker | 0+ |
| Indirect fire | Guided launcher or speculative-fire platform | 0+ |
| Combat support | EVO, REMDriver, Sensor, visibility-control provider or other enabling support | 0+ |

Primary and secondary gunfighter are intended uses, not immutable unit classes. The same profile can be offered in either category when justified. ARO and midfield defense may overlap; distinguish long-range reactive fire from route denial and close protection. Hacking and network projection may be separate when a faction benefits from dedicated projection blocks; otherwise use capability tags. DZ defense and Mission control are not selectable block categories. Retain DZ defense, zone holding and objective control as capability tags supplied by other blocks; assess coverage during assembly and final validation. Airborne and Assassin are delivery-oriented categories retained for convenient selection.

## Standard block record

Use this template for each catalog entry. Keep options local to the block rather than duplicating nearly identical packages.

```markdown
### [Stable block ID] — [Block name]

- Category: [primary category]
- Variant: [budget / value / premium / hybrid / specialized]
- Purpose: [what this block is selected to accomplish]
- Formation: [solo / Core / Haris / Duo / named FT / multi-unit non-FT]
- Combat Group: [recommended group or flexible]
- Base cost: [points] / [SWC] / [trooper slots]
- Orders: [Regular, Irregular, Tactical Awareness, Lieutenant, other restricted Orders; conditions]
- Source: [pinned sectorial reference, exact profile IDs and canonical FT chart]

| Member | Exact profile / option ID | Qty | Pts | SWC | Status | Role / tags |
| --- | --- | ---: | ---: | ---: | --- | --- |
| [Unit] | [Loadout and ID] | 1 | — | — | Fixed | [roles] |

- Provides: [capability tags with providers/counts and conditions]
- Optional additions: [profile, cost delta, tags, limits]
- Substitutions: [replace member with exact profile, cost/tag delta]
- Requires: [hard rules/legality constraints; distinguish tactical prerequisites]
- Recommends: [specific complementary block IDs or candidate profiles]
- Synergizes: [capabilities that improve this block]
- Substitutes for: [other blocks or tactical answers]
- Conflicts: [AVA, unique profile, FT allowances, incompatible alternatives]
- Deployment / use: [brief intended role and turn plan]
- Limitations: [risk, missing capability, dependency or trade-off]
```

For each concrete variant, recalculate the full cost, SWC, slot use, Order generation, tags and legality. Record signed SWC bonuses using the repository/Army convention and do not confuse extra SWC allowance with expenditure. Distinguish models, Peripherals and actual list/trooper slots. Restricted Orders are not interchangeable with flexible Regular Orders. Mark conditional Order generation (e.g. off-table, Hidden Deployment or command effects) separately.

### Command block additional fields

- Exact Lieutenant profile and whether it is passive, protected, or an active fighter.
- Optional CoC candidate(s), profile and whether solo or in a legal FT.
- Lieutenant Orders, extra Orders, SWC allowance, Strategos, Inspiring Leadership, Counterintelligence, Command Tokens or other relevant command effects.
- Recommended NCO if Lieutenant Orders are otherwise difficult to spend. List **specific legal faction NCO profiles**, points/SWC, suitable blocks and linkability where relevant. Omit the recommendation when unnecessary; NCO is not automatically required.
- Decoys, concealment, protection and what happens if the Lieutenant is lost.
- If an NCO or CoC is already included in another selected block, credit that existing provider rather than buying it again.

### Example configurations (illustrative, not verified profiles)

| Block | Base composition | Optional changes | Provides / recommendations |
| --- | --- | --- | --- |
| Cheerleader package | 2–4 cheap Regular troops (choose count) | Add/remove one Flashbot; add/remove one cheap Regular Baggage bot | Regular Orders, Flash ARO and Repeater only if the chosen bot actually has those abilities |
| Command package | Combat LT with extra LT Order | Add CoC; optional legal FT or decoy depending on profile | LT, gunfighter, extra LT Orders; recommend compatible NCO candidates when useful |
| Offensive Haris | Gunfighter + Specialist + Disco Baller carrier | Substitute legal Doctor or anti-heavy gun profile if available | Gunfighter, Specialist, Disco/Eclipse effect, FT; consider independent Specialist, ARO or recovery depending on needs |
| Defensive hacking | Hacker | Add KHD | Hacking, Specialist, defensive cyber coverage; recommend network projection or Guided if appropriate |
| Recovery | Doctor or Engineer | Add one or more legal Servants | Recovery and Specialist where applicable; reach and recoverable target types depend on selected profiles |

## Capability tags

Tags describe what a selected block **actually provides**, independently of its category. The following vocabulary is a shared starting point; use exact rules terminology and parameters for concrete profiles.

| Family | Tags / properties |
| --- | --- |
| Functional roles | Order generation, primary/secondary gunfighter, ARO, DZ defense, midfield defense, Specialist, recovery, hacking, assassin, assault, indirect fire; zone holding and objective control as capabilities |
| Vision | Smoke, Eclipse, Disco Ball (Eclipse effect), White Noise, MSV1, MSV2, MSV3, Albedo |
| Cyber / projection | HD, HD+, KHD, EVO, Repeater, Pitcher, FastPanda, Deployable Repeater, Turn-0 network, Firewall, Spotlight, Guided |
| Anti-heavy | AP, E/M, K1, EXP, DA, Monofilament, anti-HI/TAG, Possession where available |
| Gunfighting | Long/mid/close range, Mimetism (-3/-6), Marksmanship, BS Attack modifiers, Burst modifiers, Special Dice, cover denial |
| Deployment / mobility | Forward Deployment, Infiltration, Combat Jump, Parachutist, enemy-DZ entry, Motorcycle, Super-Jump, Climbing Plus, TAG, VH |
| Defense | Minelayer, Mines, Direct Template, Armed Turret, Perimeter Weapon, Total Reaction, Neurocinetics, Flash Pulse, Suppressive Fire, 360° Visor |
| Information | Camouflage, Hidden Deployment, Impersonation, Decoy, HoloMask, Holoecho, Sensor, Biometric Visor, Intuitive Attack |
| Durability | Wounds/STR, NWI, Dogged, Remote Presence, ARM/BTS, Immunity, Warhorse, Stealth |
| Orders / command | Regular, Irregular, Impetuous, Tactical Awareness, NCO, LT, LT extra Order, CoC, LT decoy, Strategos (level), Inspiring Leadership, Counterintelligence, Peripheral |
| Recovery / support | Doctor, Engineer, Servant, Paramedic, GizmoKit, Baggage, REMDriver, Supportware, Deactivator |
| Mission | FO, Specialist Operative, Hacker, Doctor, Engineer, Paramedic, CoC, Classified coverage, zone control, objective carrier, late-game scoring |
| Formation | Solo, Core, Haris, Duo, named FT, FT filler |
| Close combat | Martial Arts (level), Berserk, Guard, Natural Born Warrior, CC specialist, disposable trader |

Record both the provider and the capability count, not merely a yes/no flag. A single Specialist with two qualifying skills is one independent Specialist, and a shared FT may have correlated failure risk. A block can provide a capability from one member, multiple independent members or a combination that depends on other members. Distinguish inherent, conditional and derived capabilities.

Keep Smoke, Eclipse and Disco distinct: normal Smoke + MSV2/3 may enable smoke shooting, while Eclipse and Disco do not. A Disco Baller can provide a derived Eclipse-effect tag without being an Eclipse grenade provider. Distinguish turn-0 projection from projection requiring Orders; use the [sectorial capability matrix](sectorial-capability-access-matrix-n5-3.md) definitions.

## Relationships and compatibility

| Relationship | Meaning | Example |
| --- | --- | --- |
| Requires | Mandatory for legality or explicitly stated operational prerequisite | Servant needs compatible controller; a projected hacking plan needs a usable network |
| Recommends | Optional improvement, not a hard constraint | TAG benefits from an Engineer |
| Synergizes | Another capability improves this block | MSV2+ and normal Smoke; Hacker and Repeater |
| Substitutes | Alternative package or tactical solution | E/M assault can provide another anti-heavy answer |
| Conflicts | Cannot combine as configured, or needs revision | AVA exceeded, duplicate unique character, FT allowance exceeded, incompatible variant choices |

Separate **hard legality errors** from **tactical warnings**. An Engineer recommendation, NCO recommendation, or missing optional category is never a legality error. Where one tactical package is fulfilled by existing providers, do not add redundant purchases automatically. Never count a trooper twice merely because multiple blocks refer to it; shared prerequisites can reference existing selections.

## Catalog construction

Each faction's catalog should offer the best relevant packages for its own roster, based on unit analyses, faction rankings and FT options.

- Budget: minimum effective package.
- Value: efficient cost-to-capability package.
- Premium: highest-performance package.
- Hybrid: multiple useful roles compressed into one package.
- Specialized: mission, terrain or matchup-specific package.

Not all categories or variants are necessary for all factions. Use named base blocks with interchangeable members and optional add-ons; create a separate variant only when the role, architecture, cost or play pattern changes materially. A block can be repeated only as far as the roster, unique-character limits, Fireteam allowances and format permit.

Classify Fireteams by purpose (defensive, offensive, assault, Specialist, toolbox, command or hybrid), not merely their size. List exact legal members, FTO restrictions, Counts as, required/min/max members, relevant bonuses and any restrictions. A multi-unit non-FT package is not a Fireteam.

## Assembly workflow

1. Choose faction/sectorial, game format and mission (or all-comers).
2. Start with whichever block establishes the intended architecture: e.g. Cheerleaders, then Command, or a Command/primary attacker around which to build. Exactly one Command block must be present in the finished list.
3. Choose a Primary gunfighter block if useful, then ARO, secondary ARO or other blocks as desired. This is a suggested sequence, not a required order.
4. Add, remove, repeat and configure any optional blocks according to remaining points, SWC, slots and expected capability gaps.
5. Aggregate exact costs and available Orders by Combat Group; track each selected trooper once, along with its capabilities and dependencies.
6. Recommend the next block based on uncovered or weak capabilities, mission needs, budget and current block synergies; do not mechanically complete every category.
7. Reassess independent attack/scoring routes, deployment, going first/second, and the impact of losing key providers.
8. Validate against the pinned roster, canonical FT chart and applicable rules; verify the final Army export when available.

### Aggregate list summary

Record budget/remaining points, SWC and slots, FT allowances, AVA usage, Regular/Irregular Orders by group, restricted Orders and deployment-dependent availability. For example, an illustrative partial 300-point list may be recorded as 187/300 points, 3.5/6 SWC and 10/15 slots, subject to its actual game format. Record capability counts and named providers, including independently usable gunfighters, ARO, Specialists, DZ defense, midfield denial, anti-heavy, visibility tools, hacking and recovery.

For each coverage area, distinguish primary, secondary and emergency answers, or a deliberate omission. Show the next recommended blocks with their reason, incremental cost and compatibility. A count of zero is not automatically a weakness: weigh faction access, mission and available alternatives.

## Final validation

- Legal Lieutenant arrangement, format-specific points/SWC/slot limits, AVA, unique profiles, Peripherals and legal Fireteam membership/allowance.
- Sufficient flexible Orders in each Combat Group for its planned activations; restricted Orders have useful recipients.
- Independent backup attack and scoring routes where the mission calls for them; range bands and matchup coverage against heavy targets, Mimetism/Camo, MSV, hacking and entrenched AROs.
- DZ and midfield protection or deliberately chosen null deployment; resilience against enemy DZ strikes.
- Recovery reach when valuable recoverable troops justify it; coherent vision, hacking and support synergies.
- Viable first- and second-player plans, late-game scoring, and graceful degradation after losing the primary attacker or command piece.
- Explicit trade-offs instead of requiring every capability.

## Repository placement and authority

- This file is the universal template, including the common capability vocabulary.
- Faction modular block catalogs (including Fireteams): `notes/factions/<FactionFolder>/list-building/list-building-blocks.md` (Kestrel and MO use this location). Existing catalogs may remain at legacy locations until relocated. Use existing folder capitalization. This template does not generate catalogs by itself.
- Use the current `sectorials/` reference and its canonical Fireteam section as roster authority; exact pinned Army data is required when auditing omitted/shared base skills or correcting roster data, as specified by [AGENTS.md](../AGENTS.md).
- Block categories, ratings and tags are tactical analysis rather than official Army characteristics. Link the relevant unit analysis and source roster for concrete entries. Avoid external verification unless the repository's local-reference-first policy calls for it.
- Revalidate affected blocks when profiles, skills, costs or FT rules change; flag obsolete entries instead of silently retaining illegal variants.

Related references: [List-Building Strategy](ListBuilding%20Strategy.md), [sectorial capability access matrix](sectorial-capability-access-matrix-n5-3.md), [list robustness](Strategy/list-robustness-and-threat-coverage.md), [Fireteams and profile evaluation](Strategy/fireteams-and-profile-evaluation.md), [Lieutenant and command structure](Strategy/lieutenant-and-command-structure.md), [Order efficiency](Strategy/order-efficiency.md), [mission scoring](Strategy/mission-scoring-and-specialist-strategy.md), [hacking and network projection](Strategy/hacking-and-network-projection.md), [defensive architecture](Strategy/defensive-architecture-and-reactive-turn.md), [recovery architecture](Strategy/support-architecture-doctor-engineer-servants-and-recovery.md).
