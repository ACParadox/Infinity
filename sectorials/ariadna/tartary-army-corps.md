---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 305
sectorial_slug: tartary
sectorial_name: Tartary Army Corps
parent_faction: Ariadna
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Tartary Army Corps (TAK) roster, standard loadouts, canonical Fireteam chart, reverse Fireteam index, and the distinct L'Équipe Argent Reinforcement Fireteam chart. Intel Spec-Ops and Ariadna Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Tartary Army Corps

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. This targeted update does not certify the new roster index or Fireteam chart, so status is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479`.

- **Barsuk:** Surprise Attack (-3) on the three Camouflage (1 Use) loadouts only: Heavy Flamethrower, AP Marksman Rifle (PS=6), Thunderbolt.
- **Ioann Bann:** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); Character classification; Smoke Grenades profile remains 32 pts.


## Overview and provenance

Repository-native reference for **Tartary Army Corps (TAK)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived TAK source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`.
- InfinityDB Fireteam normalization/identity semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **30-unit standard TAK roster** and the complete standard TAK `fireteamChart` in the pinned Army source.
- Soldier of Fortune / generic `merc-*` catalog entries whose source faction list is empty are excluded from the base roster.
- `Intel Spec-Ops` and `Ariadna Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- Parenthetical Army-chart comments are treated as Counts-as / equivalence labels, not as join-scope restrictions.
- Structured `required: true` rows in Veterans, Mobility, and Gunnery Fireteams are preserved as required-choice sets; this file does not reinterpret them as requiring every marked troop type simultaneously.
- Profile restrictions are preserved: only `KONDUKTOR FTO`, `BEASTHUNTER FTO`, and `BARSUK FTO` profiles receive the Fireteam access granted to those named chart entries.
- Linked Reinforcement army ID: **399**, **L'Équipe Argent**. Its Fireteam chart is recorded separately below and is not merged into the main TAK chart.

InfinityDB's current identity summary describes TAK as a veteran Kazak force built around camouflage, ambushes, resilient attack pieces, long-range pressure, and midfield presence.

## Standard list availability

Traktor Mul, Dozer and Kuryer each have **AVA 2** in standard TAK. A list can include both REM units without a Dozer and can field two of each of the three units together. Official Army web v7.3.0 accepted both combinations on December 11, 2026, and rejected a third Dozer. This resolves the grouped entry in the November `7.26329.479` export for standard list validation. [Official Army validator](https://infinityuniverse.com/army/infinity/tartary/) · [Test cases](../../InfinityListBuilder/IMPLEMENTATION_STATUS.md#tak-roster-relation)

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Tartary Army Corps (TAK) |
| Parent faction | Ariadna |
| Army ID | 305 |
| Army slug | `tartary` |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 30 |
| Optional-mode units | Intel Spec-Ops; Ariadna Team-Ops |
| Reinforcement roster | L'Équipe Argent, Army ID `399` |
| Fireteam limits | Core 1; Haris 1; Duo Unlimited (`256`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Col. Yevgueni Voronin | 768 | 1 | LI | Regular | Wildcard; counts as Line Kazak |
| Dog-Warriors | 242 | 3 | WB | Irregular + Impetuous | — |
| Frontoviks | 1136 | 5 | LI | Regular | Line Kazaks; Veterans required-choice; Mobility; counts as Line Kazak / Veteran / Ratnik by row |
| 112, Emergency Service (Motorized) | 1284 | 2 | LI | Regular | Mobility |
| 112, Emergency Service | 255 | 2 | LI | Regular | Veterans |
| Vystrel Mobile Artillery Regiment | 1846 | 2 | REM | Regular | Gunnery required-choice; counts as Gunnery |
| Wardrivers, Mercenary Hackers | 265 | 1 | LI | Regular | — |
| Kazak Spetsnazs | 229 | 4 | MI | Regular | — |
| TankHunters | 231 | 4 | MI | Regular | — |
| Scouts | 238 | 4 | SK | Regular | — |
| Carmen Johns & Bâtard | 1153 | 1 | WB | Irregular + Impetuous | — |
| Beasthunters Free Guild | 1570 | 1 | SK | Irregular | Line Kazaks, FTO profile only |
| Dynamo | 1134 | 5 | LI | Regular + Impetuous | Mobility required-choice |
| Konduktors | 1844 | 2 | LI | Regular | Line Kazaks, FTO profiles only |
| Barsuk, Territorial Defense Reg. | 1845 | 3 | MI | Regular | Wildcard, FTO profiles only; counts as Line Kazaks / Gunnery |
| Streloks | 1126 | 4 | LI | Regular | — |
| Irmandinhos | 240 | 4 | WB | Irregular + Impetuous | — |
| Pavel Aleksei McMannus | 1152 | 1 | SK | Regular | — |
| Antipode Assault Pack | 241 | 2 | WB | Regular + Tactical Awareness | — |
| Kuryer Unit | 1524 | 2 | REM | Regular | Gunnery required-choice; counts as Gunnery |
| Vassily Plushenko | 1150 | 1 | MI | Regular | — |
| Warcors | 50 | 1 | LI | Irregular | — |
| Ratnik | 1127 | 3 | HI | Regular + Tactical Awareness | Mobility required-choice |
| Line Kazaks | 227 | TOTAL | LI | Regular | Line Kazaks |
| Traktor Mul | 257 | 2 | REM | Regular | Gunnery required-choice; counts as Gunnery |
| Kazak Doktor | 243 | 3 | LI | Regular | Line Kazaks; counts as Line Kazak |
| Dozers, Field Engineers | 256 | 2 | LI | Regular | Line Kazaks; Gunnery; counts as Line Kazak / Gunnery |
| Veteran Kazaks | 234 | 5 | HI | Regular | Line Kazaks; Veterans required-choice; counts as Veteran |
| Remontnikbot V-5 Elektronik | 1581 | 1 | REM | Peripheral | — |
| Ioann Bann | 1940 | 1 | WB | Irregular | Mobility |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Intel Spec-Ops | 1915 | Spec-Ops | Line Kazaks Fireteam row, max 1 when Spec-Ops mode is in use |
| Ariadna Team-Ops | 1929 | Team-Ops | No ordinary TAK Fireteam row |

## Unit details

### Col. Yevgueni Voronin

**ID 768 · AVA 1 · LI · Character** — `MOV 10-10 | CC 22 | BS 11 | PH 12 | WIP 14 | ARM 0 | BTS 0 | W 1 | S 4` (Army display: MOV 4-4 inches, VITA 1). Martial Arts L2, Guard, Sixth Sense, Sensor, Counterintelligence, Combat Instinct.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Light Shotgun (+1B), Flash Pulse, Pistol, AP CCW (PS=5) | Wildcard; counts as Line Kazak |
| 2 | 22 | 0 | As Opt 1; Lieutenant (+1 Command Token), Strategos L1 | same |
| 3 | 18 | 0 | T2 Boarding Shotgun, Pistol, AP CCW (PS=5) | same |
| 4 | 22 | 0 | As Opt 3; Lieutenant (+1 Command Token), Strategos L1 | same |

**Verified 26 November 2026:** Both the September pin and November 25 snapshot include Strategos L1 (skill ID 69) on options 2/4 only; weapon extras confirm Light Shotgun (+1B) and AP CCW (PS=5). Earlier omission was a transcription error, not a balance change.

**Screenshot cross-check, 30 November 2026:** User-provided Army profile card confirms Character classification, all attributes, six shared skills, all four loadouts, weapon MODs, points and SWC. The pinned Vanilla Ariadna JSON has options 1/2 only; options 3/4 are TAK-only in the two checked snapshots. The screenshot confirms the TAK profile; it does not establish an Army revision newer than the existing pin.

### Dog-Warriors

**ID 242 · AVA 3 · WB** — Dogface: `MOV 15-10 | CC 21 | BS 10 | PH 14 | WIP 12 | ARM 1 | BTS 0 | W 3 | S 2`; Dog-Warrior form: `MOV 15-10 | CC 23 | BS 10 | PH 16 | WIP 12 | ARM 3 | BTS 3 | W 3 | S 6`. Courage, Super-Jump, Berserk, Dodge (+2.5), Immunity (ARM), No Cover, Transmutation (1), Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 837 | 21 | 0 | Chain Rifle, Grenades, Smoke Grenades, AP CCW; Irregular + Impetuous | — |

### Frontoviks, Separate Assault Battalion

**ID 1136 · AVA 5 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Courage, Mimetism (-3), Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | T2 Rifle, Assault Pistol, CCW | Line Kazaks max 1; Veterans max 5; Mobility max 2 |
| 2 | 30 | 1 | AP Spitfire, Assault Pistol, CCW | same |
| 3 | 19 | 1.5 | Heavy Rocket Launcher, Assault Pistol, CCW | same |
| 6 | 26 | 0 | T2 Rifle, Panzerfaust, D-Charges, Assault Pistol, CCW; Engineer, Deactivator | same |
| 7 | 23 | 0 | T2 Rifle, Assault Pistol, CCW; MediKit, Paramedic | same |
| 8 | 28 | 0.5 | AP Sniper Rifle, Assault Pistol, CCW; MSV1 | same |
| 9 | 21 | 0 | T2 Rifle, Assault Pistol, CCW; Lieutenant | same |

Counts as Line Kazak in the Line Kazaks chart, Veteran in the Veterans chart, and Ratnik in the Mobility chart.

### 112, Emergency Service (Motorized)

**ID 1284 · AVA 2 · LI** — `MOV 20-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 4`. Doctor, Courage, Mimetism (-3), Limited Cover; MediKit, Motorcycle.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4761 | 19 | 0 | Light Shotgun, Smoke Grenade Launcher, Smoke Grenades, Boarding Pistol, CCW | Mobility max 1 |

### 112, Emergency Service

**ID 255 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Doctor, Courage; MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | **112 FTO**; Light Shotgun, Boarding Pistol, CCW | Veterans max 2 |

### Vystrel Mobile Artillery Regiment

**ID 1846 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 12 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 2 | S 4`. Remote Presence, Courage, Sapper, BS Attack (SR-1), BS Attack (Shock), ECM: Guided (-6).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0.5 | AP Sniper Rifle, Light Rocket Launcher, PARA CCW | Gunnery required-choice, max 2; counts as Gunnery |
| 2 | 32 | 1.5 | Portable Autocannon, Light Rocket Launcher, PARA CCW; Neurocinetics | same |
| 3 | 26 | 0.5 | AP Sniper Rifle, Light Rocket Launcher, PARA CCW; Neurocinetics | same |

### Wardrivers, Mercenary Hackers

**ID 265 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Sixth Sense.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 1 | Boarding Shotgun, Flash Pulse, Cybermine, Pistol, CCW; Hacking Device with UPGRADE: Zero Pain, Hacker | — |
| 2 | 16 | 1 | As Opt 1 plus Disco Baller | — |

### Kazak Spetsnazs

**ID 229 · AVA 4 · MI** — `MOV 10-10 | CC 21 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 0 | W 1 | S 2`. Martial Arts L2, BS Attack (Shock), Courage, Marksmanship, Stealth, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 36 | 1.5 | HMG, Silenced Pistol, AP CCW; Camouflage, Surprise Attack (-3), Decoy (1) | — |
| 2 | 32 | 0.5 | AP Sniper Rifle, Silenced Pistol, AP CCW; same camouflage package | — |
| 3 | 27 | 0 | Boarding Shotgun, Grenades, D-Charges, Silenced Pistol, AP CCW; Parachutist, Decoy (1) | — |
| 4 | 27 | 0 | AP Submachine Gun, Grenades, D-Charges, Silenced Pistol, AP CCW; Parachutist, Decoy (1) | — |

### TankHunters

**ID 231 · AVA 4 · MI** — `MOV 10-10 | CC 14 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`. Camouflage, Surprise Attack (-3), Courage, Mimetism (-3), Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 1.5 | AP HMG, D-Charges, AP Mine, Pistol, CCW | — |
| 2 | 36 | 1.5 | Portable Autocannon (+1SD), D-Charges, AP Mine, Pistol, CCW | — |
| 3 | 28 | 1.5 | Missile Launcher, D-Charges, AP Mine, Pistol, CCW | — |
| 4 | 25 | 0 | AP SMG, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; Chain of Command, Minelayer | — |
| 5 | 24 | 0.5 | AP SMG, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; Forward Deployment (+20), Minelayer | — |
| 6 | 25 | 0 | AP Rifle, Adhesive Launcher Rifle, D-Charges, AP Mine, Pistol, CCW; Minelayer | — |
| 7 | 25 | 0 | As Opt 6; Lieutenant | — |

**Screenshot cross-check, 30 November 2026:** User-provided TAK Infinity Army profile card confirms all seven loadouts, points/SWC, shared attributes and skills, including **Portable Autocannon (+1SD)** on option 2. This supersedes the missing modifier in the archived Army JSON. +1SD is a Special Die, not +1 Burst. The card confirms TAK only, not the Vanilla variant or a new Army revision.

### Scouts

**ID 238 · AVA 4 · SK** — `MOV 10-10 | CC 15 | BS 12 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. BS Attack (AP), Camouflage, Surprise Attack (-3), Mimetism (-3), Terrain (Total), Stealth, Infiltration.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | Ohotnik, D-Charges, Shock Mine, Silenced Pistol, CCW | — |
| 2 | 27 | 0 | Ohotnik, D-Charges, PARA Mine, Silenced Pistol, CCW | — |
| 3 | 23 | 0 | T2 Boarding Shotgun, D-Charges, Shock Mine, Silenced Pistol, CCW | — |
| 4 | 25 | 0.5 | T2 Sniper Rifle, Shock Mine, Silenced Pistol, CCW | — |
| 5 | 28 | 0.5 | Ohotnik, D-Charges, E/M Mine, Silenced Pistol, CCW; Minelayer (2) | — |
| 7 | 28 | 0 | Ohotnik, D-Charges, Flash Pulse, Shock Mine, Silenced Pistol, CCW; Forward Observer | — |
| 8 | 27 | 0 | Ohotnik, D-Charges, PARA Mine, Silenced Pistol, CCW; Lieutenant | — |

### Carmen Johns & Bâtard

**ID 1153 · AVA 1 · WB · Character** — Carmen: `MOV 20-10 | CC 22 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 4`. Motorcycle, CC Attack (-6), Booty, Limited Cover, Courage, Dodge (+5 cm / +2"), Natural Born Warrior, Impetuous, Mimetism (-3), Dogged.

**Bâtard · Character · WB · included Peripheral (Synchronized)** — `MOV 15-15 | CC 22 | BS 0 | PH 15 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 5`. CC Attack (Shock), Courage, Dodge (+5 cm / +2"), Dogged, Mimetism (-3), Peripheral (Synchronized), Sensor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4264 | 17 | 0 | Carmen: Chain Rifle (+1B), Smoke Grenades, Smoke Grenade Launcher, AP Heavy Pistol (+1B), DA CCW (PS=6); includes Bâtard; Irregular + Impetuous | — |
| 1 (group 2) | 5 included | 0 | Bâtard: Grenades (PS=6), Trench-Hammer (PS=5), AP CCW (PS=5); no independent Order or roster selection | — |

**Accounting:** 17 points total including Bâtard's 5-point component (Carmen's individual value is 12); do not add another 5 points to the list.

**Profile audit (2026-11-30):** The exact [pinned Army snapshot 7.26246.158](https://github.com/massayoshi/infinity-army-backup/blob/d4329bb596ffea5d568eb2435f74366c305a7630/n5/tartary/7.26246.158.json) and user-supplied Army profile screenshot confirm the previously omitted weapon modifiers and Bâtard's full skills/loadout. These are transcription corrections, not claimed November balance changes. The N5.3 Trench-Hammer is not Disposable; see [N5.3 Weapon Updates](../../rules/4_Ammunition%20and%20Weaponry/N5.3_Weapon_Updates.md).

### Beasthunters Free Guild

**ID 1570 · AVA 1 · SK** — `MOV 10-10 | CC 21 | BS 11 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Mimetism (-3), Stealth, Super-Jump, Terrain (Total), Religious Troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | **BEASTHUNTER FTO**; Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW | Line Kazaks max 1 |
| 2 | 15 | 0 | Heavy Flamethrower, Tactical Bow, AP Mine, Pistol, DA CCW; Camouflage, Surprise Attack (-3), Forward Deployment (+20) | — |
| 3 | 15 | 0 | Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW; same camouflage package | — |
| 7 | 17 | 0 | Heavy Flamethrower, Panzerfaust, AP Mine, Heavy Pistol, DA CCW; same camouflage package | — |

All Beasthunter profiles are Irregular.

### Dynamo Regiment of Kazak Light Cavalry

**ID 1134 · AVA 5 · LI** — `MOV 20-10 | CC 15 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 4`. Motorcycle, Mine Dispenser (Shock), Dodge (+2.5), Dogged, Courage, Impetuous, Mimetism (-3), Limited Cover.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4179 | 14 | 0 | SMG, Panzerfaust, Smoke Grenade Launcher, Boarding Pistol, CCW | Mobility required-choice, max 2 |
| 4180 | 25 | 1 | AP Spitfire, Smoke Grenade Launcher, Boarding Pistol, CCW | same |
| 4182 | 16 | 0.5 | Boarding Shotgun, Smoke Grenade Launcher, Boarding Pistol, CCW; MediKit, Paramedic | same |

All Dynamo profiles are Regular + Impetuous.

### Konduktors, Transtartaric Railway Troops

**ID 1844 · AVA 2 · LI** — `MOV 10-10 | CC 15 | BS 10 | PH 11 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | **KONDUKTOR FTO**; Chain Rifle, Light Shotgun, Shock Mine, Pistol, CCW | Line Kazaks max 2 |
| 2 | 16 | 0 | **KONDUKTOR FTO**; Shock Marksman Rifle, Pistol, CCW; BS=12 | Line Kazaks max 2 |
| 3 | 12 | 0 | Rifle, Chain-colt, Flammenspeer, Pistol, CCW; Camouflage (1 Use), Infiltration | — |
| 4 | 10 | 0 | **KONDUKTOR FTO**; Rifle, Pistol, CCW; MediKit, Paramedic | Line Kazaks max 2 |

### Barsuk, Territorial Defense Regiment

**November 25 profile correction (overrides archived fields):** Surprise Attack (-3) on the three Camouflage (1 Use) loadouts only: Heavy Flamethrower, AP Marksman Rifle (PS=6), Thunderbolt.

**ID 1845 · AVA 3 · MI** — `MOV 10-5 | CC 15 | BS 11 | PH 11 | WIP 12 | ARM 3 | BTS 0 | W 1 | S 2`. Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | **BARSUK FTO**; Heavy Flamethrower, Light Shotgun, Pistol, CCW | Wildcard; counts as Line Kazaks / Gunnery |
| 2 | 19 | 0 | **BARSUK FTO**; AP Marksman Rifle, Pistol, CCW; BS Attack (Shock) | same |
| 3 | 12 | 0 | Heavy Flamethrower, Light Shotgun, Pistol, CCW; Forward Deployment (+20) | — |
| 4 | 11 | 0 | Heavy Flamethrower, Light Shotgun, Pistol, CCW; Camouflage (1 Use), Decoy, Surprise Attack (-3) | — |
| 5 | 19 | 0 | AP Marksman Rifle, Pistol, CCW; Camouflage (1 Use), Decoy, Surprise Attack (-3) | — |
| 6 | 12 | 0 | Thunderbolt, Pistol, CCW; Camouflage (1 Use), Decoy, Surprise Attack (-3) | — |

### Streloks, Kazak Reconnaissance Unit

**ID 1126 · AVA 4 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Camouflage, Surprise Attack (-3), Forward Deployment (+20), Mimetism (-3), Decoy (1), Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 24 | 0 | T2 Marksman Rifle, AP Mine, Pistol, CCW; BS=12 | — |
| 3 | 16 | 0 | SMG, Chain-colt, AP Mine, Pistol, CCW | — |
| 5 | 26 | 0 | **STRELOK K-9**; SMG, Chain-colt, AP Mine, Pistol, CCW; Specialist Operative; includes K-9 Antipode | — |
| 6 | 17 | 0.5 | Boarding Shotgun, AP Mine, Pistol, CCW; Minelayer | — |
| 7 | 17 | 0 | Boarding Shotgun, Flash Pulse, AP Mine, Pistol, CCW; Forward Observer | — |

The K-9 Antipode is an included Peripheral (Synchronized): `MOV 15-15 | CC 20 | BS 10 | PH 15 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 5`, with Camouflage, Surprise Attack (-3), Forward Deployment (+20), Dodge (+5), Mimetism (-3), Sensor, Stealth, Climbing Plus.

### Irmandinhos

**ID 240 · AVA 4 · WB** — `MOV 10-10 | CC 21 | BS 10 | PH 14 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Booty, Engineer, Impetuous, No Cover; Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 8 | 0 | Chain Rifle, D-Charges, Smoke Grenades, Pistol, AP CCW; Irregular + Impetuous | — |
| 3 | 14 | 0 | Boarding Shotgun, D-Charges, Smoke Grenades, Pistol, AP CCW; Irregular + Impetuous | — |

### Pavel Aleksei McMannus

**ID 1152 · AVA 1 · SK** — `MOV 10-10 | CC 23 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Martial Arts L3, Camouflage, Surprise Attack (-3), Courage, Forward Deployment (+20), Mimetism (-3), Terrain (Total), Specialist Operative, Stealth, Frenzy, Berserk, Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | Ohotnik, D-Charges, Shock Mine, Boarding Pistol, AP+T2 CCW (PS=5) | — |

**Profile-specific override:** Pavel's AP+T2 CC Weapon has **PS=5**, rather than the generic AP+T2 CC Weapon chart's PS=8 ([N5 unit profile](https://human-sphere.com/Pavel_Aleksei_McMannus); [N5.3 PS modifier rule](https://infinitythewiki.com/Rolls)).

### Antipode Assault Pack

**ID 241 · AVA 2 · WB** — Handler: `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`, Tactical Awareness. Each pack includes **3 Antipodes**: `MOV 15-15 | CC 20 | BS 0 | PH 15 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 5`, with Camouflage, Surprise Attack (-3), Dodge (+5), Mimetism (-3), Sensor, Stealth, Super-Jump, Terrain (Jungle), No Cover and Peripheral (Control).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Handler: Rifle, Smoke Grenade Launcher, Pistol, CCW; includes 3 Antipodes with AP CCW; Regular + Tactical Awareness | — |

### Kuryer Unit

**ID 1524 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 1 | S 4`. Baggage, ECM: Guided (-6), Remote Presence, Courage, Minelayer, BS Attack (Guided), Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 1 | Katyusha MRL, Chest Mine, Shock Mine, PARA CCW; BS Attack (-3) | Gunnery required-choice, max 2; counts as Gunnery |
| 2 | 18 | 1 | Uragan MRL, Chest Mine, Shock Mine, PARA CCW; Total Reaction | same |

### Vassily Plushenko

**ID 1150 · AVA 1 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 0 | W 1 | S 2`. Camouflage, Surprise Attack (-3), Mimetism (-3), Stealth, Dogged, Courage, BS Attack (AP), Decoy (2).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 39 | 0 | T2 Marksman Rifle, Akrylat-Kanone, D-Charges, Heavy Pistol, CCW; Chain of Command | — |
| 2 | 39 | 1 | T2 Sniper Rifle, D-Charges, Heavy Pistol, CCW; Chain of Command | — |
| 3 | 35 | 0 | T2 Marksman Rifle, Akrylat-Kanone, D-Charges, Heavy Pistol, CCW; Lieutenant, Forward Observer | — |
| 4 | 35 | 1 | T2 Sniper Rifle, D-Charges, Heavy Pistol, CCW; Lieutenant, Forward Observer | — |

### Warcors, War Correspondents

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW; 360º Visor; Irregular | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW; Sixth Sense; Irregular | — |

### Ratnik

**ID 1127 · AVA 3 · HI** — Full armor: `MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 13 | ARM 6 | BTS 3 | W 2 | S 5`; Battle Ravaged: `MOV 10-5 | CC 14 | BS 13 | PH 10 | WIP 13 | ARM 4 | BTS 0 | W 2 | S 5`. Tactical Awareness, BS Attack (+1B), Courage, Dogged, Transmutation (1); Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4140 | 46 | 1.5 | AP Spitfire, Panzerfaust, Flammenspeer, AP Heavy Pistol, Trench-Hammer, CCW; Regular + Tactical Awareness | Mobility required-choice, max 3 |
| 4141 | 41 | 1.5 | Heavy Rocket Launcher, Heavy Shotgun, AP Heavy Pistol, Trench-Hammer, CCW; Regular + Tactical Awareness | same |

### Line Kazaks

**ID 227 · AVA TOTAL · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | Rifle, Pistol, CCW | Line Kazaks 1–5 |
| 2 | 20 | 1 | HMG, Pistol, CCW | same |
| 5 | 17 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 6 | 10 | 0 | Rifle, Flash Pulse, Pistol, CCW; Forward Observer | same |
| 7 | 11 | 0 | Rifle, Pistol, CCW; MediKit, Paramedic | same |
| 8 | 9 | 0 | Rifle, Pistol, CCW; Lieutenant | same |
| 10 | 11 | 0 | Rifle, Pistol, CCW; Commlink (+2), Specialist Operative | same |

### Traktor Mul

**ID 257 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 10 | PH 9 | WIP 12 | ARM 2 | BTS 0 | W 1 | S 4`. Baggage, ECM: Guided (-6), Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 5 | 0 | PARA CCW; Deactivator | Gunnery required-choice, max 2; counts as Gunnery |
| 2 | 9 | 1 | Katyusha MRL, PARA CCW; BS Attack (Guided) | same |
| 3 | 14 | 1 | Uragan MRL, PARA CCW; BS Attack (Guided), Total Reaction | same |

### Kazak Doktor

**ID 243 · AVA 3 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Doctor, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 12 | 0 | Rifle, Pistol, CCW | Line Kazaks max 2; counts as Line Kazak |

### Dozers, Field Engineers

**ID 256 · AVA 2 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Courage, Engineer, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Rifle, D-Charges, Pistol, CCW | Line Kazaks max 1; Gunnery max 1 |
| 3 | 14 | 0 | Rifle, Blitzen, D-Charges, Pistol, CCW | same |
| 4 | 14 | 0 | Rifle, D-Charges, Pistol, CCW; Deployable Cover | same |
| 5 | 15 | 0 | Rifle, D-Charges, Armed Turret (Rifle), Pistol, CCW | same |

Counts as Line Kazak in the Line Kazaks chart and Gunnery in the Gunnery chart.

### Veteran Kazaks

**ID 234 · AVA 5 · HI** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 14 | ARM 4 | BTS 3 | W 1 | S 2`. Courage, Immunity (Shock), Mimetism (-3), Sixth Sense, No Wound Incapacitation, Warhorse, Combat Instinct, Dodge (+1SD), Immunity (IMM-B), MediKit (PH=15), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 45 | 1.5 | AP HMG, Heavy Pistol, CCW | Line Kazaks max 2; Veterans required-choice, max 5 |
| 4 | 38 | 0 | T2 Rifle, Light Flamethrower, Heavy Pistol, CCW; MediKit, X-Visor, Paramedic | same |
| 5 | 36 | 0 | T2 Rifle, Light Flamethrower, Flash Pulse, Heavy Pistol, CCW; X-Visor, Forward Observer | same |
| 6 | 36 | 0 | T2 Rifle, Light Flamethrower, Flash Pulse, Heavy Pistol, CCW; X-Visor, Lieutenant, Forward Observer | same |
| 7 | 45 | 1 | AP HMG, Heavy Pistol, CCW; Lieutenant | same |

Counts as Veteran in the Veterans chart.

### Remontnikbot V-5 Elektronik

**ID 1581 · AVA 1 · REM** — `MOV 10-10 | CC 10 | BS 8 | PH 9 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 1`. Courage, Mimetism (-3), Peripheral (Servant).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 2 | 0 | PARA CCW; no Order; attached support Peripheral | — |

### Ioann Bann, Varangian Dog-Warrior

**November 25 profile correction (overrides archived fields):** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); Character classification; Smoke Grenades profile remains 32 pts.

**ID 1940 · AVA 1 · WB** — Dogface: `MOV 15-10 | CC 22 | BS 11 | PH 14 | WIP 13 | ARM 2 | BTS 3 | W 3 | S 2`; Dog-Warrior form: `MOV 15-10 | CC 23 | BS 11 | PH 16 | WIP 13 | ARM 4 | BTS 3 | W 3 | S 6`. Martial Arts L3, BS Attack (-3), Berserk, Dodge (+5), Immunity (ARM), No Cover, Super-Jump, Transmutation (1), Religious Troop, Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 32 | 0 | Chain Rifle (PS=6), Viral Tactical Bow, Smoke Grenades, AP Heavy Pistol, AP+T2 CCW; Irregular | Mobility max 1 |

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/tartary/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Line Kazaks Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| LINE KAZAK | 1 | 5 | — | — | `line-kazaks` |
| KAZAK DOKTOR | 0 | 2 | — | (Line Kazak) | `kazak-doktor` |
| VETERAN KAZAK | 0 | 2 | — | — | `veteran-kazaks` |
| KONDUKTOR FTO | 0 | 2 | — | — | `konduktors-transtartaric-railway-troops` |
| FRONTOVIK | 0 | 1 | — | (Line Kazak) | `frontoviks-separate-assault-bat` |
| DOZER | 0 | 1 | — | (Line Kazak) | `dozers-field-engineers` |
| BEASTHUNTER FTO | 0 | 1 | — | — | `beasthunters-free-guild` |
| INTEL | 0 | 1 | — | Spec-Ops | `intel-spec-ops` |

### Veterans Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| VETERAN KAZAK | 0 | 5 | * | (Veteran) | `veteran-kazaks` |
| FRONTOVIK | 0 | 5 | * | (Veteran) | `frontoviks-separate-assault-bat` |
| 112 FTO | 0 | 2 | — | — | `112-emergency-service` |

### Mobility Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| DYNAMO | 0 | 2 | * | — | `dynamo` |
| RATNIK | 0 | 3 | * | — | `ratnik` |
| FRONTOVIK | 0 | 2 | — | (Ratnik) | `frontoviks-separate-assault-bat` |
| 112 MOTORIZED | 0 | 1 | — | — | `112-emergency-service-motorized` |
| IOANN BANN | 0 | 1 | — | — | `ioann-bann-varangian-dog-warrior` |

### Gunnery Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| TRAKTOR MUL | 0 | 2 | * | (Gunnery) | `traktor-mul` |
| TM KURYER | 0 | 2 | * | (Gunnery) | `kuryer-unit` |
| VYSTREL | 0 | 2 | * | (Gunnery) | `vystrel-mobile-artillery-regiment` |
| DOZER | 0 | 1 | — | (Gunnery) | `dozers-field-engineers` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| BARSUK FTO | 0 | 3 | — | (Line Kazaks, Gunnery) | `barsuk-territorial-defense-reg` |
| COLONEL VORONIN | 0 | 1 | — | (Line Kazaks) | `col-yevgueni-voronin` |

## Fireteam composition audit — N5.3 (19 November 2026)

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Scope:** Derived, profile-specific standard-roster examples only. The **preceding canonical Fireteam chart** remains authoritative if these illustrative tactical builds disagree with it. Profile/option numbers and individual points/SWC use the pinned Army `7.26246.158` data already transcribed in this file. Each example is an individual package, **not** a simultaneous 300-point army; obey overall AVA, 15-trooper, SWC, Combat Group and Fireteam limits when combining them. Reinforcement links use a **separate chart** and are not mixed in. An attached Peripheral, Ancillary or escape-system model is **not** an extra Fireteam member.

**How to read FT level:** N5/5.3 Fireteam Level follows the largest set of troopers with an identical Unit name or the *same applicable* `Counts as` name; it is **not automatically the physical size** of the Fireteam. Level 1 = joint activation, level 2 = BS Attack (+1 SD), level 3 = +3 Discover/+1 Dodge, level 4 = +1 BS, level 5 = Sixth Sense (bonuses cumulative). See [Fireteam Bonuses](../../rules/6_Command%20and%20Fireteams/Fireteam_Bonuses.md) and the [official wiki](https://infinitythewiki.com/Fireteam_Bonuses). The level shown assumes the **entire starting composition is present**; recalculate after members leave.

**Limits:** one Core, one Haris, unlimited Duos. Line Kazaks Core/Haris requires a native Line Kazak. Veterans needs a Veteran Kazak and/or Frontovik; Mobility needs a Dynamo and/or Ratnik; Gunnery needs a Traktor Mul, Kuryer and/or Vystrel. Those are **required-choice** sets. Konduktor, Beasthunter and Barsuk must use FTO profiles when eligible; the infiltrating Konduktor does not link. Wildcards do not independently satisfy a required-choice foundation. A Gunnery Dozer is a legal member but is not itself one of the three required-choice artillery units.

| Size / type / family | Exact profiles (points/SWC **per member**) | Total pts / SWC | FT level | Best-use assessment and evidence |
|---|---|---:|---:|---|
| 2 · Duo · Gunnery | Vystrel opt 3 — Neuro AP Sniper Rifle **26/0.5**; Kuryer opt 1 — Katyusha MRL **15/1** | **41 / 1.5** | **L2** | **Best distributed artillery Duo candidate.** Two Gunnery Duos with Vystrel/Kuryer/Traktor variants were reported in [#064](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md#L112) and [#067](../../notes/battle-reports/061-070-n5-battle-report-tactical-analysis.md#L209); precise loadouts here are pinned N5.3 selections. |
| 2 · Duo · Mobility | Ratnik opt 4141 — Heavy Rocket Launcher **41/1.5**; Frontovik opt 1 — T2 Rifle **21/0** | **62 / 1.5** | **L2** | **Current-chart Ratnik Duo candidate.** Frontovik counts as Ratnik in Mobility; contrary to some older post-update commentary. |
| 3 · Haris · Veterans | Veteran Kazak opt 2 — AP HMG **45/1.5**; Veteran Kazak opt 5 — FO T2 Rifle **36/0**; Frontovik opt 6 — Engineer **26/0** | **107 / 1.5** | **L3** | **Best proven high-quality Haris pattern.** Roles were reported in [#087](../../notes/battle-reports/081-090-n5-battle-report-tactical-analysis.md#L176); Frontovik counts as Veteran in this family. |
| 3 · Haris · Gunnery | Vystrel opt 3 — Neuro AP Sniper **26/0.5**; Traktor Mul opt 1 — Baggage/Deactivator **5/0**; Barsuk FTO opt 1 — Heavy Flamethrower **10/0** | **41 / 0.5** | **L3** | **Best cheap defensive Haris candidate.** Barsuk FTO counts as Gunnery; Vystrel is the required artillery anchor. |
| 3 · Haris · Mobility | Dynamo opt 4180 — AP Spitfire **25/1**; Dynamo opt 4182 — Paramedic **16/0.5**; 112 Motorized opt 4761 — Doctor **19/0** | **60 / 1.5** | **L2** | **Fast scoring candidate.** Three bodies but **only level two**: motorized 112 does not count as Dynamo. |

**Evidence key:** `played / reported` refers to a linked formation **explicitly identified** in a numbered N5 battle report; when the report does not specify every loadout, this table identifies the example as an **N5.3 reconstruction** rather than an exact recovered export. Podcast/video discussion is a **player recommendation**, not proof that an identical composition was deployed. Other entries are **chart-legal test constructions**, not tested wins. Source preference: pinned [Army data and Fireteam chart in this file](#canonical-fireteam-chart), [official Fireteams Chart](https://infinitythewiki.com/Fireteams_Chart), then [report index](../../notes/battle-reports/n5-battle-reports-and-tournament-reports.md) and linked media. No claim is made that a package is optimal on every mission or terrain layout.


### Optional Core expansions — reference only

The following are preserved as costed legal or historical expanded examples, **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add any fourth/fifth troopers individually if justified. Expanded costs/levels below are not base costs. Actual report headcounts remain unchanged.

| Size / type / family | Exact profiles (points/SWC **per member**) | Total pts / SWC | FT level | Best-use assessment and evidence |
|---|---|---:|---:|---|
| 4 · Core · Line Kazaks | Line Kazak opt 2 — HMG **20/1**; Line Kazak opt 6 — Forward Observer **10/0**; Kazak Doktor opt 1 — Doctor **12/0**; Frontovik opt 3 — Heavy Rocket Launcher **19/1.5** | **61 / 2.5** | **L4** | **Flexible four-equivalence Core** with medical and ranged coverage; Frontovik counts as Line Kazak. |
| 5 · Core · Line Kazaks | Line Kazak opt 2 — HMG **20/1**; Line Kazak opt 6 — Forward Observer **10/0**; Line Kazak opt 1 — Rifle **9/0**; Line Kazak opt 8 — Lieutenant **9/0**; Frontovik opt 8 — MSV1 AP Sniper **28/0.5** | **76 / 1.5** | **L5** | **Best documented budget five-body Core architecture.** [#087](../../notes/battle-reports/081-090-n5-battle-report-tactical-analysis.md#L176) recorded 4 Line Kazaks (one LT) + a Frontovik sniper; the other Line Kazak weapon choices shown here are an N5.3 reconstruction. |
| 5 · Core · Veterans | Veteran Kazak opt 5 — FO T2 Rifle **36/0**; Frontovik opt 8 — MSV1 AP Sniper **28/0.5**; Frontovik opt 6 — Engineer **26/0**; Frontovik opt 6 — Engineer **26/0**; Frontovik opt 3 — Heavy Rocket Launcher **19/1.5** | **135 / 2** | **L5** | **Best directly report-matched five-body Veterans Core.** [#058](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md#L247) identifies these five roles; Frontoviks count as Veteran. Costs/SWC rechecked against the current pin. |

## Reverse Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| 112, Emergency Service | 255 | Veterans Fireteams (DUO/ HARIS/ CORE): 0–2; 112 FTO |
| 112, Emergency Service (Motorized) | 1284 | Mobility Fireteams (DUO/ HARIS): 0–1; 112 MOTORIZED |
| BARSUK, Territorial Defense Reg. | 1845 | Wildcards: 0–3; BARSUK FTO (Line Kazaks, Gunnery) |
| BEASTHUNTERS Free Guild | 1570 | Line Kazaks Fireteams (HARIS/ CORE): 0–1; BEASTHUNTER FTO |
| Col. YEVGUENI VORONIN, Cossack Diplomatic Corps | 768 | Wildcards: 0–1; COLONEL VORONIN (Line Kazaks) |
| DOZERS, Field Engineers | 256 | Line Kazaks Fireteams (HARIS/ CORE): 0–1; DOZER (Line Kazak)<br>Gunnery Fireteams (DUO/ HARIS): 0–1; DOZER (Gunnery) |
| DYNAMO Reg. of Kazak Light Cavalry | 1134 | Mobility Fireteams (DUO/ HARIS): 0–2 *; DYNAMO |
| FRONTOVIKS, Separate Assault Bat. | 1136 | Line Kazaks Fireteams (HARIS/ CORE): 0–1; FRONTOVIK (Line Kazak)<br>Veterans Fireteams (DUO/ HARIS/ CORE): 0–5 *; FRONTOVIK (Veteran)<br>Mobility Fireteams (DUO/ HARIS): 0–2; FRONTOVIK (Ratnik) |
| INTEL SPEC-OPS | 1915 | Line Kazaks Fireteams (HARIS/ CORE): 0–1; INTEL Spec-Ops |
| IOANN BANN, VARANGIAN DOG-WARRIOR | 1940 | Mobility Fireteams (DUO/ HARIS): 0–1; IOANN BANN |
| KAZAK DOKTOR | 243 | Line Kazaks Fireteams (HARIS/ CORE): 0–2; KAZAK DOKTOR (Line Kazak) |
| KONDUKTORS, Transtartaric Railway Troops | 1844 | Line Kazaks Fireteams (HARIS/ CORE): 0–2; KONDUKTOR FTO |
| KURYER UNIT | 1524 | Gunnery Fireteams (DUO/ HARIS): 0–2 *; TM KURYER (Gunnery) |
| LINE KAZAKS | 227 | Line Kazaks Fireteams (HARIS/ CORE): 1–5; LINE KAZAK |
| Armata-2 Proyekt "RATNIK" | 1127 | Mobility Fireteams (DUO/ HARIS): 0–3 *; RATNIK |
| TRAKTOR MUL UNIT | 257 | Gunnery Fireteams (DUO/ HARIS): 0–2 *; TRAKTOR MUL (Gunnery) |
| VETERAN KAZAKS | 234 | Line Kazaks Fireteams (HARIS/ CORE): 0–2; VETERAN KAZAK<br>Veterans Fireteams (DUO/ HARIS/ CORE): 0–5 *; VETERAN KAZAK (Veteran) |
| VYSTREL Mobile Artillery Regiment | 1846 | Gunnery Fireteams (DUO/ HARIS): 0–2 *; VYSTREL (Gunnery) |

## Reinforcement Fireteams — L'Équipe Argent

Linked Reinforcement army: **L'Équipe Argent (Army ID 399)**, source revision `7.26246.158`.

These rows are intentionally separate from the standard TAK chart. Reinforcement Fireteam limits in the pinned source are **Core 1; Haris 1; Duo 1**.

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

- Standard roster count reconciled to **30** ordinary TAK entries after excluding `Intel Spec-Ops`, `Ariadna Team-Ops`, and generic `merc-*` catalog entries with an empty faction list.
- Every standard `fireteamChart` row from Army revision `7.26246.158` is represented, including profile-sensitive FTO joins and all three required-choice sets.
- Fireteam limits are preserved exactly: Core 1, Haris 1, Duo unlimited in TAK.
- The linked Reinforcement army resolves to **L'Équipe Argent (399)** and its three chart groups are preserved separately.
- Main and Reinforcement Wildcards are not merged.
- Package troops (Carmen & Bâtard, Strelok K-9, Antipode Assault Pack) preserve their included Peripheral relationships.
- Source data and Fireteam normalization were rechecked on **2026-10-15** against the pinned Army snapshot and InfinityDB commit listed in the front matter.

**Tactical and purchasing analysis:** [Tartary Army Corps (TAK) faction notes](../../notes/factions/tak.md). The factual roster, Fireteams and validation above remain authoritative.
