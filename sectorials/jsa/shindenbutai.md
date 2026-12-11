---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 1102
sectorial_slug: shindenbutai
sectorial_name: Shindenbutai
parent_faction: JSA
parent_faction_id: 1101
rules_baseline: N5.3
army_source_version: "7.26246.159"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-16
coverage: "Complete current Shindenbutai main roster, exact standard loadouts and AVA, current Fireteam chart and reverse access index, optional Spec-Ops/Team-Ops boundary, linked Reinforcements boundary, source character-relation constraints, with the tactical indexes located in the separate faction guide."
---

# Shindenbutai — N5.3 sectorial reference

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The standard Fireteam chart is reconciled to November 25; the remaining roster audit is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.480` (initial release).

- **Aïda Swanson:** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).
- **Ioann Bann:** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); classification Character; Grenades option 33 pts.
- **Ruby Monday:** Classification Character rather than Mercenary; cost and profiles unchanged.


## Overview and provenance

**Faction pick/avoid research (23 Oct 2026):** [Transcript-backed three-JSA-sectorial must-have, go-to and avoid comparison](../../notes/factions/_references/shindenbutai_refs.md#must-have--go-to--avoid--source-backed-recommendations-2026). Opinions are tactical evidence, not alterations to the canonical roster and Fireteam rules.

**N5.3 cross-faction Top X results (editorial analysis):** [Shindenbutai whole-game standout table](../../notes/factions/Shindenbutai/shindenbutai-overview.md#historical-whole-game-standouts--split-apexvalue-superseded) lists the confirmed profile-specific Apex/Value rankings, including Metsuke #6 Command LT Value, Tanuki #7 Pitcher Value, Yamabushi #10 Midfield Value, and Lù Duān #10 anti-heavy Value. The table is **not** a change to Army profiles, Fireteam permissions, or the pinned reference data; [source provenance](#overview-and-provenance) remains authoritative.
**Current editorial Top X unit comparisons (19 Nov 2026):** [Shindenbutai whole-game Apex/Value standouts](../../notes/factions/Shindenbutai/shindenbutai-overview.md#historical-whole-game-standouts--split-apexvalue-superseded). Competitive ranks are maintained in the tactical guide and do **not** modify the N5.3 Army-derived roster, points, Fireteams or source provenance.


Repository-native reference for **Shindenbutai** (Army sectorial ID `1102`), a JSA sectorial. It is intended to answer roster, profile, AVA, points/SWC, Lieutenant, specialist, hacking/network, deployment, peripheral and Fireteam questions without reopening Army.

Sources used:

- Corvus Belli Army-derived revision `7.26246.159` from `massayoshi/infinity-army-backup` commit `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b` (`army: N5.3 + ITS18`, 2026-09-03).
- Versioned source: `n5/shindenbutai/7.26246.159.json`, blob `3b48c5df4a55cb9cb54bf1053e00e77e939cf12b`.
- Aggregate source: `n5/shindenbutai/shindenbutai.json`, blob `75662995dc103c81c41a2d076bea0ef89b2c6e1d` at the pinned source commit.
- InfinityDB normalization/semantics: commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + N5 FAQ v0.1.

Coverage notes:

- Covers **36 standard Shindenbutai roster entries** explicitly assigned to faction `1102` by the current Army source.
- `Kaizoku Spec-Ops` (ID `1924`) and `JSA Team-Ops` (ID `1938`) are optional-mode entries and are kept separate from the standard roster.
- Generic Soldiers-of-Fortune / mercenary-catalogue objects with an empty `factions` array are excluded. Explicit Shindenbutai entries such as Monstruckers, Triphammer, Warcor, Sāchā, Ioann Bann and Ruby Monday are retained.
- Linked Reinforcement army ID: **1199**. Reinforcement-only profiles and Fireteams remain separate from this Main reference.
- Army raw Fireteam `DUO: 256` is the source sentinel for effectively unlimited Duo formations, not a literal limit of 256.
- Disabled subordinate forms/peripherals such as the Mechazoid's Kobaruto and the Triphammer's TurtleMek are documented with their parent unit and are not counted as independent roster entries.
- `FTO` and specific profile restrictions are preserved wherever the Fireteam chart relies on them.

## Sectorial summary

| Field | Value |
|---|---|
| Sectorial | Shindenbutai |
| Parent faction | JSA (`1101`) |
| Army ID | `1102` |
| Rules baseline | N5.3 + FAQ v0.1 |
| Standard Main roster entries | 36 |
| Optional-mode entries | Kaizoku Spec-Ops; JSA Team-Ops |
| Reinforcement roster | Army ID `1199` |
| Core | up to 1 |
| Haris | up to 1 |
| Duo | unlimited/source `256` sentinel |
| Fireteam families | Senku; Bushi-tai; Sayō (Action); Yamabushi; Mechazoid |
| Explicit Wildcards | Shurayuki; Yuriko Oda FTO |

## Fireteam chart limits and sectorial-level restrictions

Current army-wide limits: **Core 1; Haris 1; Duo Unlimited (`256`)**. See the November 25 chart for current family membership, exact chart restrictions and required-choice rows.

## Standard roster index

> Fireteam annotations in this profile index retain the earlier roster pin; the November 25 chart and its reverse index supersede them wherever they differ.

| Unit | Unit ID | AVA | Type | Classification | Regularity | Primary hooks |
|---|---:|---:|---|---|---|---|
| Tokusetsu Butai | 158 | 2 | LI | Support | Regular | Doctor/Engineer |
| Senku Troops | 1817 | 5 | LI | Line Troops | Regular | cheap orders, Lt, FO, Paramedic, Commlink |
| Nokizaru Unit | 1826 | 2 | SK | Spec. Trained | Regular | MSV1, KHD/FO, mobile skirmisher |
| Shurayuki | 1829 | 1 | MI | Veteran | Regular | elite CC, NWI, Wildcard `(Senku)` |
| Kurayami Ninjas | 1825 | 2 | SK | Spec. Trained | Regular | Hidden Deployment, HD, mines |
| Mechazoid Sōkōrentai | 1788 | 2 | TAG | Mechanized | Regular | TacAware TAG, Lt, Kobaruto, Duo |
| Robio Aibōt | 1833 | 1 | REM | Support | Regular | cheap Repeater |
| Hatamoto Imperial Guard | 1823 | 2 | HI | Headquarters | Regular | NCO, specialist, Lt +1 Order/+1 SWC |
| Warcors | 50 | 1 | LI | Mercenary | Irregular | Flash Pulse ARO |
| Metsuke Officers | 1818 | 1 | LI | Headquarters | Regular | Strategos Lt / Lt +1 Order, Counterintelligence |
| Yáoxiè Rui Shi | 159 | 2 | REM | Support | Regular | MSV attack REM, Sayō member |
| Monstruckers | 1333 | 1 | LI | Mercenary | Irregular | Engineer, Drop Bears/turret |
| Uran Aibōt | 1832 | 1 | REM | Support | Regular | Guided Missile Launcher |
| Yamabushi | 1824 | 2 | WB | Mercenary | Regular | FTO or camo assault profiles |
| Shizoku Kōgeki-tai | 1822 | 2 | HI | Veteran | Regular | heavy attack; FTO or Strategic Deployment |
| Kaizoku Yuriko Oda | 1019 | 1 | LI | Character | Regular | Engineer, mines, Wildcard FTO |
| Yojimbo, Motorized Sword for Hire | 224 | 1* | WB | Character | Irregular + Impetuous | smoke grenades/launcher, Koalas, fast CC |
| Saito Togan | 668 | 1 | SK | Character | Regular | HD/camo, smoke, elite CC |
| Yojimbo, Sword for Hire | 1834 | 1* | WB | Character | Irregular + Impetuous | smoke, Koalas, CC |
| Garon Aibōt | 1831 | 1 | REM | Support | Regular | Total Reaction, HMG/Mk12/smoke GL |
| Triphammer | 1569 | 1 | TAG | Mercenary | Regular | TacAware TAG, TurtleMek |
| Teishin Guntai | 1820 | 2 | MI | Spec. Trained | Regular | Combat Jump, HD/KHD/FO |
| Taguraidā TAG Support Pilots | 1828 | 1 | LI | Support | Regular | TAG support specialist; Senku FT |
| Yáoxiè Lù Duān | 160 | 2 | REM | Support | Regular | Holoprojector, MSV1, E/M |
| Jizamurai Hanryodan | 1821 | 5 | MI | Elite | Regular | primary Bushi-tai body, flexible assault |
| Atom Aibōt | 1830 | 1 | REM | Support | Regular | Sensor, FO, Repeater; Mechazoid Duo |
| Aïda Swanson | 1160 | 1 | LI | Character | Regular | FTO/mines or solo FD profile |
| S.T.R.S. Tanuki Team | 1819 | 5 | MI | Veteran | Regular | CoC, Specialist Operative, hacker, MSV2 weapons, Lt |
| Yáopú Pangguling | 162 | 1 | REM | Support | Regular | Baggage/EVO/Repeater/TR |
| Kyojin Killers | 1827 | 2 | SK | Spec. Trained | Irregular | forward assault, templates |
| Yáozăo | 161 | 3 | REM | Support | Peripheral | Servant |
| Raiden Seibutai | 167 | 3 | MI | Elite | Regular | Hidden Deployment, Minelayer, HRL/ML |
| Ninjas | 135 | 1 | SK | Spec. Trained | Regular | Hidden Deployment, HD/KHD/FO |
| Sāchā, Xenotech Hunters | 1874 | 1 | LI | Mercenary | Irregular | cheap specialist, E/M grenades |
| Ioann Bann | 1940 | 1 | WB | Character | Irregular + Impetuous | Dog-Warrior, Sayō/Yamabushi FT |
| Kazurabā Ruby Monday | 1890 | 1 | HI | Character | Irregular | durable specialist, Adhesive/E/M |

`*` The two Yojimbo entries are alternate identities of the same character and are mutually exclusive; see **Character/relation constraints**.

## Unit details

### Tokusetsu Butai

**Unit ID:** 158  
**Slug:** `tokusetsu-butai`  
**AVA:** 2  
**Type:** LI · Support Troops · Regular

| MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10-10 | 15 | 11 | 10 | 13 | 1 | 0 | 1 | 2 |

**Common:** Courage.

| Profile ID | Pts | SWC | Loadout / profile-specific rules |
|---:|---:|---:|---|
| 1 | 14 | 0 | **EISEI Doctor**; Combi Rifle, Pistol, CCW; MediKit |
| 2 | 14 | 0 | **KOHEI Engineer**; Combi Rifle, D-Charges, Pistol, CCW; Deactivator, GizmoKit |
| 3 | 15 | 0 | KOHEI Engineer as above + Deployable Cover |
| 4 | 17 | 0 | KOHEI Engineer as above + Armed Turret (Combi Rifle) |

**Profile verification (2026-12-03):** User-provided Infinity Army screenshot confirms all four profiles, costs, SWC, Courage, AVA and characteristics. Army displays MOV 4-4 inches (10-10 cm in the pinned table) and VITA 1 (shown under W in the legacy table header). All three KOHEI Engineer profiles retain D-Charges, Deactivator and GizmoKit; the 15-point profile adds Deployable Cover and the 17-point profile adds an Armed Turret (Combi Rifle).

### Senku Troops

**Unit ID:** 1817 · **Slug:** `senku-troops` · **AVA:** 5 · **LI / Line Troops / Regular**  
`MOV 10-10 | CC 15 | BS 11 | PH 10 | WIP 12 | ARM 0 | BTS 3 | W 1 | S 2`. Courage.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 9 | 0 | Combi Rifle, Pistol, CCW |
| 2 | 17 | 1 | HMG, Pistol, CCW |
| 3 | 11 | 0 | Shock Marksman Rifle, Pistol, CCW |
| 4 | 11 | 0 | Combi Rifle, Pistol, CCW; **Commlink, Specialist Operative** |
| 6 | 10 | 0 | Combi Rifle, Flash Pulse, Pistol, CCW; **Forward Observer** |
| 7 | 11 | 0 | Combi Rifle, Pistol, CCW; **Paramedic, MediKit** |
| 8 | 9 | 0.5 | Combi Rifle, Pistol, CCW; **Lieutenant** |

### Nokizaru Unit

**Unit ID:** 1826 · **Slug:** `nokizaru-unit` · **AVA:** 2 · **SK / Spec. Trained / Regular**  
`MOV 10-10 | CC 23 | BS 12 | PH 12 | WIP 13 | ARM 0 | BTS 6 | W 1 | S 2`. MSV1; Martial Arts L3, Mimetism (-3), Stealth, Climbing Plus, Terrain (Zero-G), Courage and mobility/defence modifiers as encoded by source.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 30 | 0 | MULTI Marksman Rifle, Silenced Pistol, Shock CCW |
| 2 | 27 | 0 | SMG, Shock Mine, D-Charges, Silenced Pistol, Shock CCW; **KHD** |
| 3 | 25 | 0 | SMG, Flash Pulse, Shock Mine, D-Charges, Silenced Pistol, Shock CCW; **FO** |

### Shurayuki

**Unit ID:** 1829 · **Slug:** `shurayuki` · **AVA:** 1 · **MI / Veteran / Regular**  
`MOV 10-10 | CC 23 | BS 12 | PH 12 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Holomask, X-Visor; Martial Arts L4, NWI, Stealth, Immunity (Shock), Religious Troop.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 30 | 0 | MULTI Rifle, Nanopulser, Pistol, Viral CCW |

**Fireteam:** explicit Wildcard, counts as **Senku**.

### Kurayami Ninjas

**Unit ID:** 1825 · **Slug:** `kurayami-ninjas` · **AVA:** 2 · **SK / Spec. Trained / Regular**  
`MOV 10-10 | CC 22 | BS 11 | PH 13 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Bangbomb (+4); Martial Arts L2, Hidden Deployment, Infiltration, Mimetism (-3), Surprise Attack (-3), Stealth, Super-Jump, Terrain (Zero-G).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 22 | 0 | SMG, Viral Mine, Pistol, DA CCW |
| 2 | 26 | 0.5 | Light Shotgun, Viral Mine, D-Charges, Pistol, DA CCW; **Hacking Device** |
| 3 | 23 | 0.5 | SMG, Viral Mine, Pistol, DA CCW; **Minelayer** |

### Mechazoid Sōkōrentai

**Unit ID:** 1788 · **Slug:** `mechazoid-sokorentai` · **AVA:** 2 · **TAG / Mechanized / Regular**  
`MOV 15-10 | CC 23 | BS 13 | PH 15 | WIP 13 | ARM 6 | BTS 6 | STR 3 | S 6`. Hackable; ECM: Guided (-6); Martial Arts L2, BS Attack (SR-1), Tactical Awareness, Combat Instinct, Stealth, Climbing Plus, Religious Troop.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 66 | 1.5 | AP HMG, Pulzar, Panzerfaust, EXP CCW; **Tactical Awareness**; Kobaruto |
| 2 | 69 | 1.5 | Spitfire MULTI, Pulzar, Panzerfaust, EXP CCW; **Tactical Awareness**; Kobaruto |
| 3 | 69 | 1.5 | Profile 2; **Lieutenant + Tactical Awareness**; Kobaruto |

**Kobaruto Hojo-Bot:** disabled subordinate/Ancillary peripheral, `MOV 10-10 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`; Specialist Operative and Peripheral (Ancillary). It is not a separate roster selection.

### Robio Aibōt

**Unit ID:** 1833 · **Slug:** `robio-aib-t` · **AVA:** 1 · **REM / Support / Regular**  
`MOV 15-15 | CC 13 | BS 8 | PH 11 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Repeater, Remote Presence, Mimetism (-3), Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 7 | 0 | Flash Pulse, PARA CCW (-3) |

### Hatamoto Imperial Guard

**Unit ID:** 1823 · **Slug:** `hatamoto-imperial-guard` · **AVA:** 2 · **HI / Headquarters / Regular**  
`MOV 15-5 | CC 23 | BS 13 | PH 13 | WIP 13 | ARM 2 | BTS 6 | W 2 | S 2`. Hackable; Nanoscreen, X-Visor; Martial Arts L4, Natural Born Warrior, Combat Instinct, Mimetism (-3), Specialist Operative, Stealth, Frenzy. **Every current loadout has NCO.**

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 34 | 0 | Plasma Carbine, Heavy Pistol, Monofilament CCW, E/M CCW; **NCO** |
| 2 | 40 | 1 | Red Fury, Heavy Pistol, Monofilament CCW, E/M CCW; **NCO** |
| 3 | 41 | 1.5 | Spitfire, Heavy Pistol, Monofilament CCW, E/M CCW; **NCO** |
| 4 | 36 | **+1** | Profile 1; **Lieutenant (+1 Order), NCO** |
| 5 | 38 | **+1** | Profile 2; **Lieutenant (+1 Order), NCO** |
| 6 | 39 | **+1** | Profile 3; **Lieutenant (+1 Order), NCO** |

### Warcors

**Unit ID:** 50 · **Slug:** `warcors-war-correspondents` · **AVA:** 1 · **LI / Mercenary / Irregular**  
`MOV 10-10 | CC 11 | BS 9 | PH 11 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Journalist.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); **360º Visor** |
| 2 | 3 | 0 | Flash Pulse, Stun Pistol, PARA CCW (-3); **Sixth Sense** |

### Metsuke Officers

**Unit ID:** 1818 · **Slug:** `metsuke-officers` · **AVA:** 1 · **LI / Headquarters / Regular**  
`MOV 10-10 | CC 21 | BS 12 | PH 12 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Holoprojector; Martial Arts L2, Counterintelligence, Surprise Attack (-3), Stealth, Immunity (Shock).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 22 | 0 | MULTI Rifle, Flash Pulse, Heavy Pistol, Shock CCW; **Lieutenant, Strategos L1** |
| 2 | 23 | 0 | Same weapons; **Lieutenant (+1 Order)** |

### Yáoxiè Rui Shi

**Unit ID:** 159 · **Slug:** `yaoxie-rui-shi` · **AVA:** 2 · **REM / Support / Regular**  
`MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | STR 1 | S 4`. Remote Presence, Courage.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 23 | 1 | Spitfire, PARA CCW (-3); **MSV2** |
| 2 | 21 | 0.5 | Red Fury, Mine Dispenser, PARA CCW (-3); **MSV1** |

### Monstruckers

**Unit ID:** 1333 · **Slug:** `monstruckers` · **AVA:** 1 · **LI / Mercenary / Irregular**  
`MOV 10-10 | CC 16 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Engineer, Climbing Plus; Deactivator, GizmoKit.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 15 | 0 | Boarding Shotgun, Adhesive Launcher Rifle, E/M Grenades, Pistol, CCW |
| 2 | 12 | 0 | SMG, Chain Rifle, Drop Bears, Pistol, CCW |
| 3 | 15 | 0 | SMG, Chain Rifle, Drop Bears, Armed Turret (AP Rifle), Pistol, CCW |
| 4 | 16 | 0 | Rifle, Light Shotgun, Akrylat-Kanone, D-Charges, Pistol, CCW; **360º Visor** |

### Uran Aibōt

**Unit ID:** 1832 · **Slug:** `uran-aib-t` · **AVA:** 1 · **REM / Support / Regular**  
`MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Remote Presence, Courage, BS Attack (Guided).

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 16 | 1.5 | Missile Launcher, PARA CCW (-3) |

### Yamabushi

**Unit ID:** 1824 · **Slug:** `yamabushi` · **AVA:** 2 · **WB / Mercenary / Regular**  
`MOV 15-5 | CC 23 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L3, Forward Deployment (+10), Mimetism (-3), Stealth, Frenzy, Dogged, Religious Troop, CC Attack (Shock).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 15 | 0 | **FTO**; Chain Rifle, Panzerfaust, Heavy Pistol, DA CCW |
| 2 | 16 | 0 | **FTO**; Chain Rifle, Tactical Bow, Heavy Pistol, DA CCW; **Paramedic, MediKit** |
| 3 | 16 | 0 | Chain Rifle, Panzerfaust, Heavy Pistol, DA CCW; **Camouflage (1 Use)** |
| 4 | 16 | 0 | Chain Rifle, Tactical Bow, Shock Mine, Heavy Pistol, DA CCW; **Camouflage (1 Use)** |
| 5 | 17 | 0 | Chain Rifle, Tactical Bow (+1B), Panzerfaust, Heavy Pistol, DA CCW; **Camouflage (1 Use)** |

### Shizoku Kōgeki-tai

**Unit ID:** 1822 · **Slug:** `shizoku-kogeki-tai` · **AVA:** 2 · **HI / Veteran / Regular**  
`MOV 15-5 | CC 22 | BS 13 | PH 14 | WIP 13 | ARM 5 | BTS 6 | W 2 | S 2`. Hackable; Martial Arts L3, Berserk, Mimetism (-3), Stealth, Frenzy.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 43 | 1.5 | **FTO**; AP HMG, Chain Rifle, Pistol, AP+DA CCW |
| 2 | 33 | 1.5 | **FTO**; Heavy Rocket Launcher (+1B), Assault Pistol, AP+DA CCW |
| 3 | 38 | 1.5 | Heavy Rocket Launcher (+1B), Assault Pistol, AP+DA CCW; **Strategic Deployment** |

### Kaizoku Yuriko Oda

**Unit ID:** 1019 · **Slug:** `keisotsu-kaizoku-yuriko-oda` · **AVA:** 1 · **LI / Character / Regular**  
`MOV 10-10 | CC 15 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Engineer, Mimetism (-3), Minelayer; Deactivator, GizmoKit.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 25 | 0 | **FTO**; Combi Rifle, E/Mitter, D-Charges, Shock Mine, Pistol, CCW |
| 2 | 23 | 0 | **FTO**; Combi Rifle, Panzerfaust, D-Charges, Shock Mine, Pistol, CCW |
| 3 | 28 | 0.5 | Profile 1 weapons; **Forward Deployment (+20)**; non-FTO |

**Wildcard:** only FTO profiles; source counts-as `(Senku, Sayō)`.

### Yojimbo, Motorized Sword for Hire

**Unit ID:** 224 · **Slug:** `yojimbo-motorized-sword-for-hire` · **AVA:** 1 shared by identity · **WB / Character / Irregular + Impetuous**  
`MOV 20-15 (8-6 in) | CC 24 | BS 12 | PH 14 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 4`. Motorcycle; Courage, Dodge (+2 inches), Immunity (Critical), Limited Cover, Martial Arts L4, Mimetism (-3), Minelayer, NWI.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 741 | 20 | 0 | Contender (+1B), Nanopulser, Smoke Grenades, Smoke Grenade Launcher, CrazyKoala, Pistol, DA CCW (PS=3) |

**Profile correction (4 December 2026):** user-supplied Army screenshot confirms the full skill list and loadout, including Smoke Grenade Launcher, Mimetism (-3), Dodge (+2 inches), Courage, Immunity (Critical), and DA CCW (PS=3). Dodge bonus is distance, not PH.

Only one Yojimbo identity may appear in an Army List.

### Saito Togan

**Unit ID:** 668 · **Slug:** `saito-togan` · **AVA:** 1 · **SK / Character / Regular**  
`MOV 10-10 | CC 24 | BS 11 | PH 13 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Bangbomb (+4); Martial Arts L4, Camouflage, Hidden Deployment, Infiltration, Mimetism (-6), Surprise Attack (-3), Stealth.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 33 | 0 | T2 Boarding Shotgun, Smoke Grenades, Pistol, EXP CCW |

### Yojimbo, Sword for Hire

**Unit ID:** 1834 · **Slug:** `yojimbo-sword-for-hire` · **AVA:** 1 shared by identity · **WB / Character / Irregular + Impetuous**  
`MOV 15-5 (6-2 in) | CC 24 | BS 12 | PH 14 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Courage, Dodge (+1 inch), Immunity (Critical), Martial Arts L4, Minelayer, No Cover, NWI, Stealth.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 19 | 0 | Contender (+1B), Nanopulser, Smoke Grenades, CrazyKoala, Pistol, DA CCW (PS=3) |

**Profile correction (4 December 2026):** user-supplied Army screenshot confirms Courage, Dodge (+1 inch), Immunity (Critical), and DA CCW (PS=3); no Smoke Grenade Launcher or Mimetism on this foot profile. Dodge bonus is distance, not PH.

Mutually exclusive with Motorized Yojimbo and linked Reinforcement identities.

### Garon Aibōt

**Unit ID:** 1831 · **Slug:** `garon-aib-t` · **AVA:** 1 · **REM / Support / Regular**  
`MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. 360º Visor, Remote Presence, Total Reaction, Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 23 | 1 | HMG, PARA CCW (-3) |
| 2 | 21 | 0 | Mk12, PARA CCW (-3) |
| 3 | 16 | 0 | Thunderbolt, Smoke Grenade Launcher, PARA CCW (-3) |

### Triphammer, Repurposed Industrial TAG

**Unit ID:** 1569 · **Slug:** `triphammers-repurposed-industrial-tags` · **AVA:** 1 · **TAG / Mercenary / Regular**

| State | MOV | CC | BS | PH | WIP | ARM | BTS | STR | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full Power | 15-10 | 17 | 13 | 16 | 12 | 7 | 3 | 3 | 7 |
| Battle-Ravaged | 10-10 | 15 | 12 | 14 | 12 | 4 | 0 | 3 | 7 |

**Both states:** Booty, BS Attack (SR-1), CC Attack (Anti-materiel), Dodge (PH=9), Tactical Awareness. **Full Power only:** GizmoKit (PH=10), Transmutation (2). **Battle-Ravaged:** GizmoKit (PH=9). Each current profile includes a **TurtleMek Ancillary Remote Unit**. Native PH16/14 does not replace the fixed Dodge or GizmoKit values. Both state profiles and all four loadouts confirmed against the user-supplied Army screenshot (2026-12-04).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 2 | 53 | 1.5 | AP Spitfire, Heavy Flamethrower, AP CCW (PS=4); **Tactical Awareness** |
| 3 | 52 | 1.5 | AP Spitfire, Chain-colt (+1B), AP CCW (PS=4); **Tactical Awareness** |
| 4 | 52 | 0 | Heavy Shotgun, Thunderbolt (+1B), AP CCW (PS=4); **Tactical Awareness** |
| 5 | 48 | 0 | Heavy Shotgun, Heavy Rocket Launcher, Panzerfaust (+1B), AP CCW (PS=4); **Tactical Awareness** |

**TurtleMek:** disabled subordinate/Ancillary peripheral (`MOV 15-10 | PH 10 | WIP 12 | ARM 0 | BTS 3 | STR 1 | S 1`), Specialist Operative; not an independent roster choice.

### Teishin Guntai

**Unit ID:** 1820 · **Slug:** `teishin-guntai` · **AVA:** 2 · **MI / Spec. Trained / Regular**  
`MOV 10-10 | CC 21 | BS 11 | PH 12 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Martial Arts L1, Combat Jump, Parachutist, Stealth, Super-Jump (Jet Propulsion).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 19 | 0 | Boarding Shotgun, D-Charges, Shock Mine, Pistol, Shock CCW |
| 2 | 23 | 0.5 | Boarding Shotgun, D-Charges, Pistol, Shock CCW; **Hacking Device** |
| 3 | 21 | 0 | Boarding Shotgun, D-Charges, Pistol, Shock CCW; **KHD** |
| 4 | 19 | 0 | SMG, Flash Pulse, D-Charges, Shock Mine, Pistol, Shock CCW; **FO** |

### Taguraidā, JSA TAG Support Pilots

**Unit ID:** 1828 · **Slug:** `taguraida-jsa-tag-support-pilots` · **AVA:** 1 · **LI / Support / Regular**  
`MOV 10-10 | CC 21 | BS 12 | PH 12 | WIP 13 | ARM 0 | BTS 0 | W 1 | S 2`. Courage, Martial Arts L1, Stealth, TAGCom (`Dodge PH+3`, `GizmoKit PH+1`).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 12 | 0 | `MECHAZOID PILOT`; Light Shotgun, Pistol, DA CCW (PS=7); **Specialist Operative**, GizmoKit |

**TAGCom:** While Taguraidā is deployed and non-Null, all TAGs in its Combat Group receive Dodge (PH+3) and GizmoKit (PH+1), including GizmoKit applications by other allied troops. Taguraidā carries its own GizmoKit independently of TAGCom, but does not have Engineer. Profile verified against the user-supplied Army screenshot and subsequent confirmation (2026-12-03). See [TAGCom](https://infinitythewiki.com/TAGCom) and [GizmoKit](https://infinitythewiki.com/GizmoKit).

### Yáoxiè Lù Duān

**Unit ID:** 160 · **Slug:** `yaoxie-lu-duan` · **AVA:** 2 · **REM / Support / Regular**  
`MOV 15-10 | CC 13 | BS 12 | PH 10 | WIP 13 | ARM 1 | BTS 6 | STR 1 | S 4`. Holoprojector, MSV1; Remote Presence, Surprise Attack (-3), Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 24 | 0 | Mk12, Heavy Flamethrower, E/M Mine, PARA CCW (-3) |
| 2 | 20 | 0 | Thunderbolt, E/M Carbine, E/M Mine, PARA CCW (-3) |

### Jizamurai Hanryodan

**Unit ID:** 1821 · **Slug:** `jizamurai-hanryodan` · **AVA:** 5 · **MI / Elite / Regular**  
`MOV 15-5 | CC 23 | BS 12 | PH 13 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. Martial Arts L3, Combat Instinct, Mimetism (-3), Stealth, Climbing Plus, Immunity (Shock), Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 21 | 0 | Light Shotgun, Pistol, DA CCW |
| 2 | 21 | 0 | Light Shotgun, Pistol, E/M CCW |
| 3 | 24 | 0 | Light Shotgun, E/Mitter, Pistol, DA CCW |
| 4 | 24 | 0 | Light Shotgun, Thunderbolt, Pistol, DA CCW |
| 5 | 22 | 0 | SMG, Pistol, DA CCW |

### Atom Aibōt

**Unit ID:** 1830 · **Slug:** `atom-aib-t` · **AVA:** 1 · **REM / Support / Regular**  
`MOV 15-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 3`. Repeater, Deactivator; Triangulated Fire, Forward Observer, Remote Presence, Courage.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 15 | 0 | Combi Rifle, Flash Pulse, PARA CCW (-3); **Sensor** |
| 2 | 17 | 0 | Combi Rifle, Flash Pulse (+1B), PARA CCW (-3) |

### Aïda Swanson

**November 25 profile correction (overrides archived fields):** CC 21; Minelayer (2), Viral CC Weapon (PS=6) on both options. SMG (+1B) 25 pts, Camouflage (1 Use)/Surprise Attack (-3) replaces Decoy (2).

**Unit ID:** 1160 · **Slug:** `aida-swanson` · **AVA:** 1 · **LI / Character / Regular**  
`MOV 10-10 | CC 21 | BS 12 | PH 11 | WIP 13 | ARM 1 | BTS 3 | W 1 | S 2`. Martial Arts L2, Forward Deployment (+10), Mimetism (-3), Stealth.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 25 | 0.5 | SMG (+1B), Viral Mine, Viral Pistol, Viral CC Weapon (PS=6); **Minelayer (2)**, Camouflage (1 Use), Surprise Attack (-3); non-FTO |
| 2 | 21 | 0 | **FTO**; SMG, Viral Mine, Viral Pistol, Viral CC Weapon (PS=6); **Minelayer (2)** |

### S.T.R.S. Tanuki Team

**Unit ID:** 1819 · **Slug:** `s-t-r-s-tanuki-team` · **AVA:** 5 · **MI / Veteran / Regular**  
`MOV 10-10 | CC 17 | BS 13 | PH 11 | WIP 13 | ARM 2 | BTS 3 | W 1 | S 2`. Dodge (+3), Warhorse, Number 2, Immunity (Shock), Terrain (Total).

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 18 | 0 | Boarding Shotgun, Chain-colt, Flash Pulse, Pistol, CCW; **Chain of Command** |
| 2 | 19 | 0 | MULTI Rifle, D-Charges, Pistol, CCW; **Specialist Operative**, Deactivator, GizmoKit |
| 3 | 20 | 0.5 | SMG, Pitcher, Disco Baller, Pistol, CCW; **Hacking Device** |
| 4 | 20 | 0 | Boarding Shotgun, Contender, Pistol, CCW; **Paramedic, MediKit** |
| 5 | 29 | 1.5 | HMG, Pistol, CCW; **MSV2** |
| 6 | 27 | 1.5 | MULTI Sniper Rifle, Pistol, CCW; **MSV2** |
| 7 | 29 | 1 | HMG, Pistol, CCW; **MSV2, Lieutenant** |

**Profile correction (4 December 2026):** user-provided Army screenshot confirms Dodge (+3) on the chassis and Specialist Operative (not Engineer) on profile 2. Its Deactivator and GizmoKit do not grant the Engineer skill. Costs and other printed loadouts are unchanged.

### Yáopú Pangguling

**Unit ID:** 162 · **Slug:** `yaopu-pangguling` · **AVA:** 1 · **REM / Support / Regular**  
`MOV 10-10 | CC 13 | BS 11 | PH 10 | WIP 13 | ARM 2 | BTS 3 | STR 1 | S 4`. Baggage, Remote Presence, Courage.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 8 | 0 | PARA CCW (-3); **Repeater, Deactivator** |
| 2 | 14 | 0.5 | PARA CCW (-3); **EVO Hacking Device** |
| 3 | 17 | 0 | Combi Rifle, PARA CCW (-3); **Repeater, Total Reaction** |
| 4 | 12 | 0 | **FTO label in profile**; Light Shotgun, PARA CCW (-3); Repeater |

**Important:** the current Shindenbutai Fireteam chart does not include Pangguling. Its FTO profile label alone does not create Fireteam access here.

### Kyojin Killers

**Unit ID:** 1827 · **Slug:** `kyojin-killers` · **AVA:** 2 · **SK / Spec. Trained / Irregular**  
`MOV 10-10 | CC 21 | BS 11 | PH 13 | WIP 12 | ARM 0 | BTS 0 | W 1 | S 2`. CC Attack (+1B), Camouflage (1 Use), Forward Deployment (+20), Mimetism (-3), Surprise Attack (-3), Stealth, Super-Jump, Terrain (Total), Religious Troop.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 18 | 0 | Light Flamethrower, Contender, Pistol, DA CCW |
| 2 | 15 | 0 | Heavy Flamethrower, Flammenspeer, Pistol, DA CCW |

### Yáozăo

**Unit ID:** 161 · **Slug:** `yaozao` · **AVA:** 3 · **REM / Support / Peripheral**  
`MOV 15-10 | CC 11 | BS 8 | PH 10 | WIP 13 | ARM 0 | BTS 3 | STR 1 | S 1`. Peripheral (Servant), Mimetism (-3), Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 3 | 0 | PARA CCW (-3); Servant |

### Raiden Seibutai

**Unit ID:** 167 · **Slug:** `raiden-seibutai` · **AVA:** 3 · **MI / Elite / Regular**  
`MOV 10-10 | CC 16 | BS 13 | PH 11 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`. X-Visor; Hidden Deployment, Minelayer, Mimetism (-3), Surprise Attack (-3), Immunity (Shock), Courage.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 2 | 25 | 1.5 | Heavy Rocket Launcher, Shock Mine, Breaker Pistol, CCW |
| 3 | 33 | 2 | Missile Launcher, Shock Mine, Breaker Pistol, CCW |

### Ninjas

**Unit ID:** 135 · **Slug:** `ninjas` · **AVA:** 1 · **SK / Spec. Trained / Regular**  
`MOV 10-10 | CC 23 | BS 11 | PH 12 | WIP 13 | ARM 1 | BTS 0 | W 1 | S 2`. Martial Arts L3, Camouflage, Hidden Deployment, Infiltration, Mimetism (-6), Surprise Attack (-3), Stealth, Climbing Plus.

| Profile ID | Pts | SWC | Loadout / flags |
|---:|---:|---:|---|
| 1 | 24 | 0 | Tactical Bow (+1SD), Shock Mine, Pistol, DA CCW |
| 4 | 27 | 0 | SMG, Pistol, DA CCW |
| 5 | 31 | 1.5 | MULTI Sniper Rifle, Pistol, DA CCW |
| 6 | 33 | 0.5 | SMG, Pistol, DA CCW; **Hacking Device** |
| 7 | 26 | 0 | Tactical Bow (+1SD), Shock Mine, Pistol, DA CCW; **KHD** |
| 9 | 30 | 0.5 | Boarding Shotgun, Flash Pulse, Pistol, DA CCW; **FO** |

### Sāchā, Xenotech Hunters

**Unit ID:** 1874 · **Slug:** `sacha-xenotech-hunters` · **AVA:** 1 · **LI / Mercenary / Irregular**  
`MOV 10-10 | CC 17 | BS 11 | PH 12 | WIP 13 | ARM 0 | BTS 3 | W 1 | S 2`. Forward Deployment (+10), Booty, Specialist Operative, Climbing Plus, Terrain.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 6 | 0 | Flash Pulse, E/M Grenades (+1B), Stun Pistol (+1B), CCW |

### Ioann Bann, Varangian Dog-Warrior

**November 25 profile correction (overrides archived fields):** Dog-Warrior BTS 3; Chain Rifle (PS=6) replaces (+1B); classification Character; Grenades option 33 pts.

**Unit ID:** 1940 · **Slug:** `ioann-bann-varangian-dog-warrior` · **AVA:** 1 · **WB / Character / Irregular + Impetuous**

| State | MOV | CC | BS | PH | WIP | ARM | BTS | VITA | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dogface | 15-10 (6-4 in) | 22 | 11 | 14 | 13 | 2 | 3 | 3 | 2 |
| Dog-Warrior | 15-10 (6-4 in) | 23 | 11 | 16 | 13 | 4 | 3 | 3 | 6 |

**Both forms:** Berserk, BS Attack (-3), Dodge (+2"), Immunity (ARM), Impetuous, Martial Arts L3, No Cover, Religious Troop, Super-Jump.
**Dogface only:** Transmutation (1).

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 2 | 33 | 0 | Chain Rifle (PS=6), Viral Tactical Bow (+1SD), Grenades (PS=6), AP Heavy Pistol (+1B), AP+T2 CCW (PS=4) |

**Profile correction (4 December 2026):** user-provided Army screenshot confirms both forms' full skills and the Grenades and CCW PS overrides. Transmutation (1) changes form after the first Wound, with shared VITA; no Smoke Grenades. See [unit analysis](../../notes/factions/Shindenbutai/units/ioann-bann-varangian-dog-warrior.md).

### Kazurabā Ruby Monday

**November 25 profile correction (overrides archived fields):** Classification Character rather than Mercenary; cost and profiles unchanged.

**Unit ID:** 1890 · **Slug:** `kazuraba-ruby-monday` · **AVA:** 1 · **HI / Character / Irregular**  
`MOV 15-5 (6-2 in) | CC 18 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 6 | STR 2 | S 2`. Hackable; Booty, BS Attack (+1B), Climbing Plus, Dodge (+3), Immunity (IMM-B), Specialist Operative, Technorganic, Terrain (Total).

**Profile correction (4 December 2026):** user-provided Army screenshot confirms the full skill list above, including previously omitted Booty, BS Attack (+1B), Dodge (+3), and the Total qualifier on Terrain. Points, loadout, stats and classification remain unchanged.

| Profile ID | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 19 | 0 | Adhesive Launcher Rifle, Flash Pulse, E/M Grenades, Stun Pistol, CCW |

## Lieutenant and order-control index

| Unit/profile | Function |
|---|---|
| Senku profile 8 | cheap Lieutenant, 9 pts / 0.5 SWC |
| Mechazoid profile 3 | TAG Lieutenant plus Tactical Awareness, 69/1.5 |
| Hatamoto profiles 4–6 | Lieutenant **+1 Order**, **+1 SWC rebate**, and NCO; 36–39 pts |
| Metsuke profile 1 | Lieutenant + Strategos L1, 22/0 |
| Metsuke profile 2 | Lieutenant +1 Order, 23/0 |
| Tanuki profile 7 | HMG MSV2 Lieutenant, 29/1 |
| Tanuki profile 1 | Chain of Command |
| Hatamoto | NCO on every current profile |
| Mechazoid | Tactical Awareness on every current profile |
| Triphammer | Tactical Awareness on every current profile |
| Metsuke | Counterintelligence on chassis |

## Hacking and network index

### Hackers

- **Hacking Device:** Kurayami profile 2; Teishin profile 2; Tanuki profile 3; Ninja profile 6.
- **Killer Hacking Device:** Nokizaru profile 2; Teishin profile 3; Ninja profile 7.
- **EVO Hacking Device:** Pangguling profile 2.

### Network / projection

- **Pitcher:** Tanuki Hacker.
- **Repeaters:** Robio; Atom; Pangguling profiles 1, 3 and 4.
- **Sensor:** Atom profile 1.
- **Disco Baller:** Tanuki Hacker.
- **Guided weapon:** Uran Missile Launcher chassis is explicitly BS Attack (Guided).
- Shindenbutai does **not** have a broad Pitcher-heavy network: its main network is a small number of Repeaters plus the Tanuki Pitcher.

## Deployment / marker-state index

- **Combat Jump / Parachutist:** Teishin Guntai.
- **Hidden Deployment:** Kurayami Ninjas; Ninjas; Raiden.
- **Camouflage / marker pressure:** Yamabushi non-FTO profiles; Ninjas; Kurayami; Saito; Kyojin source package; Aïda solo profile via forward/minelayer tools.
- **Infiltration:** Kurayami, Ninjas, Saito.
- **Forward Deployment:** Yamabushi; Aïda; Sāchā; Yuriko non-FTO profile.
- **Holoprojector / Holomask:** Lù Duān; Metsuke; Shurayuki.

## Vision-control and sensor index

- **Smoke:** Yojimbo (both identities; motorized also has Smoke Grenade Launcher); Saito Togan; Garon profile 3 has Smoke Grenade Launcher; Ioann Bann has ordinary Grenades, not Smoke.
- **MSV2:** Rui Shi profile 1; Tanuki HMG/sniper/Lt profiles.
- **MSV1:** Nokizaru; Rui Shi profile 2; Lù Duān.
- **Sensor:** Atom profile 1.

## Canonical Fireteam definitions

**Source of truth — November 25, 2026:** [Army revision 7.26329.480](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/shindenbutai/7.26329.480.json), `fireteamChart`. This chart supersedes older Fireteam annotations and pre-November construction examples in this file; roster/profile data retains its separate source pin. This is the standard army chart, not Reinforcements.

| Core | Haris | Duo |
|---:|---:|---:|
| 1 | 1 | Unlimited (`256`) |

Min/max are per formation; `*` marks a required-choice row (at least one marked member where applicable), not a requirement to include every marked row. Parenthetical identities and FTO wording are preserved verbatim; Wildcards do not automatically count as other units. Apply AVA, optional-mode and general Fireteam restrictions (including Peripheral controllers), and compute Levels from matching identities, not total headcount.

### Senku Fireteams — HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SENKU | 1 | 5 | — | — | `senku-troops` |
| JIZAMURAI | 0 | 2 | — | — | `jizamurai-hanryodan` |
| HATAMOTO | 0 | 1 | — | — | `hatamoto-imperial-guard` |
| TAGURAIDĀ | 0 | 1 | — | — | `taguraida-jsa-tag-support-pilots` |
| KAIZOKU | 0 | 1 | — | Spec-Ops | `kaizoku-spec-ops` |

### Bushi-tai Fireteams — DUO / HARIS / CORE

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| JIZAMURAI | 1 | 5 | — | (Bushi-tai) | `jizamurai-hanryodan` |
| HATAMOTO | 0 | 2 | — | (Bushi-tai) | `hatamoto-imperial-guard` |
| SHIZOKU FTO | 0 | 1 | — | (Bushi-tai) | `shizoku-kogeki-tai` |
| YAMABUSHI FTO | 0 | 1 | — | — | `yamabushi` |

### Sayō (Action) Fireteams — DUO / HARIS

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| TANUKI | 0 | 3 | * | (Sayó) | `s-t-r-s-tanuki-team` |
| JIZAMURAI | 0 | 2 | — | — | `jizamurai-hanryodan` |
| YAMABUSHI FTO | 0 | 1 | — | (Sayó) | `yamabushi` |
| RUI SHI | 0 | 1 | — | (Sayó) | `yaoxie-rui-shi` |
| SHIZOKU | 0 | 1 | — | (Strategic Deployment) | `shizoku-kogeki-tai` |
| AÏDA SWANSON | 0 | 1 | — | FTO | `aida-swanson` |
| IOANN BANN | 0 | 1 | — | — | `ioann-bann-varangian-dog-warrior` |

### Yamabushi Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| YAMABUSHI FTO | 1 | 2 | — | — | `yamabushi` |
| IOANN BANN | 0 | 1 | — | (Yamabushi) | `ioann-bann-varangian-dog-warrior` |

### Mechazoid Fireteams — DUO

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| MECHAZOID | 1 | 2 | — | — | `mechazoid-sokorentai` |
| TANUKI | 0 | 1 | — | — | `s-t-r-s-tanuki-team` |
| ATOM AIBŌT | 0 | 1 | — | — | `atom-aib-t` |

### Wildcards

| Army chart member | Min | Max | Required choice | Comment / identity / restriction | Unit slug |
|---|---:|---:|:---:|---|---|
| SHURAYUKI | 0 | 1 | — | (Senku) | `shurayuki` |
| YURIKO ODA FTO | 0 | 1 | — | (Senku, Sayō) | `keisotsu-kaizoku-yuriko-oda` |

## Validated competitive Fireteam examples — 2026-11-19

> **Historical analysis:** these earlier compositions and costs have not been revalidated against the November 25 chart; use the current chart above/below for legality.

**Current recommendation policy:** three-trooper Core foundations only; larger legal configurations are optional expansion reference, not default recommendations. See [universal decision](../../notes/FT-listbuilding-learning.md#2026-12-10--three-trooper-core-default).

**Calculation baseline:** [Pinned Army backup 7.26246.159](https://github.com/massayoshi/infinity-army-backup/tree/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5), N5.3/ITS 18; [Fireteam formation](https://infinitythewiki.com/Fireteams%3A_Basic_Rules), [levels](https://infinitythewiki.com/Fireteam_Bonuses), [chart restrictions](https://infinitythewiki.com/Fireteams_Chart), [Peripheral (Ancillary)](https://infinitythewiki.com/Peripheral). An exact option ID is provided for every model; each quoted price is **points/SWC**. Team total is not an entire 300-point roster. `+1 SWC` Lieutenant options **increase army SWC allowance** and are not expenditure.

**Bonus level = most models with the same Unit name or matching bracketed counts-as label**, not automatically the number of models. L1 linked Orders; L2 BS Attack (+1 SD); L3 +3 Discover/+1 Dodge; L4 +1 BS; L5 Sixth Sense. Duo is **2** at creation, Haris **3**, Core **3–5**. Surviving two-model Haris is still a Haris, not a newly created Duo. Same Combat Group, coherency, no eligible marker/infiltration/airborne/suppressive/Null/Isolated troopers; deployed active Peripherals and their Controllers cannot be in a team (Ancillary exception described below).

**Legality:** maximum **1 Core, 1 Haris, unlimited Duos**. Senku Haris/Core requires ≥1 Senku; Bushi-tai Duo/Haris/Core requires ≥1 Jizamurai; Sayō Duo/Haris requires **Tanuki** (source says `required:true` although raw `min:0`); Yamabushi Duo needs Yamabushi **FTO opts 1–2**; Mechazoid Duo requires Mechazoid. Shizoku **FTO options 1–2** join **Bushi-tai**, but *only* **Strategic Deployment option 3** joins Sayō. Aïda enters Sayō **only as option 2 FTO**, and one-use-Camouflage Yamabushi do **not** link. Wildcards: Shurayuki counts as Senku; Yuriko Oda **FTO opts 1–2 only** counts as Senku/Sayō. Source's `(Sayó)` / `(Sayō)` typography denotes the same Sayō team.

**TAG caveat:** Mechazoid chart-listed Duos work only while its **Kobaruto Ancillary** is undeployed, Disconnected or Null; deployment/activation of the Ancillary ejects its Controller from the Fireteam. The Ancillary is **not a third member**.

**Evidence:** [#088](../../notes/battle-reports/081-090-n5-battle-report-tactical-analysis.md) explicitly used Bushi-tai Core + Tanuki/Rui Shi Haris but lost 3–8; [#224](../../notes/battle-reports/221-230-n5-battle-report-tactical-analysis.md) explicitly used Shizoku Strategic Deployment/Tanuki/Yamabushi Haris and Tanuki Duo; [#233](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md) recorded three Tanuki Haris (game ended early); [#134](../../notes/battle-reports/131-140-n5-battle-report-tactical-analysis.md) recorded Senku/Hatamoto/Jizamurai five-model Core. [Shindenbutai N5 faction-focus video](https://www.youtube.com/watch?v=wcwUiIkcxmU) discusses the faction and Fireteams, not a verification of every proposed loadout. [Tactical audit](../../notes/factions/Shindenbutai/shindenbutai-fireteams.md#battle-report-tested-army-shells-and-fireteam-audit-2026-11-03).

**Evidence categories:** Explicit/Reported = a team was narrated in an indexed report; Adapted = rules-legal choice inspired by that report without asserting identical loadouts; Proposed = validated option and rules theorycraft, not a proven match result. **Best** is an editorial judgment, not win-rate data. Costs below are drawn from the pinned Army options, and level from the current chart's equivalence labels.

| Members | Formation | Exact profiles, per-member points/SWC and option ID | Team total | FT level | Tactical role and evidence |
|---:|---|---|---|:---:|---|
| 2 | Duo: Sayō (Action) Fireteams | **Best Tanuki/Rui Shi** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Rui Shi MSV2 Spitfire **(23/1, option 1)** | **43 pts / 1.5 SWC** | **L2** | Both count as Sayō for L2; strong network/visor module. **Evidence:** Guide transcript-backed concept. |
| 2 | Duo: Sayō (Action) Fireteams | **Tanuki specialists** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Tanuki Specialist Operative D-Charges **(19/0, option 2)** | **39 pts / 0.5 SWC** | **L2** | Two matching Tanuki, L2. **Evidence:** Proposed. |
| 2 | Duo: Sayō (Action) Fireteams | **Strategic Deployment launcher** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Shizoku Strategic Deployment HRL **(38/1.5, option 3)** | **58 pts / 2 SWC** | **L1** | L1: Shizoku counts as (Strategic Deployment), not Sayō. Its *non-FTO* option 3 is required here. **Evidence:** Proposed. |
| 2 | Duo: Yamabushi Fireteams | **Yamabushi/Ioann** — Yamabushi FTO Tactical Bow Paramedic **(16/0, option 2)**; Ioann Bann Viral Bow **(33/0, option 2)** | **49 pts / 0 SWC** | **L2** | Ioann counts as Yamabushi here: L2; Ioann is Irregular and Impetuous. **Evidence:** Proposed. |
| 2 | Duo: Mechazoid Fireteams | **Mechazoid/Tanuki Specialist Operative** — Mechazoid AP HMG Tactical Awareness **(66/1.5, option 1)**; Tanuki Specialist Operative D-Charges **(19/0, option 2)** | **85 pts / 1.5 SWC** | **L1** | L1 TAG/GizmoKit specialist Duo (not Engineer); conditional on the Kobaruto Ancillary not being active. **Evidence:** Chart-listed, conditional. |
| 2 | Duo: Mechazoid Fireteams | **Mechazoid/Atom Sensor** — Mechazoid AP HMG Tactical Awareness **(66/1.5, option 1)**; Atom Sensor Combi **(15/0, option 1)** | **81 pts / 1.5 SWC** | **L1** | L1 anti-marker support Duo; Kobaruto Ancillary caveat applies. **Evidence:** Chart-listed, conditional. |
| 2 | Duo: Bushi-tai Fireteams | **Hatamoto/Jizamurai** — Hatamoto NCO Spitfire **(41/1.5, option 3)**; Jizamurai SMG **(22/0, option 5)** | **63 pts / 1.5 SWC** | **L2** | Both count as Bushi-tai for L2. Jizamurai is required. **Evidence:** Proposed. |
| 3 | Haris: Sayō (Action) Fireteams | **Best tested Tanuki/Rui Shi control** — Tanuki CoC Boarding Shotgun **(18/0, option 1)**; Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Rui Shi MSV2 Spitfire **(23/1, option 1)** | **61 pts / 1.5 SWC** | **L3** | Three Sayō-equivalent members, L3. **Evidence:** Explicit #088 (lost mission). |
| 3 | Haris: Sayō (Action) Fireteams | **Best Strategic Deployment approach** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Shizoku Strategic Deployment HRL **(38/1.5, option 3)**; Yamabushi FTO Tactical Bow Paramedic **(16/0, option 2)** | **74 pts / 2 SWC** | **L2** | Tanuki+Yamabushi count as Sayō, but Shizoku does not: L2. **Evidence:** Explicit #224. |
| 3 | Haris: Sayō (Action) Fireteams | **Three-Tanuki flexible Haris** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Tanuki CoC Boarding Shotgun **(18/0, option 1)**; Tanuki MSV2 MULTI Sniper **(27/1.5, option 6)** | **65 pts / 2 SWC** | **L3** | All three Tanuki, L3; each loadout is a separate profile. **Evidence:** Explicit #233 (early stop). |
| 3 | Haris: Bushi-tai Fireteams | **Compact Bushi-tai gun team** — Hatamoto NCO Red Fury **(40/1, option 2)**; Jizamurai SMG **(22/0, option 5)**; Shizoku FTO HRL **(33/1.5, option 2)** | **95 pts / 2.5 SWC** | **L3** | All count as Bushi-tai for L3. **Evidence:** Proposed. |
| 3 | Haris: Senku Fireteams | **Cheap Senku scoring guns** — Senku HMG **(17/1, option 2)**; Senku Forward Observer **(10/0, option 6)**; Senku Paramedic **(11/0, option 7)** | **38 pts / 1 SWC** | **L3** | Three Senku, L3; low-cost coherent Haris. **Evidence:** Proposed. |
| 3 | Haris: Sayō (Action) Fireteams | **Tanuki/Rui Shi/Aïda** — Tanuki Hacker Pitcher Disco **(20/0.5, option 3)**; Rui Shi MSV2 Spitfire **(23/1, option 1)**; Aïda Swanson FTO Viral Mine **(21/0, option 2)** | **64 pts / 1.5 SWC** | **L2** | Tanuki+Rui Shi give L2. Aïda must be option 2 FTO. **Evidence:** Proposed. |


### Optional Core expansions — reference only

These costed legal or historical expanded examples are **not standalone recommended Fireteams**. Start with a legal three-trooper Core containing the required anchor and intended role, then add fourth/fifth members individually if justified. Expanded costs/levels are not base costs. Actual report headcounts remain unchanged.

| Members | Formation | Exact profiles, per-member points/SWC and option ID | Team total | FT level | Tactical role and evidence |
|---:|---|---|---|:---:|---|
| 4 | Core: Bushi-tai Fireteams | **Best played four-model Bushi-tai** — Hatamoto NCO Spitfire **(41/1.5, option 3)**; Shizoku FTO HRL **(33/1.5, option 2)**; Yamabushi FTO Tactical Bow Paramedic **(16/0, option 2)**; Jizamurai SMG **(22/0, option 5)** | **112 pts / 3 SWC** | **L3** | Three Bushi-tai equivalents give L3, while Yamabushi FTO contributes a specialist without counting as Bushi-tai. **Evidence:** explicit four-member formation [#233](../../notes/battle-reports/231-240-n5-battle-report-tactical-analysis.md); game ended early. |
| 4 | Core: Senku Fireteams | **Four-body Senku + Shurayuki** — Senku HMG **(17/1, option 2)**; Senku Forward Observer **(10/0, option 6)**; Senku Paramedic **(11/0, option 7)**; Shurayuki MULTI Rifle **(30/0, option 1)** | **68 pts / 1 SWC** | **L4** | Shurayuki counts as Senku, so all four give L4. Efficient mixed shooting and specialists. **Evidence:** proposed. |
| 4 | Core: Bushi-tai Fireteams | **Four-body pure Bushi-tai** — Hatamoto LT +1 Order Plasma **(36/+1, option 4)**; Hatamoto NCO Red Fury **(40/1, option 2)**; Jizamurai SMG **(22/0, option 5)**; Shizoku FTO HRL **(33/1.5, option 2)** | **131 pts / 2.5 SWC, +1 SWC allowance** | **L4** | All four count as Bushi-tai; L4, not L5. Hatamoto Lieutenant adds +1 army SWC allowance. **Evidence:** proposed. |
| 5 | Core: Bushi-tai Fireteams | **Two-Hatamoto/Yamabushi five-model Core** — Hatamoto LT +1 Order Spitfire **(39/+1, option 6)**; Hatamoto NCO Red Fury **(40/1, option 2)**; Shizoku FTO HRL **(33/1.5, option 2)**; Yamabushi FTO Tactical Bow Paramedic **(16/0, option 2)**; Jizamurai SMG **(22/0, option 5)** | **150 pts / 2.5 SWC, +1 SWC allowance** | **L4** | L4, NOT L5: Yamabushi lacks Bushi-tai equivalence; LT grants +1 SWC allowance. **Evidence:** Reported structure #088, loadouts adapted. |
| 5 | Core: Bushi-tai Fireteams | **Best Level 5 Bushi-tai elite Core** — Hatamoto LT +1 Order Plasma **(36/+1, option 4)**; Hatamoto NCO Red Fury **(40/1, option 2)**; Shizoku FTO HRL **(33/1.5, option 2)**; Jizamurai SMG **(22/0, option 5)**; Jizamurai Thunderbolt **(24/0, option 4)** | **155 pts / 2.5 SWC, +1 SWC allowance** | **L5** | Five Bushi-tai-equivalent members give L5; expensive and Hackable. **Evidence:** Proposed. |
| 5 | Core: Senku Fireteams | **Best Level 5 Senku + Shurayuki Core** — Senku Combi Lieutenant **(9/0.5, option 8)**; Senku HMG **(17/1, option 2)**; Senku Forward Observer **(10/0, option 6)**; Senku Paramedic **(11/0, option 7)**; Shurayuki MULTI Rifle **(30/0, option 1)** | **77 pts / 1.5 SWC** | **L5** | Shurayuki counts as Senku; five matching members give L5. **Evidence:** Proposed. |
| 5 | Core: Senku Fireteams | **Three Senku/Hatamoto/Jizamurai Core** — Senku Forward Observer **(10/0, option 6)**; Senku Forward Observer **(10/0, option 6)**; Senku Forward Observer **(10/0, option 6)**; Hatamoto NCO Plasma **(34/0, option 1)**; Jizamurai Light Shotgun **(21/0, option 1)** | **85 pts / 0 SWC** | **L3** | Only three Senku qualify: L3; Hatamoto/Jizamurai do not count as Senku. **Evidence:** Reported shape #134; options reconstructed. |
| 5 | Core: Bushi-tai Fireteams | **Four Jizamurai + Hatamoto Core** — Jizamurai Light Shotgun DA **(21/0, option 1)**; Jizamurai Light Shotgun E/M **(21/0, option 2)**; Jizamurai Thunderbolt **(24/0, option 4)**; Jizamurai SMG **(22/0, option 5)**; Hatamoto NCO Red Fury **(40/1, option 2)** | **128 pts / 1 SWC** | **L5** | All five count as Bushi-tai, L5. **Evidence:** Proposed. |

## Unit → Fireteam access index

Derived from the November 25 chart above; omitted units have no chart slot. Profile restrictions and required-choice rules remain as charted.

| Unit | Army ID | Current chart access |
|---|---:|---|
| AÏDA SWANSON, Submondo Smuggler | 1160 | Sayō (Action) Fireteams (DUO/ HARIS): 0–1; AÏDA SWANSON FTO |
| ATOM Aibōt | 1830 | Mechazoid Fireteams (DUO): 0–1; ATOM AIBŌT |
| HATAMOTO Imperial Guard | 1823 | Senku Fireteams (HARIS/ CORE): 0–1; HATAMOTO<br>Bushi-tai Fireteams (DUO/ HARIS/ CORE): 0–2; HATAMOTO (Bushi-tai) |
| IOANN BANN, VARANGIAN DOG-WARRIOR | 1940 | Sayō (Action) Fireteams (DUO/ HARIS): 0–1; IOANN BANN<br>Yamabushi Fireteams (DUO): 0–1; IOANN BANN (Yamabushi) |
| JIZAMURAI Hanryodan | 1821 | Senku Fireteams (HARIS/ CORE): 0–2; JIZAMURAI<br>Bushi-tai Fireteams (DUO/ HARIS/ CORE): 1–5; JIZAMURAI (Bushi-tai)<br>Sayō (Action) Fireteams (DUO/ HARIS): 0–2; JIZAMURAI |
| KAIZOKU SPEC-OPS | 1924 | Senku Fireteams (HARIS/ CORE): 0–1; KAIZOKU Spec-Ops |
| KAIZOKU YURIKO ODA | 1019 | Wildcards: 0–1; YURIKO ODA FTO (Senku, Sayō) |
| MECHAZOID Sōkōrentai | 1788 | Mechazoid Fireteams (DUO): 1–2; MECHAZOID |
| S.T.R.S. TANUKI  Team | 1819 | Sayō (Action) Fireteams (DUO/ HARIS): 0–3 *; TANUKI (Sayó)<br>Mechazoid Fireteams (DUO): 0–1; TANUKI |
| SENKU Troops | 1817 | Senku Fireteams (HARIS/ CORE): 1–5; SENKU |
| SHIZOKU Kōgeki-tai | 1822 | Bushi-tai Fireteams (DUO/ HARIS/ CORE): 0–1; SHIZOKU FTO (Bushi-tai)<br>Sayō (Action) Fireteams (DUO/ HARIS): 0–1; SHIZOKU (Strategic Deployment) |
| SHURAYUKI Onna Koroshi-ya | 1829 | Wildcards: 0–1; SHURAYUKI (Senku) |
| TAGURAIDĀ, JSA TAG Support Pilots | 1828 | Senku Fireteams (HARIS/ CORE): 0–1; TAGURAIDĀ |
| YAMABUSHI | 1824 | Bushi-tai Fireteams (DUO/ HARIS/ CORE): 0–1; YAMABUSHI FTO<br>Sayō (Action) Fireteams (DUO/ HARIS): 0–1; YAMABUSHI FTO (Sayó)<br>Yamabushi Fireteams (DUO): 1–2; YAMABUSHI FTO |
| Yáoxiè RUI SHI | 159 | Sayō (Action) Fireteams (DUO/ HARIS): 0–1; RUI SHI (Sayó) |

## Optional-mode units

| Unit | ID | Mode | Normal Shindenbutai status |
|---|---:|---|---|
| Kaizoku Spec-Ops | 1924 | Spec-Ops | Optional only; may join FT-01 when the mode is enabled |
| JSA Team-Ops | 1938 | Team-Ops | Optional only |

Do not count either entry as an ordinary matched-play roster selection unless the corresponding optional mode is enabled.

## Character/relation constraints

The current source contains explicit relationship groups that must be preserved:

- Main **Yuriko Oda** (ID `1019`) is linked to source identity `1799` with `max: 1`. This prevents taking duplicate linked Yuriko identities across the relevant Main/Reinforcement construction.
- **Motorized Yojimbo** (ID `224`) and **Yojimbo, Sword for Hire** (ID `1834`) are in the same `max: 1` relation group together with linked identities `10224` and `11834`. Only one Yojimbo identity may be selected.

These restrictions are character-identity constraints, not AVA increases.

## Reinforcements boundary

Army links Shindenbutai to Reinforcement roster ID **1199**. Reinforcement-only profiles, AVA and Fireteam permissions remain outside this Main reference. Do not merge Reinforcement Fireteam permissions into the Main chart above.

The source relation hooks for Yuriko and Yojimbo continue across linked identities, so the Reinforcement boundary does not permit duplicate versions of those characters.

## Source-normalization and validation notes

- Standard roster count is **36 normal entries + 2 optional-mode entries**.
- Generic `merc-*` catalogue objects with empty `factions` arrays are excluded even though the aggregate dataset contains them. Explicit faction-`1102` mercenary/guest entries are retained.
- Source `DUO: 256` is normalized as effectively unlimited Duos.
- Senku and Jizamurai anchors use positive source `min` values despite `required: false`; those minimums are preserved.
- Sayō Tanuki has the inverse-looking source representation: `required: true` with `min: 0`. Both values are preserved; the required semantic is not erased.
- `Shizoku FTO` in Bushi-tai means profiles **1–2 only**. The Sayō `SHIZOKU (Strategic Deployment)` row maps to **profile 3 only**.
- `Yamabushi FTO` means profiles **1–2 only**.
- Sayō `AÏDA SWANSON` with comment `FTO` means **Aïda profile 2 only**.
- Wildcard `YURIKO ODA FTO` means **Yuriko profiles 1–2 only**.
- Pangguling profile 4 is labelled FTO in its unit data but the current Shindenbutai chart has no Pangguling row; no Fireteam access is inferred.
- Disabled Kobaruto/TurtleMek subordinate entries are not counted as independent roster selections.
- Main and Reinforcement roster `1199` remain separate except that source character-relation constraints still prevent duplicate identities.

## Provenance

- Sectorial ID: `1102`
- Parent faction: JSA (`1101`)
- Corvus Belli Army-derived revision: `7.26246.159`
- Source commit: `6b79f39a3abbf5cd3d837fb9dc65e411fc35244b` (`army: N5.3 + ITS18`)
- Army data changed on: 2026-09-03
- Versioned source: `n5/shindenbutai/7.26246.159.json`
- Versioned source blob: `3b48c5df4a55cb9cb54bf1053e00e77e939cf12b`
- Aggregate source: `n5/shindenbutai/shindenbutai.json`
- Aggregate source blob at pinned commit: `75662995dc103c81c41a2d076bea0ef89b2c6e1d`
- InfinityDB commit: `4e2662be3f43387fbae42b3790a711b3e98570c4`
- Rules baseline: N5.3 + N5 FAQ v0.1
- Generated / verified: 2026-10-16

**Tactical and purchasing analysis:** [Shindenbutai faction guide](../../notes/factions/_references/shindenbutai_refs.md#n53-tactical-cross-references-battle-reports-and-purchasing-audit). This file remains authoritative for roster, profiles, Fireteams, provenance and validation.
