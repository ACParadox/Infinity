---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 202
sectorial_slug: imperial-service
sectorial_name: Imperial Service
parent_faction: Yu Jing
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Imperial Service roster, standard loadouts, canonical main Fireteam chart, reverse Fireteam index, and linked Daebak Force Reinforcement roster/Fireteam chart. Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Imperial Service

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The main Fireteam chart has now been separately verified against the November source; it is unchanged. The full roster/profile projection and Reinforcement chart have not been recertified, so status remains partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.478`.

- **Fēiquán:** Remove Super-Jump (7.5); retain Jet Propulsion. BTS 6; E/M Carbine (+1B)/Akrylat-Kanone/Pitcher 34 pts; MULTI Rifle (+1B)/Blitzen 33 pts, loses X Visor, Akrylat-Kanone (+1SD); new Spitfire/Akrylat-Kanone (+1SD) 34/1.5.
- **Sun Tze:** Surprise Attack (-3) on all options.


## Overview and provenance

Repository-native reference for **Imperial Service (ISS)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Imperial Service source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`.
- Army-derived linked Reinforcement force **Daebak Force** (`army_id: 299`) from the same pinned revision/commit.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **43-unit standard Imperial Service roster** and the complete ISS `fireteamChart` in the pinned Army source.
- Soldier of Fortune entries with empty faction lists are excluded from the base roster.
- `Guǐ Fēng Spec-Ops` and `Yu Jing Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart in this file, not from an `FTO` loadout name by itself.
- Parenthetical Army-chart comments such as `(Celestial Guard)`, `(Hsien)`, `(Zhian)`, and `(Bounty Hunter)` are treated as **Counts-as / equivalence labels**.
- Linked Reinforcement section: **Daebak Force** (`army_id: 299`). Its distinct Reinforcement roster and Fireteam chart are recorded separately below; Main and Reinforcement troopers are not merged.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Imperial Service |
| Parent faction | Yu Jing |
| Army ID | 202 |
| Rules baseline | N5.3 |
| Main roster units | 43 |
| Linked Reinforcement roster | Daebak Force (Army ID 299) |
| Main Fireteam chart | yes |
| Reinforcement Fireteam chart | yes |

## Fireteam chart limits and sectorial-level restrictions

| Constraint | Value / wording |
|---|---|
| Core | raw source `1`: maximum 1 |
| Haris | raw source `2`: maximum 2 |
| Duo | raw source `256`: InfinityDB-normalized as unlimited |
| Kuang Shi | Fireteam is automatically Cancelled if the Celestial Guard Monitor leaves the Fireteam |
| Main/Reinforcement mixing | no source exception recorded; charts are kept separate |

## Roster index

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Sun Tze | 143 | 1 | HI | Regular | — |
| Dragon Lords, Imperial Service Judges | 1868 | 1 | LI | Irregular | Celestial Guard max 1 |
| Imperial Vanguard Qiánfēng | 1871 | 2 | MI | Regular | — |
| Bayara Palace Guard | 1866 | 2 | LI | Regular | — |
| Kuang Shi | 146 | 8 | LI | Regular, Impetuous | KUANG SHI Core |
| Deva Functionaries | 109 | 3 | MI | Regular | ALEPH Support |
| Ninjas | 135 | 1 | SK | Regular | — |
| Major Lunah | 947 | 1 | LI | Regular | — |
| Lóngwáng | 1839 | 1 | TAG | Regular | Fast Attack Duo required-choice |
| Bào Troops | 166 | 5 | LI | Regular | Zhian required-choice; counts as Zhian |
| Kǎnrèn | 766 | 3 | SK | Regular | — |
| Koga Ninjas | 1867 | 2 | LI | Regular | — |
| Imperial Agents, Pheasant Rank | 148 | 3 | MI | Regular | Celestial Guard; Wu Míng; Zhian required-choice |
| Yáozăo | 161 | 2 | REM | Peripheral | — |
| Wú Míng | 129 | 5 | HI | Regular | Wú Míng native |
| Imperial Agents, Crane Rank | 151 | 3 | HI | Regular | Celestial Guard; Wú Míng; Zhian required-choice |
| Táowù | 1538 | 1 | LI | Regular | Celestial Guard max 1 |
| Miranda Ashcroft | 51 | 1 | LI | Regular | Zhian max 1; counts as Bounty Hunter |
| Sù-Jiàn | 155 | 3 | HI | Regular | Fast Attack Duo required-choice |
| Fēiquán | 1842 | 1 | VH | Regular | — |
| Hsien | 132 | 2 | HI | Regular | Zhian required-choice |
| Adil Mehmut, Crane Rank Armor | 1540 | 1 | HI | Regular | Wildcard max 1; counts as Crane Rank/Bounty Hunter |
| Xi Zhuang | 847 | 1 | LI | Regular | Wildcard max 1; counts as Celestial Guard/CSU |
| CSU | 122 | 2 | LI | Regular | Zhian required-choice |
| Wèibīng | 139 | 2 | REM | Regular | — |
| Son-Bae | 141 | 1 | REM | Regular | Wildcard max 1, FTO only |
| Hùsòng | 140 | 3 | REM | Regular | — |
| Kunai Solutions Ninjas | 1502 | 1 | SK | Regular | — |
| Authorized Bounty Hunters | 49 | 2 | LI | Regular | Zhian required-choice |
| Qíshì TAG Support Pilots | 1838 | 1 | LI | Regular | Celestial Guard max 1 |
| Rui Shi | 159 | 2 | REM | Regular | — |
| Lù Duān | 160 | 2 | REM | Regular | — |
| Shénjī Yíng | 1869 | 2 | MI | Regular | Wildcard max 2; counts as Hsien |
| Jìnwèi | 1870 | 3 | HI | Regular | Celestial Guard max 2; Zhian max 1 |
| Dikpala Tacbots | 1898 | 3 | REM | Regular | ALEPH Support required-choice |
| Chaīyì | 142 | 1 | REM | Regular | — |
| Pangguling | 162 | 2 | REM | Regular | Wildcard max 1, FTO only |
| Motorized Bounty Hunters | 1565 | 2 | LI | Irregular, Impetuous | Fast Attack Duo required-choice |
| Celestial Guard | 145 | 255 | LI | Regular | Celestial Guard native; Kuang Shi Monitor profile |
| Jīnyào Drop Unit | 1865 | 3 | REM | Regular | — |
| Warcors | 50 | 1 | LI | Irregular | — |
| Zhànyīng | 125 | 4 | LI | Regular | Wú Míng; Zhian required-choice |
| Father Lucien Sforza | 198 | 1 | MI | Regular | Zhian max 1, FTO only; counts as Bounty Hunter |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Guǐ Fēng Spec-Ops | 1914 | Spec-Ops | Celestial Guard max 1 when Spec-Ops mode is in use |
| Yu Jing Team-Ops | 1928 | Team-Ops | No ordinary ISS Fireteam row |

## Unit details

### Sun Tze

**November 25 profile correction (overrides archived fields):** Surprise Attack (-3) on all options.

**ID 143 · AVA 1 · HI** — `MOV 15-5 | CC 16 | BS 12 | PH 12 | WIP 17 | ARM 4 | BTS 6 | W 2 | S 2`. ECM: Hacker (-3), BS Attack (+1B), Counterintelligence, Immunity (Enhanced), Mimetism (-3), Decoy (2), NWI, Strategos L2.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 3 | 53 | 0 | Vulkan Shotgun, Pulzar, Flash Pulse, Breaker Pistol, CCW; Lieutenant (+1 Command Token) | — |
| 4 | 53 | 0 | Thunderbolt, Light Shotgun, Pulzar, Breaker Pistol, CCW; Lieutenant (+1 Command Token) | — |
| 5 | 53 | 0 | Vulkan Shotgun, Pulzar, Flash Pulse, Breaker Pistol, CCW; Lieutenant (+1 Order) | — |

### Dragon Lords, Imperial Service Judges

**ID 1868 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 18 | BS 10 | PH 10 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Martial Arts L1, Specialist Operative, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 5 | 0 | Nanopulser, Flash Pulse, Silenced Pistol, Monofilament CCW | Celestial Guard max 1 |

### Imperial Vanguard Qiánfēng

**ID 1871 · AVA 2 · MI** — `MOV 10-10 | CC 18 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. BS Attack (+1B), Dodge (+2.5 cm), Mimetism (-3), Specialist Operative, Stealth, Terrain (Total), Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 0 | Boarding Shotgun, Heavy Flamethrower, D-Charges, Silenced Pistol, PARA CCW (-6); Parachutist | — |
| 2 | 24 | 0 | SMG, E/Marat, D-Charges, Silenced Pistol, PARA CCW (-6); KHD, Firewall (-3), Parachutist | — |
| 3 | 26 | 0 | SMG, E/Marat, D-Charges, Silenced Pistol, PARA CCW (-6); Hacking Device, Firewall (-3), Parachutist | — |
| 4 | 27 | 0 | Light Shotgun, E/M Carbine, D-Charges, Silenced Pistol, PARA CCW (-6); Surprise Attack (-3), Hidden Deployment, Infiltration | — |
| 5 | 28 | 0 | Boarding Shotgun, Heavy Flamethrower, D-Charges, Silenced Pistol, PARA CCW (-6); Surprise Attack (-3), Hidden Deployment, Infiltration | — |
| 6 | 26 | 0 | SMG, E/Marat, Flash Pulse, D-Charges, Silenced Pistol, PARA CCW (-6); Surprise Attack (-3), Hidden Deployment, Infiltration, Forward Observer | — |

### Bayara Palace Guard

**ID 1866 · AVA 2 · LI** — `MOV 10-10 | CC 22 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 4`. 360º Visor, Biometric Visor, MSV1, Discover (ReRoll), Guard, Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Light Shotgun, Heavy Flamethrower, Disco Baller, Kobra Pistol (PS 6), PARA CCW (-9) | — |
| 2 | 19 | 0 | Light Shotgun, Heavy Flamethrower, Shock Mine, Kobra Pistol, PARA CCW (-9); Minelayer | — |
| 3 | 20 | 0 | SMG, E/Marat, Shock Mine, Kobra Pistol, PARA CCW (-9); Minelayer | — |

### Kuang Shi

**ID 146 · AVA 8 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Impetuous, Dodge (+3), No Cover, Religious Troop, Explode.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 6 | 0 | Chain Rifle, Pistol, CCW | KUANG SHI Core |
| 2 | 8 | 0 | Boarding Shotgun, Pistol, CCW | KUANG SHI Core |

**Celestial Guard Monitor group** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`; Dodge (+2.5 cm), Fireteam Master (Kuang Shi).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0.5 | Combi Rifle, Smoke Grenade Launcher, Pistol, CCW | KUANG SHI Core; exactly 1 Monitor required |

A Kuang Shi Unit is one Monitor plus up to four Kuang Shi in the same Combat Group. The Fireteam is automatically Cancelled if the Monitor leaves it.

### Deva Functionaries

**ID 109 · AVA 3 · MI** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, Number 2, NWI, Immunity (Isolated).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, Nanopulser, Pistol, CCW | ALEPH Support required-choice |
| 2 | 24 | 0 | Combi Rifle, Nanopulser, Pistol, CCW; Devabot | ALEPH Support required-choice |
| 3 | 22 | 0 | MULTI Rifle, Nanopulser, Pistol, CCW | ALEPH Support required-choice |
| 4 | 25 | 0.5 | Combi Rifle, Nanopulser, Pistol, CCW; Hacking Device | ALEPH Support required-choice |
| 5 | 20 | 0 | Boarding Shotgun, Pistol, CCW; Killer Hacking Device | ALEPH Support required-choice |
| 6 | 21 | 0 | Combi Rifle, Nanopulser, Pistol, CCW; Triangulated Fire, Sensor | ALEPH Support required-choice |
| 8 | 21 | 0 | Combi Rifle, Nanopulser, Flash Pulse, Pistol, CCW; Forward Observer | ALEPH Support required-choice |
| 9 | 29 | 1 | Spitfire, Nanopulser, Pistol, CCW; MSV2 | ALEPH Support required-choice |

**Devabot peripheral:** `MOV 15-10 | CC 13 | BS 10 | PH 10 | WIP 11 | ARM 0 | BTS 3 | W 1 | S 2`; Courage, Peripheral (Synchronized); Heavy Flamethrower, PARA CCW (-3).

### Ninjas

**ID 135 · AVA 1 · SK** — `MOV 10-10 | CC 23 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Martial Arts L3, Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+2.5 cm), Infiltration, Mimetism (-6), Stealth, Terrain (Total), Climbing Plus.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Tactical Bow (+1SD), Shock Mine, Pistol, DA CCW (PS 6) | — |
| 4 | 27 | 0 | SMG, Pistol, DA CCW (PS 6) | — |
| 6 | 33 | 0.5 | SMG, Pistol, DA CCW (PS 6); Hacking Device | — |
| 7 | 26 | 0 | Tactical Bow (+1SD), Shock Mine, Pistol, DA CCW (PS 6); Killer Hacking Device | — |
| 9 | 30 | 0.5 | Boarding Shotgun, Flash Pulse, Pistol, DA CCW (PS 6); Forward Observer | — |

### Major Lunah

**ID 947 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. MSV1, Triangulated Fire, Camouflage (1 Use), Immunity (Shock), Mimetism (-3), Stealth, Terrain (Total), Religious Troop, Surprise Attack (-3), BS Attack (SR-1).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 29 | 1.5 | Viral Sniper Rifle (+1SD), Boarding Pistol, CCW | — |

### Lóngwáng

**ID 1839 · AVA 1 · TAG** — `MOV 15-10 | CC 18 | BS 14 | PH 14 | WIP 13 | ARM 7 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), Biometric Visor, Courage, Tactical Awareness; TAG remote-presence support rules from source.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 70 | 1.5 | AP HMG, Adhesive Launcher Rifle, Light Riotstopper (+1B), PARA CCW (-6); Shàngdiào ancillary | Fast Attack required-choice max 1 |
| 2 | 68 | 1 | Mk12, Adhesive Launcher Rifle, Light Riotstopper, PARA CCW (-6); BS Attack (+1B); Shàngdiào ancillary | Fast Attack required-choice max 1 |
| 3 | 72 | 1.5 | AP HMG, Adhesive Launcher Rifle, Light Riotstopper (+1B), PARA CCW (-6); NCO; Shàngdiào ancillary | Fast Attack required-choice max 1 |

**Shàngdiào ancillary:** `MOV 15-10 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 1`; Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Peripheral (Ancillary).

### Bào Troops

**ID 166 · AVA 5 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 6 | W 1 | S 2`. Albedo (-3), Biometric Visor, MSV2, Discover (+3), Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 3 | 27 | 1.5 | MULTI Sniper Rifle, Flash Pulse, Pistol, CCW | Zhian required-choice max 3; counts as Zhian |
| 7 | 16 | 0 | Light Shotgun, Heavy Riotstopper, Flash Pulse, Pistol, CCW | Zhian required-choice max 3; counts as Zhian |
| 8 | 17 | 0 | SMG, Heavy Riotstopper, Flash Pulse, Pistol, CCW | Zhian required-choice max 3; counts as Zhian |
| 9 | 23 | 0 | Thunderbolt, Flash Pulse, Pistol, CCW; BS Attack (+1B) | Zhian required-choice max 3; counts as Zhian |

### Kǎnrèn

**ID 766 · AVA 3 · SK** — `MOV 10-10 | CC 18 | BS 13 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Surprise Attack (-3), Forward Deployment (+20), Dodge (+2.5 cm), Stealth, Terrain (Total), Mimetism (-6), Decoy (2).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 27 | 0 | Combi Rifle, D-Charges, Boarding Pistol, CCW; Killer Hacking Device | — |
| 3 | 25 | 0.5 | SMG, D-Charges, Boarding Pistol, CCW; Hacking Device, Cybermask upgrade | — |
| 4 | 26 | 0.5 | Boarding Shotgun (+1B), Shock Mine, Boarding Pistol, CCW; Minelayer | — |
| 5 | 22 | 0.5 | SMG, MadTraps, Boarding Pistol, CCW; Minelayer | — |
| 6 | 25 | 0 | Boarding Shotgun (+1B), Flash Pulse, Boarding Pistol, CCW; Forward Observer | — |

### Koga Ninjas

**ID 1867 · AVA 2 · LI** — `MOV 15-5 | CC 23 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Bangbomb (+4), Martial Arts L3, Surprise Attack (-3), Courage, Dodge (+2.5 cm), Mimetism (-3), Specialist Operative, Decoy (1), Stealth, Climbing Plus.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | E/M Carbine (+1B), Pulzar, Tactical Bow, Pistol, E/M CCW (PS 6); Camouflage, Forward Deployment (+20) | — |
| 2 | 28 | 0.5 | E/M Carbine (+1B), Pulzar, E/M Mine, Pistol, E/M CCW (PS 6); Camouflage, Forward Deployment (+20), Minelayer | — |
| 3 | 30 | 0 | E/M Carbine (+1B), Pulzar, Pistol, E/M CCW (PS 6); KHD (Carbonite), Deployable Repeater, Camouflage, Forward Deployment (+20) | — |
| 4 | 28 | 0 | E/M Carbine (+1B), Contender, Tactical Bow, Pistol, E/M CCW (PS 6); Parachutist | — |
| 5 | 25 | 0 | E/M Carbine (+1B), Pulzar, E/M Mine, Pistol, E/M CCW (PS 6); Parachutist | — |

### Imperial Agents, Pheasant Rank

**ID 148 · AVA 3 · MI** — `MOV 10-10 | CC 17 | BS 12 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Chain of Command, Strategic Deployment, Dodge (+2.5 cm), Immunity (Shock), Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 28 | 0.5 | Combi Rifle, E/Mitter, Breaker Pistol, PARA CCW (-6); Hacking Device | Celestial Guard max 1; Wú Míng max 1; Zhian required-choice max 3 |
| 3 | 26 | 0 | Combi Rifle, E/Mitter, Breaker Pistol, PARA CCW (-6); Killer Hacking Device | same |
| 4 | 27 | 0 | Combi Rifle, E/Mitter, Breaker Pistol, PARA CCW (-6); Doctor, MediKit | same |
| 5 | 23 | 0 | Boarding Shotgun, E/Mitter, MadTraps, Breaker Pistol, PARA CCW (-6); Minelayer | same |
| 6 | 28 | 1 | Red Fury, Breaker Pistol, PARA CCW (-6); Tactical Awareness | same |

### Yáozăo

**ID 161 · AVA 2 · REM · Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3); peripheral/no Order | — |

### Wú Míng

**ID 129 · AVA 5 · HI** — `MOV 10-10 | CC 17 | BS 13 | PH 12 | WIP 12 | ARM 4 | BTS 3 | W 2 | S 2`. Dodge (+2.5 cm).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 27 | 0 | MULTI Rifle, Grenade Launcher, E/M Grenade Launcher, Boarding Pistol, CCW | Wú Míng native |
| 3 | 22 | 0 | Boarding Shotgun, Boarding Pistol, CCW; TinBot Firewall (-6) | Wú Míng native |
| 4 | 33 | 1.5 | AP HMG, Boarding Pistol, CCW | Wú Míng native |
| 5 | 19 | 0 | AP SMG, E/Marat, Boarding Pistol, CCW | Wú Míng native |
| 6 | 23 | 1.5 | Heavy Rocket Launcher, E/M Carbine, Boarding Pistol, CCW | Wú Míng native |
| 9 | 22 | 0 | AP SMG, E/Mitter, Boarding Pistol, CCW | Wú Míng native |

### Imperial Agents, Crane Rank

**ID 151 · AVA 3 · HI** — `MOV 15-5 | CC 24 | BS 13 | PH 13 | WIP 14 | ARM 4 | BTS 6 | W 2 | S 2`. X Visor, Martial Arts L3, Courage, Dodge, Combat Instinct, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 49 | 1.5 | AP HMG, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5) | Celestial Guard max 1; Wú Míng max 1; Zhian required-choice max 3 |
| 2 | 47 | 1 | AP Spitfire, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5) | same |
| 3 | 41 | 0 | MULTI Rifle, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5); Triangulated Fire, Sensor | same |
| 4 | 45 | 0.5 | MULTI Rifle, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5); Hacking Device | same |
| 5 | 49 | 1 | AP HMG, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5); Lieutenant | same |
| 6 | 47 | 0 | AP Spitfire, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5); Lieutenant | same |
| 7 | 41 | +1.5 | MULTI Rifle, Pulzar (+1B), MULTI Pistol, DA CCW (PS 5); Lieutenant, Triangulated Fire, Sensor | same |

### Táowù

**ID 1538 · AVA 1 · LI** — `MOV 10-10 | CC 19 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Holomask, BS Attack (+1B), Counterintelligence, Dodge (+3), Natural Born Warrior, Immunity (Shock), Specialist Operative, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Light Shotgun, E/Marat, Flash Pulse, Viral Pistol, PARA CCW (-9) | Celestial Guard max 1 |
| 2 | 16 | 0 | Contender, Pulzar, Flash Pulse, Viral Pistol, PARA CCW (-9) | Celestial Guard max 1 |
| 3 | 21 | 0.5 | Contender, Pulzar, Flash Pulse, Viral Pistol, PARA CCW (-9); Chain of Command | Celestial Guard max 1 |

### Miranda Ashcroft

**ID 51 · AVA 1 · LI** — `MOV 10-10 | CC 19 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. CC Attack (-6), Mimetism (-6), Specialist Operative, Marksmanship, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | MULTI Rifle, PARA Mine, Boarding Pistol, Monofilament CCW | Zhian max 1; counts as Bounty Hunter |
| 2 | 25 | 0 | Boarding Shotgun, PARA Mine, Boarding Pistol, Monofilament CCW | same |
| 3 | 28 | 0 | Combi Rifle, E/Mitter (+1B), PARA Mine, Boarding Pistol, Monofilament CCW | same |

### Sù-Jiàn

**ID 155 · AVA 3 · HI** — two Transmutation forms.

**High Mobility Form:** `MOV 20-5 | CC 9 | BS 12 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 3`. Courage, Dodge (+5), NWI, Terrain (Total), Climbing Plus, Remote Presence, Transmutation.

**Combat Form:** `MOV 10-10 | CC 17 | BS 14 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 5`. Courage, NWI, Remote Presence, Transmutation, BS Attack (SR-1).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 554 | 50 | 1.5 | Spitfire, Light Flamethrower, Panzerfaust, Heavy Pistol, CCW | Fast Attack required-choice max 2 |
| 2674 | 46 | 0 | Heavy Shotgun (+1B), Light Flamethrower (+1B), Thunderbolt, Heavy Pistol, CCW | Fast Attack required-choice max 2 |

### Fēiquán

**November 25 profile correction (overrides archived fields):** Remove Super-Jump (7.5); retain Jet Propulsion. BTS 6; E/M Carbine (+1B)/Akrylat-Kanone/Pitcher 34 pts; MULTI Rifle (+1B)/Blitzen 33 pts, loses X Visor, Akrylat-Kanone (+1SD); new Spitfire/Akrylat-Kanone (+1SD) 34/1.5.

**ID 1842 · AVA 1 · VH** — `MOV 20-5 | CC — | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 2 | S 7`. Aerial, Courage, Mimetism (-6), No Cover, Sensor, Super-Jump (Jet Propulsion), Terrain (Total), Tech-recovery, GizmoKit interaction from source.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | E/M Carbine (+1B), Flash Pulse, Akrylat-Kanone, Pitcher; BS Attack (+1SD) | — |
| 2 | 27 | 0 | MULTI Rifle (+1B), Akrylat-Kanone, Blitzen; X Visor | — |

### Hsien

**ID 132 · AVA 2 · HI** — `MOV 15-5 | CC 21 | BS 14 | PH 14 | WIP 14 | ARM 4 | BTS 6 | W 2 | S 2`. MSV2, Martial Arts L1, Courage, Dodge (+2.5 cm).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 20 | 47 | 0 | MULTI Marksman Rifle, Nanopulser (+1B), Pistol, DA CCW (PS 6); TinBot Firewall (-6) | Zhian required-choice max 2 |
| 30 | 49 | 1.5 | HMG, Nanopulser (+1B), Pistol, DA CCW (PS 6) | same |
| 40 | 44 | +1 | MULTI Rifle, Nanopulser (+1B), Pistol, DA CCW (PS 6); Specialist Operative | same |
| 50 | 47 | +1 | MULTI Marksman Rifle, Nanopulser (+1B), Pistol, DA CCW (PS 6); Lieutenant | same |
| 700 | 49 | 1 | HMG, Nanopulser (+1B), Pistol, DA CCW (PS 6); Lieutenant | same |
| 701 | 51 | +1 | MULTI Marksman Rifle, Nanopulser (+1B), Pistol, DA CCW (PS 6); Lieutenant (+1 Order) | same |
| 702 | 48 | +1 | MULTI Rifle, Nanopulser (+1B), Pistol, DA CCW (PS 6); Lieutenant (+1 Order), Specialist Operative | same |

### Adil Mehmut, Crane Rank Armor

**ID 1540 · AVA 1 · HI** — `MOV 15-5 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Deactivator, X Visor, Martial Arts L3, BS Attack (Continuous Damage), Courage, Dodge (+5), Warhorse, Number 2, Specialist Operative, Sensor, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 49 | 1.5 | AP Spitfire, Nanopulser, Disco Baller, Heavy Pistol, Monofilament CCW, PARA CCW (-6) | Wildcard max 1; counts as Crane Rank/Bounty Hunter |
| 2 | 49 | 1.5 | Same; Lieutenant | same |

### Xi Zhuang

**ID 847 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Dodge (+2.5 cm), Immunity (Shock), Number 2, Forward Observer, Discover (ReRoll).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | SMG, Flash Pulse, MadTraps, Disco Baller, Heavy Pistol, PARA CCW (-6); BS Attack (+1B) | Wildcard max 1; counts as Celestial Guard/CSU |
| 2 | 21 | 0 | Combi Rifle, Light Flamethrower (+1B), Flash Pulse, MadTraps, Heavy Pistol, PARA CCW (-6); Minelayer | same |

### CSU

**ID 122 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. MetaChemistry, Sixth Sense.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Breaker Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6) | Zhian required-choice max 2 |
| 2 | 11 | 0 | Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6) | same |
| 3 | 11 | 0 | Boarding Shotgun, Adhesive Launcher Rifle (+1B), MULTI Pistol, PARA CCW (-6) | same |
| 4 | 11 | 0 | Rifle, Light Shotgun, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6); Specialist Operative | same |
| 5 | 13 | 0 | Breaker Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6); Specialist Operative | same |

### Wèibīng

**ID 139 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Deactivator, Repeater, Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | — |
| 2 | 17 | 0 | Same; Tactical Awareness | — |

### Son-Bae

**ID 141 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) | — |
| 2 | 19 | 1.5 | **Yáokòng SON-BAE FTO**; Missile Launcher (+1B), PARA CCW (-3) | Wildcard max 1 |

### Hùsòng

**ID 140 · AVA 3 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. 360º Visor, Remote Presence, Courage, Total Reaction.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Kunai Solutions Ninjas

**ID 1502 · AVA 1 · SK** — `MOV 10-10 | CC 21 | BS 12 | PH 12 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Martial Arts L3, Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+2.5 cm), Mimetism (-6), Terrain (Total), Climbing Plus, Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 1.5 | MULTI Sniper Rifle, Pistol, Shock CCW (PS 6) | — |
| 2 | 26 | 0 | Shock Marksman Rifle, Pistol, Shock CCW (PS 6); BS Attack (AP) | — |
| 3 | 25 | 0.5 | Thunderbolt, PARA Mine, Pistol, Shock CCW (PS 6); BS Attack (T2) | — |

### Authorized Bounty Hunters

**ID 49 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Booty (ReRoll), Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 12 | 0 | Boarding Shotgun, Heavy Riotstopper, Pistol, PARA CCW (-6) | Zhian required-choice max 2 |
| 3 | 19 | 0.5 | Sniper Rifle, Breaker Pistol (+1B), PARA CCW (-6) | same |
| 4 | 21 | 1 | Spitfire, Boarding Pistol, PARA CCW (-6) | same |
| 5 | 12 | 0 | SMG, Akrylat-Kanone, Breaker Pistol, PARA CCW (-6) | same |

### Qíshì TAG Support Pilots

**ID 1838 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 11 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Courage, Specialist Operative, Stealth, TAGCom.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 3 | 10 | 0 | **LÓNGWÁNG PILOT**; Adhesive Launcher Rifle, Assault Pistol, PARA CCW (-6); GizmoKit, CC Attack (+3) | Celestial Guard max 1 |

### Rui Shi

**ID 159 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 4`. Repeater, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | Spitfire, PARA CCW (-3); MSV2 | — |
| 2 | 21 | 0.5 | Red Fury, Mine Dispenser (Shock), PARA CCW (-3); MSV1 | — |

### Lù Duān

**ID 160 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 4`. Holoprojector, MSV1, Remote Presence, Surprise Attack (-3), Courage, BS Attack (+1B).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Mk12, Heavy Flamethrower, E/M Mine, PARA CCW (-3) | — |
| 2 | 20 | 0 | Thunderbolt, E/M Carbine, E/M Mine, PARA CCW (-3) | — |

### Shénjī Yíng

**ID 1869 · AVA 2 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Deactivator, GizmoKit, Engineer (WIP 14).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Combi Rifle, Akrylat-Kanone, D-Charges (PS 5), Pistol, PARA CCW (-3) | Wildcard max 2; counts as Hsien |
| 2 | 19 | 0 | Thunderbolt (AP), Light Shotgun, D-Charges (PS 5), Pistol, PARA CCW (-3) | same |
| 3 | 20 | 0 | Same as 2; Deployable Cover | same |
| 4 | 21 | 0 | Combi Rifle, Akrylat-Kanone, D-Charges (PS 5), Armed Turret (E/Mitter), Pistol, PARA CCW (-3) | same |
| 5 | 21 | 0 | Combi Rifle, Akrylat-Kanone, D-Charges (PS 5), Armed Turret (Adhesive Launcher Rifle +1B), Pistol, PARA CCW (-3) | same |

### Jìnwèi

**ID 1870 · AVA 3 · HI** — `MOV 10-10 | CC 18 | BS 12 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 2 | S 2`. BS Attack (+1B), Immunity (BTS), Sensor, Sixth Sense, Religious Troop, Remote Presence.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Adhesive Launcher Rifle, Heavy Riotstopper, Heavy Pistol, PARA CCW (-3) | Celestial Guard max 2; counts as Celestial Guard; Zhian max 1, counts as Hsien |
| 2 | 19 | 0 | Same + Akrylat-Kanone | same |
| 3 | 19 | 0 | Adhesive Launcher Rifle, Heavy Riotstopper, Heavy Pistol, PARA CCW (-3); TinBot Firewall (-3) | same |
| 4 | 23 | 0 | E/Mitter, Heavy Riotstopper, Heavy Pistol, PARA CCW (-3); Triangulated Fire | same |

### Dikpala Tacbots

**ID 1898 · AVA 3 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. ECM: Hacker (-3), Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Combi Rifle, PARA CCW (-3) | ALEPH Support required-choice max 3 |
| 2 | 21 | 1 | HMG, PARA CCW (-3) | same |
| 3 | 19 | 1 | MULTI Sniper Rifle, PARA CCW (-3) | same |
| 5 | 13 | 0 | SMG, Akrylat-Kanone, PARA CCW (-3); Repeater | same |
| 6 | 15 | 0 | Combi Rifle, PARA CCW (-3); MediKit, Paramedic | same |

### Chaīyì

**ID 142 · AVA 1 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### Pangguling

**ID 162 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | PARA CCW (-3); Deactivator, Repeater | — |
| 2 | 14 | 0.5 | PARA CCW (-3); EVO Hacking Device | — |
| 3 | 17 | 0 | Combi Rifle, PARA CCW (-3); Repeater, Total Reaction | — |
| 4 | 12 | 0 | **PANGGULING FTO**; Light Shotgun, PARA CCW (-3); Repeater | Wildcard max 1 |

### Motorized Bounty Hunters

**ID 1565 · AVA 2 · LI · Irregular, Impetuous** — `MOV 20-15 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Motorcycle, Booty (ReRoll), Limited Cover, Dodge (+5), Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Boarding Shotgun, Heavy Riotstopper, Pistol, PARA CCW (-6) | Fast Attack required-choice max 2 |
| 2 | 9 | 0 | SMG, Chain-colt (+1B), Pistol, PARA CCW (-6) | same |
| 3 | 16 | 0.5 | Red Fury, Breaker Pistol, PARA CCW (-6) | same |

### Celestial Guard

**ID 145 · AVA 255 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Dodge (+2.5 cm).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Combi Rifle, Light Riotstopper, Pistol, CCW | Celestial Guard native |
| 8 | 14 | 0.5 | SMG, Light Riotstopper, Pistol, CCW; Hacking Device | Celestial Guard native |
| 9 | 14 | 0 | Combi Rifle, Light Riotstopper, Flash Pulse, Pistol, CCW; Forward Observer | Celestial Guard native |
| 10 | 13 | 0 | Combi Rifle, Light Riotstopper, Pistol, CCW; Lieutenant | Celestial Guard native |
| 12 | 15 | 0 | Combi Rifle, Light Riotstopper, Pistol, CCW; Commlink (+1), Specialist Operative | Celestial Guard native |
| 13 | 13 | 0.5 | Combi Rifle, Smoke Grenade Launcher, Pistol, CCW | Celestial Guard native |
| 14 | 17 | 0 | MULTI Marksman Rifle, Pistol, CCW | Celestial Guard native |

The separate **Monitor** profile used by the Kuang Shi Unit/Fireteam is recorded under Kuang Shi above.

### Jīnyào Drop Unit

**ID 1865 · AVA 3 · REM** — `MOV 15-5 | CC 12 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Albedo (-3), Remote Presence, Courage, Parachutist, Combat Jump (PH 13), Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0 | Boarding Shotgun, Heavy Riotstopper, PARA Mine, PARA CCW (-3) | — |
| 2 | 24 | 1 | Red Fury, Heavy Riotstopper, PARA CCW (-3) | — |
| 3 | 18 | 0 | SMG, Adhesive Launcher Rifle, Heavy Riotstopper, PARA CCW (-3); Deployable Repeater | — |
| 4 | 19 | 0 | Same; MediKit, Paramedic | — |

### Warcors

**ID 50 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Same; Sixth Sense | — |

### Zhànyīng

**ID 125 · AVA 4 · LI** — `MOV 10-10 | CC 18 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Dodge (+2.5 cm), Immunity (BTS), Sixth Sense.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 1 | HMG, Boarding Pistol, PARA CCW (-6) | Wú Míng max 3; counts as Wu Míng; Zhian required-choice max 3, counts as Zhian |
| 2 | 23 | 1.5 | Missile Launcher, Boarding Pistol, PARA CCW (-6) | same |
| 3 | 24 | 0.5 | Breaker Combi Rifle, Pitcher, D-Charges, Boarding Pistol, PARA CCW (-6); Hacking Device (Zero Pain) | same |
| 4 | 20 | 0 | Breaker Combi Rifle, D-Charges, Flash Pulse, Boarding Pistol, PARA CCW (-6); Forward Observer | same |
| 7 | 23 | 0 | Breaker Combi Rifle, MadTraps, Boarding Pistol, PARA CCW (-6); Triangulated Fire, Minelayer, Sensor | same |
| 9 | 23 | 0 | Same weapons; Lieutenant, Triangulated Fire, Minelayer, Sensor | same |

### Father Lucien Sforza

**ID 198 · AVA 1 · MI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. X Visor, BS Attack (+1SD), Immunity (ARM), Combat Instinct, Stealth, NCO, Dogged, Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Viral Rifle, Adhesive Launcher Rifle, Nanopulser, Heavy Pistol, PARA CCW (-9); Holoprojector, Surprise Attack (-3), Forward Deployment (+10) | — |
| 2 | 23 | 0 | **SFORZA FTO**; same weapons | Zhian max 1; counts as Bounty Hunter |
| 3 | 26 | 0 | **SFORZA FTO**; same weapons; Albedo (-6) | Zhian max 1; counts as Bounty Hunter |

## Optional-mode unit details

### Guǐ Fēng Spec-Ops

**ID 1914 · optional Spec-Ops mode.** The Army document exposes both initial and enhanced Spec-Ops profile states. Its Fireteam chart row is `GUǏ FĒNG (Spec-Ops)`, max 1 in Celestial Guard Fireteams.

Standard option IDs in the pinned source: `2, 3, 4, 5, 6, 7`. Do not treat Guǐ Fēng as ordinary matched-play roster content unless Spec-Ops mode is active.

### Yu Jing Team-Ops

**ID 1928 · optional Team-Ops mode.** No ordinary Imperial Service Fireteam chart row.

## Fireteams

This section is **canonical**. The Unit → Fireteam index below is derivative.

**Main chart reverified 2026-12-11:** the complete `fireteamChart` object (including limits, row names, types, min/max, required flags, comments and slugs) is identical in Army revisions `7.26246.158` and `7.26329.478`. [November source](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/imperial-service/7.26329.478.json). See the [curated Imperial Service Fireteam library](../../notes/factions/ISS/imperial-service-fireteams.md) for current three-trooper Core defaults and leader coverage.

### Chart limits

| Type | Raw source | Meaning |
|---|---:|---|
| Core | 1 | Maximum 1 |
| Haris | 2 | Maximum 2 |
| Duo | 256 | InfinityDB-normalized meaning: unlimited |

### FT-01 — Celestial Guard Fireteams

**Types:** Core, Haris

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Celestial Guard | 145 | 1 | 5 | No | — | — | all standard CG profiles |
| Jìnwèi | 1870 | 0 | 2 | No | Celestial Guard | — | all |
| Crane Agent | 151 | 0 | 1 | No | — | — | all |
| Pheasant Imperial Agent | 148 | 0 | 1 | No | — | — | all |
| Qíshì | 1838 | 0 | 1 | No | — | — | all available ISS profile |
| Dragon Lord | 1868 | 0 | 1 | No | — | — | all |
| Táowù | 1538 | 0 | 1 | No | — | — | all |
| Guǐ Fēng | 1914 | 0 | 1 | No | Spec-Ops | Spec-Ops mode | Spec-Ops options only |

At least one Celestial Guard is required by explicit `min: 1`.

### FT-02 — Kuang Shi Fireteam

**Type:** Core  
**Observation:** “The Fireteam is automatically Cancelled if the Celestial Guard Monitor leaves the Fireteam.”

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Kuang Shi | 146 | 2 | 4 | No | — | — | Kuang Shi 1, 2 |
| Celestial Guard Monitor | 146 | 1 | 1 | No | Kuang Shi | Monitor | Monitor 1 |

### FT-03 — ALEPH Support Fireteams

**Types:** Duo, Haris

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Dikpala | 1898 | 0 | 3 | Yes | — | — | all |
| Deva | 109 | 0 | 3 | Yes | Dikpala | — | all |

The `required: true` rows form the required-choice set recorded by the source projection: a legal team needs an eligible required-choice member; it does not require both unit types simultaneously.

### FT-04 — Wu Míng Fireteams

**Types:** Duo, Haris, Core

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Wú Míng | 129 | 1 | 5 | No | — | — | all |
| Zhànyīng | 125 | 0 | 3 | No | Wu Míng | — | all |
| Pheasant Imperial Agent | 148 | 0 | 1 | No | — | — | all |
| Crane Agent | 151 | 0 | 1 | No | — | — | all |

At least one Wú Míng is required by explicit `min: 1`.

### FT-05 — Zhian (Law&Order) Fireteams

**Types:** Duo, Haris

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Bào Troop | 166 | 0 | 3 | Yes | Zhian | — | all |
| Pheasant Imperial Agent | 148 | 0 | 3 | Yes | Zhian | — | all |
| Crane Agent | 151 | 0 | 3 | Yes | Zhian | — | all |
| Bounty Hunter | 49 | 0 | 2 | Yes | — | — | all |
| Zhànyīng | 125 | 0 | 3 | Yes | Zhian | — | all |
| CSU | 122 | 0 | 2 | Yes | — | — | all |
| Hsien | 132 | 0 | 2 | Yes | — | — | all |
| Jìnwèi | 1870 | 0 | 1 | No | Hsien | — | all |
| Sforza | 198 | 0 | 1 | No | Bounty Hunter | FTO | 2, 3 |
| Miranda Ashcroft | 51 | 0 | 1 | No | Bounty Hunter | — | all |

The `required: true` rows form the source required-choice set. Jìnwèi, Sforza, and Miranda are optional additions and do not by themselves satisfy that required-choice set.

### FT-06 — Fast Attack Fireteams

**Type:** Duo

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---:|---|---|---|---|
| Sù-Jiàn | 155 | 0 | 2 | Yes | — | — | all |
| Motorized Bounty Hunter | 1565 | 0 | 2 | Yes | — | — | all |
| Lóngwáng | 1839 | 0 | 1 | Yes | — | — | all |

All three rows are in the source required-choice set; a legal Duo needs eligible required-choice members from this set.

### Wildcards

All rows below are in the chart's **Wildcards** row. Parenthetical values are Counts-as/equivalence labels.

| Wildcard | Unit ID | Max | Counts as | FTO restriction | Allowed loadout IDs |
|---|---:|---:|---|---|---|
| Shénjī | 1869 | 2 | Hsien | — | all |
| Xi Zhuang | 847 | 1 | Celestial Guard, CSU | — | all |
| Adil Mehmut | 1540 | 1 | Imperial Agent Crane Rank, Bounty Hunter | — | all |
| Son-Bae Yáokòng | 141 | 1 | — | FTO | 2 |
| Pangguling | 162 | 1 | — | FTO | 4 |

Wildcard status does not remove a Fireteam's native minimum/required-choice conditions.


## Fireteam build library — exact profiles, costs and effective Levels (N5.3)

**Composition review:** 2026-11-19. These are curated main-force builds, not all legal permutations. `L#` derives from same-unit or chart **Counts as** equivalences, not total models. Only named Core rows can form a Core; a two-member Zhian/ALEPH/Fast Attack team is not a generic ISS Duo. [Official Fireteam Levels](https://infinitythewiki.com/Fireteam_Bonuses), [creation FAQ](https://infinitythewiki.com/Fireteams_Chart).

| Fireteam / physical size | Composition: exact pinned profiles (each pts/SWC) | Total pts / SWC | FT Level | Value / matched-unit logic | Evidence status |
|---|---|---:|:---:|---|---|
| Zhian Duo (2) · **Priority · cheap MSV ARO** | Bào MULTI Sniper (opt 3) **27/1.5** + Bào Heavy Riotstopper/LSG (opt 7) **16/0** | **43 / 1.5** | **L2** | Both count as Zhian; a 2-body vision-control link | Design candidate (not a confirmed played link) |
| Zhian Duo (2) · **Played wildcard courier** | Authorized Bounty Hunter BSG (opt 2) **12/0** + Adil AP Spitfire Wildcard (opt 1) **49/1.5** | **61 / 1.5** | **L2** | Adil counts as Bounty Hunter, satisfying a required-choice Zhian member | [BR #8](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md#L311) and [BR #238](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md#L165); declared Bounty/Adil Duo family |
| ALEPH Support Duo (2) · **Priority · KHD + gun** | Deva KHD/Boarding Shotgun (opt 5) **20/0** + Dikpala HMG (opt 2) **21/1** | **41 / 1** | **L2** | Deva counts as Dikpala; no Devabot controller in this team | Design candidate (not a confirmed played link) |
| Fast Attack Duo (2) · TAG/fast escort | Lóngwáng NCO AP HMG (opt 3) **72/1.5** + Motorized Bounty Hunter BSG (opt 1) **8/0** | **80 / 1.5** | **L1** | Both belong to required-choice set, but differ in unit/equivalence | [BR #18](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md#L349); different played fast Duo architecture |
| Fast Attack Duo (2) · Double Sù-Jiàn | Sù-Jiàn Spitfire (opt 554) **50/1.5** + Sù-Jiàn Heavy Shotgun/Thunderbolt (opt 2674) **46/0** | **96 / 1.5** | **L2** | Two same-unit Remote Presence HI; high cost and hacking exposure | Design candidate (not a confirmed played link) |
| Wú Míng Haris (3) · **Priority · played E/M cyber HI** | Wú Míng AP HMG (opt 4) **33/1.5** + Wú Míng BSG/TinBot (-6) (opt 3) **22/0** + Zhànyīng HD/Zero Pain/Pitcher (opt 3) **24/0.5** | **79 / 2** | **L3** | Zhànyīng counts as Wú Míng; all three achieve Level 3 | [BR #8](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md#L311) and [BR #238](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md#L165); specific gun assignments are reconstructed options |
| Celestial Guard Haris (3) · **Priority · economic cyber/specialist** | Celestial Guard Hacker (opt 8) **14/0.5** + Celestial Guard Forward Observer (opt 9) **14/0** + Xi Zhuang Disco Baller (opt 1) **21/0** | **49 / 0.5** | **L3** | Xi Zhuang counts as Celestial Guard; at least one actual CG | Design candidate (not a confirmed played link) |
| Zhian Haris (3) · Long-range MSV/succession | Bào MULTI Sniper (opt 3) **27/1.5** + Bào Heavy Riotstopper (opt 7) **16/0** + Pheasant KHD (opt 3) **26/0** | **69 / 1.5** | **L3** | Bào/Pheasant count as Zhian; strong ARO and KHD, but fragile | Design candidate (not a confirmed played link) |
| ALEPH Support Haris (3) · **Priority · mission-capable REMs** | Deva Hacking Device (opt 4) **25/0.5** + Dikpala MULTI Sniper (opt 3) **19/1** + Dikpala Paramedic (opt 6) **15/0** | **59 / 1.5** | **L3** | Deva counts as Dikpala; no Devabot/peripheral controllers | Design candidate (not a confirmed played link) |
| Kuang Shi Core (3) · **Priority · economical 3 bodies** | Celestial Guard Monitor/Smoke GL (Monitor opt 1) **13/0.5** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** | **25 / 0.5** | **L3** | Monitor counts as Kuang Shi; exactly one Monitor and at least two Kuang Shi | [BR #8](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md#L311) and [BR #193](../../notes/battle-reports/191-200-n5-battle-report-tactical-analysis.md#L84); played three |
| Celestial Guard Core (4) · **Priority · 4-body control** | Celestial Guard Hacker (opt 8) **14/0.5** + Celestial Guard FO (opt 9) **14/0** + Jìnwèi TinBot (-3) (opt 3) **19/0** + Xi Zhuang Disco Baller (opt 1) **21/0** | **68 / 0.5** | **L4** | All four CG-equivalent; one actual CG minimum | Design candidate (not a confirmed played link) |
| Wú Míng Core (4) · **Priority · heavy 4-body lane** | Wú Míng AP HMG (opt 4) **33/1.5** + Wú Míng BSG/TinBot (-6) (opt 3) **22/0** + Wú Míng HRL/E-M Carbine (opt 6) **23/1.5** + Zhànyīng HD/Pitcher (opt 3) **24/0.5** | **102 / 3.5** | **L4** | Three Wú Míng plus one counts-as, durable but hackable | Design candidate (not a confirmed played link) |
| Kuang Shi Core (4) · 4-body order engine | Celestial Guard Monitor/Smoke GL (Monitor opt 1) **13/0.5** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** | **31 / 0.5** | **L4** | Same-unit Level 4; costs 1 Core slot | Design candidate (not a confirmed played link) |
| Kuang Shi Core (5) · **Priority · played 5-body engine** | Celestial Guard Monitor/Smoke GL (Monitor opt 1) **13/0.5** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** + Kuang Shi Chain Rifle (opt 1) **6/0** | **37 / 0.5** | **L5** | 37 points for five bodies, but Monitor's loss immediately cancels this Fireteam | [BR #238](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md#L165); played five; also [BR #18](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md#L349) probable |
| Celestial Guard Core (5) · 5-body flexible specialist brick | Celestial Guard Hacker (opt 8) **14/0.5** + Celestial Guard FO (opt 9) **14/0** + Jìnwèi TinBot (-3) (opt 3) **19/0** + Xi Zhuang Disco Baller (opt 1) **21/0** + Celestial Guard Combi Rifle (opt 1) **13/0** | **81 / 0.5** | **L5** | All five CG-equivalent; retains linked Eclipse and cybers | Design candidate (not a confirmed played link) |
| Wú Míng Core (5) · **Priority · 5-body direct fire** | Wú Míng AP HMG (opt 4) **33/1.5** + Wú Míng BSG/TinBot (-6) (opt 3) **22/0** + Wú Míng HRL (opt 6) **23/1.5** + Zhànyīng HD/Pitcher (opt 3) **24/0.5** + Wú Míng AP SMG/E-Marat (opt 5) **19/0** | **121 / 3.5** | **L5** | Four Wú Míng plus Zhànyīng counts as Wú Míng; high-cost hackable Core | Design candidate (not a confirmed played link) |

**Key N5.3 restrictions:** **1 Core, 2 Haris, unlimited Duos** where chart permits. Only **Celestial Guard, Kuang Shi, and Wú Míng** have Core rows. **Kuang Shi Core** must start with 2–4 Kuang Shi + **exactly 1 Monitor**; losing the Monitor **automatically cancels** it, stricter than the ordinary 2026 FAQ about losing an initial required member. A Celestial Guard or Wú Míng Core cannot coexist with a Kuang Shi Core. Celestial Guard and Wú Míng each require at least one **native** member, regardless of counts-as. **ALEPH Support** requires a Dikpala or Deva, and a Deva with Devabot/Peripheral controller is excluded by the general Fireteam prohibition on Peripheral controllers. **Zhian** needs at least one required-choice entry (Jìnwèi, Miranda or Sforza alone cannot anchor it). **Fast Attack** is Duo only, not an arbitrary Motorized Bounty Hunter/Wu Míng link. Wildcard Son-Bae must use **FTO opt 2**, Pangguling **FTO opt 4**; otherwise unlinked.

**Observed play:** [BR #8](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md#L311) (3-body Monitor Core and Wú Míng Haris), [BR #55](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md#L150) (2+2+3 links), [BR #193](../../notes/battle-reports/191-200-n5-battle-report-tactical-analysis.md#L84) (small-Core multiteam), and [BR #238](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md#L165) (5 Core + cyber Haris, ISS 4–1). Do **not** import the reported 'Dakini' Duo from BR #008: the pinned support family is **Dikpala/Deva**. [Tactical Awareness ISS review/update](https://www.youtube.com/watch?v=O9hgG79iu1k) and [Yu Jing N5 tactica index](https://forum.corvusbelli.com/threads/n5-recap-yu-jing-tacticas.43474/) are dated strategic discussion, not proof of the precisely reconstructed 2026 options. [Detailed battle and video analysis](../../notes/factions/imperial-service.md#battle-report-informed-army-lists-and-fireteam-ideas-n5-reports-001241).

## Unit → Fireteam access index

| Unit | Access |
|---|---|
| Sun Tze | — |
| Dragon Lords | Celestial Guard Core/Haris max 1 |
| Qiánfēng | — |
| Bayara Palace Guard | — |
| Kuang Shi | Kuang Shi Core, 2–4 plus exactly one Monitor |
| Deva | ALEPH Support Duo/Haris required-choice; counts as Dikpala |
| Ninja | — |
| Major Lunah | — |
| Lóngwáng | Fast Attack Duo required-choice max 1 |
| Bào | Zhian Duo/Haris required-choice max 3; counts as Zhian |
| Kǎnrèn | — |
| Koga Ninja | — |
| Pheasant Agent | Celestial Guard max 1; Wú Míng max 1; Zhian required-choice max 3, counts as Zhian there |
| Yáozăo | — |
| Wú Míng | Wú Míng Duo/Haris/Core native, min 1/max 5 |
| Crane Agent | Celestial Guard max 1; Wú Míng max 1; Zhian required-choice max 3, counts as Zhian there |
| Táowù | Celestial Guard max 1 |
| Miranda Ashcroft | Zhian max 1; counts as Bounty Hunter |
| Sù-Jiàn | Fast Attack Duo required-choice max 2 |
| Fēiquán | — |
| Hsien | Zhian required-choice max 2 |
| Adil Mehmut | Wildcard max 1; counts as Crane Rank/Bounty Hunter |
| Xi Zhuang | Wildcard max 1; counts as Celestial Guard/CSU |
| CSU | Zhian required-choice max 2 |
| Wèibīng | — |
| Son-Bae | Wildcard max 1, option 2 FTO only |
| Hùsòng | — |
| Kunai Ninja | — |
| Authorized Bounty Hunter | Zhian required-choice max 2 |
| Qíshì | Celestial Guard max 1 |
| Rui Shi | — |
| Lù Duān | — |
| Shénjī | Wildcard max 2; counts as Hsien |
| Jìnwèi | Celestial Guard max 2, counts as Celestial Guard; Zhian max 1, counts as Hsien |
| Dikpala | ALEPH Support Duo/Haris required-choice max 3 |
| Chaīyì | — |
| Pangguling | Wildcard max 1, option 4 FTO only |
| Motorized Bounty Hunter | Fast Attack Duo required-choice max 2 |
| Celestial Guard | Celestial Guard Core/Haris native, min 1/max 5; Monitor profile in Kuang Shi Core |
| Jīnyào | — |
| Warcor | — |
| Zhànyīng | Wú Míng max 3, counts as Wu Míng; Zhian required-choice max 3, counts as Zhian |
| Sforza | Zhian max 1, options 2/3 FTO only; counts as Bounty Hunter |
| Guǐ Fēng Spec-Ops | Celestial Guard max 1 when Spec-Ops mode is active |
| Yu Jing Team-Ops | — in ordinary ISS chart |

## Reinforcements — Daebak Force

Linked Army ID: **299**. The pinned Daebak document has a distinct Reinforcement roster and Fireteam chart. It is not merged into the main ISS chart.

### Reinforcement roster membership

| Unit | ID | AVA | Type |
|---|---:|---:|---|
| Reinf. Yáozăo | 1709 | 2 | REM |
| Reinf. Hwarang Corps | 1711 | 4 | HI |
| Reinf. Sulsa Warriors | 1712 | 2 | SK |
| Reinf. Yáoxiè Rui Shi | 1718 | 1 | REM |
| Reinf. Chief Mech-Engineer Chung-Hee Jeong | 1708 | 1 | LI |
| Reinf. Dokkaebi Cyberteam | 1715 | 2 | HI |
| Reinf. Son-Bae Yáokòng | 1717 | 1 | REM |
| Reinf. Naval Operations Group Sulyong | 1714 | 2 | MI |
| Reinf. Bìxié, the Jade Champion | 1719 | 1 | HI |
| Reinf. Jujak Regiment | 1707 | 3 | HI |
| Reinf. Wèibīng Yáokòng | 1716 | 2 | REM |
| Reinf. Sergeant So-ra Kwon | 1710 | 1 | HI |
| Reinf. Haetae Unit | 1713 | 1 | HI |

### Reinforcement Fireteam chart limits

The Daebak source `spec` block records `CORE: 0`, `HARIS: 0`, `DUO: 0`; the named Reinforcement Fireteam rows below define the available formations.

### RF-01 — Jujaks Reinforcement Fireteams

**Types:** Duo, Haris, Core

| Member | Unit ID | Min | Max | Counts as | Restriction |
|---|---:|---:|---:|---|---|
| Jujak REF. | 1707 | 1 | 3 | — | native minimum 1 |
| Hwarang REF. | 1711 | 0 | 1 | — | — |

### RF-02 — Hwarang Reinforcement Fireteams

**Types:** Duo, Haris, Core

| Member | Unit ID | Min | Max | Counts as | Restriction |
|---|---:|---:|---:|---|---|
| Hwarang REF. | 1711 | 1 | 4 | — | native minimum 1 |
| Sulsa Warrior REF. | 1712 | 0 | 2 | Hwarang | — |
| Haetae REF. | 1713 | 0 | 1 | — | — |
| Bìxié REF. | 1719 | 0 | 1 | — | — |

### Reinforcement Wildcards

| Wildcard | Unit ID | Max | Counts as | FTO restriction |
|---|---:|---:|---|---|
| Sulyong REF. | 1714 | 2 | — | — |
| Wèibīng Yáokòng REF. | 1716 | 2 | — | — |
| Son-Bae Yáokòng REF. | 1717 | 1 | — | FTO; option 3 |
| Dokkaebi REF. | 1715 | 1 | — | — |
| Chief Jeong REF. | 1708 | 1 | — | — |
| So-ra Kwon REF. | 1710 | 1 | Jujaks | — |

### Reinforcement units without chart access

- Reinf. Yáozăo — servant peripheral; no Fireteam row.
- Reinf. Yáoxiè Rui Shi — no Fireteam row.

## Validation and maintenance

- Standard ISS roster represented: **43 units**.
- Optional-mode hooks: **Guǐ Fēng Spec-Ops** and **Yu Jing Team-Ops**.
- Canonical main Fireteam rows represented: **Celestial Guard, Kuang Shi, ALEPH Support, Wu Míng, Zhian (Law&Order), Fast Attack, Wildcards**.
- Main limits preserved: `CORE 1`, `HARIS 2`, raw `DUO 256` = InfinityDB `unlimited`.
- Parenthetical source comments are stored as Counts-as/equivalence labels.
- FTO restrictions are applied only where the Fireteam member/Wildcard row contains an FTO marker.
- Sforza is restricted to options **2/3** in Zhian because the source row is `FTO (Bounty Hunter)`.
- Son-Bae Wildcard access is restricted to option **2** (`Yáokòng SON-BAE FTO`).
- Pangguling Wildcard access is restricted to option **4** (`PANGGULING FTO`).
- Linked Reinforcement force **Daebak Force** is represented separately with its distinct roster and Fireteam chart.
- Reinforcement chart rows represented: **Jujaks Reinforcement, Hwarang Reinforcement, Reinforcement Wildcards**.
- Main and Reinforcement Fireteams are deliberately not merged.

### Refresh rule

When a newer Army source revision or InfinityDB normalization supersedes the provenance above, set `status: stale` until roster/profile/Fireteam changes are reconciled. Do not silently mix newer live values into this file without updating the provenance block.

**Tactical and purchasing analysis:** [Imperial Service faction notes](../../notes/factions/imperial-service.md). The roster, profiles, Fireteams and validation above remain authoritative.
