# InfinityListBuilder implementation status

## Milestone 0

- Python 3.11+, FastAPI, Pydantic, and pytest implement the local backend. The domain and importer run independently of HTTP. SQLite persistence and the React/TypeScript interface are planned for the playable slice.
- The normalized data covers 36 Military Orders and 40 Kestrel standard roster units. Profile IDs encode army, unit, profile group, underlying statline, and exact option. Base and option skills, weapons, and equipment retain distinct fields.
- The importer supports the committed faction catalogs, split catalog discovery, legacy locations, and historical records. It retains exact variants, grades with scope, member tags, and source prose where available. Prose or ranked rows that lack a sufficiently explicit composition remain evidence with a diagnostic.
- Draft validation calculates points, signed SWC allowance changes, group capacities, list slots, AVA, and mutually exclusive units. The standard format requires one Lieutenant and one completed Command arrangement. A Command placeholder can reference a Lieutenant already purchased in an offensive block.
- Fireteam validation checks the declared family and type, eligible profiles and FTO restrictions, native anchors, unit maxima, group, exclusivity, and shared or named allowance buckets. Family Counts-as tags determine the bonus level. An edit replaces the current allocation in a single transaction.
- Orders expose printed training, the estimated flexible pool, restricted resources and deployment-dependent providers. Scenarios can remove a provider or disrupt a team. The code handles FT Master, Inspiring Leadership, Strategos and NCO, along with Tactical Awareness leader restrictions and personal Lieutenant Order effects.
- Capability counts are based on distinct trooper instances. Fireteam membership, conditional network projection, and capability deltas are available for later comparison and recommendation work.
- The API uses revision checks and a process-local lock. Invalid edits do not change the draft. Undo restores prior draft content while the revision advances.

## Data and rules decisions

- Use the September MO and Kestrel roster pins and the explicitly documented November Kestrel Army export. The canonical local Fireteam tables govern formation restrictions. Archived Army metadata supplies display names when IDs resolve. Unmapped labels retain their IDs.
- Kestrel remains partial. Profile-level November corrections that need more source mapping carry an unresolved flag and original provenance. The November export supplies directly available roster facts, including the Redeye costs. MO retains the documented Konstantinos/Crusade dispute as an unverified composition rather than automatically accepting it.
- Positive SWC allowances reduce neither the actual SWC spent nor the profile cost. Comparison quotes expressed as net SWC are checked against expenditure less allowance.
- Included Peripherals and alternate forms use their controller's purchased cost and slot. Separate Palbot purchases cost points and consume their own AVA while sharing a controller slot. Fireteam checks assume attached Ancillary models are undeployed at assembly time.
- Order estimates assume selected troopers are present, eligible, and their declared Fireteams intact unless a scenario says otherwise. Printed and converted Orders are available separately. An Order Count preview does not simulate Loss of Lieutenant, Retreat, execution of actions, or placement and Integrity during play.
- Catalog recommendations remain tactical. Rejected and superseded choices are retained as evidence, and tactical diagnostics do not invalidate legal manual construction.

## Remaining work

1. Reconcile the unresolved Kestrel profile fields and remaining ranked or prose catalog configurations. Re-run the import audit after source changes.
2. Expand special rules and attachment coverage as additional formats or armies enter scope. The implemented format excludes Reinforcements, Spec-Ops, Team-Ops, mission overrides, and other optional modes.
3. Build the Military Orders workspace, SQLite storage, versioned export, and richer candidate ordering in Milestone 1. Add explicit block ownership, individual transfers and team repair choices, and role-preserving budget substitutions on top of the existing edit pipeline. Then expose Kestrel with its data status.
4. Compare representative complete lists with official Army before claiming full compatibility. Build deeper tactics, collection and proxy support in the later milestones specified in the design.

## Validation

- 21 automated tests passed in Python 3.11. They cover source round-tripping, the MO Joan and Crosier configurations, Kestrel Griffin/Firefly and Magistrate/Jackal cases, limits, restricted Orders, attachment accounting, and transactional API behavior.
- A fresh download and an offline import generated identical snapshot bytes. The import report identified 52 ranked rows needing additional mapping, 24 Kestrel profile records with unsettled corrections, two item-label diagnostics, the Kestrel coverage flag, and the MO Konstantinos dispute.
- A loopback Uvicorn smoke test exercised the OpenAPI schema, roster statuses, new draft, preview, apply, and complete analysis over HTTP.
