---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 909
sectorial_slug: white-company
sectorial_name: White Company
parent_faction: Non-Aligned Armies (NA2)
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-16
coverage: "Complete current White Company main roster, standard profile/loadout digest and AVA, current Fireteam chart and reverse access index, optional Spec-Ops/Team-Ops boundary, linked Reinforcements boundary, and source-normalization/validation notes."
---

# White Company — N5.3 sectorial reference

## November 2026 Army profile update

**Precedence:** These corrections supersede conflicting archived profile rows. The original source pin is retained for unchanged fields; Fireteam charts and roster indexes have not been fully reconciled, so this reference is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25, 2026; Army backup `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.480`.




**December 4, 2026 — support troops:** User-supplied WhiteCo Army screenshots verify Zhanshi Yīshēng and Mech-Engineer; the profile sections below include full shared stats/equipment. Mech-Engineer option 3 replaces D-Charges with Armed Turret, rather than retaining D-Charges. The broader roster remains partial.

**December 4, 2026 — Varangian Guard:** User-supplied WhiteCo Army screenshot confirms Regular (not Irregular), Impetuous, AVA 2, shared attributes and skills, and all four 12–13pt options. This supersedes earlier Irregular references.

**December 4, 2026 — Guiláng:** User-supplied Army screenshot and November pinned Army JSON confirm all six options, shared statline and equipment; restored Dodge (+1"), Surprise Attack (-3), Terrain (Total), and melee loadouts. Points, SWC and AVA unchanged.

**December 4, 2026 — Liang Kai:** User-supplied WhiteCo Army screenshot confirms the full statline, Regular/Impetuous characteristics, FT Master (Shaolin), Limited Cover, Dodge modifiers and EXP CC Weapon (PS=4). Points, SWC, AVA and pinned Wildcard access unchanged.

## Overview and provenance

Repository-native reference for **White Company** (Army sectorial ID `909`), part of the Non-Aligned Armies (NA2). It is intended to answer roster, profile, AVA, points/SWC, Lieutenant, specialist, hacking/network, deployment and Fireteam questions without reopening Army.

Sources used:

- Corvus Belli Army-derived revision `7.26246.159` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b` (`army: N5.3 + ITS18`, 2026-09-03).
- Versioned source: `n5/white-company/7.26246.159.json`, blob `14c4655e63867b9ffb3cc2c12f4ad1323f2ad338`.
- Aggregate source: `n5/white-company/white-company.json`, blob `0ceb4f53f65a64a7da5e77496ce15b1fc3effa4a` at the pinned source commit.
- InfinityDB normalization/semantics: commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers **44 standard White Company roster entries** explicitly assigned to faction `909` by the current Army source.
- `Rumbler Spec-Ops` (ID `1925`) and `NA2 Team-Ops` (ID `1939`) are optional-mode entries and are kept separate from the standard roster.
- Generic Soldiers-of-Fortune / mercenary-catalogue objects with an empty `factions` array are excluded; explicit White Company mercenary/guest entries are retained.
- Linked Reinforcement army ID: **999**. Main and Reinforcement rosters remain separate.
- Army raw Fireteam `DUO: 256` is the source sentinel for effectively unlimited Duo formations, not a literal limit of 256.
- Disabled subordinate forms/peripherals such as Auxbots, Shàngdiào, Bâtard, Anaconda Operator, TurtleMek and Cordelia-as-an-included-form are not counted as independent roster entries.
- `FTO` labels do not independently grant Fireteam access. The current `CLIPPER DRONBOT FTO` profile has no corresponding White Company Fireteam-chart row and is not a Wildcard.
- The current source contains **no top-level relation records** for White Company.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | White Company |
| Parent faction | Non-Aligned Armies (NA2) |
| Army ID | `909` |
| Army slug | `white-company` |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard Main roster entries | 44 |
| Optional-mode entries | Rumbler Spec-Ops; NA2 Team-Ops |
| Reinforcement roster | Army ID `999` |
| Core | up to 1 |
| Haris | up to 1 |
| Duo | unlimited/source `256` sentinel |
| Fireteam families | Fusiliers; K2; White Company; Chaksa Longarms; Varangian Guards; Anaconda |
| Explicit Wildcards | Hǎidào; Hawkwood; Liang Kai; Shona Carano; Emily Handelman; Hannibal; Valkyrie; Laxmee; Señor Massacre |

## Fireteam chart limits and sectorial-level restrictions

Current army-wide limits: **Core 1; Haris 1; Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Unit roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit ID | Unit | AVA | Notes |
|---:|---|---:|---|
| 950 | Danavas Hackers | 1 | HD+; Pitcher |
| 18 | Clipper Dronbot | 2 | Guided ML option; FTO-labelled option has no current FT access |
| 1485 | Karhu Special Group | 5 | K2 member; NCO; MSV1 |
| 137 | Zhanshi Yīshēng | 1 | Doctor |
| 36 | Peacemaker Armbots | 2 | Repeater; FD +20; Auxbot options |
| 1500 | Liang Kai | 1 | Explicit Wildcard; CC/assault; FT Master (Shaolin) |
| 35 | Bulleteer Armbots | 2 | Repeater; Mimetism (-6) |
| 5 | ORC Troops | 5 | White Company FT member; LT/HD options |
| 17 | Sierra Dronbot | 2 | Total Reaction |
| 1344 | Laxmee | 1 | HD+; Pitcher; explicit Wildcard |
| 161 | Yáozăo | 2 | Servant peripheral |
| 1751 | Blade-Ops | 1 | TacAware; profiles 1–2 are White Company FTO |
| 1 | Fusiliers | Total | Fusilier FT anchor; LT/HD/FO options |
| 19 | Fugazi Dronbot | 3 | Repeater; Flash Pulse |
| 138 | Mech-Engineer | 1 | Engineer |
| 1310 | Chaksa Longarms | 3 | Native Duo/Haris |
| 38 | Mulebots | 2 | Baggage; EVO/TR options |
| 134 | Guiláng Skirmishers | 2 | Camo/Infiltration; HD/FO/LT options |
| 133 | Gūijiă Squadrons | 1 | TAG; TacAware; LT option |
| 1153 | Carmen Johns & Bâtard | 1 | Irregular/Impetuous biker; smoke |
| 462 | Señor Massacre | 1 | Explicit Wildcard; Eclipse |
| 1556 | John Hawkwood | 1 | Explicit Wildcard `(Fusiliers)`; LT/CoC options |
| 1494 | Jujak Regiment | 4 | White Company FT member; LT/Engineer options |
| 122 | CSU | 2 | Fusilier FT member; specialist option |
| 1750 | Blockers | 1 | Fusilier FT member; Sensor/HD/Pitcher options |
| 16 | Pathfinder Dronbot | 2 | FO/Sensor; TacAware option |
| 1502 | Kunai Solutions Ninjas | 2 | Hidden Deployment; long-range attack/ARO |
| 1246 | Hǎidào Special Support Group | 3 | Explicit Wildcard; KHD/Engineer/CoC/MSV2 options |
| 1484 | Nøkken | 2 | FD +20; Mimetism (-6); HD/KHD/FO options |
| 338 | Kaplan Tactical Services | 5 | K2 and Anaconda FT member; specialists |
| 300 | Anaconda | 2 | TAG; TacAware; native Duo with Kaplan access |
| 50 | Warcor | 1 | Irregular |
| 380 | Scarface & Cordelia | 1 | Combined TAG + Engineer selection |
| 1343 | Valkyrie | 1 | Explicit Wildcard `(ORCs)`; CC |
| 1482 | Wild Bill | 1 | K2 member |
| 126 | Tiger Soldiers | 2 | Combat Jump/Parachutist |
| 1461 | Varangian Guard | 2 | Regular/Impetuous; native Duo; smoke/CC |
| 3 | Nisses | 2 | White Company FT member; MSV2 |
| 1505 | Shona Carano | 1 | Explicit Wildcard `(Varangian)`; CC |
| 1570 | Beasthunters Free Guild | 2 | Profile 1 K2 FTO; profiles 2–3 camo/FD |
| 956 | Cube Jäger | 1 | Airborne Paramedic |
| 1345 | Hannibal | 1 | Explicit Wildcard `(Orcs)`; TacAware/Counterintelligence/Sensor; LT options |
| 1538 | Táowù | 1 | Fusilier FT member; Holomask/Counterintelligence/CoC option |
| 1072 | Emily Handelman | 1 | Explicit Wildcard `(Fusiliers)`; FO/CoC option |

## Current profile/loadout digest

Profile IDs are source option IDs. This is a compact list-building digest; the pinned Army JSON remains authoritative for full stat blocks and weapon traits.

### Danavas Hackers — ID 950, AVA 1
- `2` — **22 / 0.5**: Combi Rifle, Pitcher, Breaker Pistol; Hacking Device Plus with upgraded Oblivion.

### Clipper Dronbot — ID 18, AVA 2
- `1` — **16 / 1.5**: Missile Launcher; Guided.
- `5` — **19 / 1.5**: Missile Launcher; profile name `CLIPPER DRONBOT FTO`, but **no current White Company Fireteam access**.

### Karhu Special Group — ID 1485, AVA 5
**Attributes:** MI, Regular, MOV 6-2 in (15-5 cm), CC 14, BS 13, PH 11, WIP 12, ARM 2, BTS 3, VITA 1, S 2.
**Common equipment/skills:** Multispectral Visor L1; Climbing Plus, Courage, Mimetism (-3), NCO, Terrain (Total). Native K2 member, maximum two per Fireteam; not a Wildcard or Counts-as Kaplan.
- `1` — **22 / 0**: MULTI Rifle, Blitzen, AP Mine; Pistol, CC Weapon.
- `2` — **22 / 0**: MULTI Rifle, E/Marat, AP Mine; Pistol, CC Weapon.
- `3` — **34 / 1.5**: Feuerbach (+1B), AP Mine; Pistol, CC Weapon.
- `4` — **25 / 0**: MULTI Rifle, Blitzen, D-Charges, GizmoKit; Engineer, Deactivator; Pistol, CC Weapon.
- `5` — **24 / 0**: MULTI Rifle, Blitzen, AP Mine, MediKit; Paramedic; Pistol, CC Weapon.

Verified against user-supplied WhiteCo Army profile and K2 Fireteam chart screenshot, 2026-12-04.

### Zhanshi Yīshēng — ID 137, AVA 1
**Attributes:** LI, Regular, MOV 4-4 in (10-10 cm), CC 15, BS 11, PH 10, WIP 13, ARM 1, BTS 0, VITA 1, S 2.
**Common equipment/skills:** MediKit; Doctor. No WhiteCo Fireteam access.
- `1` — **14 / 0**: Combi Rifle; Pistol, CC Weapon.

Verified against user-supplied WhiteCo Army profile screenshot, 2026-12-04.

### Peacemaker Armbots — ID 36, AVA 2
Repeater, FD +20, Mimetism (-3); Auxbots are included subordinate forms.
- `1` — **23 / 0**: Heavy Shotgun, Pulzar + Auxbot.
- `3` — **24 / 0.5**: Heavy Shotgun, Pulzar + alternate/minelayer Auxbot package.
- `4` — **23 / 0**: Boarding Shotgun, Pulzar; BS Attack (+1B), no Auxbot.
- `5` — **27 / 0**: Boarding Shotgun, Pulzar; BS Attack (+1B) + Auxbot.

### Liang Kai — ID 1500, AVA 1
**Attributes:** WB, Regular, MOV 4-4 in, CC 23, BS 11, PH 13, WIP 14, ARM 1, BTS 0, VITA 1, S 2.
**Common skills:** Berserk, Dodge (+1"), Dodge (+3), Forward Deployment (+4"), FT Master (Shaolin), Impetuous, Limited Cover, Martial Arts L4, Mimetism (-3), No Wound Incapacitation, Religious Troop, Stealth, Super-Jump.
- Sole profile — **21 / 0**: Chain Rifle, Light Shotgun, Flash Pulse, Pistol, EXP CC Weapon (PS=4).

Full profile verified against user-supplied WhiteCo Army screenshot, 2026-12-04. Explicit Wildcard, max 1, no Counts-as designation per the pinned Fireteam chart. FT Master (Shaolin) is a skill, not an additional Fireteam permission. No native Shaolin row exists in WhiteCo; the ordinary FT Master effects still apply to legal Fireteams. See [FT Master](https://infinitythewiki.com/FT_Master).

### Bulleteer Armbots — ID 35, AVA 2
Repeater, Mimetism (-6).
- `1` — **19 / 0**: Heavy Shotgun (+1B).
- `2` — **22 / 1**: Spitfire.

### ORC Troops — ID 5, AVA 5
- `1` — **28 / 0**: MULTI Rifle.
- `2` — **29 / 0**: MULTI Rifle; TinBot Firewall (-3).
- `3` — **34 / 1.5**: HMG.
- `4` — **26 / 0**: Boarding Shotgun (+1B).
- `6` — **33 / 0.5**: MULTI Rifle; Hacking Device.
- `7` — **28 / 0**: MULTI Rifle; Lieutenant.
- `8` — **34 / 1**: HMG; Lieutenant.
- `10` — **35 / 1.5**: Feuerbach.
- `11` — **27 / 0**: Boarding Shotgun (+1B); TinBot Firewall (-3).

### Sierra Dronbot — ID 17, AVA 2
Total Reaction, 360º Visor.
- `1` — **23 / 1**: HMG.
- `2` — **18 / 0**: Thunderbolt (+1B).

### Laxmee — ID 1344, AVA 1
- **24 / 0.5**: SMG, Pitcher, Cybermine, D-Charges; Hacking Device Plus with Fairy Dust upgrade; Mimetism (-3), Minelayer. Explicit Wildcard.

### Yáozăo — ID 161, AVA 2
- **3 / 0**: Servant peripheral.

### Blade-Ops — ID 1751, AVA 1
All profiles have Tactical Awareness, Mimetism (-3), Stealth and BS Attack (SR-1).
- `1` — **20 / 0**: `BLADE FTO`; Boarding Shotgun, D-Charges, Silenced Pistol.
- `2` — **23 / 0**: `BLADE FTO`; AP SMG, D-Charges, Silenced Pistol; Engineer.
- `3` — **30 / 0**: `BLADE`; AP SMG, E/Mitter, D-Charges; Engineer, FD +20, Decoy.
- `4` — **30 / 0**: `BLADE`; AP SMG, E/Mitter, D-Charges; Engineer, Parachutist, Decoy.
Only profiles **1–2** match the White Company Fireteam row.

**November 2026 correction:** Only the FD (+20) Engineer and Parachutist Engineer gain Surprise Attack (-3); FTO profiles unchanged.

### Fusiliers — ID 1, AVA Total
- `1` — **10 / 0**: Combi Rifle.
- `2` — **18 / 1**: HMG.
- `4` — **15 / 1.5**: Missile Launcher.
- `5` — **16 / 1**: MULTI Sniper Rifle.
- `6` — **15 / 0.5**: Combi Rifle; Hacking Device.
- `8` — **12 / 0**: Combi Rifle, Flash Pulse; Forward Observer, Deployable Repeater.
- `9` — **12 / 0**: Combi Rifle; Paramedic.
- `10` — **10 / 0**: Combi Rifle; Lieutenant.

### Fugazi Dronbot — ID 19, AVA 3
- **7 / 0**: Flash Pulse; Repeater, Mimetism (-3).

### Mech-Engineer — ID 138, AVA 1
**Attributes:** LI, Regular, MOV 4-4 in (10-10 cm), CC 15, BS 11, PH 10, WIP 13, ARM 1, BTS 0, VITA 1, S 2.
**Common equipment/skills:** Deactivator, GizmoKit; Engineer. No WhiteCo Fireteam access.
- `1` — **14 / 0**: Combi Rifle, D-Charges; Pistol, CC Weapon.
- `2` — **15 / 0**: Combi Rifle, D-Charges; Deployable Cover; Pistol, CC Weapon.
- `3` — **17 / 0**: Combi Rifle, Armed Turret (Combi Rifle); Pistol, CC Weapon. **No D-Charges.**

Verified against user-supplied WhiteCo Army profile screenshot, 2026-12-04, consistent with Army revision `7.26329.480`.

### Chaksa Longarms — ID 1310, AVA 3
**Attributes:** MI, Regular, MOV 4-4 in (10-10 cm), CC 17, BS 12, PH 12, WIP 12, ARM 3, BTS 3, VITA 1, S 2.
**Common skills:** BS Attack (SR-1), Immunity (BTS), Religious Troop, Sixth Sense, Terrain (Total), Vulnerability (Viral). All profiles have Pistol and CC Weapon. Native Chaksa Longarms Duo/Haris.
- `1` — **21 / 0**: Combi Rifle, Pulzar (+1B), E/M Grenades.
- `2` — **29 / 1.5**: Portable Autocannon, Pulzar.
- `3` — **24 / 1.5**: Missile Launcher, Pulzar.
- `4` — **25 / 0**: Mk12, Pulzar, AP Mine.

Verified against user-supplied WhiteCo Army screenshot, 2026-12-04, and [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/white-company/7.26329.480.json), unit 1310.

### Mulebots — ID 38, AVA 2
Baggage, Remote Presence.
- `1` — **8 / 0**: Deactivator, Repeater.
- `2` — **14 / 0.5**: EVO Hacking Device.
- `3` — **17 / 0**: Combi Rifle, Repeater; Total Reaction.

### Guiláng Skirmishers — ID 134, AVA 2
Regular Skirmisher; MOV 4-4, CC15, BS11, PH12, WIP14, ARM1, BTS0, VITA1, S2. Equipment: Multispectral Visor L1. Shared skills: Camouflage, Dodge (+1"), Infiltration, Mimetism (-3), Stealth, Surprise Attack (-3), Terrain (Total).
- `2` — **23 / 0**: Boarding Shotgun, Shock Mine, D-Charges; Pistol, Pistol, CC Weapon.
- `3` — **28 / 1.5**: MULTI Sniper Rifle, Shock Mine, D-Charges; Pistol, CC Weapon.
- `4` — **31 / 0.5**: Combi Rifle, Shock Mine, D-Charges; Pistol, CC Weapon; Hacking Device.
- `5` — **25 / 0.5**: Boarding Shotgun, Shock Mine, D-Charges; Pistol, CC Weapon; Deployable Repeater, Minelayer.
- `6` — **27 / 0**: Combi Rifle, Flash Pulse, Shock Mine, D-Charges; Pistol, CC Weapon; Forward Observer.
- `7` — **23 / 1**: Boarding Shotgun, Shock Mine, D-Charges; Pistol, CC Weapon; Lieutenant.

Verified against user-supplied WhiteCo Army screenshot (December 4, 2026) and November pinned Army JSON (unit 134, profile group 1).

### Gūijiă Squadrons — ID 133, AVA 1
TAG with Tactical Awareness, Super-Jump and ECM: Guided.
- `1` — **77 / 1.5**: MULTI HMG, Heavy Flamethrower, DA CCW.
- `2` — **77 / 2**: same; Lieutenant.
Includes disabled Shàngdiào ancillary form; it is not an independent roster entry.

### Carmen Johns & Bâtard — ID 1153, AVA 1
- **17 / 0**: Carmen with Chain Rifle (+1B), Smoke Grenades/Smoke Grenade Launcher, AP Heavy Pistol, DA CCW; Bâtard included as subordinate peripheral. Irregular, Impetuous.

### Señor Massacre — ID 462, AVA 1
Explicit Wildcard.
- `1` — **27 / 0**: Breaker Combi Rifle, Eclipse Grenades, E/M Grenades, Boarding Pistol, Shock/E/M CC weapons.
- `2` — **25 / 0**: Boarding Shotgun (+1B), Eclipse Grenades, E/M Grenades, Boarding Pistol, Shock/E/M CC weapons.

### John Hawkwood — ID 1556, AVA 1
**MI · Regular · MOV 4-4 | CC 22 | BS 13 | PH 11 | WIP 14 | ARM 3 | BTS 6 | VITA 1 | S 2.** Skills: BS Attack (+1SD), Courage, Immunity (Shock), Martial Arts L1, Mimetism (-3), No Wound Incapacitation, Stealth, Terrain (Total). Explicit Wildcard, counts as `(Fusiliers)`. Shared attributes, skills and all four loadouts verified against user-supplied White Company Army screenshot, 2026-12-04; consistent with pinned Army base profile and option data.
- `6` — **35 / 1**: K1 Sniper Rifle, Nanopulser (+1B), MULTI Pistol, DA CC Weapon (PS=7).
- `7` — **40 / 0**: Combi Rifle (+1B), Nanopulser (+1B), MULTI Pistol, DA CC Weapon (PS=7); Chain of Command, X-Visor.
- `8` — **35 / 1**: K1 Sniper package; Lieutenant.
- `9` — **39 / 1**: K1 Sniper package; Lieutenant (+1 Order).

### Jujak Regiment — ID 1494, AVA 4
**Attributes:** HI, Regular, MOV 6-2 in (15-5 cm), CC 16, BS 13, PH 12, WIP 13, ARM 3, BTS 3, VITA 2, S 2.
**Common skills:** Courage, Dodge (+1"). All profiles have Pistol and CC Weapon. Native White Company Duo/Haris/Core member.
- `1` — **25 / 0**: Combi Rifle, Heavy Flamethrower.
- `2` — **26 / 0**: Breaker Combi Rifle, Heavy Flamethrower.
- `3` — **28 / 0**: Breaker Combi Rifle, Heavy Flamethrower; TinBot Firewall (-6).
- `4` — **29 / 1.5**: Missile Launcher, Light Flamethrower.
- `5` — **31 / 1.5**: Spitfire, Heavy Flamethrower.
- `7` — **27 / 0**: Vulkan Shotgun, Panzerfaust; TinBot Firewall (-6).
- `8` — **29 / 0**: Vulkan Shotgun, Panzerfaust, D-Charges, GizmoKit; Engineer, Deactivator.
- `9` — **25 / 0**: Combi Rifle, Heavy Flamethrower; Lieutenant.

Verified against user-supplied WhiteCo Army profile and White Company Fireteam chart screenshots, 2026-12-04. Both TinBots are Firewall (-6), superseding the earlier (-3) digest; the Engineer does not have a TinBot.

### CSU — ID 122, AVA 2
**LI · Regular · MOV 4-4 | CC 16 | BS 12 | PH 10 | WIP 12 | ARM 0 | BTS 3 | VITA 1 | S 2.** MetaChemistry, Sixth Sense. All profiles have MULTI Pistol and PARA CC Weapon (-6). Profile verified against user-supplied White Company Army screenshot, 2026-12-04.
- `1` — **10 / 0**: Breaker Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6).
- `2` — **11 / 0**: Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6).
- `3` — **11 / 0**: Boarding Shotgun, Adhesive Launcher Rifle (+1B), MULTI Pistol, PARA CC Weapon (-6).
- `4` — **11 / 0**: Rifle, Light Shotgun, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6); Specialist Operative.
- `5` — **13 / 0**: Breaker Combi Rifle, Nanopulser (+1B), MULTI Pistol, PARA CC Weapon (-6); Specialist Operative.

### Blockers — ID 1750, AVA 1
Biometric Visor, X-Visor, Sensor, Discover reroll, BS Attack (+1B).
- `1` — **15 / 0**: Adhesive Launcher Rifle, Pulzar, **Pitcher**, Flash Pulse, MULTI Pistol; Specialist Operative.
- `2` — **19 / 0.5**: Adhesive Launcher Rifle, Pulzar, Flash Pulse, MULTI Pistol; Hacking Device with Firewall upgrade. The current source option does **not** carry the Pitcher shown on profile 1.

### Pathfinder Dronbot — ID 16, AVA 2
Repeater, Forward Observer, Sensor, Triangulated Fire.
- `1` — **14 / 0**: Combi Rifle, Flash Pulse.
- `2` — **17 / 0**: same + Tactical Awareness.

### Kunai Solutions Ninjas — ID 1502, AVA 2
Camouflage, Hidden Deployment, Mimetism (-6), Climbing Plus, Stealth.
- `1` — **28 / 1.5**: MULTI Sniper Rifle.
- `2` — **26 / 0**: Shock Marksman Rifle; AP-oriented BS Attack modifier.
- `3` — **25 / 0.5**: Thunderbolt, PARA Mine; T2-oriented BS Attack modifier.

### Hǎidào Special Support Group — ID 1246, AVA 3
Explicit Wildcard; NWI and Shock Immunity.
- `2` — **24 / 1**: Red Fury.
- `3` — **24 / 0**: Combi Rifle, D-Charges; Chain of Command.
- `4` — **22 / 0**: Boarding Shotgun (+1B), Pitcher, D-Charges; Killer Hacking Device.
- `5` — **25 / 0**: MULTI Rifle, D-Charges; Engineer.
- `6` — **29 / 1.5**: MULTI Sniper Rifle; MSV2.

### Nøkken — ID 1484, AVA 2
FD +20, Mimetism (-6), Terrain Total; Transmutation/Bangbomb chassis.
- `1` — **26 / 1.5**: Spitfire.
- `2` — **27 / 0.5**: Combi Rifle, Light Shotgun; Hacking Device.
- `3` — **25 / 0**: Combi Rifle, Light Shotgun; Killer Hacking Device.
- `4` — **24 / 0.5**: Combi Rifle, Light Shotgun, Shock Mine; Minelayer.
- `5` — **22 / 0**: Boarding Shotgun (+1B), Panzerfaust, Flash Pulse; Forward Observer.
- `6` — **24 / 0**: Boarding Shotgun (+1B), Panzerfaust; MSV1.

### Kaplan Tactical Services — ID 338, AVA 5
**Attributes:** MI, Regular, MOV 4-4 in (10-10 cm), CC 15, BS 12, PH 11, WIP 14, ARM 2, BTS 6, VITA 1, S 2.
**Common skills:** Combat Instinct, Courage, Immunity (Shock), Mimetism (-3). All options have Boarding Pistol and CC Weapon. K2 member and native Anaconda Duo member.
- `1` — **21 / 0**: Combi Rifle, Adhesive Launcher Rifle, D-Charges.
- `2` — **20 / 0**: Combi Rifle, Blitzen.
- `3` — **25 / 1.5**: MULTI Sniper Rifle.
- `4` — **20 / 1.5**: Heavy Rocket Launcher, Light Shotgun.
- `5` — **25 / 1**: Spitfire.
- `6` — **25 / 0**: Combi Rifle, Adhesive Launcher Rifle, D-Charges; Engineer, Deactivator, GizmoKit.
- `7` — **24 / 0**: Combi Rifle, Blitzen; Doctor, MediKit.
- `8` — **21 / 0**: Combi Rifle, Blitzen; Specialist Operative.

Verified against user-supplied White Company Army screenshot, 2026-12-04; all eight points/SWC values unchanged. Also consistent with [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/white-company/7.26329.480.json), unit 338.

### Anaconda — ID 300, AVA 2
TAG; Tactical Awareness, Warhorse, ECM: Guided, Escape System.
- `1` — **59 / 1.5**: AP Spitfire, Heavy Flamethrower, AP Thunderbolt, DA CCW.
- `2` — **59 / 1.5**: HMG, Light Shotgun, Panzerfaust, DA CCW.
Anaconda Operator is an included disabled state, not an independent selection.

### Warcor — ID 50, AVA 1
- `1` — **3 / 0**: Flash Pulse; 360º Visor.
- `2` — **3 / 0**: Flash Pulse; Sixth Sense.

### Scarface & Cordelia — ID 380, AVA 1
Combined selection; Scarface has Tactical Awareness and Cordelia is the included Engineer.
- `1` — **80 / 1.5**: Scarface Loadout Alpha + Cordelia.
- `2` — **76 / 1.5**: Scarface Loadout Beta + Cordelia.
- `3` — **76 / 1.5**: Scarface Loadout Gamma + Cordelia.
Scarface/TurtleMek/Cordelia component profiles are disabled constituent forms and are not separate roster entries.

### Valkyrie — ID 1343, AVA 1
Explicit Wildcard, counts as `(ORCs)`.
- `1` — **28 / 0**: Heavy Shotgun, Grenades, Heavy Pistol, EXP CCW.
- `2` — **33 / 0**: MULTI Rifle, Grenades, Heavy Pistol, EXP CCW.

### Wild Bill — ID 1482, AVA 1
K2 member (no counts-as equivalence). Regular LI, S2; MOV 6-2, CC15, BS13, PH11, WIP13, ARM1, BTS0, VITA1. Shared skills: BS Attack (SR-1), Courage, Dodge (+3), Marksmanship, No Wound Incapacitation.
- `1` — **22 / 0**: Contender, MULTI Pistol (+1B), CC Weapon.
- `2` — **24 / 0**: Rifle, MULTI Pistol (+1B), CC Weapon; BS Attack (Shock) in addition to shared skills. No Light Shotgun.

Verified against the user-provided Army screenshot (2026-12-04) and [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/white-company/7.26329.480.json), unit 1482, profile group 1, options 1–2.

### Tiger Soldiers — ID 126, AVA 2
Mimetism (-3), Parachutist, Combat Jump, Super-Jump (Jet Propulsion).
- `2` — **20 / 0**: Boarding Shotgun, D-Charges.
- `4` — **29 / 1.5**: Spitfire.
- `5` — **29 / 0.5**: Combi Rifle, Light Flamethrower; Hacking Device.
- `6` — **26 / 0**: Combi Rifle, Light Flamethrower; Paramedic.

### Varangian Guard — ID 1461, AVA 2
**Attributes:** WB, Regular, MOV 4-4 in, CC 23, BS 10, PH 14, WIP 13, ARM 2, BTS 0, VITA 1, S 2.
**Common skills:** Berserk (+3), Dogged, Impetuous, No Cover, Religious Troop. Native Duo.
Verified against user-supplied WhiteCo Army screenshot, 2026-12-04.
- `3` — **13 / 0**: Boarding Shotgun, Smoke Grenades, Heavy Pistol, AP CCW (PS=6).
- `4` — **12 / 0**: SMG, Chain Rifle, Smoke Grenades, Heavy Pistol, AP CCW (PS=6).
- `5` — **13 / 0**: SMG, Chain-colt (+1B), Smoke Grenades, Heavy Pistol, AP CCW (PS=6).
- `6` — **13 / 0**: SMG, Chain Rifle, Smoke Grenades, Heavy Pistol, Trench-Hammer, AP CCW (PS=6).

### Nisses — ID 3, AVA 2
MSV2, Mimetism (-3), Terrain Total.
- `2` — **31 / 1.5**: HMG.
- `3` — **29 / 1.5**: MULTI Sniper Rifle.
- `5` — **30 / 0.5**: Combi Rifle, Light Shotgun; Hacking Device.
- `6` — **28 / 0**: Combi Rifle, Light Shotgun; Paramedic.

### Shona Carano — ID 1505, AVA 1
**Attributes:** MI, Regular, MOV 6-2 in (15-5 cm), CC 23, BS 11, PH 14, WIP 13, ARM 2, BTS 3, VITA 1, S 2.
**Common skills:** Courage, Dodge (+3), Dodge (+2"), Frenzy, Immunity (Shock), Martial Arts L4, No Wound Incapacitation, Stealth, Super-Jump. Explicit Wildcard, counts as `(Varangian)`.
- `1` — **22 / 0**: Submachine Gun, Nanopulser (+1B), Flash Pulse, Pistol, AP+EXP CC Weapon (PS=4).

Verified against the user-provided WhiteCo Army screenshot (2026-12-04) and [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/white-company/7.26329.480.json), unit 1505, profile group 1, base profile 1 and option 1. The screenshot also confirms Wildcard max 1, counts as Varangian; the Varangian Duo still requires a native Varangian.

### Beasthunters Free Guild — ID 1570, AVA 2
- `1` — **9 / 0**: `BEASTHUNTER FTO`; Heavy Flamethrower, Panzerfaust, AP Mine, DA CCW.
- `2` — **15 / 0**: non-FTO; Heavy Flamethrower, Tactical Bow, AP Mine; Camouflage, FD +20.
- `3` — **15 / 0**: non-FTO; Heavy Flamethrower, Panzerfaust, AP Mine; Camouflage, FD +20.
Only profile **1** matches the K2 Fireteam row.

### Cube Jäger — ID 956, AVA 1
Parachutist; MediKit/Paramedic.
- `1` — **15 / 0**: Boarding Shotgun, Pistol, Monofilament CCW.
- `2` — **18 / 0**: SMG, E/Mitter, Pistol, Monofilament CCW.

### Hannibal — ID 1345, AVA 1
**MI · Regular · MOV 4-4 | CC 15 | BS 13 | PH 11 | WIP 14 | ARM 2 | BTS 3 | VITA 1 | S 2.** Skills: BS Attack (+1SD), Counterintelligence, Courage, Dodge (+3), Immunity (Shock), No Wound Incapacitation, Sensor, Tactical Awareness. All profiles have Nanopulser (+1B), Breaker Pistol and CC Weapon. Explicit Wildcard, counts as `(Orcs)`. Full attributes, skills, weapon modifiers and all six loadouts verified against user-supplied WhiteCo Army screenshot, 2026-12-04.
- `5` — **24 / 0**: Vulkan Shotgun, Nanopulser (+1B), Flash Pulse, Breaker Pistol, CC Weapon.
- `6` — **30 / 0**: MULTI Marksman Rifle, Nanopulser (+1B), Breaker Pistol, CC Weapon.
- `7` — **27 / 0**: profile 5 package + Strategic Deployment.
- `8` — **33 / 0**: profile 6 package + Strategic Deployment.
- `9` — **31 / 0**: profile 5 package; Lieutenant, Strategic Deployment, Strategos L1.
- `10` — **37 / 0.5**: profile 6 package; Lieutenant, Strategic Deployment, Strategos L1.

### Táowù — ID 1538, AVA 1
LI, MOV 4-4, CC19, BS12, PH10, WIP14, ARM1, BTS3, VITA1, S2. Equipment: Holomask. Skills: BS Attack (+1B), Counterintelligence, Dodge (+3), Immunity (Shock), Natural Born Warrior, Specialist Operative, Stealth. Native Fusilier-family member; not a Wildcard or counts-as Fusilier. Attributes, skills, weapon modifiers and loadouts verified against user-supplied Army screenshot, 2026-12-04.
- `1` — **19 / 0**: Light Shotgun, E/Marat, Flash Pulse, Viral Pistol, PARA CC Weapon (-9).
- `2` — **16 / 0**: Contender, Pulzar, Flash Pulse, Viral Pistol, PARA CC Weapon (-9).
- `3` — **21 / 0.5**: profile 2 package; Chain of Command.

### Emily Handelman — ID 1072, AVA 1
LI, MOV 4-4, CC17, BS13, PH10, WIP14, ARM1, BTS3, VITA1, S2. X-Visor; Courage, Dogged, Forward Observer, Mimetism (-3), Number 2. Explicit Wildcard, counts as `(Fusiliers)`. Attributes and loadouts verified against user-supplied Army screenshot, 2026-12-04.
- `1` — **22 / 0**: Breaker Combi Rifle (PS=6), Nanopulser, Flash Pulse, Assault Pistol, CC Weapon.
- `2` — **28 / 0**: Combi Rifle, Grenade Launcher, E/M Grenade Launcher, Nanopulser, Flash Pulse, Assault Pistol, CC Weapon; Chain of Command.
- `3` — **24 / 0**: Combi Rifle, Grenade Launcher, E/M Grenade Launcher, Nanopulser, Flash Pulse (+1B), Assault Pistol, CC Weapon; no Chain of Command.

## Lieutenant and order-control index

| Unit/profile | Function |
|---|---|
| Fusilier profile 10 | Lieutenant, 10 / 0 |
| ORC profile 7 | Lieutenant, 28 / 0 |
| ORC profile 8 | HMG Lieutenant, 34 / 1 |
| Guiláng profile 7 | Camo/Infiltration Lieutenant, 23 / 1 |
| Gūijiă profile 2 | TAG Lieutenant; Tactical Awareness, 77 / 2 |
| Jujak profile 9 | Lieutenant, 25 / 0 |
| Hawkwood profile 8 | Lieutenant, 35 / 1 |
| Hawkwood profile 9 | Lieutenant +1 Order, 39 / 1 |
| Hannibal profiles 9–10 | Lieutenant + Strategos L1; also Tactical Awareness |
| Karhu | NCO on all current profiles |
| Blade-Ops | Tactical Awareness on all current profiles |
| Gūijiă / Anaconda / Scarface / Hannibal | Tactical Awareness |
| Pathfinder profile 2 | Tactical Awareness |
| Hǎidào profile 3 | Chain of Command |
| Hawkwood profile 7 | Chain of Command |
| Táowù profile 3 | Chain of Command |
| Emily profile 2 | Chain of Command |
| Hannibal / Táowù | Counterintelligence |

## Hacking and network index

### Hackers

- **HD+:** Danavas; Laxmee.
- **Hacking Device:** ORC; Fusilier; Blocker; Guiláng; Nøkken; Tiger Soldier; Nisse.
- **KHD:** Hǎidào; Nøkken.
- **EVO:** Mulebot.
- Optional Rumbler Spec-Ops can take a normal Hacking Device when that mode is enabled.

### Network / projection

- **Pitchers:** Danavas; Laxmee; Blocker profile 1; Hǎidào KHD.
- **Deployable Repeaters:** Fusilier FO; Guiláng profile 5.
- **Repeaters:** Peacemaker; Bulleteer; Fugazi; Pathfinder; Mulebot profiles 1/3.
- **Sensor:** Blocker; Pathfinder; Hannibal.
- **Guided:** Clipper profile 1.
- **EVO support:** Mulebot profile 2.

## Deployment / marker-state index

- **Combat Jump / Parachutist:** Tiger Soldiers; Cube Jäger; Blade-Ops profile 4.
- **Hidden Deployment:** Kunai Solutions Ninjas.
- **Camouflage / Infiltration:** Guiláng; Beasthunter profiles 2–3; Kunai also carries marker/Hidden Deployment tools.
- **Forward Deployment:** Peacemaker +20; Nøkken +20; Beasthunter profiles 2–3 +20; Blade profile 3 +20; Liang Kai +10.
- **Holomask:** Táowù.
- **Fast assault:** Carmen; Guijia; Peacemaker; Bulleteer; Liang Kai; Varangians; airborne Tigers.

## Vision-control and sensor index

- **Smoke:** Carmen Johns; Varangian Guard.
- **Eclipse:** Señor Massacre.
- **MSV2:** Nisse; Hǎidào MULTI Sniper profile.
- **MSV1:** Karhu; Guiláng; Nøkken profile 6.
- **Sensor:** Blocker; Pathfinder; Hannibal.

## Canonical Fireteam definitions

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/white-company/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Fusiliers Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| FUSILIER | 1 | 5 | — | — | `fusiliers` |
| ORC | 0 | 2 | — | — | `orc-troops` |
| CSU | 0 | 2 | — | — | `csu-corporate-security-unit` |
| BLOCKER | 0 | 1 | — | — | `blockers` |
| TÁOWÙ | 0 | 1 | — | — | `taowu-mastermind-and-schemer` |
| RUMBLER | 0 | 1 | — | Spec-Ops | `rumbler-spec-ops` |

### K2 Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| KAPLAN | 0 | 5 | * | — | `kts-kaplan-tactical-services` |
| KARHU | 0 | 2 | * | — | `karhu-special-group` |
| BEASTHUNTER FTO | 0 | 1 | — | — | `beasthunters-free-guild` |
| WILD BILL | 0 | 1 | — | — | `wild-bill-legendary-gunslinger` |

### White Company Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ORC | 0 | 5 | * | — | `orc-troops` |
| JUJAK | 0 | 4 | * | — | `jujak-regiment` |
| NISSE | 0 | 1 | — | — | `nisses` |
| BLADE FTO | 0 | 1 | — | — | `blade-ops` |

### Chaksa Longarms Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| CHAKSA LONGARM | 1 | 3 | — | — | `chaksa-longarms` |

### Varangian Guards Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| VARANGIAN | 1 | 2 | — | — | `varangian-guard` |

### Anaconda Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| ANACONDA | 1 | 2 | — | — | `anaconda-merc-tag-squad` |
| KAPLAN | 0 | 1 | — | — | `kts-kaplan-tactical-services` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| HǍIDÀO | 0 | 3 | — | — | `h-idao-special-support-group` |
| HAWKWOOD | 0 | 1 | — | (Fusiliers) | `john-hawkwood-mercenary-officer` |
| LIANG KAI | 0 | 1 | — | — | `liang-kai` |
| SHONA CARANO | 0 | 1 | — | (Varangian) | `shona-carano` |
| EMILY | 0 | 1 | — | (Fusiliers) | `emily-handelman-intel-agent` |
| HANNIBAL | 0 | 1 | — | (Orcs) | `hannibal-mercenary-team-leader` |
| VALKYRIE | 0 | 1 | — | (Orcs) | `valkyrie-elite-bodyguard` |
| LAXMEE | 0 | 1 | — | — | `laxmee-hacker-of-fortune` |
| SEÑOR MASSACRE | 0 | 1 | — | — | `senor-massacre` |

## N5.3 costed Fireteam compositions and field evidence

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Status:** These are **standard-mode** costed example teams built from the pinned Army `7.26246.159` loadouts and the authoritative chart above; **not** additional permissions. `#` is the reference profile ID where exposed (a **sole profile** means this reference does not expose a separate numeric ID); each entry shows **pts/SWC** and the total column adds only that team. **Best** identifies a recommended build, not a performance guarantee. `FT L1–L5` is determined by the largest shared same-Unit or explicit Fireteam `counts as` equivalence group, not merely the number of models (see [N5 Fireteam Bonuses](https://infinitythewiki.com/Fireteam_Bonuses)). Reports support the named combination and tactical job; chosen current loadout IDs are **N5.3 reconstructions**, not copies of unverified historical Army exports.

| Pick | Legal chart family / type (bodies) | FT level | Exact profiles (pts/SWC) | Team pts / SWC | Use / evidence / restrictions |
|---|---|---|---|---:|---|
| **Best — Shona/Varangian Smoke-CC Duo** | Varangian Guards · Duo 2 | **L2** | Varangian #4 SMG/Chain Rifle/Smoke **12/0** · Shona Carano sole profile **22/0** | **34 / 0** | Shona Wildcard counts as Varangian. Repeated in [#010](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md) and [#032](../../notes/battle-reports/031-040-n5-battle-report-tactical-analysis.md) shells. Varangian is Regular and Impetuous. |
| **Best — Karhu/Kaplan attack-recovery Duo** | K2 · Duo 2 | **L1** | Karhu #3 Feuerbach/NCO **34/1.5** · Kaplan #7 Doctor **24/0** | **58 / 1.5** | Both source-choice families present. Despite K2 name, Karhu and Kaplan are **not** the same unit/equivalence: Level 1. |
| Anaconda/Kaplan repair Duo | Anaconda · Duo 2 | **L1** | Anaconda #2 HMG **59/1.5** · Kaplan #6 Engineer **25/0** | **84 / 1.5** | Anaconda anchor mandatory, Kaplan is native optional member; distinct units mean Level 1. |
| **Best — K2 two-Karhu specialist Haris** | K2 · Haris 3 | **L2** | Karhu #3 Feuerbach/NCO **34/1.5** · Karhu #4 Engineer/NCO **25/0** · Kaplan #7 Doctor **24/0** | **83 / 1.5** | At most two Karhu in K2 Fireteam; with a Kaplan this is a legal three-body **Level 2**, not Level 3. |
| Reported double-Hǎidào K2 Haris | K2 · Haris 3 | **L2** | Hǎidào #6 MSV2 MULTI Sniper **29/1.5** · Hǎidào #4 Killer Hacker **22/0** · Karhu #4 Engineer **25/0** | **76 / 1.5** | Three-unit combination in [#010 List A](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md); Karhu is required source-choice member; two Hǎidào give Level 2. |
| Mixed White Company breach Haris | White Company · Haris 3 | **L1** | ORC #3 HMG **34/1.5** · Jujak #8 Engineer **29/0** · Nisse #5 Hacker **30/0.5** | **93 / 2** | Native ORC/Jujak anchor present, Nisse max one. Three different units give Level 1: no +1SD. |
| Triple Chaksa defensive Haris | Chaksa Longarms · Haris 3 | **L3** | Chaksa Longarm #2 Portable Autocannon **29/1.5** · Chaksa Longarm #1 E/M Grenades **21/0** · Chaksa Longarm #4 Mk12 **25/0** | **75 / 1.5** | All three Longarms contribute to Level 3; their family only permits Duo/Haris, not Core. |
| **Best — Mission-class K2 four-body Core** | K2 · Core 4 | **L2** | Hǎidào #6 MSV2 MULTI Sniper **29/1.5** · Hǎidào #4 Killer Hacker **22/0** · Kaplan #7 Doctor **24/0** · Beasthunter #1 FTO HFT/Panzerfaust **9/0** | **84 / 1.5** | Reported [#010 List B](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md) four-body K2 structure. Beasthunter must be **#1 FTO**. Level only 2 (two Hǎidào), not 4. |
| Four-body Fusilier command Core | Fusiliers · Core 4 | **L4** | Fusilier #10 Lieutenant **10/0** · Fusilier #6 Hacker **15/0.5** · Hawkwood #6 K1 Sniper **35/1** · Emily #2 CoC/E/M Grenade Launcher **28/0** | **88 / 1.5** | Hawkwood and Emily count as Fusiliers; four members all count for Level 4. |
| Reported ORC/Valkyrie Core | White Company · Core 4 | **L2** | ORC #8 HMG Lieutenant **34/1** · Valkyrie #1 Heavy Shotgun **28/0** · Nisse #3 MSV2 MULTI Sniper **29/1.5** · Laxmee sole profile HD+/Pitcher **24/0.5** | **115 / 3** | Four-unit composition in [#032](../../notes/battle-reports/031-040-n5-battle-report-tactical-analysis.md); Valkyrie counts as ORC, others do not: **Level 2**. |
| **Best — Five-body mixed K2 Core** | K2 · Core 5 | **L3** | Kaplan #4 Heavy Rocket Launcher **20/1.5** · Kaplan #7 Doctor **24/0** · Kaplan #6 Engineer **25/0** · Karhu #3 Feuerbach/NCO **34/1.5** · Karhu #5 Paramedic/NCO **24/0** | **127 / 3** | Legal mix of three Kaplan and maximum two Karhu; five models **only Level 3**. Strong role diversity, but expensive. |
| Five-Kaplan pure K2 Core | K2 · Core 5 | **L5** | Kaplan #4 Heavy Rocket Launcher **20/1.5** · Kaplan #7 Doctor **24/0** · Kaplan #6 Engineer **25/0** · Kaplan #8 Specialist Operative **21/0** · Kaplan #1 Adhesive Launcher **21/0** | **111 / 1.5** | Five natural Kaplan are Level 5; higher bonus than a three-Kaplan/two-Karhu mix but less premium ranged offense. |
| Five-body ORC-equivalent Core | White Company · Core 5 | **L5** | ORC #3 HMG **34/1.5** · ORC #2 TinBot MULTI Rifle **29/0** · ORC #6 Hacking Device **33/0.5** · Hannibal #5 Vulkan Shotgun **24/0** · Valkyrie #1 Heavy Shotgun **28/0** | **148 / 2** | Hannibal and Valkyrie are explicit `counts as ORC` Wildcards; all five attain Level 5, with substantial points investment. |
| Reported long-range mixed Fusilier Core | Fusiliers · Core 5 | **L2** | Hǎidào #6 MSV2 MULTI Sniper **29/1.5** · Hawkwood #6 K1 Sniper **35/1** · Fusilier #1 Combi Rifle **10/0** · Laxmee sole profile HD+/Pitcher **24/0.5** · Señor Massacre #2 Eclipse/BSG **25/0** | **123 / 3** | Five named bodies in [#010 List A](../../notes/battle-reports/001-010-n5-battle-report-tactical-analysis.md). Only Hawkwood+Fusilier count as Fusiliers: **Level 2**, despite five bodies; expensive sniper/control fork. |
| **Best — Hawkwood/Emily five-body Fusilier Core** | Fusiliers · Core 5 | **L5** | Hawkwood #6 K1 Sniper **35/1** · Emily #2 Chain of Command/E/M GL **28/0** · Fusilier #6 Hacker **15/0.5** · Fusilier #10 Lieutenant **10/0** · Fusilier #8 Forward Observer **12/0** | **100 / 1.5** | Based on [#112 Unmasking](../../notes/battle-reports/111-120-n5-battle-report-tactical-analysis.md), replacing its historically reported 'Lt Decoy' with **current #8 FO** rather than inventing an extra standard Lieutenant. All five count as Fusiliers => Level 5. |

**Restrictions / comparative levels:** one **Core** and one **Haris**, but unlimited Duo slots. K2's `required:true, min:0` Kaplan/Karhu source-choice rows are preserved rather than converted into a fabricated one-of-each obligation. K2 has **max two Karhu**; a mixed K2 Core of five is not automatically Level 5. White Company ORC/Jujak `required:true,min:0` flags likewise form a screenshot-confirmed starred source-choice set (at least one ORC or Jujak). Native Fusilier Haris/Core requires a real Fusilier; Hǎidào is a Wildcard (**max three per team**, normal AVA three across all teams). Only Beasthunter **#1 FTO** and Blade-Ops **#1/#2 FTO** are valid in their listed families. **Clipper #5 FTO has no White Company Fireteam access**. Historical #010, #032 and #112 report memberships are not assumed to certify all 2026 profiles or simultaneous SWC budgets.


## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| ANACONDA, Mercenary TAG Squad | 300 | Anaconda Fireteams (DUO): 1–2; ANACONDA |
| BEASTHUNTERS Free Guild | 1570 | K2 Fireteams (DUO/ HARIS/ CORE): 0–1; BEASTHUNTER FTO |
| BLADE-OPS, Neoterran Unified Commando Regiment | 1751 | White Company Fireteams (DUO/ HARIS/ CORE): 0–1; BLADE FTO |
| BLOCKERS, Attached Agents of the CDCI | 1750 | Fusiliers Fireteams (HARIS/ CORE): 0–1; BLOCKER |
| CHAKSA LONGARMS | 1310 | Chaksa Longarms Fireteams (DUO/ HARIS): 1–3; CHAKSA LONGARM |
| CSU, Corporate Security Unit | 122 | Fusiliers Fireteams (HARIS/ CORE): 0–2; CSU |
| EMILY HANDELMAN, Intel Agent | 1072 | Wildcards: 0–1; EMILY (Fusiliers) |
| FUSILIERS | 1 | Fusiliers Fireteams (HARIS/ CORE): 1–5; FUSILIER |
| HǍIDÀO Special Support Group | 1246 | Wildcards: 0–3; HǍIDÀO |
| HANNIBAL, Mercenary Team Leader | 1345 | Wildcards: 0–1; HANNIBAL (Orcs) |
| JOHN HAWKWOOD, Mercenary Officer | 1556 | Wildcards: 0–1; HAWKWOOD (Fusiliers) |
| JUJAK Regiment, Korean Shock Infantry | 1494 | White Company Fireteams (DUO/ HARIS/ CORE): 0–4 *; JUJAK |
| KARHU Special Group | 1485 | K2 Fireteams (DUO/ HARIS/ CORE): 0–2 *; KARHU |
| KAPLAN TACTICAL SERVICES (KTS) | 338 | K2 Fireteams (DUO/ HARIS/ CORE): 0–5 *; KAPLAN<br>Anaconda Fireteams (DUO): 0–1; KAPLAN |
| LAXMEE, Hacker of Fortune | 1344 | Wildcards: 0–1; LAXMEE |
| LIANG KAI, Wandering Shaolin Monk | 1500 | Wildcards: 0–1; LIANG KAI |
| Svalarheima NISSES | 3 | White Company Fireteams (DUO/ HARIS/ CORE): 0–1; NISSE |
| ORC TROOPS | 5 | Fusiliers Fireteams (HARIS/ CORE): 0–2; ORC<br>White Company Fireteams (DUO/ HARIS/ CORE): 0–5 *; ORC |
| RUMBLER SPEC-OPS | 1925 | Fusiliers Fireteams (HARIS/ CORE): 0–1; RUMBLER Spec-Ops |
| SEÑOR MASSACRE | 462 | Wildcards: 0–1; SEÑOR MASSACRE |
| SHONA CARANO, Special Instructor and Aristeia! Swordmaster | 1505 | Wildcards: 0–1; SHONA CARANO (Varangian) |
| TÁOWÙ, Mastermind and schemer | 1538 | Fusiliers Fireteams (HARIS/ CORE): 0–1; TÁOWÙ |
| VALKYRIE, Elite Bodyguard | 1343 | Wildcards: 0–1; VALKYRIE (Orcs) |
| VARANGIAN GUARD | 1461 | Varangian Guards Fireteams (DUO): 1–2; VARANGIAN |
| WILD BILL, Legendary Gunslinger | 1482 | K2 Fireteams (DUO/ HARIS/ CORE): 0–1; WILD BILL |

## Explicit no-access FTO label

`CLIPPER DRONBOT FTO` (Clipper profile 5) is labelled FTO in the source profile name, but the current White Company Fireteam chart contains **no Clipper row** and Clipper is not an explicit Wildcard. Do **not** infer Fireteam access from the profile label alone.

## Optional-mode units

### Rumbler Spec-Ops

**Unit ID:** 1925 · **Mode:** Infinity Spec-Ops · **Normal White Company status:** optional only.  
When Spec-Ops mode is enabled, one Rumbler may join **Fusiliers Fireteams**. It is not a global White Company Wildcard.

Current base options:
- `1` — 28 / 1 HMG.
- `2` — 28 / 1 AP Spitfire.
- `3` — 23 / 0 MULTI Rifle; Specialist Operative/GizmoKit.
- `4` — 26 / 0.5 AP Combi Rifle; Hacking Device.
- `5` — 23 / 0 MULTI Rifle/Flash Pulse; Forward Observer.
- `6` — 23 / 0 AP Combi Rifle; Paramedic.

### NA2 Team-Ops

**Unit ID:** 1939 · **Mode:** Team-Ops · **Normal White Company status:** optional only.  
Contains the NA2 Rumbler-1, Rumbler Heavy and Gort SpecBot Team-Ops profiles. It is not counted as an ordinary matched-play White Company roster entry and is not automatically substituted for Rumbler Spec-Ops in the Fireteam chart.

## Source relations

The current White Company `7.26246.159` source contains **no top-level relation records**. There are therefore no additional main/reinforcement identity constraints encoded at this layer beyond normal unit/character legality.

## Reinforcements boundary

Army links White Company to Reinforcement roster ID **999**. Reinforcement-only profiles, AVA and Fireteam permissions remain outside this Main reference. Do not merge Reinforcement Fireteam permissions into the Main chart above.


## Source-normalization and validation notes

- Standard roster count is **44 normal entries + 2 optional-mode entries**.
- Generic `merc-*` catalogue objects with empty `factions` arrays are excluded; explicit faction-`909` guest/mercenary entries are retained.
- Source `DUO: 256` is normalized as effectively unlimited Duos.
- Fusilier, Chaksa Longarm, Varangian and Anaconda anchors use positive source `min` values with `required:false`; those minimums are preserved.
- K2 rows for Kaplan and Karhu use the unusual combination `required:true, min:0`; those raw facts are preserved rather than normalized into a guessed anchor rule.
- White Company rows for ORC and Jujak also use `required:true, min:0`; the 2026-12-04 Army chart confirms both are starred alternatives, so at least one ORC or Jujak is required, not both. Preserve the source representation.
- Blade-Ops Fireteam access is **profiles 1–2 only** (`BLADE FTO`). Profiles 3–4 do not inherit it.
- Beasthunter K2 access is **profile 1 only** (`BEASTHUNTER FTO`).
- Clipper profile 5 is FTO-labelled but has no current chart row; no Fireteam access is inferred.
- Rumbler Spec-Ops is not a global Wildcard; it is an optional member of Fusiliers Fireteams only.
- The current source has **no relation records**.
- Main and Reinforcement roster `999` remain separate.

## Provenance

Validated against the pinned N5.3 Army-derived source on **2026-10-16**. If future Army revisions change roster entries, AVA, profiles, Fireteam chart semantics, optional modes or Reinforcement linkage, update this file and its `army_source_version`/verification metadata together.

**Tactical and purchasing analysis:** [White Company tactical guide](../../notes/factions/WhiteCo/README.md). Profile costs, AVA, Fireteams, source provenance and validation remain authoritative here.
