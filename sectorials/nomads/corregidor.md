---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 502
sectorial_slug: corregidor
sectorial_name: Corregidor
parent_faction: Nomads
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
coverage: "Standard Corregidor roster, standard loadouts, canonical Surface/Deepspace/Correctional Fireteam chart, and reverse Fireteam index. Vortex Spec-Ops and Nomads Team-Ops are optional-mode hooks rather than ordinary matched-play roster entries."
---

# Corregidor

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.479` (initial release).

- **Valerya Gromoz:** New Boarding Shotgun hacker 16/0.5; Combi Rifle option remains 19 pts.
- **Ruby Monday:** Classification Character rather than Mercenary; cost and profiles unchanged.


## Overview and provenance

**Unit selection evidence (23 Oct 2026):** [Nomads source-backed four-roster must-have / go-to / avoid audit](../../notes/factions/corregidor.md#must-have--go-to--avoid--source-backed-recommendations-2026). Tactical opinion only; the roster and Fireteam chart in this file remain authoritative.


Repository-native reference for **Corregidor** roster, profiles, points/SWC, AVA, dependencies, and Fireteam access.

For concise, transcript-reviewed strategy, list-building modules, opinion disagreements and TAG/REM analysis, see [Corregidor — N5.3 Tactical and List-Building Guide](../../notes/factions/corregidor.md). This file remains authoritative for current profile legality and Fireteam charts.

Sources used:

- Army-derived Corregidor source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers the **40-unit standard Corregidor roster** and the complete Corregidor `fireteamChart` in the pinned Army source.
- `Vortex Spec-Ops` and `Nomads Team-Ops` are optional game-mode content and are listed separately.
- Soldier of Fortune / generic mercenary-catalog entries whose source faction list is empty are excluded from the base roster.
- Surface and Deepspace Fireteams are separate legal team families and are not merged in this reference.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name by itself.
- Profile restrictions are preserved: Coyote joins the Surface team only through its FTO profiles; Vostok and Jazz are Wildcards only through their FTO profiles. Stempler is a Wildcard without a chart-level FTO restriction even though one Stempler profile is named FTO.
- The structured `required: true` rows in the Corregidor Surface, Correctional, Corregidor Deepspace, and armored team families are preserved as required-choice sets; this file does not reinterpret them as requiring every marked unit type simultaneously.
- Coyote/BambaDroid list dependency is preserved: a BambaDroid requires a Coyote in the same Combat Group, and the list cannot contain more BambaDroids than Coyotes.
- The Army source uses `coyotes-recon-and-maneuver-team` for the BambaDroid row in one Surface Armored entry while the actual unit slug is `coyotes`; this reference normalizes both to the same Coyotes/BambaDroid source unit.
- Linked Reinforcement army ID: **599**. Reinforcement Fireteam rows are not merged into the main chart here.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Corregidor |
| Parent faction | Nomads |
| Army ID | 502 |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard roster units | 40 |
| Optional-mode units | Vortex Spec-Ops; Nomads Team-Ops |
| Reinforcement roster | Army ID `599` |
| Fireteam limits | Core 1; Haris 1; Duo Unlimited (`256`) |
| Fireteam structure | Surface, Correctional, Deepspace, plus Surface/Deepspace armored and Gecko families |

## Roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | ID | AVA | Type | Order | Fireteam access |
|---|---:|---:|---|---|---|
| Valerya Gromoz | 464 | 1 | LI | Regular | Surface Wildcard; Deepspace Wildcard |
| Warcors | 50 | 1 | LI | Irregular | — |
| Diablos of D-Block | 1578 | 4 | HI | Irregular + Impetuous | Correctional |
| Gecko Squadron | 432 | 4 | TAG | Regular + Tactical Awareness | Gecko Surface; Gecko Deepspace; Deepspace Armored |
| Hellcats | 394 | 5 | MI | Regular | — |
| Corregidor Alguaciles | 296 | Total | LI | Regular | Corregidor Surface; Corregidor Deepspace |
| Tomcats | 415 | 4 | LI | Regular | — |
| Evaders | 1543 | 3 | HI | Regular | Corregidor Deepspace; Gecko Deepspace |
| Vigilantes | 1895 | 2 | MI | Regular | — |
| Jazz & Billie | 1551 | 1 | LI + REM | Regular | Surface/Deepspace Wildcard, Jazz FTO only |
| Reaktion Zonds | 409 | 1 | REM | Regular | — |
| Salyut Zonds | 426 | 2 | REM | Regular | — |
| Señor Massacre | 462 | 1 | MI | Regular | Surface Wildcard; Deepspace Wildcard |
| Intruders | 395 | 5 | MI | Regular | — |
| Meteor Zonds | 411 | 1 | REM | Regular | — |
| Bearcats | 1891 | 3 | HI | Regular | — |
| Kazurabā Ruby Monday | 1890 | 1 | HI | Irregular | — |
| Moran, Maasai Hunter | 421 | 2 | SK | Regular | — |
| Clockmakers | 406 | 1 | LI | Regular | — |
| Zondbots | 425 | 2 | REM | Peripheral | — |
| Lobos | 1579 | 4 | MI | Regular | Correctional; Corregidor Deepspace |
| Corregidor Bandits | 400 | 2 | SK | Irregular | — |
| Corregidor Jaguars | 404 | 5 | WB | Regular | Correctional |
| Coyotes / BambaDroids | 1896 | 3 / 3 | MI / REM | Regular | Corregidor Surface, Coyote FTO only; BambaDroid also Surface Armored |
| Daktaris | 405 | 2 | LI | Regular | Surface Wildcard; Deepspace Wildcard |
| Vertigo Zonds | 410 | 1 | REM | Regular | — |
| Transductor Zonds | 412 | 2 | REM | Regular | — |
| TAG-Treiber | 1853 | 1 | LI | Regular | Corregidor Deepspace |
| Wildcats | 430 | 5 | MI | Regular | Corregidor Surface; Gecko Surface; Surface Armored; Corregidor Deepspace; Deepspace Armored |
| Mobile Brigada | 382 | 6 | HI | Regular | Corregidor Surface; Corregidor Deepspace |
| Sombras | 1542 | 2 | MI | Regular | — |
| Shifta Insertion Group | 1902 | 2 | LI | Regular | Surface Wildcard only |
| Territorials | 1893 | 3 | MI | Regular + Tactical Awareness | Corregidor Surface |
| McMurrough | 283 | 1 | WB | Irregular + Impetuous | — |
| Stempler Zonds | 408 | 1 | REM | Regular | Surface Wildcard; Deepspace Wildcard |
| Vostok Sputniks | 1544 | 2 | REM | Regular | Surface/Deepspace Wildcard, FTO profiles only |
| Lupe Balboa | 433 | 1 | LI | Regular | Surface Wildcard; Deepspace Wildcard |
| Gator Squadron | 1580 | 2 | TAG | Regular + Tactical Awareness | Deepspace Armored |
| Carlota Kowalsky | 427 | 1 | LI | Regular | — |
| Iguana Squadron | 383 | 2 | TAG | Regular + Tactical Awareness | Surface Armored |

Optional-mode units:

| Unit | ID | Mode | Fireteam relevance |
|---|---:|---|---|
| Vortex Spec-Ops | 1917 | Spec-Ops | Corregidor Surface and Corregidor Deepspace, max 1 when Spec-Ops mode is in use |
| Nomads Team-Ops | 1931 | Team-Ops | No ordinary Corregidor Fireteam row |

## Unit details

### Valerya Gromoz, Mercenary Hacker

**November 25 profile correction (overrides archived fields):** New Boarding Shotgun hacker 16/0.5; Combi Rifle option remains 19 pts.

**ID 464 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 14 | ARM 1 | BTS 3 | W 1 | S 2`. Hacking Device with Total Control (+1B) upgrade; Hacker.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0.5 | Combi Rifle, Zapper, Pitcher, Pistol, CCW | Surface Wildcard max 1; Deepspace Wildcard max 1 |

### Warcors, War Correspondents

**ID 50 · AVA 1 · LI** — `MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist; Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); 360º Visor | — |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); Sixth Sense | — |

### The Diablos of D-Block

**ID 1578 · AVA 4 · HI** — full-power profile `MOV 15-5 | CC 23 | BS 11 | PH 13 | WIP 12 | ARM 2 | BTS 0 | W 2 | S 2`; Battle-Ravaged profile `MOV 10-10 | CC 23 | BS 10 | PH 12 | WIP 12 | ARM 2 | BTS 0 | W 2 | S 2`. Berserk, Natural Born Warrior, Transmutation, Religious Troop, No Cover; Irregular + Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | Light Shotgun, Grenades, Boarding Pistol, Trench-Hammer, CCW | Correctional required-choice max 4 |
| 2 | 9 | 0 | SMG, Grenades, Boarding Pistol, Trench-Hammer, CCW | same |
| 4 | 9 | 0 | SMG, Flammenspeer, Boarding Pistol, Trench-Hammer, CCW | same |

### Gecko Squadron

**ID 432 · AVA 4 · TAG** — `MOV 15-5 | CC 15 | BS 13 | PH 14 | WIP 13 | ARM 6 | BTS 6 | W 3 | S 6`. ECM: Guided, ECM: Hacker, Tactical Awareness, Zero-G Terrain. Each profile includes a RobbyBot attendant.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 54 | 1 | MULTI Marksman Rifle, Chain Rifle, Panzerfaust, CCW | Gecko Surface 1–3; Gecko Deepspace 1–3; Deepspace Armored max 1 |
| 2 | 55 | 1 | Mk12, Chain Rifle, Blitzen, CCW | same |
| 3 | 49 | 0 | Vulkan Shotgun, Chain Rifle, Panzerfaust, CCW | same |

### Hellcats

**ID 394 · AVA 5 · MI** — `MOV 10-10 | CC 14 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Courage, Parachutist, Combat Jump, Super-Jump, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 19 | 0 | Boarding Shotgun, Adhesive Launcher Rifle, D-Charges, Pistol, CCW | — |
| 5 | 26 | 1.5 | Spitfire, Pistol, CCW | — |
| 6 | 22 | 0.5 | Boarding Shotgun, D-Charges, Pistol, CCW; Hacking Device, Hacker | — |
| 8 | 23 | 0 | Combi Rifle, Pistol, CCW; MediKit, Paramedic | — |

### Corregidor Alguaciles

**ID 296 · AVA Total · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Combi Rifle, Pistol, CCW | Surface required-choice max 5; Deepspace required-choice max 5 |
| 2 | 18 | 1 | HMG, Pistol, CCW | same |
| 5 | 15 | 1.5 | Missile Launcher, Pistol, CCW | same |
| 6 | 15 | 0.5 | Combi Rifle, Pistol, CCW; Hacking Device, Hacker | same |
| 8 | 12 | 0 | Combi Rifle, Flash Pulse, Pistol, CCW; Deployable Repeater, Forward Observer | same |
| 9 | 12 | 0 | Combi Rifle, Pistol, CCW; MediKit, Paramedic | same |
| 10 | 10 | 0 | Combi Rifle, Pistol, CCW; Lieutenant | same |
| 11 | 12 | 0 | Combi Rifle, Pistol, CCW; Commlink (+1), Specialist Operative | same |
| 12 | 10 | 0 | **ALGUACIL GATTA**; SMG, Contender, Pistol, CCW; BTS 3 | same |
| 13 | 10 | 0 | **ALGUACIL GATTA**; SMG, E/Mitter, Pistol, CCW; BTS 3 | same |
| 14 | 10 | 0 | **ALGUACIL GATTA**; SMG, Adhesive Launcher Rifle, PARA Mine, Pistol, CCW; BTS 3 | same |

### Tomcats, Emergency and Rescue Special Team

**ID 415 · AVA 4 · LI** — `MOV 10-10 | CC 14 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Parachutist, Climbing Plus, Terrain (Zero-G), Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 19 | 0.5 | Combi Rifle, Light Flamethrower, Pistol, CCW; Deployable Repeater | — |
| 4 | 22 | 0 | Combi Rifle, Light Flamethrower, D-Charges, Pistol, CCW; GizmoKit, Engineer | — |
| 5 | 25 | 0 | MULTI Rifle, Light Shotgun, D-Charges, Pistol, CCW; GizmoKit, Engineer | — |
| 6 | 26 | 0 | As Opt 4; includes Zondcat | — |
| 7 | 22 | 0 | Combi Rifle, Light Flamethrower, Pistol, CCW; MediKit, Doctor | — |
| 8 | 26 | 0 | As Opt 7; includes Zondcat | — |
| 9 | 17 | 0 | SMG, Panzerfaust, D-Charges, Pistol, CCW; MediKit, Paramedic | — |

### Evaders, EVA Tactical Group

**ID 1543 · AVA 3 · HI** — `MOV 10-10 | CC 15 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Courage, No Wound Incapacitation, Climbing Plus, Terrain (Zero-G), Deactivator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 31 | 1 | AP Spitfire, D-Charges, Pistol, CCW; TinBot: Firewall (-3), Specialist Operative | Deepspace required-choice max 3; Gecko Deepspace max 1 |
| 4 | 23 | 0 | Boarding Shotgun (+1SD), D-Charges, AP Mine, Pistol, CCW; TinBot: Firewall (-3), Specialist Operative | same |
| 5 | 32 | 1.5 | Feuerbach, D-Charges, Pistol, CCW; TinBot: Firewall (-3), Specialist Operative | same |
| 6 | 29 | 0 | MULTI Rifle, Panzerfaust, D-Charges, Pistol, CCW; GizmoKit, Engineer | same |
| 7 | 24 | 0 | Boarding Shotgun, D-Charges, AP Mine, Pistol, CCW; GizmoKit, Engineer | same |
| 8 | 35 | 1.5 | AP Spitfire, D-Charges, Pistol, CCW; GizmoKit, TinBot: Firewall (-3), Engineer | same |

### Vigilantes, Tactical Support and Surveillance Special Group

**ID 1895 · AVA 2 · MI** — `MOV 10-10 | CC 16 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. Camouflage, Mimetism (-3), Surprise Attack (-3), Forward Deployment (+20), Counterintelligence, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 0.5 | AP SMG, Flash Pulse, Cybermine, Pistol, CCW; Hacking Device, Hacker, Sensor | — |
| 2 | 28 | 0 | MULTI Rifle, Light Flamethrower, Pistol, CCW; Killer Hacking Device, Hacker | — |
| 3 | 28 | 0.5 | MULTI Rifle, Light Flamethrower, D-Charges, AP Mine, Pistol, CCW; Minelayer, Specialist Operative | — |
| 4 | 29 | 0 | MULTI Rifle, Light Flamethrower, D-Charges, Armed Turret (Combi Rifle), Pistol, CCW; Specialist Operative | — |
| 5 | 26 | 0 | Boarding Shotgun (+1B), E/Mitter, Flash Pulse, D-Charges, Pistol, CCW; Forward Observer | — |

### Jazz & Billie, Tactical Hacking Team

**Jazz** — `MOV 10-10 | CC 16 | BS 11 | PH 10 | WIP 14 | ARM 0 | BTS 6 | W 1 | S 2`; Hacking Device Plus with Trinity (SR-1), Hacker. **Billie** — `MOV 15-10 | CC 13 | BS 10 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`; Repeater, Remote Presence.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 25 | 0.5 | **JAZZ Hacker & BILLIE**, 2 minis / 2 Regular Orders. Jazz: SMG, Pitcher, Cybermine, Boarding Pistol, PARA CCW (-3). Billie: Flash Pulse, E/M Mine, Heavy Pistol, PARA CCW (-3) | — |
| 2 | 22 | 0.5 | **JAZZ FTO** only: Combi Rifle, Pitcher, Cybermine, Boarding Pistol, PARA CCW (-3); Number 2 | Surface Wildcard max 1; Deepspace Wildcard max 1 |

### Reaktion Zonds

**ID 409 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. 360º Visor, Remote Presence, Courage, Total Reaction, Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 24 | 1 | HMG, PARA CCW (-3) | — |
| 2 | 19 | 0 | Thunderbolt (+1B), PARA CCW (-3) | — |

### Salyut Zonds

**ID 426 · AVA 2 · REM** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 4`. Baggage, Remote Presence, Courage.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 8 | 0 | PARA CCW (-3); Deactivator, Repeater | — |
| 2 | 14 | 0.5 | PARA CCW (-3); EVO Hacking Device, Hacker | — |
| 3 | 17 | 0 | Combi Rifle, PARA CCW (-3); Repeater, Total Reaction | — |

### Señor Massacre

**ID 462 · AVA 1 · MI** — `MOV 10-10 | CC 24 | BS 12 | PH 13 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L3, Natural Born Warrior, Courage, Stealth.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | Breaker Combi Rifle, Eclipse Grenades, E/M Grenades, Boarding Pistol, Shock CCW, E/M CCW | Surface Wildcard max 1; Deepspace Wildcard max 1 |
| 2 | 25 | 0 | Boarding Shotgun (+1B), Eclipse Grenades, E/M Grenades, Boarding Pistol, Shock CCW, E/M CCW | same |

### Intruders, Corregidor Assault Commandos

**ID 395 · AVA 5 · MI** — `MOV 10-10 | CC 14 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 1 | S 2`. MSV2, Camouflage, Mimetism (-3), Surprise Attack (-3), Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 38 | 1.5 | HMG, Heavy Pistol, CCW | — |
| 4 | 33 | 0 | AP SMG (+1B), Pulzar (+1B), Grenades, D-Charges, Heavy Pistol, CCW; Killer Hacking Device, Hacker, Infiltration | — |
| 6 | 38 | 1.5 | MULTI Sniper Rifle (+1SD), Heavy Pistol, CCW | — |

### Meteor Zonds

**ID 411 · AVA 1 · REM** — `MOV 15-10 | CC 14 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 6 | W 1 | S 3`. ECM: Hacker, Repeater, Remote Presence, Triangulated Fire, Forward Observer, Parachutist, Combat Jump, Sensor, Super-Jump.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Light Shotgun, E/M Carbine, Flash Pulse, PARA CCW (-6) | — |
| 2 | 19 | 0 | Boarding Shotgun, Flash Pulse, PARA CCW (-6) | — |

### Bearcats, Airborne Heavy Regiment

**ID 1891 · AVA 3 · HI** — `MOV 15-5 | CC 15 | BS 13 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Parachutist, Combat Jump, No Wound Incapacitation, Super-Jump, Warhorse.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 30 | 0 | Boarding Shotgun (+1B), D-Charges, Boarding Pistol (+1B), CCW; Killer Hacking Device with Firewall (-3) upgrade, Hacker | — |
| 2 | 29 | 0 | AP SMG, Adhesive Launcher Rifle, D-Charges, Boarding Pistol (+1B), CCW; Killer Hacking Device with Firewall (-3) upgrade, Hacker | — |
| 3 | 28 | 0 | AP SMG, D-Charges, Boarding Pistol (+1B), CCW; Deactivator, GizmoKit, Engineer | — |
| 4 | 35 | 1.5 | Spitfire, D-Charges, Boarding Pistol (+1B), CCW; Specialist Operative | — |
| 5 | 27 | 0 | AP SMG, Boarding Pistol (+1B), CCW; MediKit, Deployable Repeater, Paramedic | — |

### Kazurabā Ruby Monday

**November 25 profile correction (overrides archived fields):** Classification Character rather than Mercenary; cost and profiles unchanged.

**ID 1890 · AVA 1 · HI** — `MOV 15-5 | CC 18 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 2`. Technorganic, Climbing Plus, Specialist Operative, Terrain (Total); Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 19 | 0 | Adhesive Launcher Rifle, Flash Pulse, E/M Grenades, Stun Pistol, CCW | — |

### Moran, Maasai Hunter

**ID 421 · AVA 2 · SK** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Infiltration, Mimetism (-3), Minelayer, Forward Observer, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0.5 | Combi Rifle, Flash Pulse, D-Charges, CrazyKoala, Pistol, CCW; Camouflage (1 Use), Surprise Attack (-3) | — |
| 2 | 16 | 0.5 | Boarding Shotgun, Flash Pulse, CrazyKoala, Pistol, CCW; Camouflage (1 Use), Surprise Attack (-3) | — |
| 3 | 17 | 0.5 | Combi Rifle, Flash Pulse, D-Charges, CrazyKoala, Pistol, CCW; Repeater | — |
| 4 | 15 | 0.5 | Boarding Shotgun, Flash Pulse, CrazyKoala, Pistol, CCW; Repeater | — |

### Clockmakers

**ID 406 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 15 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 18 | 0 | Combi Rifle, D-Charges, Pistol, CCW | — |
| 2 | 19 | 0 | Same; Deployable Cover | — |
| 3 | 21 | 0 | Combi Rifle, D-Charges, Armed Turret (Combi Rifle), Pistol, CCW | — |

### Zondbots

**ID 425 · AVA 2 · REM** — `MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 1`. Peripheral (Servant), Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 3 | 0 | PARA CCW (-3); no Order contribution | — |

### Lobos, Correctional Response Group

**ID 1579 · AVA 4 · MI** — `MOV 10-10 | CC 19 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Biometric Visor, Deactivator, Berserk, Natural Born Warrior, Warhorse, Religious Troop, FT Master (Diablos).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 20 | 0 | Boarding Shotgun (+1B), Disco Baller, Breaker Pistol, PARA CCW (-9) | Correctional required-choice max 4; Deepspace max 4 |
| 2 | 22 | 0 | Boarding Shotgun (+1B), Adhesive Launcher Rifle, Disco Baller, Breaker Pistol, PARA CCW (-9) | same |
| 3 | 22 | 0 | Breaker Combi Rifle, Heavy Riotstopper, Disco Baller, Breaker Pistol, PARA CCW (-9); Specialist Operative | same |
| 4 | 24 | 0 | Breaker Combi Rifle, Light Flamethrower, Disco Baller, Breaker Pistol, PARA CCW (-9); Specialist Operative | same |
| 5 | 28 | 1 | Red Fury, Disco Baller, Breaker Pistol, PARA CCW (-9); NCO | same |

### Corregidor Bandits

**ID 400 · AVA 2 · SK** — `MOV 10-10 | CC 22 | BS 12 | PH 13 | WIP 12 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L2, Camouflage, Mimetism (-3), Surprise Attack (-3), Infiltration, Stealth, Terrain (Total), Bangbomb (+4); Irregular.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 3 | 23 | 0 | Light Shotgun, Adhesive Launcher Rifle, Boarding Pistol, DA CCW | — |
| 5 | 28 | 0.5 | Light Shotgun, Adhesive Launcher Rifle, D-Charges, Boarding Pistol, DA CCW; Hacking Device, Hacker | — |
| 6 | 26 | 0 | Light Shotgun, Adhesive Launcher Rifle, D-Charges, Boarding Pistol, DA CCW; Killer Hacking Device, Hacker | — |
| 7 | 25 | 0.5 | SMG, Shock Mine, Boarding Pistol, DA CCW; Deployable Repeater, Minelayer | — |
| 8 | 24 | 0 | Light Shotgun, Adhesive Launcher Rifle, Flash Pulse, Boarding Pistol, DA CCW; Forward Observer | — |

### Corregidor Jaguars

**ID 404 · AVA 5 · WB** — `MOV 10-10 | CC 22 | BS 11 | PH 13 | WIP 12 | ARM 1 | BTS 0 | W 1 | S 2`. Martial Arts L1, Courage, Dogged, Frenzy.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 10 | 0 | Chain Rifle, Smoke Grenades, Kobra Pistol, DA CCW | Correctional required-choice max 4 |
| 2 | 11 | 0 | Light Shotgun, Smoke Grenades, Kobra Pistol, E/M CCW | same |
| 3 | 11 | 0 | Adhesive Launcher Rifle, Panzerfaust, Smoke Grenades, Kobra Pistol, DA CCW | same |

### Coyotes, Recon and Maneuver Team

**ID 1896 · Coyote AVA 3 · MI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. MSV1, X-Visor, Forward Observer, Terrain (Total), Warhorse.

A BambaDroid can only be fielded if a Coyote is in the list; both must be in the same Combat Group, and BambaDroids cannot outnumber Coyotes.

#### Coyote loadouts

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 27 | 0 | Boarding Shotgun, Flash Pulse, D-Charges, Boarding Pistol, CCW; Forward Deployment (+10); BambaBot-1 | — |
| 2 | 27 | 0 | Same; BambaBot-2 | — |
| 3 | 33 | 0 | MULTI Marksman Rifle, D-Charges, Boarding Pistol, CCW; Forward Deployment (+10); BambaBot-1 | — |
| 4 | 33 | 0 | Same; BambaBot-2 | — |
| 5 | 28 | 0 | SMG, Flash Pulse, Boarding Pistol, CCW; Killer Hacking Device with Carbonite upgrade, Hacker, Forward Deployment (+10); BambaBot-1 | — |
| 6 | 28 | 0 | Same; BambaBot-2 | — |
| 7 | 19 | 0 | **COYOTE FTO**; Boarding Shotgun, Flash Pulse, D-Charges, Boarding Pistol, CCW | Surface required-choice max 2 |
| 8 | 26 | 0 | **COYOTE FTO**; MULTI Marksman Rifle, D-Charges, Boarding Pistol, CCW | same |
| 9 | 23 | 0 | **COYOTE FTO**; SMG, E/Mitter, D-Charges, Boarding Pistol, CCW; Killer Hacking Device with Carbonite upgrade, Hacker | same |

#### BambaDroid loadouts

**AVA 3 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. ECM: Hacker, 360º Visor, Remote Presence, Mimetism (-3), Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 0 | AP Marksman Rifle, Chain Rifle, Mine Dispenser (AP), Pistol, PARA CCW (-3) | Surface max 2; Surface Armored max 1 |
| 2 | 13 | 0 | Thunderbolt, Chain Rifle, Mine Dispenser (AP), Pistol, PARA CCW (-3) | same |
| 3 | 13 | 0 | Thunderbolt, Chain Rifle, Flash Pulse, D-Charges, Pistol, PARA CCW (-3); Deployable Repeater, Forward Observer | same |

BambaBot-1 and BambaBot-2 are Coyote-attached Peripheral profiles rather than independent roster entries.

### Daktaris

**ID 405 · AVA 2 · LI** — `MOV 10-10 | CC 14 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Doctor, MediKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 14 | 0 | Combi Rifle, Pistol, CCW | Surface Wildcard max 1; Deepspace Wildcard max 2 |

### Vertigo Zonds

**ID 410 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Remote Presence, Courage, Guided.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3) | — |

### Transductor Zonds

**ID 412 · AVA 2 · REM** — `MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Repeater, Remote Presence, Courage, Mimetism (-3).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) | — |

### TAG-Treiber, NMF TAG Squadrons Support Pilots

**ID 1853 · AVA 1 · LI** — `MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Specialist Operative, TAGCom.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 12 | 0 | **GECKO PILOT**; Combi Rifle, Assault Pistol (+1B), CCW; GizmoKit, Terrain (Zero-G) | Deepspace max 1 |
| 4 | 11 | 0 | **GATOR PILOT**; Boarding Shotgun, D-Charges, Kobra Pistol, PARA CCW (-6) | same |

### Wildcats, Polyvalent Tactical Unit

**ID 430 · AVA 5 · MI** — `MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 6 | W 1 | S 2`. MSV1, Courage, Number 2, Combat Instinct, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 21 | 0 | Combi Rifle, Light Flamethrower, D-Charges, Pistol, CCW | Surface required-choice max 5; Gecko Surface max 1; Surface Armored max 1; Deepspace required-choice max 5; Deepspace Armored max 1 |
| 3 | 21 | 1.5 | Heavy Rocket Launcher, Light Shotgun, Pistol, CCW | same |
| 4 | 27 | 0.5 | Combi Rifle, Light Flamethrower, D-Charges, Pistol, CCW; Hacking Device with Zero Pain upgrade, Deployable Repeater, Hacker | same |
| 5 | 26 | 0 | Combi Rifle, Light Flamethrower, Jammer, D-Charges, Pistol, CCW; Killer Hacking Device, Hacker | same |
| 6 | 25 | 0 | Combi Rifle, Light Flamethrower, D-Charges, Pistol, CCW; Deactivator, GizmoKit, Engineer | same |
| 7 | 28 | 1.5 | Spitfire, Pistol, CCW; NCO | same |
| 8 | 25 | 0 | Combi Rifle, Light Flamethrower, D-Charges, Pistol, CCW; Lieutenant (+1 Order) | same |
| 10 | 22 | 0 | Boarding Shotgun, Flammenspeer, D-Charges, Pistol, CCW; Deactivator, GizmoKit, Engineer | same |

### Mobile Brigada

**ID 382 · AVA 6 · HI** — `MOV 15-5 | CC 18 | BS 13 | PH 13 | WIP 13 | ARM 5 | BTS 3 | W 2 | S 2`. 360º Visor, Courage, Jump (+7.5).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 33 | 0 | MULTI Rifle, Boarding Pistol (+1B), CCW; TinBot: Firewall (-6) | Surface required-choice max 5; Deepspace required-choice max 5 |
| 2 | 38 | 1.5 | HMG, Boarding Pistol (+1B), CCW | same |
| 3 | 27 | 0 | Boarding Shotgun, Boarding Pistol (+1B), CCW | same |
| 5 | 35 | 1.5 | Missile Launcher, Boarding Pistol (+1B), CCW | same |
| 9 | 36 | 0.5 | Combi Rifle, D-Charges, Boarding Pistol (+1B), CCW; Hacking Device, TinBot: Firewall (-6), Hacker | same |
| 10 | 33 | 0 | MULTI Rifle, Boarding Pistol (+1B), CCW; TinBot: Firewall (-6), Lieutenant | same |
| 11 | 27 | 0 | Boarding Shotgun, Boarding Pistol (+1B), CCW; Lieutenant | same |
| 12 | 38 | 1 | HMG, Boarding Pistol (+1B), CCW; Lieutenant | same |

### Sombras, Forward Interdiction Team

**ID 1542 · AVA 2 · MI** — `MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. Camouflage, Mimetism (-3), Surprise Attack (-3), Forward Deployment (+20), No Wound Incapacitation, Stealth, Climbing Plus, Terrain (Zero-G).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 36 | 1 | Red Fury, Boarding Pistol, CCW | — |
| 2 | 40 | 0.5 | MULTI Rifle, Light Shotgun, Boarding Pistol, CCW; Hacking Device with Carbonite upgrade, Hacker | — |
| 3 | 33 | 0 | AP SMG, D-Charges, AP Mine, Boarding Pistol, CCW; Killer Hacking Device, Hacker | — |
| 4 | 36 | 0 | MULTI Rifle, Light Shotgun, D-Charges, Boarding Pistol, CCW; Specialist Operative | — |
| 5 | 29 | 0 | AP SMG, Flash Pulse, D-Charges, AP Mine, Boarding Pistol, CCW; Forward Observer | — |

### Shifta Insertion Group

**ID 1902 · AVA 2 · LI** — `MOV 10-10 | CC 16 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Triangulated Fire, Strategic Deployment, Specialist Operative, Stealth, Terrain (Total).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 2 | 21 | 0 | Light Shotgun (+1B), E/Marat, Flash Pulse, Disco Baller, Breaker Pistol, CCW; Chain of Command | Surface Wildcard max 2 |
| 3 | 17 | 0 | SMG, E/Marat, Flash Pulse, E/M Mine, Breaker Pistol, CCW; Minelayer | same |
| 4 | 22 | 0 | Thunderbolt (+1B), E/M Mine, Breaker Pistol, CCW; Minelayer | same |
| 5 | 21 | 0 | Thunderbolt (+1B), Breaker Pistol, CCW; MediKit, Paramedic | same |

### Territorials, Territorial Domination Unit

**ID 1893 · AVA 3 · MI** — `MOV 10-10 | CC 14 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Combat Instinct, Marksmanship, Terrain (Total), Tactical Awareness. All profiles provide Regular + Tactical Awareness Orders.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | AP SMG, E/Mitter, Panzerfaust, D-Charges, AP Heavy Pistol, CCW; Deactivator, GizmoKit, Engineer | Surface required-choice max 3 |
| 2 | 26 | 0 | Boarding Shotgun (+1B), Panzerfaust, D-Charges, AP Heavy Pistol, CCW; GizmoKit, Specialist Operative | same |
| 3 | 32 | 1.5 | AP Red Fury, D-Charges, AP Heavy Pistol, CCW; Specialist Operative | same |
| 4 | 29 | 0 | AP Marksman Rifle, AP Heavy Pistol, CCW; X-Visor | same |
| 5 | 32 | 1.5 | AP Red Fury, D-Charges, AP Heavy Pistol, CCW; Lieutenant, Specialist Operative | same |
| 6 | 28 | 0 | As Opt 1; Lieutenant, Engineer | same |

### McMurrough, Mercenary Dog-Warrior

**ID 283 · AVA 1 · WB** — `MOV 15-10 | CC 23 | BS 11 | PH 16 | WIP 14 | ARM 4 | BTS 3 | W 2 | S 6`. Martial Arts L2, Berserk, Courage, Dodge (+5), Immunity (ARM), No Cover, Super-Jump, Dogged; Irregular + Impetuous.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | Chain Rifle (+1B), Grenades, Smoke Grenades, AP + DA CCW | — |

### Stempler Zonds

**ID 408 · AVA 1 · REM** — `MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 3`. Deactivator, Repeater, Remote Presence, Triangulated Fire, Courage, Forward Observer, Sensor, Climbing Plus.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 15 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3) | Surface Wildcard max 1; Deepspace Wildcard max 1 |
| 2 | 18 | 0 | Same; Tactical Awareness | same |
| 3 | 17 | 0 | **STEMPLER ZOND FTO**; same weapons; Super-Jump | same; chart itself does not restrict wildcard access to FTO |
| 4 | 22 | 0 | Thunderbolt (+1B), Flash Pulse, PARA CCW (-3); BS 12, Tactical Awareness | same |

### Vostok Sputniks

**ID 1544 · AVA 2 · REM** — `MOV 15-10 | CC 14 | BS 12 | PH 10 | WIP 13 | ARM 3 | BTS 6 | W 2 | S 4`. Remote Presence, Courage, Mimetism (-6), Climbing Plus, Immunity (AP).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 4 | 38 | 0 | Mk12, Light Shotgun, PARA CCW (-3); Repeater | — |
| 5 | 35 | 0 | **VOSTOK FTO**; Mk12, Light Shotgun, PARA CCW (-3) | Surface Wildcard max 1; Deepspace Wildcard max 1 |
| 6 | 37 | 1 | Spitfire, PARA CCW (-3); Repeater | — |
| 7 | 34 | 1 | **VOSTOK FTO**; Spitfire, PARA CCW (-3) | Surface Wildcard max 1; Deepspace Wildcard max 1 |

### Alguacil Vortex Lupe Balboa

**ID 433 · AVA 1 · LI** — `MOV 10-10 | CC 14 | BS 12 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Mimetism (-3), Immunity (Shock).

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 23 | 0 | AP SMG, E/Mitter, Panzerfaust, Smoke Grenades, Boarding Pistol, CCW; Chain of Command | Surface Wildcard max 1; Deepspace Wildcard max 1 |
| 2 | 19 | 0 | Same weapons; Specialist Operative | same |

### Gator Squadron

**ID 1580 · AVA 2 · TAG** — `MOV 15-10 | CC 21 | BS 14 | PH 15 | WIP 13 | ARM 8 | BTS 6 | W 3 | S 7`. ECM: Guided, ECM: Hacker, Tactical Awareness, NCO. Includes a RobbyBot attendant.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 73 | 1.5 | MULTI HMG, Chain Rifle (+1B), Mine Dispenser, E/M CCW | Deepspace Armored required-choice max 2 |

### Carlota Kowalsky, Tomcats Sergeant

**ID 427 · AVA 1 · LI** — `MOV 10-10 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 0 | W 1 | S 2`. Engineer, Parachutist (Deployment Zone), Climbing Plus, Terrain (Zero-G), Deactivator, GizmoKit.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 28 | 0 | Breaker Combi Rifle, Light Flamethrower, Adhesive Launcher Rifle, D-Charges, Pistol, CCW | — |
| 2 | 32 | 0 | Same; includes Moriarty the Zondcat | — |

### Iguana Squadron

**ID 383 · AVA 2 · TAG** — full TAG `MOV 15-10 | CC 17 | BS 14 | PH 16 | WIP 13 | ARM 6 | BTS 6 | W 4 | S 7`. ECM: Guided, ECM: Hacker, Repeater, Tactical Awareness, Transmutation (Escape System), No Wound Incapacitation. Transmutes into an Iguana Operator.

| Opt | Pts | SWC | Loadout / differences | FT |
|---:|---:|---:|---|---|
| 1 | 64 | 1.5 | AP HMG, Heavy Flamethrower (+1B), Mine Dispenser, CCW | Surface Armored required-choice max 2 |
| 2 | 68 | 1.5 | AP HMG, Heavy Flamethrower (+1B), CCW | same |

## Canonical Fireteam chart

**Source of truth — November 25, 2026:** [Army revision 7.26329.479](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/corregidor/7.26329.479.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Corregidor Surface Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ALGUACIL | 0 | 5 | * | (Corregidor) | `corregidor-alguaciles` |
| WILDCAT | 0 | 5 | * | (Corregidor) | `wildcats` |
| MOBILE BRIGADA | 0 | 5 | * | (Corregidor) | `mobile-brigada` |
| TERRITORIAL | 0 | 3 | * | (Corregidor) | `territorials-territorial-domination-unit` |
| COYOTE | 0 | 2 | * | FTO (Corregidor) | `coyotes` |
| BAMBADROID | 0 | 2 | — | (Corregidor) | `coyotes` |
| VORTEX | 0 | 1 | — | Spec-Ops | `vortex-spec-ops` |

### Geckos Surface Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GECKO | 1 | 3 | — | — | `gecko-squad` |
| WILDCAT | 0 | 1 | — | — | `wildcats` |

### Surface Armored Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| IGUANA | 0 | 2 | * | — | `iguana-squadron` |
| WILDCAT | 0 | 1 | — | — | `wildcats` |
| BAMBADROID | 0 | 1 | — | — | `coyotes-recon-and-maneuver-team` |

### Wildcards Surface

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| VOSTOK | 0 | 1 | — | FTO | `vostok-sputniks` |
| DAKTARI | 0 | 1 | — | — | `daktaris` |
| STEMPLER ZOND | 0 | 1 | — | — | `stempler-zonds` |
| SHIFTA | 0 | 2 | — | — | `shifta-insertion-group` |
| SEÑOR MASSACRE | 0 | 1 | — | (Correccional) | `senor-massacre` |
| VALERYA GROMOZ | 0 | 1 | — | — | `valerya-gromoz-mercenary-hacker` |
| LUPE BALBOA | 0 | 1 | — | (Corregidor) | `alguacil-vortex-lupe-balboa` |
| JAZZ | 0 | 1 | — | FTO | `jazz-and-billie-tactical-hacking-team` |

### Correctional Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| LOBO | 0 | 4 | * | (Correctional) | `lobos-correctional-response-group` |
| DIABLO | 0 | 4 | * | (Correctional) | `the-diablos-of-d-block` |
| JAGUAR | 0 | 4 | * | (Correccional) | `corregidor-jaguars` |

### Corregidor Deepspace Fireteams — HARIS / CORE / DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ALGUACIL | 0 | 5 | * | (Corregidor) | `corregidor-alguaciles` |
| WILDCAT | 0 | 5 | * | (Corregidor) | `wildcats` |
| MOBILE BRIGADA | 0 | 5 | * | (Corregidor) | `mobile-brigada` |
| EVADER | 0 | 3 | * | (Corregidor) | `evaders-eva-tactical-group` |
| LOBO | 0 | 4 | — | (Corregidor) | `lobos-correctional-response-group` |
| TAG-TREIBER | 0 | 1 | — | — | `tag-treiber-nmf-tag-squadrons-support-pilots` |
| VORTEX | 0 | 1 | — | Spec-Ops | `vortex-spec-ops` |

### Geckos Deepspace Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GECKO | 1 | 3 | — | — | `gecko-squad` |
| EVADER | 0 | 1 | — | (Geckos) | `evaders-eva-tactical-group` |

### Deepspace  Armored Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| GATOR | 0 | 2 | * | — | `gator-squadron` |
| GECKO | 0 | 1 | — | — | `gecko-squad` |
| WILDCAT | 0 | 1 | — | — | `wildcats` |

### Wildcards Deepspace

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| VOSTOK | 0 | 1 | — | FTO | `vostok-sputniks` |
| DAKTARI | 0 | 2 | — | — | `daktaris` |
| STEMPLER ZOND | 0 | 1 | — | — | `stempler-zonds` |
| SEÑOR MASSACRE | 0 | 1 | — | (Correccional) | `senor-massacre` |
| VALERYA GROMOZ | 0 | 1 | — | — | `valerya-gromoz-mercenary-hacker` |
| LUPE BALBOA | 0 | 1 | — | (Corregidor) | `alguacil-vortex-lupe-balboa` |
| JAZZ | 0 | 1 | — | FTO | `jazz-and-billie-tactical-hacking-team` |

## Reverse Fireteam index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| ALGUACIL VORTEX LUPE BALBOA | 433 | Wildcards Surface: 0–1; LUPE BALBOA (Corregidor)<br>Wildcards Deepspace: 0–1; LUPE BALBOA (Corregidor) |
| CORREGIDOR ALGUACILES | 296 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–5 *; ALGUACIL (Corregidor)<br>Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–5 *; ALGUACIL (Corregidor) |
| CORREGIDOR JAGUARS | 404 | Correctional Fireteams (DUO/ HARIS/ CORE): 0–4 *; JAGUAR (Correccional) |
| Coyotes, Recon and Maneuver Team | 1896 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–2 *; COYOTE FTO (Corregidor)<br>Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–2; BAMBADROID (Corregidor) |
| coyotes-recon-and-maneuver-team | — | Surface Armored Fireteams (DUO): 0–1; BAMBADROID |
| DAKTARIS (Daks, Campaign Doctors) | 405 | Wildcards Surface: 0–1; DAKTARI<br>Wildcards Deepspace: 0–2; DAKTARI |
| EVADERS, EVA Tactical Group | 1543 | Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–3 *; EVADER (Corregidor)<br>Geckos Deepspace Fireteams (DUO/ HARIS): 0–1; EVADER (Geckos) |
| 'GATOR' SQUADRON | 1580 | Deepspace  Armored Fireteams (DUO): 0–2 *; GATOR |
| 'GECKO' SQUADRON | 432 | Geckos Surface Fireteams (DUO/ HARIS): 1–3; GECKO<br>Geckos Deepspace Fireteams (DUO/ HARIS): 1–3; GECKO<br>Deepspace  Armored Fireteams (DUO): 0–1; GECKO |
| 'IGUANA' SQUADRON | 383 | Surface Armored Fireteams (DUO): 0–2 *; IGUANA |
| JAZZ & BILLIE, Tactical Hacking Team | 1551 | Wildcards Surface: 0–1; JAZZ FTO<br>Wildcards Deepspace: 0–1; JAZZ FTO |
| LOBOS, Correctional Response Group | 1579 | Correctional Fireteams (DUO/ HARIS/ CORE): 0–4 *; LOBO (Correctional)<br>Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–4; LOBO (Corregidor) |
| MOBILE BRIGADA | 382 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–5 *; MOBILE BRIGADA (Corregidor)<br>Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–5 *; MOBILE BRIGADA (Corregidor) |
| SEÑOR MASSACRE | 462 | Wildcards Surface: 0–1; SEÑOR MASSACRE (Correccional)<br>Wildcards Deepspace: 0–1; SEÑOR MASSACRE (Correccional) |
| Shifta Insertion Group | 1902 | Wildcards Surface: 0–2; SHIFTA |
| STEMPLER ZONDS | 408 | Wildcards Surface: 0–1; STEMPLER ZOND<br>Wildcards Deepspace: 0–1; STEMPLER ZOND |
| TAG-TREIBER, NMF TAG Squadrons Support Pilots | 1853 | Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–1; TAG-TREIBER |
| Territorials, Territorial Domination Unit | 1893 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–3 *; TERRITORIAL (Corregidor) |
| The DIABLOS of D-Block | 1578 | Correctional Fireteams (DUO/ HARIS/ CORE): 0–4 *; DIABLO (Correctional) |
| VALERYA GROMOZ, Mercenary Hacker | 464 | Wildcards Surface: 0–1; VALERYA GROMOZ<br>Wildcards Deepspace: 0–1; VALERYA GROMOZ |
| VORTEX SPEC-OPS | 1917 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–1; VORTEX Spec-Ops<br>Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–1; VORTEX Spec-Ops |
| VOSTOK Sputniks | 1544 | Wildcards Surface: 0–1; VOSTOK FTO<br>Wildcards Deepspace: 0–1; VOSTOK FTO |
| WILDCATS, Polyvalent Tactical Unit | 430 | Corregidor Surface Fireteams (HARIS/ CORE/ DUO): 0–5 *; WILDCAT (Corregidor)<br>Geckos Surface Fireteams (DUO/ HARIS): 0–1; WILDCAT<br>Surface Armored Fireteams (DUO): 0–1; WILDCAT<br>Corregidor Deepspace Fireteams (HARIS/ CORE/ DUO): 0–5 *; WILDCAT (Corregidor)<br>Deepspace  Armored Fireteams (DUO): 0–1; WILDCAT |

## Reinforcement linkage

The pinned Corregidor Army data links Reinforcement roster **599**. This reference deliberately keeps Reinforcement roster entries and Reinforcement-specific Fireteams separate from the standard Corregidor chart.

## Source pinning

- Army source version: `7.26246.158`
- Army backup commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b`
- Corregidor source blob: `c8f7d9ced663b907e61e35694d7207b78b7c9d77`
- InfinityDB semantics commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`
- Rules baseline: N5.3 + N5 FAQ v0.1
- Verified: 2026-10-15

**Tactical and purchasing analysis:** [Corregidor faction notes](../../notes/factions/corregidor.md). This reference remains the source of truth for current rosters, profiles, Fireteams and provenance.
