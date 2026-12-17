# InfinityListBuilder

InfinityListBuilder is a local web application for assembling and checking modular Infinity army lists. It supports standard 300-point N5.3 + FAQ v0.1 lists for Military Orders, Kestrel Colonial Force, Neoterran Capitaline Army, Tartary Army Corps, Caledonian Highlander Army, Steel Phalanx and White Company. Steel Phalanx (702) implementation, documentation and supported-scope acceptance are complete (2026-12-11). Its 136-configuration catalog uses the immutable Army pin `7.26246.159`; new standard drafts start with an editable 34-point Cheerleaders package. The solo and synchronized Scylla lists passed user-reported official Army I.T.S. checks. The November Markdown chart importer regression is resolved: the user reported 136/136 valid configurations, 128 backend tests, two frontend unit tests, and all 12 browser tests passing, including the production build. The 293-point paired Scylla official roster and code are captured; its audit-only regression and official I.T.S. Check passed. The catalog is promoted to `backend_audited_and_accepted`; P4 subsequently adds production standard-roster Army code import/export with explicit compatibility boundaries; see [Army exchange](ARMY_EXCHANGE.md). See [Steel Phalanx completion and acceptance checklist](IMPLEMENTATION_STATUS.md#subtask-10--documentation-and-completion-2026-12-11) and [official Army audit](STEEL_PHALANX_ARMY_AUDIT.md). Their JSON catalogs supply curated choices alongside exact manual roster selection. White Company (909) is registered against the immutable November Army revision 7.26329.480 with its 85 blocks, default 22-point Cheerleaders foundation, scoped collection mappings and paired Scarface purchase. Static source checks and the shared runtime import and backend regression passed in the supplied local results; dedicated White Company browser and official Army acceptance are separate. See [White Company integration](IMPLEMENTATION_STATUS.md#white-company-integration-2026-12-11).

## Additional factions (provisional)

The [catalog expansion](EXPANSION.md) adds 38 provisional armies to the seven established factions. Run the importer with `--download` after pulling to refresh all 45 selector entries. Enable **Conditional & tentative** for tentative blocks. Only configurations passing the supported rules audit are selectable. Unsupported purchases remain withheld and diagnosed.

## Install and import

Run from the repository root with Python 3.11+ and a current Node.js LTS installation. Initial dependency installation and pinned data download need network access.

~~~powershell
Set-Location InfinityListBuilder
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m backend.import_data --download
npm.cmd ci --prefix frontend
npm.cmd run build --prefix frontend
./Start-InfinityListBuilder.ps1
~~~

Open [the local workspace](http://127.0.0.1:8002). The launcher serves the production frontend and API on localhost. Press Ctrl+C in its terminal to stop it. On macOS or Linux, use `.venv/bin/python`, `npm`, and the direct Uvicorn command below. After setup, startup and list editing work offline. Re-run the importer without `--download` after updating catalog or reference files. It verifies the cached Army exports against their immutable digests.

The importer writes `.snapshot/snapshot.json`, a machine-readable `.snapshot/import-report.json`, and a readable `.snapshot/catalog-audit.md` with every configuration and formation checked. These outputs and the source cache are local artifacts. Regenerate the snapshot after updating the backend or catalog sources.

## Run the application directly

~~~powershell
.\.venv\Scripts\python.exe -m uvicorn backend.api:create_app --factory --host 127.0.0.1 --port 8002
~~~

The service loads one snapshot per process and autosaves edits, undo/redo history, locks, and tactical context in `.local/lists.sqlite3`. Set `INFINITY_LIST_BUILDER_DB` to choose another database or `INFINITY_LIST_BUILDER_SNAPSHOT` to explicitly reopen a saved list on a historical snapshot. Older lists remain visible and their native JSON can be exported. Editable validation requires their original snapshot.

## Infinity Army exchange

Use **Import Army code** to paste a code or official list URL and create a new saved roster. Use **Export Army code** to copy a round-trip-validated code or open the official Army interface. Rebuild the active snapshot after upgrading. Keep native JSON for Fireteams and all application-specific context. The application does not claim official I.T.S. acceptance from a local round trip.

Generate the per-army official check queue after the importer:

~~~powershell
.\.venv\Scripts\python.exe -m backend.army_audit
~~~

Open `.snapshot/army-its-audit.md` for candidate links and `.snapshot/army-its-audit.json` for exact profiles and results. [Compatibility scope, evidence and test procedure](ARMY_EXCHANGE.md).

## Tactical advisor

Open **Tactical advisor** from List analysis to inspect exact providers, Group Order access and shared Fireteam dependencies. Mark deliberate omissions or protect capabilities from edits that would reduce their coverage. The catalog defaults to grade order. Select **Contextual fit** to rank available formations against the current army and expand **Explain ranking** for the factors and capability changes.

Use **Next edits** for a short list of single changes, **Fireteam comparison** for exact audited alternatives, and **Resilience** for hypothetical availability. The **Baseline purchase** control compares replacements of that specific block and shows conflicts with other existing teams. Use **Manage → Duplicate list** and then **Compare lists** to inspect saved variants side by side. All purchases, transfers and substitutions use **Review change** and **Apply change**. The budget panel accepts separate points and SWC limits and can include explicitly labeled partial adjustments. [Advisor evidence, weighting and coverage](ADVISOR.md) · [Steel Phalanx advisor integration](ADVISOR.md#steel-phalanx-integration-702)

## Automatic list generation (M6A)

Open an army list and choose **Generate lists**. Choose **Extend current list** to retain all existing troopers, Fireteams, populated blocks and physical miniature locks, or **Start from empty** to create alternatives without the current purchases. The original list is never overwritten. Any registered army can use the same generator against its pinned roster and approved curated catalog.

Set a points cap, minimum points, maximum net SWC, minimum flexible Regular Orders, mandatory unit or exact profile quantities, and an optional exact Lieutenant. Points and SWC are search limits within the standard 300-point format, not a new Army game format. Collection mode and conditional-proxy preferences default to the source list; no new approvals are created automatically.

The bounded search tries balanced, Fireteam, specialist, heavy-attack and order-efficiency priorities. Every accepted candidate passes complete local rules validation, mandatory constraints, restricted-mode physical matching and the existing exact Army code round trip. Candidate diversity uses purchased unit composition, not just loadout or Combat Group changes. Results show group Orders, exact roster, Fireteams, miniature coverage, strengths and weaknesses. Choose **Save as new list**, **Copy Army code**, or **Open in official Army**. Native saved lists preserve Fireteams and collection metadata; official Army code does not.

Defaults: 295–300 points, net SWC at most 6, at least 10 flexible Regular Orders, three alternatives, 16 search attempts and seed 42. The search is heuristic, not exhaustive; it can return fewer candidates than requested. The seed and attempt budget are editable. Relax constraints or increase attempts if necessary. No local result is an official I.T.S. acceptance claim.

- `POST /lists/{id}/generate`: read-only generation with expected list and inventory revisions, optional empty start, search targets and seed.
- `POST /lists/{id}/generate/save`: revalidate a selected candidate, then save an independent revision-zero list.
- Local verification: `python -m pytest tests/test_generator.py -q`; full verification via the existing verification batch script. Connector edits have not executed the runtime or browser suite.

## Whole-list optimization (M6C)

Open a complete locally validated list and choose **Optimize list**. Unlike generation, optimization may replace unlocked purchases and Fireteams. It searches connected purchase components: owning/reference blocks, Fireteam members, attached bodies and reviewed grouped/dependent purchases. A locked trooper, block or physical miniature protects its connected component. The current Lieutenant is protected by default; uncheck **Keep current Lieutenant** to allow its replacement (explicit locks still apply).

The search tests atomic Combat Group moves and two-component swaps, plus removal and refill of one or two connected components. It prioritizes expensive linked purchases and potentially redundant specialist support, using rotating generation strategies to spend the freed budget on new purchases. A post-refill Group move is also explored. The original roster is never changed; every returned candidate meets the requested points range, net SWC cap, flexible Order minimum, complete local rules, existing collection restrictions, tactical capability protection and exact Army-code round trip.

The comparison uses the original list as the baseline. Tactical quality rewards independent usable providers, secondary attack routes, flexible Orders, useful Fireteams and synergy, with penalties for group Order pressure and linked concentration. Resilience uses the worst remaining usable attack/scoring routes and flexible Orders across the unavailable highest-cost attacker, largest disrupted Fireteam and unavailable Lieutenant scenarios when applicable. Mission suitability uses the saved mission's source weights and objective coverage; miniature availability distinguishes exact, approved proxy, conditional and unresolved bodies. The four dimensions have configurable weights; total score also includes the existing advisor's relative personal preference adjustment and a small points-utilization tiebreaker. Scores are heuristic and not normalized or win probabilities. Loss of Lieutenant, succession, future Order expenditure, actual mission scoring and opponent deployment are not simulated.

Review the comparison table, coordinated changes, stress-test outcomes, remaining weaknesses and advisor factors. Game-plan notes remain intact; review any references to removed purchases. Select **Save as new list** to preserve native Fireteams and collection metadata, or export the official Army code. The save route revalidates source/inventory revisions, source context, locks, limits and local roster legality. A negative score delta is a trade-off, not a recommended replacement; if no positive alternative is found, retain the original.

Defaults: 295–300 points, net SWC at most 6, at least 10 flexible Regular Orders, four alternatives, eight replacement neighborhoods, two refill attempts per neighborhood and seed 42. This is a bounded neighborhood search, not exhaustive optimization; some armies or strict collection modes may return few or no alternatives. All 45 registered armies use the same validation pipeline; breadth and tactical quality still require runtime testing.

- `POST /lists/{id}/optimize`: read-only complete-list search and comparison.
- `POST /lists/{id}/optimize/save`: independently revalidate and save the selected alternative.
- Local regression: `python -m pytest tests/test_optimizer.py -q`. The connector implementation has not executed the runtime or browser suite.

### Provisional roster support and tactical quality (M6 P0/P1)

Generation and whole-list optimization can now search the locally supported subset of all 45 registered armies. The 38 expansion armies retain their original `partial` roster verification and `unverified` complete-analysis status. The search-specific validation gate permits only the registered expansion-wide `roster-coverage` warning; ordinary rules errors, incomplete final lists, unknown profiles/families/allowances, unresolved profile corrections, special Fireteam conditions, missing catalog entries and selected units involved in unresolved grouped roster relations remain blockers. Candidate save endpoints independently repeat the checks. No faction verification, inventory approvals or underlying Army sources have been promoted or changed.

Both search dialogs offer **Include audited tentative and conditional tactical configurations**, disabled by default. Opt-in includes only configurations with supported audited formations and retains the original tactical status. Unreviewed and historical recommendations remain excluded; collection proxy approval is separate. Independent candidate saves carry and recheck the opt-in. The all-army benchmark explicitly opts in to exercise the available expansion catalogs and records the original validation status in its JSON report.

Independent and otherwise unclassified profiles now receive derived gunfighter evidence from exact named weapons and BS: plausible primary (strong active-turn weapon, BS 12+), plausible secondary (qualifying secondary weapon at BS 12+ or strong weapon at BS 11). Total Reaction and Neurocinetics are excluded from automatic classification; authored attacker and ARO roles take precedence. Basic sidearms, Flash Pulse and ordinary disposable weapons alone do not qualify. This is a conservative heuristic, not a combat simulation. The generator and refill search favor a primary and a second independent attack domain rather than two models in the same Fireteam. Both generation ranking and the optimizer penalize missing usable primary (-24) and fewer than two independent usable attack routes (-12); optimizer adds six points for two or more independent routes. Explicit intentional omissions are respected in scoring.

The existing 45-army smoke test and full acceptance benchmark now exercise the supported subsets rather than rejecting all provisional coverage warnings. The representative Army-code audit remains unchanged by default. New `tests/test_search_support.py` covers coverage warnings, rejection of other diagnostics, grouped-relation scope, tentative opt-in and derived attack roles. Rerun the full benchmark after pulling; previous 7-army timings and score gains are not directly comparable to the updated scoring model.

### M6 P2 — meaningful improvement and benchmark robustness

The December 15 P0/P1 full benchmark (seed 42) exercised all 45 ordinary and curated armies, plus 17 of 45 collection-restricted armies, with zero errors and no configured gate failures. The other 28 collection seeds were not constructed. The slowest completed optimizer call was 8.817 seconds. Those results predate the P2 score changes; they are not directly comparable to the new results.

The optimizer defaults to a minimum strictly positive five-point weighted score gain. Change **Minimum score improvement** to adjust the threshold. It returns fewer candidates (possibly none) rather than padding recommendations with weaker rosters. Explicitly enable comparison alternatives to inspect marginal, tied or inferior results; the same opt-in is checked on independent saves. Results show the number of legal alternatives above/below threshold and best observed gain, even when no recommendation qualifies.

Specialist scoring uses three full independent-domain credits and 0.25 for each of the next two, capped at 3.5. Generation's purchase-ranking specialist bonus similarly diminishes with existing specialist count, while final generation scoring uses independent domains. Optimization also limits repeated specialist, mobile specialist and scoring-order-access rewards in the mission score, leaving mission objective and Classified coverage intact. These initial weights remain heuristic.

The full benchmark defaults to four all-army cases and seeds 42, 43 and 44, plus two committed reference rosters per seed (546 planned cases). The strong case optimizes a curated roster first with 12 neighborhoods and three refill attempts, then tests it with the production search and a separate random seed. No further gain on a strong starting list is a valid outcome. The additional reference case uses the exact 300-point Caledonia and 293-point Steel Phalanx linked Army audit fixtures, preserving their original Fireteams and recorded provenance. These are existing authored lists, not evidence of competitive optimality. The Steel Phalanx candidate floor is 293 rather than 295 to preserve same-budget comparison. Manual seeds may be supplied as a JSON array containing native exported lists or portable list exports (one per army), preserving exact Fireteams and user context. For example:

~~~powershell
.\.venv\Scripts\python.exe -m backend.optimizer_benchmark --cases manual --manual-seeds my-manual-lists.json --armies 103 107 702 --seeds 42 43 44 --strict
~~~

Manual seed coverage depends on actual supplied lists; no synthetic list is labelled manually curated. Seeds must use the active snapshot and pass supported rules, 295–300 points and ten flexible Regular Orders. Collection failures are classified as inventory-bound only when no eligible Lieutenant body exists or an optimistic sum of maximum points per distinct compatible physical model is below 295. Otherwise the bounded search remains inconclusive. These are necessary conditions, not a general proof of feasibility. Actual user inventory, mapping and proxy approvals are unchanged.

Reports include meaningful same-budget improvements, all-planned versus tested-only rates, per-seed breakdowns and collection feasibility evidence. Ordinary quality gates apply independently to every seed, including the meaningful tactical gain rate; ordinary, curated, strong and committed reference seed coverage is required. Strong, reference and manual cases have no mandatory improvement rate. The benchmark explicitly enables comparison-only candidates for diagnostic visibility.

### One-command full verification (Windows)

From the InfinityListBuilder directory, run:

```powershell
.\verify-infinity-listbuilder.bat
````

The batch pulls main, rebuilds the pinned snapshot, runs backend regressions, the InfinityDB audit, frontend unit tests, the production build/typecheck and browser tests, the local Army-code round-trip audit, and the full strict optimizer benchmark using its default cases and seeds. It stops with a nonzero exit code on the first failed step; no separate benchmark command is required. Reports are under `.snapshot`, including `optimizer-benchmark.json` and `optimizer-benchmark.md`. The local Army-code audit writes to `.snapshot/verification-army-audit` to avoid overwriting separately recorded official I.T.S. evidence. Actual official Army I.T.S. checks still require external interaction. Existing Python virtual environment, npm dependencies and Playwright browser installation are prerequisites.

### M6C all-army performance and quality acceptance

The regular pytest suite now runs a deterministic optimizer smoke test against all 45 registered armies. It independently validates every returned candidate, checks that original selections and locks remain intact, verifies the Army code round trip, tests physical model assignment and reconciles weighted scores. It also rejects an optimizer that returns no alternatives, never changes purchase composition, or never produces a tactical improvement anywhere. It writes `.snapshot/optimizer-smoke/optimizer-benchmark.md` and `.json`. Smoke uses two replacement neighborhoods and one refill attempt; its minimum points/Order floors are capped at the achieved input values to exercise underfilled audit rosters. The production acceptance benchmark below uses the normal 295–300 point and ten flexible Regular Order targets.

Run the full benchmark after rebuilding the snapshot:

~~~powershell
.\.venv\Scripts\python.exe -m backend.optimizer_benchmark --strict
~~~

This attempts four cases for each of the 45 armies over three seeds, plus two reference cases per seed (546 planned cases): ordinary representative roster, an audited Fireteam roster, an actual collection-restricted roster, and an already optimized strong roster. It uses an isolated in-memory library, four rotating mission presets, and the production optimizer's eight neighborhoods, two refill attempts and four alternatives. Collection seeds may be unavailable and are reported separately.

Reports: `.snapshot/optimizer-benchmark.md` and `.snapshot/optimizer-benchmark.json`. The JSON includes every alternative, Army code/URL, baseline and candidate dimension scores, stress scenarios, purchase changes, missing bodies, runtime and reasons for unavailable cases. Compare same-budget gains (within five points of the source), not just improvements caused by spending more points.

Provisional full-benchmark acceptance gates:

| Metric | Target |
| --- | --- |
| Ordinary, curated and strong coverage and validation | 45/45 each per seed, zero errors |
| Candidates for ordinary armies | At least 90% |
| Positive and meaningful total score with tactical/resilience/mission gain | At least 50% of ordinary armies per seed |
| Actual purchase-composition change | At least 50% of ordinary armies |
| Individual completed optimizer call | At most 30 seconds |

The timing threshold is an elapsed-time check, not a forced timeout; adjust for hardware after the first measured run. The percentage targets are proposed initial gates, not measured baselines. The report also separates coordinated replacements, Fireteam changes and same-budget tactical gains. Without `--strict`, correctness errors still produce a nonzero exit status, but provisional quality/performance misses are only reported. Neither heuristic score improvement nor local export establishes real-world tactical superiority or official I.T.S. acceptance.

Useful targeted runs:

~~~powershell
# All 45 ordinary rosters using production settings
.\.venv\Scripts\python.exe -m backend.optimizer_benchmark --cases ordinary --strict

# Fast all-army smoke test, with console progress
.\.venv\Scripts\python.exe -m pytest tests/test_optimizer_benchmark.py -v -s

# Selected armies, all four cases, and another seed
.\.venv\Scripts\python.exe -m backend.optimizer_benchmark --armies 103 107 702 --seed 43

# Adjust provisional thresholds for measured hardware
.\.venv\Scripts\python.exe -m backend.optimizer_benchmark --strict --max-seconds 60
~~~

The runner supports `--seed`, `--seeds`, `--min-gain`, `--candidate-rate`, `--improvement-rate`, `--composition-rate`, `--profile smoke` and `--output` for separate report directories. Actual runtime and quality results remain pending local execution.

## Advanced gunfighter evaluation (M7A)

Open **Compare gunfighters** on a saved list to examine modeled weapons for its troopers. Select up to two, sort by active quality, ARO quality or active quality per 100 package points, change range (1–96 inches) and toggle Partial Cover for either side. The default archetypes are fictional light infantry (BS12/ARM1/BTS0/VITA1, Combi Rifle at 12"), evasive sniper (BS12/ARM2/BTS3/VITA1, Mimetism -6, MULTI Sniper at 30"), and heavy armour (BS14/ARM6/BTS6/3 printed durability, HMG at 20"). All are in cover by default. The optimizer and generator use these same default matchups; custom report settings do not change list data or optimizer policy.

The engine in `backend/combat.py` uses the 63 selected rolled single-target weapon modes in `data/combat-weapons.json`, transcribed from the repository's N5 Weapon Chart with the original source blob SHA. The mode table retains chart range bands, PS, Burst, ammunition, save attribute and saves per hit. It calculates deterministic analytic probabilities from the opponent's maximum normal success (conditional on no critical), multinomial retained-hit counts and convolution of independent saving rolls. Both critical sides cancel; lower/equal normal results cancel; Special Dice increase rolled but not retained Burst. AP rounds the base ARM/BTS up before Cover, K1 uses ARM=0, DA/EXP and combined ARM+BTS use the chart's save counts, combined criticals add one ARM save, and T2 critical extra saves inflict one rather than two wounds. Supported profile extras are explicitly interpreted, including native +1B, +1SD, SR-1 and the verified PS=6 override. Unknown extras are not guessed.

The report shows own/opposing SV/B/SD, hit, wound and printed VITA/STR exhaustion probabilities, expected uncapped wounds, and expected repeated exchanges to exhaust printed VITA/STR if the engagement stays unchanged and retaliation is ignored. Mimetism, MSV, Marksmanship, X Visor, Limited Cover and No Cover affect applicable attack/save modifiers; Fireteam L2+ adds one Special Die, L4+ adds one BS, with no automatic Burst increase. Total Reaction/Neurocinetics use their respective active/reactive Burst rules. Compare linked effectiveness to the same profile at level zero, with the entire team cost included in package efficiency.

Scoring retains existing curated roles and failure domains. The highest supported active provider and the highest independent backup contribute bounded utility (8× and 4×, with a small capped efficiency adjustment); the best dedicated ARO contributes up to its 3× utility weight. Utility rewards wound conversion and survival. The combat contribution is included **once** in absolute tactical quality, and appears separately for explanation; the relative advisor factor is not added again to the absolute score. Completed generated lists/refills also use this contribution. Neither model score nor role suggestions change legality, locks or collection approvals.

**Scope:** this is a single-target rolled shooting model, not a full combat simulator. Unsupported weapons/modes (including Continuous Damage and BioWeapon modes), template collateral, Disposable depletion, movement, Smoke/visibility, Surprise Attack, hacking, melee, state transitions, NWI/Dogged, Shock/Immunity effects, alternate forms, Nanoscreen and Frenzy changes are not simulated. Unsupported or unrecognized extras are reported. Printed durability exhaustion is not necessarily a Null/Dead state. Unknown or partially modeled loadouts can be misranked. The three archetypes and utility weights are initial uncalibrated heuristics; match outcomes, mission-specific opponent selection and actual Order expenditure remain separate.

- Read-only API: `GET /lists/{id}/combat?distance=24&cover=true&opponent_cover=true`; omit distance for the default individual ranges.
- Tests: `python -m pytest tests/test_combat.py -v` (independent exhaustive dice oracle, weapon-chart parity, save/critical rules, real Karhu Feuerbach +1B/FT2, source immutability and API).
- Rerun the complete verification suite and the expanded optimizer benchmark. The report records `m7a-v1` and modeled-combat deltas/rates separately. Earlier P2 score magnitudes are not directly comparable.

## Miniature collection

Choose **Unrestricted**, **Owned only**, or **Owned or approved proxy** when creating a list or from **Open miniature collection**. Browse the required bodies, resolve conflicts, approve compatible proxies for that saved list, and lock a physical assignment. The checklist includes bundled bodies and alternate forms. It can be copied or downloaded as text. Candidate collection filters evaluate the whole resulting army and can filter by exact ownership, approved proxies, missing bodies, remaining compatible bodies or proxy tier.

The inventory view reloads the local inventory and proxy files on request and flags stale assignments. It defaults to the committed data. Set `INFINITY_LIST_BUILDER_INVENTORY` or `INFINITY_LIST_BUILDER_PROXIES` to test alternate local files. The official list status remains independent of collection feasibility. [Inventory reconciliation and assignment policy](COLLECTION.md) · [Steel Phalanx collection and default Probot resolution](COLLECTION.md#steel-phalanx-collection-integration)

## Mission planning and personal library

Open **Mission and game plan** to select an introductory scenario or generic goal, review objective and Classified eligibility, edit priorities and notes, or compare the same roster under two missions. In the catalog, use **Personal mark** to favorite, hide or rate a unit, exact profile, block, configuration or formation. Use **Save as personal block** from a populated block's actions to reuse its exact purchases and formation on another list. The **Personal library** manages templates, preference scopes, custom presets and portable local data. [Mission sources, ranking and persistence](MISSIONS.md) · [Steel Phalanx mission and library integration](MISSIONS.md#steel-phalanx-integration-702)

The OpenAPI interface is at [localhost:8002/docs](http://127.0.0.1:8002/docs). For frontend development, run the same API command and `npm.cmd --prefix frontend run dev` in a second terminal. Vite proxies local API calls to port 8002.

| Endpoint | Use |
| --- | --- |
| `GET /armies` and `GET /armies/{army_id}` | Find armies and inspect exact profile IDs, rules data, and provenance. |
| `GET /armies/{army_id}/catalog` | Find approved configurations by `category`, `unit_id`, `profile_id`, `rating`, `tag`, `formation`, `max_points`, or `max_swc`. Pass `status=conditional,tentative` to opt in or `include_history=true` to read the source records. |
| `GET /catalog/import-report` | Inspect all configuration checks, source diagnostics, and exact-equivalent choices. |
| `POST /lists` | Create a draft with Command and Cheerleaders blocks. Steel Phalanx starts with 2 Netrods, 2 Lamedhs and 1 Baggage Probot (34/0); the starting selection is editable, with compatible miniature assignments saved at creation. Defaults are never reapplied to imported, duplicated, reopened or edited lists. Other factions retain their empty placeholders. Faction IDs are `103` for Military Orders, `107` for Kestrel, `104` for NCA, `305` for TAK, `302` for Caledonia and `702` for Steel Phalanx. |
| `GET /lists`, `GET /lists/{id}`, `PATCH /lists/{id}`, `DELETE /lists/{id}` | Browse, open, rename, or delete local lists. Call `POST /lists/{id}/duplicate` to copy a list under a new name. |
| `GET /lists/{id}/candidates` | Apply catalog filters and evaluate budget, support reuse and Fireteam allowances in `group`. Set `sort=contextual` to return per-formation fit and its breakdown. `sort=grade` is the default. |
| `POST /lists/{id}/configuration-preview` and `POST /lists/{id}/configuration-edits` | Preview or apply a curated purchase with explicit formation choices, including independent support reuse. |
| `POST /lists/{id}/preview` and `POST /lists/{id}/edits` | Check or apply the same edit payload. Use the current `expected_revision`. |
| `POST /lists/{id}/workspace-preview` and `GET /lists/{id}/variants/{block_id}` | Produce explicit transactional choices for member edits, formation repair, block actions and curated variants. Apply the exact selected `edit` after confirmation. |
| `GET /lists/{id}/core-extensions/{team_id}` | Preview legal fourth or fifth members that improve the Core's capabilities or bonus. |
| `POST /lists/{id}/budget-suggestions` | Preview single-member swaps from curated variants. Use `mode` of `spend_points`, `spend_swc`, `free_points`, `free_swc`, `points_for_swc`, or `swc_for_points`. `amount` is the minimum target in the relevant resource. |
| `POST /lists/{id}/tactics` | Evaluate the structured tactical policies. Supply `exposed_lieutenant` or `expensive_primary` trooper IDs when those judgments are known. |
| `POST /lists/{id}/undo` and `/redo` | Navigate persisted history. The payload includes `expected_revision` and every successful action advances it. |
| `PUT /lists/{id}/context` | Persist the player's authoritatively selected Lieutenant exposure and expensive primary attacker. |
| `GET /lists/{id}/export`, `GET /lists/{id}/export/text`, `POST /lists/import` | Round-trip versioned native JSON or retrieve a readable text roster. Native JSON is for this application. |
| `GET /lists/{id}/export/army`, `POST /lists/import/army` | Export a locally round-trip-validated Army code and official URL; import an Army code or URL into a new roster using `{"code":"..."}`. |
| `GET /lists/{id}/analysis?complete=true` | Check the final Lieutenant and Command arrangement along with other supported rules. |
| `POST /lists/{id}/order-scenario` | Recalculate Orders with unavailable trooper IDs, disrupted teams, or Strategos disabled. |
| `GET /advisor/policy` and `GET /lists/{id}/advisor` | Inspect the versioned ranking settings and the exact providers, independent domains, Orders and assumptions for a saved list. |
| `GET /lists/{id}/advisor/next` and `/advisor/formations` | Get revision-checked single-edit proposals or compare audited formations by `profile_id`, `group`, optional `role` and optional `replace_block`. |
| `POST /lists/{id}/advisor/stress` and `GET /lists/{id}/advisor/compare/{other_id}` | Evaluate hypothetical availability and compare two saved lists. Add `differences=true` to return only changed rows. |
| `POST /lists/{id}/advisor/budget` | Rank curated single-profile adjustments with optional `max_points`, `max_swc` and `include_partial`. Uses the same six budget modes. |
| `PUT /lists/{id}/advisor/preferences` | Save `omissions` and `protected` capability IDs with the current `expected_revision`. |
| `GET /collection/inventory` and `POST /collection/inventory/refresh` | Inspect versioned physical pools and scoped proxies or reload local data. |
| `GET /lists/{id}/collection` and `GET /lists/{id}/collection/choices?body=...` | Read whole-list availability and compatible choices for one required body. |
| `PUT /lists/{id}/collection` | Change mode, approve or revoke a local proxy, set or unlock an assignment, reset it, or revalidate. Send both the expected list and inventory revisions. |
| `GET /lists/{id}/collection/checklist` | Export a readable miniature checklist grouped by Combat Group and block. |
| `GET /missions`, `GET /lists/{id}/mission`, `PUT /lists/{id}/mission` | Read mission and Classified references, evaluate a saved list, and save revision-checked mission context, priorities or notes. |
| `POST /lists/{id}/mission/compare` | Compare two lists in a shared mission or one list under different missions without modifying either list. |
| `GET /library`, `GET /library/export`, `POST /library/import` | Inspect compatibility and move a personal library independently from saved armies. |
| `POST /lists/{id}/library/{block_id}`, `PUT /library/templates/{id}` | Save exact selected composition, update template metadata, duplicate, or explicitly delete. |

For example, send the following to `/configuration-preview` for a new Military Orders draft. Send the same payload to `/configuration-edits` to confirm.

~~~json
{
  "expected_revision": 0,
  "block_id": "MO-FT-11",
  "configuration_id": "MO-FT-11:base",
  "instance_id": "joan-assault",
  "group": 1,
  "formations": {"ft1": "haris"},
  "families": {}
}
~~~

For a derived formation in a different family, copy both `choices` and `families` from the candidate. Use `opt_in: true` for conditional or tentative selections. Suggested Core extensions and budget swaps include an ordinary revision-checked `edit` payload. Review the preview before sending it to `/edits`. Legal-only profile selection remains available through the ordinary edit API.

## Test

Run from `InfinityListBuilder/` after importing data and installing the frontend dependencies.

~~~powershell
.\.venv\Scripts\python.exe -m pytest
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run test:e2e
~~~

To run the three Steel Phalanx browser workflows only (the command rebuilds the frontend automatically):

~~~powershell
npm.cmd --prefix frontend run test:e2e -- --grep "Steel Phalanx"
~~~

Set `INFINITY_TEST_PROOFS=1` (PowerShell: `$env:INFINITY_TEST_PROOFS = '1'`) to capture the representative list screenshot and native JSON under `.local/browser-proof/`. See [Steel Phalanx browser acceptance](IMPLEMENTATION_STATUS.md#subtask-7--browser-acceptance-2026-12-11) for the expected 293-point fixture and scope.

The `test:e2e` script rebuilds the production frontend (including typecheck) before launching Playwright, so a stale `dist` directory cannot be mistaken for current source behavior. The browser tests launch an isolated local API and database. They use Microsoft Edge by default on Windows. Set `INFINITY_TEST_BROWSER=chrome` in the environment to use an installed Chrome. Set `INFINITY_TEST_PYTHON` for a different Python executable.

The full scope and known data limitations are recorded in [Implementation status](IMPLEMENTATION_STATUS.md). The staged product roadmap is in [Design](DESIGN.md).


## M7C — Fireteam tactical evaluation

Open **Fireteam tactics** in a saved list. The report uses the rules engine's exact linked membership and identity levels, the M7A gunfighter model and the M7B Order allocation. It shows package and lead/escort points, printed movement, complementary capabilities, linked versus solo active shooting utility, funded tasks and a structural factor breakdown. A deliberate disruption retains all bodies; separate non-leader casualty cases remove one member at Order Count. Each case recalculates remaining team level, combat quality, flexible Orders, funded activation demand and structural value. These are read-only counterfactuals, not legal edit proposals or a full turn simulator.

The structural model (`m7c-v1`) replaces raw Fireteam-count/level rewards in the generator and optimizer. It prefers purposeful compact teams, rewards actual complementary escorts and coordinated movement, and applies soft penalties for separate static ARO/forward roles, MOV disparity, excess bodies and expensive concentration. Level 1 receives no shooting bonus; complementary utility may justify it. The default preferred size is three, with compact Duos supported and a saved explicit Fireteam-size preference respected. Four- and five-member teams are not made illegal. The existing advisor weights remain configurable. Combat and Order economy scores are shown separately and are not added again inside the structural score. The optimizer also accounts for surviving combat and structural quality in its existing worst-case resilience scenarios.

The assessment now uses the same exact profile/native/wildcard identity keys as the rules validator when computing levels after losses. No underlying faction chart, proxy approval or lock policy was changed. The model does not simulate terrain, leader-loss cancellation sequences, Command Token reformation, full casualty timing or actual positioning. Role conflict and concentration weights are initial tactical heuristics, not tournament-calibrated ratings.

Run the single Windows verification entry point `.\verify-infinity-listbuilder.bat`. The full regression suite includes `tests/test_fireteam_tactics.py` and the existing strict benchmark records the M7C model and structural-quality deltas. Compare new results against the new scoring version, not older raw score totals.

## M7D — Deployment and three-round game planning

Open **Deployment plan** from a saved list. The planner uses the saved mission and its source revision, the M7A combat model, M7B Order allocation, M7C Fireteam evaluation and actual purchased profile capabilities. It recommends role-based deployment areas and a conditional reserve candidate, and creates separate activation budgets for three rounds. Select first or second player, delayed Airborne/Hidden Deployment purchases, unavailable purchases, Fireteam disruptions and Strategos assumptions independently for each round; recalculate before saving. Optional first-turn strategic denial uses the worst eligible group split under the existing M7B counting assumptions.

Each turn has one shared resource ledger: group-local Regular Orders and eligible restricted Orders are allocated at most once. Later rounds prioritize mission scoring for scoring-oriented presets; Domination includes a funded positioning task where a separate eligible domain exists. Objective eligibility and timing use the existing mission source, excluding unavailable purchases. Eligibility is not a claim of objective completion. No exact map, terrain, line of fire, arrival roll, actual casualty progression, movement, action success, or automatic scoring is simulated. The default assumes the selected purchases contribute at each Order Count. All rounds are independent what-if scenarios, not a forecast. Check the mission rules, applicable deployment restrictions and actual board before following the plan.

The revision-checked POST `/lists/{id}/deployment-plan` is read-only. **Append deployment and three round notes** explicitly saves four editable notes using the existing mission-note transaction, preserving prior notes and the roster. Notes include scenario assumptions and funded tasks. No new persistence schema is required. `tests/test_deployment_plan.py` covers all registered armies, resource conservation, round isolation, actual deployment skills, mission timing, and preview/note-save behavior. Run the existing `verify-infinity-listbuilder.bat` to verify M7D along with the complete regression suite and strict optimizer benchmark.


## M7E — Opponent-specific optimization

In **Optimize list**, enable **Opponent matchup**. Select an explicitly fictional threat preset (balanced, heavy armour, evasion, long-range, close pressure, hacking) or paste a supported opponent Infinity Army code/official list URL. Set the engagement distance, active/reactive emphasis and separate opponent ranking weight (0–5). **Preview current matchup** evaluates the saved list without modifying it. The optimizer retains the same source lock, rules, mission, collection and minimum-gain constraints.

The locally decoded opponent code retains purchased profile multiplicities. Army codes do not encode Fireteams, so opponent link level is zero; unknown private information, deployment and positioning are not inferred. The bounded model samples at most four distinct supported exact profiles, chosen for armour, evasion, useful range and cost. Unsupported and unsampled profiles are identified. The preset opponents are fictional and not assertions about a faction's usual roster. Invalid codes fail explicitly rather than silently falling back to a preset.

For each sampled threat, the existing M7A engine evaluates the best supported own weapon mode against the least favorable supported enemy counter-mode at the chosen distance. The report identifies the primary active route, independent backup and reactive route, including wound/exhaustion probabilities, incoming risk and repeated-exchange estimates. Separate capped technical credit comes from usable capability evidence, such as anti-heavy tools, MSV, Sensor, Firewalls and midfield defenses. This credit does not simulate hacking, camouflage discovery, Smoke, melee or E/M effects. A bounded profile-based bias guides refill proposals. Final ranking uses the separate opponent score (0–24 before weighting) in addition to generic tactical quality. Save-time validation recomputes it using the same request. A zero weight leaves generic ranking unchanged; no opponent setting preserves prior search behavior.

This is a local heuristic for tabletop matchups, not a win probability or exhaustive opponent roster analysis. Neither the opponent code nor configuration is added to the saved list by the matchup preview. Tests in `tests/test_opponent.py` cover presets, robust mode selection, exact Army-code sampling, constraints, weighted score reconciliation, and read-only API behavior. Run `verify-infinity-listbuilder.bat` as usual; its regression suite includes these tests. The existing full strict optimizer benchmark retains its generic scenarios and records the model version; the targeted regression exercises opponent-specific optimization. A separate broad opponent-specific benchmark has not yet been run.


## M7F — Learning from game results

Open **Playtest results** on a saved list. Record the actual played revision, date, opponent/faction (optional), initiative, objective scores, lessons, tactical gaps and optional effective/mixed/struggled observations of individual purchases or Fireteams. Outcome is derived from the two entered scores, not scenario-specific tiebreakers. A server-side transaction freezes the full native played roster, profile/formation labels, mission revision, points, Orders and local validation status. It rejects stale revisions and identical submissions for the same list revision. Later list edits, undo, deletion and feedback corrections do not rewrite the played roster. History and scope settings are included in personal-library JSON exports and conflict-checked imports; older libraries remain compatible. Delete or correct results explicitly in the dashboard.

The dashboard shows descriptive score/outcome summaries and exact-profile and exact-composition observations, grouped once per game (conflicting observations for repeated copies are mixed). It filters learning evidence to the exact army, mission, format, ruleset, mission revision and roster snapshot. Other missions and older history are retained. No statistical claim of causal profile strength is made.

**Learning is off by default.** Enable it for the current army/mission scope to add a small, explainable personal ranking factor to tactical advisor edits and whole-list optimization. Only explicitly recorded recurring gaps (at least three games and at least half of comparable games) produce signals. Their weights are capped at one; metric saturation, per-signal absolute cap of two and combined absolute cap of four limit their effect. Explicit preference weights, custom preset weights and intentional omissions take precedence. The established mission, legality, protection, collection, locking and curated-rating decisions remain unchanged. Losses alone do not infer weaknesses. Unit/Fireteam observations remain descriptive rather than silently changing ratings. Standalone generation is not directly trained; optimization final ranking uses the learned personal layer. Disable the scope to remove the learned contribution immediately.

All data stays in the existing local personal-library database unless explicitly exported. No external training service or automated policy overwrite is used. Run `verify-infinity-listbuilder.bat`; the regression suite includes `tests/test_learning.py` for evidence thresholds, preference precedence, bounded factors, per-game aggregation, read-only historical capture, correction, deletion, persistence, and import compatibility. Real playtest evidence is needed to evaluate usefulness.

M7A–M7F have implementation coverage; final acceptance requires the complete local verification batch and review of its benchmark reports. Do not claim competitive performance or a completed acceptance run from implementation alone.


## M7 final acceptance

Run the same single command from InfinityListBuilder:

```powershell
.\verify-infinity-listbuilder.bat
```

The batch pulls the current main revision and delegates to the permanent `backend.verification` harness. All seven existing post-pull stages remain mandatory: pinned snapshot rebuild, backend regression suite, live InfinityDB representative audit, frontend unit tests, production build and browser tests, local Army-code audit, and full strict optimizer benchmark. The harness uses the freshly rebuilt snapshot and shared source cache, requires all 45 armies, and records each command's exit code, duration and log. It fails fast and writes an acceptance report even when a verification stage fails. Pull/prerequisite failures are still handled by the batch before the harness starts.

The backend suite includes the six milestone test modules plus cross-model acceptance: 45 armies, 135 preset opponent matchup evaluations at varied ranges, three-round Order conservation, targeted real Army-code/preset opponent optimization and save-time revalidation, zero-weight comparison, and isolated synthetic learning. The browser suite exercises all six M7 workspaces on the existing complete Military Orders fixture. The new evidence checks reject missing/skipped M7 tests, incomplete or mismatched audit reports, missing/duplicate benchmark rows, failed gates or relaxed thresholds. The existing full 546-case benchmark still uses seeds 42, 43 and 44 with the original strict thresholds; collection seed-unavailable cases remain distinct from failures of required scenarios. Acceptance requires HEAD to match origin/main and a clean tracked working tree. Untracked/generated files are not treated as tracked changes.

Reports:
- `.snapshot/m7-acceptance.md` — human-readable status, revision, per-stage and per-milestone results.
- `.snapshot/m7-acceptance.json` — machine-readable evidence summary and benchmark metadata.
- `.snapshot/verification-runs/<run-id>/` — isolated logs, JUnit XML and original audit/benchmark reports for the current run.
- The familiar `.snapshot/optimizer-benchmark.json` and `.md`, InfinityDB audit and local Army audit paths are also refreshed. They are convenience copies, not the acceptance evidence source.

The acceptance audit also pins the resolved mission revision separately in historical game records, including all-comers lists with an unspecified mission revision. Older records with no recoverable mission revision are retained but excluded from current learning.

A passing report accepts the **local supported implementation** at its recorded commit. It does not establish official I.T.S. legality for every roster, complete provisional faction coverage, exhaustive optimization, calibrated tactical predictions, or learning effectiveness from real games. M7 is implemented; final runtime acceptance remains pending until the report is produced and reviewed.
