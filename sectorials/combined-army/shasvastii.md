---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 603
sectorial_slug: shasvastii
sectorial_name: Shasvastii Expeditionary Force
parent_faction: Combined Army
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Shasvastii Expeditionary Force roster, standard loadouts, canonical Fireteam chart, and reverse Fireteam index. Shasvastii Corax Spec-Ops and Shasvastii Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Shasvastii Expeditionary Force

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479` (initial release).

- **Aïda Swanson:** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).
- **Oktavia:** BS Attack (+1SD) replaces +1B; HRL 23 pts.


## Overview and provenance

Repository-native reference for **Shasvastii Expeditionary Force** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Shasvastii source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Source blob: `3876e25145c7efba4ba35546765977fafc0b19da`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **30-unit standard Shasvastii roster** and the complete Shasvastii `fireteamChart` in the pinned Army source.
- `Shasvastii Corax Spec-Ops` and `Shasvastii Team-Ops` are optional game-mode content and are listed separately.
- Soldier of Fortune / generic mercenary-catalog entries whose source faction list is empty are excluded from the base roster.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- The Army JSON currently labels the Shock family `Shaveshii Shock Fireteams` and uses related `(Shavesii)` / `(Shaveshii)` comments. This reference normalizes that obvious source spelling inconsistency to **Shasvastii Shock** while preserving its structural meaning.
- Structured `required: true` rows for Jayth Cutthroats and Gwailos in Shasvastii Shock are preserved as a required-choice set; they are not interpreted as requiring both unit types simultaneously.
- FTO/profile restrictions are preserved: T-Drone access to Nox uses the FTO profile only; M-Drone access to Shasvastii Shock uses the FTO profile only; Aïda Swanson joins Nox only through her FTO profile; Agent Dukash Wildcard access uses the FTO profile; the Jayth Shock row is specifically `JAYTH CUTTHROATS FTO`.
- Corax Hasht's Wildcard context is limited by the source to Nox and Shasvastii Shock; Victor Messer's is limited to Shasvastii Shock; Aïda's is limited to Nox.
- Seed-Soldier and Cadmus Seed profiles are transformation states of their corresponding roster entries, not separate units.
- The Sphinx includes its Scindron ancillary Remote; Jayth Pit Patrol includes a synchronized Taigha.
- Linked Reinforcement army ID: **699**. Reinforcement Fireteams are not merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Army ID | 603 |
| Parent faction | Combined Army |
| Standard roster | 30 logical units |
| Reinforcement army | 699 |
| Core limit | 1 |
| Haris limit | 1 |
| Duo limit | Unlimited (`256` source sentinel) |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Jayth Cutthroats | 1294 | 4 | LI | Regular | Shasvastii Shock Duo/Haris, FTO profiles only, required-choice max 3 |
| Speculo Killers | 503 | 2 | SK | Regular | — |
| Med-Tech Obsidon Medchanoid | 507 | 1 | LI | Regular | — |
| T-Drones | 510 | 1 | REM | Regular | Nox Core/Haris max 1, FTO profile only |
| Shasvastii Haiduks | 514 | 3 | LI | Regular | Haiduk Duo/Haris, 1–3 |
| The Shrouded | 501 | 4 | SK | Regular | — |
| Q-Drones | 509 | 2 | REM | Regular | — |
| Slave Drones | 526 | 2 | REM | Peripheral | — |
| Ikadron Batroids | 532 | 2 | REM | Regular | — |
| Victor Messer | 1299 | 1 | LI | Regular | Wildcard, Shasvastii Shock context only |
| Taigha Creatures | 1296 | 8 | WB | Irregular + Impetuous | — |
| Cadmus-Naish Agent Sheskiin | 533 | 1 | LI | Regular | Wildcard max 1 |
| Shasvastii Gwailos | 520 | 1 | HI | Regular | Shasvastii Shock Duo/Haris, required-choice max 1 |
| Aïda Swanson | 1160 | 1 | LI | Regular | Wildcard max 1, Nox context, FTO profile only |
| Agent Dukash | 1514 | 1 | LI | Regular | Wildcard max 1, FTO profile only |
| Malignos | 502 | 3 | SK | Regular | — |
| Shasvastii Noctifers | 516 | 3 | LI | Regular | — |
| M-Drones | 508 | 2 | REM | Regular | Shasvastii Shock Duo/Haris max 2, FTO profile only |
| Glyph Warcors | 1873 | 1 | LI | Irregular | — |
| Shasvastii Cadmus | 513 | 4 | LI | Regular | — |
| Mentor | 1292 | 3 | LI | Regular | — |
| Shasvastii Seed-Soldiers | 512 | 4 | LI | Regular | — |
| E-Drones | 741 | 1 | REM | Regular | — |
| Caliban | 528 | 4 | LI | Regular | — |
| Tensho Experts | 1302 | 1 | LI | Regular | Nox Core/Haris max 1 |
| Shasvastii Nox Troops | 1290 | Total | LI | Regular | Nox Core/Haris, 1–5 |
| Oktavia Grímsdóttir | 1501 | 1 | LI | Regular | Nox Core/Haris max 1 |
| Shasvastii Corax Hasht | 537 | 1 | LI | Regular | Wildcard max 1, Nox/Shasvastii Shock contexts |
| R-Drones | 511 | 2 | REM | Regular | — |
| Sphinx | 524 | 2 | TAG | Regular + Tactical Awareness | — |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Shasvastii Corax Spec-Ops | 1920 | Spec-Ops | Nox Fireteam row, max 1 when Spec-Ops mode is in use |
| Shasvastii Team-Ops | 1934 | Team-Ops | No ordinary Shasvastii Fireteam-chart row |

## Unit details

### Jayth Cutthroats, Shasvastii Independent Assault Group

**ID 1294 · AVA 4 · LI** — `MOV 10-10 | CC 23 | BS 12 | PH 13 | WIP 13 | ARM 0 | BTS 6 | W 1 | S 2`. Shasvastii, Martial Arts L3, Mimetism (-6), Berserk, Dodge (+5), Combat Instinct, Stealth, Courage, Immunity (Shock), MSV1.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | **JAYTH CUTTHROATS FTO**; Chain Rifle (+1B), E/M Grenades, E/M Mine, Disco Baller, Heavy Pistol, DA CCW (PS 5) | Shasvastii Shock required-choice max 3 |
| 2 | 24 | 0 | **JAYTH CUTTHROATS FTO**; SMG, Chain Rifle, E/M Grenades, Heavy Pistol, DA CCW (PS 5) | same |
| 3 | 34 | 1 | **JAYTH CUTTHROATS FTO**; Red Fury, E/M Grenades, Heavy Pistol, DA CCW (PS 5) | same |
| 4 | 26 | 0 | **JAYTH CUTTHROATS FTO**; SMG, Chain Rifle, AP Mine, Disco Baller, Heavy Pistol, DA CCW (PS 5); Specialist Operative | same |
| 6 | 30 | 0 | **Pit Patrol**; SMG, Chain Rifle, E/M Grenades, Heavy Pistol, DA CCW (PS 5); includes 1 synchronized Taigha | —; chart row is specifically FTO |

### Speculo Killers

**ID 503 · AVA 2 · SK** — `MOV 10-10 | CC 22 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Martial Arts L3, Impersonation, Surprise Attack (-3), Courage, Dodge (+2.5), Regeneration, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 29 | 1 | Combi Rifle, Nanopulser, Smoke Grenades, Silenced Pistol, Monofilament CCW | — |
| 2 | 26 | 1 | Boarding Shotgun, Nanopulser, Smoke Grenades, Silenced Pistol, Monofilament CCW | — |
| 3 | 31 | 1.5 | Combi Rifle, Nanopulser, Shock Mine, Smoke Grenades, Silenced Pistol, Monofilament CCW; Minelayer | — |

### Med-Tech Obsidon Medchanoid

**ID 507 · AVA 1 · LI** — `MOV 15-10 | CC 16 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 3`. Engineer, Doctor, Deactivator, GizmoKit, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Combi Rifle, Zapper, D-Charges, Pistol, CCW | — |
| 3 | 22 | 0 | Same; Deployable Cover | — |
| 4 | 24 | 0 | Combi Rifle, Zapper, D-Charges, Armed Turret (Combi Rifle), Pistol, CCW | — |
| 5 | 25 | 0 | Combi Rifle, Zapper, D-Charges, Armed Turret (Marksman Rifle), Pistol, CCW | — |

### T-Drones

**ID 510 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3); BS Attack (Guided) | — |
| 2 | 15 | 1.5 | **T-DRONE FTO**; Missile Launcher, Flash Pulse, PARA CCW (-3) | Nox max 1; FTO only |

### Shasvastii Light Support Unit Haiduks

**ID 514 · AVA 3 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, BS Attack (Shock), Sapper, MSV2.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 21 | 0.5 | AP Marksman Rifle, Pistol, CCW; X-Visor | Haiduk Duo/Haris, 1–3 |
| 3 | 23 | 1.5 | MULTI Sniper Rifle, Pistol, CCW | same |

### The Shrouded, Shasvastii Pioneer Corps

**ID 501 · AVA 4 · SK** — `MOV 10-10 | CC 14 | BS 12 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Mimetism (-3), Infiltration, Terrain (Total), Regeneration, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 20 | 0 | Boarding Shotgun, Shock Mine, Pistol, CCW | — |
| 3 | 24 | 1.5 | MULTI Sniper Rifle, Pistol, CCW | — |
| 4 | 28 | 0.5 | Combi Rifle, Shock Mine, Pistol, CCW; Hacking Device, Hacker | — |
| 5 | 24 | 0 | Combi Rifle, Flash Pulse, Shock Mine, Pistol, CCW; Forward Observer | — |
| 6 | 24 | 0.5 | Combi Rifle, Shock Mine, Pistol, CCW; Minelayer | — |
| 8 | 21 | 0 | Boarding Shotgun, Pistol, CCW; Dazer, Minelayer | — |
| 9 | 26 | 0 | Combi Rifle, Shock Mine, Pistol, CCW; Killer Hacking Device, Hacker | — |

### Q-Drones

**ID 509 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Mimetism (-3), Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 24 | 1 | Plasma Rifle, PARA CCW (-3) | — |
| 3 | 20 | 0.5 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Slave Drones

**ID 526 · AVA 2 · REM** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3); no Order of its own.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3) | — |

### Ikadron Batroids

**ID 532 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 2`. Baggage, Repeater, Remote Presence, Courage, Discover (+3), Dodge (+2.5), Dogged.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | Light Flamethrower (+1B), Pistol, PARA CCW (-3) | — |

### Victor Messer, Autonomous Agent of Chaos

**ID 1299 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 12 | PH 10 | WIP 14 | ARM 0 | BTS 3 | W 2 | S 2`. Shasvastii, Stealth, No Cover, Technorganic, Nanoscreen, Hacking Device Plus with Trinity (PS 5) and Zero Pain upgrades.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0.5 | MULTI Rifle, Nanopulser (+1B), Cybermine, D-Charges, Breaker Pistol (PS 6), CCW; Deployable Repeater, TinBot: ECM Guided (-9), Hacker | Wildcard max 1; Shasvastii Shock only |
| 2 | 30 | 0.5 | Vulkan Shotgun, E/Mitter, Cybermine, D-Charges, Silenced Pistol (PS 6), CCW; Deployable Repeater, Minelayer (2), Hacker | same |

### Taigha Creatures

**ID 1296 · AVA 8 · WB** — `MOV 15-10 | CC 21 | BS 9 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 1`. Berserk, Dodge (+3/+5 source modifiers), Sixth Sense, Courage, No Cover, Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 6 | 0 | Viral CCW (PS 7); Irregular + Impetuous | — |

### Cadmus-Naish Agent Sheskiin

**ID 533 · AVA 1 · LI** — `MOV 15-10 | CC 24 | BS 15 | PH 15 | WIP 13 | ARM 1 | BTS 3 | W 2 | S 2`. Nanoscreen, Shasvastii, Martial Arts L4, Courage, Dodge (+5), Protheion, BS Attack (SR-2), Stealth, No Cover.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 48 | 0 | MULTI Rifle, Pulzar, D-Charges, AP Heavy Pistol, DA CCW (PS 4) | Wildcard max 1 |
| 2 | 50 | 1 | Red Fury, Pulzar, D-Charges, AP Heavy Pistol, DA CCW (PS 4) | same |
| 3 | 48 | 0 | Opt 1; Lieutenant | same |
| 4 | 50 | 0.5 | Opt 2; Lieutenant | same |

### Shasvastii Armed Imposition Detachment Gwailos

**ID 520 · AVA 1 · HI** — `MOV 10-10 | CC 14 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 9 | W 2 | S 2`. Nanoscreen, Albedo (-6), Shasvastii, Stealth, Combat Instinct, No Cover.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 44 | 1.5 | HMG, Breaker Pistol, CCW, E/M Carbine (+1B) | Shasvastii Shock required-choice max 1 |
| 3 | 39 | 1.5 | Heavy Rocket Launcher, Breaker Pistol, CCW, E/M Carbine (+1B); MSV2 | same |
| 4 | 44 | 1.5 | Opt 1; Lieutenant | same |
| 5 | 39 | 1.5 | Opt 3; Lieutenant | same |

### Aïda Swanson, Submondo Smuggler

**November 25 profile correction (overrides archived fields):** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).

**ID 1160 · AVA 1 · LI** — `MOV 10-10 | CC 19 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L2, Courage, Booty, Forward Deployment (+10), Mimetism (-3), Shasvastii, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0.5 | SMG (+1B), Viral Mine, Viral Pistol, Shock CCW (PS 7); Minelayer, Decoy (2) | — |
| 2 | 21 | 0 | **AÏDA SWANSON FTO**; SMG, Viral Mine, Viral Pistol, Shock CCW (PS 7); Minelayer | Wildcard max 1; Nox only, FTO only |

### Agent Dukash, Vashar Special Corps

**ID 1514 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 13 | PH 12 | WIP 14 | ARM 2 | BTS 3 | W 2 | S 2`. Martial Arts L1, Courage, Dodge modifiers, Specialist Operative, Stealth, Mimetism (-3), Shasvastii, Immunity (ARM).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 39 | 0 | **AGENT DUKASH FTO**; MULTI Marksman Rifle, Nanopulser, D-Charges, Viral Pistol, Viral CCW (PS 7) | Wildcard max 1; FTO only |
| 2 | 40 | 0 | MULTI Rifle, Nanopulser, Viral Pistol, Viral CCW (PS 7), D-Charges; Parachutist (Deployment Zone) | — |

### Malignos, Shasvastii Deep Incursion Corps

**ID 502 · AVA 3 · SK** — `MOV 15-5 | CC 15 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Hidden Deployment, Mimetism (-6), Infiltration, Terrain (Total), Regeneration, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 31 | 0.5 | SMG, Monofilament Mine, Silenced Pistol, CCW; Minelayer | — |
| 3 | 30 | 0 | Boarding Shotgun, Pulzar (+1B), Viral Mine, Silenced Pistol, CCW | — |
| 4 | 33 | 1.5 | MULTI Sniper Rifle, Pulzar, Silenced Pistol, CCW | — |
| 5 | 34 | 0.5 | SMG, D-Charges, Shock Mine, Silenced Pistol, CCW; Hacking Device, Hacker | — |
| 6 | 30 | 0 | SMG, Flash Pulse, D-Charges, Shock Mine, Silenced Pistol, CCW; Forward Observer | — |
| 8 | 32 | 0 | SMG, D-Charges, Shock Mine, Silenced Pistol, CCW; Killer Hacking Device, Dazer, Hacker | — |

### Shasvastii Tactical Dominance Special Wing Noctifers

**ID 516 · AVA 3 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Hidden Deployment, Mimetism (-6), Stealth, Dogged, Courage, X-Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 29 | 1 | Spitfire, Breaker Pistol, CCW | — |
| 3 | 30 | 1.5 | Missile Launcher, Assault Pistol, CCW | — |
| 6 | 31 | 1.5 | Spitfire, Breaker Pistol, CCW; Forward Deployment (+10) | — |

### M-Drones

**ID 508 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Deactivator, Repeater, Remote Presence, Triangulated Fire, Courage, Forward Observer, Terrain (Total), Sensor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | — |
| 2 | 23 | 0 | **M-DRONE FTO**; Combi Rifle, Flash Pulse, PARA CCW (-3); Nanoscreen, Tactical Awareness, No Cover | Shasvastii Shock max 2; FTO only |
| 3 | 18 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3); Tactical Awareness | — |

### Glyph Warcors, Ur Hegemony Journalists

**ID 1873 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Dodge (+3), Journalist; Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 4 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 4 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense | — |

### Shasvastii Airborne Infiltration Group Cadmus

**ID 513 · AVA 4 · LI** — Cadmus is represented by a Seed form and a Developed Shape. The source notes that MOV, CC, BS, and PH can vary depending on Morpho-Scan, and that the Seed-Cadmus profile can use only its Chest Mines and PARA CCW.

**CADMUS-SEED:** `MOV — | CC 10 | BS 1 | PH 12 | WIP — | ARM 2 | BTS 3 | W 1 | S 0`. Shasvastii, Combat Jump, Decoy (1), Surprise Attack (-3), Transmutation (Hatching); Chest Mine and PARA CCW (-6).

**Developed Shape:** `MOV 10-10 | CC 15 | BS 11 | PH 12 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Morpho-Scan, Stealth, Surprise Attack (-3), BS Attack (+1B).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1826 | 22 | 0 | Combi Rifle, Pulzar, Pistol, DA CCW (PS 6) | — |
| 1827 | 19 | 0 | Boarding Shotgun, Pulzar, Pistol, DA CCW (PS 6) | — |
| 1829 | 22 | 0 | Boarding Shotgun, Pulzar, Pistol, DA CCW (PS 6); Killer Hacking Device, Hacker | — |

### Shasvastii Tactical Monitoring Company Mentor

**ID 1292 · AVA 3 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 6 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Camouflage, Mimetism (-3), Stealth, Decoy (1), Counterintelligence.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Vulkan Shotgun, Breaker Pistol, CCW | — |
| 2 | 24 | 0 | Shock Marksman Rifle, Breaker Pistol, CCW | — |
| 3 | 25 | 0.5 | Vulkan Shotgun, Breaker Pistol, CCW; Hacking Device, Hacker | — |
| 6 | 20 | 0 | Vulkan Shotgun, Breaker Pistol, CCW; Lieutenant | — |
| 7 | 24 | 0 | Shock Marksman Rifle, Breaker Pistol, CCW; Lieutenant | — |

### Shasvastii Seed-Soldiers

**ID 512 · AVA 4 · LI** — Seed-Soldiers are represented by a Seed-Embryo form and Developed Shape. The source notes that the Seed-Embryo profile can use only its Chest Mine and PARA CCW.

**SEED-EMBRYO:** `MOV — | CC 10 | BS 1 | PH 11 | WIP — | ARM 2 | BTS 3 | W 1 | S 0`. Shasvastii, Surprise Attack (-3), Camouflage (1 Use), Forward Deployment (+20), Mimetism (-3), Transmutation (Hatching); Chest Mine and PARA CCW.

**Developed Shape:** `MOV 10-10 | CC 16 | BS 11 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Surprise Attack (-3), Shasvastii.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Boarding Shotgun, Panzerfaust, Chest Mine, Boarding Pistol, PARA CCW | — |
| 2 | 16 | 0 | Combi Rifle, Panzerfaust, Chest Mine, Pistol, PARA CCW | — |
| 3 | 17 | 0 | Combi Rifle, Panzerfaust, Flash Pulse, Chest Mine, Pistol, PARA CCW; Forward Observer | — |
| 4 | 18 | 0 | Combi Rifle, Panzerfaust, Chest Mine, Pistol, PARA CCW; MediKit, Paramedic | — |

### E-Drones

**ID 741 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. EVO Hacking Device, Remote Presence, Courage, Hacker, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0.5 | Combi Rifle, PARA CCW (-3) | — |

### Shasvastii Sabotage and Destruction Unit Caliban

**ID 528 · AVA 4 · LI** — `MOV 10-10 | CC 23 | BS 12 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Surprise Attack (-3), Forward Deployment (+20), Dodge (+5), Mimetism (-3), Protheion, Stealth, Martial Arts L3, Courage, Camouflage, Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Boarding Shotgun, D-Charges, Pistol, CCW (PS 5) | — |
| 3 | 29 | 0 | SMG, Pulzar, D-Charges, Pistol, CCW (PS 5); Chain of Command | — |
| 4 | 28 | 0 | SMG, Pulzar, D-Charges, Pistol, CCW (PS 5); Deactivator, GizmoKit, Engineer | — |
| 5 | 26 | 0 | Vulkan Shotgun, Flash Pulse (+1B), D-Charges, Pistol, CCW (PS 5); Forward Observer | — |
| 7 | 26 | 0 | SMG, Pulzar, Grenades, D-Charges, Pistol, CCW (PS 5); Specialist Operative | — |
| 8 | 36 | 1.5 | Spitfire, D-Charges, Pistol, CCW (PS 5); MSV1 | — |

### Tensho Experts

**ID 1302 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 11 | PH 11 | WIP 14 | ARM 0 | BTS 3 | W 1 | S 2`. Shasvastii, Immunity (Shock), Specialist Operative, Regeneration, Stealth, Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 14 | 0 | Boarding Shotgun, Pistol, CCW, Nanopulser | Nox max 1; source `(Nox)` |
| 4 | 16 | 0 | SMG, Pistol, CCW; Journalist | same |
| 5 | 16 | 0 | SMG, E/Mitter, Disco Baller, Pistol, CCW | same |

### Shasvastii Nox Troops

**ID 1290 · AVA Total (`255`) · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Shasvastii, Immunity (Shock), Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Zapper, Pistol, CCW | Nox 1–5 |
| 2 | 21 | 1 | HMG, Pistol, CCW | same |
| 3 | 15 | 1 | Combi Rifle, Grenade Launcher, Pistol, CCW | same |
| 4 | 19 | 1 | MULTI Sniper Rifle, Pistol, CCW | same |
| 6 | 14 | 0.5 | SMG, Zapper, Pistol, CCW; Hacking Device, Hacker | same |
| 7 | 15 | 0 | Combi Rifle, Zapper, Flash Pulse, Pistol, CCW; Forward Observer | same |
| 8 | 16 | 0 | Combi Rifle, Zapper, Pistol, CCW; MediKit, Paramedic | same |
| 10 | 14 | 0 | Combi Rifle, Zapper, Pistol, CCW; Lieutenant | same |
| 11 | 21 | 1 | MULTI Sniper Rifle, Pistol, CCW; BS Attack (Guided) | same |
| 13 | 16 | 0 | Combi Rifle, Zapper, Pistol, CCW; Commlink (+1), Specialist Operative | same |

### Oktavia Grímsdóttir, Icebreaker's Harpooner

**November 25 profile correction (overrides archived fields):** BS Attack (+1SD) replaces +1B; HRL 23 pts.

**ID 1501 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Albedo (-3), BS Attack (+1B), Courage, Combat Instinct, Dogged.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 30 | 1.5 | Missile Launcher, Contender, Heavy Pistol, CCW | Nox max 1; source `(Nox)` |
| 2 | 26 | 1.5 | Heavy Rocket Launcher, Contender, Heavy Pistol, CCW; Sixth Sense | same |

### Shasvastii Corax Hasht

**ID 537 · AVA 1 · LI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Nanoscreen, Shasvastii, Immunity (Shock), Stealth, Specialist Operative, No Wound Incapacitation, Combat Instinct, No Cover.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 1 | Red Fury, Breaker Pistol, CCW; Strategic Deployment | Wildcard max 1; Nox/Shasvastii Shock only |
| 2 | 29 | 0.5 | AP SMG, E/Mitter, AP Mine, Breaker Pistol, CCW; Strategic Deployment, Minelayer | same |
| 3 | 30 | 1 | Red Fury, Breaker Pistol, CCW | same |
| 4 | 33 | 1 | AP Spitfire, Breaker Pistol, CCW | same |

### R-Drones

**ID 511 · AVA 2 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### Shasvastii Special Armoured Corp Sphinx

**ID 524 · AVA 2 · TAG** — `MOV 15-15 | CC 20 | BS 14 | PH 15 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided (-6), BS Attack (SR-1), Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Mimetism (-6), Tactical Awareness, Terrain (Total), Climbing Plus, Remote Presence; includes a Scindron ancillary Remote.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 93 | 2 | Spitfire, Heavy Flamethrower (+1B), DA CCW (PS 5); includes Scindron | — |

**SCINDRON ancillary:** `MOV 15-10 | CC — | BS — | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Terrain (Total), Peripheral (Ancillary); no independent Order.

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/shasvastii/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

**December 11 audit:** All family rows, min/max values, required flags, profile restrictions and Wildcard comments match the pinned November 25 Army JSON. The source spells the Shock family `Shaveshii` and uses both `(Shavesii)` and `(Shaveshii)`; do not silently assume the two raw labels are identical when calculating a bonus. Aïda FTO explicitly has `(Nox)` in the current chart and counts as Nox under the matching-identity rule; the historical mixed Sheskiin example below predates this interpretation. For Corax Hasht (multi-context comment) and Victor Messer (Shock spelling mismatch), the curated guide uses guaranteed native matching pairs without relying on their disputed bonus contribution. Unqualified Sheskiin and Dukash remain unrestricted Wildcards but do not count as Nox, Shock or Haiduk. See [current curated Fireteams](../../notes/factions/Shasvastii/shasvastii-fireteams.md) for costed alternatives.

### Nox Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| NOX | 1 | 5 | — | — | `shasvastii-nox-troops` |
| TENSHO | 0 | 1 | — | (Nox) | `shasvastii-tensho-experts` |
| T-DRONE | 0 | 1 | — | FTO (Nox) | `t-drones` |
| OKTAVIA | 0 | 1 | — | (Nox) | `oktavia-grimsdottir` |
| CORAX | 0 | 1 | — | Spec-Ops | `shasvastii-corax-spec-ops` |

### Shaveshii Shock Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| JAYTH CUTTHROATS FTO | 0 | 3 | * | (Shavesii) | `jayth-cutthroats` |
| GWAILO | 0 | 1 | * | (Shavesii) | `shasvastii-gwailos` |
| M-DRONE | 0 | 2 | — | FTO | `m-drones` |

### Haiduks Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| HAIDUK | 1 | 3 | — | — | `shasvastii-haiduks` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|---:|---|---|
| SHESKIIN | 0 | 1 | — | — | `cadmus-naish-agent-sheskiin` |
| CORAX HASHT | 0 | 1 | — | (Nox, Shaveshii) | `shasvastii-corax-hasht` |
| VICTOR MESSER | 0 | 1 | — | (Shaveshii) | `victor-messer` |
| AÏDA SWANSON | 0 | 1 | — | FTO (Nox) | `aida-swanson` |
| AGENT DUKASH FTO | 0 | 1 | — | — | `agent-dukash` |

## Recommended 2–5-member Fireteam compositions (N5.3)

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Interpretation:** Team type and legality come from the canonical chart immediately above. **Fireteam Level (L1–L5)** is the maximum number of same-unit / explicitly `Counts as`-equivalent troopers, **not** automatically team size. L2 grants BS Attack (+1 SD), L3 adds Discover +3/Dodge +1, L4 adds BS +1, and L5 adds Sixth Sense; bonuses are cumulative. Totals below include **only listed member profiles** (not the rest of a 300-point army, mandatory peripheral/support purchases, or optional reinforcements). All points/SWC are N5.3 pinned roster figures; a row being recommended is not proof that it was played in a recorded game. Full profiles and source IDs are in the unit sections above. [Fireteam bonus rules](../../rules/6_Command%20and%20Fireteams/Fireteam_Bonuses.md) · [Fireteam creation/eligibility rules](../../rules/6_Command%20and%20Fireteams/Fireteams__Basic_Rules.md).

Shasvastii standard limits are **Core 1; Haris 1; Duo unlimited**. **Only Nox** provide four-/five-member Cores (Nox 1–5 required); Tensho, Oktavia and **T-Drone FTO 15/1.5** carry Nox equivalence for Level. **Shasvastii Shock** are **Duo/Haris** with Jayth **FTO** or Gwailo required-choice foundation; M-Drone **FTO 23/0** only in that family. **Haiduk** are Duo/Haris only. **Aïda FTO** is a Nox-only Wildcard; Victor Messer is Shock-only; Corax Hasht may join Nox or Shock; **Dukash FTO** is profile-restricted. No standard Shock/Haiduk 4-/5-member Core.

| Priority / composition | FT family and type | Exact profiles (each member: points/SWC) | Total points | Total SWC | FT Level | Interpretation |
|---|---|---|---:|---:|---:|---|
| **Best budget Shock Duo** (2) | Shasvastii Shock Duo | Jayth opt 1 FTO Disco Baller **21/0**; Gwailo opt 3 MSV2 HRL **39/1.5** | **60** | **1.5** | **L2** | L2 by Shock equivalence; advanced screen plus MSV2 reactive gun. |
| Haiduk overwatch Duo (2) | Haiduks Duo | Haiduk opt 2 AP marksman/X-Visor **21/0.5**; Haiduk opt 3 MULTI sniper **23/1.5** | **44** | **2** | **L2** | L2; no Core access. |
| **Best Nox budget specialist Haris** (3) | Nox Haris | Nox opt 2 HMG **21/1**; Nox opt 7 Forward Observer **15/0**; Tensho opt 5 E/Mitter + Disco **16/0** | **52** | **1** | **L3** | L3: Tensho counts as Nox. |
| Nox guided-ARO Haris (3) | Nox Haris | Nox opt 11 guided MULTI sniper **21/1**; T-Drone opt 2 FTO missile/Flash Pulse **15/1.5**; Nox opt 8 Paramedic **16/0** | **52** | **2.5** | **L3** | L3; T-Drone must be FTO, not ordinary guided T-Drone. |
| **Best shock pressure Haris** (3) | Shasvastii Shock Haris | Jayth opt 3 FTO Red Fury **34/1**; Gwailo opt 3 MSV2 HRL **39/1.5**; M-Drone opt 2 FTO Nanoscreen/TA **23/0** | **96** | **2.5** | **L2** | L2 by two Shock equivalents; specialist/repeater drone does not automatically count as Shock. |
| Shock utility Haris (3) | Shasvastii Shock Haris | Gwailo opt 1 HMG **44/1.5**; Jayth opt 1 FTO Disco Baller **21/0**; Victor Messer opt 2 Vulkan/Minelayer **30/0.5** | **95** | **2** | **L2** | L2; Victor is a Shock-context Wildcard. |
| Haiduk pure Haris (3) | Haiduks Haris | Haiduk opt 3 MULTI sniper **23/1.5**; Haiduk opt 2 AP marksman **21/0.5**; Haiduk opt 2 AP marksman **21/0.5** | **65** | **2.5** | **L3** | L3; three Haiduks, AVA permitting. |
| **Battle-report-tested family #200 — Gwailo/Jayth Haris** (3) | Shasvastii Shock Haris | Gwailo **HRL option reconstructed** **39/1.5**; Jayth FTO Red Fury **34/1**; Jayth FTO dual-chain rifle/Disco **21/0** | **94** | **2.5** | **L3** | [#200 custom Infection](../../notes/battle-reports/191-200-n5-battle-report-tactical-analysis.md#200--tohaa-vs-shasvastii-custom-german-championship-infection) confirms **Gwailo + Red Fury Jayth + dual-chain-rifle Jayth** as played Haris. **Gwailo's exact weapon was not identified**; the HRL is an explicitly hypothetical N5.3 costing choice, not a claimed historical loadout. |

### Battle-report and recorded discussion evidence

**Played Haris family:** [#200 Tohaa vs Shasvastii Infection](https://www.youtube.com/watch?v=tsVc8Xe6nSg) explicitly documents **Gwailo + two Jayth Cutthroats** as a three-model Haris. Red Fury and double-Chain-Rifle Jayth loadouts are reported; **Gwailo weapon identity is not**. The 94/2.5 L3 row is therefore a legal N5.3 reconstruction with a stated Gwailo HRL assumption, not an exact recorded list cost.

The [Shasvastii media and tournament guide](../../notes/factions/shasvastii-expeditionary-force.md) summarizes **Tactical Awareness S3E12 (2025)**, a **MetaChemistry E139 (2026) tournament-winner interview**, and other recorded Shasvastii discussions. The documented tournament testimony includes successful **Gwailo-led teams**, but does not establish the exact profiles and membership of any particular row above. Accordingly these are N5.3 **recommended constructs**, not invented battle-report exports. Legacy Jayth/Gwailo/Seed-era videos do not override current FTO permissions.


### Optional Core expansions — reference only

The following are preserved as costed legal or historical expanded examples, **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add any fourth/fifth troopers individually if justified. Expanded costs/levels below are not base costs. Actual report headcounts remain unchanged.

| Priority / composition | FT family and type | Exact profiles (each member: points/SWC) | Total points | Total SWC | FT Level | Interpretation |
|---|---|---|---:|---:|---:|---|
| Four-member Nox ARO Core (4) | Nox Core | Nox opt 4 MULTI sniper **19/1**; Nox opt 1 Combi **14/0**; Nox opt 7 Forward Observer **15/0**; Tensho opt 3 shotgun **14/0** | **62** | **1** | **L4** | L4; all count as Nox. |
| **Best full-level defensive Nox Core** (5) | Nox Core | Nox opt 2 HMG **21/1**; Nox opt 6 Hacker **14/0.5**; Nox opt 7 Forward Observer **15/0**; T-Drone opt 2 FTO missile **15/1.5**; Oktavia opt 2 HRL/Sixth Sense **26/1.5** | **91** | **4.5** | **L5** | L5; every member explicitly counts as Nox. |
| Mixed Sheskiin spearhead Core (5) | Nox Core | Nox opt 1 Combi **14/0**; Nox opt 7 Forward Observer **15/0**; Nox opt 8 Paramedic **16/0**; Aïda opt 2 FTO Minelayer **21/0**; Sheskiin opt 2 Red Fury **50/1** | **116** | **1** | **L3** | L3; five models **do not** imply L5; neither Aïda nor Sheskiin is recorded as Nox-equivalent. |

## Reverse Fireteam index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| Agent DUKASH, Vashar Special Corps | 1514 | Wildcards: 0–1; AGENT DUKASH FTO |
| AÏDA SWANSON, Submondo Smuggler | 1160 | Wildcards: 0–1; AÏDA SWANSON FTO (Nox) |
| Cadmus-Naish Agent SHESKIIN | 533 | Wildcards: 0–1; SHESKIIN |
| JAYTH CUTTHROATS, Shasvastii Independent Assault Group | 1294 | Shaveshii Shock Fireteams (DUO/ HARIS): 0–3 *; JAYTH CUTTHROATS FTO (Shavesii) |
| M-DRONES | 508 | Shaveshii Shock Fireteams (DUO/ HARIS): 0–2; M-DRONE FTO |
| OKTAVIA GRÍMSDÓTTIR, Icebreaker's Harpooner | 1501 | Nox Fireteams (HARIS/ CORE): 0–1; OKTAVIA (Nox) |
| SHASVASTII CORAX HASHT | 537 | Wildcards: 0–1; CORAX HASHT (Nox, Shaveshii) |
| SHASVASTII CORAX SPEC-OPS | 1920 | Nox Fireteams (HARIS/ CORE): 0–1; CORAX Spec-Ops |
| Shasvastii Armed Imposition Detachment GWAILOS | 520 | Shaveshii Shock Fireteams (DUO/ HARIS): 0–1 *; GWAILO (Shavesii) |
| Shasvastii Light Support Unit HAIDUKS | 514 | Haiduks Fireteams (DUO/ HARIS): 1–3; HAIDUK |
| Shasvastii Nox Troops | 1290 | Nox Fireteams (HARIS/ CORE): 1–5; NOX |
| TENSHO Experts | 1302 | Nox Fireteams (HARIS/ CORE): 0–1; TENSHO (Nox) |
| T-DRONES | 510 | Nox Fireteams (HARIS/ CORE): 0–1; T-DRONE FTO (Nox) |
| VICTOR MESSER, Autonomous Agent of Chaos | 1299 | Wildcards: 0–1; VICTOR MESSER (Shaveshii) |

## Reinforcement linkage

The pinned Shasvastii Army data links Reinforcement roster **699**. This reference deliberately keeps Reinforcement roster entries and Reinforcement-specific Fireteams separate from the standard Shasvastii chart.

## Source pinning

- Army source version: `7.26246.158`
- Army data changed on: `2026-09-03`
- Army backup commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`
- Army source blob: `3876e25145c7efba4ba35546765977fafc0b19da`
- InfinityDB commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`
- Rules baseline: N5.3 + N5 FAQ v0.1
- Verified/generated: `2026-10-15`

## Validation notes

- Standard roster count: **30 logical units**, excluding Shasvastii Corax Spec-Ops and Shasvastii Team-Ops optional modes and excluding generic mercenary-catalog entries with `factions: []`.
- Canonical Fireteam limits are Core 1, Haris 1, and unlimited Duo (`256` source sentinel).
- The source's `Shaveshii` / `Shavesii` spelling inconsistency is normalized to `Shasvastii` in prose while preserving the chart's family/context relationships.
- Jayth Cutthroats and Gwailos are a Shasvastii Shock required-choice set; the source does not mean every `required: true` row must be present simultaneously.
- Nox T-Drone access is FTO-only; Shasvastii Shock M-Drone access is FTO-only; Aïda's Nox Wildcard access is FTO-only; Agent Dukash Wildcard access is FTO-only.
- Jayth Pit Patrol is not granted Shock Fireteam access because the chart row specifically names `JAYTH CUTTHROATS FTO`.
- Seed-Soldier Seed-Embryo and Cadmus-Seed are transformation states rather than additional roster units.
- Sphinx/Scindron and Jayth Pit Patrol/Taigha are represented as parent/peripheral relationships rather than additional roster entries.
- Reinforcement roster 699 is linked but not mixed into the standard roster or Fireteam chart.

**Tactical and purchasing analysis:** [Shasvastii Expeditionary Force faction guide](../../notes/factions/shasvastii-expeditionary-force.md#n53-tactical-cross-references-battle-reports-and-purchasing-audit). This reference remains authoritative for roster, profiles, Fireteams and validation.
