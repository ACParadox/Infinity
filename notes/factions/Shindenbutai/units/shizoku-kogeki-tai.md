# Shizoku Kōgeki-tai — Shindenbutai N5.3

**Overall: A — durable long-range gunfighter and close-combat-capable heavy infantry. Preferred profile: 33/1.5 HRL (+1B) FTO (A+).** Strategic Deployment HRL 38/1.5 (A) unlocks the Sayō toolbox; AP HMG FTO 43/1.5 (A−) is primarily for consistent sustained anti-armour shooting. The HRL's Continuous Damage and Blast Mode make it much more competitive against HI and lighter TAGs than a simple AP versus Normal ammunition comparison suggests.

## Pinned profiles

Source: [canonical Shindenbutai roster](../../../../sectorials/jsa/shindenbutai.md#shizoku-kogeki-tai). Unit ID 1822, AVA2, HI, Veteran, Regular, Hackable.

| MOV | CC | BS | PH | WIP | ARM | BTS | W | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 15–5 cm | 22 | 13 | 14 | 13 | 5 | 6 | 2 | 2 |

Common: Martial Arts L3, Berserk, Mimetism (−3), Stealth, Frenzy. No specialist, Lieutenant, NCO or Tactical Awareness profile.

| Profile ID | Pts/SWC | Loadout | Rating |
|---:|---|---|---|
| 2 | 33/1.5 | FTO; Heavy Rocket Launcher (+1B), Assault Pistol, AP+DA CCW | **A+** |
| 3 | 38/1.5 | Heavy Rocket Launcher (+1B), Assault Pistol, AP+DA CCW; Strategic Deployment | **A** |
| 1 | 43/1.5 | FTO; AP HMG, Chain Rifle, Pistol, AP+DA CCW | **A−** |

## Role evaluation

| Role | Rating | Reason |
|---|---|---|
| Long-range gunfighting | A | BS13, Mimetism, strong 16–32 inch bands |
| Durability | A | ARM5/BTS6, two Wounds; vulnerable to hacking and post-Frenzy loss of cover BS MOD |
| Points efficiency | A+ (HRL) | Very strong chassis at 33 points |
| Anti-heavy shooting | A− | AP HMG for consistent damage; HRL can spike against HI and moderate ARM TAGs |
| Close combat | A | CC22, MA3, Berserk, AP+DA |
| ARO | B+ | B1, or B1+1 SD linked; expensive to expose |
| Fireteam | A | Distinct Bushi-tai and Sayō packages |
| Independent operation | B+ | Good combat chassis, but no extra Orders or specialist |
| Mission specialist | N/A | Requires support for objectives |

## Weapon comparison

| Weapon | AP HMG | HRL Hit | HRL Blast |
|---|---:|---:|---:|
| FTO points | 43 | 33 | 33 |
| Active Burst (Shizoku) | 4 | 3 | 3 |
| Active linked L2+ | B4+1 SD | B3+1 SD | B3+1 SD |
| Reactive linked L2+ | B1+1 SD | B1+1 SD | B1+1 SD |
| PS | 5 | 5 | 6 |
| Ammo / save | AP / ARM/2 | N / ARM | N / ARM |
| Continuous Damage | No | Yes | Yes |
| Impact Template | No | No | Circular |
| Suppressive Fire | Yes | No | No |

Same ranges: 0–8 inches −3; 8–16 0; 16–32 +3; 32–48 −3. HRL (+1B) is Active Turn only. Special Die permits one extra die followed by discarding one; it does not increase Burst or maximum hits. Both guns have identical B1+1 SD reactive dice in a Level 2 or higher link.

Blast ignores the Partial Cover Saving Roll bonus, not the shooting BS MOD against the primary target. Both HRL modes retain Continuous Damage. Hit is more lethal than Blast against an isolated target without cover (and avoids the template's friendly-model constraints); Blast is generally preferable against covered or clustered targets.

## Anti-HI and anti-TAG damage comparison

### Per successful non-critical hit, target in Partial Cover

Using the N5 Saving Roll rule, failed-save probability p = (20 − PS − effective ARM − applicable cover bonus)/20, clamped to 0–1. AP halves ARM, rounding up. For Continuous Damage, probability of at least k Wounds/STR lost from one hit is p^k, as saves repeat until a successful save or Dead State. The extra save for a critical is a single normal save, not a second Continuous Damage chain.

| ARM | AP HMG ≥1 damage | HRL Blast ≥1 | HRL Blast ≥2 | HRL Blast ≥3 |
|---:|---:|---:|---:|---:|
| 3 | 50% | 55% | 30.3% | 16.6% |
| 4 | 50% | 50% | 25.0% | 12.5% |
| 5 | 45% | 45% | 20.3% | 9.1% |
| 6 | 45% | 40% | 16.0% | 6.4% |
| 7 | 40% | 35% | 12.3% | 4.3% |
| 8 | 40% | 30% | 9.0% | 2.7% |
| 9 | 35% | 25% | 6.3% | 1.6% |
| 10 | 35% | 20% | 4.0% | 0.8% |

Expected damage from a successful non-critical hit: AP HMG p; HRL p/(1−p), before capping at Dead State. This is not a Face-to-Face win probability.

### Representative linked Face-to-Face Order — recalculated

Assumptions: Shizoku's modified Success Value 13, opponent B1 ARO on 10, target in Partial Cover, one target, both weapons in equivalent range/BS conditions, Level 2+ Fireteam, no special immunities or other survival rules. Active AP HMG rolls five and retains four dice; HRL rolls four and retains three. Exact enumeration conditions on the opponent's d20, counts surviving normal/critical successes after discarding one lowest-value die, and convolves damage distributions (including the extra non-CD critical save). Opposing critical cancels all active successes. Values are probabilities of losing at least the stated number of Wounds/STR, not necessarily Dead State.

| Target ARM | AP HMG ≥1 | HRL Blast ≥1 | AP HMG ≥2 | HRL Blast ≥2 | AP HMG ≥3 | HRL Blast ≥3 |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 73.9% | 70.2% | 41.5% | 53.3% | 15.5% | 38.8% |
| 4 | 73.9% | 66.8% | 41.5% | 47.5% | 15.5% | 32.1% |
| 5 | 70.4% | 62.9% | 36.2% | 41.4% | 12.0% | 25.8% |
| 6 | 70.4% | 58.5% | 36.2% | 35.2% | 12.0% | 19.8% |
| 7 | 66.3% | 53.6% | 30.8% | 29.0% | 9.0% | 14.5% |
| 8 | 66.3% | 48.0% | 30.8% | 22.9% | 9.0% | 10.0% |
| 9 | 61.5% | 41.9% | 25.4% | 17.0% | 6.4% | 6.3% |
| 10 | 61.5% | 35.1% | 25.4% | 11.7% | 6.4% | 3.5% |

Interpretation: HRL Blast has better one-Order incapacitation odds against ordinary ARM3–5 two-Wound HI in this scenario. ARM6 HI is roughly equal. Against three-STR ARM6–7 TAGs, HRL's damage spikes are meaningful; ARM8 is close for single-Order incapacitation, but AP HMG much more reliably causes incremental damage. At ARM9–10 AP HMG is preferred for sustained shooting. Out of cover, use HRL Hit when appropriate; probabilities change. Different SVs, opponent Burst, ammo/immunity, special survival rules and positioning change these results; this is not a universal matchup or win-rate table.

**Decision:** pay the 10-point AP HMG premium when sustained, reliable anti-TAG gunfighting is a genuine list requirement. Otherwise the HRL is the default, with strong anti-HI, useful anti-TAG spikes, template pressure and a cheaper chassis. E/M support is complementary disabling, not a substitute for lethal AP fire.

## Profile analysis

### HRL FTO 33/1.5 — A+ (default)

Excellent value for a two-Wound ARM5/BTS6, BS13 Mimetism gunfighter. B3 active, B3+1 SD linked, strong long-range gun; Blast punishes grouped Fireteams and covered targets. Assault Pistol is B4 active (B4+1 SD linked), +3 at 0–8 inches, 0 at 8–16, −6 at 16–24; makes this a viable short-range attacker, not merely a static turret. No Suppressive Fire with HRL. Do not buy a Jizamurai just for a nominal bonus if the rest of the list needs more useful specialists; compact support becomes attractive when it provides genuine defensive/E/M coverage.

### Strategic Deployment HRL 38/1.5 — A

The extra five points are primarily the price of access to Sayō, not just forward placement. [Strategic Deployment](https://infinitythewiki.com/Strategic_Deployment) permits the Fireteam to start 4 inches further forward when Shizoku deploys first as Team Leader. The +8-inch exception requires a scenario/tournament-provided Forward Deployment (+4 inches), not a teammate's native FD. Benefits Pitcher/Disco access, movement and objective reach; may also expose the team to enemy hacking/attack. The profile is not Bushi-tai FTO.

### AP HMG FTO 43/1.5 — A−

B4 and AP for reliable long-range damage, especially heavily armored TAGs. Chain Rifle provides close-range direct-template deterrence. Can enter Suppressive Fire outside a Fireteam. No MSV, X-Visor, extra Order or specialist; premium is for weapon performance, not another chassis benefit. Best when no other reliable high-ARM solution exists.

## Close combat, Frenzy and survival

CC22, MA3 and AP+DA CCW (two saves against halved ARM) give meaningful anti-heavy melee potential even on the HRL profile. Berserk can deliver a CC attack up to combined MOV 20 cm/8 inches against an eligible visible/reachable target, resolving attacks as Normal Rolls rather than FtF. High risk: the opponent can also hit. Do not expend a premium gun unnecessarily when Hatamoto or cheaper melee pieces can perform the job.

Frenzy activates in the States Phase after directly inflicting a Wound or causing an enemy to enter Dead State, granting Impetuous and Limited Cover for the rest of the game. Limited Cover removes the −3 BS protection, retains applicable +3 Saving Roll bonus. This applies even in a Fireteam; decline Impetuous activation to preserve the link. Unlike Hatamoto, Shizoku lacks Nanoscreen. Before Frenzy, Mimetism and Partial Cover can impose −6 BS; afterward only Mimetism's −3 remains (absent other MODs). Keep valuable guns protected during reactive turns. BTS6 helps against hacking but is not immunity; no TinBot. Engineer support clears eligible hacking states; Paramedic can recover Wounds (PH14 = 70% on applicable MediKit PH roll after delivery).

## Fireteams

[Canonical chart](../../../../sectorials/jsa/shindenbutai.md#canonical-fireteam-definitions) and [listbuilding Architecture C](../shindenbutai-listbuilding.md#architecture-c--independent-hatamoto-and-shizoku-centered-bushi-tai). FTO profiles 1–2 are Bushi-tai only (required Jizamurai, max one Shizoku per team); Strategic Deployment profile 3 is Sayō only (required Tanuki, max one Shizoku per team). Strategic Deployment does not count as Sayō composition. Yuriko FTO is a Wildcard but not Bushi-tai equivalent; neither is Yamabushi FTO in Bushi-tai. Three-body formations with two matching equivalents remain L2, not L3.

| Members | Pts/SWC | Level | Role |
|---|---|---:|---|
| HRL FTO + Jizamurai E/M CCW | 54/1.5 | 2 | Budget Duo |
| HRL FTO + Jizamurai E/Mitter | **57/1.5** | 2 | Preferred compact Duo |
| HRL FTO + Jizamurai E/M CCW + Yamabushi Paramedic FTO | 70/1.5 | 2 | Budget medical/scoring |
| HRL FTO + Jizamurai E/Mitter + Yamabushi Paramedic FTO | **73/1.5** | 2 | Mobile specialist Haris/Core |
| HRL FTO + Jizamurai SMG + Yuriko E/Mitter FTO | **80/1.5** | 2 | Defensive Engineer toolbox |
| HRL FTO + Jizamurai E/Mitter + Yuriko Panzerfaust FTO | 80/1.5 | 2 | Engineer plus complementary anti-heavy weapons |
| AP HMG FTO + Jizamurai E/Mitter | 67/1.5 | 2 | Dedicated anti-armour Duo |
| Strategic Deployment HRL + Tanuki Hacker | 58/2 | 1 | Compact forward toolbox; no SD |
| Strategic Deployment HRL + Tanuki Hacker + Yamabushi Paramedic FTO | **74/2** | 2 | Preferred offensive/scoring Sayō Haris |
| Strategic Deployment HRL + Tanuki Hacker + Rui Shi MSV2 Spitfire | **81/3** | 2 | Double gunfighter, MSV, Pitcher and Disco |

See [Jizamurai analysis](jizamurai-hanryodan.md). E/Mitter is the preferred partner because it provides a different answer to hard targets; SMG is attractive when Yuriko brings E/Mitter. Yamabushi uses limited AVA2 that could otherwise provide independent Camo pressure. Tanuki Hacker's Disco projects Eclipse (MSV cannot see through it); normal Smoke from another source supports Rui Shi MSV2. Bushi-tai three-body packages can occupy the Core slot instead of Haris, preserving Haris for Sayō; Sayō is Duo/Haris only.

Prefer independent Hatamoto for NCO/LT Order use, close assault, objectives and Suppressive Fire (eligible guns), with a distinct Shizoku support team. Mixing them is legal and useful for sequential lane clearing and assault, but movement and final positions often diverge. Avoid a large elite Core unless it solves a specific mission or terrain problem. Shizoku benefits from +1 SD, especially the HRL; it does not need a second expensive primary attacker to receive that bonus.

## Competition and AVA2

| Competitor | Pts/SWC | Trade-off |
|---|---|---|
| Raiden HRL | 25/1.5 | Hidden Deployment/Minelayer, better ambush; Shizoku +8 buys durable active gun |
| Tanuki MSV2 HMG | 29/1.5 | Better visor/normal-Smoke shooting, fragile one-Wound chassis |
| Garon HMG | 23/1 | Total Reaction, dedicated ARO, fragile REM |
| Rui Shi MSV2 Spitfire | 23/1 | Cheap mobile visor gun, shorter range |
| Mechazoid AP HMG | 66/1.5 | STR3, Tactical Awareness, SR−1, more dedicated anti-TAG power; +23 points over Shizoku AP HMG |

AVA2 can support separate Bushi-tai and Sayō modules. Two FTO HRLs cost 66/3 before partners; FTO HRL + AP HMG 76/3; FTO HRL + Strategic Deployment HRL 71/3. The mixed HRLs give the most distinct Fireteam structures. Do not place two Shizoku in one team. With two Hatamoto already present, one Shizoku is generally enough; avoid concentrating too many points and Orders in Hackable HI.

## Evidence

- [#233 vs Torchlight, The Dig](https://www.youtube.com/watch?v=FvBYsI8A0jY&t=374s): HRL FTO was the standout gun in player's usual four-body Samurai team with Hatamoto Spitfire, Jizamurai E/Mitter and Yamabushi Paramedic. Projected 9–1, stopped early.
- [#224 vs Tohaa](https://www.youtube.com/watch?v=vPztpiEWMy8): Strategic Deployment HRL with Tanuki Hacker and Yamabushi Paramedic, independent Hatamoto LT/NCO Spitfires. Supports distributed attacker concept.
- [#055 vs ISS](../../../battle-reports/051-060-n5-battle-report-tactical-analysis.md): AP HMG Shizoku with Hatamoto Plasma and two Jizamurai, reconstructed four-model formation under historical rules.
- [#088 vs Hassassin](../../../battle-reports/081-090-n5-battle-report-tactical-analysis.md): two Hatamoto and Shizoku FTO (weapon unconfirmed) in five-body Core; lost 3–8.
- [MetaChemistry #115](https://www.youtube.com/watch?v=QocRYhd9dpE&t=1235s): complementary range coverage, strong CC and Berserk in Bushi-tai.

Sample is qualitative, not a tournament usage census. Exact proposed compact Bushi-tai Haris/Core configurations are theorycraft; the Sayō Paramedic team was observed.

Rules: [weapon chart](https://infinitythewiki.com/Weapon_Chart), [Saving Rolls](https://infinitythewiki.com/Saving_Roll), [Continuous Damage](https://infinitythewiki.com/Traits#Continuous_Damage), [Face to Face](https://infinitythewiki.com/Face_to_Face_Rolls), [Fireteam Bonuses](https://infinitythewiki.com/Fireteam_Bonuses), [Frenzy](https://infinitythewiki.com/Frenzy), [Limited Cover](https://infinitythewiki.com/Limited_Cover), [Berserk](https://infinitythewiki.com/Berserk).

**Project tags:** Value (HRL), Fireteam, Anti-Tech (AP HMG/AP+DA CCW against heavy targets), Toolbox (Strategic Deployment package); not general Apex. Ratings editorial. Default HRL FTO A+; Strategic Deployment A; AP HMG A−.
