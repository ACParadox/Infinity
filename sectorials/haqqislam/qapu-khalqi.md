---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 403
sectorial_slug: qapu-khalqi
sectorial_name: Qapu Khalqi
parent_faction: Haqqislam
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Qapu Khalqi roster, standard loadouts, canonical Fireteam chart, reverse Fireteam index, and the distinct Melek Reaction Group Reinforcement Fireteam chart. Husam Spec-Ops and Haqqislam Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Qapu Khalqi

## November 2026 Army profile update

**Precedence:** These corrections override conflicting archived values. The prior source pin remains the basis of unchanged fields; roster indexes and Fireteam charts are not yet fully reconciled. Status is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479` (initial release; later hotfixes may exist).

- **Zeybek:** Remove Super-Jump (7.5); old AP Spitfire/Smoke GL replaced by Spitfire 34/1.5 or Spitfire/Smoke GL 35/2; operator Albedo (-3).
- **Shakush:** BS Attack (-3), Warhorse; PH 13; HMG (Continuous Damage) 60 pts, AP Spitfire 58 pts.
- **Korsan:** Shock CC Weapon (PS=6); remove Chain Rifle (+2B) FTO 14 pts; remaining Chain Rifle/Drop Bears FTO gains +1B, 14 pts.
- **Burkut:** LRL (PS=6) 0 SWC; E/Marat (+1B) gains Flash Pulse; Heavy Flamethrower (+1B) replaces AP Mine with Flammenspeer.


## Overview and provenance

Repository-native reference for **Qapu Khalqi (QK)** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Qapu Khalqi source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **38-unit standard Qapu Khalqi roster** and the complete standard Qapu Khalqi `fireteamChart` in the pinned Army source.
- Army metadata currently marks **Qapu Khalqi as discontinued**, but a complete N5 roster and Fireteam chart remain present in the current Army data. `status: current` above means current with the pinned N5 data, not that the sectorial is non-discontinued.
- `Husam Spec-Ops` and `Haqqislam Team-Ops` are optional game-mode content and are listed separately.
- Generic Soldier of Fortune / `merc-*` catalog entries with an empty source faction list are excluded from the base roster, including duplicate mercenary copies of troops that already have ordinary Qapu entries.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself. In particular, `Fiddler FTO` and `CLAIRE LAZHARI FTO` are **not** granted Qapu Fireteam access because neither unit appears in the current Qapu Fireteam chart.
- `KORSAN FTO` and `RAFIQ REMOTE FTO` are profile-sensitive Fireteam entries and only those profiles receive the chart access described below.
- Parenthetical Army-chart comments are treated as Counts-as / equivalence labels, not as join-scope restrictions.
- Multiple `required: true` rows in Qapu Khalqi, Zırhlı, and Bekçileri Fireteams are preserved as **required-choice sets**. This file does not reinterpret them as requiring one model from every marked row simultaneously.
- The Zırhlı chart independently lists `SCARFACE` and `CORDELIA TURNER` as required-choice rows. Army-list composition of the Scarface & Cordelia entry remains governed by its bundled two-model unit options; this reference does not invent a way to buy those profiles separately.
- Linked Reinforcement army ID: **499**, **Melek Reaction Group**. Its Fireteam chart is recorded separately and is not merged into the standard Qapu chart.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Qapu Khalqi (QK) |
| Parent faction | Haqqislam |
| Army ID | 403 |
| Army slug | `qapu-khalqi` |
| Army metadata status | Discontinued |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 38 |
| Optional-mode units | Husam Spec-Ops; Haqqislam Team-Ops |
| Reinforcement roster | Melek Reaction Group, Army ID `499` |
| Fireteam limits | Core 1; Haris 2; Duo Unlimited (`256`) |
| Fireteam chart | yes |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Nasmat Remotes | 333 | 2 | REM | Peripheral | — |
| Fanous Remotes | 318 | 3 | REM | Regular | — |
| Djanbazan Tactical Group | 306 | 5 | MI | Regular | Qapu Khalqi required-choice |
| Al Hawwa' Unit | 331 | 3 | SK | Regular | — |
| Shaytaniyah Remotes | 317 | 1 | REM | Regular | — |
| Wild Bill | 1482 | 1 | LI | Regular | Bekçileri max 1 |
| Kaplan Tactical Services | 338 | 5 | MI | Regular | Bekçileri required-choice |
| Ghulam Infantry | 301 | TOTAL | LI | Regular | Ghulam |
| Mobile Brigada | 382 | 1 | HI | Regular | — |
| Dr. Claire Lazhari | 1894 | 1 | LI | Regular | —; FTO profile name alone does not grant access |
| Shihab Remotes | 316 | 2 | REM | Regular | — |
| Kameel Remotes | 334 | 2 | REM | Regular | — |
| Triphammer | 1569 | 2 | TAG | Regular + Tactical Awareness | Zırhlı required-choice |
| Fiddler | 1564 | 1 | LI | Regular | —; FTO profile name alone does not grant access |
| Sekban, Naval Special Unit | 339 | 5 | MI | Regular | Ghulam; Qapu Khalqi required-choice; Bekçileri |
| Laxmee | 1344 | 1 | LI | Regular | Wildcard; counts as Qapu Khalqi / Janissary |
| Druze Shock Teams | 379 | 5 | MI | Regular | Druze Bayram Security |
| Hafza Unit | 326 | 4 | LI | Regular | Wildcard; multiple counts-as labels |
| Warcor | 50 | 1 | LI | Irregular | — |
| Corregidor Alguaciles | 296 | 4 | LI | Regular | Ghulam max 4 |
| Odalisques | 324 | 5 | LI | Regular | Ghulam; Qapu Khalqi required-choice; Zırhlı; Bekçileri |
| Iguana Squadron | 383 | 1 | TAG | Regular + Tactical Awareness | Zırhlı required-choice |
| Najjarun Engineer | 314 | 1 | LI | Regular | — |
| Medical Specialist Rahman Rouhani | 1549 | 1 | LI | Regular | Wildcard |
| Security Chief Arslan | 986 | 1 | MI | Regular | Druze max 1; counts as Druze |
| Burkut | 1759 | 3 | HI | Regular | Wildcard; counts as Qapu Khalqi |
| Freelance Operator Samsa | 1683 | 1 | MI | Regular | — |
| Zeybek Aero-unit | 1852 | 1 | VH | Regular | — |
| Azra'il | 330 | 3 | HI | Regular | Qapu Khalqi required-choice |
| Scarface & Cordelia | 380 | 1 team | TAG + LI | 2 Regular + Tactical Awareness | Zırhlı required-choice rows for Scarface / Cordelia |
| Rafiq Remotes | 315 | 1 | REM | Regular | Wildcard, FTO profile only; counts as Qapu Khalqi / Janissary |
| Husam Operative Leila Sharif | 849 | 1 | LI | Regular | Wildcard; counts as Ghulam |
| Korsan, Corsairs of the Gate | 1758 | 3 | LI | Regular | Wildcard, FTO profiles only |
| Sayiq TAG Support Pilots | 1849 | 1 | LI | Regular | — |
| Yuan Yuan | 378 | 3 | WB | Irregular + Impetuous | — |
| Shakush Light Armored Unit | 1546 | 2 | TAG | Regular + Tactical Awareness | Zırhlı required-choice |
| Janissaries | 308 | 5 | HI | Regular | Bekçileri required-choice |
| Bashi Bazouks | 325 | 4 | LI | Irregular | — |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Husam Spec-Ops | 1916 | Spec-Ops | Ghulam Fireteam row, max 1 when Spec-Ops mode is used |
| Haqqislam Team-Ops | 1930 | Team-Ops | No ordinary Qapu Fireteam row |

## Unit details

### Nasmat Remotes

**ID 333 · AVA 2 · REM** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Servant Peripheral support REM.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CC Weapon; Servant | — |

### Fanous Remotes

**ID 318 · AVA 3 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater utility REM.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CC Weapon; Repeater | — |

### Djanbazan Tactical Group

**ID 306 · AVA 5 · MI** — `MOV 10-10 | CC 14 | BS 12 | PH 11 | WIP 14 | ARM 3 | BTS 0 | W 1 | S 2`. MSV2, Regeneration (PH 13), Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon | Qapu Khalqi required-choice |
| 2 | 31 | 1.5 | HMG, Pistol, CC Weapon | same |
| 3 | 27 | 0.5 | AP Sniper Rifle, Pistol, CC Weapon; BS Attack (Shock) | same |
| 4 | 27 | 0.5 | Rifle, Light Shotgun, Pistol, CC Weapon; Hacking Device | same |
| 5 | 26 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; MediKit, Doctor (+1) | same |
| 6 | 22 | 1 | Rifle, Light Shotgun, Pistol, CC Weapon; Lieutenant | same |
| 7 | 26 | 0 | Shock Marksman Rifle, Pistol, CC Weapon | same |
| 9 | 28 | 1 | Red Fury, Pistol, CC Weapon | same |

### Al Hawwa' Unit

**ID 331 · AVA 3 · SK** — `MOV 10-10 | CC 14 | BS 11 | PH 11 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Camouflage/infiltration specialist.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0.5 | Boarding Shotgun, D-Charges, Cybermine, Silenced Pistol, CC Weapon; Hacking Device | — |
| 2 | 22 | 0.5 | Shock Marksman Rifle, Shock Mine, Silenced Pistol, CC Weapon; Minelayer | — |
| 3 | 19 | 0 | Boarding Shotgun, Flash Pulse, D-Charges, Silenced Pistol, CC Weapon; Forward Observer | — |
| 4 | 22 | 0 | Boarding Shotgun, D-Charges, Cybermine, Silenced Pistol, CC Weapon; Killer Hacking Device | — |
| 5 | 21 | 0.5 | Submachine Gun, Grenade Launcher, Shock Mine, Silenced Pistol, CC Weapon; Minelayer | — |

### Shaytaniyah Remotes

**ID 317 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Guided missile REM.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CC Weapon; Guided | — |
| 3 | 19 | 1.5 | Missile Launcher (+1B), PARA CC Weapon; Guided | — |

### Wild Bill

**ID 1482 · AVA 1 · LI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Contender, MULTI Pistol (+1B), CC Weapon | Bekçileri max 1 |
| 2 | 24 | 0 | Rifle, MULTI Pistol (+1B), CC Weapon; BS Attack (Shock) | same |

### Kaplan Tactical Services

**ID 338 · AVA 5 · MI** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 14 | ARM 2 | BTS 6 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Combi Rifle, Adhesive Launcher Rifle, D-Charges, Boarding Pistol, CC Weapon | Bekçileri required-choice |
| 2 | 20 | 0 | Combi Rifle, Blitzen, Boarding Pistol, CC Weapon | same |
| 3 | 25 | 1.5 | MULTI Sniper Rifle, Boarding Pistol, CC Weapon | same |
| 4 | 20 | 1.5 | Heavy Rocket Launcher, Light Shotgun, Boarding Pistol, CC Weapon | same |
| 5 | 25 | 1 | Spitfire, Boarding Pistol, CC Weapon | same |
| 6 | 25 | 0 | Combi Rifle, Adhesive Launcher Rifle, D-Charges, Boarding Pistol, CC Weapon; Engineer | same |
| 7 | 24 | 0 | Combi Rifle, Blitzen, Boarding Pistol, CC Weapon; MediKit, Doctor | same |
| 8 | 21 | 0 | Combi Rifle, Blitzen, Boarding Pistol, CC Weapon; Specialist Operative | same |

### Ghulam Infantry

**ID 301 · AVA TOTAL · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 11 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon | Ghulam 1–5 |
| 2 | 20 | 1 | HMG, Pistol, CC Weapon | same |
| 4 | 17 | 1.5 | Missile Launcher, Pistol, CC Weapon | same |
| 7 | 16 | 0.5 | Rifle, Light Shotgun, Pistol, CC Weapon; Hacking Device | same |
| 8 | 15 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; MediKit, Doctor (+1) | same |
| 9 | 12 | 0 | Rifle, Light Shotgun, Flash Pulse, Pistol, CC Weapon; Forward Observer | same |
| 10 | 13 | 0 | Rifle, Light Shotgun, E/M Mine, Pistol, CC Weapon; Deployable Repeater | same |
| 11 | 11 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Lieutenant | same |
| 14 | 15 | 1 | Rifle, Grenade Launcher, Smoke Grenade Launcher, Pistol, CC Weapon; NCO | same |
| 18 | 12 | 0 | Rifle, Light Shotgun, Panzerfaust, Pistol, CC Weapon; Number 2 | same |
| 19 | 15 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Lieutenant with enhanced command profile | same |
| 20 | 13 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Commlink (+2), Specialist Operative | same |

### Mobile Brigada

**ID 382 · AVA 1 · HI** — `MOV 15-5 | CC 18 | BS 13 | PH 13 | WIP 13 | ARM 5 | BTS 3 | W 2 | S 2`. 360º Visor. **No Qapu Fireteam row.**

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | MULTI Rifle, Boarding Pistol, CC Weapon; TinBot | — |
| 2 | 38 | 1.5 | HMG, Boarding Pistol, CC Weapon | — |
| 3 | 27 | 0 | Boarding Shotgun, Boarding Pistol, CC Weapon | — |
| 5 | 35 | 1.5 | Missile Launcher, Boarding Pistol, CC Weapon | — |
| 9 | 36 | 0.5 | Combi Rifle, D-Charges, Boarding Pistol, CC Weapon; Hacking Device, TinBot | — |
| 10 | 33 | 0 | MULTI Rifle, Boarding Pistol, CC Weapon; Lieutenant, TinBot | — |
| 11 | 27 | 0 | Boarding Shotgun, Boarding Pistol, CC Weapon; Lieutenant | — |

### Dr. Claire Lazhari

**ID 1894 · AVA 1 · LI** — `MOV 15-5 | CC 16 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Doctor utility character.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | Breaker Combi Rifle, Nanopulser, Viral Pistol, PARA CC Weapon, Disco Baller; Doctor | — |
| 2 | 33 | 0 | **CLAIRE LAZHARI FTO**; same core kit with FTO-labelled Doctor profile | **No FT**: absent from canonical chart |

### Shihab Remotes

**ID 316 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. 360º Visor, Total Reaction.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG, PARA CC Weapon | — |
| 2 | 18 | 0 | Thunderbolt (+1B), PARA CC Weapon | — |

### Kameel Remotes

**ID 334 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage support REM.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | PARA CC Weapon; Repeater/support package | — |
| 2 | 14 | 0.5 | PARA CC Weapon; EVO Hacking Device | — |
| 3 | 16 | 0 | Rifle, Light Shotgun, PARA CC Weapon; Total Reaction / support package | — |

### Triphammer, Repurposed Industrial TAG

**ID 1569 · AVA 2 · TAG** — Full Power `MOV 15-10 | CC 17 | BS 13 | PH 16 | WIP 12 | ARM 7 | BTS 3 | W 3 | S 7`; Battle Ravaged profile follows the Army damage-state entry. Tactical Awareness.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 53 | 1.5 | AP Spitfire, Heavy Flamethrower, AP CC Weapon | Zırhlı required-choice |
| 3 | 52 | 1.5 | AP Spitfire, Chain-colt (+1B), AP CC Weapon | same |
| 4 | 52 | 0 | Heavy Shotgun, Thunderbolt (+1B), AP CC Weapon | same |
| 5 | 48 | 0 | Heavy Shotgun, Heavy Rocket Launcher, Panzerfaust (+1B), AP CC Weapon | same |

### Fiddler

**ID 1564 · AVA 1 · LI** — `MOV 15-10 | CC 18 | BS 12 | PH 12 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer with Jackbot variants.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 29 | 0 | **Fiddler FTO**; Contender, Drop Bears, D-Charges, Pulzar, PARA CC Weapon | **No FT**: absent from canonical chart |
| 2 | 36 | 0 | Fiddler plus 1 Jackbot | — |
| 3 | 43 | 0 | Fiddler plus 2 Jackbots | — |

### Sekban, Naval Special Unit

**ID 339 · AVA 5 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`. 360º Visor, NCO.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Boarding Shotgun, Chain-colt, Pistol, CC Weapon | Ghulam max2; Qapu Khalqi required-choice; Bekçileri max1 |
| 2 | 27 | 1 | Red Fury, Chain-colt, Pistol, CC Weapon | same |
| 3 | 19 | 1.5 | Heavy Rocket Launcher, Chain-colt, Pistol, CC Weapon | same |
| 4 | 24 | 0 | AP Rifle, Light Shotgun, Chain-colt, Pistol, CC Weapon; Specialist Operative | same |
| 5 | 23 | 0 | Boarding Shotgun, Chain-colt, Pistol, CC Weapon; MediKit, Doctor (+1) | same |
| 6 | 24 | 0 | AP Rifle, Light Shotgun, Chain-colt, Pistol, CC Weapon; Lieutenant, Specialist Operative | same |
| 9 | 28 | 1.5 | Spitfire, Chain-colt, Pistol, CC Weapon | same |

### Laxmee

**ID 1344 · AVA 1 · LI** — `MOV 10-10 | CC 18 | BS 11 | PH 10 | WIP 14 | ARM 2 | BTS 6 | W 1 | S 2`. Hacker/network character.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 0.5 | Submachine Gun, Pitcher, Cybermine, D-Charges, Pistol, CC Weapon; hacking package | Wildcard max1; Qapu Khalqi / Janissary |

### Druze Shock Teams

**ID 379 · AVA 5 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. X Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Combi Rifle, Chain-colt, Viral Pistol, CC Weapon | Druze 1–5 |
| 2 | 28 | 1.5 | HMG, Chain-colt, Viral Pistol, CC Weapon | same |
| 3 | 21 | 0 | Combi Rifle, Chain-colt, Panzerfaust, Viral Pistol, CC Weapon | same |
| 4 | 24 | 1 | Combi Rifle, Chain-colt, Grenade Launcher, E/M Grenade Launcher, Viral Pistol, CC Weapon | same |
| 5 | 23 | 0 | Shock Marksman Rifle, Chain-colt, Viral Pistol, CC Weapon | same |
| 6 | 25 | 0.5 | Combi Rifle, Pitcher, D-Charges, Viral Pistol, CC Weapon; Hacking Device | same |
| 7 | 23 | 0 | Combi Rifle, Pitcher, D-Charges, Viral Pistol, CC Weapon; Killer Hacking Device | same |

### Hafza Unit

**ID 326 · AVA 4 · LI** — `MOV 10-10 | CC 14 | BS 12 | PH 10 | WIP 14 | ARM 2 | BTS 0 | W 1 | S 2`. Holomask.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon | Wildcard max4 |
| 2 | 16 | 1.5 | Heavy Rocket Launcher, Assault Pistol, CC Weapon | same |
| 3 | 22 | 1 | Spitfire, Pistol, CC Weapon | same |
| 4 | 20 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Chain of Command | same |
| 5 | 17 | 0 | Rifle, Light Shotgun, Flash Pulse, Pistol, CC Weapon; Deployable Repeater, Forward Observer | same |
| 6 | 15 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Lieutenant | same |
| 9 | 19 | 0 | Rifle, Light Shotgun, Pistol, CC Weapon; Lieutenant (+1 Lieutenant Order) | same |

Counts as labels from the chart: **Ghulam, Qapu Khalqi, Odalisque, Sekban, Janissary**.

### Warcor

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular utility troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1–2 | 3 | 0 | Flash Pulse / Stun utility profiles | — |

### Corregidor Alguaciles

**ID 296 · AVA 4 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CC Weapon | Ghulam max4 |
| 2 | 18 | 1 | HMG, Pistol, CC Weapon | same |
| 5 | 15 | 1.5 | Missile Launcher, Pistol, CC Weapon | same |
| 6 | 15 | 0.5 | Combi Rifle, Pistol, CC Weapon; Hacking Device | same |
| 8 | 12 | 0 | Combi Rifle, Flash Pulse, Pistol, CC Weapon; Deployable Repeater, Forward Observer | same |
| 9 | 12 | 0 | Combi Rifle, Pistol, CC Weapon; MediKit, Paramedic | same |
| 10 | 10 | 0 | Combi Rifle, Pistol, CC Weapon; Lieutenant | same |

### Odalisques

**ID 324 · AVA 5 · LI** — `MOV 15-5 | CC 19 | BS 12 | PH 10 | WIP 14 | ARM 2 | BTS 3 | W 1 | S 2`. Sixth Sense, No Wound Incapacitation, Combat Instinct.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4 | 19 | 0 | Submachine Gun, Contender, Pulzar, Pistol, PARA CC Weapon | Ghulam max2; Qapu required-choice; Zırhlı max1; Bekçileri max1 |
| 12 | 21 | 0 | Same core kit + Disco Baller | same |
| 13 | 24 | 0 | Rifle, Light Shotgun, Pulzar, Pistol, PARA CC Weapon; BS Attack (+1B) | same |
| 14 | 22 | 0 | Boarding Shotgun, Pulzar, Pistol, PARA CC Weapon; BS Attack (+1B) | same |
| 15 | 26 | 0 | Viral Marksman Rifle, Pulzar, MULTI Pistol, PARA CC Weapon; Marksmanship | same |
| 16 | 21 | 0 | Submachine Gun, Pulzar, Flash Pulse, Pistol, PARA CC Weapon; MediKit, Paramedic | same |

### Iguana Squadron

**ID 383 · AVA 1 · TAG** — `MOV 15-10 | CC 17 | BS 14 | PH 16 | WIP 13 | ARM 6 | BTS 6 | W 4 | S 7`. Tactical Awareness; ejection/operator mechanics per Army profile.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 64 | 1.5 | AP HMG, Heavy Flamethrower (+1B), CC Weapon; Mine Dispenser package | Zırhlı required-choice |
| 2 | 68 | 1.5 | AP HMG, Heavy Flamethrower (+1B), CC Weapon; alternate attack package | same |

### Najjarun Engineer

**ID 314 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. Engineer.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Rifle, Light Shotgun, D-Charges, Pistol, CC Weapon | — |
| 2 | 16 | 0 | Same + Deployable Cover | — |
| 3 | 17 | 0 | Same + Armed Turret (Rifle) | — |

### Medical Specialist Rahman Rouhani

**ID 1549 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 11 | WIP 15 | ARM 1 | BTS 6 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Submachine Gun, Flash Pulse, Pistol, CC Weapon; MediKit, Doctor (+1) | Wildcard max1 |

### Security Chief Arslan

**ID 986 · AVA 1 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. MSV1, X Visor.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 35 | 0 | MULTI Rifle, Light Shotgun, Viral Pistol, CC Weapon; Disco Baller | Druze max1; counts as Druze |
| 2 | 35 | 0 | Same; Lieutenant | same |

### Burkut

**November 2026 correction (overrides archived fields):** LRL (PS=6) 0 SWC; E/Marat (+1B) gains Flash Pulse; Heavy Flamethrower (+1B) replaces AP Mine with Flammenspeer.

**ID 1759 · AVA 3 · HI** — `MOV 10-10 | CC 16 | BS 12 | PH 12 | WIP 14 | ARM 3 | BTS 6 | W 1 | S 2`. Engineer, GizmoKit, Deactivator, No Wound Incapacitation.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | Boarding Shotgun, Panzerfaust, AP Mine, D-Charges, Pistol, CC Weapon | Wildcard max3; counts as Qapu Khalqi |
| 2 | 30 | 0.5 | Submachine Gun, Light Rocket Launcher, D-Charges, Pistol, CC Weapon | same |
| 3 | 26 | 0 | Submachine Gun, E/Marat, AP Mine, D-Charges, Pistol, CC Weapon | same |
| 4 | 28 | 0 | Submachine Gun, Heavy Flamethrower, AP Mine, D-Charges, Pistol, CC Weapon | same |

### Freelance Operator Samsa

**ID 1683 · AVA 1 · MI** — `MOV 15-5 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Plasma Rifle, D-Charges, Pistol, CC Weapon | — |

### Zeybek Aero-unit

**November 2026 correction (overrides archived fields):** Remove Super-Jump (7.5); old AP Spitfire/Smoke GL replaced by Spitfire 34/1.5 or Spitfire/Smoke GL 35/2; operator Albedo (-3).

**ID 1852 · AVA 1 · VH** — `MOV 20-5 | CC — | BS 13 | PH 12 | WIP 14 | ARM 5 | BTS 6 | W 3 | S 7`. Aerial vehicle profile.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 1.5 | AP Spitfire, Smoke Grenade Launcher; includes operator profile per Army entry | — |

### Azra'il

**ID 330 · AVA 3 · HI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 5 | BTS 3 | W 2 | S 5`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 37 | 1.5 | AP HMG, Chain Rifle, AP Heavy Pistol, CC Weapon | Qapu Khalqi required-choice |
| 2 | 41 | 1.5 | Feuerbach, Chain Rifle, AP Heavy Pistol, CC Weapon; BS Attack (+1B) | same |

### Scarface & Cordelia

**ID 380 · AVA 1 team** — Scarface `MOV 15-10 | CC 22 | BS 13 | PH 16 | WIP 13 | ARM 7 | BTS 6 | W 3 | S 7`; Cordelia `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Army options bundle Scarface and Cordelia together and generate two Regular Orders plus Scarface's Tactical Awareness Order.

| Team opt | Pts | SWC | Scarface loadout | Included | FT |
|---:|---:|---:|---|---|---|
| 1 | 80 | 1.5 | Loadout Alpha: Mk12, Heavy Rocket Launcher, DA CC Weapon | Cordelia Turner | Zırhlı required-choice rows exist for Scarface and Cordelia |
| 2 | 76 | 1.5 | Loadout Beta: AP HMG, Panzerfaust, DA CC Weapon | Cordelia Turner | same |
| 3 | 76 | 1.5 | Loadout Gamma: AP Spitfire, Panzerfaust, DA CC Weapon | Cordelia Turner | same |

Cordelia is an Engineer with GizmoKit, Deactivator, D-Charges and her listed sidearms. The Fireteam chart names Scarface and Cordelia separately, but the roster entry does not make either a separately purchasable Army-list choice.

### Rafiq Remotes

**ID 315 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Sensor, Forward Observer, Remote Presence.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Rifle, Light Shotgun, Flash Pulse, PARA CC Weapon; Triangulated Fire | — |
| 3 | 19 | 0.5 | **RAFIQ REMOTE FTO**; Red Fury, Flash Pulse, PARA CC Weapon | Wildcard max1; counts as Qapu Khalqi / Janissary |

### Husam Operative Leila Sharif

**ID 849 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Shock Marksman Rifle, E/M Mine, D-Charges, Breaker Pistol, CC Weapon; Killer Hacking Device | Wildcard max1; counts as Ghulam |

### Korsan, Corsairs of the Gate

**November 2026 correction (overrides archived fields):** Shock CC Weapon (PS=6); remove Chain Rifle (+2B) FTO 14 pts; remaining Chain Rifle/Drop Bears FTO gains +1B, 14 pts.

**ID 1758 · AVA 3 · LI** — `MOV 15-5 | CC 21 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Climbing Plus, Natural Born Warrior.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | **KORSAN FTO**; Chain Rifle, Heavy Pistol, Shock CC Weapon | Wildcard max3 |
| 2 | 18 | 0 | **KORSAN FTO**; Submachine Gun, Grenades, Heavy Pistol, Shock CC Weapon | same |
| 3 | 13 | 0 | **KORSAN FTO**; Chain Rifle, Drop Bears, Heavy Pistol, Shock CC Weapon | same |
| 4 | 16 | 0 | **KORSAN FTO**; Boarding Shotgun, Heavy Pistol, Shock CC Weapon | same |
| 5 | 16 | 0 | **KORSAN FTO**; Chain Rifle, Contender, Heavy Pistol, Shock CC Weapon | same |
| 6 | 21 | 0 | Submachine Gun, Grenades, Heavy Pistol, Shock CC Weapon; Forward Deployment | — |
| 7 | 21 | 0 | Boarding Shotgun, Heavy Pistol, Shock CC Weapon; Parachutist deployment profile | — |

### Sayiq TAG Support Pilots

**ID 1849 · AVA 1 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 0 | W 1 | S 2`. TAG support/GizmoKit profile.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | Shakush Pilot: Submachine Gun, D-Charges, Pistol, CC Weapon; GizmoKit / TAG support | — |

### Yuan Yuan

**ID 378 · AVA 3 · WB** — `MOV 10-10 | CC 22 | BS 10 | PH 14 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Irregular, Impetuous airborne warband.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 6 | 0 | Chain Rifle, Smoke Grenades, Heavy Pistol, AP CC Weapon | — |
| 2 | 7 | 0 | Chain Rifle, Smoke Grenades, Pistol, DA CC Weapon | — |
| 3 | 11 | 0 | Boarding Shotgun, Smoke Grenades, Pistol, AP CC Weapon | — |
| 4 | 11 | 0 | Rifle, Smoke Grenades, Pistol, AP CC Weapon | — |

### Shakush Light Armored Unit

**November 2026 correction (overrides archived fields):** BS Attack (-3), Warhorse; PH 13; HMG (Continuous Damage) 60 pts, AP Spitfire 58 pts.

**ID 1546 · AVA 2 · TAG** — `MOV 15-5 | CC 17 | BS 14 | PH 14 | WIP 14 | ARM 6 | BTS 6 | W 3 | S 6`. Tactical Awareness.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 58 | 1.5 | HMG, Heavy Flamethrower, AP CC Weapon | Zırhlı required-choice |
| 2 | 56 | 1.5 | AP Spitfire, Heavy Flamethrower, AP CC Weapon | same |

### Janissaries

**ID 308 · AVA 5 · HI** — `MOV 10-10 | CC 18 | BS 14 | PH 14 | WIP 14 | ARM 4 | BTS 6 | W 2 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CC Weapon | Bekçileri required-choice |
| 2 | 38 | 1.5 | HMG, Pulzar, Heavy Pistol, CC Weapon | same |
| 4 | 28 | 0 | Boarding Shotgun, Pulzar, Heavy Pistol, CC Weapon; TinBot | same |
| 5 | 32 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CC Weapon; TinBot | same |
| 6 | 36 | 1.5 | Missile Launcher, Pulzar, Heavy Pistol, CC Weapon | same |
| 10 | 35 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CC Weapon; MediKit, Doctor | same |
| 11 | 31 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CC Weapon; Lieutenant | same |
| 12 | 32 | 0 | AP Rifle, Light Shotgun, Pulzar, Heavy Pistol, CC Weapon; Lieutenant, TinBot | same |

### Bashi Bazouks

**ID 325 · AVA 4 · LI** — `MOV 10-10 | CC 16 | BS 11 | PH 10 | WIP 12 | ARM 2 | BTS 0 | W 1 | S 2`. Irregular deception/airborne troop.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 13 | 0 | Contender, Boarding Pistol, CC Weapon | — |
| 2 | 14 | 0 | T2 Boarding Shotgun, Boarding Pistol, CC Weapon; AP attack package | — |
| 3 | 16 | 0 | Rifle, Light Shotgun, E/M Mine, Boarding Pistol, CC Weapon; Specialist profile | — |
| 5 | 14 | 0 | Breaker Rifle, Boarding Pistol, CC Weapon; Specialist profile | — |
| 8 | 12 | 0 | Submachine Gun, Boarding Pistol, CC Weapon; Specialist profile | — |

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/qapu-khalqi/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 2 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Ghulam Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GHULAM | 1 | 5 | — | — | `ghulam-infantry` |
| ALGUACIL | 0 | 4 | — | — | `corregidor-alguaciles` |
| ODALISQUE | 0 | 2 | — | (Ghulam) | `odalisques` |
| SEKBAN | 0 | 2 | — | — | `sekban-naval-special-unit` |
| HUSAM | 0 | 1 | — | Spec-Ops | `husam-spec-ops` |

### Qapu Khalqi Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ODALISQUE | 0 | 5 | * | (Qapu Khalqi) | `odalisques` |
| SEKBAN | 0 | 5 | * | (Qapu Khalqi) | `sekban-naval-special-unit` |
| DJANBAZAN | 0 | 5 | * | — | `djanbazan-tactical-group` |
| AZRA'IL | 0 | 3 | * | — | `azra-il` |

### Zırhlı Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SHAKUSH | 0 | 2 | * | — | `shakush-light-armored-unit` |
| TRIPHAMMER | 0 | 2 | * | — | `triphammers-repurposed-industrial-tags` |
| IGUANA | 0 | 1 | * | — | `iguana-squadron` |
| SCARFACE | 0 | 1 | * | — | `scarface-and-cordelia` |
| CORDELIA TURNER | 0 | 1 | * | — | `scarface-and-cordelia` |
| ODALISQUE | 0 | 1 | — | — | `odalisques` |
| SEKBAN | 0 | 1 | — | — | `sekban-naval-special-unit` |

### Bekçileri Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| JANISSARY | 0 | 5 | * | (Bekçileri) | `janissaires` |
| KAPLAN | 0 | 5 | * | (Bekçileri) | `kts-kaplan-tactical-services` |
| ODALISQUE | 0 | 1 | — | (Bekçileri) | `odalisques` |
| SEKBAN | 0 | 1 | — | (Bekçileri) | `sekban-naval-special-unit` |
| WILD BILL | 0 | 1 | — | — | `wild-bill-legendary-gunslinger` |

### Druze Bayram Security Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| DRUZE | 1 | 5 | — | — | `druze-shock-teams` |
| ARSLAN | 0 | 1 | — | (Druze) | `security-chief-arslan` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| HAFZA | 0 | 4 | — | (Ghulam, Qapu Khlaqi, Bekçileri) | `hafza-unit` |
| BURKUT | 0 | 3 | — | (Qapu Khalqi) | `burkut` |
| KORSAN FTO | 0 | 3 | — | (Bekçileri) | `korsan-corsairs-of-the-gate` |
| RAFIQ REMOTE | 0 | 2 | — | FTO (Qapu Khalqi, Bekçileri) | `rafiq-remotes` |
| LEILA SHARIF | 0 | 1 | — | (Ghulam) | `husam-operative-leila-sharif` |
| ROUHANI | 0 | 1 | — | — | `medical-specialist-rahman-rouhani` |
| LAXMEE | 0 | 1 | — | (Qapu Khalqi, Bekçileri) | `laxmee-hacker-of-fortune` |

## Costed Fireteam construction and Fireteam Levels — N5.3 (19 November 2026)

This section is **derived tactical guidance**; the preceding canonical chart remains authoritative for legality. All prices, SWC and FTO restrictions below use the pinned **Army 7.26246.158** loadouts in this file; totals cover the linked profiles **only**, never a whole army list. A battle report may predate Army 7.26246.158, so a current priced option substituted for a narrated unit is a **profile-level reconstruction**, not proof of the source's original exact loadout.

**Fireteam Level:** count the largest qualifying set of the **same unit or the same parenthetical counts-as equivalence**, not raw team size ([official N5.3 chart](https://infinitythewiki.com/Fireteam_Bonuses)). Level 1 = shared activation; Level 2 = BS Attack (+1 SD), **not +1 Burst**; Level 3 = +3 Discover/+1 Dodge; Level 4 = +1 BS; Level 5 = Sixth Sense. Benefits are cumulative, and level is recalculated as members leave. At creation Duo is 2 troopers, Haris 3, Core 3–5; formation-family limits, AVA and profile conditions still govern. The [official creation exclusions](https://infinitythewiki.com/Fireteams_Chart) prohibit such cases as marker-state members, Peripherals/controllers, Infiltration and Airborne Deployment.

**Qapu restrictions:** **Core 1, Haris 2, Duo unlimited**. Ghulam requires ≥1 Ghulam (up to five Ghulams); Alguaciles max four, Odalisques and Sekban max two each. Qapu Khalqi needs ≥1 **Odalisque, Sekban, Djanbazan or Azra'il** (required-choice rows), with Azra'il capped at three. **Djanbazan/Azra'il do not themselves gain the parenthetical (Qapu Khalqi) tag**. Bekçileri needs ≥1 **Janissary or Kaplan** (Odalisque, Sekban and Wild Bill each max one); there is no separate Kaplan team. Druze Bayram Security needs ≥1 Druze and allows Arslan max one. **Zırhlı is Duo only**, needs a legal armor/Scarface–Cordelia required-choice entry, and can add at most one Odalisque or Sekban (or permitted Wildcard). Hafza max four; Burkut max three; Korsan **FTO** max three; Rafiq **FTO option 3** max one; Laxmee max one; Leila max one; Rouhani max one, subject to team type and AVA. **No link permission from an FTO name alone:** Fiddler/Claire remain outside Qapu's standard Fireteam chart. All displayed Qapu/Bekçileri counts-as labels affect *Level*, but do not lift the originating team's required-choice condition.

**Ancillary-Peripheral restriction — Zırhlı:** Shakush TAG options contain a **Jandab Peripheral (Ancillary)**. A Shakush may join a legal Zırhlı Duo while Jandab has **not deployed** (or is Disconnected/Null); deploying/reconnecting it removes its Controller from the Fireteam. The Fireteam chart permits Shakush, but it does **not** waive the operational peripheral restriction. [N5.3 Peripheral rule](https://infinitythewiki.com/Peripheral).

**Evidence convention:** **Played** means membership/structure was described in the cited repository battle-report digest or linked video; exact modern options may be illustrative. **Recommended** is a legal inference from the pinned chart, not an independently verified battle-report list. **Best** is a tactical recommendation, not a measured win rate.

| ID | Formation / size | Exact profiles (each pts/SWC) | Total pts/SWC | FT Level | Evidence and role |
|---|---|---|---:|---:|---|
| Q1 | **Duo** · Qapu Khalqi · Djanbazan twin guns | Djanbazan AP/Shock Sniper **27/0.5** + Djanbazan HMG **31/1.5** | **58/2** | **2** | **Best visor ARO/active Duo**; [played #006](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md), [Burn City Brawl tournament video](https://www.youtube.com/watch?v=9BA7lqd1PMA) |
| Q2 | **Duo** · Bekçileri · Missile and hacker | Janissary Missile Launcher **36/1.5** + Laxmee HD+ **24/0.5** | **60/2** | **2** | **Played #025**; [report](../../notes/battle-reports/021-030-n5-battle-report-tactical-analysis.md); Laxmee counts as Janissary |
| Q3 | **Duo** · Zırhlı · Iguana escort | Iguana AP HMG **64/1.5** + Odalisque Disco Baller **21/0** | **85/1.5** | **1** | Recommended TAG plus vision/escort; Zırhlı **Duo only** |
| Q4 | **Duo** · Zırhlı · Scarface/Cordelia bundle | Scarface + Cordelia Turner (bundled two models; option 2 AP HMG) **76/1.5** | **76/1.5** | **1** | Legal two-model **bundled** purchase, not two separately bought 76-point troops; chart names both; level 1 is conservative as they are distinct named members |
| Q5 | **Duo** · Druze Bayram Security · Druze direct fire | Druze HMG **28/1.5** + Druze Killer Hacker / Pitcher **23/0** | **51/1.5** | **2** | Recommended gun + KHD network |
| Q6 | **Duo** · Qapu Khalqi · Cheap full Qapu group | Odalisque Disco Baller **21/0** + Sekban Doctor (+1; NCO) **23/0** | **44/0** | **2** | Recommended support Duo: both count as Qapu Khalqi |
| Q7 | **Haris** · Qapu Khalqi · Azra'il command and hacking | Azra'il AP HMG **37/1.5** + Hafza LT (+1 Order) **19/0** + Laxmee HD+ **24/0.5** | **80/2** | **2** | **Played #006 mobile-scoring list**; [report](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md); Hafza/Laxmee form the Level 2 group; Azra'il is **not** (Qapu Khalqi) |
| Q8 | **Haris** · Bekçileri · Kaplan command and hacking | Kaplan Heavy Rocket Launcher **20/1.5** + Hafza LT (+1 Order) **19/0** + Laxmee HD+ **24/0.5** | **63/2** | **2** | **Played #006 alternate list**, not simultaneously with Q7; [report](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md); Hafza/Laxmee count as Janissary |
| Q9 | **Haris** · Qapu Khalqi · LT/NCO/Disco scoring | Sekban Specialist Operative (NCO) **24/0** + Odalisque Disco Baller **21/0** + Hafza LT (+1 Order) **19/0** | **64/0** | **3** | **Best compact command Haris**, Level 3: all three count as Qapu Khalqi; LT and NCO interact outside the level calculation |
| Q10 | **Haris** · Bekçileri · Janissary specialist shield | Janissary HMG **38/1.5** + Odalisque Paramedic **21/0** + Laxmee HD+ **24/0.5** | **83/2** | **3** | **Best protected specialist Haris**; Janissary + Odalisque + Laxmee all count as Janissary |
| Q11 | **Haris** · Druze Bayram Security · E/M network and Disco | Druze Hacking Device / Pitcher **25/0.5** + Druze E/M Grenade Launcher **24/1** + Arslan MULTI Rifle + Disco **35/0** | **84/1.5** | **3** | Recommended three matching Druze members (Arslan counts as Druze) |
| Q12 | **Haris** · Ghulam · Smoke/Disco/KHD | Ghulam NCO Smoke GL **15/1** + Odalisque Disco Baller **21/0** + Leila Sharif KHD **22/0** | **58/1** | **3** | **Best efficient pure-count Ghulam Haris**: Odalisque and Leila count as Ghulam |
| Q13 | **Core (4)** · Qapu Khalqi · Sekban NCO compact Core | Sekban Spitfire (NCO) **28/1.5** + Sekban Doctor (+1; NCO) **23/0** + Odalisque Disco Baller **21/0** + Hafza LT (+1 Order) **19/0** | **91/1.5** | **4** | Recommended Level 4, all share Qapu equivalence |
| Q14 | **Core (4)** · Bekçileri · Janissary TinBot + MSV support | Janissary HMG **38/1.5** + Janissary BSG + TinBot **28/0** + Odalisque Paramedic **21/0** + Laxmee HD+ **24/0.5** | **111/2** | **4** | Recommended protected Level 4 shooting and mission shell |
| Q15 | **Core (4)** · Ghulam · Lean Ghulam-equivalent Core | Ghulam NCO Smoke GL **15/1** + Ghulam Doctor (+1) **15/0** + Odalisque Disco Baller **21/0** + Leila Sharif KHD **22/0** | **73/1** | **4** | **Best economical Level 4 utility Core**; all four count as Ghulam |
| Q16 | **Core (5)** · Qapu Khalqi · Qapu full-spectrum Core | Sekban Red Fury (NCO) **27/1** + Sekban Doctor (+1; NCO) **23/0** + Odalisque Disco Baller **21/0** + Hafza LT (+1 Order) **19/0** + Laxmee HD+ **24/0.5** | **114/1.5** | **5** | **Best Level 5 hybrid Qapu Core**; all five share Qapu equivalence (not five identical units) |
| Q17 | **Core (5)** · Ghulam · Level 5 cheap medical/ARO | Ghulam Missile Launcher **17/1.5** + Ghulam Doctor (+1) **15/0** + Ghulam rifle Lieutenant **11/0** + Odalisque Disco Baller **21/0** + Leila Sharif KHD **22/0** | **86/1.5** | **5** | **Best cheap Level 5 Ghulam Core**; Ghulam ×3, Odalisque/Leila count as Ghulam |
| Q18 | **Core (5)** · Bekçileri · Janissary layered protection | Janissary HMG **38/1.5** + Janissary BSG + TinBot **28/0** + Odalisque Paramedic **21/0** + Laxmee HD+ **24/0.5** + Rafiq Remote FTO Red Fury **19/0.5** | **130/2.5** | **5** | Recommended Level 5; **FTO Rafiq option 3 only** counts as Janissary |
| Q19 | **Core (5)** · Druze Bayram Security · All-Druze network Core | Druze HMG **28/1.5** + Druze Hacking Device/Pitcher **25/0.5** + Druze E/M Grenade Launcher **24/1** + Druze Combi Rifle **20/0** + Arslan MULTI Rifle + Disco **35/0** | **132/3** | **5** | Recommended Level 5 all-Druze equivalence; substantial points and SWC |
| Q20 | **Core (5)** · Qapu Khalqi · Djanbazan mixed Core | Djanbazan HMG **31/1.5** + Djanbazan Doctor (+1) **26/0** + Hafza LT (+1 Order) **19/0** + Laxmee HD+ **24/0.5** + Odalisque Disco Baller **21/0** | **121/2** | **3** | Illustrates **five models but only Level 3**: Qapu-equivalent trio versus two Djanbazan; neither Djan counts as Qapu |

**Video-level provenance:** the [Qapu tournament playthrough](https://www.youtube.com/watch?v=9BA7lqd1PMA) and the [#006 digest](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md) distinguish the **Azra'il/Hafza/Laxmee Haris** and the **Kaplan/Hafza/Laxmee alternate-list Haris**. They were **not two Harises simultaneously in the same list**, despite Qapu's present capacity for two. The [Ramah/Haqq N5 episode and Haqq tactics index](https://forum.corvusbelli.com/threads/n5-recap-haqqislam-tacticas.43463/) supply edition context, not independent proof of any unsourced option here. Qapu's pinned metadata says `discontinued` although its N5.3 chart remains present.

## Reverse Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| Special Deterrance Group AZRA'IL | 330 | Qapu Khalqi Fireteams (DUO/ HARIS/ CORE): 0–3 *; AZRA'IL |
| BURKUT, Aerospace Engineering Regiment | 1759 | Wildcards: 0–3; BURKUT (Qapu Khalqi) |
| CORREGIDOR ALGUACILES | 296 | Ghulam Fireteams (HARIS/ CORE/ DUO): 0–4; ALGUACIL |
| DJANBAZAN Tactical Group | 306 | Qapu Khalqi Fireteams (DUO/ HARIS/ CORE): 0–5 *; DJANBAZAN |
| DRUZE SHOCK TEAMS | 379 | Druze Bayram Security Fireteams (DUO/ HARIS/ CORE): 1–5; DRUZE |
| GHULAM Infantry | 301 | Ghulam Fireteams (HARIS/ CORE/ DUO): 1–5; GHULAM |
| HAFZA Unit | 326 | Wildcards: 0–4; HAFZA (Ghulam, Qapu Khlaqi, Bekçileri) |
| Husam Operative LEILA SHARIF | 849 | Wildcards: 0–1; LEILA SHARIF (Ghulam) |
| HUSAM SPEC-OPS | 1916 | Ghulam Fireteams (HARIS/ CORE/ DUO): 0–1; HUSAM Spec-Ops |
| 'IGUANA' SQUADRON | 383 | Zırhlı Fireteams (DUO): 0–1 *; IGUANA |
| JANISSARIES | 308 | Bekçileri Fireteams (HARIS/ CORE/ DUO): 0–5 *; JANISSARY (Bekçileri) |
| KORSAN, Corsairs of the Gate | 1758 | Wildcards: 0–3; KORSAN FTO (Bekçileri) |
| KAPLAN TACTICAL SERVICES (KTS) | 338 | Bekçileri Fireteams (HARIS/ CORE/ DUO): 0–5 *; KAPLAN (Bekçileri) |
| LAXMEE, Hacker of Fortune | 1344 | Wildcards: 0–1; LAXMEE (Qapu Khalqi, Bekçileri) |
| Medical Specialist RAHMAN ROUHANI | 1549 | Wildcards: 0–1; ROUHANI |
| ODALISQUES | 324 | Ghulam Fireteams (HARIS/ CORE/ DUO): 0–2; ODALISQUE (Ghulam)<br>Qapu Khalqi Fireteams (DUO/ HARIS/ CORE): 0–5 *; ODALISQUE (Qapu Khalqi)<br>Zırhlı Fireteams (DUO): 0–1; ODALISQUE<br>Bekçileri Fireteams (HARIS/ CORE/ DUO): 0–1; ODALISQUE (Bekçileri) |
| RAFIQ REMOTES | 315 | Wildcards: 0–2; RAFIQ REMOTE FTO (Qapu Khalqi, Bekçileri) |
| SCARFACE & CORDELIA, MERCENARY ARMORED TEAM | 380 | Zırhlı Fireteams (DUO): 0–1 *; SCARFACE<br>Zırhlı Fireteams (DUO): 0–1 *; CORDELIA TURNER |
| Security Chief ARSLAN | 986 | Druze Bayram Security Fireteams (DUO/ HARIS/ CORE): 0–1; ARSLAN (Druze) |
| SEKBAN, Naval Special Unit | 339 | Ghulam Fireteams (HARIS/ CORE/ DUO): 0–2; SEKBAN<br>Qapu Khalqi Fireteams (DUO/ HARIS/ CORE): 0–5 *; SEKBAN (Qapu Khalqi)<br>Zırhlı Fireteams (DUO): 0–1; SEKBAN<br>Bekçileri Fireteams (HARIS/ CORE/ DUO): 0–1; SEKBAN (Bekçileri) |
| SHAKUSH Light Armored Unit | 1546 | Zırhlı Fireteams (DUO): 0–2 *; SHAKUSH |
| TRIPHAMMER, Repurposed Industrial TAG | 1569 | Zırhlı Fireteams (DUO): 0–2 *; TRIPHAMMER |
| WILD BILL, Legendary Gunslinger | 1482 | Bekçileri Fireteams (HARIS/ CORE/ DUO): 0–1; WILD BILL |

## Reinforcement Fireteams — Melek Reaction Group

Linked Reinforcement army: **Melek Reaction Group (Army ID 499)**, source revision `7.26246.158`.

These rows are intentionally separate from the standard Qapu chart. The pinned Reinforcement source exposes `spec` values of **Core 0; Haris 0; Duo 0** while its team rows explicitly declare Core/Haris/Duo eligibility. This reference preserves both facts rather than inventing non-zero global caps.

### Sekban Reinforcement Fireteams

**Types explicitly listed by Army:** Core, Haris, Duo

| Entry | Min | Max | Note |
|---|---:|---:|---|
| SEKBAN REINF. | 1 | 4 | — |
| ODALISQUE REINF. | 0 | 2 | — |
| HAKIM FTO REINF. | 0 | 2 | FTO profiles |
| KORSAN REINF. | 0 | 2 | FTO |
| HAWWA' REINF. | 0 | 2 | — |

### Azra'il Reinforcement Fireteam

**Type explicitly listed by Army:** Duo

| Entry | Min | Max | Note |
|---|---:|---:|---|
| AZRA'IL REINF. | 1 | 2 | — |
| HAWWA' REINF. | 0 | 1 | — |

### Reinforcement Wildcards

| Entry | Max | Counts as / note |
|---|---:|---|
| HAFZA REINF. | 2 | Sekban Reinforcement |
| BURKUT REINF. | 2 | Sekban Reinforcement |
| DJANBAZAN REINF. | 1 | — |
| RAFIQ REMOTE REINF. | 1 | — |
| LEILA SHARIF REINF. | 1 | — |
| ROUHANI REINF. | 1 | — |

Melek Reaction Group source units also include Reinforcement Al Hawwa, Nasmat, Hakim, Korsan, Odalisque, Sekban, Azra'il and the other entries referenced above. Reinforcement Wildcards are not merged into standard Qapu Wildcards.

## Validation notes

- Standard roster count reconciled to **38** ordinary Qapu Khalqi entries after excluding `Husam Spec-Ops`, `Haqqislam Team-Ops`, and generic empty-faction `merc-*` catalog entries.
- Army ID `403` is explicitly marked `discontinued: true` in the pinned N5 Army metadata; this reference nevertheless uses the complete current N5 roster and Fireteam data shipped for that Army ID.
- Every standard `fireteamChart` family from Army revision `7.26246.158` is represented: Ghulam, Qapu Khalqi, Zırhlı, Bekçileri, Druze Bayram Security, and Wildcards.
- Fireteam limits are preserved exactly for the standard sectorial: Core 1, Haris 2, Duo unlimited.
- Qapu Khalqi, Zırhlı, and Bekçileri `required: true` rows are preserved as required-choice sets rather than cumulative requirements.
- `KORSAN FTO` and `RAFIQ REMOTE FTO` profile restrictions are preserved.
- `Fiddler FTO` and `CLAIRE LAZHARI FTO` are not granted Fireteam access because the canonical Qapu chart contains no row for those units.
- The Scarface & Cordelia roster entry remains a bundled Army-list choice even though the Zırhlı chart names Scarface and Cordelia in separate rows.
- Linked Reinforcement army resolves to **Melek Reaction Group (499)**. Its chart is kept separate, including the unusual current source combination of `spec` values 0/0/0 and explicitly typed Fireteam rows.
- Source data and Fireteam normalization were rechecked on **2026-10-15** against the pinned Army snapshot and InfinityDB commit listed in the front matter.

**Tactical and purchasing analysis:** [Qapu Khalqi faction notes](../../notes/factions/qapu-khalqi.md). The roster, profile, Fireteam and validation sections above remain authoritative.
