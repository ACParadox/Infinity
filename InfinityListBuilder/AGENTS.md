# InfinityListBuilder

## Project at a glance

InfinityListBuilder is a project for building army lists for the Infinity tabletop game. Its feature scope and technology stack are open decisions. For list-building work, start with the [repository guidance](../AGENTS.md), the [rules baseline](../rules/README.md), the [sectorial reference design](../sectorials/REFERENCE_DESIGN.md), and the [list-building decisions](../notes/FT-listbuilding-learning.md). Use the [modular list-building template](../notes/modular-list-building-template.md) when working on modular blocks.

- Consult the [older tools](../_old_tools/) for relevant implementation examples.
- Consult the [Infinity maps](../Maps/) for examples when working on map-related features.

## Source of truth and decision priority

1. Follow the user's current request.
2. Read the latest committed project files, design documents, and relevant tests before making changes.
3. Follow the established decisions below unless the user explicitly changes them.
4. For anything still unspecified, choose the smallest reversible implementation and label assumptions.

**Do not silently turn an assumption into a permanent game-design decision.** If a request conflicts with documented design, explain the conflict and its consequences. If repository documents later provide more detailed rules than this file, reconcile the discrepancy instead of quietly overriding either source.

## How to work on a task

Follow the [repository Git workflow](../AGENTS.md#git-workflow) for the initial pull and the final commit and push.

1. **Inspect first.** Check the root README if present, any design docs or ADRs, the relevant scenes, scripts, and resources, and nearby tests. Read only what is needed before broad searches.
2. **State the scope.** Identify the requested feature, the smallest affected subsystem, and any design assumptions or conflicts.
3. **Implement a vertical slice.** Prefer a complete, testable small feature over speculative generic frameworks. Keep changes local and avoid unrelated cleanup.
4. **Keep boundaries clean.** Keep logic independent of the UI.
5. **Validate.** Run the existing project's tests.
6. **Report succinctly.** Explain what changed, which files matter, what tests actually ran and their results, and what remains unverified.

Never claim to have rendered, tested, or validated a change unless the relevant action actually succeeded.

## Definition of done

A coding task is done when the implementation is focused, preserves the rules above, and includes relevant test additions or updates when practical. Validate the change successfully or explain why validation was unavailable. Briefly record any newly chosen design details.

Update this file only when an established convention or design decision genuinely changes. Routine feature additions do not require an update.
