# InfinityListBuilder implementation status

## Milestone 0

- Python 3.11+, FastAPI, Pydantic, and pytest implement the local backend. The domain and importer run independently of HTTP. SQLite persistence and the React/TypeScript interface are planned for the playable slice.
- The normalized data covers 36 Military Orders and 40 Kestrel standard roster units. Profile IDs encode army, unit, profile group, underlying statline, and exact option. Base and option skills, weapons, and equipment retain distinct fields.
- The importer supports the committed faction catalogs, split catalog discovery, legacy locations, and historical records. It retains exact variants, grades with scope, member tags, and source prose where available. Prose or ranked rows that lack a sufficiently explicit composition remain evidence with a diagnostic.
- Draft validation calculates points, signed SWC allowance changes, group capacities, list slots, AVA, and mutually exclusive units. The standard format requires one Lieutenant and one completed Command arrangement. A Command placeholder can reference a Lieutenant already purchased in an offensive block.
- Fireteam validation checks the declared family and type, eligible profiles and FTO restrictions, native anchors, unit maxima, group, exclusivity, and shared or named allowance buckets. Family Counts-as tags determine the bonus level. An edit replaces the current allocation in a single transaction.
- Orders expose printed training, the estimated flexible pool, restricted resources and deployment-dependent providers. Scenarios can remove a provider or disrupt a team. The code handles FT Master, Inspiring Leadership, Strategos and NCO, along with Tactical Awareness leader restrictions and personal Lieutenant Order effects.
- Capability counts are based on distinct trooper instances. Fireteam membership, conditional network projection, and capability deltas are available for later comparison and recommendation work.
- The API uses revision checks and a process-local lock. Invalid edits do not change the draft. Undo restores prior draft content while the revision advances.

## Data and rules decisions

- Use the September MO and Kestrel roster pins and the explicitly documented November Kestrel Army export. The canonical local Fireteam tables govern formation restrictions. Archived Army metadata supplies display names when IDs resolve. Unmapped labels retain their IDs.
- Kestrel's pinned reference is now current against November `7.26329.478`; the five December 10 Army screenshots verify the previously flagged profiles and their local source corrections. The importer retains reference provenance without the blanket unresolved flag and resolves archived missing item labels. MO retains the documented Konstantinos/Crusade dispute as an unverified composition rather than automatically accepting it.
- Positive SWC allowances reduce neither the actual SWC spent nor the profile cost. Comparison quotes expressed as net SWC are checked against expenditure less allowance.
- Included Peripherals and alternate forms use their controller's purchased cost and slot. Separate Palbot purchases cost points and consume their own AVA while sharing a controller slot. Fireteam checks assume attached Ancillary models are undeployed at assembly time.
- Order estimates assume selected troopers are present, eligible, and their declared Fireteams intact unless a scenario says otherwise. Printed and converted Orders are available separately. An Order Count preview does not simulate Loss of Lieutenant, Retreat, execution of actions, or placement and Integrity during play.
- Catalog recommendations remain tactical. Rejected and superseded choices are retained as evidence, and tactical diagnostics do not invalidate legal manual construction.

## Remaining work

1. Integrate reviewed JSON catalogs, explicit substitutions and structured cross-block rules. Re-run the full importer/rules audit and regression tests after the reference and catalog changes.
2. Expand special rules and attachment coverage as additional formats or armies enter scope. The implemented format excludes Reinforcements, Spec-Ops, Team-Ops, mission overrides, and other optional modes.
3. Build the Military Orders workspace, SQLite storage, versioned export, and richer candidate ordering in Milestone 1. Add explicit block ownership, individual transfers and team repair choices, and role-preserving budget substitutions on top of the existing edit pipeline. Then expose Kestrel with its data status.
4. Compare representative complete lists with official Army before claiming full compatibility. Build deeper tactics, collection and proxy support in the later milestones specified in the design.

## Validation

- 21 automated tests passed in Python 3.11. They cover source round-tripping, the MO Joan and Crosier configurations, Kestrel Griffin/Firefly and Magistrate/Jackal cases, limits, restricted Orders, attachment accounting, and transactional API behavior.
- A fresh download and an offline import generated identical snapshot bytes. The import report identified 52 ranked rows needing additional mapping, 24 Kestrel profile records with unsettled corrections, two item-label diagnostics, the Kestrel coverage flag, and the MO Konstantinos dispute.
- A loopback Uvicorn smoke test exercised the OpenAPI schema, roster statuses, new draft, preview, apply, and complete analysis over HTTP.

## Milestone 0.5 — initial catalog migration

- Committed a versioned [block catalog schema](schemas/block-catalog.schema.json), [block template](data/block-catalog.template.json), [unit/profile template](data/unit-profile.template.json) and [format documentation](data/README.md).
- Initial MO and Kestrel JSON catalogs are adjacent to the existing faction Markdown files. They contain 254 and 72 block/legacy IDs respectively, with 354 and 153 concrete configurations. Nine legacy references have no standalone configuration. Source Markdown is preserved.
- The conversion checked JSON structure, profile references, available raw-pin quotes and internal member/team/support references. This is not a full game-rule or official Army validation. At this initial conversion Kestrel was partial; see the subsequent reconciliation below.
- Remaining: extend the backend JSON loader/models, run a complete semantic legality and recommendation audit, compare to the previous importer and run regression tests before making JSON authoritative at runtime. The existing Milestone 0 backend and tests were not changed or re-run in this documentation/data task.

## Milestone 0.5 — confirmed catalog decisions and roster reconciliation

- Removed all nine retired IDs from the JSON catalogs; retain historical Markdown. MO now has 248 records/374 configurations, Kestrel 70/155, zero unresolved legacy references. Explicit Joan CoC variants exclude independent Warcor; approved three-member teams in Core/Haris-capable families expose both types; two additional exact-member cross-family MO alternatives (MO-FT-89/92) were checked against the pinned chart and added. Sforza solo and two Drummer active loadouts are approved situational choices. No uncurated automatic profile substitutions. Conditional/tentative choices are opt-in; optional Core extensions are preview-only. Added central [structured tactical rules](data/tactical-rules.json).
- Kestrel November pin and screenshot audit: 40 standard units, 131 selectable options and 14 bundled sub-options; numeric base stats, AVA, option IDs/costs, source labels, canonical chart rows/types and reverse index coverage reconciled. The September and November chart payloads match. Marked the reference current for the stated pin. Shared MO Crux PS corrections recorded. Removed blanket profile-correction flags in importer, resolved missing metadata labels and updated expected roster status in tests.
- Remaining technical work: full JSON loader, full runtime semantic audit of each catalog configuration, predicate evaluator, regression execution, and complete official Army round-trip. Source/structural checks passed; no new Python test execution or live Army compatibility claim.
