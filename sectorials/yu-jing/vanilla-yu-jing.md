---
schema_version: 1
reference_type: sectorial
status: partial
sectorial_id: 201
sectorial_slug: yu-jing
sectorial_name: Vanilla Yu Jing
parent_faction: Yu Jing
rules_baseline: N5.3
army_source_version: "7.26246.158"
army_data_changed_on: 2026-09-03
infinitydb_commit: "4e2662be3f43387fbae42b3790a711b3e98570c4"
verified_on: 2026-10-15
fireteam_chart_source_version: "7.26329.478"
fireteam_chart_verified_on: 2026-12-11
coverage: "Complete standard vanilla Yu Jing roster membership/AVA, canonical vanilla Fireteam chart and reverse index, optional-mode hooks, and linked Daebak Force Reinforcement roster/Fireteam chart. Vanilla-specific RacerBot, Hulang, Krit Kokram and Hac Tao profile distinctions are recorded; remaining full vanilla loadout tables are source-linked pending inline projection."
---

# Vanilla Yu Jing

## November 2026 Army profile update

**Precedence:** These corrections replace conflicting archived profile values; unchanged fields retain the original pin. The main Fireteam chart and roster membership were reconciled with this revision on 2026-12-11. Other profile fields remain pinned or explicitly corrected; status is partial.

Source: [SITREP 5.7.4](https://www.infinitytheclassifieds.com/sitrep), November 25; Army backup commit `e2a8532270a039796db45bd07b1d111dc7bc8311`, revision `7.26329.478`.

- **Fēiquán:** Remove Super-Jump (7.5); retain Jet Propulsion. BTS 6; E/M Carbine (+1B)/Akrylat-Kanone/Pitcher 34 pts; MULTI Rifle (+1B)/Blitzen 33 pts, loses X Visor, Akrylat-Kanone (+1SD); new Spitfire/Akrylat-Kanone (+1SD) 34/1.5.
- **Sun Tze:** Surprise Attack (-3) on all options.

### Shadowcrow Operator — ID 1942

**AVA 1 · HI · Regular · Cube · Hackable** — `MOV 15-5 | CC 17 | BS 13 | PH 12 | WIP 13 | ARM 3 | BTS 6 | W 1 | S 2`. BS Attack (+1SD), Mimetism (-3), Stealth, Specialist Operative, Immunity (Shock), No Wound Incapacitation, Super-Jump (Jet Propulsion).

| Opt | Pts | SWC | Loadout |
|---:|---:|---:|---|
| 1 | 30 | 0 | FTO; Thunderbolt, Drop Bears, D-Charges, Breaker Pistol (PS=6), CC Weapon; BS Attack (Continuous Damage) |
| 2 | 31 | 0 | E/Mitter, Drop Bears, D-Charges, Assault Pistol (PS=6), CC Weapon; Parachutist, Combat Jump (PH=13) |
| 3 | 31 | 0 | FTO; AP Thunderbolt, MadTraps, D-Charges, Breaker Pistol (PS=6), PARA CC Weapon (-6) |

The November main chart permits Shadowcrow FTO options 1 and 3 in FT-01 only; airborne option 2 is excluded.


## Overview and provenance

Repository-native reference for **vanilla Yu Jing** (`army_id: 201`). This file uses the repository sectorial-reference schema even though Yu Jing is the parent vanilla faction rather than a sectorial.

Sources used:

- Army-derived Yu Jing source revision `7.26246.158` from `massayoshi/infinity-army-backup` commit `d4329bb596ffea5d568eb2435f74366c305a7630`, especially `n5/yu-jing/7.26246.158.json` and matching parent-unit records under `n5/yu-jing/units/`.
- Existing repository Yu Jing references (`invincible-army.md`, `white-banner.md`, `imperial-service.md`) as cross-checks only. Their faction-specific profile projections are not assumed to be identical to vanilla.
- InfinityDB Fireteam normalization/semantics at commit `4e2662be3f43387fbae42b3790a711b3e98570c4`.
- Rules baseline: N5.3 + current N5 FAQ material tracked by this repository.

Coverage notes:

- The ordinary matched-play roster contains **56 standard units** (archived roster order plus November addition Shadowcrow).
- `Guǐ Fēng Spec-Ops` and `Yu Jing Team-Ops` are optional-mode hooks, not ordinary matched-play roster entries.
- Soldier-of-Fortune-only catalog entries are excluded from the base roster.
- Vanilla Yu Jing has a source-defined Fireteam chart: **no Core, maximum 1 Haris, maximum 2 Duos**.
- Fireteam legality comes from the canonical chart below, not from an `FTO` loadout name alone.
- The chart-level `FTO` restrictions on Húláng and Krit Kokram use their exact vanilla `FTO` profiles, not their `FTO-2` profiles.
- Linked Reinforcement army: **Daebak Force** (`army_id: 299`). Its roster and Fireteams are kept separate from the main Yu Jing chart.
- This file remains `partial` only because every vanilla loadout has not yet been copied inline. Main roster membership and main Fireteam data are reconciled with November; archived AVA and Reinforcement data retain their original pin.

## Sectorial summary

| Field | Value |
|---|---|
| Faction | Vanilla Yu Jing |
| Parent faction | Yu Jing |
| Army ID | 201 |
| Rules baseline | N5.3 |
| Standard roster units | 56 |
| Optional-mode units | Guǐ Fēng Spec-Ops; Yu Jing Team-Ops |
| Linked Reinforcement roster | Daebak Force (Army ID 299) |
| Main Fireteam chart | yes |
| Reinforcement Fireteam chart | yes |

## Fireteam chart limits and faction-level restrictions

| Constraint | Value / wording |
|---|---|
| Core | `0`: none |
| Haris | `1`: maximum 1 |
| Duo | `2`: maximum 2 |
| Main/Reinforcement mixing | no source exception recorded; charts are kept separate |
| FTO labels | only chart-level FTO restrictions create profile restrictions; an FTO label by itself does not grant access |

## Roster index

| Unit | ID | AVA | Type | Order | Vanilla Fireteam access |
|---|---:|---:|---|---|---|
| Chaīyì Yáokòng | 142 | 1 | REM | Regular | — |
| Hǎidào Special Support Group | 1246 | 1 | HI | Regular | FT-01 Duo max 1 |
| Libertos Freedom Fighters | 1275 | 1 | LI | Irregular | — |
| Dāoyīng Operative Control Unit | 1244 | 1 | MI | Regular | — |
| Gūijiă Squadrons | 133 | 2 | TAG | Regular | FT-01 Duo max 1 |
| Léi Gōng | 1497 | 1 | HI | Regular | — |
| Shàng Jí Invincibles | 150 | 2 | HI | Regular | FT-01 Duo max 2 |
| Dàofěi Tactical Section | 130 | 1 | HI | Regular | — |
| Mówáng Troops | 1254 | 1 | HI | Regular | FT-01 Duo max 1 |
| Hwarang Corps | 1752 | 2 | HI | Regular | FT-02 Duo/Haris max 1 |
| Dokkaebi Cyberteam | 1756 | 1 | HI | Regular | FT-02 Duo/Haris max 1 |
| Bìxié, the Jade Champion | 1599 | 1 | HI | Regular | FT-02 Duo/Haris max 1 |
| Haetae Unit | 1754 | 1 | HI | Regular | — |
| Hùsòng Yáokòng | 140 | 2 | REM | Regular | — |
| Naval Operations Group Sulyong | 1755 | 2 | MI | Regular | FT-02 Duo/Haris max 2 |
| Zhēnchá | 1259 | 2 | HI | Regular | — |
| Yáoxiè Lù Duān | 160 | 2 | REM | Regular | — |
| Sun Tze | 143 | 1 | HI | Regular | — |
| Blue Wolf Mongol Cavalry | 1495 | 1 | TAG | Regular | FT-01 Duo max 1 |
| Zhànyīng Imperial Agents | 125 | 1 | LI | Regular | FT-01 Duo max 1 |
| Major Lunah | 947 | 1 | LI | Regular | — |
| Johnny Kao | 1892 | 1 | MI | Regular | Wildcard max 1 |
| RacerBots | 1905 | 2 | REM | Regular | — |
| Yáofáng Lóng Yá | 1537 | 2 | REM | Regular | — |
| Tiger Soldiers | 126 | 2 | MI | Regular | — |
| Qíshì, StateEmpire TAG Support Pilots | 1838 | 1 | LI | Regular | — |
| Yáoxiè Rui Shi | 159 | 2 | REM | Regular | — |
| Gŭiláng Skirmishers | 134 | 2 | SK | Regular | — |
| Yān Huǒ Invincibles | 128 | 2 | HI | Regular | — |
| Beasthunters Free Guild | 1570 | 1 | SK | Irregular | — |
| Hac Tao Special Unit | 131 | 1 | HI | Regular | — |
| Hsien Warriors | 132 | 1 | HI | Regular | — |
| Krit Kokram | 1445 | 1 | HI | Regular | FT-01/FT-02, exact FTO profiles only |
| Hùndùn Ambush Unit | 1492 | 1 | MI | Regular | — |
| Shaolin Warrior Monks | 136 | 4 | WB | Irregular + Impetuous | FT-01 Duo max 2 |
| Wèibīng Yáokòng | 139 | 2 | REM | Regular | — |
| Zhanshi Yīshēng | 137 | 1 | LI | Regular | — |
| Sulsa Warriors | 1753 | 1 | SK | Regular | — |
| Yáopú Pangguling | 162 | 2 | REM | Regular | — |
| Imperial Agent, Pheasant Rank | 148 | 1 | MI | Regular | FT-01 Duo max 1 |
| Húláng Shocktroopers | 1257 | 1 | HI | Regular | FT-01 Duo max 1, exact FTO profiles only |
| Yáozăo | 161 | 3 | REM | Peripheral | — |
| Kuang Shi | 146 | 4 | LI | Regular + Impetuous | — |
| Zhanshi | 124 | 255 | LI | Regular | — |
| Silver Snakes, Yín-Shé Unit | 1840 | 2 | MI | Regular | — |
| Ninjas | 135 | 2 | SK | Regular | — |
| Fēiquán Imperial Tactical Wing | 1842 | 1 | VH | Regular | — |
| Warcors | 50 | 1 | LI | Irregular | — |
| Lóngwáng, Imperial TAG Police | 1839 | 1 | TAG | Regular | — |
| Son-Bae Yáokòng | 141 | 2 | REM | Regular | — |
| Liú Xīng Jump Infantry | 1248 | 1 | HI | Regular | — |
| Gūdǎn Troops | 1841 | 2 | LI | Regular | — |
| Mech-Engineer (Zhanshi Gōngchéng) | 138 | 1 | LI | Regular | — |
| Sù-Jiàn Immediate Action Unit | 155 | 1 | HI | Regular | FT-01 Duo max 1 |
| Zúyŏng Invincibles | 127 | 3 | HI | Regular | FT-01/FT-02 |
| Shadowcrow Operator | 1942 | 1 | HI | Regular | FT-01 Duo max 1, FTO options 1/3 only |

### Optional-mode units

| Unit | ID | Mode | Ordinary roster? | Main-chart relevance |
|---|---:|---|---|---|
| Guǐ Fēng Spec-Ops | 1914 | Spec-Ops | No | no ordinary vanilla Fireteam row in the pinned chart |
| Yu Jing Team-Ops | 1928 | Team-Ops | No | no ordinary vanilla Fireteam row |

## Unit details and vanilla profile provenance

The pinned **vanilla** Army source is authoritative for profile/loadout values. Do not substitute the same unit's Invincible Army, White Banner or Imperial Service values without checking: some shared units have faction-specific profile projections.

Until every loadout table is copied inline, use the roster ID above with the pinned Yu Jing source `n5/yu-jing/7.26246.158.json` and the matching parent-unit record under `n5/yu-jing/units/`. The following vanilla-specific/current cases are recorded explicitly because they affect list construction or Fireteam legality.

### RacerBots

**Unit ID:** 1905  
**AVA:** 2  
**Troop type:** REM  
**Structure:** yes  
**Regularity:** Regular characteristic in the parent profile

Base profile: `MOV 20-10 | CC 13 | BS 11 | PH 12 | WIP 11 | ARM 0 | BTS 3 | W 1 | S 2`.

The pinned parent-unit record exposes a single profile group with two 9-point variants. Numeric weapon/equipment IDs are retained here where the current repository lookup has not yet been normalized into display names; this is preferable to guessing from an older profile projection.

| Profile ID | Label | Points | SWC | Source distinctions |
|---:|---|---:|---:|---|
| 1 | RACERBOT Mk-I | 9 | 0 | weapon IDs `216`, `220`, `71`; base equipment IDs `246(+310)`, `241(-3)`, `113`; base skills include Remote Presence and Courage |
| 2 | RACERBOT Mk-II | 9 | 0 | weapon IDs `188`, `176`, `71`; `176` = Mine Dispenser; `71` = PARA CCW; same base profile/equipment |

### Húláng Shocktroopers — vanilla projection

**Unit ID:** 1257  
**AVA:** 1 in vanilla  
**Troop type:** HI  
**Regularity:** Regular

Base profile: `MOV 15-5 | CC 22 | BS 12 | PH 12 | WIP 13 | ARM 3 | BTS 3 | W 1 | S 2`.

**Common equipment/skills:** Multispectral Visor L1, CrazyKoala; Martial Arts L3, Dodge (+5cm), Courage, Mimetism (-3), Forward Deployment (+20cm), Immunity (Shock), Stealth, No Wound Incapacitation.

| Profile ID | Label | Points | SWC | Loadout distinction | Vanilla Fireteam eligibility |
|---:|---|---:|---:|---|---|
| 1 | HÚLÁNG FTO-2 | 38 | 0.5 | SMG, E/M Grenade Launcher (+1B), Pistol, Monofilament CCW (PS=6); Minelayer | no — chart says `FTO`, not `FTO-2` |
| 2 | HÚLÁNG FTO-2 | 38 | 0 | SMG, Disco Baller, Deployable Repeater, Pistol, Monofilament CCW (PS=6) | no — chart says `FTO`, not `FTO-2` |
| 3 | HÚLÁNG FTO | 31 | 0 | Combi Rifle, E/M Grenade Launcher, Pistol, Monofilament CCW (PS=6) | yes — FT-01 Duo max 1 |
| 4 | HÚLÁNG FTO | 33 | 0 | Combi Rifle, Disco Baller, Deployable Repeater, Pistol, Monofilament CCW (PS=6) | yes — FT-01 Duo max 1 |

### Krit Kokram — vanilla projection

**Unit ID:** 1445  
**AVA:** 1  
**Troop type:** HI  
**Regularity:** Regular

Base profile: `MOV 15-5 | CC 19 | BS 13 | PH 12 | WIP 14 | ARM 3 | BTS 3 | W 2 | S 2`.

**Common equipment/skills:** Deactivator, GizmoKit; Courage, Dodge (+5cm), Engineer, NCO.

| Profile ID | Label | Points | SWC | Loadout distinction | Vanilla Fireteam eligibility |
|---:|---|---:|---:|---|---|
| 1 | KRIT KOKRAM FTO-2 | 37 | 0 | Heavy Shotgun, E/Mitter, Chain-colt, E/M Mine, Heavy Pistol (+1B), CCW; Deployable Repeater, Forward Deployment (+20cm), Minelayer | no — chart says `FTO`, not `FTO-2` |
| 2 | KRIT KOKRAM FTO | 35 | 0 | MULTI Rifle (PS=6), Chain-colt, D-Charges, Heavy Pistol (+1B), CCW | yes — FT-01 or FT-02 |
| 3 | KRIT KOKRAM FTO | 40 | 1.5 | Feuerbach, Chain-colt, D-Charges, Heavy Pistol (+1B), CCW | yes — FT-01 or FT-02 |

### Hac Tao Special Unit — vanilla projection

**Unit ID:** 131  
**AVA:** 1  
**Troop type:** HI  
**Regularity:** Regular

Base profile: `MOV 15-5 | CC 19 | BS 14 | PH 13 | WIP 14 | ARM 5 | BTS 6 | W 2 | S 2`.

**Common equipment/skills:** Multispectral Visor L1; Courage, Hidden Deployment, Mimetism (-6), Stealth.

| Profile ID | Label | Points | SWC | Loadout / role |
|---:|---|---:|---:|---|
| 4 | HAC TAO (BS Attack +1B) | 60 | 1.5 | Missile Launcher (+1B), Nanopulser, Pistol, Shock CCW (PS=6) |
| 5 | HAC TAO (Hacker, Hacking Device) | 58 | 0.5 | MULTI Rifle (PS=6), Nanopulser, Pistol, Shock CCW (PS=6); Hacking Device |
| 7 | HAC TAO (NCO) | 59 | 1.5 | HMG, Nanopulser, Pistol, Shock CCW (PS=6); NCO |

## Canonical Fireteams

This section is authoritative for main-force Fireteam legality in this file. Verified against [November 25 Army revision 7.26329.478](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/yu-jing/7.26329.478.json) on 2026-12-11. The reverse index below is derivative. The only chart membership change from the previous pin is Shadowcrow FTO in FT-01.

### FT-01 — Yu Jing Fireteams

**Type:** Duo  
**Chart context:** Main vanilla Yu Jing

| Member | Unit ID | Required | Min | Max | Counts as | FTO restriction | Allowed loadout IDs | Notes |
|---|---:|---|---:|---:|---|---|---|---|
| Hǎidào | 1246 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Zhànyīng | 125 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Imperial Agent, Pheasant Rank | 148 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Zúyŏng | 127 | no | 0 | 2 | — | — | all vanilla profiles | — |
| Shàng Jí | 150 | no | 0 | 2 | — | — | all vanilla profiles | — |
| Húláng | 1257 | no | 0 | 1 | — | FTO | 3, 4 | `FTO-2` profiles do not satisfy this row |
| Sù-Jiàn | 155 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Mówáng | 1254 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Gūijiă | 133 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Blue Wolf | 1495 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Shaolin Warrior Monk | 136 | no | 0 | 2 | — | — | all vanilla profiles | — |
| Krit Kokram | 1445 | no | 0 | 1 | — | FTO | 2, 3 | `FTO-2` profile does not satisfy this row |
| Shadowcrow Operator | 1942 | no | 0 | 1 | — | FTO | 1, 3 | Chart row name `SHADOWCROW FTO`; airborne option 2 excluded |

### FT-02 — Yu Jing Fireteams II

**Types:** Duo, Haris  
**Chart context:** Main vanilla Yu Jing

| Member | Unit ID | Required | Min | Max | Counts as | FTO restriction | Allowed loadout IDs | Notes |
|---|---:|---|---:|---:|---|---|---|---|
| Zúyŏng | 127 | no | 0 | 3 | — | — | all vanilla profiles | — |
| Sulyong | 1755 | no | 0 | 2 | — | — | all vanilla profiles | — |
| Hwarang | 1752 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Dokkaebi | 1756 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Bìxié | 1599 | no | 0 | 1 | — | — | all vanilla profiles | — |
| Krit Kokram | 1445 | no | 0 | 1 | — | FTO | 2, 3 | `FTO-2` profile does not satisfy this row |

### Main-force Wildcards

| Wildcard | Unit ID | Max | Counts as | FTO/profile restriction | Notes |
|---|---:|---:|---|---|---|
| Johnny Kao | 1892 | 1 | — | all vanilla profiles | May join an otherwise legal main-force Yu Jing Fireteam; does not remove chart/team requirements |


## Curated Fireteam composition examples (N5.3; 2–3 members)

**Composition review:** 2026-11-19. Main-force curated composition menu; **not** every possible permutation. Costs are for the precisely named **pinned vanilla** options at Army 7.26246.158. The underlying option IDs were checked against the Yu Jing snapshot rather than importing sectorial-exclusive profiles. A Fireteam's **physical size** does not establish its **Fireteam Level**: count members from the same unit or applicable chart-equivalent unit. `L1` means grouped movement with no Level-2 Special Die. See the [N5.3 Fireteam bonus rules](https://infinitythewiki.com/Fireteam_Bonuses) and [Fireteam chart restrictions](https://infinitythewiki.com/Fireteams_Chart).

| Fireteam / physical size | Composition: exact pinned profiles (each pts/SWC) | Total pts / SWC | FT Level | Value / matched-unit logic | Evidence status |
|---|---|---:|:---:|---|---|
| FT-01 Duo (2) · **Priority · played mobile attack** | Mówáng NCO Red Fury/Disco (opt 5) **44/1** + Sù-Jiàn Heavy Shotgun/Thunderbolt (opt 2674) **46/0** | **90 / 1** | **L1** | Two mobile heavy attacks, but neither counts as the other | [BR #108](../../notes/battle-reports/101-110-n5-battle-report-tactical-analysis.md#L217); original Duo family/roles, re-priced as pinned options |
| FT-01 Duo (2) · Cyber escort | Mówáng NCO Red Fury/Disco (opt 5) **44/1** + Hǎidào KHD/Pitcher (opt 4) **22/0** | **66 / 1** | **L1** | Disco/NCO attack plus KHD protection; no shared-equivalence Level 2 | List-building option; Hǎidào replacement discussed in BR #108, not deployed as an additional Duo |
| FT-01 Duo (2) · **Priority · economical scoring gun** | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Zúyǒng MULTI Rifle Paramedic (opt 11) **26/0** | **59 / 1.5** | **L2** | Two Zúyǒng give Level 2 Special Die and medical mission utility | Design candidate (not a confirmed played link) |
| FT-01 Duo (2) · TAG maintenance | Gūijiă MULTI HMG (opt 1) **77/1.5** + Johnny Kao Plasma Carbine/Engineer (opt 1) **36/0** | **113 / 1.5** | **L1** | Expensive, but keeps an eligible Engineer moving with the TAG; Johnny consumes the sole global Wildcard | Design candidate (not a confirmed played link) |
| FT-01 Duo (2) · TAG plus specialist | Blue Wolf AP Spitfire (opt 1) **70/1.5** + Shàng Jí Forward Observer (opt 10) **36/0** | **106 / 1.5** | **L1** | TAG advance and specialist; no pure-team bonus | Design candidate (not a confirmed played link) |
| FT-01 Duo (2) · Smoke utility | Shaolin Chain Rifle/Smoke (opt 1) **5/0** + Shaolin Chain Rifle/Smoke (opt 1) **5/0** | **10 / 0** | **L2** | Level 2 same-unit Duo; Irregular/Impetuous costs and order behavior still apply | Design candidate (not a confirmed played link) |
| FT-02 Duo (2) · **Priority · low-cost specialist pair** | Sulyong Forward Observer/Thunderbolt (opt 3) **22/0** + Sulyong Paramedic/E-Mitter (opt 4) **21/0** | **43 / 0** | **L2** | Two Sulyong are the same unit; inexpensive mission work | Design candidate (not a confirmed played link) |
| FT-02 Duo (2) · Cyber wing | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Dokkaebi KHD/Spotlight/Pitcher (opt 2) **22/0** | **55 / 1.5** | **L1** | One attacker plus independent network capability; different units | Design candidate (not a confirmed played link) |
| FT-02 Haris (3) · **Priority · played medical/extraction chassis** | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Zúyǒng MULTI Rifle Paramedic (opt 11) **26/0** + Zúyǒng Boarding Shotgun/E-Mitter (opt 4) **22/0** | **81 / 1.5** | **L3** | Same-unit Level 3, with Paramedic and E/M. Count extraction Orders | [BR #201](../../notes/battle-reports/201-210-n5-battle-report-tactical-analysis.md#L28); three Zúyǒng roles explicitly played, exact current options rebuilt |
| FT-02 Haris (3) · **Priority · protected network** | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Zúyǒng MULTI Rifle/TinBot (-6) (opt 2) **26/0** + Dokkaebi KHD/Spotlight/Pitcher (opt 2) **22/0** | **81 / 1.5** | **L2** | 2 Zúyǒng match; Dokkaebi supplies hacking and Pitcher at the cost of Level 3 | [BR #131](../../notes/battle-reports/131-140-n5-battle-report-tactical-analysis.md#L26) (played Zúyǒng-only Haris); Dokkaebi is a prospective substitution |
| FT-02 Haris (3) · Specialist-heavy alternative | Sulyong Forward Observer (opt 3) **22/0** + Sulyong Paramedic (opt 4) **21/0** + Dokkaebi KHD/Spotlight/Pitcher (opt 2) **22/0** | **65 / 0** | **L2** | Two Sulyong yield Level 2; third is an independent-unit hacker | Design candidate (not a confirmed played link) |
| FT-02 Haris (3) · Eclipse route | Zúyǒng Tactical Awareness HMG (opt 12) **33/1.5** + Zúyǒng MULTI Rifle Paramedic (opt 11) **26/0** + Hwarang Disco Baller (opt 7) **20/0** | **79 / 1.5** | **L2** | Two Zúyǒng plus Eclipse projector, not a pure three | Design candidate (not a confirmed played link) |

**Sizes 4–5:** no legal main-force Vanilla Yu Jing 4- or 5-member Fireteam. `FT-02` stops at Haris (3); there is **no Core**, and the limit is **one Haris plus two Duos**. Only `FT-01` admits Shaolin, Mówáng, Sù-Jiàn, Gūijiă or Blue Wolf. Only `FT-02` admits Sulyong, Dokkaebi, Bìxié and Hwarang. Húláng needs **FTO** opts 3/4, and Krit Kokram needs **FTO** opts 2/3; neither may substitute **FTO-2** in these vanilla rows. No Kuang Shi/Monitor Core, Zhanshi Doctor/Paramedic Duo, Lóngwáng Duo or Fēiquán link exists in the vanilla chart.

**Battle/podcast provenance:** [BR #108](../../notes/battle-reports/101-110-n5-battle-report-tactical-analysis.md#L217), [BR #111](../../notes/battle-reports/111-120-n5-battle-report-tactical-analysis.md#L26), [BR #131](../../notes/battle-reports/131-140-n5-battle-report-tactical-analysis.md#L26), [BR #201](../../notes/battle-reports/201-210-n5-battle-report-tactical-analysis.md#L28) support the played *architecture*, not every current loadout ID. [Yu Jing N5 faction-video index](https://forum.corvusbelli.com/threads/n5-recap-yu-jing-tacticas.43474/) supplies broader commentary; it does **not** independently certify an FT as played or legal. Cross-reference [tactical notes](../../notes/factions/vanilla-yu-jing.md#battle-report-informed-army-lists-and-fireteam-ideas-n5-reports-001241).

## Unit → Fireteam access index

| Unit | Fireteam | Type | Access | Profile restriction | Min/Max | Notes |
|---|---|---|---|---|---|---|
| Hǎidào | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Zhànyīng | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Pheasant Agent | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Zúyŏng | FT-01 Yu Jing Fireteams | Duo | native | all | 0–2 | also FT-02 |
| Shàng Jí | FT-01 Yu Jing Fireteams | Duo | native | all | 0–2 | — |
| Húláng | FT-01 Yu Jing Fireteams | Duo | native | profile 3/4 `FTO` only | 0–1 | `FTO-2` excluded by chart row |
| Sù-Jiàn | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Mówáng | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Gūijiă | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Blue Wolf | FT-01 Yu Jing Fireteams | Duo | native | all | 0–1 | — |
| Shaolin | FT-01 Yu Jing Fireteams | Duo | native | all | 0–2 | — |
| Krit Kokram | FT-01 Yu Jing Fireteams | Duo | native | profile 2/3 `FTO` only | 0–1 | also FT-02 |
| Shadowcrow Operator | FT-01 Yu Jing Fireteams | Duo | native | profile 1/3 `FTO` only | 0–1 | airborne option 2 excluded |
| Zúyŏng | FT-02 Yu Jing Fireteams II | Duo/Haris | native | all | 0–3 | also FT-01 |
| Sulyong | FT-02 Yu Jing Fireteams II | Duo/Haris | native | all | 0–2 | — |
| Hwarang | FT-02 Yu Jing Fireteams II | Duo/Haris | native | all | 0–1 | — |
| Dokkaebi | FT-02 Yu Jing Fireteams II | Duo/Haris | native | all | 0–1 | — |
| Bìxié | FT-02 Yu Jing Fireteams II | Duo/Haris | native | all | 0–1 | — |
| Krit Kokram | FT-02 Yu Jing Fireteams II | Duo/Haris | native | profile 2/3 `FTO` only | 0–1 | also FT-01 |
| Johnny Kao | all eligible main Yu Jing teams | varies | wildcard | all | max 1 | does not bypass main Fireteam limits |

All other standard vanilla Yu Jing units have no main-chart Fireteam row in the November source.

## Reinforcements — Daebak Force

Linked Army ID: **299**. The pinned Daebak document has a distinct Reinforcement roster and Fireteam chart. It is not merged into the main vanilla Yu Jing chart.

### Reinforcement roster membership

| Unit | ID | AVA | Type |
|---|---:|---:|---|
| Reinf. Yáozăo | 1709 | 2 | REM |
| Reinf. Hwarang Corps | 1711 | 4 | HI |
| Reinf. Sulsa Warriors | 1712 | 2 | SK |
| Reinf. Yáoxiè Rui Shi | 1718 | 1 | REM |
| Reinf. Chief Mech-Engineer Chung-Hee Jeong | 1708 | 1 | LI |
| Reinf. Dokkaebi Cyberteam | 1715 | 2 | HI |
| Reinf. Son-Bae Yáokòng | 1717 | 1 | REM |
| Reinf. Naval Operations Group Sulyong | 1714 | 2 | MI |
| Reinf. Bìxié, the Jade Champion | 1719 | 1 | HI |
| Reinf. Jujak Regiment | 1707 | 3 | HI |
| Reinf. Wèibīng Yáokòng | 1716 | 2 | REM |
| Reinf. Sergeant So-ra Kwon | 1710 | 1 | HI |
| Reinf. Haetae Unit | 1713 | 1 | HI |

### Reinforcement Fireteam chart limits

The Daebak source `spec` block records `CORE: 0`, `HARIS: 0`, `DUO: 0`; the named Reinforcement Fireteam rows below still explicitly define the available formations. Do not reinterpret those zero values as deleting the named rows.

### RF-01 — Jujaks Reinforcement Fireteams

**Types:** Duo, Haris, Core

| Member | Unit ID | Min | Max | Counts as | Restriction |
|---|---:|---:|---:|---|---|
| Jujak REF. | 1707 | 1 | 3 | — | native minimum 1 |
| Hwarang REF. | 1711 | 0 | 1 | — | — |

### RF-02 — Hwarang Reinforcement Fireteams

**Types:** Duo, Haris, Core

| Member | Unit ID | Min | Max | Counts as | Restriction |
|---|---:|---:|---:|---|---|
| Hwarang REF. | 1711 | 1 | 4 | — | native minimum 1 |
| Sulsa Warrior REF. | 1712 | 0 | 2 | Hwarang | — |
| Haetae REF. | 1713 | 0 | 1 | — | — |
| Bìxié REF. | 1719 | 0 | 1 | — | — |

### Reinforcement Wildcards

| Wildcard | Unit ID | Max | Counts as | FTO restriction |
|---|---:|---:|---|---|
| Sulyong REF. | 1714 | 2 | — | — |
| Wèibīng Yáokòng REF. | 1716 | 2 | — | — |
| Son-Bae Yáokòng REF. | 1717 | 1 | — | FTO; option 3 |
| Dokkaebi REF. | 1715 | 1 | — | — |
| Chief Jeong REF. | 1708 | 1 | — | — |
| So-ra Kwon REF. | 1710 | 1 | Jujaks | — |

### Reinforcement units without chart access

- Reinf. Yáozăo — servant peripheral; no Fireteam row.
- Reinf. Yáoxiè Rui Shi — no Fireteam row.

## Validation and maintenance

- Standard vanilla Yu Jing roster represented: **56 units**.
- Optional-mode hooks represented: **Guǐ Fēng Spec-Ops** and **Yu Jing Team-Ops**.
- Main Fireteam limits preserved: **Core 0, Haris 1, Duo 2**.
- Canonical main Fireteam rows represented: **Yu Jing Fireteams, Yu Jing Fireteams II, Wildcards**.
- Húláng chart access is restricted to vanilla profile IDs **3/4** (`FTO`), not `FTO-2` IDs 1/2.
- Krit Kokram chart access is restricted to vanilla profile IDs **2/3** (`FTO`), not `FTO-2` ID 1.
- Shadowcrow FTO is represented in FT-01, maximum 1; options 1/3 only.
- Johnny Kao is represented as a main-force Wildcard, maximum 1.
- Linked Reinforcement force **Daebak Force** is represented separately with its distinct roster and Fireteam chart.
- Reinforcement chart rows represented: **Jujaks Reinforcement, Hwarang Reinforcement, Reinforcement Wildcards**.
- Main and Reinforcement Fireteams are deliberately not merged.
- Shared-unit sectorial profiles are not silently substituted for vanilla profiles. Where a full vanilla loadout table is not yet inlined, the pinned vanilla Army source remains authoritative.

### Remaining work before `status: current`

Inline and verify the complete vanilla loadout table for every standard unit against `n5/yu-jing/7.26246.158.json` / `n5/yu-jing/units/`, preserving vanilla-specific stats, points, SWC, profile IDs and equipment. Do **not** bulk-copy sibling sectorial projections without checking the vanilla source first.

### Refresh rule

When a newer Army source revision or InfinityDB normalization supersedes the provenance above, set `status: stale` until roster/profile/Fireteam changes are reconciled. Do not silently mix newer live values into this file without updating the provenance block.

**Curated November Fireteams:** [Vanilla Yu Jing Fireteam guide](../../notes/factions/VYuJing/vanilla-yu-jing-fireteams.md) (exact profiles, current costs, Level 2+ priority and selected Level 1 exceptions).

**Tactical and purchasing analysis:** [Vanilla Yu Jing faction notes](../../notes/factions/vanilla-yu-jing.md). The roster, profiles, Fireteams and validation above remain authoritative.
