# Agêma Marksmen — Vanilla ALEPH N5.3

**Overall: A+ — excellent independent long-range anti-Mimetism and reactive defense.** Both profiles cost 27/1.5; the Missile Launcher (+1SD) is the preferred dedicated ARO, while the Hidden MULTI Sniper is the concealed ambush and secondary active gun. Recommended 0–1, leaning toward 1 when SWC permits.

**Tags:** ARO · Anti-Mimetism · Anti-Tech · Mod-Stacking · Smoke Shooting · Value.

**Sources:** [Pinned ALEPH roster](../../../../sectorials/aleph/aleph.md#agêma-marksmen), [November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), [Steel Phalanx Agêma analysis](../../SteelPhalanx/units/agema.md), [Knauf](knauf.md), [Vanilla listbuilding](../vanilla-aleph-listbuilding.md), [MSV](../../../../rules/5c_Equipment/Multispectral_Visor.md), [Hidden Deployment](../../../../rules/8_Game%20States%20and%20Glossary/Hidden_Deployment_State.md), [Surprise Attack](../../../../rules/5b_Special%20Skills/Surprise_Attack.md), [Weapon Chart](../../../../rules/4_Ammunition%20and%20Weaponry/Weapon_Chart.md). Analysis dated 5 December 2026. Ratings are editorial, not measured tournament performance.

## Profiles

ID 602; Regular MI; AVA1; no ordinary Fireteam access. MOV 4-4, CC15, BS13, PH11, WIP13, ARM2, BTS3, VITA1, S2. Shared MSV2, Courage, Breaker Pistol, CC Weapon.

| Opt | Pts/SWC | Loadout and additional skills | Rating |
|---|---|---|---|
| 1 | 27/1.5 | MULTI Sniper Rifle; Hidden Deployment, Surprise Attack (-3) | A+ |
| 3 | 27/1.5 | Missile Launcher (+1SD), Pulzar; Camouflage (1 Use), Decoy (1) | A+ — preferred dedicated ARO |

The ML modifier was verified in Vanilla Army revision 7.26329.480, unit 602, group 1, option 3, weapon ID 58, extra ID 308. The pinned Vanilla roster was corrected in commit [02c911f](https://github.com/ACParadox/Infinity/commit/02c911fae35bf0e50ebbbbcd325217fe91fd422b). The modifier is weapon-specific; it does not apply to Pulzar or the sniper. Unlike Steel Phalanx, Vanilla has AVA1, so taking both profiles is not legal.

## Missile Launcher (+1SD) — preferred dedicated ARO

- MSV2 negates Mimetism (-3/-6) and ordinary Smoke visibility penalties. Valuable against opponents who would otherwise bypass or dominate conventional AROs.
- +1SD applies in both turns. At native B1, roll two dice and discard one; at most one missile hit. Particularly strong in reactive turn without needing a Fireteam bonus.
- AP+EXP hit mode forces three saves at half ARM; EXP blast mode threatens clustered Fireteams via the circular impact template. Do not combine the template with AP+EXP hit mode.
- Camouflage (1 Use) + Decoy (1) permits two CAMO markers subject to Decoy rules, one real and one replica. Revealing the real trooper removes the replica. Camouflage cannot be restored once expended.
- Pulzar provides a short-range direct-template deterrent against attackers that close the distance.
- Provides a pooled Regular Order immediately while eligible, including while Camouflaged.
- ARM2/BTS3/VITA1, no Mimetism or NWI: fragile once revealed. Use cover and selective firing lanes; do not expose it to every high-Burst enemy attacker.

### +1SD reliability

For a Normal Roll, before opposing dice and saves:

| Effective BS | B1 | B1 +1SD |
|---:|---:|---:|
| 7 | 35% | 57.75% |
| 10 | 50% | 75% |
| 13 | 65% | 87.75% |
| 16 | 80% | 96% |

The chance of rolling at least one critical die increases from 5% to 9.75% at these target numbers. These figures are not Face-to-Face win rates or casualty probabilities. Enemy Burst, modifiers and saves remain important.

## Hidden MULTI Sniper — ambush and secondary active gun

Hidden Deployment conceals both the model and its location. Reveal for an eligible ARO when an opponent commits to a vulnerable route or an attack on another trooper, or activate it for an opening attack. Surprise Attack (-3) applies only to eligible active-turn Face-to-Face Rolls, not a reactive reveal.

Active B2 with AP/DA/Shock ammunition choices, MSV2 and normal Smoke synergy offers better conventional active shooting flexibility than the missile. Native reactive B1 and no Pulzar. While in Hidden Deployment at Order Count, its Order is not contributed to the shared pool; its own Order can be used to activate/reveal it. Once revealed, it contributes normally in later eligible Tactical Phases. It may deploy openly if the immediate pooled Order matters more than concealment.

Once revealed, the sniper has no Camouflage, Decoy, Mimetism or NWI to protect it. Do not use it as an indiscriminate exposed ARO.

## Vanilla ALEPH competition

| Unit | Pts/SWC | Main advantage |
|---|---|---|
| Agêma ML | 27/1.5 | MSV2, +1SD, AP+EXP, marker deception |
| Agêma MSR | 27/1.5 | MSV2, Hidden Deployment |
| Dasyu MSR | 34/1.5 | Hidden Deployment, Mimetism (-6), Infiltration |
| Proxy Mk.2 MSR | 26/1.5 | Mimetism (-6), Infiltration, NWI |
| Proxy Mk.4 HRL | 26/1.5 | BS14, ARM5, VITA2 |
| Knauf | 31/1.5 | B3 active, MSV1, Mimetism (-3) |
| Zayin HMG | 24/1 | Total Reaction, repairable |
| Zayin Thunderbolt | 19/0 | Cheap Total Reaction |
| Riksha HRL | 20/1.5 | Mobile, Mimetism (-3), repairable |
| Deva MSV2 Spitfire | 29/1 | B4 active, MSV2, NWI |

- **Dasyu:** better defensive modifier stacking and midfield angles, but seven points more and no visor. Complementary rather than redundant. Combining with Agêma requires 3 SWC.
- **Posthumans:** excellent independent chassis and shared G:Jumper order efficiency, but the quoted costs are individual Proxy bodies, not standalone legal units. Selecting the Mk.2 sniper also displaces the Mk.2 Hacker; selecting the Mk.4 HRL displaces its HMG. Agêma contributes a separate Regular Order when eligible and adds MSV2.
- **Knauf:** better sustained B3 conventional active sniper, particularly against Mimetism (-3) targets without visors; Agêma is cheaper, provides stronger anti-Mimetism and Smoke synergy, and is generally preferable for defense.
- **Zayin/Riksha:** cheaper defensive and repairable REMs, especially the zero-SWC Zayin. Agêma adds superior anti-armour threat, MSV2, deception and is not hackable. It need not replace these tools if lanes and SWC justify both.
- **Deva:** better mobile sustained Smoke shooter at Spitfire ranges, with B4, NWI and 0.5 less SWC. Agêma is substantially stronger as a long-range defensive threat.

## Smoke and listbuilding

| Smoke source | Points | Additional utility |
|---|---:|---|
| Myrmidon Chain Rifle | 16 | Mimetism (-6), templates, MA3 |
| Penthesilea | 28 | Mobile specialist, CC, Smoke Grenade Launcher |
| Hippolyta | 37 | PH14, Mimetism (-6), powerful CC |

Agêma + basic Myrmidon costs 43/1.5, combining a long-range anti-Mimetism gun/ARO with Smoke, CC and templates. Even a B1+1SD missile can be useful offensively against expensive or clustered targets through Smoke. Return fire remains subject to the opponent's MSV, Sixth Sense and other applicable rules. Eclipse blocks friendly MSV too; White Noise and Albedo can counter the visor. Maintain a separate non-MSV attack axis.

Marut or Asura can supply the main sustained MSV attacker, while Agêma independently covers a defensive lane and lets the expensive piece remain protected in the reactive turn. Not compulsory if adequate defense already exists. Do not sacrifice essential specialists, Regular Order infrastructure or primary attack capability to fit an additional ARO.

## Role ratings

| Role | MSR | ML (+1SD) |
|---|---:|---:|
| Active gunfighting | 8/10 | 7/10 |
| Reactive gunfighting | 7/10 | 9/10 |
| Anti-Mimetism | 10/10 | 10/10 |
| Anti-TAG | 7/10 | 9/10 |
| Anti-Fireteam | 6/10 | 10/10 |
| Ambush potential | 10/10 | 7/10 |
| Survivability after reveal | 3/10 | 3/10 |
| Points efficiency | 9/10 | 10/10 |
| Overall | A+ | A+ |

**Selection: 0–1, leaning toward 1.** Default to ML (+1SD) for dedicated defense and anti-armour pressure; select Hidden MSR for concealed timing or secondary active shooting. The main opportunity cost is 1.5 SWC, rather than its 27-point price. No new global ranking or inventory changes.
