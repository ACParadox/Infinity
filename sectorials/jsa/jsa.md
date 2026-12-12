---
schema_version: 1
reference_type: faction
status: partial
sectorial_id: 1101
sectorial_slug: jsa
sectorial_name: Vanilla JSA
parent_faction: JSA
parent_faction_id: 1101
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-16
coverage: "43 standard Army-1101 logical units; complete standard profiles/loadouts and vanilla AVA; optional Kaizoku Spec-Ops and JSA Team-Ops hooks; complete Vanilla JSA Fireteam chart and reverse access index; roster identity/peripheral notes; linked JSA Reinforcements Army 1199 boundary"
---

# Vanilla JSA — N5.3 faction reference

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.480` (initial release).

- **Mushashi:** Regular FTO option 2 absent from standard Army 1101 in the November 25 raw snapshot; only Irregular option 1 remains.
- **Ryūken:** Surprise Attack (-3) is common to all options, including both SMG options.
- **Ioann Bann:** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); classification Character; Grenades option 33 pts.

### Shadowcrow Operator — ID 1942

**AVA 1 · HI · Regular · Cube · Hackable** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. BS Attack (+1SD), Mimetism (-3), Stealth, Specialist Operative, Immunity (Shock), No Wound Incapacitation, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout |
|---:|---:|---|
| 1 | 30 | 0 | FTO; Thunderbolt, Drop Bears, D-Charges, Breaker Pistol (PS=6), CC Weapon; BS Attack (Continuous Damage) |
| 2 | 31 | 0 | E/Mitter, Drop Bears, D-Charges, Assault Pistol (PS=6), CC Weapon; Parachutist, Combat Jump (PH=13) |
| 9 | 31 | 0 | FTO; AP Thunderbolt, CrazyKoala, D-Charges, Breaker Pistol (PS=6), CC Weapon |

FTO access requires the new chart.


## Overview and provenance

**Faction pick/avoid research (23 Oct 2026):** [Transcript-backed three-JSA-sectorial must-have, go-to and avoid comparison](../../notes/factions/references/vanilla-jsa_refs.md#must-have--go-to--avoid--source-backed-recommendations-2026). Opinions are tactical evidence, not alterations to the canonical roster and Fireteam rules.

**Tactical companion:** [Vanilla JSA — transcript-reviewed list building, opposing opinions, TAGs/REMs and vehicle boundaries](../../notes/factions/vanilla-jsa.md) (research refresh **2026-10-23**). Unit, profile, AVA and Fireteam legality below remain **canonical**.


This file is the repository-native factual reference for **Vanilla JSA / Japanese Secessionist Army (Army ID `1101`)** under the N5.3 baseline. It records the standard Army-1101 roster, profiles/loadouts, vanilla AVA, the current limited vanilla Fireteam chart, optional game-mode hooks, identity/peripheral relations, and the linked JSA Reinforcements boundary.

Primary sources:

- Corvus Belli Army-derived snapshot mirrored by `massayoshi/infinity-army-backup`.
- Pinned source commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b` (`army: N5.3 + ITS18`, committed 2026-09-03).
- Army dataset: `n5/jsa/7.26246.159.json`.
- Source blob: `4024c5e5584464243d28575f4459fefd46d2f8f3`.
- Army version: **7.26246.159**.
- Army ID: **1101**.
- Reinforcements list ID exposed by the dataset: **1199**.
- Cross-check/reference model: InfinityDB commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: **N5.3 + N5 FAQ v0.1**.

Version-selection note: the backup directory also contains `7.2668.375.json`, but that file was committed on 2026-03-09. The selected `7.26246.159.json` was committed on 2026-09-03 and is therefore the later N5.3 snapshot despite lexicographic filename ordering.

Coverage policy:

- The **43 standard logical roster records** whose source faction availability includes Army `1101` are included below.
- Generic Soldier-of-Fortune / mercenary-catalogue records carried in the aggregate payload with `factions: []` are **not** standard Vanilla JSA roster entries and are excluded.
- This means sectorial-only or catalogue-only records such as the current Ōban Yojimbo/Yuan Yuan/Samsa inclusions are not silently imported into Vanilla JSA.
- **Kaizoku Spec-Ops** (`1924`) and **JSA Team-Ops** (`1938`) are optional-mode hooks and are listed separately.
- Composite states and Peripherals stay under their parent logical unit rather than being counted as separate roster entries.
- Fireteam legality comes from the canonical Army-1101 chart below. Ōban and Shindenbutai Fireteam charts do not apply to Vanilla JSA.

## Faction summary

| Field | Value |
|---|---|
| Faction | Vanilla JSA |
| Parent faction | JSA |
| Army ID | `1101` |
| Rules baseline | N5.3 + FAQ v0.1 |
| Army source | `7.26246.159` |
| Standard logical roster records | 43 |
| Optional-mode records | Kaizoku Spec-Ops; JSA Team-Ops |
| Linked Reinforcement roster | JSA Reinforcements, Army ID `1199` |
| Fireteam chart | yes — limited vanilla chart |

## Fireteam chart limits and faction-level restrictions

Current army-wide limits: **Core 0; Haris 1; Duo 2**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows. The sole Wildcard is Shadowcrow FTO (options 1 and 9), maximum one per Fireteam. [Curated Fireteams covering all 14 eligible leaders](../../notes/factions/VJSA/vanilla-jsa-fireteams.md).

## Standard roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

`Total` below represents source AVA `255`.

| Unit ID | Unit | AVA | Type | Classification | Regularity | Notes |
|---:|---|---:|---|---|---|---|
| 996 | Ryūken Unit-9 | 2 | MI | Spec. Trained Troops | Regular | Camo/FD attack profiles; KHD option |
| 157 | Oniwaban | 1 | SK | Elite Troops | Regular | Hidden Deployment infiltrator |
| 1789 | Genbutai | 1 | MI | Veteran Troops | Regular | Engineer / specialist / NCO options |
| 1822 | Shizoku Kōgeki-tai | 1 | HI | Veteran Troops | Regular | JSA Fireteams I, **FTO 1–2 only** |
| 50 | Warcors | 1 | LI | Mercenary Troops | Irregular | Journalist |
| 1791 | Sōhei Tsugekitai | 1 | MI | Veteran Troops | Regular | Frenzy; MA3 |
| 223 | Miyamoto Mushashi | 1 | WB | Character | Irregular | JSA Fireteams I |
| 1829 | Shurayuki | 1 | MI | Veteran Troops | Regular | JSA Fireteams I/II |
| 162 | Yáopú Pangguling | 2 | REM | Support Troops | Regular | Baggage / EVO / Repeater |
| 160 | Yáoxiè Lù Duān | 2 | REM | Support Troops | Regular | Holoprojector, MSV1 |
| 154 | Karakuri Special Project | 2 | HI | Spec. Trained Troops | Regular | JSA Fireteams II |
| 144 | Keisotsu Butai | Total | LI | Line Troops | Regular | cheap line infantry |
| 1830 | Atom Aibōt | 2 | REM | Support Troops | Regular | Sensor/FO/Repeater |
| 1832 | Uran Aibōt | 1 | REM | Support Troops | Regular | Guided Missile Launcher |
| 161 | Yáozăo | 3 | REM | Support Troops | Peripheral | Servant |
| 167 | Raiden Seibutai | 3 | MI | Elite Troops | Regular | Hidden Deployment heavy weapon |
| 163 | Shinobu Kitsune | 1 | SK | Character | Regular | elite Hidden Deployment infiltrator |
| 1940 | Ioann Bann | 1 | WB | Character | Irregular | JSA Fireteams I |
| 1790 | Kyoshō Saibāyunitto | 1 | LI | Spec. Trained Troops | Regular | HD/KHD |
| 158 | Tokusetsu Butai | 2 | LI | Support Troops | Regular | Doctor/Engineer |
| 1817 | Senku Troops | 5 | LI | Line Troops | Regular | Lt/FO/Paramedic/Commlink options |
| 1826 | Nokizaru Unit | 1 | SK | Spec. Trained Troops | Regular | MSV1; KHD/FO |
| 159 | Yáoxiè Rui Shi | 2 | REM | Support Troops | Regular | JSA Fireteams II |
| 1788 | Mechazoid Sōkōrentai | 1 | TAG | Mechanized Troops | Regular | JSA Fireteams I; Tactical Awareness |
| 1002 | Daiyōkai Dengekitai | 1 | HI | Headquarters Troops | Regular | JSA Fireteams I/II; NCO |
| 999 | Tankō Zensenbutai | 2 | HI | Line Troops | Regular, Impetuous | heavy ARO/assault infantry |
| 1823 | Hatamoto Imperial Guard | 1 | HI | Headquarters Troops | Regular | NCO; Lt +1 Order/+1 SWC options |
| 147 | Kempeitai | 2 | LI | Spec. Trained Troops | Regular | Chain of Command / MSV2 options |
| 668 | Saito Tōgan | 1 | SK | Character | Regular | Hidden Deployment, smoke |
| 1821 | Jizamurai Hanryodan | 1 | MI | Elite Troops | Regular | JSA Fireteams I |
| 156 | O-Yoroi Kidobutai | 1 | TAG | Mechanized Troops | Regular | JSA Fireteams I; Tactical Awareness |
| 1827 | Kyojin Killers | 1 | SK | Spec. Trained Troops | Irregular | FD assault skirmisher |
| 1833 | Robio Aibōt | 1 | REM | Support Troops | Regular | Repeater |
| 164 | Takeshi “Neko” Oyama | 1 | HI | Character | Regular | JSA Fireteams II; Tactical Awareness |
| 1019 | Yuriko Oda | 1 | LI | Character | Regular | JSA Fireteams I/II, **FTO 1–2 only** |
| 1820 | Teishin Guntai | 2 | MI | Spec. Trained Troops | Regular | Combat Jump; HD/KHD/FO |
| 1825 | Kurayami Ninjas | 1 | SK | Spec. Trained Troops | Regular | Hidden Deployment; HD |
| 1828 | Taguraidā, JSA TAG Support Pilots | 1 | LI | Support Troops | Regular | Mechazoid/O-Yoroi pilot profiles |
| 149 | Aragoto Senkenbutai | 2 | LI | Spec. Trained Troops | Regular, Impetuous | fast attack/hacker bike |
| 1831 | Garon Aibōt | 2 | REM | Support Troops | Regular | Total Reaction / smoke GL option |
| 135 | Ninjas | 2 | SK | Spec. Trained Troops | Regular | Hidden Deployment; HD/KHD/FO |
| 152 | Domaru Butai | 2 | HI | Line Troops | Regular | JSA Fireteams I/II |
| 773 | Shikami | 2 | HI | Elite Troops | Regular | Eclipse; mobile specialist |

### Optional-mode entries

| Unit ID | Unit | Mode | Standard roster status |
|---:|---|---|---|
| 1924 | Kaizoku Spec-Ops | Infinity Spec-Ops | optional only |
| 1938 | JSA Team-Ops | Infinity Team-Ops | optional only |

## Unit details

Notation: stats are `MOV CC BS PH WIP ARM BTS W/STR S`. Source option IDs are retained because profile legality and otherwise-similar loadouts can depend on them.

### Ryūken Unit-9 — `ryuken-unit-9`

**November 25 profile correction (overrides archived fields):** Surprise Attack (-3) is common to all options, including both SMG options.

**Unit ID:** 996 — **AVA:** 2 — MI, Spec. Trained Troops, Regular.  
**Stats:** `10-10 17 12 11 14 2 3 1 2`.  
**Rules/equipment:** X-Visor, Courage, Mimetism (-6), Minelayer, Decoy (1).

- **Option 1:** **23 / 1.5** — Heavy Rocket Launcher, Shock Mine, Heavy Pistol, CC Weapon; Surprise Attack (-3), Camouflage (1 Use).
- **Option 2:** **22 / 0.5** — Submachine Gun, Shock Mine, D-Charges, Breaker Pistol (+1B), CC Weapon; Forward Deployment (+20).
- **Option 3:** **25 / 0.5** — option-2 weapons; Killer Hacking Device, Hacker; Forward Deployment (+20).

### Oniwaban — `oniwaban`

**Unit ID:** 157 — **AVA:** 1 — SK, Elite Troops, Regular.  
**Stats:** `10-10 24 11 12 14 1 0 1 2`.  
**Rules:** Martial Arts L4, Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+5), Infiltration (PH=18), Mimetism (-6), Stealth, Terrain (Total).

- **Option 1:** **30 / 0** — Boarding Shotgun, Nanopulser, Pistol, Monofilament CC Weapon, E/M CC Weapon (PS=5).
- **Option 2:** **29 / 0** — Submachine Gun, Nanopulser, Pistol, Monofilament CC Weapon, E/M CC Weapon (PS=5).
- **Option 3 Lieutenant:** **30 / 1** — option-1 weapons; Lieutenant.

### Genbutai — `genbutai`

**Unit ID:** 1789 — **AVA:** 1 — MI, Veteran Troops, Regular.  
**Stats:** `10-10 18 13 11 13 3 6 1 2`.  
**Rules:** BS Attack (SR-1), Warhorse, Immunity (AP), Immunity (Shock), Religious Troop.

- **Option 1:** **18 / 0** — Boarding Shotgun, Chain-colt, Breaker Pistol, PARA CC Weapon (-6).
- **Option 2:** **23 / 0** — Engineer, GizmoKit; Submachine Gun, Panzerfaust, D-Charges, Breaker Pistol, PARA CC Weapon (-6).
- **Option 3:** **26 / 0** — Specialist Operative; MULTI Rifle, Heavy Flamethrower, D-Charges, Breaker Pistol, PARA CC Weapon (-6).
- **Option 4:** **20 / 0** — Paramedic, MediKit; Boarding Shotgun, Chain-colt, Breaker Pistol, PARA CC Weapon (-6).
- **Option 5:** **29 / 1** — NCO; Red Fury, Breaker Pistol, PARA CC Weapon (-6).

### Shizoku Kōgeki-tai — `shizoku-kogeki-tai`

**Unit ID:** 1822 — **AVA:** 1 — HI, Veteran Troops, Regular.  
**Stats:** `15-5 22 13 14 13 5 6 2 2`.  
**Rules/equipment:** Hackable; Martial Arts L3, Berserk, Courage, Dodge (+5), Frenzy, Mimetism (-3), Stealth.

- **Option 1 — SHIZOKU FTO:** **43 / 1.5** — AP HMG, Chain Rifle, Pistol, AP + DA CC Weapon.
- **Option 2 — SHIZOKU FTO:** **33 / 1.5** — Heavy Rocket Launcher (+1B), Assault Pistol, AP + DA CC Weapon.
- **Option 3:** **38 / 1.5** — option-2 weapons; Strategic Deployment; non-FTO.
- **Fireteam:** JSA Fireteams I, **options 1–2 only**.

### Warcors — `warcors-war-correspondents`

**Unit ID:** 50 — **AVA:** 1 — LI, Mercenary Troops, Irregular.  
**Stats:** `10-10 11 9 11 13 0 0 1 2`. Journalist.

- **Option 1:** **3 / 0** — Flash Pulse, Stun Pistol, PARA CC Weapon (-3); 360º Visor.
- **Option 2:** **3 / 0** — Flash Pulse, Stun Pistol, PARA CC Weapon (-3); Sixth Sense.

### Sōhei Tsugekitai — `s-hei-tsugekitai`

**Unit ID:** 1791 — **AVA:** 1 — MI, Veteran Troops, Regular.  
**Stats:** `10-10 23 11 13 13 3 3 1 2`.  
**Rules:** Frenzy, Martial Arts L3, Dodge (+5), Immunity (Shock), Stealth, Religious Troop.

- **Option 1:** **16 / 0** — Submachine Gun, Grenades, Pistol, AP + Shock CC Weapon.
- **Option 2:** **16 / 0** — Pulzar, Grenades, Assault Pistol, AP + Shock CC Weapon.

### Miyamoto Mushashi — `miyamoto-mushashi`

**Unit ID:** 223 — **AVA:** 1 — WB, Character, Irregular (November 25 raw snapshot).  
**Stats:** `15-10 25 9 14 15 1 3 1 2`.  
**Rules:** Martial Arts L5, CC Attack (AP), Courage, Dodge (+5), Immunity (ARM), Stealth, No Wound Incapacitation.

- **Option 1:** **21 / 0** — Irregular; Chain Rifle, Tactical Bow, Flash Pulse, Pistol, EXP CC Weapon (PS=4).
- **November 25 correction:** archived Regular FTO option 2 (25/0.5) is absent from standard Army 1101 revision 7.26329.480; do not select it.
- **Fireteam:** JSA Fireteams I. The vanilla chart names the unit without an FTO-only restriction; only the Irregular option 1 exists in November.

### Shurayuki — `shurayuki`

**Unit ID:** 1829 — **AVA:** 1 — MI, Veteran Troops, Regular.  
**Stats:** `10-10 23 12 12 13 2 3 1 2`.  
**Rules/equipment:** Holomask, X-Visor; Martial Arts L4, Courage, Dodge (+5), Immunity (Shock), Stealth, No Wound Incapacitation, Religious Troop.

- **Option 1:** **30 / 0** — MULTI Rifle, Nanopulser, Pistol, Viral CC Weapon.
- **Fireteams:** JSA Fireteams I and II.

### Yáopú Pangguling — `yaopu-pangguling`

**Unit ID:** 162 — **AVA:** 2 — REM, Support Troops, Regular.  
**Stats:** `10-10 13 11 10 13 2 3 STR1 4`.  
**Rules/equipment:** Baggage, Remote Presence, Courage.

- **Option 1:** **8 / 0** — Deactivator, Repeater; PARA CC Weapon (-3).
- **Option 2:** **14 / 0.5** — EVO Hacking Device, Hacker; PARA CC Weapon (-3).
- **Option 3:** **17 / 0** — Repeater, Total Reaction; Combi Rifle, PARA CC Weapon (-3).
- **Option 4 — PANGGULING FTO:** **12 / 0** — Repeater; Light Shotgun, PARA CC Weapon (-3). The vanilla chart has no Pangguling row.

### Yáoxiè Lù Duān — `yaoxie-lu-duan`

**Unit ID:** 160 — **AVA:** 2 — REM, Support Troops, Regular.  
**Stats:** `15-10 13 12 10 13 1 6 STR1 4`.  
**Rules/equipment:** Holoprojector, Multispectral Visor L1, Remote Presence, Courage, Surprise Attack (-3), BS Attack (+1B).

- **Option 1:** **24 / 0** — Mk12, Heavy Flamethrower, E/M Mine, PARA CC Weapon (-3).
- **Option 2:** **20 / 0** — Thunderbolt, E/M Carbine, E/M Mine, PARA CC Weapon (-3).

### Karakuri Special Project — `karakuri-special-project`

**Unit ID:** 154 — **AVA:** 2 — HI, Spec. Trained Troops, Regular; Structure 3.  
**Stats:** `10-10 10 13 10 13 3 6 STR3 2`.  
**Rules:** Courage, GizmoKit (PH=12), Immunity (Enhanced), Forward Observer, Remote Presence.

- **Option 1:** **31 / 0** — Heavy Shotgun, Chain Rifle, Panzerfaust, Flash Pulse, Pistol, CC Weapon.
- **Option 3:** **35 / 0** — MULTI Rifle, Chain Rifle, Panzerfaust, Flash Pulse, Pistol, CC Weapon.
- **Option 4:** **38 / 0** — Mk12, Chain Rifle, Panzerfaust, Flash Pulse, Pistol, CC Weapon.
- **Option 5:** **31 / 0** — E/Mitter, Chain Rifle, Panzerfaust, Flash Pulse, Pistol, CC Weapon.
- **Fireteam:** JSA Fireteams II.

### Keisotsu Butai — `keisotsu`

**Unit ID:** 144 — **AVA:** Total (`255`) — LI, Line Troops, Regular.  
**Stats:** `10-10 17 11 10 12 1 0 1 2`. Courage.

- **Option 1:** **10 / 0** — Combi Rifle, Pistol, CC Weapon.
- **Option 2:** **18 / 1** — HMG, Pistol, CC Weapon.
- **Option 3:** **15 / 1.5** — Missile Launcher, Pistol, CC Weapon.
- **Option 4:** **16 / 0.5** — Hacker, Hacking Device, ECM: Hacker (-6); Combi Rifle, CrazyKoala, Pistol, CC Weapon.
- **Option 7:** **11 / 0** — Forward Observer; Combi Rifle, Flash Pulse, Pistol, CC Weapon.
- **Option 8:** **12 / 0** — Paramedic, MediKit; Combi Rifle, Pistol, CC Weapon.
- **Option 9 Lieutenant:** **10 / 0.5** — Combi Rifle, Pistol, CC Weapon.
- **Option 10:** **12 / 0** — Commlink (+1), Specialist Operative; Combi Rifle, Pistol, CC Weapon.
- **Option 11:** **9 / 0** — AP Rifle, Pistol, CC Weapon.
- **Option 12:** **12 / 0** — Thunderbolt, Pistol, CC Weapon; BS Attack (-3 source modifier).
- **Option 13 Lieutenant:** **9 / 0.5** — AP Rifle, Pistol, CC Weapon.

### Atom Aibōt — `atom-aib-t`

**Unit ID:** 1830 — **AVA:** 2 — REM, Support Troops, Regular.  
**Stats:** `15-10 13 11 10 13 0 3 STR1 3`.  
**Rules/equipment:** Deactivator, Repeater, Triangulated Fire, Courage, Forward Observer, Remote Presence.

- **Option 1:** **15 / 0** — Combi Rifle, Flash Pulse, PARA CC Weapon (-3); Sensor.
- **Option 2:** **17 / 0** — Combi Rifle (source modifier retained), Flash Pulse (+1B), PARA CC Weapon (-3).

### Uran Aibōt — `uran-aib-t`

**Unit ID:** 1832 — **AVA:** 1 — REM, Support Troops, Regular.  
**Stats:** `15-10 13 12 10 13 0 3 STR1 3`.  
**Rules:** BS Attack (Guided), Courage, Remote Presence.

- **Option 1:** **16 / 1.5** — Missile Launcher, PARA CC Weapon (-3).

### Yáozăo — `yaozao`

**Unit ID:** 161 — **AVA:** 3 — REM, Support Troops; Peripheral (Servant).  
**Stats:** `15-10 11 8 10 13 0 3 STR1 1`.  
**Rules:** Peripheral (Servant), Courage, Mimetism (-3).

- **Option 1:** **3 / 0** — PARA CC Weapon (-3); no Order of its own.

### Raiden Seibutai — `raiden-seibutai`

**Unit ID:** 167 — **AVA:** 3 — MI, Elite Troops, Regular.  
**Stats:** `10-10 16 13 11 13 3 3 1 2`.  
**Rules/equipment:** X-Visor; Hidden Deployment, Minelayer, Mimetism (-3), Surprise Attack (-3), Immunity (Shock), Courage.

- **Option 2:** **25 / 1.5** — Heavy Rocket Launcher, Shock Mine, Breaker Pistol, CC Weapon.
- **Option 3:** **33 / 2** — Missile Launcher, Shock Mine, Breaker Pistol, CC Weapon.

### Shinobu Kitsune — `oniwaban-shinobu-kitsune`

**Unit ID:** 163 — **AVA:** 1 — SK, Character, Regular.  
**Stats:** `10-10 25 12 13 14 1 3 1 2`.  
**Rules:** Martial Arts L5, Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+5), Infiltration (PH=19), Mimetism (-6), Stealth, Terrain (Total), Climbing Plus.

- **Option 1:** **44 / 0.5** — Combi Rifle, Nanopulser, Smoke Grenades, Pistol, Monofilament CC Weapon.
- **Option 2 Lieutenant:** **44 / 0.5** — same loadout; Lieutenant.

### Ioann Bann, Varangian Dog-Warrior — `ioann-bann-varangian-dog-warrior`

**November 25 profile correction (overrides archived fields):** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); classification Character; Grenades option 33 pts.

**Unit ID:** 1940 — **AVA:** 1 — WB, Character, Irregular.

| State | MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dogface | 15-10 | 22 | 11 | 14 | 13 | 2 | 3 | 3 | 2 |
| Dog-Warrior | 15-10 | 23 | 11 | 16 | 13 | 4 | 3 | 3 | 6 |

**Rules:** Martial Arts L3, Berserk, Dodge/Immunity transformation package, No Cover, Super-Jump, Religious Troop, Impetuous as encoded by the source states.

- **Option 2:** **33 / 0** — Chain Rifle (PS=6), Viral Tactical Bow (+1SD), Grenades, AP Heavy Pistol (+1B), AP + T2 CC Weapon.
- **Fireteam:** JSA Fireteams I.

### Kyoshō Saibāyunitto — `kyosh-saibayunitto`

**Unit ID:** 1790 — **AVA:** 1 — LI, Spec. Trained Troops, Regular.  
**Stats:** `10-10 17 11 10 13 1 6 1 2`.  
**Base:** Hacker with source upgrade `Total Control (SR-2)`.

- **Option 1:** **20 / 0.5** — Hacking Device; Combi Rifle, Cybermine, Breaker Pistol, CC Weapon.
- **Option 2:** **20 / 0** — Killer Hacking Device; MULTI Rifle, Cybermine, Breaker Pistol, CC Weapon.

### Tokusetsu Butai — `tokusetsu-butai`

**Unit ID:** 158 — **AVA:** 2 — LI, Support Troops, Regular.  
**Stats:** `10-10 15 11 10 13 1 0 1 2`. Courage.

- **Option 1:** **14 / 0** — Doctor, MediKit; Combi Rifle, Pistol, CC Weapon.
- **Option 2:** **14 / 0** — Engineer, Deactivator, GizmoKit; Combi Rifle, D-Charges, Pistol, CC Weapon.
- **Option 3:** **15 / 0** — Engineer, Deactivator, GizmoKit, Deployable Cover; option-2 weapons.
- **Option 4:** **17 / 0** — Engineer, Deactivator, GizmoKit; Combi Rifle, D-Charges, Armed Turret (Combi Rifle), Pistol, CC Weapon.

### Senku Troops — `senku-troops`

**Unit ID:** 1817 — **AVA:** 5 — LI, Line Troops, Regular.  
**Stats:** `10-10 15 11 10 12 0 3 1 2`. Courage.

- **Option 1:** **9 / 0** — Combi Rifle, Pistol, CC Weapon.
- **Option 2:** **17 / 1** — HMG, Pistol, CC Weapon.
- **Option 3:** **11 / 0** — Shock Marksman Rifle, Pistol, CC Weapon.
- **Option 4:** **11 / 0** — Commlink, Specialist Operative; Combi Rifle, Pistol, CC Weapon.
- **Option 6:** **10 / 0** — Forward Observer; Combi Rifle, Flash Pulse, Pistol, CC Weapon.
- **Option 7:** **11 / 0** — Paramedic, MediKit; Combi Rifle, Pistol, CC Weapon.
- **Option 8 Lieutenant:** **9 / 0.5** — Combi Rifle, Pistol, CC Weapon.

### Nokizaru Unit — `nokizaru-unit`

**Unit ID:** 1826 — **AVA:** 1 — SK, Spec. Trained Troops, Regular.  
**Stats:** `10-10 23 12 12 13 0 6 1 2`.  
**Rules/equipment:** MSV1; Martial Arts L3, Courage, Forward Deployment (+2.5), Mimetism (-3), Stealth, Terrain (Zero-G), Climbing Plus.

- **Option 1:** **30 / 0** — MULTI Marksman Rifle, Silenced Pistol, Shock CC Weapon.
- **Option 2:** **27 / 0** — Submachine Gun, Shock Mine, D-Charges, Silenced Pistol, Shock CC Weapon; Killer Hacking Device.
- **Option 3:** **25 / 0** — Submachine Gun, Flash Pulse, Shock Mine, D-Charges, Silenced Pistol, Shock CC Weapon; Forward Observer.

### Yáoxiè Rui Shi — `yaoxie-rui-shi`

**Unit ID:** 159 — **AVA:** 2 — REM, Support Troops, Regular.  
**Stats:** `15-10 13 12 10 13 1 6 STR1 4`.  
**Rules/equipment:** Remote Presence, Courage, Repeater.

- **Option 1:** **23 / 1** — Spitfire, PARA CC Weapon (-3); Multispectral Visor L2.
- **Option 2:** **21 / 0.5** — Red Fury, Mine Dispenser (Shock), PARA CC Weapon (-3); Multispectral Visor L1.
- **Fireteam:** JSA Fireteams II, max 1.

### Mechazoid Sōkōrentai — `mechazoid-sokorentai`

**Unit ID:** 1788 — **AVA:** 1 — TAG, Mechanized Troops, Regular.  
**Stats:** `15-10 23 13 15 13 6 6 STR3 6`.  
**Rules/equipment:** Hackable; ECM: Guided (-6); Martial Arts L2, BS Attack (SR-1), Tactical Awareness, Combat Instinct, Stealth, Climbing Plus, Religious Troop.

- **Option 1:** **66 / 1.5** — AP HMG, Pulzar, Panzerfaust, EXP CC Weapon; Tactical Awareness; includes Kobaruto.
- **Option 2:** **69 / 1.5** — Spitfire MULTI, Pulzar, Panzerfaust, EXP CC Weapon; Tactical Awareness; includes Kobaruto.
- **Option 3 Lieutenant:** **69 / 1.5** — option-2 weapons; Lieutenant + Tactical Awareness; includes Kobaruto.
- **Kobaruto Hojo-Bot:** Ancillary Peripheral, `10-10 / PH10 / WIP13 / ARM0 / BTS3 / STR1 / S1`; Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Climbing Plus.
- **Fireteam:** JSA Fireteams I.

### Daiyōkai Dengekitai — `daiy-kai-dengekitai`

**Unit ID:** 1002 — **AVA:** 1 — HI, Headquarters Troops, Regular.  
**Stats:** `10-10 21 13 14 13 5 3 2 5`.  
**Rules:** Martial Arts L2, BS Attack (SR-1), Courage, Stealth, No Wound Incapacitation, NCO.

- **Option 1:** **46 / 0** — MULTI Marksman Rifle, Panzerfaust, Pistol, AP + DA CC Weapon (PS=4).
- **Option 2:** **47 / 1** — Red Fury, Panzerfaust, Pistol, AP + DA CC Weapon (PS=4).
- **Option 3:** **50 / 1** — HMG, Panzerfaust, Pistol, AP + DA CC Weapon (PS=4).
- **Fireteams:** JSA Fireteams I and II.

### Tankō Zensenbutai — `tank-zensenbutai`

**Unit ID:** 999 — **AVA:** 2 — HI, Line Troops; Regular, Impetuous.  
**Stats:** `15-5 23 13 13 13 3 3 2 2`.  
**Rules:** Martial Arts L2, Limited Cover, Courage, Dodge (+2.5), Stealth, Impetuous.

- **Option 1:** **18 / 0** — Blitzen, Light Shotgun, Pistol, Monofilament CC Weapon, Shock CC Weapon (PS=6).
- **Option 2:** **19 / 0** — Blitzen, Submachine Gun, Pistol, Monofilament CC Weapon, Shock CC Weapon (PS=6).
- **Option 3:** **19 / 0** — Flammenspeer, Contender, Pistol, Monofilament CC Weapon, Shock CC Weapon (PS=6).
- **Option 4:** **26 / 1.5** — Missile Launcher, Pistol, Monofilament CC Weapon, Shock CC Weapon (PS=6).
- **Option 7:** **19 / 0** — Blitzen, Light Shotgun, Disco Baller, Pistol, Monofilament CC Weapon, Shock CC Weapon (PS=6); Deactivator.

### Hatamoto Imperial Guard — `hatamoto-imperial-guard`

**Unit ID:** 1823 — **AVA:** 1 — HI, Headquarters Troops, Regular.  
**Stats:** `15-5 23 13 13 13 2 6 2 2`.  
**Rules/equipment:** Hackable; Nanoscreen, X-Visor; Martial Arts L4, Natural Born Warrior, Combat Instinct, Mimetism (-3), Specialist Operative, Stealth, Frenzy. Every current loadout has NCO.

- **Option 1:** **34 / 0** — Plasma Carbine, Heavy Pistol, Monofilament CC Weapon, E/M CC Weapon; NCO.
- **Option 2:** **40 / 1** — Red Fury, Heavy Pistol, Monofilament CC Weapon, E/M CC Weapon; NCO.
- **Option 3:** **41 / 1.5** — Spitfire, Heavy Pistol, Monofilament CC Weapon, E/M CC Weapon; NCO.
- **Option 4 Lieutenant:** **36 / +1 SWC** — option-1 weapons; Lieutenant (+1 Order), NCO.
- **Option 5 Lieutenant:** **38 / +1 SWC** — option-2 weapons; Lieutenant (+1 Order), NCO.
- **Option 6 Lieutenant:** **39 / +1 SWC** — option-3 weapons; Lieutenant (+1 Order), NCO.

### Kempeitai — `kempeitai`

**Unit ID:** 147 — **AVA:** 2 — LI, Spec. Trained Troops, Regular.  
**Stats:** `10-10 17 12 10 14 1 0 1 2`.  
**Rules:** Courage, Number 2, Sixth Sense.

- **Option 1:** **22 / 1** — Spitfire, Pistol, CC Weapon, PARA CC Weapon (-3).
- **Option 3:** **20 / 0** — Combi Rifle; Chain of Command.
- **Option 4:** **17 / 0** — Boarding Shotgun; Chain of Command.
- **Option 5:** **22 / 1** — Shock Marksman Rifle; Multispectral Visor L2.

### Saito Tōgan — `saito-togan`

**Unit ID:** 668 — **AVA:** 1 — SK, Character, Regular.  
**Stats:** `10-10 24 11 13 13 1 0 1 2`.  
**Rules/equipment:** Martial Arts L4, Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+2.5), Infiltration, Mimetism (-6), Stealth, Terrain (Total), Bangbomb (+4).

- **Option 1:** **33 / 0** — T2 Boarding Shotgun, Smoke Grenades, Pistol, EXP CC Weapon (PS=4).

### Jizamurai Hanryodan — `jizamurai-hanryodan`

**Unit ID:** 1821 — **AVA:** 1 — MI, Elite Troops, Regular.  
**Stats:** `15-5 23 12 13 13 3 3 1 2`.  
**Rules:** Martial Arts L3, Courage, Combat Instinct, Mimetism (-3), Stealth, Climbing Plus, Immunity (Shock).

- **Option 1:** **21 / 0** — Light Shotgun, Pistol, DA CC Weapon.
- **Option 2:** **21 / 0** — Light Shotgun, Pistol, E/M CC Weapon.
- **Option 3:** **24 / 0** — Light Shotgun, E/Mitter, Pistol, DA CC Weapon.
- **Option 4:** **24 / 0** — Light Shotgun, Thunderbolt, Pistol, DA CC Weapon.
- **Option 5:** **22 / 0** — Submachine Gun, Pistol, DA CC Weapon.
- **Fireteam:** JSA Fireteams I.

### O-Yoroi Kidobutai — `o-yoroi-kidobutai`

**Unit ID:** 156 — **AVA:** 1 — TAG, Mechanized Troops, Regular.  
**Stats:** `15-10 23 14 16 13 7 6 STR3 7`.  
**Rules/equipment:** Hackable; ECM: Guided (-6); Martial Arts L2, BS Attack (SR-1), Courage, Dodge (+5), GizmoKit (PH=11), Minelayer, Tactical Awareness, Stealth.

- **Option 1:** **78 / 1.5** — MULTI HMG, Heavy Flamethrower, CrazyKoala, EXP CC Weapon (PS=3); includes Kobaruto.
- **Option 2 Lieutenant:** **78 / 1.5** — same loadout; Lieutenant; includes Kobaruto.
- **Kobaruto Ancillary Remote:** `10-10 / PH10 / WIP13 / ARM0 / BTS3 / STR1 / S1`; Peripheral (Ancillary), Courage, Dodge (+3), Mimetism (-3), Specialist Operative.
- **Fireteam:** JSA Fireteams I.

### Kyojin Killers — `kyojin-killers`

**Unit ID:** 1827 — **AVA:** 1 — SK, Spec. Trained Troops, Irregular.  
**Stats:** `10-10 21 11 13 12 0 0 1 2`.  
**Rules:** CC Attack (+1B), Surprise Attack (-3), Camouflage (1 Use), Forward Deployment (+20), Mimetism (-3), Stealth, Super-Jump, Terrain (Total), Religious Troop.

- **Option 1:** **18 / 0** — Light Flamethrower, Contender, Pistol, DA CC Weapon.
- **Option 2:** **15 / 0** — Heavy Flamethrower, Flammenspeer, Pistol, DA CC Weapon.

### Robio Aibōt — `robio-aib-t`

**Unit ID:** 1833 — **AVA:** 1 — REM, Support Troops, Regular.  
**Stats:** `15-15 13 8 11 13 0 3 STR1 3`.  
**Rules/equipment:** Repeater, Courage, Mimetism (-3), Remote Presence.

- **Option 1:** **7 / 0** — Flash Pulse, PARA CC Weapon (-3).

### Takeshi “Neko” Oyama — `domaru-takeshi-neko-oyama`

**Unit ID:** 164 — **AVA:** 1 — HI, Character, Regular.  
**Stats:** `15-5 24 12 14 14 3 6 2 2`.  
**Rules:** Martial Arts L3, CC Attack (Shock), BS Attack (SR-1), Courage, Dodge (+5), Frenzy, Tactical Awareness, Stealth, Berserk.

- **Option 1:** **28 / 0** — Chain Rifle, Contender, E/M Grenades, Breaker Pistol, E/M CC Weapon (PS=4), DA CC Weapon (PS=4).
- **Option 2 Lieutenant:** **28 / 0** — same loadout; Lieutenant.
- **Fireteam:** JSA Fireteams II.

### Yuriko Oda — `keisotsu-kaizoku-yuriko-oda`

**Unit ID:** 1019 — **AVA:** 1 — LI, Character, Regular.  
**Stats:** `10-10 15 12 11 13 1 3 1 2`.  
**Rules/equipment:** Engineer, Mimetism (-3), Minelayer, Courage; Deactivator, GizmoKit.

- **Option 1 — YURIKO ODA FTO:** **25 / 0** — Combi Rifle, E/Mitter, D-Charges, Shock Mine, Pistol, CC Weapon.
- **Option 2 — YURIKO ODA FTO:** **23 / 0** — Combi Rifle, Panzerfaust, D-Charges, Shock Mine, Pistol, CC Weapon.
- **Option 3:** **28 / 0.5** — option-1 weapons; Forward Deployment (+20); non-FTO.
- **Fireteams:** JSA Fireteams I and II, **options 1–2 only**.

### Teishin Guntai — `teishin-guntai`

**Unit ID:** 1820 — **AVA:** 2 — MI, Spec. Trained Troops, Regular.  
**Stats:** `10-10 21 11 12 13 2 3 1 2`.  
**Rules:** Martial Arts L1, Combat Jump, Parachutist, Stealth, Super-Jump (Jet Propulsion).

- **Option 1:** **19 / 0** — Boarding Shotgun, D-Charges, Shock Mine, Pistol, Shock CC Weapon.
- **Option 2:** **23 / 0.5** — Boarding Shotgun, D-Charges, Pistol, Shock CC Weapon; Hacking Device.
- **Option 3:** **21 / 0** — Boarding Shotgun, D-Charges, Pistol, Shock CC Weapon; Killer Hacking Device.
- **Option 4:** **19 / 0** — Submachine Gun, Flash Pulse, D-Charges, Shock Mine, Pistol, Shock CC Weapon; Forward Observer.

### Kurayami Ninjas — `kurayami-ninjas`

**Unit ID:** 1825 — **AVA:** 1 — SK, Spec. Trained Troops, Regular.  
**Stats:** `10-10 22 11 13 13 0 3 1 2`.  
**Rules/equipment:** Bangbomb (+4); Martial Arts L2, Surprise Attack (-3), Courage, Hidden Deployment, Dodge (+2.5), Mimetism (-3), Infiltration, Stealth, Super-Jump, Terrain (Zero-G).

- **Option 1:** **22 / 0** — Submachine Gun, Viral Mine, Pistol, DA CC Weapon.
- **Option 2:** **26 / 0.5** — Light Shotgun, Viral Mine, D-Charges, Pistol, DA CC Weapon; Hacking Device.
- **Option 3:** **23 / 0.5** — Submachine Gun, Viral Mine, Pistol, DA CC Weapon; Minelayer.

### Taguraidā, JSA TAG Support Pilots — `taguraida-jsa-tag-support-pilots`

**Unit ID:** 1828 — **AVA:** 1 — LI, Support Troops, Regular.  
**Stats:** `10-10 21 12 12 13 0 0 1 2`.  
**Rules:** Martial Arts L1, Courage, Stealth, TAGCom (`Dodge PH+3`, `GizmoKit PH+1`).

- **Option 1 — MECHAZOID PILOT:** **12 / 0** — Light Shotgun, Pistol, DA CC Weapon; Specialist Operative, GizmoKit.
- **Option 2 — O-YOROI PILOT:** **11 / 0** — Light Shotgun, Flash Pulse, D-Charges, Pistol, Shock CC Weapon; Forward Observer.

### Aragoto Senkenbutai — `aragoto-senkenbutai`

**Unit ID:** 149 — **AVA:** 2 — LI, Spec. Trained Troops; Regular, Impetuous.  
**Stats:** `20-15 16 12 11 13 2 0 1 4`.  
**Rules/equipment:** Motorcycle, Limited Cover, Courage, Dodge (+5), Mimetism (-3), Impetuous.

- **Option 529:** **20 / 1** — Spitfire, Boarding Pistol, CC Weapon.
- **Option 530:** **13 / 0** — Boarding Shotgun, Boarding Pistol, CC Weapon.
- **Option 531:** **21 / 0.5** — Hacker, Hacking Device; Combi Rifle, Light Shotgun, Boarding Pistol, CC Weapon.
- **Option 532:** **19 / 0** — Hacker, Killer Hacking Device; Combi Rifle, Light Shotgun, Boarding Pistol, CC Weapon.

### Garon Aibōt — `garon-aib-t`

**Unit ID:** 1831 — **AVA:** 2 — REM, Support Troops, Regular.  
**Stats:** `15-10 13 11 10 13 0 3 STR1 3`.  
**Rules/equipment:** Courage, Remote Presence, Total Reaction; 360º Visor.

- **Option 1:** **23 / 1** — HMG, PARA CC Weapon (-3).
- **Option 2:** **21 / 0** — Mk12, PARA CC Weapon (-3).
- **Option 3:** **16 / 0** — Thunderbolt, Smoke Grenade Launcher, PARA CC Weapon (-3).

### Ninjas — `ninjas`

**Unit ID:** 135 — **AVA:** 2 — SK, Spec. Trained Troops, Regular.  
**Stats:** `10-10 23 11 12 13 1 0 1 2`.  
**Rules:** Martial Arts L3, CC Attack (Shock), Surprise Attack (-3), Camouflage, Courage, Hidden Deployment, Dodge (+2.5), Infiltration, Mimetism (-6), Stealth, Terrain (Total), Climbing Plus.

- **Option 1:** **24 / 0** — Tactical Bow (+1SD), Shock Mine, Pistol, DA CC Weapon (PS=6).
- **Option 4:** **27 / 0** — Submachine Gun, Pistol, DA CC Weapon (PS=6).
- **Option 5:** **31 / 1.5** — MULTI Sniper Rifle, Pistol, DA CC Weapon (PS=6).
- **Option 6:** **33 / 0.5** — Hacker, Hacking Device; Submachine Gun, Pistol, DA CC Weapon (PS=6).
- **Option 7:** **26 / 0** — Hacker, Killer Hacking Device; Tactical Bow (+1SD), Shock Mine, Pistol, DA CC Weapon (PS=6).
- **Option 9:** **30 / 0.5** — Forward Observer; Boarding Shotgun, Flash Pulse, Pistol, DA CC Weapon (PS=6).

### Domaru Butai — `domaru-butai`

**Unit ID:** 152 — **AVA:** 2 — HI, Line Troops, Regular.  
**Stats:** `15-5 24 12 14 13 3 3 2 2`.  
**Rules:** Martial Arts L3, CC Attack (Shock), BS Attack (SR-1), Courage, Dodge (+5), Frenzy, Stealth, Berserk.

- **Option 1:** **19 / 0** — Chain Rifle, Pistol, Contender, E/M Grenades, AP CC Weapon (PS=4).
- **Option 2:** **20 / 0** — Chain Rifle, Pistol, Contender, E/M Grenades, E/M CC Weapon (PS=4).
- **Option 3:** **23 / 0** — Boarding Shotgun, E/M Grenades, Pistol, E/M CC Weapon (PS=4).
- **Option 5:** **31 / 1.5** — Spitfire, Pistol, E/M CC Weapon (PS=4).
- **Option 6:** **27 / 0** — Forward Observer; Combi Rifle, E/M Grenades, Flash Pulse, Pistol, E/M CC Weapon (PS=4).
- **Option 7 Lieutenant (+1 Order):** **23 / 0** — option-2 weapons.
- **Option 8 Lieutenant (+1 Order):** **35 / 1.5** — Spitfire, Pistol, E/M CC Weapon (PS=4).
- **Fireteams:** JSA Fireteams I and II, max 2 in each row.

### Shikami — `shikami`

**Unit ID:** 773 — **AVA:** 2 — HI, Elite Troops, Regular.  
**Stats:** `15-5 23 13 14 13 3 3 2 2`.  
**Rules:** Martial Arts L3, Courage, Forward Deployment (+10), Dodge (+5), Mimetism (-6), Specialist Operative, Stealth, Climbing Plus, Super-Jump (+7.5).

- **Option 1:** **42 / 0** — Contender, Flash Pulse (+1B), Eclipse Grenades, Assault Pistol, AP + DA CC Weapon (PS=4).
- **Option 2:** **47 / 0** — MULTI Rifle, D-Charges, Eclipse Grenades, Pistol, AP + DA CC Weapon (PS=4).

## Canonical Fireteam definitions

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/jsa/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 0 | 1 | 2 |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Neither family has a mandatory anchor. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount. Only Domaru and Karakuri can repeat their identity; the maximum formation Level is 2. Every eligible member can lead, including the Wildcard. Neko Oyama is a separate identity from Domaru.

### JSA Fireteams I — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| JIZAMURAI | 0 | 1 | — | — | `jizamurai-hanryodan` |
| DOMARU | 0 | 2 | — | — | `domaru-butai` |
| DAIYŌKAI | 0 | 1 | — | — | `daiy-kai-dengekitai` |
| SHIZOKU FTO | 0 | 1 | — | — | `shizoku-kogeki-tai` |
| O-YOROI | 0 | 1 | — | — | `o-yoroi-kidobutai` |
| MECHAZOID | 0 | 1 | — | — | `mechazoid-sokorentai` |
| YURIKO ODA FTO | 0 | 1 | — | — | `keisotsu-kaizoku-yuriko-oda` |
| MIYAMOTO MUSHASHI | 0 | 1 | — | — | `miyamoto-mushashi` |
| SHURAYUKI | 0 | 1 | — | — | `shurayuki` |
| IOANN BANN | 0 | 1 | — | — | `ioann-bann-varangian-dog-warrior` |

### JSA Fireteams II — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| DOMARU | 0 | 2 | — | — | `domaru-butai` |
| KARAKURI | 0 | 2 | — | — | `karakuri-special-project` |
| RUI SHI | 0 | 1 | — | — | `yaoxie-rui-shi` |
| DAIYŌKAI | 0 | 1 | — | — | `daiy-kai-dengekitai` |
| YURIKO ODA FTO | 0 | 1 | — | — | `keisotsu-kaizoku-yuriko-oda` |
| OYAMA | 0 | 1 | — | — | `domaru-takeshi-neko-oyama` |
| SHURAYUKI | 0 | 1 | — | — | `shurayuki` |

### Wildcard

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SHADOWCROW FTO | 0 | 1 | — | FTO options 1 and 9 only; either family | `shadowcrow-operator` |

## Validated competitive Fireteam examples — 2026-11-19

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Calculation baseline:** [Pinned Army backup 7.26246.159](https://github.com/massayoshi/infinity-army-backup/tree/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5), N5.3/ITS 18; [Fireteam formation](https://infinitythewiki.com/Fireteams%3A_Basic_Rules), [levels](https://infinitythewiki.com/Fireteam_Bonuses), [chart restrictions](https://infinitythewiki.com/Fireteams_Chart), [Peripheral (Ancillary)](https://infinitythewiki.com/Peripheral). An exact option ID is provided for every model; each quoted price is **points/SWC**. Team total is not an entire 300-point roster. `+1 SWC` Lieutenant options **increase army SWC allowance** and are not expenditure.

**Bonus level = most models with the same Unit name or matching bracketed counts-as label**, not automatically the number of models. L1 linked Orders; L2 BS Attack (+1 SD); L3 +3 Discover/+1 Dodge; L4 +1 BS; L5 Sixth Sense. Duo is **2** at creation, Haris **3**, Core **3–5**. Surviving two-model Haris is still a Haris, not a newly created Duo. Same Combat Group, coherency, no eligible marker/infiltration/airborne/suppressive/Null/Isolated troopers; deployed active Peripherals and their Controllers cannot be in a team (Ancillary exception described below).

**Legality:** maximum **2 Duos, 1 Haris, 0 Core**. FT-I is Duo only (Jizamurai, Domaru, Daiyōkai, Shizoku **FTO opt 1–2**, O-Yoroi, Mechazoid, Yuriko **FTO opt 1–2**, Mushashi, Shurayuki, Ioann). FT-II is Duo/Haris (Domaru, Karakuri, Rui Shi, Daiyōkai, Yuriko FTO, Oyama, Shurayuki). The historical November 19 chart had no Wildcards; **the current November 25 chart adds Shadowcrow FTO**. Kempeitai, Hatamoto, Tankō and Shikami cannot link. No legal four- or five-model Vanilla starting team.

**Battle-report evidence:** [#153 Krug winner](../../notes/battle-reports/151-160-n5-battle-report-tactical-analysis.md) explicitly discusses Musashi/Ioann and a two-Karakuri approach, but **does not establish an exact Karakuri+Yuriko three-model Haris**. [#051](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md) suggests the Daiyōkai/Jizamurai Duo with loadouts not fully narrated. [#109](../../notes/battle-reports/101-110-n5-battle-report-tactical-analysis.md) is an Ōban battle report, so its exact double-Karakuri Duo shows a *played package* but is **not direct evidence of fielding it in Vanilla**. See [Vanilla JSA tactical audit](../../notes/factions/vanilla-jsa.md#battle-report-tested-list-shells-and-fireteam-ideas-2026-11-03).

**Evidence categories:** Explicit/Reported = a team was narrated in an indexed report; Adapted = rules-legal choice inspired by that report without asserting identical loadouts; Proposed = validated option and rules theorycraft, not a proven match result. **Best** is an editorial judgment, not win-rate data. Costs below are drawn from the pinned Army options, and level from the current chart's equivalence labels.

| Members | Formation | Exact profiles, per-member points/SWC and option ID | Team total | FT level | Tactical role and evidence |
|---:|---|---|---|:---:|---|
| 2 | Duo: JSA Fireteams I | **Best CC — Mushashi/Ioann** — Musashi Irregular Chain Rifle/Tactical Bow **(21/0, option 1)**; Ioann Bann Viral Bow **(30/0, option 2)** | **51 pts / 0 SWC** | **L1** | Two Irregular attackers; the pairing is a tactical assault module, not a source of Regular Orders. **Evidence:** Reported #153. |
| 2 | Duo: JSA Fireteams I | **Daiyōkai/Jizamurai** — Daiyōkai HMG NCO **(50/1, option 3)**; Jizamurai Thunderbolt **(24/0, option 4)** | **74 pts / 1 SWC** | **L1** | Distinct Units give only L1. Good HMG with midrange escort. **Evidence:** Reported family #051; options adapted. |
| 2 | Duo: JSA Fireteams I | **Budget specialist escort** — Jizamurai SMG **(22/0, option 5)**; Yuriko FTO Panzerfaust Engineer **(23/0, option 2)** | **45 pts / 0 SWC** | **L1** | FTO-only Yuriko; low-SWC mission support. **Evidence:** Proposed. |
| 2 | Duo: JSA Fireteams I | **Domaru matching pair** — Domaru Chain Rifle E/M CCW **(20/0, option 2)**; Domaru Combi Forward Observer **(27/0, option 6)** | **47 pts / 0 SWC** | **L2** | Two matching Domaru for L2 and objective coverage. **Evidence:** Proposed. |
| 2 | Duo: JSA Fireteams II | **Best zero-SWC Karakuri Duo** — Karakuri E/Mitter FO **(31/0, option 5)**; Karakuri Mk12 FO **(38/0, option 4)** | **69 pts / 0 SWC** | **L2** | Two Structure 3 Forward Observers; robust zero-SWC scoring. **Evidence:** Reported #109. |
| 2 | Duo: JSA Fireteams II | **Daiyōkai and Rui Shi** — Daiyōkai HMG NCO **(50/1, option 3)**; Rui Shi MSV2 Spitfire **(23/1, option 1)** | **73 pts / 2 SWC** | **L1** | Separate high-quality gunfighters, only L1. **Evidence:** Proposed. |
| 3 | Haris: JSA Fireteams II | **Best objective Karakuri Haris** — Karakuri E/Mitter FO **(31/0, option 5)**; Karakuri Mk12 FO **(38/0, option 4)**; Yuriko FTO Panzerfaust Engineer **(23/0, option 2)** | **92 pts / 0 SWC** | **L2** | Two Structure 3 scorers plus Engineer. L2, not L3; Yuriko is a different Unit in Vanilla. **Evidence:** #153 two-Karakuri winner archetype; third member adapted. |
| 3 | Haris: JSA Fireteams II | **Three distinct specialists** — Karakuri Heavy Shotgun FO **(31/0, option 1)**; Domaru Combi FO **(27/0, option 6)**; Yuriko FTO E/Mitter Engineer **(25/0, option 1)** | **83 pts / 0 SWC** | **L1** | All three different Units: L1 despite being a three-model Haris. **Evidence:** Proposed. |
| 3 | Haris: JSA Fireteams II | **Domaru command Haris** — Domaru LT +1 Order E/M **(23/0, option 7)**; Domaru Combi FO **(27/0, option 6)**; Daiyōkai HMG NCO **(50/1, option 3)** | **100 pts / 1 SWC** | **L2** | Two Domaru provide L2; NCO can convert eligible LT Orders to Tactical Orders and activate the team when Daiyōkai is its Leader. **Evidence:** Proposed. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| DAIYŌKAI Dengekitai | 1002 | JSA Fireteams I (DUO): 0–1; DAIYŌKAI<br>JSA Fireteams II (DUO/ HARIS): 0–1; DAIYŌKAI |
| DOMARU Butai | 152 | JSA Fireteams I (DUO): 0–2; DOMARU<br>JSA Fireteams II (DUO/ HARIS): 0–2; DOMARU |
| Domaru TAKESHI 'NEKO' OYAMA | 164 | JSA Fireteams II (DUO/ HARIS): 0–1; OYAMA |
| IOANN BANN, VARANGIAN DOG-WARRIOR | 1940 | JSA Fireteams I (DUO): 0–1; IOANN BANN |
| JIZAMURAI Hanryodan | 1821 | JSA Fireteams I (DUO): 0–1; JIZAMURAI |
| KARAKURI Special Project | 154 | JSA Fireteams II (DUO/ HARIS): 0–2; KARAKURI |
| KAIZOKU YURIKO ODA | 1019 | JSA Fireteams I (DUO): 0–1; YURIKO ODA FTO<br>JSA Fireteams II (DUO/ HARIS): 0–1; YURIKO ODA FTO |
| MECHAZOID Sōkōrentai | 1788 | JSA Fireteams I (DUO): 0–1; MECHAZOID |
| MIYAMOTO MUSHASHI | 223 | JSA Fireteams I (DUO): 0–1; MIYAMOTO MUSHASHI |
| O-YOROI Kidobutai | 156 | JSA Fireteams I (DUO): 0–1; O-YOROI |
| SHADOWCROW Operator | 1942 | Wildcard: 0–1 in either family; SHADOWCROW FTO (options 1, 9) |
| SHIZOKU Kōgeki-tai | 1822 | JSA Fireteams I (DUO): 0–1; SHIZOKU FTO |
| SHURAYUKI Onna Koroshi-ya | 1829 | JSA Fireteams I (DUO): 0–1; SHURAYUKI<br>JSA Fireteams II (DUO/ HARIS): 0–1; SHURAYUKI |
| Yáoxiè RUI SHI | 159 | JSA Fireteams II (DUO/ HARIS): 0–1; RUI SHI |

## Roster identity, dependency, and peripheral notes

### Yuriko identity relation

The source relates unit `1019` (Yuriko Oda) with alternate/source identity `1799`, maximum one. Unit `1799` is not a second standard Army-1101 roster record here; retain the relation when comparing against alternate/Reinforcement JSA data.

### Yojimbo catalogue relation

The aggregate source carries the JSA character relation covering Yojimbo IDs `224`, `1834`, `10224`, and `11834`, maximum one. In the pinned generic Army-1101 data, the ordinary Yojimbo catalogue records are not standard roster records because their generic objects have no `1101` faction availability. They are therefore **not added to the 43-unit standard vanilla roster merely because the relation exists**.

### Peripherals and composite records

- **Yáozăo** are Servant Peripherals and do not generate Orders independently.
- **O-Yoroi** includes a **Kobaruto Ancillary Remote** with its TAG options; the Kobaruto is not a separate roster selection.
- **Mechazoid** likewise carries its Kobaruto Ancillary Remote as a subordinate profile.
- **Ioann Bann** uses Dogface/Dog-Warrior states under one logical roster record.
- Optional Spec-Ops / Team-Ops subordinate records remain within those optional game modes.

## Reinforcements boundary

The standard Vanilla JSA dataset exposes linked Reinforcements Army ID **1199**. It remains deliberately separate from the 43-unit standard Army-1101 roster and the two vanilla Fireteam rows above. Do not mix Main and Reinforcement roster/Fireteam permissions unless the relevant Reinforcement-mode rules explicitly allow it.

## Validation notes

Validated against Army snapshot `7.26246.159` on 2026-10-16:

- Standard roster membership is the set of logical unit objects whose faction availability includes Army `1101`.
- **43** standard logical roster records were identified.
- **2** optional-mode records were separated: Kaizoku Spec-Ops (`1924`) and JSA Team-Ops (`1938`).
- Generic `factions: []` Soldier-of-Fortune / mercenary-catalogue entries were excluded instead of being imported from JSA sectorials.
- Vanilla AVA values were taken from Army-1101 rather than copied from Ōban or Shindenbutai. Material examples: Ryūken 2, Oniwaban 1, Karakuri 2, Atom 2, Daiyōkai 1, Tankō 2, Hatamoto 1, Kempeitai 2, Jizamurai 1, O-Yoroi 1, Aragoto 2, Garon 2, Ninjas 2, Domaru 2.
- The vanilla Fireteam chart has **Core 0, Haris 1, Duo 2** and exactly two standard families: JSA Fireteams I and JSA Fireteams II. November 25 adds Shadowcrow FTO as the sole Wildcard; see the current chart above.
- Fireteam-specific FTO restrictions were retained for Shizoku and Yuriko.
- Sectorial-only Wildcard/counts-as semantics were not carried into the generic faction.
- Reinforcement Army ID `1199` remains distinct from standard Vanilla JSA.

**Tactical and purchasing analysis:** [Vanilla JSA faction guide](../../notes/factions/references/vanilla-jsa_refs.md#n53-tactical-cross-references-battle-reports-and-purchasing-audit). This file remains authoritative for roster, profiles, Fireteams, provenance and validation.
