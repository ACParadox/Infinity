# Catalog expansion — provisional integration

2026-12-11. Seven established factions remain unchanged. Twenty-one newly authored JSON catalogs (1,641 blocks and 2,622 configurations at registration) are registered in [backend/expansion.py](backend/expansion.py), bringing the intended selector to 28 armies. Counts describe authored inputs, not successful runtime audits.

| Army ID | Catalog folder | Blocks | Configurations |
| --- | --- | ---: | ---: |
| 102 | Acon | 50 | 120 |
| 105 | Varuna | 36 | 117 |
| 106 | WinterFor | 42 | 119 |
| 201 | VYuJing | 84 | 157 |
| 202 | ISS | 64 | 159 |
| 204 | IA | 59 | 89 |
| 205 | WhiteBanner | 57 | 103 |
| 301 | VAriadna | 187 | 214 |
| 303 | FRRM | 76 | 76 |
| 304 | USAriadna | 94 | 94 |
| 306 | Kosmoflot | 120 | 120 |
| 401 | VHaqq | 67 | 152 |
| 402 | HB | 95 | 99 |
| 403 | QapuKhalqi | 117 | 117 |
| 404 | Ramah | 53 | 122 |
| 501 | VNomads | 49 | 162 |
| 502 | Corregidor | 101 | 101 |
| 503 | Bakunin | 37 | 114 |
| 504 | Tunguska | 123 | 123 |
| 701 | VAleph | 67 | 123 |
| 703 | OSS | 63 | 141 |
| **Total** | | **1641** | **2622** |

## Integration boundaries

- Each new roster uses its catalog's explicitly declared immutable Army commit and version; the exact Git blob ID is verified before parsing. The established seven retain their existing SHA-256 checks. Source digests continue to be SHA-256. OSS uses the upstream archive directory `operations` while preserving the catalog slug `operations-subsection`.
- Native Fireteam IDs are explicitly mapped in chart order, preserving authors' IDs, raw allowances, required rows, FTO restrictions, counts-as identities and family scopes. Corregidor Surface and Deepspace Wildcards are separate; Correctional wildcard access is conservatively withheld until confirmed. Invincible Forward has no Wildcards. The existing older FRRM and Varuna chart pins match the November charts. Vanilla Ariadna's November chart adds Shadowcrow FTO; its catalog still pins the earlier roster/chart, so the new wildcard is not silently imported.
- New armies are marked partial/provisional in the selector and complete-list analysis. The concrete supported subset can pass configuration audit; exact membership, source quote, unverified profile, and special-condition failures remain quarantined. No configuration status or tactical rating was promoted. No new automatic starting purchases, collection quantities, proxy approvals or Army-code compatibility claims were added.
- The initial WinterFor conversion omitted required block-level source and mapping-status fields. These are restored from the first existing configuration's provenance and the configuration mapping statuses, without changing members or quotes.
- Unit-level compound purchases, grouped roster dependencies, multiple AVA scopes, malformed item records and ambiguous base/alternate profiles without explicit implementation are withheld from selectable rosters. A withheld unit remains visible in the raw reference and diagnostic report; dependent catalog configurations are quarantined rather than repaired automatically. This includes Mirage-5, Polaris, certain Scylla/Scarface/Jazz/Zoe/Zondnautica entries in new armies, Posthumans, multi-profile Kuang Shi, and Coyote/Bambadroid. Existing Steel Phalanx and White Company paid-pair rules remain in place. Unknown decoded item labels on new profiles are flagged unverified rather than guessed. Optional Spec-Ops/Team-Ops and Reinforcements are excluded.
- Missing or invalid new catalog/pin inputs produce `expansion-import-failed` diagnostics and do not remove established armies. The new test suite requires **all** registered factions to import; a successful base snapshot alone is not acceptance of the expansion.

## Local verification

Run from InfinityListBuilder in Windows CMD:

~~~cmd
git pull --ff-only
.venv\Scripts\python.exe -m backend.import_data --download
.venv\Scripts\python.exe -m pytest -ra
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run test:e2e
~~~

The initial download includes 21 new immutable pins. Inspect the printed imported-army count (target 28/28), explicit provisional failures, and `.snapshot/import-report.json` / `.snapshot/catalog-audit.md`. Report configuration counts and actual quarantine reasons before making per-faction corrections. The existing 128-case backend suite gains three expansion regression functions (expected 131 cases, subject to collection). The browser suite still contains 12 tests. No local runtime or official Army verification of the new armies was performed through the GitHub connector; all remain provisional pending execution and faction-specific acceptance.

The next work is to reconcile generated audit findings, explicitly implement missing purchase/AVA rules, review collection mappings, and capture representative official Army checks. Do not bulk-promote catalog migration statuses.
