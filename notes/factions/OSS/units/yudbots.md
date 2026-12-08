# Yudbots — Operations Subsection (OSS), Infinity N5.3

**OSS assessment (8 December 2026):** 3/0 AVA 4, no independent order. Default one for the independent Doctor/Engineer; two optional if separate attack corridors or both living and STR recovery targets justify it. OSS has more linked repair/healing access than vanilla, so linked Artalis/Johnny/Claire can reduce the need for a distant servant, while a solo Sophotect or Mk.1 can extend recovery reach.

**Sources:** [OSS roster](../../../../sectorials/aleph/operations-subsection.md) · [OSS Fireteams](../oss-fireteams.md) · [OSS listbuilding](../oss-listbuilding.md) · [OSS references](../oss-references.md) · [November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/operations/7.26329.480.json) · [Original vALEPH analysis](../../vAleph/units/yudbots.md). The local roster is partial; option sets, costs, AVA and chart were checked against the November 25 snapshot. Tactical recommendations are judgments, not usage statistics.

## OSS profiles and availability

- **Stats:** `15-10 11 8 10 13 0 3 1 1`; AVA 4, REM/STR Peripheral.
- **Rules:** Peripheral (Servant), Courage, Mimetism (-3).
- **Option 1:** **3 / 0** — PARA CC Weapon (-3); no independent order.

## OSS Fireteam options and tactical use

No Fireteam access; Peripheral (Servant), not a linked body or separate Regular Order. Do not assume a controller can keep a servant active while joining a link; check general Peripheral/controller Fireteam restrictions and rules before pairing. Prioritize servants on independent specialists; protect their routes and avoid duplicating repair coverage.

OSS allows one Core, one Haris and multiple Duos. Fireteam size is not automatically level: matching unit/chart identity determines bonuses. Check required-source, FTO and state restrictions in the [canonical chart](../../../../sectorials/aleph/operations-subsection.md#fireteams). Proposed examples are not event exports.

## Original vALEPH analysis — comparative archive

The following source is copied for detailed mechanics, evidence and prior judgments. Its vanilla profile availability, AVA, ratings, list packages, Fireteam and Smoke assumptions are **not OSS recommendations**; the OSS sections above take precedence. Historical reports remain historical, not proof of current legality.

## Yudbots — Vanilla ALEPH (Infinity N5.3)

**Overall: 9/10 — A+ tier; first Yudbot 10/10 (S), second 8.5/10 (A). Default one per army when a suitable independent recovery specialist is present; second optional.** Especially attractive because Vanilla ALEPH has limited Fireteam slots and a large pool of valuable recoverable troops. Two owned; no purchase necessary.

**Sources:** [Pinned vALEPH roster](../../../../sectorials/aleph/aleph.md#yudbots) · [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) · [Peripheral](../../../../rules/5b_Special%20Skills/Peripheral.md) · [Doctor](../../../../rules/5b_Special%20Skills/Doctor.md) · [Engineer](../../../../rules/5b_Special%20Skills/Engineer.md) · [Fireteams](../../vAleph/vanilla-aleph-fireteams.md) · [Posthumans](../../vAleph/units/posthumans.md) · [Sophotect](../../vAleph/units/sophotect.md) · [Parvati](../../vAleph/units/parvati.md). Profile audit: unit 192, group 1, base profile 1, option 1; roster commit e6c5e8c. Ratings are tactical judgments, not measured win rates.

### Profile

| Points | SWC | AVA | MOV (cm) | CC | BS | PH | WIP | ARM | BTS | STR | S |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 0 | 2 | 15-10 | 11 | 8 | 10 | 13 | 0 | 3 | 1 | 1 |

REM; Peripheral (Servant), Courage, Mimetism (-3), PARA CC Weapon (-3). No independent Order or additional trooper slot. The November snapshot confirms the stats and price and explicitly records the weapon's -3 modifier. No independent Specialist role.

### Why particularly valuable in vanilla

The November 25 Fireteam chart authorizes a maximum of **two Duos and one Haris, no Core**. Unlike a sectorial with more extensive link capacity, vanilla often cannot afford to allocate one of its limited link positions to an accompanying Doctor or Engineer. Offensive link members instead provide firepower, order economy, protection or mission utility. An independent controller with a Yudbot can support casualties from multiple formations without occupying their link slots.

This is an architectural advantage, not an extra shared Fireteam movement activation: moving the Servant still costs the controller's Orders, not the assault link's Orders. A controller fielding a Servant cannot be a Fireteam member or participate in Coordinated Orders. If the plan explicitly relies on a linked combat Engineer/Doctor, do not assign that controller a Yudbot.

### Mechanics and deployment

- A Doctor or Engineer can control up to two Servants; they share its Combat Group and deploy with it. The controller and selected bot activate on the same Order, declare the same Skills, and can perform Idle if a Skill's requirements are unmet. The controller can remain behind total cover.
- Unlimited operating distance. The Yudbot must reach Silhouette contact with the allied target for contact recovery; the controller uses its own WIP and relevant Doctor/Engineer modifiers, not the bot's WIP13. Only one recovery target per Order.
- Only one Servant per controller activates at a time. Null or Isolated controller disconnects its Servants; Isolation of the Servant also disconnects it. Neither the bot nor its controller can participate in a Fireteam or Coordinated Order under ordinary Servant rules.
- Doctor restores eligible Unconscious VITA patients; Engineer restores STR and cancels applicable states on eligible troops. Neither revives Dead models. Failed Doctor rolls kill the patient; a failed STR repair adds damage; failure to cancel a state has no additional damage penalty.
- Deploy the bot along covered routes toward likely casualties, not adjacent to exposed ARO pieces vulnerable to the same template. Its S1 and MOV 15-10 are excellent for access; ARM0/STR1 make it expendable but fragile. Mimetism is ineffective against direct templates.
- A Servant does not extend the controller's ranged weapons, MediKit, GizmoKit or Deactivator. It may help with explicitly permitted classified objectives using the controller's skills, not ordinary independent console activation. Check the mission wording.
- The controller still activates and can provoke AROs even if stationary. Do not spend several Orders rescuing a cheap trooper or a patient that cannot survive after recovery.

### Controller selection

| Controller | With one bot (pts) | With two (pts) | Assessment |
|---|---:|---:|---|
| Proxy Mk.1 Engineer | 16* | 19* | S: preferred economical repair |
| Proxy Mk.1 Doctor | 16* | 19* | A: VITA-heavy lists |
| Sophotect | 28 | 31 | S: independent dual-role recovery |
| Parvati | 39 | 42 | S: premium dual-role recovery |
| Artalis Doctor or Engineer | 26 | 29 | A: if deliberately independent |
| Dr. Claire Lazhari | 36 | 39 | A-: infantry recovery |
| Johnny Kao | 39+ | 42+ | B: expensive for rear support |

*Mk.1 is one body within a mandatory multi-Proxy G:Jumper package, not an independent Order generator. Controller prices are the base profiles from the linked unit analyses; check profile-specific SWC and legality.

The preferred economical package is **Mk.1 Engineer 13 + Mk.4 HMG 30 + Mk.5 FO 13 + Yudbot 3 = 59 points / 2 SWC**. Four physical models, one G:Jumper trooper slot and one Regular Order. For TAG-centered lists, Mk.1 Engineer + Mk.5 FO + Yudbot is 29/0.5. A second Yudbot adds three points without another trooper slot.

Sophotect is the preferred independent mixed-recovery option. Parvati is a premium alternative, particularly for Doctor (2W) patients. Both can use the same Servant for either recovery skill.

#### Recovery reliability

| Engineer | Initial recovery success (including intrinsic reroll) | With eligible Command Token reroll |
|---|---:|---:|
| Mk.1 WIP15 | 75% | 93.75% |
| Sophotect WIP15, ReRoll (-3) | 90% | 97.5% |
| Parvati Engineer (+3), WIP18 | 90% | 99% |

The Servant provides access, not a WIP or reroll bonus. Command Token rerolls require the applicable Remote Presence repair or Cube medical target. See controller notes for current modifiers and rule details.

### Recovery priorities

| Target | Priority | Reason |
|---|---|---|
| Marut and repairable TAGs | Very high | Preserve expensive central attacker |
| Zayin | Very high | Restore long-range ARO and Order |
| Rudras, Yaksha, Riksha and valuable combat REMs | High | Preserve offensive capability |
| Samekh, K2, RacerBots | Situational-high | Restore a relevant mission or network tool |
| Asura, Yadu, Mk.4 and Agent Maximus (VITA profiles) | High with Doctor | Recover eligible Unconscious valuable infantry |
| Lamedh, Netrod | Low unless mission/Order timing warrants | Limited return on recovery Orders |

Engineer also clears eligible disabling states on VITA troops. Determine the patient's actual STR/VITA, state and profile before choosing recovery skill. An NWI troop may be recoverable while in NWI under its applicable rules; do not assume it can be revived after becoming Dead.

### One versus two

**Default: one Yudbot, not two.** The first provides most of the recovery geometry improvement for three points. The second is an optional upgrade, not a requirement or an automatic AVA-max purchase.

| List architecture | Recommendation |
|---|---|
| Standard mixed vanilla list with independent recovery | 1 |
| Marut or other TAG-centered list | 1; strongly consider 2 |
| Multiple combat REMs or widely separated ARO pieces | 1; consider 2 |
| Two widely separated assault formations | 1; consider 2 |
| Independent Sophotect/Parvati with distributed patients | 1; consider 2 |
| Infantry-focused list with Doctor | 1 if useful recovery targets |
| Mainly forward infiltrators or few valuable patients | 0–1 |
| No eligible independent controller | 0 |

A second bot allows opposite-flank coverage, a forward/rear split, redundancy against loss and separate Doctor/Engineer assignments. Two bots under the same controller cannot both move or repair in one Order, and losing that controller disconnects both. Add the second only when its independent deployment route or spare capacity is valuable. Spend the three points elsewhere when they buy a significant weapon, specialist or Order upgrade.

### Secondary utility and opportunity cost

| Role | Rating | Assessment |
|---|---|---|
| Recovery reach and controller protection | S | Primary purpose |
| Trooper-slot and points efficiency | S | Excellent marginal cost |
| Mine triggering | B | Eligible mines; expendable if no longer needed |
| Movement obstruction / zone control | B- | Mission and position dependent; contributes own points where allowed |
| Multiple-model CC assistance | C | Situational, PARA CC weapon rather than lethal weapon |
| Independent combat and scoring | D | No ranged attack or independent Specialist skill |
| Independent Order generation | F | None |

At three points the Warcor is a meaningful alternative only if a trooper slot remains and another Flash Pulse ARO or convertible Irregular Order adds more value than recovery coverage. A Yudbot fits a full 15-trooper list; a Warcor does not. If a useful independent recovery specialist is already funded, prefer the first Yudbot; compare the second against other upgrades.

### External and played-list evidence

#### Direct vanilla battle reports / YouTube

| Report | Actual listed quantity and controller | Interpretation |
|---|---|---|
| [GMG / Tactical Awareness, ITS18 Neutralization](https://www.youtube.com/watch?v=aPJvOGd6EeE) — [repository #191](../../../battle-reports/191-200-n5-battle-report-tactical-analysis.md#191--vanilla-aleph-vs-shasvastii-its18-neutralization) | One with Sophotect; Maximus and Asura | Mixed dual-role recovery package; ALEPH 5–3. Quantity reconstructed from spoken list, not an Army export. |
| [London Infinity Tabletop, ITS17 Provisioning](https://www.youtube.com/watch?v=aEIhT0MyfJ4) — [repository #205](../../../battle-reports/201-210-n5-battle-report-tactical-analysis.md#205--hassassin-bahram-vs-vanilla-aleph-its17-provisioning) | Two with Mk.1 Engineer; Maximus AP HMG, Penthesilea and Pilot-X | Explicit two-bot configuration in a dispersed elite list; Hassassin 7–1. Postgame emphasized group allocation and mission-order problems, not a demonstrated Yudbot failure. |

These confirm both quantities in real N5 vanilla play, not a comparative win-rate advantage or current selection frequency. The ITS17 example predates the latest Fireteam chart.

#### Tournament usage — related sectorial evidence

- [Nanotional Satellite 2025](https://www.bureau-aegis.org/forum/index.php?topic=17764.0): published OSS examples include one Yudbot with Mk.1 Engineer and one with Sophotect in a Maximus-centered list.
- [Dacha Moscow Satellite 2025](https://www.bureau-aegis.org/forum/index.php?topic=17797.0): published OSS lists include a Mk.1 Doctor plus one and a Sophotect plus one. These are different published list configurations, not a vanilla sample.

Sectorial examples demonstrate how cheap independent recovery support is used competitively; their Fireteam and roster access differ from vanilla.

#### Historical inclusion and community/podcast coverage

- [Corvus Belli forum, October 29, 2024](https://forum.corvusbelli.com/threads/september-december-2024-nuclear-winter-has-struck-leaving-room-for-the-n5.43140/page-74): reported ITS Statistics N4 inclusion rate of 63% of vALEPH lists, tied fourth with Libertos; Posthumans 91%, Sophotect 7%. This is a secondary historical report, not an independently reproduced current dataset. The figure does not distinguish one from two or identify controllers.
- [O-12 Podcast companion article, ALEPH Report: Perfektion ohne Puls](https://o12podcast.substack.com/p/aleph-report-zwischen-allwissen-und): groups Yudbots and Netrods as useful cheap support infrastructure. Do not interpret that grouping as Yudbots generating Orders. No specific numerical rating or quantity distribution.
- [Reddit, Warcor or Yudbot?, June 23, 2025](https://www.reddit.com/r/InfinityTheGame/comments/1li8hf6): mixed opinions. Supporters value protecting expensive ALEPH troops and geographically dispersed recovery; others prefer the cheap Flash Pulse ARO and Irregular Order. The original question concerns extra recovery coverage with a Proxy Doctor.

**Evidence limit:** no representative current N5.3 tournament quantity distribution or independently verified podcast/YouTube tier score. One default, two optional is the user's listbuilding decision supported by observed configurations and opportunity cost, not a measured majority preference.

### Final recommendation

Start with one Yudbot when fielding an eligible independent recovery specialist, particularly Mk.1 Engineer, Sophotect or Parvati. The limited vanilla Fireteam capacity makes independent remote recovery especially attractive. Add the second only for genuine coverage, redundancy or another eligible controller; it is the first of the two to cut when three points improve the rest of the list.

**Inventory:** [Steel Phalanx inventory](../../../../inventory/steel-phalanx.md) records two owned Yudbots, covering vanilla AVA2. No purchase required.
