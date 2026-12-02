# Agêma Marksmen — Steel Phalanx (Infinity N5.3)

**Verdict: A+ overall.** Exceptional independent anti-Mimetism/anti-Smoke long-range support. Both 27/1.5 profiles are A+; **Missile Launcher (+1SD) is the preferred dedicated ARO profile**, while the Hidden MULTI Sniper is the preferred concealed ambush and secondary active-turn gunfighter.

**Sources:** [Pinned roster](../../../../sectorials/aleph/steel-phalanx.md#agêma-marksmen--agema-marksmen) · [Listbuilding](../steel-phalanx-listbuilding.md) · [Global ARO ranking](../../../list-building/aro-units-apex-and-value.md) · [Owned inventory](../../../../inventory/steel-phalanx.md) · [MSV](../../../../rules/5c_Equipment/Multispectral_Visor.md) · [Hidden Deployment](../../../../rules/8_Game%20States%20and%20Glossary/Hidden_Deployment_State.md) · [Decoy](../../../../rules/8_Game%20States%20and%20Glossary/Decoy_State.md) · [Surprise Attack](../../../../rules/5b_Special%20Skills/Surprise_Attack.md) · [Weapon Chart](../../../../rules/4_Ammunition%20and%20Weaponry/Weapon_Chart.md). N5.3, Army version 7.26246.159, [pinned raw Army data](https://raw.githubusercontent.com/massayoshi/infinity-army-backup/6b79f39a3abbf5cd3d837fb9dc65e411fc35244b/n5/steel-phalanx/7.26246.159.json). Analysis revised 1 December 2026; ratings are editorial.

## Profile

Army ID 602; Regular MI; AVA2; S2; no Fireteam access.

| MOV | CC | BS | PH | WIP | ARM | BTS | VITA | S |
|---|---|---|---|---|---|---|---|---|
| 10-10 | 15 | 13 | 11 | 13 | 2 | 3 | 1 | 2 |

Shared: Courage, MSV2, Breaker Pistol, CC Weapon.

| Option | Points / SWC | Weapons and additional skills | Rating |
|---|---|---|---|
| 3 ML | **27/1.5** | Missile Launcher **(+1SD)**, Pulzar; Camouflage (1 Use), Decoy (1) | **A+ — default dedicated ARO** |
| 1 MSR | 27/1.5 | MULTI Sniper Rifle; Surprise Attack (-3), Hidden Deployment | **A+ — concealed ambush / secondary active gun** |

The ML modifier was verified in the pinned Army JSON: unit 602, profile group 1, option 3, weapon ID 58 with extra ID 308 (+1SD). The Steel Phalanx roster has been corrected. Do not conflate the two profiles or assume the ML retains Hidden Deployment.

## Missile Launcher (+1SD) — preferred dedicated defense

- MSV2 cancels Mimetism (-3/-6) and ordinary Smoke visibility penalties, directly addressing targets that can impede the Greek assault force.
- +1 SD applies in active and reactive turns: roll two dice, discard one, retain at most one hit at native B1. It is not +1 Burst and cannot deliver two ordinary missile hits. The improvement to Face-to-Face reliability is particularly valuable on such a destructive weapon.
- AP+EXP hit mode threatens armored HI/TAGs (three saves at half ARM); EXP blast mode threatens clustered Fireteam members and other nearby targets via the circular impact template. Select the mode for the actual target; do not combine the AP of hit mode with the template of blast mode.
- Camouflage (1 Use) + Decoy (1) allows two CAMO markers, one real and one replica, placed according to Decoy rules. The enemy must account for both possible positions; a replica is not a second weapon or a moving model. Revealing the real trooper removes the replica. Once Camouflage is spent, it cannot be restored.
- Pulzar is a useful short-range direct-template deterrent, targeting BTS rather than ARM; it is a separate weapon and does not inherit the ML's +1SD.
- Contributes a pooled Regular Order immediately while eligible, even in Camouflaged State. This matters in Steel Phalanx's expensive, Order-hungry lists.
- ARM2/BTS3/VITA1, no Mimetism, no sustained defensive marker state. Choose a useful covered lane rather than expose the unit to every opposing attack piece.

### Quantifying +1SD

For a Normal Roll at the stated effective BS, before any opposing dice or saves, the probability of at least one successful die is 1-(1-BS/20)^2 for B1+1SD, versus BS/20 for ordinary B1.

| Effective BS | B1 | B1 + 1 SD |
|---|---:|---:|
| 7 | 35% | 57.75% |
| 10 | 50% | 75% |
| 13 | 65% | 87.75% |
| 16 | 80% | 96% |

At these target numbers, the chance of at least one critical die is 9.75% vs 5%. These are not Face-to-Face win rates or casualty probabilities. Opposing Burst, BS, MODs, cover, saves and weapon mode matter.

## MULTI Sniper — concealed defense and surgical offense

- Hidden Deployment keeps both model and location concealed; the opponent cannot simply plan around the known sniper lane. Reveal when a dangerous attacker is exposed, an enemy commits to attacking another friendly unit, or an otherwise safe route becomes vulnerable.
- Surprise Attack (-3) applies to relevant opposing Face-to-Face Rolls on the eligible first **active-turn** attack from Hidden Deployment; never apply it to a reactive reveal.
- Active B2, AP/DA/Shock ammunition choices and broad favorable range bands provide greater flexibility than the ML. DA imposes two saves per hit; AP reduces ARM. Native ARO B1, without the ML's extra die.
- A hidden trooper does not contribute its Order to the shared pool during the Tactical Phase; its personal Order can be used to reveal/activate it. Once revealed, it contributes normally in subsequent eligible Tactical Phases. Deploy openly if the shared Order is more valuable than the ambush.
- No second Hidden Deployment after revealing, and no Camouflage or Decoy on this profile. One VITA and no Mimetism make prolonged exposure poor value.

## Comparison and opportunity cost

| Capability | Hidden MSR | ML (+1SD) |
|---|---|---|
| Active dice / maximum hits | 2 / 2 | 2 keep 1 / 1 |
| Reactive dice / maximum hits | 1 / 1 | 2 keep 1 / 1 |
| Anti-armor | AP | AP+EXP |
| Multiple saves per ordinary hit | DA (2) | EXP (3) |
| Impact template | No | Yes, blast mode |
| Complete concealment | Yes | No |
| Deployment deception | Hidden position | Two CAMO markers |
| Surprise Attack | Active only | No |
| Immediate pooled Regular Order | Not while hidden in Tactical Phase | Yes, if eligible |
| Close-range backup | Breaker Pistol | Pulzar + Breaker Pistol |

- **Atalanta Hidden MSR 38/1.5:** BS15/MSV2/Marksmanship, Surprise Attack and Hidden Deployment. Superior precision but +11pts, same SWC and still one VITA.
- **Atalanta TR MSR 41/1.5:** BS15/MSV2/Marksmanship with true B2 reactive sniper (potentially two hits); not Hidden Deployment. Superior repeatable pure sniper duelist, but +14pts. Agêma ML offers AP+EXP/impact-template threat and marker deception for less.
- **Makhai ML 31/1.5:** MSV1, Mimetism (-3), Tactical Awareness and legal Fireteam access; only partial Mim(-6) cancellation. Stronger team integration and personal Order economy, not the same independent anti-Mimetism role.
- **Phoenix HRL 32/1.5:** Mimetism (-6), NWI, Smoke and Myrmidon Core access; good complementary non-MSV attack/ARO and more durable after reveal. Does not itself solve enemy Mimetism (-6).
- **Agamemnon AP HMG 65/1.5:** independent sustained high-Burst attack engine, repairable TAG and Tactical Awareness; Agêma complements rather than replaces it.

At favorable +3 range against a covered target with Mimetism (-6), Agêma shoots on BS13, while Atalanta's Marksmanship and BS15 give BS18 before other modifiers. The +5 is meaningful, but the ML's lower cost and destructive hit are compelling. Saving 11 points vs Hidden Atalanta can fund a K2 FTO; saving 14 vs TR Atalanta can fund two Lamedhs if AVA, slots and list needs permit. Netrods/Lamedhs and potentially Probot are already assumed in the basic support floor; savings can also be spent on improving the assault or mission package.

## Steel Phalanx listbuilding and counters

Normal Smoke from a basic 16pt Myrmidon or Machaon creates favorable MSV2 firing opportunities, subject to the opponent's return-fire rules, MSV, Sixth Sense and other modifiers. Eclipse (including applicable Disco Baller effects) does not allow friendly MSV to shoot through it. White Noise, Albedo and Reflective visibility rules are important counters. Maintain a separate non-MSV attack route, typically Phoenix, Hoplite or Agamemnon.

Agêma is not a primary sustained attacker or mission specialist. MSV2 does not automatically Discover CAMO or cancel Surprise Attack, and low Burst, close-range attacks, hacking-related support such as White Noise, templates and enemy high-Burst shooters remain concerns.

**AVA2 package:** ML + hidden MSR = 54pts/3SWC. Visible marker threats shape routes while the concealed sniper can punish an alternative approach. Credible dedicated defensive module alongside a Myrmidon assault team, particularly on tables with multiple long lanes. Situational rather than a default: two fragile independent pieces, half of a standard 6 SWC allowance, and one temporarily withheld pooled Order. Avoid stacking both with Atalanta without a specific mission/table justification.

## Ratings and global ranking

| Role | MSR | ML (+1SD) |
|---|---:|---:|
| Active gunfighting | 8/10 | 7/10 |
| Reactive gunfighting | 7/10 | 9/10 |
| Ambush potential | 10/10 | 7/10 |
| Anti-Mimetism | 10/10 | 10/10 |
| Anti-TAG | 7/10 | 9/10 |
| Fireteam punishment | 6/10 | 10/10 |
| Order economy | 6/10 | 9/10 |
| Survivability after reveal | 3/10 | 3/10 |
| Points efficiency | 9/10 | 10/10 |
| Overall | A+ | A+ |

The current unified medium/long-range ARO ranking lists both profiles jointly at **#23 A+** and omits +1SD. Recommend evaluating the ML independently and considering a top-15 placement, comparing it with other high-impact ARO units rather than automatically assigning a rank. This is a proposed change, not an approved or committed global ranking revision.

## Inventory and recommendation

One dedicated Agêma owned (AVA2), one Atalanta owned. A possible second Agêma via an OSS proxy is unconfirmed; do not increase owned totals. Check silhouette, visual clarity, donor availability and proxy collision before assigning it. No urgent additional purchase.

**Default:** one Agêma ML (+1SD) for economical dedicated long-range defense and anti-Mimetism. Select hidden MSR when concealed timing or secondary active shooting matters more. Both complement the assault core; neither is compulsory if another credible long-range/anti-Mimetism plan already exists.
