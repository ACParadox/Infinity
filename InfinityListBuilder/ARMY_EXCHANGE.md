# Infinity Army exchange — P4

## Supported workflow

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

## Live Playwright audit runner (optional)

The reusable [official browser runner](frontend/scripts/official-its-audit.mjs) uses the
frontend's existing Playwright installation and the local audit queue. It opens one
candidate at a time in a fresh Chromium context, invokes the official I.T.S. check,
captures the visible result, and attempts to generate a fresh official Army code.
It does not log in, save lists to an account, submit tournament rosters, or use a paid
browser service. No official outcomes are inferred from local validity.

From InfinityListBuilder (Windows CMD):

~~~cmd
npm.cmd --prefix frontend ci
cd frontend
npx.cmd playwright install chromium
cd ..
.venv\Scripts\python.exe -m backend.army_audit
node frontend\scripts\official-its-audit.mjs --self-test
node frontend\scripts\official-its-audit.mjs --army 103 --review
~~~

The first headed smoke run is deliberately interactive when the official site's
controls, result wording, version or totals cannot be recognized. Inspect the
loaded candidate and its official totals; use the browser to complete any missing
action and provide the observed result/version and freshly generated code when
prompted. Do not paste the original candidate code in place of a newly generated
one. If the loaded roster differs, report a discrepancy, not a pass.

For unattended execution, calibrate a local JSON selector configuration against
the current English official Army UI using Chromium DevTools or Playwright
codegen. The runner's default button-label and result-dialog heuristics are
unverified against the current live site; points/SWC/slot selectors are intentionally
not guessed. Supply CSS selectors that each identify one visible element:
`readySelector` (list name), `checkSelector`, `resultSelector` (new result dialog or
message), `dismissSelector`, `generateSelector`, `codeSelector` (fresh code field),
`versionSelector`, `pointsSelector`, `swcSelector` and `slotsSelector`. Any omitted
selector retains its default. `passText` and `failText` are case-insensitive regular
expressions matched against individual result lines; use exact observed wording,
not a broad substring such as "valid". `checkText` and `generateText` override button
label patterns. Totals selectors must return the current list's spent totals,
not the roster cap or individual profile costs. If the UI displays only group
slots, use interactive review rather than a guessed combined total. Keep this
configuration local until its selectors are verified against the actual site.

After a successful smoke run, use the verified config for the full queue:

~~~cmd
node frontend\scripts\official-its-audit.mjs --config .snapshot\official-its-selectors.json --resume
.venv\Scripts\python.exe -m backend.army_audit --evidence .snapshot\official-its\evidence.json
~~~

Use `--headless` for unattended Chromium after calibration, `--review` for human
fallback (headed only), repeated `--army ID` to select subsets, `--output DIR`
for a separate run, and `--timeout MS` to adjust control waits. Without a config,
the runner can attempt the controls and capture evidence, but cannot automatically
confirm totals. The default output directory is `.snapshot/official-its`:

- `results.json`: per-invocation observed, unresolved, resumed or local-failure
  outcomes, with exact candidate identity.
- `evidence.json`: observed pass/fail entries in the existing backend evidence
  format, saved after each army. Resume only reuses matching candidate codes and
  snapshots; choose a new output directory to repeat already observed results.
- Army-ID subdirectories: roster, I.T.S. result and generated-code screenshots and
  visible text, plus error/review captures when applicable.

An unrecognized message, absent version, mismatched totals, ambiguous code,
unexpected navigation, or timeout remains unresolved unless explicitly reviewed.
The browser runner exits nonzero if not all selected armies have an observed pass.
Always run the existing backend evidence reconciliation: a different returned
roster remains a discrepancy even when the official check passed. Browser
evidence is not full Fireteam, special-purchase or rules coverage.

The runner and helper self-test have been added; current official UI selectors,
live Chromium execution and the 45 results still require local verification.

## Acceptance status

Production codec, API, browser controls, captured-code and package regressions, and representative audit generation are implemented. The new backend and frontend suites require local execution. No new live official I.T.S. checks were performed by the connector; all new representative results remain pending until observed and recorded. The app still distinguishes provisional roster coverage, local rule validation, physical collection feasibility and official tournament acceptance.

Static P4 source check: all 34 enabled expansion unit-level package options across 12 pinned armies have a unique eligible paid source base/option for every required component, with dismounted Zondnautica excluded from paid records. The Steel Phalanx and White Company importer already validates their four enabled package options separately. This is a pinned-source consistency check, not execution of the Python importer or official Army.
