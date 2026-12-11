---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 106
sectorial_slug: svalarheima-s-winter-force
sectorial_name: Svalarheima's Winter Force
parent_faction: PanOceania
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Svalarheima's Winter Force roster, standard loadouts, canonical Fireteam chart (November 25 reconciled), and reverse Fireteam index. Indigo Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Svalarheima's Winter Force

## November 2026 Army profile update

**Precedence:** These corrections supersede conflicting archived profile rows. The original source pin is retained for unchanged fields; The November 25 Fireteam chart and Fireteam access index were reconciled on 11 December 2026; remaining roster/profile audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25, 2026; Army backup `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.478`.

- Gunnar and Oktavia changed; see individual sections.


## Overview and provenance

Repository-native reference for **Svalarheima's Winter Force (SWF / WinterFor)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived SWF source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **38-unit standard SWF roster** and the complete SWF `fireteamChart` in the pinned Army source.
- Soldier of Fortune entries whose source faction list is empty are excluded from the base roster.
- `Indigo Spec-Ops` and `Indigo Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself. Beasthunter and Clipper both have FTO-labelled options but no SWF Fireteam-chart row.
- Parenthetical Army-chart comments are treated as Counts-as / equivalence labels, not as join-scope restrictions.
- The structured `required: true` rows in WinterFor Alpha and WinterFor Beta are preserved as required-choice sets; this file does not reinterpret them as requiring every marked unit type simultaneously.
- Uma Sørensen is restricted to FTO profiles by her Wildcard row. Gunnar is restricted to the `GUNNAR FTO` profile because that is the Wildcard row name. Blade-Ops is restricted to `BLADE FTO` in the Fusilier Fireteam. WinterFor Beta explicitly uses `KNIGHT HOSPITALLER FTO`.
- Linked Reinforcement section: **Code: Capital** (`army_id: 199`). No Reinforcement Fireteam rows are merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Svalarheima's Winter Force |
| Parent faction | PanOceania |
| Army ID | 106 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 38 |
| Optional-mode units | Indigo Spec-Ops; Indigo Team-Ops |
| Reinforcement roster | Code: Capital (`199`) |
| Fireteam limits | Core 1; Haris 2; Duo unlimited |
| Fireteam chart | yes |

## Roster index

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Peacemaker Armbots | 36 | 2 | REM | Regular | — |
| Jotums | 44 | 2 | TAG | Regular | — |
| Fusilier Indigo Richard Quinn | 1490 | 1 | LI | Regular | Wildcard; counts as Fusilier |
| Tech-Bees | 935 | 1 | LI | Regular | — |
| Beasthunters Free Guild | 1570 | 1 | SK | Irregular | —; FTO-labelled option has no SWF chart row |
| Infirmarers of Saint Lazarus | 1487 | 2 | MI | Regular | Wildcard; counts as WinterFor Alpha / Nisse |
| Knight Hospitaller Kyle Hawkins | 1586 | 1 | HI | Regular | Fusiliers; WinterFor Beta; counts as Fusilier / Knight Hospitaller |
| Oktavia Grímsdóttir | 1501 | 1 | LI | Regular | Fusiliers |
| Bøyg Soldiers | 1507 | 2 | HI | Regular | WinterFor Beta required-choice |
| Knights Hospitaller | 6 | 3 | HI | Regular | WinterFor Beta required-choice, FTO profiles only |
| Locust | 769 | 2 | SK | Regular | — |
| Sierra Dronbots | 17 | 2 | REM | Regular | — |
| Valkyrie | 1343 | 1 | MI | Regular | Wildcard; counts as WinterFor Alpha |
| Kunai Solutions Ninjas | 1502 | 1 | SK | Regular | — |
| Nisses | 3 | 5 | MI | Regular | Nisses; WinterFor Beta |
| Knight of Justice | 1489 | 2 | HI | Regular | Wildcard |
| Captain Uma Sørensen | 1491 | 1 | MI | Regular | Wildcard, FTO profiles only; counts as Fusilier / Nisse |
| Pathfinder Dronbots | 16 | 2 | REM | Regular | — |
| Liang Kai | 1500 | 1 | WB | Regular + Impetuous | — |
| Blade-Ops | 1751 | 2 | LI | Regular | Fusiliers, FTO profiles only; counts as Fusilier |
| Shona Carano | 1505 | 1 | MI | Regular | Wildcard |
| Warcors | 50 | 1 | LI | Irregular | — |
| ORC Troops WinterFor | 5 | 5 | HI | Regular | Fusiliers; WinterFor Alpha required-choice |
| Fugazi Dronbots | 19 | 3 | REM | Regular | — |
| Palbots | 37 | 2 | REM | Peripheral | — |
| Trauma-Docs | 14 | 1 | LI | Regular | — |
| Nøkken | 1484 | 4 | LI | Regular | — |
| Mulebots | 38 | 2 | REM | Regular | — |
| Bulleteer Armbots | 35 | 2 | REM | Regular | Bulleteers Duo |
| Vargar Maximum Security Team | 1486 | 5 | MI | Regular | WinterFor Alpha required-choice |
| Pilot-X Team | 1903 | 1 Pilot-X + 0–2 RacerBots | LI + REM | Regular | — |
| Clipper Dronbot | 18 | 2 | REM | Regular | —; FTO-labelled option has no SWF chart row |
| Karhu Special Group | 1485 | 5 | MI | Regular | Fusiliers; WinterFor Alpha; WinterFor Beta; Bulleteers |
| Gunnar Lundmark | 1508 | 1 | MI | Regular | Wildcard, Gunnar FTO only; counts as Fusilier / Karhu |
| Fusiliers | 1 | T | LI | Regular | Fusiliers |
| Hannibal | 1345 | 1 | MI | Regular | Wildcard; counts as WinterFor Alpha |
| Machinist WinterFor | 15 | 1 | LI | Regular | Wildcard; counts as Nisse |
| Flight Officer Agnes Ferreira | 1504 | 1 | LI | Regular | Wildcard |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Indigo Spec-Ops | 1912 | Spec-Ops | Fusiliers Fireteam row, max 1 when Spec-Ops mode is in use |
| Indigo Team-Ops | 1926 | Team-Ops | No ordinary SWF Fireteam row |

## Unit details

### Peacemaker Armbots

**ID 36 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Forward Deployment (+20), Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3 | — |
| 3 | 24 | 0.5 | Heavy Shotgun, Pulzar, PARA CCW (-3); AUXBOT_3B with Minelayer | — |
| 4 | 23 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); no Auxbot | — |
| 5 | 27 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); AUXBOT_3 | — |

### Jotums

**ID 44 · AVA 2 · TAG** — `MOV 15-10 | CC 18 | BS 15 | PH 17 | WIP 13 | ARM 10 | BTS 9 | W 3 | S 7`. ECM: Guided (-6), Remote Presence, Tactical Awareness, Terrain (Mountain), Immunity (Critical), BS Attack (SR-1).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 82 | 1.5 | MULTI HMG, Heavy Flamethrower, Panzerfaust, AP CCW (PS 3); Regular + Tactical Awareness | — |
| 2 | 82 | 2 | Same; Lieutenant | — |

Includes Crabbot ancillary remote.

### Fusilier Indigo Richard Quinn

**ID 1490 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 13 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Warhorse, Immunity (ARM).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges, Boarding Pistol (+1B), CCW; Forward Observer | Wildcard max 1; counts as Fusilier |
| 3 | 26 | 0 | MULTI Rifle, Flash Pulse, D-Charges, Disco Baller, Boarding Pistol (+1B), CCW; Forward Observer | same |

### Tech-Bees

**ID 935 · AVA 1 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Specialist Operative, TAGCom, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 9 | 0 | Adhesive Launcher Rifle, Flash Pulse, Pistol, PARA CCW (-3); Deployable Repeater | — |

### Beasthunters Free Guild

**ID 1570 · AVA 1 · SK** — `MOV 10-10 | CC 21 | BS 11 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Mimetism (-3), Stealth, Super-Jump, Religious Troop, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | **BEASTHUNTER FTO**; Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW | —; no SWF chart row |
| 2 | 15 | 0 | Heavy Flamethrower, Tactical Bow, AP Mine; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 3 | 15 | 0 | Heavy Flamethrower, Panzerfaust, AP Mine; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 4 | 17 | 0 | Heavy Flamethrower (+1B), Panzerfaust, AP Mine; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |

### Infirmarers of Saint Lazarus

**ID 1487 · AVA 2 · MI** — `MOV 15-5 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L1, Doctor, Religious Troop, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, Boarding Pistol, Shock CCW (PS 7) | Wildcard max 2; counts as WinterFor Alpha and Nisse |
| 2 | 17 | 0 | Boarding Shotgun, Boarding Pistol, Shock CCW (PS 7) | same |

### Knight Hospitaller Kyle Hawkins

**ID 1586 · AVA 1 · HI** — `MOV 15-5 | CC 23 | BS 14 | PH 13 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 2`. Martial Arts L3, Frenzy, Combat Instinct, Specialist Operative, Stealth, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 32 | 0 | MULTI Marksman Rifle, Pulzar, Flash Pulse, MULTI Pistol, DA CCW | Fusiliers max 1/counts as Fusilier; WinterFor Beta max 1/counts as Knight Hospitaller |
| 2 | 26 | 0 | Boarding Shotgun (+1B), Flash Pulse, Boarding Pistol, DA CCW | same |

### Oktavia Grímsdóttir

**ID 1501 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Albedo (-3), BS Attack (+1SD), Courage, Combat Instinct, Dogged.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 30 | 1.5 | Missile Launcher, Contender, Heavy Pistol, CCW | Fusiliers max 1 |
| 2 | 23 | 1.5 | Heavy Rocket Launcher, Contender, Heavy Pistol, CCW; Sixth Sense | Fusiliers max 1 |

**November 2026 correction:** BS Attack (+1SD) replaces +1B; HRL option 23 pts.

### Bøyg Soldiers

**ID 1507 · AVA 2 · HI** — `MOV 10-10 | CC 16 | BS 14 | PH 13 | WIP 12 | ARM 5 | BTS 6 | W 2 | S 5`. Albedo (-6), ECM: Hacker (-3), X-Visor, BS Attack (+1B), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 44 | 1.5 | Missile Launcher, Disco Baller, Heavy Pistol, CCW | WinterFor Beta required-choice max 2 |
| 2 | 44 | 0 | Mk12, Disco Baller, Heavy Pistol, CCW | same |

### Knights Hospitaller

**ID 6 · AVA 3 · HI** — `MOV 10-10 | CC 22 | BS 14 | PH 14 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. Martial Arts L2, Stealth, Religious Troop, Frenzy.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 27 | 0 | **FTO**; MULTI Rifle, TinBot Firewall (-3), Pistol, DA CCW | WinterFor Beta required-choice max 3 |
| 3 | 32 | 1.5 | **FTO**; HMG, Pistol, DA CCW | same |
| 4 | 26 | 0 | **FTO**; Boarding Shotgun, E/Mitter, Pistol, DA CCW | same |
| 7 | 30 | 0 | **FTO**; MULTI Rifle, MediKit; Doctor | same |
| 8 | 27 | 0 | **FTO**; MULTI Rifle, TinBot Firewall (-3); Lieutenant | same |
| 9 | 32 | 0 | Boarding Shotgun, Contender, D-Charges; Forward Deployment (+20) | —; non-FTO |
| 10 | 32 | 1 | **FTO**; HMG; Lieutenant | WinterFor Beta required-choice max 3 |

### Locust

**ID 769 · AVA 2 · SK** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Hidden Deployment, Mimetism (-6), Forward Deployment (+20), Stealth, Surprise Attack (-3), Bangbomb (+4), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 24 | 0 | Boarding Shotgun, Grenades, Drop Bears, Boarding Pistol, CCW; Specialist Operative | — |
| 4 | 27 | 0 | MULTI Marksman Rifle, Boarding Pistol, CCW | — |
| 5 | 21 | 0 | SMG, D-Charges, WildParrot, Boarding Pistol, CCW | — |
| 6 | 29 | 0.5 | Breaker Combi Rifle, Pitcher, D-Charges; Hacking Device with Firewall (-3) | — |
| 7 | 27 | 0 | Breaker Combi Rifle, Pitcher, D-Charges; Killer Hacking Device with Firewall (-3) | — |
| 8 | 31 | 0.5 | Breaker Combi Rifle, Flash Pulse, D-Charges; Hacking Device with Firewall (-3), Camouflage (1 Use) | — |

### Sierra Dronbots

**ID 17 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Valkyrie

**ID 1343 · AVA 1 · MI** — `MOV 10-10 | CC 22 | BS 12 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Berserk (+3), Courage, Dodge (+5 cm / +2 inches), Frenzy, Immunity (Enhanced), Martial Arts L3, Natural Born Warrior, No Wound Incapacitation (NWI).

**Profile correction (2026-11-24):** user-provided Infinity Army screenshot confirms the full shared skills and EXP CCW (PS=5), also present in the pinned Army JSON (unit 1343, profile group 1, profile 1, options 1/2). Costs, statline, AVA and Fireteam access are unchanged.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | Heavy Shotgun, Heavy Pistol, Grenades, EXP CCW (PS=5) | Wildcard max 1; counts as WinterFor Alpha |
| 2 | 33 | 0 | MULTI Rifle, Heavy Pistol, Grenades, EXP CCW (PS=5) | same |

### Kunai Solutions Ninjas

**ID 1502 · AVA 1 · SK** — `MOV 10-10 | CC 21 | BS 12 | PH 12 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Camouflage, Hidden Deployment, Mimetism (-6), Martial Arts L3, Stealth, Climbing Plus, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 1.5 | MULTI Sniper Rifle, Pistol, Shock CCW | — |
| 2 | 26 | 0 | Shock Marksman Rifle; BS Attack (AP) | — |
| 3 | 25 | 0.5 | Thunderbolt, PARA Mine; BS Attack (T2) | — |

### Nisses

**ID 3 · AVA 5 · MI** — `MOV 15-5 | CC 14 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`. MSV2, Mimetism (-3), Terrain (Total), Climb 7.5.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 31 | 1.5 | HMG, Boarding Pistol, CCW | Nisses min 1/max 5; WinterFor Beta max 1 |
| 3 | 29 | 1.5 | MULTI Sniper Rifle, Boarding Pistol, CCW | same |
| 5 | 30 | 0.5 | Combi Rifle, Light Shotgun, Boarding Pistol, CCW; Hacking Device | same |
| 6 | 28 | 0 | Combi Rifle, Light Shotgun, Boarding Pistol, CCW; MediKit, Paramedic | same |

### Knight of Justice

**ID 1489 · AVA 2 · HI** — `MOV 15-5 | CC 23 | BS 14 | PH 14 | WIP 13 | ARM 5 | BTS 9 | W 2 | S 2`. Martial Arts L2, Stealth, Religious Troop, Number 2, Terrain (Mountain).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 46 | 1.5 | Missile Launcher (+1SD), Heavy Pistol, DA CCW | Wildcard max 1 |
| 2 | 42 | 1.5 | Spitfire, Heavy Pistol, DA CCW | same |
| 3 | 45 | 0.5 | MULTI Marksman Rifle, Pitcher, D-Charges; Hacking Device | same |
| 4 | 41 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges; Forward Observer | same |
| 5 | 42 | 1.5 | Spitfire; Lieutenant | same |
| 6 | 45 | 1.5 | Spitfire, D-Charges; Forward Deployment (+10) | same |
| 9 | 41 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges; Lieutenant, Forward Observer | same |

### Captain Uma Sørensen

**ID 1491 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Mimetism (-3), Stealth, Specialist Operative, Climbing Plus, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | SMG (+1B), E/M Mine, Silenced Pistol (+1B), CCW; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | —; non-FTO |
| 2 | 25 | 0 | **FTO**; Breaker Combi Rifle, Silenced Pistol (+1B), CCW; X-Visor | Wildcard max 1; counts as Fusilier and Nisse |
| 3 | 23 | 0 | **FTO**; SMG (+1B), E/M Mine, Silenced Pistol (+1B), CCW; X-Visor | same |
| 4 | 25 | 0 | **FTO**; Breaker Combi Rifle, Silenced Pistol (+1B), CCW; X-Visor, Lieutenant | same |

### Pathfinder Dronbots

**ID 16 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Sensor, Forward Observer, Triangulated Fire, Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | — |
| 2 | 17 | 0 | Same; Tactical Awareness | — |

### Liang Kai

**ID 1500 · AVA 1 · WB** — `MOV 10-10 | CC 23 | BS 11 | PH 13 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Regular + Impetuous, Berserk, Dodge (+1 inch), Dodge (+3), Forward Deployment (+10 cm / +4 inches), FT Master (Shaolin), Limited Cover, Martial Arts L4, Mimetism (-3), No Wound Incapacitation (NWI), Religious Troop, Stealth, Super-Jump.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Chain Rifle, Light Shotgun, Flash Pulse, Pistol, EXP CCW (PS=4) | — |

Profile skill modifiers and weapon PS confirmed against the user-provided Infinity Army screenshot (24 November 2026) and the pinned Army profile-group/loadout data. FT Master (Shaolin) is a printed skill, not permission to form a Fireteam in WinterFor; Liang Kai has no row in the canonical SWF chart.

### Blade-Ops

**ID 1751 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 13 | PH 10 | WIP 12 | ARM 2 | BTS 3 | W 1 | S 2`. Tactical Awareness, Mimetism (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | **BLADE FTO**; Boarding Shotgun, D-Charges, Silenced Pistol, CCW | Fusiliers max 1; counts as Fusilier |
| 2 | 23 | 0 | **BLADE FTO**; AP SMG, D-Charges, Silenced Pistol, CCW; Engineer, GizmoKit | same |
| 3 | 30 | 0 | AP SMG, E/Mitter, D-Charges; Engineer, Forward Deployment (+20), Decoy (2), Surprise Attack (-3) | —; non-FTO |
| 4 | 30 | 0 | AP SMG, E/Mitter, D-Charges; Engineer, Parachutist, Decoy (2), Surprise Attack (-3) | —; non-FTO |

**November 2026 correction:** Only the FD (+20) Engineer and Parachutist Engineer gain Surprise Attack (-3); FTO profiles unchanged.

### Shona Carano

**ID 1505 · AVA 1 · MI** — `MOV 15-5 | CC 23 | BS 11 | PH 14 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L4, NWI, Super-Jump, Stealth, Frenzy.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | SMG, Nanopulser (+1B), Flash Pulse, Pistol, AP+EXP CCW | Wildcard max 1 |

### Warcors

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular, Journalist.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense | — |

### ORC Troops WinterFor

**ID 5 · AVA 5 · HI** — `MOV 15-5 | CC 15 | BS 14 | PH 14 | WIP 12 | ARM 4 | BTS 3 | W 2 | S 2`. Terrain (Mountain), Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 19 | 30 | 0 | MULTI Rifle, Pistol, CCW | Fusiliers max 2; WinterFor Alpha required-choice max 5 |
| 20 | 31 | 0 | MULTI Rifle, TinBot Firewall (-3), Pistol, CCW | same |
| 22 | 28 | 0 | Boarding Shotgun (+1B), TinBot Firewall (-3), Pistol, CCW | same |
| 24 | 36 | 1.5 | HMG, Pistol, CCW | same |
| 25 | 37 | 1.5 | Feuerbach, Pistol, CCW | same |
| 26 | 31 | 0 | MULTI Rifle, TinBot Firewall (-3); Lieutenant | same |
| 27 | 36 | 1 | HMG; Lieutenant | same |

### Fugazi Dronbots

**ID 19 · AVA 3 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### Palbots

**ID 37 · AVA 2 · REM peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3); no Order | — |

### Trauma-Docs

**ID 14 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Doctor, MediKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CCW | — |

### Nøkken

**ID 1484 · AVA 4 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Bangbomb (+4), Forward Deployment (+20), Mimetism (-6), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 1.5 | Spitfire, Pistol, CCW | — |
| 2 | 27 | 0.5 | Combi Rifle, Light Shotgun; Hacking Device | — |
| 3 | 25 | 0 | Combi Rifle, Light Shotgun; Killer Hacking Device | — |
| 4 | 24 | 0.5 | Combi Rifle, Light Shotgun, Shock Mine; Minelayer | — |
| 5 | 22 | 0 | Boarding Shotgun (+1B), Panzerfaust, Flash Pulse; Forward Observer | — |
| 6 | 24 | 0 | Boarding Shotgun (+1B), Panzerfaust; MSV1 | — |

### Mulebots

**ID 38 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Repeater, Deactivator, PARA CCW (-3) | — |
| 2 | 14 | 0.5 | EVO Hacking Device, PARA CCW (-3) | — |
| 3 | 17 | 0 | Combi Rifle, Repeater, PARA CCW (-3); Total Reaction | — |

### Bulleteer Armbots

**ID 35 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Mimetism (-6).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun (+1B), PARA CCW (-3) | Bulleteers Duo min 1/max 2 |
| 2 | 22 | 1 | Spitfire, PARA CCW (-3) | same |

### Vargar Maximum Security Team

**ID 1486 · AVA 5 · MI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Albedo (-6), Immunity (Shock), Super-Jump, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 26 | 1.5 | Spitfire, Pistol, CCW | WinterFor Alpha required-choice max 3 |
| 3 | 27 | 0 | Combi Rifle, Heavy Flamethrower, WildParrot; Triangulated Fire, Sensor | same |
| 4 | 26 | 0 | K1 Marksman Rifle, E/M Mine; Minelayer | same |
| 5 | 24 | 0 | Combi Rifle, Heavy Flamethrower, Flash Pulse, Disco Baller; Deactivator, Forward Observer | same |
| 6 | 22 | 1.5 | Heavy Rocket Launcher, Light Shotgun, Flash Pulse; Forward Observer | same |

### Pilot-X Team

**ID 1903 · AVA 1 Pilot-X + 0–2 RacerBots Mk-III**. A Pilot-X Team contains one Pilot-X and zero to two RacerBots Mk-III; RacerBots cannot be taken without Pilot-X, and all members must belong to the same Combat Group.

**Pilot-X** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Hacking Device (Upgrade: Zero Pain), Immunity (Shock), RemDriver (BS=13, PH=13, BTS=6).

**RacerBot Mk-III** — `MOV 20-10 | CC 13 | BS 11 | PH 12 | WIP 11 | ARM 0 | BTS 3 | STR 1 | S 2 | AVA 2`. 360º Visor, Bangbomb (+4), ECM: Hacker (-3), Courage, Dodge (+5 cm / +2 inches), No Cover, Remote Presence.

**Profile correction (2026-11-24):** user-provided Infinity Army screenshot of the PanO 21/1 profile supersedes the older pinned transcription for this unit; the RemDriver attributes are fixed values, not additive bonuses, and CC is unchanged. Other roster data retains its original source revision.

| Element | Pts | SWC | Loadout / differences | FT |
|---|---:|---:|---|---|
| Pilot-X | 21 | 1 | E/Mitter, Flash Pulse, MULTI Pistol, PARA CCW (-3); Hacker | — |
| RacerBot Mk-III | 8 each | 0 | Deployable Repeater, Light Riotstopper, Mine Dispenser (PARA), Stun Pistol, PARA CCW (-6); 360º Visor, Bangbomb (+4), ECM: Hacker (-3), Courage, Dodge (+5 cm / +2 inches), No Cover, Remote Presence | — |

### Clipper Dronbot

**ID 18 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) | — |
| 5 | 19 | 1.5 | **CLIPPER DRONBOT FTO**; Missile Launcher (+1B), PARA CCW (-3) | —; no SWF chart row |

### Karhu Special Group

**ID 1485 · AVA 5 · MI** — `MOV 15-5 | CC 14 | BS 13 | PH 11 | WIP 12 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Courage, Mimetism (-3), Climbing Plus, Terrain (Total), NCO.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | MULTI Rifle, Blitzen, AP Mine, Pistol, CCW | Fusiliers max 1; Alpha max 1; Beta required-choice max 3; Bulleteers max 1 |
| 2 | 22 | 0 | MULTI Rifle, E/Marat, AP Mine, Pistol, CCW | same |
| 3 | 34 | 1.5 | Feuerbach (+1B), AP Mine, Pistol, CCW | same |
| 4 | 25 | 0 | MULTI Rifle, Blitzen, D-Charges; Engineer, Deactivator, GizmoKit | same |
| 5 | 24 | 0 | MULTI Rifle, Blitzen, AP Mine; MediKit, Paramedic | same |

### Gunnar Lundmark

**ID 1508 · AVA 1 · MI** — `MOV 10-10 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Martial Arts L2, Berserk, Frenzy, Immunity (Shock), Mimetism (-3), Specialist Operative, Tactical Awareness, Stealth, Climbing Plus, Terrain (Mountain).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 30 | 0 | **GUNNAR FTO**; MULTI Rifle, Chain-colt, Pistol, Trench-Hammer, AP CCW | Wildcard max 1; counts as Fusilier and Karhu |
| 2 | 28 | 0 | Boarding Shotgun (+1SD), Chain-colt, Pistol, Trench-Hammer (PS=5), AP CCW (PS=5); Forward Deployment (+20), Decoy (2), Surprise Attack (-3) | —; non-FTO |

**November 2026 correction:** Non-FTO FD (+20)/Decoy (2) option gains Surprise Attack (-3), Boarding Shotgun (+1SD) replaces +1B, 28 pts. Both options have Trench-Hammer (PS=5) and AP CC Weapon (PS=5).

### Fusiliers

**ID 1 · AVA T · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CCW | Fusiliers min 1/max 5 |
| 2 | 18 | 1 | HMG, Pistol, CCW | same |
| 4 | 15 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 5 | 16 | 1 | MULTI Sniper Rifle, Pistol, CCW | same |
| 6 | 15 | 0.5 | Combi Rifle; Hacking Device | same |
| 8 | 12 | 0 | Combi Rifle, Flash Pulse; Deployable Repeater, Forward Observer | same |
| 9 | 12 | 0 | Combi Rifle; MediKit, Paramedic | same |
| 10 | 10 | 0 | Combi Rifle; Lieutenant | same |
| 12 | 12 | 0 | Combi Rifle; Commlink (+1), Specialist Operative | same |

### Hannibal

**ID 1345 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, NWI, Counterintelligence, Sensor, Tactical Awareness, BS Attack (+1SD).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 5 | 24 | 0 | Vulkan Shotgun, Nanopulser (+1B), Flash Pulse, Breaker Pistol, CCW | Wildcard max 1; counts as WinterFor Alpha |
| 6 | 30 | 0 | MULTI Marksman Rifle, Nanopulser (+1B), Breaker Pistol, CCW | same |
| 7 | 27 | 0 | Vulkan Shotgun profile; Strategic Deployment | same |
| 8 | 33 | 0 | MULTI Marksman Rifle profile; Strategic Deployment | same |

### Machinist WinterFor

**ID 15 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Deactivator, GizmoKit, Mimetism (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 17 | 0 | Combi Rifle, D-Charges, Pistol, CCW | Wildcard max 1; counts as Nisse |
| 13 | 20 | 0 | Same plus Armed Turret (Combi Rifle) | same |

### Flight Officer Agnes Ferreira

**ID 1504 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Courage, Specialist Operative, Sixth Sense, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | SMG, Nanopulser, Pistol, CCW | Wildcard max 1 |
| 2 | 16 | 0 | Same; RemDriver (+1 BS, +5 CC) | same |
| 3 | 18 | 0 | SMG, Nanopulser (+1B), Pistol, CCW; Chain of Command | same |

## Canonical Fireteam chart

**11 December 2026 chart reconciliation:** [November 25 Army snapshot, revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/svalarheima-s-winter-force/7.26329.478.json) compared directly with the September 3 pinned revision 7.26246.158. The complete `fireteamChart` objects are identical, including formation limits, native minima, required-choice sets, Counts-as comments and Wildcard restrictions. No chart rows or Fireteam access index entries need changing. See the [curated Fireteam catalog](../../notes/factions/WinterFor/svalarheima-fireteams.md#curated-fireteams--11-december-2026) for exact November-costed compositions covering all 21 standard Fireteam-eligible units. Optional Spec-Ops is excluded.

Global chart limits: **Core 1 · Haris 2 · Duo unlimited** (`DUO: 256` in the raw Army data).

### FT-SWF-01 — Fusiliers Fireteam

**Types:** Core, Haris

| Member | Unit ID | Min | Max | Required | Counts as | FTO restriction |
|---|---:|---:|---:|---|---|---|
| Fusilier | 1 | 1 | 5 | No | — | — |
| ORC WinterFor | 5 | 0 | 2 | No | — | — |
| Hawkins | 1586 | 0 | 1 | No | Fusilier | — |
| Blade FTO | 1751 | 0 | 1 | No | Fusilier | options 1/2 only |
| Karhu | 1485 | 0 | 1 | No | — | — |
| Oktavia | 1501 | 0 | 1 | No | — | — |
| Indigo | 1912 | 0 | 1 | No | Spec-Ops | Optional Spec-Ops mode |

At least one Fusilier is required by the explicit source `min: 1`.

### FT-SWF-02 — Nisses Fireteams

**Types:** Core, Haris, Duo

| Member | Unit ID | Min | Max | Required | Counts as | FTO restriction |
|---|---:|---:|---:|---|---|---|
| Nisse | 3 | 1 | 5 | No | — | — |

A native Nisses Fireteam therefore requires at least one Nisse.

### FT-SWF-03 — WinterFor Alpha Fireteams

**Types:** Core, Haris, Duo

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction |
|---|---:|---:|---:|---|---|---|
| ORC WinterFor | 5 | 0 | 5 | Yes | WinterFor Alpha | — |
| Varg | 1486 | 0 | 3 | Yes | WinterFor Alpha | — |
| Karhu | 1485 | 0 | 1 | No | — | — |

ORC WinterFor and Varg are both marked `required: true` in the structured chart; they form the source required-choice set rather than this reference asserting that both unit types must be present simultaneously.

### FT-SWF-04 — WinterFor Beta Fireteams

**Types:** Haris, Duo

| Member | Unit ID | Min | Max | Required choice | Counts as | FTO restriction |
|---|---:|---:|---:|---|---|---|
| Karhu | 1485 | 0 | 3 | Yes | — | — |
| Knight Hospitaller FTO | 6 | 0 | 3 | Yes | — | FTO options 2/3/4/7/8/10 only |
| Bøyg | 1507 | 0 | 2 | Yes | — | — |
| Nisse | 3 | 0 | 1 | No | — | — |
| Hawkins | 1586 | 0 | 1 | No | Knight Hospitaller | — |

Karhu, Knight Hospitaller FTO, and Bøyg are the structured source required-choice set.

### FT-SWF-05 — Bulleteers Fireteams

**Type:** Duo

| Member | Unit ID | Min | Max | Required | Counts as | FTO restriction |
|---|---:|---:|---:|---|---|---|
| Bulleteer | 35 | 1 | 2 | No | — | — |
| Karhu | 1485 | 0 | 1 | No | — | — |

The explicit `min: 1` on Bulleteer means a native Bulleteers Duo contains at least one Bulleteer.

### Wildcards

All rows below are in the chart's **Wildcards** row. Parenthetical values are Counts-as labels, not join-scope restrictions.

| Wildcard | Unit ID | Max | Counts as | FTO/profile restriction |
|---|---:|---:|---|---|
| Infirmarer | 1487 | 2 | WinterFor Alpha, Nisse | all |
| Knight of Justice | 1489 | 1 | — | all |
| Machinist WinterFor | 15 | 1 | Nisse | all |
| Quinn | 1490 | 1 | Fusilier | all SWF Quinn loadouts |
| Uma Sørensen | 1491 | 1 | Fusilier, Nisse | FTO options 2/3/4 only |
| Shona Carano | 1505 | 1 | — | all |
| Gunnar FTO | 1508 | 1 | Fusilier, Karhu | option 1 only |
| Agnes | 1504 | 1 | — | all |
| Hannibal | 1345 | 1 | WinterFor Alpha | all |
| Valkyrie | 1343 | 1 | WinterFor Alpha | all |

Wildcard status does not remove the native minimum/required-choice conditions of the Fireteam being joined. Counts-as labels remain relevant to composition.

## Recommended Fireteam compositions — N5.3 audited

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Non-canonical tactical overlay** (2026-11-19) based on the pinned N5.3 profiles and chart above. Rows are **alternative team builds**, not one 300pt list. Members and totals are pts/SWC. FT level depends on same-Unit or explicit chart *Counts-as* membership, **not just headcount** ([N5.3 bonuses](https://infinitythewiki.com/Fireteam_Bonuses)): FT2 +1 SD on BS Attack, FT3 +3 Discover/+1 Dodge, FT4 +1 BS, FT5 Sixth Sense.

**Legality checklist:** **1 Core, 2 Harises, unlimited Duos**. Fusiliers Core/Haris needs a native Fusilier; Nisses needs a native Nisse; Alpha needs a Varg or WinterFor ORC; Beta needs a Karhu, Hospitaller **FTO options 2/3/4/7/8/10**, or Bøyg; Bulleteer Duo needs a native Bulleteer. Gunnar only **FTO option 1** may link; Uma only **FTO options 2/3/4**; Blade only FTO 1/2. Machinist counts as Nisse; Gunnar counts as Karhu/Fusilier; Varg and ORC share WinterFor Alpha equivalence. A Wildcard never removes the native minimum or required-choice. Distinct report rows often come from **different lists/rounds** and cannot be conflated.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best Nisse ARO/recovery Duo** | Nisse MULTI Sniper (opt 3: 29/1.5)<br>Machinist Engineer (opt 2: 17/0) | Nisses Duo · 2 | **FT2** | **46/1.5** | Nisse MSV2 sniper + Machinist (counts as Nisse) gives FT2 with a real Engineer. | [Report #012](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): reported Nisse sniper+Engineer Duo, current options reconstructed. |
| **Best Nisse active attack Duo** | Nisse HMG (opt 2: 31/1.5)<br>Uma FTO Breaker Combi (opt 2: 25/0) | Nisses Duo · 2 | **FT2** | **56/1.5** | Nisse HMG + Uma FTO (counts as Nisse) gains FT2; Uma's Camo/FD non-FTO option is invalid here. | [Report #012](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): attack Duo reported, FTO option rebuilt. |
| **Best compact FT3 Nisse Haris** | Nisse HMG (opt 2: 31/1.5)<br>Nisse Paramedic (opt 6: 28/0)<br>Uma FTO SMG (opt 3: 23/0) | Nisses Haris · 3 | **FT3** | **82/1.5** | Two Nisses plus Nisse-counting Uma FTO achieve FT3, mixing MSV2 gun, Paramedic and specialist. | Constructed [current SWF chart](#canonical-fireteam-chart) recommendation. |
| **Best vis-control/CC Haris** | Varg FO HRL (opt 6: 22/1.5)<br>Varg FO Disco (opt 5: 24/0)<br>Shona CC (opt 1: 22/0) | WinterFor Alpha Haris · 3 | **FT2** | **68/1.5** | Varg FO/Disco + Varg FO HRL + Shona; two native Vargs yield FT2. | [Report #182](../../notes/battle-reports/181-190-n5-battle-report-tactical-analysis.md): explicitly played this unit trio; exact current options selected. |
| **Best Beta anti-tech Haris** | Gunnar FTO (opt 1: 30/0)<br>Karhu Paramedic (opt 5: 24/0)<br>Bøyg Missile Launcher / Disco (opt 1: 44/1.5) | WinterFor Beta Haris · 3 | **FT2** | **98/1.5** | Gunnar counts as Karhu, making FT2 with the Karhu specialist; Bøyg **Missile Launcher**, not the historically mentioned HRL. | [Report #012](../../notes/battle-reports/011-020-n5-battle-report-tactical-analysis.md): unit types reported; corrected to current legal Bøyg ML instead of obsolete/incorrect HRL. |
| **Best Beta FT3 gun/engineer Haris** | Karhu Feuerbach(+1B) (opt 3: 34/1.5)<br>Karhu Engineer (opt 4: 25/0)<br>Gunnar FTO (opt 1: 30/0) | WinterFor Beta Haris · 3 | **FT3** | **89/1.5** | Two Karhu plus Gunnar (counts as Karhu) reach FT3 with Feuerbach(+1B), Engineer and tactical order. | Constructed current-chart recommendation. |
| **Best independent attack/defense Duo** | Bulleteer Spitfire (opt 2: 22/1)<br>Justice Hacker/Pitcher (opt 3: 45/0.5) | Bulleteers Duo · 2 | **FT1** | **67/1.5** | Bulleteer Spitfire + Knight of Justice Hacker Wildcard yields FT1; the KoJ and Bulleteer do not share a unit. | [Report #182](../../notes/battle-reports/181-190-n5-battle-report-tactical-analysis.md): explicitly described linked unit pair; modern loadouts. |

**Media/evidence boundary:** [Current SWF tactical guide](../../notes/factions/svalarheima.md) also summarizes sectorial shooting/vehicle analysis from [Shepherd](https://www.youtube.com/watch?v=N6TYjMgU4ZM). The played reports referenced above support **team shapes**; their historical loadout descriptions are not proof of identical N5.3 options. In particular, the recorded “Bøyg HRL” is **not** a listed Bøyg loadout in the pinned roster: the modeled team uses current **Bøyg Missile Launcher**.


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best economical FT5 Core** | Fusilier HMG (opt 2: 18/1)<br>Fusilier FO/Repeater (opt 8: 12/0)<br>Fusilier Paramedic (opt 9: 12/0)<br>Fusilier LT (opt 10: 10/0)<br>Gunnar FTO (opt 1: 30/0) | Fusiliers Core · 5 | **FT5** | **82/1** | Four native Fusiliers + Fusilier-counting Gunnar FTO gives FT5, HMG, missions and a mobile combat specialist. | Constructed current-chart recommendation. |
| **Best compact FT4 scoring Core** | Fusilier FO/Repeater (opt 8: 12/0)<br>Fusilier Paramedic (opt 9: 12/0)<br>Fusilier basic (opt 1: 10/0)<br>Gunnar FTO (opt 1: 30/0) | Fusiliers Core · 4 | **FT4** | **64/0** | Three cheap Fusiliers with Gunnar FTO reach FT4 without an expensive five-body gunline. | Constructed current-chart recommendation. |
| **Best elite FT5 Alpha Core** | Varg FO Disco (opt 5: 24/0)<br>Varg FO HRL (opt 6: 22/1.5)<br>Varg Sensor/WildParrot (opt 3: 27/0)<br>ORC HMG (opt 24: 36/1.5)<br>ORC Firewall TinBot (opt 20: 31/0) | WinterFor Alpha Core · 5 | **FT5** | **140/3** | Three Vargs and two ORCs all count as WinterFor Alpha in this family: FT5. Powerful but extremely expensive. | Constructed current-chart recommendation; costs crowd independent scoring. |

## Unit → Fireteam access index

| Unit | Fireteam access |
|---|---|
| Peacemaker | — |
| Jotum | — |
| Quinn | Wildcard max 1; counts as Fusilier |
| Tech-Bee | — |
| Beasthunter | —; FTO-labelled option has no SWF chart row |
| Infirmarer | Wildcard max 2; counts as WinterFor Alpha and Nisse |
| Hawkins | FT-SWF-01 max 1/counts as Fusilier; FT-SWF-04 max 1/counts as Knight Hospitaller |
| Oktavia | FT-SWF-01 max 1 |
| Bøyg | FT-SWF-04 required-choice max 2 |
| Knight Hospitaller | FT-SWF-04 required-choice max 3, **FTO options only** |
| Locust | — |
| Sierra | — |
| Valkyrie | Wildcard max 1; counts as WinterFor Alpha |
| Kunai Ninja | — |
| Nisse | FT-SWF-02 min 1/max 5; FT-SWF-04 max 1 |
| Knight of Justice | Wildcard max 1 |
| Uma Sørensen | Wildcard max 1, **FTO options 2/3/4 only**; counts as Fusilier and Nisse |
| Pathfinder | — |
| Liang Kai | — |
| Blade-Ops | FT-SWF-01 max 1, **BLADE FTO options 1/2 only**; counts as Fusilier |
| Shona Carano | Wildcard max 1 |
| Warcor | — |
| ORC WinterFor | FT-SWF-01 max 2; FT-SWF-03 required-choice max 5/counts as WinterFor Alpha |
| Fugazi | — |
| Palbot | — |
| Trauma-Doc | — |
| Nøkken | — |
| Mulebot | — |
| Bulleteer | FT-SWF-05 min 1/max 2 |
| Varg | FT-SWF-03 required-choice max 3/counts as WinterFor Alpha |
| Pilot-X Team | — |
| Clipper | —; FTO-labelled option has no SWF chart row |
| Karhu | FT-SWF-01 max 1; FT-SWF-03 max 1; FT-SWF-04 required-choice max 3; FT-SWF-05 max 1 |
| Gunnar | Wildcard max 1, **GUNNAR FTO option 1 only**; counts as Fusilier and Karhu |
| Fusilier | FT-SWF-01 min 1/max 5 |
| Hannibal | Wildcard max 1; counts as WinterFor Alpha |
| Machinist WinterFor | Wildcard max 1; counts as Nisse |
| Agnes | Wildcard max 1 |
| Indigo Spec-Ops | FT-SWF-01 max 1 when Spec-Ops mode is in use |
| Indigo Team-Ops | — in the ordinary SWF chart |

## Tactical tags

Derived analysis aids, not official characteristics.

| Unit | Tags |
|---|---|
| Jotum | TAG, long-range attack, Tactical Awareness, extreme durability, LT option |
| Fusilier | cheerleader, long-range ARO, hacker, specialist, network projection, link anchor |
| ORC WinterFor | durable attack, long-range attack/ARO, lieutenant option, Climbing Plus, Alpha anchor |
| Varg | mid-range attack, long-range ARO, Sensor, specialist, midfield defense, Super-Jump, Alpha anchor |
| Karhu | NCO, MSV1, long-range attack, Engineer, specialist, AP mine, link utility |
| Nisse | MSV2, Mimetism, long-range attack/ARO, hacker, specialist, link anchor |
| Bøyg | durable long-range attack, Missile ARO, anti-hacker ECM, Beta anchor |
| Knight Hospitaller | durable attack, Doctor, lieutenant option, close assault, Beta anchor |
| Hawkins | close assault, specialist, link support |
| Knight of Justice | durable attack, hacker, network projection, specialist, long-range ARO, Wildcard |
| Infirmarer | Doctor, close assault support, Wildcard, link composition support |
| Quinn | specialist, network projection via Disco Baller, MSV1, Wildcard |
| Uma Sørensen | midfield specialist, camo attack, lieutenant option, Wildcard |
| Gunnar | Tactical Awareness, close assault, specialist, Wildcard |
| Shona Carano | close assault, Wildcard |
| Valkyrie | close assault, Wildcard, WinterFor Alpha composition support |
| Hannibal | Tactical Awareness, Sensor, Counterintelligence, Strategic Deployment, Wildcard |
| Agnes | cheap specialist, Chain of Command option, RemDriver, Wildcard |
| Machinist WinterFor | Engineer, tech-counter, turret option, Wildcard |
| Oktavia | long-range ARO, Albedo, Sixth Sense option, Fusilier link support |
| Blade-Ops | Tactical Awareness, Engineer, airborne option, midfield specialist, Fusilier link support |
| Locust | hidden deployment, midfield specialist, hacker/KHD, Pitcher, deployables |
| Nøkken | midfield defense, hacker/KHD, specialist, Minelayer, MSV1 option |
| Beasthunter | cheap irregular defense, camo midfield defense, AP mines |
| Liang Kai | warband, close assault, Super-Jump, forward deployment |
| Kunai Ninja | hidden deployment, long-range ARO/attack, anti-armor ammunition |
| Peacemaker | midfield defense, forward REM attack, network projection |
| Bulleteer | REM attack, Mimetism (-6), mid-range attack, network projection, native Duo |
| Pathfinder | specialist, Sensor, network projection, Tactical Awareness option |
| Pilot-X Team | hacker, RemDriver, network projection, mine dispenser, fast REM support |
| Fugazi | cheerleader, network projection, flash ARO |
| Mulebot | Baggage, EVO, REM support, cheerleader |
| Sierra | long-range ARO, Total Reaction |
| Clipper | guided missile, long-range ARO |
| Tech-Bee | TAG support, tech-counter, network projection |
| Trauma-Doc | Doctor, recovery support |
| Palbot | Doctor/Engineer projection support |
| Warcor | cheap irregular ARO |

## Validation and maintenance

- Standard roster represented: **38 units**.
- Optional-mode hooks: Indigo Spec-Ops and Indigo Team-Ops.
- Canonical Fireteam rows represented: **Fusiliers, Nisses, WinterFor Alpha, WinterFor Beta, Bulleteers, Wildcards**.
- Limits preserved: `CORE 1`, `HARIS 2`, raw `DUO 256` = InfinityDB `unlimited`.
- Parenthetical source comments are stored as Counts-as/equivalence labels.
- Required-choice sets are preserved directly from the structured source rather than rewritten into a stronger inferred rule.
- FTO restrictions are applied only where the Fireteam row/name explicitly contains an FTO marker.
- No Fireteam access is inferred solely from a loadout having `FTO` in its name.
- Beasthunter FTO and Clipper FTO are deliberately shown with no Fireteam access because neither has an SWF Fireteam-chart row.
- Pathfinder is deliberately shown with no Fireteam access in SWF even though it is a Wildcard in NCA; the SWF chart contains no Pathfinder row.
- Main and Reinforcement Fireteams are not merged.
- Pilot-X/RacerBot dependency is preserved: no RacerBot Mk-III without Pilot-X, and all team members must remain in the same Combat Group.

## Provenance

- Corvus Belli Army-derived source revision: `7.26246.158`.
- Army snapshot commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army data changed on / snapshot date: `2026-09-03`.
- InfinityDB semantic cross-check: `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Fireteam source: November 25 Army `fireteamChart` ([revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/svalarheima-s-winter-force/7.26329.478.json)), identical to September snapshot; reconciled 2026-12-11, normalized using the same semantics documented in InfinityDB.
- Verified: `2026-10-15`.

**Tactical and purchasing analysis:** [Svalarheima's Winter Force faction notes](../../notes/factions/svalarheima.md). The factual roster and Fireteam data above remain authoritative.
