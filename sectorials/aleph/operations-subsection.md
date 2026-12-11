---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 703
sectorial_slug: operations-subsection
sectorial_name: Operations Subsection
parent_faction: ALEPH
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Operations Subsection roster, profiles/loadouts and composite states, canonical Fireteam chart, exact FTO restrictions, reverse Fireteam access, optional-mode hooks, and Reinforcements boundary."
---

# Operations Subsection (OSS) — N5.3 sectorial reference

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.480` (initial release).

- **Tarkshya:** Remove Super-Jump (7.5). MULTI Red Fury 45 pts; MULTI Marksman Rifle/AP SMG 42; MULTI Marksman Rifle 38. Chain-colt replaces Chain Rifle on applicable options. Operator MOV 10-10, BS 12, PH 9, Mimetism (-3); Forward Observer and Flash Pulse lose +1SD.
- **Dasyus:** Remove Hacking Device option (33 pts), retain KHD. Boarding Shotgun 29 pts, gains Specialist Operative and Flash Pulse. Minelayer (2) 31/1; new Minelayer (1) AP SMG/Pulzar/Viral Mine 30/0.5.
- **Optimate Agent Maximus:** Minimus MateBot has no independent order; other profiles and points unchanged.
- **Ruby Monday:** Classification Character rather than Mercenary; cost and profiles unchanged.


## Overview and provenance

This file is the repository reference for **Operations Subsection (OSS)** (Army sectorial ID `703`). It is intended to be sufficient for ordinary list-building questions about OSS roster membership, AVA, profile costs/SWC, profile distinctions, dependencies, and Fireteam legality.

Primary data source:

- Corvus Belli Army data snapshot mirrored by `massayoshi/infinity-army-backup`.
- Pinned source commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- Army dataset: `n5/operations/7.26246.159.json`.
- Source blob: `a37001ab696082155005eea050bbf013c702a7ac`.
- Army version: **7.26246.159**.
- Sectorial ID: **703**.
- Parent ALEPH ID: **701**.
- Reinforcements list ID exposed by the dataset: **799**.
- Cross-check/reference model commit: InfinityDB `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: **N5.3 + N5 FAQ v0.1**.

Coverage policy:

- The **48 standard logical roster entries** whose faction availability includes OSS are included below.
- Generic Soldier-of-Fortune catalog records present in the aggregate payload with `factions: []` are excluded.
- Faction-listed mercenary/NA2-origin records such as Authorized Bounty Hunters, Sforza, Ruby Monday, CSU, Miranda Ashcroft, Motorized Bounty Hunters, Hawkwood, Andromeda, Johnny Kao, Maximus, and Claire Lazhari are normal OSS roster entries and are included.
- **Chandra Spec-Ops** and **ALEPH Team-Ops** are optional-mode hooks, not ordinary matched-play roster entries.
- Reinforcements (`army_id: 799`) are kept distinct from the normal OSS roster and Fireteam chart.
- Fireteam legality comes from the canonical chart below, not from an `FTO` label by itself.
- Where Army marks multiple alternatives `required: true`, this file follows the repository convention and treats them as a **required source-choice set**: a legal Fireteam must contain a member from that required set; every marked row is not simultaneously mandatory.
- Composite/alternate profiles and Peripherals remain under their parent logical unit rather than becoming extra roster entries.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Operations Subsection (OSS) |
| Parent faction | ALEPH |
| Army ID | 703 |
| Rules baseline | N5.3 |
| Standard roster units | 48 |
| Optional-mode records | 2 |
| Linked Reinforcement roster | Army ID 799 |
| Main Fireteam chart | yes |

## Fireteam chart limits and sectorial-level restrictions

Current army-wide limits: **Core 1; Haris 1; Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Standard roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | Army ID | AVA | Type | Fireteam access |
|---|---:|---:|---|---|
| Danavas Hackers | 950 | 3 | LI | OperationS max 1 |
| Dawon Tacbots | 1770 | 2 | REM | OperationS max 1; Samarthan max 2 |
| Authorized Bounty Hunters | 49 | 3 | LI | Bounty Hunter required-choice source, max 3 |
| Posthumans | 597 | special | LI/SK/HI/MI | —; 2–3 Proxies as one G:Jumper troop |
| Shakti, Yadu Officer | 1191 | 1 | MI | Samarthan; Asuras; counts as Yadu/Asura as charted |
| Asuras | 584 | 4 | HI | Asuras Duo/Haris, min 1 max 3 |
| Father Lucien Sforza | 198 | 1 | MI | Bounty Hunters, FTO opts 2–3 only |
| Dasyus | 587 | 3 | SK | — |
| Arjuna Unit | 1178 | 2 | MI | Wildcard, FTO opts 1/7/10 only |
| Kazurabā Ruby Monday | 1890 | 1 | HI | — |
| Maruts | 585 | 2 | TAG | MAX-OP required-choice source, max 1 |
| Netrods | 595 | 2 | LI | — |
| Yudbots | 192 | 4 | REM | —; Servant Peripheral |
| Satrah Unit | 1772 | 1 | MI | Samarthan max 1 |
| Andromeda | 788 | 1 | MI | — |
| CSU, Corporate Security Unit | 122 | 2 | LI | OperationS max 2 |
| Dart, Optimate Huntress | 1130 | 1 | SK | — |
| Thorakitai | 600 | 2 | MI | — |
| Apsaras | 1174 | 2 | LI | Samarthan max 1 |
| Miranda Ashcroft | 51 | 1 | LI | Bounty Hunters max 1 |
| Probots | 596 | 2 | REM | — |
| Deva Functionaries | 109 | 5 | MI | OperationS; Samarthan; Asuras; Bounty Hunters; MAX-OP |
| Artalis Unit | 1771 | 1 | LI | OperationS; Samarthan; MAX-OP |
| Maximus, Optimate and HexaDome Legend | 1720 | 1 | TAG | MAX-OP required-choice source, max 1 |
| Nagas | 59 | 3 | SK | — |
| Kyra Sharma | 1897 | 1 | HI | Samarthan/Optimates, FTO opt 1 only |
| Kinnara Scoutbots | 1901 | 2 | REM | — |
| Johnny Kao | 1892 | 1 | MI | MAX-OP; Optimates required-choice source |
| Daleth Rebots | 590 | 2 | REM | — |
| Lamedh Rebots | 593 | 2 | REM | — |
| Motorized Bounty Hunters | 1565 | 2 | LI | Bounty Hunter required-choice source, max 2 |
| Samekh Rebots | 592 | 1 | REM | Wildcard, FTO opt 2 only |
| John Hawkwood | 1556 | 1 | MI | Wildcard in Bounty Hunters only |
| Optimate Agent Maximus | 1862 | 1 | MI | Wildcard in Samarthan/Optimates, FTO opts 2/4 only |
| Garuda Tacbots | 110 | 3 | REM | — |
| Tarkshya Interception Wing | 1904 | 1 | VH | — |
| Pilot-X Team | 1903 | 1 team | LI + REM | Optimates max 1 |
| Shukra Consultants | 1128 | 2 | LI | — |
| Riksha Tacbots | 1769 | 2 | REM | OperationS max 1; Samarthan required-choice max 2 |
| Zayin Rebots | 591 | 1 | REM | — |
| Warcors | 50 | 1 | LI | — |
| Yadu | 1129 | 5 | MI | Samarthan required-choice; Asuras; MAX-OP |
| Sophotects | 185 | 2 | MI | — |
| Rudras GunBots | 1197 | 2 | REM | Wildcard, FTO opts 2/4 only |
| Sharvara HoundBots | 1899 | 2 | REM | OperationS; Samarthan; MAX-OP; Optimates |
| Yaksha Tacbots | 1906 | 2 | REM | — |
| Dr. Claire Lazhari | 1894 | 1 | LI | Samarthan/Optimates all profiles; Asuras/MAX-OP FTO opt 2 only |
| Dikpala Tacbots | 1898 | Total | REM | OperationS required-choice source, max 5 |

### Optional-mode entries

| Unit | Army ID | Mode | Fireteam hook |
|---|---:|---|---|
| Chandra Spec-Ops | 1922 | Infinity Spec-Ops | chart placeholder max 1 in OperationS, Samarthan, Asuras, Bounty Hunters, MAX-OP |
| ALEPH Team-Ops | 1936 | Infinity Team-Ops | optional-mode only; not an ordinary matched-play roster entry |

## Unit details

Notation: stats are `MOV CC BS PH WIP ARM BTS VITA S`. `STR` is called out where the source models Structure. Costs are `pts / SWC`. Army option IDs are preserved.

### Danavas Hackers — `danavas-hackers`

- **Stats:** `10-10 15 11 11 15 1 3 1 2`; AVA 3, LI.
- **Rules:** Courage; Cube 2.0.
- **Option 2:** **22 / 0.5** — Combi Rifle, Pitcher, Breaker Pistol, CC Weapon; Hacker, Hacking Device Plus with **Oblivion (+1B)**.

### Dawon Tacbots — `dawon-tacbots`

- **Stats:** `15-10 22 11 13 12 1 3 1 2`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Martial Arts L2, Courage, Dogged, Religious Troop, Immunity (Enhanced); ECM: Hacker (-3). The source carries two Dodge modifiers (`+3` and `+5`) and they are preserved as source data rather than collapsed here.
- **Option 1:** **20 / 0** — Chain Rifle (+1B), Flammenspeer, MULTI Pistol (+1B), E/M CC Weapon (PS=6).
- **Option 2:** **19 / 0** — Pulzar (+1B), Blitzen, MULTI Pistol (+1B), Shock CC Weapon (PS=6).
- **Option 3:** **20 / 0** — Boarding Shotgun, MULTI Pistol (+1B), Shock CC Weapon (PS=6).
- **Option 4:** **19 / 0** — Chain Rifle, Flammenspeer, MULTI Pistol (+1B), E/M CC Weapon (PS=6).
- **Option 5:** **18 / 0** — Pulzar, Blitzen, MULTI Pistol (+1B), Shock CC Weapon (PS=6).

### Authorized Bounty Hunters — `authorized-bounty-hunters`

- **Stats:** `10-10 16 12 10 13 1 3 1 2`; AVA 3, LI.
- **Rules:** Booty (ReRoll), Stealth.
- **Option 2:** **12 / 0** — Boarding Shotgun, Heavy Riotstopper, Pistol, PARA CC Weapon (-6).
- **Option 3:** **19 / 0.5** — Sniper Rifle, Breaker Pistol (+1B), PARA CC Weapon (-6).
- **Option 4:** **21 / 1** — Spitfire, Boarding Pistol, PARA CC Weapon (-6).
- **Option 5:** **12 / 0** — Submachine Gun, Akrylat-Kanone, Breaker Pistol, PARA CC Weapon (-6).

### Posthumans — `posthumans`

**Army relation:** select **minimum 2, maximum 3 Proxies**. Only one Proxy may be taken per model. All selected Proxies must be in the same Combat Group and together count as one trooper for the G:Jumper troop.

#### Proxy Mk.1

- **Stats:** `10-10 13 13 11 15 2 3 1 2`; LI.
- **Rules:** G:Jumper, Courage, Mimetism (-3), No Wound Incapacitation.
- **Option 1 Hacker:** **14 / 0.5** — Combi Rifle, Nanopulser, Pistol, CC Weapon; Hacking Device.
- **Option 2 Engineer:** **13 / 0** — Combi Rifle, Nanopulser, D-Charges, Pistol, CC Weapon; Deactivator, GizmoKit.
- **Option 3 Doctor:** **13 / 0** — Combi Rifle, Nanopulser, Pistol, CC Weapon; MediKit.

#### Proxy Mk.2

- **Stats:** `10-10 13 13 13 15 1 0 1 2`; SK.
- **Rules:** G:Jumper, Surprise Attack (-3), Courage, Camouflage, Infiltration, Mimetism (-6), Stealth, NWI, Total Terrain.
- **Option 1:** **26 / 1.5** — MULTI Sniper Rifle, Pistol, CC Weapon.
- **Option 2 Hacker:** **22 / 0.5** — Boarding Shotgun, Pistol, CC Weapon; Hacking Device.

#### Proxy Mk.4

- **Stats:** `10-10 13 14 14 15 5 6 2 2`; HI.
- **Rules:** G:Jumper, BS Attack (-3), Courage, Immunity (AP).
- **Option 1:** **30 / 1.5** — HMG, Nanopulser, Pistol, CC Weapon.
- **Option 2:** **26 / 1.5** — Heavy Rocket Launcher, Submachine Gun, Nanopulser, Pistol, CC Weapon.

#### Proxy Mk.5

- **Stats:** `10-10 14 13 11 15 3 3 1 2`; MI.
- **Rules:** G:Jumper, Courage, Forward Deployment (+10), NWI.
- **Option 1:** **21 / 0.5** — Mk12, Heavy Pistol, CC Weapon; BS Attack (+1SD).
- **Option 2 FO:** **13 / 0.5** — Submachine Gun (+1B), Flash Pulse, E/M Grenades, Heavy Pistol, CC Weapon; Forward Observer.

### Shakti, Yadu Officer — `yadu-officer-shakti`

- **Stats:** `15-5 16 13 11 14 3 6 2 2`; AVA 1, MI.
- **Rules/equipment:** Courage, Number 2, Warhorse; Albedo (-6), Killer Hacking Device with Trinity (PS=5).
- **Option 1:** **35 / 0** — Mk12, E/Marat, AP Mine, Heavy Pistol, CC Weapon; Hacker.
- **Option 2:** **37 / 0** — option 1 plus Armed Turret (E/Mitter); Hacker.
- **Option 3 Lieutenant:** **35 / 0** — option 1 weapons; Hacker, Lieutenant.
- **Option 4 Lieutenant:** **37 / 0** — option 2 weapons; Hacker, Lieutenant.

### Asuras — `asuras`

- **Stats:** `15-5 20 14 14 15 5 6 2 2`; AVA 4, HI.
- **Rules/equipment:** Courage, NWI; ECM: Hacker (-3), MSV3.
- **Option 2:** **61 / 1.5** — AP Spitfire, Pulzar, MULTI Pistol, AP CC Weapon (PS=6).
- **Option 3 Hacker:** **63 / 0.5** — MULTI Marksman Rifle, Pulzar, MULTI Pistol, AP CC Weapon (PS=6); Hacking Device Plus, Trinity (+1SD).
- **Option 5 Lieutenant:** **65 / 1** — option 2 weapons; Lieutenant (+1 Order), generating two Lieutenant orders.
- **Option 6 Lieutenant Hacker:** **67 / 0** — option 3 weapons; Lieutenant (+1 Order), Hacking Device Plus, Trinity (+1SD).

### Father Lucien Sforza — `father-lucien-sforza`

- **Stats:** `10-10 19 13 11 13 2 3 1 2`; AVA 1, MI.
- **Rules/equipment:** X-Visor; BS Attack (+1SD), Immunity (ARM), Combat Instinct, Stealth, NCO, Dogged, Warhorse.
- **Option 1 — SFORZA:** **26 / 0** — Viral Rifle, Adhesive Launcher Rifle, Nanopulser, Heavy Pistol, PARA CC Weapon (-9); Holoprojector, Surprise Attack (-3), Forward Deployment (+10). **Not FTO.**
- **Option 2 — SFORZA FTO:** **23 / 0** — same core weapons; FTO.
- **Option 3 — SFORZA FTO:** **26 / 0** — option 2 plus Albedo (-6); FTO.

### Dasyus — `dasyus`

**November 25 profile correction (overrides archived fields):** Remove Hacking Device option (33 pts), retain KHD. Boarding Shotgun 29 pts, gains Specialist Operative and Flash Pulse. Minelayer (2) 31/1; new Minelayer (1) AP SMG/Pulzar/Viral Mine 30/0.5.

- **Stats:** `15-5 16 13 12 14 1 3 1 2`; AVA 3, SK.
- **Rules:** BS Attack (+1SD), Surprise Attack (-3), Courage, Camouflage, Hidden Deployment, Mimetism (-6), Infiltration (ReRoll), Immunity (Shock), Stealth, Total Terrain.
- **Option 2:** **29 / 0** — Boarding Shotgun, Pulzar, D-Charges, Flash Pulse, Silenced Pistol (PS=7), CC Weapon; Specialist Operative.
- **Option 3:** **34 / 1.5** — MULTI Sniper Rifle, Pulzar, Silenced Pistol (PS=7), CC Weapon.
- **Option 4 KHD:** **31 / 0** — AP Submachine Gun, Pulzar, D-Charges, Silenced Pistol (PS=7), CC Weapon; Killer Hacking Device.
- **Option 6 FO:** **29 / 0** — AP Submachine Gun, Pulzar, D-Charges, Flash Pulse, Silenced Pistol (PS=7), CC Weapon; Deployable Repeater, Forward Observer.
- **Option 8:** **31 / 1** — AP Submachine Gun, Pulzar, Viral Mine, D-Charges, Silenced Pistol (PS=7), CC Weapon; Minelayer (2).
- **Option 9:** **30 / 0.5** — AP Submachine Gun, Pulzar, Viral Mine, D-Charges, Silenced Pistol (PS=7), CC Weapon; Minelayer.


### Arjuna Unit — `arjuna-unit`

- **Stats:** `15-5 17 13 11 14 3 3 1 2`; AVA 2, MI.
- **Rules:** Immunity (Shock), Mimetism (-3), Specialist Operative, Dodge (+5), Tactical Awareness, Religious Troop. Non-FTO field profiles add Forward Deployment (+20).
- **FTO option 1:** **21 / 0** — Boarding Shotgun (+1SD), Flash Pulse (PS=5), D-Charges, Breaker Pistol, CC Weapon.
- **Option 2:** **32 / 0** — option-1 weapons + Forward Deployment; includes KiranBot 1.
- **Option 3:** **25 / 0** — option-1 weapons + Forward Deployment; no peripheral.
- **FTO option 7:** **30 / 1.5** — Spitfire, D-Charges, Breaker Pistol, CC Weapon; TinBot Firewall (-3).
- **Option 8:** **42 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 1.
- **Option 9:** **35 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; no peripheral.
- **FTO option 10:** **23 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon; TinBot Firewall (-3).
- **Option 11:** **33 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 1.
- **Option 12:** **26 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; no peripheral.
- **Option 13:** **32 / 0** — option-1 weapons + Forward Deployment; includes KiranBot 2.
- **Option 14:** **33 / 0** — AP Submachine Gun, E/Mitter, D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 2.
- **Option 15:** **42 / 1.5** — Spitfire (+1SD), D-Charges, Breaker Pistol, CC Weapon + Forward Deployment; no TinBot; includes KiranBot 2.
- **KiranBots:** `15-5 13 11 11 11 1 3 1 2`, REM/Peripheral (STR 1, S2); ECM Hacker (-3), Peripheral (Synchronized), Courage, Forward Deployment (+20), Dodge (+2.5), Mimetism (-6). KiranBot 1: E/Marat (+1B), AP Heavy Pistol, PARA CC Weapon (-6); Deployable Repeater equipment. KiranBot 2: Pulzar (+1B), Viral Mine, AP Heavy Pistol, PARA CC Weapon (-6); **no Repeater**. Each is an internal 7-point included profile, not a separate purchase or Order.

Arjuna loadouts cross-checked against the [November 25 Army backup](https://github.com/massayoshi/infinity-army-backup/tree/e2a8532270a039796db45bd07b1d111dc7bc8311/n5) (7.26329.480) and its weapon metadata (weapon ID 63 = Viral Mine, not equipment ID 63 = Repeater); KiranBot details also confirmed by Army screenshot provided 1 December 2026. This is a unit-specific correction, not a full roster refresh.

### Kazurabā Ruby Monday — `kazuraba-ruby-monday`

**November 25 profile correction (overrides archived fields):** Classification Character rather than Mercenary; cost and profiles unchanged.

- **Stats:** `15-5 18 12 12 13 3 6 2 2`; AVA 1, HI/STR; Irregular.
- **Rules:** BS Attack (+1B), Booty, Dodge (+3), Immunity (IMM-B), Technorganic, Total Terrain, Climbing Plus, Specialist Operative.
- **Option 1:** **19 / 0** — Adhesive Launcher Rifle, Flash Pulse, E/M Grenades, Stun Pistol, CC Weapon; Irregular.

### Maruts — `maruts`

- **Stats:** `15-10 18 15 17 15 8 9 3 7`; AVA 2, TAG/STR.
- **Rules/equipment:** Remote Presence, Courage, Dodge (PH=11), GizmoKit (PH=13), Tactical Awareness, Total Terrain, CC Attack (+1B), BS Attack (SR-1); ECM: Guided (-6), MSV2.
- **Option 1:** **86 / 1.5** — MULTI HMG, Heavy Flamethrower, Pulzar, AP CC Weapon (PS=3); includes Karkata; Regular + Tactical Awareness.
- **Option 2 Lieutenant:** **90 / 2** — same weapons; Lieutenant, Strategos L2; includes Karkata.
- **Karkata:** `15-10 — — 10 12 0 3 1 1`, REM/STR; Courage, Dodge (+3), Mimetism (-3), Specialist Operative, Total Terrain, Peripheral (Ancillary). Internal source cost 3.

### Netrods — `netrods`

- **Stats:** immobile deployment profile; AVA 2, LI/STR.
- **Rules:** must deploy by Combat Jump during the Deployment Phase; Warhorse, Combat Jump (PH=12), Religious Troop.
- **Option 1:** **6 / 0** — no weapons; Regular order.

### Yudbots — `yudbots`

- **Stats:** `15-10 11 8 10 13 0 3 1 1`; AVA 4, REM/STR Peripheral.
- **Rules:** Peripheral (Servant), Courage, Mimetism (-3).
- **Option 1:** **3 / 0** — PARA CC Weapon (-3); no independent order.

### Satrah Unit — `satrah-unit`

- **Stats:** `10-10 16 13 11 14 2 3 1 2`; AVA 1, MI.
- **Rules/equipment:** Stealth, Climbing Plus; Albedo (-6), MSV2.
- **Option 1:** **24 / 0** — Thunderbolt (+1B), Pulzar, Heavy Pistol, CC Weapon.
- **Option 4:** **24 / 0** — MULTI Marksman Rifle, Pulzar, Heavy Pistol, CC Weapon.
- **Option 5 Hacker:** **20 / 0** — Submachine Gun, Pulzar, Cybermine, Heavy Pistol, CC Weapon; Killer Hacking Device carrying the source Firewall (-3) upgrade.

### Andromeda — `andromeda`

- **Stats:** `15-5 21 12 12 13 2 3 1 4`; AVA 1, MI.
- **Rules:** Martial Arts L3, Courage, Dodge (+5), Guard, Immunity (Shock), Mimetism (-3), Specialist Operative, Stealth, NWI, Infiltration (PH=15).
- **Option 5:** **30 / 0** — Submachine Gun, Zapper, Flash Pulse, D-Charges, Breaker Pistol, DA CC Weapon (PS=6).
- **Option 6:** **33 / 0** — Boarding Shotgun (+1B), Zapper, Flash Pulse, D-Charges, Breaker Pistol, DA CC Weapon (PS=6).

### CSU, Corporate Security Unit — `csu-corporate-security-unit`

- **Stats:** `10-10 16 12 10 12 0 3 1 2`; AVA 2, LI.
- **Rules:** MetaChemistry, Sixth Sense; several profiles are Specialist Operatives.
- **Option 1:** **10 / 0** — Breaker Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6).
- **Option 2:** **11 / 0** — Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6).
- **Option 3:** **11 / 0** — Boarding Shotgun, MULTI Pistol, Adhesive Launcher Rifle (+1B), PARA CC Weapon (-6).
- **Option 4 Specialist:** **11 / 0** — Rifle, Light Shotgun, MULTI Pistol, Nanopulser (+1B), PARA CC Weapon (-6); Specialist Operative.
- **Option 5 Specialist:** **13 / 0** — Breaker Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6); Specialist Operative.

### Dart, Optimate Huntress — `dart-optimate-huntress`

- **Stats:** `10-10 16 13 13 13 1 3 1 2`; AVA 1, SK.
- **Rules/equipment:** MSV1; Surprise Attack (-3), Camouflage, Courage, Forward Deployment (+20), Mimetism (-3), Immunity (Shock), Stealth, NWI, Total Terrain, Climbing Plus, Specialist Operative, Decoy (1).
- **Option 1:** **35 / 0** — AP Submachine Gun, Viral Tactical Bow (+1SD), E/M Grenades, Pistol, CC Weapon.
- **Option 2:** **35 / 0** — AP Submachine Gun, Viral Tactical Bow (+1SD), Shock Mine, Pistol, CC Weapon.
- **Option 3:** **36 / 0.5** — option 2; Minelayer.
- **Option 4:** **42 / 0.5** — option 3; includes Sharvara_K-9 HoundBot.
- **Sharvara_K-9:** `15-10 22 11 12 12 0 3 1 3`, REM/Peripheral; Camouflage, Courage, Forward Deployment (+20), CC Attack (-6), Dodge (+3/+5 as source entries), Natural Born Warrior, Mimetism (-3), Stealth. Flash Pulse, Heavy Riotstopper, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon. Internal source cost 6.

### Thorakitai — `thorakitai`

- **Stats:** `10-10 16 12 11 13 3 0 1 2`; AVA 2, MI.
- **Option 1:** **12 / 0** — Submachine Gun, E/Mitter, Pulzar, Pistol, CC Weapon.
- **Option 2:** **14 / 0** — Combi Rifle, Nanopulser, Pistol, CC Weapon.
- **Option 6 FO:** **13 / 0** — option 1 plus Flash Pulse; Forward Observer.
- **Option 7 Paramedic:** **14 / 0** — option 1; MediKit, Paramedic.
- **Option 9:** **23 / 1.5** — Feuerbach, Nanopulser, Pistol, CC Weapon.

### Apsaras — `apsaras`

- **Stats:** `10-10 15 13 10 14 1 3 1 2`; AVA 2, LI.
- **Equipment:** Killer Hacking Device with Firewall (-3); Deployable Repeater on all listed profiles.
- **Option 1:** **17 / 0** — Submachine Gun, Zapper, Pistol, CC Weapon; Hacker.
- **Option 2 RemDriver:** **20 / 0** — same weapons; Hacker, RemDriver with source modifiers `CC=15`, `BS=13`, `WIP=14`.
- **Option 3 TAGCom:** **18 / 0** — same weapons; Hacker, TAGCom with Dodge (PH+3) and GizmoKit (PH+1).
- **Option 4 Lieutenant:** **20 / 0** — option 2; Hacker, Lieutenant.

### Miranda Ashcroft — `miranda-ashcroft-authorized`

- **Stats:** `10-10 19 12 10 13 1 3 1 2`; AVA 1, LI.
- **Rules:** CC Attack (-6), Mimetism (-6), Specialist Operative, Marksmanship, Stealth.
- **Option 1:** **27 / 0** — MULTI Rifle, PARA Mine, Boarding Pistol, Monofilament CC Weapon.
- **Option 2:** **25 / 0** — Boarding Shotgun, PARA Mine, Boarding Pistol, Monofilament CC Weapon.
- **Option 3:** **28 / 0** — Combi Rifle, E/Mitter (+1B), PARA Mine, Boarding Pistol, Monofilament CC Weapon.

### Probots — `probots`

- **Stats:** `10-10 13 11 10 13 2 3 1 4`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Baggage.
- **Option 1:** **8 / 0** — PARA CC Weapon (-3); Deactivator, Repeater.
- **Option 2 EVO:** **14 / 0.5** — PARA CC Weapon (-3); EVO Hacking Device, Hacker.
- **Option 3 TR:** **17 / 0** — Combi Rifle, PARA CC Weapon (-3); Repeater, Total Reaction.

### Deva Functionaries — `deva-functionaries`

- **Stats:** `10-10 15 12 11 15 2 3 1 2`; AVA 5, MI.
- **Rules:** Courage, Number 2, NWI, Immunity (Isolated).
- **Option 1:** **20 / 0** — Combi Rifle, Nanopulser, Pistol, CC Weapon.
- **Option 2:** **24 / 0** — option 1; includes Devabot.
- **Option 3:** **22 / 0** — MULTI Rifle, Nanopulser, Pistol, CC Weapon.
- **Option 4 Hacker:** **25 / 0.5** — option 1; Hacking Device.
- **Option 5 KHD:** **20 / 0** — Boarding Shotgun, Pistol, CC Weapon; Killer Hacking Device.
- **Option 6:** **21 / 0** — option 1; Triangulated Fire, Sensor.
- **Option 8 FO:** **21 / 0** — Combi Rifle, Nanopulser, Flash Pulse, Pistol, CC Weapon; Forward Observer.
- **Option 9:** **29 / 1** — Spitfire, Nanopulser, Pistol, CC Weapon; MSV2.
- **Option 10 Lieutenant:** **20 / 0** — option 1; Lieutenant.
- **Option 11 Lieutenant:** **24 / 0** — option 1; Lieutenant; includes Devabot.
- **Option 12 Lieutenant:** **21 / 0** — option 1; Lieutenant, Triangulated Fire, Sensor.
- **Devabot:** `15-10 13 10 10 11 0 3 1 2`, REM/Peripheral; Courage, Peripheral (Synchronized); Heavy Flamethrower, PARA CC Weapon (-3). Internal source cost 4.

### Artalis Unit — `artalis-unit`

- **Stats:** `10-10 17 12 10 14 1 3 1 2`; AVA 1, LI.
- **Rules/equipment:** BS Attack (SR-1), Dodge (+2.5), Immunity (Shock), NCO; Deactivator (ReRoll).
- **Option 1 Engineer:** **27 / 0** — Combi Rifle, Light Rocket Launcher, D-Charges, AP Heavy Pistol, CC Weapon; GizmoKit, Engineer.
- **Option 2 Engineer:** **23 / 0** — K1 Combi Rifle, D-Charges, AP Heavy Pistol, CC Weapon; GizmoKit, Engineer.
- **Option 3 Engineer:** **23 / 0** — MULTI Rifle, D-Charges, AP Heavy Pistol, CC Weapon; GizmoKit, Engineer.
- **Option 4 Doctor:** **23 / 0** — K1 Combi Rifle, D-Charges, AP Heavy Pistol, CC Weapon; MediKit, Doctor.

### Maximus, Optimate and HexaDome Legend — `maximus`

- **Stats:** `15-10 24 14 13 13 6 6 4 6`; AVA 1, TAG/STR.
- **Rules/equipment:** CC Attack (-6), BS Attack (SR-1), Courage, Dodge (+5), Natural Born Warrior, Immunity (ARM), Immunity (POS), Tactical Awareness, Transmutation (Escape System -3); ECM: Guided (-6).
- **Option 1:** **82 / 1.5** — AP HMG, E/M Carbine, Heavy Pistol, AP+DA CC Weapon (PS=4); Regular + Tactical Awareness.
- **Option 2:** **80 / 1** — AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CC Weapon (PS=4); Regular + Tactical Awareness.
- **Option 3 Lieutenant:** **82 / 0** — option 1 weapons; Lieutenant.
- **Operator Maximus alternate state:** `15-5 22 13 13 13 3 3 4 2`, MI; CC Attack (-6), Courage, Dodge (+2.5), Natural Born Warrior, Immunity (ARM), Specialist Operative, Tactical Awareness. Disabled/internal loadouts track the selected TAG loadout.
- **Army relation:** this Maximus and **Optimate Agent Maximus** are mutually exclusive normal-roster versions; the source also relates this Maximus to its Reinforcement counterpart.

### Nagas — `nagas`

- **Stats:** `10-10 16 12 12 14 1 0 1 2`; AVA 3, SK.
- **Rules:** Surprise Attack (-3), Courage, Camouflage, Infiltration, Mimetism (-3), Stealth, Dogged, Total Terrain.
- **Option 3:** **29 / 1.5** — MULTI Sniper Rifle, Nanopulser, Pistol, CC Weapon; BS Attack (+1SD).
- **Option 4:** **25 / 0.5** — Boarding Shotgun, Nanopulser, Shock Mine, Pistol, CC Weapon; Minelayer.
- **Option 5 KHD:** **27 / 0** — AP Submachine Gun, Nanopulser, D-Charges, E/M Mine, Pistol, CC Weapon; Killer Hacking Device.
- **Option 6 Hacker:** **29 / 0.5** — AP Submachine Gun, Nanopulser, D-Charges, Pistol, CC Weapon; Hacking Device with Carbonite (+1SD), Deployable Repeater.
- **Option 7 FO:** **25 / 0** — AP Submachine Gun, Nanopulser, Flash Pulse, D-Charges, Pistol, CC Weapon; Deployable Repeater, Forward Observer.
- **Option 8:** **26 / 0.5** — AP Submachine Gun, Nanopulser, Monofilament Mine, Pistol, CC Weapon; Minelayer.

### Kyra Sharma — `kyra-sharma-the-iron-maiden-of-the-optimates`

- **Stats:** `15-10 18 14 12 14 3 3 2 2`; AVA 1, HI.
- **Rules/equipment:** BS Attack (SR-1), Courage, Dodge (+5), Regeneration, Tactical Awareness, Super-Jump (+7.5; Jet Propulsion), source Immunity entries for ARM and Critical; MediKit (+1B).
- **Option 1 — KYRA SHARMA FTO:** **45 / 0** — MULTI Marksman Rifle, Light Riotstopper (+1B), WildParrot, Breaker Pistol (+1SD), PARA CC Weapon (-6); Paramedic. **Only this option receives Kyra's charted Fireteam access.**
- **Option 2:** **52 / 0** — MULTI Rifle, Light Riotstopper (+1B), Akrylat-Kanone, WildParrot, Breaker Pistol (+1SD), PARA CC Weapon (-6); Parachutist, Combat Jump, Paramedic. Not FTO.

### Kinnara Scoutbots — `kinnara-scoutbots`

- **Stats:** `15-5 23 12 12 12 1 3 1 2`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Martial Arts L2, Surprise Attack (-3), Courage, Dodge (+5), Mimetism (-3), Sensor, Decoy (2), Stealth, Climbing Plus, Specialist Operative, Total Terrain; ECM Hacker (-3).
- **Option 1:** **25 / 0.5** — Vulkan Shotgun, Heavy Flamethrower, D-Charges, E/M Mine, Pistol, Monofilament CC Weapon; Infiltration, Minelayer.
- **Option 2:** **24 / 0** — Vulkan Shotgun, Heavy Flamethrower, D-Charges, Eclipse Grenades, Pistol, Monofilament CC Weapon; Parachutist.
- **Option 3:** **24 / 0** — Submachine Gun, E/M Carbine, D-Charges, Eclipse Grenades, Pistol, Monofilament CC Weapon; Parachutist.

### Johnny Kao — `johnny-kao-optimate-and-technomancer-master`

- **Stats:** `15-5 18 13 12 14 3 6 2 2`; AVA 1, MI; Non-Hackable.
- **Rules/equipment:** Engineer (ReRoll), Mimetism (-3); Deactivator (ReRoll), GizmoKit (+1B), X-Visor.
- **Option 1:** **36 / 0** — Plasma Carbine, Zapper, Monofilament Mine, D-Charges, MULTI Pistol, CC Weapon.
- **Option 2:** **40 / 0** — MULTI Rifle, Zapper, Drop Bears (`ARM=0` source modifier), D-Charges, MULTI Pistol, CC Weapon.
- **Option 3:** **42 / 0** — MULTI Rifle, Zapper, Monofilament Mine, D-Charges, Armed Turret (Plasma Carbine), MULTI Pistol, CC Weapon.

### Daleth Rebots — `daleth-rebots`

- **Stats:** `15-10 13 11 10 13 0 3 1 3`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor, Climbing Plus; Deactivator, Repeater.
- **Option 1:** **15 / 0** — Combi Rifle, Flash Pulse, PARA CC Weapon (-3).
- **Option 2:** **18 / 0** — same weapons; Tactical Awareness.

### Lamedh Rebots — `lamedh-rebots`

- **Stats:** `15-15 13 8 11 13 0 3 1 3`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Mimetism (-3); Repeater.
- **Option 1:** **7 / 0** — Flash Pulse, PARA CC Weapon (-3).

### Motorized Bounty Hunters — `motorized-bounty-hunters`

- **Stats:** `20-15 17 12 10 13 1 3 1 4`; AVA 2, LI; Irregular + Impetuous.
- **Rules/equipment:** Booty (ReRoll), Limited Cover, Dodge (+5 cm / +2 in movement, not PH), Mimetism (-3); Motorcycle.
- **Profile verification (2026-12-08):** User-provided Army screenshot confirms MOV 8-6 in, Dodge (+2 in), AVA 2, all three loadouts and costs; other roster entries and Fireteam chart not reverified by this screenshot.
- **Option 1:** **8 / 0** — Boarding Shotgun, Pistol, PARA CC Weapon (-6), Heavy Riotstopper.
- **Option 2:** **9 / 0** — Submachine Gun, Chain-colt (+1B), Pistol, PARA CC Weapon (-6).
- **Option 3:** **16 / 0.5** — Red Fury, Breaker Pistol, PARA CC Weapon (-6).

### Samekh Rebots — `samekh-rebots`

- **Stats:** `15-10 13 12 10 13 0 3 1 3`; AVA 1, REM/STR.
- **Rules:** Remote Presence, Courage.
- **Option 1:** **16 / 1.5** — Missile Launcher, PARA CC Weapon (-3); BS Attack (Guided). Not FTO.
- **Option 2 — SAMEKH Rebot FTO:** **15 / 1.5** — Missile Launcher, Flash Pulse, PARA CC Weapon (-3). **Wildcard profile.**

### John Hawkwood — `john-hawkwood-mercenary-officer`

- **Stats:** `10-10 22 13 11 14 3 6 1 2`; AVA 1, MI.
- **Rules:** Martial Arts L1, BS Attack (+1SD), Courage, Immunity (Shock), Mimetism (-3), NWI, Stealth, Total Terrain.
- **Option 6:** **35 / 1** — K1 Sniper Rifle, Nanopulser (+1B), MULTI Pistol, DA CC Weapon (PS=7).
- **Option 7:** **40 / 0** — Combi Rifle (+1B), Nanopulser (+1B), MULTI Pistol, DA CC Weapon (PS=7); X-Visor, Chain of Command.
- **Fireteam:** Wildcard only in the Bounty Hunter family; counts as Bounty Hunter for Fireteam Level; no FTO restriction in the chart.

### Optimate Agent Maximus — `optimate-agent-maximus`

**November 25 profile correction (overrides archived fields):** Minimus MateBot has no independent order; other profiles and points unchanged.

- **Stats:** `15-5 22 13 13 13 3 3 1 2`; AVA 1, MI.
- **Rules/equipment:** CC Attack (-6), Courage, Dodge (+2.5), Natural Born Warrior, Immunity (ARM), Number 2, Specialist Operative, Tactical Awareness, NWI; Albedo (-3).
- **Option 1:** **48 / 1** — AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CC Weapon (PS=6); includes Minimus. Not FTO.
- **Option 2 — MAXIMUS AGENT FTO:** **45 / 1** — same weapons; TinBot (Repeater), no Minimus. FTO.
- **Option 3 Lieutenant:** **48 / +1 SWC** — option 1 weapons; Lieutenant; includes Minimus. Not FTO.
- **Option 4 — MAXIMUS AGENT FTO Lieutenant:** **45 / +1 SWC** — option 2 equipment; Lieutenant. FTO.
- **Minimus MateBot:** `15-10 21 9 11 12 0 3 1 1`, REM/Peripheral; Repeater, Peripheral (Synchronized), CC Attack (-6), Courage, Dodge (+3/+5 source entries), Mimetism (-3). Flash Pulse, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon.
- **Army relation:** mutually exclusive with the Maximus TAG normal-roster entry.

### Garuda Tacbots — `garuda-tacbots`

- **Stats:** `20-5 13 12 11 13 0 3 1 2`; AVA 3, REM/STR.
- **Rules:** Remote Presence, Courage, Mimetism (-3), Parachutist, Combat Jump, Super-Jump (Jet Propulsion).
- **Option 3:** **18 / 0** — Boarding Shotgun, Chain-colt (PS=6 source modifier), PARA CC Weapon (-3).
- **Option 4:** **25 / 1.5** — Spitfire, PARA CC Weapon (-3).
- **Option 5 FO:** **20 / 0** — Combi Rifle, Flash Pulse, PARA CC Weapon (-3); Forward Observer.

### Tarkshya Interception Wing — `tarkshya-interception-wing`

**November 25 profile correction (overrides archived fields):** Remove Super-Jump (7.5). MULTI Red Fury 45 pts; MULTI Marksman Rifle/AP SMG 42; MULTI Marksman Rifle 38. Chain-colt replaces Chain Rifle on applicable options. Operator MOV 10-10, BS 12, PH 9, Mimetism (-3); Forward Observer and Flash Pulse lose +1SD.

#### Interception Wing

- **Stats:** `20-5 — 13 12 13 4 6 3 7`; AVA 1, VH/STR.
- **Rules/equipment:** Remote Presence, Aerial, BS Attack (SR-1), Courage, Dodge (-3 source modifier), Mimetism (-6), No Cover, Super-Jump (Jet Propulsion), Tech-Recovery, Total Terrain, Transmutation (Escape System -2), GizmoKit (PH=13); ECM Hacker (-3), MSV1.
- **Option 1:** **45 / 1.5** — MULTI Red Fury, Chain-colt.
- **Option 2:** **42 / 0** — MULTI Marksman Rifle, AP Submachine Gun.
- **Option 3:** **38 / 0** — MULTI Marksman Rifle, Chain-colt.

#### Tarkshya Operator alternate state

- **Stats:** `10-10 13 12 9 13 3 3 3 2`; HI/STR.
- **Rules/equipment:** Remote Presence, Courage, Mimetism (-3), Forward Observer, Super-Jump (Jet Propulsion); ECM Hacker (-3), MSV1.
- Disabled/internal operator loadouts correspond to the selected primary option and add Flash Pulse, MULTI Pistol, and CC Weapon to the carried gun package.

### Pilot-X Team — `pilot-x-team`

**Dependency:** a Pilot-X Team is **1 Pilot-X plus 0–2 RacerBots Mk-III**. RacerBot Mk-III cannot be taken without Pilot-X, and all members of the team must belong to the same Combat Group.

#### Pilot-X

- **Stats:** `10-10 17 12 10 14 1 6 1 2`; LI.
- **Rules/equipment:** Immunity (Shock), RemDriver source modifiers; Hacking Device with Zero Pain.
- **Option 2:** **23 / 0.5** — E/Mitter, Flash Pulse, MULTI Pistol, PARA CC Weapon (-3); Hacker.

#### RacerBot Mk-III

- **Stats:** `20-10 13 11 12 11 0 3 1 2`; REM/STR, up to 2 within the team.
- **Rules/equipment:** Courage, Dodge (+5), No Cover, Remote Presence; Bangbomb (+4), ECM Hacker (-3), 360º Visor, Deployable Repeater.
- **Option 1:** **8 / 0** — Light Riotstopper, Mine Dispenser (PARA), Stun Pistol, PARA CC Weapon (-6).

### Shukra Consultants — `shukra-consultants`

- **Stats:** `10-10 16 12 11 14 1 3 1 2`; AVA 2, LI.
- **Rules/equipment:** Counterintelligence, Courage, Discover (+3); Biometric Visor.
- **Option 1 CoC:** **21 / 0** — Boarding Shotgun, Pistol, CC Weapon; Chain of Command.
- **Option 2 CoC:** **26 / 0** — MULTI Rifle, Nanopulser, Pistol, CC Weapon; Chain of Command.
- **Option 3 Lieutenant:** **24 / 0** — MULTI Rifle, Nanopulser, Pistol, CC Weapon; Lieutenant, Strategos L1.

### Riksha Tacbots — `riksha-tacbots`

- **Stats:** `15-5 13 13 10 13 3 3 1 2`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Dodge (+5), Mimetism (-3), Total Terrain; ECM Hacker (-3).
- **Option 1:** **18 / 0** — Boarding Shotgun, Chain-colt (PS=6 source modifier), PARA CC Weapon (-6).
- **Option 2:** **20 / 1.5** — Heavy Rocket Launcher, Light Shotgun, PARA CC Weapon (-6).
- **Option 3:** **24 / 1** — Red Fury, PARA CC Weapon (-6).
- **Option 4 FO:** **20 / 0** — Combi Rifle, Flash Pulse, PARA CC Weapon (-6); Forward Observer.

### Zayin Rebots — `zayin-rebots`

- **Stats:** `15-10 13 11 10 13 0 3 1 3`; AVA 1, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Total Reaction, Climbing Plus; 360º Visor.
- **Option 1:** **24 / 1** — HMG, PARA CC Weapon (-3).
- **Option 2:** **19 / 0** — Thunderbolt (+1B), PARA CC Weapon (-3).

### Warcors — `warcors-war-correspondents`

- **Stats:** `10-10 11 9 11 13 0 0 1 2`; AVA 1, LI; Irregular.
- **Option 1:** **3 / 0** — Flash Pulse, Stun Pistol, PARA CC Weapon (-3); 360º Visor.
- **Option 2:** **3 / 0** — same weapons; Sixth Sense.

### Yadu — `yadu`

- **Stats:** `15-5 15 13 11 14 3 6 1 2`; AVA 5, MI.
- **Rules/equipment:** Courage, Immunity (Shock), Number 2, NWI, Warhorse; Albedo (-6).
- **Option 1:** **28 / 0** — MULTI Rifle, E/Marat, Drop Bears, Heavy Pistol, CC Weapon.
- **Option 2:** **26 / 1.5** — Heavy Rocket Launcher, Submachine Gun, E/Marat, Heavy Pistol, CC Weapon.
- **Option 5:** **28 / 0** — MULTI Rifle, E/Marat, Disco Baller, Heavy Pistol, CC Weapon; Deactivator.
- **Option 6 Hacker:** **27 / 0.5** — Boarding Shotgun, E/Marat (+1B), Heavy Pistol, CC Weapon; Hacking Device with Carbonite (PS=6).
- **Option 7 FO:** **27 / 0** — MULTI Rifle, E/Marat, Flash Pulse, Heavy Pistol, CC Weapon; Forward Observer.
- **Option 8 NCO:** **34 / 1.5** — HMG, E/Marat, Heavy Pistol, CC Weapon; NCO.
- **Option 9 Lieutenant:** **28 / 0** — option-1 weapons; Lieutenant.

### Sophotects — `sophotects`

- **Stats:** `15-10 13 11 11 15 2 3 1 2`; AVA 2, MI.
- **Rules/equipment:** Courage, Engineer (ReRoll -3), Doctor, NWI, Immunity (Shock), Dodge (+2.5), Jump (+7.5); Deployable Cover, GizmoKit (+1B), MediKit.
- **Option 1:** **25 / 0** — Submachine Gun, Pulzar, Flash Pulse, D-Charges, Pistol, CC Weapon.
- **Option 3:** **32 / 0** — Combi Rifle, Pulzar, D-Charges, Armed Turret (Combi Rifle), Pistol, CC Weapon.
- **Option 4:** **30 / 0** — Submachine Gun, Pulzar, D-Charges, Armed Turret (Mk12), Pistol, CC Weapon.

### Rudras GunBots — `rudras-gunbots`

- **Stats:** `15-5 11 13 11 12 4 6 2 4`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, BS Attack (-3), BS Attack (SR-1), Courage, Immunity (AP), Tech-Recovery, Climbing Plus; ECM Hacker (-3), Repeater.
- **Option 2 — RUDRA FTO:** **35 / 0** — K1 Marksman Rifle, Pulzar, Panzerfaust, Heavy Pistol, PARA CC Weapon (-3). FTO.
- **Option 3:** **38 / 1** — Red Fury, Pulzar, Panzerfaust (+1SD), Heavy Pistol, PARA CC Weapon (-3). Not FTO.
- **Option 4 — RUDRA FTO:** **37 / 1** — Red Fury, Pulzar, Panzerfaust, Heavy Pistol, PARA CC Weapon (-3). FTO.

### Sharvara HoundBots — `sharvara-houndbots`

- **Stats:** `15-15 22 11 12 12 0 3 1 3`; AVA 2, REM/STR.
- **Rules:** Remote Presence, CC Attack (-6), Courage, Forward Deployment (+10), Dodge (+3/+5 as separate source entries), Natural Born Warrior, Mimetism (-3), Stealth, Super-Jump.
- **Option 1:** **17 / 0** — Light Shotgun, Heavy Riotstopper, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon.
- **Option 2:** **19 / 0** — Adhesive Launcher Rifle, Light Shotgun, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon.
- **Option 3:** **15 / 0** — Adhesive Launcher Rifle, Heavy Riotstopper, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon.

### Yaksha Tacbots — `yaksha-tacbots`

- **Stats:** `15-5 14 13 10 13 4 3 1 2`; AVA 2, REM/STR.
- **Rules/equipment:** Remote Presence, Surprise Attack (-3), Camouflage (1 Use), Courage, Forward Deployment (+20), Mimetism (-3), Total Terrain; ECM Hacker (-3).
- **Option 1:** **23 / 0** — AP Submachine Gun, Light Flamethrower, Mine Dispenser (Shock), PARA CC Weapon (-6).
- **Option 2:** **25 / 0.5** — E/M Carbine (+1SD), Light Flamethrower, MadTraps, PARA CC Weapon (-6); Minelayer.
- **Option 3 Specialist:** **27 / 0** — Boarding Shotgun (+1SD), Light Flamethrower, Mine Dispenser (Shock), PARA CC Weapon (-6); Specialist Operative.
- **Option 4 Specialist:** **31 / 1** — Red Fury, Light Flamethrower, D-Charges, PARA CC Weapon (-6); Specialist Operative.

### Dr. Claire Lazhari — `dr-claire-lazhari-genephilosopher-and-optimate`

- **Stats:** `15-5 16 13 10 14 1 3 1 2`; AVA 1, LI; Non-Hackable.
- **Rules/equipment:** BS Attack (Continuous Damage), MediKit (PH=17), Dodge (+3 and +2.5 source entries), Immunity (Enhanced), NWI; Albedo (-3), MediKit.
- **Option 1 — CLAIRE LAZHARI:** **33 / 0** — Breaker Combi Rifle, Nanopulser (+1B), Disco Baller, Viral Pistol (+1B), PARA CC Weapon (-3); Doctor (2W). Not FTO, but legal in chart rows that name Claire without an FTO restriction.
- **Option 2 — CLAIRE LAZHARI FTO:** **33 / 0** — same weapons; Doctor (+3). FTO; required for Asuras and MAX-OP access.

### Dikpala Tacbots — `dikpala-tacbots`

- **Stats:** `15-10 13 11 10 13 0 3 1 2`; AVA Total, REM/STR.
- **Rules/equipment:** Remote Presence, Courage, Mimetism (-3); ECM Hacker (-3).
- **Option 1:** **13 / 0** — Combi Rifle, PARA CC Weapon (-3).
- **Option 2:** **21 / 1** — HMG, PARA CC Weapon (-3).
- **Option 3:** **19 / 1** — MULTI Sniper Rifle, PARA CC Weapon (-3).
- **Option 4:** **15 / 0** — Combi Rifle, PARA CC Weapon (-3); Commlink, Specialist Operative.
- **Option 5:** **13 / 0** — Submachine Gun, Akrylat-Kanone, PARA CC Weapon (-3); Repeater.
- **Option 6:** **15 / 0** — Combi Rifle, PARA CC Weapon (-3); MediKit, Paramedic.

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/operations/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### OperationS Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| DIKPALA | 0 | 5 | * | — | `dikpala-tacbots` |
| DEVA | 0 | 5 | * | (Dikpala) | `deva-functionaries` |
| CSU | 0 | 2 | — | — | `csu-corporate-security-unit` |
| SHARVARA | 0 | 2 | — | (Dikpala) | `sharvara-houndbots` |
| ARTALIS | 0 | 1 | — | (Dikpala) | `artalis-unit` |
| DANAVAS | 0 | 1 | — | — | `danavas-hackers` |
| RIKSHA | 0 | 1 | — | — | `riksha-tacbots` |
| DAWON | 0 | 1 | — | — | `dawon-tacbots` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Samarthan Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| YADU | 0 | 5 | * | — | `yadu` |
| RIKSHA | 0 | 2 | * | (Samarthan) | `riksha-tacbots` |
| DAWON | 0 | 2 | * | (Samarthan) | `dawon-tacbots` |
| ARTALIS | 0 | 1 | — | (Samarthan) | `artalis-unit` |
| SHARVARA | 0 | 1 | — | (Samarthan, Yadu Troops) | `sharvara-houndbots` |
| KYRA SHARMA FTO | 0 | 1 | — | (Samarthan) | `kyra-sharma-the-iron-maiden-of-the-optimates` |
| SHAKTI | 0 | 1 | — | (Yadu Troops) | `yadu-officer-shakti` |
| CLAIRE LAZHARI | 0 | 1 | — | — | `dr-claire-lazhari-genephilosopher-and-optimate` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |
| SATRAH | 0 | 1 | — | — | `satrah-unit` |
| APSARA | 0 | 1 | — | — | `apsaras` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Asuras Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ASURA | 1 | 3 | — | — | `asuras` |
| YADU | 0 | 2 | — | (Asura) | `yadu` |
| SHAKTI | 0 | 1 | — | (Asura) | `yadu-officer-shakti` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |
| CLAIRE LAZHARI | 0 | 1 | — | FTO | `dr-claire-lazhari-genephilosopher-and-optimate` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### Bounty Hunters Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| BOUNTY HUNTER | 0 | 3 | * | — | `authorized-bounty-hunters` |
| MOTORIZED BOUNTY HUNTER | 0 | 2 | * | (Bounty Hunter) | `motorized-bounty-hunters` |
| MIRANDA ASHCROFT | 0 | 1 | — | (Bounty Hunter) | `miranda-ashcroft-authorized` |
| SFORZA | 0 | 1 | — | FTO (Bounty Hunter) | `father-lucien-sforza` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### MAX-OP Fireteam — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MARUT | 0 | 1 | * | — | `maruts` |
| MAXIMUS OPTIMATE | 0 | 1 | * | (Max-Op) | `maximus` |
| JOHNNY KAO | 0 | 1 | — | (Max-Op) | `johnny-kao-optimate-and-technomancer-master` |
| CLAIRE LAZHARI | 0 | 1 | — | FTO (Max-Op) | `dr-claire-lazhari-genephilosopher-and-optimate` |
| YADU | 0 | 1 | — | — | `yadu` |
| DEVA | 0 | 1 | — | — | `deva-functionaries` |
| ARTALIS | 0 | 1 | — | — | `artalis-unit` |
| SHARVARA | 0 | 1 | — | — | `sharvara-houndbots` |
| CHANDRA | 0 | 1 | — | Spec-Ops | `chandra-spec-ops` |

### OPTIMATES Fireteam — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| JOHNNY KAO | 0 | 1 | * | (Optimates) | `johnny-kao-optimate-and-technomancer-master` |
| CLAIRE LAZHARI | 0 | 1 | * | (Optimates) | `dr-claire-lazhari-genephilosopher-and-optimate` |
| KYRA SHARMA FTO | 0 | 1 | * | (Optimates) | `kyra-sharma-the-iron-maiden-of-the-optimates` |
| Pilot-X Team | 0 | 1 | — | (Optimates) | `pilot-x-team` |
| SHARVARA | 0 | 2 | — | — | `sharvara-houndbots` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| RUDRA FTO | 0 | 2 | — | — | `rudras-gunbots` |
| ARJUNA FTO | 0 | 2 | — | — | `arjuna-unit` |
| SAMEKH Rebot | 0 | 1 | — | FTO | `samekh-rebots` |
| MAXIMUS AGENT | 0 | 1 | — | FTO (Samarthan, Optimate) | `optimate-agent-maximus` |
| HAWKWOOD | 0 | 1 | — | (Bounty Hunter) | `john-hawkwood-mercenary-officer` |

## Derived exact-profile Fireteam compositions — N5.3

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

The [canonical six-family chart](#fireteams), exact chart FTO restrictions and Wildcard access above remain the **legality authority**. These are costed examples using the pinned N5.3 option IDs, not complete 300-point list exports. Totals are for **linked troopers only**, excluding optional separately purchased RacerBots (8/0 each), which are not automatically extra Fireteam members. Reports identify deployed structures, not necessarily the precise modern profile selection.

**Fireteam level is not team size.** It counts the largest set of members sharing a Unit identity or the exact matching chart-bracket identity: L1 = shared activation, L2 = BS Attack (+1SD), L3 = +3 Discover and +1 Dodge, L4 = +1 BS, L5 = Sixth Sense. Bonuses are cumulative. New Duos require **2**, Haris **3**, and Core **3–5** models. OSS permits **one Core and one Haris**, while Duo has the Army source's unlimited sentinel of 256. Sources: [Fireteam Bonuses](https://infinitythewiki.com/Fireteam_Bonuses), [creation rules](https://infinitythewiki.com/Fireteams:_Basic_Rules), and [chart interpretation](https://infinitythewiki.com/Fireteams_Chart).

| Recommendation / architecture | Legal family | Models | Exact profiles and individual points/SWC | **Total pts / SWC** | **FT level** | Evidence / caveat |
|---|---|---:|---|---:|---:|---|
| Tested Dikpala gun/network | OperationS Duo | 2 | Dikpala MULTI Sniper (opt 3) **19/1**; Dikpala SMG/Repeater (opt 5) **13/0** | **32 / 1** | **L2** | [#146](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L172) deployed matching structure; selected N5.3 options reconstructed |
| Close denial | OperationS Duo | 2 | Deva KHD BSG (opt 5) **20/0**; Sharvara Adhesive/Riotstopper (opt 3) **15/0** | **35 / 0** | **L2** | Deva and Sharvara both count as Dikpala here |
| **Budget Samarthan** | Samarthan Duo | 2 | Riksha FO (opt 4) **20/0**; Dawon Chain/Flammenspeer (opt 4) **19/0** | **39 / 0** | **L2** | Both count as Samarthan |
| **Tested Asura/Yadu gun team** | Asuras Duo | 2 | Asura HD+ MMR (opt 3) **63/0.5**; Yadu HMG/NCO (opt 8) **34/1.5** | **97 / 2** | **L2** | [#144](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L109) explicitly deployed Asura/Yadu Duo; loadouts reconstructed |
| Bounty scorer duo | Bounty Hunters Duo | 2 | Authorized BH SMG (opt 5) **12/0**; Miranda BSG (opt 2) **25/0** | **37 / 0** | **L2** | Miranda counts as Bounty Hunter |
| **Maximus repair duo** | MAX-OP Duo | 2 | Maximus TAG AP Thunderbolt (opt 2) **80/1**; Johnny Kao Engineer/Plasma (opt 1) **36/0** | **116 / 1** | **L2** | Maximus TAG excludes Agent Maximus |
| Marut repair duo | MAX-OP Duo | 2 | Marut MULTI HMG (opt 1) **86/1.5**; Johnny Kao Engineer/Plasma (opt 1) **36/0** | **122 / 1.5** | **L1** | L1 because Marut does not count as Max-Op; Johnny does |
| **Played Optimates mission duo** | Optimates Duo | 2 | Claire Lazhari Doctor (opt 1) **33/0**; Pilot-X Hacker (opt 2, no RacerBots) **23/0.5** | **56 / 0.5** | **L2** | [#146](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L172) deployed matching structure; selected N5.3 options reconstructed |
| **Played Dikpala/Danavas Haris** | OperationS Haris | 3 | Dikpala MULTI Sniper (opt 3) **19/1**; Dikpala SMG/Repeater (opt 5) **13/0**; Danavas HD+/Pitcher (opt 2) **22/0.5** | **54 / 1.5** | **L2** | [#146](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L172) deployed matching structure; selected N5.3 options reconstructed |
| Deva triple | OperationS Haris | 3 | Deva KHD BSG (opt 5) **20/0**; Deva FO (opt 8) **21/0**; Deva MSV2 Spitfire (opt 9) **29/1** | **70 / 1** | **L3** | All Deva count as Dikpala |
| **Yadu command assault** | Samarthan Haris | 3 | Yadu HMG/NCO (opt 8) **34/1.5**; Yadu FO (opt 7) **27/0**; Shakti KHD (opt 1) **35/0** | **96 / 1.5** | **L3** | Shakti counts as Yadu here |
| Samarthan repair | Samarthan Haris | 3 | Riksha FO (opt 4) **20/0**; Dawon Pulzar/Blitzen (opt 5) **18/0**; Artalis K1 Engineer (opt 2) **23/0** | **61 / 0** | **L3** | All three count as Samarthan |
| Premium Asura | Asuras Haris | 3 | Asura HD+ MMR (opt 3) **63/0.5**; Yadu HMG/NCO (opt 8) **34/1.5**; Shakti KHD (opt 1) **35/0** | **132 / 2** | **L3** | Very expensive; Yadu and Shakti count as Asura |
| Bounty specialist Haris | Bounty Hunters Haris | 3 | Authorized BH SMG (opt 5) **12/0**; Miranda BSG (opt 2) **25/0**; Sforza FTO Viral Rifle (opt 2) **23/0** | **60 / 0** | **L3** | Sforza FTO opt 2/3 and Miranda both count as Bounty Hunter |
| Optimates mission Haris | Optimates Haris | 3 | Johnny Kao Engineer/Plasma (opt 1) **36/0**; Claire Lazhari Doctor (opt 1) **33/0**; Pilot-X Hacker (opt 2, no RacerBots) **23/0.5** | **92 / 0.5** | **L3** | Three Optimates equivalents, no RacerBot |

### Hard legality and evidence notes

- **OperationS:** required source is Dikpala or Deva (Deva counts as Dikpala). Sharvara and Artalis also have Dikpala identity within this family; Danavas max 1. Rudra may only Wildcard using **FTO options 2 or 4**, not its solo option 3.
- **Samarthan:** requires Yadu, Riksha or Dawon. Riksha, Dawon and Artalis share the Samarthan bracket identity; Shakti counts as Yadu. Agent Maximus FTO is a context-limited Wildcard here or in Optimates only.
- **Asuras:** Duo or Haris only, with at least one Asura. Yadu and Shakti count as Asura in this family. Claire here is **FTO option 2**, not generic option 1.
- **Bounty Hunters:** Duo or Haris only, with at least one Authorized or Motorized Bounty Hunter. Miranda, Sforza FTO and Hawkwood count as Bounty Hunter; Sforza requires **FTO option 2/3**. Hawkwood is a Wildcard **only in Bounty Hunters**.
- **MAX-OP:** Duo only, with Marut or TAG Maximus. **Marut + Johnny remains L1** despite its two models; Maximus TAG + Johnny reaches L2 through matching Max-Op identity. Claire must be FTO option 2; Agent Maximus and TAG Maximus are mutually exclusive.
- **Optimates:** requires Johnny, Claire or Kyra FTO option 1. Agent Maximus FTO option 2/4 counts as Optimates but cannot coexist with TAG Maximus. Sharvara is not an Optimates-equivalent level contributor. Pilot-X may bring paid RacerBots but these do not silently expand the team or its level.
- **General N5.3 exclusions:** [chart rules](https://infinitythewiki.com/Fireteams_Chart) prohibit Peripherals/controllers, Marker-form models, Infiltration/Airborne Deployment skill troopers and other listed states from joining a Fireteam. Do not treat Deva's synchronized Devabot as an additional linked trooper. Main and Reinforcement memberships remain distinct.

**Report evidence:** [#144](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L109) explicitly declared Asura/Yadu Duo; [#146](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L172) explicitly declared Dikpala/Dikpala/Danavas Haris and Claire/Pilot-X Duo; [#145](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L141) is **only a probable reconstruction** for the four-person Artalis/Dikpala/Rudra/Danavas group. Other rows are chart-legal tactical proposals. Older Dakini Fireteams in archived reports are **not** valid modern OSS charts.


### Optional Core expansions — reference only

The following are preserved as costed legal or historical expanded examples, **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add any fourth/fifth troopers individually if justified. Expanded costs/levels below are not base costs. Actual report headcounts remain unchanged.

| Recommendation / architecture | Legal family | Models | Exact profiles and individual points/SWC | **Total pts / SWC** | **FT level** | Evidence / caveat |
|---|---|---:|---|---:|---:|---|
| Reconstructed REM+Rudra mix | OperationS Core | 4 | Artalis K1 Engineer (opt 2) **23/0**; Dikpala SMG/Repeater (opt 5) **13/0**; Rudra FTO K1 Marksman (opt 2) **35/0**; Danavas HD+/Pitcher (opt 2) **22/0.5** | **93 / 0.5** | **L2** | [#145](../../notes/battle-reports/141-150-n5-battle-report-tactical-analysis.md#L141) probable reconstructed four-model link, not confirmed export |
| Pure Dikpala ranged | OperationS Core | 4 | Dikpala HMG (opt 2) **21/1**; Dikpala MULTI Sniper (opt 3) **19/1**; Dikpala SMG/Repeater (opt 5) **13/0**; Dikpala Commlink Specialist (opt 4) **15/0** | **68 / 2** | **L4** | Four same-unit equivalents; costs 2 SWC |
| **Budget four-Samarthan** | Samarthan Core | 4 | Riksha FO (opt 4) **20/0**; Riksha BSG (opt 1) **18/0**; Dawon Pulzar/Blitzen (opt 5) **18/0**; Artalis K1 Engineer (opt 2) **23/0** | **79 / 0** | **L4** | Riksha max 2; Artalis max 1 |
| Optimate agent quartet | Optimates Core | 4 | Johnny Kao Engineer/Plasma (opt 1) **36/0**; Claire Lazhari Doctor (opt 1) **33/0**; Pilot-X Hacker (opt 2, no RacerBots) **23/0.5**; Agent Maximus FTO (opt 2) **45/1** | **137 / 1.5** | **L4** | FTO options only; Agent Maximus excludes Maximus TAG |
| **Best-value five Dikpala-equivalent** | OperationS Core | 5 | Dikpala HMG (opt 2) **21/1**; Dikpala SMG/Repeater (opt 5) **13/0**; Dikpala Commlink Specialist (opt 4) **15/0**; Deva KHD BSG (opt 5) **20/0**; Sharvara Adhesive/Riotstopper (opt 3) **15/0** | **84 / 1** | **L5** | Economical complete level-five shared chart identity |
| **Best-value five Samarthan-equivalent** | Samarthan Core | 5 | Riksha FO (opt 4) **20/0**; Riksha BSG (opt 1) **18/0**; Dawon Pulzar/Blitzen (opt 5) **18/0**; Dawon Chain/Flammenspeer (opt 4) **19/0**; Artalis K1 Engineer (opt 2) **23/0** | **98 / 0** | **L5** | Economical complete level-five shared chart identity |
| All-Yadu premium core | Samarthan Core | 5 | Yadu HMG/NCO (opt 8) **34/1.5**; Yadu FO (opt 7) **27/0**; Yadu Disco Baller (opt 5) **28/0**; Yadu HD BSG (opt 6) **27/0.5**; Yadu MULTI Rifle (opt 1) **28/0** | **144 / 2** | **L5** | All 5 native Yadu; expensive |
| Economical Optimates mixed five | Optimates Core | 5 | Johnny Kao Engineer/Plasma (opt 1) **36/0**; Claire Lazhari Doctor (opt 1) **33/0**; Pilot-X Hacker (opt 2, no RacerBots) **23/0.5**; Sharvara Adhesive/Riotstopper (opt 3) **15/0**; Sharvara Adhesive/Riotstopper (opt 3) **15/0** | **122 / 0.5** | **L3** | The non-equivalent Sharvaras do not raise level beyond L3 |
| Maximum-level Optimates five | Optimates Core | 5 | Johnny Kao Engineer/Plasma (opt 1) **36/0**; Claire Lazhari Doctor (opt 1) **33/0**; Kyra Sharma FTO (opt 1) **45/0**; Pilot-X Hacker (opt 2, no RacerBots) **23/0.5**; Agent Maximus FTO (opt 2) **45/1** | **182 / 1.5** | **L5** | Not a recommended default: over 60% of 300pt budget |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| APSARAS | 1174 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; APSARA |
| ARJUNA Unit | 1178 | Wildcards: 0–2; ARJUNA FTO |
| Artalis Unit | 1771 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–1; ARTALIS (Dikpala)<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; ARTALIS (Samarthan)<br>MAX-OP Fireteam (DUO): 0–1; ARTALIS |
| ASURAS | 584 | Asuras Fireteams (DUO/ HARIS): 1–3; ASURA |
| AUTHORIZED BOUNTY HUNTERS | 49 | Bounty Hunters Fireteams (DUO/ HARIS): 0–3 *; BOUNTY HUNTER |
| CHANDRA SPEC-OPS | 1922 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–1; CHANDRA Spec-Ops<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; CHANDRA Spec-Ops<br>Asuras Fireteams (DUO/ HARIS): 0–1; CHANDRA Spec-Ops<br>Bounty Hunters Fireteams (DUO/ HARIS): 0–1; CHANDRA Spec-Ops<br>MAX-OP Fireteam (DUO): 0–1; CHANDRA Spec-Ops |
| CSU, Corporate Security Unit | 122 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–2; CSU |
| DANAVAS Hackers | 950 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–1; DANAVAS |
| Dawon Tacbots | 1770 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–1; DAWON<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–2 *; DAWON (Samarthan) |
| DEVA Functionaries | 109 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–5 *; DEVA (Dikpala)<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; DEVA<br>Asuras Fireteams (DUO/ HARIS): 0–1; DEVA<br>Bounty Hunters Fireteams (DUO/ HARIS): 0–1; DEVA<br>MAX-OP Fireteam (DUO): 0–1; DEVA |
| Dikpala Tacbots | 1898 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–5 *; DIKPALA |
| Dr. Claire Lazhari, Genephilosopher and Optimate | 1894 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; CLAIRE LAZHARI<br>Asuras Fireteams (DUO/ HARIS): 0–1; CLAIRE LAZHARI FTO<br>MAX-OP Fireteam (DUO): 0–1; CLAIRE LAZHARI FTO (Max-Op)<br>OPTIMATES Fireteam (DUO/ HARIS/ CORE): 0–1 *; CLAIRE LAZHARI (Optimates) |
| FATHER LUCIEN SFORZA, Authorized Bounty Hunter | 198 | Bounty Hunters Fireteams (DUO/ HARIS): 0–1; SFORZA FTO (Bounty Hunter) |
| JOHN HAWKWOOD, Mercenary Officer | 1556 | Wildcards: 0–1; HAWKWOOD (Bounty Hunter) |
| Johnny Kao, Optimate and Technomancer Master | 1892 | MAX-OP Fireteam (DUO): 0–1; JOHNNY KAO (Max-Op)<br>OPTIMATES Fireteam (DUO/ HARIS/ CORE): 0–1 *; JOHNNY KAO (Optimates) |
| KYRA SHARMA, The  Iron Maiden of the Optimates | 1897 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; KYRA SHARMA FTO (Samarthan)<br>OPTIMATES Fireteam (DUO/ HARIS/ CORE): 0–1 *; KYRA SHARMA FTO (Optimates) |
| MARUTS | 585 | MAX-OP Fireteam (DUO): 0–1 *; MARUT |
| MAXIMUS, Optimate and HexaDome Legend | 1720 | MAX-OP Fireteam (DUO): 0–1 *; MAXIMUS OPTIMATE (Max-Op) |
| MIRANDA ASHCROFT, Authorized Bounty Hunter | 51 | Bounty Hunters Fireteams (DUO/ HARIS): 0–1; MIRANDA ASHCROFT (Bounty Hunter) |
| Motorized Bounty Hunters | 1565 | Bounty Hunters Fireteams (DUO/ HARIS): 0–2 *; MOTORIZED BOUNTY HUNTER (Bounty Hunter) |
| Optimate Agent Maximus | 1862 | Wildcards: 0–1; MAXIMUS AGENT FTO (Samarthan, Optimate) |
| Pilot-X Team | 1903 | OPTIMATES Fireteam (DUO/ HARIS/ CORE): 0–1; Pilot-X Team (Optimates) |
| Riksha Tacbots | 1769 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–1; RIKSHA<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–2 *; RIKSHA (Samarthan) |
| RUDRAS GunBots | 1197 | Wildcards: 0–2; RUDRA FTO |
| SAMEKH Rebots | 592 | Wildcards: 0–1; SAMEKH Rebot FTO |
| Satrah Unit | 1772 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; SATRAH |
| SHARVARA HoundBots | 1899 | OperationS Fireteams (DUO/ HARIS/ CORE): 0–2; SHARVARA (Dikpala)<br>Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; SHARVARA (Samarthan, Yadu Troops)<br>MAX-OP Fireteam (DUO): 0–1; SHARVARA<br>OPTIMATES Fireteam (DUO/ HARIS/ CORE): 0–2; SHARVARA |
| YADU Troopers, Tactical Assault Teams | 1129 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–5 *; YADU<br>Asuras Fireteams (DUO/ HARIS): 0–2; YADU (Asura)<br>MAX-OP Fireteam (DUO): 0–1; YADU |
| SHAKTI, Yadu Officer | 1191 | Samarthan Fireteams (DUO/ HARIS/ CORE): 0–1; SHAKTI (Yadu Troops)<br>Asuras Fireteams (DUO/ HARIS): 0–1; SHAKTI (Asura) |

## Dependencies, exclusivity, and composite-profile notes

### Posthumans

- Select 2–3 Proxy models from the Posthuman record.
- Only one Proxy per model.
- All selected Proxies are in the same Combat Group.
- Together they count as one G:Jumper trooper for the Army relation.

### Pilot-X Team

- Requires exactly one Pilot-X when RacerBot Mk-III models are selected.
- Allows 0–2 RacerBot Mk-III.
- RacerBot Mk-III cannot be selected independently of Pilot-X.
- All members of the Pilot-X Team must be in the same Combat Group.

### Maximus exclusivity

- `Maximus, Optimate and HexaDome Legend` (`1720`) and `Optimate Agent Maximus` (`1862`) are source-linked as mutually exclusive normal-roster versions.
- The Maximus TAG is also source-linked to a separate Reinforcement counterpart; Reinforcement data is not merged into this main roster.

### Parent/peripheral and alternate-state handling

- Marut includes **Karkata**.
- Arjuna profiles may include **KiranBot 1/2**.
- Dart option 4 includes **Sharvara_K-9**.
- Deva profiles may include **Devabot**.
- Optimate Agent Maximus non-FTO profiles may include **Minimus**.
- Maximus TAG has an **Operator Maximus** alternate state.
- Tarkshya has an **Interception Wing** primary state and **Tarkshya Operator** alternate state.
- Pilot-X Team contains its dependent RacerBot Mk-III models inside the same logical team record.
- These subordinate/alternate profiles are not extra independent roster entries unless their parent relation expressly permits selection.

## Reinforcements boundary

The Army source links OSS to Reinforcement army **799**. Reinforcement units, profiles, and any Reinforcement Fireteam chart are a separate force context and are not mixed into the canonical main OSS Fireteam definitions above.

## Validation notes

- Source snapshot: `n5/operations/7.26246.159.json` at `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`, blob `a37001ab696082155005eea050bbf013c702a7ac`.
- Army version: `7.26246.159`.
- Army ID: `703`; parent ALEPH ID: `701`; Reinforcement army ID: `799`.
- Fireteam chart limits verified as Core `1`, Haris `1`, Duo `256`.
- Six named/direct Fireteam families plus a Wildcard table are represented.
- Required-choice semantics are preserved rather than interpreting every `required: true` row as simultaneously mandatory.
- Exact chart-level FTO restrictions are preserved for Kyra, Claire, Sforza, Rudra, Arjuna, Samekh, and Optimate Agent Maximus.
- Context-limited Wildcards are preserved for Optimate Agent Maximus and Hawkwood.
- The standard roster count excludes Chandra Spec-Ops, ALEPH Team-Ops, and generic `factions: []` Soldier-of-Fortune catalog records.
- Faction-listed mercenary-origin records are retained when the OSS source explicitly assigns faction `703`.

**Tactical and purchasing analysis:** [Operations Subsection faction guide](../../notes/factions/operations-subsection.md#n53-tactical-cross-references-battle-reports-and-collection-audit). This file remains authoritative for roster, profiles, Fireteams, and validation.
