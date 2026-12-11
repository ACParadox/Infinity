# Steel Phalanx — official Army round-trip audit

Status: **fixture and static audit prepared; live exchange not yet verified** (2026-12-11).

Scope: standard 300-point Steel Phalanx (702), pinned Army export `7.26246.159`, immutable source commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`. The earlier [Caledonia audit](tests/test_caledonia_army_roundtrip.py) verified the ordinary main-section roster wire layout against a real official Army v7.3.0 code. This document does not extend that live verification to Steel Phalanx. [Pinned source](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) · [Official Army](https://infinitytheuniverse.com/army/infinity/steel-phalanx/) · [Local audit tests](tests/test_steel_phalanx_army_roundtrip.py).

## Expected roster fixtures

All three lists share Group 1 and the independent CoC/ARO Core in Group 2. Names and codes are intentionally fixed for reproducibility. Group 1 uses Hector Plasma Lieutenant (two LT Orders), Daleth FO (one Tactical Awareness Order) and the default five-model Cheerleaders.

| Combat Group | Exact pinned profile | Purchase | Quantity | Points each | SWC each |
| --- | --- | --- | ---: | ---: | ---: |
| 1 | 702/595/1/1/1 | Netrod | 2 | 6 | 0 |
| 1 | 702/593/1/1/1 | Lamedh | 2 | 7 | 0 |
| 1 | 702/596/1/1/1 | Baggage Probot | 1 | 8 | 0 |
| 1 | 702/754/1/1/3 | Hector Plasma LT | 1 | 65 | 0 |
| 1 | 702/600/1/1/1 | Thorakites SMG | 1 | 12 | 0 |
| 1 | 702/600/1/1/6 | Thorakites FO | 1 | 13 | 0 |
| 1 | 702/590/1/1/2 | Daleth FO | 1 | 18 | 0 |
| 2 | 702/1591/1/1/3 | Hoplite MULTI Specialist | 1 | 36 | 0 |
| 2 | 702/601/1/1/2 | Myrmidon Officer AP SMG CoC | 1 | 30 | 0.5 |
| 2 | 702/608/1/1/1 | Phoenix HRL | 1 | 32 | 1.5 |
| 2 | 702/588/1/1/4 | Myrmidon Chain Rifle | 1 | 16 | 0 |

Common subtotal: **256 points, 2 SWC, 13 slots**, Group 1 nine native Regular Orders, Group 2 four. Use exactly one of the following Scylla choices in Group 2:

| Case / list name | Exact additional purchase | Expected points / SWC / slots | Group 2 native Regular |
| --- | --- | --- | ---: |
| Solo — SPH Solo FTO Audit | 702/721/1/1/7 (Scylla FTO, 25/0.5) | 281 / 2.5 / 14 | 5 |
| Synchronized — SPH Sync Audit | 702/721/1/1/1 (Scylla HD with bundled Devabot, 32/0.5) | 288 / 2.5 / 14 | 5 |
| Pair — SPH Pair Audit | Unit option 721/1: Scylla FTO 702/721/1/1/7 + Charybdis FTO 702/721/3/1/1 (37/0.5) | 293 / 2.5 / 15 | 6 |

The raw export contains a distinct unit-level option with `includes: [{group:1,option:7,q:1},{group:3,option:1,q:1}]`, two Regular Orders and a 37-point quote. Group 3 option 1 is disabled as an independent purchase; it is not the synchronized Peripheral in group 2. Do not encode the paid pair as two independent Army records or guess the unit-level option wire marker without a real capture. The local pair fixture represents both exact paid profiles, consuming one Scylla AVA.

Native Fireteams: Hector + two Thorakitai Core FT2; Officer + Phoenix + Myrmidon Core FT3. Solo FTO adds a Hoplite/Scylla Steel Duo FT2; paid pair adds a Hoplite/Scylla/Charybdis Steel Haris FT3; synchronized case leaves Hoplite and Scylla independent. Confirm the official roster, then check Fireteam membership independently against the pinned chart. Do not assume official Army codes preserve application Fireteam, block, mission or miniature metadata. Preserve native JSON for those.

## Live acceptance procedure

1. Open the generated **candidate** links below in official Army. These were derived using the previously observed Caledonia layout; they have not been imported in the live Steel Phalanx UI.
   - [Solo FTO candidate](https://infinitytheuniverse.com/army/list/gr4Nc3RlZWwtcGhhbGFueBJTUEggU29sbyBGVE8gQXVkaXSBLAIBAQAJAIJTAQEAAACCUwEBAAAAglEBAQAAAIJRAQEAAACCVAEBAAAAgvIBAwAAAIJYAQEAAACCWAEGAAAAgk4BAgAAAgEABQCGNwEDAAAAgtEBBwAAAIJZAQIAAACCYAEBAAAAgkwBBAAA)
   - [Synchronized candidate](https://infinitytheuniverse.com/army/list/gr4Nc3RlZWwtcGhhbGFueA5TUEggU3luYyBBdWRpdIEsAgEBAAkAglMBAQAAAIJTAQEAAACCUQEBAAAAglEBAQAAAIJUAQEAAACC8gEDAAAAglgBAQAAAIJYAQYAAACCTgECAAACAQAFAIY3AQMAAACC0QEBAAAAglkBAgAAAIJgAQEAAACCTAEEAAA%3D)
2. For each, confirm list name, faction, exact loadouts, duplicates, groups and totals. Run I.T.S. Check and record the complete result, Army version and date. If a generated code is rejected or the current roster has drifted from the pin, retain the discrepancy; do not adjust pinned data without reconciling evidence.
3. For the compound case, use the solo list as a starting point, remove standalone Scylla, select the official combined **Scylla FTO & Charybdis FTO** option, keep the purchase in Group 2 and name it SPH Pair Audit. Confirm 293/2.5/15 and I.T.S. Check. If the solo link does not import, reconstruct the list manually from the table instead.
4. Copy the fresh official Generate Army code for each list (not the candidate URL). Return the three raw codes and the check results; capture screenshots if practical. Record any discrepancy in groups, slots, SWC, orders, attachments or roster profile IDs. Compound-code parsing remains explicitly blocked until this evidence identifies the actual wire layout.
5. For solo and synchronized codes, run the optional captured-code assertions against the pinned local snapshot. From Windows CMD in InfinityListBuilder:

~~~cmd
set "INFINITY_SPH_SOLO_OFFICIAL_CODE=<fresh solo code>"
set "INFINITY_SPH_SYNC_OFFICIAL_CODE=<fresh synchronized code>"
.venv\Scripts\python.exe -m pytest tests/test_steel_phalanx_army_roundtrip.py -v
~~~

These environment variables accept the code itself (URL-unescaping is supported), not the full URL. Without them the captured-code tests skip; local candidate-code and native JSON tests do not constitute live evidence. The compound case remains a native fixture plus a capture request; after obtaining its official wire record, add a dedicated decoder assertion and reimport comparison. The test helper is audit-only, not a supported application import/export codec.

## Evidence log

| Evidence | Result |
| --- | --- |
| Pinned exact profile / points / SWC / paid slot comparison | Static source review complete |
| Local native JSON and ordinary candidate-code tests | User-reported progress: all five passed; two live-capture tests skipped |
| Official Army solo import, check and returned code | Pending |
| Official Army synchronized import, check and returned code | Pending |
| Official Army paid pair check and returned code | Pending |
| Paid pair wire format and reimport | Pending |
| Official Army Fireteam / application metadata preservation | Not claimed |
| Steel Phalanx browser acceptance | Two of three passed; complete 12-case suite: 11 passed, one failed. Current-bundle rerun pending. See [Subtask 9](IMPLEMENTATION_STATUS.md#subtask-9--full-regression-verification-2026-12-11). |

No change to catalog migration status, roster pin, recommendation policy or supported application export format is justified by these preparatory fixtures.
