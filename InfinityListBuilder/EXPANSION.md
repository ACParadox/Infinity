# Catalog expansion — provisional integration

2026-12-14. Seven established factions and 38 provisional catalogs now import into the 45-army selector. The table counts authored inputs. The December 14 batch adds seven catalogs and restores three previously registered armies that failed import.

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
| 801 | Tohaa | 115 | 115 |
| 902 | Druze | 43 | 93 |
| 904 | Ikari | 45 | 116 |
| 905 | StarCo | 50 | 141 |
| 908 | Dahshat | 36 | 114 |
| 1001 | VO12 | 41 | 134 |
| 1002 | Starmada | 38 | 117 |
| 1003 | TorchlightBrigade | 44 | 138 |
| 1101 | VJSA | 62 | 122 |
| 1103 | Oban | 113 | 113 |
| 101 | VPanO | 15 | 15 |
| 601 | VCA | 50 | 50 |
| 602 | Morat | 42 | 42 |
| 603 | Shasvastii | 24 | 24 |
| 604 | Onyx | 39 | 39 |
| 605 | NextWave | 36 | 36 |
| 1102 | Shindenbutai | 120 | 120 |
| **Total** | | **2554** | **4151** |

## December 14 coverage

The seven new catalogs use the November Army exports and retain the source file, revision and line on each block. The five Combined Army catalogs cover their curated Fireteam tables. Shindenbutai and vanilla PanOceania are initial selections. Shindenbutai follows the faction guide's E/Mitter replacement for the older SMG exception and includes all 13 selected Jizamurai support teams. Enable **Conditional & tentative** to see these tentative recommendations. No defaults or inventory approvals were added.

The offline audit accepted all 326 new configurations. Morat MAF-23 through MAF-25 display the automatic Terrain (Jungle) benefit while linked. It does not change the Fireteam level or require members to have the skill beforehand. Shasvastii uses the documented conservative bonus floor for Hasht and Messer. Onyx restricts Nourkias to Xeodron or eligible Umbra contexts. The Army exports identify skill 259 as Exrah and weapon 219 as Armed Turret (AP Rifle).

Vanilla Yu Jing and Imperial Service now withhold the Kuang Shi dependency without treating it as a mutual maximum. Ramah's catalog matches its partial roster reference. Grouped-relation warnings for other factions remain visible independently of the TAK artillery exception.

## Integration boundaries

- Each new roster uses its catalog's explicitly declared immutable Army commit and version; the exact Git blob ID is verified before parsing. The established seven retain their existing SHA-256 checks. Source digests continue to be SHA-256. OSS uses the upstream archive directory `operations` while preserving the catalog slug `operations-subsection`.
- Native Fireteam IDs are explicitly mapped in chart order, preserving authors' IDs, raw allowances, required rows, FTO restrictions, counts-as identities and family scopes. Corregidor Surface and Deepspace Wildcards are separate; Correctional wildcard access is conservatively withheld until confirmed. Invincible Forward has no Wildcards. The existing older FRRM and Varuna chart pins match the November charts. Vanilla Ariadna's November chart adds Shadowcrow FTO; its catalog still pins the earlier roster/chart, so the new wildcard is not silently imported.
- New armies are marked partial/provisional in the selector and complete-list analysis. The concrete supported subset can pass configuration audit; exact membership, source quote, unverified profile, and special-condition failures remain quarantined. No configuration status or tactical rating was promoted. No new automatic starting purchases, collection quantities, proxy approvals or Army-code compatibility claims were added.
- The initial WinterFor conversion omitted required block-level source and mapping-status fields. These are restored from the first existing configuration's provenance and the configuration mapping statuses, without changing members or quotes.
- Unit-level compound purchases, grouped roster dependencies, multiple AVA scopes, malformed item records and ambiguous base/alternate profiles without explicit implementation are withheld from selectable rosters. A withheld unit remains visible in the raw reference and diagnostic report; dependent catalog configurations are quarantined rather than repaired automatically. This includes Mirage-5, Polaris, certain Scylla/Scarface/Jazz/Zoe/Zondnautica entries in new armies, Posthumans, multi-profile Kuang Shi, and Coyote/Bambadroid. Existing Steel Phalanx and White Company paid-pair rules remain in place. Unknown decoded item labels on new profiles are flagged unverified rather than guessed. Optional Spec-Ops/Team-Ops and Reinforcements are excluded.
- Missing or invalid new catalog/pin inputs produce `expansion-import-failed` diagnostics and do not remove established armies. The new test suite requires **all** registered factions to import; a successful base snapshot alone is not acceptance of the expansion.

- The December 12 batch pins November 7.26329.480 for all ten catalogs; the exact Git blob IDs and family order were checked against the upstream archive. Ikari and StarCo have current archived references but partial November catalogs: the manifest permits this specific distinction without promoting either. Druze's Denma chart alias resolves to unit 1749; Tohaa's unparenthesized Ioann Triad identity is retained. Tohaa has unlimited Haris and two Duos; vanilla JSA and O-12 have one Haris and two Duos, no Cores.
- The December 14 audit verified all 50 Tohaa and 46 Ōban Fireteam mappings. All 228 configurations passed all 248 authored formation checks. The importer resolves Exrah and SymbioBomb from pinned Army filters, treats Chaksa Servants as paid attachments with no extra slot, and normalizes the Ōban Keisotsus identity while retaining the mandatory Keisotsu. Both armies remain provisional. Profile-scoped non-grouped mutual limits are conservatively applied at unit level by the existing importer; grouped artillery and compound purchases remain withheld where unsupported.

## Local verification

Run from InfinityListBuilder in Windows CMD:

~~~cmd
git pull --ff-only
.venv\Scripts\python.exe -m backend.import_data --download
.venv\Scripts\python.exe -m pytest -ra
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run test:e2e
~~~

The expansion uses 38 immutable pins. Expect 45 of 45 armies. Inspect `.snapshot/import-report.json` and `.snapshot/catalog-audit.md` after rebuilding. The December 14 backend run found 3,755 valid and 396 quarantined configurations across the 38 provisional armies. Official Army acceptance remains separate.

The next work is to reconcile generated audit findings, explicitly implement missing purchase/AVA rules, review collection mappings, and capture representative official Army checks. Do not bulk-promote catalog migration statuses.
