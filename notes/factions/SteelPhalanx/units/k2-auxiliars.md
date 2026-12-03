# K2 Auxiliars — Steel Phalanx (Infinity N5.3)

**Verdict: 9.5/10 overall.** Exceptional cheap Regular Order, defensive trader and projected area-control unit. All three FTO profiles deserve 9.5/10: the E/Marat is the immediate defensive option, while both Mine Dispensers have a higher proactive board-control ceiling. The 18-point airborne Specialist is a distinct 9/10 mission option. User discussion, 2 December 2026: do not undervalue Mine Dispensers merely because they require Orders to place mines.

**Sources:** [Corrected pinned roster](../../../../sectorials/aleph/steel-phalanx.md#k2-auxiliars--k2-auxiliars) · [Pinned Army JSON](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json) · [Fireteams](../steel-phalanx-fireteams.md) · [Listbuilding](../steel-phalanx-listbuilding.md) · [Inventory](../../../../inventory/steel-phalanx.md) · [Mine Dispenser](../../../../rules/4_Ammunition%20and%20Weaponry/Mine_Dispenser.md) · [Mines](../../../../rules/4_Ammunition%20and%20Weaponry/Mines.md) · [Weapon Chart](../../../../rules/4_Ammunition%20and%20Weaponry/Weapon_Chart.md) · [Fireteam Bonuses](../../../../rules/6_Command%20and%20Fireteams/Fireteam_Bonuses.md). Official N5.3 rules cross-check: [Traits](https://infinitythewiki.com/Traits), [Drop Bears](https://infinitythewiki.com/Drop_Bears), [Baggage](https://infinitythewiki.com/Baggage), [Reload](https://infinitythewiki.com/Reload), [PARA ammunition](https://infinitythewiki.com/Paralysis_(PARA)_Ammunition). Ratings are local tactical judgments.

## Profile

Army ID 1856; Regular HI, Hackable, STR, S2, AVA2.

| MOV | CC | BS | PH | WIP | ARM | BTS | STR |
|---|---|---|---|---|---|---|---|
| 10–10 cm (4–4") | 18 | 11 | 12 | 13 | 2 | 3 | 1 |

Shared skills: Courage, No Wound Incapacitation (NWI), Remote Presence.

| Option | Distinct loadout | Pts/SWC | Rating |
|---|---|---|---|
| 1 FTO | E/Marat | 11/0 | 9.5/10 |
| 2 FTO | Mine Dispenser (Cybermines) | 12/0 | 9.5/10 |
| 3 FTO | Mine Dispenser (PARA) | 12/0 | 9.5/10 |
| 4 airborne | E/Marat, GizmoKit, Parachutist, Specialist Operative, Super-Jump (Jet Propulsion) | 18/0 | 9/10 |

All carry Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6). Corrected roster commit c9a0a3f resolves the previously omitted modifiers and false duplicate Mine Dispenser entries; confirmed by pinned Army JSON and user-supplied Army screenshot. The airborne option is not FTO.

## Shared weapons and durability

- Flash Pulse (+1B): WIP13, active B2, +3 at 8–24"; nonlethal Stun. Ordinary reactive Burst remains 1. Provides useful ranged defensive disruption.
- Breaker Pistol (+1B): active B3, PS8 AP against BTS, +3 at 0–8"; effective BS14 before other MODs. A real lethal close-range option despite the nonlethal primary loadouts.
- PARA CC Weapon (-6): CC18 and opponent -6; failed PH-6 save causes IMM-A, not damage. Useful deterrent versus ordinary melee attackers, not a substitute for a dedicated MA specialist.
- STR1 with optional NWI lets the K2 remain active after a wound; Shock's special instant-death rule applies to VITA1 rather than STR. Remote Presence allows two Unconscious levels and Engineer repair rerolls via Command Tokens. NWI may be chosen upon entering either Unconscious level, not when already Unconscious. Another wound after activating NWI kills directly; do not treat it as a literal second STR plus two additional Unconscious levels. Declining NWI can preserve repair opportunities.
- ARM2/BTS3, S2 and Courage are useful at this cost. HI hacking vulnerability, E/M, absence of Mimetism and low BS limit sustained combat. Do not assume REM-only Supportware applies merely because it has STR/Remote Presence.

## E/Marat FTO — 11/0

Immediate corner guard, deployment-zone defender and anti-heavy trader. Large direct template, PS7, two saves at half BTS (rounded up). Failed save causes Isolation; HI/TAG/REM/VH also suffer IMM-B. Nonlethal. Protect expensive heroes, Hackers, Netrods and flank routes. A successful Dodge can avoid the template; Intuitive Attack is available under its own requirements.

| Target BTS | Probability of at least one failed save after a hit |
|---:|---:|
| 0 | 87.75% |
| 3 | 79.75% |
| 6 | 75% |
| 9 | 64% |
| 12 | 57.75% |

Conditional on suffering the template hit and no applicable immunity, not probability of winning the engagement. A cheap K2 threatening to disable a much more expensive TAG/HI can be worthwhile even without a kill. Choose this profile when immediate, Order-free defensive threat is the priority.

## Mine Dispenser — 12/0: equal overall priority

For one extra point, trade the immediate E/Marat for ranged persistent area control. The Mine Dispenser is a **Targetless BS Attack using BS11**, not WIP or PH. It follows Drop Bears BS Mode: choose an eligible location; a successful roll places a visible MINE(-3) token in the Conclusion step. It cannot detonate during its placement Order. No Minelayer or free Turn-0 mine. Ordinary placement needs LoF to the location; enemy Mimetism/Cover are not modifiers on an empty location. AROs against the K2 remain a danger; do not assume a shot against a trooper is automatically Face to Face with targetless placement. Targetless placement does not protect the K2 from incoming fire.

Mines trigger independently of other AROs, ignore target Mimetism and Partial Cover saving bonuses, and remain after the K2 moves away. Total Cover from the blast focus and friendly-template restrictions matter. A mine cannot be placed with an enemy CAMO Marker in its trigger area unless a valid non-camouflaged enemy is also present (the dispenser does not itself have Intuitive Attack). Can seed objective approaches, defend vulnerable flanks or layer mines with a friendly gunfighter's ARO. Nonlethal denial rather than direct attrition; opposing troops may clear or evade mines.

### Placement probabilities

Mine Dispenser: B1, Disposable(2), Double Shot (optional active B2 when both uses remain), Targetless, Speculative Attack. Failed rolls still expend ammunition. +1SD at Fireteam L2 improves reliability without consuming a charge; it is not +1B. For split Burst the extra die is allocated to one target. All values below are probability of at least one successful unopposed roll, assuming legal locations, equal range MODs for all shots and no other modifiers.

| Range | Effective BS | B1 | B2 Double Shot | B1 +1SD | B2 +1SD |
|---|---:|---:|---:|---:|---:|
| 0–8" | 11 | 55% | 79.75% | 79.75% | 90.89% |
| >8–16" | 14 | 70% | 91% | 91% | 97.3% |
| >16–24" | 8 | 40% | 64% | 64% | 78.4% |
| >24–48" | 5 | 25% | 43.75% | 43.75% | 57.81% |

P(at least one success) = 1 - (1 - p)^n, where n is dice rolled before discarding the extra die; at least one success can be retained. For two distinct legal placement points both at BS14, independent B2 yields 9% zero, 42% one, 49% two. With +1SD allocated to one point the corresponding distribution is 2.7%, 33.6%, 63.7% (not the earlier 78.4% two-success estimate, which incorrectly treated the extra die as freely assignable after rolling). Do not assume two successes allow two overlapping mines or otherwise illegal placement.

Prefer L2 B1 at good range: 91% success for one charge. Double Shot is useful when both placements are important or saving an Order is worth using both charges.

### Speculative Attack

Long Skill, B1, -6 plus range MOD; no +1SD Fireteam bonus. Requires a possible trajectory to the impact point and legal placement. No LoF required.

| Range | Effective BS | Success |
|---|---:|---:|
| 0–8" | 5 | 25% |
| >8–16" | 8 | 40% |
| >16–24" | 2 | 10% |
| >24–48" | -1 | 0% |

Useful for protected deployment behind terrain when denial is worth the reduced reliability. Prefer ordinary placement when possible.

### Cybermines vs PARA

| | Cybermine | PARA Mine |
|---|---|---|
| Avoidance | Reset WIP-3 | Dodge PH-3 |
| Save | Two BTS saves, PS5 | One PH-6 roll |
| Failure, ordinary troops | Stunned | IMM-A |
| Failure, Hackable troops and Hackers | IMM-B | IMM-A |
| Lethal | No | No |

Cybermines do not cause Isolation or halve BTS. Their special Reset requirement creates excellent layered defense: an opponent cannot evade the Cybermine by Dodging a simultaneous gunfighter's attack. Excellent against Hackable targets and Hackers; ordinary infantry are Stunned instead of immobilized. PARA Mines are more universally useful for immobilizing low-PH specialists, warbands and elite Mimetism gunfighters (unless immune or lacking PH). Neither is universally better; select by expected targets and defensive layers.

| PH | PARA immobilization probability conditional on hit |
|---:|---:|
| 10 | 80% |
| 11 | 75% |
| 12 | 70% |
| 13 | 65% |
| 14 | 60% |
| 15 | 55% |
| 16 | 50% |

### Baggage synergy

The standard 8-point Baggage Probot is already part of the preferred support infrastructure if DZ space permits. N5.3 allows the K2 itself to declare Reload as a Short Skill/ARO within ZoC of a non-Null Baggage model; no Engineer or Roll required. In the States Phase it can also automatically recover expended uses while in ZoC. Previously deployed mines remain on the table. Keep a viable replenishment route; this allows repeat projected denial rather than just two attempts in a game. Do not purchase the Probot solely for one dispenser unless the mission plan justifies it.

## Airborne Specialist — 18/0

WIP13, Parachutist, Jet Propulsion, GizmoKit, NWI, E/Marat and shared weapons. Excellent inexpensive independent scoring, late-game objective holding, flank disruption and occasional STR repairs. Reliable legal edge arrival without a PH Roll, outside enemy DZ; no contact with objectives on entry, no Partial Cover on entry Order. Does not contribute a pooled Order while off-table and uses its own Order to arrive. Can deploy normally when early Orders matter. No Combat Jump, Cybermask, hacking or FTO. Prefer for a mission-focused insertion when a safe edge route exists; use the [Ekdromoi](ekdromoi.md) instead when Combat Jump, MA3, offensive templates or Cybermask/hacking justify their higher cost.

| Profile | Pts/SWC | Best use |
|---|---|---|
| K2 airborne SO | 18/0 | Cheap durable scorer, E/M, repair utility |
| Ekdromoi Chain Rifle (+1B) | 18/0 | Aggressive lethal trading, CC; not a specialist |
| Ekdromoi HD | 23/0.5 | Offensive hacking and B2 chain template |
| Ekdromoi KHD | 25/0 | Cybermask, midfield assassination and specialist |

## Fireteam integration

FTO profiles only, maximum one K2 per eligible team. No Myrmidon Core or Heavy Duo.

| Family | Count-as |
|---|---|
| Dactyl Duo/Haris | Dactyl |
| Steel Phalanx Duo/Haris | Does not count as Steel Phalanx; Hoplite/Makhai source required |
| Thorakitai Core | Does not count as Thorakites; native Thorakites required |

- **Dactyl Engineer + Deployable Cover 20/0 + K2 Mine Dispenser 12/0 = 32/0, L2.** Especially coherent cheap support/denial Duo: two Regular Orders, Engineer, repair synergy, terrain tool and 91% single-charge placement at good range. E/Marat variant costs 31/0. Historical battle report #151 supports the general Dactyl/K2 concept; its exact modern mine subtype is a reconstruction rather than verified historical loadout.
- **Hoplite HMG 40/1.5 + Scylla FTO 25/0.5 + K2 11–12/0 = 76–77/2, L2.** Hoplite/Scylla generate the L2 bonus; K2 adds affordable defense and, with dispenser, proactive area denial. Do not expose the whole Haris just to place a mine.
- Thorakitai Core: a 13-point FO often offers better specialist/purity value. K2 is useful if its specific E/M or projected mine coverage is needed. A native Dactyl is required in a Dactyl team, and the K2 alone cannot found one.

## Listbuilding and collection

Use the existing cheap order foundation (2 Netrods 12, 2 Lamedhs 14, ordinary Probot 8, where practical). K2 and Thorakitai add defensive bodies rather than replacing the six- or seven-point passive Order floor.

| Unit | Pts | Distinct contribution |
|---|---:|---|
| Netrod | 6 | Passive Regular Order |
| Lamedh | 7 | Flash Pulse, Mimetism, Repeater |
| Probot | 8 | Baggage, Repeater; S4 footprint |
| K2 E/Marat FTO | 11 | Durable anti-heavy corner guard |
| K2 Mine Dispenser FTO | 12 | Persistent projected denial |
| Thorakites FO | 13 | Unhackable specialist, lethal BTS template, SMG, ranged E/M |

A shell with both Netrods, both Lamedhs, Probot, K2 E/Marat and Thorakites FO costs 58/0 and yields seven Regular Orders if successfully deployed and surviving. Consider whether seven support slots leave enough mission and attack bodies. K2 is Hackable unlike Thorakitai; the latter has lethal weapons and specialist utility for a modest premium.

| Recommended configuration | Pts/SWC |
|---|---|
| One E/Marat FTO | 11/0 |
| One Mine Dispenser FTO | 12/0 |
| One E/Marat + one Mine Dispenser (preferred complementary pair) | 23/0 |
| Two Mine Dispensers for deliberate denial | 24/0 |
| One E/Marat + airborne Specialist | 29/0 |
| One Mine Dispenser + airborne Specialist | 30/0 |

Owned: two purchased / AVA2; delivery not confirmed in inventory. No additional purchase needed.

## Role rankings

Existing [overview](../steel-phalanx-overview.md) cross-references: cheerleaders #2, DZ defenders #4 S+, warbands #13 S, objective holding #32 A (FTO); mission specialists #19 S+, toolbox #49 A+ (airborne SO). These are existing global ranks, not changed in this file. Both dispenser variants deserve equal local overall rating to E/Marat; global rank reassessment would require a separate comparison.

| Role | Rating |
|---|---|
| Defensive cheerleader | 10/10 |
| DZ defense | 9.5/10 |
| Anti-heavy disruption | 9.5/10 |
| Projected area denial (dispenser) | 9.5/10 |
| Fireteam filler | 9/10 |
| Airborne specialist | 9/10 |
| Close-range shooting | 7/10 |
| CC deterrence | 6.5/10 |
| Primary attack engine | 3/10 |

**Bottom line:** one or two K2s are exceptionally attractive in expensive Steel Phalanx lists. Do not automatically favor the E/Marat over either dispenser: the latter can shape the board from range, has 91% single-shot placement reliability in an appropriate L2 Fireteam, and exploits existing Baggage support. The preferred complementary pair is one E/Marat plus one Mine Dispenser, with the airborne SO chosen when the mission demands it.
