# Steel Phalanx — official Army round-trip audit

Status: **complete for the three representative rosters; all three official I.T.S. checks and all eight local audit regressions passed** (2026-12-11).

Scope: standard 300-point Steel Phalanx (702), pinned Army export `7.26246.159`, immutable source commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`. The earlier [Caledonia audit](tests/test_caledonia_army_roundtrip.py) verified the ordinary main-section roster wire layout against a real official Army v7.3.0 code. On December 11, 2026, the user supplied screenshots of both ordinary Steel Phalanx candidate imports in official Army and reported that both passed I.T.S. Check. The supplied URLs match the candidate codes byte-for-byte after URL unescaping. A separate Generate Army Code dialog capture and the live Army version were not supplied; independent official export generation is therefore not claimed. [Pinned source](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) · [Official Army](https://infinitytheuniverse.com/army/infinity/steel-phalanx/) · [Local audit tests](tests/test_steel_phalanx_army_roundtrip.py).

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

The raw export contains a distinct unit-level option with `includes: [{group:1,option:7,q:1},{group:3,option:1,q:1}]`, two Regular Orders and a 37-point quote. Group 3 option 1 is disabled as an independent purchase; it is not the synchronized Peripheral in group 2. The user subsequently supplied the actual compound roster code: its wire record is `(unit=721, profile_group=0, option=1)`, not two independent records. The record expands to the two paid profile IDs in the local snapshot. The local pair fixture represents both exact paid profiles, consuming one Scylla AVA.

Native Fireteams: Hector + two Thorakitai Core FT2; Officer + Phoenix + Myrmidon Core FT3. Solo FTO adds a Hoplite/Scylla Steel Duo FT2; paid pair adds a Hoplite/Scylla/Charybdis Steel Haris FT3; synchronized case leaves Hoplite and Scylla independent. Confirm the official roster, then check Fireteam membership independently against the pinned chart. Do not assume official Army codes preserve application Fireteam, block, mission or miniature metadata. Preserve native JSON for those.

## Live acceptance procedure

1. Open the generated **candidate** links below in official Army. These were derived using the previously observed Caledonia layout; both have now been successfully imported and validated in the live Steel Phalanx UI by the user.
   - [Solo FTO candidate](https://infinitytheuniverse.com/army/list/gr4Nc3RlZWwtcGhhbGFueBJTUEggU29sbyBGVE8gQXVkaXSBLAIBAQAJAIJTAQEAAACCUwEBAAAAglEBAQAAAIJRAQEAAACCVAEBAAAAgvIBAwAAAIJYAQEAAACCWAEGAAAAgk4BAgAAAgEABQCGNwEDAAAAgtEBBwAAAIJZAQIAAACCYAEBAAAAgkwBBAAA)
   - [Synchronized candidate](https://infinitytheuniverse.com/army/list/gr4Nc3RlZWwtcGhhbGFueA5TUEggU3luYyBBdWRpdIEsAgEBAAkAglMBAQAAAIJTAQEAAACCUQEBAAAAglEBAQAAAIJUAQEAAACC8gEDAAAAglgBAQAAAIJYAQYAAACCTgECAAACAQAFAIY3AQMAAACC0QEBAAAAglkBAgAAAIJgAQEAAACCTAEEAAA%3D)
2. For each, confirm list name, faction, exact loadouts, duplicates, groups and totals. Run I.T.S. Check and record the complete result, Army version and date. If a generated code is rejected or the current roster has drifted from the pin, retain the discrepancy; do not adjust pinned data without reconciling evidence.
3. The compound list was captured from the modified solo list, retaining the original title `SPH Solo FTO Audit` rather than the suggested `SPH Pair Audit`. Its Group 2 order is the compound purchase first, Hoplite second, then Officer, Phoenix and Myrmidon. [Open captured 293-point paired roster](https://infinitytheuniverse.com/army/list/gr4Nc3RlZWwtcGhhbGFueBJTUEggU29sbyBGVE8gQXVkaXSBLAIBAQAJAIJTAQEAAACCUwEBAAAAglEBAQAAAIJRAQEAAACCVAEBAAAAgvIBAwAAAIJYAQEAAACCWAEGAAAAgk4BAgAAAgEABQCC0QABAAAAhjcBAwAAAIJZAQIAAACCYAEBAAAAgkwBBAAA).
4. The captured code contains a single unit-level option record for Scylla and Charybdis. The local audit expands that record to both purchased profiles, preserves the actual captured name and ordering, compares against the linked native roster by exact group/profile multiplicities, re-encodes the captured bytes, and reimports native JSON without inventing Fireteams. The user explicitly confirmed the paired I.T.S. Check passed. Independently generated ordinary codes would still be required for a complete export-generation compatibility claim. The live Army version is not known from the screenshot.
5. The two user-supplied validated URLs are now committed as permanent regression fixtures. Run the assertions against the pinned local snapshot from Windows CMD in InfinityListBuilder:

~~~cmd
.venv\Scripts\python.exe -m pytest tests/test_steel_phalanx_army_roundtrip.py -v
~~~

No environment variables are needed and the two ordinary cases no longer skip. Local fixture execution remains distinct from the user-reported live validation. The compound case now has a dedicated captured-code decoder, encoder and native reimport comparison; run all eight audit cases. The test helper is audit-only, not a supported application import/export codec.

## Evidence log

| Evidence | Result |
| --- | --- |
| Pinned exact profile / points / SWC / paid slot comparison | Static source review complete |
| Local native JSON and ordinary candidate-code tests | All seven previously committed cases passed in the user-reported 127-test suite at `7097cfa4d0a4163cf75476ca29df89f05838e4ad` |
| Official Army solo import and check | Passed (user-reported); screenshot confirms 281/2.5, Group 1 142 points/9 Regulars, Group 2 139 points/5 Regulars; supplied URL matches fixture |
| Official Army synchronized import and check | Passed (user-reported); screenshot confirms 288/2.5, Group 1 142 points/9 Regulars, Group 2 146 points/5 Regulars, bundled Devabot Charybdis; supplied URL matches fixture |
| Independent official Generate Army Code capture | Not separately demonstrated for ordinary lists; supplied links match original candidates |
| Official Army paid pair roster and returned code | Screenshot and new code supplied 2026-12-11: 293 points, 2.5 SWC, Group 1 142 points/9 Regulars, Group 2 151 points/6 Regulars, combined Scylla FTO & Charybdis FTO purchase. I.T.S. Check passed (explicitly user-confirmed 2026-12-11). |
| Paid pair wire format and reimport | Captured record `00 82 d1 00 01 00 00` verified by decoding bytes; Group 2 contains five wire records representing six paid troopers. Added audit-only regression in `a334fe668267cc8c3dae401589050a3bc52179eb`; user-reported full pytest run passed all 128 tests in 13.13 seconds, including all eight Steel Phalanx Army audit cases. |
| Official Army Fireteam / application metadata preservation | Not claimed |
| Steel Phalanx browser acceptance | All 12 Playwright cases passed, including all three Steel Phalanx workflows, on the current frontend build; latest complete reported run 1.1 minutes. |

No roster pin, recommendation policy or supported application export format was changed. The catalog backend audit, compound regression and paired I.T.S. Check have passed. Catalog migration promoted in `d11e7739ae359f1cd2eeb3d70a3d576778077282`. This is representative roster interoperability, not production support for arbitrary Army-code exchange.
