---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 105
sectorial_slug: varuna-immediate-reaction-division
sectorial_name: Varuna Immediate Reaction Division
parent_faction: PanOceania
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Varuna Immediate Reaction Division roster, standard loadouts, canonical Fireteam chart, and reverse Fireteam index. Indigo Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Varuna Immediate Reaction Division

## Overview and provenance

Repository-native reference for **Varuna Immediate Reaction Division (Varuna / VIRD)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Varuna source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **27-unit standard Varuna roster** and the complete Varuna `fireteamChart` in the pinned Army source.
- Current Army metadata marks Varuna Immediate Reaction Division as `discontinued: true`, but the N5.3 Army data still contains a complete selectable roster and Fireteam chart. This file records that current data rather than interpreting the metadata flag as a gameplay prohibition.
- Soldier of Fortune entries whose source faction list is empty are excluded from the base roster.
- `Indigo Spec-Ops` and `Indigo Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- Helot Militia has both FTO and non-FTO profiles. Only the FTO profiles are native members of the Varuna Fireteam row.
- The Undertow Montesa row is explicitly `FTO (Undertow)`; only the on-foot Montesa FTO loadout is used there. The separate Forward Montesa Duo row has no FTO restriction in the source.
- Clipper Dronbot appears as a Wildcard with an explicit `FTO` restriction; only Clipper option 5 is Wildcard-capable.
- Uma Sørensen appears as a Wildcard with an explicit `FTO` restriction and counts as both Fusilier and Kamau; only her FTO options are used for Fireteams.
- Quinn counts as both Fusilier and Kamau. Patsy Garnett counts as both Undertow and Helot. Bipandra counts as Fusilier. Machinist Varuna Div counts as Kamau in Undertow.
- The structured `required: true` rows are preserved as required-choice sets; this file does not reinterpret them as requiring every marked unit type simultaneously.
- Parenthetical Army-chart comments such as `(Fusilier, Kamau)` and `(Undertow, Helot)` are Counts-as / equivalence labels, not join-scope restrictions.
- Linked Reinforcement section: **Code: Capital** (`army_id: 199`). No Reinforcement Fireteam rows are merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Varuna Immediate Reaction Division |
| Parent faction | PanOceania |
| Army ID | 105 |
| Army metadata | `discontinued: true` |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 27 |
| Optional-mode units | Indigo Spec-Ops; Indigo Team-Ops |
| Reinforcement roster | Code: Capital (`199`) |
| Fireteam limits | Core 1; Haris 1; Duo Unlimited (`256`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Sierra Dronbot | 17 | 2 | REM | Regular | — |
| Croc Men | 13 | 4 | SK | Regular | — |
| Mulebots | 38 | 2 | REM | Regular | — |
| Echo-Bravo Rapid Reaction Unit | 1214 | 3 | LI | Regular | — |
| Kamau Amphibious Intervention Teams | 48 | 5 | LI | Regular | Varuna; Undertow required-choice; Cavalry |
| Clipper Dronbot | 18 | 2 | REM | Regular | Wildcard, FTO option only |
| Tech-Bees | 935 | 1 | LI | Regular | — |
| ORC Troops, Varuna Division | 5 | 5 | HI | Regular | Varuna; Undertow required-choice |
| Knights of Montesa | 28 | 2 | HI | Regular + Impetuous | Undertow FTO; Forward Montesa Duo |
| Palbots | 37 | 2 | REM | Peripheral | — |
| Cutters | 12 | 2 | TAG | Regular | — |
| Trauma-Docs | 14 | 1 | LI | Regular | — |
| Peacemaker Armbots | 36 | 1 | REM | Regular | — |
| Richard Quinn | 1490 | 1 | LI | Regular | Wildcard; counts as Fusilier and Kamau |
| Helot Militia | 1222 | 3 | LI | Irregular | Varuna required-choice, FTO profiles only |
| Patsy Garnett | 1225 | 1 | HI | Regular | Wildcard; counts as Undertow and Helot |
| Warcors | 50 | 1 | LI | Irregular | — |
| Motorized Knights of Montesa | 1209 | 2 | HI | Regular + Impetuous | Cavalry required-choice |
| Bulleteer Armbots | 35 | 2 | REM | Regular | Cavalry |
| Machinist Varuna Division | 15 | 2 | LI | Regular | Undertow; counts as Kamau |
| Fusilier Indigo Bipandra | 46 | 1 | LI | Regular | Varuna; counts as Fusilier |
| Pathfinder Dronbot | 16 | 2 | REM | Regular | Wildcard, max 2 |
| Squalos Mk-II | 1651 | 2 | TAG | Regular + Tactical Awareness | Cavalry required-choice |
| Fugazi Dronbots | 19 | 2 | REM | Regular | — |
| Fusiliers | 1 | T | LI | Regular | Varuna required-choice |
| Zulu-Cobra | 1216 | 3 | LI | Regular | — |
| Captain Uma Sørensen | 1491 | 1 | MI | Regular | Wildcard, FTO profiles only; counts as Fusilier and Kamau |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Indigo Spec-Ops | 1912 | Spec-Ops | Varuna Fireteam row, max 1 when Spec-Ops mode is in use |
| Indigo Team-Ops | 1926 | Team-Ops | No ordinary Varuna Fireteam row |

## Unit details

### Sierra Dronbot

**ID 17 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CC Weapon (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CC Weapon (-3) | — |

### Croc Men

**ID 13 · AVA 4 · SK** — `MOV 10-10 | CC 14 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. X Visor, Camouflage, Hidden Deployment, Infiltration, Mimetism (-6), Surprise Attack (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 25 | 0 | Boarding Shotgun, Shock Mine, D-Charges, Silenced Pistol, CC Weapon | — |
| 3 | 29 | 1.5 | MULTI Sniper Rifle, Shock Mine, Silenced Pistol, CC Weapon | — |
| 4 | 33 | 0.5 | Combi Rifle, D-Charges, Shock Mine, Silenced Pistol, CC Weapon; Hacking Device | — |
| 5 | 26 | 0.5 | Boarding Shotgun, D-Charges, Shock Mine, Silenced Pistol, CC Weapon; Minelayer | — |
| 6 | 30 | 0 | Combi Rifle, Flash Pulse, D-Charges, Shock Mine, Silenced Pistol, CC Weapon; Deployable Repeater, Forward Observer | — |

### Mulebots

**ID 38 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Remote Presence, Courage, Baggage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | PARA CC Weapon (-3); Deactivator, Repeater | — |
| 2 | 14 | 0.5 | PARA CC Weapon (-3); EVO Hacking Device | — |
| 3 | 17 | 0 | Combi Rifle, PARA CC Weapon (-3); Repeater, Total Reaction | — |

### Echo-Bravo Rapid Reaction Unit

**ID 1214 · AVA 3 · LI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Parachutist, Decoy (1), Terrain (Aquatic), Surprise Attack (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Boarding Shotgun (+1B), Light Rocket Launcher, Pistol, CC Weapon | — |
| 2 | 25 | 1 | Red Fury, Pistol, CC Weapon | — |
| 3 | 27 | 0 | Combi Rifle, Light Shotgun, WildParrot, Pistol, CC Weapon; Paramedic, MediKit | — |
| 4 | 26 | 0.5 | Combi Rifle, Panzerfaust, Pistol, CC Weapon; Hacking Device | — |

### Kamau Amphibious Intervention Teams

**ID 48 · AVA 5 · LI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Immunity (Shock), Mimetism (-3), Stealth, Terrain (Aquatic).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, E/M Carbine, Silenced Pistol, CC Weapon | Varuna / Undertow / Cavalry |
| 2 | 26 | 1 | HMG, Silenced Pistol, CC Weapon | Varuna / Undertow / Cavalry |
| 3 | 22 | 0.5 | Submachine Gun, Silenced Pistol, CC Weapon; Hacking Device, FastPanda | Varuna / Undertow / Cavalry |
| 4 | 25 | 0 | Combi Rifle, E/M Carbine, Silenced Pistol, CC Weapon; Paramedic, MediKit, Tactical Awareness | Varuna / Undertow / Cavalry |
| 5 | 23 | 1.5 | Heavy Rocket Launcher, Submachine Gun, Silenced Pistol, CC Weapon; MSV1 | Varuna / Undertow / Cavalry |
| 6 | 29 | 1.5 | MULTI Sniper Rifle, Silenced Pistol, CC Weapon; MSV2 | Varuna / Undertow / Cavalry |
| 7 | 23 | 0 | MULTI Rifle, Flash Pulse, Silenced Pistol, CC Weapon; Forward Observer, Sensor, Triangulated Fire | Varuna / Undertow / Cavalry |
| 9 | 20 | 0 | Combi Rifle, E/M Carbine, Silenced Pistol, CC Weapon; Lieutenant | Varuna / Undertow / Cavalry |

### Clipper Dronbot

**ID 18 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher (Guided), PARA CC Weapon (-3) | — |
| 5 | 19 | 1.5 | **CLIPPER DRONBOT FTO** — Missile Launcher (+1B), PARA CC Weapon (-3) | Wildcard only |

### Tech-Bees

**ID 935 · AVA 1 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Specialist Operative, TAGCom; Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 9 | 0 | Adhesive Launcher Rifle, Flash Pulse, Pistol, PARA CC Weapon (-3); Deployable Repeater | — |

### ORC Troops — Varuna Division

**ID 5 · AVA 5 · HI** — `MOV 15-5 | CC 15 | BS 14 | PH 14 | WIP 12 | ARM 4 | BTS 3 | W 2 | S 2`. Varuna profiles add Stealth, Terrain (Aquatic/Jungle), Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 13 | 36 | 1.5 | Feuerbach, Pistol, CC Weapon | Varuna / Undertow |
| 14 | 28 | 0 | Boarding Shotgun (+1B), Pistol, CC Weapon; TinBot: Firewall (-3) | Varuna / Undertow |
| 15 | 30 | 0 | MULTI Rifle, Pistol, CC Weapon; TinBot: Firewall (-3) | Varuna / Undertow |
| 16 | 35 | 1.5 | HMG, Pistol, CC Weapon | Varuna / Undertow |
| 17 | 34 | 0.5 | MULTI Rifle, Pistol, CC Weapon; Hacking Device | Varuna / Undertow |
| 18 | 35 | 1 | HMG, Pistol, CC Weapon; Lieutenant | Varuna / Undertow |
| 23 | 30 | 0 | MULTI Rifle, Pistol, CC Weapon; TinBot: Firewall (-3), Lieutenant | Varuna / Undertow |

### Knights of Montesa

**ID 28 · AVA 2 · HI** — `MOV 10-10 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L2, Limited Cover, Terrain (Aquatic/Jungle), BS Attack (+1SD), Mimetism (-3), Religious Troop, Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 32 | 1.5 | Red Fury, Boarding Pistol, DA CC Weapon (PS=6); Forward Deployment (+20) | Forward Montesa only |
| 3 | 26 | 0 | Boarding Shotgun, Boarding Pistol, DA CC Weapon (PS=6); Paramedic, Forward Deployment (+20) | Forward Montesa only |
| 5 | 20 | 0 | **KNIGHTS OF MONTESA FTO** — Boarding Shotgun, Blitzen, Boarding Pistol, DA CC Weapon (PS=6); Paramedic | Undertow; Forward Montesa |
| 6 | 35 | 1.5 | Spitfire, Drop Bears, Boarding Pistol, DA CC Weapon (PS=6); Forward Deployment (+20) | Forward Montesa only |

### Palbots

**ID 37 · AVA 2 · REM Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CC Weapon (-3) | — |

### Cutters, Varuna Naval Chasseurs

**ID 12 · AVA 2 · TAG** — `MOV 15-10 | CC 18 | BS 15 | PH 15 | WIP 12 | ARM 8 | BTS 6 | W 3 | S 7`. ECM: Guided (-6), Camouflage, Hidden Deployment, Surprise Attack (-3), Mimetism (-6), Remote Presence, Courage, Dodge (PH=11), GizmoKit (PH=13), Terrain (Aquatic), BS Attack (SR-1).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 97 | 2 | MULTI HMG, CC Weapon (PS=5); NCO; Crabbot | — |
| 2 | 95 | 2.5 | MULTI HMG, CC Weapon (PS=5); Lieutenant; Crabbot | — |

### Trauma-Docs

**ID 14 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Doctor, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CC Weapon | — |

### Peacemaker Armbots

**ID 36 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Forward Deployment (+20), Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3 | — |
| 3 | 24 | 0.5 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3B with Minelayer | — |
| 4 | 23 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); no Auxbot | — |
| 5 | 27 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); AUXBOT_3 | — |

### Fusilier Indigo Richard Quinn

**ID 1490 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 13 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Warhorse, Immunity (ARM).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges, Boarding Pistol (+1B), CC Weapon; Forward Observer | Wildcard; counts as Fusilier and Kamau |
| 3 | 26 | 0 | MULTI Rifle, Flash Pulse, D-Charges, Disco Baller, Boarding Pistol (+1B), CC Weapon; Forward Observer | Wildcard; counts as Fusilier and Kamau |

### Helot Militia

**ID 1222 · AVA 3 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular, No Cube, Immunity (Shock), Neurocinetics, Terrain (Aquatic), Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | **HELOT MILITIAMAN FTO** — Shock Marksman Rifle, Pistol, CC Weapon; Sensor | Varuna only |
| 3 | 13 | 1 | **HELOT MILITIAMAN FTO** — Red Fury, Pistol, CC Weapon; Sensor | Varuna only |
| 4 | 10 | 0 | **HELOT MILITIAMAN FTO** — Submachine Gun, Light Rocket Launcher, Pistol, CC Weapon; Sensor | Varuna only |
| 5 | 13 | 0 | Shock Marksman Rifle, Pistol, CC Weapon; Camouflage (1 Use), Surprise Attack (-3) | — |
| 6 | 17 | 1.5 | MULTI Sniper Rifle, Pistol, CC Weapon; Camouflage (1 Use), Surprise Attack (-3) | — |
| 7 | 15 | 1 | Red Fury, Pistol, CC Weapon; Camouflage (1 Use), Surprise Attack (-3) | — |
| 8 | 12 | 0 | Submachine Gun, Light Rocket Launcher, Pistol, CC Weapon; Camouflage (1 Use), Surprise Attack (-3) | — |

### Patsy Garnett

**ID 1225 · AVA 1 · HI** — `MOV 15-5 | CC 19 | BS 14 | PH 14 | WIP 13 | ARM 4 | BTS 3 | W 2 | S 2`. Warhorse, Forward Observer, Stealth, NCO, Terrain (Total), FT Master (Helots).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 34 | 0 | AP Submachine Gun, E/Mitter, Grenades, D-Charges, Flash Pulse, Pistol, Shock CC Weapon (PS=6) | Wildcard; counts as Undertow and Helot |

### Warcors

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular, Journalist.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CC Weapon (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CC Weapon (-3); Sixth Sense | — |

### Motorized Knights of Montesa

**ID 1209 · AVA 2 · HI** — `MOV 20-15 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 4`. Motorcycle, Martial Arts L2, Limited Cover, Dodge (+2.5), Immunity (Shock), Mimetism (-3), Religious Troop, Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Boarding Shotgun, Boarding Pistol, DA CC Weapon (PS=6) | Cavalry required-choice |
| 2 | 26 | 0 | MULTI Rifle, Boarding Pistol, DA CC Weapon (PS=6) | Cavalry required-choice |
| 3 | 29 | 1 | Red Fury, Boarding Pistol, DA CC Weapon (PS=6) | Cavalry required-choice |
| 4 | 23 | 0 | Boarding Shotgun, Boarding Pistol, DA CC Weapon (PS=6); Paramedic, MediKit | Cavalry required-choice |

### Bulleteer Armbots

**ID 35 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Mimetism (-6).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun (+1B), PARA CC Weapon (-3) | Cavalry max 1 |
| 2 | 22 | 1 | Spitfire, PARA CC Weapon (-3) | Cavalry max 1 |

### Machinist — Varuna Division

**ID 15 · AVA 2 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Deactivator, GizmoKit. Varuna profiles add Mimetism (-3), Stealth, Terrain (Aquatic).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 17 | 0 | Combi Rifle, D-Charges, Pistol, CC Weapon | Undertow; counts as Kamau |
| 19 | 18 | 0 | Combi Rifle, D-Charges, Pistol, CC Weapon; Deployable Cover | Undertow; counts as Kamau |
| 20 | 20 | 0 | Combi Rifle, D-Charges, Armed Turret (Combi Rifle), Pistol, CC Weapon | Undertow; counts as Kamau |

### Fusilier Indigo Bipandra

**ID 46 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Doctor (ReRoll -3), Dodge (+2.5), Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Combi Rifle, Nanopulser (+1B), Pistol, CC Weapon; MediKit (+1B) | Varuna; counts as Fusilier |
| 2 | 25 | 0 | Combi Rifle, Nanopulser, Pistol, CC Weapon; MediKit (+1B), Tactical Awareness | Varuna; counts as Fusilier |

### Pathfinder Dronbot

**ID 16 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Forward Observer, Sensor, Triangulated Fire; Deactivator, Repeater.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CC Weapon (-3) | Wildcard, max 2 |
| 2 | 17 | 0 | Combi Rifle, Flash Pulse, PARA CC Weapon (-3); Tactical Awareness | Wildcard, max 2 |

### Squalos Mk-II

**ID 1651 · AVA 2 · TAG** — `MOV 15-10 | CC 18 | BS 15 | PH 15 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), BS Attack (SR-1), Courage, Dodge (+2.5), Dodge (PH=11), GizmoKit (PH=13), Combat Instinct, Remote Presence, Tactical Awareness.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 55 | 1 | MULTI Marksman Rifle, MULTI Pistol (+1B), CC Weapon (PS=5); Crabbot | Cavalry required-choice |
| 2 | 62 | 1.5 | HMG, Grenade Launcher, MULTI Pistol (+1B), CC Weapon (PS=5); Crabbot | Cavalry required-choice |
| 3 | 66 | 1.5 | MULTI HMG, MULTI Pistol (+1B), CC Weapon (PS=5); NCO; Crabbot | Cavalry required-choice |

### Fugazi Dronbots

**ID 19 · AVA 2 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CC Weapon (-3) | — |

### Fusiliers

**ID 1 · AVA T · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CC Weapon | Varuna required-choice |
| 2 | 18 | 1 | HMG, Pistol, CC Weapon | Varuna required-choice |
| 4 | 15 | 1.5 | Missile Launcher, Pistol, CC Weapon | Varuna required-choice |
| 5 | 16 | 1 | MULTI Sniper Rifle, Pistol, CC Weapon | Varuna required-choice |
| 6 | 15 | 0.5 | Combi Rifle, Pistol, CC Weapon; Hacking Device | Varuna required-choice |
| 8 | 12 | 0 | Combi Rifle, Flash Pulse, Pistol, CC Weapon; Deployable Repeater, Forward Observer | Varuna required-choice |
| 9 | 12 | 0 | Combi Rifle, Pistol, CC Weapon; Paramedic, MediKit | Varuna required-choice |
| 10 | 10 | 0 | Combi Rifle, Pistol, CC Weapon; Lieutenant | Varuna required-choice |
| 12 | 12 | 0 | Combi Rifle, Pistol, CC Weapon; Commlink (+1), Specialist Operative | Varuna required-choice |

### Zulu-Cobra

**ID 1216 · AVA 3 · LI** — `MOV 10-10 | CC 14 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Camouflage, Surprise Attack (-3), Forward Deployment (+10), Mimetism (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 1 | Spitfire, Assault Pistol, E/M Mine, CC Weapon | — |
| 2 | 23 | 0 | Combi Rifle, Jammer, Assault Pistol, CC Weapon; Sensor, Triangulated Fire | — |
| 3 | 26 | 0 | Breaker Combi Rifle, Pitcher, Assault Pistol, CC Weapon; Killer Hacking Device | — |
| 4 | 24 | 0 | Breaker Combi Rifle, Flash Pulse, Assault Pistol, CC Weapon; Forward Observer | — |
| 5 | 23 | 0 | Combi Rifle, Jammer, Assault Pistol, CC Weapon; Lieutenant, Sensor, Triangulated Fire | — |
| 6 | 26 | 0.5 | MULTI Marksman Rifle, E/M Mine, Assault Pistol, CC Weapon; X Visor, Minelayer | — |

### Captain Uma Sørensen

**ID 1491 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Immunity (Shock), Combat Instinct, Mimetism (-3), Specialist Operative, Stealth, Terrain (Total), Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | Submachine Gun (+1B), E/M Mine, Silenced Pistol (+1B), CC Weapon; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 2 | 25 | 0 | **UMA SØRENSEN FTO** — Breaker Combi Rifle, Silenced Pistol (+1B), CC Weapon; X Visor | Wildcard; counts as Fusilier and Kamau |
| 3 | 23 | 0 | **UMA SØRENSEN FTO** — Submachine Gun (+1B), E/M Mine, Silenced Pistol (+1B), CC Weapon; X Visor | Wildcard; counts as Fusilier and Kamau |
| 4 | 25 | 0 | **UMA SØRENSEN FTO** — Breaker Combi Rifle, Silenced Pistol (+1B), CC Weapon; X Visor, Lieutenant | Wildcard; counts as Fusilier and Kamau |

## Fireteam chart limits

Current army-wide limits: **Core 1; Haris 1; Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/varuna-immediate-reaction-division/7.26329.478.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Varuna Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| FUSILIER | 0 | 5 | * | — | `fusiliers` |
| HELOT MILITIAMAN FTO | 0 | 2 | * | — | `helot-militia` |
| KAMAU | 0 | 3 | — | — | `kamau-amphibian-intervention-teams` |
| ORC Varuna Div. | 0 | 2 | — | — | `orc-troops` |
| BIPANDRA | 0 | 1 | — | (Fusilier) | `fusilier-indigo-bipandra` |
| INDIGO | 0 | 1 | — | Spec-Ops | `indigo-spec-ops` |

### Undertow Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ORC Varuna Div. | 0 | 5 | * | (Undertow) | `orc-troops` |
| KAMAU | 0 | 5 | * | (Undertow) | `kamau-amphibian-intervention-teams` |
| KNIGHT OF MONTESA | 0 | 2 | — | FTO (Undertow) | `knights-of-montesa` |
| MACHINIST Varuna Div | 0 | 2 | — | Varuna Div (Kamau) | `machinists` |

### Cavalry Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SQUALO Mk-II | 0 | 2 | * | — | `squalos-mk-ii` |
| MOTORIZED KNIGHT OF MONTESA | 0 | 2 | * | — | `motorized-knights-of-montesa` |
| BULLETEER | 0 | 1 | — | — | `armbots-bulleteer` |
| KAMAU | 0 | 1 | — | — | `kamau-amphibian-intervention-teams` |

### Forward Montesa Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| KNIGHT OF MONTESA | 2 | 2 | — | — | `knights-of-montesa` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| PATHFINDER DRONBOT | 0 | 2 | — | — | `pathfinder-dronbot` |
| CLIPPER DRONBOT | 0 | 1 | — | FTO | `clipper-dronbot` |
| QUINN | 0 | 1 | — | (Fusilier, Kamau) | `fusilier-indigo-richard-quinn` |
| UMA SØRENSEN | 0 | 1 | — | FTO (Fusilier, Kamau) | `captain-uma-sorensen` |
| PATSY GARNETT | 0 | 1 | — | (Undertow, Helot) | `patsy-garnett` |

## Recommended Fireteam compositions — N5.3 audited

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Non-canonical tactical overlay** checked against the pinned N5.3 chart and profiles (2026-11-19). Every row is an **alternative**, not a claim that the same models are simultaneously available for every proposed link. Exact pinned options and individual totals are in pts/SWC. FT level is based on same-Unit or chart *Counts-as* equivalence, **not raw team size** ([N5.3 bonuses](https://infinitythewiki.com/Fireteam_Bonuses)): FT2 BS Attack (+1 SD), FT3 +3 Discover/+1 Dodge, FT4 +1 BS, FT5 Sixth Sense.

**Legality checklist:** 1 Core, 1 Haris, unlimited Duos. *Varuna* needs **Fusilier or Helot FTO options 1/3/4** required-choice; *Undertow* needs **Kamau or Varuna ORC**; *Cavalry Duo* needs **Squalos Mk-II or motorized Montesa**; *Forward Montesa Duo* uses exactly **two foot Knights of Montesa**, different from motorized. Foot Montesa only **FTO option 5** in Undertow; Machinist counts as Kamau there. Patsy counts as Helot/Undertow but does not remove the Varuna Helot/Fusilier or Undertow ORC/Kamau requirement; Clipper is Wildcard **FTO option 5** only. When running Patsy + two Helots and another Undertow **Haris**, assign the Helot trio as a **three-member Core**, not a second Haris. FT Master (Helots) is conditional; it does not make every irregular Helot elsewhere a regular Order.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best Helot command/control Core** | Helot FTO LRL (opt 4: 10/0)<br>Helot FTO Red Fury (opt 3: 13/1)<br>Patsy FT Master (opt 1: 34/0) | Varuna Core · 3 | **FT3** | **57/1** | Two Helot FTO and Patsy (counts as Helot) give FT3; FT Master (Helots) Order conversion is conditional. | [Report #226](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md): played unit trio; use **Core 3** if also running one Undertow Haris. |
| **Best long-range Undertow Haris** | ORC Feuerbach (opt 13: 36/1.5)<br>Kamau HRL/MSV1 (opt 5: 23/1.5)<br>Kamau MSV2 MULTI Sniper (opt 6: 29/1.5) | Undertow Haris · 3 | **FT3** | **88/4.5** | ORC and two Kamau all count as Undertow (FT3), combining Feuerbach and two different ARO ranges. | [Report #226](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md): three unit types explicitly reported together; modern options rebuilt. |
| **Best economy defensive Kamau Duo** | Kamau MSV2 MULTI Sniper (opt 6: 29/1.5)<br>Varuna Machinist Engineer (opt 3: 17/0) | Undertow Duo · 2 | **FT2** | **46/1.5** | Kamau MSV2 sniper plus Machinist (counts as Kamau) yields FT2, real Engineer recovery and spare Haris. | [Report #019](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): Kamau sniper + Machinist Duo played; current options reconstructed. |
| **Best TAG/specialist Cavalry Duo** | Squalos MULTI HMG NCO (opt 3: 66/1.5)<br>Pathfinder Tactical Awareness (opt 2: 17/0) | Cavalry Duo · 2 | **FT1** | **83/1.5** | Squalos MULTI HMG NCO paired with Tactical Awareness Pathfinder scores and repairs support indirectly; mixed FT1. | [Report #019](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): alternative list reports Squalos + Pathfinder Duo; modern options. |
| **Best cheap mobile Cavalry Duo** | Motorized Montesa Paramedic (opt 4: 23/0)<br>Kamau FO/Sensor (opt 7: 23/0) | Cavalry Duo · 2 | **FT1** | **46/0** | Motorized Montesa Paramedic provides mobility; Kamau FO provides sensors/longer scoring presence; FT1. | Constructed [N5.3 chart](#fireteams) recommendation. |
| **Best forward specialist Duo** | Foot Montesa FD Red Fury (opt 2: 32/1.5)<br>Foot Montesa FD Paramedic (opt 3: 26/0) | Forward Montesa Duo · 2 | **FT2** | **58/1.5** | The actual two **foot** Montesas share the same unit and provide FT2; neither is the motorized S4 variant. | Constructed current-chart recommendation. |

**Evidence boundary:** Reports #019, #203 and #226 support the linked **unit architecture**; some examples were played in *different army lists*. Option numbers/prices here are modern reconstructions, not postdated claims about those historical games. The [Varuna guide](../../notes/factions/Varuna/varuna-overview.md) and [Brookhurst faction discussion](https://www.youtube.com/watch?v=WOvaahZlyQE) provide context, not confirmation of exact member options.


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best affordable FT5 TAG-support Core** | Fusilier Hacker (opt 6: 15/0.5)<br>Fusilier Paramedic (opt 9: 12/0)<br>Fusilier basic (opt 1: 10/0)<br>Fusilier basic (opt 1: 10/0)<br>Quinn FO/MSV1 (opt 1: 26/0) | Varuna Core · 5 | **FT5** | **73/0.5** | Four Fusiliers + Quinn (counts as Fusilier) deliver FT5 and retain budget for independent Cutter/Squalos. | [Report #203](../../notes/battle-reports/201-210-n5-battle-report-tactical-analysis.md): this five-body unit mix explicitly fielded; modern options reconstructed. |
| **Best mixed midfield four-body Core** | Kamau HRL/MSV1 (opt 5: 23/1.5)<br>Foot Montesa FTO Blitzen/Paramedic (opt 5: 20/0)<br>Foot Montesa FTO Blitzen/Paramedic (opt 5: 20/0)<br>Pathfinder Tactical Awareness (opt 2: 17/0) | Undertow Core · 4 | **FT3** | **80/1.5** | Kamau and two Montesa FTO count as Undertow; Pathfinder is separate, so four members = FT3. | [Report #019](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): played Kamau/Montesa/Pathfinder shape; N5.3 profiles rebuilt. |
| **Best 5-body elite anti-armor Core** | Kamau HRL/MSV1 (opt 5: 23/1.5)<br>Kamau MSV2 MULTI Sniper (opt 6: 29/1.5)<br>Kamau Tactical Awareness Paramedic (opt 4: 25/0)<br>ORC Feuerbach (opt 13: 36/1.5)<br>ORC Firewall TinBot BSG (opt 14: 28/0) | Undertow Core · 5 | **FT5** | **141/4.5** | Three Kamau with two ORC (all Undertow-equivalent) make FT5, but use substantial SWC and points. | Constructed current-chart apex skew; not the default efficient list. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| BULLETEER ARMBOTS | 35 | Cavalry Fireteams (DUO): 0–1; BULLETEER |
| Indigo Spec-Ops Captain UMA SØRENSEN | 1491 | Wildcards: 0–1; UMA SØRENSEN FTO (Fusilier, Kamau) |
| 'CLIPPER' DRONBOTS | 18 | Wildcards: 0–1; CLIPPER DRONBOT FTO |
| FUSILIER INDIGO BIPANDRA | 46 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–1; BIPANDRA (Fusilier) |
| FUSILIER INDIGO RICHARD QUINN | 1490 | Wildcards: 0–1; QUINN (Fusilier, Kamau) |
| FUSILIERS | 1 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–5 *; FUSILIER |
| HELOT MILITIA | 1222 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–2 *; HELOT MILITIAMAN FTO |
| INDIGO SPEC-OPS | 1912 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–1; INDIGO Spec-Ops |
| KAMAU Amphibious Intervention Teams | 48 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–3; KAMAU<br>Undertow Fireteams (HARIS/ CORE/ DUO): 0–5 *; KAMAU (Undertow)<br>Cavalry Fireteams (DUO): 0–1; KAMAU |
| KNIGHTS OF MONTESA | 28 | Undertow Fireteams (HARIS/ CORE/ DUO): 0–2; KNIGHT OF MONTESA FTO (Undertow)<br>Forward Montesa Fireteams (DUO): 2–2; KNIGHT OF MONTESA |
| MACHINISTS | 15 | Undertow Fireteams (HARIS/ CORE/ DUO): 0–2; MACHINIST Varuna Div Varuna Div (Kamau) |
| MONTESA ORDER MOTORIZED KNIGHTS | 1209 | Cavalry Fireteams (DUO): 0–2 *; MOTORIZED KNIGHT OF MONTESA |
| ORC TROOPS | 5 | Varuna Fireteams (HARIS/ CORE/ DUO): 0–2; ORC Varuna Div.<br>Undertow Fireteams (HARIS/ CORE/ DUO): 0–5 *; ORC Varuna Div. (Undertow) |
| PATHFINDER DRONBOTS | 16 | Wildcards: 0–2; PATHFINDER DRONBOT |
| PATSY GARNETT, Orc Troops' Varuna Div. NCO | 1225 | Wildcards: 0–1; PATSY GARNETT (Undertow, Helot) |
| SQUALOS Mk-II, PanOceanian Armored Cavalry Heavy Lancers | 1651 | Cavalry Fireteams (DUO): 0–2 *; SQUALO Mk-II |

## Derived tactical index

These tags are analytical conveniences for modular list-building, not Army characteristics.

| Unit / profile | Tactical tags |
|---|---|
| Fusiliers | cheerleader, specialist, long-range ARO, hacker, network projection |
| Kamau | long-range attack, long-range ARO, mid-range attack, specialist, hacker, tech-counter |
| ORC Varuna | long-range attack, mid-range attack, hacker, tech-counter |
| Helot Militia | long-range ARO, mid-range ARO, DZ defense, midfield defense |
| Richard Quinn | mid-range attack, specialist, tech-counter |
| Bipandra | specialist, medical support |
| Patsy Garnett | mid-range attack, specialist, Lieutenant-order support, close assault |
| Uma Sørensen | midfield specialist, midfield defense, close assault, Lieutenant option |
| Zulu-Cobra | midfield specialist, midfield defense, hacker, KHD, network projection, tech-counter |
| Croc Men | midfield specialist, midfield defense, hacker, network projection, long-range ARO |
| Echo-Bravo | airborne, enemy-DZ attacker, specialist, hacker |
| Cutter | TAG support, long-range attack, enemy-DZ attacker, Lieutenant/NCO option |
| Squalos Mk-II | TAG support, long-range attack, mid-range attack, Lieutenant-order support |
| Motorized Montesa | close assault, specialist, enemy-DZ attacker |
| Knight of Montesa | close assault, midfield specialist, mid-range attack |
| Sierra | long-range ARO, REM support |
| Clipper | long-range attack, guided attack, REM support |
| Bulleteer | mid-range attack, REM support, network projection |
| Peacemaker | midfield attack, midfield defense, network projection, REM support |
| Pathfinder | midfield specialist, network projection, tech-counter, REM support |
| Fugazi | cheerleader, network projection, REM support |
| Mulebot | cheerleader, REM support, hacker, network projection, baggage |
| Machinist Varuna | specialist, TAG support, REM support, tech-counter |
| Tech-Bee | specialist, TAG support, network projection |
| Trauma-Doc / Palbot | specialist, support |
| Warcor | cheap ARO, cheerleader |

## Provenance and validation

- Corvus Belli Army-derived source revision: `7.26246.158`.
- Army snapshot commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army data changed on: 2026-09-03.
- InfinityDB semantics/reference commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.
- Generated/verified: 2026-10-15.
- Standard roster count validated from source-faction membership: **27** logical units, excluding optional Indigo Spec-Ops/Team-Ops and Soldier of Fortune entries with empty faction membership.
- Canonical Fireteam chart validated against the source `fireteamChart`: 4 native team rows + Wildcards; limits Core 1 / Haris 1 / Duo unlimited.
- All Fireteam maximums, required-choice flags, Counts-as labels, and explicit FTO markers are preserved.
- Profile-restricted Fireteam access is explicitly represented for Helot FTO, Knight of Montesa FTO in Undertow, Clipper FTO, and Uma Sørensen FTO.
- Forward Montesa is represented separately as an exact two-Montesa Duo with no FTO marker in the source row.
- Quinn's Fusilier/Kamau equivalence, Uma's Fusilier/Kamau equivalence, Patsy's Undertow/Helot equivalence, Bipandra's Fusilier equivalence, and Machinist Varuna's Kamau equivalence are preserved.
- Main and Reinforcement charts are not merged.

**Tactical and purchasing analysis:** [Varuna Immediate Reaction Division faction notes](../../notes/factions/Varuna/varuna-overview.md). The factual roster and Fireteam data above remain authoritative.
