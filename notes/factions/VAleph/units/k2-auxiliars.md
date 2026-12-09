# K2 Auxiliars — Vanilla ALEPH (Infinity N5.3)

**Verdict: S / 9–9.5/10; recommended 0–1 (AVA1).** Outstanding inexpensive Regular Order and defensive control. E/Marat and PARA Mine Dispenser are equally strong general choices; Cybermines are especially complementary to Pilot-X's RacerBots. The airborne Specialist is a distinct mission choice. Prefer two RacerBots when buying Pilot-X, but do not automatically cut the K2. Ratings are tactical judgments, not measured tournament win rates.

**Sources:** [Corrected ALEPH roster](../../../../sectorials/aleph/aleph.md#k2-auxiliars), [Army 7.26329.480 — November 25 2026, unit 1856/group 1](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/aleph/7.26329.480.json), [Steel Phalanx K2 analysis](../../SteelPhalanx/units/k2-auxiliars.md), [Pilot-X/RacerBots](pilot-x.md), [Thorakitai](thorakitai.md), [Mine Dispenser](https://infinitythewiki.com/Mine_Dispenser), [Drop Bears](https://infinitythewiki.com/Drop_Bears), [Mines](https://infinitythewiki.com/Mines), [Traits](https://infinitythewiki.com/Traits), [Reload](https://infinitythewiki.com/Reload). Reviewed December 7, 2026.

## Profiles

Army ID 1856, HI, Regular, Hackable, STR, S2, AVA1. MOV 4-4, CC18, BS11, PH12, WIP13, ARM2, BTS3, STR1. Shared Courage, No Wound Incapacitation (NWI), Remote Presence. All profiles have Flash Pulse (+1B), Breaker Pistol (+1B), PARA CC Weapon (-6).

| Option | Pts/SWC | Distinct equipment/skills | Standalone | With two RacerBots |
|---|---|---|---|---|
| 1 FTO | 11/0 | E/Marat | 9.5 | 9.5 |
| 2 FTO | 12/0 | Mine Dispenser (Cybermines) | 9 | 9.5 |
| 3 FTO | 12/0 | Mine Dispenser (PARA) | 9.5 | 8 |
| 4 | 18/0 | E/Marat, GizmoKit, Parachutist, Specialist Operative, Super-Jump (Jet Propulsion) | 9 | 9 |

All four options and base skills audited against November Army JSON. Weapon 176 extra 341 is Cybermines, extra 342 PARA. The two 12-point profiles are not duplicates. Option 4 is not FTO.

## Durability and shared weapons

- STR1/NWI offers a second active damage threshold; Shock's special VITA1 rule does not bypass it. Remote Presence offers two Unconscious levels and Command Token Engineer repair rerolls. Choose NWI or preserve recovery access when entering an eligible Unconscious level; a subsequent wound in NWI kills directly. Do not count NWI as an extra STR plus two further Unconscious levels.
- ARM2 becomes effective ARM5 against applicable attacks in Partial Cover; S2 is easy to hide. Hackable HI status exposes a cheap Order to Isolation, Immobilized-B and hostile Repeaters. It is not a REM and cannot receive RemDriver merely because it has STR.
- Flash Pulse (+1B): WIP13, active B2; useful nonlethal disruption at 8–24 inches (+3). Ordinary ARO B1.
- Breaker Pistol (+1B): active B3, PS8 AP versus BTS, +3 at 0–8 inches. Actual lethal short-range shooting, unlike the RacerBot's weapon package.
- PARA CC Weapon (-6): CC18, opponent CC MOD -6, failed PH-6 save causes IMM-A. Useful deterrent, not an elite melee assassin.

## E/Marat — 11/0

Immediate large-template threat, PS7, two saves at half BTS (round up). Failed save causes Isolation and, for applicable heavy/Hackable troop classes, IMM-B. Nonlethal; an enemy may Dodge. Conditional probability of at least one failed save after a hit: BTS0 87.75%, BTS3 79.75%, BTS6 75%, BTS9 64%, BTS12 57.75%, before applicable immunities. Protect Lieutenant, hackers, Netrods, support REMs and TAG repair infrastructure. No mine-placement Orders required. Cheap infantry can trade into it; a Thorakites FO adds lethal SMG/Pulzar and specialist access for 2 points more.

## Mine Dispenser — 12/0

### Mechanics and offensive placement

Mine Dispenser is a Targetless BS Weapon, using Drop Bears BS Mode. Choose a legal empty location (ordinary BS Attack requires LoF to the location, not necessarily to the enemy) and roll BS11 plus range MOD. A successful roll places a visible MINE(-3) token in Conclusion. It cannot trigger during its placement Order. It can be placed directly beside a revealed enemy, even with that enemy already in its trigger area. A lone enemy CAMO Marker prevents placement unless a valid non-camouflaged enemy is also inside the trigger area; this weapon does not have Intuitive Attack.

The placement is normally a Normal Roll: an enemy shooting at the dispenser and the dispenser targeting an empty location do not directly affect one another's rolls. Enemy Cover/Mimetism do not penalize a shot at an empty location. Avoid exposing the K2 to enemy fire; safe firing geometry is more valuable than trading. The local rules file contains contradictory unofficial commentary about Face-to-Face and Cover: defer to official Targetless/BS Attack/Face-to-Face rules, not those annotations. Speculative Attack can place without LoF if a legal trajectory exists, at -6, B1.

Mines trigger when an enemy declares or executes a Skill/ARO in the small-teardrop trigger area, excluding Total Cover from blast focus. No triggering if the template would hit a friendly model. Mine detonation is independent of gunfighter Face-to-Face rolls; simply being shot at without declaring/executing a Skill/ARO does not trigger it. Dodge movement itself does not trigger a mine. Place near a hard target, then use an independent gunfighter to force an awkward reaction; no immediate mine attack in the placement Order. In N5 FAQ v0.1, use a legal placement surface and apply the fired-deployable placement clarification.

### Reliability

Disposable(2), B1 with optional Double Shot B2; failures expend ammunition. B2 uses both charges. At two distinct legal locations each at BS14, B2 probabilities are 9% zero mines, 42% one, 49% two; do not treat 91% at least one as probability of two. No overlapping or illegal placement assumed.

| Range | Effective BS | B1 | B2 at least one | Speculative B1 |
|---|---:|---:|---:|---:|
| 0–8" | 11 | 55% | 79.75% | 25% |
| >8–16" | 14 | 70% | 91% | 40% |
| >16–24" | 8 | 40% | 64% | 10% |
| >24–48" | 5 | 25% | 43.75% | 0% |

### PARA versus Cybermines

| | PARA | Cybermine |
|---|---|---|
| Avoidance | Dodge PH-3 | Reset WIP-3 |
| Save | PH-6 | Two BTS saves, PS5 |
| Failed save | IMM-A | Stunned, or IMM-B on Hackable troops/Hackers |
| Lethal | No | No |

PARA conditional failed-save probabilities: PH10 80%, PH12 70%, PH14 60%, PH16 50%. Good against fast or durable troops that would be expensive to kill. Cybermines do not cause Isolation or halve BTS. Cybermines and a conventional shooter create a particularly difficult choice because Dodge cannot evade the Cybermine and Reset cannot oppose conventional shooting. Similarly, overlapping Cybermine and PARA trigger areas threaten different avoidance skills. Enemy can choose no ARO, accept an unopposed shot, or remove/avoid a mine; this is pressure rather than a guaranteed immobilization.

### Baggage

The 8/0 Probot with Baggage, native Repeater and Deactivator lets a dispenser recover charges with Reload in ZoC of a non-Null Baggage model (or via applicable automatic States Phase reload). Previously placed mines persist. Plan a practical reload route rather than assuming unlimited mine placement for free. Baggage also reloads Danavas Pitchers and other Disposable gear.

## Airborne Specialist — 18/0

WIP13 Specialist Operative, Parachutist, Jet Propulsion, GizmoKit, E/Marat and NWI. Affordable flank objective runner, E/M disruptor and occasional repair utility. No Combat Jump; legal edge arrival without a PH Roll, outside enemy DZ. Off-table unit does not contribute a pooled Regular Order; normally uses its own arrival Order. Can deploy normally if early order economy matters. No Fireteam access.

| Alternative | Pts/SWC | Advantage |
|---|---|---|
| K2 SO | 18/0 | Durable inexpensive scorer with E/M |
| Garuda FO | 20/0 | Faster, Mimetism(-3), Combi, Combat Jump |
| Ekdromoi HD | 23/0.5 | WIP14, hacking, lethal template, MA3, Combat Jump |
| Ekdromoi KHD | 25/0 | WIP14, Cybermask, melee and Combat Jump |

Choose K2 for inexpensive scoring and resilience rather than assassination.

## Fireteam access — corrected November 25 chart

The earlier conversation's no-Fireteam assumption is superseded by the December 7 chart audit on main. ALEPH may field up to two Duos, one Haris and no Core. K2 FTO options 1–3 are Wildcards (max one), eligible for Fireteams I Duo or Fireteams II Duo/Haris under normal formation rules; no Counts-as entry. Option 4 cannot link. Pilot-X/RacerBots remain independent, not Fireteam members.

Examples (verify exact partner profile in roster before building): 
- Fireteams I: K2 + Hoplite HMG, or K2 + Danavas. Economical shared movement with a heavy gun or hacker. Do not claim L2 merely because two members are linked.
- Fireteams II: K2 + Sophotect Duo, or two same-identity Riksha plus K2 Haris. K2 itself does not supply matching identity; a legal Haris with two matching members can reach L2 under composition rules. If L2 bonus applies, the K2 B1 dispenser at good range is 91% with +1SD rather than 70%; B2 with +1SD is 97.3% at least one. No bonus on Speculative Attack.
- Do not expose an entire team for a targetless placement or assume all formations get extra dice.

## K2 versus RacerBot Mk-III

| | K2 dispenser | RacerBot |
|---|---|---|
| Cost/AVA | 12/0, AVA1 | 8/0, up to two with Pilot-X |
| MOV | 4-4 | 8-4 |
| CC/BS/PH/WIP | 18/11/12/13 | 13/11/12/11 |
| ARM/BTS | 2/3 | 0/3 |
| STR | 1 + NWI | 1 |
| Cover | Yes | No Cover |
| Mine | Cyber or PARA | PARA |
| Other | Flash Pulse +1B, Breaker Pistol +1B | Light Riotstopper, Stun Pistol, Deployable Repeater |
| Special protection | Courage, Remote Presence | Courage, Remote Presence, ECM Hacker(-3), Bangbomb(+4), Dodge(+2"), 360° Visor |
| RemDriver | Ineligible HI | Eligible REM |
| Selection | Independent, FTO Wildcard | Must include Pilot-X; all in same Combat Group |

Both base BS11 dispensers have identical standalone odds. RacerBot's first Move plus a good-band shot reaches up to 24 inches versus K2's 20, terrain permitting. A RemDriver RacerBot BS13 places at BS16: B1 80%, B2 96% at least one. Usually prefer RemDriver on Zayin or an actual combat REM instead. Bangbomb +4 is conditional on eligible non-template attacks, not universal PH16; enhanced Dodge movement up to 4 inches. RacerBot's No Cover and ARM0 make it fragile when actually taking shots. K2's cover, NWI, ARM and pistol make it more durable and capable of lethal close combat. RacerBot excels at mobile deployment, disposable trading and projecting hacking via three Deployable Repeaters each. These are not native mobile Repeaters.

When Pilot-X is already selected, both RacerBots are high-value eight-point Orders. Without Pilot-X, the correct minimum comparison is 31/0.5 for Pilot-X + one RacerBot vs 12/0 for independent K2, not 8 vs 12 alone.

| Package | Pts/SWC | Regular Orders |
|---|---|---:|
| K2 dispenser + Probot | 20/0 | 2 |
| Pilot-X + one RacerBot | 31/0.5 | 2 |
| Pilot-X + two RacerBots | 39/0.5 | 3 |
| Pilot-X + one RacerBot + K2 Mine | 43/0.5 | 3 |
| Pilot-X + two RacerBots + E/Marat K2 | 50/0.5 | 4 |
| Pilot-X + two RacerBots + K2 Mine | 51/0.5 | 4 |
| Above + Baggage Probot | 59/0.5 | 5 |

**Mixed mine package:** 59/0.5 with two RacerBots, Pilot-X, Cybermine K2 and Probot. Four initial PARA and two Cybermine charges, six deployable Repeaters and one native Repeater, with reload access. Use separate routes and concentrate overlapping types where an enemy is likely to contest them. Actual minefield requires successful rolls and Orders; not free Turn-0 coverage. Do not spend every Order establishing infrastructure instead of attacking/scoring.

**Suggested defensive foundation:** Pilot-X23 + two RacerBots16 + K2 E/Marat11 or Cyber12 + Probot8 + Zayin Thunderbolt19 + two Netrods12 = 89–90/0.5, eight Regular Orders if deployed/surviving, seven other troop slots. A Mk1 Engineer or other recovery specialist should be accessible. Slot pressure and mission bodies may warrant fewer support pieces.

## Battle reports, tournaments and media

### Direct evidence: Adepticon 2025 winner, Vanilla ALEPH

[Tactical Awareness — How Owen won Adepticon 2025](https://open.spotify.com/episode/0YhA9K7K2xJkiCzqI7PcbV) (April 4, 2025); [published army lists](https://forum.corvusbelli.com/threads/n5-tournament-adepticon-2025-sattellite.43479/). Original podcast transcript reviewed December 7. Winner fielded PARA Mine Dispenser K2 with Maximus LT, Danavas, Mk2 sniper/Mk4 HMG, Netrods, Sophotect, Dawons, Lamedhs, Probots and Samekh. Two Baggage bots enabled reloading. Do not copy historical list costs or rules into current Army.

- 14:46–15:36: K2 described as important in most games; Double Shot PARA mine placement plus Baggage reloads, with other Disposable gear.
- 22:47: K2 and other ARO pieces establish overlapping pressure.
- 25:05–26:03: K2 described as the hero of a match. Sniper fire influenced enemy positioning, K2 placed mines, both targets became immobilized and opponent spent about six Orders recovering them. Player retrospective, not independently timed actions.
- 31:59: mine/sniper combination again immobilizes opposing pieces.
- 33:35: K2 did little in final game because no suitable tough/fast target required immobilization.

Strong evidence for proactive PARA control, not merely defensive cheerleading; not a pick-rate study.

### Modern counterpoint

[Robert Shepherd + Jordan (Loss of Lieutenant), June 2026 All Factions Tier List](https://www.youtube.com/watch?v=1dW3i9dpI34&t=11160s). Transcript explicitly says K2 is attractive but somewhat superseded by RacerBots. This is plausible for PARA deployment in Pilot-X lists, not for independent E/Marat/Cybermine or airborne SO. Review predates November chart and balance updates. Preserve both the tournament success and the modern opportunity-cost criticism.

### Steel Phalanx comparison

[Tabletop Throwdown — Tunguska vs Steel Phalanx, Hardlock](https://www.youtube.com/watch?v=OdKrlYTWSRM), [repository report #151](../../../battle-reports/151-160-n5-battle-report-tactical-analysis.md). Transcript confirms Dactyl Engineer + K2 Mine Dispenser L2 Duo with better placement reliability; historical exact weapon wording is noisy. K2 isolated by hacking, team broken; Tunguska won 5–0. Demonstrates vulnerability to hostile network, not an isolated measure of K2 effectiveness. Do not copy Steel Phalanx team permissions into Vanilla.

[Shepherd's 2025 CanCon/Colder Than Carbonite list review](https://forum.corvusbelli.com/threads/robert-shepherd-list-review-cancon-colder-than-carbonite-2025.43390/): secondary historical Steel Phalanx list example with E/Marat K2; not direct Vanilla evidence. [Bureau Aegis K2 tactica](https://www.bureau-aegis.org/forum/index.php?topic=18068.0): secondary community commentary, not authority for rules. No exhaustive tournament pick-rate data or comparably strong airborne profile usage evidence established. Mixed RacerBot/K2 package is tactical inference, not a verified tournament-winning combination.

## Selection and existing rankings

| List need | Choice |
|---|---|
| No Pilot-X, Baggage and ranged guns | PARA K2 or immediate E/Marat |
| Pilot-X + two RacerBots | E/Marat for immediate Isolation or Cybermine for distinct avoidance |
| Defensive mine saturation | Cybermine K2 + PARA RacerBots; third PARA dispenser only if saturation is intentional |
| Late mission scoring | Airborne K2 |
| Pure order floor | Netrod6 or Lamedh7 |
| Cheap lethal defensive specialist | Thorakites FO13 |

Existing [vALEPH overview](../vanilla-aleph-overview.md) ranks K2 #2 cheerleaders, #3 zone-denial value, #4 DZ defense S+, #4 cheap defensive enablers, #10 non-hacking anti-TAG value, #13 warbands S; airborne mission #19 S+, toolbox #49 A+; FTO objective holding #32 A. These are internal tactical rankings and are not changed here.

**Bottom line:** E/Marat is the cheap immediate guard, PARA is tournament-demonstrated proactive control, Cybermine is a natural complement to RacerBots, and the airborne variant serves a different mission role. Take at most one K2 in Vanilla, and do not confuse its new FTO Wildcard permission with guaranteed composition bonuses.
