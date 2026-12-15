# Collection awareness and miniature assignment

## Source hierarchy

The primary inventory files identify physical miniatures. Explicit shared-pool definitions control capacity when a roster table repeats the same bodies. The purchase ledger confirms receipts and reconciles them to the primary inventory rows. The collection roll-up is a cross-check. Pinned Army profiles provide target identity, silhouette and secondary-body requirements. Scope-specific proxy records and the miniature proxy guidelines govern physical compatibility and approval. [Inventory roll-up](../inventory/other-units.md) · [Receipt ledger](../inventory/purchases-2026-11-30.md) · [Proxy reference](../notes/sectorial-proxy-reference.md) · [Proxy guidelines](../notes/miniature-proxy-guidelines.md)

[Inventory v1](data/inventory.json) represents the shared collection once. Rows with known sculpts identify the sculpt or visible equipment. Where individual sculpts were unspecified, a row holds a quantity and the solver generates stable physical IDs such as `dronbots:1` through `dronbots:4`. Secondary links name other recorded pools and convey no ownership by themselves. The loaded revision hashes the inventory and proxy data together. Keep stable pool IDs when adding notes or adjusting quantities. Record changed physical identity explicitly so saved locks can be reviewed. [Inventory schema](schemas/inventory.schema.json) · [Proxy catalog schema](schemas/proxy-catalog.schema.json)

## Reconciliation

| Primary source | Distinct assignable bodies | Treatment |
| --- | ---: | --- |
| Kestrel | 48 | Includes shared chassis, the Crabbot and three regular Fusiliers. |
| Military Orders | 31 | Additional bodies, including the Auxbot. |
| Steel Phalanx | 39 | Includes two received K2 Auxiliars and one separately counted Devabot Charybdis. |
| Shindenbutai | 21 | Includes both Yojimbo forms and two Yáoxiè chassis. |
| TAK | 41 | Uses the detailed accounting of 34 dedicated bodies, two REM chassis, one Marauder and four S5 dogs. |
| Caledonia | 20 | Includes received William Wallace. Earlier borrowed bodies remain in their primary pools. |
| Miscellaneous | 8 | The third Netrod is distinct. A possible additional Maximus TAG remains unconfirmed. |
| PanOceania receipts | 17 | Received, already included through the primary PanO rows. |
| OSS receipts | 19 | Received, including the second Naga. |
| White Company receipts | 10 | Received, including the two identified Hǎidào sculpts. |
| **Assignable total** | **254** | Includes all 49 received November 30 bodies once. |

The roll-up reports 253. Its TAK contribution is 39 while the current detailed TAK inventory establishes 41. The miscellaneous file and the Kestrel file both report a Maximus TAG, with no evidence that they describe two separate physical models. One TAG is available and an additional identity is recorded with unknown quantity. The detailed count therefore adds two TAK bodies and withholds one unresolved Maximus body from the historical roll-up, giving 254. Confirming a separate Maximus would allow another physical identity to be recorded. [TAK source](../inventory/tak.md) · [Reported collection totals and miscellaneous models](../inventory/other-units.md) · [Kestrel source](../inventory/kestrel.md)

Military Orders and Kestrel account for **79 distinct historical bodies**, including **15 shared**. The shared assets are four Dronbots across Fugazi, Pathfinder, Sierra and Clipper, two Armbots across Bulleteer and Peacemaker, two Mulebots, two Palbots, one Tikbalang, one Crux Father-Knight, one Warcor, one Tech-Bee and one Crabbot. Military Orders' standard-roster Peacemaker cell says four. The explicit shared Armbot pool specifies two. One Joan fits both v1 and v2. Kestrel has three dedicated Fennecs and three separate regular Fusiliers. Fennec AVA is still an official roster constraint. [Military Orders shared inventory](../inventory/military-orders.md) · [Kestrel shared infantry and REM pools](../inventory/kestrel.md)

## Approvals and diagnostics

- **Unrestricted** preserves legal selection and reports collection gaps. **Owned only** uses same-unit models and documented shared-chassis representations. **Owned or approved proxy** also allows explicitly approved scoped mappings. Both restricted modes require a conflict-free resulting checklist before a roster edit can be applied. Switching mode preserves all purchases and reports current incompatibilities.
- The three regular Fusilier sculpts have explicit Kestrel Fennec permission. Nisse for Black A.I.R., Trisha or Crosier for Emily and Quinn, Infirmarer for Agent Maximus, and Naga for Dart remain documented candidates where recorded. The Military Orders Curator and Konstantinos candidates, and Hetkari or Griffin for Hawkins, retain their scoped preferences. Rejected and superseded entries remain inspectable in the source catalog and are excluded from assignment.
- Suggested donors are surfaced from scoped evidence and from confirmed same-class, same-archetype infantry or REM bodies with a verified physical fit. Suggestions require explicit local approval. Silhouette, base and height are mandatory. A documented infantry armor exception can preserve basic shape, and a donor also selectable in the sectorial receives a clarity caveat and lower preference. Known visible equipment appears in the rationale. Local approval cannot bypass mandatory physical compatibility. Tier C additionally requires a separate conditional-use setting.
- Local approvals and locks live in the saved list's SQLite history and native JSON. They never rewrite inventory or proxy records. The same body can be used in multiple saved variants. A changed inventory revision prompts revalidation, and an incompatible or removed locked ID stays visible until repaired or reset. The server revalidates physical assignment and official rules on apply. The client sends the inventory revision of the reviewed result with the existing list revision.

## Assignment and checklist

The solver first reserves valid locks and reports duplicate or stale locks. It builds a bipartite graph from the remaining exact-profile requirements to eligible physical IDs and finds a maximum-cardinality, minimum-cost matching with residual shortest augmenting paths. After maximum coverage, score priority is exact identity, then Tier A, Tier B and approved Tier C. Within the same tier, it favors donors with clearer identity, retains valid prior choices where possible, and breaks residual ties by stable ID. More than one catalog block can reference a trooper without generating extra bodies.

Exact pinned attachments are assigned as separate bodies. This includes purchased Servants, relevant Auxbots and Crabbots, K-9, Minimus and every specified Drumbot. Alternate forms appear as separate packing entries and add no purchased slot or Order. The implementation reserves separate physical models for the complete packing checklist, including alternate forms. Foot and motorized Montesa sculpts have separate identities based on the pinned profiles. Unknown Drumbot, Minimus and Operator Maximus ownership is shown as unresolved. Dart's Sharvara is explicitly unowned. Marker substitution and unknown or uncounted sculpts are excluded. Checklist export groups bodies by Combat Group and owning block with quantity, exact profile, miniature and caveats. Exported text has printable checkboxes.

## Runtime and known limits

The engine caches eligible model edges by exact profile and assignment results by physical requirements, preferences and existing locks inside an instance scoped to one roster snapshot and inventory revision. Renaming a list or shifting a purchased trooper between Combat Groups can reuse the same matching. Candidate discovery computes ownership only after the official edit preview succeeds. Collection status, contextual fit and catalog grade remain independently visible.

On the local fixtures from the 529-configuration snapshot before the compact-Core catalog update, median assignment after clearing the result cache took 0.63 ms for Military Orders and 0.36 ms for Kestrel. Cached assessments took 0.18 and 0.16 ms. The entire Group 2 contextual candidate API request took 443 and 247 ms on the complete lists and 470 and 261 ms on empty drafts. Those times include official validation and tactical scoring. The empty drafts returned 227 and 150 configurations respectively.

The representative 298-point Military Orders army packs 15 exact bodies, including one Crabbot. The representative 295-point Kestrel army packs 12 of 13 physical bodies. Its Tikbalang and Squalo both require the single Crabbot, leaving one ancillary unresolved while the army remains officially ready. Changing its Pathfinder loadout saved three points and retained the assigned Dronbot. A second Crabbot is only a physical gap for lists that need both representations.

Unmeasured silhouettes, unnamed quantities and unknown auxiliary sculpts remain unresolved. Proxy tiers describe the recorded collection policy and visual fit. Tournament acceptance and official Army code compatibility remain outside this milestone. Packing check marks are available in the text export.


## Steel Phalanx collection integration

The standard roster pin `7.26246.159` (Army 702) supplies exact profile identities and target silhouettes. The primary [Steel Phalanx inventory](../inventory/steel-phalanx.md), [proxy reference](../notes/sectorial-proxy-reference.md) and [user-selected proxy plan](../notes/factions/_buy-lists/black-friday-buy-list.md) supply physical quantities and approval evidence. The inventory's historical 35-type summary predates the removal of Sāchā from the standard roster; the current pin has 34 unit records including Yudbots. The physical totals do not change.

| Physical requirement | Existing pool | Treatment |
| --- | --- | --- |
| Daleth, Lamedh, Samekh, Zayin | Two ALEPH Rebot chassis | Exact interchangeable bodies, shared across all four types |
| Additional Rebots | Four PanO Dronbots | Preferred, local approval required |
| Netrod | Two Steel Phalanx bodies plus the separate third Netrod | Exact shared identity; Steel Phalanx AVA 2 remains an official cap |
| Baggage Probot | PanO Baggage Mulebot (shared two-body pool) | User-approved on 2026-12-11; zero dedicated Probots |
| Other Probot loadouts | PanO Mulebots | Preferred, separate local approval required |
| Hippolyta | Received Valkyrie | User-selected approved proxy |
| Additional Agêma | Existing Naga | User-selected approved S2 lighter-role proxy; additional received Naga remains a preferred alternative requiring local approval |
| Arjuna | Spare Deva or suitable Steel Phalanx infantry | Exact donor pending; Deva candidates suggested, no automatic approval |
| KiranBot 1 / 2 | Six received S2 Dakini sculpts | Approved donor pool per selected plan; separate from the controller |
| Karkata | One shared PanO Crabbot | Preferred S1 ancillary proxy, local approval required |
| Scylla | One Scylla | Exact group-1 profile IDs only |
| Charybdis / Charybdis FTO | One Devabot Charybdis | Exact group-2 synchronized and group-3 paid FTO profile IDs; never two physical models |
| Warcor | One existing shared Warcor | Exact same-unit representation |
| K2 Auxiliars | Two received dedicated bodies | Exact S2 bot-shaped representation; no generic bot proxy needed |

The pin identifies Netrods as S2 LI, K2 Auxiliars as S2 HI, Ajax as S5, and the Andromeda and Penthesilea representations as S4. The collection data uses the pinned same-unit silhouette/base/height convention, not individually measured miniatures. The Netrod, K2 and combined Andromeda archetypes are explicitly recognized by matching to prevent inappropriate generic infantry substitution; Penthesilea retains the motorcycle archetype. Andromeda's hound is not added as a separately owned body. Unit-level ownership for Scylla would accidentally include Charybdis FTO, so the two pools are intentionally mapped by exact group-specific profile IDs; future ALEPH factions will need their own exact profile-key mappings for these two pools. Changed physical identity fingerprints can require revalidation of existing saved locks.

The default five-body Cheerleaders purchase is 34/0. Following the explicit Baggage Mulebot approval on 2026-12-11, unrestricted and approved-proxy modes can represent all five bodies (four exact and one approved proxy). Owned-only still has one unresolved Probot; remove or replace it explicitly or change mode. Restricted-mode roster edits are rejected while any required body remains unresolved. The approval applies only to profile `702/596/1/1/1`; EVO and TR profiles retain separate preferred mappings. No purchase is silently removed and no ownership is added.

Static pin/data validation on December 11, 2026 covered all 108 paid profile records and all 19 new scoped proxy mappings. Ninety-two paid profile records across 31 unit identities have at least one exact model candidate; this does not mean every loadout can be fielded simultaneously. Physical ownership remains 254 assignable bodies, 39 Steel Phalanx-specific and 49 received. The user subsequently reported that all Subtask 2 tests passed locally. The Baggage-specific approval adds two separate preferred records (21 scoped records total: 11 approved, eight preferred, two suggested). The user subsequently confirmed the updated regression suite and frontend build succeeded. Populated new drafts now persist their initial compatible miniature assignments at revision zero, including the approved Baggage proxy in proxy-enabled modes. In owned-only mode the four compatible assignments are saved and the Probot remains visibly unresolved. Reopening, duplication, native import and history navigation do not reinitialize the package. The new lifecycle regressions await local execution; browser verification is pending. The collection policy does not certify tournament acceptance.

## White Company (909) collection integration

Use the existing [White Company inventory](../inventory/white-company.md) and [selected proxy plan](../notes/factions/_buy-lists/white-company-proxy-plan.md). No new models or duplicated shared pool quantities. The 22/0 default uses two of four PanO Dronbots and one of two Mulebots, all exact choices; the third Fugazi is optional. Shared PanO Auxbot is explicitly keyed to WhiteCo Peacemaker attachment variants. ALEPH Rebots and Yáoxiè are shared overflow, not extra dedicated WhiteCo purchases. Selected infantry/character proxies are army-scoped; planned conversions and tentative TAG/Operator/ancillary representations retain conditional or local-approval requirements.

Scarface needs separate TAG, TurtleMek and Cordelia representations; Carmen needs bike and S5 dog. Yáozăo can use the approved S1 Palbot donor pool. Matching and exact identity metadata were checked statically against the pinned November profiles. Existing Valkyrie remains approved for Hippolyta in Steel Phalanx with documented infantry armor difference. The global physical inventory remains 254 assignable bodies. Runtime CollectionEngine regressions remain pending local execution.


## P3 — Expansion collection support (2026-12-14)

The 45-army selector shares the same 254 confirmed physical bodies and 203 inventory records. P3 reconciles the named JSA sculpts and the two Yáoxiè chassis, legacy ALEPH purchases with current identities, the separate Mk.4/Mk.5 Proxy groups, Cutter, Helots, Agnes Ferreira, Marauder and Caskuda. The Crabbot, Auxbot, Scylla/Charybdis and other exact ancillary records receive additional pinned profile keys. Unconfirmed ancillary quantities and missing models remain unconfirmed or missing; the six legacy Dakini sculpts are not relabeled as current named Tacbots. No conversion is recorded as completed.

The scoped proxy catalog grows from 136 to 252 records. Existing approvals remain scoped. The explicit vanilla Ariadna user choices for Van Zant, Bruant, Chasseur and Unknown Ranger are recorded; same-roster and significant armour exceptions are Tier C and require conditional use. The documented vanilla ALEPH Hippolyta donor is approved. Other historical preferred and suggested candidates for ALEPH, PanO, Ariadna and Shindenbutai require local approval. A narrow user-selected S2 heavy-infantry exception is limited to approved Tier C mappings, not a general class bypass. Legacy Dakini conversions remain suggestions. A proposed mapping is not a purchase, exact identity or automatic permission.

Generic suggestions for new armies prefer compatible same-faction physical collections and avoid same-roster identity confusion. Other-faction stand-ins remain conditional. Alien infantry without explicit evidence is not automatically recommended. Generic suggestions still require local approval and cannot bypass dimensions or archetype requirements. The collection sort prioritizes legal, packable candidates by unresolved bodies, conflicts, conditional proxies and proxy count; tactical status/rating remains separate. The packing checklist counts explicit ancillary instances once and expands nested attachments, such as the dismounted Zondnautica's Zondmate.

### Initial Cheerleaders

| Army | Editable starting package | Pts / SWC | Slots |
| --- | --- | ---: | ---: |
| Vanilla PanOceania (101) | Two Fugazi | 14 / 0 | 2 |
| Acontecimento (102) | Two Fugazi + Baggage Mulebot | 22 / 0 | 3 |
| Varuna (105) | Fugazi + Baggage Mulebot | 15 / 0 | 2 |
| Svalarheima (106) | Two Fugazi + Baggage Mulebot | 22 / 0 | 3 |
| Vanilla ALEPH (701) | Two Netrods + two Lamedh | 26 / 0 | 4 |
| OSS (703) | Two Netrods + two Lamedh | 26 / 0 | 4 |

These are P3 implementation choices based on existing order foundations, exact available bodies and the user's request to configure appropriate defaults. They are not blanket tactical approvals. The four owned-core variants preserve their source configuration provenance and omit nonessential or proxy-dependent members. Vanilla PanO's committed guide explicitly defaults to two Fugazi with Baggage optional; Varuna's existing shell has one Fugazi. Netrods retain deployment-dependent order availability. The full ALEPH/OSS Probot shell remains available, but the Steel Phalanx Baggage-only proxy approval is not extended automatically. All other expansion armies start empty; Caledonia remains empty and the existing Steel Phalanx and White Company defaults are unchanged. Existing saved drafts are not repopulated.

### Coverage review

The Collection panel's Faction coverage tab calls the read-only endpoint `GET /collection/coverage/{army_id}`, which reports selectable profile counts partitioned into exact, approved proxy, approval/condition required, suggestion only and no confirmed candidate. Its eligible physical pool count deduplicates shared pools, and is not a claim that every profile can be represented simultaneously. Full list assignment remains authoritative for collisions, attachments, and recommendations. The endpoint works for every registered army without duplicating the collection. For example, query army IDs 101, 301, 701, 703 or 1102 to review the main expansion interests.

Run the importer, backend suite and frontend tests/build locally. The added regressions cover exact identities, scoped Proxy models, collection coverage, nested/explicit ancillary accounting and the six starting packages. Connector-level edits did not execute the Python test suite. New exact profile mappings or corrected dimensions can change model fingerprints, so saved locks may require explicit revalidation. No newly inferred physical quantities or automatic approvals for unrelated factions.

A connector-level check matched all 116 added proxy records to their exact pinned army target unit/profile and silhouette across nine armies. All 254 owned bodies have either a recorded identity or scoped proxy evidence; the ten bodies without exact identity keys are the four S5 dog proxies and six legacy Dakini sculpts. This static evidence check does not execute whole-list matching, certify each proxy's visual appearance, or replace the runtime suite.


## Faction-specific proxy preferences (2026-12-15)

Generic suggestions now distinguish native visual origin from shared inventory membership. A mercenary shared by several collections does not become native to all of those factions. Existing exact identity, explicit scoped mappings (including rejections), dimensional and archetype checks, approval requirements, conditional-use gating and physical counts remain authoritative.

| Target army | Generic preference |
| --- | --- |
| PanOceania | PanO, Kestrel and Military Orders sculpts; shared mercenaries are not automatically PanO-style. |
| Ariadna | TAK and Caledonia sculpts first; vanilla Ariadna excludes generic non-Ariadna infantry, even shared mercenaries. Explicit scoped exceptions such as Hannibal for Bruant remain available. |
| ALEPH | OSS and Steel Phalanx sculpts first. |
| JSA | Shindenbutai sculpts first, including the shared Yamabushi; Yu Jing REMs retain their own origin. |
| Yu Jing | Identified Hǎidào, Guiláng, Táowù and Yáoxiè sculpts; White Company membership alone is insufficient. |
| White Company | PanO, Yu Jing, ALEPH, JSA and mercenary donors receive a mixed-style preference, without automatic approval. |
| Druze / Ikari / StarCo / Dahshat | Conditional fallback preference for mercenary and PanO / JSA and Yu Jing / mercenary / Yu Jing and mercenary styles respectively. These are conservative heuristics, not selected donor assignments. |
| O-12 | PanO and ALEPH are adjacent-style conditional suggestions only. |
| Haqqislam and Nomads | No native collection affinity established; generic suggestions remain conditional. |
| Combined Army and Tohaa | No generic non-REMOTE stand-ins; require scoped evidence. Known distinctive Helot and Chaksa infantry also require scoped evidence outside those armies. |

Same-roster cross-unit generic suggestions remain Tier C. For expansion armies only, native non-colliding generic candidates may be Tier B; all other generic options retain Tier C. Previously accepted baseline armies retain their generic Tier C gate. Generic suggestions always require local approval, and Tier C additionally requires conditional use. Previously saved generic approvals may need revalidation if their donor is no longer offered; explicit catalog approvals are unchanged.

Within a tier, alternatives prioritize roster clarity, recorded evidence, native/mixed faction affinity, then matching visible equipment. The assignment solver uses the same soft preference only after its existing coverage, tier, clarity and preservation costs. Exact bodies, valid locked assignments, global conflict-free matching and stable physical IDs remain unchanged. No inventory or proxy-catalog entries were added or promoted. The new regression tests cover the faction affinity rules, vanilla Ariadna exceptions, known alien exclusions and evidence ranking. Run the local verification suite to confirm runtime behavior.
