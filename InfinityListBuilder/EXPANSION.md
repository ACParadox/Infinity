# Catalog expansion — provisional integration

2026-12-14. Seven established factions and 38 provisional catalogs now import into the 45-army selector. The table counts authored inputs. The December 14 batch adds seven catalogs and restores three previously registered armies that failed import.

| Army ID | Catalog folder | Blocks | Configurations |
| --- | --- | ---: | ---: |
| 102 | Acon | 50 | 121 |
| 105 | Varuna | 36 | 117 |
| 106 | WinterFor | 42 | 120 |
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
| 701 | VAleph | 67 | 124 |
| 703 | OSS | 63 | 142 |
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
| **Total** | | **2554** | **4155** |

## December 14 coverage

The seven new catalogs use the November Army exports and retain the source file, revision and line on each block. The five Combined Army catalogs cover their curated Fireteam tables. Shindenbutai and vanilla PanOceania are initial selections. Shindenbutai follows the faction guide's E/Mitter replacement for the older SMG exception and includes all 13 selected Jizamurai support teams. Enable **Conditional & tentative** to see these tentative recommendations. No defaults or inventory approvals were added.

The offline audit accepted all 326 new configurations. Morat MAF-23 through MAF-25 display the automatic Terrain (Jungle) benefit while linked. It does not change the Fireteam level or require members to have the skill beforehand. Shasvastii uses the documented conservative bonus floor for Hasht and Messer. Onyx restricts Nourkias to Xeodron or eligible Umbra contexts. The Army exports identify skill 259 as Exrah and weapon 219 as Armed Turret (AP Rifle).

Vanilla Yu Jing and Imperial Service enforce the Kuang Shi Monitor dependency in each Combat Group. Ramah's catalog matches its partial roster reference. Grouped-relation warnings for other factions remain visible independently of the TAK artillery exception.

## December 14 configuration audit

The importer accepted all 295 previously quarantined configurations. All 5,575 configurations across the 45 armies now have a supported formation. All 4,151 provisional catalog entries passed their authored combinations. The audit left tactical statuses, ratings and existing accepted Fireteam levels unchanged. Official Army checks remain separate.

- The importer distinguishes repeated chart rows by exact profile group and normalizes composition names within the relevant army. A matching identity cannot satisfy another row’s native minimum.
- Two vanilla Yu Jing blocks now include a reusable same-group Celestial Guard Monitor. One Kuang Shi with the Monitor costs 19 points and 0.5 SWC. Two with the Monitor cost 25 points and 0.5 SWC. Each Monitor supports up to four. An Imperial Service Kuang Shi Core requires exactly one Monitor and loses the link without it.
- Mandatory compound purchases use separate paid members in the same Combat Group with shared AVA. Mirage-5 assigns the package’s 2 SWC to Margot once. The Polaris cap is one in vanilla Ariadna and two in Kosmoflot.
- Two or three different Posthuman Proxy models share one slot and one Regular Order. Pilot-X can take up to two RacerBots. Each Corregidor BambaDroid needs an eligible same-group Coyote. A Puppet Master can control up to three paid PuppetBots with no additional slots or orders.
- A mounted Zondnaut costs one slot. Its dismounted form includes the Zondmate. A linked TAG’s ancillary must remain undeployed, Disconnected or Null. Explicit active ancillary instances block linking.
- Vanilla Ariadna uses an additional SHA-256-verified November export for the solo Shadowcrow profile only. Its earlier chart remains in use.
- FRRM retains the catalog’s separate artillery AVAs and a grouped-relation warning pending official confirmation. The SARTROIDS alternate profiles in vanilla Combined Army and Next Wave remain withheld outside the curated catalog.

## P2 follow-up — manual purchase and scoped AVA

- Mandatory paid pairs now have explicit atomic add, remove and cross-group transfer previews for Mirage-5, Polaris, Kibervolk Patrol, Jazz/Billie, Zoe/Pi-Well, Acontecimento Scylla/Charybdis and the expansion Scarface/Cordelia purchases. Existing Steel Phalanx and White Company behavior is retained. A first manual Posthuman purchase offers two distinct Proxy groups; the validator still rejects incompatible additions and split packages.
- The vanilla Nomads reference (Coyotes, ID 1896) requires a same-group Coyote for each BambaDroid. The pinned vanilla Army export does not contain the explicit relation present in Corregidor, so vanilla follows its committed reference without importing Corregidor's additional option 7–9 restriction. Both armies retain their respective parent AVA.
- Non-grouped mutual AVA now preserves each source row's profile-group selector. Unscoped rows continue to count shared unit purchases, not extra package bodies. Grouped artillery ambiguity is not reinterpreted; the TAK exception is unchanged.
- Tests cover atomic manual pairs, standalone options, Posthuman initial purchase, vanilla Coyote dependencies and scoped limits. The previously documented 5,575 accepted configurations are the baseline, not a newly executed audit. A fresh pinned download, cached audit and full test run are still required before closing issue #1.

### Pinned-source exclusion review

A connector-based inspection matched all 38 expansion files to their declared Git blob IDs and reproduced the `expansion_withheld` predicates against their raw JSON. This is a source-level review, not a Python importer or catalog audit. None of the named P2 families is withheld by those predicates. Six unit records (18 enabled group-option rows) remain withheld before and after the manual-purchase changes:

| Army | Unit ID | Enabled group/option IDs | Reason |
| --- | --- | --- | --- |
| Varuna (105) | 1216 | 1/1–1/6 | Malformed item record |
| Vanilla ALEPH (701) | 1556 | 1/6, 1/7 | Malformed item record |
| Vanilla Combined Army (601) | 1885 | 1/1–1/3 | Ambiguous base/alternate form |
| Vanilla Combined Army (601) | 1886 | 1/1–1/2 | Ambiguous base/alternate form |
| Next Wave (605) | 1885 | 1/1–1/3 | Ambiguous base/alternate form |
| Next Wave (605) | 1886 | 1/1–1/2 | Ambiguous base/alternate form |

All other expansion armies have zero unit records withheld by these predicates. Counts exclude intentionally optional troops, disabled rows, established-army-specific exceptions, downstream profile warnings, and dependent catalog configurations. No new source profiles were enabled by this follow-up; manual purchase previews now make the previously supported packages easier to select. Do not interpret these results as proof of official Army legality.

## P3 — Collection expansion

See [COLLECTION.md](COLLECTION.md#p3--expansion-collection-support-2026-12-14) for the shared inventory mapping, scoped proxy policy, collection coverage endpoint and initial Cheerleaders packages. Four owned-core variants add four configurations to the authored catalog baseline (5,579 across all armies if the rebuilt audit accepts all four). This is an expected count, not a new runtime audit result. P2 tests were subsequently reported passing locally by the user before P3 work began. P3 requires its own fresh verification.

## Integration boundaries

- Each new roster uses its catalog's explicitly declared immutable Army commit and version; the exact Git blob ID is verified before parsing. The established seven retain their existing SHA-256 checks. Source digests continue to be SHA-256. OSS uses the upstream archive directory `operations` while preserving the catalog slug `operations-subsection`.
- Native Fireteam IDs are explicitly mapped in chart order, preserving authors' IDs, raw allowances, required rows, FTO restrictions, counts-as identities and family scopes. Corregidor Surface and Deepspace Wildcards are separate; Correctional wildcard access is conservatively withheld until confirmed. Invincible Forward has no Wildcards. The existing older FRRM and Varuna chart pins match the November charts. The vanilla Ariadna catalog still pins the earlier roster; P5 imports the November chart as a verified supplement, with the Shadowcrow wildcard restricted to FTO. The only pinned Shadowcrow option is non-FTO.
- New armies are marked partial/provisional in the selector and complete-list analysis. The concrete supported subset can pass configuration audit; exact membership, source quote, unverified profile, and special-condition failures remain quarantined. No configuration status or tactical rating was promoted. No new automatic starting purchases, collection quantities, proxy approvals or Army-code compatibility claims were added.
- The initial WinterFor conversion omitted required block-level source and mapping-status fields. These are restored from the first existing configuration's provenance and the configuration mapping statuses, without changing members or quotes.
- Unit-level compound purchases, grouped roster dependencies, multiple AVA scopes, malformed item records and ambiguous base/alternate profiles without explicit implementation are withheld from selectable rosters. A withheld unit remains visible in the raw reference and diagnostic report; dependent catalog configurations are quarantined rather than repaired automatically. Existing Steel Phalanx and White Company paid-pair rules remain in place. Unknown decoded item labels on new profiles are flagged unverified rather than guessed. Optional Spec-Ops/Team-Ops and Reinforcements are excluded.
- Missing or invalid new catalog/pin inputs produce `expansion-import-failed` diagnostics and do not remove established armies. The new test suite requires **all** registered factions to import; a successful base snapshot alone is not acceptance of the expansion.

- The December 12 batch pins November 7.26329.480 for all ten catalogs; the exact Git blob IDs and family order were checked against the upstream archive. Ikari and StarCo have current archived references but partial November catalogs: the manifest permits this specific distinction without promoting either. Druze's Denma chart alias resolves to unit 1749; Tohaa's unparenthesized Ioann Triad identity is retained. Tohaa has unlimited Haris and two Duos; vanilla JSA and O-12 have one Haris and two Duos, no Cores.
- The December 14 audit verified all 50 Tohaa and 46 Ōban Fireteam mappings. All 228 configurations passed all 248 authored formation checks. The importer resolves Exrah and SymbioBomb from pinned Army filters, treats Chaksa Servants as paid attachments with no extra slot, and normalizes the Ōban Keisotsus identity while retaining the mandatory Keisotsu. Both armies remain provisional. Profile-scoped non-grouped mutual limits preserve source profile-group selectors; grouped artillery and compound purchases remain withheld where unsupported.

## Local verification

Run from InfinityListBuilder in Windows CMD:

~~~cmd
git pull --ff-only
.venv\Scripts\python.exe -m backend.import_data --download
.venv\Scripts\python.exe -m pytest -ra
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run test:e2e
~~~

The expansion uses 38 primary pins plus the Shadowcrow supplement. Run the download step once to cache the supplement. Expect 45 of 45 armies. Inspect `.snapshot/import-report.json` and `.snapshot/catalog-audit.md` after rebuilding. The December 14 backend run found zero quarantined configurations. Official Army acceptance remains separate.

Remaining verification covers roster warnings, collection mappings and representative official Army checks. Keep tactical acceptance independent of profile mapping.


## P4 — Official Army interoperability

Production standard-300 Army exchange is implemented with exact local roster round-trip validation. The pinned importer retains unit-level purchase keys for reviewed packages, and the representative audit CLI creates an official I.T.S. check queue for all registered armies. See [ARMY_EXCHANGE.md](ARMY_EXCHANGE.md) for format limitations, captured official evidence, and pending live checks. Do not promote provisional faction coverage solely because an internally generated code round-trips.


## P5 — Remaining roster and Fireteam reconciliation (2026-12-15)

The earlier 18-option exclusion table is a historical baseline, not the current
importer result. The current main branch already contained guarded corrections
for Zulu-Cobra (105/1216, options 1–6) and John Hawkwood (701/1556, options 6–7).
The raw records contain exactly two leading empty weapon records on Zulu-Cobra
option 3, three on option 6 and two on Hawkwood option 7, followed by four actual
weapon IDs in each case. P5 adds explicit regression tests for all eight
loadouts without altering their costs, orders, weapon IDs or AVA.

### SARTROIDS

The two November exports (7.26329.479, immutable commit
e2a8532270a039796db45bd07b1d111dc7bc8311) for Combined Army (601) and Next Wave
(605) contain units 1885 (Ranters, three options) and 1886 (Puzzlers, two
options). Each option applies to a Connected base (ID 1) and Autonomous base
(ID 2), not two independent purchases. Both modes have the same S5 silhouette
and faction-specific AVA; the options have minis=0 and no printed orders.

P5 recognizes only this exact source shape and imports ten paid purchases, with
one non-purchasable alternate statline per purchase. The explicit Cyberplug
flag distinguishes these from Servants, PuppetBots and included alternate
forms. The paid model consumes its own AVA, points and SWC, but no additional
slot or Order. Same-group Cyberplug controllers are required, with a total
limit of two across Ranters and Puzzlers per controller, and no mixing with
Servants. Controllers with attached Cyberplug Peripherals cannot join
Fireteams. See the [N5.3 Peripheral rules](https://infinitythewiki.com/Peripheral#Peripheral_(Cyberplug)).
The pinned controller options are Med-Tech Obsidon 601/507/1/1/6;
605/507/1/1/7; and Gearheads 605/1884/1/1/1–2. The selected physical model is
counted once regardless of its alternate statline. Manual recruitment and
exact loadout replacement support paid Cyberplug models. No ownership,
proxy approval or tactical rating is invented; no new curated configurations
are authored. Local Army-code exchange reconstructs the parent only when there
is exactly one compatible controller in the same group; use native JSON for
ambiguous assignments. In-game Connected/Autonomous switching is outside
this listbuilder's simulation scope.

### FRRM grouped artillery

The exact FRRM September and November pins both contain the same grouped
relation as TAK: unit 257/profile 2, unit 256/profile 1 and unit 1524/profile 2,
min 1/max 2, group=true. All three individual unit AVAs are 2 in both FRRM
pins. The archive alone does not establish the intended grouped semantics,
especially since the Kuryer group is 1 and its base ID is 1. The observed TAK
validator behavior is useful precedent but not FRRM-specific proof. Preserve
the established independent AVAs and the grouped-relation warning. New
regressions guard the current policy with and without Dozers, and reject
exceeding each individual AVA. This is not a newly verified external legality
claim.

### Military Orders Konstantinos

The November Military Orders source still has an unrestricted Konstantinos FTO
Wildcard with Crosier/Order Sergeant counts-as, and the local reference records
the user's conflicting Army observation. Keep the source row and diagnostic
for provenance. The rules engine now rejects Crusade + Konstantinos as an
explicit conservative project restriction rather than accepting an unverified
preview. Other families and native-anchor requirements are unchanged. Do not
remove the source discrepancy until there is authoritative evidence.

### Vanilla Ariadna Shadowcrow

The SHA-256-verified November 7.26329.479 supplement adds one Wildcard table:
Shadowcrow, max 1, comment FTO. Native families, limits and descriptions are
unchanged from the older catalog pin; the importer checks those conditions
before using the supplement. The sole option 301/1942/1/1/4 is non-FTO. No
legal Shadowcrow Fireteam purchase can currently be constructed, and the
shadowcrow-fto-unavailable diagnostic explains why. No FTO profile is invented
or copied from another faction.

### Verification status

Source-level inspection confirms the expected 18/18 option coverage after P5
(eight previously repaired, ten newly modeled), subject to the local rebuilt
snapshot and regression suite. The 45-army reference audit passed before P5;
it has not yet been rerun against this revision. The new regression file is
tests/test_p5_roster_reconciliation.py. A local full rebuild, backend/frontend
tests, catalog audit and InfinityDB representative audit are required to
confirm the final counts. The live InfinityDB unit API could not be accessed
from the editing session. FRRM and Konstantinos external discrepancies and the
missing Shadowcrow FTO purchase remain explicitly unresolved.
