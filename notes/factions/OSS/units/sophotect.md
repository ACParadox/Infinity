# Sophotects — Operations Subsection (OSS), Infinity N5.3

**OSS assessment (8 December 2026):** 25/0 SMG is the default independent WIP15 Doctor/Engineer and rapid recovery specialist; 30/0 or 32/0 turret options buy defensive utility only when there is a plan for placement. In REM-heavy OSS, a single flexible repair body can support both the link and an independent TAG, while linked Artalis Engineer is cheaper and has NCO. Mk.1 Engineer is cheaper incrementally but requires a Proxy group.

**Sources:** [OSS roster](../../../../sectorials/aleph/operations-subsection.md) · [OSS Fireteams](../oss-fireteams.md) · [OSS listbuilding](../oss-listbuilding.md) · [OSS references](../oss-references.md) · [November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/operations/7.26329.480.json) · [Original vALEPH analysis](../../VAleph/units/sophotect.md). The local roster is partial; option sets, costs, AVA and chart were checked against the November 25 snapshot. Tactical recommendations are judgments, not usage statistics.

## OSS profiles and availability

- **Stats:** `15-10 13 11 11 15 2 3 1 2`; AVA 2, MI.
- **Rules/equipment:** Courage, Engineer (ReRoll -3), Doctor, NWI, Immunity (Shock), Dodge (+2.5), Jump (+7.5); Deployable Cover, GizmoKit (+1B), MediKit.
- **Option 1:** **25 / 0** — Submachine Gun, Pulzar, Flash Pulse, D-Charges, Pistol, CC Weapon.
- **Option 3:** **32 / 0** — Combi Rifle, Pulzar, D-Charges, Armed Turret (Combi Rifle), Pistol, CC Weapon.
- **Option 4:** **30 / 0** — Submachine Gun, Pulzar, D-Charges, Armed Turret (Mk12), Pistol, CC Weapon.

## OSS Fireteam options and tactical use

No Fireteam access. Keep the Sophotect or a Yudbot near the likely repair corridor without exposing the controller to the same AROs as the REM Core. Claire's linked Doctor cannot repair STR; Johnny can link and repair but costs 36+ points. A single independent dual specialist frees the linked Artalis slot for another role; redundancy is useful if a TAG and a REM Core attack separate routes.

OSS allows one Core, one Haris and multiple Duos. Fireteam size is not automatically level: matching unit/chart identity determines bonuses. Check required-source, FTO and state restrictions in the [canonical chart](../../../../sectorials/aleph/operations-subsection.md#fireteams). Proposed examples are not event exports.

## Original vALEPH analysis — comparative archive

The following source is copied for detailed mechanics, evidence and prior judgments. Its vanilla profile availability, AVA, ratings, list packages, Fireteam and Smoke assumptions are **not OSS recommendations**; the OSS sections above take precedence. Historical reports remain historical, not proof of current legality.

## Sophotect — Vanilla ALEPH N5.3

**Overall: A — Go-to specialist and excellent value.** The 25-point Sophotect is the default independent mixed-recovery specialist. The 30-point Mk12 turret variant is a compelling defensive upgrade; the 32-point Combi Rifle variant is lower priority.

**Tags:** Toolbox · Anti-Tech · Recovery · Cost Efficient.

**Sources:** [Pinned Vanilla ALEPH roster](../../../../sectorials/aleph/aleph.md#sophotects), [listbuilding](../../VAleph/vanilla-aleph-listbuilding.md), [Parvati comparison](../../VAleph/units/parvati.md), [Engineer](../../../../rules/5b_Special%20Skills/Engineer.md), [Doctor](../../../../rules/5b_Special%20Skills/Doctor.md), [Deployable Cover](../../../../rules/5c_Equipment/Deployable_Cover.md), [Armed Turret](../../../../rules/4_Ammunition%20and%20Weaponry/Armed_Turret.md). All base skills, equipment and loadouts verified against the [November Army backup revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 185, group 1, base profile 1, and reconciled in the pinned roster (commits 0e410a2 and d2bbb8f). Ratings are local tactical judgments.

### Profile

ID 185, AVA 2, MI, Regular, Cube 2.0, S2.

`MOV 15-10 (6-4") | CC13 | BS11 | PH11 | WIP15 | ARM2 | BTS3 | VITA1`

- Courage, Engineer (ReRoll -3), Doctor, No Wound Incapacitation, Immunity (Shock), Dodge (+1"), Jump (3").
- Deployable Cover, GizmoKit (+1B), MediKit.
- No ordinary Vanilla ALEPH Fireteam access.

| Opt | Pts/SWC | Loadout | Rating |
|---|---:|---|---|
| 1 | 25/0 | SMG, Pulzar, Flash Pulse, D-Charges, Pistol, CC Weapon | A |
| 4 | 30/0 | SMG, Pulzar, D-Charges, Armed Turret (Mk12), Pistol, CC Weapon | A− |
| 3 | 32/0 | Combi Rifle, Pulzar, D-Charges, Armed Turret (Combi Rifle), Pistol, CC Weapon | B |

### Recovery — the primary reason to include it

| Action | Initial success, including built-in reroll where applicable | With one eligible Command Token reroll |
|---|---:|---:|
| Doctor (WIP15) | 75% | 93.75% |
| Engineer (WIP15, then WIP12) | 90% | 97.5% |
| Parvati Engineer (+3), WIP18 | 90% | 99% |

Engineer (ReRoll -3) gives a free WIP12 reroll after a failed WIP15 test. Combined success is 75% + 25% × 60% = 90%, matching Parvati's initial Engineer (+3) success while saving 11 points. An eligible Remote Presence patient permits an additional Command Token reroll at unmodified WIP15. No new enemy ARO is generated by the built-in reroll.

A failed final repair roll inflicts a Wound on the STR patient; a failed state-clearance attempt does not. Engineer can clear applicable states such as Isolated, Immobilized and Targeted, including on eligible VITA targets. Recovering an Unconscious VITA patient instead requires Doctor, with death on a failed final roll. Eligible Cube patients permit the Doctor Command Token reroll.

Standard Doctor restores one Wound, rather than the two available with Parvati's Doctor (2W). For VITA1/NWI patients this distinction is usually immaterial. Both recovery skills are available on every Sophotect profile, saving a troop slot and allowing the specialist to react to whichever casualty type matters most.

GizmoKit (+1B) provides an additional ranged-repair option; the normal contact Engineer roll is usually the more dependable recovery method. MediKit provides ranged medical utility. Neither substitutes for Engineer's state clearance.

### Deployable Cover

Two uses, placed completely within ZoC using Place Deployable; S3 scenery. The Sophotect's unqualified equipment entry permits both variants:

- **Cutting Foam:** conventional Partial Cover benefits when eligible, but enemies cannot claim cover from this element.
- **Vitroferro:** +6 Saving Roll modifier in Silhouette contact when eligible, rather than the normal +3; no corresponding -3 BS modifier to attackers. ARM/BTS plus modifiers is capped at 12. Does not stack with ordinary cover bonuses.

Useful for building protected objective positions, modifying approach geometry and supporting defensive or Suppressive Fire positions where normal terrain is insufficient. Account for silhouette, contact, line of fire and deployment Order cost; not a substitute for smoke or guaranteed protection against templates. Particularly valuable as an incidental toolbox ability on a specialist already included for recovery.

### Profile selection and Armed Turrets

- **25-point SMG:** default. AP/Shock ammunition, Pulzar direct-template defense, WIP15 Flash Pulse ARO, D-Charges and all recovery/cover abilities. No SWC burden.
- **30-point SMG / Mk12 turret:** five-point upgrade trades Flash Pulse for an independent stationary ARO deployable with a credible medium-range gun. Especially attractive when the list needs an extra defensive layer around objectives or protected recovery routes.
- **32-point Combi Rifle / Combi turret:** longer useful personal engagement range than the SMG, but BS11 makes the Sophotect a poor choice for deliberate firefights. Costs two more points than the Mk12 turret option while getting a less powerful turret; lower priority unless its specific weapon/range combination matters.

Armed Turret: BS10, ARM2, BTS3, STR1, S2, 360° Visor, Total Reaction and PARA CC Weapon (-3). The Mk12 turret has Burst 3 ARO with the applicable weapon profile. It is placed within ZoC, cannot move, generates no Order and reacts to enemy models rather than markers. Its fragility and modest BS mean it is an order-taxing secondary defense, not a primary ARO anchor. Placement can protect a flank without exposing the Sophotect itself; it still costs an Order and requires legal placement. Do not treat it as a mobile REM.

### Mobility, combat and durability

MOV 6-4 is excellent for crossing covered ground and reaching patients or objectives. Dodge (+1") and Jump (3") add movement flexibility; Dodge improves distance, not PH. NWI plus Shock Immunity provide two effective active Wounds against ordinary damage, and unlike Dogged the Sophotect can continue across turns. Doctor can be used on itself while in NWI, subject to the normal risk of failure. ARM2 is respectable; lack of Mimetism and BS11 limit active-turn gunfighting.

The Pulzar is a useful BTS-targeting direct template, while the SMG offers AP/Shock ammunition at short range. D-Charges support demolition and mission interactions. Treat combat as an emergency or opportunistic secondary role rather than a reason to expose the army's recovery specialist.

### Alternatives in Vanilla ALEPH

| Unit | Pts/SWC | Main reason to choose |
|---|---:|---|
| Proxy Mk.1 Doctor or Engineer | 13/0 | Inexpensive dedicated recovery within a G:Jumper package |
| Artalis Doctor or Engineer | 23/0 | NCO and superior personal weapons |
| Trisha N33 | 24/0 | Jammer defensive utility |
| Sophotect | 25/0 | Best-value independent mixed recovery |
| Dr. Claire Lazhari | 33/0 | Eclipse projection and combat Doctor |
| Parvati | 36/0 | Premium mixed recovery, STR2/Remote Presence, BTS6 |
| Johnny Kao | 36+/0 | Frontline combat Engineer and deployables |

Proxy Mk.1 does not supply an independent Regular Order, and its Doctor and Engineer are separate choices. Artalis and Trisha offer specific alternative utility rather than both recovery skills. Claire lacks Engineer but has a distinct Eclipse role.

#### Sophotect versus Parvati

| Attribute | Sophotect SMG | Parvati |
|---|---|---|
| Cost | 25/0 | 36/0 |
| MOV | 6-4 | 6-2 |
| WIP | 15 | 15 |
| Doctor | Standard | 2W |
| Engineer | ReRoll -3 | +3 |
| Durability | VITA1, NWI, Shock Immunity | STR2, Remote Presence |
| ARM/BTS | 2/3 | 2/6 |
| BS / SMG active Burst | 11 / 3 | 12 / 4 |
| Additional utility | Pulzar, D-Charges, Deployable Cover, GizmoKit (+1B) | Deactivator, Super-Jump |

The Sophotect matches Parvati's initial overall repair reliability and medical success chance, but Parvati heals up to two Wounds, is tougher, and is better equipped for combat. Sophotect is faster over unobstructed ground and saves 11 points. Prefer Parvati when the list can exploit her premium durability, improved medical recovery and additional utility; otherwise spend the difference elsewhere.

### Yudbot configuration

| Package | Pts/SWC | Assessment |
|---|---:|---|
| Sophotect solo | 25/0 | Efficient mobile specialist |
| Sophotect + Yudbot | 28/0 | Preferred default |
| Sophotect + two Yudbots | 31/0 | Distributed coverage, subject to AVA and composition limits |
| Mk12 turret Sophotect + Yudbot | 33/0 | Mixed recovery and additional defense |
| Parvati + Yudbot | 39/0 | Premium recovery |

Servants extend contact Doctor/Engineer reach, do not contribute independent Regular Orders, and do not extend the Sophotect's own weapons or deployment equipment. Position them near likely casualties on covered approaches. Avoid excessive recovery Orders on cheap or inaccessible targets.

### Listbuilding and synergies

- **Marut / Maximus TAG:** restore valuable STR and clear harmful hacking states. Choose the repair route and Servant position before committing the TAG.
- **Asura:** medical recovery and applicable state clearance; Parvati becomes more attractive if two-Wound recovery is especially valuable.
- **Zayin:** restore the defensive Total Reaction platform.
- **Rudra:** extend the longevity of the attack REM.
- **Arjuna:** medical support for the controller and STR recovery for eligible REM peripherals; respect peripheral state rules.
- **Tarkshya:** recovery support where its applicable profile and transmutation rules permit it.
- **Agêma:** recover a valuable VITA ARO/attack piece if the approach is safe.

Mixed lists with both expensive VITA infantry and valuable STR assets are the best fit; the dual role also supports mission objectives. A cheap Posthuman specialist may already be sufficient in lists with a narrower recovery requirement. Do not assume two Sophotects are needed merely because AVA is 2.

### Ratings

| Role | Rating |
|---|---|
| Engineer | S |
| Doctor | A |
| Mobility | A |
| Survivability | A− |
| Mission specialist | A |
| Defensive utility | A− |
| Active-turn combat | C |
| Cost efficiency | S |
| Versatility | S |
| Overall | A |

**Verdict:** The 25-point Sophotect with a 3-point Yudbot is the default independent mixed-recovery package. Upgrade to the 30-point Mk12 turret profile when additional defensive coverage is worth five points. Parvati is stronger in absolute capabilities, but Sophotect normally offers better points value. No global ranking change implied.
