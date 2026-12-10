# InfinityListBuilder implementation status

## Milestone 0.5

- Military Orders and Kestrel now load committed schema-validated JSON as their executable configuration source. The loader retains role indexes, ratings, aliases, evidence, independent support, quantity and parent relationships, and explicit team membership.
- The audit runs every authored formation through the list validator and checks exact profile identities, category and command consistency, quoted costs and Fireteam levels, and equivalent configurations. Checked legal alternatives preserve the exact members. A draft's missing Lieutenant is expected for a non-command package.
- Candidate discovery applies visibility and availability filters, collapses exact equivalents, and returns audited choices. Selection previews and commits use the same revision-checked edit path. Joan LT configurations reuse an existing eligible independent Warcor and can associate a matching Lieutenant already on the list. Joan CoC requires a separate Lieutenant for the complete list.
- The nine structured tactical policies run independently of official legality. Draft candidate priorities use applicable policy effects without overwriting catalog grades. Exposure and primary-piece cost significance are explicit user context because the source defines no universal thresholds.
- Core extensions preview an eligible fourth or fifth member only when it adds a tracked capability or improves the Fireteam level. Budget suggestions are limited to explicitly authored alternatives in the current block that change one purchased profile and preserve its team, role and command requirements. An unavailable swap returns a coverage message.

## Catalog audit

| Army | Blocks | Configurations | Formation checks | Audited valid | Approved | Conditional | Tentative | Quarantined | Rejected | Superseded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Military Orders | 248 | 374 | 493 | 374 | 243 | 108 | 14 | 0 | 0 | 9 |
| Kestrel | 70 | 155 | 179 | 155 | 151 | 4 | 0 | 0 | 0 | 0 |

The formation counts include 670 authored configurations and formation combinations and two derived same-member choices. Historical configurations receive a legality check and remain above under their recorded status. The nine retired legacy block IDs remain outside the executable corpus. The importer generates the full report in `.snapshot/catalog-audit.md` and `.snapshot/import-report.json`.

The one unresolved source discrepancy is the reported inability to join Crusade with Konstantinos FTO despite the pinned unrestricted Wildcard row. The validator reports this combination as unverified. The audited catalog has no unresolved configuration or quote. Both standard rosters are current against their respective immutable pins. Kestrel resolves 40 standard units, 131 selectable options, 14 bundled options and all item labels in November `7.26329.478`.

## Rules and implementation decisions

- The supported preset is a standard 300-point list under N5.3 + FAQ v0.1. The backend evaluates the purchased troopers once and checks budget, AVA, unique choices, Combat Groups, Fireteam membership and allowances, native anchors, FTO, Command, and attachment constraints.
- Snapshot schema 2 separates executable configurations from profile facts. Regenerate snapshots from the earlier Markdown importer. A configuration can contain multiple Fireteams and parent references. The API keeps the single-team field for existing manual edits.
- Order estimates start with selected troopers available and declared teams intact. Off-table or disrupted conditions can be previewed separately. Included Peripherals and alternate forms use the controller purchase. Separately purchased Palbots cost points and use their own AVA but no separate list slot. Fireteam assembly assumes attached Ancillary models are undeployed.
- The default executable catalog contains approved configurations. Conditional and tentative choices require opt-in. Legal manual edits may use a profile that a tactical policy excludes from recommendations.

## Validation and next milestone

- The upstream baseline passed 22 tests. The updated suite passed 32 tests in Python 3.11, including schema checks, quarantine paths, equivalent discovery, roster and attachment regressions, all nine tactical policies, and transactional edits.
- A fresh pinned download and an offline rebuild produced byte-identical snapshots and audit reports. A loopback Uvicorn smoke test covered discovery, configuration selection, preview, apply, complete analysis, undo and stale revision rejection.
- The next milestone adds the playable workspace, SQLite and export, explicit ownership and individual transfers, and UI review of configuration and substitution previews. Curate more substitution data where a useful choice is missing.
- Official Army round-trip validation still needs representative complete lists. Reinforcements, optional formats, mission-specific rules and in-game simulation remain outside the supported preset.
