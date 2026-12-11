---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 601
sectorial_slug: combined-army
sectorial_name: Vanilla Combined Army
parent_faction: Combined Army
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Complete standard Vanilla Combined Army roster, standard loadouts/profile states, canonical vanilla Fireteam chart, reverse Fireteam index, optional-mode hooks, and linked Reinforcement army. Generic Soldier of Fortune catalog entries are excluded."
---

# Vanilla Combined Army

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479` (initial release).

- **Aïda Swanson:** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).


## Overview and provenance

Repository-native reference for **Vanilla Combined Army** (`army_id: 601`). This file uses the sectorial-reference schema even though Combined Army is the parent vanilla faction rather than a sectorial.

Sources used:

- Army-derived Combined Army source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`, path `n5/combined-army/7.26246.158.json`.
- Army source blob `b93bf73c1e3a09f81ea883e9440b6915865eb3e6`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- The ordinary matched-play roster contains **52 standard logical units** in Army roster order.
- `Nexus-7 Spec-Ops`, `Treitak Spec-Ops`, and `Combined Army Team-Ops` are optional-mode records, not ordinary matched-play roster entries.
- Generic Soldier of Fortune / mercenary-catalog entries with `factions: []` are excluded. Faction-listed Armand, Krakot Renegades, Libertos, and Aïda Swanson are standard vanilla Combined Army entries and are included.
- Vanilla Combined Army has a source-defined Fireteam chart: **no Core, maximum 1 Haris, maximum 2 Duos**.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- Rindak joins the Morat Fireteam only through **RINDAK FTO option 1**.
- Umbra Legate Wildcard access is explicitly marked `FTO` by the chart and therefore uses only the FTO-labelled vanilla profiles: options **3, 4, 5, 6, and 9**.
- Aïda Swanson has an FTO-labelled profile but no vanilla Combined Army Fireteam-chart row; that label alone does not grant Fireteam access.
- The source includes a `--` / `Spec-Ops` placeholder in Combined Army and Overdron Fireteams. It is retained as an optional-mode hook and is not assigned to a particular optional record by inference.
- Fraacta-like transformation logic is not present in this vanilla roster, but several included logical units have alternate states: Armand has active/inactive Symbiont Armor states; Seed-Soldiers have Seed-Embryo/developed states; Sartroids have connected/autonomous states.
- Sphinx includes a Scindron ancillary Remote. Caskuda, Avatar, and Overdron include Staldron ancillary Remotes. Bit includes one KISS! peripheral variant according to loadout. These are parent/peripheral relationships, not extra roster units.
- The pinned source links standard Ko Dali and Sheskiin to their Reinforcement counterparts. Reinforcement army **699** is kept separate from the standard roster and Fireteam chart.

## Sectorial summary

| Field | Value |
|---|---|
| Faction | Vanilla Combined Army |
| Parent faction | Combined Army |
| Army ID | 601 |
| Rules baseline | N5.3 |
| Standard roster units | 52 |
| Optional-mode records | 3 |
| Linked Reinforcement army | 699 |
| Main Fireteam chart | yes |

## Fireteam chart limits and faction-level restrictions

Current army-wide limits: **Core 0; Haris 1; Duo 2**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order / state | Vanilla Fireteam access |
|---|---:|---:|---|---|---|
| The Shrouded | 501 | 2 | SK | Regular | — |
| Rasyat Diplomatic Division | 519 | 1 | MI | Regular | — |
| Rindak Emergency Brigade | 1575 | 1 | HI | Regular | Morat Duo/Haris max 1, FTO opt 1 only |
| Shasvastii Noctifers | 516 | 1 | LI | Regular | — |
| WCD Vector Operators | 1763 | 1 | MI | Regular | Combined Army Duo/Haris max 1 |
| M-Drones | 508 | 2 | REM | Regular; one profile + Tactical Awareness | — |
| T-Drones | 510 | 1 | REM | Regular | — |
| Glyph Warcors | 1873 | 1 | LI | Irregular | — |
| The Anathematics | 523 | 1 | HI | Regular | — |
| Umbra Legates | 495 | 1 | MI | Regular + Tactical Awareness | Wildcard max 1, FTO opts only |
| Ímetron | 527 | 2 | LI | Regular | — |
| Sphinx | 524 | 1 | TAG | Regular + Tactical Awareness | — |
| Caskuda | 1624 | 1 | TAG | Regular + Tactical Awareness | — |
| Yaogat Strike Infantry | 518 | 3 | MI | Regular | Morat Duo/Haris max 3 |
| Speculo Killers | 503 | 1 | SK | Regular | — |
| Unidron Batroids | 493 | Total | REM | Regular | Combined Army Duo/Haris max 3 |
| Med-Tech Obsidon Medchanoid | 507 | 1 | LI | Regular | — |
| Slave Drones | 526 | 2 | REM | Peripheral; no own Order | — |
| E-Drones | 741 | 2 | REM | Regular | — |
| Ikadron Batroids | 532 | 2 | REM | Regular | — |
| Victor Messer | 1299 | 1 | LI | Regular | Wildcard max 1 |
| Morat Vanguard Infantry | 492 | 4 | LI | Regular | Morat Duo/Haris max 3 |
| Avatar | 500 | 1 | TAG | Regular + Tactical Awareness | — |
| Special Operative Ko Dali | 1516 | 1 | MI | Regular | — |
| Dāturazi Witch-Soldiers | 504 | 4 | WB | Regular + Impetuous | — |
| Sartroids: Ranters | 1885 | 1 | REM | Peripheral (Cyberplug); no own Order | — |
| Armand ‘Le Muet’ | 680 | 1 | MI/LI | Regular; Transmutation | — |
| Greif Operators | 1298 | 1 | SK | Regular | — |
| Krakot Renegades | 756 | 2 | LI | Regular + Impetuous | — |
| Caliban | 528 | 2 | LI | Regular | — |
| R-Drones | 511 | 1 | REM | Regular | — |
| Sartroids: Puzzlers | 1886 | 1 | REM | Peripheral (Cyberplug); no own Order | — |
| Malignos | 502 | 2 | SK | Regular | — |
| The Hungries: Gakis | 505 | Total | WB | Irregular + Impetuous | — |
| The Hungries: Pretas | 506 | Total | WB | Irregular + Impetuous | — |
| Libertos Freedom Fighters | 1275 | 1 | LI | Irregular | — |
| WCD Base Operators | 1765 | 2 | MI | Regular | Combined Army Duo/Haris max 2 |
| WCD Void Operators | 1764 | 2 | MI | Regular | Combined Army Duo/Haris max 2 |
| The Charontids | 498 | 1 | HI | Regular | — |
| Rodok | 497 | 3 | MI | Regular | Morat Duo/Haris max 3 |
| Achilles | 1863 | 1 | HI | Regular | — |
| Mentor | 1292 | 1 | LI | Regular | — |
| Dartok Cybercombat Team | 1572 | 1 | LI | Regular | Morat Duo/Haris max 1 |
| Nourkias | 1513 | 1 | LI | Regular | Combined Army Duo/Haris max 1; Overdron Duo max 1 |
| Shasvastii Seed-Soldiers | 512 | 2 | LI | Regular; transformation state | — |
| Aïda Swanson | 1160 | 1 | LI | Regular | —; FTO label alone grants none |
| Bit & KISS! | 965 | 1 | LI + REM peripheral | Regular | — |
| Overdron Batroids | 785 | 1 | TAG | Regular + Tactical Awareness | Overdron Duo: exactly 1 Overdron base member |
| EXOs, Exrah Executive Officers | 1766 | 1 | MI | Regular | Combined Army Duo/Haris max 1 |
| Q-Drones | 509 | 1 | REM | Regular | — |
| Cadmus-Naish Agent Sheskiin | 533 | 1 | LI | Regular | — |
| Nexus Operatives | 783 | 2 | MI | Regular | Combined Army Duo/Haris max 2; Overdron Duo max 1 |

### Optional-mode records

| Unit | ID | Mode | Ordinary roster? | Fireteam relevance |
|---|---:|---|---|---|
| Nexus-7 Spec-Ops | 1918 | Spec-Ops | No | Source has a generic `--` / `Spec-Ops` hook; identity not inferred |
| Treitak Spec-Ops | 1919 | Spec-Ops | No | Source has a generic `--` / `Spec-Ops` hook; identity not inferred |
| Combined Army Team-Ops | 1932 | Team-Ops | No | No specific ordinary-row identity inferred from the `--` placeholder |

## Unit details

### The Shrouded

**ID 501 · AVA 2 · SK** — `MOV 10-10 | CC 14 | BS 12 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Mimetism (-3), Infiltration, Terrain (Total), Regeneration, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 20 | 0 | Boarding Shotgun, Shock Mine, Pistol, CCW | — |
| 3 | 24 | 1.5 | MULTI Sniper Rifle, Pistol, CCW | — |
| 4 | 28 | 0.5 | Combi Rifle, Shock Mine, Pistol, CCW; Hacking Device, Hacker | — |
| 5 | 24 | 0 | Combi Rifle, Flash Pulse, Shock Mine, Pistol, CCW; Forward Observer | — |
| 6 | 24 | 0.5 | Combi Rifle, Shock Mine, Pistol, CCW; Minelayer | — |
| 7 | 21 | 0.5 | Boarding Shotgun, Pistol, CCW; Dazer, Minelayer | — |
| 9 | 26 | 0 | Combi Rifle, Shock Mine, Pistol, CCW; Killer Hacking Device, Hacker | — |

### Rasyat Diplomatic Division

**ID 519 · AVA 1 · MI** — `MOV 10-10 | CC 21 | BS 12 | PH 13 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Martial Arts L2, Natural Born Warrior, Parachutist (Deployment Zone), Combat Jump, Stealth, Warhorse, Religious Troop, Dodge (+2.5), Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 25 | 0 | Boarding Shotgun, D-Charges, Eclipse Grenades, Heavy Pistol, DA CCW (PS 5) | — |
| 3 | 34 | 1.5 | Spitfire, D-Charges, Eclipse Grenades, Heavy Pistol, DA CCW (PS 5) | — |
| 4 | 31 | 0 | Combi Rifle, E/M Carbine, D-Charges, Eclipse Grenades, Heavy Pistol, DA CCW (PS 5) | — |

### Rindak Emergency Brigade

**ID 1575 · AVA 1 · HI** — `MOV 15-5 | CC 16 | BS 12 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Hackable, structure profile; MediKit (+1B), Sensor, No Wound Incapacitation, Climbing Plus, Religious Troop, Warhorse and source Dodge modifiers.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | **RINDAK FTO**; SMG, Adhesive Launcher Rifle, Flash Pulse (+1B), Heavy Pistol, PARA CCW; Paramedic | Morat max 1; exact FTO profile |
| 2 | 32 | 0 | Vulkan Shotgun, E/Mitter, Heavy Pistol, PARA CCW; Paramedic, Forward Deployment (+20) | — |
| 3 | 33 | 0 | MULTI Rifle (+1B), Blitzen, Heavy Pistol, PARA CCW; Paramedic, Forward Deployment (+20) | — |
| 4 | 26 | 0 | SMG, Adhesive Launcher Rifle, Flash Pulse (+1B), Heavy Pistol, PARA CCW; Paramedic, Forward Deployment (+20) | — |
| 5 | 32 | 0.5 | Vulkan Shotgun, Blitzen (+1B), Shock Mine, Heavy Pistol, PARA CCW; Paramedic, Forward Deployment (+20), Minelayer | — |

### Shasvastii Noctifers

**ID 516 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. X-Visor; Shasvastii, Surprise Attack (-3), Camouflage, Hidden Deployment, Mimetism (-6), Stealth, Dogged, Courage.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2 | 29 | 1 | Spitfire, Breaker Pistol, CCW |
| 3 | 30 | 1.5 | Missile Launcher, Assault Pistol, CCW |
| 6 | 31 | 1.5 | Spitfire, Breaker Pistol, CCW; Forward Deployment (+10) |

### WCD Vector Operators

**ID 1763 · AVA 1 · MI** — `MOV 15-5 | CC 14 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`. MSV2, Courage, Dodge (+2.5), Exrah, Mimetism (-3), Terrain (Total), Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun, D-Charges, Shock Mine, Pistol, CCW | Combined Army max 1 |
| 2 | 24 | 0.5 | MULTI Marksman Rifle, Pistol, CCW | same |
| 3 | 26 | 1.5 | Spitfire, Pistol, CCW | same |
| 4 | 29 | 1.5 | Plasma Sniper Rifle, Pistol, CCW | same |

### M-Drones

**ID 508 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Deactivator, Repeater; Remote Presence, Triangulated Fire, Courage, Forward Observer, Terrain (Total), Sensor.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 15 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) |
| 3 | 18 | 0 | Same; Tactical Awareness |

### T-Drones

**ID 510 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) |

### Glyph Warcors, Ur Hegemony Journalists

**ID 1873 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular; Journalist and Dodge (+3).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 4 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor |
| 2 | 4 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense |

### The Anathematics

**ID 523 · AVA 1 · HI** — `MOV 15-5 | CC 19 | BS 13 | PH 13 | WIP 16 | ARM 5 | BTS 6 | W 2 | S 6`. Surprise Attack (-3), Camouflage, Mnemonica, Mimetism (-6), Stealth, No Wound Incapacitation, Courage, Dodge (+5).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 3 | 73 | 0.5 | Plasma Rifle, Sepsitor, Pulzar (+1B), AP Heavy Pistol, Monofilament CCW (-3); Hidden Deployment |
| 4 | 72 | 0.5 | Plasma Rifle, Pulzar, AP Heavy Pistol, Monofilament CCW (-3); Hacking Device with Trinity (+1B), Hacker, Hidden Deployment |
| 5 | 75 | 0 | Lieutenant (+1 Command Token); loadout as opt 3 |
| 6 | 70 | 0.5 | Lieutenant; Hacking Device with Trinity (+1B), loadout as opt 4 |
| 7 | 74 | 0.5 | Lieutenant (+1 Command Token); Hacking Device with Trinity (+1B), loadout as opt 4 |

### Umbra Legates

**ID 495 · AVA 1 · MI** — `MOV 15-5 | CC 22 | BS 13 | PH 12 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Regular + Tactical Awareness; Courage, Dodge (+2.5), Mimetism (-3), No Wound Incapacitation, Stealth, Immunity (Shock), Martial Arts L3.

| Opt | Pts | SWC | Label / loadout | Wildcard? |
|---:|---:|---:|---|---|
| 1 | 36 | 0 | UMBRA LEGATE; Vulkan Shotgun (+1B), Zapper, Flash Pulse, Pistol, DA CCW (PS 5); Forward Deployment (+20) | no |
| 2 | 41 | 1.5 | UMBRA LEGATE; Spitfire, Zapper, Flash Pulse, Pistol, DA CCW; Forward Deployment (+20) | no |
| 3 | 33 | 0 | **UMBRA LEGATE FTO**; K1 Combi Rifle, Zapper, Flash Pulse, Pistol, DA CCW | yes |
| 4 | 37 | 1.5 | **UMBRA LEGATE FTO**; Spitfire, Zapper, Flash Pulse, Pistol, DA CCW | yes |
| 5 | 38 | 0 | **UMBRA LEGATE FTO**; K1 Combi Rifle, Zapper, D-Charges, Flash Pulse, Pistol, DA CCW; Chain of Command | yes |
| 6 | 38 | 0.5 | **UMBRA LEGATE FTO**; K1 Combi Rifle, Zapper, D-Charges, Flash Pulse, Pitcher, Pistol, DA CCW; Hacking Device Plus, Hacker | yes |
| 7 | 42 | 0.5 | UMBRA LEGATE; Vulkan Shotgun (+1B), Zapper, Flash Pulse, Pistol, DA CCW; Hacking Device Plus, Deployable Repeater, Hacker, Forward Deployment (+20) | no |
| 9 | 37 | 1.5 | **UMBRA LEGATE FTO** Lieutenant; Spitfire, Zapper, Flash Pulse, Pistol, DA CCW | yes |

### Ímetron

**ID 527 · AVA 2** — `MOV — | CC — | BS — | PH — | WIP — | ARM 0 | BTS 3 | W 1 | S 2`. Must deploy by Combat Jump during the Deployment Phase. Warhorse, Combat Jump (PH=12), Religious Troop.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 6 | 0 | No weapons; contributes a Regular Order |

### Sphinx

**ID 524 · AVA 1 · TAG** — `MOV 15-15 | CC 20 | BS 14 | PH 15 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), Mimetism (-6), Camouflage, Hidden Deployment, Courage, Tactical Awareness, Climbing Plus, Remote Presence and source TAG skills.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 93 | 2 | Spitfire, Heavy Flamethrower (+1B), DA CCW (PS 5); includes Scindron ancillary Remote; Regular + Tactical Awareness |

### Caskuda

**ID 1624 · AVA 1 · TAG** — `MOV 15-10 | CC 18 | BS 14 | PH 16 | WIP 12 | ARM 7 | BTS 6 | W 3 | S 7`. ECM: Guided (-6), Remote Presence, Courage, Combat Jump, Tactical Awareness, source BS Attack and landing/explosion modifiers.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 64 | 1 | MULTI Rifle, Chain Rifle, E/M CCW (PS 4); includes Staldron ancillary Remote; Regular + Tactical Awareness |

### Yaogat Strike Infantry

**ID 518 · AVA 3 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. MSV2, Number 2, Religious Troop, Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Combi Rifle, Panzerfaust, Heavy Pistol, CCW | Morat max 3 |
| 2 | 21 | 0 | Boarding Shotgun, Panzerfaust, Heavy Pistol, CCW | same |
| 3 | 32 | 1.5 | MULTI Sniper Rifle (+1B), Heavy Pistol, CCW | same |
| 5 | 29 | 1.5 | Spitfire, Heavy Pistol, CCW | same |
| 6 | 29 | 0.5 | Combi Rifle, Panzerfaust, Heavy Pistol, CCW; Hacking Device, Hacker | same |

### Speculo Killers

**ID 503 · AVA 1 · SK** — `MOV 10-10 | CC 22 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Martial Arts L3, Impersonation, Surprise Attack (-3), Courage, Dodge (+2.5), Regeneration, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 29 | 1 | Combi Rifle, Nanopulser, Smoke Grenades, Silenced Pistol, Monofilament CCW |
| 2 | 26 | 1 | Boarding Shotgun, Nanopulser, Smoke Grenades, Silenced Pistol, Monofilament CCW |

### Unidron Batroids

**ID 493 · AVA Total · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 12 | ARM 1 | BTS 6 | W 1 | S 2`. Remote Presence, Courage, Dogged, Discover (+3), Dodge (+2.5).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Plasma Carbine, Pistol, PARA CCW (-3) | Combined Army max 3 |
| 2 | 14 | 0 | K1 Combi Rifle, Pistol, PARA CCW (-3) | same |
| 3 | 15 | 0.5 | K1 Combi Rifle, Pistol, PARA CCW (-3); TinBot: Firewall (-3) | same |
| 4 | 24 | 1.5 | Plasma Sniper Rifle, Pistol, PARA CCW (-3) | same |
| 5 | 20 | 1.5 | Missile Launcher, Light Shotgun, Pistol, PARA CCW (-3) | same |
| 6 | 18 | 1 | Spitfire, Pistol, PARA CCW (-3) | same |
| 7 | 15 | 0 | Plasma Carbine, Flash Pulse, Pistol, PARA CCW (-3); Forward Observer | same |
| 8 | 16 | 0 | Plasma Carbine, Pistol, PARA CCW (-3); Commlink, Specialist Operative | same |

### Med-Tech Obsidon Medchanoid

**ID 507 · AVA 1 · LI** — `MOV 15-10 | CC 16 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 3`. Deactivator, GizmoKit, MediKit; Engineer, Doctor.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 21 | 0 | Combi Rifle, Zapper, D-Charges, Pistol, CCW |
| 3 | 22 | 0 | Same; Deployable Cover |
| 4 | 24 | 0 | Base weapons + Armed Turret (Combi Rifle) |
| 5 | 25 | 0 | Base weapons + Armed Turret (Marksman Rifle) |
| 6 | 24 | 0 | Base weapons + Cyberplug |

### Slave Drones

**ID 526 · AVA 2 · REM** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3); no Order of its own.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 3 | 0 | PARA CCW (-3) |

### E-Drones

**ID 741 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. EVO Hacking Device, Remote Presence, Courage, Hacker, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 17 | 0.5 | Combi Rifle, PARA CCW (-3) |

### Ikadron Batroids

**ID 532 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Baggage, Repeater; Remote Presence, Courage, Discover (+3), Dodge (+2.5), Dogged.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 11 | 0 | Light Flamethrower (+1B), Pistol, PARA CCW (-3) |

### Victor Messer

**ID 1299 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 12 | PH 10 | WIP 14 | ARM 0 | BTS 3 | W 2 | S 2`. Nanoscreen; Hacking Device Plus with source upgrades, Shasvastii, Stealth, No Cover, Technorganic and source GizmoKit/MediKit modifiers.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0.5 | MULTI Rifle, Nanopulser (+1B), Cybermine, D-Charges, Breaker Pistol (PS 6), CCW; Deployable Repeater, TinBot: ECM Guided (-9), Hacker | Wildcard max 1 |
| 2 | 30 | 0.5 | Vulkan Shotgun, E/Mitter, Cybermine, D-Charges, Silenced Pistol (PS 6), CCW; Deployable Repeater, Hacker, Minelayer | same |

### Morat Vanguard Infantry

**ID 492 · AVA 4 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Religious Troop, Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Heavy Pistol, CCW | Morat max 3 |
| 2 | 23 | 1 | HMG, Heavy Pistol, CCW; BS Attack (-3) | same |
| 4 | 17 | 1 | K1 Sniper Rifle, Heavy Pistol, CCW | same |
| 5 | 19 | 1.5 | Missile Launcher, Heavy Pistol, CCW | same |
| 7 | 15 | 0 | Combi Rifle, Flash Pulse, Heavy Pistol, CCW; Forward Observer | same |
| 8 | 16 | 0 | Combi Rifle, Heavy Pistol, CCW; MediKit, Paramedic | same |
| 9 | 14 | 1 | Lieutenant; Combi Rifle, Heavy Pistol, CCW | same |
| 11 | 16 | 0 | Combi Rifle, Heavy Pistol, CCW; Commlink, Specialist Operative | same |

### Avatar

**ID 500 · AVA 1 · TAG** — `MOV 15-10 | CC 19 | BS 15 | PH 16 | WIP 17 | ARM 9 | BTS 9 | W 3 | S 7`. ECM: Guided (-6), Mimetism (-6), Strategos L2, Mnemonica, Tactical Awareness and source TAG defensive modifiers.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 122 | 3 | MULTI HMG, Sepsitor Plus, DA CCW (PS 4); Lieutenant (+1 Command Token); includes Staldron; Regular + Tactical Awareness |

### Special Operative Ko Dali

**ID 1516 · AVA 1 · MI** — `MOV 15-5 | CC 19 | BS 14 | PH 12 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Martial Arts L3, Courage, Dodge (+5), Immunity (ARM), Protheion, Stealth, Specialist Operative.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 37 | 0 | MULTI Rifle, Pulzar, D-Charges, Assault Pistol (+1B), AP CCW; Parachutist, Combat Jump, Super-Jump (Jet Propulsion) |
| 2 | 34 | 0 | MULTI Rifle, D-Charges, Pulzar, Assault Pistol (+1B), AP CCW; Forward Deployment (+20), Mimetism (-3) |

### Dāturazi Witch-Soldiers

**ID 504 · AVA 4 · WB** — `MOV 10-10 | CC 23 | BS 11 | PH 14 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Regular + Impetuous; Martial Arts L4, Berserk, Dodge (+2.5), Mimetism (-3), Religious Troop, No Cover, Warhorse.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 4 | 14 | 0 | Chain Rifle (+1B), Grenades, Smoke Grenades, Heavy Pistol, DA CCW (PS 4) |
| 5 | 15 | 0 | Boarding Shotgun, Smoke Grenades, Heavy Pistol, DA CCW |
| 6 | 18 | 0.5 | Combi Rifle, Smoke Grenade Launcher, Heavy Pistol, DA CCW |

### Sartroids: Ranters

**ID 1885 · AVA 1 · REM** — Peripheral (Cyberplug); no Order of its own. Army exposes two profile states rather than two roster units.

| State | MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Connected | 15-10 | 16 | 13 | 12 | 12 | 3 | 6 | 1 | 5 |
| Autonomous | 15-10 | 12 | 11 | 11 | 11 | 3 | 6 | 1 | 5 |

Connected state includes ECM: Hacker (-3); both states retain the source Peripheral/Courage package, with the connected state carrying the stronger deployment/mobility modifiers.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 18 | 0 | Mk12, Boarding Pistol, PARA CCW (-3) |
| 2 | 19 | 1 | Spitfire, Boarding Pistol, PARA CCW (-3) |
| 3 | 12 | 0 | SMG, Thunderbolt, Boarding Pistol, PARA CCW (-3) |

### Armand ‘Le Muet’

**ID 680 · AVA 1** — one logical character with active/inactive Symbiont Armor states.

| State | Type | MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Active | MI | 10-10 | 21 | 13 | 12 | 13 | 2 | 3 | 2 | 2 |
| Inactive | LI | 10-10 | 21 | 13 | 12 | 13 | 0 | 0 | 2 | 2 |

Active state: BS Attack (Shock), Forward Deployment (+10), Natural Born Warrior, Mimetism (-6), Stealth, Transmutation. Inactive state retains BS Attack (Shock), Natural Born Warrior and Stealth.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2338 | 33 | 1.5 | MULTI Sniper Rifle, Nanopulser, Shock Mine, Breaker Pistol (+1B), Viral CCW (PS 7); Minelayer |
| 2339 | 34 | 1.5 | MULTI Sniper Rifle, Nanopulser, Breaker Pistol (+1B), Viral CCW (PS 7); MSV1 |

### Greif Operators

**ID 1298 · AVA 1 · SK** — `MOV 10-10 | CC 17 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. MSV1, Courage, Stealth.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 23 | 0 | Combi Rifle, D-Charges, Breaker Pistol (+1B), CCW, Viral Mine; Forward Deployment (+20), Mimetism (-6) |
| 2 | 25 | 0 | Shock Marksman Rifle, Breaker Pistol (+1B), CCW, D-Charges; Forward Deployment (+20), Mimetism (-6) |
| 3 | 21 | 0.5 | Breaker Combi Rifle, D-Charges, Silenced Pistol (+1B), CCW; Surprise Attack (-3), Impersonation (IMP-2) |

### Krakot Renegades

**ID 756 · AVA 2 · LI** — `MOV 15-5 | CC 23 | BS 11 | PH 13 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Regular + Impetuous; Berserk, Forward Deployment (+10), Warhorse, MetaChemistry (ReRoll), Super-Jump, Religious Troop, No Cover, Dodge (+5).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 14 | 0 | Chain Rifle, Chest Mine, Grenades, Heavy Pistol, DA CCW (PS 6); BS Attack (+1B) |
| 2 | 16 | 0 | Boarding Shotgun, Chest Mine, Heavy Pistol, AP CCW (PS 6) |
| 4 | 17 | 0 | SMG (+1B), Chest Mine, Heavy Pistol, DA CCW |
| 5 | 24 | 1 | Red Fury, Chest Mine, Heavy Pistol, AP CCW |

### Caliban

**ID 528 · AVA 2 · LI** — `MOV 10-10 | CC 23 | BS 12 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Forward Deployment (+20), Dodge (+5), Mimetism (-3), Protheion, Stealth, Martial Arts L3, Courage, Camouflage, Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 24 | 0 | Boarding Shotgun, D-Charges, Pistol, CCW (PS 5) |
| 5 | 26 | 0 | Vulkan Shotgun, Flash Pulse (+1B), D-Charges, Pistol, CCW; Forward Observer |
| 7 | 26 | 0 | SMG, Pulzar, Grenades, D-Charges, Pistol, CCW; Specialist Operative |
| 8 | 36 | 1.5 | Spitfire, D-Charges, Pistol, CCW; MSV1 |

### R-Drones

**ID 511 · AVA 1 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) |

### Sartroids: Puzzlers

**ID 1886 · AVA 1 · REM** — Peripheral (Cyberplug); no Order of its own. Army exposes connected/autonomous states.

| State | MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Connected | 20-5 | 15 | 12 | 10 | 12 | 3 | 6 | 1 | 5 |
| Autonomous | 15-10 | 12 | 10 | 9 | 11 | 3 | 6 | 1 | 5 |

Both states carry the source Peripheral/Courage package; the connected state carries the stronger deployment/infiltration modifiers.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 13 | 0 | Deployable Repeater, Adhesive Launcher Rifle, E/Marat, Stun Pistol (+1B), PARA CCW (-6); Camouflage (1 Use) |
| 2 | 12 | 0 | Deployable Repeater, Akrylat-Kanone, E/Marat, Stun Pistol (+1B), PARA CCW (-6); Hidden Deployment |

### Malignos

**ID 502 · AVA 2 · SK** — `MOV 15-5 | CC 15 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Hidden Deployment, Mimetism (-6), Infiltration, Terrain (Total), Regeneration, Stealth.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2 | 31 | 0.5 | SMG, Monofilament Mine, Silenced Pistol, CCW; Minelayer |
| 3 | 30 | 0 | Boarding Shotgun, Pulzar (+1B), Viral Mine, Silenced Pistol, CCW |
| 4 | 33 | 1.5 | MULTI Sniper Rifle, Pulzar, Silenced Pistol, CCW |
| 5 | 34 | 0.5 | SMG, D-Charges, Shock Mine, Silenced Pistol, CCW; Hacking Device, Hacker |
| 6 | 30 | 0 | SMG, Flash Pulse, D-Charges, Shock Mine, Silenced Pistol, CCW; Forward Observer |
| 8 | 32 | 0 | SMG, D-Charges, Shock Mine, Silenced Pistol, CCW; Killer Hacking Device, Dazer, Hacker |

### The Hungries: Gakis

**ID 505 · AVA Total · WB** — `MOV 15-15 | CC 20 | BS 9 | PH 14 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular + Impetuous; Berserk, Dodge (+2.5), Explode, Climbing Plus, No Cover.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 4 | 0 | AP CCW |

### The Hungries: Pretas

**ID 506 · AVA Total · WB** — `MOV 15-15 | CC 20 | BS 9 | PH 14 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular + Impetuous; Courage, Dodge (+2.5), Dogged, Climbing Plus, No Cover.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 7 | 0 | Chain Rifle, AP CCW |

### Libertos Freedom Fighters

**ID 1275 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 11 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular; Camouflage (1 Use), Courage, Forward Deployment (+20), source Dodge modifiers, Terrain (Aquatic), Dogged, Frenzy.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 8 | 0 | SMG, Chain-colt, Pistol, CCW |
| 4 | 8 | 1 | Light Shotgun, Shock Mine, Pistol, CCW; Minelayer |

### WCD Base Operators

**ID 1765 · AVA 2 · MI** — `MOV 15-5 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Courage, Dodge (+2.5), Exrah, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0 | Combi Rifle, Light Shotgun, Pistol, CCW | Combined Army max 2 |
| 2 | 19 | 0 | MULTI Rifle (+1B), Pistol, CCW | same |
| 3 | 20 | 0 | Mk12, Pistol, CCW | same |
| 4 | 18 | 0.5 | Heavy Shotgun, Pistol, CCW; Hacking Device, Hacker | same |
| 5 | 17 | 0 | Heavy Shotgun, D-Charges, Pistol, CCW; GizmoKit, Engineer | same |

### WCD Void Operators

**ID 1764 · AVA 2 · MI** — `MOV 15-5 | CC 17 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`. X-Visor, 360º Visor, Courage, Dodge (+2.5), NCO, Terrain (Zero-G), Exrah, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun, E/M Grenades, Pistol, CCW | Combined Army max 2 |
| 2 | 26 | 1 | Red Fury, Pistol, CCW | same |
| 3 | 26 | 0 | Combi Rifle, Light Rocket Launcher, Pistol, CCW | same |
| 4 | 20 | 0 | SMG, Cybermine, Pistol, CCW; Killer Hacking Device, Hacker | same |

### The Charontids

**ID 498 · AVA 1 · HI** — `MOV 15-5 | CC 17 | BS 14 | PH 13 | WIP 16 | ARM 5 | BTS 6 | W 2 | S 5`. ECM: Hacker (-3), X-Visor, Courage, Mnemonica, No Wound Incapacitation, Dodge (+2.5).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 67 | 0 | Plasma Rifle, Pulzar (+1B), AP Heavy Pistol, Shock CCW (PS 7); MSV3 |
| 2 | 70 | 1.5 | AP HMG, Pulzar (+1B), AP Heavy Pistol, Shock CCW; MSV3 |
| 4 | 69 | 0.5 | Plasma Rifle, Sepsitor Plus, Pulzar (+1B), AP Heavy Pistol, Shock CCW; Hacking Device Plus, Hacker |
| 5 | 67 | 0 | Lieutenant; Plasma Rifle profile with MSV3 |
| 6 | 70 | 1 | Lieutenant; AP HMG profile with MSV3 |
| 9 | 71 | 0.5 | Lieutenant (+1 Order); Hacking Device Plus; Plasma Rifle, Sepsitor Plus, Pulzar (+1B), AP Heavy Pistol, Shock CCW; Hacker |

### Rodok, Morat Armed Imposition Detachment

**ID 497 · AVA 3 · MI** — `MOV 10-10 | CC 17 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. Mimetism (-3), Terrain (Jungle), Religious Troop, Warhorse, Combat Instinct, Super-Jump.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4 | 29 | 1.5 | Missile Launcher, Light Shotgun, Heavy Pistol, CCW | Morat max 3 |
| 5 | 23 | 0 | Thunderbolt (+1B), Heavy Pistol, CCW | same |
| 6 | 24 | 0 | AP SMG, E/Mitter, Heavy Pistol, CCW; Strategic Deployment | same |
| 7 | 24 | 0 | Boarding Shotgun, Heavy Pistol, CCW; Hacking Device with Trinity upgrade, Hacker | same |
| 8 | 21 | 0 | Boarding Shotgun, Heavy Pistol, CCW; MediKit, Paramedic | same |
| 11 | 29 | 1.5 | Spitfire, Heavy Pistol, CCW; X-Visor | same |

### Achilles

**ID 1863 · AVA 1 · HI** — `MOV 15-10 | CC 24 | BS 15 | PH 15 | WIP 15 | ARM 3 | BTS 6 | W 3 | S 2`. Nanoscreen; Martial Arts L4, BS Attack (SR-1), Courage, Forward Deployment (+10), Dodge (+5), Mimetism (-3), Stealth, No Cover, Frenzy.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 62 | 2 | AP Spitfire, Pulzar, Pistol, EXP CCW (PS 5) |
| 2 | 63 | 1 | Plasma Rifle, Pulzar, Pistol, EXP CCW; X-Visor |

### Mentor

**ID 1292 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 6 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Mimetism (-3), Stealth, Decoy, Counterintelligence.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 20 | 0 | Vulkan Shotgun, Breaker Pistol, CCW |
| 2 | 24 | 0 | Shock Marksman Rifle, Breaker Pistol, CCW |
| 3 | 25 | 0.5 | Vulkan Shotgun, Breaker Pistol, CCW; Hacking Device, Hacker |

### Dartok Cybercombat Team

**ID 1572 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Religious Troop, Warhorse, Dogged; Hacking Device with source Trinity upgrade.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 23 | 0.5 | Combi Rifle, Pitcher, Cybermine, Heavy Pistol, CCW; Hacker, Firewall (-3) | Morat max 1 |

### Umbra Samaritan Nourkias, Kai'l Rank

**ID 1513 · AVA 1 · LI** — `MOV 15-5 | CC 25 | BS 12 | PH 12 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. Hacking Device with source Total Control/Trinity upgrades; Martial Arts L4, Courage, Dodge modifiers, Protheion, Stealth, Super-Jump, No Wound Incapacitation, Immunity (ARM), NCO.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 48 | 1 | K1 Combi Rifle, Flash Pulse (PS 5), Pistol, Vorpal CCW, E/M CCW (PS 6); Hacker | Combined Army max 1; Overdron max 1 |
| 6 | 46 | 1 | Lieutenant; same weapon/hacking package | same |

### Shasvastii Seed-Soldiers

**ID 512 · AVA 2 · LI** — one logical unit with Seed-Embryo and developed states.

| State | MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Seed-Embryo | — | 10 | 1 | 11 | — | 2 | 3 | 1 | 0 |
| Developed | 10-10 | 16 | 11 | 11 | 13 | 0 | 3 | 1 | 2 |

Seed-Embryo carries the source Shasvastii/Camouflage/Forward Deployment/Mimetism/Transmutation package and can use only its Seed-state permitted weapons; developed state is the same roster entry after transformation.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 15 | 0 | Boarding Shotgun, Panzerfaust, Chest Mine, Boarding Pistol, PARA CCW |
| 2 | 16 | 0 | Combi Rifle, Panzerfaust, Chest Mine, Pistol, PARA CCW |
| 3 | 17 | 0 | Combi Rifle, Panzerfaust, Chest Mine, Flash Pulse, Pistol, PARA CCW; Forward Observer |
| 4 | 18 | 0 | Combi Rifle, Panzerfaust, Chest Mine, Pistol, PARA CCW; MediKit, Paramedic |

### Aïda Swanson, Submondo Smuggler

**November 25 profile correction (overrides archived fields):** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).

**ID 1160 · AVA 1 · LI** — `MOV 10-10 | CC 19 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L2, Courage, Booty, Forward Deployment (+10), Mimetism (-3), Shasvastii, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0.5 | SMG (+1B), Viral Mine, Viral Pistol, Shock CCW (PS 7); Minelayer, Decoy | — |
| 2 | 21 | 0 | **AÏDA SWANSON FTO**; SMG, Viral Mine, Viral Pistol, Shock CCW (PS 7); Minelayer | —; no vanilla chart row |

### Bit & KISS!

**ID 965 · AVA 1** — Bit is `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 6 | W 1 | S 2`; KISS! is a synchronized REM peripheral `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`.

| Opt | Pts | SWC | Bit loadout / included peripheral |
|---:|---:|---:|---|
| 1 | 25 | 0.5 | SMG, Pitcher, Pistol, CCW; Deployable Repeater, Hacking Device with Trinity, Hacker; includes KISS! (Repeater) variant |
| 2 | 22 | 0.5 | Same personal weapons; Killer Hacking Device with Oblivion, Deployable Repeater, Hacker; includes standard KISS! variant |

Peripheral source profiles: standard KISS! carries Adhesive Launcher Rifle, Pitcher and PARA CCW (-3) with Deployable Repeater; the Repeater-labelled variant carries Adhesive Launcher Rifle and PARA CCW (-3). They are disabled child profiles, not separate roster entries.

### Overdron Batroids

**ID 785 · AVA 1 · TAG** — `MOV 15-5 | CC 16 | BS 13 | PH 13 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. Albedo (-6), TinBot: ECM Guided (-6), TinBot: Firewall (-3), Courage, Tactical Awareness, Remote Presence and source TAG modifiers.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 62 | 1.5 | HRMC, Boarding Pistol, AP CCW (PS 6); includes Staldron | Overdron Duo: min/max 1 |
| 2 | 59 | 1.5 | Plasma Sniper Rifle (+1B), Boarding Pistol, AP CCW; includes Staldron | same |
| 3 | 51 | 1.5 | Heavy Rocket Launcher (+1B), SMG, Boarding Pistol, AP CCW; includes Staldron | same |

### EXOs, Exrah Executive Officers

**ID 1766 · AVA 1 · MI** — `MOV 15-5 | CC 14 | BS 12 | PH 11 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`. Courage, Dodge (+2.5), Exrah, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 19 | 0 | Plasma Carbine, Assault Pistol, PARA CCW (-6); X-Visor, Specialist Operative | Combined Army max 1 |
| 4 | 22 | 0 | MULTI Rifle, Nanopulser, Assault Pistol, PARA CCW (-6); X-Visor, Specialist Operative | same |

### Q-Drones

**ID 509 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. 360º Visor, Remote Presence, Courage, Mimetism (-3), Total Reaction.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 25 | 1 | HMG, PARA CCW (-3) |
| 2 | 24 | 1 | Plasma Rifle, PARA CCW (-3) |
| 3 | 20 | 0.5 | Thunderbolt (+1B), PARA CCW (-3) |

### Cadmus-Naish Agent Sheskiin

**ID 533 · AVA 1 · LI** — `MOV 15-10 | CC 24 | BS 15 | PH 15 | WIP 13 | ARM 1 | BTS 3 | W 2 | S 2`. Nanoscreen; Shasvastii, Martial Arts L4, Courage, Dodge (+5), Protheion, BS Attack (SR-2), Stealth, No Cover.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 48 | 0 | MULTI Rifle, Pulzar, D-Charges, AP Heavy Pistol, DA CCW (PS 4) |
| 2 | 50 | 1 | Red Fury, Pulzar, D-Charges, AP Heavy Pistol, DA CCW (PS 4) |
| 3 | 48 | 0 | Lieutenant; MULTI Rifle loadout |
| 4 | 50 | 0.5 | Lieutenant; Red Fury loadout |

### Nexus Operatives

**ID 783 · AVA 2 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. Courage, Dodge (+3), NCO, Number 2, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; Chain of Command | Combined Army max 2; source `(Unidron)`; Overdron max 1 |
| 2 | 24 | 0.5 | Same base weapons; Hacking Device with Oblivion (+1B), Hacker | same |
| 3 | 27 | 0.5 | Combi Rifle (+1SD), Zapper, D-Charges, E/M Mine, Breaker Pistol, CCW; Hacking Device with Carbonite (+1B), Hacker | same |
| 5 | 23 | 0 | AP SMG, E/Mitter, D-Charges, Breaker Pistol, CCW; Deactivator, GizmoKit, Engineer | same |
| 6 | 29 | 1 | Spitfire, Zapper, Breaker Pistol, CCW; Nanoscreen, No Cover | same |
| 7 | 22 | 0 | MULTI Rifle, Zapper, D-Charges, Breaker Pistol, CCW; Specialist Operative | same |
| 9 | 27 | 0.5 | Lieutenant; Combi Rifle (+1SD), Zapper, D-Charges, E/M Mine, Breaker Pistol, CCW; Hacking Device with Carbonite (+1B), Hacker | same |

## Canonical Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/combined-army/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 0 | 1 | 2 |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Combined Army Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| UNIDRON | 0 | 3 | — | — | `unidron-batroids` |
| BASE OPERATORS | 0 | 2 | — | — | `wcd-base-operators` |
| VOID OPERATOR | 0 | 2 | — | — | `wcd-void-operators` |
| NEXUS | 0 | 2 | — | (Unidron) | `nexus-operatives` |
| VECTOR | 0 | 1 | — | — | `wcd-vector-operators` |
| EXO | 0 | 1 | — | — | `exos-exrah-executive-officers` |
| NOURKIAS | 0 | 1 | — | — | `nourkias` |
| -- | 0 | 1 | — | Spec-Ops | `ejercito-combinado-team-ops` |

### MORAT Fireteam — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| MORAT VANGUARD | 0 | 3 | — | — | `morat-vanguard-infantry` |
| YAOGAT | 0 | 3 | — | — | `yaogat-strike-infantry` |
| RODOK | 0 | 3 | — | — | `rodok` |
| DARTOK | 0 | 1 | — | — | `dartok-cybercombat-team` |
| RINDAK FTO | 0 | 1 | — | — | `rindak-emergency-brigade` |

### Overdron Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| OVERDRON | 1 | 1 | — | — | `overdron-batroids` |
| NOURKIAS | 0 | 1 | — | — | `nourkias` |
| NEXUS | 0 | 1 | — | — | `nexus-operatives` |
| -- | 0 | 1 | — | Spec-Ops | `ejercito-combinado-team-ops` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| UMBRA LEGATE | 0 | 1 | — | FTO | `umbra-legates` |
| VICTOR MESSER | 0 | 1 | — | — | `victor-messer` |

## Recommended 2–5-member Fireteam compositions (N5.3)

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.
>
> **Current curated alternatives:** [50 November-validated Vanilla Combined Army Fireteams](../../notes/factions/VCA/vanilla-combined-army-fireteams.md) cover all 15 standard eligible units, with exact November option IDs and costs. Prefer that catalog; the historical Nourkias option 2 below is obsolete (current ordinary option 3).

**Interpretation:** Team type and legality come from the canonical chart immediately above. **Fireteam Level (L1–L5)** is the maximum number of same-unit / explicitly `Counts as`-equivalent troopers, **not** automatically team size. L2 grants BS Attack (+1 SD), L3 adds Discover +3/Dodge +1, L4 adds BS +1, and L5 adds Sixth Sense; bonuses are cumulative. Totals below include **only listed member profiles** (not the rest of a 300-point army, mandatory peripheral/support purchases, or optional reinforcements). All points/SWC are N5.3 pinned roster figures; a row being recommended is not proof that it was played in a recorded game. Full profiles and source IDs are in the unit sections above. [Fireteam bonus rules](../../rules/6_Command%20and%20Fireteams/Fireteam_Bonuses.md) · [Fireteam creation/eligibility rules](../../rules/6_Command%20and%20Fireteams/Fireteams__Basic_Rules.md).

Standard Vanilla Combined Army only: **no Core**, **one Haris maximum**, **two Duos maximum**; therefore no legal four- or five-member example. The Combined Army, MORAT, and Overdron families are separate. Unidron-counting Nexus belongs to the Combined Army family; vanilla's Dartok is the **ordinary 23/0.5 profile**, not Morat-sectorial Dartok FTO. Only **Umbra Legate FTO** may use its Wildcard row. Victor Messer is the other available Wildcard. An Overdron Duo must contain exactly one Overdron and can take the listed Nexus/Nourkias partner, subject to the chart.

| Priority / composition | FT family and type | Exact profiles (each member: points/SWC) | Total points | Total SWC | FT Level | Interpretation |
|---|---|---|---:|---:|---:|---|
| **Best economical scoring Duo** (2) | Combined Army Duo | Unidron opt 7 FO, plasma carbine **15/0**; Nexus opt 5 Engineer **23/0** | **38** | **0** | **L2** | L2 from Nexus (Unidron); FO plus engineering recovery. |
| **Best low-cost linked ARO Haris** (3) | Combined Army Haris | Unidron opt 5 missile launcher **20/1.5**; Unidron opt 7 Forward Observer **15/0**; Nexus opt 5 Engineer **23/0** | **58** | **1.5** | **L3** | L3; repairable ML, scoring, and native Engineer. |
| Budget mixed Exrah Haris (3) | Combined Army Haris | WCD Base opt 5 Engineer **17/0**; WCD Void opt 4 KHD **20/0**; EXO opt 3 Specialist Operative **19/0** | **56** | **0** | **L1** | L1; genuine mobility/specialist toolbox, not a homogeneous link. |
| MSV2 shooting Duo (2) | Combined Army Duo | WCD Vector opt 4 plasma sniper **29/1.5**; Nexus opt 2 HD/Oblivion **24/0.5** | **53** | **2** | **L1** | L1; an independent visor sniper escorted by hacker. |
| Mobile Morat specialist Duo (2) | MORAT Duo | Yaogat opt 3 MULTI sniper (+1B) **32/1.5**; Dartok opt 2 Hacker + Pitcher **23/0.5** | **55** | **2** | **L1** | L1; does not use the Morat-only Dartok FTO cost. |
| **Best homogeneous Morat Haris** (3) | MORAT Haris | Rodok opt 4 missile launcher **29/1.5**; Rodok opt 7 hacker/Trinity **24/0**; Rodok opt 8 Paramedic **21/0** | **74** | **1.5** | **L3** | L3; three Rodoks, not a Rodok Core. |
| Budget Vanguard Haris (3) | MORAT Haris | Morat Vanguard HMG **23/1**; Morat Vanguard FO **15/0**; Morat Vanguard Combi **14/0** | **52** | **1** | **L3** | L3; 0 Core access in vanilla. |
| **Best Overdron utility Duo** (2) | Overdron Duo | Overdron opt 1 HRMC **62/1.5**; Nexus opt 1 Chain of Command **23/0** | **85** | **1.5** | **L1** | L1; Overdron is the sole TAG anchor; Nexus is not its identity-equivalent. |
| Aggressive Overdron Duo (2) | Overdron Duo | Overdron opt 3 HRL (+1B) **51/1.5**; Nourkias opt 2 hacker/Protheion **48/1** | **99** | **2.5** | **L1** | L1; costly anti-approach/CC partner; **not** an Onyx double-Overdron Duo. |

### Battle-report and recorded discussion evidence

The [IGL 2025/26 Combined Army vs Ramah battle-report index](https://forum.corvusbelli.com/threads/igl-2025-26-battle-report-index-videos-articles.43643/) documents a played vanilla Combined Army list but exposes the list primarily as an encoded Army export. It does **not** independently establish any precise Duo/Haris composition above. All rows here are chart-legal **recommended/illustrative constructs**, not falsely attributed observed links.

## Reverse Fireteam index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| DARTOK Cybercombat Team | 1572 | MORAT Fireteam (DUO/ HARIS): 0–1; DARTOK |
| ejercito-combinado-team-ops | — | Combined Army Fireteams (DUO/ HARIS): 0–1; -- Spec-Ops<br>Overdron Fireteams (DUO): 0–1; -- Spec-Ops |
| EXOs, EXRAH EXECUTIVE OFFICERS | 1766 | Combined Army Fireteams (DUO/ HARIS): 0–1; EXO |
| MORAT VANGUARD INFANTRY | 492 | MORAT Fireteam (DUO/ HARIS): 0–3; MORAT VANGUARD |
| NEXUS Operatives | 783 | Combined Army Fireteams (DUO/ HARIS): 0–2; NEXUS (Unidron)<br>Overdron Fireteams (DUO): 0–1; NEXUS |
| Umbra Samaritan NOURKIAS, Kai'l Rank | 1513 | Combined Army Fireteams (DUO/ HARIS): 0–1; NOURKIAS<br>Overdron Fireteams (DUO): 0–1; NOURKIAS |
| OVERDRON Batroids | 785 | Overdron Fireteams (DUO): 1–1; OVERDRON |
| RINDAK Emergency Brigade | 1575 | MORAT Fireteam (DUO/ HARIS): 0–1; RINDAK FTO |
| RODOK, Morat Armed Imposition Detachment | 497 | MORAT Fireteam (DUO/ HARIS): 0–3; RODOK |
| UMBRA LEGATES | 495 | Wildcards: 0–1; UMBRA LEGATE FTO |
| UNIDRON BATROIDS | 493 | Combined Army Fireteams (DUO/ HARIS): 0–3; UNIDRON |
| VICTOR MESSER, Autonomous Agent of Chaos | 1299 | Wildcards: 0–1; VICTOR MESSER |
| WCD Base Operators | 1765 | Combined Army Fireteams (DUO/ HARIS): 0–2; BASE OPERATORS |
| WCD Vector Operators | 1763 | Combined Army Fireteams (DUO/ HARIS): 0–1; VECTOR |
| WCD Void Operators | 1764 | Combined Army Fireteams (DUO/ HARIS): 0–2; VOID OPERATOR |
| YAOGAT Strike Infantry | 518 | MORAT Fireteam (DUO/ HARIS): 0–3; YAOGAT |

## Reinforcement linkage

The pinned Combined Army source links Reinforcement army **699**. The standard source also records one-to-one relations between standard Ko Dali / Sheskiin and their Reinforcement counterparts. This reference deliberately keeps Reinforcement roster entries and Reinforcement-specific Fireteams separate from the standard Vanilla Combined Army roster and chart.

## Source pinning

- Army source version: `7.26246.158`
- Army data changed on: `2026-09-03`
- Army backup commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`
- Army source blob: `b93bf73c1e3a09f81ea883e9440b6915865eb3e6`
- InfinityDB commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`
- Rules baseline: N5.3 + N5 FAQ v0.1
- Verified/generated: `2026-10-15`

## Validation notes

- Standard roster count: **52 logical units**, excluding the three optional-mode records and generic catalog entries with `factions: []`.
- Faction-listed Armand, Krakot Renegades, Libertos and Aïda Swanson are included; later generic `merc-*` catalog duplicates with no faction assignment are not.
- Canonical Fireteam limits are Core 0, Haris 1, Duo 2.
- Vanilla Combined Army Fireteams are source-defined and are not inferred from sectorial Fireteam charts.
- Rindak's Morat Fireteam row is specifically `RINDAK FTO`; only vanilla option 1 qualifies.
- Umbra Legate is a Wildcard only through FTO-labelled vanilla options 3, 4, 5, 6 and 9.
- Aïda Swanson FTO does not receive vanilla Fireteam access because she has no row in the vanilla chart.
- The source `--` / `Spec-Ops` row is preserved without guessing which optional-mode record it represents.
- Seed-Soldier states, Armand states and Sartroid connected/autonomous states are represented as profile states rather than extra roster units.
- Ancillary/peripheral profiles (Scindron, Staldron, KISS!) are represented through their parent unit and do not inflate the standard roster count.
- The source marks Sartroid Ranters/Puzzlers as Peripheral (Cyberplug); this file does not invent an additional top-level controller relation that is not encoded in the snapshot.
- Reinforcement army 699 is linked but not merged into the standard roster or canonical Fireteam chart.

**Tactical and purchasing analysis:** [Vanilla Combined Army faction guide](../../notes/factions/vanilla-combined-army.md#n53-tactical-cross-references-battle-reports-and-purchasing-audit). This reference remains authoritative for roster, profiles, Fireteams and validation.
