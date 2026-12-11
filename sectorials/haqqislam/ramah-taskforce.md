---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 404
sectorial_slug: ramah-taskforce
sectorial_name: Ramah Taskforce
parent_faction: Haqqislam
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "37-unit standard Ramah Taskforce roster with standard profiles/loadouts; complete main Fireteam chart and reverse index; optional Husam Spec-Ops and Haqqislam Team-Ops hooks; linked 13-unit Melek Reaction Group reinforcement roster and Fireteam chart."
---

# Ramah Taskforce

## November 2026 Army profile update

**Precedence:** These corrections override conflicting archived values. The prior source pin remains the basis of unchanged fields; roster indexes and Fireteam charts are not yet fully reconciled. Status is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479` (initial release; later hotfixes may exist).

- **Haytham:** Remove Super-Jump (7.5); Heavy Shotgun (+1B)/Chain Rifle/Panzerfaust 33 pts. Red Fury 37 pts, retains Panzerfaust.
- **Nahab:** MOV 15-5; all options gain Surprise Attack (-3).
- **Shakush:** BS Attack (-3), Warhorse; PH 13; HMG (Continuous Damage) 60 pts, AP Spitfire 58 pts.
- **Yara Haddad:** BS Attack (Continuous Damage), Counterintelligence, Nanopulser on all loadouts. Standard and LT 26 pts.
- **Burkut:** LRL (PS=6) 0 SWC; E/Marat (+1B) gains Flash Pulse; Heavy Flamethrower (+1B) replaces AP Mine with Flammenspeer.
- **Valerya Gromoz:** New Boarding Shotgun hacker 16/0.5; Combi Rifle remains 19 pts.


## Overview and provenance

Repository-native factual reference for **Ramah Taskforce (Army ID 404)** roster, profiles, points/SWC, AVA, Fireteam access, and linked Reinforcements.

Sources used:

- Army-derived Ramah Taskforce source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`.
- Ramah source blob: `19015770025b60a73cda1e41b59766ea9a778afd`.
- Linked Melek Reaction Group reinforcement source revision `7.26246.158`, source blob `1c4c1854468cb733649b98ed12d41317afc6c551`.
- InfinityDB normalization/identity baseline: commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **37-unit standard Ramah roster** whose source faction list includes Army `404`.
- Generic Soldier-of-Fortune / mercenary-catalog records whose source `factions` list is empty are excluded.
- `Husam Spec-Ops` and `Haqqislam Team-Ops` are optional game-mode entries, not ordinary matched-play roster entries.
- Fireteam legality comes from the canonical chart below, not from an `FTO` label alone.
- `BEASTHUNTER FTO` means Beasthunter option 1 only; `Fiddler FTO` means Fiddler option 1 only; the Armored Assault `RAFIQ REMOTE` row is explicitly marked `FTO`, therefore only Rafiq option 3 is eligible there.
- Parenthetical Army-chart comments are preserved as Counts-as/equivalence labels.
- Rows marked `required: true` in a multi-unit source set are represented as a **required-choice set**: at least one qualifying member from that set is required; they are not interpreted as requiring every marked troop type simultaneously.
- Reinforcement Army `499`, **Melek Reaction Group**, is kept separate from the main Ramah roster and chart.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Ramah Taskforce |
| Parent faction | Haqqislam |
| Army ID | 404 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 37 |
| Optional-mode units | Husam Spec-Ops; Haqqislam Team-Ops |
| Linked Reinforcement roster | Melek Reaction Group, Army ID 499 |
| Fireteam limits | Core 1; Haris 1; Duo Unlimited (`256`) |
| Main Fireteam rows | Ramah Taskforce; Mukhtar; Janissaries; Armored Assault; Wildcards |

## Fireteam chart limits and sectorial-level restrictions

Current army-wide limits: **Core 1; Haris 1; Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Unit roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

`Total` represents source AVA `255`.

| Unit ID | Unit | AVA | Type | Classification | Order | Fireteam access |
|---:|---|---:|---|---|---|---|
| 309 | Maghariba Guard | 2 | TAG | Mechanized | Regular + Tactical | Armored Assault |
| 311 | Murabids Tuareg | 3 | SK | Elite | Regular | — |
| 1849 | Sayiq, Sword of Allah TAG Support Pilots | 1 | LI | Support | Regular | Ramah; pilot support |
| 1333 | Monstruckers | 2 | LI | Mercenary | Irregular | — |
| 303 | Khawarijs | 5 | MI | Elite | Regular | Ramah required-choice |
| 50 | Warcors | 1 | LI | Mercenary | Irregular | — |
| 1313 | Mukhtar Active Response Unit | 4 | MI | Veteran | Regular | Mukhtar |
| 317 | Shaytaniyah Remotes | 1 | REM | Support | Regular | — |
| 1482 | Wild Bill | 1 | LI | Character | Regular | Janissaries |
| 315 | Rafiq Remotes | 2 | REM | Support | Regular | Armored Assault, FTO option only |
| 1546 | Shakush Light Armored Unit | 2 | TAG | Mechanized | Regular + Tactical | Armored Assault |
| 464 | Valerya Gromoz | 1 | LI | Character | Regular | Wildcard |
| 305 | Zhayedan Intervention Troops | 5 | MI | Veteran | Regular | Ramah; counts as Ghulam |
| 314 | Najjarun Engineer | 1 | LI | Support | Regular | — |
| 1549 | Medical Specialist Rahman Rouhani | 1 | LI | Character | Regular | Wildcard |
| 1125 | Hakims | 2 | MI | Specialist Trained | Regular | — |
| 333 | Nasmat Remotes | 4 | REM | Support | no Order | Peripheral (Servant) |
| 334 | Kameel Remotes | 2 | REM | Support | Regular | — |
| 319 | Tarik Mansuri | 1 | MI | Character | Regular | Wildcard; counts as Khawarij |
| 1153 | Carmen Johns & Bâtard | 1 team | WB | Character | Irregular + Impetuous | — |
| 1570 | Beasthunters Free Guild | 1 | SK | Mercenary | Irregular | Ramah, FTO option only |
| 1851 | Haytham Aero-unit | 1 | VH | Elite | Regular | — |
| 301 | Ghulam Infantry | Total | LI | Line | Regular | Ramah required-choice |
| 1894 | Dr. Claire Lazhari | 1 | LI | Character | Regular | Wildcard |
| 1548 | Yara Haddad | 1 | MI | Character | Regular | Wildcard |
| 310 | Hunzakuts | 1 | SK | Specialist Trained | Irregular | — |
| 1314 | Nahab Aeromobile Team | 3 | LI | Veteran | Regular | — |
| 343 | Al Fasid Regiment | 3 | HI | Veteran | Regular | Janissaries; Armored Assault required-choice |
| 302 | Naffatûn | 5 | LI | Line | Regular | Ramah; counts as Ghulam |
| 316 | Shihab Remotes | 2 | REM | Support | Regular | — |
| 318 | Fanous Remotes | 3 | REM | Support | Regular | — |
| 1759 | Burkut, Aerospace Engineering Regiment | 2 | HI | Veteran | Regular | Wildcard; counts as Janissary |
| 849 | Husam Operative Leila Sharif | 1 | LI | Character | Regular | Wildcard; counts as Ghulam |
| 1316 | Hortlak Janissaries | 2 | HI | Veteran | Regular | Janissaries; counts as Janissary |
| 308 | Janissaries | 5 | HI | Veteran | Regular | Janissaries |
| 1315 | Namurr Experimental Operative Group | 2 | MI | Elite | Regular | Ramah required-choice; Wildcard |
| 1564 | Fiddler | 1 | LI | Character | Regular | Ramah, FTO option only |

### Optional-mode units

| Unit ID | Unit | Mode | Fireteam relevance |
|---:|---|---|---|
| 1916 | Husam Spec-Ops | Spec-Ops | Ramah FT-01, max 1, when Spec-Ops mode is active |
| 1930 | Haqqislam Team-Ops | Team-Ops | No ordinary Ramah Fireteam row |

## Unit details

### Maghariba Guard

**ID 309 · AVA 2 · TAG** — `MOV 15-10 | CC 16 | BS 14 | PH 17 | WIP 14 | ARM 8 | BTS 6 | STR 3 | S 8`  
**Common:** Baggage, ECM: Guided (-6), ECM: Hacker (-3), 360º Visor, BS Attack (SR-1), Tactical Awareness, Religious Troop, Terrain (Desert), Dodge (PH=10), GizmoKit (PH=11). Includes one Jandab Ancillary Remote.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 72 | 1.5 | MULTI HMG, E/M Carbine (+2B), AP Heavy Pistol, CCW (PS=4) | Armored Assault |
| 2 | 71 | 1.5 | MULTI HMG, Heavy Rocket Launcher, Grenade Launcher, Heavy Pistol (+1B), CCW (PS=4) | Armored Assault |
| 3 | 71 | 1.5 | MULTI HMG, Heavy Flamethrower (+1B), Mine Dispenser (Shock), AP Heavy Pistol, CCW (PS=4) | Armored Assault |

**Jandab:** `MOV 15-10 | PH 10 | WIP 12 | ARM 0 | BTS 0 | STR 1 | S 1`; Courage, Mimetism (-3), Specialist Operative, Peripheral (Ancillary), Terrain (Desert).

### Murabids Tuareg

**ID 311 · AVA 3 · SK** — `MOV 10-10 | CC 14 | BS 11 | PH 12 | WIP 15 | ARM 1 | BTS 0 | W 1 | S 2`  
**Common:** Camouflage, Hidden Deployment, Infiltration, Mimetism (-6), Surprise Attack (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 2 | 26 | 0 | Boarding Shotgun, Shock Mine, Pistol, CCW |
| 3 | 27 | 0.5 | Sniper Rifle, Shock Mine, Pistol, CCW |
| 4 | 33 | 0.5 | Rifle, Light Shotgun, D-Charges, Shock Mine, Pistol, CCW; Hacking Device (Firewall -3), Hacker |
| 5 | 28 | 0 | SMG, D-Charges, Shock Mine, Pistol, CCW; Killer Hacking Device (Firewall -3), Hacker |
| 6 | 32 | 0 | Rifle, Light Shotgun, Shock Mine, Pistol, CCW; MediKit; Doctor (2W) |
| 7 | 29 | 0.5 | Rifle, Light Shotgun, Viral Mine, Pistol, CCW; Minelayer |

### Sayiq, Sword of Allah TAG Support Pilots

**ID 1849 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`  
**Common:** Courage, Specialist Operative, Terrain (Desert), Religious Troop, TAGCom; Dodge (PH+3), GizmoKit (PH+1).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | **SHAKUSH PILOT**; SMG, D-Charges, Pistol, CCW; GizmoKit | Ramah max 1 |
| 2 | 10 | 0 | **MAGHARIBA PILOT**; Light Shotgun, Pistol, CCW; GizmoKit, MediKit, Paramedic | Ramah max 1 |

### Monstruckers

**ID 1333 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`  
**Common:** Irregular, Engineer, Climbing Plus, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 15 | 0 | Boarding Shotgun, Adhesive Launcher Rifle, E/M Grenades, Pistol, CCW |
| 2 | 12 | 0 | SMG, Chain Rifle, Drop Bears, Pistol, CCW |
| 3 | 15 | 0 | SMG, Chain Rifle, Drop Bears, Armed Turret (AP Rifle), Pistol, CCW |
| 4 | 16 | 0 | Rifle, Light Shotgun, Akrylat-Kanone, D-Charges, Pistol, CCW; 360º Visor |

### Khawarijs

**ID 303 · AVA 5 · MI** — `MOV 15-5 | CC 23 | BS 13 | PH 13 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`  
**Common:** CC Attack (-6), Dodge (+2.5), Natural Born Warrior, Religious Troop, BS Attack (SR-1), Immunity (ARM), Combat Instinct, Terrain (Desert), Super-Jump (7.5).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 29 | 1 | Heavy Rocket Launcher, Light Shotgun, Pistol, Viral CCW (PS=6) | Ramah |
| 4 | 35 | 1.5 | AP Spitfire, Pulzar (+1B), Pistol, Viral CCW (PS=6) | Ramah |
| 5 | 33 | 0 | Rifle, Light Shotgun, Pulzar (+1B), Disco Baller, Pistol, Viral CCW (PS=6); Chain of Command | Ramah |
| 6 | 30 | 0 | Boarding Shotgun, Pulzar (+1B), Pistol, Viral CCW (PS=6); MediKit, Doctor (+3) | Ramah |
| 9 | 38 | 0 | Mk12, Pulzar (+1B), Pistol, Viral CCW (PS=6); MSV2, NCO | Ramah |

### Warcors

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`; Journalist, Irregular.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense |

### Mukhtar Active Response Unit

**ID 1313 · AVA 4 · MI** — `MOV 15-5 | CC 16 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 6 | W 1 | S 2`  
**Common:** Courage, Forward Deployment (+10), Immunity (Shock), Mimetism (-3), No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 0 | Viral Rifle, Nanopulser (+1B), Pistol, CCW | Mukhtar |
| 2 | 26 | 0 | Boarding Shotgun, Nanopulser (+1B), Pistol, CCW; MediKit, Doctor (+3) | Mukhtar |
| 3 | 25 | 0 | Rifle, Light Shotgun, Flash Pulse, D-Charges, Pistol, CCW; Forward Observer | Mukhtar |
| 4 | 29 | 0.5 | Rifle, Light Shotgun, D-Charges, Pistol, CCW; Hacking Device, Hacker | Mukhtar |
| 5 | 34 | 1 | Red Fury, Nanopulser (+1B), Pistol, CCW; MSV2 | Mukhtar |

### Shaytaniyah Remotes

**ID 317 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`; Courage, Remote Presence.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 16 | 1.5 | Missile Launcher (Guided), PARA CCW (-3) |
| 3 | 19 | 1.5 | Missile Launcher (+1B), PARA CCW (-3) |

### Wild Bill

**ID 1482 · AVA 1 · LI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`  
**Common:** BS Attack (SR-1), Courage, Dodge (+3), Marksmanship, No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Contender, MULTI Pistol (+1B), CCW | Janissaries max 1 |
| 2 | 24 | 0 | Rifle, MULTI Pistol (+1B), CCW; BS Attack (Shock) | Janissaries max 1 |

### Rafiq Remotes

**ID 315 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`  
**Common:** Deactivator, Repeater, Courage, Forward Observer, Remote Presence, Sensor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Rifle, Light Shotgun, Flash Pulse, PARA CCW (-3); Triangulated Fire | — |
| 3 | 19 | 0.5 | **RAFIQ REMOTE FTO**; Red Fury, Flash Pulse, PARA CCW (-3) | Armored Assault only |

### Shakush Light Armored Unit

**November 2026 correction (overrides archived fields):** BS Attack (-3), Warhorse; PH 13; HMG (Continuous Damage) 60 pts, AP Spitfire 58 pts.

**ID 1546 · AVA 2 · TAG** — `MOV 15-5 | CC 17 | BS 14 | PH 14 | WIP 14 | ARM 6 | BTS 6 | STR 3 | S 6`  
**Common:** BS Attack (SR-1), Courage, Dodge (PH=11), Tactical Awareness, GizmoKit (PH=11). Includes one Jandab Ancillary Remote.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 58 | 1.5 | HMG (Continuous Damage), Heavy Flamethrower, AP CCW (PS=6) | Armored Assault |
| 2 | 56 | 1.5 | AP Spitfire, Heavy Flamethrower, AP CCW (PS=6) | Armored Assault |

### Valerya Gromoz

**November 2026 correction (overrides archived fields):** New Boarding Shotgun hacker 16/0.5; Combi Rifle remains 19 pts.

**ID 464 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0.5 | Combi Rifle, Zapper, Pitcher, Pistol, CCW; Hacking Device with Total Control (+1B), Hacker | Wildcard |

### Zhayedan Intervention Troops

**ID 305 · AVA 5 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`  
**Common:** BS Attack (Shock), Warhorse, Combat Instinct, Marksmanship, Regeneration (PH=12).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Breaker Rifle, Light Shotgun, Pistol, CCW | Ramah; counts as Ghulam |
| 2 | 31 | 1.5 | HMG, Pistol, CCW | same |
| 3 | 27 | 0.5 | AP Sniper Rifle, Pistol, CCW | same |
| 4 | 26 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 5 | 27 | 0 | Boarding Shotgun, Pistol, CCW; MediKit, Doctor (+3) | same |
| 6 | 22 | 0 | Breaker Rifle, Light Shotgun, Pistol, CCW; Lieutenant | same |
| 7 | 31 | 1.5 | HMG, Pistol, CCW; Lieutenant | same |

### Najjarun Engineer

**ID 314 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`; Courage, Engineer, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 15 | 0 | Rifle, Light Shotgun, D-Charges, Pistol, CCW |
| 2 | 16 | 0 | As option 1; Deployable Cover |
| 3 | 17 | 0 | As option 1; Armed Turret (Rifle) |

### Medical Specialist Rahman Rouhani

**ID 1549 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 11 | WIP 15 | ARM 1 | BTS 6 | W 1 | S 2`; Courage, Doctor (+3), No Wound Incapacitation, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | SMG, Flash Pulse, Pistol, CCW | Wildcard |

### Hakims, Special Medical Assistance Team

**ID 1125 · AVA 2 · MI** — `MOV 10-10 | CC 14 | BS 12 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`  
**Common:** Doctor (+3), Parachutist, Regeneration, Terrain (Total), Immunity (Shock), MediKit (+1B).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 25 | 0 | Boarding Shotgun (+1B), Boarding Pistol, CCW |
| 2 | 24 | 0 | SMG, E/Mitter, Boarding Pistol, CCW |
| 3 | 29 | 0 | Boarding Shotgun (+1B), Boarding Pistol, CCW; includes Nasmat A2 |
| 4 | 25 | 0 | SMG, Boarding Pistol, CCW; includes Nasmat A2 |

**Nasmat A2:** `MOV 15-10 | CC 8 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`; Peripheral (Servant), Courage, Mimetism (-3), Parachutist, Terrain (Total), PARA CCW (-3).

### Nasmat Remotes

**ID 333 · AVA 4 · REM** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`; Courage, Mimetism (-3), Peripheral (Servant).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 3 | 0 | PARA CCW (-3); no Order |

### Kameel Remotes

**ID 334 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | STR 1 | S 4`; Baggage, Courage, Remote Presence.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 8 | 0 | Repeater, Deactivator, PARA CCW (-3) |
| 2 | 14 | 0.5 | EVO Hacking Device, Hacker, PARA CCW (-3) |
| 3 | 16 | 0 | Repeater, Rifle, Light Shotgun, PARA CCW (-3); Total Reaction |

### Tarik Mansuri, Khawarij Amir

**ID 319 · AVA 1 · MI** — `MOV 15-10 | CC 23 | BS 13 | PH 14 | WIP 15 | ARM 3 | BTS 3 | W 2 | S 5`  
**Common:** CC Attack (-6), BS Attack (-3), Dodge (+5), Warhorse, Natural Born Warrior, Immunity (ARM), Combat Instinct, Stealth, Religious Troop, Terrain (Total), Super-Jump (7.5).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 49 | 1.5 | AP Spitfire, Pulzar (+1B), Heavy Pistol, DA CCW (PS=5) | Wildcard; counts as Khawarij |
| 3 | 46 | 0 | AP Rifle, Light Shotgun, Pulzar (+1B), Heavy Pistol, DA CCW (PS=5); Tactical Awareness | same |
| 5 | 47 | +1 | AP Rifle, Light Shotgun, Pulzar (+1B), Heavy Pistol, DA CCW (PS=5); Lieutenant (+1 Order) | same |
| 6 | 53 | 1.5 | AP Spitfire, Pulzar (+1B), Heavy Pistol, DA CCW (PS=5); Lieutenant (+1 Order) | same |

### Carmen Johns & Bâtard

**ID 1153 · AVA 1 team**

**Carmen:** `MOV 20-10 | CC 22 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 4`; Irregular, Impetuous, CC Attack (-6), Booty, Limited Cover, Courage, Dodge (+5), Natural Born Warrior, Mimetism (-3), Dogged, Motorcycle.  
**Loadout:** 17 pts / 0 SWC — Chain Rifle (+1B), Smoke Grenades, Grenades, AP Heavy Pistol (+1B), DA CCW (PS=6).

**Bâtard:** `MOV 15-15 | CC 22 | BS 0 | PH 15 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 5`; CC Attack (Shock), Courage, Dodge (+5), Mimetism (-3), Peripheral (Synchronized), Sensor, Dogged. Trench-Hammer (PS=5), Grenades (PS=6), AP CCW (PS=5).

### Beasthunters Free Guild

**ID 1570 · AVA 1 · SK** — `MOV 10-10 | CC 21 | BS 11 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`; Mimetism (-3), Stealth, Super-Jump, Terrain (Total), Religious Troop; Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | **BEASTHUNTER FTO**; Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW (PS=5) | Ramah max 1 |
| 2 | 15 | 0 | Heavy Flamethrower, Tactical Bow, AP Mine, Pistol, DA CCW; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 3 | 15 | 0 | Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW; same camouflage package | — |

### Haytham Aero-unit

**November 2026 correction (overrides archived fields):** Remove Super-Jump (7.5); Heavy Shotgun (+1B)/Chain Rifle/Panzerfaust 33 pts. Red Fury 37 pts, retains Panzerfaust.

**ID 1851 · AVA 1 · VH** — `MOV 20-5 | CC — | BS 13 | PH 13 | WIP 14 | ARM 3 | BTS 6 | STR 2 | S 7`  
**Common:** MSV1, Aerial, Courage, Dodge (-3), Mimetism (-6), No Cover, Super-Jump (Jet Propulsion; 7.5), Terrain (Total), BS Attack (Continuous Damage), Tech-Recovery.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 33 | 1.5 | Red Fury, Panzerfaust, AP Heavy Pistol (+1B) |
| 2 | 29 | 0 | Heavy Shotgun (+1B), Chain Rifle, Panzerfaust |

### Ghulam Infantry

**ID 301 · AVA Total · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`; Terrain (Desert).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | Rifle, Light Shotgun, Pistol, CCW | Ramah |
| 2 | 20 | 1 | HMG, Pistol, CCW | same |
| 4 | 17 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 7 | 16 | 0.5 | Rifle, Light Shotgun, Pistol, CCW; Hacking Device, Hacker | same |
| 8 | 15 | 0 | Rifle, Light Shotgun, Pistol, CCW; MediKit, Doctor (+3) | same |
| 9 | 12 | 0 | Rifle, Light Shotgun, Flash Pulse, Pistol, CCW; Forward Observer | same |
| 10 | 13 | 0 | Rifle, Light Shotgun, E/M Mine, Pistol, CCW; Deployable Repeater | same |
| 11 | 11 | 0 | Rifle, Light Shotgun, Pistol, CCW; Lieutenant | same |
| 14 | 15 | 1 | Rifle, Grenade Launcher, Smoke Grenade Launcher, Pistol, CCW; NCO | same |
| 18 | 12 | 0 | Rifle, Light Shotgun, Panzerfaust, Pistol, CCW; Number 2 | same |
| 19 | 15 | 0 | Rifle, Light Shotgun, Pistol, CCW; Lieutenant (+1 Command Token) | same |
| 20 | 13 | 0 | Rifle, Light Shotgun, Pistol, CCW; Commlink (+2), Specialist Operative | same |

### Dr. Claire Lazhari

**ID 1894 · AVA 1 · LI** — `MOV 15-5 | CC 16 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`; BS Attack (Continuous Damage), MediKit (PH=17), Dodge (+3/+2.5), Immunity (Enhanced), No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | Breaker Combi Rifle, Nanopulser (+1B), Viral Pistol (+1B), PARA CCW (-3), Disco Baller; MediKit; Doctor (2W) | Wildcard |
| 2 | 33 | 0 | **CLAIRE LAZHARI FTO**; same weapon suite; Doctor (+3) | Wildcard |

### Yara Haddad

**November 2026 correction (overrides archived fields):** BS Attack (Continuous Damage), Counterintelligence, Nanopulser on all loadouts. Standard and LT 26 pts.

**ID 1548 · AVA 1 · MI** — `MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`; MSV2, Immunity (ARM), Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | AP Marksman Rifle, Heavy Pistol (+1B), CCW | Wildcard |
| 3 | 24 | 0 | Same; Lieutenant | Wildcard |

### Hunzakuts

**ID 310 · AVA 1 · SK** — `MOV 10-10 | CC 14 | BS 11 | PH 12 | WIP 14 | ARM 0 | BTS 0 | W 1 | S 2`; Irregular, Surprise Attack (-3), Camouflage, Infiltration, Mimetism (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 18 | 0.5 | Rifle, Grenade Launcher, Shock Mine, Boarding Pistol, CCW; Deployable Repeater |
| 2 | 18 | 0.5 | Sniper Rifle, Shock Mine, Boarding Pistol, CCW |
| 3 | 19 | 0 | Rifle, Light Shotgun, Shock Mine, Boarding Pistol, CCW; Deployable Repeater, Forward Observer |
| 4 | 15 | 0 | Boarding Shotgun, D-Charges, Boarding Pistol, CCW; Forward Observer |

### Nahab Aeromobile Team

**November 2026 correction (overrides archived fields):** MOV 15-5; all options gain Surprise Attack (-3).

**ID 1314 · AVA 3 · LI** — `MOV 10-10 | CC 23 | BS 12 | PH 13 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`  
**Common:** Martial Arts L3, Berserk, Courage, Dodge (+5), Immunity (ARM/Critical), Decoy (2), Stealth, No Wound Incapacitation, Terrain (Total), BS Attack (-3), Frenzy, Jump (7.5), Bangbomb (+4).

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 39 | 1 | Red Fury, Zapper, Pistol, Viral CCW (PS=6); Infiltration |
| 2 | 32 | 0 | Boarding Shotgun, Zapper, D-Charges, Pistol, Viral CCW; Infiltration, Specialist Operative |
| 3 | 36 | 0 | SMG, E/Mitter, Zapper, Pistol, Viral CCW; Infiltration, Killer Hacking Device, Hacker |
| 4 | 38 | 1 | Red Fury, Zapper, Pistol, Viral CCW; Parachutist |
| 5 | 31 | 0 | Boarding Shotgun, Zapper, D-Charges, Pistol, Viral CCW; Parachutist, Specialist Operative |
| 6 | 35 | 0 | SMG, E/Mitter, Zapper, Pistol, Viral CCW; Parachutist, Killer Hacking Device, Hacker |

### Al Fasid Regiment

**ID 343 · AVA 3 · HI** — `MOV 10-10 | CC 17 | BS 13 | PH 14 | WIP 14 | ARM 5 | BTS 6 | W 2 | S 5`; Albedo (-3), Warhorse, Minelayer, Sixth Sense, Combat Instinct.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 50 | 1.5 | HMG, Grenade Launcher, Smoke Grenade Launcher, Shock Mine, Heavy Pistol, CCW (PS=6); BS Attack (SR-1) | Janissaries / Armored Assault |
| 2 | 44 | 1.5 | Heavy Rocket Launcher, SMG, Shock Mine, Heavy Pistol, CCW (PS=6); BS Attack (+1SD) | same |

### Naffatûn

**ID 302 · AVA 5 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`; Terrain (Desert).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | Rifle, Light Flamethrower (PS=6), Grenades, Pistol, CCW | Ramah; counts as Ghulam |
| 2 | 11 | 0 | Rifle, Heavy Flamethrower, Pistol, CCW | same |
| 3 | 11 | 0 | As option 1; Lieutenant | same |

### Shihab Remotes

**ID 316 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`; 360º Visor, Courage, Immunity (Shock), Remote Presence, Total Reaction.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CCW (-3) |

### Fanous Remotes

**ID 318 · AVA 3 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`; Repeater, Courage, Mimetism (-3), Remote Presence.

| Opt | Pts | SWC | Loadout / differences |
|---:|---:|---:|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) |

### Burkut, Aerospace Engineering Regiment

**November 2026 correction (overrides archived fields):** LRL (PS=6) 0 SWC; E/Marat (+1B) gains Flash Pulse; Heavy Flamethrower (+1B) replaces AP Mine with Flammenspeer.

**ID 1759 · AVA 2 · HI** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 1 | S 2`  
**Common:** Engineer, Immunity (Shock, Continuous Damage), Mimetism (-3), No Wound Incapacitation, Terrain (Zero-G), Religious Troop, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | Boarding Shotgun (+1B), Panzerfaust, AP Mine, D-Charges, Pistol, CCW | Wildcard; counts as Janissary |
| 2 | 30 | 0.5 | SMG, Light Rocket Launcher (PS=6), D-Charges, Pistol, CCW | same |
| 3 | 26 | 0 | SMG, E/Marat (+1B), AP Mine, D-Charges, Pistol, CCW | same |
| 4 | 28 | 0 | SMG, Heavy Flamethrower (+1B), AP Mine, D-Charges, Pistol, CCW | same |

### Husam Operative Leila Sharif

**ID 849 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`; Religious Troop, Combat Instinct; Killer Hacking Device with Carbonite + Firewall (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Shock Marksman Rifle, E/M Mine, D-Charges, Breaker Pistol, CCW; Hacker | Wildcard; counts as Ghulam |

### Hortlak Janissaries

**ID 1316 · AVA 2 · HI** — `MOV 10-10 | CC 15 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`  
**Common:** MSV1, BS Attack (SR-1), Immunity (Shock), Mimetism (-3), Stealth, Religious Troop, No Wound Incapacitation, Combat Instinct.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | AP SMG, E/Mitter, Pulzar (+1B), Viral Pistol, CCW | Janissaries; counts as Janissary |
| 2 | 31 | 0.5 | K1 Marksman Rifle, Pulzar, Viral Pistol, CCW | same |
| 3 | 31 | 0.5 | AP Sniper Rifle, Viral Pistol, CCW | same |
| 4 | 29 | 0 | AP SMG, Blitzen, Pulzar, Viral Pistol, CCW; Chain of Command | same |
| 5 | 28 | 0 | AP SMG, E/Mitter, Pulzar, Disco Baller, Viral Pistol, CCW; Deactivator | same |

### Janissaries

**ID 308 · AVA 5 · HI** — `MOV 10-10 | CC 18 | BS 14 | PH 14 | WIP 14 | ARM 4 | BTS 6 | W 2 | S 2`; Dodge (+2.5), Religious Troop, BS Attack (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CCW (PS=6) | Janissaries |
| 2 | 38 | 1.5 | HMG, Pulzar, Heavy Pistol, CCW (PS=6) | same |
| 4 | 28 | 0 | Boarding Shotgun, Pulzar, Heavy Pistol, CCW (PS=6); TinBot Firewall (-3) | same |
| 5 | 32 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CCW (PS=6); TinBot Firewall (-3) | same |
| 6 | 36 | 1.5 | Missile Launcher, Pulzar, Heavy Pistol, CCW (PS=6) | same |
| 10 | 35 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CCW; MediKit, Doctor (2W) | same |
| 11 | 31 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CCW; Lieutenant | same |
| 12 | 32 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CCW; TinBot Firewall (-3), Lieutenant | same |

### Namurr Experimental Operative Group

**ID 1315 · AVA 2 · MI** — `MOV 15-5 | CC 21 | BS 13 | PH 12 | WIP 14 | ARM 2 | BTS 6 | W 2 | S 2`  
**Common:** X-Visor, CC Attack (+1B), Courage, Dodge (+3/+2.5), Specialist Operative, Terrain (Total), Climbing Plus, Immunity (Enhanced), BS Attack (+1B).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 44 | 1 | Spitfire, Heavy Pistol, E/Marat, D-Charges, E/M CCW (PS=7) | Ramah / Wildcard |
| 3 | 41 | 0 | Breaker Rifle, Light Shotgun, Heavy Pistol, E/Marat, D-Charges, E/M CCW (PS=7); Tactical Awareness | Ramah / Wildcard |

### Fiddler, Aristeia!'s ex-toymaker

**ID 1564 · AVA 1 · LI** — `MOV 15-10 | CC 18 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 3 | STR 1 | S 2`; CC Attack (+1B), Dodge (+3/+2.5), Engineer, Immunity (Critical), No Wound Incapacitation, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 29 | 0 | **Fiddler FTO**; Contender (+1B), Drop Bears, D-Charges, Breaker Pistol, PARA CCW (-3); Super-Jump | Ramah max 1 |
| 2 | 36 | 0 | Same core weapons; Climbing Plus; includes 1 Jackbot | — |
| 3 | 43 | 0 | Same core weapons; Climbing Plus; includes 2 Jackbots | — |

**Jackbot:** `MOV 15-10 | CC 16 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 1`; Peripheral (Synchronized), Courage, Explode, Climbing Plus; Vulkan Shotgun.

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.523](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/ramah-taskforce/7.26329.523.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements. The later November revision removes the required-choice flags from Maghariba and Rafiq in Mudrae (Armored) Duos.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Ramah Taskforce Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GHULAM | 0 | 5 | * | (Ramah Taskforce) | `ghulam-infantry` |
| NAFFATÛN | 0 | 5 | * | (Ramah Taskforce) | `naffatun` |
| ZHAYEDAN | 0 | 5 | * | (Ramah Taskforce) | `zhayedan` |
| KHAWARIJ | 0 | 5 | * | (Ramah Taskforce) | `khawarijs` |
| SAYIQ | 0 | 1 | — | — | `sayiq-sword-of-allah-tag-support-pilots` |
| BEASTHUNTER FTO | 0 | 1 | — | — | `beasthunters-free-guild` |
| Fiddler FTO | 0 | 1 | — | — | `fiddler-aristeia-s-ex-toymaker` |
| HUSAM | 0 | 1 | — | Spec-Ops | `husam-spec-ops` |

### Mukhtar Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MUKHTAR | 1 | 3 | — | — | `mukhtar-active-response-unit` |

### Janissaries Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| JANISSARY | 1 | 5 | — | — | `janissaires` |
| HORTLAK | 0 | 2 | — | (Janissary) | `hortlak-janissaries` |
| FASID | 0 | 1 | — | — | `al-fasid-regiment` |
| WILD BILL | 0 | 1 | — | — | `wild-bill-legendary-gunslinger` |

### Mudrae (Armored) Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| FASID | 0 | 2 | — | (Mudrae) | `al-fasid-regiment` |
| SHAKUSH | 0 | 2 | — | (Mudrae) | `shakush-light-armored-unit` |
| MAGHARIBA | 0 | 2 | — | — | `maghariba-guard` |
| RAFIQ REMOTE | 0 | 2 | — | FTO | `rafiq-remotes` |
| ZHAYEDAN | 0 | 1 | — | (Maghariba) | `zhayedan` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| NAMURR | 0 | 2 | — | — | `namurr` |
| BURKUT | 0 | 2 | — | (Janissary) | `burkut` |
| TARIK MANSURI | 0 | 1 | — | (Ramah Taskforce) | `tarik-mansuri-khawarij-amir` |
| LEILA SHARIF | 0 | 1 | — | (Ramah Taskforce) | `husam-operative-leila-sharif` |
| YARA HADDAD | 0 | 1 | — | — | `yara-haddad` |
| ROUHANI | 0 | 1 | — | — | `medical-specialist-rahman-rouhani` |
| VALERYA GROMOZ | 0 | 1 | — | — | `valerya-gromoz-mercenary-hacker` |
| CLAIRE LAZHARI | 0 | 1 | — | — | `dr-claire-lazhari-genephilosopher-and-optimate` |

## Costed Fireteam construction and Fireteam Levels — N5.3 (19 November 2026)

This section is **derived tactical guidance**; the preceding canonical chart remains authoritative for legality. All prices, SWC and FTO restrictions below use the pinned **Army 7.26246.158** loadouts in this file; totals cover the linked profiles **only**, never a whole army list. A battle report may predate Army 7.26246.158, so a current priced option substituted for a narrated unit is a **profile-level reconstruction**, not proof of the source's original exact loadout.

**Fireteam Level:** count the largest qualifying set of the **same unit or the same parenthetical counts-as equivalence**, not raw team size ([official N5.3 chart](https://infinitythewiki.com/Fireteam_Bonuses)). Level 1 = shared activation; Level 2 = BS Attack (+1 SD), **not +1 Burst**; Level 3 = +3 Discover/+1 Dodge; Level 4 = +1 BS; Level 5 = Sixth Sense. Benefits are cumulative, and level is recalculated as members leave. At creation Duo is 2 troopers, Haris 3, Core 3–5; formation-family limits, AVA and profile conditions still govern. The [official creation exclusions](https://infinitythewiki.com/Fireteams_Chart) prohibit such cases as marker-state members, Peripherals/controllers, Infiltration and Airborne Deployment.

**Ramah restrictions:** **Core 1; Haris 1; Duo unlimited**. Ramah FT-01 is Duo/Haris/Core and requires at least one **Ghulam, Naffatûn, Zhayedan, Khawarij or Namurr**. Ghulam, Naffatûn, Zhayedan and Leila can count toward a **Ghulam** Level; Khawarij and Tarik share **Khawarij**; Namurr does not count as either automatically. The Mukhtar family is **Duo/Haris only**, with 1–3 Mukhtar members and **no Mukhtar Core**. Janissaries is **Core/Haris only**, must contain a Janissary (Hortlak max two, Al Fasid max one, Wild Bill max one), and Hortlak/Burkut count as Janissary for Level; there is **no Janissary Duo**. Armored Assault is **Duo only**, needs Al Fasid/Shakush/Maghariba/**Rafiq FTO option 3** as a required-choice member, and allows Zhayedan max one plus permitted Wildcards. **Beasthunter FTO option 1** and **Fiddler FTO option 1** are FT-01 only; Fiddler's Jackbot options 2/3 do not link. Sayiq is a separate link participant (not a TAG's peripheral); a TAG Jandab or other Peripheral is never an extra Fireteam body.

**Ancillary-Peripheral restriction — Armored Assault:** Shakush TAG options and **Maghariba option 1 with Jandab** can use a Duo only while Jandab has **not deployed**, or is Disconnected/Null. Deploying/reconnecting it removes the TAG Controller from the Fireteam. Accordingly R4/R5/R6 are **conditional** (keep Jandab undeployed or inactive); the Rafiq FTO is a separate Fireteam member, **not** the Jandab. Other Maghariba options without Jandab avoid that limitation. [N5.3 Peripheral rule](https://infinitythewiki.com/Peripheral).

**Evidence convention:** **Played** means membership/structure was described in the cited repository battle-report digest or linked video; exact modern options may be illustrative. **Recommended** is a legal inference from the pinned chart, not an independently verified battle-report list. **Best** is a tactical recommendation, not a measured win rate.

| ID | Formation / size | Exact profiles (each pts/SWC) | Total pts/SWC | FT Level | Evidence and role |
|---|---|---|---:|---:|---|
| R1 | **Duo** · Mukhtar · Fast visor + hacker | Mukhtar MSV2 Red Fury **34/1** + Mukhtar Hacking Device **29/0.5** | **63/1.5** | **2** | **Best independent assault/scoring Duo**; native Mukhtar team (no Core) |
| R2 | **Duo** · Ramah · Khawarij + Tarik | Khawarij MSV2 Mk12 / NCO **38/0** + Tarik Tactical Awareness AP Rifle **46/0** | **84/0** | **2** | Recommended Super-Jump and Lieutenant-order outlet; Tarik counts as Khawarij |
| R3 | **Duo** · Ramah · Cheap anti-approach Orders | Ghulam NCO Smoke GL **15/1** + Naffatûn Heavy Flamethrower **11/0** | **26/1** | **2** | **Best budget level-2 Duo**; Naffatûn counts as Ghulam |
| R4 | **Duo** · Armored Assault · Maghariba + specialist | Maghariba MULTI HMG / E/M Carbine **72/1.5** + Rafiq Remote FTO Red Fury **19/0.5** | **91/2** | **1** | Recommended TAG plus Sensor/Repeater gun; **only Rafiq FTO option 3** |
| R5 | **Duo** · Armored Assault · Maghariba + Leila | Maghariba MULTI HMG / E/M Carbine **72/1.5** + Leila Sharif KHD **22/0** | **94/1.5** | **1** | **Historically played #061**; [report](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md); current Maghariba option is an illustrative reconstruction |
| R6 | **Duo** · Armored Assault · Double Shakush | Shakush HMG (Continuous Damage) **58/1.5** + Shakush AP Spitfire **56/1.5** | **114/3** | **2** | Legal double-TAG Level 2, but high exposure/cost |
| R7 | **Haris** · Mukhtar · Three specialist channels | Mukhtar MSV2 Red Fury **34/1** + Mukhtar Doctor (+3) **26/0** + Mukhtar Forward Observer **25/0** | **85/1** | **3** | **Best flexible Level 3 Mukhtar Haris** |
| R8 | **Haris** · Ramah · Tarik / Khawarij spearhead | Tarik AP Spitfire **49/1.5** + Khawarij MSV2 Mk12 / NCO **38/0** + Khawarij Doctor (+3) **30/0** | **117/1.5** | **3** | **Played #073 and #061**; [#073](../../notes/battle-reports/071-080-n5-battle-report-tactical-analysis.md), [#061](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md); all three count as Khawarij |
| R9 | **Haris** · Janissaries · HMG + succession + repair | Janissary HMG **38/1.5** + Hortlak Chain of Command **29/0** + Burkut Boarding Shotgun/Panzerfaust (Engineer) **28/0** | **95/1.5** | **3** | **Best all-round protected Level 3 Janissary Haris**; Hortlak and Burkut count as Janissary |
| R10 | **Haris** · Ramah · Ghulam/Naffatûn/Zhayedan | Ghulam NCO Smoke GL **15/1** + Naffatûn Heavy Flamethrower **11/0** + Zhayedan AP Sniper **27/0.5** | **53/1.5** | **3** | **Best low-cost Level 3 ranged-defense Haris**; all three count as Ghulam |
| R11 | **Haris** · Ramah · Ghulam gun with cheap MSV2 | Ghulam NCO Smoke GL **15/1** + Zhayedan HMG **31/1.5** + Yara Haddad AP Marksman Rifle **24/0** | **70/2.5** | **2** | Recommended smoke + gun + MSV2; Yara does not count as Ghulam |
| R12 | **Haris** · Janissaries · HMG/K1/utility | Janissary HMG **38/1.5** + Hortlak K1 Marksman Rifle **31/0.5** + Wild Bill Rifle **24/0** | **93/2** | **2** | Recommended close-to-medium engagement; Wild Bill does not count as Janissary |
| R13 | **Core (4)** · Ramah · Documented defensive medics | Zhayedan HMG **31/1.5** + Ghulam Forward Observer **12/0** + Ghulam Doctor (+3) **15/0** + Rouhani Doctor (+1) **21/0** | **79/1.5** | **3** | **Played #073 four-body Core**; [report](../../notes/battle-reports/071-080-n5-battle-report-tactical-analysis.md). The 3 Ghulam-equivalent members set Level 3; Rouhani does not |
| R14 | **Core (4)** · Ramah · Fast Khawarij mixed gun | Khawarij MSV2 Mk12 / NCO **38/0** + Khawarij Doctor (+3) **30/0** + Tarik AP Spitfire **49/1.5** + Yara Haddad AP Marksman Rifle **24/0** | **141/1.5** | **3** | Recommended; Tarik counts Khawarij, Yara does not; four bodies yield Level 3 |
| R15 | **Core (4)** · Janissaries · Janissary full protection | Janissary HMG **38/1.5** + Janissary BSG + TinBot **28/0** + Hortlak Chain of Command **29/0** + Burkut Boarding Shotgun/Panzerfaust (Engineer) **28/0** | **123/1.5** | **4** | Recommended protected Level 4, four Janissary-equivalent troopers |
| R16 | **Core (4)** · Ramah · Ghulam-level efficient midfield | Ghulam NCO Smoke GL **15/1** + Zhayedan HMG **31/1.5** + Naffatûn Heavy Flamethrower **11/0** + Leila Sharif KHD **22/0** | **79/2.5** | **4** | **Best economical Level 4 Core**: Zhayedan/Naffatûn/Leila all count as Ghulam |
| R17 | **Core (5)** · Ramah · Level 5 Ghulam-equivalent Core | Ghulam NCO Smoke GL **15/1** + Zhayedan HMG **31/1.5** + Naffatûn Heavy Flamethrower **11/0** + Leila Sharif KHD **22/0** + Ghulam Doctor (+3) **15/0** | **94/2.5** | **5** | **Best balanced Level 5 Ramah Core**; five Ghulam-equivalent troopers and real specialist support |
| R18 | **Core (5)** · Janissaries · Five-body armored recovery | Janissary HMG **38/1.5** + Janissary BSG + TinBot **28/0** + Hortlak Chain of Command **29/0** + Burkut Boarding Shotgun/Panzerfaust (Engineer) **28/0** + Hortlak K1 Marksman Rifle **31/0.5** | **154/2** | **5** | Recommended Level 5 Janissary-equivalent Core; legal Hortlak max two |
| R19 | **Core (5)** · Ramah · Tarik + four Khawarij | Tarik AP Spitfire **49/1.5** + Khawarij MSV2 Mk12 / NCO **38/0** + Khawarij Doctor (+3) **30/0** + Khawarij Chain of Command / Disco **33/0** + Khawarij Heavy Rocket Launcher **29/1** | **179/2.5** | **5** | **Played archetype #227 (lost 7–1)**; [report](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md). Profile costs are current examples, not the confirmed historical loadout; impressive Level 5 but vulnerable mission concentration |
| R20 | **Core (5)** · Ramah · Budget Core with FTO screen | Ghulam rifle **11/0** + Ghulam Doctor (+3) **15/0** + Ghulam rifle Lieutenant **11/0** + Naffatûn Heavy Flamethrower **11/0** + Beasthunter FTO HFT/Panzerfaust **9/0** | **57/0** | **4** | Recommended 57-point mission/order shell; Beasthunter is **option 1 FTO only**, does not count as Ghulam |

**Report/recording caution:** [#073](../../notes/battle-reports/071-080-n5-battle-report-tactical-analysis.md) narrates a **four-body Zhayedan/Ghulam/Rouhani Core alongside a separate Tarik/Khawarij Haris**; [#061](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md) narrates the **Maghariba/Leila Duo** but has a historical faction-label inconsistency. [#227](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md) describes a costly Tarik + Khawarij Core that failed on objectives, which is why it is **not** the preferred general-purpose five-body shell. [Ramah N5 faction focus](https://www.youtube.com/watch?v=qfq4388HAzM) discusses Fireteam and list-building choices but is not used as evidence that the unsourced priced variants in this table were fielded in that recording.

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| AL FASID Regiment | 343 | Janissaries Fireteams (HARIS/ CORE): 0–1; FASID<br>Mudrae (Armored) Fireteams (DUO): 0–2; FASID (Mudrae) |
| BEASTHUNTERS Free Guild | 1570 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–1; BEASTHUNTER FTO |
| BURKUT, Aerospace Engineering Regiment | 1759 | Wildcards: 0–2; BURKUT (Janissary) |
| Dr. Claire Lazhari, Genephilosopher and Optimate | 1894 | Wildcards: 0–1; CLAIRE LAZHARI |
| Fiddler, Aristeia!'s ex-toymaker | 1564 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–1; Fiddler FTO |
| GHULAM Infantry | 301 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–5 *; GHULAM (Ramah Taskforce) |
| HORTLAK Janissaries | 1316 | Janissaries Fireteams (HARIS/ CORE): 0–2; HORTLAK (Janissary) |
| Husam Operative LEILA SHARIF | 849 | Wildcards: 0–1; LEILA SHARIF (Ramah Taskforce) |
| HUSAM SPEC-OPS | 1916 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–1; HUSAM Spec-Ops |
| JANISSARIES | 308 | Janissaries Fireteams (HARIS/ CORE): 1–5; JANISSARY |
| KHAWARIJS | 303 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–5 *; KHAWARIJ (Ramah Taskforce) |
| MAGHARIBA GUARD | 309 | Mudrae (Armored) Fireteams (DUO): 0–2; MAGHARIBA |
| Medical Specialist RAHMAN ROUHANI | 1549 | Wildcards: 0–1; ROUHANI |
| MUKHTAR Active Response Unit | 1313 | Mukhtar Fireteams (DUO/ HARIS): 1–3; MUKHTAR |
| NAFFATÛN | 302 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–5 *; NAFFATÛN (Ramah Taskforce) |
| NAMURR Experimental Operative Group | 1315 | Wildcards: 0–2; NAMURR |
| RAFIQ REMOTES | 315 | Mudrae (Armored) Fireteams (DUO): 0–2; RAFIQ REMOTE FTO |
| SAYIQ, Sword of Allah TAG Support Pilots | 1849 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–1; SAYIQ |
| SHAKUSH Light Armored Unit | 1546 | Mudrae (Armored) Fireteams (DUO): 0–2; SHAKUSH (Mudrae) |
| TARIK MANSURI, Khawarij Amir | 319 | Wildcards: 0–1; TARIK MANSURI (Ramah Taskforce) |
| VALERYA GROMOZ, Mercenary Hacker | 464 | Wildcards: 0–1; VALERYA GROMOZ |
| WILD BILL, Legendary Gunslinger | 1482 | Janissaries Fireteams (HARIS/ CORE): 0–1; WILD BILL |
| YARA HADDAD, Intel Ops Mutafawiq Officer | 1548 | Wildcards: 0–1; YARA HADDAD |
| ZHAYEDAN Intervention Troops | 305 | Ramah Taskforce Fireteams (HARIS/ CORE/ DUO): 0–5 *; ZHAYEDAN (Ramah Taskforce)<br>Mudrae (Armored) Fireteams (DUO): 0–1; ZHAYEDAN (Maghariba) |

## Reinforcement Fireteams — Melek Reaction Group

**Linked Army ID:** 499  
**Source slug:** `melek-reaction-group`  
**Source chart-level spec:** Core `0`, Haris `0`, Duo `0`. The source nevertheless explicitly defines named Reinforcement Fireteams below; those named rows are preserved verbatim rather than discarded because of the chart-level zero values.

### Reinforcement roster index

| Unit ID | Reinforcement unit | AVA | Type | Notes |
|---:|---|---:|---|---|
| 1654 | Hafza Unit REINF. | 2 | LI | Wildcard; counts as Sekban REINF. |
| 1656 | Korsan, Corsairs of the Gate REINF. | 2 | LI | Sekban team; source chart marks FTO |
| 1662 | Al Hawwa' Unit REINF. | 2 | SK | Sekban and Azra'il teams |
| 1664 | Nasmat Remotes REINF. | 2 | REM | Peripheral (Servant) |
| 1660 | Burkut REINF. | 2 | HI | Wildcard; counts as Sekban REINF. |
| 1666 | Rahman Rouhani REINF. | 1 | LI | Wildcard |
| 1658 | Djanbazan Tactical Group REINF. | 1 | MI | Wildcard |
| 1659 | Sekban, Naval Special Unit REINF. | 4 | MI | Native reinforcement Fireteam anchor |
| 1655 | Odalisques REINF. | 2 | LI | Sekban team |
| 1665 | Leila Sharif REINF. | 1 | LI | Wildcard |
| 1663 | Rafiq Remotes REINF. | 1 | REM | Wildcard |
| 1657 | Hakims REINF. | 2 | MI | FTO profiles in Sekban team |
| 1661 | Azra'il REINF. | 2 | HI | Native Duo anchor |

### RFT-01 — Sekban Reinforcement Fireteams

**Types:** Core, Haris, Duo

| Member | Unit ID | Min | Max | Counts as | Restriction / notes |
|---|---:|---:|---:|---|---|
| Sekban REINF. | 1659 | 1 | 4 | — | native anchor |
| Odalisque REINF. | 1655 | 0 | 2 | — | — |
| Hakim FTO REINF. | 1657 | 0 | 2 | — | FTO profiles only |
| Korsan REINF. | 1656 | 0 | 2 | — | source chart comment `FTO` |
| Hawwa' REINF. | 1662 | 0 | 2 | — | — |

### RFT-02 — Azra'il Reinforcement Fireteam

**Types:** Duo

| Member | Unit ID | Min | Max | Notes |
|---|---:|---:|---:|---|
| Azra'il REINF. | 1661 | 1 | 2 | native anchor |
| Hawwa' REINF. | 1662 | 0 | 1 | — |

### Reinforcement Wildcards

| Unit | Unit ID | Max | Counts as | Notes |
|---|---:|---:|---|---|
| Hafza REINF. | 1654 | 2 | Sekban REINF. | source `(SEKBAN REINF)` |
| Burkut REINF. | 1660 | 2 | Sekban REINF. | source chart spells member slug `reinf-burtuk`; normalized to actual unit `reinf-burkut` |
| Djanbazan REINF. | 1658 | 1 | — | — |
| Rafiq Remote REINF. | 1663 | 1 | — | — |
| Leila Sharif REINF. | 1665 | 1 | — | — |
| Rouhani REINF. | 1666 | 1 | — | — |

No source-defined exception permits mixing these Reinforcement troops into Ramah's main Fireteams.

## Provenance and validation

- Corvus Belli Army-derived source revision: `7.26246.158`
- Army data changed on: `2026-09-03`
- Ramah source path: `n5/ramah-taskforce/7.26246.158.json`
- Ramah source blob: `19015770025b60a73cda1e41b59766ea9a778afd`
- Linked reinforcement source: `n5/melek-reaction-group/7.26246.158.json`
- Melek source blob: `1c4c1854468cb733649b98ed12d41317afc6c551`
- InfinityDB commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`
- Generated / verified: `2026-10-15`

Validation performed:

1. Standard roster count reconciled to 37 logical Ramah units; optional Spec-Ops / Team-Ops separated.
2. Generic `factions: []` mercenary catalogue excluded.
3. All standard Ramah unit sections include current base profile data and source loadout points/SWC.
4. Main Fireteam membership, min/max, required-choice sets, Counts-as labels, Wildcards, and FTO restrictions reconciled against the source chart.
5. Rafiq, Beasthunter, and Fiddler FTO restrictions point to existing source loadouts.
6. Reverse Fireteam index reconciled to the canonical chart.
7. Melek Reaction Group roster and named Reinforcement Fireteams kept separate from the main chart.
8. Source typo `reinf-burtuk` in the reinforcement Wildcard chart is explicitly normalized to the actual `reinf-burkut` unit rather than creating a phantom unit.

**Tactical and purchasing analysis:** [Ramah Taskforce faction notes](../../notes/factions/ramah-taskforce.md). The roster, profile, Fireteam and validation sections above remain authoritative.
