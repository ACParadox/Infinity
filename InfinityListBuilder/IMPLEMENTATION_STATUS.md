# InfinityListBuilder implementation status

## P5 — Roster and Fireteam reconciliation (2026-12-15)

Implemented paid Cyberplug peripheral purchases for ten SARTROIDS options in Combined Army and Next Wave, preserving Connected/Autonomous statlines and one physical model per purchase. Added regression coverage for eight previously corrected Zulu-Cobra/Hawkwood options, the verified November Ariadna chart supplement (no selectable FTO option in its roster), FRRM's provisional independent AVA policy, and the conservative Konstantinos Crusade restriction. See [P5 reconciliation](EXPANSION.md#p5--remaining-roster-and-fireteam-reconciliation-2026-12-15). External FRRM and Konstantinos confirmation remains unavailable; live InfinityDB and full local regression reruns are pending. No tactical configurations or ownership claims were added.

## Catalog expansion — 31 additional provisional factions (2026-12-12)

Registered 31 additional authored catalogs (2,228 blocks, 3,825 configurations) alongside the seven established armies, including ten December 12 catalogs (587 blocks, 1,203 configurations). The new [expansion registry](backend/expansion.py) uses immutable Army exports, explicit family IDs and conservative handling of unsupported profile/compound/grouped rules. The intended total is 38 armies. All new rosters are provisional; existing Steel Phalanx acceptance is unchanged. The WinterFor catalog now has required block provenance and mapping metadata derived from its existing configurations. Added four expansion regression tests; updated baseline assertions without changing expected results for the original seven. See [expansion scope and local audit procedure](EXPANSION.md) for exact catalog counts, known limitations and validation commands. Runtime verification is pending; a failed provisional import is reported without removing established armies.

## Steel Phalanx — complete and accepted (2026-12-11)

- Army ID `702`, ALEPH, pinned Army export `7.26246.159` at `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`; SHA-256 computed from GitHub blob bytes. Standard roster excludes Sāchā and optional Spec-Ops/Team-Ops. Core size 3–4; unlimited legal Cores, Haris and Duos.
- Scylla unit-level option 721/1 explicitly buys Scylla FTO and Charybdis FTO as two paid Regular troopers for 37/0.5, one Scylla AVA and a shared Combat Group. The importer enables the disabled component only under this pair rule; the Fireteam evaluator distinguishes the two chart rows by full profile key. Normal synchronized Charybdis remains an included Peripheral.
- The catalog's `migration.default_selections` entry initializes new standard drafts with the 34/0 five-member Cheerleaders package, without changing saved drafts or restoring deleted members. Isolated catalog auditing explicitly skips draft defaults. The importer validates the default configuration against the audit before producing the snapshot.
- Added regression coverage for purchase legality, Fireteam limits and default draft initialization. The user reported that the pinned-source import (`python -m backend.import_data --download`) and full backend suite (`python -m pytest`) succeeded locally on December 11, 2026. Exact pytest output and generated audit reports were not supplied. Collection/proxy integration was committed and the user subsequently reported all tests passed (Subtask 2 below). The user subsequently confirmed that the Baggage approval and paired-purchase tests and frontend build succeeded. Default-initialization lifecycle and tactical advisor integration were then extended. The user subsequently reported completion of local tests and frontend build after Subtask 5. See Subtask 10 for the current closeout and outstanding acceptance gates.

### Subtask 1 — baseline verification (2026-12-11)

Reviewed committed main at `81feaba29d5419b43ba34e671d3bfbaf14b8d14f`. The [Steel Phalanx JSON catalog](../notes/factions/SteelPhalanx/list-building/list-building-blocks.json), [roster reference](../sectorials/aleph/steel-phalanx.md), [importer](backend/import_data.py) and [five dedicated regression tests](tests/test_steel_phalanx.py) agree on the registered Army ID, pin, starting package and Scylla paired option. The exact pinned Army JSON was retrieved from [the immutable source](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) (blob `edd41238507eb485efe0f2d74b6129dc068f4e18`). The importer records SHA-256 `7acd9ecc1d6e06d14472edc754cfae454998b27ee87a518ba1d1767ef6f87c8d`; the raw-byte digest was not independently recalculated during this review.

| Baseline metric | Result |
| --- | ---: |
| Standard faction unit records, including Yudbots | 34 |
| Non-Servant roster unit records | 33 |
| Paid profile records, including the Servant and pair-restricted Charybdis FTO | 108 |
| Included/ancillary profile records | 4 |
| Total decoded profile records (static importer-equivalent count) | 112 |
| Catalog block IDs / configurations | 136 / 136 |
| Approved / conditional configurations | 134 / 2 |
| Solo or non-Fireteam configurations / Fireteam configurations | 70 / 66 |
| Authored Fireteam formation entries | 66 |
| Aliases / unresolved references | 39 / 0 |
| Expanded catalog member references checked | 269 |
| Exact profile, quoted points/SWC/slots and internal membership reference discrepancies | 0 |

The inventory's 35-type historical summary includes Sāchā, which is absent from the selected standard Army pin. The 33 non-Servant count excludes the separately purchased Yudbot. The paid-profile count includes the pair-only Charybdis FTO record; it is not an independently purchasable loadout. The 66 formation entries are authored catalog entries, not the number of successful runtime formation checks. No roster, inventory, catalog or game-rule decisions were changed in this baseline review.

Static inspection found 73 top-level backend test functions, with three parametrized functions contributing eight additional cases (81 expected cases, subject to pytest collection). Steel Phalanx has five dedicated tests for the starting package, API initialization, paired purchase accounting, distinct Fireteam rows and unlimited Cores with a four-member cap. The user reported all tests passed; 81 is a source-derived expected count, not an observed execution result. The GitHub connector has no checkout of the user's working tree or Python test runtime; this review did not independently rerun pytest, inspect the local generated audit, or perform browser or official Army validation.

**Subtask 1 complete as a committed baseline review.** Next: collection and proxy mappings, including the default Baggage Probot's missing dedicated miniature and the separately owned Scylla/Charybdis bodies. Keep the initial catalog migration status until the generated runtime audit can be recorded with its actual counts. Do not infer a fully validated playable release from static checks or the reported backend run alone.

### Subtask 2 — collection integration (2026-12-11)

- Mapped 29 existing physical inventory pools (28 Steel Phalanx pools and the shared third Netrod) to the pinned roster identities. Static checking against the exact pin found exact-model candidates for 92 of 108 paid profile records, covering 31 of 34 standard unit records; only Arjuna, Hippolyta and Probot lack a dedicated same-unit body. These figures describe individual profile compatibility, not simultaneous whole-roster coverage. All 19 new scoped proxy records resolve to compatible source profiles.
- The existing collection remains 254 assignable physical bodies, including 39 Steel Phalanx-specific bodies and 49 received bodies. The two ALEPH Rebots share one pool; four PanO Dronbots and two Mulebots remain shared potential proxy donors. No ownership, quantity or stable pool IDs changed.
- The pinned Netrod is S2 LI, not the older inventory S1 classification; the K2 is S2 HI with the dedicated bot archetype. Same-unit dimensions are inferred from the pin, not measured sculpts. Andromeda retains its single combined S4 representation. Scylla and Charybdis use exact group-specific profile keys so that bundled and paired FTO options consume the same two distinct physical models.
- Added 10 approved, seven preferred and two suggested Steel Phalanx proxy mappings. Explicitly selected Valkyrie, the existing Naga, and the S2 Dakini pool retain the documented scoped approvals. The newly received additional Naga and other preferred/suggested donors need local approval. No dedicated model or approved exact Arjuna donor was invented. See [collection evidence and limits](COLLECTION.md#steel-phalanx-collection-integration).
- The default 34/0 Cheerleaders configuration has four exact bodies and one unresolved Probot before local approval, under all three collection modes. Unrestricted permits edits with the warning; restricted modes retain the initialized draft and gate subsequent roster edits until the player approves an eligible Mulebot in approved-proxy mode, explicitly removes/replaces the unrepresented purchase, or changes mode. The Collection panel now gives explicit resolution guidance. No proxy is silently approved and no default is silently removed.
- Added five backend regression functions covering exact identities, the default and shared REM exhaustion, paired/bundled Charybdis, scoped proxies and attached bodies, and the restricted-mode repair path through the API. Static verification found no missing exact profile references in these tests, no incompatible scoped proxy records, and no inventory total change. The new Python tests and browser workflows have not been executed in the connector-only environment.

**Subtask 2 complete.** The user confirmed all tests passed locally after commit `4d6c467df9024cd2238d0aaeb35983ba96306dfb`. Exact pytest counts and generated audit reports were not supplied. The user also explicitly approved PanO Baggage Mulebot for Baggage Probot; the updated approval and tests are included below.

### Subtask 3 — Fireteam and purchase behavior (2026-12-11)

- Recorded user approval of the PanO Baggage Mulebot for Steel Phalanx Baggage Probot (`702/596/1/1/1`). The two other Probot options remain separate preferred mappings, not approved. The default package is now statically representable by four exact bodies and one approved proxy; owned-only still excludes the proxy. No physical quantity or pool identity changed.
- Independently compared all 136 catalog configurations and the 66 authored formation entries against the exact immutable pin. Verified native anchors, required choices, row minimums/maximums, FTO restrictions, distinct Scylla/Charybdis rows, allowed sizes and quoted FT levels. No static discrepancies. The chart has five native families (Myrmidons Core, Dactyls Duo/Haris, Steel Phalanx Duo/Haris, Thorakitai Core, Heavy Duo) and six standard Wildcards. Raw allowance values 256 normalize to unlimited. Three-member Core preference and FT2 recommendation floor remain tactical policy, not official restrictions.
- Authored Fireteams: 43 Cores, 13 Haris, 10 Duos. Levels: two L1, 28 L2, 36 L3. These are source-authored counts, not total runtime alternate-formation checks. Four configurations include the paid Scylla/Charybdis pair: SPH-PG-14, SPH-PG-18, SPH-SP-12 and SPH-HK-03.
- The pin explicitly enables standalone Scylla FTO (25/0.5, one slot, one Regular Order) and disables independent Charybdis FTO (12/0, one slot, one Regular Order). Combined option 721/1 is 37/0.5, two Regular troopers and one Scylla AVA. The dependency is directional: Charybdis requires same-group Scylla FTO; standalone Scylla remains legal. Standard 32/0.5 Scylla has the synchronized bundled Charybdis, not a separate paid FTO or second Regular Order.
- Added explicit workspace previews: selecting the restricted Charybdis option can purchase both components or add it to an existing same-group Scylla FTO; individual orphaning edits are rejected by existing rules. Moving either paired member to another group offers a pair transfer. Pair removal/transfer explicitly dissolves affected Fireteams when needed, keeping unrelated purchases. Removing only Charybdis can leave legal standalone Scylla. Locked members and blocks remain protected by the normal atomic preview validator. The manual browser labels the Charybdis selection as a paired purchase preview. No automatic Fireteam repair or unrelated purchase removal.
- Updated the five collection tests' applicable expectations and added four regression functions for authored audit coverage, unlimited Haris/Duos and native anchors, purchase/transfer/removal/downgrade behavior, and preservation of an unrelated Fireteam member. Static source/profile checks and committed code review only; the new runtime tests, frontend build, browser workflows and official Army round-trip have not been executed here.

**Subtask 3 complete.** The user reported that the tests and frontend build succeeded after commit `fab5820d61dd523b4684841451b9662edf171c5d`. Exact test counts and generated audit reports were not supplied.

### Subtask 4 — default list initialization (2026-12-11)

The source catalog declares exactly one editable, non-reapplying default for new standard Steel Phalanx drafts: `SPH-CH-03:base`. All five previously integrated factions have no automatic purchase defaults. The immutable roster confirms:

| Starting purchase | Exact profile | Quantity | Points | SWC | Slots | Printed Regular Orders |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Netrod | `702/595/1/1/1` | 2 | 12 | 0 | 2 | 2 |
| Lamedh | `702/593/1/1/1` | 2 | 14 | 0 | 2 | 2 |
| Baggage Probot | `702/596/1/1/1` | 1 | 8 | 0 | 1 | 1 |
| Total | | 5 | 34 | 0 | 5 | 5 |

These quantities consume their respective AVA limits. The starting draft has an empty Command placeholder, one unlocked Group 1 Cheerleaders block, no Fireteam and no Thorakitai. Printed Orders are subject to the supported deployment assumptions. The missing Lieutenant remains an incomplete-draft diagnostic, not an automatic command purchase.

- Verified the committed API initializes defaults only through new-list creation; duplicate, import, reopen, and history navigation use the stored draft rather than the constructor. Nonstandard-format and explicitly isolated drafts skip defaults.
- Fixed initial assignment persistence: a populated new draft saves compatible miniature assignments at revision zero. Unrestricted and approved-proxy modes have four exact bodies and one approved Baggage proxy; owned-only keeps the four exact assignments with an unresolved Probot. There is no implicit local approval, lock, or purchase removal.
- Fixed two isolated-analysis call sites (personal block audits and advisor standalone comparisons) to use `include_defaults=False`. Otherwise temporary replacement of the purchased roster could leave references to the default Cheerleaders that were not part of the analyzed package.
- Added six regression functions covering faction/format scope, revision-zero assignments in all three modes, individual transfer/removal and persisted edited lists after database restart, duplicate/import/undo/redo without refilling defaults, rejected excess-AVA duplication, explicit profile customization under collection restrictions, and isolated analysis. The dedicated Steel Phalanx test file now has 20 test functions. No catalog, roster, physical inventory, recommendation or new official game-rule decisions changed.

**Subtask 4 implementation and static verification committed; new runtime tests pending.** The user-reported previous suite/build success is separate from these newly added regressions. No local checkout, pytest run, frontend build or browser test was available during this connector-based task. Next: Subtask 5 (tactical advisor and Order economy). Keep the initial catalog migration status until actual generated runtime audit counts are recorded.


### Subtask 5 — tactical advisor and Order economy integration (2026-12-11)

Steel Phalanx reuses the shared exact-profile rules engine, tactical advisor, candidate and scenario APIs. Static verification used the committed Army pin and archived metadata labels: Hector Plasma/Spitfire LT each has 1 Regular + 2 Lieutenant Orders and Strategos L1; Eudoros has 1 Regular, 1 Impetuous and NCO; Agamemnon LT has 1 Regular, 1 Tactical and 1 Lieutenant Order; Arjuna FTO has 1 Regular and 1 Tactical Order; Netrods have Combat Jump; Thamyris and Scylla have Pitchers. Lamedhs and Baggage Probot have innate Repeaters.

- Integrated independent CoC advice for exposed command, TAG repair and independent backup advice, optional ranged Pitcher recommendation, and Hector Strategos/NCO tradeoff based on actual conversion. Existing Repeaters are credited without adding them as selectable network packages. The two Network projection configurations are `SPH-MD-03:base` (Thamyris, cross-listed) and `SPH-NP-02:base` (Scylla). Deliberate omissions suppress matching recommendations. No Tech-Bee, mandatory CoC or automatic purchase policy was introduced.
- Preserved the existing contextual weighting, exact profile and formation evidence, status and grades. Unlimited team allowances have no scarcity penalty. Core extensions return no options once the pinned four-member cap is reached, without testing fifth-member purchases.
- Ten additional regression functions across the two Subtask 5 passes (30 total dedicated Steel Phalanx functions) cover the five-order default and Netrod deployment dependency, paired Scylla/Charybdis orders, casualties, team disruption, matching scenario APIs, Hector conversion and NCO sharing, linked Lieutenant and Impetuous conditions, personal Tactical Awareness, independent succession/repair/backup advice, Pitcher advice/placement and contextual ranking, and the Core extension cap. Fixed the original advisor baseline test to unpack its (official analysis, assessment) return value. The tests use the same snapshot fixture and existing API/preview paths.
- Commits: `518471be478c3ce156b0bf7963f68174d4c3bd4e`, `2f861a32ff5028a9ead5be846c8ae0ff843444cc`, `a8274f4bca6b46f061c1456ef93d4512a823ec74`, `25278616cad73f3665b0ebdea0b01785d2980781`, `1f3b4ce4519e66f7028cef6c8dc5885ca26aee74`. See [advisor policy and assumptions](ADVISOR.md#steel-phalanx-integration-702).

**Subtask 5 complete for implementation and user-reported local backend test and frontend build verification (2026-12-11).** Following the snapshot regeneration and verification instructions, the user reported that tests and build were done. Exact pytest counts, generated audit output, separate frontend test/typecheck results and browser or official Army acceptance were not provided. No independent execution is claimed. The existing catalog migration/acceptance status remains unchanged pending final acceptance evidence.


### Subtask 6 — mission and personal library integration (2026-12-11)

Reviewed the shared mission engine, planning layer, exact personal template audit, preference precedence and list/library persistence against the committed Steel Phalanx catalog and immutable roster. No mission source or weighting configuration was changed.

- Fixed the mission mobility and airborne-access distinction: the pinned Netrod has MOV -/- and mandatory Combat Jump. It is still deployment-dependent and contributes its Regular Order under the deployed assumption, but cannot count as a mobile or airborne attack/scoring asset. This shared correction affects immobile profiles generally; base advisor and official Order accounting are unchanged.
- Fixed saving an incomplete paid Charybdis FTO personal block. Its same-group Scylla FTO must be included in the selected composition; no implicit controller purchase or capture of a different block is performed. Standalone Scylla FTO is still supported.
- Added six Steel Phalanx regressions in `tests/test_missions.py`: mission/Classified eligibility, shared Haris failure domain and independent Daleth FO, conditional Order assumptions and bundled Peripheral exclusion; mission and scoped personal score separation, persistence/undo/redo and native export/import; exact paid Scylla/Charybdis Haris template reuse, revision and faction guards, portable library export/import; default package AVA and approved-proxy versus owned-only checks; incomplete pair rejection; and scoped marks surviving restart.
- Static evidence from the pinned roster: the 73-point Hoplite Specialist/Scylla FTO/Charybdis FTO Haris contains two scenario Specialists in one domain, with three paid Regular Orders. The 18-point Daleth FO is an independent mobile Specialist. The default package contributes five Regular Orders after deployment but no Specialists. These expected results are not observed runtime output.
- Commits: `4328d7d9ed2c02bcd63a7dfc49da1e9efb804c7b`, `3366c633ed1742ecb3e9fa2cd601ec611897a957`, `bc1b563ea111c0d5239f5c0c3bfef77e61dc506e`, `cb333ac4b0724276ac68ca3c60b3e8fae73bf63f`, `c6be6556d0430249a59b426903c59f5044a574a1`. See [mission and library assumptions](MISSIONS.md#steel-phalanx-integration-702).

**Subtask 6 implementation and static review complete; runtime verification pending.** The connector cannot execute the local pytest suite, browser acceptance or official Army comparison. Existing Subtask 5 user-reported verification is separate from these additions. Final catalog migration/acceptance status is unchanged.


### Subtask 7 — browser acceptance (2026-12-11)

Extended the existing Playwright workspace suite with three Steel Phalanx end-to-end workflows. Tests use the existing real localhost API, production frontend, and isolated temporary SQLite database. The browser interactions use the same catalog and explicit preview/apply controls as a player.

| Workflow | Expected acceptance evidence |
| --- | --- |
| Complete representative army | 293 points, 2.5 SWC, 15 slots, two legal Cores and one Haris; Group 1 nine native Regulars plus two converted Hector LT Orders, Group 2 six native Regulars |
| Collection and starting draft | 34-point default, four exact bodies and approved Baggage proxy; owned-only blocks unrelated purchases while unresolved, approved-proxy clears the conflict; removal, undo/redo, reload and native import never refill the default |
| Core extension, mission, library | Three-member Core can extend to four; fifth extension control absent; saved exact Scylla Haris can be reused for 73 points, producing 107 points with default Cheerleaders; Supplies shows two Specialists in one independent domain and selected mission persists after reload |

The complete list uses the following audited configurations: SPH-CH-03 (34/0, Group 1), SPH-CM-03 (90/0, Group 1), SPH-SP-09 (18/0, Group 1), SPH-SP-12 (73/0.5, Group 2), SPH-CC-03 (78/2, Group 2). The unrestricted collection mode is explicitly selected for this representative rules exercise; it is not an owned-only acceptance claim. Advisor scenarios disable Strategos and remove the entire 73-point Haris hypothetically without changing purchased points. Optional proof screenshots and native JSON use the existing `INFINITY_TEST_PROOFS=1` switch.

Fixed a frontend mismatch discovered during static inspection: the Core extension action used a hard-coded maximum of five. It now reads the pinned formation maximum, matching the shared backend check. Other factions keep their own chart limits. No roster, collection approval, catalog or mission policy changes were made.

Commits: `2232102f8eb763eddbc004671e738d3427302dec`, `c6856e5d4b4058ba8fd58889335aedb7712e3d82`, `7d808dc520361a495d44c16ddbe65b84a9f505dd`.

**Browser acceptance implementation complete; later execution was partial (see Subtask 9).** The new tests and expected totals were statically reviewed against the pinned catalog. The GitHub connector cannot run the user's installed Edge/Chrome browser, local backend or production build; no browser pass, screenshots or actual exported list are claimed. Run the targeted and complete browser suites on the local machine and record their actual results. Final catalog audit and official Army validation remain separate acceptance steps.


### Subtask 8 — official Army round-trip audit (2026-12-11)

The initial user-reported nine passing Playwright cases (44.4 seconds) did not include Steel Phalanx. After synchronizing the local checkout, the user ran the 12-case suite; 11 passed, including two Steel Phalanx cases. See Subtask 9 for the outstanding third case.

Prepared three representative standard Army fixtures, using exact pinned profiles and the same group structure as the browser fixture:

| Case | Points | SWC | Slots | Native Regulars G1/G2 |
| --- | ---: | ---: | ---: | --- |
| Solo Scylla FTO | 281 | 2.5 | 14 | 9/5 |
| Scylla with synchronized Devabot | 288 | 2.5 | 14 | 9/5 |
| Paid Scylla/Charybdis FTO pair | 293 | 2.5 | 15 | 9/6 |

The immutable source confirms the combined unit-level option 721/1 is 37/0.5 and two Regular troopers, includes group 1 option 7 and group 3 option 1, and does not make the disabled Charybdis component independently selectable. All three fixtures use two Hector Lieutenant Orders (converted under the default Strategos assumption) and a Daleth Tactical Awareness Order. No source quotes or roster decisions were changed.

Added native JSON regression cases and audit-only candidate encoder/decoder tests using the earlier Caledonia-verified ordinary record layout. The two ordinary captured-link tests now use permanent user-validated fixtures rather than skipping. The compound Army wire layout is intentionally not guessed; the ordinary encoder rejects it. The fixture document contains candidate links for solo and synchronized variants, exact manual reconstruction instructions for the pair, expected totals, and an evidence log. Native JSON remains the only supported application import/export format; Fireteam and planning metadata preservation by official codes is not claimed.

Commits: `f1cab4b49b16272833f77dae484a39e8bb9ce580`, `547054b5cbdcc61f44c10c42044c9e966e764bf9`. See [Steel Phalanx official Army audit](STEEL_PHALANX_ARMY_AUDIT.md) and [test fixtures](tests/test_steel_phalanx_army_roundtrip.py).

**Subtask 8 partially complete: pinned-source comparison and ordinary live Army import validation complete.** On December 11, 2026, the user provided official Army roster screenshots and confirmed successful I.T.S. Check results for both ordinary lists. The 281-point solo and 288-point synchronized rosters match the expected exact purchases, group totals and SWC; the synchronized screenshot shows the included Devabot, not an extra paid Order. Both supplied links match the original candidate codes. The permanent fixtures independently decode to the expected exact profiles and groups; local pytest rerun is pending. Separate Generate Army Code dialog evidence, the live Army version, and the 293-point compound purchase exchange remain outstanding. Commits: `76d99524fe14a76f6d34c6a8f508d904b00b2b00`, `459cf3759eac122a5072a8a0af8933731247cf8f`. In particular, do not promote the catalog migration status or claim full compatibility before recording the real browser, generated catalog audit and live official exchange evidence.


### Subtask 9 — full regression verification (2026-12-11)

**Static review and full backend regression passed (user-reported post-fix output); frontend and browser verification remain pending.** The latest supplied local evidence is recorded below, separately from expected outcomes.

| Gate | Latest evidence | Status |
| --- | --- | --- |
| Snapshot import and reproducibility | The supplied pytest run included passing foundation tests; snapshot revision `c4675f0ae6c74bff5b345844cd65d2fd3a1f14cf97607e9927708df49d2e1980` | Repeat on current main; generated report not supplied |
| Full backend suite | Post-fix per-file progress through 100%, no failures, two expected official-code capture skips; 124 passes inferred from the previously observed 126-case suite | Passed (user-reported); exact final count line not supplied |
| Frontend unit tests | No current Vitest output supplied | Pending |
| TypeScript / production frontend build | User reported successful Vite build, including the build script's typecheck | Repeat with current main |
| Complete browser suite | 11 passed, one failed, approximately 1.1 minutes. All nine previous cases passed; the 293-point Steel Phalanx list and default collection/history workflows passed. | Core extension / personal Haris / mission workflow needs rerun |
| Live official Army exchange | Solo and synchronized imports passed user-reported I.T.S. Check, with screenshots and matching links; permanent fixture tests now enabled | Rerun both tests; compound purchase and independent generation evidence pending under Subtask 8 |

The collection-repair failure was a test/API contract mismatch: edit responses return `collection.summary` and `proposed`, while saved-list views expose `collection` and `draft`. The correction preserves and strengthens the owned-only, zero-unresolved and persistence assertions. Browser inspection confirmed the source uses the pinned Core maximum and that the backend serves compiled `frontend/dist`. The browser script now builds before Playwright (`27f591965b6e5982bfa5c26f29137c524182ffa8`); this eliminates stale bundle risk but does not yet establish the cause of the failing assertion or demonstrate its resolution.

Re-read the current Steel Phalanx catalog blob `b766183ec5695521d70aeef6ddc3fa04980cfed7` and immutable roster blob `edd41238507eb485efe0f2d74b6129dc068f4e18`. Independently summed each configuration's exact pinned profile costs (269 expanded member references). No missing profile, points or SWC discrepancies. Counts remain 136 blocks/configurations, 134 approved, two conditional, 39 aliases, 43 authored Cores, 13 Haris and 10 Duos. These are static checks, not generated runtime formation-check counts.

Expanded the existing cross-faction schema and audit regression gate to include Steel Phalanx (`8539e80b5cdadc5d4454bf63baa52e3321922ae8`). It now checks the schema and exact profile identity of all seven supported factions and asserts the Steel Phalanx report totals: 34 units, 108 selectable and four bundled profiles, 136 valid configurations, 134 approved, two conditional and no quarantined/rejected/superseded/unreviewed/tentative configurations. The user subsequently supplied passing output for the complete catalog milestone suite and all 30 Steel Phalanx tests. The generated import-report JSON and tested commit SHA have not been supplied. No new test function, catalog change, roster update or migration promotion was introduced.

#### November chart layout regression

A subsequent user-reported run stopped during shared snapshot setup (2 passed, 124 errors). The canonical Markdown chart rewrite moved formation types from `**Types:**` into headings and replaced the legacy member tables with verbatim Army rows (including slugs, raw comments and required-choice markers). This is a single importer failure, not evidence of independent failures in 124 rule tests.

Compared the five affected chart sources (Military Orders, Kestrel, NCA, TAK, Caledonia) against both the previous roster/chart pins and the November Army chart exports. The five structured charts are unchanged between these respective pins, including limits, rows and formation types. Compared legacy member identities and FTO restrictions to the new raw representation; no semantic differences found. The two existing dedicated Steel Phalanx and White Company parsers remain unchanged.

Added a strict new-layout parser with validation against the immutable chart, stable existing family IDs, preserved formation preference order and descriptive errors on drift (`56401726f5fbe69e624f6e88e7c798ab11ecf572`). The legacy parser remains supported. Added one independent regression test covering all five charts and deliberate slug corruption (`fb8a13469b1dedab9111d4cd383812d4a402e302`). This change does not update the pinned roster or alter catalog rules. Full snapshot import and runtime rerun are pending. With the two enabled official-link tests and the additional chart-format test, the expected suite size is now 127 cases (subject to pytest collection).

#### Reproduce on a clean synchronized checkout

From the InfinityListBuilder directory, run each command and stop at the first failure. Preserve existing backup branches and stashes.

~~~cmd
git status -sb
git pull --ff-only
git rev-parse HEAD
.venv\Scripts\python.exe -m backend.import_data --download
.venv\Scripts\python.exe -m pytest -ra
npm.cmd --prefix frontend run test
set INFINITY_TEST_PROOFS=1
npm.cmd --prefix frontend run test:e2e
set INFINITY_TEST_PROOFS=
~~~

The browser command includes the production build and TypeScript check. The latest user-reported backend output is consistent with 124 passed and two expected skips; the explicit final pytest count line was omitted. Following the new validated-link fixtures, the expected backend result before the additional chart regression was 126 passes and no skips, pending execution. The expected browser result is 12 passed and remains a target. Retain `.snapshot/import-report.json` (especially army 702), `.snapshot/catalog-audit.md`, pytest and Vitest summaries, the browser proof files and the tested commit SHA. Do not publish a full-compatibility claim until actual results and Subtask 8 evidence are recorded. No automated temporary workflow was added.



### Subtask 10 — documentation and completion (2026-12-11)

**Complete — all ten subtasks accepted for the supported Steel Phalanx scope on 2026-12-11.** The final paired official I.T.S. Check was explicitly confirmed by the user. No live or local test run was performed through the repository connector. Historical results in Subtasks 1–9 remain dated evidence; the latest status below takes precedence.

| Subtask | Closeout |
| --- | --- |
| 1. Baseline | Complete: immutable roster and catalog reconciliation |
| 2. Collection | Complete: mappings, shared bodies and scoped approvals |
| 3. Purchase and Fireteams | Complete: paired purchase, distinct chart rows, unlimited legal teams and Core cap |
| 4. Default initialization | Complete: editable 34-point foundation, no automatic refill |
| 5. Tactical advisor | Complete: Order access, Strategos/NCO, resilient attack/scoring routes and contextual advice |
| 6. Mission and library | Complete: backend and browser workflows passed |
| 7. Browser acceptance | Complete: all 12 passed, including all three Steel Phalanx workflows |
| 8. Official Army audit | Complete: all three representative rosters passed official I.T.S. Check (user-confirmed); all eight local Army audit cases passed |
| 9. Full regression | Complete: 128 pytest, two Vitest and 12 Playwright passes; production build/typecheck passed |
| 10. Documentation and completion | Complete: catalog promoted and acceptance documented |

#### Supported behavior and source boundaries

- Army 702, standard 300-point N5.3 + FAQ v0.1, roster pin `7.26246.159` at `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`. The November Markdown chart presentation update is not a roster refresh.
- Executable catalog: 136 configurations (134 approved, two conditional), 39 aliases and no unresolved references. Static comparison found no cost/profile discrepancies across 269 expanded member references. The 66 authored Fireteams are not a count of all generated formation checks. The generated runtime audit now confirms 136/136 valid configurations and formation checks, zero quarantined, 134 approved and two conditional. The compound regression and paired I.T.S. Check have passed. Catalog migration promoted to `backend_audited_and_accepted` in `d11e7739ae359f1cd2eeb3d70a3d576778077282`.
- New standard drafts contain two Netrods, two Lamedhs and one Baggage Probot (34 points/0 SWC, five slots, five Regular Orders after deployment). Approved-proxy mode can use the PanO Baggage Mulebot; owned-only mode excludes that proxy. Existing lists, imported lists and edited defaults are not automatically refilled.
- Legal Cores have three or four members; Haris three; Duo two. Unlimited allowance does not override anchors, AVA, group, FTO or other membership requirements. Scylla standalone FTO (25/0.5), synchronized (32/0.5, included Peripheral), and paid pair (37/0.5, two Regular troopers, one Scylla AVA) remain distinct.
- Native JSON preserves exact list state, including Fireteams and application metadata. Army-code helpers are audit fixtures only, not production import/export. Mission weights are advisory and do not replace official scenario rules or I.T.S. Check.

#### Maintainer handoff

| Reference | Purpose |
| --- | --- |
| [README](README.md) | Installation, launch, regression commands |
| [Roster and Fireteam chart](../sectorials/aleph/steel-phalanx.md) | Exact roster facts, chart and source version |
| [Executable catalog](../notes/factions/SteelPhalanx/list-building/list-building-blocks.json) / [tactical source](../notes/factions/SteelPhalanx/list-building/list-building-blocks.md) | Curated configurations and rationale |
| [Collection](COLLECTION.md#steel-phalanx-collection-integration) | Physical pools, approval and proxy policy |
| [Advisor](ADVISOR.md#steel-phalanx-integration-702) / [Missions](MISSIONS.md#steel-phalanx-integration-702) | Order access, tactical and mission assumptions, personal templates |
| [Army audit](STEEL_PHALANX_ARMY_AUDIT.md) | Exact fixtures, validated links and remaining capture procedure |
| [Catalog tests](tests/test_catalog_milestone.py), [Steel Phalanx tests](tests/test_steel_phalanx.py), [Army fixtures](tests/test_steel_phalanx_army_roundtrip.py), [browser suite](frontend/e2e/workspace.spec.ts) | Reproducible regression coverage |

#### Final acceptance evidence (2026-12-11)

User-supplied console transcript records successful regeneration at tested commit `7097cfa4d0a4163cf75476ca29df89f05838e4ad`, followed by 127 passed in 12.51 seconds, no skips or errors. An earlier run after pulling `46e2bf26` also passed all 127 in 12.64 seconds. The full frontend run at that earlier checkout passed both Vitest tests (one file), TypeScript, Vite and all 12 Playwright workflows (1.1 minutes). Other full browser runs in the transcript also passed. The subsequent pull to `7097cfa4` changed only Kosmoflot/USAriadna tactical notes. The generated snapshot revision itself was not printed in the transcript; retain the local import report. The importer reported five diagnostics across the seven factions; their contents were not supplied.

| Army 702 generated audit | Actual |
| --- | ---: |
| Units | 34 |
| Selectable / bundled profile records | 108 / 4 |
| Configurations / valid | 136 / 136 |
| Formation checks | 136 |
| Approved / conditional | 134 / 2 |
| Quarantined / rejected / superseded / unreviewed / tentative | 0 / 0 / 0 / 0 / 0 |

The official screenshot and distinct paired purchase code confirm 293/2.5/15, Group 1 nine native Regulars, Group 2 six; the original list title was retained as SPH Solo FTO Audit. The captured `721/0/1` record represents both paid profiles; the Group 2 record count is five while the paid troop count is six. Added an audit-only exact decoder/encoder and native JSON import assertion in `a334fe668267cc8c3dae401589050a3bc52179eb`. See the [updated audit](STEEL_PHALANX_ARMY_AUDIT.md). No production codec or roster policy changed. The user explicitly confirmed that the 293-point paired roster passed official I.T.S. Check on 2026-12-11.

- [x] Regenerate snapshot and verify generated catalog totals.
- [x] Pass full backend suite on the tested baseline (127).
- [x] Pass Vitest, TypeScript/build and complete Playwright suite (2 + 12).
- [x] Obtain official paired roster screenshot and code; implement compound regression.
- [x] Run new compound test and full backend suite: 128 passed in 13.13 seconds, no skips/errors (user-supplied console transcript).
- [x] Confirm paired official I.T.S. Check (user-confirmed). Independent ordinary export generation and exact live Army version remain unverified; no universal codec compatibility claim.
- [x] Promote catalog migration status; metadata-only catalog promotion commit `d11e7739ae359f1cd2eeb3d70a3d576778077282`.

No new browser rerun is required merely for the audit-only test or metadata-only promotion; rerun if application code or effective roster data changes. The promotion changes the catalog source digest and may produce a new snapshot revision. Regenerate for new drafts when updating locally; preserve historical snapshots for existing saved lists. No post-promotion runtime execution is claimed. Preserve backups and original snapshots. The subsequent user-supplied full pytest transcript collected 128 items and reported 128 passed in 13.13 seconds, including all eight Steel Phalanx Army round-trip tests. The exact HEAD of this latest run was not supplied. Final verification remains user-executed; no independently executed full local suite is claimed.


## Caledonian Highlander Army

- Standard Caledonia lists use Army ID `302` and the committed catalog. The audit covered 23 standard units, 70 selectable profiles, 154 configurations and 209 formation checks. All catalog configurations passed. The source reference records Caledonia's discontinued metadata status and provides its complete N5.3 standard roster. [Pinned Army export 7.26246.158](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/d4329bb596ffea5d568eb2435f74366c305a7630/n5/caledonian-highlander-army/7.26246.158.json)
- The pin supplies Beasthunters AVA 2, with a maximum of one eligible FTO in a Volunteer Fireteam. The five standard Fireteam families preserve their native requirements, FTO restrictions and Counts-as labels. The Galwegians chart uses a legacy slug for Denma Connolly. [Canonical roster and Fireteam chart](../sectorials/ariadna/caledonian-highlander-army.md)
- Wallace's Inspiring Leadership converts Order-generating Religious Troops while he is active Lieutenant. The advisor reflects the loss of those Orders when he becomes unavailable. Curated Wallace-dependent cheerleader selections require Wallace Lieutenant. Manual purchases use the roster rules. [Official Inspiring Leadership rule](https://infinitythewiki.com/Inspiring_Leadership)
- Collection matching reuses the 254 recorded bodies. The Caledonia proxy assignments use the existing Marauder and Spetsnaz for Scots Guards and existing S6 Dog-Warriors for Cameronians. The foot and motorized 112 remain separate. [Caledonia inventory](../inventory/caledonia.md)
- Validation passed 75 backend tests, two frontend tests, TypeScript checking, the production build and nine Chrome workflows. Fresh and cached imports produced identical snapshots.

### Official Army roster round-trip

On December 11, 2026, official Army web v7.3.0 imported **CHA Round Trip**, a 300-point, 5.5 SWC Caledonia list of 15 troopers split 8 and 7 across two Combat Groups. The local draft includes Wallace as Lieutenant, a Volunteer Haris with a repeated loadout, and the motorized 112. Army's I.T.S. Check report read “List is correct.” [Open the verified list in official Army](https://infinitytheuniverse.com/army/list/gS4aY2FsZWRvbmlhbi1oaWdobGFuZGVyLWFybXkOQ0hBIFJvdW5kIFRyaXCBLAIBAQAIAIEDAQIAAACA%2BgEDAAAAgPUBAgAAAID1AQIAAACBBwECAAAAgPsBAgAAAIYiAQMAAACA%2FgEBAAACAQAHAIKoAYkiAAAAgQEBAwAAAIUEAZKZAAAAgO8BAgAAAIDvAQIAAACBCAECAAAAgQABAwAA)

The audit converted InfinityListBuilder's native export to an Army code, loaded it in Army, then decoded Army's generated code and imported the resulting native JSON. The code bytes were identical after URL unescaping. The returned list preserved the name, faction, exact loadouts, duplicate purchases, Combat Groups, points and SWC. The Volunteer Haris assignment was absent from the returned roster. Keep native JSON to preserve application metadata such as Fireteam assignments, blocks and collection settings. The conversion lives in the test harness. The application UI imports and exports native JSON. [Reproducible audit test](tests/test_caledonia_army_roundtrip.py)

## Milestone 3

NCA and TAK are available for standard 300-point N5.3 + FAQ v0.1 lists. The importer uses the committed catalogs and verifies the November Army exports by SHA-256. Each November Fireteam chart matches its October pin. The importer verifies the canonical formation types, limits, native minimums, required choices, Counts-as labels and FTO restrictions against those exports.

| Faction | Pinned Army export | Standard units | Selectable profiles | Blocks | Configurations passed | Formation checks |
|---|---|---:|---:|---:|---:|---:|
| Neoterran Capitaline Army (104) | [7.26329.478](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/neoterran-capitaline-army/7.26329.478.json) | 36 | 127 | 251 | 353 | 543 |
| Tartary Army Corps (305) | [7.26329.479](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/tartary/7.26329.479.json) | 30 | 96 | 125 | 162 | 194 |

- The standard roster data comes from the pins. The full sectorial Markdown references retain their recorded `partial` status. The import report shows both statuses. Official Army import and export round-trips for the two factions remain unverified.
- Collection matching reuses the existing 254 physical bodies. NCA Auxilia and Peacemaker draw from the same Auxbot pool. TAK shares the two Traktor Mul and Kuryer chassis and the four S5 canine proxies. A Dog-Warrior uses its S2 and S6 models. The Ratnik's Battle Ravaged profile uses the same S5 model. Preferred proxy suggestions still require local approval.
- Advisor checks cover exact-owned contextual ranking, Fireteam comparisons and applying a proposed edit through the same collection rules as manual edits. The full configuration audit is regenerated locally in `.snapshot/catalog-audit.md` and `.snapshot/import-report.json`.
- Validation passed 71 backend tests, two frontend tests, TypeScript checking, the production build and eight Chrome workflows.

### TAK roster relation

Checked standard 300-point TAK lists in official Army web v7.3.0 on December 11, 2026. Every case below included one Line Kazak Lieutenant and used one Combat Group. The table records the official I.T.S. Check report indicator. [Official Army validator](https://infinityuniverse.com/army/infinity/tartary/)

| Traktor Mul | Kuryer | Dozer | Official Army result |
|---|---|---|---|
| Katyusha | — | — | Accepted |
| — | Katyusha | — | Accepted |
| Deactivator and Uragan | Katyusha and Uragan | — | Accepted |
| Katyusha | Uragan | Rifle | Accepted |
| Deactivator and Uragan | Katyusha and Uragan | Rifle and Blitzen | Accepted |
| Deactivator and Uragan | Katyusha and Uragan | Rifle, Blitzen and Armed Turret | Rejected |

TAK uses separate AVA 2 limits for the Traktor Mul, Dozer and Kuryer. The pinned `group: true` entry imposes no additional standard list restriction in the observed validator. The importer records this result for the exact pinned entry and flags unfamiliar grouped relations. The physical Traktor Mul and Kuryer pool still represents two owned chassis. [TAK roster reference](../sectorials/ariadna/tartary-army-corps.md#standard-list-availability)

## Milestone 2C

- Mission planning separates introductory scenarios from generic priorities. It reports exact-profile eligibility, conditional requirements, independent domains and two separately sourced Classified matrices. Mission choice does not change official list validation.
- Contextual previews and next edits expose provisional mission and personal factors alongside grade, legality and collection feasibility. Saved lists retain mission revisions, presets, per-list preferences and notes with stale-reference warnings.
- The SQLite personal library supports favorites, hidden configurations, personal ratings, scoped preferences, custom plans and reusable exact blocks. Portable library export is independent of the existing list format. [Source evidence, examples, lifecycle and measured performance](MISSIONS.md)
- All 532 configurations passed the offline catalog audit. Validation passed 64 backend tests, two frontend tests, TypeScript checking, the production build and six Chrome workflows. The browser exercised mission switching and comparison, Classifieds, collection-gated next edits, hidden and favorite configurations, personal Fireteam reuse, history and a real backend restart.

## Milestone 2B

- A versioned physical inventory and proxy catalog back a deterministic whole-list matcher. The reconciliation preserves shared pools and 49 received bodies, and documents why the detailed assignable count is 254 against the roll-up of 253.
- Candidate discovery and edit previews evaluate the complete army's physical requirements separately from official legality and tactical fit. Collection mode, exact assignments, locks and scoped local approvals persist through SQLite history and portable exports.
- The Collection view exposes missing bodies, assignment choices, unused pools, inventory refresh and a text checklist. The Military Orders browser list is fully represented. The Kestrel browser list exposes its competition for the one Crabbot. [Source reconciliation, matching policy and limitations](COLLECTION.md)
- The offline import audited all 532 configurations. All 55 backend tests, two frontend tests, TypeScript checking, the production build and five Chrome workflows passed. The collection workflows covered ownership filters, physical pool limits, manual locks and local approval, donor collisions, ancillary and Peripheral requirements, the Pathfinder swap, checklist download and persistence across a backend restart.

## Milestone 2A

- The backend evaluates purchased capability providers, independent failure domains, available and restricted Orders, support dependencies, and structured before/after tactical changes. Contextual sorting adds an explainable score and preserves curated grades and evidence. Deliberate omissions and capability protection persist with the saved draft.
- The advisor compares exact audited Fireteam configurations against the same army, surfaces existing teams that compete for allowances, and proposes bounded single edits. It supports read-only member loss, team disruption, whole-team unavailability, network placement and Strategos scenarios. Saved-list comparison highlights differences in resources, command, Orders, specialists, capabilities, Fireteams and shared risks.
- Budget rankings use curated one-profile changes, with separate adjustment bounds for points and SWC. The proposal says when savings are partial. Every applicable advisor proposal uses the existing revision-checked preview and apply workflow. [Ranking, evidence, examples and coverage](ADVISOR.md)
- The offline import audited 529 configurations. All 45 backend tests, two frontend tests, TypeScript checking, the production build, and four Chrome workflows passed. Chrome exercised contextual explanations, formation conflicts, TAGCom recommendations, member and team scenarios, saved-list comparison, the Pathfinder swap, undo and redo, and an actual backend restart.

## Milestone 1

- The local React and TypeScript application provides the catalog and manual roster browser, a two-group modular workspace, persistent totals, and a live list assessment. The frontend uses typed API contracts and the backend owns legality, costs, Orders, and tactical evaluation.
- Workspace edits link every purchase to one owning block. Other blocks can reference that purchase. Profile editing, group and block transfers, curated variants, lock changes, and Fireteam repair run through preview and confirmation. A modified composition keeps its original catalog reference. Its earlier rating is withheld until a curated composition is selected again.
- SQLite stores drafts, timestamps, revision history, ownership, locks, and tactical context. Undo and redo retain the exact content while advancing revisions. Native JSON round-trips the draft and its source identities. Import creates a new saved entry with its own timestamps and history. A differing roster snapshot requires explicit revalidation before editing.
- The analysis panel exposes coverage, capability providers, structured tactical advice, and budget adjustments. Preliminary marginal analysis uses selected profiles and Fireteam membership as the basis for shared dependency. Same-Fireteam providers are treated as shared redundancy. Role and capability gaps are advisory.
- Tactical assessment uses exact profiles and curated tag evidence. Lieutenant exposure and expensive-primary context remain player choices. Core extensions and budget proposals require explicit apply. Unavailable substitutions report missing curated coverage.

### Representative browser-built lists

| List | Points | SWC | Slots | Group slots | Fireteams |
| --- | ---: | ---: | ---: | --- | --- |
| Military Orders | 298 / 300 | 4.5 / 6 | 14 / 15 | 10 + 4 | Crusade Haris FT2, Military Orders Core FT3 |
| Kestrel Colonial Force | 295 / 300 | 5.5 / 6 | 11 / 15 | 9 + 2 | COLCORP Duo FT2, KESTREL Duos FT2 and FT1 |

Both lists passed complete validation for the supported rules. Official Army compatibility remains unverified. The browser tests can save the sample JSON and screenshots locally when `INFINITY_TEST_PROOFS=1` is set.

### Verification

- The upstream baseline passed 32 tests. The completed backend passed 37 tests, including SQLite restart, atomic rejection, persisted history, ownership transfer, explicit Fireteam repair and native JSON round-trip.
- Both frontend tests passed. TypeScript checking and the production Vite build passed.
- Four Chrome workflows passed against the production frontend, including both complete lists, independent Warcor reuse, a Joan CoC arrangement, Crosier variant and repair, a Pathfinder swap, conditional discovery, and persisted history across a real backend shutdown and restart.

### Remaining scope

The workspace uses explicit destination and repair choices. Collection constraints, mission weighting, full tactical optimization, and official Army codes remain future work. A saved list on an older snapshot can be exported or reopened using its original snapshot. Automatic migration is unavailable.

## Milestone 0.5

- Military Orders and Kestrel now load committed schema-validated JSON as their executable configuration source. The loader retains role indexes, ratings, aliases, evidence, independent support, quantity and parent relationships, and explicit team membership.
- The audit runs every authored formation through the list validator and checks exact profile identities, category and command consistency, quoted costs and Fireteam levels, and equivalent configurations. Checked legal alternatives preserve the exact members. A draft's missing Lieutenant is expected for a non-command package.
- Candidate discovery applies visibility and availability filters, collapses exact equivalents, and returns audited choices. Selection previews and commits use the same revision-checked edit path. Joan LT configurations reuse an existing eligible independent Warcor and can associate a matching Lieutenant already on the list. Joan CoC requires a separate Lieutenant for the complete list.
- The nine structured tactical policies run independently of official legality. Draft candidate priorities use applicable policy effects without overwriting catalog grades. Exposure and primary-piece cost significance are explicit user context because the source defines no universal thresholds.
- Core extensions preview an eligible fourth or fifth member only when it adds a tracked capability or improves the Fireteam level. Budget suggestions are limited to explicitly authored alternatives in the current block that change one purchased profile and preserve its team, role and command requirements. An unavailable swap returns a coverage message.

## Catalog audit

| Army | Blocks | Configurations | Formation checks | Audited valid | Approved | Conditional | Tentative | Quarantined | Rejected | Superseded |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Military Orders | 248 | 374 | 493 | 374 | 241 | 110 | 14 | 0 | 0 | 9 |
| Kestrel | 70 | 158 | 185 | 158 | 149 | 9 | 0 | 0 | 0 | 0 |

The formation counts include authored combinations and derived same-member choices. Historical configurations receive a legality check and remain above under their recorded status. The nine retired legacy block IDs remain outside the executable corpus. The importer generates the full report in `.snapshot/catalog-audit.md` and `.snapshot/import-report.json`.

The one unresolved source discrepancy is the reported inability to join Crusade with Konstantinos FTO despite the pinned unrestricted Wildcard row. The validator reports this combination as unverified. The audited catalog has no unresolved configuration or quote. Both standard rosters are current against their respective immutable pins. Kestrel resolves 40 standard units, 131 selectable options, 14 bundled options and all item labels in November `7.26329.478`.

## Rules and implementation decisions

- The supported preset is a standard 300-point list under N5.3 + FAQ v0.1. The backend evaluates the purchased troopers once and checks budget, AVA, unique choices, Combat Groups, Fireteam membership and allowances, native anchors, FTO, Command, and attachment constraints.
- Snapshot schema 2 separates executable configurations from profile facts. Regenerate snapshots from the earlier Markdown importer. A configuration can contain multiple Fireteams and parent references. The API keeps the single-team field for existing manual edits.
- Order estimates start with selected troopers available and declared teams intact. Off-table or disrupted conditions can be previewed separately. Included Peripherals and alternate forms use the controller purchase. Separately purchased Palbots cost points and use their own AVA but no separate list slot. Fireteam assembly assumes attached Ancillary models are undeployed.
- The default executable catalog contains approved configurations. Conditional and tentative choices require opt-in. Legal manual edits may use a profile that a tactical policy excludes from recommendations.

## Validation and next milestone

- The upstream baseline passed 22 tests. The updated suite passed 32 tests in Python 3.11, including schema checks, quarantine paths, equivalent discovery, roster and attachment regressions, all nine tactical policies, and transactional edits.
- A fresh pinned download and an offline rebuild produced byte-identical snapshots and audit reports. A loopback Uvicorn smoke test covered discovery, configuration selection, preview, apply, complete analysis, undo and stale revision rejection.
- Milestone 1 builds on this audit. Curate more substitution data where a useful choice is missing.
- Official Army round-trip validation still needs representative complete lists. Reinforcements, optional formats, mission-specific rules and in-game simulation remain outside the supported preset.

## White Company integration (2026-12-11)

White Company (Army 909, NA2) is registered in the importer with November pin `e2a8532270a039796db45bd07b1d111dc7bc8311`, version `7.26329.480`, and a byte-level SHA-256 digest. The Markdown reference remains partial; the imported immutable roster and reviewed Fireteam chart are treated as current for this snapshot, as with the earlier NCA/TAK partial-reference cases. No official live Army verification is claimed.

Static checks using the committed raw pin and catalog found:

- 44 standard unit identities; optional Rumbler and Team-Ops excluded.
- 148 selectable paid/Servant profile records (including Scarface/Cordelia components available only as a mandatory paired purchase), six bundled records.
- 85 catalog blocks, 87 configurations, 107 authored configuration/formation cases (including 48 linked choices), no missing catalog profile or attachment IDs, points/SWC/slot quote mismatches or unresolved proxy references.
- One Core, one Haris, unlimited Duos; six native families, explicit FTO restrictions and required-choice anchors, matching Fusilier/ORC/Varangian equivalences.
- WhiteCo-only default `WC-CH-02:base` = 2 Fugazi + Baggage Mulebot, 22/0, three Regulars. Third Fugazi is an explicit optional 29/0 variant. Default initialization uses the existing new-standard-draft lifecycle, with persisted editable assignments and no reapplication.
- Yáozăo is a separately paid Servant with a parent and no additional slot. Peacemaker Auxbot, Carmen/Bâtard and TAG attachments are bundled, not extra paid bodies. Scarface Alpha/Beta/Gamma and Cordelia are a compulsory same-group two-trooper purchase (80/76/76 points, 1.5 SWC, two Regulars + one Tactical Awareness); one shared AVA, atomic add/remove/transfer, separate physical requirements and personal-block checks. Manual UI previews the package rather than a misleading solo chassis price.
- Two empty weapon placeholders in the November Hawkwood CoC option were removed using the December 4 screenshot-verified profile; the four populated weapon records and exact option identity are retained.
- 14 existing model pools mapped to dedicated WhiteCo identities, shared auxiliary profile keys added, 59 faction-scoped proxy records (30 approved from selected plans, others preferred/conditional/suggested). No new physical bodies; existing 254 assignable bodies remain. Existing Valkyrie/Hippolyta approval preserved with a documented class exception.

New regression module: `tests/test_white_company.py` (seven tests); existing faction-scope, default-scope and full-catalog schema/formation tests updated.

**Pending runtime verification:** no local repository checkout or network access from the execution container, so no Python import, pytest, frontend build, browser or official Army round-trip was executed here. The counts above are static source checks, not generated runtime audit counts. After pulling main, regenerate with `python -m backend.import_data --download`, run `python -m pytest` and build the frontend. Check army 909 in the generated import-report.json and catalog-audit.md before declaring the faction runtime-verified.


## M7 — Advanced tactical intelligence: final acceptance (2026-12-17)

M7A through M7F are implemented on main. The final acceptance audit adds a permanent consolidated verifier, all-army cross-model tests, targeted opponent optimization checks, real-browser workflow coverage, and a resolved-mission provenance fix for learning records. The single verification batch generates revision-stamped reports and enforces existing benchmark thresholds without relaxing them.

**Acceptance status: pending local runtime evidence.** Review `.snapshot/m7-acceptance.md`, `.snapshot/m7-acceptance.json`, and the associated run's optimizer benchmark. Mark M7 accepted only when all required gates pass for the exact main revision. Official Army I.T.S. and real competitive/learning effectiveness remain external limitations.
