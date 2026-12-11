# InfinityListBuilder tactical advisor

## Provider evidence and assumptions

- Exact purchases are the unit of analysis. A profile combines pinned base and loadout data. A curated role attaches to a selected configuration's key profile or to a single unambiguous member. Manual primary and secondary roles and the player's designated expensive primary contribute assigned attack routes. Technical items still appear for manually bought profiles without an assigned role.
- `covered` means at least two usable independent domains. `thin` includes a single domain or providers whose conditions are still unresolved in play. The other states distinguish a missing roster option, a capability absent from the resolved faction data, uncertain evidence, and a deliberate omission. The analysis reports uncertain White Noise coverage because the snapshot does not establish the full hacking-program inventory. Unique Specialists are counted once per purchase. Specialist types and independent scoring domains are counted separately.
- An intact Fireteam shares one failure domain. A disruption splits surviving purchases into separate domains and removes their linked bonuses. Losing one member assumes a departing non-leader. The original formation persists with eligible survivors and its bonus is recalculated, subject to supported cancellation conditions. The entire-team scenario removes the members from availability and preserves the purchased points and slots.
- Deployable network tools require a placement assumption. A Pitcher assumes a successful launch only when its provider is selected as placed. Hacking with projected reach is conditional until the necessary provider is usable. Recovery involving a Doctor or Engineer is also conditional because the advisor lacks position, target access and battlefield context.
- Group Orders use the existing Order engine. NCO shares eligible Lieutenant Orders. Strategos conversion uses those Orders before NCO can access them. Tactical Awareness remains a personal Order with an eligible activation. TAGCom requires a live TAG in the same group. Scenario numbers assume surviving troopers and their supported Order sources have deployed. They do not model future spending, enemy reactions, terrain, target reach, or an entire Loss of Lieutenant turn.

## Tactical policies and sources

The original nine authored policies retain their recommendation statuses. Steel Phalanx reuses the TAG recovery and independent backup policies and adds three scoped rules derived from its committed list-building guidance. Deliberate omissions suppress matching recommendations. Supplemental relationships are derived whenever their exact prerequisites are present. [Structured tactical rules](data/tactical-rules.json), [Fireteam and list-building learning](../notes/FT-listbuilding-learning.md)

| Relationship | Basis |
| --- | --- |
| Compatible visor and Smoke, hacking projection, independent roles, recovery potential | [Modular list-building template](../notes/modular-list-building-template.md) |
| Conditional network placement and TAGCom group requirement | [Pitcher](../rules/4_Ammunition%20and%20Weaponry/Pitcher.md), [TAGCom](../rules/5b_Special%20Skills/TAGCom.md) |
| Surviving Fireteam, levels, and Kestrel's FT Master exception | [Fireteam rules and FAQ](../rules/README.md), [Pinned Kestrel Fireteam chart](../sectorials/panoceania/kestrel-colonial-force.md) |
| Restricted Orders and Group pools | [Existing rules engine](backend/rules.py) |

## Steel Phalanx integration (702)

- The default 34-point, five-Regular Cheerleaders purchase supplies three inherent Repeater providers (two Lamedhs and a Baggage Probot). Both Netrods are deployment-dependent; the Order pool assumes successful deployment unless the user marks them unavailable. Removing or losing a member does not refill the starting package.
- Hector LT Plasma and Spitfire have two Lieutenant Orders. With Strategos enabled these become two flexible Regular Orders in Hector's group, leaving no restricted Lieutenant Orders for NCO. Disabling conversion creates one shared two-Order source, usable by Hector or eligible NCOs; an unavailable Hector removes his own Regular Order and both Lieutenant Orders. No automatic succession or Loss of Lieutenant turn is simulated.
- A linked Lieutenant's personal Lieutenant Order may break the Fireteam; eligible NCO use is distinct. Tactical Awareness on Agamemnon, Arjuna and Daleth is personal, not pooled, and its provider must lead when activating a Fireteam. Linked Impetuous activations remain unavailable while linked. Scylla/Charybdis FTO supplies two paid Regular Orders; synchronized Charybdis supplies none separately.
- Exposed Lieutenant advice asks for an independent Myrmidon Officer CoC option only when no independent succession provider exists. TAG repair and independent backup are optional suggestions, not mandatory purchases. The Tech-Bee policy is not extended to this faction.
- The separate Pitcher recommendation is conditional on needing ranged hacking projection. Existing Repeaters are still credited in the shared projection capability; they do not satisfy the Pitcher-specific suggestion. Only the two authored Thamyris/Scylla Pitcher configurations are in the Network projection category; selecting any Pitcher elsewhere suppresses the suggestion. The advisor does not assume a successful Pitcher placement.
- Contextual rankings retain the existing provisional weights, catalog status and grades. The resolved or new recommendation appears in the explanation; no additional numerical Pitcher preference is introduced. Unlimited Fireteam allowances carry no scarcity penalty. Core extensions stop at the pinned four-member maximum.

Sources: [Steel Phalanx catalog guidance](../notes/factions/SteelPhalanx/list-building/list-building-blocks.md), [pinned roster and chart](../sectorials/aleph/steel-phalanx.md), [regression coverage](tests/test_steel_phalanx.py). The added regressions cover exact Order sources, casualties, formation disruption, advice suppression, contextual ranking, and extension limits. Runtime execution and browser acceptance are pending; see [implementation status](IMPLEMENTATION_STATUS.md#subtask-5--tactical-advisor-and-order-economy-integration-2026-12-11).

## Provisional ranking policy v1

Mission and personal factors layer onto this All-comers ranking, with their contributions shown separately in the candidate or preview. Collection feasibility still uses the shared collection validation and can block an otherwise legal edit in a restricted mode. [Mission weighting and preference precedence](MISSIONS.md)

The score is the sum of visible whole-list factors. The configuration records the weights, per-capability focus and search limits. These are provisional implementation choices. Grade, evidence status, official validation and affordability have their own fields. Contextual sorting keeps approved results ahead of opt-in evidence and preserves an absent grade. [Versioned policy](data/advisor.json)

| Factor | Initial value |
| --- | --- |
| First usable provider, first conditional or blocked provider, independent backup or enabled provider, shared redundancy | +4, +2.5, +2, −1 times capability focus |
| Last provider or last usable independent domain lost, other redundancy lost | −8, −1 times capability focus |
| Synergy gained or lost | +5 or −5. Conditional synergy receives half credit. |
| Flexible Regular Orders and Fireteam levels | +1 per marginal Order or level. Each factor is capped at ±3 Orders or ±2 levels. |
| Group access and Order support | +1 per additional usable group times focus. −2 for each extra assigned attack route beyond one route per two flexible Group Orders. |
| Budget and opportunity cost | −1 per 15 points, −1 per net SWC and −2 per additional capped allowance. Savings reverse the corresponding resource cost. |
| Additional concentration, mixed movement, protected loss | −1 per 50 extra points in the most expensive linked team, −1 per additional mixed-movement team and −20 per protected capability reduced. A protected loss also blocks apply. |

Projection, assigned attack routes and E/M have focus 2. Hacking, Specialists, anti-heavy tools, Engineer, Doctor, succession, TAGCom, dedicated ARO, midfield denial and MSV2 have focus 1. Other tracked capabilities appear in deltas without a universal score weight. The Advisor highlights exact-tie target proximity after ranking complete savings above partial adjustments and ranking by fit within each group.

The bounded next-edit search samples up to 42 approved configurations across nine roles, six accepted variants per purchased block, four candidate Core extensions per eligible team, a targeted TAGCom move, and up to two audited swaps per supported budget direction. It returns up to eight improving edits. Optional Core extensions are checked legal additions presented for explicit approval. They do not declare new curated purchase or substitution relationships.

## Example decisions and substitution coverage

| Army | Examples from the regression and browser workflows | Variant audit |
| --- | --- | --- |
| Military Orders | In the full 298-point list, moving the Tech-Bee to the TAG's group enables TAGCom at zero points. The selected Joan can compare exact independent, Duo and Haris packages, and the advisor flags the separate Military Orders Core if a proposed Crusade Core exceeds the allowance. With a Hacker and no projection, the Order Sergeant FTO's Pitcher outranks an additional profile without projection under the default settings. | 134 approved or conditional same-block configuration pairs differ by exactly one purchased profile before formation, status and draft checks. |
| Kestrel | In the full 295-point list, moving the Tech-Bee to Group 2 supports the Squalo. The compact Griffin Duo can retain better contextual fit than an audited Haris. The Hetkari Duo has a validated −3 point Pathfinder swap that keeps its Fireteam configuration. | 161 same-block pairs meet the same initial one-purchase screen. |

These pair counts describe the authored candidate pool, before exact Fireteam preservation, lock, command, budget and swap checks. The complete Military Orders example offered no small points-saving swap for its selected Joan Haris or Crosier Core. Exact recovery or projection swaps that preserve those teams would fill a gap. The independently bought Kestrel Squalo also has no audited single-profile swap in place. The Advisor only derives replacement paths from a selected, matching catalog configuration. No catalog records were authored from these gaps.

## Runtime and validation

The server precomputes roster item evidence for its snapshot, caches filtered catalog indexes, and reuses baseline evaluations and next-edit results by full draft content, including its list revision, snapshot, locks and player context. Preview scores reuse the official analysis of each resulting draft. Candidate contextual scoring is opt-in and skips building a full impact for rejected edits. The browser opens detailed analysis on demand. The SQLite workflow uses existing revision checks and preview/apply endpoints.

A local Python benchmark measured median next-edit evaluation of 386 ms for the complete Military Orders sample and 266 ms for Kestrel over five first evaluations on distinct revisions. Cached calls took under 0.1 ms. Exact-profile formation comparisons of 13 and 22 alternatives took 45 and 61 ms. Whole-catalog contextual browsing on an empty draft returned 227 Military Orders and 150 Kestrel configurations in 349 and 216 ms through the test API, with uncompressed JSON of about 1.6 MB and 0.95 MB. Formation auditing and per-option explanations account for the higher cost when browsing without filters.

The original two-faction benchmark above is historical; the shared advisor now runs for the registered standard 300-point N5.3 factions. Saved lists still require their original snapshot. The Konstantinos/Crusade issue remains unverified. No official Army round trip was performed.
