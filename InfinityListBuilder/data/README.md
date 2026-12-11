# Structured list-building catalog format

The versioned JSON files below are the executable configuration sources for the seven established factions. Twenty-one additional catalogs are registered provisionally; see the [expansion registry](../backend/expansion.py) and [expansion scope](../EXPANSION.md). An integrated catalog is not necessarily fully release-accepted; see the [implementation status](../IMPLEMENTATION_STATUS.md). Their Markdown counterparts provide tactical explanations, historical evidence and migration material.

- [Military Orders JSON catalog](../../notes/factions/MO/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/MO/list-building/list-building-blocks.md)
- [Kestrel JSON catalog](../../notes/factions/Kestrel/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/Kestrel/list-building/list-building-blocks.md)
- [NCA JSON catalog](../../notes/factions/NCA/list-building/list-building-blocks.json), [source Markdown](../../notes/factions/NCA/list-building/list-building-blocks.md) and [Agent Maximus Fireteams](../../notes/factions/NCA/fireteams/agent-maximus-fto.md)
- [TAK JSON catalog](../../notes/factions/TAK/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/TAK/list-building/list-building-blocks.md)
- [Caledonia JSON catalog](../../notes/factions/Caledonia/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/Caledonia/list-building/list-building-blocks.md)
- [Steel Phalanx JSON catalog](../../notes/factions/SteelPhalanx/list-building/list-building-blocks.json), [source Markdown](../../notes/factions/SteelPhalanx/list-building/list-building-blocks.md) and [completion checklist](../IMPLEMENTATION_STATUS.md#subtask-10--documentation-and-completion-2026-12-11)
- [White Company JSON catalog](../../notes/factions/WhiteCo/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/WhiteCo/list-building/list-building-blocks.md)
- [Block catalog JSON Schema](../schemas/block-catalog.schema.json)
- [Block catalog template](block-catalog.template.json)
- [Unit and profile template](unit-profile.template.json)

All newly registered catalogs use the same schema and exact-profile audit. They are listed in [EXPANSION.md](../EXPANSION.md) rather than duplicating the registry here.

## Contract

A faction catalog contains an army ID and source revision, block records and complete alternative configurations. Every block keeps its stable ID, role/category indexes, key profiles, tactical rating, status, notes and source references. Configuration records contain exact purchased members (including quantity), zero or more explicit Fireteam definitions, alternative legal-formation claims, preferred group, ratings, support relationships, source quotes and mapping diagnostics.

Each member references the existing backend's five-component profile ID: army/unit/profile-group/base-statline/option. Resolve it against the pinned roster and applicable local corrections. A member may have a parent member reference for separately purchased Servants. Included alternate forms and Peripherals are derived from the roster. Expand quantities into separate concrete instances; never charge a member twice merely because it fulfills multiple roles. Required support such as the MO Joan LT Warcor is independent of Fireteam membership and may reuse an existing eligible instance. Exact-equivalent configurations and aliases are discovery cross-references, not additional purchases.

The unit/profile template documents the data already represented by the backend models: stable IDs, AVA, exact statline and movement, wounds/STR, silhouette, points and signed SWC, list slots, merged base/option skills, equipment, weapons, regularity and restricted Orders, FTO, attachment relationships, provenance and unresolved overrides. Tactical roles, capability tags and suggestions remain separate derived information. The template is illustrative, not an authoritative profile. Do not copy statistics, costs, skills, weapons or AVA into every block; the backend must compute them from pinned source data. A source quote is an audit comparison, never the price charged by the application.

## Editing and verification

Update JSON for a curated membership change. Keep the exact profile key, member identity, category, source reference and tactical status. Add replacement profiles only through curated configurations. To document another formation, keep the same members and record its actual family and allowed type. The validator can also derive same-member Haris and Core choices and report their calculated bonus.

Run `python -m backend.import_data` from `InfinityListBuilder/` before testing or serving updated data. The importer validates the JSON Schema, applies the pinned roster and chart, and generates the complete configuration report. A `mapped` record still depends on a successful audit. Historic statuses remain visible only through source or history access.

The nine shared [tactical rules](tactical-rules.json) use typed predicates and recommendation targets. New rules may use known list-state facts, exact profile or unit selectors, structured capabilities and group relationships. Supply explicit context when a fact depends on the player's plan. Free-form notes remain evidence for humans and are never predicates.

## Physical collection data

[Inventory v1](inventory.json) and [proxy catalog v1](proxies.json) are separate from the roster snapshot and tactical recommendations. Use the [inventory schema](../schemas/inventory.schema.json) for stable physical pool IDs, quantities, exact dimensions where established, ownership, verification and source fields. Use the [proxy schema](../schemas/proxy-catalog.schema.json) for scoped donor-to-target evidence and approval status.

Model IDs expand as `pool-id:index`. A shared model has one pool even when several factions or profiles can use it. A separate recorded pool represents each attached model. Keep unknown quantities as `null` and recorded zero quantities as zero. Record receipt evidence on the primary body instead of duplicating purchase ledger rows. Preserve proposed conversions as separate status from completed conversions. Use `approved` only when the source establishes explicit user approval. [Accounting, evidence and assignment policy](../COLLECTION.md)

## Mission and game-plan data

[Mission data v1](missions.json) defines stable mission IDs, source revisions, two separate Classified references and provisional tactical presets. The [JSON schema](../schemas/missions.schema.json) documents objective timing, point values and typed eligibility clauses. The outer `any_of` array means OR, and all facts within one branch are required for the same trooper. Source digests normalize text line endings and hash the PDF as stored. Update the source revision when changing the scenario source and keep tournament packets distinct. Local user preferences and personal templates use SQLite and portable library JSON. [Planning source and history policy](../MISSIONS.md)
