---
schema_version: 1
reference_type: faction
status: partial
faction_id: 701
faction_slug: aleph
faction_name: ALEPH
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Vanilla ALEPH roster, profile/loadout costs and AVA, peripherals/composite entries, Lieutenant/order-control and hacking hooks, optional-mode content, and Reinforcements boundary. November 25 Fireteam chart reconciled; remaining roster audit partial."
---

# ALEPH (Vanilla) — N5.3 faction reference

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The November 25 Fireteam chart is reconciled; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.480` (initial release).

- **Tarkshya:** Remove Super-Jump (7.5). MULTI Red Fury 45 pts; MULTI Marksman Rifle/AP SMG 42; MULTI Marksman Rifle 38. Chain-colt replaces Chain Rifle on applicable options. Operator MOV 10-10, BS 12, PH 9, Mimetism (-3); Forward Observer and Flash Pulse lose +1SD.
- **Dasyus:** Remove Hacking Device option (33 pts), retain KHD. Boarding Shotgun 29 pts, gains Specialist Operative and Flash Pulse. Minelayer (2) 31/1; new Minelayer (1) AP SMG/Pulzar/Viral Mine 30/0.5.
- **Optimate Agent Maximus:** Minimus MateBot has no independent order; other profiles and points unchanged.

### Shadowcrow Operator — ID 1942

**AVA 1 · HI · Regular · Cube · Hackable** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. BS Attack (+1SD), Mimetism (-3), Stealth, Specialist Operative, Immunity (Shock), No Wound Incapacitation, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 2 | 31 | 0 | E/Mitter, Drop Bears, D-Charges, Assault Pistol (PS=6), CC Weapon; Parachutist, Combat Jump (PH=13) |

**December 7 profile audit:** Confirmed against the [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1942, profile group 1, option 2. One Regular Order; skill 201 extra 308 (+1SD), skill 74 extra 304 (Jet Propulsion), weapon 70 extra 303 (PS=6), skill 35 extra 52 (PH=13). No FTO or Lieutenant option; not listed in the November 25 Vanilla ALEPH Fireteam chart. No changes to costs, AVA or loadout.


## Overview and provenance

Repository-native reference for **Vanilla ALEPH** (Army faction ID `701`). It is intended to be sufficient for ordinary roster, profile, AVA, points/SWC, Lieutenant, specialist, hacking/network, peripheral, and deployment questions without reopening Army.

Sources used:

- Army-derived ALEPH source revision `7.26246.159` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Aggregate dataset: `n5/aleph/aleph.json` (blob `c81ab6e036772dd704be69fba83934bfaf6dabba`).
- InfinityDB normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **53 standard Vanilla ALEPH roster entries** (including the November Shadowcrow addition) whose Army availability includes faction `701`.
- `Chandra Spec-Ops` and `ALEPH Team-Ops` are optional-mode hooks and are listed separately.
- Generic Soldier-of-Fortune / mercenary-catalog entries whose source faction list is empty are excluded. Named mercenaries explicitly assigned to ALEPH by Army (for example Samsa, Knauf, and John Hawkwood) are included.
- Linked Reinforcement army ID: **799**. Reinforcement profiles are not merged into this base roster.
- **November 25 Fireteam chart supersedes earlier no-link guidance:** two Duos and one Haris maximum, no Core; see canonical chart below. FTO-only slots require the specified FTO profile.
- AVA is taken from the Vanilla ALEPH source, not from Steel Phalanx or Operations. Cross-faction AVA/profile differences are intentional unless noted otherwise.
- Army encodes **AVA Total** as raw value `255`; this file renders it as `Total`.
- Source spelling/label oddities such as `TARKSIA` option labels are normalized to the unit's canonical `Tarkshya` name while noted where useful.

## Fireteams — November 25 Army chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 0 | 1 | 2 |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### ALEPH Fireteams I — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| YADU | 0 | 2 | — | — | `yadu` |
| DANAVAS | 0 | 1 | — | — | `danavas-hackers` |
| RIKSHA | 0 | 1 | — | — | `riksha-tacbots` |
| HOPLITE | 0 | 1 | — | — | `hoplites` |
| ASURA | 0 | 1 | — | — | `asuras` |
| OPERATOR MAXIMUS | 0 | 1 | — | — | `maximus` |
| MAXIMUS AGENT | 0 | 1 | — | — | `optimate-agent-maximus` |
| RUDRA FTO | 0 | 1 | — | — | `rudras-gunbots` |
| DALETH Rebot | 0 | 1 | — | — | `daleth-rebots` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### ALEPH Fireteams II — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| RIKSHA | 0 | 2 | — | — | `riksha-tacbots` |
| DAWON | 0 | 2 | — | — | `dawon-tacbots` |
| SATRAH | 0 | 2 | — | — | `satrah-unit` |
| SOPHOTECT | 0 | 1 | — | — | `sophotects` |
| HAWKWOOD | 0 | 1 | — | — | `john-hawkwood-mercenary-officer` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ARTALIS | 0 | 2 | — | — | `artalis-unit` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |
| K2 AUXILIAR FTO | 0 | 1 | — | — | `k2-auxiliars` |
| ARJUNA FTO | 0 | 1 | — | — | `arjuna-unit` |
| TRISHA | 0 | 1 | — | — | `trisha-n33` |
| PARVATI | 0 | 1 | — | — | `parvati-circle-league-star` |

**Profile-specific clarification:** Agent Maximus options 2/4 may link, not options 1/3 with Minimus. Deva with Devabot and controllers with Yudbots cannot link. Rudras options 2/4, Arjuna options 1/7/10 and K2 options 1–3 satisfy their FTO restrictions. No Counts-as identities appear in the chart. See [vanilla ALEPH Fireteam guidance](../../notes/factions/VAleph/vanilla-aleph-fireteams.md).

## Unit → Fireteam access index

Derived from the November chart. Omitted units have no chart slot; profile restrictions still apply.

| Unit | Army ID | Current chart access |
|---|---:|---|
| ARJUNA Unit | 1178 | Wildcards: 0–1; ARJUNA FTO |
| Artalis Unit | 1771 | Wildcards: 0–2; ARTALIS |
| ASURAS | 584 | ALEPH Fireteams I (DUO): 0–1; ASURA |
| CHANDRA SPEC-OPS | 1922 | ALEPH Fireteams I (DUO): 0–1; CHANDRA Spec-Ops<br>ALEPH Fireteams II (DUO/HARIS): 0–1; CHANDRA Spec-Ops |
| DALETH Rebots | 590 | ALEPH Fireteams I (DUO): 0–1; DALETH Rebot |
| DANAVAS Hackers | 950 | ALEPH Fireteams I (DUO): 0–1; DANAVAS |
| Dawon Tacbots | 1770 | ALEPH Fireteams II (DUO/HARIS): 0–2; DAWON |
| DEVA Functionaries | 109 | Wildcards: 0–1; DEVA |
| HOPLITES Heavy Regiment | 1591 | ALEPH Fireteams I (DUO): 0–1; HOPLITE |
| JOHN HAWKWOOD, Mercenary Officer | 1556 | ALEPH Fireteams II (DUO/HARIS): 0–1; HAWKWOOD |
| K2 AUXILIARS | 1856 | Wildcards: 0–1; K2 AUXILIAR FTO |
| MAXIMUS, Optimate and HexaDome Legend | 1720 | ALEPH Fireteams I (DUO): 0–1; OPERATOR MAXIMUS |
| Optimate Agent Maximus | 1862 | ALEPH Fireteams I (DUO): 0–1; MAXIMUS AGENT |
| PARVATI, Circle League star | 1534 | Wildcards: 0–1; PARVATI |
| Riksha Tacbots | 1769 | ALEPH Fireteams I (DUO): 0–1; RIKSHA<br>ALEPH Fireteams II (DUO/HARIS): 0–2; RIKSHA |
| RUDRAS GunBots | 1197 | ALEPH Fireteams I (DUO): 0–1; RUDRA FTO |
| Satrah Unit | 1772 | ALEPH Fireteams II (DUO/HARIS): 0–2; SATRAH |
| SOPHOTECTS | 185 | ALEPH Fireteams II (DUO/HARIS): 0–1; SOPHOTECT |
| Chandra Specialist Operative TRISHA N33 | 1557 | Wildcards: 0–1; TRISHA |
| YADU Troopers, Tactical Assault Teams | 1129 | ALEPH Fireteams I (DUO): 0–2; YADU |

## Standard roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Primary hooks |
|---|---:|---:|---|---|
| Maruts | 585 | 1 | TAG | Lt/Strategos, Tactical Awareness, MSV2 |
| Daleth Rebots | 590 | 2 | REM | Sensor, Repeater, FO; TacAware option |
| Thyreos | 1592 | 2 | LI | Camo midfield, mines, FO/Hacker/KHD |
| Yudbots | 192 | 2 | REM | Servant peripheral |
| Deva Functionaries | 109 | 2 | MI | Lt, HD/KHD, Sensor, MSV2, Devabot |
| Yadu | 1129 | 2 | MI | Lt/NCO, Hacker, FO, durable specialist |
| Optimate Agent Maximus | 1862 | 1 | MI | TacAware, Lt + SWC bonus, optional Minimus |
| K2 Auxiliars | 1856 | 1 | HI | cheap E/M/mine support; airborne specialist option |
| Shukra Consultants | 1128 | 1 | LI | Chain of Command, Counterintelligence |
| Penthesilea | 611 | 1 | WB | fast specialist, smoke, CC |
| Ekdromoi | 603 | 1 | MI | Combat Jump hacker/KHD |
| Maximus | 1720 | 1 | TAG | TacAware, Lt option, durable attack TAG |
| Kyra Sharma | 1897 | 1 | HI | TacAware, Paramedic; airborne option |
| Shadowcrow Operator | 1942 | 1 | HI | Combat Jump (PH=13), Jet Propulsion, Specialist Operative, E/M and Drop Bears |
| Thorakitai | 600 | 2 | MI | cheap line troops, FO/Paramedic/Feuerbach |
| Sharvara HoundBots | 1899 | 1 | REM | FD, Mimetism, E/M/adhesive close assault |
| Arjuna Unit | 1178 | 2 | MI | TacAware, FD, KiranBots, FTO Wildcard options |
| Dikpala Tacbots | 1898 | Total | REM | cheap REM line, Repeater/Commlink/Paramedic |
| Hoplites | 1591 | 1 | HI | Lt, Engineer/Specialist, heavy attack |
| Netrods | 595 | 3 | LI | 6-point Regular order; mandatory Combat Jump deployment |
| Freelance Operator Samsa | 1683 | 1 | MI | Infiltration, Decoy, Mimetism, specialist |
| Riksha Tacbots | 1769 | 5 | REM | cheap Mimetism gunfighters/FO |
| Dawon Tacbots | 1770 | 5 | REM | cheap CC/warband-style REM |
| Zayin Rebots | 591 | 2 | REM | Total Reaction HMG/Thunderbolt |
| Knauf | 939 | 1 | LI | MSV1 sniper, Surprise/Decoy |
| Satrah Unit | 1772 | 2 | MI | MSV2 + Albedo; KHD option |
| Warcors | 50 | 1 | LI | Irregular Flash Pulse ARO |
| Posthumans | 597 | 1 each body | mixed | G: Jumper Proxy Mk.1/2/4/5 |
| Nagas | 59 | 2 | SK | Camo infiltrators, mines/hackers/FO |
| Dasyus | 587 | 2 | SK | Hidden Deployment, Mimetism -6, specialists |
| Parvati | 1534 | 1 | LI | Doctor (2W), Engineer (+3), STR2 Remote Presence, SMG (+1B), Deactivator |
| Dr. Claire Lazhari | 1894 | 1 | LI | Doctor (2W) / FTO Doctor (+3), MediKit (PH=17), Albedo (-3), Disco Baller |
| Johnny Kao | 1892 | 1 | MI | Engineer, GizmoKit, mines/turret |
| Apsaras | 1174 | 1 | LI | KHD, Repeater, RemDriver/TAGCom, Lt |
| Danavas Hackers | 950 | 2 | LI | WIP15 HD+, Pitcher |
| Myrmidons | 588 | 4 | WB | smoke, Mimetism -6, CC, Hacker option |
| Probots | 596 | 2 | REM | Baggage, EVO, Repeater/TR option |
| Sophotects | 185 | 2 | MI | Doctor + Engineer, GizmoKit/MediKit, turret options |
| Artalis Unit | 1771 | 2 | LI | NCO, Engineer/Doctor support |
| Garuda Tacbots | 110 | 2 | REM | Combat Jump/Parachutist attack/FO |
| Agêma Marksmen | 602 | 1 | MI | MSV2 long-range ARO/attack |
| Kinnara Scoutbots | 1901 | 2 | REM | Sensor, Eclipse, infiltration/parachutist |
| Lamedh Rebots | 593 | 2 | REM | cheap Repeater/Flash Pulse |
| Samekh Rebots | 592 | 2 | REM | Guided Missile Launcher |
| John Hawkwood | 1556 | 1 | MI | CoC option, long-range option |
| Asuras | 584 | 2 | HI | MSV3, HD+, Lt +1 Order |
| Trisha N33 | 1557 | 1 | LI | Engineer, Jammer |
| Hippolyta | 1471 | 1 | WB | Mimetism -6, smoke, top-tier CC |
| Dart | 1130 | 1 | SK | Camo, MSV1, mines; optional Sharvara K-9 |
| Rudras GunBots | 1197 | 1 | REM | Repeater, durable gunfighter |
| Yaksha Tacbots | 1906 | 2 | REM | Camouflage, FD, mines/MadTraps |
| Tarkshya Interception Wing | 1904 | 1 | VH | aerial heavy gun platform, MSV1 |
| Pilot-X Team | 1903 | 1 Pilot-X | LI + REM | Hacker/RemDriver with 0–2 RacerBots |

## Unit details

### Maruts

**ID 585 · AVA 1 · TAG · Regular · Hackable · Not Impetuous** — `MOV 15-10 (6-4") | CC 18 | BS 15 | PH 17 | WIP 15 | ARM 8 | BTS 9 | STR 3 | S 7`. Equipment: ECM: Guided (-6), MSV2. Skills: Remote Presence, Courage, Dodge (PH=11), GizmoKit (PH=13), Tactical Awareness, Terrain (Total), CC Attack (+1B), BS Attack (SR-1).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 86 | 1.5 | MULTI HMG, Heavy Flamethrower, Pulzar, AP CC Weapon (PS=3); includes Karkata |
| 2 | 90 | 2 | As Opt 1; **Lieutenant, Strategos L2**; includes Karkata |

**Karkata Ancillary Remote Unit (group 2, option 1; bundled only):** REM, Hackable, Peripheral; `MOV 15-10 (6-4") | CC — | BS — | PH 10 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 1`. Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Terrain (Total), Peripheral (Ancillary). No weapons or Remote Presence listed. Internal disabled option shows 3 pts/0 SWC, included in the Marut package; no independent Order or selectable trooper slot. Deployed using Place Deployable rather than during initial deployment; no operating-distance limit under the Ancillary rules.

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 585, groups 1–2, cross-checked against [Human Sphere](https://human-sphere.com/Marut) and [Peripheral rules](https://infinitythewiki.com/Peripheral). Shared skill 40 extra 27 (Dodge PH=11), 254 extra 52 (GizmoKit PH=13), 240 extra 8 (CC Attack +1B), 201 extra 305 (BS Attack SR-1); weapon 6 extra 316 (AP CC Weapon PS=3). Each option generates one Regular and one Tactical Awareness Order; option 2 additionally generates a Lieutenant Order converted to Regular under Strategos. No Marut entry in the November vanilla Fireteam chart. No change to points, SWC, AVA or main statline. Unit-specific transcription completion; overall roster remains partial. See [unit analysis](../../notes/factions/vAleph/units/marut.md).

### Daleth Rebots

**ID 590 · AVA 2 · REM · Regular** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage, Repeater, Sensor, Forward Observer, Triangulated Fire, Climbing Plus.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 15 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) |
| 2 | 18 | 0 | As Opt 1; **Tactical Awareness** |

### Thyreos

**ID 1592 · AVA 2 · LI** — `MOV 15-5 | CC 21 | BS 12 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Camouflage (limited), Mimetism (-3), Forward Deployment (+20), Surprise Attack (-3), Stealth, Natural Born Warrior, Religious Troop.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 22 | 0 | Boarding Shotgun, D-Charges, Shock Mine, Pistol, Monofilament CCW |
| 2 | 21 | 0 | SMG, D-Charges, Shock Mine, Pistol, Monofilament CCW |
| 3 | 22 | 0.5 | As Opt 2; **Minelayer** |
| 4 | 22 | 0 | As Opt 2 + Flash Pulse; **Forward Observer** |
| 5 | 26 | 0.5 | SMG, D-Charges, E/M Mine, Pistol, Monofilament CCW; **Hacking Device** |
| 6 | 25 | 0 | Boarding Shotgun, D-Charges, E/M Mine, Pistol, Monofilament CCW; **Killer Hacking Device** |

### Yudbots

**ID 192 · AVA 2 · REM Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Pts | SWC | Loadout |
|---:|---:|---|
| 3 | 0 | PARA CCW (-3); bought as Servant peripheral |

**December 7 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 192, group 1, base profile 1, option 1. Shared skills 243 (Servant; extra 41), 84 (Courage), 28 (Mimetism; extra 6), and weapon 71 extra 6 (PARA CC Weapon -3) checked. Statline, AVA and cost unchanged. No independent Order or extra trooper slot; controller cannot join a Fireteam while fielding this Servant.

### Deva Functionaries

**ID 109 · AVA 2 · MI · Regular · Cube 2.0 · Not Impetuous** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, Number 2, NWI, Immunity (Isolated).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 20 | 0 | Combi Rifle, Nanopulser, Pistol, CCW |
| 2 | 24 | 0 | As Opt 1 + Devabot |
| 3 | 22 | 0 | MULTI Rifle, Nanopulser, Pistol, CCW |
| 4 | 25 | 0.5 | Combi Rifle, Nanopulser, Pistol, CCW; **Hacking Device** |
| 5 | 20 | 0 | Boarding Shotgun, Pistol, CCW; **KHD** |
| 6 | 21 | 0 | Combi Rifle, Nanopulser, Pistol, CCW; **Sensor, Triangulated Fire** |
| 8 | 21 | 0 | Combi Rifle, Nanopulser, Flash Pulse, Pistol, CCW; **Forward Observer** |
| 9 | 29 | 1 | Spitfire, Nanopulser, Pistol, CCW; **MSV2** |
| 10 | 20 | 0 | Combi package; **Lieutenant** |
| 11 | 24 | 0 | Lieutenant package + Devabot |
| 12 | 21 | 0 | Lieutenant; Sensor/Triangulated Fire package |

**Devabot (group 2, option 1; included with Deva options 2 and 11):** REM peripheral, `MOV 15-10 | CC 13 | BS 10 | PH 10 | WIP 11 | ARM 0 | BTS 3 | STR 1 | S 2`. Peripheral (Synchronized), Courage, Hackable, Not Impetuous. Heavy Flamethrower, PARA CC Weapon (-3). Adds 4 pts to the corresponding Deva, already included in the listed package cost; no independent Order.

All Deva base skills, option loadouts, costs and Devabot details verified against [Army 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), November 25 snapshot, unit 109, groups 1–2. KHD option 5 has weapon IDs 26, 69 and 5 only (no Nanopulser). This is a unit-specific correction; overall roster status remains partial.


### Yadu

**December 7 profile audit:** Shared Albedo (-6) and option 6 E/Marat (+1B) and Carbonite (PS=6) verified against the November 25 Army backup (`e2a8532270a039796db45bd07b1d111dc7bc8311`, `7.26329.480`, unit 1129, profile group 1). Costs and option IDs unchanged.

**ID 1129 · AVA 2 · MI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 3 | BTS 6 | W 1 | S 2`. Albedo (-6), Courage, NWI, Warhorse, Number 2, Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 28 | 0 | MULTI Rifle, E/Marat, Drop Bears, Heavy Pistol, CCW |
| 2 | 26 | 1.5 | HRL, SMG, E/Marat, Heavy Pistol, CCW |
| 5 | 28 | 0 | MULTI Rifle, E/Marat, Disco Baller, Heavy Pistol, CCW; Deactivator |
| 6 | 27 | 0.5 | Boarding Shotgun, E/Marat (+1B), Heavy Pistol, CCW; **Hacking Device (UPGRADE: Carbonite (PS=6))** |
| 7 | 27 | 0 | MULTI Rifle, E/Marat, Flash Pulse, Heavy Pistol, CCW; **FO** |
| 8 | 34 | 1.5 | HMG, E/Marat, Heavy Pistol, CCW; **NCO** |
| 9 | 28 | 0 | MULTI Rifle/Drop Bears package; **Lieutenant** |

### Optimate Agent Maximus

**December 7, 2026 profile audit:** [Army revision 7.26329.480, unit 1862, groups 1–2](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), decoded against [Human Sphere N5](https://human-sphere.com/Maximus). November 25 correction: Minimus has no independent order. No change to points, SWC or option IDs.

**ID 1862 · AVA 1 · MI · Regular · Not Impetuous · Cube 2.0** — `MOV 15-5 | CC 22 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Albedo (-3), CC Attack (-6), Courage, Dodge (+2.5 cm / +1"), Immunity (ARM), Natural Born Warrior, Number 2, Specialist Operative, Tactical Awareness, No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 48 | 1 | AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CC Weapon (PS=6); includes **Minimus** |
| 2 | 45 | 1 | Same weapons; **FTO label**, TinBot (Repeater); no Minimus |
| 3 | 48 | **+1** | Opt 1; **Lieutenant**; includes Minimus |
| 4 | 45 | **+1** | Opt 2; **Lieutenant**; no Minimus |

**Minimus MateBot (group 2, option 1):** REM, Peripheral, Hackable; `MOV 15-10 | CC 21 | BS 9 | PH 11 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 1`. Peripheral (Synchronized), CC Attack (-6), Courage, Dodge (+3), Dodge (+5 cm / +2"), Mimetism (-3); Repeater. Flash Pulse, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon. Included in options 1 and 3, no separate trooper slot or order; internal disabled option lists 6 pts, already included in the 48-point package. Actual marginal cost relative to TinBot profile is 3 pts. No Remote Presence listed.

**Maximus restriction:** only one Maximus in each Army List, including the TAG version. Agent Maximus is listed in Fireteams I (Duo only, max one); FTO options 2 and 4 are eligible, while Minimus options 1 and 3 are excluded by the Peripheral/controller rule. Number 2 applies normally when linked. The 47-point Inspiring Leadership profile shown in the cross-faction Human Sphere catalog is not present in the pinned vanilla Army data.

### K2 Auxiliars

**December 7, 2026 profile audit:** [Army revision 7.26329.480, unit 1856, group 1](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json); shared chassis and all four options checked.

**ID 1856 · AVA 1 · HI · Regular · Hackable** — `MOV 10-10 | CC 18 | BS 11 | PH 12 | WIP 13 | ARM 2 | BTS 3 | STR 1 | S 2`. Remote Presence, Courage, No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 11 | 0 | E/Marat, Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6); FTO |
| 2 | 12 | 0 | Mine Dispenser (Cybermines), Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6); FTO |
| 3 | 12 | 0 | Mine Dispenser (PARA), Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6); FTO |
| 4 | 18 | 0 | E/Marat, Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6); GizmoKit, **Parachutist, Specialist Operative, Super-Jump (Jet Propulsion)** |

Options 2 and 3 are distinct ammunition variants (weapon 176, extras 341 and 342), not duplicate profiles. The November 25 Fireteam chart permits options 1–3 as a Wildcard (maximum one) in Fireteams I Duo or Fireteams II Duo/Haris; option 4 is not FTO. No Counts-as entry for K2.

### Shukra Consultants

**ID 1128 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Biometric Visor, Counterintelligence, Courage.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 21 | 0 | Boarding Shotgun, Pistol, CCW; **Chain of Command** |
| 2 | 26 | 0 | MULTI Rifle, Nanopulser, Pistol, CCW; **Chain of Command** |

### Penthesilea

**ID 611 · AVA 1 · WB** — `MOV 20-15 | CC 23 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 2 | S 4`. Regular + Impetuous; Motorcycle; CC Attack (-6), Courage, Dodge (+5 cm), Mimetism (-3), Specialist Operative, Limited Cover, Immunity (ARM). No Fireteam access.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 2145 | 28 | 0 | AP Submachine Gun, Zapper (+1B), Smoke Grenade Launcher, Pistol, Monofilament CC Weapon |

**Verification (2026-12-08):** [November 25 Army snapshot 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 611/group 1/option 2145; weapon 175 extra 8 = +1B. Stats and cost unchanged; shared skills and weapon modifier expanded. [Tactical analysis](../../notes/factions/vAleph/units/penthesilea.md).

### Ekdromoi

**ID 603 · AVA 1 · MI** — `MOV 10-10 | CC 22 | BS 12 | PH 13 | WIP 14 | ARM 2 | BTS 0 | W 1 | S 2`. Martial Arts L3, Combat Jump, Parachutist, Stealth, Super-Jump.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 6 | 23 | 0.5 | Chain Rifle, AP Heavy Pistol, DA CCW; **Hacking Device** |
| 7 | 25 | 0 | SMG, Flash Pulse, AP Heavy Pistol, DA CCW, D-Charges; **KHD** |

### Maximus

**ID 1720 · AVA 1 · TAG · Regular · Cube 2.0 · Hackable** — `MOV 15-10 (6-4") | CC 24 | BS 14 | PH 13 | WIP 13 | ARM 6 | BTS 6 | STR 4 | S 6`. CC Attack (-6), BS Attack (SR-1), Courage, Dodge (+2"), Natural Born Warrior, Immunity (ARM), Immunity (POS), Tactical Awareness, Transmutation (Escape System-3). Equipment: ECM: Guided (-6). Not Impetuous.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 82 | 1.5 | AP HMG, E/M Carbine, Heavy Pistol, AP+DA CCW (PS=4) |
| 2 | 80 | 1 | AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CCW (PS=4) |
| 3 | 82 | 0 | Opt 1; **Lieutenant** |

**Operator Maximus — included transformation, not a selectable second trooper:** MI, Regular, Cube 2.0, Not Impetuous; `MOV 15-5 (6-2") | CC 22 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | VITA 4 | S 2`. CC Attack (-6), Courage, Dodge (+1"), Natural Born Warrior, Immunity (ARM), Specialist Operative, Tactical Awareness. Retains the corresponding main weapon (including +2B on the Thunderbolt), E/M Carbine, Heavy Pistol, AP+DA CCW **(PS=6)** and Lieutenant on option 3. No BS Attack (SR-1), Immunity (POS), or ECM in Operator form. Three accumulated Wounds trigger the [Escape System](https://infinitythewiki.com/Transmutation) at the end of the Order; shared four-Wound pool, not a fresh profile. No additional Order or troop slot.

**December 8 profile audit:** [November 25 Army snapshot, unit 1720, groups 1–2](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) and [Human Sphere](https://human-sphere.com/Maximus). TAG group skill 201 extra 305 (SR-1), skill 40 extra 23 (Dodge +2"), skill 162 extras 319/247 (ARM/POS), skill 246 extra 323 (Escape System-3); weapon 230 extra 256 (+2B), weapon 78 extras 311/303 (TAG PS=4 / Operator PS=6). The raw group-2 Thunderbolt entry confirms PS=6 melee, despite an inconsistent cross-faction catalog row. Each selectable option generates one Regular and one Tactical Order while eligible; option 3 also one Lieutenant Order. The November chart lists Operator Maximus (unit 1720) in Fireteams I (Duo only, max one); the Escape System operator is not a separately selectable member. Mixed Duos are Level 1. No points, SWC, AVA or option-ID changes. Cross-faction Inspiring Leadership is not available in the pinned Vanilla roster.

Only one Maximus may appear in an Army List, across this TAG and Optimate Agent Maximus.

### Kyra Sharma

**ID 1897 · AVA 1 · HI · Regular · Cube 2.0 · Hackable** — `MOV 15-10 (6-4") | CC 18 | BS 14 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 2 | S 2`. BS Attack (SR-1), Courage, Dodge (+2"), Immunity (ARM), Immunity (Critical), Regeneration, Tactical Awareness, Super-Jump (+3"), Super-Jump (Jet Propulsion). Equipment: MediKit (+1B).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 45 | 0 | MULTI Marksman Rifle, Light Riotstopper (+1B), WildParrot, Breaker Pistol (+1SD), PARA CCW (-6); **Paramedic**; FTO label |
| 2 | 52 | 0 | MULTI Rifle, Light Riotstopper (+1B), Akrylat-Kanone, WildParrot, Breaker Pistol (+1SD), PARA CCW (-6); **Combat Jump, Parachutist, Paramedic** |

**December 7 profile audit:** Exact shared skills, equipment and weapon modifiers confirmed against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 1897, profile group 1) and [Human Sphere profile](https://www.human-sphere.com/Kyra_Sharma). Both options generate a Regular and a Tactical Order when eligible; no standard Vanilla Fireteam. Costs, AVA and option IDs unchanged.


### Thorakitai

**ID 600 · AVA 2 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 12 | 0 | SMG, E/Mitter, Pulzar, Pistol, CCW |
| 2 | 14 | 0 | Combi Rifle, Nanopulser, Pistol, CCW |
| 6 | 13 | 0 | SMG, E/Mitter, Pulzar, Flash Pulse, Pistol, CCW; **FO** |
| 7 | 14 | 0 | SMG, E/Mitter, Pulzar, Pistol, CCW; **Paramedic/MediKit** |
| 9 | 23 | 1.5 | Feuerbach, Nanopulser, Pistol, CCW |

### Sharvara HoundBots

**ID 1899 · AVA 1 · REM · Regular · Not Impetuous · Hackable** — `MOV 15-15 | CC 22 | BS 11 | PH 12 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, CC Attack (-6), Courage, Forward Deployment (+10), Dodge (+3), Dodge (+5 cm / +2"), Natural Born Warrior, Mimetism (-3), Stealth, Super-Jump.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 17 | 0 | Light Shotgun, Heavy Riotstopper, E/Marat, DA CCW (PS=7), PARA CCW |
| 2 | 19 | 0 | Adhesive Launcher Rifle, Light Shotgun, E/Marat, DA CCW (PS=7), PARA CCW |
| 3 | 15 | 0 | Adhesive Launcher Rifle, Heavy Riotstopper, E/Marat, DA CCW (PS=7), PARA CCW |

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1899, group 1: skill 240 extra 7 (CC Attack -6), skill 84 (Courage), skill 40 extras 1 and 23 (Dodge +3 and +5 cm), weapon 11 extra 309 (DA CCW PS=7). Each option generates one Regular Order. No specialist, FTO or Lieutenant option; absent from all entries of the current vanilla Fireteam chart. Dart's bundled Sharvara K-9 is a distinct peripheral profile, not this independent REM. Costs and AVA unchanged.

### Arjuna Unit

**ID 1178 · AVA 2 · MI** — `MOV 15-5 | CC 17 | BS 13 | PH 11 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`. Tactical Awareness, Mimetism (-3), Specialist Operative, Religious Troop, Immunity (Shock), Dodge (+5); non-FTO profiles add Forward Deployment (+20). KiranBots are optional bundled peripherals.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 21 | 0 | Boarding Shotgun (+1SD), Flash Pulse (PS=5), D-Charges, Breaker Pistol, CCW; FTO label |
| 2 | 32 | 0 | Opt 1 + FD (+20) + KiranBot 1 |
| 3 | 25 | 0 | Opt 1 + FD (+20), no bot |
| 7 | 30 | 1.5 | Spitfire, D-Charges, Breaker Pistol, CCW; TinBot: Firewall (-3); FTO label |
| 8 | 42 | 1.5 | Spitfire (+1SD), D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, KiranBot 1 |
| 9 | 35 | 1.5 | Spitfire (+1SD), D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, no bot |
| 10 | 23 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; TinBot: Firewall (-3); FTO label |
| 11 | 33 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, KiranBot 1 |
| 12 | 26 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, no bot |
| 13 | 32 | 0 | Boarding-Shotgun package + FD (+20) + KiranBot 2 |
| 14 | 33 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, KiranBot 2 |
| 15 | 42 | 1.5 | Spitfire (+1SD), D-Charges, Breaker Pistol, CCW; FD (+20), no TinBot, KiranBot 2 |

**KiranBots:** `15-5 13 11 11 11 1 3 1 2`, REM/Peripheral (STR 1, S2); ECM Hacker (-3), Peripheral (Synchronized), Courage, Forward Deployment (+20), Dodge (+2.5), Mimetism (-6). KiranBot 1: E/Marat (+1B), AP Heavy Pistol, PARA CC Weapon (-6); Deployable Repeater equipment. KiranBot 2: Pulzar (+1B), Viral Mine, AP Heavy Pistol, PARA CC Weapon (-6); **no Repeater**. Each is an internal 7-point included profile, not a separate purchase or Order.

Arjuna loadouts cross-checked against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/tree/e2a8532270a039796db45bd07b1d111dc7bc8311/n5) (7.26329.480) and its weapon metadata (weapon ID 63 = Viral Mine, not equipment ID 63 = Repeater); KiranBot details also confirmed by Army screenshot provided 1 December 2026. This is a unit-specific correction, not a full roster refresh.

### Dikpala Tacbots

**ID 1898 · AVA Total · REM · Regular** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 2`. Remote Presence, Mimetism (-3), Courage, ECM: Hacker (-3).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 13 | 0 | Combi Rifle, PARA CCW (-3) |
| 2 | 21 | 1 | HMG, PARA CCW (-3) |
| 3 | 19 | 1 | MULTI Sniper Rifle, PARA CCW (-3) |
| 4 | 15 | 0 | Combi Rifle, PARA CCW (-3); **Commlink, Specialist Operative** |
| 5 | 13 | 0 | SMG, Akrylat-Kanone, PARA CCW (-3); **Repeater** |
| 6 | 15 | 0 | Combi Rifle, PARA CCW (-3); **Paramedic/MediKit** |

**December 7 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1898, group 1; ECM Hacker equipment 241 extra 6, Mimetism skill 28 extra 6, PARA CC Weapon 71 extra 6. Options 2 (HMG 21/1) and 3 (MULTI Sniper Rifle 19/1) remain unchanged. One Regular Order; no Dikpala slot in the November 25 Vanilla chart (unlike OSS). Other legal Vanilla Duos/Haris are unaffected.


### Hoplites

**December 7 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1591, group 1, base profile 1 and options 1–6; modifiers cross-checked against [Human Sphere](https://human-sphere.com/Hoplite). Costs, SWC, AVA and option IDs unchanged.

**ID 1591 · AVA 1 · HI · Regular · Veteran Troop · Not Impetuous · Cube 2.0 · Hackable** — `MOV 15-5 | CC 20 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 2`. CC Attack (-3), Dodge (+2.5 cm / +1"), Natural Born Warrior, Immunity (Enhanced), Combat Instinct, Religious Troop. All profiles have Pulzar, AP Heavy Pistol and E/M CC Weapon (PS=5).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 40 | 1.5 | HMG, Pulzar, AP Heavy Pistol, E/M CCW (PS=5) |
| 2 | 37 | 1 | Red Fury, Pulzar, AP Heavy Pistol, E/M CCW (PS=5) |
| 3 | 36 | 0 | MULTI Rifle, Pulzar, Drop Bears, AP Heavy Pistol, E/M CCW (PS=5); **Specialist Operative** |
| 4 | 39 | 0 | Same weapons as Opt 3; **Engineer**, GizmoKit (not Specialist Operative) |
| 5 | 42 | 0 | Engineer package + Armed Turret (Combi Rifle) |
| 6 | 40 | 1 | HMG package; **Lieutenant** |

All six generate one Regular Order; option 6 also generates one Lieutenant Special Order. Fireteams I (Duo), maximum one Hoplite. No same-unit partner in the chart, so mixed Duo is Level 1. Shared modifiers in raw source: skill 240 extra 6, skill 40 extra 11, skill 162 extra 315; weapon 7 extra 302. No broad roster refresh implied.


### Netrods

**ID 595 · AVA 3 · LI** — `MOV — | CC — | BS — | PH — | WIP — | ARM 0 | BTS 3 | STR 1 | S 2`. Warhorse, Religious Troop.

| Pts | SWC | Loadout / note |
|---:|---:|---|
| 6 | 0 | No weapons. **Must be deployed by Combat Jump during the Deployment Phase.** |

### Freelance Operator Samsa

**ID 1683 · AVA 1 · Regular MI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`. Infiltration, Mimetism (-3), Decoy (1), Surprise Attack (-3), Dodge (+5 cm / +1"), Super-Jump, Specialist Operative, Exrah.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 26 | 0 | Plasma Rifle, D-Charges, Pistol, CCW |

**7 December 2026 profile audit:** [November 25 Army snapshot, revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1683 / option 1; skill modifiers cross-checked against [Human Sphere N5](https://www.human-sphere.com/Samsa). Decoy (1) and Dodge (+1") were omitted or abbreviated in the previous pin; no points, SWC, AVA, attribute or loadout change.

### Riksha Tacbots

**ID 1769 · AVA 5 · REM · Regular · Hackable** — `MOV 15-5 | CC 13 | BS 13 | PH 10 | WIP 13 | ARM 3 | BTS 3 | STR 1 | S 2`. Equipment: **ECM: Hacker (-3)**. Skills: Remote Presence, Courage, **Dodge (+2")**, Mimetism (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 18 | 0 | Boarding Shotgun, Chain-colt (PS=6), PARA CC Weapon (-6) |
| 2 | 20 | 1.5 | Heavy Rocket Launcher, Light Shotgun, PARA CC Weapon (-6) |
| 3 | 24 | 1 | Red Fury, PARA CC Weapon (-6) |
| 4 | 20 | 0 | Combi Rifle, Flash Pulse, PARA CC Weapon (-6); **Forward Observer** |

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1769, group 1, options 1–4; equipment 241 extra 6, skill 40 extra 23, weapon 71 extra 7, weapon 80 extra 303; modifiers cross-checked against [Human Sphere](https://human-sphere.com/Riksha). One Regular Order per option. No changes to costs, SWC, AVA or statline. All four profiles eligible for ALEPH Fireteams I (Duo, max one Riksha) and II (Duo/Haris, max two Rikshas), without FTO restriction. See [unit analysis](../../notes/factions/vAleph/units/riksha.md).

### Dawon Tacbots

**ID 1770 · AVA 5 · REM · Regular · Hackable** — `MOV 15-10 | CC 22 | BS 11 | PH 13 | WIP 12 | ARM 1 | BTS 3 | STR 1 | S 2`. Remote Presence, Martial Arts L2, Dodge (+3), Dodge (+5 cm / +2"), Immunity (Enhanced), Dogged, Religious Troop; ECM: Hacker (-3). Non-Impetuous.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 20 | 0 | Chain Rifle (+1B), Flammenspeer, MULTI Pistol (+1B), E/M CC Weapon (PS=6) |
| 2 | 19 | 0 | Pulzar (+1B), Blitzen, MULTI Pistol (+1B), Shock CC Weapon (PS=6) |
| 3 | 20 | 0 | Boarding Shotgun, MULTI Pistol (+1B), Shock CC Weapon (PS=6) |
| 4 | 19 | 0 | Chain Rifle, Flammenspeer, MULTI Pistol (+1B), E/M CC Weapon (PS=6) |
| 5 | 18 | 0 | Pulzar, Blitzen, MULTI Pistol (+1B), Shock CC Weapon (PS=6) |

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1770, group 1, options 1–5. Equipment 241 extra 6; skill 40 extras 1 and 23, skill 162 extra 315; weapons 18/145 extra 8 on options 1/2, weapon 189 extra 8 on all options, weapons 7/10 extra 303. Options 4/5 lack the primary template Burst modifier, explaining the one-point discount. Each generates one Regular Order. All five eligible for ALEPH Fireteams II (Duo/Haris, maximum two Dawons per team); no FTO-only restriction. Statline, costs, SWC and AVA unchanged. See [unit analysis](../../notes/factions/vAleph/units/dawon.md).

### Zayin Rebots

**ID 591 · AVA 2 · REM · Regular** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor, Climbing Plus.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 24 | 1 | HMG, PARA CCW (-3) |
| 2 | 19 | 0 | Thunderbolt (+1B), PARA CCW (-3) |

### Knauf

**ID 939 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. MSV1, Mimetism (-3), Stealth, Terrain (Total), BS Attack bonuses.

| Pts | SWC | Loadout |
|---:|---:|---|
| 31 | 1.5 | MULTI Sniper Rifle, AP Heavy Pistol, CCW; Surprise Attack (-3), Decoy |

### Satrah Unit

**ID 1772 · AVA 2 · MI** — `MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Albedo (-6), Stealth, Climbing Plus.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 24 | 0 | Thunderbolt (+1B), Pulzar, Heavy Pistol, CCW |
| 4 | 24 | 0 | MULTI Marksman Rifle, Pulzar, Heavy Pistol, CCW |
| 5 | 20 | 0 | SMG, Pulzar, Cybermine, Heavy Pistol, CCW; **Hacker, KHD (UPGRADE: Firewall (-3))** |

**December 7 profile audit:** Shared Albedo (-6), option 1 Thunderbolt (+1B), and option 5 KHD UPGRADE: Firewall (-3) confirmed against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 1772, profile group 1) and [Human Sphere profile](https://www.human-sphere.com/Satrah). Costs, AVA and option IDs unchanged.

### Warcors

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular, Journalist.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW; 360º Visor |
| 2 | 3 | 0 | Same weapons; Sixth Sense instead of 360º Visor |

### Posthumans

**ID 597 · G: Jumper** — one Posthuman trooper comprises 2–3 distinct Proxy bodies (AVA 1 per chassis), all in the same Combat Group, counting as one trooper and generating one Regular Order. Mk.3 is not available. No Hidden Deployment on Mk.2.

**December 7, 2026 Army screenshot audit:** all four chassis, skills, composition note and nine options verified; points/SWC unchanged.

#### Proxy Mk.1

**LI · AVA 1 · Regular**

`MOV 10-10 | CC 13 | BS 13 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. G: Jumper, Courage, Mimetism (-3), NWI.

| Opt | Pts | SWC | Loadout / role |
|---:|---:|---:|---|
| 1 | 14 | 0.5 | Combi Rifle, Nanopulser, Pistol, CCW; **Hacking Device** |
| 2 | 13 | 0 | Combi Rifle, Nanopulser, D-Charges, Pistol, CCW; **Engineer**, GizmoKit/Deactivator |
| 3 | 13 | 0 | Combi Rifle, Nanopulser, Pistol, CCW; **Doctor**, MediKit |

#### Proxy Mk.2

**SK · AVA 1 · Regular**

`MOV 10-10 | CC 13 | BS 13 | PH 13 | WIP 15 | ARM 1 | BTS 0 | W 1 | S 2`. G: Jumper, Camouflage, Courage, Infiltration, Mimetism (-6), NWI, Stealth, Surprise Attack (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / role |
|---:|---:|---:|---|
| 1 | 26 | 1.5 | MULTI Sniper Rifle, Pistol, CCW |
| 2 | 22 | 0.5 | Boarding Shotgun, Pistol, CCW; **Hacking Device** |

#### Proxy Mk.4

**HI · AVA 1 · Regular**

`MOV 10-10 | CC 13 | BS 14 | PH 14 | WIP 15 | ARM 5 | BTS 6 | W 2 | S 2`. BS Attack (-3), Courage, G: Jumper, Immunity (AP).

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 30 | 1.5 | HMG, Nanopulser, Pistol, CCW |
| 2 | 26 | 1.5 | HRL, SMG, Nanopulser, Pistol, CCW |

#### Proxy Mk.5

**MI · AVA 1 · Regular**

`MOV 10-10 | CC 14 | BS 13 | PH 11 | WIP 15 | ARM 3 | BTS 3 | W 1 | S 2`. Courage, Forward Deployment (+10 cm / +4 inches), G: Jumper, NWI.

| Opt | Pts | SWC | Loadout / role |
|---:|---:|---:|---|
| 1 | 21 | 0.5 | Mk12, Heavy Pistol, CCW; BS Attack (+1SD) |
| 2 | 13 | 0.5 | SMG (+1B), Flash Pulse, E/M Grenades, Heavy Pistol, CCW; **FO** |

### Nagas

**ID 59 · AVA 2 · SK · Regular · Cube** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Camouflage, Infiltration, Mimetism (-3), Surprise Attack (-3), Courage, Stealth, Dogged, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 3 | 29 | 1.5 | MULTI Sniper Rifle, Nanopulser, Pistol, CCW; **BS Attack (+1SD)** |
| 4 | 25 | 0.5 | Boarding Shotgun, Nanopulser, Shock Mine, Pistol, CCW; **Minelayer** |
| 5 | 27 | 0 | AP SMG, Nanopulser, D-Charges, E/M Mine, Pistol, CCW; **Hacker, KHD** |
| 6 | 29 | 0.5 | AP SMG, Nanopulser, D-Charges, Pistol, CCW; **Hacker, Hacking Device (UPGRADE: Carbonite (+1SD)) + Deployable Repeater** |
| 7 | 25 | 0 | AP SMG, Nanopulser, Flash Pulse, D-Charges, Pistol, CCW; **FO + Deployable Repeater** |
| 8 | 26 | 0.5 | AP SMG, Nanopulser, Monofilament Mine, Pistol, CCW; **Minelayer** |

**December 8 profile audit:** Unit 59, group 1, options 3–8 are identical in the [September baseline](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/aleph/7.26246.159.json) and [November 25 snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json). Restored Courage, explicit BS Attack (+1SD) (skill 201, extra 308) and HD Carbonite (+1SD) (equipment 100, extra 383), corroborated by [Human Sphere](https://human-sphere.com/Naga). All options supply one Regular Order; no FTO or Lieutenant option and absent from the November Fireteam chart. No cost, SWC, AVA, statline or weapon changes; transcription correction only.

### Dasyus

**November 25 profile correction (overrides archived fields):** Remove Hacking Device option (33 pts), retain KHD. Boarding Shotgun 29 pts, gains Specialist Operative and Flash Pulse. Minelayer (2) 31/1; new Minelayer (1) AP SMG/Pulzar/Viral Mine 30/0.5.

**ID 587 · AVA 2 · SK · Regular** — `MOV 15-5 (6-2") | CC 16 | BS 13 | PH 12 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. BS Attack (+1SD), Camouflage, Courage, Hidden Deployment, Infiltration (ReRoll), Mimetism (-6), Surprise Attack (-3), Immunity (Shock), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2 | 29 | 0 | Boarding Shotgun, Pulzar, D-Charges, Flash Pulse, Silenced Pistol, CCW; Specialist Operative |
| 3 | 34 | 1.5 | MULTI Sniper Rifle, Pulzar, Silenced Pistol, CCW |
| 4 | 31 | 0 | AP SMG, Pulzar, D-Charges, Silenced Pistol, CCW; **KHD** |
| 6 | 29 | 0 | AP SMG, Pulzar, D-Charges, Flash Pulse, Silenced Pistol, CCW; **FO + Deployable Repeater** |
| 8 | 31 | 1 | AP SMG, Pulzar, Viral Mine, D-Charges, Silenced Pistol, CCW; **Minelayer (2)** |
| 9 | 30 | 0.5 | AP SMG, Pulzar, Viral Mine, D-Charges, Silenced Pistol, CCW; **Minelayer** |

**December 8, 2026 profile audit:** All six options and common profile verified against the [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), revision `7.26329.480`, unit 587, group 1. Shared BS Attack (+1SD) is skill 201 extra 308; Infiltration (ReRoll) skill 47 extra 277; Courage skill 84. These apply to every option, not only the sniper. No NWI or regular Hacking Device in this snapshot. One Regular Order per Dasyu, subject to Hidden Deployment order rules. No cost or AVA change. This is a unit-specific audit; overall roster remains partial.


### Parvati

**ID 1534 · AVA 1 · LI · Regular** — `MOV 15-5 (6-2") | CC 15 | BS 12 | PH 10 | WIP 15 | ARM 2 | BTS 6 | STR 2 | S 2`. Equipment: Deactivator. Skills: Remote Presence, Courage, Doctor (2W), Engineer (+3), Dodge (+3), Super-Jump.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 36 | 0 | Submachine Gun (+1B), Flash Pulse, Pistol, CC Weapon; GizmoKit, MediKit |

Exact profile and modifiers verified against the [November Army backup revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit ID 1534, faction 701, option 1), checked 2026-12-04.

### Dr. Claire Lazhari

**ID 1894 · AVA 1 · LI** — `MOV 15-5 (6-2") | CC 16 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 3 | VITA 1 | S 2`. Equipment: Albedo (-3). Skills: BS Attack (Continuous Damage), Dodge (+1"), Dodge (+3), Immunity (Enhanced), MediKit (PH=17), No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 33 | 0 | Breaker Combi Rifle, Nanopulser (+1B), Disco Baller, Viral Pistol (+1B), PARA CC Weapon (-3); **Doctor (2W)**, MediKit |
| 2 | 33 | 0 | Same weapons and equipment; **Doctor (+3)**, FTO-labelled |

Both variants appear in the Vanilla ALEPH Army roster; Claire is not listed in the November 25 Vanilla Fireteam chart.

Profile verified against user-provided Infinity Army screenshot, 2026-12-04.

### Johnny Kao

**ID 1892 · AVA 1 · MI · Regular** — `MOV 15-5 | CC 18 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 2 | S 2`. Engineer (ReRoll), Mimetism (-3), X-Visor, Deactivator (ReRoll), GizmoKit (+1B).

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 36 | 0 | Plasma Carbine, Zapper, Monofilament Mine, D-Charges, MULTI Pistol, CCW |
| 2 | 40 | 0 | MULTI Rifle, Zapper, Drop Bears (ARM=0), D-Charges, MULTI Pistol, CCW |
| 3 | 42 | 0 | MULTI Rifle, Zapper, Monofilament Mine, D-Charges, Armed Turret (Plasma Carbine), MULTI Pistol, CCW |

Shared skills/equipment and option modifiers verified against the [November Army backup revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1892, profile group 1, base profile 1, and its filters.extras: Engineer and Deactivator extra 277 (ReRoll), GizmoKit extra 8 (+1B), Drop Bears extra 380 (ARM=0), Armed Turret extra 381 (Plasma Carabine, source spelling). The Plasma Carbine turret variant is explicitly assigned in the faction profile, although the matching global weapon table does not separately enumerate it. Unit-specific reconciliation, 7 December 2026; roster status remains partial.

### Apsaras

**ID 1174 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. KHD (UPGRADE: Firewall (-3)); all options carry Deployable Repeater.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 17 | 0 | SMG, Zapper, Pistol, CCW; Hacker |
| 2 | 20 | 1 | Same; **RemDriver (CC=15, BS=13, WIP=14)** |
| 3 | 18 | 0 | Same; **TAGCom (Dodge (PH+3), GizmoKit (PH+1))** |
| 4 | 20 | 0 | Same; **Lieutenant + RemDriver (CC=15, BS=13, WIP=14)** |

**December 7 modifier audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1174: KHD equipment 145 extra 334; RemDriver skill 255 extras 280/281/282, TAGCom skill 270 extras 312/313. No change to points/SWC.


### Danavas Hackers

**ID 950 · AVA 2 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 11 | WIP 15 | ARM 1 | BTS 3 | W 1 | S 2`.

| Pts | SWC | Loadout |
|---:|---:|---|
| 22 | 0.5 | Combi Rifle, Pitcher, Breaker Pistol, CCW; **Hacking Device Plus** (Oblivion upgrade), Hacker |

### Myrmidons

**ID 588 · AVA 4 · WB · Regular · Cube 2.0** — `MOV 10-10 | CC 21 | BS 12 | PH 13 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Frenzy, Martial Arts L3, Courage, Dodge (+5 cm / +2"), Mimetism (-6), Stealth.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 23 | 0 | Combi Rifle, Nanopulser, Smoke Grenades, Pistol, AP CC Weapon (PS=5) |
| 2 | 24 | 0 | Combi Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon (PS=5) |
| 3 | 30 | 1 | Spitfire, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon (PS=5) |
| 4 | 16 | 0 | Chain Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon (PS=5) |
| 5 | 21 | 0 | Boarding Shotgun, Smoke Grenades, Pistol, DA CC Weapon (PS=5) |
| 6 | 29 | 0.5 | Combi Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon (PS=5); **Hacker, Hacking Device** |

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 588, group 1. Base skills 250/21/84/40 (extra 23)/28 (extra 7)/164; characteristics 3/20. All six options generate one Regular Order each; option 6 equipment 100 and skill 1000. No changes to AVA, points or SWC. No standard vanilla Fireteam eligibility in the November 25 chart.

### Probots

**ID 596 · AVA 2 · REM · Regular** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | STR 1 | S 4`. Remote Presence, Courage, Baggage.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 8 | 0 | PARA CCW (-3); Repeater, Deactivator |
| 2 | 14 | 0.5 | PARA CCW (-3); **EVO Hacking Device** |
| 3 | 17 | 0 | Combi Rifle, PARA CCW (-3); Repeater, **Total Reaction** |

**December 7 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 596, group 1. Base skills 235 and 84, equipment 91; PARA CC Weapon 71 extra 6. Option 1 equipment 238/63, option 2 EVO 182 and Hacker, option 3 Total Reaction 61 and Repeater 63. No change to AVA, costs or SWC. One Regular Order per model; no standard Fireteam slot in the November 25 chart.


### Sophotects

**ID 185 · AVA 2 · MI · Regular · Not Impetuous · Cube 2.0** — `MOV 15-10 | CC 13 | BS 11 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, Engineer (ReRoll -3), Doctor, No Wound Incapacitation, Immunity (Shock), Dodge (+2.5 cm / +1"), Jump (7.5 cm / 3"). Deployable Cover, GizmoKit (+1B), MediKit.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 25 | 0 | SMG, Pulzar, Flash Pulse, D-Charges, Pistol, CCW |
| 3 | 32 | 0 | Combi Rifle, Pulzar, D-Charges, Armed Turret (Combi Rifle), Pistol, CCW |
| 4 | 30 | 0 | SMG, Pulzar, D-Charges, Armed Turret (Mk12), Pistol, CCW |

Shared skills/equipment and all three options verified against the [November Army backup revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 185, profile group 1, base profile 1. Engineer extra 366 (ReRoll -3), Immunity extra 30 (Shock), Dodge extra 11 (+2.5 cm), Jump extra 372 (7.5 cm), GizmoKit extra 8 (+1B); Armed Turret weapon 226, extras 360 (Combi R.) and 362 (Mk12) respectively. Unit-specific reconciliation only; overall roster status remains partial.

### Artalis Unit

**ID 1771 · AVA 2 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. NCO, Immunity (Shock), BS Attack (SR-1), Dodge (+1"); Deactivator (ReRoll).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 27 | 0 | Combi Rifle, Light Rocket Launcher, D-Charges, AP Heavy Pistol, CCW; **Engineer**, GizmoKit |
| 2 | 23 | 0 | K1 Combi Rifle, D-Charges, AP Heavy Pistol, CCW; **Engineer**, GizmoKit |
| 3 | 23 | 0 | MULTI Rifle, D-Charges, AP Heavy Pistol, CCW; **Engineer**, GizmoKit |
| 4 | 23 | 0 | K1 Combi Rifle, D-Charges, AP Heavy Pistol, CCW; **Doctor**, MediKit |

### Garuda Tacbots

**ID 110 · AVA 2 · REM · Regular · Hackable** — `MOV 20-5 | CC 13 | BS 12 | PH 11 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 2`. Remote Presence, Courage, Mimetism (-3), Parachutist, Combat Jump, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 3 | 18 | 0 | Boarding Shotgun, Chain-colt (PS=6), PARA CCW (-3) |
| 4 | 25 | 1.5 | Spitfire, PARA CCW (-3) |
| 5 | 20 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3); **FO** |

**December 7 profile audit:** Confirmed against the [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 110, group 1, options 3–5. Shared skills 235, 84, 28 (extra 6), 33, 35, 74 (extra 304); option 5 adds skill 59 (Forward Observer). Weapon 71 extra 6 and option 3 weapon 80 extra 303 verified against metadata. One Regular Order per selected model; no FTO or Lieutenant option, no access in November 25 Vanilla ALEPH Fireteam chart. No cost, SWC or AVA changes. Garuda is a grounded REM, not a VH or Aerial trooper.

### Agêma Marksmen

**ID 602 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Courage.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 27 | 1.5 | MULTI Sniper Rifle, Breaker Pistol, CCW; Hidden Deployment, Surprise Attack (-3) |
| 3 | 27 | 1.5 | Missile Launcher (+1SD), Pulzar, Breaker Pistol, CCW; Camouflage (1 Use), Decoy (1) |

Agêma Opt 3 weapon modifier verified against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), revision `7.26329.480`, unit 602, profile group 1, option 3, weapon ID 58, extra ID 308 (+1SD). The modifier belongs to the Missile Launcher only. This is a unit-specific correction, not a full roster refresh.

### Kinnara Scoutbots

**ID 1901 · AVA 2 · REM · Regular · Hackable** — `MOV 15-5 (6-2") | CC 23 | BS 12 | PH 12 | WIP 12 | ARM 1 | BTS 3 | STR 1 | S 2`. Equipment: ECM: Hacker (-3). Skills: Martial Arts L2, Surprise Attack (-3), Courage, Dodge (+2"), Mimetism (-3), Sensor, Decoy (2), Stealth, Climbing Plus, Specialist Operative, Terrain (Total), Remote Presence.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 25 | 0.5 | Vulkan Shotgun, HFT, D-Charges, E/M Mine, Pistol, Monofilament CCW; **Infiltration, Minelayer** |
| 2 | 24 | 0 | Vulkan Shotgun, HFT, D-Charges, Eclipse Grenades, Pistol, Monofilament CCW; **Parachutist** |
| 3 | 24 | 0 | SMG, E/M Carbine, D-Charges, Eclipse Grenades, Pistol, Monofilament CCW; **Parachutist** |

**December 8 profile audit:** Unit 1901, group 1, options 1–3 are identical in the [September baseline](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/aleph/7.26246.159.json) and [November 25 snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json). Restored omitted common skills/equipment and Decoy parameter; modifiers corroborated by [Human Sphere](https://human-sphere.com/Kinnara_Scoutbots). Each option supplies one Regular Order (subject to deployment rules); no FTO or Lieutenant option, absent from November Fireteam chart. No cost, SWC, AVA, statline or weapon change; transcription correction only.

### Lamedh Rebots

**ID 593 · AVA 2 · REM · Regular** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage, Mimetism (-3), Repeater.

| Pts | SWC | Loadout |
|---:|---:|---|
| 7 | 0 | Flash Pulse, PARA CCW (-3) |

### Samekh Rebots

**ID 592 · AVA 2 · REM · Regular** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage.

| Pts | SWC | Loadout |
|---:|---:|---|
| 16 | 1.5 | Missile Launcher, PARA CCW (-3); **BS Attack (Guided)** |

**December 7 Rebot profile audit (all four chassis):** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), revision `7.26329.480`, units 590–593, group 1. Shared skills and equipment checked alongside options; all six costs/SWC, AVA2 and statlines unchanged. All generate one Regular Order, with an extra Tactical Order on Daleth option 2. Courage (shared skill 84), PARA CC Weapon (-3) (weapon 71 extra 6), and Zayin Thunderbolt (+1B) (weapon 207 extra 8) are explicit. Samekh option 1 is the Guided profile and has no Fireteam slot. Daleth options 1 and 2 are eligible for Fireteams I (Duo only, max one); Lamedh, Zayin and Samekh are not listed in the November chart. Roster-wide status remains partial.

### John Hawkwood

**December 7 profile audit:** Shared skills and weapon modifiers verified against the user-supplied Army screenshot and [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 1556, profile group 1, options 6–7). Costs and option IDs unchanged.

**ID 1556 · AVA 1 · MI · Regular** — `MOV 10-10 | CC 22 | BS 13 | PH 11 | WIP 14 | ARM 3 | BTS 6 | W 1 | S 2`. BS Attack (+1SD), Courage, Immunity (Shock), Martial Arts L1, Mimetism (-3), NWI, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 6 | 35 | 1 | K1 Sniper Rifle, Nanopulser (+1B), MULTI Pistol, DA CCW (PS=7) |
| 7 | 40 | 0 | Combi Rifle (+1B), Nanopulser (+1B), MULTI Pistol, DA CCW (PS=7); X-Visor, **Chain of Command** |

No Lieutenant options; eligible for ALEPH Fireteams II (Duo/Haris). Army's raw Opt 7 payload contains two weapon-id `0` placeholder rows; they are not treated as named weapons here.


### Asuras

**December 7 profile audit:** All three Vanilla options, shared equipment and weapon/device modifiers verified against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), revision `7.26329.480`, unit 584, profile group 1. ECM: Hacker extra 6 (-3), HD+ extra 378 (UPGRADE: Trinity (+1SD)), AP CC Weapon extra 303 (PS=6), Lieutenant extra 246 (+1 Order). Costs and option IDs unchanged; unit-specific reconciliation only.

**ID 584 · AVA 2 · HI · Regular · Cube 2.0 · Hackable · Not Impetuous** — `MOV 15-5 (6-2") | CC 20 | BS 14 | PH 14 | WIP 15 | ARM 5 | BTS 6 | VITA 2 | S 2`. MSV3, Courage, No Wound Incapacitation, ECM: Hacker (-3).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2 | 61 | 1.5 | AP Spitfire, Pulzar, MULTI Pistol, AP CC Weapon (PS=6) |
| 3 | 63 | 0.5 | MULTI Marksman Rifle, Pulzar, MULTI Pistol, AP CC Weapon (PS=6); **Hacker, Hacking Device Plus (UPGRADE: Trinity (+1SD))** |
| 5 | 65 | 1 | AP Spitfire package; **Lieutenant (+1 Order)** |

Option 5 generates one Regular Order and two Lieutenant Orders; option 3 is **not** a Lieutenant profile in Vanilla ALEPH. Eligible for ALEPH Fireteams I (Duo).

### Trisha N33

**ID 1557 · AVA 1 · LI** — `MOV 15-5 | CC 17 | BS 12 | PH 10 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Engineer, Dogged, Immunity (Shock), enhanced GizmoKit/Deactivator.

| Pts | SWC | Loadout |
|---:|---:|---|
| 24 | 0 | Breaker Combi Rifle, Pulzar, Jammer, D-Charges, Pistol, CCW |

### Hippolyta

**ID 1471 · AVA 1 · WB · Regular · Impetuous · Cube 2.0 · Non-Hackable** — `MOV 15-5 (6-2") | CC 24 | BS 13 | PH 14 | WIP 14 | ARM 3 | BTS 3 | W 2 | S 2`. Impetuous, Martial Arts L3, Berserk, Courage, Dodge (+2.5 cm/+1"), Mimetism (-6), Stealth, Super-Jump, Limited Cover.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 37 | 0 | Breaker Combi Rifle, Nanopulser, Flash Pulse, Smoke Grenades, Pistol, EXP CC Weapon (PS=4) |

**December 8 profile audit:** Unit 1471, group 1, base profile 1, option 1 are identical in the [September baseline](https://github.com/massayoshi/infinity-army-backup/blob/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/aleph/7.26246.159.json) and [November 25 snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json). Restored Courage (84), Dodge (40 extra 11), Cube 2.0 (characteristic 20) and EXP CC Weapon PS=4 (weapon 8 extra 311). One Regular Order and one optional Impetuous activation; no Specialist Operative, Lieutenant or FTO option. Not listed in either Vanilla Fireteam family or Wildcards. No change to points, SWC, AVA or statline; transcription correction only. See [unit analysis](../../notes/factions/vAleph/units/hippolyta.md).

### Dart

**ID 1130 · AVA 1 · SK · Regular · Non-Hackable** — `MOV 10-10 (4-4") | CC 16 | BS 13 | PH 13 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Equipment: Multispectral Visor L1. Skills: Camouflage, Climbing Plus, Courage, Decoy (1), Forward Deployment (+20 cm/+8"), Immunity (Shock), Mimetism (-3), No Wound Incapacitation, Specialist Operative, Stealth, Surprise Attack (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 35 | 0 | AP Submachine Gun, Viral Tactical Bow (+1SD), E/M Grenades, Pistol, CC Weapon |
| 2 | 35 | 0 | AP Submachine Gun, Viral Tactical Bow (+1SD), Shock Mine, Pistol, CC Weapon |
| 3 | 36 | 0.5 | As Opt 2; **Minelayer** |
| 4 | 42 | 0.5 | As Opt 3; **Sharvara K-9 HoundBot (Peripheral: Synchronized)** included |

**Sharvara K-9 (group 2, bundled only):** `MOV 15-10 (6-4") | CC 22 | BS 11 | PH 12 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 3`. Camouflage, CC Attack (-6), Courage, Dodge (+3), Dodge (+5 cm/+2"), Forward Deployment (+20 cm/+8"), Mimetism (-3), Natural Born Warrior, Peripheral (Synchronized), Stealth. Flash Pulse, Heavy Riotstopper, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon. No independent Regular Order or separate purchase; the 6-point cost is already included in option 4. Distinct from the independent Sharvara HoundBots entry (unit 1899); do not import its Super-Jump, Remote Presence or movement.

**December 8 profile audit:** [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), unit 1130 groups 1–2, corroborated by the [Kestrel Army screenshot transcription](../../notes/factions/kestrel/units/dart.md). Restored omitted skills and modifiers (weapon 179 extra 308 = +1SD, weapon 11 extra 309 = PS=7) and bundled K-9 profile. All four options generate one Regular Order total per selected option; only option 1 has E/M Grenades. No Lieutenant or FTO option; absent from the November vanilla Fireteam chart. No cost, SWC, AVA or statline change; transcription completion, not a balance update.

### Rudras GunBots

**ID 1197 · AVA 1 · REM · Regular** — `MOV 15-5 | CC 11 | BS 13 | PH 11 | WIP 12 | ARM 4 | BTS 6 | STR 2 | S 4`.

**Equipment:** ECM: Hacker (-3), Repeater.

**Special Skills:** BS Attack (-3), BS Attack (SR-1), Climbing Plus, Courage, Immunity (AP), Remote Presence, Tech-Recovery.

**December 7, 2026 Army screenshot audit:** chassis, equipment, skills and all three options confirmed against the supplied Vanilla ALEPH Army card. Points/SWC unchanged.

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 2 | 35 | 0 | K1 Marksman Rifle, Pulzar, Panzerfaust, Heavy Pistol, PARA CC Weapon (-3); FTO label |
| 3 | 38 | 1 | Red Fury, Pulzar, Panzerfaust (+1SD), Heavy Pistol, PARA CC Weapon (-3) |
| 4 | 37 | 1 | Red Fury, Pulzar, Panzerfaust, Heavy Pistol, PARA CC Weapon (-3); FTO label |

Rudras FTO options 2 and 4 are eligible for Fireteams I (Duo only, max one). Option 3 is not FTO and cannot link. Mixed Duos are Level 1.

### Yaksha Tacbots

**December 8, 2026 Army screenshot verification:** All four options, shared attributes, skills and equipment confirmed in the supplied Vanilla ALEPH Army screenshot, consistent with the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 1906, group 1). Costs unchanged.

**ID 1906 · AVA 2 · REM · Regular · Hackable** — `MOV 15-5 (6-2") | CC 14 | BS 13 | PH 10 | WIP 13 | ARM 4 | BTS 3 | STR 1 | S 2`. Equipment: ECM: Hacker (-3). Skills: Camouflage (1 Use), Courage, Forward Deployment (+20 cm/+8"), Mimetism (-3), Remote Presence, Surprise Attack (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 23 | 0 | AP Submachine Gun, Light Flamethrower, Mine Dispenser (Shock), PARA CC Weapon (-6) |
| 2 | 25 | 0.5 | E/M Carbine (+1SD), Light Flamethrower, MadTraps, PARA CC Weapon (-6); **Minelayer** |
| 3 | 27 | 0 | Boarding Shotgun (+1SD), Light Flamethrower, Mine Dispenser (Shock), PARA CC Weapon (-6); **Specialist Operative** |
| 4 | 31 | 1 | Red Fury, Light Flamethrower, D-Charges, PARA CC Weapon (-6); **Specialist Operative** |

### Tarkshya Interception Wing

**December 7 Army-data audit:** [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 1904, groups 1–2). November correction retained: remove Super-Jump (7.5 cm/+3"), keep Jet Propulsion; all three options +4 pts; Chain-colt replaces Chain Rifle on applicable options. Operator MOV 10-10, BS 12, PH 9, Mimetism (-3); FO and Flash Pulse lose +1SD.

**ID 1904 · AVA 1 · VH · Regular · Hackable** — `MOV 20-5 | CC — | BS 13 | PH 12 | WIP 13 | ARM 4 | BTS 6 | STR 3 | S 7`. Equipment: ECM: Hacker (-3), MSV1. Skills: Remote Presence, Aerial, BS Attack (SR-1), Courage, Dodge (-3), Mimetism (-6), No Cover, Super-Jump (Jet Propulsion), Tech-Recovery, Terrain (Total), Transmutation (Escape System -2), GizmoKit (PH=13).

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 45 | 1.5 | MULTI Red Fury, Chain-colt; bundled Tarkshya Operator |
| 2 | 42 | 0 | MULTI Marksman Rifle, AP SMG; bundled Operator |
| 3 | 38 | 0 | MULTI Marksman Rifle, Chain-colt; bundled Operator |

**Tarkshya Operator alternate state (not independently selectable):** `MOV 10-10 | CC 13 | BS 12 | PH 9 | WIP 13 | ARM 3 | BTS 3 | STR 3 | S 2`. Equipment: ECM: Hacker (-3), MSV1. Skills: Remote Presence, Courage, Mimetism (-3), Forward Observer, Super-Jump (Jet Propulsion). Shared STR track, not three fresh STR after Escape System. All options have Flash Pulse, MULTI Pistol and CC Weapon; option 1 has Red Fury and Chain-colt, option 2 Marksman Rifle and AP SMG, option 3 Marksman Rifle and Chain-colt. Raw option 1 has a duplicate CC Weapon entry, treated as one named weapon. Neither FO nor Flash Pulse has +1SD. Do not attribute FO to the vehicle or the vehicle's Aerial/No Cover/BS Attack (SR-1)/Tech-Recovery to the Operator. Army's option label spells the unit `TARKSIA`; canonical name retained.


### Pilot-X Team

**ID 1903 · AVA 1 Pilot-X + 0–2 RacerBots**.

**December 4, 2026 Army screenshot verification (Vanilla ALEPH):** Pilot-X and RacerBots chassis, equipment, skills, loadouts, costs and composition restriction verified against two Army screenshots.

**Pilot-X, the Optimate Lightspeedster · LI · AVA 1** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 6 | VITA 1 | S 2`. Equipment: Hacking Device (UPGRADE: Zero Pain). Skills: Immunity (Shock), **RemDriver (BS=13, PH=13, BTS=6)**.

| Pts | SWC | Loadout |
|---:|---:|---|
| 23 | 0.5 | E/Mitter, Flash Pulse, MULTI Pistol, PARA CC Weapon (-3); Hacker |

**RacerBot Mk-III · REM · AVA 2** — `MOV 20-10 | CC 13 | BS 11 | PH 12 | WIP 11 | ARM 0 | BTS 3 | STR 1 | S 2`. Equipment: 360º Visor, Bangbomb (+4), ECM: Hacker (-3). Skills: Courage, Dodge (+2"), No Cover, Remote Presence.

| Pts | SWC | Loadout |
|---:|---:|---|
| 8 each | 0 | Light Riotstopper, Mine Dispenser (PARA), Stun Pistol, PARA CC Weapon (-6); Deployable Repeater |

Composition note from Army: a Pilot-X Team is **1 Pilot-X and 0–2 RacerBots Mk-III**. A RacerBot cannot be taken without Pilot-X, and all members must belong to the same Combat Group.

## Lieutenant and order-control index

| Unit/profile | Control hook |
|---|---|
| Marut Opt 2 | Lieutenant + Strategos L2 |
| Deva Opts 10–12 | Lieutenant |
| Yadu Opt 9 | Lieutenant |
| Optimate Agent Maximus Opts 3–4 | Lieutenant; **+1 SWC** profile |
| Maximus Opt 3 | Lieutenant |
| Hoplite Opt 6 | Lieutenant |
| Apsara Opt 4 | Lieutenant + RemDriver |
| Asura Opt 5 | Lieutenant **(+1 Order)** |
| Shukra | Chain of Command + Counterintelligence |
| John Hawkwood Opt 7 | Chain of Command |
| Yadu Opt 8 | NCO |
| Artalis | NCO on chassis |
| Marut / Maximus / Optimate Maximus / Kyra / Arjuna | Tactical Awareness (profile/chassis as listed) |
| Apsara | RemDriver or TAGCom options |
| Pilot-X | RemDriver |

## Hacking and network index

### Hacking Devices / KHDs

- **HD+**: Danavas; Asura.
- **HD**: Deva, Yadu, Thyreos, Ekdromos, Myrmidon, Naga, Dasyu, Proxy Mk.1.
- **KHD**: Deva, Thyreos, Ekdromos, Naga, Dasyu, Satrah, Apsara.
- **EVO**: Probot.
- **Pilot-X**: Hacking Device (UPGRADE: Zero Pain) and RemDriver (BS=13, PH=13, BTS=6).

### Repeater / projection pieces

- Lamedh: Repeater.
- Daleth: Repeater + Sensor/FO.
- Probot: Repeater/Baggage or EVO.
- Rudra: Repeater.
- Dikpala: Repeater option.
- Apsara: Deployable Repeater.
- Naga: Deployable Repeater options.
- Dasyu: Deployable Repeater option.
- Pilot-X RacerBot Mk-III: Deployable Repeater.
- Danavas: Pitcher.
- K2/Arjuna/Yaksha/Kinnara and other deployable-weapon profiles add local area denial around the network.

## Airborne / deployment index

- **Combat Jump / Parachutist:** Ekdromoi, Garuda; Kyra airborne profile; Netrods (mandatory Combat Jump deployment).
- **Parachutist:** K2 airborne specialist; Kinnara options 2–3.
- **Hidden Deployment:** Dasyus; Agêma sniper profile.
- **Camouflage / midfield:** Thyreos, Nagas, Dasyus, Dart, Yaksha; Proxy Mk.2.
- **Forward Deployment:** Samsa/Infiltration, Arjuna solo profiles, Sharvara, Dart, Yaksha, Thyreos, Proxy Mk.5.

## Optional-mode units

| Unit | ID | Mode | Normal vanilla status |
|---|---:|---|---|
| Chandra Spec-Ops | 1922 | Spec-Ops | Optional mode only |
| ALEPH Team-Ops | 1936 | Team-Ops | Optional mode only |

Do not count these as ordinary matched-play Vanilla ALEPH roster entries unless that optional mode is explicitly enabled.

## Reinforcements boundary

Army links Vanilla ALEPH to Reinforcement roster ID **799**. Reinforcement-only profiles and any Reinforcement Fireteam information remain separate from this base-faction reference.

## Source-normalization notes

- `AVA 255` in the raw Dikpala profile is Army's sentinel for **AVA Total**.
- The November 25 Fireteam chart, not an FTO label alone, establishes access. Arjuna and K2 FTO are Wildcards; Rudra FTO belongs to Fireteams I; Maximus Agent belongs to Fireteams I; Kyra and Claire are not listed.
- Generic `merc-*` catalog objects with an empty `factions` array are not part of the 52-entry standard roster.
- Named mercenaries explicitly carrying faction `701` in Army data are ordinary selectable Vanilla ALEPH entries and are therefore retained.
- Maximus TAG and Optimate Agent Maximus each carry the source restriction that only one Maximus may appear in an Army List.

**Tactical and purchasing analysis:** [Vanilla ALEPH faction guide](../../notes/factions/_references/vanilla-aleph_refs.md#n53-tactical-cross-references-battle-reports-and-purchasing-audit). This file remains authoritative for roster, profiles, Fireteams, and validation.
