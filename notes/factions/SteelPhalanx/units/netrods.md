# Netrods — Steel Phalanx (Infinity N5.3)

**Verdict: A+ overall; S+ for pooled Order efficiency. Recommended 2 by default.** Netrods are pure Order infrastructure for a sectorial whose elite characters, TAG and Fireteams are expensive and Order-hungry. They offer no meaningful combat or mission contribution themselves.

**Sources:** [Steel Phalanx roster](../../../../sectorials/aleph/steel-phalanx.md#netrods--netrods) · [Pinned Army JSON](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) · [Steel Phalanx listbuilding](../steel-phalanx-listbuilding.md) · [Warcor analysis](warcors.md) · [Cheerleader ranking](../../../list-building/cheerleaders-ranking.md) · [Owned inventory](../../../../inventory/steel-phalanx.md). Profile verified against Army version 7.26246.159, N5.3. Ratings are local tactical judgments, not global rankings.

## Profile

**ID 595; option 1; AVA2; Regular LI; 6 points / 0 SWC.** No Fireteam access.

| Attribute | Value |
|---|---|
| MOV / CC / BS / PH / WIP | — |
| ARM / BTS | 0 / 3 |
| STR | 1 |
| Silhouette | S2 |
| Weapons / Equipment | None |
| Skills | Warhorse, Combat Jump (PH=12), Religious Troop |

Must deploy using Combat Jump during the Deployment Phase. No movement, offensive weapons, specialist function, Repeater or Remote Presence. Not inherently Hackable.

## Mandatory Combat Jump — placement risk, not Order loss

Under the repository's current [Combat Jump rules](../../../../rules/5b_Special%20Skills/Combat_Jump.md), a failed roll places the trooper in its own deployment zone touching the table edge. There is no random scatter or automatic destruction.

| Unmodified PH12 roll | Probability | Result |
|---|---:|---|
| Success | 60% | Remains at the legal selected landing position |
| Failure | 40% | Deploy in own DZ touching the table edge |

Both outcomes can produce a Regular Order on Turn 1, provided the Netrod is deployed and not in a Null State at Order Count. Identify legal, protected table-edge fallback positions before rolling. The mandatory jump is primarily a geometry constraint, not a 40% risk of losing an Order.

Combat Jump cannot deploy inside buildings or enclosed scenery; use legal horizontal surfaces with sufficient room for the base. Favor inaccessible or well-screened positions over exposed forward placement.

## Warhorse — particularly valuable for an Order generator

[Warhorse](../../../../rules/5b_Special%20Skills/Warhorse.md) protects the actual function of this profile:

- **Loss of Lieutenant:** Netrods remain Regular and contribute pooled Orders even when ordinary Regular troops become Irregular.
- **Isolation:** Netrods cannot enter Isolated State.
- **Retreat:** Netrods remain Regular and are not subject to Retreat! State; this does not override scenario end conditions.
- **BS Attack (-X) MOD immunity:** largely immaterial because Netrods cannot shoot.

[Religious Troop](../../../../rules/5b_Special%20Skills/Religious_Troop.md) is also of limited practical importance on an immobile model.

Two surviving Netrods provide two shared Regular Orders during Loss of Lieutenant, subject to the ordinary [Order Pool rules](../../../../rules/1_Basic%20Rules/Orders_and_the_Order_Pool.md). This is valuable in aggressive Lieutenant architectures, including Hector and Agamemnon, though it does not replace Chain of Command.

## Strengths and weaknesses

- **Strengths:** six points per native Regular Order; no SWC; compact S2 footprint; Warhorse; no inherent Hackable characteristic; no need to spend active Orders on the model.
- **Weaknesses:** no weapons, movement, meaningful defensive ARO, specialist function, Repeater or Fireteam access; fragile ARM0/STR1; occupies a full trooper slot; cannot reposition after deployment.

Unlike armed cheerleaders, the Netrod needs other units to screen it from infiltrators, airborne attackers and warbands. Its value is in preserving pooled Orders, not forcing the opponent to clear an intentionally exposed target.

An [Engineer](../../../../rules/5b_Special%20Skills/Engineer.md) can repair its STR while it is Unconscious, subject to normal requirements. It lacks Remote Presence rerolls; repairing one is rarely worthwhile unless the Engineer is already nearby, the position is safe and sufficient turns remain. An Order restored after the Tactical Phase does not enter that turn's pool retroactively.

## Comparison with Steel Phalanx cheap bodies

| Unit | Pts / SWC | Native Regular Orders | Additional utility |
|---|---:|---:|---|
| Netrod | 6 / 0 | 1 | Warhorse; compact S2 |
| Lamedh | 7 / 0 | 1 | Mimetism (-3), Flash Pulse, Repeater, mobility |
| Probot Baggage | 8 / 0 | 1 | Baggage, Repeater, Deactivator; S4 |
| K2 Auxiliar E/Marat FTO | 11 / 0 | 1 | E/Marat, Flash Pulse, NWI, Fireteam access |
| Thorakites SMG | 12 / 0 | 1 | ARM3, SMG, E/Mitter, Pulzar, Fireteam access |
| Thorakites FO | 13 / 0 | 1 | Same weapons plus Flash Pulse and specialist utility |
| Daleth | 15 / 0 | 1 | Sensor, Forward Observer, Repeater, mobility |
| Warcor | 3 / 0 | 0 | Flash Pulse and Irregular Order |

The Lamedh offers vastly more direct utility for only one extra point; prioritize it for overall utility, then the Netrod for pure pooled Order economy. The Netrod's smaller footprint, non-Hackable troop type, Warhorse and absence of a potentially exploitable Repeater are distinct advantages. Usually take both rather than treat them as mutually exclusive alternatives.

## Recommended list construction

The established Steel Phalanx planning baseline assumes both Netrods and both Lamedh, with the cheap Baggage Probot likely when deployment space permits. This is particularly useful in conventional 300-point elite lists.

| Package | Points / SWC | Regular Orders | Trooper slots |
|---|---:|---:|---:|
| Two Netrods | 12 / 0 | 2 | 2 |
| Two Lamedh | 14 / 0 | 2 | 2 |
| **Core cheap infrastructure** | **26 / 0** | **4** | **4** |
| Optional Baggage Probot | +8 / 0 | +1 | +1 |
| **With Probot** | **34 / 0** | **5** | **5** |
| Optional Warcor, after combat packages | +3 / 0 | 0 | +1 |

The four-body core costs only 8.7% of a 300-point army, leaving 274 points for combat and mission pieces. Adding the Probot leaves 266 points and ten slots under the standard 15-trooper cap. The Warcor is a later slot filler, not a substitute for a native Regular Order.

The four-body core is a default, not a compulsory tax. Reduce the Netrod count when slots are more binding than points, the army already has sufficient useful Order generation, or a mission requires additional active specialists and defensive bodies.

## Deployment and Combat Group placement

- Hide both Netrods in Total Cover and separate them to avoid losing both to one template or attack sequence.
- Avoid clustering near the Lieutenant or other critical support.
- Screen approaches with Thorakitai, K2 Auxiliars, Myrmidons or other appropriate defenders.
- Keep legal table-edge fallback positions available for failed jumps.
- Allocate Netrods to the Combat Group containing the most Order-hungry attackers. Regular Orders cannot transfer between groups.

## Ratings and collection

| Role | Rating |
|---|---|
| Order efficiency | S+ |
| Order reliability | S |
| Survivability | C |
| DZ defense | F |
| Offensive capability | F |
| Active mission utility | F |
| Steel Phalanx synergy | S |
| Overall listbuilding value | **A+** |

| Quantity | Recommendation |
|---:|---|
| 0 | Specialized or severely slot-constrained lists |
| 1 | Good minimum when one slot must be reclaimed |
| 2 | Default for conventional 300-point lists |

**Owned: 2 dedicated Netrods; AVA2. No purchase or proxy required.**

**Bottom line:** Start most Steel Phalanx lists with two Lamedh and two Netrods, usually adding the Baggage Probot if the DZ can accommodate it. The Netrod is an exceptionally cheap, compact and command-resilient Order source. Cut it when trooper slots become more valuable than points, not merely because it cannot fight.
