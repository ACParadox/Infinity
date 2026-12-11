---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 204
sectorial_slug: invincible-army
sectorial_name: Invincible Army
parent_faction: Yu Jing
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
linked_reinforcement_id: 299
linked_reinforcement_name: Dàebàk Force
coverage: "Standard Invincible Army roster, standard loadouts, canonical main Fireteam chart, reverse Fireteam index, optional Spec-Ops/Team-Ops hooks, and linked Dàebàk Reinforcement roster/Fireteam chart."
---

# Invincible Army

## Overview and provenance

Repository-native reference for **Invincible Army** (Yu Jing sectorial, Army ID `204`) under the schema in `sectorials/REFERENCE_DESIGN.md`.

Sources used:

- Army-derived N5 snapshot `7.26246.158` from `massayoshi/infinity-army-backup`, file `n5/invincible-army/7.26246.158.json`, last changed for N5.3/ITS18 by source commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b` on 2026-09-03.
- Linked Reinforcement roster: **Dàebàk Force** (Army ID `299`), source file `n5/daebak-force/7.26246.158.json`.
- InfinityDB semantic/reference baseline pinned at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Repository rules baseline: **N5.3** plus the current N5 FAQ material tracked in this repository.

Coverage notes:

- The ordinary matched-play roster below contains **34 standard Invincible Army units** in Army roster order.
- `GUǏ FĒNG SPEC-OPS` and `YU JING TEAM-OPS` are optional-mode hooks, not ordinary matched-play roster entries.
- Soldier-of-Fortune-only entries exposed by the Army data are not part of the sectorial roster and are intentionally omitted.
- Main-sectorial and Reinforcement Fireteam charts are kept separate. Do not merge Dàebàk rows into the main Invincible Army chart.

## Roster index

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| WÈIBĪNG Yáokòng | 139 | 2 | REM | Regular | — |
| MECH-ENGINEERS (Zhanshi Gōngchéng) | 138 | 2 | LI | Regular | Zhanshi |
| Yáopú PANGGULING | 162 | 2 | REM | Regular | Wildcard (FTO only) |
| Yáoxiè LÙ DUĀN | 160 | 2 | REM | Regular | — |
| MÓWÁNG Troops | 1254 | 3 | HI | Regular | Shock |
| WARCORS | 50 | 1 | LI | Irregular | — |
| CHAĪYÌ Yáokòng | 142 | 2 | REM | Regular | — |
| Zhanshi YĪSHĒNG | 137 | 1 | LI | Regular | Zhanshi |
| Yáoxiè RUI SHI | 159 | 2 | REM | Regular | Invincible |
| YĀN HUǑ Invincibles | 128 | 4 | HI | Regular | Invincible (FTO only) |
| LÉI GŌNG | 1497 | 1 | HI | Regular | Wildcard (non-airborne options 2, 4, 5) |
| ZHANSHI | 124 | 5 | LI | Regular | Zhanshi |
| Krit KOKRAM | 1445 | 1 | HI | Regular | Forward (FTO-2); Wildcard (FTO) |
| TAI SHENG | 1263 | 1 | HI | Regular | Wildcard |
| SĀCHĀ, Xenotech Hunters | 1874 | 1 | LI | Irregular | — |
| HǍIDÀO Special Support Group | 1246 | 3 | HI | Regular | Wildcard |
| ZHĒNCHÁ | 1259 | 4 | HI | Regular | — |
| DĀOYĪNG Operative Control Unit | 1244 | 3 | MI | Regular | — |
| HÚLÁNG Shocktroopers | 1257 | 2 | HI | Regular | Forward (FTO-2); Wildcard (FTO) |
| ZÚYǑNG Invincibles | 127 | 5 | HI | Regular | Invincible |
| HAC TAO Special Unit | 131 | 1 | HI | Regular | — |
| BÌXIÉ | 1599 | 1 | HI | Regular | Zhanshi; Invincible |
| Captain QIANG GĀO | 1498 | 1 | HI | Regular | Wildcard |
| SON-BAE Yáokòng | 141 | 1 | REM | Regular | Wildcard (FTO only) |
| LIÚ XĪNG Jump Infantry | 1248 | 4 | HI | Regular | — |
| GŪIJIĂ Squadrons | 133 | 2 | TAG | Regular + Tactical Awareness | Shock |
| Chief Mech-Engineer CHUNG-HEE JEONG | 1539 | 1 | LI | Regular | Wildcard |
| SHÀNG JÍ INVINCIBLES | 150 | 5 | HI | Regular + Tactical Awareness | Invincible; Wildcard |
| HÙSÒNG Yáokòng | 140 | 3 | REM | Regular | — |
| GŪDǍN Troops | 1841 | 2 | LI | Regular | Zhanshi (FTO only) |
| QÍSHÌ, StateEmpire TAG Support Pilots | 1838 | 1 | LI | Regular | Zhanshi |
| LIBERTOS Freedom Fighters | 1275 | 1 | LI | Irregular | — |
| YÁOZĂO | 161 | 4 | REM | Peripheral | — |
| Johnny Kao | 1892 | 1 | MI | Regular | — |

### Optional-mode units

| Unit | ID | Mode | Ordinary roster? | Fireteam hook |
|---|---:|---|---|---|
| GUǏ FĒNG SPEC-OPS | 1914 | Spec-Ops | No | Zhanshi Fireteam, max 1 |
| YU JING TEAM-OPS | 1928 | Team-Ops | No | No ordinary Fireteam-chart row |

## Unit details

### WÈIBĪNG Yáokòng (Guardian Remote)

**ID 139 · AVA 2 · REM · Support Troops · Regular** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`.

Base kit: Deactivator, Repeater; Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CC Weapon (-3) | — |
| 2 | 17 | 0 | As opt 1; **Tactical Awareness** | — |

### MECH-ENGINEERS (Zhanshi Gōngchéng)

**ID 138 · AVA 2 · LI · Support Troops · Regular** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

Base kit: Deactivator, GizmoKit; Engineer.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, D-Charges, Pistol, CC Weapon | Zhanshi; counts as Zhanshi |
| 2 | 15 | 0 | As opt 1; Deployable Cover | Zhanshi; counts as Zhanshi |
| 3 | 17 | 0 | Combi Rifle, Armed Turret (Combi Rifle), Pistol, CC Weapon | Zhanshi; counts as Zhanshi |

### Yáopú PANGGULING

**ID 162 · AVA 2 · REM · Support Troops · Regular** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`.

Base kit: Baggage; Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | PARA CC Weapon (-3); Deactivator, Repeater | — |
| 2 | 14 | 0.5 | PARA CC Weapon (-3); EVO Hacking Device; Hacker | — |
| 3 | 17 | 0 | Combi Rifle, PARA CC Weapon (-3); Repeater; Total Reaction | — |
| 4 | 12 | 0 | **PANGGULING FTO** — Light Shotgun, PARA CC Weapon (-3); Repeater | Wildcard |

### Yáoxiè LÙ DUĀN

**ID 160 · AVA 2 · REM · Support Troops · Regular** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 4`.

Base kit: Holoprojector, Multispectral Visor L1; Remote Presence, Surprise Attack (-3), Courage, BS Attack (+1B).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Mk12, Heavy Flamethrower, E/M Mine, PARA CC Weapon (-3) | — |
| 2 | 20 | 0 | Thunderbolt, E/M Carbine, E/M Mine, PARA CC Weapon (-3) | — |

### MÓWÁNG Troops

**ID 1254 · AVA 3 · HI · Elite Troops · Regular** — `MOV 15-5 | CC 17 | BS 13 | PH 13 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 5`.

Base skills: Courage, Mimetism (-3), Stealth, No Wound Incapacitation, Terrain (Total), Combat Instinct.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 3 | 42 | 1.5 | Spitfire, Flammenspeer, AP Heavy Pistol, CC Weapon (PS=7) | Shock Duo |
| 5 | 44 | 1 | Red Fury, Flammenspeer, Disco Baller, AP Heavy Pistol, CC Weapon (PS=7); NCO | Shock Duo |
| 6 | 44 | 1.5 | Spitfire, Flammenspeer, AP Heavy Pistol, CC Weapon (PS=7); NCO | Shock Duo |
| 9 | 42 | 1 | Spitfire, Flammenspeer, AP Heavy Pistol, CC Weapon (PS=7); Lieutenant | Shock Duo |

### WARCORS, WAR CORRESPONDENTS

**ID 50 · AVA 1 · LI · Mercenary Troops · Irregular** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`.

Base skill: Journalist.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CC Weapon (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CC Weapon (-3); Sixth Sense | — |

### CHAĪYÌ Yáokòng (Messenger Remote)

**ID 142 · AVA 2 · REM · Support Troops · Regular** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`.

Base kit: Repeater; Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CC Weapon (-3) | — |

### Zhanshi YĪSHĒNG

**ID 137 · AVA 1 · LI · Support Troops · Regular** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

Base kit: MediKit; Doctor.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CC Weapon | Zhanshi; counts as Zhanshi |

### Yáoxiè RUI SHI

**ID 159 · AVA 2 · REM · Support Troops · Regular** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | W 1 | S 4`.

Base kit: Repeater; Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | Spitfire, PARA CC Weapon (-3); Multispectral Visor L2 | Invincible |
| 2 | 21 | 0.5 | Red Fury, Mine Dispenser (Shock), PARA CC Weapon (-3); Multispectral Visor L1 | Invincible |

### YĀN HUǑ Invincibles, Fire Support Heavy Regiment

**ID 128 · AVA 4 · HI · Line Troops · Regular** — `MOV 10-10 | CC 18 | BS 14 | PH 13 | WIP 13 | ARM 5 | BTS 3 | W 2 | S 5`.

Base skills: Immunity (ARM), Warhorse, Religious Troop.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 45 | 1.5 | **YĀN HUǑ FTO** — MULTI HMG, Heavy Pistol, CC Weapon (PS=7) | Invincible |
| 2 | 47 | 1.5 | HRMC, Heavy Pistol, CC Weapon (PS=7) | — |
| 3 | 41 | 1.5 | **YĀN HUǑ FTO** — Missile Launcher (+1B), Mine Dispenser (Shock), Heavy Pistol, CC Weapon (PS=7) | Invincible |
| 4 | 42 | 1.5 | Missile Launcher, Heavy Pistol, CC Weapon (PS=7); Neurocinetics (+1B) | — |

### LÉI GŌNG, Invincibles Lord of Thunder

**ID 1497 · AVA 1 · HI · Character · Regular** — `MOV 15-5 | CC 18 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 1 | S 2`.

Base kit: Albedo (-6), Multispectral Visor L1; Courage, Immunity (ARM), No Wound Incapacitation, Super-Jump (source carries both Jet Propulsion and 7.5-distance modifiers).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 32 | 0 | AP Submachine Gun, E/Mitter, Zapper, Breaker Pistol, CC Weapon; Parachutist | — (Airborne Deployment prohibits Fireteam membership) |
| 2 | 34 | 0 | **FTO** — MULTI Marksman Rifle, Zapper, Blitzen, Breaker Pistol, CC Weapon | Wildcard; counts as Invincible |
| 4 | 29 | 0 | **FTO** — AP Submachine Gun, E/Mitter, Zapper, Breaker Pistol, CC Weapon | Wildcard; counts as Invincible |
| 5 | 34 | 0 | **FTO** — as opt 4; Chain of Command | Wildcard; counts as Invincible |

### ZHANSHI

**ID 124 · AVA 5 · LI · Line Troops · Regular** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CC Weapon | Zhanshi |
| 2 | 18 | 1 | HMG, Pistol, CC Weapon | Zhanshi |
| 4 | 16 | 1 | MULTI Sniper Rifle, Pistol, CC Weapon | Zhanshi |
| 5 | 15 | 1.5 | Missile Launcher, Pistol, CC Weapon | Zhanshi |
| 6 | 15 | 0.5 | Combi Rifle, Pistol, CC Weapon; Hacking Device; Hacker | Zhanshi |
| 8 | 11 | 0 | Combi Rifle, Flash Pulse, Pistol, CC Weapon; Forward Observer | Zhanshi |
| 9 | 12 | 0 | Combi Rifle, Pistol, CC Weapon; MediKit; Paramedic | Zhanshi |
| 10 | 10 | 0 | Combi Rifle, Pistol, CC Weapon; Lieutenant | Zhanshi |
| 11 | 12 | 0 | Combi Rifle, Pistol, CC Weapon; Commlink (+1); Specialist Operative | Zhanshi |

### Krit KOKRAM, Zúyŏng Invincibles Specialist

**ID 1445 · AVA 1 · HI · Character · Regular** — `MOV 15-5 | CC 19 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 2 | S 2`.

Base kit: Deactivator, GizmoKit; Courage, Dodge (+5), Engineer, NCO.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 37 | 0 | **KOKRAM FTO-2** — Heavy Shotgun, E/Mitter, Chain-colt, E/M Mine, Heavy Pistol (+1B), CC Weapon; Deployable Repeater, Forward Deployment (+20), Minelayer | Forward; Wildcard; counts as Invincible in Wildcard role |
| 2 | 35 | 0 | **KOKRAM FTO** — MULTI Rifle (PS=6), Chain-colt, D-Charges, Heavy Pistol (+1B), CC Weapon | Wildcard; counts as Invincible |
| 3 | 40 | 1.5 | **KOKRAM FTO** — Feuerbach, Chain-colt, D-Charges, Heavy Pistol (+1B), CC Weapon | Wildcard; counts as Invincible |

### TAI SHENG, Zúyŏng Invincibles NCO

**ID 1263 · AVA 1 · HI · Character · Regular** — `MOV 15-5 | CC 18 | BS 14 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 2 | S 2`.

Base skills: Courage, Dodge (+5), Forward Observer, NCO, Warhorse, Sixth Sense.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 37 | 0 | Breaker Combi Rifle (+1B), Chain-colt, Flash Pulse, Heavy Pistol, CC Weapon; TinBot Firewall (-6) | Wildcard; counts as Invincible |
| 2 | 33 | 0 | Thunderbolt (+1B), Chain-colt, Flash Pulse, Heavy Pistol, CC Weapon | Wildcard; counts as Invincible |
| 3 | 40 | 0 | As opt 1; Chain of Command | Wildcard; counts as Invincible |
| 4 | 36 | 0 | As opt 2; Chain of Command | Wildcard; counts as Invincible |

### SĀCHĀ, Xenotech Hunters

**ID 1874 · AVA 1 · LI · Mercenary Troops · Irregular** — `MOV 10-10 | CC 17 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`.

Base skills: Forward Deployment (+10), Booty, Terrain (Total), Climbing Plus, Specialist Operative.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 6 | 0 | Flash Pulse, E/M Grenades (+1B), Stun Pistol (+1B), CC Weapon | — |

### HǍIDÀO Special Support Group

**ID 1246 · AVA 3 · HI · Spec. Trained Troops · Regular** — `MOV 10-10 | CC 18 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`.

Base skills: Courage, Immunity (Shock), No Wound Incapacitation, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 2 | 24 | 1 | Red Fury, Breaker Pistol, CC Weapon | Wildcard |
| 3 | 24 | 0 | Combi Rifle, D-Charges, Breaker Pistol, CC Weapon; Chain of Command | Wildcard |
| 4 | 22 | 0 | Boarding Shotgun (+1B), Pitcher, D-Charges, Breaker Pistol, CC Weapon; Killer Hacking Device; Hacker | Wildcard |
| 5 | 25 | 0 | MULTI Rifle, D-Charges, Breaker Pistol, CC Weapon; Deactivator, GizmoKit; Engineer | Wildcard |
| 6 | 29 | 1.5 | MULTI Sniper Rifle, Breaker Pistol, CC Weapon; Multispectral Visor L2 | Wildcard |

### ZHĒNCHÁ, Armored Reconnaissance Regiment

**ID 1259 · AVA 4 · HI · Spec. Trained Troops · Regular** — `MOV 10-10 | CC 16 | BS 12 | PH 13 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`.

Base skills: Surprise Attack (-3), Camouflage, Courage, Infiltration, Immunity (Shock), Mimetism (-3), Stealth, Terrain (Total), Climbing Plus, No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 30 | 0 | Boarding Shotgun, Flash Pulse, D-Charges, Silenced Pistol, CC Weapon; Forward Observer | — |
| 2 | 31 | 0 | Submachine Gun, Panzerfaust, Flash Pulse, Shock Mine, Silenced Pistol, CC Weapon; Forward Observer | — |
| 3 | 31 | 0 | Submachine Gun, Panzerfaust, Flash Pulse, Silenced Pistol, CC Weapon; Deployable Repeater; Forward Observer | — |
| 4 | 34 | 0.5 | Boarding Shotgun, D-Charges, Silenced Pistol, CC Weapon; Hacking Device (Upgrade: Trinity); Hacker | — |
| 5 | 32 | 0.5 | Submachine Gun, Panzerfaust, Shock Mine, Silenced Pistol, CC Weapon; Minelayer (2) | — |

### DĀOYĪNG Operative Control Unit

**ID 1244 · AVA 3 · MI · Spec. Trained Troops · Regular** — `MOV 10-10 | CC 17 | BS 12 | PH 11 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`.

Base skills: Surprise Attack (-3), Camouflage, Immunity (Shock), Mimetism (-3), Stealth.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Boarding Shotgun, Breaker Pistol, CC Weapon | — |
| 2 | 24 | 0.5 | As opt 1; Hacking Device; Hacker | — |
| 3 | 30 | 1.5 | MULTI Sniper Rifle, Shock Mine, Breaker Pistol, CC Weapon; Minelayer | — |
| 4 | 23 | 0 | Boarding Shotgun, Breaker Pistol, CC Weapon; Lieutenant (+1 Order) | — |
| 6 | 28 | 0 | As opt 4; Hacking Device; Hacker | — |
| 7 | 34 | 1 | MULTI Sniper Rifle, Shock Mine, Breaker Pistol, CC Weapon; Lieutenant (+1 Order), Minelayer | — |

### HÚLÁNG Shocktroopers

**ID 1257 · AVA 2 · HI · Veteran Troops · Regular** — `MOV 15-5 | CC 22 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`.

Base skills: Martial Arts L2, Courage, Dodge (+5), Immunity (Shock), Mimetism (-6), Specialist Operative, Stealth, No Wound Incapacitation, Berserk, Combat Instinct.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 38 | 0.5 | **HÚLÁNG FTO-2** — Combi Rifle (+1B), Light Flamethrower, D-Charges, AP Mine, Pistol, Monofilament CC Weapon; Forward Deployment (+20), Minelayer | Forward; Wildcard |
| 2 | 38 | 0 | **HÚLÁNG FTO-2** — Submachine Gun, E/Mitter, D-Charges, CrazyKoala, Pistol, Monofilament CC Weapon; Forward Deployment (+20), Minelayer | Forward; Wildcard |
| 3 | 31 | 0 | **HÚLÁNG FTO** — Submachine Gun, E/Mitter, D-Charges, Disco Baller, Pistol, Monofilament CC Weapon | Wildcard |
| 4 | 33 | 0 | **HÚLÁNG FTO** — Combi Rifle (+1B), Light Flamethrower, D-Charges, Pistol, Monofilament CC Weapon | Wildcard |

### ZÚYǑNG Invincibles, Terra-Cotta Soldiers

**ID 127 · AVA 5 · HI · Line Troops · Regular** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 2 | S 2`.

Base skills: Dodge (+2.5 distance), Number 2.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 2 | 26 | 0 | MULTI Rifle, Breaker Pistol (+1B), CC Weapon; TinBot Firewall (-6) | Invincible; counts as Invincible |
| 3 | 30 | 1.5 | HMG, Breaker Pistol (+1B), CC Weapon | Invincible; counts as Invincible |
| 4 | 22 | 0 | Boarding Shotgun, E/Mitter, Breaker Pistol (+1B), CC Weapon | Invincible; counts as Invincible |
| 5 | 24 | 0 | MULTI Rifle, Breaker Pistol (+1B), CC Weapon | Invincible; counts as Invincible |
| 6 | 31 | 1.5 | Missile Launcher, Light Shotgun, Breaker Pistol (+1B), CC Weapon | Invincible; counts as Invincible |
| 8 | 27 | 0 | Combi Rifle, Breaker Pistol (+1B), CC Weapon; TinBot Firewall (-6); Tactical Awareness | Invincible; counts as Invincible |
| 11 | 26 | 0 | MULTI Rifle, Breaker Pistol (+1B), CC Weapon; MediKit; Paramedic | Invincible; counts as Invincible |
| 12 | 33 | 1.5 | HMG, Breaker Pistol (+1B), CC Weapon; Tactical Awareness | Invincible; counts as Invincible |

### HAC TAO Special Unit

**ID 131 · AVA 1 · HI · Elite Troops · Regular** — `MOV 15-5 | CC 19 | BS 14 | PH 14 | WIP 14 | ARM 5 | BTS 6 | W 2 | S 2`.

Base skills: Surprise Attack (-3), Camouflage, Hidden Deployment, Dodge (+2.5 distance), Mimetism (-6), Stealth.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 4 | 60 | 1.5 | Missile Launcher (+1B), Nanopulser, Pistol, Shock CC Weapon (PS=6) | — |
| 5 | 58 | 0.5 | MULTI Rifle (PS=6), Nanopulser, Pistol, Shock CC Weapon (PS=6); Hacking Device (Upgrade: Trinity); Hacker | — |
| 7 | 59 | 1.5 | HMG, Nanopulser, Pistol, Shock CC Weapon (PS=6); NCO | — |

### BÌXIÉ, The Jade Champion

**ID 1599 · AVA 1 · HI · Character · Regular** — `MOV 15-5 | CC 22 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 2`.

Base kit: Multispectral Visor L1; Martial Arts L3, Courage, Dodge (source carries both +6 and +5-distance modifiers), Forward Observer, Stealth, NCO, Super-Jump, Climbing Plus.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 41 | 0 | MULTI Rifle, Zapper, Flash Pulse, Pistol, E/M CC Weapon (PS=6) | Zhanshi; Invincible (counts as Invincible there) |

### Captain QIANG GĀO, Invincibles Officer

**ID 1498 · AVA 1 · HI · Character · Regular** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 14 | ARM 5 | BTS 6 | W 2 | S 2`.

Base kit: ECM: Hacker (-3); BS Attack (-3), Dodge (+2.5 distance), Warhorse, Immunity (IMM-B).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 48 | 1.5 | HMG, Nanopulser, Breaker Pistol (+1B), CC Weapon | Wildcard; counts as Invincible |
| 2 | 48 | 1 | As opt 1; Lieutenant | Wildcard; counts as Invincible |

### SON-BAE Yáokòng

**ID 141 · AVA 1 · REM · Support Troops · Regular** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`.

Base skills: Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CC Weapon (-3); BS Attack (Guided) | — |
| 2 | 19 | 1.5 | **Yáokòng SON-BAE FTO** — Missile Launcher (+1B), PARA CC Weapon (-3) | Wildcard |

### LIÚ XĪNG Jump Infantry

**ID 1248 · AVA 4 · HI · Veteran Troops · Regular** — `MOV 15-5 | CC 19 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`.

Base skills: Courage, Dodge (+5), Immunity (Shock), Combat Jump (Explosion), Combat Jump (PH=14), Parachutist, No Wound Incapacitation, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0 | Boarding Shotgun, Boarding Pistol, CC Weapon | — |
| 2 | 33 | 1.5 | Spitfire, Boarding Pistol, CC Weapon | — |
| 3 | 30 | 0 | MULTI Rifle, D-Charges, Boarding Pistol, CC Weapon; Specialist Operative | — |
| 4 | 30 | 0.5 | Boarding Shotgun, Boarding Pistol, CC Weapon; Hacking Device (Firewall -6); Hacker | — |

### GŪIJIĂ Squadrons

**ID 133 · AVA 2 · TAG · Mechanized Troops · Regular + Tactical Awareness** — `MOV 15-10 | CC 22 | BS 14 | PH 16 | WIP 13 | ARM 8 | BTS 6 | STR 3 | S 7`.

Base kit: ECM: Guided (-6); Martial Arts L2, Courage, Dodge (PH=11), Tactical Awareness, Super-Jump, GizmoKit (PH=11), BS Attack (SR-1). Includes a SHÀNGDIÀO Ancillary Remote Unit.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 77 | 1.5 | MULTI HMG, Heavy Flamethrower, DA CC Weapon (PS=3) | Shock Duo |
| 2 | 77 | 2 | As opt 1; Lieutenant | Shock Duo |

### Chief Mech-Engineer CHUNG-HEE JEONG

**ID 1539 · AVA 1 · LI · Character · Regular** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`.

Base kit: Deactivator, GizmoKit, Repeater; BS Attack (+1B), Dodge (+2.5 distance), Immunity (Shock), Engineer (ReRoll -3).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0 | Combi Rifle (AP), E/Mitter, D-Charges, Armed Turret (AP Marksman Rifle), Pistol, CC Weapon | Wildcard; counts as Zhanshi |
| 2 | 27 | 0 | K1 Combi Rifle, AP Mine (PS=5), D-Charges, Pistol, CC Weapon | Wildcard; counts as Zhanshi |

### SHÀNG JÍ INVINCIBLES

**ID 150 · AVA 5 · HI · Line Troops · Regular + Tactical Awareness** — `MOV 15-5 | CC 19 | BS 13 | PH 14 | WIP 13 | ARM 4 | BTS 6 | W 2 | S 2`.

Base skills: BS Attack (Shock), Dodge (+5), Number 2, Terrain (Total), Tactical Awareness, Jump (7.5 distance).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 2 | 37 | 0 | MULTI Rifle, Boarding Pistol, AP CC Weapon (PS=6); TinBot Firewall (-6) | Invincible; Wildcard; counts as Invincible |
| 7 | 40 | 0.5 | MULTI Rifle, Flash Pulse, D-Charges, Boarding Pistol, AP CC Weapon (PS=6); Hacking Device; Hacker | Invincible; Wildcard; counts as Invincible |
| 10 | 36 | 0 | MULTI Rifle, Flash Pulse, Boarding Pistol, AP CC Weapon (PS=6); Forward Observer | Invincible; Wildcard; counts as Invincible |
| 11 | 45 | 1.5 | AP HMG, Boarding Pistol, AP CC Weapon (PS=6); TinBot Firewall (-6) | Invincible; Wildcard; counts as Invincible |
| 13 | 34 | 1.5 | Heavy Rocket Launcher, Light Shotgun, Boarding Pistol, AP CC Weapon (PS=6) | Invincible; Wildcard; counts as Invincible |
| 16 | 45 | 1 | AP HMG, Boarding Pistol, AP CC Weapon (PS=6); TinBot Firewall (-6); Lieutenant | Invincible; Wildcard; counts as Invincible |

### HÙSÒNG Yáokòng (Escort Remote)

**ID 140 · AVA 3 · REM · Support Troops · Regular** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`.

Base kit: 360º Visor; Remote Presence, Courage, Total Reaction.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CC Weapon (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CC Weapon (-3) | — |

### GŪDǍN Troops

**ID 1841 · AVA 2 · LI · Garrison Troops · Regular** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`.

Base skills: Warhorse, Terrain (Mountain).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | **GŪDǍN FTO** — Light Shotgun, Heavy Flamethrower, Pistol, CC Weapon | Zhanshi; counts as Zhanshi |
| 2 | 11 | 0 | **GŪDǍN FTO** — Submachine Gun, Zapper, Pistol, CC Weapon | Zhanshi; counts as Zhanshi |
| 3 | 13 | 0 | Light Shotgun, Heavy Flamethrower, Shock Mine, Pistol, CC Weapon; Camouflage (1 Use), Forward Deployment (+10) | — |
| 4 | 12 | 0 | Submachine Gun, Zapper, Shock Mine, Pistol, CC Weapon; Camouflage (1 Use), Forward Deployment (+10) | — |

### QÍSHÌ, StateEmpire TAG Support Pilots

**ID 1838 · AVA 1 · LI · Support Troops · Regular** — `MOV 10-10 | CC 21 | BS 11 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`.

Base skills: Courage, Specialist Operative, Stealth, TAGCom (Dodge PH+3; GizmoKit PH+1).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | **GŪIJIĂ PILOT** — Submachine Gun, Pistol, Shock CC Weapon (PS=7); GizmoKit; Martial Arts L1 | Zhanshi; counts as Zhanshi |

### LIBERTOS Freedom Fighters

**ID 1275 · AVA 1 · LI · Mercenary Troops · Irregular** — `MOV 10-10 | CC 16 | BS 11 | PH 11 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`.

Base skills: Camouflage (1 Use), Courage, Forward Deployment (+20), Dodge (+3 and +2.5-distance modifiers in source), Terrain (Aquatic), Dogged, Frenzy.

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Submachine Gun, Chain-colt, Pistol, CC Weapon | — |
| 4 | 8 | 1 | Light Shotgun, Shock Mine, Pistol, CC Weapon; Minelayer | — |

### YÁOZĂO

**ID 161 · AVA 4 · REM · Support Troops · Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`.

Base skills: Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CC Weapon (-3); `minis: 0`, no independent Order | — |

### Johnny Kao, Optimate and Technomancer Master

**ID 1892 · AVA 1 · MI · Character · Regular** — `MOV 15-5 | CC 18 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 2 | S 2`.

Base kit: Cube 2.0, Non Hackable; Deactivator (ReRoll), GizmoKit (+1B), X Visor; Engineer (ReRoll), Mimetism (-3).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 36 | 0 | Plasma Carbine, Zapper, Monofilament Mine, D-Charges, MULTI Pistol, CC Weapon | — |
| 2 | 40 | 0 | MULTI Rifle, Zapper, Drop Bears (ARM=0), D-Charges, MULTI Pistol, CC Weapon | — |
| 3 | 42 | 0 | MULTI Rifle, Zapper, Monofilament Mine, D-Charges, Armed Turret (Plasma Carbine), MULTI Pistol, CC Weapon | — |

## Fireteams

This section is **canonical** for the main Invincible Army Fireteam chart. The Unit → Fireteam index below is derivative.

**November verification (2026-12-11):** The Army-derived [November 25 snapshot `7.26329.478`](https://github.com/massayoshi/infinity-army-backup/blob/main/n5/invincible-army/7.26329.478.json) has a structurally identical `fireteamChart` to `7.26246.158`. The September source baseline is retained for the full roster and Reinforcements; comparison by unit ID found only a Gūijiă ancillary-peripheral ID change among standard units (327 → 284), with no change to its points or SWC. No membership/type/maxima changes are needed. Raw required flags are retained, with their official alternative-choice meaning clarified below. See [curated Fireteams](../../notes/factions/IA/invincible-army-fireteams.md).

### Chart limits

| Type | Raw source | Meaning |
|---|---:|---|
| Core | 1 | Maximum 1 |
| Haris | 1 | Maximum 1 |
| Duo | 256 | InfinityDB-normalized meaning: unlimited |

### Zhanshi Fireteams

**Types:** Haris, Core.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| ZHANSHI | 1 | 5 | No | — | All |
| GŪDǍN FTO | 0 | 2 | No | Zhanshi | Options 1, 2 only |
| Zhanshi YĪSHĒNG | 0 | 1 | No | Zhanshi | All |
| MECH-ENGINEER | 0 | 1 | No | Zhanshi | All |
| BÌXIÉ | 0 | 1 | No | — | All |
| QÍSHÌ | 0 | 1 | No | Zhanshi | All |
| GUǏ FĒNG | 0 | 1 | No | — | Spec-Ops mode only |

### Invincible Fireteams

**Types:** Duo, Haris, Core.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| ZÚYǑNG | 0 | 5 | **Yes** | Invincible | All |
| SHÀNG JÍ | 0 | 5 | **Yes** | Invincible | All |
| YĀN HUǑ FTO | 0 | 2 | No | — | Options 1, 3 only |
| BÌXIÉ | 0 | 1 | No | Invincible | All |
| RUI SHI | 0 | 1 | No | — | All |

Both ZÚYǑNG and SHÀNG JÍ have raw `required: true, min: 0`. Per the official [Fireteams Chart](https://infinitythewiki.com/Fireteams_Chart) point 5, at least **one actual ZÚYǑNG or SHÀNG JÍ** is required, not one of each. Counts-as Wildcards alone do not satisfy this condition.

### Shock Fireteams

**Type:** Duo.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| MÓWÁNG | 0 | 2 | **Yes** | — | All |
| GŪIJIĂ | 0 | 2 | **Yes** | — | All |

Both rows have raw `required: true, min: 0`; at least **one MÓWÁNG or GŪIJIĂ** is required. A same-unit Duo is permitted within AVA and chart maxima. GŪIJIĂ cannot remain linked with an active deployed Ancillary Peripheral; see [Peripheral](https://infinitythewiki.com/Peripheral).

### Forward Fireteams

**Type:** Duo.  
**Special restriction:** `No Wildcards Special Fireteam`.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| HÚLÁNG FTO-2 | 1 | 2 | No | — | Options 1, 2 only |
| KOKRAM FTO-2 | 0 | 1 | No | — | Option 1 only |

Wildcards cannot be added to this special Fireteam.

### Wildcards

| Member | Max | Counts as | Profile restriction |
|---|---:|---|---|
| HǍIDÀO | 3 | — | All |
| SHÀNG JÍ | 2 | Invincible | All |
| HÚLÁNG | 2 | — | FTO / FTO-2 options 1–4 |
| SON-BAE Yaókòng | 1 | — | FTO option 2 only |
| PANGGULING | 1 | — | FTO option 4 only |
| TAI SHENG | 1 | Invincible | All |
| KOKRAM | 1 | Invincible | FTO / FTO-2 options 1–3 |
| CHIEF JEONG | 1 | Zhanshi | All |
| QIANG GĀO | 1 | Invincible | All |
| LÉI GŌNG | 1 | Invincible | Options 2, 4, 5; option 1 is Parachutist and excluded by general FT rules |

Wildcard status does not remove a Fireteam's native minimum, required-choice, type, or profile restrictions. Parenthetical Army-chart comments such as `(Invincible)` and `(Zhanshi)` are preserved here as Counts-as/equivalence labels.


## Fireteam composition examples — exact 2–5 models, points, SWC and Levels

**Composition review:** 2026-11-19. Curated **standard main-force N5.3** designs using this file's pinned IA options. *Level* means the count of same-unit / chart-equivalent members, **not** the physical count: `Invincible`-equivalent members can reach L5, whereas Hǎidào/KHD and Rui Shi are useful mismatched additions. A 2-model Duo is not automatically L2. [Official Fireteam levels](https://infinitythewiki.com/Fireteam_Bonuses) and [N5.3 chart restrictions](https://infinitythewiki.com/Fireteams_Chart).

| Fireteam / physical size | Composition: exact pinned profiles (each pts/SWC) | Total pts / SWC | FT Level | Value / matched-unit logic | Evidence status |
|---|---|---:|:---:|---|---|
| Invincible Duo (2) · **Priority · 2-W attack/specialist** | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Shàng Jí Hacker (opt 7) **40/0.5** | **73 / 2** | **L2** | Both count as Invincible; cheap compared with a 5-body HI Core | Design candidate (not a confirmed played link) |
| Shock Duo (2) · Heavy TAG attack | Mówáng NCO Red Fury/Disco (opt 5) **44/1** + Gūijiă MULTI HMG (opt 1) **77/1.5** | **121 / 2.5** | **L1** | Two different unit types; both raw required-choice rows represented | Design candidate (not a confirmed played link) |
| Forward Duo (2) · **Priority · forward E/M and repair** | Húláng FTO-2 SMG/E-Mitter/Minelayer (opt 2) **38/0** + Krit Kokram FTO-2 Heavy Shotgun/Repeater (opt 1) **37/0** | **75 / 0** | **L1** | Special Forward-only Duo; **no Wildcards**; FTO-2 required | Design candidate (not a confirmed played link) |
| Forward Duo (2) · Max-efficiency same-unit | Húláng FTO-2 SMG/E-Mitter (opt 2) **38/0** + Húláng FTO-2 Combi Rifle/Minelayer (opt 1) **38/0.5** | **76 / 0.5** | **L2** | Two Húláng; both FTO-2; does not import their normal FTO versions | Design candidate (not a confirmed played link) |
| Zhanshi Haris (3) · **Priority · cheap medical ARO** | Zhanshi Missile Launcher (opt 5) **15/1.5** + Zhanshi Forward Observer (opt 8) **11/0** + Zhanshi Yīshēng Doctor (opt 1) **14/0** | **40 / 1.5** | **L3** | All three count as Zhanshi; keeps Core slot free | Design candidate (not a confirmed played link) |
| Zhanshi Haris (3) · **Played MSV2 sniper variant** | Hǎidào MSV2 MULTI Sniper (opt 6) **29/1.5** + Zhanshi Yīshēng Doctor (opt 1) **14/0** + Zhanshi Combi Rifle (opt 1) **10/0** | **53 / 1.5** | **L2** | 3 physical members, **L2** Zhanshi rather than L3 | [BR #212](../../notes/battle-reports/211-220-n5-battle-report-tactical-analysis.md#L59); declared Haris |
| Invincible Haris (3) · **Priority · three HI order engine** | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Shàng Jí Hacker (opt 7) **40/0.5** + Tai Sheng TinBot (-6) (opt 1) **37/0** | **110 / 2** | **L3** | All count as Invincible; network and NCO utility | Design candidate (not a confirmed played link) |
| Invincible Haris (3) · Firewall plus Pitcher | Zúyǒng MULTI Rifle/TinBot (-6) (opt 2) **26/0** + Shàng Jí AP HMG/TinBot (-6) (opt 11) **45/1.5** + Hǎidào KHD/Pitcher (opt 4) **22/0** | **93 / 1.5** | **L2** | 2 count as Invincible; Hǎidào is useful but does not add an Invincible Level | [BR #68](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md#L243); similar played Krit/Hǎidào/Zúyǒng, not this exact loadout |
| Zhanshi Core (4) · Economy four-body ARO | Zhanshi Missile Launcher (opt 5) **15/1.5** + Zhanshi Forward Observer (opt 8) **11/0** + Zhanshi Yīshēng Doctor (opt 1) **14/0** + Gūdǎn FTO HFT (opt 1) **11/0** | **51 / 1.5** | **L4** | Gūdǎn FTO and Doctor count as Zhanshi; one actual Zhanshi required | Design candidate (not a confirmed played link) |
| Invincible Core (4) · **Priority · 4-body protected cyber** | Shàng Jí AP HMG/TinBot (-6) (opt 11) **45/1.5** + Zúyǒng MULTI Rifle/TinBot (-6) (opt 2) **26/0** + Bìxié MULTI Rifle (opt 1) **41/0** + Hǎidào KHD/Pitcher (opt 4) **22/0** | **134 / 1.5** | **L3** | 3 Invincible-equivalent troopers plus a non-counting KHD; protected dual role | Design candidate (not a confirmed played link) |
| Invincible Core (4) · **Played 4-body firepower archetype** | Shàng Jí HRL (opt 13) **34/1.5** + Shàng Jí AP HMG (opt 11) **45/1.5** + Bìxié MULTI Rifle (opt 1) **41/0** + Rui Shi Red Fury/Mine Dispenser (opt 2) **21/0.5** | **141 / 3.5** | **L3** | 3 members count as Invincible; Rui Shi adds a separate visor/attack gun | [BR #60](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md#L314); historical played four; valid under the alternative required-choice rule; historical loadouts remain reconstructed |
| Zhanshi Core (5) · **Priority · Level-5 cheap coverage** | Zhanshi Missile Launcher (opt 5) **15/1.5** + Zhanshi Forward Observer (opt 8) **11/0** + Zhanshi Yīshēng Doctor (opt 1) **14/0** + Gūdǎn FTO HFT (opt 1) **11/0** + Chief Jeong K1 Combi (opt 2) **27/0** | **78 / 1.5** | **L5** | All five are Zhanshi-equivalent; cheap Sixth Sense/ARO+Doctor support | Design candidate (not a confirmed played link) |
| Invincible Core (5) · **Priority · Level-5 assault** | Shàng Jí AP HMG/TinBot (-6) (opt 11) **45/1.5** + Zúyǒng MULTI Rifle/TinBot (-6) (opt 2) **26/0** + Zúyǒng Paramedic (opt 11) **26/0** + Tai Sheng Thunderbolt (+1B) (opt 2) **33/0** + Léi Gōng FTO AP SMG (opt 4) **29/0** | **159 / 1.5** | **L5** | All five count as Invincible; no Hǎidào Pitcher, so plan independent hacking coverage | Design candidate (not a confirmed played link) |
| Invincible Core (5) · **Priority · Level-4 cyber compromise** | Shàng Jí AP HMG/TinBot (-6) (opt 11) **45/1.5** + Zúyǒng MULTI Rifle/TinBot (-6) (opt 2) **26/0** + Zúyǒng Paramedic (opt 11) **26/0** + Tai Sheng Thunderbolt (+1B) (opt 2) **33/0** + Hǎidào KHD/Pitcher (opt 4) **22/0** | **152 / 1.5** | **L4** | Four Invincible-equivalents plus KHD; trades Sixth Sense for network and anti-hacking | Design candidate (not a confirmed played link) |

**Creation rules:** one Core and one Haris; Duos unlimited where a named Duo family is legal. **Zhanshi** requires one actual Zhanshi. **Invincible** requires at least one actual Zúyǒng or Shàng Jí; **Shock** requires at least one Mówáng or Gūijiă. **Forward** requires Húláng FTO-2, may include Kokram FTO-2, and forbids Wildcards. FTO-2 also qualifies for a generic FTO Wildcard entry, but the reverse is not true. Non-FTO Son-Bae/Pangguling and airborne Léi Gōng cannot link. Bìxié, Tai Sheng, Léi Gōng and Qiang Gāo count as Invincible in the Invincible family; Hǎidào and Rui Shi do not. The earlier four- and five-member examples are reference/optional expansions, not the default three-member Core recommendation.

**Played/report references:** [BR #60](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md#L314) (4-link), [BR #68](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md#L243) (two 3-links), [BR #103](../../notes/battle-reports/101-110-n5-battle-report-tactical-analysis.md#L77) (Haris), [BR #100](../../notes/battle-reports/091-100-n5-battle-report-tactical-analysis.md#L299) (starting five/reform; questionable residual Core), and [BR #212](../../notes/battle-reports/211-220-n5-battle-report-tactical-analysis.md#L59) (Zhanshi/Hǎidào Haris). The [Tactical Awareness Invincible Army N5 review](https://www.youtube.com/watch?v=24Gy5xl7Slk) supplies list-building/roster context, **not independent proof** a particular 2026 Fireteam started on-table. Its narrated double-Hǎidào/TinBot shell must not override current creation restrictions. [Tactical analysis](../../notes/factions/invincible-army.md#battle-report-informed-army-lists-and-fireteam-ideas-n5-reports-001241).

## Unit → Fireteam access index

| Unit | Access |
|---|---|
| WÈIBĪNG Yáokòng | — |
| MECH-ENGINEER | Zhanshi (max 1; counts as Zhanshi) |
| PANGGULING | Wildcard (max 1; option 4 FTO only) |
| LÙ DUĀN | — |
| MÓWÁNG | Shock Duo (source-required row) |
| WARCOR | — |
| CHAĪYÌ | — |
| Zhanshi YĪSHĒNG | Zhanshi (max 1; counts as Zhanshi) |
| RUI SHI | Invincible (max 1) |
| YĀN HUǑ | Invincible (max 2; FTO opts 1,3 only) |
| LÉI GŌNG | Wildcard (max 1; options 2, 4, 5 only; counts as Invincible) |
| ZHANSHI | Zhanshi (min 1, max 5) |
| Krit KOKRAM | Forward Duo (FTO-2 opt 1); Wildcard (max 1 FTO; counts as Invincible) |
| TAI SHENG | Wildcard (max 1; counts as Invincible) |
| SĀCHĀ | — |
| HǍIDÀO | Wildcard (max 3) |
| ZHĒNCHÁ | — |
| DĀOYĪNG | — |
| HÚLÁNG | Forward Duo (FTO-2 opts 1,2); Wildcard (max 2 FTO) |
| ZÚYǑNG | Invincible (max 5; source-required row; counts as Invincible) |
| HAC TAO | — |
| BÌXIÉ | Zhanshi (max 1); Invincible (max 1; counts as Invincible) |
| QIANG GĀO | Wildcard (max 1; counts as Invincible) |
| SON-BAE | Wildcard (max 1; FTO opt 2 only) |
| LIÚ XĪNG | — |
| GŪIJIĂ | Shock Duo (source-required row) |
| CHIEF JEONG | Wildcard (max 1; counts as Zhanshi) |
| SHÀNG JÍ | Invincible (max 5; source-required row; counts as Invincible); Wildcard (max 2; counts as Invincible) |
| HÙSÒNG | — |
| GŪDǍN | Zhanshi (max 2; FTO opts 1,2; counts as Zhanshi) |
| QÍSHÌ | Zhanshi (max 1; counts as Zhanshi) |
| LIBERTOS | — |
| YÁOZĂO | — |
| Johnny Kao | — |
| GUǏ FĒNG SPEC-OPS | Zhanshi (max 1; optional Spec-Ops mode only) |

## Reinforcements — Dàebàk Force

Invincible Army links to Reinforcement roster **299: Dàebàk Force**. This roster and its Fireteam chart are separate from the main Invincible Army roster/chart above.

### Reinforcement roster index

| Unit | ID | AVA | Type | Order |
|---|---:|---:|---|---|
| REINF: YÁOZĂO | 1709 | 2 | REM | Peripheral |
| REINF: HWARANG CORPS | 1711 | 4 | HI | Regular |
| REINF: SULSA WARRIORS | 1712 | 2 | SK | Regular |
| REINF: Yáoxiè RUI SHI | 1718 | 1 | REM | Regular |
| REINF. Chief Mech-Engineer CHUNG-HEE JEONG | 1708 | 1 | LI | Regular |
| Reinf. DOKKAEBI Cyberteam | 1715 | 2 | HI | Regular |
| REINF: SON-BAE Yáokòng | 1717 | 1 | REM | Regular |
| REINF: Naval Operations Group SULYONG | 1714 | 2 | MI | Regular |
| REINF: BÌXIÉ, the Jade Champion | 1719 | 1 | HI | Regular |
| REINF: JUJAK Regiment, Korean Shock Infantry | 1707 | 3 | HI | Regular |
| REINF: WÈIBĪNG Yáokòng | 1716 | 2 | REM | Regular |
| REINF: Sergeant SO-RA KWON, Jujak Regiment | 1710 | 1 | HI | Regular |
| REINF: HAETAE Unit | 1713 | 1 | HI | Regular + Tactical Awareness |

The primary sectorial reference does not duplicate full Dàebàk loadout tables; the canonical Reinforcement roster identity and Fireteam legality data are retained here so main-list and Reinforcement access cannot be conflated.

### Reinforcement Fireteam chart limits

The Dàebàk source stores `CORE: 0`, `HARIS: 0`, and `DUO: 0` in the Reinforcement chart `spec` object. These values are preserved literally and must not be replaced with the main Invincible Army chart limits. The named Reinforcement rows below are the authoritative membership/type data for this linked roster.

### Jujaks Reinforcement Fireteams

**Types:** Duo, Haris, Core.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| JUJAK REF. | 1 | 3 | No | — | All Reinforcement Jujak profiles |
| HWARANG REINF. | 0 | 1 | No | — | All |

### Hwarang Reinforcement Fireteams

**Types:** Duo, Haris, Core.

| Member | Min | Max | Required choice | Counts as | Profile restriction |
|---|---:|---:|---|---|---|
| HWARANG REINF. | 1 | 4 | No | — | All |
| SULSA WARRIOR REINF. | 0 | 2 | No | Hwarang | All |
| HAETAE REF. | 0 | 1 | No | — | All |
| BÌXIÉ REINF. | 0 | 1 | No | — | All |

### Reinforcement Wildcards

| Member | Max | Counts as | Profile restriction |
|---|---:|---|---|
| SULYONG REINF. | 2 | — | All |
| Yáokòng WÈIBĪNG REINF. | 2 | — | All |
| Yáokòng SON-BAE REINF. | 1 | — | FTO option 3 only |
| DOKKAEBI REINF. | 1 | — | All |
| CHIEF JEONG REINF. | 1 | — | All |
| SO-RA KWON REINF. | 1 | Jujaks | All |

## Validation and refresh notes

Validation performed for this reference:

- Main roster: **34 ordinary matched-play units**, plus 2 separately identified optional-mode units.
- Main Fireteam chart: 4 named Fireteam families plus the Wildcard table.
- Main chart limits preserved as `Core 1 / Haris 1 / Duo 256`; repository/InfinityDB convention maps raw `256` to unlimited Duo availability.
- All source `min`, `max`, `required`, Counts-as comments, and FTO/FTO-2 restrictions were preserved explicitly.
- The dual-`required` rows in **Invincible** and **Shock** Fireteams are preserved literally; the official chart rule interprets them as alternative marked choices (at least one marked unit).
- Forward Fireteams retain the source restriction **No Wildcards Special Fireteam**.
- Dàebàk is retained as a distinct 13-unit Reinforcement roster with its own separate Fireteam chart.
- Stable Army option IDs are used throughout the main-roster loadout tables.

Refresh this file when any of the following changes:

1. Army source version or the Invincible Army / Dàebàk source blobs change.
2. InfinityDB changes Fireteam normalization or Counts-as/FTO semantics.
3. The repository rules baseline moves beyond N5.3 or a new FAQ changes relevant rules.
4. `sectorials/REFERENCE_DESIGN.md` advances to a new schema version.

**Tactical and purchasing analysis:** [Invincible Army faction notes](../../notes/factions/invincible-army.md). The roster, profiles, Fireteams and validation above remain authoritative.
