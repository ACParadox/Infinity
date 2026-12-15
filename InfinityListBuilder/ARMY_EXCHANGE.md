# Infinity Army exchange — P4

## Supported workflow

P5: Paid Cyberplug Peripherals (SARTROIDS) use one purchase per selected loadout. Their Autonomous statline is not a separate purchase. As with paid Servants and PuppetBots, local Army-code import/export requires exactly one compatible same-group controller to reconstruct the assignment; otherwise use native JSON. No captured official Cyberplug code or live external acceptance is claimed.

- In the workspace, select **Export Army code**, copy the code or open the official list URL. Export checks the active standard-300 snapshot, local legality, name, faction, exact purchased-profile multiplicities, Combat Groups, points, signed SWC totals and slots by decoding the candidate before returning it.
- **Import Army code** accepts raw Base64, URL-escaped Base64 or an official `https://infinitytheuniverse.com/army/list/...` URL. It resolves only exact pinned profiles, uses the same local preview validator, creates proper owning blocks and the Command reference, and saves a new unrestricted list with initial compatible miniature assignments. It does not reapply defaults or modify the original saved list.
- Native JSON is still the complete backup format. Army codes do not exchange Fireteams, modular templates, missions, game notes, tactical preferences, locks, or collection data. Included peripheral/alternate forms are represented by their purchase rather than separate records. Paid Servants and PuppetBots are separate records; controller assignment is reconstructed only when there is exactly one eligible same-group controller. If ambiguous, reject the exchange and preserve the native list. 
- The implemented wire format is the captured N5 main-section layout: one or two sequential standard Combat Groups, 300-point cap, version-1 group header, ordinary record flags zero, UTF-8 names. Nonstandard caps, Reinforcements, legacy record layouts, Spec-Ops/modifiers, unknown profiles, unsupported group headers and malformed/trailing data fail explicitly. No guessed profiles, dropped paid models or remote network call is necessary for the codec.
- Older snapshots remain readable. Rebuild the active snapshot to load the new pinned package mapping field; saved draft revision compatibility is unchanged in principle, but the generated snapshot hash changes. Keep old snapshots/native JSON as needed.

## Evidence and boundaries

The existing [Caledonia regression](tests/test_caledonia_army_roundtrip.py) and [Steel Phalanx audit](STEEL_PHALANX_ARMY_AUDIT.md) provide captured official codes for ordinary rosters and the group-zero Scylla/Charybdis paid pair. The latter explicitly records the user's three passing official I.T.S. checks on December 11. P4 tests replay all four captured codes through the production codec, including the standalone Scylla FTO exception. Prior official evidence applies to those particular rosters only.

The pinned importer now retains exact enabled unit-level package records for previously reviewed compound purchases (Mirage-5, Polaris, Jazz/Billie, Zoe/Pi-Well, Zondnautica, Scarface/Cordelia, Scylla/Charybdis); group zero refers to the unit option, not an invented individual profile. Mounted/dismounted Zondnautica remains one purchase. Other paid groups such as Posthumans and Kuang Shi use their actual profile-group keys. All local purchase limits still apply.

Independent interoperability corroboration: [Infinity-Data ArmyCodeLoader](https://github.com/twonirwana/Infinity-Data/blob/master/data/core/src/main/java/de/twonirwana/infinity/armylist/ArmyCodeLoader.java) documents group headers, slot indexes and legacy/modifier flags. Its [public example corpus](https://github.com/twonirwana/Infinity-Data/blob/master/data/core/src/test/resources/armyCodes.csv) contains group-zero records for Mirage-5, Polaris, Jazz, Zoe, Zondnautica and Scarface, and separately priced ordinary records for Posthumans, Kuang Shi, PuppetBots, Pilot-X/RacerBots and Servants. This is independent format evidence, not official acceptance of our pinned rosters or proof of controller association metadata. No third-party library is used at runtime.

## Representative I.T.S. acceptance

After rebuilding the snapshot:

~~~powershell
.\.venv\Scripts\python.exe -m backend.import_data --download
.\.venv\Scripts\python.exe -m pytest -ra
.\.venv\Scripts\python.exe -m backend.army_audit
npm.cmd --prefix frontend run test
npm.cmd --prefix frontend run build
~~~

The durable audit command constructs a deterministic ordinary-purchase representative with a Lieutenant for every registered army, using local legality previews, aiming for thirteen purchases across two groups within 300 points. These are interoperability samples, not recommended tactical lists or guaranteed exactly 300 points. Each code is checked by encode/decode/re-encode and listed in `.snapshot/army-its-audit.md` with an official link; `.snapshot/army-its-audit.json` retains the exact profiles, groups, totals, code and snapshot. Any local failure is recorded and exits nonzero. Separate regressions cover reviewed compound records.

For each candidate:

1. Open its official link. Compare name, faction, loadouts, multiplicities, Combat Groups, points/SWC and slots with the report.
2. Run official **I.T.S. Check** and record its outcome, date, version, warnings and any discrepancy. Do not infer an I.T.S. pass from successful opening.
3. Generate a fresh official Army code. Save the exact returned code in an evidence JSON array, then rerun `python -m backend.army_audit --evidence path/to/evidence.json`.
4. Preserve a failed or drifted roster as a discrepancy rather than rewriting a pinned profile to fit it.

Evidence object example (replace placeholders with actual observed values):

~~~json
[
  {
    "army_id": 103,
    "candidate_code": "exact code from the generated audit JSON",
    "snapshot": "exact snapshot revision from the generated audit JSON",
    "result": "passed",
    "checked_on": "YYYY-MM-DD",
    "army_version": "observed version",
    "notes": "observed official result and totals",
    "returned_code": "fresh code generated by official Army"
  }
]
~~~

The command validates the returned roster against the exact candidate, then marks the outcome **user-reported-passed** or **user-reported-failed**. An invalid or differing returned code is preserved as **user-reported-discrepancy**, not a pass. A failed result can omit a returned code. The evidence remains tied to the exact candidate and snapshot; it is never automatically inferred. Historical Caledonia/Steel Phalanx evidence is separate from the 45 new representative candidates.

## InfinityDB reference audit

The external browser audit has been removed. Instead, the Python
[InfinityDB reference audit](backend/infinitydb_audit.py) uses the public
read-only JSON API of [InfinityDB](https://infinitydb.tsudao.com/), a community
reference maintained in [frankysan/InfinityDB](https://github.com/frankysan/InfinityDB).
It is not an official Corvus Belli list validator.

Run from InfinityListBuilder (Windows CMD), after rebuilding the pinned snapshot:

~~~cmd
.venv\Scripts\python.exe -m backend.infinitydb_audit
~~~

For a single-army smoke test, use:

~~~cmd
.venv\Scripts\python.exe -m backend.infinitydb_audit --army 103
~~~

The runner regenerates deterministic representative candidates, uses the
reference's /api/version, /api/armies and /api/units/{id} endpoints, and compares
enabled purchase records by Army, group, base profile and loadout IDs,
requiring membership of the requested raw source Unit ID in the returned
logical identity. Single-source records are labeled exact-source-unit;
merged records are labeled logical-unit and do not establish raw provenance. It compares per-purchase points and signed SWC and recomputes
the roster's points, spent SWC and bonus SWC using the selected multiplicities.
No list codes or private collection information are transmitted. Requests are
sequential, rate-limited and cached within the run. The reference version and
snapshot revision are recorded at the beginning and end; a changing identity
invalidates the run's aggregate result.

A matched result establishes the limited loadout/cost comparison, not full
roster legality, AVA, Lieutenant, slots, Fireteam, special-purchase or ITS rules
validation. Those rules remain the local engine's responsibility, and official
acceptance remains separate. Merged logical units require unique Army/group/base/option
coordinates, or a unique occurrence selected by the pinned Unit slug against
InfinityDB's source-native official Army links. This distinguishes standard
Druze (379) from optional mercenary Druze (10379) without using costs to choose
an occurrence. The report retains the selection method and availability flags
for route-resolved matches; it does not claim independent AVA validation or
exact raw loadout provenance. Missing source membership, absent or duplicate
matching routes in collisions, network errors and unrecognized values remain
unresolved rather than guessed. The
JSON and Markdown reports distinguish exact versus logical identity and
summarize unresolved reasons; the console also prints reasons per army. Differences may be snapshot drift; do not
overwrite pinned source profiles to make the reference agree.

Reports are written under .snapshot/infinitydb/ as infinitydb-audit.json and
infinitydb-audit.md (override with --output). The command exits nonzero for
any unresolved or differing roster, missing reference metadata or revision drift.
The existing backend army_audit command and its official evidence format are
unchanged. Historical official evidence is preserved; the application's own
frontend end-to-end tests are unaffected.

The API contract was inspected in the upstream source. Live API execution and
the local 45-army comparison still require verification; no live results are
claimed.

## Acceptance status

Production codec, API, browser controls, captured-code and package regressions, and representative audit generation are implemented. The new backend and frontend suites require local execution. No new live official I.T.S. checks were performed by the connector; all new representative results remain pending until observed and recorded. The app still distinguishes provisional roster coverage, local rule validation, physical collection feasibility and official tournament acceptance.

Static P4 source check: all 34 enabled expansion unit-level package options across 12 pinned armies have a unique eligible paid source base/option for every required component, with dismounted Zondnautica excluded from paid records. The Steel Phalanx and White Company importer already validates their four enabled package options separately. This is a pinned-source consistency check, not execution of the Python importer or official Army.
