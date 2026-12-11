---
schema_version: 1
reference_type: sectorial
status: current
sectorial_id: 107
sectorial_slug: kestrel-colonial-force
sectorial_name: Kestrel Colonial Force
parent_faction: PanOceania
rules_baseline: N5.3
army_source_version: "7.26329.478"
army_data_changed_on: 2026-11-25
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-12-10
coverage: "Standard Kestrel roster, standard loadouts, canonical Fireteam chart, and reverse Fireteam index. Spec-Ops and Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Kestrel Colonial Force

## November 2026 Army profile update

**Precedence:** The November 25 Army export is the primary pin. September and November Fireteam chart payloads are identical. The December 10 user-provided Army screenshots confirm Squalos, Dart/Sharvara, Agent Maximus/Minimus, Hetkari and Crux; all 40 standard units' selectable option IDs, costs and numeric base statlines were compared with the November pin.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25, 2026; Army backup `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.478`.

- Redeye: loses Super-Jump (7.5); Spitfire/GL 42 pts without Chain Rifle; Blitzen option 41 pts with Chain-colt.

- Ruby Monday: classification Character, not Mercenary; profile and cost unchanged.


## Overview and provenance

Repository-native reference for **Kestrel Colonial Force** roster, profiles, points/SWC, AVA, and Fireteam access.

Sources used:

- Army-derived Kestrel source revision `7.26329.478` from `massayoshi/infinity-army-backup` commit `e2a8532270a039796db45bd07b1d111dc7bc8311`. September revision `7.26246.158` is historical comparison only.
- User-provided Army profile screenshots, 2026-12-10: Squalos Mk-II; Dart and Sharvara K-9; Agent Maximus and Minimus; Hetkari Shooters; Team Crux Father-Knights.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.
- **Verified profile correction (20 Nov 2026):** Squalos Mk-II's imported BS Attack (+1SD) skill was replaced with current **BS Attack (SR-1)**; this explicit override is documented at its profile, while the remainder of the pinned source provenance is retained.
- **Dart profile correction (21 Nov 2026):** User-provided current Army screenshot verifies distinct E/M Grenades versus Shock Mine variants, Viral Tactical Bow (+1SD), the 42pt Minelayer + Sharvara K-9 option, and Sharvara's standalone equipment/stat line.
- **Agent Maximus correction (21 Nov 2026):** Albedo is **(-3)**, not the previously recorded **(-6)**. Explicit current-profile correction; the remaining pinned Army provenance is retained.
- **Hetkari profile correction (21 Nov 2026):** Added the omitted **BS Attack (-3)** to the shared Hetkari skills, as listed on the [current N5 profile](https://human-sphere.com/Hetkari_Shooters). Applies to all four options; other pinned profile data retained.
- **Crux Knight profile correction (21 Nov 2026):** Current [N5 profile](https://human-sphere.com/Father_Knight) supplies Albedo (-6), Natural Born Warrior (no separate Courage), MULTI Marksman Rifle (PS=5), Surprise Attack (-3) on both Hidden Deployment options, and the Armed Turret replacing CrazyKoala on option 2. Source-specific override; remaining pinned Army provenance retained.

Coverage notes:

- Covers the **40-unit standard Kestrel roster** and the complete Kestrel `fireteamChart` in the pinned Army source.
- Soldier of Fortune entries with empty faction lists are excluded from the base roster.
- `Indigo Spec-Ops` and `Indigo Team-Ops` are optional game-mode content and are listed separately.
- Fireteam legality comes from the canonical chart in this file, not from an `FTO` loadout name by itself.
- Parenthetical Army-chart comments such as `(Fennec)`, `(Kestrel)`, and `(ColCorp)` are normalized by InfinityDB as **Counts-as / equivalence labels**, not as restrictions on which Fireteam a Wildcard may join.
- Linked Reinforcement section: **Code: Capital** (`army_id: 199`). Its pinned Army document has no `fireteamChart`, so no Reinforcement Fireteam rows are merged here.

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Sierra Dronbot | 17 | 2 | REM | Regular | — |
| Clipper Dronbot | 18 | 1 | REM | Regular | — |
| Fugazi Dronbot | 19 | 1 | REM | Regular | — |
| Scarecrows Active Recon Group | 1812 | 3 | SK | Regular | — |
| Fennec Fusiliers | 1803 | 5 | LI | Regular | FENNECS native |
| Fireflies Clandestine Demo Squad | 1809 | 5 | MI | Regular | KESTREL native; ARMORED optional |
| Peacemaker Armbots | 36 | 2 | REM | Regular | — |
| Tech-Bees | 935 | 1 | LI | Regular | — |
| Redeye Close Air Support Squad | 1816 | 2 | VH | Regular | — |
| Pathfinder Dronbot | 16 | 2 | REM | Regular | Wildcard max 1 |
| Palbots | 37 | 2 | REM | Peripheral | — |
| Blink Team | 1805 | 2 | LI | Regular | — |
| BCA Magistrates | 1804 | 2 | LI | Regular | FENNECS; COLCORP |
| Beasthunters Free Guild | 1570 | 1 | SK | Irregular | COLCORP, FTO profile only |
| Black A.I.R. | 1808 | 3 | MI | Regular | FENNECS, FTO profiles only |
| Father Lucien Sforza | 198 | 1 | MI | Regular | Wildcard, FTO profiles only |
| Trauma-Docs | 14 | 1 | LI | Regular | — |
| Mulebots | 38 | 2 | REM | Regular | — |
| Minescorp Jackals | 1813 | 4 | LI | Irregular | COLCORP, FTO profiles only |
| Yamabushi | 1824 | 2 | WB | Regular | —; FTO-labelled options have no Kestrel chart row |
| Richard Quinn | 1490 | 1 | LI | Regular | Wildcard max 1; counts as Fennec/Kestrel |
| Tikbalangs | 33 | 2 | TAG | Regular | ARMORED native |
| Machinists | 15 | 1 | LI | Regular | — |
| Emily Handelman | 1072 | 1 | LI | Regular | Wildcard max 1; counts as Fennec/ColCorp |
| Optimate Agent Maximus | 1862 | 1 | MI | Regular | FENNECS max 1; no chart-level FTO restriction |
| Bulleteer Armbots | 35 | 2 | REM | Regular | ARMORED optional |
| Drummers Mobile Support Section | 1806 | 4 | LI | Regular | — |
| Team Crux Father-Knights | 1815 | 1 | HI | Regular | Wildcard, FTO profiles only |
| Hetkari Shooters | 1811 | 2 | HI | Regular | KESTREL native |
| Griffin Troops | 1810 | 3 | HI | Regular | FENNECS/Kestrel; counts as Fennec/Kestrel by row |
| Bipandra | 46 | 1 | LI | Regular | Wildcard max 1; counts as Fennec/Kestrel |
| Squalos Mk-II | 1651 | 2 | TAG | Regular | ARMORED native |
| Banshees Airborne Assault Unit | 1807 | 3 | MI | Regular | — |
| Dr. Priya Harper | 1814 | 1 | LI | Regular | Wildcard, FTO profile only |
| Knauf | 939 | 1 | LI | Regular | — |
| Warcors | 50 | 1 | LI | Irregular | — |
| Maximus, Optimate and HexaDome Legend | 1720 | 1 | TAG | Regular | ARMORED optional |
| Dart, Optimate Huntress | 1130 | 1 | SK | Regular | — |
| Sāchā Xenotech Hunters | 1874 | 1 | LI | Irregular | — |
| Kazurabā Ruby Monday | 1890 | 1 | HI | Irregular | — |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Indigo Spec-Ops | 1912 | Spec-Ops | `INDIGO (Spec-Ops)` row in FENNECS, max 1 |
| Indigo Team-Ops | 1926 | Team-Ops | No ordinary Kestrel Fireteam row |

## Unit details

### Sierra Dronbot

**ID 17 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage, Total Reaction, 360º Visor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 1 | HMG; PARA CCW (-3) | — |
| 2 | 18 | 0 | Thunderbolt (+1B); PARA CCW (-3) | — |

### Clipper Dronbot

**ID 18 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, Guided; PARA CCW (-3) | — |
| 5 | 19 | 1.5 | **CLIPPER DRONBOT FTO**; Missile Launcher (+1B); PARA CCW (-3) | —; no Kestrel chart row |

### Fugazi Dronbot

**ID 19 · AVA 1 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse; PARA CCW (-3) | — |

### Scarecrows Active Recon Group

**ID 1812 · AVA 3 · SK** — `MOV 10-10 | CC 15 | BS 13 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Surprise Attack (-3), Camouflage, Hidden Deployment, Infiltration, Mimetism (-6), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Boarding Shotgun, Nanopulser, D-Charges, Silenced Pistol, CCW; Deployable Repeater | — |
| 2 | 29 | 0.5 | SMG, Nanopulser, D-Charges, Silenced Pistol, CCW; Hacking Device | — |
| 3 | 27 | 0 | SMG, Nanopulser, D-Charges, Silenced Pistol, CCW; Killer Hacking Device | — |
| 4 | 27 | 0.5 | Boarding Shotgun, Nanopulser, D-Charges, AP Mine, Silenced Pistol, CCW; Minelayer | — |
| 5 | 25 | 0 | SMG, Nanopulser, D-Charges, Flash Pulse, Silenced Pistol, CCW; Forward Observer | — |

### Fennec Fusiliers

**ID 1803 · AVA 5 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Terrain (Desert).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CCW | FENNECS |
| 2 | 18 | 1 | HMG, Pistol, CCW | FENNECS |
| 3 | 15 | 1.5 | Missile Launcher, Pistol, CCW | FENNECS |
| 4 | 12 | 0 | SMG, Light Rocket Launcher, Pistol, CCW | FENNECS |
| 5 | 14 | 0 | Thunderbolt (+1B), Shock Mine, Pistol, CCW; Triangulated Fire, Minelayer | FENNECS |
| 6 | 12 | 0 | Combi Rifle, Pistol, CCW; Commlink (+1), Specialist Operative | FENNECS |
| 7 | 16 | 0.5 | SMG, E/Mitter, Pistol, CCW; Hacking Device, FastPanda | FENNECS |
| 9 | 13 | 0 | Combi Rifle, Flash Pulse, Disco Baller, Pistol, CCW; Forward Observer, Sensor | FENNECS |
| 10 | 12 | 0 | Combi Rifle, Pistol, CCW; MediKit, Paramedic | FENNECS |
| 11 | 10 | 0 | Combi Rifle, Pistol, CCW; Lieutenant | FENNECS |

**Source note:** revision `7.26329.478` does **not** list Decoy on the Fennec Lieutenant.

### Fireflies Clandestine Demo Squad

**ID 1809 · AVA 5 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. Albedo, BS Attack (SR-1), Immunity (Shock), Stealth, NCO, Terrain (Total).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 1.5 | Heavy Rocket Launcher, D-Charges, AP Mine, Assault Pistol, CCW | KESTREL; ARMORED optional |
| 2 | 19 | 0 | SMG, Panzerfaust, D-Charges, Pistol, CCW; Deployable Repeater | KESTREL; ARMORED optional |
| 3 | 23 | 0 | SMG, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; Chain of Command | KESTREL; ARMORED optional |
| 4 | 23 | 0 | SMG, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; Deactivator, GizmoKit, Engineer | KESTREL; ARMORED optional |
| 5 | 24 | 0 | SMG, Panzerfaust, D-Charges, AP Mine, Armed Turret (Marksman Rifle), Pistol, CCW; Minelayer | KESTREL; ARMORED optional |
| 6 | 25 | 0 | Combi Rifle, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; MediKit, Paramedic | KESTREL; ARMORED optional |
| 7 | 24 | 0.5 | SMG, Panzerfaust, D-Charges, AP Mine, Pistol, CCW; Hacking Device | KESTREL; ARMORED optional |

In the KESTREL row Fireflies carry the equivalence label **Counts as: Kestrel**.

### Peacemaker Armbots

**ID 36 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | STR 1 | S 4`. Repeater, Remote Presence, Courage, Forward Deployment (+20), Mimetism (-3); Auxbot Peripheral.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Heavy Shotgun, Pulzar, PARA CCW (-3); Auxbot-3 | — |
| 3 | 24 | 0.5 | Heavy Shotgun, Pulzar, PARA CCW (-3); Auxbot-3B | — |
| 4 | 23 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B) | — |
| 5 | 27 | 0 | Boarding Shotgun, Pulzar, PARA CCW (-3); BS Attack (+1B); Auxbot-3 | — |

### Tech-Bees

**ID 935 · AVA 1 · LI** — `MOV 10-10 | CC 12 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Deactivator, GizmoKit, Specialist Operative, TAGCom [Dodge (PH+3), GizmoKit (PH+1)].

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 2 | 9 | 0 | Deployable Repeater; Adhesive Launcher Rifle, Flash Pulse, Pistol, PARA CCW (-3) | — |

### Redeye Close Air Support Squad

**ID 1816 · AVA 2 · VH** — `MOV 20-5 | CC — | BS 14 | PH 13 | WIP 13 | ARM 6 | BTS 6 | STR 2 | S 7`. Aerial, Courage, Dodge (-3), GizmoKit (PH=14), Mimetism (-6), Remote Presence, Super-Jump (Jet Propulsion), Terrain (Total), No Cover, Tech-recovery, Sensor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 41 | 1.5 | Spitfire, Chain-colt, Blitzen | — |
| 2 | 42 | 1.5 | Spitfire, Grenade Launcher (Continuous Damage) | — |

### Pathfinder Dronbot

**ID 16 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Deactivator, Repeater, Remote Presence, Courage, Triangulated Fire, Forward Observer, Sensor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | Wildcard max 1 |
| 2 | 17 | 0 | Same; Tactical Awareness | Wildcard max 1 |

### Palbots

**ID 37 · AVA 2 · REM Peripheral** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3); no independent Order | — |

### Blink Team

**ID 1805 · AVA 2 · LI** — `MOV 10-10 | CC 15 | BS 13 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Surprise Attack (-3), Camouflage, Hidden Deployment, Mimetism (-6), Stealth.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | Shock Marksman Rifle, Shock Mine, Assault Pistol, CCW | — |
| 2 | 32 | 1.5 | MULTI Sniper Rifle, Assault Pistol, CCW | — |
| 3 | 28 | 1.5 | Heavy Rocket Launcher, WildParrot, Assault Pistol, CCW; X Visor | — |

### BCA Magistrates

**ID 1804 · AVA 2 · LI** — `MOV 10-10 | CC 15 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Biometric Visor, Counterintelligence, FT Master (Jackals), Immunity (Shock), Specialist Operative.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 17 | 0 | Combi Rifle, Nanopulser, Heavy Pistol, Stun Pistol (+1B), CCW | FENNECS max 1; COLCORP 1-2 |
| 2 | 21 | 0 | MULTI Marksman Rifle, Nanopulser, Heavy Pistol, Stun Pistol (+1B), CCW | FENNECS max 1; COLCORP 1-2 |
| 3 | 21 | 0 | Option 1; Chain of Command | FENNECS max 1; COLCORP 1-2 |
| 4 | 25 | 0 | Option 2; Chain of Command | FENNECS max 1; COLCORP 1-2 |
| 5 | 19 | 0 | Option 1; Lieutenant, Strategos L1 | FENNECS max 1; COLCORP 1-2 |
| 6 | 23 | 0 | Option 2; Lieutenant, Strategos L1 | FENNECS max 1; COLCORP 1-2 |

In the COLCORP row Magistrates carry **Counts as: ColCorp**.

### Beasthunters Free Guild

**ID 1570 · AVA 1 · SK · Irregular** — `MOV 10-10 | CC 21 | BS 11 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. Mimetism (-3), Stealth, Super-Jump, Terrain (Total), Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 9 | 0 | **BEASTHUNTER FTO**; Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW | COLCORP max 1 |
| 2 | 15 | 0 | Heavy Flamethrower, Tactical Bow, AP Mine, Pistol, DA CCW; Surprise Attack (-3), Camouflage, Forward Deployment (+20) | — |
| 3 | 15 | 0 | Heavy Flamethrower, Panzerfaust, AP Mine, Pistol, DA CCW; Surprise Attack (-3), Camouflage, Forward Deployment (+20) | — |
| 4 | 17 | 0 | Heavy Flamethrower (+1B), Panzerfaust, AP Mine, Pistol, DA CCW; Surprise Attack (-3), Camouflage, Forward Deployment (+20) | — |

### Black A.I.R.

**ID 1808 · AVA 3 · MI** — `MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV2, Mimetism (-3), Combat Instinct, Number 2, Terrain (Total).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0.5 | **BLACK A.I.R. FTO**; SMG, Nanopulser, D-Charges, Pistol, CCW; Hacking Device | FENNECS max 2 |
| 2 | 29 | 0.5 | **FTO**; K1 Marksman Rifle, Nanopulser, Flash Pulse, Pistol, CCW; Forward Observer | FENNECS max 2 |
| 3 | 33 | 1.5 | **FTO**; MULTI Sniper Rifle, Nanopulser, Pistol, CCW; Neurocinetics | FENNECS max 2 |
| 4 | 31 | 0 | SMG, Flash Pulse (+1B), D-Charges, Pistol, CCW; Killer Hacking Device; Parachutist (Deployment Zone) | — |

### Father Lucien Sforza

**ID 198 · AVA 1 · MI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. X Visor, BS Attack (+1SD), Immunity (ARM), Combat Instinct, Stealth, NCO, Dogged, Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | Viral Rifle, Adhesive Launcher Rifle, Nanopulser, Heavy Pistol, PARA CCW; Holoprojector, Surprise Attack (-3), Forward Deployment (+10) | — |
| 2 | 23 | 0 | **SFORZA FTO**; Viral Rifle, Adhesive Launcher Rifle, Nanopulser, Heavy Pistol, PARA CCW | Wildcard max 1 |
| 3 | 26 | 0 | **SFORZA FTO**; same; Albedo | Wildcard max 1 |

### Trauma-Docs

**ID 14 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. MediKit, Doctor.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CCW | — |

### Mulebots

**ID 38 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | STR 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Deactivator, Repeater; PARA CCW (-3) | — |
| 2 | 14 | 0.5 | EVO Hacking Device; PARA CCW (-3) | — |
| 3 | 17 | 0 | Repeater, Combi Rifle, PARA CCW (-3); Total Reaction | — |

### Minescorp Jackals

**ID 1813 · AVA 4 · LI · Irregular** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 6 | 0 | **JACKAL FTO**; SMG, Panzerfaust, Boarding Pistol, CCW; Booty | COLCORP max 2; Counts as ColCorp |
| 2 | 6 | 0 | **JACKAL FTO**; Light Rocket Launcher, Boarding Pistol, CCW; Booty | COLCORP max 2; Counts as ColCorp |
| 3 | 10 | 0 | Boarding Shotgun, E/M Carbine, Shock Mine, Boarding Pistol, CCW; Infiltration | — |
| 4 | 10 | 0 | Combi Rifle, Blitzen, Boarding Pistol, CCW; Infiltration | — |
| 5 | 11 | 0.5 | Boarding Shotgun, E/M Grenade Launcher, Shock Mine, Boarding Pistol, CCW; Infiltration, Minelayer | — |

### Yamabushi

**ID 1824 · AVA 2 · WB · Regular** — `MOV 15-5 | CC 23 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L3, Forward Deployment (+10), Dodge (+5), Frenzy, Mimetism (-3), Stealth, Dogged, Religious Troop, CC Attack (Shock).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | **YAMABUSHI FTO**; Chain Rifle, Panzerfaust, Heavy Pistol, DA CCW | —; no chart row |
| 2 | 16 | 0 | **YAMABUSHI FTO**; Chain Rifle, Tactical Bow, Heavy Pistol, DA CCW; MediKit, Paramedic | —; no chart row |
| 3 | 16 | 0 | Chain Rifle, Panzerfaust, Heavy Pistol, DA CCW; Camouflage (1 Use) | — |
| 4 | 16 | 0 | Chain Rifle, Tactical Bow, Shock Mine, Heavy Pistol, DA CCW; Camouflage (1 Use) | — |
| 5 | 17 | 0 | Chain Rifle, Tactical Bow (+1B), Panzerfaust, Heavy Pistol, DA CCW; Camouflage (1 Use) | — |

### Richard Quinn

**ID 1490 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 13 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Warhorse, Immunity (ARM).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 26 | 0 | MULTI Marksman Rifle, Flash Pulse, D-Charges, Boarding Pistol (+1B), CCW; Forward Observer | Wildcard max 1; Counts as Fennec, Kestrel |
| 3 | 26 | 0 | MULTI Rifle, Flash Pulse, D-Charges, Disco Baller, Boarding Pistol (+1B), CCW; Forward Observer | Wildcard max 1; Counts as Fennec, Kestrel |

### Tikbalangs

**ID 33 · AVA 2 · TAG** — `MOV 15-10 | CC 17 | BS 15 | PH 15 | WIP 13 | ARM 6 | BTS 6 | STR 3 | S 6`. ECM: Guided (-6), Remote Presence, BS Attack (SR-1), Courage, GizmoKit (PH=13), Mimetism (-3), Tactical Awareness, Terrain (Total), Climbing Plus, Dodge (PH=11).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 69 | 1.5 | HMG, Heavy Flamethrower, Shock Mine, AP CCW; Crabbot | ARMORED required-choice, max 2 |
| 4 | 73 | 1.5 | Same; Lieutenant (+1 Order); Crabbot | ARMORED required-choice, max 2 |

### Machinists

**ID 15 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 12 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Deactivator, GizmoKit, Engineer.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Combi Rifle, D-Charges, Pistol, CCW | — |
| 8 | 16 | 0 | Same; Deployable Cover | — |
| 9 | 18 | 0 | Same; Armed Turret (Combi Rifle) | — |

### Emily Handelman

**ID 1072 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 13 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. X Visor, Courage, Mimetism (-3), Number 2, Forward Observer, Dogged.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 22 | 0 | Breaker Combi Rifle, Nanopulser, Flash Pulse, Assault Pistol, CCW | Wildcard max 1; Counts as Fennec, ColCorp |
| 3 | 24 | 0 | Combi Rifle, Grenade Launcher, E/M Grenade Launcher, Nanopulser, Flash Pulse (+1B), Assault Pistol, CCW | Wildcard max 1; Counts as Fennec, ColCorp |

### Optimate Agent Maximus

**ID 1862 · AVA 1 · MI** — `MOV 15-5 | CC 22 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Albedo (-3), CC Attack (-6), Courage, Dodge (+2.5), Natural Born Warrior, Immunity (ARM), Number 2, Specialist Operative, Tactical Awareness, NWI, Cube 2.0.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 48 | 1 | MAXIMUS AGENT; AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CC Weapon (PS=6); Minimus Peripheral | FENNECS max 1; chart has no FTO marker |
| 2 | 45 | 1 | **MAXIMUS AGENT FTO**; same core weapons; TinBot (Repeater), no Minimus | FENNECS max 1 |
| 3 | 48 | +1 | MAXIMUS AGENT; option 1 + Lieutenant; Minimus Peripheral | FENNECS max 1; chart has no FTO marker |
| 4 | 45 | +1 | **MAXIMUS AGENT FTO**; option 2 + Lieutenant; no Minimus | FENNECS max 1 |

**Fireteam source note:** the FENNECS chart member is named `MAXIMUS AGENT` with no `FTO` marker/comment. InfinityDB therefore does not project a chart-level loadout restriction for this row; preserve the *raw source* distinction. **Separate N5.3 rule-level exclusion:** the 48-point (and 48-point LT) Agent profiles include **Minimus, a Peripheral (Synchronized)** ([profile](https://human-sphere.com/Maximus)). [Fireteam Basic Rules](https://infinitythewiki.com/Fireteams:_Basic_Rules) and [Peripheral restrictions](https://infinitythewiki.com/Peripheral) prohibit Peripherals **and their Controllers** from joining Fireteams. Therefore the **45-point Agent FTO without Minimus** (or its FTO Lieutenant variant) is the operationally eligible FENNECS link option, irrespective of the permissive-looking chart row. This does **not** alter the underlying chart data.

**Selection constraint:** the Army source states: `There can only be one Maximus in each Army List.`

**Minimus MateBot** (included with options 1 and 3): `MOV 15-10 | CC 21 | BS 9 | PH 11 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 1`. Repeater; CC Attack (-6), Courage, Dodge (+3), Dodge (+2"), Mimetism (-3), Peripheral (Synchronized). Flash Pulse, E/Marat, DA CC Weapon (PS=7), PARA CC Weapon. The displayed 6-point cost is included in the controller's package; no independent Order or slot. Confirmed by the 2026-12-10 screenshot and November export.

### Bulleteer Armbots

**ID 35 · AVA 2 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | STR 1 | S 4`. Repeater, Remote Presence, Courage, Mimetism (-6).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Heavy Shotgun (+1B), PARA CCW (-3) | ARMORED optional max 1 |
| 2 | 22 | 1 | Spitfire, PARA CCW (-3) | ARMORED optional max 1 |

### Drummers Mobile Support Section

**ID 1806 · AVA 4 · LI** — `MOV 10-10 | CC 14 | BS 13 | PH 10 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. 360º Visor. Each option includes its listed Drumbot Peripheral package.

| Opt | Pts | SWC | Controller / Peripheral package | FT |
|---:|---:|---:|---|---|
| 1 | 40 | 1 | Marksman Rifle, Pistol, CCW + Drumbot-1 (MULTI HMG) | — |
| 2 | 42 | 1.5 | Marksman Rifle, Pistol, CCW + Drumbot-2 (HRMC) | — |
| 3 | 40 | 1 | Marksman Rifle, Pistol, CCW + Drumbot-3 (Feuerbach, Neurocinetics) | — |
| 4 | 42 | 1 | Marksman Rifle, Pistol, CCW; Forward Deployment (+10) + Drumbot-4 (Mk12, Heavy Rocket Launcher) | — |
| 5 | 21 | 0 | Marksman Rifle, Flash Pulse, Pistol, CCW; Forward Observer + Drumbot-5 | — |
| 6 | 28 | 1.5 | MULTI Sniper Rifle, Flash Pulse, Pistol, CCW; BS Attack (-3), Forward Observer + Drumbot-5 | — |
| 7 | 47 | 1 | Marksman Rifle, Flash Pulse, Pistol, CCW; Forward Observer + Drumbot-1 + Drumbot-5 | — |
| 8 | 47 | 1 | Marksman Rifle, Flash Pulse, Pistol, CCW; Forward Observer + Drumbot-3 + Drumbot-5 | — |

Drumbots are REM Peripherals with 360º Visor, Mimetism (-3), Courage and Peripheral (Synchronized); use the pinned source for exact disabled Peripheral sub-option payloads if a rules interaction depends on them.

### Team Crux Father-Knights

**ID 1815 · AVA 1 · HI** — `MOV 15-5 | CC 22 | BS 14 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 2`. Albedo (-6), Martial Arts L2, BS Attack (+1SD), Berserk, Natural Born Warrior, Specialist Operative, Stealth, Religious Troop.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 47 | 0 | AP SMG, Flash Pulse, D-Charges, CrazyKoala, Pistol, DA CCW (PS=5); Surprise Attack (-3), FD (+20), Hidden Deployment | — |
| 2 | 48 | 0.5 | AP SMG, Flash Pulse, D-Charges, Armed Turret (Combi Rifle), Pistol, DA CCW (PS=5); Surprise Attack (-3), Hidden Deployment, FD (+20) | — |
| 3 | 54 | 0 | MULTI Marksman Rifle (PS=5), D-Charges, CrazyKoala, MULTI Pistol, DA CCW (PS=5); FD (+20) | — |
| 4 | 46 | 0 | **CRUX KNIGHT FTO**; MULTI Marksman Rifle (PS=5), Drop Bears, D-Charges, MULTI Pistol, DA CCW (PS=5) | Wildcard max 1 |
| 5 | 49 | 1.5 | **FTO**; Spitfire, Drop Bears, D-Charges, MULTI Pistol, DA CCW (PS=5) | Wildcard max 1 |
| 6 | 50 | 0 | **FTO**; MULTI Marksman Rifle (PS=5), Drop Bears, D-Charges, MULTI Pistol, DA CCW (PS=5); Strategic Deployment | Wildcard max 1 |

**Current-profile corrections (21 Nov 2026; confirmed by 10 Dec 2026 Army screenshot):** Albedo is **(-6)**; Natural Born Warrior is shared, and Courage is not separately listed. Both Hidden Deployment options have Surprise Attack (-3); the 48-point Armed Turret option replaces rather than adds to the CrazyKoala. All MULTI Marksman Rifle options and the DA CC Weapon have **PS=5**, rather than their generic chart values of PS7 and PS8 respectively ([current N5 unit profile](https://www.human-sphere.com/Father_Knight); [N5.3 PS modifier rule](https://infinitythewiki.com/Rolls)).

### Hetkari Shooters

**ID 1811 · AVA 2 · HI** — `MOV 15-5 | CC 17 | BS 14 | PH 14 | WIP 12 | ARM 5 | BTS 6 | W 2 | S 2`. BS Attack (-3), Marksmanship, Combat Instinct. All four options and the shared BS Attack modifier verified by the 2026-12-10 Army screenshot.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 47 | 1.5 | Missile Launcher, Breaker Pistol, AP SMG, CC Weapon (PS=6) | KESTREL required-choice max 1 |
| 2 | 48 | 1.5 | MULTI Red Fury, Breaker Pistol, CC Weapon (PS=6), E/Marat | KESTREL required-choice max 1 |
| 3 | 47 | 1.5 | Option 1; Lieutenant | KESTREL required-choice max 1 |
| 4 | 48 | 1.5 | Option 2; Lieutenant | KESTREL required-choice max 1 |

### Griffin Troops

**ID 1810 · AVA 3 · HI** — `MOV 15-5 | CC 16 | BS 14 | PH 12 | WIP 12 | ARM 4 | BTS 6 | W 2 | S 2`. MSV1, Courage, Terrain (Desert), Jump.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 0 | MULTI Rifle, Pulzar, Pistol, CCW | FENNECS max 1; KESTREL required-choice max 3 |
| 2 | 37 | 1.5 | HMG, Pulzar, Pistol, CCW | same |
| 3 | 38 | 1.5 | Feuerbach, Pulzar, Pistol, CCW | same |
| 4 | 37 | 1 | HMG, Pulzar, Pistol, CCW; Lieutenant | same |

Equivalence labels: **Counts as Fennec** in the FENNECS row; **Counts as Kestrel** in the KESTREL row.

### Bipandra

**ID 46 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Dodge (+1"), Immunity (Shock), Doctor (ReRoll -3), MediKit (+1B).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Combi Rifle, Nanopulser (+1B), Pistol, CCW | Wildcard max 1; Counts as Fennec, Kestrel |
| 2 | 25 | 0 | Combi Rifle, Nanopulser, Pistol, CCW; Tactical Awareness | Wildcard max 1; Counts as Fennec, Kestrel |

### Squalos Mk-II

**ID 1651 · AVA 2 · TAG** — `MOV 15-10 | CC 18 | BS 15 | PH 15 | WIP 13 | ARM 6 | BTS 6 | STR 3 | S 6`. ECM: Guided (-6), BS Attack (SR-1), Courage, Dodge (+1\"), Dodge (PH=11), GizmoKit (PH=13), Combat Instinct, Remote Presence, Tactical Awareness.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 55 | 1 | MULTI Marksman Rifle, MULTI Pistol (+1B), CC Weapon (PS=5); Crabbot | ARMORED required-choice max 2 |
| 2 | 62 | 1.5 | HMG, Grenade Launcher (PS=6), MULTI Pistol (+1B), CC Weapon (PS=5); Crabbot | ARMORED required-choice max 2 |
| 3 | 66 | 1.5 | MULTI HMG, MULTI Pistol (+1B), CC Weapon (PS=5); NCO; Crabbot | ARMORED required-choice max 2 |

**Army screenshot verification (10 Dec 2026):** all three options include a bundled Crabbot; MOV 6–4 inches, STR3, CC Weapons PS5; HMG/GL has GL PS6. **N5.3 correction (20 Nov 2026):** Squalos Mk-II has **BS Attack (SR-1), not native BS Attack (+1SD)** ([current unit profile](https://human-sphere.com/Squalos_MK-II); [BS Attack rules](https://infinitythewiki.com/BS_Attack)). SR-1 worsens the opponent's Saving Roll MOD; it does **not** add a selectable die. A **two-Squalos ARMORED Duo** still qualifies for **FT2 (+1SD) from its same-unit Fireteam**, which does not require or imply native +1SD. This is an explicit verification correction to the imported snapshot, not a change in points or Fireteam access.

### Banshees Airborne Assault Unit

**ID 1807 · AVA 3 · MI** — `MOV 10-10 | CC 15 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. MSV1, Parachutist, Combat Jump, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Light Shotgun, Pulzar (+1B), D-Charges, Pistol, CCW | — |
| 2 | 22 | 0 | SMG, Pulzar (+1B), D-Charges, WildParrot, Pistol, CCW | — |
| 3 | 25 | 0.5 | SMG, Pulzar (+1B), D-Charges, Pistol, CCW; Hacking Device | — |
| 4 | 23 | 0 | SMG, Pulzar (+1B), D-Charges, Pistol, CCW; Killer Hacking Device | — |

### Dr. Priya Harper

**ID 1814 · AVA 1 · LI** — `MOV 10-10 | CC 17 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Nanoscreen, X Visor, Booty, Dodge, Immunity (Shock), Specialist Operative, NWI, No Cover, Tactical Awareness.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 32 | +1 | **DR HARPER FTO**; Plasma Carbine, Nanopulser, E/M Mine, Viral Pistol (+1B), CCW | Wildcard max 1 |
| 2 | 35 | +1 | Same weapons; Forward Deployment (+20) | — |

### Knauf

**ID 939 · AVA 1 · LI** — `MOV 10-10 | CC 21 | BS 13 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. MSV1, Courage, Mimetism (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 31 | 1.5 | MULTI Sniper Rifle, AP Heavy Pistol, CCW; Surprise Attack (-3), Decoy (1) | — |

### Warcors

**ID 50 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Same; Sixth Sense | — |

### Maximus, Optimate and HexaDome Legend

**ID 1720 · AVA 1 · TAG** — `MOV 15-10 | CC 24 | BS 14 | PH 13 | WIP 13 | ARM 6 | BTS 6 | STR 4 | S 6`. ECM: Guided (-6), CC Attack (-6), BS Attack (SR-1), Courage, Dodge, Natural Born Warrior, Immunity (ARM), Tactical Awareness, Transmutation (Escape System), Cube 2.0.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 82 | 1.5 | AP HMG, E/M Carbine, Heavy Pistol, AP+DA CCW | ARMORED optional max 1 |
| 2 | 80 | 1 | AP Thunderbolt (+2B), E/M Carbine, Heavy Pistol, AP+DA CCW | ARMORED optional max 1 |
| 3 | 82 | 0 | AP HMG, E/M Carbine, Heavy Pistol, AP+DA CCW; Lieutenant | ARMORED optional max 1 |

Only one Maximus may be selected across Agent Maximus and TAG Maximus.

### Dart, Optimate Huntress

**ID 1130 · AVA 1 · SK** — `MOV 10-10 | CC 16 | BS 13 | PH 13 | WIP 13 | ARM 1 | BTS 3 | VITA 1 | S 2`. Multispectral Visor L1; Camouflage, Climbing Plus, Courage, Decoy (1), Forward Deployment (+20 cm / +8 in), Immunity (Shock), Mimetism (-3), No Wound Incapacitation, Specialist Operative, Stealth, Surprise Attack (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / role | FT |
|---:|---:|---:|---|---|
| 1 | 35 | 0 | AP Submachine Gun, Viral Tactical Bow (+1SD), **E/M Grenades**, Pistol, CC Weapon | — |
| 2 | 35 | 0 | AP Submachine Gun, Viral Tactical Bow (+1SD), **Shock Mine**, Pistol, CC Weapon | — |
| 3 | 36 | 0.5 | **DART (Minelayer)**; AP Submachine Gun, Viral Tactical Bow (+1SD), **Shock Mine**, Pistol, CC Weapon; Minelayer | — |
| 4 | 42 | 0.5 | **DART (Minelayer)**; AP Submachine Gun, Viral Tactical Bow (+1SD), **Shock Mine**, Pistol, CC Weapon; Minelayer; **Sharvara K-9 HoundBot Peripheral (Synchronized)** | — |

**Profile clarification (Army screenshots, 2026-11-21 and 2026-12-10):** The 35-point E/M Grenades profile is **not** the Shock Mine profile; the 35-point Shock Mine, 36-point Minelayer and 42-point Minelayer + Sharvara profiles **do not carry E/M Grenades**. The 42-point profile retains Dart's Shock Mine and Minelayer, and adds Sharvara. All Dart profiles have Viral Tactical Bow **(+1SD)**.

**Sharvara K-9 HoundBots** (included only with Dart option 4; not an independently selectable Kestrel unit): `MOV 15-10 | CC 22 | BS 11 | PH 12 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 3`. Camouflage, CC Attack (-6), Courage, Dodge (+3), Dodge (+2"), Forward Deployment (+20 cm / +8 in), Mimetism (-3), Natural Born Warrior, Peripheral (Synchronized), Stealth. **Weapons:** Flash Pulse, Heavy Riotstopper, E/Marat; DA CC Weapon (PS=7), PARA CC Weapon. Sharvara's displayed 6-point cost is included in the 42-point controller option; it generates no separate Order or slot.


### Sāchā Xenotech Hunters

**ID 1874 · AVA 1 · LI · Irregular** — `MOV 10-10 | CC 17 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Forward Deployment (+10), Booty, Terrain (Total), Climbing Plus, Specialist Operative.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 6 | 0 | Flash Pulse, E/M Grenades (+1B), Stun Pistol (+1B), CCW | — |

### Kazurabā Ruby Monday

**ID 1890 · AVA 1 · HI · Character · Irregular** — `MOV 15-5 | CC 18 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 6 | STR 2 | S 2`. BS Attack (+1B), Booty, Dodge, Immunity (IMM-B), Technorganic, Terrain (Total), Climbing Plus, Specialist Operative.

| Opt | Pts | SWC | Loadout | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Adhesive Launcher Rifle, Flash Pulse, E/M Grenades, Stun Pistol, CCW | — |

## Included Peripheral and alternate-form profile index

The November pin's included group/option references are authoritative. This table records all 14 bundled sub-options and their parent options. The sub-option's printed cost or Order record is **not an additional list purchase or independent Order**; alternate escape forms replace their controller according to the rules. Bracketed numeric parameters are exact Army item modifiers, retained where the archived metadata lacks a display mapping; the screenshot-verified five unit descriptions above spell out their relevant modifiers. Movement is stored in the repository's centimetre notation.

| Unit/group/base/option | Included profile | Parent group/options | MOV; CC/BS/PH/WIP; ARM/BTS; STR or VITA; S | Skills | Equipment | Weapons | Raw cost/SWC |
|---|---|---|---|---|---|---|---|
| 36/2/1/1 | AUXBOT_3 | 1/1, 1/5 | 15-10; 13/10/8/11; 0/3; STR 1; S1 | Peripheral [40]; Courage; Forward Deployment [22]; Mimetism [6] | — | Heavy Flamethrower; PARA CC Weapon [6]; Shock Mine | 4/0 |
| 36/2/1/2 | AUXBOT_3B | 1/3 | 15-10; 13/10/8/11; 0/3; STR 1; S1 | Peripheral [40]; Courage; Forward Deployment [22]; Mimetism [6]; Minelayer | — | Heavy Flamethrower; Shock Mine; PARA CC Weapon [6] | 5/0 |
| 33/2/1/1 | CRABBOT | 1/1, 1/4 | 15-10; —/—/10/12; 0/3; STR 1; S1 | Courage; Dodge [1]; Mimetism [6]; Specialist Operative; Peripheral [322]; Terrain [37]; Climbing Plus | — | — | 3/0 |
| 1862/2/1/1 | MINIMUS | 1/1, 1/3 | 15-10; 21/9/11/12; 0/3; STR 1; S1 | Peripheral [40]; CC Attack [7]; Courage; Dodge [1]; Dodge [23]; Mimetism [6] | Repeater | Flash Pulse; E/Marat; DA CC Weapon [309]; PARA CC Weapon | 6/- |
| 1806/2/1/1 | DRUMBOT_1 | 1/1, 1/7 | 15-10; 13/13/9/11; 1/3; STR 1; S2 | Courage; Mimetism [6]; Peripheral [40] | 360º Visor | MULTI Heavy Machine Gun; PARA CC Weapon [6] | 26/- |
| 1806/2/1/2 | DRUMBOT_2 | 1/2 | 15-10; 13/13/9/11; 1/3; STR 1; S2 | Courage; Mimetism [6]; Peripheral [40] | 360º Visor | Hyper-Rapid Magnetic Cannon; PARA CC Weapon [6] | 28/- |
| 1806/2/1/3 | DRUMBOT_3 | 1/3, 1/8 | 15-10; 13/13/9/11; 1/3; STR 1; S2 | Courage; Mimetism [6]; Peripheral [40]; Neurocinetics | 360º Visor | Feuerbach [8]; PARA CC Weapon [6] | 26/- |
| 1806/2/1/4 | DRUMBOT_4 | 1/4 | 15-10; 13/13/9/11; 1/3; STR 1; S2 | Courage; Mimetism [6]; Peripheral [40]; Forward Deployment [26] | 360º Visor | Mk12 [8]; PARA CC Weapon [6]; Heavy Rocket Launcher | 25/- |
| 1806/2/1/5 | DRUMBOT_5 | 1/5, 1/7, 1/8, 1/6 | 15-10; 13/13/9/11; 1/3; STR 1; S2 | Courage; Mimetism [6]; Peripheral [40]; Forward Observer | 360º Visor | Heavy Flamethrower; Flash Pulse; PARA CC Weapon [6] | 6/- |
| 1651/2/1/1 | CRABBOT | 1/1, 1/2, 1/3 | 15-10; —/—/10/12; 0/3; STR 1; S1 | Courage; Dodge [1]; Mimetism [6]; Specialist Operative; Peripheral [322] | — | — | 2/0 |
| 1720/2/1/1 | OPERATOR MAXIMUS | 1/1 | 15-5; 22/13/13/13; 3/3; VITA 4; S2 | CC Attack [7]; Courage; Dodge [11]; Natural Born Warrior; Immunity [319]; Specialist Operative; Tactical Awareness | — | AP Heavy Machine Gun; E/M Carbine; Heavy Pistol; AP + DA CC Weapon [303] | 82/- |
| 1720/2/1/2 | OPERATOR MAXIMUS | 1/2 | 15-5; 22/13/13/13; 3/3; VITA 4; S2 | CC Attack [7]; Courage; Dodge [11]; Natural Born Warrior; Immunity [319]; Specialist Operative; Tactical Awareness | — | AP Thunderbolt [256]; E/M Carbine; Heavy Pistol; AP + DA CC Weapon [303] | 80/- |
| 1720/2/1/3 | OPERATOR MAXIMUS | 1/3 | 15-5; 22/13/13/13; 3/3; VITA 4; S2 | CC Attack [7]; Courage; Dodge [11]; Natural Born Warrior; Immunity [319]; Specialist Operative; Tactical Awareness; Lieutenant | — | AP Heavy Machine Gun; E/M Carbine; Heavy Pistol; AP + DA CC Weapon [303] | 82/- |
| 1130/2/1/1 | SHARVARA_K-9 | 1/4 | 15-10; 22/11/12/12; 0/3; STR 1; S3 | Peripheral [40]; CC Attack [7]; Camouflage; Courage; Forward Deployment [22]; Dodge [1]; Dodge [23]; Natural Born Warrior; Mimetism [6]; Stealth | — | Flash Pulse; Heavy Riotstopper; E/Marat; DA CC Weapon [309]; PARA CC Weapon | 6/0 |

## Fireteams

**Source of truth — November 25, 2026:** [Army revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/kestrel-colonial-force/7.26329.478.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### FENNECS Fireteam — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| FENNEC | 1 | 5 | — | — | `fennec-fusiliers` |
| BLACK A.I.R. FTO | 0 | 2 | — | — | `black-a-i-r` |
| GRIFFIN | 0 | 1 | — | (Fennec) | `griffin-troops` |
| MAGISTRATE | 0 | 1 | — | — | `bca-magistrates` |
| MAXIMUS AGENT | 0 | 1 | — | — | `optimate-agent-maximus` |
| INDIGO | 0 | 1 | — | Spec-Ops | `indigo-spec-ops` |

### KESTREL Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GRIFFIN | 0 | 3 | * | (Kestrel) | `griffin-troops` |
| FIREFLY | 0 | 3 | * | (Kestrel) | `fireflies-clandestine-demo-squad` |
| HETKARI | 0 | 1 | * | — | `hetkari-shooters` |

### ARMORED Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| TIKBALANG | 0 | 2 | * | — | `tikbalangs` |
| SQUALO Mk-II | 0 | 2 | * | — | `squalos-mk-ii` |
| MAXIMUS OPTIMATE | 0 | 1 | — | — | `maximus` |
| FIREFLY | 0 | 1 | — | — | `fireflies-clandestine-demo-squad` |
| BULLETEER | 0 | 1 | — | — | `armbots-bulleteer` |

### COLCORP Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MAGISTRATE | 1 | 2 | — | (ColCorp) | `bca-magistrates` |
| JACKAL FTO | 0 | 2 | — | (ColCorp) | `minescorp-jackals` |
| BEASTHUNTER FTO | 0 | 1 | — | — | `beasthunters-free-guild` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| CRUX KNIGHT | 0 | 1 | — | FTO | `team-crux-father-knights` |
| PATHFINDER DRONBOT | 0 | 1 | — | — | `pathfinder-dronbot` |
| BIPANDRA | 0 | 1 | — | (Fennec, Kestrel) | `fusilier-indigo-bipandra` |
| DR. HARPER FTO | 0 | 1 | — | — | `dr-priya-harper-archeo-raider` |
| QUINN | 0 | 1 | — | (Fennec, Kestrel) | `fusilier-indigo-richard-quinn` |
| SFORZA | 0 | 1 | — | FTO | `father-lucien-sforza` |
| EMILY | 0 | 1 | — | (Fennec, ColCorp) | `emily-handelman-intel-agent` |

## Recommended Fireteam compositions — N5.3 audited

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Non-canonical tactical evaluation** derived from the canonical chart and individual profiles above (reviewed 2026-11-20). Each row is an **alternative**, not a combined deployable list. Individual and total prices are pts/SWC; options refer to the exact pinned roster. FT level counts members of the same Unit or shared chart *Counts-as* identity, not just the number of members ([N5.3 Fireteam bonus rules](https://infinitythewiki.com/Fireteam_Bonuses)). FT2 = BS Attack (+1 SD), FT3 = +3 Discover/+1 Dodge, FT4 = +1 BS, FT5 = Sixth Sense.

**Limits and restrictions:** 1 Core, 1 Haris, unlimited Duos. FENNECS needs one native Fennec; KESTREL needs Griffin/Firefly/Hetkari; COLCORP needs a native Magistrate; ARMORED needs Tikbalang/Squalos. FTO-only Black A.I.R., Crux and Jackals must use the named options. The 48-point Agent Maximus carrying Synchronized Minimus is ruled out as a Fireteam member by the general Peripheral restriction even though the chart row lacks an FTO suffix; use the 45-point no-Minimus Agent FTO. The two Haris recommendations **cannot be taken as two Harises**. Jackals are Irregular unless FT Master (Jackals) converts their Orders under the applicable conditions. Wildcards do not waive native anchors. Do not import Clipper/Yamabushi FTO labels with no Fireteam chart access.

| Priority | Exact members (option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best value — regularized warband orders** | Magistrate Specialist (opt 1: 17/0)<br>Jackal FTO Panzerfaust (opt 1: 6/0)<br>Jackal FTO LRL (opt 2: 6/0) | COLCORP Haris · 3 | **FT3** | **29/0** | Magistrate FT Master + two Jackal FTO; all three count as ColCorp. | [Guide](../../notes/factions/kestrel/kestrel-fireteams.md#particularly-strong-or-unusual-fireteams); proposed. |
| **Best low-cost command Duo** | Magistrate Strategos LT (opt 5: 19/0)<br>Jackal FTO Panzerfaust (opt 1: 6/0) | COLCORP Duo · 2 | **FT2** | **25/0** | Strategos Lieutenant + Jackal; apply FT Master Order-count conditions. | [Guide](../../notes/factions/kestrel/kestrel-fireteams.md); proposed. |
| **Tested architecture — scoring Haris** | Fennec FO/Disco (opt 9: 13/0)<br>Crux FTO MULTI Marksman (opt 4: 46/0)<br>Bipandra Tactical Awareness Doctor (opt 2: 25/0) | FENNECS Haris · 3 | **FT2** | **84/0** | Fennec + Fennec-counting Bipandra + Crux FTO: FT2. | [Report #005](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md): played trio, options reconstructed. |
| **Best TAG/specialist Duo** | Squalos MULTI HMG NCO (opt 3: 66/1.5)<br>Pathfinder Tactical Awareness (opt 2: 17/0) | ARMORED Duo · 2 | **FT1** | **83/1.5** | Squalos NCO + Tactical Awareness Pathfinder. Extra activations do not elevate FT1. | [Report #219](../../notes/battle-reports/211-220-n5-battle-report-tactical-analysis.md): linked type confirmed; profile choices reconstructed. |

**Recommendation filter (20 Nov 2026):** **Omit Hetkari and Crux Duos from current recommended lineups, and omit Griffin MULTI Rifle + Pathfinder TA. The historical Hetkari + Pathfinder appearance in reports is preserved as source evidence, not a current pick. Do not insert Magistrate + Jackal FTO + Emily E/M GL as a recommended COLCORP Haris.** Do **not** recommend linked Maximus TAG + Squalos MMR or Maximus TAG + Tikbalang in ordinary 300pt play: these are legal ARMORED Duos only with a required Tikbalang/Squalos anchor, but remain **FT1**, cluster expensive Hackable chassis and lack distinct objective specialists. Likewise exclude Squalos + Crux FTO MMR at 101/1 FT1 (redundant premium guns). **Double Squalos is vanity/thematic only**: MMR55 + HMG/GL62 costs **117/2.5 FT2**, concentrates two large TAGs and should not be selected merely to obtain +1SD. Better balanced options are Squalos MMR55 + Pathfinder Tactical Awareness17 **72/1 FT1** or Squalos MMR55 + Firefly Engineer23 **78/1 FT1** when stationary repair/NCO support matters; Firefly's MOV10-10 is less compatible with mobile Squalos MOV15-10. Expanded [Kestrel character, Crux, Hetkari and Pathfinder FT candidates](../../notes/factions/kestrel/kestrel-fireteams.md#detailed-fireteam-compositions) are **constructed theorycraft** and are not the source-backed observed Fireteam ranking.

**Evidence boundary:** Battle reports establish some historical members and team shapes, not the post-September-2026 exact options/prices. Rows marked reconstructed are modern legal candidates, **not claims of identical historical exports**. [Consolidated Kestrel Fireteam compositions and observed evidence](../../notes/factions/kestrel/kestrel-fireteams.md).


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Priority | Exact members (option: individual pts/SWC) | Fireteam / size | FT level | Total pts/SWC | Benefit / caveat | Evidence |
|---|---|---|---|---:|---|---|
| **Best pure-bonus ranged Core** | Fennec FO/Disco/Sensor (opt 9: 13/0)<br>Fennec LRL (opt 4: 12/0)<br>Fennec Thunderbolt (opt 5: 14/0)<br>Fennec LT (opt 11: 10/0)<br>Griffin Feuerbach (opt 3: 38/1.5) | FENNECS Core · 5 | **FT5** | **87/1.5** | Four Fennecs + Griffin counting as Fennec: full FT5, Feuerbach. | [Official example](https://infinitythewiki.com/Fireteam_Bonuses) explains Griffin counts-as; constructed. |
| **Tested architecture — defensive Core** | Griffin Feuerbach (opt 3: 38/1.5)<br>Bipandra Doctor (opt 1: 23/0)<br>Fennec Thunderbolt (opt 5: 14/0)<br>Fennec Thunderbolt (opt 5: 14/0)<br>Fennec Combi (opt 1: 10/0) | FENNECS Core · 5 | **FT5** | **99/1.5** | Griffin + Bipandra + three Fennecs: five Fennec-equivalent bodies, FT5. | [Report #175](../../notes/battle-reports/171-180-n5-battle-report-tactical-analysis.md): played shape, current-profile rebuild. |
| **Tested architecture — compact ARO** | Fennec FO (opt 9: 13/0)<br>Fennec LT (opt 11: 10/0)<br>Fennec Combi (opt 1: 10/0)<br>Black A.I.R. FTO Neurocinetics sniper (opt 3: 33/1.5) | FENNECS Core · 4 | **FT3** | **66/1.5** | Three Fennecs + Black A.I.R. sniper; FT3, NOT FT4. | [Reports #002–004](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md): played shape; pre-update Decoy replaced with legal basic profile. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| BULLETEER ARMBOTS | 35 | ARMORED Fireteams (DUO): 0–1; BULLETEER |
| BCA Magistrates | 1804 | FENNECS Fireteam (HARIS/ CORE): 0–1; MAGISTRATE<br>COLCORP Fireteams (DUO/ HARIS): 1–2; MAGISTRATE (ColCorp) |
| BEASTHUNTERS Free Guild | 1570 | COLCORP Fireteams (DUO/ HARIS): 0–1; BEASTHUNTER FTO |
| Black A.I.R. | 1808 | FENNECS Fireteam (HARIS/ CORE): 0–2; BLACK A.I.R. FTO |
| DR. PRIYA HARPER, ARCHEO-RAIDER | 1814 | Wildcards: 0–1; DR. HARPER FTO |
| EMILY HANDELMAN, Intel Agent | 1072 | Wildcards: 0–1; EMILY (Fennec, ColCorp) |
| FATHER LUCIEN SFORZA, Authorized Bounty Hunter | 198 | Wildcards: 0–1; SFORZA FTO |
| FENNEC Fusiliers | 1803 | FENNECS Fireteam (HARIS/ CORE): 1–5; FENNEC |
| Fireflies Clandestine Demo Squad | 1809 | KESTREL Fireteams (DUO/ HARIS): 0–3 *; FIREFLY (Kestrel)<br>ARMORED Fireteams (DUO): 0–1; FIREFLY |
| FUSILIER INDIGO BIPANDRA | 46 | Wildcards: 0–1; BIPANDRA (Fennec, Kestrel) |
| FUSILIER INDIGO RICHARD QUINN | 1490 | Wildcards: 0–1; QUINN (Fennec, Kestrel) |
| GRIFFIN Troops | 1810 | FENNECS Fireteam (HARIS/ CORE): 0–1; GRIFFIN (Fennec)<br>KESTREL Fireteams (DUO/ HARIS): 0–3 *; GRIFFIN (Kestrel) |
| Hetkari Shooters | 1811 | KESTREL Fireteams (DUO/ HARIS): 0–1 *; HETKARI |
| INDIGO SPEC-OPS | 1912 | FENNECS Fireteam (HARIS/ CORE): 0–1; INDIGO Spec-Ops |
| MAXIMUS, Optimate and HexaDome Legend | 1720 | ARMORED Fireteams (DUO): 0–1; MAXIMUS OPTIMATE |
| Minescorp JACKALS | 1813 | COLCORP Fireteams (DUO/ HARIS): 0–2; JACKAL FTO (ColCorp) |
| Optimate Agent Maximus | 1862 | FENNECS Fireteam (HARIS/ CORE): 0–1; MAXIMUS AGENT |
| PATHFINDER DRONBOTS | 16 | Wildcards: 0–1; PATHFINDER DRONBOT |
| SQUALOS Mk-II, PanOceanian Armored Cavalry Heavy Lancers | 1651 | ARMORED Fireteams (DUO): 0–2 *; SQUALO Mk-II |
| Team CRUX FATHER-KNIGHTS | 1815 | Wildcards: 0–1; CRUX KNIGHT FTO |
| TIKBALANGS, Armored Chasseurs Regiment | 33 | ARMORED Fireteams (DUO): 0–2 *; TIKBALANG |

## Tactical tags

Derived analysis aids, not official characteristics.

| Unit | Tags |
|---|---|
| Fennec | cheap order, Lieutenant, hacker, Sensor/FO, Disco Baller, Minelayer, long-range gun |
| Firefly | NCO, Engineer, CoC, hacker, deployable repeater, mine/turret support, link anchor |
| Magistrate | Strategos Lieutenant, Counterintelligence, CoC, Jackal support |
| Jackal | cheap irregular, FTO filler, infiltration, E/M attack, Minelayer |
| Griffin | durable HI gunfighter, MSV1, Lieutenant, flexible Fireteam member |
| Hetkari | heavy long-range gunfighter, Lieutenant, KESTREL anchor |
| Tikbalang | mobile TAG, TacAware, Mimetism, Climbing Plus, Lieutenant, ARMORED anchor |
| Squalo Mk-II | TAG gunfighter, TacAware, NCO option, ARMORED anchor |
| Pathfinder | Sensor/FO, Repeater, TacAware option, Wildcard |
| Mulebot | Baggage, EVO, cheap support, TR option |
| Scarecrow | hidden/infiltrating hacker or KHD, repeater/mines, midfield specialist |
| Black A.I.R. | MSV2, FTO hacker/FO/sniper, airborne KHD option |
| Banshee | airborne attacker/specialist, hacker/KHD |
| Redeye | fast aerial attack/support, Sensor, Mimetism (-6) |
| Crux Knight | premium HI specialist, hidden-deployment options, FTO Wildcard |
| Emily | Breaker Combi Rifle (22pt) or Grenade Launcher + E/M Grenade Launcher (24pt), FO, Wildcard, Fennec/ColCorp equivalence |
| Quinn | MSV1 gunfighter/FO, Disco Baller option, Wildcard, Fennec/Kestrel equivalence |
| Bipandra | Doctor, TacAware option, Wildcard, Fennec/Kestrel equivalence |
| Dr. Harper | specialist, TacAware, FTO Wildcard |
| Bulleteer | fast Mimetism (-6) REM gunfighter, ARMORED Duo support |
| Peacemaker | forward-deployed repeater/attack REM |
| Dart | camouflaged midfield specialist/attacker |
| Beasthunter | cheap FTO template/Panzerfaust or camouflaged midfield attack |
| Yamabushi | CC/short-range attack, camo variants; no Kestrel Fireteam access |

## Validation and maintenance

- 2026-12-10: validated 40 standard units, 131 selectable option rows, 14 bundled sub-options, numeric base stats/AVA, and all five canonical chart families (including Wildcards) against the November pin. The current reference does not certify a complete Army export round-trip or the application rules engine.

- Standard roster represented: **40 units**.
- Optional-mode hooks: Indigo Spec-Ops and Indigo Team-Ops.
- Canonical Fireteam rows represented: **FENNECS, KESTREL, ARMORED, COLCORP, Wildcards**.
- Limits preserved: `CORE 1`, `HARIS 1`, raw `DUO 256` = InfinityDB `unlimited`.
- Parenthetical source comments are stored as Counts-as/equivalence labels.
- FTO restrictions are applied only where the Fireteam member row itself contains an FTO marker/comment.
- No Fireteam access is inferred solely from a loadout having `FTO` in its name.
- Agent Maximus is deliberately **not** marked FTO-only **in the source chart** because its row is `MAXIMUS AGENT` without an FTO marker. The general Fireteam/Peripheral restriction nevertheless excludes its 48-point Minimus (Synchronized) profile from actual linked play; the 45-point FTO is the linked option.
- Yamabushi is deliberately shown with no Fireteam access despite having FTO-labelled profiles because there is no Kestrel chart row for Yamabushi.
- Maximus unique-character constraint is recorded.
- Linked Reinforcement section Code: Capital (`army_id: 199`) has no pinned `fireteamChart` to merge.

### Refresh rule

When a newer Army source revision or InfinityDB normalization supersedes the provenance above, set `status: stale` until roster/profile/Fireteam changes are reconciled. Do not silently mix newer live values into this file without updating the provenance block.

- December 10 audit: all 40 standard roster units' selectable profile IDs and prices, and numerical base statlines, match the November pin. The September and November Fireteam charts are identical. The five screenshot-confirmed profiles already match the November machine data. Peripheral payload reference IDs changed, not their group/option identities. All 14 bundled profiles and parent references are indexed above, all Army item IDs have a resolved label (including the five archived metadata additions), and the canonical Fireteam rows/types/limits and 42 standard/optional reverse-index rows are accounted for. This completes the reference against the stated pin; `current` means verified against that pin, not independently verified against a newer live Army build or full backend legality.

**Tactical and purchasing analysis:** [Kestrel Colonial Force faction notes](../../notes/factions/kestrel/kestrel-overview.md). The factual roster and Fireteam data above remain authoritative.
