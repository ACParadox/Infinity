---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 702
sectorial_slug: steel-phalanx
sectorial_name: Steel Phalanx
parent_faction: ALEPH
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Steel Phalanx roster, profiles/loadouts, canonical Fireteam chart, reverse Fireteam access, optional-mode hooks, and Reinforcements boundary."
---

# Steel Phalanx — N5.3 sectorial reference

## Overview and provenance

This file is the repository reference for **Steel Phalanx** (Army sectorial/faction ID `702`). It is intended to be sufficient for list-building analysis without reopening Army for ordinary profile, AVA, cost, SWC, or Fireteam questions.

Primary data source:

- Corvus Belli Army data snapshot mirrored by `massayoshi/infinity-army-backup`.
- Pinned source commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army dataset: `n5/steel-phalanx/steel-phalanx.json`.
- Army version: **7.26246.159**.
- Sectorial ID: **702**.
- Parent ALEPH ID: **701**.
- Reinforcements list ID exposed by the dataset: **799**.
- Cross-check/reference model commit: InfinityDB `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: **N5.3 + N5 FAQ v0.1**.

Coverage policy:

- The **33 standard roster entries** whose faction availability includes Steel Phalanx are included below.
- Generic mercenary-catalog entries present in the aggregate Army payload but not assigned to faction `702` are excluded.
- **Chandra Spec-Ops** and **ALEPH Team-Ops** are optional-mode hooks, not normal matched-play roster entries.
- Reinforcements are kept distinct from the normal Steel Phalanx roster and Fireteam chart.
- Army option IDs are retained where they help distinguish otherwise similar loadouts.

## Sectorial summary

Steel Phalanx is a character-heavy ALEPH sectorial built around Myrmidon visual control and close assault, durable elite pieces, unusually flexible small Fireteams, and a strong set of specialist/attack characters. Its N5.3 Army chart has a sectorial-specific Fireteam constraint that materially changes list construction:

> **Steel Phalanx Core Fireteams have a maximum of 4 members.**

Army exposes Core, Haris, and Duo as available Fireteam types, but the canonical chart below controls which units may actually form each family.

## Fireteam limits and interpretation

Current army-wide limits: **Core Unlimited (`256`); Haris Unlimited (`256`); Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Standard roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | Army ID | AVA | Type | Fireteam access |
|---|---:|---:|---|---|
| Acmon, Sergeant of Dactyls | 744 | 1 | MI | Myrmidon Core; Dactyl Duo/Haris; Thorakitai Core |
| Agamemnon the Atreides | 1594 | 1 | TAG | Heavy Duo |
| Agêma Marksmen | 602 | 2 | MI | — |
| Ajax the Great | 610 | 1 | HI | Myrmidon Core, **FTO profile only** |
| Andromeda | 788 | 1 | MI | — |
| Arjuna Unit | 1178 | 1 | MI | Wildcard, **FTO profiles only** |
| Atalanta | 605 | 1 | MI | — |
| Chandra Sergeant Thrasymedes | 615 | 1 | MI | Wildcard, **FTO profile only**, counts as Thorakites |
| Dactyls | 616 | 2 | MI | Myrmidon Core; Dactyl Duo/Haris; Steel Phalanx Duo/Haris; Thorakitai Core; Heavy Duo |
| Daleth Rebots | 590 | 2 | REM | — |
| Ekdromoi | 603 | 4 | MI | — |
| Eudoros | 609 | 1 | HI | Myrmidon Core; counts as Myrmidon |
| Hector | 754 | 1 | HI | Wildcard |
| Hippolyta | 1471 | 1 | WB | Wildcard; counts as Myrmidon |
| Hoplites | 1591 | 3 | HI | Steel Phalanx Duo/Haris; Heavy Duo |
| K2 Auxiliars | 1856 | 2 | HI | Dactyl/Steel Phalanx/Thorakitai, **FTO profiles only** |
| Lamedh Rebots | 593 | 2 | REM | — |
| Machaon | 607 | 1 | WB | Myrmidon Core; counts as Myrmidon |
| Makhai | 1593 | 3 | MI | Steel Phalanx Duo/Haris; Thorakitai Core |
| Myrmidon Officer | 601 | 3 | WB | Myrmidon Core; counts as Myrmidon |
| Myrmidons | 588 | 6 | WB | Myrmidon Core |
| Nesaie Alkê | 604 | 1 | MI | Wildcard; counts as Thorakites |
| Netrods | 595 | 2 | LI | — |
| Penthesilea | 611 | 1 | WB | — |
| Phoenix | 608 | 1 | WB | Myrmidon Core; counts as Myrmidon |
| Probots | 596 | 1 | REM | — |
| Samekh Rebots | 592 | 1 | REM | — |
| Scylla | 721 | 1 | MI | Steel Phalanx Duo/Haris, **Scylla FTO / Charybdis FTO only** |
| Thamyris | 612 | 1 | LI | Wildcard |
| Thorakitai | 600 | 6 | MI | Thorakitai Core |
| Thyreos | 1592 | 2 | LI | — |
| Warcors | 50 | 1 | LI | — |
| Yudbots | 192 | 4 | REM | — |
| Zayin Rebots | 591 | 1 | REM | — |

### Optional-mode entries

| Unit | Army ID | Mode | Fireteam hook |
|---|---:|---|---|
| Chandra Spec-Ops | 1922 | Infinity Spec-Ops | Up to 1 in Myrmidon Core or Thorakitai Core |
| ALEPH Team-Ops | 1936 | Infinity Team-Ops | Optional-mode only; not part of the normal roster chart |

## Unit details

Notation: stats are `MOV CC BS PH WIP ARM BTS VITA S`. `STR` is called out where the source models Structure rather than normal Vitality. Costs are `pts / SWC`.

### Acmon, Sergeant of Dactyls — `acmon-sergeant-of-dactyls`

- **Stats:** `10-10 20 13 11 14 2 3 2 2`; AVA 1, MI.
- **Rules/equipment:** Courage, Engineer, Tactical Awareness; Deactivator, GizmoKit.
- **Option 1 — ACMON:** **31 / 0** — Combi Rifle, Panzerfaust, D-Charges, Breaker Pistol, CC Weapon; Regular + Tactical Awareness.

### Agamemnon the Atreides — `agamemnon-the-atreides`

- **Stats:** `15-10 20 14 15 14 6 6 3 6`; AVA 1, TAG, STR.
- **Rules/equipment:** Remote Presence, CC Attack (-3), Dodge (PH=11), GizmoKit (PH=11), Natural Born Warrior, Tactical Awareness, Religious Troop, BS Attack (Continuous Damage), BS Attack (SR-1); ECM Guided (-6), ECM Hacker (-3).
- **Option 1:** **65 / 1.5** — AP HMG, Heavy Flamethrower (+1B), AP+DA CC Weapon (PS=5); includes Karkata; Regular + Tactical Awareness.
- **Option 2:** **63 / 1.5** — AP Spitfire, Heavy Flamethrower (+1B), AP+DA CC Weapon (PS=5); includes Karkata; Regular + Tactical Awareness.
- **Option 3:** **65 / 1.5** — as option 1, **Lieutenant**; includes Karkata; Regular + Tactical Awareness + Lieutenant order.
- **Karkata included profile:** `15-10 — — 10 12 0 3 1 1`, REM/STR; Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Peripheral (Ancillary). Internal source cost 3; not independently selectable here.

### Agêma Marksmen — `agema-marksmen`

- **Stats:** `10-10 15 13 11 13 2 3 1 2`; AVA 2, MI.
- **Rules/equipment:** Courage, MSV2.
- **Option 1:** **27 / 1.5** — MULTI Sniper Rifle, Breaker Pistol, CC Weapon; Surprise Attack (-3), Hidden Deployment.
- **Option 3:** **27 / 1.5** — Missile Launcher (+1SD), Pulzar, Breaker Pistol, CC Weapon; Camouflage (1 Use), Decoy (1).

### Ajax the Great, Myrmidon Officer — `ajax-the-great-myrmidon-officer`

- **Stats:** `10-10 24 13 16 12 5 6 2 5`; AVA 1, HI.
- **Rules:** Martial Arts L3, Natural Born Warrior, Berserk, Courage, Dodge (+5), Mimetism (-3), Stealth, No Wound Incapacitation, Impetuous, Limited Cover; source also carries BS Attack modifiers (+1B and SR-1).
- **Option 1 — AJAX FTO:** **39 / 0** — MULTI Rifle, Nanopulser, Smoke Grenades, AP Heavy Pistol, EXP CC Weapon. **Only this profile may use Myrmidon Fireteam access.**
- **Option 2 — AJAX:** **45 / 0** — same weapons plus Forward Deployment (+20); not FTO.

### Andromeda — `andromeda`

- **Stats:** `15-5 21 12 12 13 2 3 1 4`; AVA 1, MI.
- **Rules:** Martial Arts L3, Courage, Dodge (+5), Guard, Immunity (Shock), Mimetism (-3), Specialist Operative, Stealth, NWI, Infiltration (PH=15).
- **Option 5:** **30 / 0** — Submachine Gun, Zapper, Flash Pulse, D-Charges, Breaker Pistol, DA CC Weapon.
- **Option 6:** **33 / 0** — Boarding Shotgun, Zapper, Flash Pulse, D-Charges, Breaker Pistol, DA CC Weapon.

### Arjuna Unit — `arjuna-unit`

- **Stats:** `15-5 17 13 11 14 3 3 1 2`; AVA 1, MI.
- **Rules:** Immunity (Shock), Mimetism (-3), Specialist Operative, Dodge (+5), Tactical Awareness, Religious Troop. Non-FTO profiles below add Forward Deployment (+20).
- **FTO option 1:** **21 / 0** — Boarding Shotgun (+1SD), Flash Pulse (PS=5), D-Charges, Breaker Pistol, CC Weapon.
- **Option 2:** **32 / 0** — option-1 weapons + Forward Deployment; includes **KiranBot 1**.
- **Option 3:** **25 / 0** — option-1 weapons + Forward Deployment; no peripheral.
- **FTO option 7:** **30 / 1.5** — Spitfire, D-Charges, Breaker Pistol, CC Weapon; TinBot Firewall (-3).
- **Option 8:** **42 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 1.
- **Option 9:** **35 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; no peripheral.
- **FTO option 10:** **23 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon; TinBot Firewall (-3).
- **Option 11:** **33 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 1.
- **Option 12:** **26 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; no peripheral.
- **Option 13:** **32 / 0** — option-1 weapons + Forward Deployment; includes **KiranBot 2**.
- **Option 14:** **33 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 2.
- **Option 15:** **42 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 2.
- **KiranBots:** `15-5 13 11 11 11 1 3 1 2`, REM/Peripheral (STR 1, S2); ECM Hacker (-3), Peripheral (Synchronized), Courage, Forward Deployment (+20), Dodge (+2.5), Mimetism (-6). KiranBot 1: E/Marat (+1B), AP Heavy Pistol, PARA CC Weapon (-6); Deployable Repeater equipment. KiranBot 2: Pulzar (+1B), Viral Mine, AP Heavy Pistol, PARA CC Weapon (-6); **no Repeater**. Each is an internal 7-point included profile, not a separate purchase or Order.

Arjuna loadouts cross-checked against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/tree/e2a8532270a039796db45bd07b1d111dc7bc8311/n5) (7.26329.480) and its weapon metadata (weapon ID 63 = Viral Mine, not equipment ID 63 = Repeater); KiranBot details also confirmed by Army screenshot provided 1 December 2026. This is a unit-specific correction, not a full roster refresh.

### Atalanta, Agêma's NCO — `atalanta-agema-s-nco`

- **Stats:** `10-10 15 15 11 14 2 3 1 2`; AVA 1, MI.
- **Rules/equipment:** MSV2, BS Attack (Shock), Courage, Immunity (Shock), Marksmanship; TinBot Discover (ReRoll).
- **Option 1:** **38 / 1.5** — MULTI Sniper Rifle, Pistol, CC Weapon; Surprise Attack (-3), Hidden Deployment.
- **Option 2:** **41 / 1.5** — MULTI Sniper Rifle, Pistol, CC Weapon; Total Reaction.

### Chandra Sergeant Thrasymedes — `chandra-sergeant-thrasymedes`

- **Stats:** `10-10 19 12 13 13 3 0 1 2`; AVA 1, MI.
- **Rules:** Frenzy, Courage, Dodge (+2.5), Mimetism (-6), Forward Observer, Stealth.
- **Option 1 — THRASYMEDES:** **28 / 0** — Light Shotgun, E/Mitter, Flash Pulse, Boarding Pistol, Shock CC Weapon; Infiltration, Decoy (1). Not FTO.
- **Option 2 — THRASYMEDES FTO:** **28 / 0** — AP Submachine Gun, E/Mitter, Light Rocket Launcher, Boarding Pistol, Shock CC Weapon; X-Visor. Wildcard; counts as Thorakites.

### Dactyls — `dactyls`

- **Stats:** `10-10 19 12 11 13 2 3 1 2`; AVA 2, MI.
- **Rules:** Courage, Dogged.
- **Option 1 Engineer:** **20 / 0** — Combi Rifle, Adhesive Launcher Rifle, D-Charges, Breaker Pistol, CC Weapon; Deactivator, GizmoKit.
- **Option 2 Engineer:** **19 / 0** — Combi Rifle, Flammenspeer, D-Charges, Breaker Pistol, CC Weapon; Deactivator, GizmoKit.
- **Option 3 Engineer:** **20 / 0** — option 2 + Deployable Cover.
- **Option 4 Engineer:** **23 / 0** — Combi Rifle, Flammenspeer, D-Charges, Armed Turret (Marksman Rifle), Breaker Pistol, CC Weapon; Deactivator, GizmoKit.
- **Option 5 Doctor:** **20 / 0** — Combi Rifle, Adhesive Launcher Rifle, Breaker Pistol, CC Weapon; MediKit.

### Daleth Rebots — `daleth-rebots`

- **Stats:** `15-10 13 11 10 13 0 3 1 3`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor, Climbing Plus; Deactivator, Repeater.
- **Option 1:** **15 / 0** — Combi Rifle, Flash Pulse, PARA CC Weapon.
- **Option 2:** **18 / 0** — same weapons, Tactical Awareness; Regular + Tactical Awareness.

### Ekdromoi — `ekdromoi`

- **Stats:** `10-10 22 12 13 14 2 0 1 2`; AVA 4, MI.
- **Rules:** Martial Arts L3, Courage, Parachutist, Combat Jump, Stealth, Dodge (+2.5), Super-Jump (Jet Propulsion).
- **Option 3:** **32 / 1.5** — Spitfire, Nanopulser, AP Heavy Pistol, DA CC Weapon.
- **Option 4:** **18 / 0** — Chain Rifle (+1B), AP Heavy Pistol, DA CC Weapon.
- **Option 6 Hacker:** **23 / 0.5** — Chain Rifle (+1B), AP Heavy Pistol, DA CC Weapon; Hacking Device.
- **Option 7 Hacker:** **25 / 0** — Submachine Gun, Flash Pulse, AP Heavy Pistol, DA CC Weapon, D-Charges; Killer Hacking Device.

### Eudoros, Myrmidon Officer — `eudoros-myrmidon-officer`

- **Stats:** `15-5 23 13 13 14 3 6 2 2`; AVA 1, HI.
- **Rules:** Martial Arts L4, Courage, Dodge (+2.5), Mimetism (-6), Number 2, Specialist Operative, Stealth, Impetuous, NCO, Limited Cover.
- **Option 1:** **36 / 0** — Mk12, Nanopulser, Heavy Pistol, DA CC Weapon; Regular + Impetuous.

### Hector, Homeridae's Champion — `hector-homerid-champion`

- **Stats:** `10-10 24 13 14 15 5 6 2 2`; AVA 1, HI.
- **Rules/equipment:** Martial Arts L4, Courage, Dodge (+5), Stealth, NWI, Strategos L1, X-Visor; TinBot Firewall (-3).
- **Option 1:** **61 / 0** — Plasma Rifle, Nanopulser, E/M Grenades, Heavy Pistol, EXP CC Weapon.
- **Option 2:** **60 / 1.5** — Spitfire, Nanopulser, E/M Grenades, Heavy Pistol, EXP CC Weapon.
- **Option 3 Lieutenant:** **65 / 0** — option 1 weapons; Lieutenant (+1 Order), generating 2 Lieutenant orders.
- **Option 4 Lieutenant:** **64 / 0.5** — option 2 weapons; Lieutenant (+1 Order), generating 2 Lieutenant orders.

### Hippolyta, Amazon Officer — `hippolyta-amazon-officer`

- **Stats:** `15-5 24 13 14 14 3 3 2 2`; AVA 1, WB.
- **Rules:** Impetuous, Martial Arts L3, Berserk, Courage, Dodge (+2.5), Mimetism (-6), Stealth, Super-Jump, Limited Cover.
- **Option 1:** **37 / 0** — Breaker Combi Rifle, Nanopulser, Flash Pulse, Smoke Grenades, Pistol, EXP CC Weapon; Regular + Impetuous.

### Hoplites Heavy Regiment — `hoplites`

- **Stats:** `15-5 20 13 13 13 3 6 2 2`; AVA 3, HI.
- **Rules:** CC Attack (-3), Dodge (+2.5), Natural Born Warrior, Immunity (Enhanced), Combat Instinct, Religious Troop.
- **Option 1:** **40 / 1.5** — HMG, Pulzar, AP Heavy Pistol, E/M CC Weapon.
- **Option 2:** **37 / 1** — Red Fury, Pulzar, AP Heavy Pistol, E/M CC Weapon.
- **Option 3 Specialist:** **36 / 0** — MULTI Rifle, Pulzar, Drop Bears, AP Heavy Pistol, E/M CC Weapon; Specialist Operative.
- **Option 4 Engineer:** **39 / 0** — option-3 weapons; GizmoKit, Engineer.
- **Option 5 Engineer:** **42 / 0** — option-3 weapons + Armed Turret (Combi Rifle); GizmoKit, Engineer.
- **Option 6 Lieutenant:** **40 / 1** — HMG, Pulzar, AP Heavy Pistol, E/M CC Weapon; Lieutenant.

### K2 Auxiliars — `k2-auxiliars`

- **Stats:** `10-10 18 11 12 13 2 3 1 2`; AVA 2, HI/STR.
- **Rules:** Courage, NWI, Remote Presence.
- **Option 1 — K2 AUXILIAR FTO:** **11 / 0** — E/Marat, Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6).
- **Option 2 — K2 AUXILIAR FTO:** **12 / 0** — Flash Pulse (+1B), Mine Dispenser (Cybermines), Breaker Pistol (+1B), PARA CC Weapon (-6).
- **Option 3 — K2 AUXILIAR FTO:** **12 / 0** — Flash Pulse (+1B), Mine Dispenser (PARA), Breaker Pistol (+1B), PARA CC Weapon (-6).
- **Option 4 — K2 AUXILIAR:** **18 / 0** — E/Marat, Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6); GizmoKit, Parachutist, Super-Jump (Jet Propulsion), Specialist Operative. Not FTO.

### Lamedh Rebots — `lamedh-rebots`

- **Stats:** `15-15 13 8 11 13 0 3 1 3`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Mimetism (-3), Repeater.
- **Option 1:** **7 / 0** — Flash Pulse, PARA CC Weapon.

### Machaon, Myrmidon Doctor-Officer — `machaon`

- **Stats:** `10-10 22 12 13 15 2 3 1 2`; AVA 1, WB.
- **Rules/equipment:** Martial Arts L3, Courage, Dodge (+2.5), Frenzy, Immunity (Shock), Doctor, Mimetism (-6), Stealth, NWI; MediKit.
- **Option 1:** **37 / 0.5** — Combi Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon.
- **Option 2 Lieutenant:** **37 / 0.5** — same weapons; Lieutenant.

### Makhai — `makhai`

- **Stats:** `10-10 18 13 11 13 3 6 1 2`; AVA 3, MI.
- **Rules/equipment:** MSV1, Courage, Mimetism (-3), Stealth, Tactical Awareness; every profile generates Regular + Tactical Awareness orders.
- **Option 1:** **30 / 0** — MULTI Marksman Rifle, Zapper, Breaker Pistol, CC Weapon.
- **Option 2:** **31 / 1.5** — Missile Launcher, Zapper, Breaker Pistol, CC Weapon.
- **Option 3:** **31 / 1** — Red Fury, Zapper, Breaker Pistol, CC Weapon.
- **Option 4 FO:** **29 / 0** — K1 Combi Rifle, Zapper, Flash Pulse, D-Charges, Breaker Pistol, CC Weapon; Forward Observer.

### Myrmidon Officer — `myrmidon-officer`

- **Stats:** `10-10 23 12 13 14 2 3 1 2`; AVA 3, WB.
- **Rules:** Frenzy, Martial Arts L3, Courage, Dodge (+2.5), Mimetism (-6), Stealth, NWI, Immunity (Shock).
- **Option 1 CoC:** **31 / 0.5** — Boarding Shotgun, Nanopulser, Eclipse Grenades, Pistol, DA CC Weapon; Chain of Command.
- **Option 2 CoC:** **30 / 0.5** — AP Submachine Gun, Nanopulser, Eclipse Grenades, Pistol, DA CC Weapon; Chain of Command.
- **Option 3 Lieutenant:** **26 / 0** — option-1 weapons; Lieutenant.
- **Option 4 Lieutenant:** **25 / 0** — option-2 weapons; Lieutenant.

### Myrmidons — `myrmidons`

- **Stats:** `10-10 21 12 13 13 2 0 1 2`; AVA 6, WB.
- **Rules:** Frenzy, Martial Arts L3, Courage, Dodge (+5), Mimetism (-6), Stealth.
- **Option 1:** **23 / 0** — Combi Rifle, Nanopulser, Smoke Grenades, Pistol, AP CC Weapon.
- **Option 2:** **24 / 0** — Combi Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon.
- **Option 3:** **30 / 1** — Spitfire, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon.
- **Option 4:** **16 / 0** — Chain Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon.
- **Option 5:** **21 / 0** — Boarding Shotgun, Smoke Grenades, Pistol, DA CC Weapon.
- **Option 6 Hacker:** **29 / 0.5** — Combi Rifle, Nanopulser, Smoke Grenades, Pistol, DA CC Weapon; Hacking Device.

### Nesaie Alkê, Thorakitai Warrant Officer — `nesaie-alke`

- **Stats:** `10-10 17 13 11 14 3 3 1 2`; AVA 1, MI.
- **Rules/equipment:** Dodge (+2.5), Combat Instinct, Immunity (Shock), Specialist Operative, Religious Troop; Deactivator, X-Visor.
- **Option 1:** **27 / 0** — MULTI Rifle, Pulzar, Disco Baller, Pistol, CC Weapon; NCO.
- **Option 2:** **31 / 1.5** — AP Spitfire, Pulzar, Disco Baller, Pistol, CC Weapon; NCO.
- **Option 3 Lieutenant:** **29 / 1** — AP Spitfire, Pulzar, Disco Baller, Pistol, CC Weapon; Lieutenant.

### Netrods — `netrods`

- **Stats:** `— — — — — 0 3 1 2`; AVA 2, LI/STR.
- **Rules:** Warhorse, Combat Jump (PH=12), Religious Troop. **Must be deployed by Combat Jump during the Deployment Phase.**
- **Option 1:** **6 / 0** — no weapons; Regular order.

### Penthesilea, Amazon Warrioress — `penthesilea`

- **Stats:** `20-15 23 13 11 13 2 3 2 4`; AVA 1, WB; Motorcycle.
- **Rules:** Impetuous, CC Attack (-6), Courage, Dodge (+5), Mimetism (-3), Specialist Operative, Limited Cover, Immunity (ARM).
- **Option 2145:** **28 / 0** — AP Submachine Gun, Zapper, Smoke Grenade Launcher, Pistol, Monofilament CC Weapon; Regular + Impetuous.

### Phoenix, Veteran Myrmidon Officer — `phoenix-veteran-myrmidon-officer`

- **Stats:** `10-10 23 13 13 14 2 3 1 2`; AVA 1, WB.
- **Rules:** Martial Arts L3, Courage, Dodge (+2.5), Immunity (Shock), Mimetism (-6), Stealth, NWI, Warhorse.
- **Option 1:** **32 / 1.5** — Heavy Rocket Launcher, Nanopulser, Heavy Pistol, DA CC Weapon.
- **Option 2 Lieutenant:** **32 / 1.5** — same weapons; Lieutenant.

### Probots — `probots`

- **Stats:** `10-10 13 11 10 13 2 3 1 4`; AVA 1, REM/STR.
- **Rules/equipment:** Remote Presence, Courage; Baggage.
- **Option 1:** **8 / 0** — PARA CC Weapon; Deactivator, Repeater.
- **Option 2 EVO Hacker:** **14 / 0.5** — PARA CC Weapon; EVO Hacking Device; Hacker.
- **Option 3 TR:** **17 / 0** — Combi Rifle, PARA CC Weapon; Repeater, Total Reaction.

### Samekh Rebots — `samekh-rebots`

- **Stats:** `15-10 13 12 10 13 0 3 1 3`; AVA 1, REM/STR.
- **Rules:** Remote Presence, Courage; BS Attack (Guided), encoded as source skill 201 / extra ID 31.
- **Option 1:** **16 / 1.5** — Missile Launcher, PARA CC Weapon.

### Scylla, Steel Phalanx's Sergeant — `scylla`

- **Stats:** `10-10 20 12 11 13 2 6 1 2`; AVA 1, MI.
- **Rules/equipment:** Courage, Immunity (Shock), Terrain (source modifier 37); ECM Hacker (-3).
- **Option 1 — SCYLLA:** **32 / 0.5** — E/Mitter, Light Shotgun, Pitcher, Pistol, Shock CC Weapon; Hacking Device with Army upgrade 352 (Trinity SR-2); includes Devabot Charybdis.
- **Option 3 — SCYLLA:** **32 / 0.5** — same weapons; EVO Hacking Device with Army upgrade 352; includes Devabot Charybdis.
- **Option 7 — SCYLLA FTO:** **25 / 0.5** — E/Mitter, Light Shotgun, Pitcher, Pistol, Shock CC Weapon; Hacking Device with Army upgrade 352; **no peripheral**.
- **Devabot Charybdis:** `15-10 15 11 10 11 0 3 1 2`, REM/Peripheral; ECM Hacker (-3), Repeater, Courage, Peripheral (Synchronized), Terrain (source modifier 37); Heavy Flamethrower, PARA CC Weapon; internal 7 points.
- **Charybdis FTO:** `15-10 15 11 10 11 0 3 1 2`, AVA 1 REM/STR; Remote Presence, Courage, Terrain (source modifier 37), ECM Hacker (-3), Repeater; Heavy Flamethrower, Heavy Pistol, PARA CC Weapon; internal 12 points.
- **Combined Army option:** **Scylla FTO + Charybdis FTO = 37 / 0.5**, 2 Regular orders. Raw unit-level option 721/1 includes group 1 option 7 and group 3 option 1; group 3 option 1 is disabled as an independent purchase. Count the pair as two purchased troopers in one Combat Group, one Scylla AVA, and distinct Fireteam entries; Charybdis FTO is not a synchronized Peripheral. Both profiles are legal Steel Phalanx-Fireteam entries as specified by the chart.

### Thamyris the Aoidos — `thamyris-the-aoidos`

- **Stats:** `10-10 17 12 12 14 1 3 1 2`; AVA 1, LI.
- **Rules/equipment:** Dodge (-3), NWI, Journalist; **Hacking Device (Upgrade: Cybermask, Upgrade: Trinity)** on all three profiles. Regular, non-Impetuous, Cube 2.0. Native HD programs: Carbonite, Oblivion, Spotlight, Total Control; additional programs: Cybermask, Trinity. No White Noise. Raw Army equipment upgrade IDs `25, 12` retained for audit; names cross-checked against the [N5 Thamyris profile](https://human-sphere.com/Thamyris).
- **Option 1:** **27 / 0.5** — E/Mitter, Pitcher, Pulzar, Assault Pistol, CC Weapon; Hacker.
- **Option 2:** **28 / 0.5** — option 1 + Cybermine; Hacker.
- **Option 3:** **21 / 0.5** — Pitcher, Pulzar, **Flash Pulse (+1B)**, Cybermine, Assault Pistol, CC Weapon; Hacker, Minelayer. The +1B applies to Flash Pulse only (raw weapon extra ID `8`), not Pitcher.
- **Tactical cross-reference (2026-12-01; not Army data):** option 3 is the recommended near-default general-purpose Hacker, ranked [S #6 Hacker](../../notes/list-building/hackers-ranking.md), [S #16 Killer Hacker](../../notes/list-building/killer-hackers-ranking.md), and [S #12 toolbox](../../notes/list-building/toolbox-units-rankings.md). See [Thamyris analysis](../../notes/factions/SteelPhalanx/units/thamyris.md).

### Thorakitai — `thorakitai`

- **Stats:** `10-10 16 12 11 13 3 0 1 2`; AVA 6, MI.
- **Option 1:** **12 / 0** — Submachine Gun, E/Mitter, Pulzar, Pistol, CC Weapon.
- **Option 2:** **14 / 0** — Combi Rifle, Nanopulser, Pistol, CC Weapon.
- **Option 3:** **17 / 0** — Submachine Gun, Light Rocket Launcher, Pistol, CC Weapon.
- **Option 4:** **22 / 1.5** — HMG, Nanopulser, Pistol, CC Weapon.
- **Option 6 FO:** **13 / 0** — Submachine Gun, E/Mitter, Pulzar, Flash Pulse, Pistol, CC Weapon; Forward Observer.
- **Option 7 Paramedic:** **14 / 0** — Submachine Gun, E/Mitter, Pulzar, Pistol, CC Weapon; MediKit, Paramedic.
- **Option 9:** **23 / 1.5** — Feuerbach, Nanopulser, Pistol, CC Weapon.
- **Option 12 Hacker:** **19 / 0.5** — Combi Rifle, Nanopulser, Pistol, CC Weapon; Hacking Device.
- **Option 13 Specialist:** **16 / 0** — Combi Rifle, Nanopulser, Pistol, CC Weapon; Commlink, Specialist Operative.

### Thyreos, Thyreophoroi Mobile Regiment — `thyreos`

- **Stats:** `15-5 21 12 10 13 2 3 1 2`; AVA 2, LI.
- **Rules:** CC Attack (-6), Forward Deployment (+20), Dodge (+5), Natural Born Warrior, Mimetism (-3), Stealth, Religious Troop, Surprise Attack (-3), Camouflage (1 Use).
- **Option 1:** **22 / 0** — Boarding Shotgun, D-Charges, Shock Mine, Pistol, Monofilament CC Weapon.
- **Option 2:** **21 / 0** — Submachine Gun, D-Charges, Shock Mine, Pistol, Monofilament CC Weapon.
- **Option 3 Minelayer:** **22 / 0.5** — option-2 weapons; Minelayer.
- **Option 4 FO:** **22 / 0** — option-2 weapons + Flash Pulse; Forward Observer.
- **Option 5 Hacker:** **26 / 0.5** — Submachine Gun, D-Charges, E/M Mine, Pistol, Monofilament CC Weapon; Hacking Device.
- **Option 6 KHD:** **25 / 0** — Boarding Shotgun, D-Charges, E/M Mine, Pistol, Monofilament CC Weapon; Killer Hacking Device.

### Warcors, War Correspondents — `warcors-war-correspondents`

- **Stats:** `10-10 11 9 11 13 0 0 1 2`; AVA 1, LI, Irregular.
- **Rules:** Journalist.
- **Option 1:** **3 / 0** — Flash Pulse, Stun Pistol, PARA CC Weapon; 360º Visor.
- **Option 2:** **3 / 0** — same weapons; Sixth Sense instead of 360º Visor.

### Yudbots — `yudbots`

- **Stats:** `15-10 11 8 10 13 0 3 1 1`; AVA 4, REM/Peripheral/STR.
- **Rules:** Peripheral (Servant), Courage, Mimetism (-3).
- **Option 1:** **3 / 0** — PARA CC Weapon; no independent order (`minis: 0` in Army option data).

### Zayin Rebots — `zayin-rebots`

- **Stats:** `15-10 13 11 10 13 0 3 1 3`; AVA 1, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Total Reaction, Climbing Plus; 360º Visor.
- **Option 1:** **24 / 1** — HMG, PARA CC Weapon.
- **Option 2:** **19 / 0** — Thunderbolt (+1B), PARA CC Weapon.

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/steel-phalanx/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| Unlimited (`256`) | Unlimited (`256`) | Unlimited (`256`) |

**Army chart note:** In this Sectorial,  the Fireteams Core have a maximum of 4 members.

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Myrmidons Fireteams — CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MYRMIDON OFFICER | 0 | 3 | * | (Myrmidon) | `myrmidon-officer` |
| MACHAON | 0 | 1 | * | (Myrmidon) | `machaon` |
| EUDOROS | 0 | 1 | * | (Myrmidon) | `eudoros-myrmidon-officer` |
| PHOENIX | 0 | 1 | * | (Myrmidon) | `phoenix-veteran-myrmidon-officer` |
| AJAX FTO | 0 | 1 | * | (Myrmidon) | `ajax-the-great-myrmidon-officer` |
| MYRMIDON | 0 | 4 | — | — | `myrmidons` |
| ACMON | 0 | 1 | — | — | `acmon-sergeant-of-dactyls` |
| DACTYL | 0 | 1 | — | — | `dactyls` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Dactyls Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| DACTYL | 1 | 2 | — | — | `dactyls` |
| ACMON | 0 | 1 | — | (Dactyl) | `acmon-sergeant-of-dactyls` |
| K2 AUXILIAR FTO | 0 | 1 | — | (Dactyl) | `k2-auxiliars` |

### Steel Phalanx Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MAKHE | 0 | 3 | * | (Steel Phalanx) | `makhai` |
| HOPLITE | 0 | 2 | * | (Steel Phalanx) | `hoplites` |
| SCYLLA | 0 | 1 | — | FTO (Steel Phalanx) | `scylla` |
| CHARYBDIS FTO | 0 | 1 | — | (Steel Phalanx) | `scylla` |
| K2 AUXILIAR FTO | 0 | 1 | — | — | `k2-auxiliars` |
| DACTYL | 0 | 1 | — | — | `dactyls` |

### Thorakitai Fireteams — CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| THORAKITES | 1 | 4 | — | — | `thorakitai` |
| DACTYL | 0 | 2 | — | — | `dactyls` |
| MAKHE | 0 | 1 | — | — | `makhai` |
| K2 AUXILIAR FTO | 0 | 1 | — | — | `k2-auxiliars` |
| ACMON | 0 | 1 | — | — | `acmon-sergeant-of-dactyls` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Heavy Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| AGAMEMNON | 0 | 1 | * | — | `agamemnon-the-atreides` |
| HOPLITE | 0 | 1 | * | — | `hoplites` |
| DACTYL | 0 | 1 | — | — | `dactyls` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| HECTOR | 0 | 1 | — | — | `hector-homerid-champion` |
| HIPPOLYTA | 0 | 1 | — | (Myrmidon) | `hippolyta-amazon-officer` |
| THRASYMEDES | 0 | 1 | — | FTO (Thorakites) | `chandra-sergeant-thrasymedes` |
| ALKÊ | 0 | 1 | — | (Thorakites) | `nesaie-alke` |
| THAMYRIS | 0 | 1 | — | — | `thamyris-the-aoidos` |
| ARJUNA FTO | 0 | 1 | — | — | `arjuna-unit` |

## Derived exact-profile Fireteam compositions — N5.3

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**These are reproducible examples, not additional Army chart permissions.** The [canonical chart](#canonical-fireteam-chart) and FTO restrictions above govern legality. Each entry uses named option IDs and complete points/SWC for the **Fireteam members** only; dependent peripherals or separately purchased support must be accounted for, and the selected 300pt list must respect total roster AVA, Combat Group and Fireteam-type limits. **A battle report establishes a played team structure, not necessarily the exact current loadouts shown here.**

**Fireteam level is not model count.** Level is the largest cohort with the same Unit identity or matching bracketed chart identity: L1 = shared activation only, L2 = BS Attack (+1SD), L3 = +3 Discover/+1 Dodge, L4 = +1 BS, L5 = Sixth Sense. These benefits accumulate; Steel Phalanx has **no legal five-member Core**, so its maximum new-team level is **L4**. A newly created Duo must have 2 troopers, Haris 3, and Steel Phalanx Core 3–4. Reference: [N5.3 official Fireteam Bonuses](https://infinitythewiki.com/Fireteam_Bonuses) and [Fireteam creation](https://infinitythewiki.com/Fireteams:_Basic_Rules).

| Recommendation / architecture | Legal family | Models | Exact members and individual points/SWC | **Total pts / SWC** | **FT level** | Evidence and caveat |
|---|---|---:|---|---:|---:|---|
| Budget repair/denial; report-tested Duo | Dactyl Duo | 2 | Dactyl Engineer + Deployable Cover (opt 3) **20/0**; K2 FTO Mine Dispenser (Cybermines; opt 2) **12/0** | **32 / 0** | **L2** | [#151](../../notes/battle-reports/151-160-n5-battle-report-tactical-analysis.md#L26), directly declared; selected N5.3 options are a reconstruction |
| Repair + Doctor Duo | Dactyl Duo | 2 | Dactyl Engineer/Adhesive (opt 1) **20/0**; Dactyl Doctor (opt 5) **20/0** | **40 / 0** | **L2** | Both are Dactyls; mission-support option |
| Mobile Steel Phalanx Duo | Steel Phalanx Duo | 2 | Makhai FO K1 Combi (opt 4) **29/0**; Scylla HD FTO without Charybdis (opt 7) **25/0.5** | **54 / 0.5** | **L2** | Makhai is the mandatory source; the 25pt Scylla FTO does not include a bot |
| TAG/repair Duo | Heavy Duo | 2 | Agamemnon AP HMG (opt 1) **65/1.5**; Dactyl Engineer/Adhesive (opt 1) **20/0** | **85 / 1.5** | **L1** | Legal Heavy source; mixed identities mean Level 1, not automatically Level 2 |
| **Efficient Phoenix/Machaon attack Core** | Myrmidons Core | 3 | Phoenix HRL (opt 1) **32/1.5**; Machaon Doctor (opt 1) **37/0.5**; Myrmidon Chain Rifle (opt 4) **16/0** | **85 / 2** | **L3** | [#190](../../notes/battle-reports/181-190-n5-battle-report-tactical-analysis.md#L265) confirms the three named models; exact loadouts reconstructed |
| Report-tested budget ranged Core | Thorakitai Core | 3 | Makhai Missile Launcher (opt 2) **31/1.5**; Thorakites Paramedic (opt 7) **14/0**; Thorakites SMG (opt 1) **12/0** | **57 / 1.5** | **L2** | [#204](../../notes/battle-reports/201-210-n5-battle-report-tactical-analysis.md#L126); mixed source identities give Level 2 |
| Cheap all-Dactyl-equivalent Haris | Dactyl Haris | 3 | Dactyl Engineer/Adhesive (opt 1) **20/0**; Dactyl Doctor (opt 5) **20/0**; K2 E/Marat FTO (opt 1) **11/0** | **51 / 0** | **L3** | K2 counts as Dactyl; one native Dactyl is present |
| **Report-tested attack/hacking Haris** | Steel Phalanx Haris | 3 | Hoplite HMG (opt 1) **40/1.5**; Scylla HD FTO without Charybdis (opt 7) **25/0.5**; Alkê MULTI Rifle/NCO (opt 1) **27/0** | **92 / 2** | **L2** | [#190](../../notes/battle-reports/181-190-n5-battle-report-tactical-analysis.md#L265); Alkê is Wildcard but not a third Steel Phalanx equivalent |
| Pure Steel Phalanx Haris | Steel Phalanx Haris | 3 | Makhai Missile Launcher (opt 2) **31/1.5**; Makhai FO K1 Combi (opt 4) **29/0**; Scylla HD FTO without Charybdis (opt 7) **25/0.5** | **85 / 2** | **L3** | Required Makhai present; same Steel Phalanx bracket identity |
| Scylla + distinct Charybdis FTO Haris | Steel Phalanx Haris | 3 | Hoplite Specialist MULTI Rifle (opt 3) **36/0**; Scylla HD FTO (opt 7) **25/0.5**; Charybdis FTO standalone (Scylla-linked entry) **12/0** | **73 / 0.5** | **L3** | Use the paid 25+12=37/0.5 two-trooper FTO package; not the 32pt Scylla with synchronized Peripheral |

**Legality and evidence cautions:** Core **4 max**, one source hero for Myrmidons, one Thorakites for Thorakitai, one Makhai/Hoplite for Steel Phalanx Duo/Haris, one Dactyl for Dactyl Duo/Haris, and one Agamemnon/Hoplite for Heavy Duo. Generic Wildcards do not automatically count toward the named family's level. K2 is legal **only via FTO** in the listed families and **never in a Myrmidon Core**. A normal Scylla 32/0.5 synchronized Charybdis is **one** controller package, not two Fireteam members; distinct Scylla 25/0.5 FTO and Charybdis 12/0 FTO are accounted for individually in the 37/0.5 example. Historical #011 Myrmidon Haris and K2-in-Myrmidons links cannot be copied into N5.3.

**Evidence strength:** #052, #151, #190, and #204 are identified played formations; current option-by-option costs are reconstructed examples rather than claims that the original streamer used those precise loadouts. The other rows are chart-legal *recommendations*, not asserted tournament-tested links.


### Optional Core expansions — reference only

The following are preserved as costed legal or historical expanded examples, **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add any fourth/fifth troopers individually if justified. Expanded costs/levels below are not base costs. Actual report headcounts remain unchanged.

| Recommendation / architecture | Legal family | Models | Exact members and individual points/SWC | **Total pts / SWC** | **FT level** | Evidence and caveat |
|---|---|---:|---|---:|---:|---|
| **Best balanced pure Myrmidon Core** | Myrmidons Core | 4 | Phoenix HRL (opt 1) **32/1.5**; Machaon Doctor (opt 1) **37/0.5**; Myrmidon Officer CoC AP SMG (opt 2) **30/0.5**; Myrmidon Chain Rifle (opt 4) **16/0** | **115 / 2.5** | **L4** | All four are Myrmidon equivalents; efficient apex assault/Doctor/Eclipse/CoC blend |
| Ajax brawler pure Core | Myrmidons Core | 4 | Phoenix HRL (opt 1) **32/1.5**; Machaon Doctor (opt 1) **37/0.5**; Ajax FTO MULTI Rifle (opt 1) **39/0**; Myrmidon Chain Rifle (opt 4) **16/0** | **124 / 2** | **L4** | Ajax 45pt Forward Deployment option is not legal in this Core |
| **Report-tested Hector utility Core** | Myrmidons Core | 4 | Hector Plasma Rifle Lieutenant (opt 3) **65/0**; Eudoros Mk12 (opt 1) **36/0**; Myrmidon Chain Rifle (opt 4) **16/0**; Acmon Engineer (opt 1) **31/0** | **148 / 0** | **L2** | [#052](../../notes/battle-reports/051-060-n5-battle-report-tactical-analysis.md#L57) names all four members; Hector profile selected here for a costed N5.3 version |
| **Best-value 4-Thorakites Core** | Thorakitai Core | 4 | Thorakites SMG (opt 1) **12/0**; Thorakites FO (opt 6) **13/0**; Thorakites Paramedic (opt 7) **14/0**; Thorakites Feuerbach (opt 9) **23/1.5** | **62 / 1.5** | **L4** | Pure Thorakitai identity and inexpensive scoring/ARO mix |
| Alkê command/Engineer Core | Thorakitai Core | 4 | Thorakites SMG (opt 1) **12/0**; Thorakites FO (opt 6) **13/0**; Alkê MULTI Rifle/NCO (opt 1) **27/0**; Dactyl Engineer/Adhesive (opt 1) **20/0** | **72 / 0** | **L3** | Alkê counts as Thorakites; Dactyl contributes utility but not Level 4 |

## Reverse index — unit → Fireteam access

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| ACMON, Sergeant of DACTYLS | 744 | Myrmidons Fireteams (CORE): 0–1; ACMON<br>Dactyls Fireteams (DUO/ HARIS): 0–1; ACMON (Dactyl)<br>Thorakitai Fireteams (CORE): 0–1; ACMON |
| AGAMEMNON the Atreides | 1594 | Heavy Fireteams (DUO): 0–1 *; AGAMEMNON |
| AJAX the Great, MYRMIDON Officer | 610 | Myrmidons Fireteams (CORE): 0–1 *; AJAX FTO (Myrmidon) |
| ARJUNA Unit | 1178 | Wildcards: 0–1; ARJUNA FTO |
| CHANDRA SERGEANT THRASYMEDES | 615 | Wildcards: 0–1; THRASYMEDES FTO (Thorakites) |
| CHANDRA SPEC-OPS | 1922 | Myrmidons Fireteams (CORE): 0–1; CHANDRA Spec-Ops<br>Thorakitai Fireteams (CORE): 0–1; CHANDRA Spec-Ops |
| DACTYLS | 616 | Myrmidons Fireteams (CORE): 0–1; DACTYL<br>Dactyls Fireteams (DUO/ HARIS): 1–2; DACTYL<br>Steel Phalanx Fireteams (DUO/ HARIS): 0–1; DACTYL<br>Thorakitai Fireteams (CORE): 0–2; DACTYL<br>Heavy Fireteams (DUO): 0–1; DACTYL |
| EUDOROS, MYRMIDON Officer | 609 | Myrmidons Fireteams (CORE): 0–1 *; EUDOROS (Myrmidon) |
| HECTOR, Homeridae's Champion | 754 | Wildcards: 0–1; HECTOR |
| HIPPOLYTA, Amazon Officer | 1471 | Wildcards: 0–1; HIPPOLYTA (Myrmidon) |
| HOPLITES Heavy Regiment | 1591 | Steel Phalanx Fireteams (DUO/ HARIS): 0–2 *; HOPLITE (Steel Phalanx)<br>Heavy Fireteams (DUO): 0–1 *; HOPLITE |
| K2 AUXILIARS | 1856 | Dactyls Fireteams (DUO/ HARIS): 0–1; K2 AUXILIAR FTO (Dactyl)<br>Steel Phalanx Fireteams (DUO/ HARIS): 0–1; K2 AUXILIAR FTO<br>Thorakitai Fireteams (CORE): 0–1; K2 AUXILIAR FTO |
| MACHAON, Myrmidon Doctor-Officer | 607 | Myrmidons Fireteams (CORE): 0–1 *; MACHAON (Myrmidon) |
| MAKHAI, Steel Phalanx's Operative Unit | 1593 | Steel Phalanx Fireteams (DUO/ HARIS): 0–3 *; MAKHE (Steel Phalanx)<br>Thorakitai Fireteams (CORE): 0–1; MAKHE |
| MYRMIDON Officer | 601 | Myrmidons Fireteams (CORE): 0–3 *; MYRMIDON OFFICER (Myrmidon) |
| MYRMIDONS | 588 | Myrmidons Fireteams (CORE): 0–4; MYRMIDON |
| NESAIE ALKÊ, Thorakitai Warrant Officer | 604 | Wildcards: 0–1; ALKÊ (Thorakites) |
| PHOENIX, Veteran Myrmidon Officer | 608 | Myrmidons Fireteams (CORE): 0–1 *; PHOENIX (Myrmidon) |
| SCYLLA, Steel Phalanx's Sergeant | 721 | Steel Phalanx Fireteams (DUO/ HARIS): 0–1; SCYLLA FTO (Steel Phalanx)<br>Steel Phalanx Fireteams (DUO/ HARIS): 0–1; CHARYBDIS FTO (Steel Phalanx) |
| THAMYRIS the Aoidos | 612 | Wildcards: 0–1; THAMYRIS |
| THORAKITAI | 600 | Thorakitai Fireteams (CORE): 1–4; THORAKITES |

## Reinforcements boundary

Army version `7.26246.159` points Steel Phalanx to **Reinforcements list ID 799**. Reinforcement entries and any Reinforcement-specific Fireteams are not merged into the standard roster or standard Fireteam chart above. When analyzing a Reinforcements game, load the Reinforcements list as a separate force component and apply its own availability/chart rather than treating its units as normal Steel Phalanx AVA.

## Validation notes

- Standard roster count checked against the Steel Phalanx Army aggregate: **35** entries assigned to faction `702`, plus optional Spec-Ops/Team-Ops hooks.
- All selectable standard profiles above preserve current Army points and SWC from source version **7.26246.159**.
- FTO-only Fireteam access is explicitly retained for Ajax, Arjuna, Thrasymedes, K2 Auxiliars, Scylla, and Charybdis where the chart/profile requires it.
- Steel Phalanx's sectorial-specific **Core maximum of 4** is applied to both Myrmidon and Thorakitai Core construction.
- Generic catalog mercenaries that merely appear in the aggregate Army payload without Steel Phalanx faction availability are intentionally excluded.
- Source oddities that could matter to audits are preserved rather than silently normalized: K2 FTO options 2/3 are distinct Cybermine and PARA Mine Dispenser profiles; weapon modifiers (+1B Flash Pulse and Breaker Pistol, -6 PARA CC Weapon) and mine types verified against pinned Army JSON extra IDs 8, 7, 341 and 342 and the user-supplied Army screenshot (2 December 2026); Scylla retains unresolved raw source modifier IDs where needed; Thamyris's HD upgrades and Flash Pulse modifier have been resolved by cross-checking the pinned raw profile with the [human-readable N5 profile](https://human-sphere.com/Thamyris).

**Tactical and purchasing analysis:** [Steel Phalanx faction guide](../../notes/factions/steel-phalanx.md#n53-tactical-cross-references-battle-reports-and-collection-audit). This file remains authoritative for roster, profiles, Fireteams, and validation.
