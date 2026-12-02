# Ekdromoi — Steel Phalanx (Infinity N5.3)

**Verdict: 8.5/10 overall.** A flexible independent airborne assassin, close-range trading piece or late-game specialist. Prefer the **25/0 KHD** for midfield assassination and objective work, and the **18/0 Chain Rifle (+1B)** for aggressive trading. For inexpensive airborne objective scoring alone, prefer the K2 when available.

**Sources:** [Pinned Steel Phalanx roster](../../../../sectorials/aleph/steel-phalanx.md#ekdromoi--ekdromoi) · [Pinned Army JSON, version 7.26246.159](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) · [Listbuilding](../steel-phalanx-listbuilding.md) · [Owned inventory](../../../../inventory/steel-phalanx.md) · [Combat Jump](../../../../rules/5b_Special%20Skills/Combat_Jump.md) · [Parachutist](../../../../rules/5b_Special%20Skills/Parachutist.md) · [Super-Jump](../../../../rules/5b_Special%20Skills/Super-Jump.md) · [Martial Arts](../../../../rules/5b_Special%20Skills/Martial_Arts.md) · [Intuitive Attack](../../../../rules/3_Combat/Intuitive_Attack.md) · [Cybermask](../../../../rules/3_Combat/Cybermask.md). Tactical assessment dated 1 December 2026; ratings are editorial.

## Profile

Army ID 603; Regular MI, S2, AVA4; no Fireteam access.

| MOV | CC | BS | PH | WIP | ARM | BTS | VITA |
|---|---|---|---|---|---|---|---|
| 10–10 | 22 | 12 | 13 | 14 | 2 | 0 | 1 |

Shared skills: Martial Arts L3, Courage, Parachutist, Combat Jump, Stealth, Dodge (+2.5 cm), Super-Jump (Jet Propulsion).

| Option | Pts/SWC | Weapons | Rating |
|---|---|---|---|
| 7 KHD | **25/0** | SMG, Flash Pulse, AP Heavy Pistol, DA CC Weapon, D-Charges | **9/10 — preferred general-purpose** |
| 4 Chain Rifle | **18/0** | Chain Rifle (+1B), AP Heavy Pistol, DA CC Weapon | **9/10 — trading** |
| 6 HD | 23/0.5 | Chain Rifle (+1B), AP Heavy Pistol, DA CC Weapon | 7.5/10 — situational |
| 3 Spitfire | 32/1.5 | Spitfire, Nanopulser, AP Heavy Pistol, DA CC Weapon | 6.5/10 |

**Verified roster correction:** both Chain Rifle options (4 and 6) encode weapon ID 18 with extra ID 8, which the pinned Army JSON explicitly defines as +1B. The Steel Phalanx roster has been corrected accordingly. This is a weapon-specific modifier, not a general +1B to all weapons.

## KHD: midfield assassin and objective holder

Cybermask is the defining upgrade. After arriving safely (or deploying normally), spend a Long Skill outside enemy LoF to enter IMP-2 without a Roll. This provides a repeatable Marker State for approach, repositioning and protection after mission work. It does not provide Mimetism, extra VITA or immunity to Discover. The arrival itself is not Cybermasked, and activating Cybermask can still generate applicable AROs.

- WIP14 specialist for objectives, hacking-related tasks and D-Charge classifieds.
- Trinity against enemy Hackers; target vulnerable backline Hackers or isolated threats rather than engage elite cybercombat pieces in their network.
- MA3 and DA CC Weapon for attacking expensive gunfighters, including MSV/Mimetism targets, without relying on favorable BS modifiers.
- SMG B3 and AP Heavy Pistol B2 for normal short-range shooting; Flash Pulse for occasional reactive disruption.
- Re-enter Cybermask when safely outside enemy LoF after revealing; this makes the trooper harder to clear or forces Discover Orders.

The KHD lacks the Chain Rifle template and has BTS0, ARM2, one VITA and no NWI. It is a threat through delivery and concealment, not a tank or dedicated elite hacking duelist. Revealing to score or attack has opportunity costs; plan a safe end position. No inherent Surprise Attack modifier is listed. D-Charges are a situational high-armor or mission tool; the DA CC Weapon is normally preferable in contested CC because D-Charges in CC mode are Improvised (-6).

## Chain Rifle (+1B): trading and anti-Camouflage

At 18 points this is not a cheap warband in absolute terms. The premium buys Combat Jump, Parachutist, Jet Propulsion, strong CC and a good pistol. In the active turn the Chain Rifle can place two large templates, overlapping them on one target or covering different targets legally. In ARO do not assume B2 from the active-turn modifier. Ordinary attacks with direct templates impose saves without BS Rolls; the target may Dodge both with one successful Dodge, or attack and risk trading.

| Target ARM | B1: at least one wound | B2: at least one wound |
|---|---:|---:|
| 0 | 65% | 87.75% |
| 1 | 60% | 84% |
| 2 | 55% | 79.75% |
| 3 | 50% | 75% |
| 4 | 45% | 69.75% |

Conditional on the target suffering all hits, no other saving modifiers, PS7 Normal ammunition. Not engagement win probabilities; Dodge, immunities, multiple VITA and target positioning matter.

### Intuitive Attack versus CAMO

Yes: the Chain Rifle has the Intuitive Attack trait. Against an eligible CAMO Marker, declare the Long Skill without Discover first. WIP14 yields **70% unopposed success** and ignores Mimetism and Cover modifiers to the Roll. If the target remains a Marker and the Roll succeeds, it suffers the attack and must reveal when making its save. If it declares a legal opposing Attack or Dodge, resolve a Face to Face Roll where applicable. A failed WIP Roll prevents this trooper from attempting another Intuitive Attack against that target until its next Active Turn.

**Intuitive Attack is always B1, even with Chain Rifle (+1B).** It is still valuable against hidden midfield skirmishers, especially those with Mimetism (-6), but the double-template trade applies only to ordinary active-turn attacks against valid targets. Intuitive Attack does not bypass Total Cover or allow targeting IMP markers. A legal revealed main target may also allow a normal template attack to affect a CAMO Marker incidentally, subject to template requirements.

## Close combat and pistol

MA3 produces effective CC25, opponent -3 on an opposing Face to Face Roll and +1SD (roll two dice, keep one at B1). Before enemy MODs, there are six critical faces per die: 1 - (14/20)^2 = **51%** chance of rolling at least one critical. This is not a probability of winning combat. DA CC Weapon (PS8) forces two ARM saves per hit and three on a critical; useful against ordinary infantry and high-Mimetism shooters, less efficient against extreme ARM than AP+DA/EXP. Natural Born Warrior, opposing CC skills and additional AROs matter. Unlike Andromeda's Guard, the Ekdromos must reach silhouette contact for CC.

The AP Heavy Pistol is B2, PS6 AP with +3 within 20 cm (8 inches), providing a credible short-range anti-armor shooting alternative even on the cheapest profile.

## Airborne delivery and mobility

| Entry | Chance of arrival at chosen legal point |
|---|---:|
| Parachutist | 100% (no Roll) |
| Combat Jump, PH13 | 65% |
| Friendly Controlled Jump only | 80% |
| Enemy Controlled Jump only | 50% |
| Both Controlled Jumps active | 65% |

Prefer reliable Parachutist when a safe edge entry offers a reasonable route; ordinary Parachutist cannot enter the enemy DZ. Combat Jump is valuable when a direct landing saves enough Orders or provides a unique angle; failure returns the model to its own DZ touching a table edge. Neither method permits landing in contact with enemies or objectives, and neither grants Partial Cover on the entry Order. Combat Jump requires an eligible horizontal landing surface and cannot deploy inside enclosed buildings.

Jet Propulsion allows curved Super-Jump trajectories, short-skill Jump + Attack, and potentially returning to the starting position after gaining LoF. MOV 10–10 normally means Move + Move 20 cm (8 inches), short Jump up to 15 cm (6 inches), Jump + Move up to 25 cm (10 inches) and Long Skill Super-Jump up to 20 cm (8 inches). Jumping removes Partial Cover and grants 360-degree LoF along the trajectory; consider every generated ARO. Dodge (+2.5 cm) improves movement after successful Dodge, not the PH Roll.

A Probot EVO (14/0.5 vs ordinary 8/0) can provide Controlled Jump and other REM Supportware, but is rarely justified solely by a single Ekdromos. Enemy EVO can declare Controlled Jump as a table-wide ARO to Combat Jump; Parachutist avoids the Roll entirely.

## Other profiles

- **HD 23/0.5:** retains the B2 template and adds WIP14 specialist utility, Spotlight, Carbonite, Oblivion and Total Control. Choose for a deliberate offensive hacking/flanking plan against HI/TAG/REM or mission needs; BTS0 and no Cybermask make it vulnerable. Thamyris 21/0.5 is generally the stronger hybrid network foundation, while Scylla is better for dedicated network projection and cybercombat.
- **Spitfire 32/1.5:** B4 plus Jet Propulsion can exploit unusual firing angles, but BS12 without Mimetism or durability is expensive. Paying 14 points and 1.5 SWC over the Chain Rifle is usually inferior to investing in a main on-table gunfighter, unless specifically building an airborne gunfighting plan.
- **Makhai Red Fury 31/1:** MSV1, Mimetism (-3), BS13, Tactical Awareness and Fireteam access for sustained ranged pressure.
- **Phoenix HRL 32/1.5:** strong longer-range pressure, Mimetism (-6) and Myrmidon integration.

## K2 and competing independent midfield options

| Profile | Pts/SWC | Distinct advantage | Limitation |
|---|---|---|---|
| K2 airborne | 18/0 | Parachutist, Jet Propulsion, Specialist Operative, E/Marat, NWI/Remote Presence | No Combat Jump, weak offensive CC, hackable |
| Ekdromoi Chain Rifle | 18/0 | Combat Jump, B2 template, MA3 | Not specialist, fragile |
| Ekdromoi KHD | 25/0 | Cybermask, Combat Jump, strong CC, D-Charges, Trinity, WIP14 | BTS0, fragile if revealed, no template |
| Thyreos KHD | 25/0 | FD +20, initial Camo (1 Use), Cybermask, Monofilament, NBW, E/M Mine | No airborne arrival |
| Andromeda SMG | 30/0 | Infiltration, Guard, NWI, Zapper, D-Charges | S4, no Marker State, no airborne arrival |

Prefer the K2 for generic airborne objective scoring when available, especially against heavy targets. Prefer Ekdromoi KHD when the mission rewards an independent assassin that can also score and later conceal itself. Prefer Thyreos/Andromeda when immediate forward presence and control are essential. The KHD is not a replacement for a durable objective-room defender: Cybermask provides protection through target eligibility, not resilience once revealed.

**Ekdromoi Chain Rifle + K2 airborne = 36/0**: complementary assassination and anti-heavy/specialist tools, but holding both off-table reduces initial Order availability. Use only if the list has enough on-table infrastructure and distinct tasks for both.

## Order economy and listbuilding

An off-table Regular Ekdromos does not contribute to the Order Pool; its own Order pays for entry, and further activations use available Orders. This applies even on the turn it enters. Deploy normally when immediate Order generation and midfield support are more valuable than the potential late flank. One Ekdromos is a good optional independent module; two only with a deliberate plan. AVA4 is not a target count. Assume cheap Netrods and Lamedh infrastructure, with a Probot where points and DZ space permit, before spending heavily on off-table models.

Use an airborne piece to solve a problem that would otherwise require moving a primary attack engine or Fireteam across the table. Do not sacrifice it into a well-defended Core merely because it can arrive nearby; the attack must justify the points and Orders invested.

## Existing rankings and inventory

- [Airborne / enemy DZ attacker global ranking](../../../list-building/dz-attackers-ranking.md): #19 S (Chain/HD/KHD family).
- [Close combat global ranking](../../../list-building/close-combat-ranking.md): #53 A (Chain Rifle).
- Owned: **one of AVA4**; sufficient for ordinary listbuilding. Second model optional for dual airborne threats, not a priority given K2 alternatives. No reranking proposed.

## Overall assessment

| Dimension | Rating /10 |
|---|---:|
| Mobility | 10 |
| Close combat | 9 |
| Enemy DZ pressure | 9.5 |
| Mission utility (KHD) | 9 |
| Gunfighting | 6 |
| Survivability when revealed | 4 |
| Reactive defense | 5 |
| Order efficiency | 8 |
| Points efficiency | 8.5 |
| Overall | **8.5** |

Preferred KHD for midfield assassination/late scoring; Chain Rifle (+1B) for trading and Intuitive Attack against CAMO, acknowledging the B1 restriction. Use K2 for inexpensive specialist delivery where available. Not an automatic inclusion; choose by mission, terrain and Order budget.
