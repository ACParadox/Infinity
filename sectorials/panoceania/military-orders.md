---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 103
sectorial_slug: military-orders
sectorial_name: Military Orders
parent_faction: PanOceania
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Military Orders roster, standard loadouts, canonical Fireteam chart, and reverse Fireteam index. Confessor Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Military Orders

## Overview and provenance

Repository-native reference for **Military Orders** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Military Orders source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **36-unit standard Military Orders roster** and the complete Military Orders `fireteamChart` in the pinned Army source.
- Soldier of Fortune entries with empty faction lists are excluded from the base roster.
- `Confessor Spec-Ops` and `Confessor Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart in this file, not from an `FTO` loadout name by itself. The Clipper Dronbot is the important Military Orders example: it has an FTO-labelled option but no Military Orders Fireteam-chart row.
- Parenthetical Army-chart comments such as `(Crosier)`, `(Order Sergeant)`, and `(Knight Hospitaller)` are **Counts-as / equivalence labels**, not restrictions on which Fireteam a Wildcard may join.
- Counts-as comments attached to a native member row are row-specific unless the same equivalence is separately present in another row.
- Knights of Santiago profiles with Combat Jump explicitly **cannot be part of a Fireteam**.
- Only one Joan of Arc may be selected across Joan v1 and Joan v2.
- Linked Reinforcement section: **Code: Capital** (`army_id: 199`). No Reinforcement Fireteam rows are merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Military Orders |
| Parent faction | PanOceania |
| Army ID | 103 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 36 |
| Optional-mode units | Confessor Spec-Ops; Confessor Team-Ops |
| Reinforcement roster | Code: Capital (`199`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Military Order Curators | 1587 | 1 | LI | Regular | Military Orders; Order Sergeants |
| PanOceanian Black Friars | 771 | 2 | MI | Regular | Military Orders; Order Sergeants |
| Bulleteer Armbots | 35 | 2 | REM | Regular | Order Sergeants; Velox |
| Tikbalang of Montesa | 33 | 1 | TAG | Regular | — |
| Infirmarers of Saint Lazarus | 1487 | 3 | MI | Regular | Military Orders; Order Sergeants; Velox |
| Order Sergeants | 24 | 4 | LI | Regular | Military Orders and Order Sergeants, FTO profiles only |
| Trinitarian Tertiaries | 1527 | 3 | SK | Regular | — |
| Coadjutor Crosiers | 1560 | T | LI | Regular | Military Orders required-choice |
| Warcors | 50 | 1 | LI | Irregular | — |
| Sierra Dronbots | 17 | 2 | REM | Regular | — |
| Joan of Arc | 20 | 1 | HI | Regular | Crusade; counts as Knight Hospitaller |
| Knights of Santiago | 27 | 3 | HI | Regular | Military Orders / Order Sergeants / Crusade, FTO profiles only |
| Raveneye Officers | 1588 | 1 | LI | Regular | — |
| Knights of Montesa | 28 | 1 | HI | Regular | Wildcard, FTO profile only |
| Pathfinder Dronbots | 16 | 2 | REM | Regular | — |
| Mulebots | 38 | 2 | REM | Regular | — |
| Knights of the Holy Sepulchre | 29 | 2 | HI | Regular | — |
| Joan of Arc v2 | 42 | 1 | HI | Regular | Crusade; Velox |
| Gabriele De Fersen | 40 | 1 | HI | Regular | Wildcard; counts as Knight Hospitaller |
| Knights Hospitaller | 6 | 5 | HI | Regular | Crusade, FTO profiles only |
| Clipper Dronbot | 18 | 1 | REM | Regular | —; FTO-labelled option has no MO chart row |
| Palbots | 37 | 2 | REM | Peripheral | — |
| Crusader Brethren | 43 | 3 | MI | Regular | — |
| Peacemaker Armbots | 36 | 2 | REM | Regular | — |
| Motorized Knights of Montesa | 1209 | 2 | HI | Regular | Velox required-choice |
| Seraphs | 34 | 2 | TAG | Regular | — |
| Indigo Brother Konstantinos | 47 | 1 | LI | Regular | Wildcard, FTO profile only; counts as Crosier / Order Sergeant |
| Knight Hospitaller Kyle Hawkins | 1586 | 1 | HI | Regular | Wildcard; counts as Knight Hospitaller |
| Padre-Inquisidor Mendoza | 1562 | 1 | HI | Regular | Wildcard, FTO profile only |
| Teutonic Knights | 30 | 3 | HI | Regular | Military Orders required-choice |
| Knight of Justice | 1489 | 2 | HI | Regular | Wildcard; counts as Knight Hospitaller |
| Team Crux Father-Knights | 1815 | 1 | HI | Regular | Wildcard, FTO profiles only |
| Knight Commander | 1561 | 1 | MI | Regular | Military Orders; counts as Crosier in that row |
| Fugazi Dronbot | 19 | 1 | REM | Regular | — |
| Tech-Bees | 935 | 1 | LI | Regular | — |
| Dart, Optimate Huntress | 1130 | 1 | SK | Regular | — |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Confessor Spec-Ops | 1913 | Spec-Ops | Military Orders and Order Sergeants rows, max 1 when Spec-Ops mode is in use |
| Confessor Team-Ops | 1927 | Team-Ops | No ordinary Military Orders Fireteam row |

## Unit details

### Military Order Curators

**ID 1587 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Immunity (Shock), Religious Troop, Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0 | Combi Rifle, D-Charges, AP Mine, Pistol, CCW; GizmoKit | Military Orders max 1; Order Sergeants max 1 |
| 2 | 18 | 0 | As 1 + Deployable Cover | same |
| 3 | 20 | 0 | Combi Rifle, D-Charges, AP Mine, Armed Turret (Marksman Rifle), Pistol, CCW; GizmoKit | same |

In the Order Sergeants Fireteam row, Curator counts as **Order Sergeant**. That equivalence is not present in the general Military Orders row.

### PanOceanian Black Friars

**ID 771 · AVA 2 · MI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Albedo (-6), Combat Instinct, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 24 | 0 | Thunderbolt (+1B), Nanopulser, Pistol, CCW | Military Orders max 2; Order Sergeants max 1 |
| 3 | 27 | 0 | MULTI Rifle, Nanopulser, Drop Bears, Pistol, CCW; Biometric Visor; Discover (+3) | same |
| 4 | 22 | 1.5 | Heavy Rocket Launcher, Nanopulser, MULTI Pistol (+1B), CCW | same |

### Bulleteer Armbots

**ID 35 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Mimetism (-6).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun (+1B), PARA CCW (-3) | Order Sergeants max 1; Velox max 2 |
| 2 | 22 | 1 | Spitfire, PARA CCW (-3) | same |

### Tikbalang of Montesa

**ID 33 · AVA 1 · TAG** — `MOV 15-10 | CC 17 | BS 15 | PH 15 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), Remote Presence, Mimetism (-3), Climbing Plus, Tactical Awareness, BS Attack (SR-1), CC Attack (-3), Courage, Dodge (PH=11), Terrain (Total), GizmoKit (PH=13).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 3 | 68 | 1.5 | **TIKBALANG OF MONTESA**; HMG, Heavy Flamethrower, DA CCW (PS=5); Crabbot | — |

**Verified against an Infinity Army profile screenshot supplied 23 November 2026:** this MO Tikbalang has **Tactical Awareness, not NCO**; additionally CC Attack (-3), Dodge (PH=11), Terrain (Total), and DA CCW (PS=5). It has **no Shock Mines**, no Lieutenant option, and no Fireteam access. Do not import Kestrel Tikbalang loadouts or the Seraph's NCO.

### Infirmarers of Saint Lazarus

**ID 1487 · AVA 3 · MI** — `MOV 15-5 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L1, Doctor, Dodge (+2.5), Stealth, Religious Troop, Terrain (Total), MediKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, Boarding Pistol, Shock CCW | Military Orders max 1; Order Sergeants max 1; Velox max 1 |
| 2 | 17 | 0 | Boarding Shotgun, Boarding Pistol, Shock CCW | same |

In the Order Sergeants row, Infirmarer counts as **Order Sergeant**. It has no such equivalence in the Military Orders or Velox rows.

### Order Sergeants

**ID 24 · AVA 4 · LI** — `MOV 10-10 | CC 18 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | **ORDER SERGEANT FTO**; Combi Rifle, Nanopulser, Pistol, CCW | Military Orders max 3; Order Sergeants min 1/max 3 |
| 3 | 15 | 1.5 | **ORDER SERGEANT FTO**; Heavy Rocket Launcher, Assault Pistol, CCW | same |
| 5 | 18 | 0.5 | **ORDER SERGEANT FTO**; Combi Rifle, Nanopulser, Pitcher, Pistol, CCW; Hacking Device, Hacker | same |
| 14 | 17 | 0 | **ESCORT SERGEANT**; Combi Rifle, Nanopulser, Pistol, CCW; AUXBOT | — |
| 15 | 22 | 1.5 | **ESCORT SERGEANT**; Heavy Rocket Launcher, Assault Pistol, CCW; Neurocinetics; AUXBOT | — |
| 16 | 22 | 0.5 | **ESCORT SERGEANT**; Combi Rifle, Nanopulser, Pistol, CCW; Hacking Device, Hacker; AUXBOT | — |

The FTO profiles count as **Crosier** when used in the Military Orders Fireteam row.

### Trinitarian Tertiaries

**Verified against Army screenshot (23 November 2026).** Shared Hidden Deployment is available to **all six** options. It is optional: a trooper kept Hidden does not add its Regular Order to the pool until revealed; normal Camouflage deployment retains the order. A Minelayer profile may predeploy its Shock Mine or Deployable Repeater even while its Trinitarian starts Hidden (subject to the Minelayer/Infiltration restrictions). The screenshot lists **no Deactivator**. The FO Submachine Gun is **PS 6**, with **no printed (+1SD)**.

**ID 1527 · AVA 3 · SK** — `MOV 10-10 | CC 18 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Camouflage, **Hidden Deployment**, Infiltration, Mimetism (-6), Religious Troop, Stealth, Surprise Attack (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 1.5 | MULTI Sniper Rifle, Pistol, CCW | — |
| 2 | 24 | 0 | Boarding Shotgun, D-Charges, Shock Mine, Pistol, CCW; Killer Hacking Device, Hacker | — |
| 3 | 22 | 0 | Boarding Shotgun, D-Charges, Flash Pulse, Shock Mine, Pistol, CCW; Forward Observer | — |
| 4 | 23 | 1 | As 3; Minelayer | — |
| 5 | 23 | 0 | Submachine Gun (PS 6), Flash Pulse, D-Charges, Shock Mine, Pistol, CCW; Forward Observer | — |
| 6 | 23 | 1 | Boarding Shotgun, Flash Pulse, D-Charges, Pistol, CCW; Deployable Repeater; Minelayer, Forward Observer | — |

### Coadjutor Crosiers

**ID 1560 · AVA Total · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | Combi Rifle, Pistol, CCW | Military Orders required-choice, max 5 |
| 2 | 12 | 0 | Combi Rifle, Blitzen, Pistol, CCW | same |
| 3 | 19 | 1 | MULTI Sniper Rifle, E/M Mine, Pistol, CCW; Minelayer | same |
| 4 | 18 | 1 | Spitfire, Pistol, CCW; X Visor | same |
| 5 | 13 | 0 | Combi Rifle, Pistol, CCW; MediKit, Paramedic | same |
| 6 | 24 | 1 | HMG, Pistol, CCW; MSV2 | same |
| 7 | 13 | 0 | Combi Rifle, Pistol, CCW; Commlink (+1), Specialist Operative | same |

### Warcors

**ID 50 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense | — |

### Sierra Dronbots

**ID 17 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Joan of Arc

**ID 20 · AVA 1 · HI** — `MOV 10-10 | CC 23 | BS 15 | PH 15 | WIP 15 | ARM 5 | BTS 6 | W 2 | S 2`. Martial Arts L3, Inspiring Leadership, Frenzy, Stealth, NWI, Religious Troop, Tactical Awareness, Number 2, BS Attack (SR-1), X Visor.

All profiles: MULTI Rifle, Pulzar (+1B), Pistol, EXP CCW.

| Opt | Pts | SWC | Differences | FT |
|---:|---:|---:|---|---|
| 1 | 47 | 0 | Chain of Command; Non-Specialist | Crusade max 1; counts as Knight Hospitaller |
| 2 | 53 | 0 | Chain of Command; Non-Specialist; Strategic Deployment | same |
| 3 | 47 | +1 | Lieutenant | same |
| 4 | 51 | +1 | Lieutenant (+1 Command Token) | same |
| 5 | 53 | +1 | Lieutenant; Strategic Deployment | same |

Only one Joan of Arc may be selected across IDs 20 and 42.

### Knights of Santiago

**ID 27 · AVA 3 · HI** — `MOV 15-5 | CC 23 | BS 14 | PH 13 | WIP 13 | ARM 4 | BTS 3 | W 2 | S 2`. Martial Arts L1, Frenzy, Dodge (+2.5), Specialist Operative, Stealth, Religious Troop, Terrain (Zero-G), 360º Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 1.5 | **KNIGHT OF SANTIAGO FTO**; Spitfire, E/M Grenades, D-Charges, Boarding Pistol, DA CCW | MO max 2; Order Sergeants max 1; Crusade max 2 |
| 2 | 31 | 0 | **KNIGHT OF SANTIAGO FTO**; MULTI Rifle, D-Charges, Boarding Pistol, DA CCW; KHD, TinBot: Firewall (-3), Hacker | same |
| 3 | 38 | 0 | Boarding Shotgun (+1B), Flash Pulse, D-Charges, Shock Mine, Boarding Pistol, DA CCW; Combat Jump, Super-Jump (Jet Propulsion), KHD, Hacker | **cannot join Fireteams** |
| 4 | 36 | 0 | Boarding Shotgun (+1B), Flash Pulse, D-Charges, Shock Mine, Boarding Pistol, DA CCW; Combat Jump, Super-Jump (Jet Propulsion) | **cannot join Fireteams** |
| 5 | 33 | 0 | **KNIGHT OF SANTIAGO FTO**; Lieutenant; Spitfire, E/M Grenades, D-Charges, Boarding Pistol, DA CCW | MO / Order Sergeants / Crusade as above |
| 6 | 31 | 0 | **KNIGHT OF SANTIAGO FTO**; Lieutenant; MULTI Rifle, D-Charges, Boarding Pistol, DA CCW; KHD, TinBot: Firewall (-3), Hacker | same |

Army source note: **Options with Combat Jump cannot be part of a Fireteam.**

### Raveneye Officers

**ID 1588 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Minelayer, Forward Observer, Immunity (Shock), Deactivator.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 12 | 0 | SMG, E/Marat, Flash Pulse, E/M Mine, Pistol, CCW | — |
| 2 | 12 | 0 | SMG, E/Marat, Flash Pulse, Cybermine, Pistol, CCW | — |

### Knights of Montesa

**ID 28 · AVA 1 · HI** — `MOV 10-10 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L2, Limited Cover, Mimetism (-3), Religious Troop, Impetuous, Terrain (Aquatic/Jungle), BS Attack (SR-1).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 32 | 1.5 | Red Fury, Boarding Pistol, DA CCW; Forward Deployment (+20) | — |
| 3 | 26 | 0 | Boarding Shotgun, Boarding Pistol, DA CCW; MediKit, Paramedic; Forward Deployment (+20) | — |
| 5 | 20 | 0 | **KNIGHTS OF MONTESA FTO**; Boarding Shotgun, Blitzen, Boarding Pistol, DA CCW; MediKit, Paramedic | Wildcard max 1 |
| 6 | 35 | 1.5 | Spitfire, Drop Bears, Boarding Pistol, DA CCW; Forward Deployment (+20) | — |

### Pathfinder Dronbots

**ID 16 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Repeater, Deactivator, Triangulated Fire, Forward Observer, Sensor, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | — |
| 2 | 17 | 0 | As 1; Tactical Awareness | — |

### Mulebots

**ID 38 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Deactivator, Repeater, PARA CCW (-3) | — |
| 2 | 14 | 0.5 | EVO Hacking Device, Hacker, PARA CCW (-3) | — |
| 3 | 17 | 0 | Repeater, Combi Rifle, PARA CCW (-3); Total Reaction | — |

### Knights of the Holy Sepulchre

**ID 29 · AVA 2 · HI** — `MOV 15-5 | CC 22 | BS 14 | PH 13 | WIP 13 | ARM 5 | BTS 9 | W 2 | S 5`. Holoprojector, Surprise Attack (-3), Natural Born Warrior, Stealth, Religious Troop, Warhorse, BS Attack (SR-1).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 53 | 0 | MULTI Marksman Rifle (+1B), Heavy Pistol, Shock CCW (PS=6); Multispectral Visor L1 | — |
| 4 | 53 | 1 | AP HMG, Heavy Pistol, Shock CCW (PS=6); NCO | — |

### Joan of Arc v2 (Mobility Armor)

**ID 42 · AVA 1 · HI** — `MOV 15-5 | CC 23 | BS 15 | PH 14 | WIP 15 | ARM 3 | BTS 6 | W 2 | S 2`. Martial Arts L3, Inspiring Leadership, Frenzy, NWI, Stealth, Religious Troop, Tactical Awareness, Number 2, Terrain (Total), X Visor.

All profiles: AP Spitfire, Pulzar (+1B), Pistol, EXP CCW.

| Opt | Pts | SWC | Differences | FT |
|---:|---:|---:|---|---|
| 2 | 45 | 1.5 | Chain of Command; Non-Specialist | Crusade max 1; counts as Knight Hospitaller; Velox required-choice max 1 |
| 3 | 51 | 1.5 | Chain of Command; Non-Specialist; Strategic Deployment | same |
| 4 | 45 | 1 | Lieutenant | same |
| 5 | 49 | 1 | Lieutenant (+1 Command Token) | same |
| 6 | 51 | 1 | Lieutenant; Strategic Deployment | same |

Only one Joan of Arc may be selected across IDs 20 and 42.

### Father-Officer Gabriele De Fersen

**ID 40 · AVA 1 · HI** — `MOV 15-5 | CC 22 | BS 14 | PH 14 | WIP 14 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L3, Dodge (+2.5), Stealth, Religious Troop, Hacking Device with Trinity (+1SD), Hacker.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 42 | 0.5 | MULTI Rifle, Light Flamethrower, Flash Pulse, Pistol, AP+Shock CCW | Wildcard max 1; counts as Knight Hospitaller |
| 2 | 46 | 1.5 | Spitfire, Flash Pulse, Pistol, AP+Shock CCW | same |
| 3 | 42 | 0.5 | As 1; Lieutenant | same |
| 4 | 46 | 1.5 | As 2; Lieutenant | same |

### Knights Hospitaller

**ID 6 · AVA 5 · HI** — `MOV 10-10 | CC 22 | BS 14 | PH 14 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L2, Frenzy, Stealth, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 27 | 0 | **KNIGHT HOSPITALLER FTO**; MULTI Rifle, Pistol, DA CCW; TinBot: Firewall (-3) | Crusade min 1/max 5 |
| 3 | 32 | 1.5 | **KNIGHT HOSPITALLER FTO**; HMG, Pistol, DA CCW | same |
| 4 | 26 | 0 | **KNIGHT HOSPITALLER FTO**; Boarding Shotgun, E/Mitter, Pistol, DA CCW | same |
| 7 | 30 | 0 | **KNIGHT HOSPITALLER FTO**; MULTI Rifle, Pistol, DA CCW; MediKit, Doctor | same |
| 8 | 27 | 0 | **KNIGHT HOSPITALLER FTO**; Lieutenant; MULTI Rifle, Pistol, DA CCW; TinBot: Firewall (-3) | same |
| 9 | 32 | 0 | Boarding Shotgun, Contender, D-Charges, Pistol, DA CCW; Forward Deployment (+20) | — |
| 10 | 32 | 1 | **KNIGHT HOSPITALLER FTO**; Lieutenant; HMG, Pistol, DA CCW | Crusade min 1/max 5 |

### Clipper Dronbot

**ID 18 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) | — |
| 5 | 19 | 1.5 | **CLIPPER DRONBOT FTO**; Missile Launcher (+1B), PARA CCW (-3) | **—; no Military Orders chart row** |

The FTO label on option 5 does not itself grant Military Orders Fireteam access.

### Palbots

**ID 37 · AVA 2 · REM · Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3) | — |

### Crusader Brethren

**ID 43 · AVA 3 · MI** — `MOV 10-10 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Martial Arts L2, Parachutist, Combat Jump, Super-Jump (Jet Propulsion), Combat Instinct, Religious Troop, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 23 | 0 | Boarding Shotgun, D-Charges, Disco Baller, Pistol, E/M CCW | — |
| 4 | 28 | 0 | MULTI Rifle, Light Flamethrower (+1B), Pistol, E/M CCW | — |
| 5 | 31 | 1.5 | Spitfire, Pistol, E/M CCW | — |
| 6 | 23 | 0 | Boarding Shotgun, Flash Pulse, D-Charges, Pistol, E/M CCW; Forward Observer | — |

### Peacemaker Armbots

**ID 36 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Forward Deployment (+20), Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3 | — |
| 3 | 24 | 0.5 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3B | — |
| 4 | 23 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); no Auxbot | — |
| 5 | 27 | 0 | As 4; AUXBOT_3 | — |

AUXBOT_3 carries Heavy Flamethrower, Shock Mine, PARA CCW (-3); AUXBOT_3B adds Minelayer.

### Motorized Knights of Montesa

**ID 1209 · AVA 2 · HI** — `MOV 20-15 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 4`. Motorcycle, Martial Arts L2, Limited Cover, Dodge (+2.5), Immunity (Shock), Mimetism (-3), Religious Troop, Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Boarding Shotgun, Boarding Pistol, DA CCW | Velox required-choice max 2 |
| 2 | 26 | 0 | MULTI Rifle, Boarding Pistol, DA CCW | same |
| 3 | 29 | 1 | Red Fury, Boarding Pistol, DA CCW | same |
| 4 | 23 | 0 | Boarding Shotgun, Boarding Pistol, DA CCW; MediKit, Paramedic | same |

### Seraphs

**ID 34 · AVA 2 · TAG** — `MOV 15-10 | CC 23 | BS 15 | PH 16 | WIP 13 | ARM 7 | BTS 6 | W 3 | S 7`. ECM: Guided (-6), Martial Arts L1, BS Attack (SR-1), Remote Presence, Tactical Awareness, NCO, Religious Troop, Dodge (+2"), Dodge (PH=12), GizmoKit (PH=13), Super-Jump (Jet Propulsion), Super-Jump (+3").

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 72 | 1.5 | AP Spitfire, Pulzar, EXP CCW (PS=4); AUXBOT_2; Crabbot | — |
| 2 | 74 | 1.5 | MULTI HMG, Pulzar (+1B), EXP CCW (PS=4); Crabbot | — |

**N5 Seraph profile cross-check:** Human Sphere's N5 listing specifies Dodge PH=12, Dodge (+2"), GizmoKit PH=13, Super-Jump (Jet Propulsion), Super-Jump (+3"), and EXP CCW PS=4. These printed overrides apply instead of default PH for those specific actions. Both Seraph options have NCO; MO Tikbalang does not. [Seraph N5 profile](https://human-sphere.com/Seraph).

### Indigo Brother Konstantinos

**ID 47 · AVA 1 · LI** — `MOV 10-10 | CC 18 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. MSV1, CC Attack (-3), Mimetism (-3), Specialist Operative, Sensor, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | **BROTHER KONSTANTINOS FTO**; MULTI Rifle, D-Charges, Disco Baller, Boarding Pistol, CCW (PS=6); Deactivator | Wildcard max 1; counts as Crosier and Order Sergeant |
| 2 | 26 | 0 | AP SMG, Flammenspeer, D-Charges, Boarding Pistol, CCW (PS=6); Surprise Attack (-3), Hidden Deployment, Infiltration | — |

### Knight Hospitaller Kyle Hawkins

**ID 1586 · AVA 1 · HI** — `MOV 15-5 | CC 23 | BS 14 | PH 13 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 2`. Martial Arts L3, Frenzy, Combat Instinct, Specialist Operative, Stealth, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 32 | 0 | MULTI Marksman Rifle, Pulzar, Flash Pulse, MULTI Pistol, DA CCW | Wildcard max 1; counts as Knight Hospitaller |
| 2 | 26 | 0 | Boarding Shotgun, Flash Pulse, Boarding Pistol, DA CCW; BS Attack (+1B) | same |

### Padre-Inquisidor Mendoza

**ID 1562 · AVA 1 · HI** — `MOV 15-5 | CC 22 | BS 14 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L2, Frenzy, Mimetism (-6), Religious Troop, enhanced CC/BS attack traits.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 40 | 0 | Heavy Shotgun, Grenades, Boarding Pistol, DA CCW; Forward Deployment (+20), Transmutation | — |
| 3 | 45 | 0 | MULTI Rifle, Grenades, Boarding Pistol, DA CCW; Forward Deployment (+20), Transmutation | — |
| 4 | 40 | 0 | **MENDOZA FTO**; MULTI Rifle, Grenades, Boarding Pistol, DA CCW; TinBot: Firewall (-3), Number 2 | Wildcard max 1 |

### Teutonic Knights

**ID 30 · AVA 3 · HI** — `MOV 15-5 | CC 22 | BS 13 | PH 14 | WIP 13 | ARM 3 | BTS 3 | W 2 | S 2`. Martial Arts L2, Limited Cover, Impetuous, Religious Troop, Terrain (Jungle), enhanced Dodge.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Light Shotgun, Panzerfaust, Pistol, DA CCW | Military Orders required-choice max 3 |
| 2 | 19 | 0 | As 1; TinBot: Firewall (-3) | same |
| 3 | 28 | 1.5 | Missile Launcher, Zapper, Pistol, DA CCW | same |
| 5 | 19 | 0 | SMG, Panzerfaust, Pistol, DA CCW; Specialist Operative | same |
| 6 | 29 | 1.5 | Spitfire, Pistol, DA CCW; X Visor, NCO | same |
| 7 | 18 | 0 | Lieutenant; Light Shotgun, Panzerfaust, Pistol, DA CCW | same |

### Knight of Justice

**ID 1489 · AVA 2 · HI** — `MOV 15-5 | CC 23 | BS 14 | PH 14 | WIP 13 | ARM 5 | BTS 9 | W 2 | S 2`. Martial Arts L2, Stealth, Religious Troop, Terrain (Mountain), Number 2.


**Profile correction (2026-12-09):** user-provided current Infinity Army MO screenshot confirms ML (+1SD), MMR (PS=6), DA CCW (PS=5) across all seven options, and FD (+4 in). Points, SWC, stats and FT chart unchanged.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 46 | 1.5 | Missile Launcher (+1SD), Heavy Pistol, DA CCW (PS=5) | Wildcard max 2; counts as Knight Hospitaller |
| 2 | 42 | 1.5 | Spitfire, Heavy Pistol, DA CCW (PS=5) | same |
| 3 | 45 | 0.5 | MULTI Marksman Rifle (PS=6), Pitcher, D-Charges, Heavy Pistol, DA CCW (PS=5); Hacking Device, Hacker | same |
| 4 | 41 | 0 | MULTI Marksman Rifle (PS=6), Flash Pulse, D-Charges, Heavy Pistol, DA CCW (PS=5); Forward Observer | same |
| 5 | 42 | 1.5 | Lieutenant; Spitfire, Heavy Pistol, DA CCW (PS=5) | same |
| 8 | 45 | 1 | Spitfire, D-Charges, Heavy Pistol, DA CCW (PS=5); Forward Deployment (+10 cm / +4 in) | same |
| 9 | 41 | 0 | Lieutenant; MULTI Marksman Rifle (PS=6), Flash Pulse, D-Charges, Heavy Pistol, DA CCW (PS=5); Forward Observer | same |

### Team Crux Father-Knights

**ID 1815 · AVA 1 · HI** — `MOV 15-5 | CC 22 | BS 14 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 2`. Albedo (-6), Martial Arts L2, BS Attack (+1SD), Berserk, Natural Born Warrior, Specialist Operative, Stealth, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 47 | 0 | AP SMG, Flash Pulse, D-Charges, CrazyKoala, Pistol, DA CC Weapon (PS=5); Surprise Attack (-3), Forward Deployment (+20), Hidden Deployment | — |
| 2 | 48 | 0.5 | AP SMG, Flash Pulse, D-Charges, Armed Turret (Combi Rifle), Pistol, DA CC Weapon (PS=5); Surprise Attack (-3), Forward Deployment (+20), Hidden Deployment | — |
| 3 | 54 | 0 | MULTI Marksman Rifle (PS=5), D-Charges, CrazyKoala, MULTI Pistol, DA CC Weapon (PS=5); Forward Deployment (+20) | — |
| 4 | 46 | 0 | **CRUX KNIGHT FTO**; MULTI Marksman Rifle (PS=5), Drop Bears, D-Charges, MULTI Pistol, DA CC Weapon (PS=5) | Wildcard max 1 |
| 5 | 49 | 1.5 | **CRUX KNIGHT FTO**; Spitfire, Drop Bears, D-Charges, MULTI Pistol, DA CC Weapon (PS=5) | Wildcard max 1 |
| 6 | 50 | 0 | **CRUX KNIGHT FTO**; as 4; Strategic Deployment | Wildcard max 1 |

**2026-12-10 Army screenshot verification:** the shared Crux profile is identical in the pinned MO and Kestrel exports. Both Hidden Deployment options have Surprise Attack (-3), option 2 replaces CrazyKoala with the Armed Turret, all MMR and DA CC weapons are PS5, and shared Albedo is (-6).

### Knight Commander

**ID 1561 · AVA 1 · MI** — `MOV 10-10 | CC 20 | BS 13 | PH 12 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. Holomask, Martial Arts L2, Immunity (Shock), Religious Troop, enhanced Dodge / BS Attack.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Light Shotgun, Pulzar, Pistol, Shock CCW; Chain of Command | Military Orders max 1; counts as Crosier |
| 2 | 20 | 0 | Lieutenant; Boarding Shotgun, Pulzar, Pistol, Shock CCW | same |
| 3 | 24 | 0 | Lieutenant (+1 Order); Boarding Shotgun, Pulzar, Pistol, Shock CCW | same |

### Fugazi Dronbot

**ID 19 · AVA 1 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### Tech-Bees

**ID 935 · AVA 1 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Specialist Operative, TAGCom, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 9 | 0 | Adhesive Launcher Rifle, Flash Pulse, Pistol, PARA CCW (-3); Deployable Repeater | — |

### Dart, Optimate Huntress

**ID 1130 · AVA 1 · SK** — `MOV 10-10 | CC 16 | BS 13 | PH 13 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. MSV1, Camouflage, Mimetism (-3), Forward Deployment (+20), Surprise Attack (-3), Stealth, NWI, Climbing Plus, Specialist Operative, Decoy (1), Terrain (Total), Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 35 | 0 | AP SMG, Viral Tactical Bow, E/M Grenades, Pistol, CCW | — |
| 2 | 35 | 0 | AP SMG, Viral Tactical Bow, Shock Mine, Pistol, CCW | — |
| 3 | 36 | 0.5 | As 2; Minelayer | — |
| 4 | 42 | 0.5 | As 2; Minelayer; Sharvara K-9 Peripheral | — |

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/military-orders/7.26329.478.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Military Orders Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| CROSIER | 0 | 5 | * | — | `coadjutor-crosiers-military-order-infantry` |
| TEUTONIC KNIGHT | 0 | 3 | * | — | `teutonic-knights` |
| KNIGHT OF SANTIAGO FTO | 0 | 2 | * | — | `knights-of-santiago` |
| ORDER SERGEANT FTO | 0 | 3 | — | (Crosier) | `order-sergeants` |
| KNIGHT COMMANDER | 0 | 1 | — | (Crosier) | `knight-commander` |
| BLACK FRIAR | 0 | 2 | — | — | `panoceanian-black-friars` |
| CURATOR | 0 | 1 | — | — | `military-order-curators` |
| INFIRMARER | 0 | 1 | — | — | `infirmarers-of-saint-lazarus` |
| CONFESSOR | 0 | 1 | — | Spec-Ops | `confessor-spec-ops` |

### Order Sergeants Fireteams — HARIS / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ORDER SERGEANT FTO | 1 | 3 | — | — | `order-sergeants` |
| CURATOR | 0 | 1 | — | (Order Sergeant) | `military-order-curators` |
| INFIRMARER | 0 | 1 | — | (Order Sergeant) | `infirmarers-of-saint-lazarus` |
| KNIGHT OF SANTIAGO FTO | 0 | 1 | — | — | `knights-of-santiago` |
| BLACK FRIAR | 0 | 1 | — | — | `panoceanian-black-friars` |
| BULLETEER | 0 | 1 | — | — | `armbots-bulleteer` |
| CONFESSOR | 0 | 1 | — | Spec-Ops | `confessor-spec-ops` |

### Crusade Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| KNIGHT HOSPITALLER FTO | 1 | 5 | — | — | `knights-hospitaller` |
| KNIGHT OF SANTIAGO FTO | 0 | 2 | — | — | `knights-of-santiago` |
| JOAN OF ARC | 0 | 1 | — | (Knight Hospitaller) | `jeanne-d-arc` |
| JOAN OF ARC v2 | 0 | 1 | — | (Knight Hospitaller) | `jeanne-d-arc-v2-mobility-armor` |

### Velox Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MOTORIZED KNIGHT OF MONTESA | 0 | 2 | * | — | `motorized-knights-of-montesa` |
| BULLETEER | 0 | 2 | * | — | `armbots-bulleteer` |
| JOAN OF ARC v2 | 0 | 1 | * | — | `jeanne-d-arc-v2-mobility-armor` |
| INFIRMARER | 0 | 1 | * | — | `infirmarers-of-saint-lazarus` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| KNIGHT OF JUSTICE | 0 | 2 | — | (Knight Hospitaller) | `knight-of-justice` |
| KNIGHT OF MONTESA | 0 | 1 | — | FTO | `knights-of-montesa` |
| CRUX KNIGHT | 0 | 1 | — | FTO | `team-crux-father-knights` |
| BROTHER KONSTANTINOS FTO | 0 | 1 | — | (Crosier, Order Sergeant) | `indigo-brother-konstantinos` |
| DE FERSEN | 0 | 1 | — | (Knight Hospitaller) | `gabriele-de-fersen` |
| HAWKINS | 0 | 1 | — | (Knight Hospitaller) | `knight-hospitaller-kyle-hawkins` |
| MENDOZA | 0 | 1 | — | FTO | `padre-inquisidor-mendoza` |

## Recommended Fireteam compositions — N5.3 audited

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Personal recommendation supersession (2026-12-09):** This dated tactical overlay is retained for provenance and evidence, not as the current personal catalog. Use [MO modular blocks](../../notes/factions/MO/fireteams/list-building-blocks.md) and [learning decisions](../../notes/FT-listbuilding-learning.md): three-member Cores by default, no Commlink Specialist, optional CoC, HMG/Paramedic/Blitzen default Crosier Core (49/1), no Justice combat-LT Core or Motorized Montesa/Infirmarer Duo. The dual elite-hacker Haris is reinstated, and Justice Spitfire/Santiago KHD Duo is approved. Preferred Teutonic/Black Friar HRL Haris is now TinBot + Specialist Operative (60/1.5 FT2); the 59-point historical reconstruction below is not the personal default. Keep non-active Commander LT/CoC in defensive DZ teams rather than an active MSV2 HMG Core. The canonical chart and factual profile data above are unchanged.

**Non-canonical tactical overlay** (2026-11-19), checked against the canonical chart and pinned profiles above. Each row is an **alternative army-construction option**, not a single legal army containing all rows. Individual options and totals show **pts/SWC**. FT level counts same-Unit or chart *Counts-as* members, not only size ([N5.3 rule](https://infinitythewiki.com/Fireteam_Bonuses)): FT2 BS Attack (+1 SD), FT3 +3 Discover/+1 Dodge, FT4 +1 BS, FT5 Sixth Sense.

**Legality checklist:** 1 Core, 1 Haris, unlimited Duos. Military Orders Core/Haris/Duo needs **Crosier, Teutonic or Santiago FTO** required-choice, as appropriate; Order Sergeants needs a native **Order Sergeant FTO**; Crusade requires a native **Hospitaller FTO**; Velox has its separate Duo required-choice set. Linked Santiago must use options 1/2/5/6, not Combat Jump 3/4. Non-FTO Crux, Escort Sergeant, unlinked TAGs/Clipper are not valid members. Count-as Commander (Crosier), De Fersen/Justice (Hospitaller), Konstantinos (Order Sergeant) only where permitted. **Only one of the Haris rows can consume the army's Haris allowance.**

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best low-cost anti-armor Haris** | Teutonic Panzerfaust (opt 1: 18/0)<br>Teutonic specialist Panzerfaust (opt 5: 19/0)<br>Black Friar HRL (opt 4: 22/1.5) | Military Orders Haris · 3 | **FT2** | **59/1.5** | Two Teutonics give FT2 and anti-armor Panzerfaust; Black Friar adds Albedo/MSV2 HRL. | [Report #221](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md): linked unit trio; current profiles reconstructed. |
| **Best cyber + heavy assault Haris** | Teutonic TinBot (opt 2: 19/0)<br>De Fersen MULTI Rifle Hacker (opt 1: 42/0.5)<br>Justice Hacker/Pitcher (opt 3: 45/0.5) | Military Orders Haris · 3 | **FT2** | **106/1** | The Teutonic anchors; De Fersen and Justice both count as Hospitaller. FT2, not FT3. | [Report #160](../../notes/battle-reports/151-160-n5-battle-report-tactical-analysis.md): played linked unit trio, loadouts reconstructed. |
| **Best Crusade durable gun Haris** | Hospitaller FTO HMG (opt 3: 32/1.5)<br>Hospitaller FTO TinBot (opt 2: 27/0)<br>De Fersen MULTI Rifle Hacker (opt 1: 42/0.5) | Crusade Haris · 3 | **FT3** | **101/2** | Two Hospitallers plus Hospitaller-equivalent De Fersen form FT3, combining HMG, Firewall and hacker. | [Report #009](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md): explicitly described Hospitaller HMG/De Fersen/TinBot trio. |
| **Best order-sergeant support Haris** | Order Sergeant FTO Hacker/Pitcher (opt 5: 18/0.5)<br>Order Sergeant FTO HRL (opt 3: 15/1.5)<br>Konstantinos FTO Disco (opt 1: 23/0) | Order Sergeants Haris · 3 | **FT3** | **56/2** | Two Order Sergeant FTO plus Konstantinos counting as Order Sergeant give FT3: Pitcher, HRL, Disco. | [MO Fireteams guide](../../notes/factions/MO/military-orders-fireteams.md); constructed, not a claimed played exact team. |
| **Best low-cost aggressive Duo** | Order Sergeant FTO Hacker/Pitcher (opt 5: 18/0.5)<br>Black Friar HRL (opt 4: 22/1.5) | Order Sergeants Duo · 2 | **FT1** | **40/2** | Actual Order Sergeant FTO anchors a low-cost link with a separate Black Friar gun; FT1. | [MO Fireteams guide](../../notes/factions/MO/military-orders-fireteams.md); constructed. |
| **Best fast specialist Duo** | Motorized Montesa Paramedic (opt 4: 23/0)<br>Infirmarer BSG Doctor (opt 2: 17/0) | Velox Duo · 2 | **FT1** | **40/0** | Mounted Paramedic with independent Infirmarer Doctor; mixed FT1, not FT2. | [MO Fireteams guide](../../notes/factions/MO/military-orders-fireteams.md); constructed. |

**Media triangulation:** [Robert Shepherd's MO review](https://www.youtube.com/watch?v=JrMTA91V7wc), [Tactical Awareness: MO REDUX](https://open.spotify.com/episode/6xyHjc3R0N37bDHl0HiROO) and [WIP12 E188](https://open.spotify.com/episode/7mVONdav4Fn1GIlb6OYZ8T) inform the small-team versus elite-knight trade-offs; they are **not presented as evidence that the exact reconstructed option numbers were played**. Reports linked in the table are a separate evidentiary tier. [Full MO tactical guide](../../notes/factions/MO/README.md).


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best value + FT5 command Core** | Crosier MSV2 HMG (opt 6: 24/1)<br>Crosier Commlink SO (opt 7: 13/0)<br>Crosier Paramedic (opt 5: 13/0)<br>Crosier basic (opt 1: 11/0)<br>Knight Commander CoC (opt 1: 23/0) | Military Orders Core · 5 | **FT5** | **84/1** | Four Crosiers + Commander (counts Crosier) deliver MSV2 HMG, scoring and CoC with full FT5. | Constructed from [current chart](#fireteams). |
| **Best compact defensive Core** | Crosier Commlink SO (opt 7: 13/0)<br>Crosier Paramedic (opt 5: 13/0)<br>Crosier basic (opt 1: 11/0)<br>Knight Commander CoC (opt 1: 23/0) | Military Orders Core · 4 | **FT4** | **60/0** | Three Crosiers + Commander: FT4 at four bodies without a costly full Knight package. | Constructed current-chart recommendation. |
| **Report-tested mixed Core** | Crosier basic (opt 1: 11/0)<br>Crosier basic (opt 1: 11/0)<br>Crosier Paramedic (opt 5: 13/0)<br>Knight Commander CoC (opt 1: 23/0)<br>Justice Spitfire Lieutenant (opt 5: 42/1.5) | Military Orders Core · 5 | **FT4** | **100/1.5** | Three Crosiers and Commander give four Crosier-equivalents; KoJ gun remains different, so FT4. | [Report #221](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md): linked family/units played, current exact options reconstructed. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| BULLETEER ARMBOTS | 35 | Order Sergeants Fireteams (HARIS/ DUO): 0–1; BULLETEER<br>Velox Fireteams (DUO): 0–2 *; BULLETEER |
| COADJUTOR CROSIERS, Military Order Infantry | 1560 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–5 *; CROSIER |
| CONFESSOR SPEC-OPS | 1913 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–1; CONFESSOR Spec-Ops<br>Order Sergeants Fireteams (HARIS/ DUO): 0–1; CONFESSOR Spec-Ops |
| FATHER-OFFICER GABRIELE DE FERSEN | 40 | Wildcards: 0–1; DE FERSEN (Knight Hospitaller) |
| INDIGO BROTHER KONSTANTINOS | 47 | Wildcards: 0–1; BROTHER KONSTANTINOS FTO (Crosier, Order Sergeant) |
| INFIRMARERS of Saint Lazarus | 1487 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–1; INFIRMARER<br>Order Sergeants Fireteams (HARIS/ DUO): 0–1; INFIRMARER (Order Sergeant)<br>Velox Fireteams (DUO): 0–1 *; INFIRMARER |
| JOAN OF ARC | 20 | Crusade Fireteams (HARIS/ CORE/ DUO): 0–1; JOAN OF ARC (Knight Hospitaller) |
| JOAN OF ARC v2 (Mobility Armor) | 42 | Crusade Fireteams (HARIS/ CORE/ DUO): 0–1; JOAN OF ARC v2 (Knight Hospitaller)<br>Velox Fireteams (DUO): 0–1 *; JOAN OF ARC v2 |
| KNIGHT COMMANDER | 1561 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–1; KNIGHT COMMANDER (Crosier) |
| Knight Hospitaller KYLE HAWKINS | 1586 | Wildcards: 0–1; HAWKINS (Knight Hospitaller) |
| KNIGHT OF JUSTICE (KOJ) of Military Order | 1489 | Wildcards: 0–2; KNIGHT OF JUSTICE (Knight Hospitaller) |
| Holy Order of HOSPITALLER KNIGHTS of Saint John of Skovorodino | 6 | Crusade Fireteams (HARIS/ CORE/ DUO): 1–5; KNIGHT HOSPITALLER FTO |
| KNIGHTS OF MONTESA | 28 | Wildcards: 0–1; KNIGHT OF MONTESA FTO |
| Sacred Military Order of KNIGHTS OF SANTIAGO | 27 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–2 *; KNIGHT OF SANTIAGO FTO<br>Order Sergeants Fireteams (HARIS/ DUO): 0–1; KNIGHT OF SANTIAGO FTO<br>Crusade Fireteams (HARIS/ CORE/ DUO): 0–2; KNIGHT OF SANTIAGO FTO |
| Military Order CURATORS | 1587 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–1; CURATOR<br>Order Sergeants Fireteams (HARIS/ DUO): 0–1; CURATOR (Order Sergeant) |
| MONTESA ORDER MOTORIZED KNIGHTS | 1209 | Velox Fireteams (DUO): 0–2 *; MOTORIZED KNIGHT OF MONTESA |
| ORDER SERGEANTS | 24 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–3; ORDER SERGEANT FTO (Crosier)<br>Order Sergeants Fireteams (HARIS/ DUO): 1–3; ORDER SERGEANT FTO |
| Padre-Inquisidor MENDOZA | 1562 | Wildcards: 0–1; MENDOZA FTO |
| PanOceanian BLACK FRIARS | 771 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–2; BLACK FRIAR<br>Order Sergeants Fireteams (HARIS/ DUO): 0–1; BLACK FRIAR |
| Team CRUX FATHER-KNIGHTS | 1815 | Wildcards: 0–1; CRUX KNIGHT FTO |
| Sacred Military Order of TEUTONIC KNIGHTS | 30 | Military Orders Fireteams (HARIS/ CORE/ DUO): 0–3 *; TEUTONIC KNIGHT |

## Tactical tags

Derived analysis aids, not official characteristics.

| Unit | Tags |
|---|---|
| Crosier | cheerleader, long-range ARO, long-range attack, specialist, MSV gunner, link anchor |
| Teutonic Knight | close assault, mid-range attack, long-range ARO, specialist, NCO, link anchor |
| Santiago | close assault, mid-range attack, KHD, specialist, airborne option, link anchor |
| Order Sergeant | cheap link member, hacker, long-range ARO, DZ defense |
| Curator | Engineer, tech-counter, deployable support, link support |
| Infirmarer | Doctor, close assault support, link support |
| Black Friar | MSV2, long-range ARO, mid-range attack, anti-camo, link support |
| Knight Commander | Lieutenant, Chain of Command, LT-order generation, decoy/Holomask, link support |
| Hospitaller | durable attack, Doctor, long-range attack, close assault, Crusade anchor |
| Joan v1/v2 | Lieutenant, Chain of Command, Tactical Awareness, Inspiring Leadership, close assault, link support |
| De Fersen | apex hacker, hacker, close assault, mid-range attack, Wildcard |
| Knight of Justice | hacker, specialist, long-range ARO, mid-range attack, Wildcard |
| Crux Knight | hidden deployment, midfield specialist, close assault, Wildcard |
| Montesa | fast/midfield attack, specialist, Wildcard FTO option |
| Motorized Montesa | fast attack, specialist, enemy-DZ attacker, Velox |
| Tikbalang | TAG, long-range attack, Tactical Awareness (not NCO), mobile attack |
| Seraph | TAG, long-range/mid-range attack, NCO, Super-Jump |
| Bulleteer | REM attack, Mimetism (-6), mid-range attack, Velox |
| Peacemaker | midfield defense, network projection, forward REM attack |
| Pathfinder | network projection, Sensor, specialist, Tactical Awareness option |
| Mulebot | Baggage, EVO, REM support, cheerleader |
| Fugazi | cheap order, network projection, flash ARO |
| Sierra | long-range ARO, Total Reaction |
| Trinitarian | midfield defense, midfield specialist, KHD, long-range ARO, network projection |
| Raveneye | DZ defense, midfield defense, tech-counter, specialist |
| Crusader | airborne, enemy-DZ attacker, specialist, network projection via Disco Baller |
| Holy Sepulchre | attack, NCO, network projection, deception |
| Dart | midfield attack, midfield specialist, anti-camo |
| Tech-Bee | tech-counter, TAG support, network projection |

## List-building patterns

Derived tactical guidance, not official Army characteristics or Fireteam rules.

### No mandatory chassis

Military Orders does not have a single mandatory unit or mandatory Fireteam. A robust list normally wants to solve four structural problems instead:

- **Midfield presence:** often a Trinitarian, Dart, forward Montesa, Peacemaker, or another piece that does not need to walk from the deployment zone before becoming relevant.
- **Hacking plan:** especially important when the list contains several HI/TAGs. This can be offensive hacking, KHD protection, TinBots, repeater projection, or a plan to remove hostile hackers by other means.
- **Cheap Regular Orders and defence:** Fugazi, Raveneye, Crosiers, Mulebots, and similar support keep expensive pieces supplied with Orders and prevent the army from becoming all premium bodies.
- **A second mission plan:** if the primary attacker dies, another specialist or attack package must still be able to score and finish the game.

The Knight Commander Lieutenant (+1 Order) is particularly synergistic with NCO attack pieces such as the Holy Sepulchre AP HMG, Seraph, or Teutonic Knight Spitfire, but it is an architecture choice rather than a compulsory inclusion. **Tikbalang lacks NCO** and cannot use the Commander's Lieutenant Orders; its Tactical Awareness Order is separate.

### Seraph vs Holy Sepulchre

Both are solo attack pieces with no Military Orders Fireteam access, and both can exploit NCO. Their list-building roles are different.

| Question | Holy Sepulchre NCO AP HMG | Seraph |
|---|---|---|
| Commitment | 53 points / 1 SWC | 72–74 points / 1.5 SWC |
| Order economy | NCO | NCO + Tactical Awareness |
| Primary strengths | AP HMG, ARM 5/BTS 9, Stealth, Holoprojector, Surprise Attack (-3), smaller S5 footprint | BS 15, ARM 7 / 3 W, Remote Presence, Super-Jump, Tactical Awareness, stronger movement and brute-force durability |
| Best use | Efficient long-range solo gun that leaves points for the rest of the list | Centerpiece attack engine expected to consume many activations and carry a larger share of the attack plan |
| Main constraint | Less raw durability and self-generated activity than the TAG | ~20 more points, larger S7 geometry, more of the list is committed to one model |

**Prefer the Holy Sepulchre** when the army also wants substantial midfield, hacking, Fireteam, or secondary-attack investment. The AP HMG profile is a strong long-range door opener without turning the entire list into a TAG-support shell. Stealth, BTS 9, Holoprojector, and the smaller silhouette also make it more comfortable on some dense tables or into hacking-heavy opposition.

**Prefer the Seraph** when the list is intentionally built around a centerpiece. Tactical Awareness plus NCO lets it spend a very large active turn without taking every flexible Regular Order from the rest of the army. Its BS 15, ARM 7, 3 W, Remote Presence, and Super-Jump make it better suited to brute-forcing difficult positions and exploiting elevation.

Seraph profile choice:

- **MULTI HMG:** default when the TAG is meant to dominate long lanes and act as the primary ranged breaker.
- **AP Spitfire + Auxbot:** stronger consideration on dense tables or missions that pull the TAG into the midfield, where AP, the Auxbot, and close-range template pressure matter more than HMG reach.

A useful shorthand is **Sepulchre = efficient solo heavy gunfighter; Seraph = centerpiece attack engine**.

### Fireteam philosophy

Do not start MO list construction by assuming a five-model Core is mandatory. Start with the models the mission and attack plan actually need, then create the smallest useful legal Fireteam around them. Duo/Haris-sized packages often preserve more points for independent midfield pieces and a second attack vector.

The four native formations have distinct purposes:

- **Military Orders Fireteam:** the broad default toolbox. It must satisfy the chart's required-choice structure through Crosier, Teutonic Knight, or Santiago FTO. This is a natural home for a cheap support shell or a compact knight attack team, with Wildcards adding specialist tools.
- **Order Sergeants Fireteam:** cheap utility Haris/Duo. It requires at least one Order Sergeant FTO and can bring support such as a Black Friar, Bulleteer, Santiago FTO, Curator, or Infirmarer. Use it when the main solo attacker already consumes many points and the Fireteam's job is support, ARO, or secondary attack.
- **Crusade Fireteam:** premium Joan/Hospitaller/Santiago architecture. It requires at least one Hospitaller FTO. Take it because the list deliberately wants the durable knight package, not merely to obtain a Fireteam bonus.
- **Velox Duo:** specialized fast package using the Motorized Montesa, Bulleteer, Joan v2, and/or Infirmarer required-choice set. Use it when the list wants coordinated speed or a fast secondary attack/scoring package.

Useful compact examples include a **Crux FTO + Teutonic Knight specialist/TinBot package**, or a cheap **Black Friar + Crosier/Order Sergeant support team**, provided the canonical formation's required-choice/minimum rules are satisfied. A Seraph or Holy Sepulchre usually benefits from such a secondary/support Fireteam because neither can join one itself.

### Montesa: foot vs motorized

The two Montesa entries solve different problems rather than being simple variants of the same role.

**Motorized Montesa — choose for repeated speed and table-wide scoring.** MOV 20-15 lets it cross large distances with very few Orders, making the 23-point Paramedic particularly attractive when objectives are spread out, a Turn 3 scoring swing is likely, or the specialist must change flanks. The cost is S4/motorcycle geometry: it is harder to hide and more constrained by narrow terrain than the S2 foot knight. Motorized Montesas can join only the Velox Fireteam.

**Forward-deployed foot Montesa — choose for midfield position and S2 geometry.** The 26-point Paramedic begins Forward Deployment (+20), so much of the one-time approach to the midfield is already paid before Turn 1. It is preferable when the model mostly needs to reach the centre once and remain there, or when terrain makes an S4 motorcycle awkward. The Red Fury and Spitfire variants are more explicitly gunfighter-oriented and compete with MO's many other premium shooters.

**FTO foot Montesa — choose as a Fireteam efficiency piece.** The 20-point Paramedic with Boarding Shotgun and Blitzen is a Wildcard and is the cheapest way to get a durable Montesa specialist into a Fireteam. It lacks the forward deployment of the independent foot profiles and the extreme movement of the bike; its reason to exist is efficient linked utility.

Practical defaults:

- **Solo mission runner:** Motorized Montesa Paramedic, 23 points.
- **Fireteam specialist:** Montesa FTO Paramedic, 20 points.
- **Midfield S2 specialist that should start forward and stay there:** Forward-deployed Montesa Paramedic, 26 points.

### Practical build order

A reliable MO construction sequence is:

1. Choose the primary attack engine: Seraph, Holy Sepulchre, Tikbalang, Joan, Crux-led package, etc.
2. Add midfield presence rather than assuming the primary attacker must solve every objective.
3. Add a fast or asymmetric secondary scorer such as Montesa, Crusader, Trinitarian, or Dart.
4. Add the hacking defence/offence appropriate to the number of HI/TAGs being exposed.
5. Build the smallest useful legal Fireteam from pieces already wanted.
6. Fill the remaining Order/defensive structure with efficient support such as Raveneye, Fugazi, Crosiers, Mulebots, Curator/Palbot, or other mission-specific tools.

This usually produces a more resilient MO list than starting from an expensive five-knight Fireteam and trying to solve the mission with whatever points remain.

## Video and competitive-play research (October 2026)

**Scope and confidence.** Community tactical opinion is subordinate to the **N5.3/September 2026 Army data and canonical Fireteams above**. An initial 2026-10-17 vidIQ pass lacked caption access; on **2026-10-19**, YouTubeMCP and PodcastMCP returned primary transcripts for the specifically identified sources below. Older lists and pre-October 2025 conclusions are historical examples, not live profile/Fireteam authority. Transcript takeaways below are attributed, with genuine differences of opinion retained.

### Recommended viewing and what each source establishes

| Priority | Source (published) | Why watch / evidence available | Evidence level |
|---|---|---|---|
| 1 | [Robert Shepherd — *Infinity N5 Faction Focus: Military Orders*](https://www.youtube.com/watch?v=JrMTA91V7wc) ([creator's companion article](https://buymeacoffee.com/robertshepherd/infinity-n5-faction-focus-military-orders), 2026-07-04, **85m 25s**) | Newest identified full dedicated MO faction focus. The creator explicitly frames MO as one of PanO's most difficult factions to build lists for, potentially a new-player trap because premium knights tempt players to omit support, and promises ways to use knight strengths despite these restrictions. | YouTube transcript reviewed 2026-10-19 |
| 2 | [Ryanj4043 — *N5: Military Orders Post Update Guide*](https://www.youtube.com/watch?v=xjs6rsspz8I) (**2025-12-22 UTC**, **52m 42s**) | Direct post-October-update discussion. Chapters: [impact 01:07](https://www.youtube.com/watch?v=xjs6rsspz8I&t=67s); [Fireteams 06:05](https://www.youtube.com/watch?v=xjs6rsspz8I&t=365s); LI 11:17; MI 17:41; [knights 22:50](https://www.youtube.com/watch?v=xjs6rsspz8I&t=1370s); skirmishers 42:44; [example list 45:56](https://www.youtube.com/watch?v=xjs6rsspz8I&t=2756s). Dates in community indexes sometimes show Dec 23. | YouTube transcript reviewed 2026-10-19 |
| 3 | [Sneaky Snake — *In Nomine Domini: A Comprehensive Overview of Military Orders*](https://www.youtube.com/watch?v=kRaambqovmw) (2025-10-20) | Specialist MO player examining strengths, weaknesses, profiles and Fireteam possibilities after the overhaul. | YouTube transcript reviewed 2026-10-19 |
| 4 | [Tactical Awareness S3E42 — *Military Orders (REDUX!)*](https://www.youtube.com/watch?v=RP6Uyyc447k) (2025-11-24) | Explicit focus on how the October update made MO a genuine hacking faction; Owen and Ash publish two example Army export codes in the [source index](https://forum.corvusbelli.com/threads/n5-recap-panoceanian-tacticas.43511/). | PodcastMCP transcript reviewed 2026-10-19 + published lists |
| 5 | [WIP12 E188 — *Military Orders with Sneaky Snake*](https://podcasts.apple.com/at/podcast/e188-military-orders-with-sneaky-snake/id1567047414?i=1000717137809) (2025-07-14) | Experienced MO player's IGL run (13th of 170+) with **actual published 300-point lists**; emphasis on knight-heavy lists and Trinitarian snipers. Predates the October patch. | PodcastMCP transcript reviewed 2026-10-19 + period list exports |
| Supplemental | [Sneaky Snake — *Fireteams Overview for Military Orders*](https://www.youtube.com/watch?v=VNieWyaL97M) (2025-04-06) | Detailed discussion of Crosier, Teutonic, Order Sergeant and Crusade formations. Historical Fireteam comments require a current chart cross-check. | [Secondary, unreviewed AI account](https://www.bureau-aegis.org/forum/index.php?msg=224393) |
| Supplemental | [Ryanj4043 — *N5: Military Orders Faction Overview*](https://www.youtube.com/watch?v=ODl0hOCIf3g) (2025-04-14 UTC, 63m 08s) | Early N5 unit-by-unit overview, predating the October update. The close/mid-range *shooting* interpretation, rather than automatic rush-to-melee, is summarized in a secondary article; re-check all profile evaluations against current Army data. | vidIQ metadata; tactical claims only from [secondary, unreviewed AI account](https://www.bureau-aegis.org/forum/index.php?msg=224610), not transcript |
| Supplemental | [Infinity the Dante — *Tournament List Building for Infinity N5: A Tale of Five Armies*](https://www.youtube.com/watch?v=feSXzclNpE8) (2025-02-27) | A **mission-packet-first** list-building demonstration, including [Military Orders List 1 at 14:50](https://www.youtube.com/watch?v=feSXzclNpE8&t=890s) and [List 2 at 21:35](https://www.youtube.com/watch?v=feSXzclNpE8&t=1295s). Use to compare why two lists cover different mission requirements, **not** as current exact-profile guidance (pre-October overhaul). | Published description and chapter times; **not** transcript |

**Research hygiene:** The older summaries may contain outdated costs, unit equipment, formation bonuses or mistaken terms. Resolve mechanics against the September 2026 Army snapshot **in this file**, and assess the videos' *strategic reasoning* separately. Videos discovered are not evidence that their subtitles or exact words were independently examined.

### Earlier discovery notes: provenance update

The prior vidIQ-only observations remain in the historical summary below, but **no longer describe the evidence status** of Robert's, Ryan's, Sneaky's or the two MO podcasts: their transcripts were subsequently checked. Unreviewed supplemental videos (older Ryan overview and Infinity the Dante list-building) retain their original lower-confidence labels. The primary transcript-based synthesis follows near the end of this research section.

### Patterns repeated across independent sources

1. **Close/mid-range firefights, not blind sword charges.** The knights' strong BS, two Wounds, short/mid-range weapons, templates and close-combat backup want to win the firefight first, then close on objectives. Avoid crossing the whole board under ARO merely because a model has excellent CC. This is a useful reading of Ryan's earlier faction overview, not a statement about a particular current profile.
2. **Buy orders with cheap units before accumulating expensive knights.** Crosiers, the 7-point Fugazi (AVA **1**, not a spam unit), Mulebots, Warcor and Tech-Bee make premium attack pieces usable. Having three exceptional attackers with an insufficient useful order pool is usually worse than having one primary, one complementary attacker/scorer and reliable support. Do not rigidly chase a 15-model target if it eliminates essential capabilities.
3. **Compact knight teams often beat the all-knight brick.** A full five-knight package can work, but cost, delivery geometry and hacking exposure make it a deliberate commitment. A cheap Crosier shell plus small Teutonic/Santiago team is a flexible alternative. The key comparison is *orders to cross the table and accomplish objectives*, not only peak Fireteam bonus.
4. **Midfield is insurance, not an optional afterthought.** Trinitarian infiltrators, Dart, forward Montesa, Peacemaker and appropriately chosen Crux profiles provide presence when the heavy spearhead stalls. The opponent should not be able to defeat MO simply by blocking one obvious approach lane.
5. **October 2025 hacking changes give MO an additional axis of play.** De Fersen's normal Hacking Device/Trinity (+1SD), Knight of Justice HD + Pitcher, Order Sergeant FTO HD + Pitcher, Santiago KHD/TinBot, Trinitarian KHD/Deployable Repeater, Peacemaker/Pathfinder/Fugazi repeaters and Tech-Bee repeater can be combined into an actual network. This is *an option*, not a requirement to build a dedicated hacking list in every mission.
6. **Defence should delay and tax, not consume the entire list.** Hidden/camouflaged Trinitarian sniper, Raveneye E/M/Cybermine, a Black Friar heavy rocket launcher, a Curator turret/mine, and cheap Flash Pulse threats create multiple problems that do not rely on a lone exposed expensive ARO piece.

These points align with the [post-update Tactical Awareness episode description](https://forum.corvusbelli.com/threads/n5-recap-panoceanian-tacticas.43511/), [Sneaky Snake tournament episode](https://podcasts.apple.com/at/podcast/e188-military-orders-with-sneaky-snake/id1567047414?i=1000717137809) and [community list-building discussion](https://www.reddit.com/r/InfinityTheGame/comments/1mhckxa). They are **patterns**, not statistical auto-includes or transcript-verified unanimity.

### Two concrete architectures from competitive discussion

**A. Teutonic/Santiago/Crux pressure, backed by hidden AROs.** Sneaky Snake's *Panic Room IGL 25* list was published with:
- Group 1: Santiago **Lieutenant Spitfire**; Santiago **KHD MULTI Rifle/TinBot**; Crux **FTO MULTI Marksman Rifle**; Teutonic **SMG specialist**, **TinBot Panzerfaust**, **NCO Spitfire**; Order Sergeant **FTO heavy rocket launcher**; Curator **armed-turret**; Fugazi; Tech-Bee.
- Group 2: **two Trinitarian MULTI Sniper Rifles**, Raveneye **Cybermine**, Mulebot Repeater and Warcor.
- Published period example: 300 points / 6 SWC / 15 units. [Full contemporary list in WIP12 source index](https://forum.corvusbelli.com/threads/n5-recap-panoceanian-tacticas.43511/); [creator's IGL discussion](https://www.youtube.com/watch?v=zg-ahZCSZx0).

**Why this matters:** This is positive evidence against "you must run TAGs" or "you must start from a five-model Crosier Core." Instead it invests in a **knight-heavy close/midfield package**, a Santiago KHD/TinBot, NCO attacks and **two distinct hidden long-range ARO problems**. The opposing player must account for concealed snipers while dealing with mobile two-Wound attackers. It is an **example**, not a current exact-cost recipe; re-enter profiles in N5.3 Army.

**B. Cheap Crosier backbone with distributed knights.** His second published *Boring MO pt.2* list included a Black Friar HRL, **Crosier Paramedic + two ordinary Crosiers + Knight Commander LT**, a **Teutonic NCO Spitfire + specialist + TinBot**, **Joan v2**, **Santiago KHD/TinBot**, plus **Hospitaller HMG + Doctor** and Fugazi/Tech-Bee support. [Published list](https://forum.corvusbelli.com/threads/n5-recap-panoceanian-tacticas.43511/).

**Why this matters:** The alternative invests in a comparatively cheap order/ARO shell and several **independently useful** heavy troops instead of only one big striking unit. The contrast between A and B is itself useful: MO can prioritize **hidden midfield denial** or **wider backup heavy-weapon/recovery coverage**. The document's canonical Fireteam chart determines which portions can actually link.

### Practical Fireteam packages to test in the current chart

| Package | Intended job | Important qualification |
|---|---|---|
| **Crosier(s) + Knight Commander LT + Black Friar or Order Sergeant FTO HRL** in Military Orders | Affordable order battery, LT camouflage/deception, ranged ARO | Uses FT-MO-01 required-choice/Crosier equivalence; do not mistake a cheap link for an unkillable defensive fortress |
| **Teutonic NCO Spitfire + Teutonic SMG specialist + Teutonic TinBot** in Military Orders | Efficient knight assault/mission team with a short-range answer, disposable Panzerfausts, firewall | Teutonics have **Impetuous/Limited Cover**; avoid assuming safe free moves while keeping a link; consider LT-order/NCO economy separately |
| **Santiago FTO KHD/TinBot + Teutonic NCO/specialist** in Military Orders | Specialist + hacker protection embedded into an assault package | Check required-choice and exact FTO; **Santiago Combat Jump profiles cannot link** |
| **Order Sergeant FTO hacker/Pitcher + Bulleteer Spitfire + Curator or Infirmarer** in Order Sergeants | Compact hacking projection plus Mimetism (-6) mobile gun and engineer/doctor support | Explicit **Order Sergeant FTO min 1**; the Bulleteer may only join the chart's eligible formation, not a generic Crusade |
| **Joan (v1/v2) + Hospitaller FTO Doctor/HMG + Santiago FTO KHD** in Crusade | Premium durable assault and recovery package | Explicit **Hospitaller FTO min 1**; costs compete with midfield, secondary plans and order generators |
| **Motorized Montesa Paramedic + Bulleteer or Joan v2** in Velox Duo | Quick scoring/short-range pressure; use when both pieces need to work in the same part of the table | Velox is a Duo; motorcycle base access/positioning and the two different models' ideal activation schedules matter |

These are **construction motifs**, not guaranteed solved lists. See canonical FT-MO-01 to 04 for legality. If a Fireteam is repeatedly consuming orders on low-impact movement, compare it against running its members independently.

### Lieutenant, CoC and NCO decision tree

- **Passive LT + NCO shell:** Knight Commander **LT (+1 Order), 24 points**, with a **separate** NCO such as Teutonic Spitfire, Sepulchre AP HMG or Seraph. **The MO Tikbalang is not NCO** and gains no LT-Order synergy from this package. Current data: the commander also has a **20-point ordinary LT** and a **23-point CoC**, all materially different list-construction choices.
- **Fighting LT:** Santiago FTO Spitfire or KHD LT, a Joan LT, De Fersen LT, Hospitaller LT, Knight of Justice LT or Teutonic Panzerfaust LT when the points/plan justify it. Ask *which turn the LT must fight*, whether exposed attackers have a succession plan, and whether the LT order will be spent through NCO instead. Don't choose a combat LT simply because it is a knight.
- **Joan as CoC instead of LT:** Joan v2 **45-point CoC** may serve as the independent attack/insurance piece behind a safer LT, while a premium Joan LT supplies command economy when her exposure is manageable. Use the **single-Joan constraint** and relevant Crusade/Velox rows.
- **Knight Commander CoC:** inexpensive succession insurance **when located separately** from the LT risk. **Do not put the Lieutenant and their only CoC insurance in the same vulnerable Fireteam/cluster** if one template, attack angle or hacking chain could remove both. Holomask concealment can complicate the enemy's LT hunt but cannot replace a plan for LoL.
- **Conserve Orders, not merely models:** a list with a survivable LT but no efficient attack route still wastes the lieutenant's command advantage. Check whether the NCO actually wants the extra order each turn before purchasing it.

### Low-profile roles worth explicitly testing

- **Double Trinitarian MSR:** observed in the IGL list, creates uncertainty and covered lanes without having to expose both snipers from deployment. Opportunity cost: two **25-point / 1.5 SWC** models consume three of six SWC; ask whether missions need infiltrating FO/KHD specialists more than double long-range ARO.
- **Trinitarian FO Submachine Gun (PS 6), FO/minelayer, KHD or deployable-repeater minelayer:** flexible midfield scoring/denial options if an MSR's SWC is expensive. **All six profiles also have Hidden Deployment**, so a KHD/FO can wait fully Hidden for an ambush or later scoring; a trooper kept Hidden withholds its pooled Regular Order until reveal. The Submachine Gun profile has **no (+1SD)** in the 23 November 2026 Army screenshot.
- **Black Friar HRL versus MULTI Rifle/Drop Bears/Thunderbolt:** HRL is a comparatively cheap burst of ARO/template denial; other profiles emphasize movement and repeat engagements. MSV2 and Albedo make it a relevant anti-visual-tools choice, but do not call the HRL obligatory.
- **Order Sergeant FTO hacker versus Escort Sergeant:** FTO can join eligible teams and brings a **Pitcher**; Escort variants trade linking for an **Auxbot**, with Neurocinetics HRL or hacker options for independent defence. Choose based on whether the team can actually exploit FTO; don't assume Escort profiles are legal Fireteam filler.
- **Curator turret versus Deployable Cover/mines, with Palbot:** useful *system* of Engineer reach, deployed nuisance pieces and support for REMs/TAGs. A turret is a defensive upgrade, not permission to leave the engineer exposed.
- **Tech-Bee, 9 points:** beyond being a cheap order, has **Deployable Repeater**, TAGCom and GizmoKit; check combat-group placement and the applicable TAGCom rule when relying on its bonus.
- **Crux FTO versus hidden/forward Crux:** FTO MULTI Marksman/Drop Bears provides a premium **linked gun + specialist**; the non-FTO AP SMG **Hidden Deployment + Forward Deployment (+20)** variants instead buy an independent ambush/objective threat. One is not interchangeable with the other.
- **Raveneye E/Marat plus E/M Mine versus Cybermine:** a cheap defensive specialist that deters different movement/hacking approaches. Favors a position from which it can force costly enemy Discover, Dodge, clearance or short-range engagements.
- **Fugazi AVA 1, Pathfinder, Peacemaker and Mulebot:** treat these as *different* budget/network tools. Fugazi is the especially efficient seven-point order/repeater, but there is only **one**; Pathfinder offers Sensor/FO and optional Tactical Awareness; Peacemaker pushes repeater and template pressure forward; Mulebot offers cheap Baggage/repeater or EVO.

### Where published approaches disagree

- **"Knights first" versus "cheap link first":** Sneaky Snake's published competitive example demonstrates a genuine knight-heavy MO list; Ryan's earlier published overview emphasizes a cheap Crosier Core as a foundation. These are **two different successful construction hypotheses**, not a universal requirement. Build both for the mission packet.
- **TAG centerpiece versus S5 gunfighter + specialists:** a [community discussion](https://www.reddit.com/r/InfinityTheGame/comments/1mhckxa) includes preference for the Tikbalang over the Holy Sepulchre, while other players value Sepulchre's solo NCO and more flexible points allocation. Existing Seraph/Sepulchre comparison above remains relevant; **no universal winner**.
- **Full knight Core versus small attack team:** some players deliberately flood the table with linked armour; others note that five expensive knights are difficult to deliver and can overcommit to one route. A compact team is the safer *starting hypothesis*, not proof full Crusade/Military Orders Cores are bad.
- **April 2025 'little hacking' narrative versus post-October 2025 toolkit:** older critiques describe restricted hacking/projection. The post-update [Tactical Awareness description](https://forum.corvusbelli.com/threads/n5-recap-panoceanian-tacticas.43511/) explicitly calls out MO's now-useful hacking game. Current Knight of Justice/De Fersen/Order Sergeant/Santiago options supersede prepatch assertions.
- **Trinitarian sniper tax:** two were used successfully in a specific tournament environment. Others may favor a single sniper plus FO/KHD infiltrators to improve objective reach; check the mission packet and total SWC.

**Table-side checklist:** What opens the first hostile ARO? What attacks a repeater network? Which piece starts inside objective distance? What spends the LT/NCO/TacAware orders? Which hidden or disposable defender forces the opponent to spend an extra two Orders? Where is the LT/CoC physically separated? What scores if the primary knight/TAG is gone by Turn 2?


### Primary transcript audit — 2026-10-19 (MO + shared PanO TAG/REM tools)

**Read these first (actual subtitles/transcripts, not metadata):**

| Source | Most useful material | Confidence / period |
|---|---|---|
| [Robert Shepherd, *N5 Military Orders faction focus*](https://www.youtube.com/watch?v=JrMTA91V7wc) (2026-07-04) | [Cheap-order squeeze ~02:00](https://www.youtube.com/watch?v=JrMTA91V7wc&t=120s), [Knight Commander ~13:00](https://www.youtube.com/watch?v=JrMTA91V7wc&t=780s), [Tik/Seraph ~65:00](https://www.youtube.com/watch?v=JrMTA91V7wc&t=3900s), [example list ~76:00](https://www.youtube.com/watch?v=JrMTA91V7wc&t=4560s) | **Transcript checked**; best recent broad review |
| [Ryanj4043, *MO post-update guide*](https://www.youtube.com/watch?v=xjs6rsspz8I) (2025-12) | [Two-stage attackers ~03:00](https://www.youtube.com/watch?v=xjs6rsspz8I&t=180s), [modular Fireteams ~06:00](https://www.youtube.com/watch?v=xjs6rsspz8I&t=360s), [Knight of Justice/hacking ~34:00](https://www.youtube.com/watch?v=xjs6rsspz8I&t=2040s), [sample list ~46:00](https://www.youtube.com/watch?v=xjs6rsspz8I&t=2760s) | **Transcript checked**, post-October refresh |
| [Sneaky Snake, *In Nomine Domini*](https://www.youtube.com/watch?v=kRaambqovmw) (2025-10) | [MO structural costs ~08:00](https://www.youtube.com/watch?v=kRaambqovmw&t=480s), [Seraph/Tik ~74:00](https://www.youtube.com/watch?v=kRaambqovmw&t=4440s), [all PanO REMs ~78:00](https://www.youtube.com/watch?v=kRaambqovmw&t=4680s) | **Transcript checked**, post-refresh |
| [Sneaky Snake, *MO weapons guide*](https://www.youtube.com/watch?v=IRP_OjWDTMU) (2025-10) | [Crosier and Trinitarian MSR ARO ~02:00](https://www.youtube.com/watch?v=IRP_OjWDTMU&t=120s), [TAG investment ~36:00](https://www.youtube.com/watch?v=IRP_OjWDTMU&t=2160s) | **Transcript checked**; owner acknowledges limited personal TAG experience |
| [Tactical Awareness S3E42, *Military Orders Redux*](https://www.youtube.com/watch?v=RP6Uyyc447k) (2025-11) | [Hacking after update ~07–20m](https://www.youtube.com/watch?v=RP6Uyyc447k), [two very different list constructions ~24–32m](https://www.youtube.com/watch?v=RP6Uyyc447k) | **Podcast transcript checked** using episode `6xyHjc3R0N37bDHl0HiROO` |
| [WIP12 E188, *Sneaky Snake on MO*](https://podcasts.apple.com/at/podcast/e188-military-orders-with-sneaky-snake/id1567047414?i=1000717137809) (2025-07) | Santiago + double Trinitarian MSR tournament core; [Seraph/Tik ~48–55m](https://www.youtube.com/watch?v=NRIOoAyV1O0); [Peacemaker critique ~57m](https://www.youtube.com/watch?v=NRIOoAyV1O0) | **Podcast transcript checked**; **pre-October refresh**, use tactical reasoning only |
| [Loss of Lieutenant E142, *N5 TAG tier list*](https://open.spotify.com/episode/1h5CJfZC5zBPxdg66o7xIN) (2025-04) | **Seraph debate ~26–31m**; raw TAG quality vs cost of supporting it in MO | **Podcast transcript checked**; older N5 rules/meta |

#### Actual patterns and decisions (with the **why**)

1. **Plan a long-range opener, then the midfield finish.** Ryan divides attackers into *phase 1*: HMG/TAG/Sepulchre/Hospitaller or other long-range tools that suppress hard AROs; *phase 2*: Santiago, Teutonic, Joan, Montesa and boarding-shotgun specialists that move through the opened lanes to score. A list with only phase-2 Spitfires may spend too many Orders crossing defended 24–32-inch lanes. Robert independently notes MO's expensive and restricted long-range options.
2. **Low end, not knight quality, is the key list constraint.** Robert's objection is specifically the lack of cheap *useful* Regular Orders: Fugazi **AVA 1**, 11-point baseline Crosiers, limited inexpensive extras and 8-point Mulebots with awkward S4 deployment. A premium gun plus knight team needs a deliberate order/secondary-scoring budget; 13–14 models can still work if NCO/TacAware and secondary specialists are doing enough.
3. **Crosier utility is no longer mere tax.** Ryan likes the **24-point MSV2 HMG** as an inexpensive anti-visual-tech first-stage tool or backup gun, **19-point MSR Minelayer** as an ARO/E/M mine package, and small **Duo/Haris** packages that can switch tasks; he explicitly does *not* claim BS12 makes the HMG an apex gun. Robert rates it an occasional desperation/backup choice because it lacks premium gunfighter stats. Pick it to solve MSV/long-lane coverage cheaply, not to replace every TAG/Hospitaller.
4. **Order Sergeant FTO hacker + Pitcher is efficient *network projection*.** Robert specifically argues against buying a very expensive HI Pitcher merely to extend **De Fersen**: the 18-point linkable Order Sergeant can do that job. Trinitarian deployable-repeater/minelayer, Peacemaker, Pathfinder and Fugazi expand the network; **Knight of Justice hacker** can throw its own Pitcher. This is why post-October MO can field an actual hacking plan, whereas older "MO has poor hacking" diagnoses are date-dependent.
5. **Build distinct Fireteams for distinct jobs.** Ryan favors *optionality*: Crosier/MSV gun + Order Sergeant Pitcher, Santiago FTO + inexpensive escort, or a Teutonic/NCO/paramedic core; Tactical Awareness demonstrates both a **hacker/Guided combined-arms list** and a **durable-knight/Blitzen-Panzerfaust tower** backed by Baggage. A full five-knight Crusade is not a universal default; it is justified when its HMG/Doctor/TinBot pieces all need the same route.
6. **Redundant scoring and asymmetric AROs matter.** Sneaky's tournament group used Santiago LT Spitfire + KHD/TinBot and a Crux/Teutonic attack package with *two* Trinitarian MSRs. The second Teutonic specialist remained useful after the Crux died. His transcript also documents the **limits**: Tri MSRs can lose to mimetic TAGs or effective Triangulated Fire. Hidden snipers deter approaches; they are not an answer to every active-turn attacker.
7. **Point-defense is not just the most expensive ARO.** Sneaky's REM discussion likes Sierra's 360° Total Reaction in MO because HI firepower is costly to leave on guard, while Robert likes cheap *linked* Black Friar Albedo/MSV2 or Crosier/E/M setups selectively. Raveneye mine, Curator turret, Flash Pulse and Warcor can delay at lower investment. Do not buy a Sierra, Friar and two Trinitarian snipers by reflex; examine the specific lanes/threats.

#### TAGs, motorized troops and shared PanO comparisons — N5.3 data

**No unit of type `VH` appears on the current MO roster.** Its motorcycle unit is **Motorized Montesa (HI, S4)**, not a vehicle profile. **Redeye is not available in MO** even though another PanO sectorial can take it; do not import NCA examples as legal MO lists.

| Option | Best reason to include | Why/when it disappoints |
|---|---|---|
| **Tikbalang of Montesa — 68 pts, 1.5 SWC** | **Default efficient long-range gun**: BS15 + Mimetism (-3), Climbing Plus, HMG, Tactical Awareness (**no NCO**), smaller S6; can open fire lanes and reposition for fewer points than Seraph. | **No AP HMG and no MO Tik LT (+1)**; struggle against hard ARM unless another piece brings AP/E/M/hacking. **No Pathfinder Fireteam** in MO: unlike Kestrel, cannot copy Tik + TacAware Pathfinder Duo. |
| **Seraph MULTI HMG — 74 pts, 1.5 SWC** | **Premium reach and relocation**: BS15, ARM7, 3 STR, Super-Jump, NCO + TacAware, MULTI HMG; can attack from surprising elevation at 24–32-inch ranges and return to safety. Robert and Sneaky **both favor this as the safer default** because the rangeband enables the jumping gun plan. | Large S7 target, a very expensive centerpiece and a thinner specialist/support shell. Avoid exposing it during reactive turn just because it is armored; plan Engineer/Palbot access and a backup scorer. |
| **Seraph AP Spitfire + Auxbot — 72 pts, 1.5 SWC** | **Dense table/short-mid fork**: AP against armor and Auxbot template pressure complement the TAG's speed and CC deterrence. WIP12 hosts appreciate the dramatic Auxbot fork. | Sneaky found Spitfire rangebands made it harder to exploit Super-Jump; Robert prefers HMG reach. The Auxbot does not justify fighting long-range AROs with a Spitfire. |
| **Holy Sepulchre NCO AP HMG — 53 pts, 1 SWC** | **Less-expensive pseudo-TAG**: AP HMG, Stealth, Holoprojector/Surprise Attack, BTS9/Warhorse, lower S5 footprint and NCO; frees ~15–21 points for midfield specialists, TinBots or another attack vector. | Robert warns it is still BS14 without persistent visual mods: use deliberate Surprise Attack peeks rather than asking it to win repeated open-ended gunfights. Ryan emphasizes its reduced hacking susceptibility versus TAGs. |
| **Motorized Montesa Paramedic — 23 pts, 0 SWC** | **Fast scoring and flank switch**: MOV20-15 on a motorcycle; optional Velox Duo for a planned mobile package. | S4 positioning, Limited Cover/Impetuous exposure and lane constraints. The **20-point FTO foot Montesa** provides a cheaper linked Blitzen/paramedic roadblock; the **26-point forward-deployed foot Paramedic** buys S2 midfield access. Neither foot profile is a vehicle. |

**Disagreement worth keeping:** Loss of Lieutenant's TAG panel liked Seraph's *raw* quality but downgraded its *in-MO* value because 72–74 points plus higher-than-average cost per supporting Order can leave the rest of the list too thin. Robert recommends trying the spectacular Seraph anyway, but often prefers the 68-point Tik as a **more repeatable gunfighting investment**. Sneaky says the TAGs are good **but MO is worse at supporting them than Kestrel/Vanilla**, where cheaper utility slots and (for Kestrel) Tik LT/FT interactions alter the arithmetic. This is *faction fit vs unit power*, not a disagreement about Seraph's stats.

#### REM selection — distinguish role from cheap Order

| REM | Select it because... | Tradeoff / rival |
|---|---|---|
| **Fugazi 7 pts; AVA 1** | Cheapest Regular Order, Mimetism(-3) Flash Pulse ARO, Repeater and rear-DZ AD deterrence. Sneaky describes it as his usual start. | Not a scalable two-bot battery here; exposed Repeater can open a hostile hacking vector. |
| **Mulebot 8 pts Baggage / 14 pts EVO / 17 pts TR Combi** | Baggage reloads valuable **Panzerfaust/Blitzen/Pitcher** stock; EVO supports Combat Jump and REM programs; 8-point version cheaply fills the Order pool. Robert shows Baggage beside multi-disposable knight AROs. | S4 deployment footprint; don't buy EVO without an actual target/program plan, or two baggage bots if there is no deployable space/reload use. |
| **Pathfinder 14 / 17 pts TacAware** | Fast independent **Sensor + FO + Repeater + Triangulated Fire** specialist, useful for clearing markers/reaching buttons while knights attack. TacAware helps self-fund. | **Cannot join any MO Fireteam**, unlike faction-specific tactics imported from Kestrel; vulnerable as a low-ARM repeater. |
| **Bulleteer 19 Shotgun / 22 Spitfire** | Mimetism(-6), fast gun and Repeater; **Spitfire** is a lower-cost gun/fork option in an Order Sergeant or Velox link; EVO investment becomes more valuable if also used elsewhere. | ARM1 single-Wound REM; shorter-band gun cannot replace the first long-range ARO opener. Build cover lanes or engineer recovery. |
| **Peacemaker 23–27 pts** | Forward Deployment (+20), repeater and **Auxbot Heavy Flamethrower / mine option** to threaten midfield and project De Fersen/Justice hacking; unlike Bulleteer it starts forward. | Sneaky specifically dislikes the **S4 deployment-space problem**, especially multiples, despite liking its profile. He favors the Auxbot/minelayer package; other players may accept the footprint for midfield lockout. |
| **Sierra 18 Thunderbolt(+1B) / 23 HMG** | Affordable **Total Reaction + 360°** backline ARO: keeps costly Knights free to attack, watches for AD, and is repairable. Thunderbolt saves 5 pts/1 SWC versus HMG; HMG brings its own range/damage pattern. | No mimetic defense; an exposed Sierra can be removed cheaply by dedicated ARO killers. Pick based on expected rangebands and SWC, not reflexively HMG. |
| **Clipper Guided ML 16 / FTO-labelled ML(+1B) 19** | Guided option becomes relevant **only** when Pitcher/Repeater/Spotlight plan is serious. Tactical Awareness used it with multiple high-end hackers. | **MO Fireteam chart does NOT link the FTO-labelled Clipper**; ordinary Guided setup is order- and support-hungry. |
| **Palbot 3 pts** | Remote Engineer reach for Tik/Seraph/REMs or Doctor reach for knights without moving the support specialist into danger. | Requires an actual controller and protected service route; it is not an independent order. |

#### Explicit differences of opinion, with explanation

- **Knight Commander LT(+1):** Ryan values Holomask LT/CoC flexibility and extra NCO fuel; **Robert calls the 24-point LT(+1) a possible trap** compared with the 18-point Teutonic LT: an expensive passive commander only makes sense if an NCO (especially Seraph) truly uses the added Order each turn. Never cluster your LT and *only* CoC insurance in one killable team.
- **Knight of Justice hacker vs De Fersen:** **Ryan** prefers the Justice hacker's **Pitcher, MULTI Marksman Rifle, D-Charges, BTS9 and Wildcard** multifunctionality in aggressive Haris packages; **Robert** calls De Fersen's WIP14 + Trinity(+1SD) an apex hacker and says a cheaper Order Sergeant Pitcher is enough to project him. Different jobs: autonomous attacking hacker vs best pure hacking contest.
- **Crosier/knight composition:** **Ryan** treats the now-useful Crosier HMG/MSR and flexible miniature links as serious options; **Sneaky** favors many real knights and sometimes runs without a Crosier Core; **Robert** argues both are plausible, but the elite-only build often fails its order budget. Start from mission roles, not an obligatory Core or "must run a TAG" dogma.
- **Teutonic / Montesa value:** **Robert** strongly favors 18–20-point Teutonic specialist/TinBot and **20-point foot Montesa FTO** as exceptional tough cheap ARO/scoring bodies (Blitzen/Panzerfaust, bonus special dice); **Ryan** questions whether updated Teutonic Spitfire/ML gun profiles justify expensive active/ARO commitments given Limited Cover, though still likes them as linked utility. Cheap defensive knight **≠** expensive knight main gun.
- **Hospitaller HMG teams:** **Ryan** plays a Hospitaller HMG-led Haris that clears first-stage targets while Doctor/Justice hacker follow and take objectives; **Robert** finds *multiple* Hospitallers a poor fit for MO's tight cheap-order economy, preferring a single premium shooter supported by lower-cost knights. Decide whether linked healing/guns actually saves Orders compared with a standalone Tik/Sepulchre.
- **Seraph / Tik / Sepulchre:** Raw Seraph movement and durability vs Tik's cheaper Mimetism gun vs Sepulchre's cheaper AP/Warhorse. Do not call any automatic; terrain, opponent ARM/hacking, need for long-range opener, and remaining 200+ points decide.

**Check current Army chart first.** Videos/podcasts may call historical legal Fireteams, AVAs or costs that changed by N5.3; this section extracts ideas only and deliberately preserves the latest reference's numbers and `FT-MO-01`–`04` legality.

### Shared PanO REM cross-check (2026-10-19): two viable Peacemaker roles

These are **additional primary-transcript opinions**, not replacements for the current Military Orders Fireteam chart or the MO-specific tactical evaluation above.

- **Peacemaker Minelayer (24 pts / 0.5 SWC) for reactive denial.** KingButt's [Vanilla PanO discussion (WIP12 E177)](https://open.spotify.com/episode/5YoQVh0YvxS2DCtIIGyskl) prioritizes a forward mine + Auxbot/template + Repeater package to make an enemy alpha expensive before the Peacemaker is activated. It supports MO's hacking/midfield-defence plan without needing a Fireteam; watch the S4 footprint.
- **Peacemaker +1B Boarding Shotgun/Auxbot (27 pts) for active assault.** Trent's [NCA discussion (WIP12 E201, ~57–59 min)](https://open.spotify.com/episode/3FT1No7zFHzpj7WC63hcCb) explicitly prefers the 27-point offensive version in lists that can exploit burst and projected Repeater/template pressure; he contrasts this with other players' preference for Minelayer. **Choose which job the list lacks** instead of treating either profile as a universal default. Any NCA/Kestrel Fireteam benefits in that discussion **do not transfer to MO**; use the chart above.
- **Sierra and Pathfinder remain situational for opposite reasons.** KingButt omits Sierra when Helots/Firefly turrets already cover reactive lanes—but **MO has no Helots/Fireflies in its pinned roster**, so a repairable 18-point TR Thunderbolt Sierra has less role overlap and can free knights to attack. Dante/Tristan [Vanilla PanO reaction](https://www.youtube.com/watch?v=qp458fqYq_s) instead value its repairable persistence. Pathfinder **17-point Tactical Awareness FO/Repeater/Sensor** is preferred for *independent scoring movement*, not because MO can link it (it cannot).
- **Crossover VH/TAG reading:** [WIP12 E180 Kestrel with Daboarder (~33–41 min)](https://open.spotify.com/episode/3JXkarf51Os0UUopYrM7IW) gives a strong **Redeye Blitzen** case for tempo/anti-VH defence; [WIP12 E201 NCA (~83–87 min)](https://open.spotify.com/episode/3FT1No7zFHzpj7WC63hcCb) argues for **GL Continuous Damage** alternate-angle utility. Redeye is **not on MO's current standard roster**, so these are comparative PanO design lessons, **not MO picks**. MO TAG decisions remain Tikbalang versus Seraph in their actual roster.

See [Vanilla PanO transcript-backed review](panoceania.md#transcript-backed-competitive-tactics-research-2026-10-19) for the full conflicting-opinion and source index.

## Validation and maintenance

- Standard roster represented: **36 units**.
- Optional-mode hooks: Confessor Spec-Ops and Confessor Team-Ops.
- Canonical Fireteam rows represented: **Military Orders, Order Sergeants, Crusade, Velox, Wildcards**.
- Limits preserved: `CORE 1`, `HARIS 1`, raw `DUO 256` = InfinityDB `unlimited`.
- Parenthetical source comments are stored as Counts-as/equivalence labels.
- FTO restrictions are applied only where the Fireteam member row/name contains an FTO marker/comment.
- No Fireteam access is inferred solely from a loadout having `FTO` in its name.
- Clipper option 5 is deliberately shown with no Fireteam access despite being labelled FTO because there is no Military Orders chart row for Clipper.
- Santiago Combat Jump options are deliberately excluded from Fireteams per the unit's explicit Army note.
- Main and Reinforcement Fireteams are not merged.

## Provenance

- Corvus Belli Army-derived source revision: `7.26246.158`.
- Army snapshot commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army data changed on / snapshot date: `2026-09-03`.
- InfinityDB semantic cross-check: `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Fireteam source: pinned Army `fireteamChart`, normalized using the same semantics documented in InfinityDB.
- Verified: `2026-10-15`.

**Tactical and purchasing analysis:** [Military Orders faction notes](../../notes/factions/MO/README.md). The factual roster and Fireteam data above remain authoritative.
