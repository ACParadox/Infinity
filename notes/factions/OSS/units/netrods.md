# Netrods — Operations Subsection (OSS), Infinity N5.3

**OSS assessment (8 December 2026):** 6/0 AVA 2: order economy rather than combat. Deploy carefully; cheap bodies make it easier to fund Asura, TAG or an expensive team, but do not replace actual specialists and ARO pieces. Dikpala is more expensive and provides flexible link roles; Lamedh is only one point more with active repeater/flash.

**Sources:** [OSS roster](../../../../sectorials/aleph/operations-subsection.md) · [OSS Fireteams](../oss-fireteams.md) · [OSS listbuilding](../oss-listbuilding.md) · [OSS references](../oss-references.md) · [November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/operations/7.26329.480.json) · [Original vALEPH analysis](../../VAleph/units/netrods.md). The local roster is partial; option sets, costs, AVA and chart were checked against the November 25 snapshot. Tactical recommendations are judgments, not usage statistics.

## OSS profiles and availability

- **Stats:** immobile deployment profile; AVA 2, LI/STR.
- **Rules:** must deploy by Combat Jump during the Deployment Phase; Warhorse, Combat Jump (PH=12), Religious Troop.
- **Option 1:** **6 / 0** — no weapons; Regular order.

## OSS Fireteam options and tactical use

No Fireteam access. Keep out of the main link plan and do not count them toward a shared identity. They generate orders for the linked attack while occupying list slots; use the second only if the list still has enough usable bodies and objective reach.

OSS allows one Core, one Haris and multiple Duos. Fireteam size is not automatically level: matching unit/chart identity determines bonuses. Check required-source, FTO and state restrictions in the [canonical chart](../../../../sectorials/aleph/operations-subsection.md#fireteams). Proposed examples are not event exports.

## Original vALEPH analysis — comparative archive

The following source is copied for detailed mechanics, evidence and prior judgments. Its vanilla profile availability, AVA, ratings, list packages, Fireteam and Smoke assumptions are **not OSS recommendations**; the OSS sections above take precedence. Historical reports remain historical, not proof of current legality.

## Netrods — Vanilla ALEPH (Infinity N5.3)

**Verdict: A+ overall; S+ for Order efficiency. Two by default, three for points-constrained elite/TAG lists.** Netrods are near-auto-includes, but the third competes with useful cheap bodies under the 15-trooper cap.

**Tags:** Value, Budget.

**Sources:** [Pinned Vanilla ALEPH roster](../../../../sectorials/aleph/aleph.md#netrods) · [Vanilla listbuilding](../../VAleph/vanilla-aleph-listbuilding.md) · [Steel Phalanx Netrod analysis](../../SteelPhalanx/units/netrods.md) · [Cheerleader ranking](../../../list-building/cheerleaders-ranking.md) · [Pilot-X analysis](../../VAleph/units/pilot-x.md). Reviewed 4 December 2026. Local ratings are tactical judgments, not changes to the global ranking.

### Profile

**ID 595 · AVA 3 · Regular LI · 6 points / 0 SWC.**

| Attribute | Value |
|---|---|
| MOV / CC / BS / PH / WIP | — |
| ARM / BTS | 0 / 3 |
| STR | 1 |
| Silhouette | S2 |
| Skills | Warhorse, Religious Troop, Combat Jump (PH=12) |
| Weapons / Equipment | None |

Must deploy using Combat Jump during the Deployment Phase. No movement, meaningful defensive ARO, offensive weapons, specialist function, Repeater, Remote Presence or Fireteam access. Not inherently Hackable.

**Verification caveat:** The pinned Vanilla roster confirms the mandatory Combat Jump and other listed stats, but does not explicitly record PH=12. That modifier is supported by the pinned same-ID Steel Phalanx analysis; it has not been independently reverified against a new Vanilla Army screenshot. The calculations below assume PH12.

### Combat Jump — placement risk rather than Order loss

Under the current [Combat Jump rules](../../../../rules/5b_Special%20Skills/Combat_Jump.md), a failed jump places the Netrod in its own Deployment Zone touching the table edge, rather than destroying it or scattering it randomly.

| Unmodified PH12 roll | Probability | Outcome |
|---|---:|---|
| Success | 60% | Deploy at the selected legal landing location |
| Failure | 40% | Deploy in own DZ touching the table edge |

Both outcomes allow the Netrod to contribute a Regular Order if deployed and not in a Null State at Order Count. Do not confuse a failed jump with losing an Order.

Use protected legal horizontal surfaces; do not land inside buildings or enclosed scenery. Identify legal, concealed table-edge fallback positions. The S2 footprint is easier to hide than the S3/S4 REM alternatives.

### Warhorse — command-resilient Orders

[Warhorse](../../../../rules/5b_Special%20Skills/Warhorse.md) protects the actual purpose of the Netrod:

- Remains Regular during Loss of Lieutenant.
- Cannot enter Isolated State.
- Remains Regular and does not enter Retreat! State (subject to scenario end conditions).
- Immunity to enemy BS Attack (-X) skill modifiers has little practical value for an unarmed model.

Three surviving Netrods provide three pooled Regular Orders during Loss of Lieutenant, in their respective Combat Groups. This is particularly useful when running an aggressive Marut, Asura or Maximus Lieutenant. It does not replace Chain of Command or protect the Orders of other troops.

Religious Troop offers limited practical utility on a stationary, unarmed model.

### Comparison with cheap Order generators

| Unit | Pts / SWC | Additional utility |
|---|---|---|
| Netrod | 6 / 0 | Warhorse, compact S2, not inherently Hackable |
| Lamedh | 7 / 0 | Flash Pulse, Repeater, Mimetism (-3), mobility, Remote Presence |
| Probot Baggage | 8 / 0 | Baggage, Repeater, Deactivator, Remote Presence; S4 |
| RacerBot Mk-III | 8 / 0 | Fast mobile Repeater deployment, PARA Mine Dispenser, Light Riotstopper; requires Pilot-X |
| K2 Auxiliar E/Marat FTO | 11 / 0 | E/Marat, Flash Pulse, NWI, mobility; no Vanilla Fireteam access |

The Lamedh is arguably better general-purpose value for only one additional point. The Probot is especially useful for reloading Disposable equipment such as Pitchers and Mine Dispensers. The K2 is a credible DZ defender/trader rather than a passive Order source.

Take both Lamedh before the third Netrod in most lists. Netrods remain distinct because of their compact size, lack of inherent Hackable status and Warhorse.

RacerBots are excellent but are dependent purchases: Pilot-X plus two RacerBots costs 39/0.5 and supplies three Regular Orders in one Combat Group. They can displace passive Netrods when the army is slot-constrained, not necessarily when points are constrained.

### Recommended Order infrastructure

| Package | Points / SWC | Regular Orders | Trooper slots |
|---|---:|---:|---:|
| Two Netrods + two Lamedh | 26 / 0 | 4 | 4 |
| Third Netrod | +6 / 0 | +1 | +1 |
| One Baggage Probot | +8 / 0 | +1 | +1 |
| One K2 E/Marat | +11 / 0 | +1 | +1 |
| **Full illustrative foundation** | **51 / 0** | **7** | **7** |

The full foundation leaves 249 points and eight trooper slots in a 300-point army. It is an illustrative budget package, not a mandatory list tax. Posthuman G:Jumper also provides multiple useful bodies in one trooper slot, complementing this Order infrastructure.

Prioritize two Netrods and two Lamedh as a starting point; add the third Netrod, Probot and/or K2 based on points, mission, deployment space and support requirements. With Pilot-X and two RacerBots, reconsider the third Netrod before cutting active mission pieces or necessary defenders.

### Deployment and preservation

- Hide Netrods in Total Cover and separate them to reduce the chance of losing several to a single attack sequence.
- Avoid clustering them with the Lieutenant or other critical support.
- Screen approaches with K2 Auxiliar, mines, RacerBots, Lamedh or other defenders; do not expose Netrods as intentional ARO pieces.
- Allocate their Regular Orders to the Combat Groups that need them; pooled Orders cannot be spent across groups.
- An Engineer can repair an Unconscious Netrod's STR under ordinary requirements, but it has no Remote Presence rerolls. Repair is rarely worth the expenditure unless the Engineer is nearby and later turns remain. Restoring a Netrod after Order Count does not retroactively add an Order to that turn's pool.

### Ratings and quantity

| Category | Rating |
|---|---|
| Order efficiency | S+ |
| Order reliability | S+ |
| Survivability | C |
| Deployment flexibility | B |
| DZ defense | F |
| Offensive capability | F |
| Active mission utility | F |
| Faction synergy | S+ |
| Overall listbuilding value | **A+** |

| Quantity | Recommendation |
|---:|---|
| 0 | Rarely justified; specialized slot-constrained lists |
| 1 | When reclaiming slots for active troops |
| 2 | Default |
| 3 | Excellent for expensive elite or TAG lists |

The existing global cheerleader ranking places the Netrod/Ímetron functional family at #17; the A+ here reflects local Vanilla ALEPH synergy.

**Bottom line:** Three Regular Orders for 18 points is exceptional. Netrods enable ALEPH's expensive independent attackers and remain useful even during Loss of Lieutenant. The principal opportunity cost is the trooper slot, not the six points. Start with two and take the third when points are more restrictive than slots.
