# Structured list-building catalog format

The versioned JSON files below are the initial conversion of the curated faction catalogs. They are intended to replace Markdown as the executable configuration authority after the Milestone 0.5 backend migration and audit.

- [Military Orders JSON catalog](../../notes/factions/MO/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/MO/list-building/list-building-blocks.md)
- [Kestrel JSON catalog](../../notes/factions/Kestrel/list-building/list-building-blocks.json) and [source Markdown](../../notes/factions/Kestrel/list-building/list-building-blocks.md)
- [Block catalog JSON Schema](../schemas/block-catalog.schema.json)
- [Block catalog template](block-catalog.template.json)
- [Unit and profile template](unit-profile.template.json)

## Contract

A faction catalog contains an army ID and source revision, block records and complete alternative configurations. Every block keeps its stable ID, role/category indexes, key profiles, tactical rating, status, notes and source references. Configuration records contain exact purchased members (including quantity), zero or more explicit Fireteam definitions, alternative legal-formation claims, preferred group, ratings, support relationships, source quotes and mapping diagnostics.

Each member references the existing backend's five-component profile ID: army/unit/profile-group/base-statline/option. Resolve it against the pinned roster and applicable local corrections. A member may have a parent member reference for separately purchased Servants. Included alternate forms and Peripherals are derived from the roster. Expand quantities into separate concrete instances; never charge a member twice merely because it fulfills multiple roles. Required support such as the MO Joan LT Warcor is independent of Fireteam membership and may reuse an existing eligible instance. Exact-equivalent configurations and aliases are discovery cross-references, not additional purchases.

The unit/profile template documents the data already represented by the backend models: stable IDs, AVA, exact statline and movement, wounds/STR, silhouette, points and signed SWC, list slots, merged base/option skills, equipment, weapons, regularity and restricted Orders, FTO, attachment relationships, provenance and unresolved overrides. Tactical roles, capability tags and suggestions remain separate derived information. The template is illustrative, not an authoritative profile. Do not copy statistics, costs, skills, weapons or AVA into every block; the backend must compute them from pinned source data. A source quote is an audit comparison, never the price charged by the application.

## Migration status and validation

The initial conversion retains all referenced IDs from both source catalogs: 254 MO records (354 configurations) and 72 Kestrel records (153 configurations). Six MO and three Kestrel legacy IDs have no standalone structured configuration; their source references and status remain in the JSON. The conversion expands explicit base/alternate rows, shared-anchor ranked rows, the current command/cheerleader rules, and selected documented prose substitutions. Other open-ended prose variants, exact role/rating scope and conditional tactical relationships require further review; their Markdown source and notes are preserved.

Structural/schema-subset checks, unique IDs, member/team/parent/support and equivalence references, pinned profile identities, and available raw-pin cost quotes were checked during conversion. The `mapped` flag describes that mapping step only, not final official legality. No Python backend audit or official Army round-trip has been run on these JSON files. Kestrel is still partial, and the previous unresolved profile corrections remain relevant. Do not promote a tentative, rejected, superseded or unreviewed record to a default recommendation; a tactical exclusion is not a game-rule prohibition.

## Next implementation task

The existing Milestone 0 Python importer still consumes Markdown. Add schema validation, a full-configuration JSON loader, model extensions for role-scoped variants and independent support, deterministic snapshot construction and semantic audits using the existing rules engine. Verify every executable configuration, source quote, exact profile key, category/status and latest personal preference. Report and quarantine unresolved or illegal choices. Retain a legacy Markdown migration path for other factions as necessary, but never load both copies of the same catalog as independent purchases.

Once the audit and regression parity are complete, use JSON as the sole editable source for executable block membership and variants; use Markdown for narrative, analysis and historical evidence or generate a readable view from JSON. Do not silently update both as competing authorities. No new application runtime behavior is introduced by the data conversion.
