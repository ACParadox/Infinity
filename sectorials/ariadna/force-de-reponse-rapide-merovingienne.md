---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 303
sectorial_slug: force-de-reponse-rapide-merovingienne
sectorial_name: Force de Réponse Rapide Merovingienne
parent_faction: Ariadna
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Force de Réponse Rapide Merovingienne roster, standard loadouts, canonical Fireteam chart, reverse Fireteam index, and the distinct L'Équipe Argent Reinforcement Fireteam chart. Intel Spec-Ops and Ariadna Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Force de Réponse Rapide Merovingienne

## Overview and provenance

Repository-native reference for **Force de Réponse Rapide Merovingienne (FRRM)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived FRRM source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **22-unit standard FRRM roster** and the complete standard FRRM `fireteamChart` in the pinned Army source.
- Soldier of Fortune / generic mercenary-catalog entries whose source faction list is empty are excluded from the base roster.
- `Intel Spec-Ops` and `Ariadna Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- Parenthetical Army-chart comments are treated as Counts-as / equivalence labels, not as join-scope restrictions.
- The structured `required: true` rows in the FRRM Fireteam are preserved as a required-choice set; this file does not reinterpret them as requiring both Moblots and Briscards simultaneously.
- Profile restrictions are preserved: Zouaves join as Wildcards only through their `ZOUAVE FTO` profiles; Knauf joins Métros only through `KNAUF FTO`; Apaches join Loup-Garou teams only through `APACHE FTO`; and Jacques Bruant is a Wildcard only through `BRIGADIER BRUANT FTO` profiles.
- Linked Reinforcement army ID: **399**, **L'Équipe Argent**. Its Fireteam chart is recorded separately below and is not merged into the main FRRM chart.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Force de Réponse Rapide Merovingienne |
| Parent faction | Ariadna |
| Army ID | 303 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 22 |
| Optional-mode units | Intel Spec-Ops; Ariadna Team-Ops |
| Reinforcement roster | L'Équipe Argent, Army ID `399` |
| Fireteam limits | Core 1; Haris 1; Duo Unlimited (`256`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Kuryer Unit | 1524 | 2 | REM | Regular | ETB |
| Zouaves | 249 | 3 | LI | Regular | Wildcard, FTO profiles only; counts as FRRM |
| Carmen Johns & Bâtard | 1153 | 1 | WB | Irregular + Impetuous | — |
| Knauf, Outlaw Sniper | 939 | 1 | LI | Regular | Métros, FTO profile only |
| Wardrivers, Mercenary Hackers | 265 | 2 | LI | Regular | Métros |
| Anaconda, Mercenary TAG Squad | 300 | 2 | TAG | Regular + Tactical Awareness | ETB |
| Equipe Mirage-5 | 258 | 1 | HI/WB | Mixed | — |
| Loup-Garous | 247 | 5 | LI | Regular | Loup-Garou |
| Métros, Troupes Métropolitaines | 246 | TOTAL | LI | Regular | Métros |
| 112, Emergency Service (Motorized) | 1284 | 3 | LI | Regular | ETB |
| Para-Commandos | 228 | 4 | LI | Regular | — |
| 112, Emergency Service | 255 | 3 | LI | Regular | Métros; counts as Métro |
| Vystrel Mobile Artillery Regiment | 1846 | 2 | REM | Regular | — |
| Briscards | 260 | 5 | MI | Regular | FRRM required-choice; counts as FRRM |
| Moblots | 233 | 5 | HI | Regular + Tactical Awareness | Métros; FRRM required-choice; ETB; counts as Métros / FRRM |
| Dozers, Field Engineers | 256 | 2 | LI | Regular | — |
| Warcors, War Correspondents | 50 | 1 | LI | Irregular | — |
| Apaches | 1757 | 2 | WB | Regular | Loup-Garou, FTO profiles only; counts as Loup-Garou |
| Traktor Mul | 257 | 2 | REM | Regular | — |
| Chasseurs | 252 | 4 | SK | Regular | — |
| Brigadier Jacques Bruant | 262 | 1 | LI | Regular | Wildcard, FTO profiles only; counts as Métros / FRRM |
| Wolfgang Amadeus Wolff | 1555 | 1 | WB | Regular | Wildcard; counts as Loup-Garou / FRRM |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Intel Spec-Ops | 1915 | Spec-Ops | Métros Fireteam row, max 1 when Spec-Ops mode is in use |
| Ariadna Team-Ops | 1929 | Team-Ops | No ordinary FRRM Fireteam row |

## Unit details

### Kuryer Unit

**ID 1524 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 1 | S 4`. Baggage, ECM: Guided (-6), Remote Presence, Courage, Minelayer, BS Attack (Guided), Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 1 | Katyusha MRL, Chest Mine, Shock Mine, PARA CCW; BS Attack (-3) | ETB max 1 |
| 2 | 18 | 1 | Uragan MRL, Chest Mine, Shock Mine, PARA CCW; Total Reaction | ETB max 1 |

### Zouaves

**ID 249 · AVA 3 · LI** — `MOV 15-5 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Forward Deployment (+10), Dodge (+3), Dodge (+2.5), Warhorse, Dogged, Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | **ZOUAVE FTO**; AP Rifle, Panzerfaust, Assault Pistol, CCW | Wildcard max 3; FRRM |
| 2 | 22 | 0 | **ZOUAVE FTO**; AP Rifle, Panzerfaust, E/M Mine, Assault Pistol, CCW | same |
| 4 | 22 | 0 | **ZOUAVE FTO**; AP Rifle, Flash Pulse, Panzerfaust, Assault Pistol, CCW; Forward Observer | same |
| 7 | 23 | 0 | **ZOUAVE FTO**; AP Rifle, Panzerfaust, Assault Pistol, CCW; MediKit, Paramedic | same |
| 9 | 30 | 1 | **ZOUAVE FTO**; AP Spitfire, Assault Pistol, CCW; NCO | same |
| 10 | 30 | 0.5 | T2 Marksman Rifle, Shock Mine, Assault Pistol, CCW; Minelayer, Sapper | — |

### Carmen Johns & Bâtard

**ID 1153 · AVA 1 · WB** — Carmen: `MOV 20-10 | CC 22 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 4`. Motorcycle, Booty, Courage, Dodge (+5), Natural Born Warrior, Mimetism (-3), Dogged, CC Attack (-6), Limited Cover, Impetuous.

**Bâtard** — `MOV 15-15 | CC 22 | BS 0 | PH 15 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 5`. Peripheral (Synchronized), Sensor, Courage, Dodge (+5), Mimetism (-3), Dogged, CC Attack (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4264 | 17 | 0 | **CARMEN + BÂTARD**; Carmen: Chain Rifle, Smoke Grenades, Smoke Grenade Launcher, AP Heavy Pistol, DA CCW; Bâtard: Grenades, Trench-Hammer, AP CCW; Irregular + Impetuous | — |

### Knauf, Outlaw Sniper

**ID 939 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. MSV1, BS Attack (+1B), BS Attack (Shock), Courage, Mimetism (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 1.5 | MULTI Sniper Rifle, AP Heavy Pistol, CCW; Surprise Attack (-3), Decoy (1) | — |
| 2 | 30 | 1.5 | **KNAUF FTO**; MULTI Sniper Rifle, AP Heavy Pistol, Shock CCW | Métros max 1 |

### Wardrivers, Mercenary Hackers

**ID 265 · AVA 2 · LI** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Sixth Sense.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 1 | Boarding Shotgun, Flash Pulse, Cybermine, Pistol, CCW; Hacking Device (Zero Pain), Hacker | Métros max 1 |
| 2 | 16 | 1 | As Opt 1 + Disco Baller | same |
| 5 | 16 | 0.5 | Combi Rifle, Pitcher, Pistol, CCW; Hacking Device, Hacker | same |

### Anaconda, Mercenary TAG Squad

**ID 300 · AVA 2 · TAG** — `MOV 15-5 | CC 21 | BS 13 | PH 16 | WIP 13 | ARM 7 | BTS 6 | W 3 | S 7`. ECM: Guided (-6), BS Attack (SR-1), Courage, Dodge (PH=11), GizmoKit (PH=11), Tactical Awareness, Transmutation (Escape System -2), Warhorse, Immunity (AP).

**Anaconda Operator** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 3 | S 2`. Courage, Specialist Operative, Tactical Awareness, Warhorse, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 59 | 1.5 | AP Spitfire, Heavy Flamethrower, Thunderbolt, DA CCW; Operator has Spitfire, Smoke GL, Boarding Pistol, CCW | ETB, 1–2 Anacondas by chart row |
| 2 | 59 | 1.5 | HMG, Light Shotgun, Panzerfaust, DA CCW; same Operator | same |

### Equipe Mirage-5

**ID 258 · AVA 1 · HI/WB** — a fixed Margot + Duroc composition.

**Lieutenant Margot Berthier** — `MOV 10-10 | CC 16 | BS 14 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Mimetism (-3), Parachutist (Deployment Zone), Specialist Operative, Tactical Awareness, Combat Instinct, BS Attack (Shock), Immunity (Shock, IMM-B), Terrain (Total), Dodge (+1SD), MediKit (PH=14). AP Rifle, Grenade Launcher, Light Shotgun, D-Charges, Pistol, CCW.

**Sergent Duroc** — `MOV 15-10 | CC 23 | BS 10 | PH 16 | WIP 13 | ARM 3 | BTS 3 | W 2 | S 6`. Martial Arts L2, Courage, Dodge (+2.5), Parachutist (Deployment Zone), Super-Jump, Impetuous, Immunity (ARM), No Cover. Chain Rifle, Grenades, Smoke Grenades, AP CCW.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 60 | 2 | **EQUIPE MIRAGE-5 (MARGOT & DUROC)**; Regular + Irregular + Tactical Awareness + Impetuous | — |

### Loup-Garous

**ID 247 · AVA 5 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. X Visor, BS Attack (SR-1), Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0 | Viral Rifle, Light Riotstopper, Smoke Grenade Launcher, Heavy Pistol, PARA CCW | Loup-Garou 1–5 |
| 2 | 15 | 0 | Boarding Shotgun, Adhesive Launcher Rifle, Heavy Pistol, PARA CCW | same |
| 6 | 24 | 1 | VIRAL Sniper Rifle, Heavy Pistol, PARA CCW; Marksmanship | same |
| 7 | 24 | 0.5 | Viral Marksman Rifle, Heavy Pistol, PARA CCW; Marksmanship | same |

### Métros, Troupes Métropolitaines

**ID 246 · AVA TOTAL · LI** — `MOV 10-10 | CC 13 | BS 11 | PH 11 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Rifle, Pistol, CCW, Chain-colt | Métros 1–5 |
| 2 | 18 | 1 | HMG, Pistol, CCW | same |
| 3 | 10 | 0.5 | Rifle, Chain-colt, Grenade Launcher, Pistol, CCW | same |
| 4 | 12 | 0 | Rifle, Chain Rifle, D-Charges, Pistol, CCW; Surprise Attack (-3), Camouflage (1 Use), Infiltration | same |
| 5 | 13 | 0 | Rifle, Chain-colt, Panzerfaust, Pistol, CCW; same camouflage/infiltration package | same |
| 6 | 14 | 0.5 | Rifle, Chain-colt, Grenade Launcher, Pistol, CCW; same camouflage/infiltration package | same |
| 7 | 10 | 0 | Rifle, Chain-colt, Pistol, CCW; MediKit, Paramedic | same |
| 8 | 8 | 0 | Rifle, Chain-colt, Pistol, CCW; Lieutenant | same |
| 10 | 10 | 0 | Rifle, Chain-colt, Pistol, CCW; Commlink (+1), Specialist Operative | same |

### 112, Emergency Service (Motorized)

**ID 1284 · AVA 3 · LI** — `MOV 20-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 4`. Doctor, Courage, Mimetism (-3), Limited Cover, MediKit, Motorcycle.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4761 | 19 | 0 | Light Shotgun, Smoke Grenade Launcher, Smoke Grenades, Boarding Pistol, CCW | ETB max 1 |

### Para-Commandos

**ID 228 · AVA 4 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Mimetism (-3), Parachutist, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Rifle, Boarding Pistol, CCW | — |
| 4 | 29 | 1 | AP Spitfire, Boarding Pistol, CCW | — |
| 6 | 21 | 0 | Boarding Shotgun, Flash Pulse, D-Charges, Boarding Pistol, CCW; BS Attack (+1SD), Forward Observer | — |
| 8 | 19 | 0 | SMG, D-Charges, Boarding Pistol, CCW; MediKit, Paramedic | — |

### 112, Emergency Service

**ID 255 · AVA 3 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Doctor, Courage, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | **112 FTO**; Light Shotgun, Boarding Pistol, CCW | Métros max 1; counts as Métro |

### Vystrel Mobile Artillery Regiment

**ID 1846 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 12 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 2 | S 4`. ECM: Guided (-6), BS Attack (SR-1), BS Attack (Shock), Courage, Remote Presence, Sapper.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0.5 | AP Sniper Rifle, Light Rocket Launcher, PARA CCW | — |
| 2 | 32 | 1.5 | Portable Autocannon, Light Rocket Launcher, PARA CCW; Neurocinetics | — |
| 3 | 26 | 0.5 | AP Sniper Rifle, Light Rocket Launcher, PARA CCW; Neurocinetics | — |

### Briscards

**ID 260 · AVA 5 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. MSV1, Courage, Warhorse, Terrain (Mountain), MediKit (PH=14), Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 24 | 0.5 | AP Sniper Rifle, Assault Pistol, CCW; BS Attack (Shock) | FRRM required-choice, max 5; counts as FRRM |
| 3 | 20 | 1.5 | Heavy Rocket Launcher, Assault Pistol, CCW | same |
| 4 | 22 | 0 | AP Marksman Rifle, Flash Pulse, Assault Pistol, CCW; Forward Observer | same |
| 5 | 23 | 0 | AP Marksman Rifle, Assault Pistol, CCW; MediKit, Paramedic | same |
| 6 | 26 | 0 | AP Marksman Rifle, Flash Pulse, Assault Pistol, CCW; Lieutenant (+1 Command Token), Forward Observer | same |

### Moblots

**ID 233 · AVA 5 · HI** — `MOV 10-10 | CC 16 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`. Non-Hackable, Tactical Awareness, Mimetism (-3), BS Attack (Shock), Dodge (+1SD), Immunity (Shock, IMM-B), Terrain (Jungle), Combat Instinct, MediKit (PH=14).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 32 | 1.5 | HMG, Boarding Pistol, CCW | Métros max 2; FRRM required-choice max 5; ETB max 1; counts as Métros / FRRM |
| 3 | 27 | 0 | AP Rifle, Light Shotgun, Flammenspeer, Boarding Pistol, CCW | same |
| 7 | 31 | 0 | AP Rifle, Light Shotgun, Flammenspeer, E/M Mine, D-Charges, Boarding Pistol, CCW; Engineer, Deactivator, GizmoKit | same |
| 8 | 29 | 0 | AP Rifle, Light Shotgun, Flammenspeer, Boarding Pistol, CCW; MediKit, Paramedic | same |
| 13 | 27 | 0 | AP Rifle, Light Shotgun, Flammenspeer, Boarding Pistol, CCW; Lieutenant | same |
| 14 | 32 | 1.5 | HMG, Boarding Pistol, CCW; Lieutenant | same |
| 15 | 32 | 1.5 | AP Spitfire, Boarding Pistol, CCW | same |

### Dozers, Field Engineers

**ID 256 · AVA 2 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Engineer, Courage, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Rifle, D-Charges, Pistol, CCW | — |
| 3 | 14 | 0 | Rifle, Blitzen, D-Charges, Pistol, CCW | — |
| 4 | 14 | 0 | Rifle, D-Charges, Pistol, CCW; Deployable Cover | — |
| 5 | 15 | 0 | Rifle, D-Charges, Armed Turret (Rifle), Pistol, CCW | — |

### Warcors, War Correspondents

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist; Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW; 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW; Sixth Sense | — |

### Apaches

**ID 1757 · AVA 2 · WB** — `MOV 15-5 | CC 22 | BS 11 | PH 13 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Frenzy, BS Attack (+1B), Courage, Dodge (+2.5), Immunity (Shock), No Wound Incapacitation, Super-Jump, CC Attack (-6), CC Attack (+1B).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | **APACHE FTO**; Rifle, Chain-colt, Heavy Pistol, AP + Shock CCW | Loup-Garou max 2; counts as Loup-Garou |
| 2 | 14 | 0 | **APACHE FTO**; Chain Rifle, Grenades, Heavy Pistol, AP + Shock CCW | same |
| 3 | 17 | 0 | **APACHE FTO**; Light Shotgun, Heavy Pistol, AP + Shock CCW | same |
| 5 | 20 | 0 | Light Shotgun, Grenades, Heavy Pistol, AP + Shock CCW; Forward Deployment (+20), Berserk | — |
| 7 | 17 | 0 | Chain Rifle, Grenades, Heavy Pistol, AP + Shock CCW; Forward Deployment (+20), Berserk | — |

### Traktor Mul

**ID 257 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 10 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 1 | S 4`. Baggage, ECM: Guided (-6), Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 5 | 0 | PARA CCW; Deactivator | — |
| 2 | 9 | 1 | Katyusha MRL, PARA CCW; BS Attack (Guided) | — |
| 3 | 14 | 1 | Uragan MRL, PARA CCW; BS Attack (Guided), Total Reaction | — |

### Chasseurs

**ID 252 · AVA 4 · SK** — `MOV 10-10 | CC 14 | BS 11 | PH 13 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Surprise Attack (-3), Camouflage, Infiltration, Mimetism (-3), Sixth Sense, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Rifle, Light Flamethrower, Shock Mine, Pistol, CCW | — |
| 3 | 20 | 0 | Rifle, Adhesive Launcher Rifle, D-Charges, Pistol, CCW | — |
| 4 | 20 | 0.5 | Rifle, Light Flamethrower, Shock Mine, Pistol, CCW; Minelayer | — |
| 5 | 20 | 0 | Rifle, Light Flamethrower, Flash Pulse, Shock Mine, Pistol, CCW; Forward Observer | — |

### Brigadier Jacques Bruant

**ID 262 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. X Visor, Mimetism (-3), Specialist Operative, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 1 | **BRIGADIER BRUANT FTO**; AP Spitfire, Chain-colt, D-Charges, Heavy Pistol, CCW | Wildcard max 1; counts as Métros / FRRM |
| 2 | 33 | 1 | AP Spitfire, Chain-colt, D-Charges, Heavy Pistol, CCW; Surprise Attack (-3), Camouflage (1 Use), Infiltration | — |
| 3 | 28 | 1 | **BRIGADIER BRUANT FTO**; same weapons; Lieutenant | Wildcard max 1; counts as Métros / FRRM |
| 4 | 32 | 1 | **BRIGADIER BRUANT FTO**; same weapons; Lieutenant (+1 Order) | same |

Army source note: **Troops with Infiltration cannot be part of a Fireteam.** The infiltrating Bruant profile is therefore not represented by the Wildcard FTO row.

### Wolfgang Amadeus Wolff

**ID 1555 · AVA 1 · WB** — `MOV 15-5 | CC 22 | BS 12 | PH 14 | WIP 13 | ARM 3 | BTS 3 | W 2 | S 2`. Martial Arts L3, BS Attack (Continuous Damage), Berserk (+3), Courage, Dodge (+5), Dodge (+3), Immunity (ARM), Climbing Plus, Terrain (Zero-G), Frenzy, Discover (+6).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | MULTI Rifle, Chain-colt, E/M Grenades, Heavy Pistol, PARA CCW, DA CCW | Wildcard max 1; counts as Loup-Garou / FRRM |

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/force-de-reponse-rapide-merovingienne/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Métros Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MÉTRO | 1 | 5 | — | — | `metros-troupes-metropolitaines` |
| MOBLOT | 0 | 2 | — | (Métros) | `moblots` |
| 112 FTO | 0 | 1 | — | (Métro) | `112-emergency-service` |
| WARDRIVER | 0 | 1 | — | — | `wardrivers-merc-hackers` |
| KNAUF | 0 | 1 | — | FTO | `knauf-outlaw-sniper` |
| INTEL | 0 | 1 | — | Spec-Ops | `intel-spec-ops` |

### Loup-Garou Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| LOUP-GAROU | 1 | 5 | — | — | `loup-garous` |
| APACHE FTO | 0 | 2 | — | (Loup-Garou) | `apaches` |

### FRRM Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MOBLOT | 0 | 5 | * | (FRRM) | `moblots` |
| BRISCARD | 0 | 5 | * | (FRRM) | `briscards` |

### ETB (Équipes Táctiques Blindées ) Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ANACONDA | 1 | 2 | — | — | `anaconda-merc-tag-squad` |
| 112 MOTORIZED | 0 | 1 | — | — | `112-emergency-service-motorized` |
| MOBLOT | 0 | 1 | — | — | `moblots` |
| TM KURYER | 0 | 1 | — | — | `kuryer-unit` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ZOUAVE FTO | 0 | 3 | — | (FRRM) | `zouaves` |
| BRIGADIER BRUANT FTO | 0 | 1 | — | (Métros, FRRM) | `brigadier-jacques-bruant` |
| WOLFGANG AMADEUS | 0 | 1 | — | (Loup-Garou, FRRM) | `wolfgang-amadeus-wolff` |

## Fireteam composition audit — N5.3 (19 November 2026)

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Scope:** Derived, profile-specific standard-roster examples only. The **preceding canonical Fireteam chart** remains authoritative if these illustrative tactical builds disagree with it. Profile/option numbers and individual points/SWC use the pinned Army `7.26246.158` data already transcribed in this file. Each example is an individual package, **not** a simultaneous 300-point army; obey overall AVA, 15-trooper, SWC, Combat Group and Fireteam limits when combining them. Reinforcement links use a **separate chart** and are not mixed in. An attached Peripheral, Ancillary or escape-system model is **not** an extra Fireteam member.

**How to read FT level:** N5/5.3 Fireteam Level follows the largest set of troopers with an identical Unit name or the *same applicable* `Counts as` name; it is **not automatically the physical size** of the Fireteam. Level 1 = joint activation, level 2 = BS Attack (+1 SD), level 3 = +3 Discover/+1 Dodge, level 4 = +1 BS, level 5 = Sixth Sense (bonuses cumulative). See [Fireteam Bonuses](../../rules/6_Command%20and%20Fireteams/Fireteam_Bonuses.md) and the [official wiki](https://infinitythewiki.com/Fireteam_Bonuses). The level shown assumes the **entire starting composition is present**; recalculate after members leave.

**Limits:** one Core, one Haris, unlimited Duos. Métros family requires a native Métro; Loup-Garou family requires a native Loup-Garou. The FRRM family uses a Moblot/Briscard required-choice set, not a requirement to include both. ETB is **Duo only** and needs an Anaconda. Zouave and Brigadier Bruant only use their FTO options when linked; Apache requires its FTO option in the Loup-Garou family; infiltrating Métros and non-FTO/infiltrating Bruant are not valid members. A Briscard cannot be put into the Loup-Garou family merely because a vanilla Ariadna Haris permits it.

| Size / type / family | Exact profiles (points/SWC **per member**) | Total pts / SWC | FT level | Best-use assessment and evidence |
|---|---|---:|---:|---|
| 2 · Duo · ETB | Anaconda opt 2 — HMG **59/1.5**; Moblot opt 7 — Engineer, AP Rifle **31/0** | **90 / 1.5** | **L1** | **Situational armored recovery.** Anaconda is the required ETB anchor; support Moblot does not count as Anaconda. |
| 2 · Duo · FRRM | Moblot opt 3 — AP Rifle/Flammenspeer **27/0**; Briscard opt 2 — AP Sniper Rifle **24/0.5** | **51 / 0.5** | **L2** | **Efficient mixed-range Duo candidate.** Both have FRRM equivalence. |
| 3 · Haris · Loup-Garou | Loup-Garou opt 1 — Viral Rifle/Smoke GL **17/0**; Loup-Garou opt 7 — Viral Marksman Rifle **24/0.5**; Apache FTO opt 2 — Chain Rifle **14/0** | **55 / 0.5** | **L3** | **Best compact Haris candidate.** Apache FTO counts as Loup-Garou. Discussed in [FRRM tactical analysis](../../notes/factions/merovingienne.md#particularly-useful-fireteams), **not** a verified played N5.3 link. |
| 3 · Haris · FRRM | Briscard opt 3 — Heavy Rocket Launcher **20/1.5**; Moblot opt 7 — Engineer **31/0**; Zouave FTO opt 4 — Forward Observer **22/0** | **73 / 1.5** | **L3** | **Mixed specialist Haris candidate.** Zouave FTO is a Wildcard counting as FRRM; choose this or the Loup-Garou Haris, not both concurrently. |

**Evidence key:** `played / reported` refers to a linked formation **explicitly identified** in a numbered N5 battle report; when the report does not specify every loadout, this table identifies the example as an **N5.3 reconstruction** rather than an exact recovered export. Podcast/video discussion is a **player recommendation**, not proof that an identical composition was deployed. Other entries are **chart-legal test constructions**, not tested wins. Source preference: pinned [Army data and Fireteam chart in this file](#canonical-fireteam-chart), [official Fireteams Chart](https://infinitythewiki.com/Fireteams_Chart), then [report index](../../notes/battle-reports/n5-battle-reports-and-tournament-reports.md) and linked media. No claim is made that a package is optimal on every mission or terrain layout.


### Optional Core expansions — reference only

The following are preserved as costed legal or historical expanded examples, **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add any fourth/fifth troopers individually if justified. Expanded costs/levels below are not base costs. Actual report headcounts remain unchanged.

| Size / type / family | Exact profiles (points/SWC **per member**) | Total pts / SWC | FT level | Best-use assessment and evidence |
|---|---|---:|---:|---|
| 4 · Core · Métros | Métro opt 2 — HMG **18/1**; Métro opt 1 — Rifle **8/0**; Métro opt 7 — Paramedic **10/0**; 112 FTO opt 1 — Doctor **11/0** | **47 / 1** | **L4** | **Best low-cost conventional Core.** 112 FTO counts as Métro; no infiltrating Métro options. |
| 4 · Core · Loup-Garou | Loup-Garou opt 6 — Viral Sniper Rifle **24/1**; Loup-Garou opt 1 — Viral Rifle/Smoke GL **17/0**; Apache FTO opt 2 — Chain Rifle **14/0**; Apache FTO opt 1 — Rifle **19/0** | **74 / 1** | **L4** | **All-four equivalence** Core candidate; two Apaches reach the native Apache max 2. |
| 5 · Core · Métros | Métro opt 1 — Rifle **8/0**; Métro opt 7 — Paramedic **10/0**; Métro opt 1 — Rifle **8/0**; Moblot opt 15 — AP Spitfire **32/1.5**; 112 FTO opt 1 — Doctor **11/0** | **69 / 1.5** | **L5** | **Best affordable level-five gun Core candidate.** Moblot and 112 FTO count as Métros; Moblot's Tactical Awareness is not an extra Fireteam member. |
| 5 · Core · FRRM | Moblot opt 15 — AP Spitfire **32/1.5**; Briscard opt 2 — AP Sniper Rifle **24/0.5**; Zouave FTO opt 4 — Forward Observer **22/0**; Bruant FTO opt 1 — AP Spitfire **28/1**; Wolfgang opt 1 — MULTI Rifle **33/0** | **139 / 3** | **L5** | **Legal but expensive theoretical maximum-level FRRM Core.** All five explicitly count as FRRM; no current N5.3 numbered FRRM report verifies this exact team. |

## Reverse Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| 112, Emergency Service | 255 | Métros Fireteams (HARIS/ CORE): 0–1; 112 FTO (Métro) |
| 112, Emergency Service (Motorized) | 1284 | ETB (Équipes Táctiques Blindées ) Fireteams (DUO): 0–1; 112 MOTORIZED |
| ANACONDA, Mercenary TAG Squad | 300 | ETB (Équipes Táctiques Blindées ) Fireteams (DUO): 1–2; ANACONDA |
| APACHES, Équipe d'Intervention Urbaine | 1757 | Loup-Garou Fireteams (HARIS/ CORE): 0–2; APACHE FTO (Loup-Garou) |
| BRIGADIER JACQUES BRUANT, Sous-officier des Métros | 262 | Wildcards: 0–1; BRIGADIER BRUANT FTO (Métros, FRRM) |
| BRISCARDS, 8éme Régiment d'Infanterie de Montagne | 260 | FRRM Fireteams (DUO/ HARIS/ CORE): 0–5 *; BRISCARD (FRRM) |
| INTEL SPEC-OPS | 1915 | Métros Fireteams (HARIS/ CORE): 0–1; INTEL Spec-Ops |
| KNAUF, Outlaw Sniper | 939 | Métros Fireteams (HARIS/ CORE): 0–1; KNAUF FTO |
| KURYER UNIT | 1524 | ETB (Équipes Táctiques Blindées ) Fireteams (DUO): 0–1; TM KURYER |
| LOUP-GAROU, Groupe Mobile d'Action Spéciale | 247 | Loup-Garou Fireteams (HARIS/ CORE): 1–5; LOUP-GAROU |
| TROUPES MÉTROPOLITAINES | 246 | Métros Fireteams (HARIS/ CORE): 1–5; MÉTRO |
| 13éme MOBLOTS | 233 | Métros Fireteams (HARIS/ CORE): 0–2; MOBLOT (Métros)<br>FRRM Fireteams (DUO/ HARIS/ CORE): 0–5 *; MOBLOT (FRRM)<br>ETB (Équipes Táctiques Blindées ) Fireteams (DUO): 0–1; MOBLOT |
| WARDRIVERS, Mercenary Hackers | 265 | Métros Fireteams (HARIS/ CORE): 0–1; WARDRIVER |
| WOLFGANG AMADEUS WOLFF, Wulver Bounty Hunter | 1555 | Wildcards: 0–1; WOLFGANG AMADEUS (Loup-Garou, FRRM) |
| ZOUAVES, Régiment Spécial d'Intervention | 249 | Wildcards: 0–3; ZOUAVE FTO (FRRM) |

## Reinforcement Fireteams — L'Équipe Argent

Linked Reinforcement army: **L'Équipe Argent (Army ID 399)**, source revision `7.26246.158`.

These rows are intentionally separate from the standard FRRM chart. Reinforcement Fireteam limits in the pinned source are **Core 1; Haris 1; Duo 1**.

### Loup-Garou Reinforcement Fireteams

**Types:** Core, Haris, Duo

| Entry | Min | Max | Counts as / note |
|---|---:|---:|---|
| LOUP-GAROU REINF | 1 | 5 | — |

### Briscards Reinforcement Fireteams

**Types:** Core, Haris, Duo

| Entry | Min | Max | Counts as / note |
|---|---:|---:|---|
| BRISCARD REINF | 1 | 4 | — |

### Reinforcement Wildcards

| Entry | Max | Counts as / profile restriction |
|---|---:|---|
| MOBLOT REINF | 2 | — |
| APACHE REINF. | 2 | Loup-Garou |
| 112 FTO REINF | 1 | — |
| BRIGADIER BRUANT REINF | 1 | Briscards |
| WOLFGANG AMADEUS REINF | 1 | Loup-Garou, Briscards |

Reinforcement Wildcards may join otherwise eligible L'Équipe Argent Reinforcement Fireteams, subject to the Reinforcement chart above.

## Validation notes

- Standard roster count reconciled to **22** ordinary FRRM entries after excluding `Intel Spec-Ops`, `Ariadna Team-Ops`, and generic mercenary-catalog entries.
- Every standard `fireteamChart` row from Army revision `7.26246.158` is represented, including profile-sensitive FTO joins and the FRRM required-choice set.
- The linked Reinforcement army resolves to **L'Équipe Argent (399)** and its three chart groups are preserved separately.
- Main and Reinforcement Wildcards are not merged.
- Source data and Fireteam normalization were rechecked on **2026-10-15** against the pinned Army snapshot and InfinityDB commit listed in the front matter.

**Tactical and purchasing analysis:** [Force de Réponse Rapide Merovingienne faction notes](../../notes/factions/merovingienne.md). The factual roster, Fireteams and validation above remain authoritative.
