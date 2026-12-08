# Samekh Rebots — Operations Subsection (OSS), Infinity N5.3

**OSS assessment (8 December 2026):** 16/1.5 Guided non-FTO is an independent deterrent/attack only when there is a plausible Spotlight/Targeted network and available orders. OSS-only option 2 FTO direct Missile Launcher + Flash Pulse 15/1.5 is a linked ARO piece, not Guided. AVA 1 forces a real choice between modes.

**Sources:** [OSS roster](../../../../sectorials/aleph/operations-subsection.md) · [OSS Fireteams](../oss-fireteams.md) · [OSS listbuilding](../oss-listbuilding.md) · [OSS references](../oss-references.md) · [November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/operations/7.26329.480.json) · [Original vALEPH analysis](../../vAleph/units/samekh-rebots.md). The local roster is partial; option sets, costs, AVA and chart were checked against the November 25 snapshot. Tactical recommendations are judgments, not usage statistics.

## OSS profiles and availability

- **Stats:** `15-10 13 12 10 13 0 3 1 3`; AVA 1, REM/STR.
- **Rules:** Remote Presence, Courage.
- **Option 1:** **16 / 1.5** — Missile Launcher, PARA CC Weapon (-3); BS Attack (Guided). Not FTO.
- **Option 2 — SAMEKH Rebot FTO:** **15 / 1.5** — Missile Launcher, Flash Pulse, PARA CC Weapon (-3). **Wildcard profile.**

## OSS Fireteam options and tactical use

Only FTO option 2, Wildcard max one across legal families. An OperationS Core with 4 Dikpala-equivalents + Samekh can reach L4, not L5 solely by headcount; direct missile gets the cumulative applicable shooting bonuses but not Guided. Compare cheaper Dikpala sniper/HRL Riksha for reactive cost. Solo Guided exploits Danavas/Asura/Pilot-X/Naga network and imposes deterrence without occupying a Fireteam slot. Do not assign both profiles to one model.

OSS allows one Core, one Haris and multiple Duos. Fireteam size is not automatically level: matching unit/chart identity determines bonuses. Check required-source, FTO and state restrictions in the [canonical chart](../../../../sectorials/aleph/operations-subsection.md#fireteams). Proposed examples are not event exports.

## Original vALEPH analysis — comparative archive

The following source is copied for detailed mechanics, evidence and prior judgments. Its vanilla profile availability, AVA, ratings, list packages, Fireteam and Smoke assumptions are **not OSS recommendations**; the OSS sections above take precedence. Historical reports remain historical, not proof of current legality.

## Samekh Rebots — Vanilla ALEPH (Infinity N5.3)

**Verdict: B standalone; A (8.5–9/10) with an existing hacking network, including deterrence-first lists.** The 16/1.5 investment can be worthwhile even if no Guided missile is fired. The opponent's need to respect the threat is real strategic utility; do not treat a lack of kills as proof of failure.

**Sources:** [Pinned vALEPH roster](../../../../sectorials/aleph/aleph.md#samekh-rebots), [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json) (unit 592, group 1), [Research archive](../../_references/vanilla-aleph_refs.md). Reviewed December 7, 2026. Ratings are tactical assessments, not measured win rates.

### Profile

ID 592; AVA2; Regular REM; no standard Vanilla Fireteam bonuses.

| MOV | CC | BS | PH | WIP | ARM | BTS | STR | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 6-4 | 13 | 12 | 10 | 13 | 0 | 3 | 1 | 3 |

16/1.5: Missile Launcher, PARA CC Weapon (-3), BS Attack (Guided), Remote Presence, Courage. Not the non-Guided FTO Samekh from other armies.

### N5.3 Guided mechanics

Sources: [BS Attack / Guided](https://infinitythewiki.com/BS_Attack#BS_Attack_(Guided)), [Spotlight](https://infinitythewiki.com/Spotlight), [Forward Observer](https://infinitythewiki.com/Forward_Observer), [Targeted](https://infinitythewiki.com/Targeted_State), [Saving Roll](https://infinitythewiki.com/Saving_Roll).

1. Apply Targeted. Spotlight is WIP B2 in active turn, B1 ARO, through hacking area, including non-Hackable targets; each success forces AP BTS save at PS5. FO requires LoF, uses WIP and normal applicable shooting modifiers, B2 active/B1 ARO, and successful hit applies Targeted without saving roll. Enemy may oppose as permitted. Marker states must first be legally resolved.
2. In the active turn, attack the Targeted model using Guided without LoF, provided a possible trajectory exists (not an enclosed room) and within weapon maximum range. Measure straight-line distance.
3. Must use Missile Launcher Blast Mode: B1, PS6, EXP, three ARM saving rolls per normal hit, circular impact template. Do not substitute AP+EXP Hit Mode. Apply range and +3 Targeted; ignore ordinary negative modifiers such as Mimetism, Partial Cover and visibility unless specifically applicable. Other template rules still apply, including terrain blocking blast and avoiding friendly models.
4. Target may Dodge or Reset in Face to Face. Dodge without LoF normally PH−3; Reset WIP−3 due to Targeted. Winning Reset also removes Targeted; winning Dodge does not. A successful Reset or Engineer can also remove the state otherwise. No more than five Guided attacks per active-player turn across the army.
5. Guided is not an ARO. Samekh can use its ordinary B1 ML in ARO with LoF, including legal ordinary AP+EXP Hit Mode. No free follow-up missile after Spotlight: the active turn must spend an Order.

| Range | BS12 + Targeted | Pilot-X BS13 + Targeted |
|---|---:|---:|
| 0–8" | 12 | 13 |
| 8–24" | 15 | 16 |
| 24–40" | 18 | 19 |
| 40–96" | 12 | 13 |

PS6 + ARM is the saving value (no Partial Cover saving bonus against the impact template). Conditional on one normal hit, chance of at least one failed save = 1 − ((6+ARM)/20)^3, subject to rules and immunities. ARM0: 97.3%; ARM3: 90.9%; ARM6: 78.4%; ARM8: 65.7%. These are conditional damage probabilities, not chances to hit; a critical adds a saving roll. B1 and the target's ability to clear Targeted make repeated attacks less reliable than N4.

### Defensive deterrence: primary selection justification

Samekh converts a Repeater network from a localized hacking threat into a potential indirect-fire threat even to ordinary LI, MI and other non-Hackable models. Reactive Spotlight threatens any legal model passing through coverage. A target marked during its own turn is at risk next ALEPH turn, even if it retreats behind total cover (subject to range/trajectory).

- Opponent may choose a longer approach, decline an attack run, destroy Repeaters, commit a KHD or spend Orders resetting. Any such cost can be valuable without firing a missile.
- Fireteams may spread to avoid circular templates, reducing convenient movement/positioning. They need not all be Targeted for collateral exposure.
- A low-ARM support model, expensive elite shooter, objective carrier or hard-to-hit sniper can become vulnerable after a single successful Targeted setup. High-ARM TAGs may be better controlled with Oblivion/Carbonite; Guided uses EXP not AP+EXP.
- A hacker's reactive Spotlight also gives +3 to direct BS/Comms Attack/Discover against the affected target, disables Stealth/Cautious Movement and penalizes Reset. Even without a missile, this has utility.
- Keep Samekh alive, in protected position with useful range bands, and in a Combat Group with usable Orders. Deterrence is credible only if the network, hacker and missile platform survive and a follow-up is plausible. Enemy may clear Targeted or counter-hack; do not present passive deterrence as automatic area denial or a guaranteed order tax.
- Do not expend Orders trying to mark an inaccessible or cheap target simply because the missile bot is present. Use direct guns or mission scoring where more efficient.

The strategic value is the *opponent's changed decision*, not merely kills. In a post-game review record avoided routes, forced Resets, attacks diverted into Repeaters, spacing, and orders spent on setup versus real benefit. The user explicitly values this deterrence-first approach; this is a tactical rationale rather than an empirically measured tournament effect.

### Best use cases

- Difficult Mimetism (-6) ARO sniper: BS13 attacker at good range into cover would shoot on 7; a Targeted sniper at good missile range is attacked on 18 without those penalties. Getting Targeted in the first place is the challenge.
- Clustered enemy Fireteam: one marked model allows circular template pressure; independently resolve affected models' reactions, cover/terrain and saves.
- Reactive Spotlight on advancing heavy infantry: exploit the setup already generated in enemy turn instead of spending several active Orders.
- Vulnerable Lieutenants, Doctors/Engineers and order generators: indirect threat if Repeater/FO reach exists.
- Mission carriers or important scoring pieces: remove them or force unfavorable positioning. Avoid sacrificing actual scoring Orders for a low-value kill.

### Network and opportunity cost

| Unit | Contribution |
|---|---|
| Pilot-X 23/0.5 | WIP14 HD, Zero Pain, REMDriver; RacerBot network |
| RacerBot 8/0 | Deployable Repeater, PARA pressure; requires Pilot-X, same combat group |
| Danavas 22/0.5 | WIP15 HD+, Pitcher, White Noise |
| Lamedh 7/0 | Native mobile Repeater and cheap Regular Order |
| Daleth TA 18/0 | Native Repeater, Sensor, FO and self-funded movement |
| Garuda FO 20/0 | Mobile/airborne FO, but no native Repeater |
| Posthuman Mk2 Hacker / Mk5 FO | Midfield Targeted delivery |
| Asura HD+ | Elite hacking, costly primary piece |

| Package | Pts/SWC | Regular Orders |
|---|---|---:|
| Two Lamedh + Samekh | 30/1.5 | 3 |
| Pilot-X + two RacerBots + Samekh | 55/2 | 4 |
| Above + Zayin Thunderbolt | 74/2 | 5 |
| Pilot-X + one RacerBot + two Lamedh + Daleth TA + Zayin TB + Samekh | 98/2 | 7 + 1 TA |

The 98pt package provides three native mobile Repeaters and a RacerBot with Deployable Repeaters; Pilot-X normally buffs Zayin. Samekh BS12→13 is a modest improvement versus Zayin BS11→13 on multiple dice, so prioritize Zayin unless the Guided plan is the main offensive axis. Avoid two Samekhs (32/3 SWC) by default: shared five-attack limit, duplicate role, scarce slots and SWC.

### Evidence and confidence

- [Adepticon 2025 Satellite winning list](https://forum.corvusbelli.com/threads/n5-tournament-adepticon-2025-sattellite.43479/) and [Tactical Awareness interview](https://open.spotify.com/episode/0YhA9K7K2xJkiCzqI7PcbV): Owen's Vanilla list included Samekh and a Danavas/cheap-order network. Shows real competitive inclusion, not that Guided killed a specific model or that deterrence was decisive. The [podcast episode](https://podcasts.apple.com/us/podcast/tactical-awareness-s3-ep-how-owen-won-the-adepticon/id1656453625?i=1000702211450) discusses the winning list; repository archive has prior transcript review.
- [Repository battle-report #073 and #211 summaries](../../vAleph/vanilla-aleph-listbuilding.md) document Samekh/Guided or missile-network presence in Vanilla games; older formations/profile assumptions must not be imported.
- [Historical ITS selection discussion](https://forum.corvusbelli.com/threads/september-december-2024-nuclear-winter-has-struck-leaving-room-for-the-n5.43140/page-74) gives pre-N5 context, not current rates.
- [March 2025 Army update](https://infinityuniverse.com/en/news/army-update-march-2025) confirms Guided is on the non-FTO option. 2026 archive includes podcast/YouTube faction analysis and notes that Guided is optional.
- No current comprehensive N5.3 tournament pick rate, causal evidence for deterrence or independent complete video review established. Deterrence is a reasoned benefit and a player-reported assessment, not a quantified consensus.

**Recommendation:** include one in a Pilot-X/Danavas network when 1.5 SWC is available and a credible threat can be maintained. It is not mandatory in low-hacking lists. In those with established hacking infrastructure, select it for threat projection even if the mission plan never depends on firing.
