---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 104
sectorial_slug: neoterran-capitaline-army
sectorial_name: Neoterran Capitaline Army
parent_faction: PanOceania
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Neoterran Capitaline Army roster, standard loadouts, canonical Fireteam chart, and reverse Fireteam index. Indigo Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Neoterran Capitaline Army

## November 2026 Army profile update

**Precedence:** These corrections supersede conflicting archived profile rows. The original source pin is retained for unchanged fields; Fireteam charts and roster indexes have not been fully reconciled, so this reference is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25, 2026; Army backup `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.478`.

- Redeye: loses Super-Jump (7.5); Spitfire/GL 42 pts without Chain Rifle; Blitzen option removed, new Spitfire/Chain-colt 40/1.5 (option 3).
- Swiss Guard: option 5 removed; option 6 KHD remains 47/0. ML (+1SD) 60/2; new option 7 ML (+1B) 61/1.5.

- Aïda Swanson: CC 21, Minelayer (2), Viral CC Weapon (PS=6) on both options; SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).


## Overview and provenance

Repository-native reference for **Neoterran Capitaline Army (NCA)** roster, profiles, points/SWC, AVA, and Fireteam access.

For **video/transcript-backed tactical guidance** (listbuilding, LT/CoC packages, threat redundancy, efficient Auxilia objective play, Fireteam and TAG architecture), see [`notes/factions/NCA/README.md`](../../notes/factions/NCA/README.md). The tactical note includes an October 2026 vidIQ transcript review of Robert Shepherd and Gravitypool, with rules/profile corrections. **This reference file remains the authoritative source for current roster facts; video opinions do not change Fireteam legality or profile data.**

Sources used:

- Army-derived NCA source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **36-unit standard NCA roster** and the complete NCA `fireteamChart` in the pinned Army source.
- Soldier of Fortune entries whose source faction list is empty are excluded from the base roster.
- `Indigo Spec-Ops` and `Indigo Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself. Clipper Dronbot and Aïda Swanson both have FTO-labelled options but no NCA Fireteam-chart row.
- Parenthetical Army-chart comments such as `(Fusilier)`, `(Bolts)`, `(CSU)`, and `(Orc Troops)` are Counts-as / equivalence labels, not join-scope restrictions.
- Aquila, Blade-Ops, and Uma Sørensen are profile-restricted Wildcards because their Wildcard rows explicitly carry an FTO marker. Agent Maximus is not FTO-restricted by the Wildcard chart row.
- Only one Maximus may be selected between **Optimate Agent Maximus** and **Maximus, Optimate and HexaDome Legend**.
- Linked Reinforcement section: **Code: Capital** (`army_id: 199`). No Reinforcement Fireteam rows are merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Neoterran Capitaline Army |
| Parent faction | PanOceania |
| Army ID | 104 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 36 |
| Optional-mode units | Indigo Spec-Ops; Indigo Team-Ops |
| Reinforcement roster | Code: Capital (`199`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Clipper Dronbot | 18 | 2 | REM | Regular | —; FTO-labelled option has no NCA chart row |
| Palbots | 37 | 2 | REM | Peripheral | — |
| Richard Quinn | 1490 | 1 | LI | Regular | Wildcard; counts as Fusilier / Bolt |
| Fusiliers | 1 | 5 | LI | Regular | Fusiliers |
| Captain Uma Sørensen | 1491 | 1 | MI | Regular | Wildcard, FTO profiles only; counts as Fusilier / Bolt |
| Neoterra Bolts | 4 | T | MI | Regular | Neoterra required-choice |
| Squalos Mk-II | 1651 | 2 | TAG | Regular | Ultima Ratio required-choice |
| PanOceanian Black Friar | 771 | 1 | MI | Regular | Wildcard |
| Blade-Ops | 1751 | 3 | LI | Regular | Wildcard, FTO profiles only; counts as Fusilier / Bolt |
| Bulleteer Armbots | 35 | 2 | REM | Regular | Wildcard |
| Sierra Dronbots | 17 | 2 | REM | Regular | — |
| Peacemaker Armbots | 36 | 2 | REM | Regular | — |
| Aquila Guard | 8 | 3 | HI | Regular | Wildcard, FTO profiles only |
| Redeye Close Air Support Squad | 1816 | 2 | VH | Regular | — |
| Machinist NCA | 15 | 1 | LI | Regular | Neoterra; counts as Bolt |
| ORC Troops | 5 | 5 | HI | Regular | Fusiliers; Neoterra; Ultima Ratio |
| Blockers | 1750 | 2 | LI | Regular | Fusiliers; Neoterra; CSU |
| Fugazi Dronbots | 19 | 3 | REM | Regular | — |
| Trauma-Docs | 14 | 1 | LI | Regular | — |
| Auxilia | 22 | T | LI | Regular | — |
| Clausewitz Uhlans | 32 | 2 | TAG | Regular | — |
| Aïda Swanson | 1160 | 1 | LI | Regular | —; FTO-labelled option has no NCA chart row |
| Warcors | 50 | 1 | LI | Irregular | — |
| Optimate Agent Maximus | 1862 | 1 | MI | Regular | Wildcard; counts as ORC |
| Garuda Tacbots | 110 | 1 | REM | Regular | — |
| Pathfinder Dronbots | 16 | 2 | REM | Regular | Wildcard |
| Mulebots | 38 | 2 | REM | Regular | — |
| Swiss Guard | 9 | 2 | HI | Regular | — |
| Hexas | 23 | 3 | LI | Regular | — |
| Hannibal, Neoterran Mercenary Team Leader | 1875 | 1 | MI | Regular | Wildcard; counts as ORC / Bolt |
| Tech-Bees | 935 | 1 | LI | Regular | — |
| Shona Carano | 1505 | 1 | MI | Regular | Wildcard |
| Deva Functionaries | 109 | 2 | MI | Regular | CSU |
| Maximus, Optimate and HexaDome Legend | 1720 | 1 | TAG | Regular | Ultima Ratio required-choice |
| Locust | 769 | 3 | SK | Regular | — |
| CSU | 122 | 2 | LI | Regular | Fusiliers; CSU |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Indigo Spec-Ops | 1912 | Spec-Ops | Fusiliers Fireteam row, max 1 when Spec-Ops mode is in use |
| Indigo Team-Ops | 1926 | Team-Ops | No ordinary NCA Fireteam row |

## Unit details

### Clipper Dronbot

**ID 18 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) | — |
| 5 | 19 | 1.5 | **CLIPPER DRONBOT FTO**; Missile Launcher (+1B), PARA CCW (-3) | —; no NCA chart row |

### Palbots

**ID 37 · AVA 2 · REM peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3); no Order | — |

### Fusilier Indigo Richard Quinn

**ID 1490 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 13 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Warhorse, Immunity (ARM).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges, Boarding Pistol (+1B), CCW; Forward Observer | Wildcard max 1; counts as Fusilier and Bolt |
| 2 | 24 | 0 | SMG, E/Mitter, Flash Pulse, D-Charges, Boarding Pistol (+1B), CCW; Chain of Command | same |
| 3 | 26 | 0 | MULTI Rifle, Flash Pulse, D-Charges, Disco Baller, Boarding Pistol (+1B), CCW; Forward Observer | same |

### Fusiliers

**ID 1 · AVA 5 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CCW | Fusiliers min 1/max 5 |
| 2 | 18 | 1 | HMG, Pistol, CCW | same |
| 4 | 15 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 5 | 16 | 1 | MULTI Sniper Rifle, Pistol, CCW | same |
| 6 | 15 | 0.5 | Combi Rifle; Hacking Device, Hacker | same |
| 8 | 12 | 0 | Combi Rifle, Flash Pulse; Deployable Repeater, Forward Observer | same |
| 9 | 12 | 0 | Combi Rifle; MediKit, Paramedic | same |
| 10 | 10 | 0 | Lieutenant; Combi Rifle | same |
| 12 | 12 | 0 | Combi Rifle; Commlink (+1), Specialist Operative | same |

### Captain Uma Sørensen

**ID 1491 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Immunity (Shock), Combat Instinct, Mimetism (-3), Specialist Operative, Stealth, Terrain (Total), Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | SMG (+1B), E/M Mine, Silenced Pistol (+1B), CCW; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 2 | 25 | 0 | **UMA SØRENSEN FTO**; Breaker Combi Rifle, Silenced Pistol (+1B), CCW; X Visor | Wildcard max 1; counts as Fusilier and Bolt |
| 3 | 23 | 0 | **UMA SØRENSEN FTO**; SMG (+1B), E/M Mine, Silenced Pistol (+1B), CCW; X Visor | same |
| 4 | 25 | 0 | **UMA SØRENSEN FTO Lieutenant**; Breaker Combi Rifle, Silenced Pistol (+1B), CCW; X Visor | same |

### Neoterra Bolts

**ID 4 · AVA T · MI** — `MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 12 | ARM 2 | BTS 6 | W 1 | S 2`. Warhorse, Immunity (Shock), Marksmanship, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 21 | 0 | Combi Rifle, Light Shotgun, Drop Bears, Pistol, CCW | Neoterra required-choice max 5 |
| 3 | 19 | 0 | Boarding Shotgun (+1B), Drop Bears, Pistol, CCW | same |
| 4 | 24 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 5 | 25 | 1.5 | Spitfire, Pistol, CCW | same |
| 6 | 26 | 0 | Combi Rifle, Light Shotgun, Drop Bears; Chain of Command | same |
| 7 | 24 | 0.5 | Boarding Shotgun (+1B), E/M Mine; Hacking Device, Hacker | same |
| 8 | 22 | 0 | Boarding Shotgun (+1B), E/M Mine; Killer Hacking Device, Hacker | same |
| 9 | 23 | 0 | Combi Rifle, Light Shotgun, Drop Bears; MediKit, Paramedic | same |
| 10 | 26 | 1.5 | MULTI Sniper Rifle; MSV1 | same |
| 11 | 21 | 0 | Lieutenant; Combi Rifle, Light Shotgun, Drop Bears | same |

### Squalos Mk-II

**ID 1651 · AVA 2 · TAG** — `MOV 15-10 | CC 18 | BS 15 | PH 15 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), Remote Presence, Courage, Combat Instinct, Tactical Awareness, enhanced Dodge/GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 55 | 1 | MULTI Marksman Rifle, MULTI Pistol (+1B), CCW; Crabbot | Ultima Ratio required-choice max 2 |
| 2 | 62 | 1.5 | HMG, Grenade Launcher, MULTI Pistol (+1B), CCW; Crabbot | same |
| 3 | 66 | 1.5 | MULTI HMG, MULTI Pistol (+1B), CCW; NCO; Crabbot | same |

### PanOceanian Black Friar

**ID 771 · AVA 1 · MI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Albedo (-6), Combat Instinct, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 24 | 0 | Thunderbolt (+1B), Nanopulser, Pistol, CCW | Wildcard max 1 |
| 3 | 27 | 0 | MULTI Rifle, Nanopulser, Drop Bears, Pistol, CCW; Biometric Visor; Discover (+3) | same |
| 4 | 22 | 1.5 | Heavy Rocket Launcher, Nanopulser, MULTI Pistol (+1B), CCW | same |

### Blade-Ops

**ID 1751 · AVA 3 · LI** — `MOV 10-10 | CC 16 | BS 13 | PH 10 | WIP 12 | ARM 2 | BTS 3 | W 1 | S 2`. BS Attack (SR-1), Immunity (Shock), Mimetism (-3), Stealth, Terrain (Total), Tactical Awareness.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | **BLADE FTO**; Boarding Shotgun, D-Charges, Silenced Pistol, CCW | Wildcard max 2; counts as Fusilier and Bolt |
| 2 | 23 | 0 | **BLADE FTO**; AP SMG, D-Charges, Silenced Pistol, CCW; Engineer, GizmoKit | same |
| 3 | 30 | 0 | AP SMG, E/Mitter, D-Charges, Silenced Pistol, CCW; Engineer, Forward Deployment (+20), Decoy (2), Surprise Attack (-3) | — |
| 4 | 30 | 0 | AP SMG, E/Mitter, D-Charges, Silenced Pistol, CCW; Engineer, Parachutist, Decoy (2), Surprise Attack (-3) | — |

**November 2026 correction:** Only the FD (+20) Engineer and Parachutist Engineer gain Surprise Attack (-3); FTO profiles unchanged.

### Bulleteer Armbots

**ID 35 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Mimetism (-6).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun (+1B), PARA CCW (-3) | Wildcard max 2 |
| 2 | 22 | 1 | Spitfire, PARA CCW (-3) | same |

### Sierra Dronbots

**ID 17 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Peacemaker Armbots

**ID 36 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Repeater, Remote Presence, Courage, Forward Deployment (+20), Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Heavy Shotgun, Pulzar, PARA CCW (-3); Auxbot_3 | — |
| 3 | 24 | 0.5 | Heavy Shotgun, Pulzar, PARA CCW (-3); Auxbot_3B | — |
| 4 | 23 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B) | — |
| 5 | 27 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); Auxbot_3 | — |

### Aquila Guard

**ID 8 · AVA 3 · HI** — `MOV 15-5 | CC 15 | BS 15 | PH 14 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`. MSV3, ECM: Hacker (-3), Deactivator, Courage, enhanced Jump.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 52 | 1.5 | HMG, MULTI Pistol, Shock CCW | — |
| 5 | 49 | 0 | **AQUILA FTO**; MULTI Marksman Rifle, Disco Baller, MULTI Pistol, Shock CCW; Specialist Operative | Wildcard max 3 |
| 7 | 49 | 0 | **AQUILA FTO Lieutenant**; same as 5 | same |
| 8 | 52 | +1 | **AQUILA FTO Lieutenant**; same as 5; Strategos L1 | same |

### Redeye Close Air Support Squad

**ID 1816 · AVA 2 · VH** — `MOV 20-5 | CC — | BS 14 | PH 13 | WIP 13 | ARM 6 | BTS 6 | W 2 | S 7`. Aerial, Courage, Mimetism (-6), Remote Presence, Sensor, No Cover, Super-Jump (Jet Propulsion), Tech-Recovery, Terrain (Total), enhanced Dodge/GizmoKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 3 | 40 | 1.5 | Spitfire, Chain-colt | — |
| 2 | 42 | 1.5 | Spitfire, Grenade Launcher (Continuous Damage) | — |

### Machinist NCA

**ID 15 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Deactivator, GizmoKit; NCA profiles also have Warhorse, Immunity (Shock), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4 | 17 | 0 | Combi Rifle, D-Charges, Pistol, CCW | Neoterra max 1; counts as Bolt |
| 17 | 18 | 0 | As 4 + Deployable Cover | same |
| 18 | 20 | 0 | Combi Rifle, D-Charges, Armed Turret (Combi Rifle), Pistol, CCW | same |

### ORC Troops

**ID 5 · AVA 5 · HI** — `MOV 15-5 | CC 15 | BS 14 | PH 14 | WIP 12 | ARM 4 | BTS 3 | W 2 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | MULTI Rifle, Pistol, CCW | Fusiliers max 2; Neoterra required-choice max 5; Ultima Ratio max 1 |
| 2 | 29 | 0 | MULTI Rifle; TinBot: Firewall (-3) | same |
| 3 | 34 | 1.5 | HMG | same |
| 4 | 26 | 0 | Boarding Shotgun (+1B) | same |
| 6 | 33 | 0.5 | MULTI Rifle; Hacking Device, Hacker | same |
| 7 | 28 | 0 | Lieutenant; MULTI Rifle | same |
| 8 | 34 | 1 | Lieutenant; HMG | same |
| 10 | 35 | 1.5 | Feuerbach | same |
| 11 | 27 | 0 | Boarding Shotgun (+1B); TinBot: Firewall (-3) | same |

### Blockers

**ID 1750 · AVA 2 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Biometric Visor, X Visor, BS Attack (+1B), Sensor, Discover (ReRoll).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Adhesive Launcher Rifle, Pitcher, Pulzar, Flash Pulse, MULTI Pistol, PARA CCW (-6); Specialist Operative | Fusiliers max 2/counts as Fusilier; Neoterra max 2; CSU max 2/counts as CSU |
| 2 | 19 | 0.5 | Adhesive Launcher Rifle, Pulzar, Flash Pulse, MULTI Pistol, PARA CCW (-6); Hacking Device (Firewall -3), Hacker | same |

### Fugazi Dronbots

**ID 19 · AVA 3 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### Trauma-Docs

**ID 14 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Doctor, MediKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CCW | — |

### Auxilia

**ID 22 · AVA T · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Combi Rifle, Nanopulser (+1B), Pistol, CCW; Auxbot_1 | — |
| 2 | 18 | 0 | Combi Rifle, Flash Pulse, Nanopulser (+1B), Pistol, CCW; Forward Observer; Auxbot_2 | — |
| 3 | 15 | 0 | SMG, Flash Pulse, Pistol, CCW; Deployable Repeater, Forward Observer; Auxbot_2 | — |
| 4 | 15 | 0 | Lieutenant; Combi Rifle, Nanopulser (+1B), Pistol, CCW; Auxbot_1 | — |

### Clausewitz Uhlans

**ID 32 · AVA 2 · TAG** — `MOV 15-10 | CC 15 | BS 15 | PH 15 | WIP 12 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), Camouflage, Mimetism (-3), Surprise Attack (-3), Remote Presence, Courage, Tactical Awareness, Warhorse, enhanced Dodge/GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 80 | 1.5 | Spitfire, Heavy Rocket Launcher (+1B), AP CCW; BS Attack (AP); Crabbot | — |
| 2 | 70 | 1.5 | Feuerbach, Panzerfaust, Blitzen, MULTI Pistol, AP CCW; BS Attack (+1B); Crabbot | — |

### Aïda Swanson

**ID 1160 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L2, Courage, Booty, Mimetism (-3), Stealth, Shasvastii.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 0.5 | SMG (+1B), Viral Mine, Viral Pistol, Viral CC Weapon (PS=6); Forward Deployment (+10), Minelayer (2), Camouflage (1 Use), Surprise Attack (-3) | — |
| 2 | 21 | 0 | **AÏDA SWANSON FTO**; SMG, Viral Mine, Viral Pistol, Viral CC Weapon (PS=6); Minelayer (2) | —; no NCA chart row |

### Warcors

**ID 50 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense | — |

### Optimate Agent Maximus

**ID 1862 · AVA 1 · MI** — `MOV 15-5 | CC 22 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Albedo (-3), Courage, Natural Born Warrior, Immunity (ARM), Number 2, Specialist Operative, Tactical Awareness, NWI, enhanced CC/Dodge.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 48 | 1 | **MAXIMUS AGENT**; AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CCW; Minimus Peripheral | Wildcard max 1; counts as ORC |
| 2 | 45 | 1 | **MAXIMUS AGENT FTO**; same main weapons; TinBot (Repeater) | same |
| 5 | 47 | +1 | **MAXIMUS AGENT FTO Lieutenant**; same; TinBot (Repeater), Inspiring Leadership | same |

Only one Maximus may be selected between this unit and Maximus TAG (ID 1720).

**November 2026 correction:** Minimus MateBot generates no independent order.

### Garuda Tacbots

**ID 110 · AVA 1 · REM** — `MOV 20-5 | CC 13 | BS 12 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Remote Presence, Courage, Mimetism (-3), Parachutist, Combat Jump, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 18 | 0 | Boarding Shotgun, Chain-colt, PARA CCW (-3) | — |
| 4 | 25 | 1.5 | Spitfire, PARA CCW (-3) | — |
| 5 | 20 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3); Forward Observer | — |

### Pathfinder Dronbots

**ID 16 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Deactivator, Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | Wildcard max 2 |
| 2 | 17 | 0 | As 1 + Tactical Awareness | same |

### Mulebots

**ID 38 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Deactivator, Repeater, PARA CCW (-3) | — |
| 2 | 14 | 0.5 | EVO Hacking Device; Hacker; PARA CCW (-3) | — |
| 3 | 17 | 0 | Combi Rifle, Repeater, PARA CCW (-3); Total Reaction | — |

### Swiss Guard

**ID 9 · AVA 2 · HI** — `MOV 10-10 | CC 15 | BS 15 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 2`. Camouflage, Hidden Deployment, Mimetism (-6), Surprise Attack (-3), Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 56 | 1.5 | HMG, Pulzar, Heavy Pistol, AP CCW | — |
| 3 | 60 | 2 | Missile Launcher (+1SD), Light Shotgun, Pulzar, Heavy Pistol, AP CCW | — |
| 4 | 56 | 0.5 | MULTI Rifle, Pulzar, Flammenspeer, Heavy Pistol, AP CCW; Hacking Device, Hacker, X Visor | — |
| 6 | 47 | 0 | AP SMG, Pulzar, Flammenspeer, Heavy Pistol, AP CCW; TinBot: Firewall (-3), Martial Arts L1, CC=21, Forward Deployment (+10), Killer Hacking Device, Hacker | — |
| 7 | 61 | 1.5 | Missile Launcher (+1B), Light Shotgun, Pulzar, Heavy Pistol, AP CCW | — |

### Hexas

**ID 23 · AVA 3 · LI** — `MOV 10-10 | CC 17 | BS 13 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Counterintelligence, Camouflage, Hidden Deployment, Mimetism (-6), Surprise Attack (-3), Courage, Stealth, Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 31 | 1.5 | Spitfire, E/Marat, Silenced Pistol (+1B), PARA CCW (-3); X Visor | — |
| 3 | 30 | 1.5 | MULTI Sniper Rifle, Silenced Pistol (+1B), PARA CCW (-3) | — |
| 4 | 30 | 0.5 | Combi Rifle, Panzerfaust, D-Charges, Silenced Pistol (+1B), PARA CCW (-3); Hacking Device, Hacker | — |
| 5 | 27 | 0 | Combi Rifle, E/Marat, D-Charges, Silenced Pistol (+1B), PARA CCW (-3); Killer Hacking Device, Hacker | — |

### Hannibal, Neoterran Mercenary Team Leader

**ID 1875 · AVA 1 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. BS Attack (+1SD), Courage, enhanced Dodge, Immunity (Shock), Sensor, Tactical Awareness, NWI.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Vulkan Shotgun, Nanopulser (+1B), Flash Pulse, Breaker Pistol, CCW | Wildcard max 1; counts as ORC and Bolt |
| 2 | 29 | 0 | MULTI Marksman Rifle, Nanopulser (+1B), Breaker Pistol, CCW | same |
| 3 | 26 | 0 | As 1 + Strategic Deployment | same |
| 4 | 32 | +1 | As 2 + Strategic Deployment | same |

### Tech-Bees

**ID 935 · AVA 1 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Specialist Operative, TAGCom, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 9 | 0 | Adhesive Launcher Rifle, Flash Pulse, Pistol, PARA CCW (-3); Deployable Repeater | — |

### Shona Carano

**ID 1505 · AVA 1 · MI** — `MOV 15-5 | CC 23 | BS 11 | PH 14 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L4, Courage, Frenzy, Stealth, NWI, Super-Jump, Immunity (Shock), enhanced Dodge.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | SMG, Nanopulser (+1B), Flash Pulse, Pistol, AP+EXP CCW | Wildcard max 1 |

### Deva Functionaries

**ID 109 · AVA 2 · MI** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 15 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, Number 2, NWI, Immunity (Isolated).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, Nanopulser, Pistol, CCW | CSU max 1 |
| 2 | 24 | 0 | As 1 + Devabot | same |
| 3 | 22 | 0 | MULTI Rifle, Nanopulser, Pistol, CCW | same |
| 4 | 25 | 0.5 | Combi Rifle, Nanopulser; Hacking Device, Hacker | same |
| 5 | 20 | 0 | Boarding Shotgun; Killer Hacking Device, Hacker | same |
| 6 | 21 | 0 | Combi Rifle, Nanopulser; Triangulated Fire, Sensor | same |
| 8 | 21 | 0 | Combi Rifle, Nanopulser, Flash Pulse; Forward Observer | same |
| 9 | 29 | 1 | Spitfire, Nanopulser; MSV2 | same |

### Maximus, Optimate and HexaDome Legend

**ID 1720 · AVA 1 · TAG** — `MOV 15-10 | CC 24 | BS 14 | PH 13 | WIP 13 | ARM 6 | BTS 6 | W 4 | S 6`. ECM: Guided (-6), Courage, Natural Born Warrior, Immunity (ARM, POS), Tactical Awareness, Transmutation / Escape System, enhanced CC/Dodge.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 82 | 1.5 | AP HMG, E/M Carbine, Heavy Pistol, AP+DA CCW | Ultima Ratio required-choice max 1 |
| 2 | 80 | 1 | AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CCW | same |
| 4 | 84 | 0 | Lieutenant; AP HMG, E/M Carbine, Heavy Pistol, AP+DA CCW; Inspiring Leadership | same |

Only one Maximus may be selected between this unit and Optimate Agent Maximus (ID 1862).

### Locust, Clandestine Action Team

**ID 769 · AVA 3 · SK** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Bangbomb, Hidden Deployment, Mimetism (-6), Surprise Attack (-3), Forward Deployment (+20), Stealth, Terrain (Total), enhanced Climb.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 24 | 0 | Boarding Shotgun, Grenades, Drop Bears, Boarding Pistol, CCW; Specialist Operative | — |
| 4 | 27 | 0 | MULTI Marksman Rifle, Boarding Pistol, CCW | — |
| 5 | 21 | 0 | SMG, D-Charges, WildParrot, Boarding Pistol, CCW | — |
| 6 | 29 | 0.5 | Breaker Combi Rifle, Pitcher, D-Charges, Boarding Pistol, CCW; Hacking Device (Firewall -3), Hacker | — |
| 7 | 27 | 0 | Breaker Combi Rifle, Pitcher, D-Charges, Boarding Pistol, CCW; Killer Hacking Device (Firewall -3), Hacker | — |
| 8 | 31 | 0.5 | Breaker Combi Rifle, Flash Pulse, D-Charges, Boarding Pistol, CCW; Hacking Device (Firewall -3), Hacker; Camouflage (1 Use) | — |

### CSU, Corporate Security Unit

**ID 122 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. MetaChemistry, Sixth Sense.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Breaker Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6) | Fusiliers max 2/counts as Fusilier; CSU min 1/max 2 |
| 2 | 11 | 0 | Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6) | same |
| 3 | 11 | 0 | Boarding Shotgun, Adhesive Launcher Rifle (+1B), MULTI Pistol, PARA CCW (-6) | same |
| 4 | 11 | 0 | Rifle, Light Shotgun, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6); Specialist Operative | same |
| 5 | 13 | 0 | Breaker Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CCW (-6); Specialist Operative | same |

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/neoterran-capitaline-army/7.26329.478.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Fusiliers Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| FUSILIER | 1 | 5 | — | — | `fusiliers` |
| ORC | 0 | 2 | — | — | `orc-troops` |
| CSU | 0 | 2 | — | (Fusilier) | `csu-corporate-security-unit` |
| BLOCKER | 0 | 2 | — | (Fusiliers) | `blockers` |
| INDIGO | 0 | 1 | — | Spec-Ops | `indigo-spec-ops` |

### Neoterra Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ORC | 0 | 5 | * | — | `orc-troops` |
| BOLT | 0 | 5 | * | — | `neoterra-bolts` |
| MACHINIST NCA | 0 | 1 | — | (Bolts) | `machinists` |
| BLOCKER | 0 | 2 | — | — | `blockers` |

### Ultima Ratio Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SQUALO Mk-II | 0 | 2 | * | — | `squalos-mk-ii` |
| MAXIMUS OPTIMATE | 0 | 1 | * | — | `maximus` |
| ORC | 0 | 1 | — | — | `orc-troops` |

### CSU Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| CSU | 1 | 2 | — | — | `csu-corporate-security-unit` |
| BLOCKER | 0 | 2 | — | (CSU) | `blockers` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| AQUILA | 0 | 3 | — | FTO | `aquila-guard` |
| BLADE FTO | 0 | 2 | — | (Fusiliers, Bolts) | `blade-ops` |
| BULLETEER | 0 | 2 | — | — | `armbots-bulleteer` |
| PATHFINDER DRONBOT | 0 | 2 | — | — | `pathfinder-dronbot` |
| BLACK FRIAR | 0 | 1 | — | — | `panoceanian-black-friars` |
| QUINN | 0 | 1 | — | (Fusiliers, Bolts) | `fusilier-indigo-richard-quinn` |
| UMA SØRENSEN | 0 | 1 | — | FTO (Fusilier, Bolt) | `captain-uma-sorensen` |
| SHONA CARANO | 0 | 1 | — | — | `shona-carano` |
| HANNIBAL | 0 | 1 | — | (Orc Troops, Bolts) | `hannibal-neoterran-mercenary-team-leader` |
| MAXIMUS AGENT | 0 | 1 | — | (Orc Troops) | `optimate-agent-maximus` |

## Recommended Fireteam compositions — N5.3 audited

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Non-canonical tactical overlay**, verified against NCA's current chart and profile options above (2026-11-19). Each row is a **mutually alternative team choice**, not a claim all teams coexist in one list. Members and totals display pts/SWC. FT level comes from same-Unit or chart *Counts-as* membership, not headcount ([N5.3 bonus chart](https://infinitythewiki.com/Fireteam_Bonuses)): FT2 BS Attack +1 SD, FT3 +3 Discover/+1 Dodge, FT4 +1 BS, FT5 Sixth Sense.

**Legality checklist:** 1 Core, 1 Haris, unlimited Duos. Fusiliers requires at least one **native Fusilier**. Neoterra needs a **Bolt or ORC** required-choice; CSU Duo at least one **CSU**; Ultima Ratio Duo needs a **Squalos Mk-II or TAG Maximus** required-choice. Aquila is link-eligible only via FTO options 5/7/8, Uma via FTO options 2/3/4, Blade via FTO options 1/2. A Wildcard never waives a mandatory anchor. Pathfinder can join via Wildcard; Uhlan, Swiss Guard, Hexa and Redeye are **independent**, not Ultima Ratio members. Distinct Haris rows are **alternatives** under the one-Haris limit.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Battle-tested anti-marker Haris** | Aquila FTO MULTI Marksman / Disco (opt 5: 49/0)<br>Bolt MSV1 MULTI Sniper (opt 10: 26/1.5)<br>Shona CC (opt 1: 22/0) | Neoterra Haris · 3 | **FT1** | **97/1.5** | Aquila FTO MSV3 is excellent alongside a Bolt sniper and Shona, but these three are different units: FT1. | [Report #227](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md): three-member activation verified, exact option numbers reconstructed. |
| **Battle-tested forward-control Haris** | Hannibal Strategic Deployment (opt 3: 26/0)<br>Bolt KHD (opt 8: 22/0)<br>Shona CC (opt 1: 22/0) | Neoterra Haris · 3 | **FT2** | **70/0** | Hannibal counts as Bolt, so Hannibal + Bolt KHD + Shona = FT2; this competes with the Aquila Haris. | [Report #044](../../notes/battle-reports/041-050-n5-battle-report-tactical-analysis.md): three unit types explicitly linked; modern profiles reconstructed. |
| **Best affordable Bolt support Haris** | Bolt Missile Launcher (opt 4: 24/1.5)<br>Bolt KHD (opt 8: 22/0)<br>Machinist Engineer (opt 4: 17/0) | Neoterra Haris · 3 | **FT3** | **63/1.5** | Bolt Missile Launcher + Bolt KHD + Bolt-counting Machinist reach FT3; inexpensive protected ARO/recovery. | Constructed current-chart recommendation. |
| **Best TAG + independent scorer Duo** | Squalos MULTI HMG NCO (opt 3: 66/1.5)<br>Pathfinder Tactical Awareness (opt 2: 17/0) | Ultima Ratio Duo · 2 | **FT1** | **83/1.5** | Squalos NCO + TacAware Pathfinder gives a TAG and FO/Sensor/Repeater but only FT1. | [NCA tactical guide](../../notes/factions/NCA/nca-fireteams.md#particularly-strong-or-unusual-fireteams); recommended architecture, not a specific confirmed match export. |
| **Best value specialist Duo** | CSU Specialist (opt 4: 11/0)<br>Blocker Pitcher Specialist (opt 1: 15/0) | CSU Duo · 2 | **FT2** | **26/0** | Explicit CSU anchor plus CSU-counting Blocker: specialist, network projection and FT2 for only two models. | Constructed [current chart](#fireteams) recommendation. |

**Media/evidence boundary:** [WIP12 E201 (NCA)](https://open.spotify.com/episode/3FT1No7zFHzpj7WC63hcCb) and the [NCA N5 video with an accompanying battle report](https://www.youtube.com/watch?v=26ALL-6VL5Q) inform role selection and list trade-offs; only the specifically linked report rows above count as verified played **unit combinations**. Historical reports do not prove the current option numbers were used. [Full NCA tactics](../../notes/factions/NCA/README.md).


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Priority | Exact members (pinned option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best durable / FT5 ARO Core** | Bolt Missile Launcher (opt 4: 24/1.5)<br>Bolt Chain of Command (opt 6: 26/0)<br>Bolt Killer Hacker (opt 8: 22/0)<br>Bolt BSG +1B (opt 3: 19/0)<br>Machinist Engineer (opt 4: 17/0) | Neoterra Core · 5 | **FT5** | **108/1.5** | Four Bolts plus Machinist (counts as Bolt) produce FT5, missiles, CoC, KHD and engineering. | Constructed; [NCA research](../../notes/factions/NCA/README.md) values this family but does not establish exact export. |
| **Best affordable active gun Core** | Fusilier basic (opt 1: 10/0)<br>Fusilier FO/Repeater (opt 8: 12/0)<br>Fusilier Paramedic (opt 9: 12/0)<br>Blocker Pitcher Specialist (opt 1: 15/0)<br>ORC HMG (opt 3: 34/1.5) | Fusiliers Core · 5 | **FT4** | **83/1.5** | Three native Fusiliers plus Blocker (counts as Fusilier) raise ORC HMG to FT4; several scoring/control members. | Constructed [current chart](#fireteams) recommendation. |
| **Compact budget gun Core** | Fusilier FO/Repeater (opt 8: 12/0)<br>Fusilier Paramedic (opt 9: 12/0)<br>Blocker Pitcher SO (opt 1: 15/0)<br>ORC HMG (opt 3: 34/1.5) | Fusiliers Core · 4 | **FT3** | **73/1.5** | Two native Fusiliers + Fusilier-counting Blocker + ORC HMG: four bodies, FT3. | Constructed [current chart](#fireteams) recommendation. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| AQUILA GUARD | 8 | Wildcards: 0–3; AQUILA FTO |
| BULLETEER ARMBOTS | 35 | Wildcards: 0–2; BULLETEER |
| BLADE-OPS, Neoterran Unified Commando Regiment | 1751 | Wildcards: 0–2; BLADE FTO (Fusiliers, Bolts) |
| BLOCKERS, Attached Agents of the CDCI | 1750 | Fusiliers Fireteams (HARIS/ CORE): 0–2; BLOCKER (Fusiliers)<br>Neoterra Fireteams (DUO/ HARIS/ CORE): 0–2; BLOCKER<br>CSU Fireteams (DUO): 0–2; BLOCKER (CSU) |
| Indigo Spec-Ops Captain UMA SØRENSEN | 1491 | Wildcards: 0–1; UMA SØRENSEN FTO (Fusilier, Bolt) |
| CSU, Corporate Security Unit | 122 | Fusiliers Fireteams (HARIS/ CORE): 0–2; CSU (Fusilier)<br>CSU Fireteams (DUO): 1–2; CSU |
| DEVA Functionaries | 109 | CSU Fireteams (DUO): 0–1; DEVA |
| FUSILIER INDIGO RICHARD QUINN | 1490 | Wildcards: 0–1; QUINN (Fusiliers, Bolts) |
| FUSILIERS | 1 | Fusiliers Fireteams (HARIS/ CORE): 1–5; FUSILIER |
| HANNIBAL, Mercenary Team Leader | 1875 | Wildcards: 0–1; HANNIBAL (Orc Troops, Bolts) |
| INDIGO SPEC-OPS | 1912 | Fusiliers Fireteams (HARIS/ CORE): 0–1; INDIGO Spec-Ops |
| MACHINISTS | 15 | Neoterra Fireteams (DUO/ HARIS/ CORE): 0–1; MACHINIST NCA (Bolts) |
| MAXIMUS, Optimate and HexaDome Legend | 1720 | Ultima Ratio Fireteams (DUO): 0–1 *; MAXIMUS OPTIMATE |
| NEOTERRA BOLTS | 4 | Neoterra Fireteams (DUO/ HARIS/ CORE): 0–5 *; BOLT |
| Optimate Agent Maximus | 1862 | Wildcards: 0–1; MAXIMUS AGENT (Orc Troops) |
| ORC TROOPS | 5 | Fusiliers Fireteams (HARIS/ CORE): 0–2; ORC<br>Neoterra Fireteams (DUO/ HARIS/ CORE): 0–5 *; ORC<br>Ultima Ratio Fireteams (DUO): 0–1; ORC |
| PanOceanian BLACK FRIARS | 771 | Wildcards: 0–1; BLACK FRIAR |
| PATHFINDER DRONBOTS | 16 | Wildcards: 0–2; PATHFINDER DRONBOT |
| SHONA CARANO, Special Instructor and Aristeia! Swordmaster | 1505 | Wildcards: 0–1; SHONA CARANO |
| SQUALOS Mk-II, PanOceanian Armored Cavalry Heavy Lancers | 1651 | Ultima Ratio Fireteams (DUO): 0–2 *; SQUALO Mk-II |

## Tactical tags

Derived analysis aids, not official characteristics.

| Unit | Tags |
|---|---|
| Fusilier | cheerleader, long-range ARO, hacker, specialist, network projection, link anchor |
| Quinn | specialist, Chain of Command, mid-range attack, network projection, Wildcard |
| Uma Sørensen | midfield specialist, camo attack, lieutenant option, Wildcard |
| Bolt | mid-range attack, long-range ARO, hacker, KHD, specialist, Chain of Command, link anchor |
| ORC | durable attack, hacker, long-range attack, link anchor |
| Machinist NCA | Engineer, tech-counter, deployable support, link support |
| CSU | cheap link member, close defense, specialist |
| Blocker | network projection, hacker, Sensor, tech-counter, specialist, link support |
| Aquila | MSV3, anti-camo, mid/long-range attack, specialist, Strategos LT option, Wildcard |
| Black Friar | MSV2, anti-camo, long-range ARO, Wildcard |
| Blade-Ops | Tactical Awareness, Engineer, airborne option, midfield specialist, Wildcard |
| Hannibal | Tactical Awareness, Sensor, mid-range attack, Strategic Deployment, Wildcard |
| Shona Carano | close assault, Wildcard |
| Agent Maximus | Tactical Awareness, close/mid-range attack, specialist, LT option, Wildcard |
| Squalos Mk-II | TAG, Tactical Awareness, long-range attack, NCO option, Ultima Ratio |
| Maximus TAG | TAG, Tactical Awareness, close assault, long-range attack, LT option, Ultima Ratio |
| Uhlan | TAG, Camouflage, Tactical Awareness, long-range attack |
| Swiss Guard | hidden deployment, long-range attack, hacker, KHD, midfield attack option |
| Hexa | hidden deployment, long-range attack/ARO, hacker, KHD, Counterintelligence |
| Locust | hidden deployment, midfield specialist, network projection, hacker, KHD |
| Aïda Swanson | midfield defense, Minelayer, deception |
| Auxilia | DZ defense, specialist option, network projection option |
| Peacemaker | midfield defense, forward REM attack, network projection |
| Bulleteer | REM attack, Mimetism (-6), mid-range attack, network projection, Wildcard |
| Pathfinder | specialist, Sensor, network projection, Tactical Awareness option, Wildcard |
| Fugazi | cheerleader, network projection, flash ARO |
| Mulebot | Baggage, EVO, REM support, cheerleader |
| Sierra | long-range ARO, Total Reaction |
| Clipper | guided missile, long-range ARO |
| Redeye | fast attack, Sensor, tech-counter |
| Garuda | airborne, enemy-DZ attacker, specialist option |
| Trauma-Doc | Doctor, recovery support |
| Palbot | Doctor/Engineer projection support |
| Tech-Bee | TAG support, tech-counter, network projection |
| Deva | hacker, KHD, Sensor, MSV2, specialist, CSU link support |
| Warcor | cheap irregular ARO |

## Validation and maintenance

- Standard roster represented: **36 units**.
- Optional-mode hooks: Indigo Spec-Ops and Indigo Team-Ops.
- Canonical Fireteam rows represented: **Fusiliers, Neoterra, Ultima Ratio, CSU, Wildcards**.
- Limits preserved: `CORE 1`, `HARIS 1`, raw `DUO 256` = InfinityDB `unlimited`.
- Parenthetical source comments are stored as Counts-as/equivalence labels.
- Wildcard FTO restrictions are applied only where the Wildcard row explicitly carries an FTO marker.
- No Fireteam access is inferred solely from a loadout having `FTO` in its name.
- Clipper option 5 and Aïda option 2 are deliberately shown with no Fireteam access because neither unit has an NCA Fireteam-chart row.
- Agent Maximus is deliberately treated as an unrestricted Wildcard row because the chart says `MAXIMUS AGENT (Orc Troops)` without an FTO marker.
- Agent Maximus and Maximus TAG mutual exclusion is preserved.
- Main and Reinforcement Fireteams are not merged.

## Provenance

- Corvus Belli Army-derived source revision: `7.26246.158`.
- Army snapshot commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army data changed on / snapshot date: `2026-09-03`.
- InfinityDB semantic cross-check: `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Fireteam source: pinned Army `fireteamChart`, normalized using the same semantics documented in InfinityDB.
- Verified: `2026-10-15`.

**Tactical and purchasing analysis:** [Neoterran Capitaline Army faction notes](../../notes/factions/NCA/README.md). The factual roster and Fireteam data above remain authoritative.
