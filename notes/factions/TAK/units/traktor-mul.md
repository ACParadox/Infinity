# Traktor Mul — Tartary Army Corps (Infinity N5.3)

**Verdict: A overall; A+ for the 5pt Baggage profile.** Take **1–2 Baggage Muls** in most lists using Gunnery; zero is reasonable if the 15-trooper limit, S4 deployment space or other roles matter more. The artillery profiles are budget alternatives and offer Guided attacks; Kuryers are generally preferable for independent conventional artillery and local protection. The cheap Mul's real role is passive Order generation, reload support and Fireteam composition, not fighting.

**Sources:** [Pinned TAK roster](../../../../sectorials/ariadna/tartary-army-corps.md#traktor-mul) · [TAK Fireteams](../tak-fireteams.md) · [Listbuilding](../tak-listbuilding.md) · [Owned inventory](../../../../inventory/tak.md) · [25 November Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/tartary/7.26329.479.json). Reviewed 30 November 2026. Unit ID 257, group 1, all three profiles and skill/equipment IDs agree with the pinned snapshot. Ratings are tactical judgments, not changes to global unit rankings.

**Source discrepancy:** The older Army snapshot and pinned Kuryer entry contain BS Attack (Guided) in addition to ECM: Guided (-6). The owner has explicitly confirmed that the current Kuryer does **not** have offensive Guided. This analysis follows that correction for Kuryer comparisons; it does not silently revise the canonical roster. The Traktor's armed options explicitly have BS Attack (Guided) in the pinned data. ECM: Guided (-6) is defensive and does not confer Guided attacks.

## 1. Profiles

**ID 257; AVA 2; Regular REM; MOV 10–10 cm (4–4"), CC13, BS10, PH9, WIP12, ARM2, BTS0, STR1, S4.** Shared Baggage, ECM: Guided (-6), Remote Presence, Courage; all carry PARA CCW (-3).

| Opt | Profile | Pts / SWC | Rating | Preferred use |
|---:|---|---:|---|---|
| 1 | Baggage, Deactivator | 5 / 0 | **A+** | Default Order generator, Gunnery composition, reloading |
| 2 | Katyusha MRL; BS Attack (Guided) | 9 / 1 | **B** | Cheap Guided DA/Speculative artillery |
| 3 | Uragan MRL; BS Attack (Guided), Total Reaction | 14 / 1 | **B+** | Budget reactive gun with Guided option |

All count as Gunnery, max two, and fulfill the required-choice condition for Gunnery Duo/Haris. No Engineer, Forward Observer, native Repeater or other specialist capability.

## 2. Baggage / Deactivator — 5/0

The benchmark for cheap Regular Orders in TAK. Costs two fewer points than a Konduktor FTO and four fewer than a Line Kazak. It requires no Active Turn Orders to provide its primary value. Deploy in Total Cover with the linked gun within coherency and relevant reload users within reach.

### Baggage

[Baggage](../../../../rules/5c_Equipment/Baggage.md) automatically restores expended eligible Disposable uses during the States Phase for allied troops within ZoC; Reload also works on a single eligible allied trooper per Order. Non-Reloadable items are excluded. Replenishment does not remove already-deployed mines or equipment. Baggage is not itself a specialist, and does not grant extra Orders beyond the Mul's own Regular Order.

| Partner | Replenishable equipment | Practical synergy |
|---|---|---|
| Wardriver | Disco Baller, Cybermine | Very high; repeated Eclipse Double Shot from nearby Baggage |
| Dynamo | Shock Mine Dispenser; Panzerfaust on 14pt profile | Very high if its route naturally returns to ZoC |
| Kuryer | Shock/Chest Mines where eligible | Local defense, though Kuryer already carries its own Baggage |
| Tankhunter | AP Mines, Panzerfaust on selected profiles, D-Charges | High for DZ/nearby defensive pieces |
| Scout | Shock/PARA/E/M Mines by profile, D-Charges | Situational; forward deployment can make a return trip wasteful |
| Frontovik Engineer | Panzerfaust, D-Charges | Useful local resupply |
| Dozer | Blitzen, Deployable Cover, D-Charges | Useful; Armed Turret is Non-Reloadable |
| Strelok | AP Mines | Situational; avoid retreating solely to reload unless worthwhile |

Prefer passive reloads and natural movement routes; do not spend several Orders returning a cheap midfield unit solely to recover a mine. A Wardriver Disco Baller (16/1) plus Baggage Mul (5/0) costs 21/1, two Regular Orders, reusable Eclipse and a Deactivator for surviving Disco Balls. They are independent units, not a Fireteam.

### Deactivator

[Deactivator](../../../../rules/5c_Equipment/Deactivator.md) uses a Normal WIP Roll with range modifiers and requires LoF or ZoC.

| Range | Effective WIP | Normal success |
|---|---:|---:|
| 0–8" | 18 | 90% |
| 8–16" | 15 | 75% |
| 16–24" | 6 | 30% |

Remove revealed enemy mines, repeaters, turrets and other eligible deployed equipment, or reactivate an eligible friendly Disco Ball. It cannot target Camouflage Markers, and successful deactivation does not stop a device triggering during the current Order. Outside ZoC it requires LoF. Do not expose a helpless Mul just to clear a trap when another piece has a safer route.

### Durability and drawbacks

ARM2, Courage and defensive ECM: Guided (-6) are useful for the price. Remote Presence gives two Unconscious levels: a STR1 Mul becomes Unconscious after one damage, enters the second level after two and is removed after three. A successful Engineer or GizmoKit roll restores it from either Unconscious level; an Engineer may reroll a failed WIP roll by spending a Command Token. Recovering the Mul is worthwhile when it restores a critical Order, Baggage or link composition at low cost, not when it requires a long repair expedition.

The main constraints are its large S4 footprint, inability to go Prone, BTS0/hackability, no ranged attack on the 5pt option, and a slot in the normal 15-trooper list. Do not treat a bare Mul as a DZ guard. Use a Barsuk, Konduktor, mine or other dedicated defense nearby when needed.

## 3. Katyusha MRL — 9/1

Four extra points over Baggage buy an armed Guided platform, but cost a full SWC and lose Deactivator.

**Katyusha MRL:** B1, PS6, DA, two ARM saves, Anti-materiel, Speculative Attack, Circular Impact Template. Range modifiers: 0–8" -3; 8–24" +3; 24–40" 0; 40–48" -6.

### Speculative Attack

[Speculative Attack](../../../../rules/3_Combat/Speculative_Attack.md) is a B1 Long Skill, applying -6 BS and normal range modifiers, ignoring other negative modifiers such as Mimetism and Partial Cover. No Fireteam +1SD on this Long Skill.

| Range | Effective BS | Success before opposing Dodge |
|---|---:|---:|
| 0–8" | 1 | 5% |
| 8–24" | 7 | 35% |
| 24–40" | 4 | 20% |
| 40–48" | -2 | 0% |

Use opportunistically against clustered revealed troops, hidden support models, difficult Mimetism gunfighters or models already under mine pressure. An appropriate legal target and trajectory are required; Camouflage Markers are not freely targetable. DA and a circular template give meaningful consequences on a hit, but the low probability and whole-Order cost make repeated unassisted speculative shots a poor default attack plan.

### Guided

Unlike the current owner-confirmed Kuryer, the pinned armed Traktor options possess offensive BS Attack (Guided). At 8–24", BS10 +3 range +3 Targeted = BS16 before applicable additional modifiers. Guided uses B1 and Blast/Impact Template mode, ignores usual Cover and Mimetism shooting MODs, and permits a Dodge or Reset Face-to-Face; a successful opposing Reset also clears Targeted. ECM and other applicable defenses can alter the roll. See [BS Attack](../../../../rules/5a_Common%20Skills/BS_Attack.md).

TAK has weak hacking projection, but can establish Targeted via [Forward Observer](../../../../rules/5b_Special%20Skills/Forward_Observer.md). Strelok FO, Scout FO, Line Kazak FO and other eligible FOs can provide Targeted without a Hacker. FO uses WIP, B2 and LoF; weigh the opposed marking Order against simply attacking with the FO. Wardriver Spotlight is another situational route, not a broad repeater-backed engine. Guided is a useful follow-up on a difficult revealed enemy, not the default purpose of the list.

### Kuryer comparison

| | Traktor Katyusha | Kuryer Katyusha |
|---|---|---|
| Points / SWC | 9 / 1 | 15 / 1 |
| BS | 10 | 11 |
| BS Attack (-3) | No | Yes |
| Shock Mine, Chest Mine, Minelayer | No | Yes |
| Warhorse | No | Yes |
| Baggage, ECM: Guided (-6) | Yes | Yes |
| Offensive Guided | Yes (pinned) | No (owner-confirmed current profile) |

Six points more buys the Kuryer's stronger conventional artillery and genuine mine-based defense. Its BS Attack (-3) makes opposing Face-to-Face rolls harder (except against Warhorse), including eligible speculative attacks. Prefer the Kuryer for conventional indirect pressure and defensive utility, the Traktor if intentionally using Guided or if six points cannot be spared. They do not have identical roles.

## 4. Uragan MRL — 14/1

Nine extra points over the bare Mul buy a B3 AP+Shock weapon with Total Reaction and Guided, again at 1 SWC and without Deactivator.

| Mode | B | PS | Ammo / saves | Notes |
|---|---:|---:|---|---|
| Blast | 3 | 6 | AP+Shock / one half-ARM save per hit | Circular template, Speculative Attack |
| Hit | 3 | 5 | AP+Shock / one half-ARM save per hit | Better PS, no template |

Both have the Katyusha range bands and single-target Burst. Full B3 applies in ordinary Active and Reactive Turn shooting; Speculative and Guided Attacks are B1. At optimal direct range BS10 becomes BS13 before other modifiers. [Total Reaction](../../../../rules/5b_Special%20Skills/Total_Reaction.md) is useful against ordinary targets; BS10 and lack of defensive Mimetism make high-end gunfighters difficult. A pure Gunnery Duo grants +1SD on eligible ordinary shots. It is a cheap secondary ARO, not a replacement for the more durable and accurate Vystrel.

| | Traktor Uragan | Kuryer Uragan |
|---|---|---|
| Points / SWC | 14 / 1 | 18 / 1 |
| BS | 10 | 11 |
| Total Reaction | Yes | Yes |
| Minelayer, Shock/Chest Mines, Warhorse | No | Yes |
| Offensive Guided | Yes (pinned) | No (owner-confirmed current profile) |

For only four points more, prefer the Kuryer as an independent conventional reactive gun; the mines discourage short-range approaches and the extra BS matters. Prefer the Mul if pursuing Guided or constrained by points. Both compete for SWC with Vystrel, Veteran Kazak, TankHunter and other real guns.

Weapon data: [Weapon Chart](../../../../rules/4_Ammunition%20and%20Weaponry/Weapon_Chart.md).

## 5. Gunnery Fireteams

The five-point Mul is exceptional pure-composition glue. Gunnery requires at least one Vystrel, Kuryer or Traktor Mul. Dozer (max one) and Barsuk FTO are also eligible. Prefer Duo or solo: two same-family members grant +1SD on eligible BS Attacks, not an extra retained hit. A pure Haris adds +3 Discover and +1 Dodge, not another shooting die or +1 BS. Keep the Haris slot for a Veterans or Mobility team unless a third Gunnery body has a specific purpose.

| Pure Gunnery Duo | Pts / SWC | Rating | Role |
|---|---|---|---|
| Neuro AP Sniper Vystrel + Baggage Mul | 31 / 0.5 | A+ | Default cheap reactive lane |
| Neuro Autocannon Vystrel + Baggage Mul | 37 / 1.5 | A | Heavy anti-armor lane |
| Active AP Sniper Vystrel + Baggage Mul | 28 / 0.5 | A | Active sniper and secondary lane |
| Kuryer Uragan + Baggage Mul | 23 / 1 | A- | Reactive artillery and reload |
| Traktor Uragan + Baggage Mul | 19 / 1 | B+ | Budget reactive artillery; consumes both Mul slots |
| Barsuk HFT FTO + Baggage Mul | 15 / 0 | B | Template defense and cheap Orders; limited shooting benefit |
| Dozer Blitzen + Baggage Mul | 19 / 0 | B | E/M shot, Engineer and reload |
| Two Baggage Muls | 10 / 0 | C as a Duo | No normal shooting benefit; usually better independent |

The Mul is the cheapest way to improve an existing Gunnery gun. Do not expose the Baggage carrier just because the gun is exposed; position it in Total Cover within Fireteam coherency. The Mul itself need not shoot to provide composition.

### Dual Vystrel defensive shell

**2 × (26pt Neuro AP Sniper Vystrel + 5pt Baggage Mul) = 62 points, 1 SWC, four Regular Orders.** Two independent Duos, two +1SD reactive sniper pieces, two Baggage zones, no Core/Haris slot usage. Deploy on distinct useful lanes so they do not both fall to the same attack route; Camo and mines punish bypasses. Protect Baggage models behind terrain. Maintain useful repair routes and avoid exposing every gun at once.

The structure is supported by the repository's analysis of [battle reports #064 and #067](../../battle-reports/061-070-n5-battle-report-tactical-analysis.md), which describes two distinct Vystrel/Traktor Courier Duos and a separate Dynamo Duo. The 62/1 package is a current pinned-profile construction, not a claim that the recorded lists necessarily used those exact loadouts or costs. See [Fireteams](../tak-fireteams.md) and [references](../tak-references.md) for the distinction.

Replace one Mul with a Dozer if local recovery or technical objectives justify the premium: Vystrel Neuro AP Sniper + basic Dozer = 39/0.5, eight points above the Mul Duo. An independent Engineer with a Remontnikbot may cover both distributed gun positions more effectively. A five-point Mul alone is rarely a sufficient reason to buy an Engineer.

## 6. Cheap Order comparison

| Unit | Pts | Additional role |
|---|---:|---|
| Baggage Mul | 5 | Passive reload, Deactivator, pure Gunnery |
| Konduktor FTO | 7 | Close-range template defense, Line Kazak team option |
| Line Kazak | 9 | Rifle, Lieutenant concealment, Line Kazak composition |
| Barsuk HFT FTO | 10 | ARM3 template defense, Gunnery/Line Kazak |
| Barsuk Camo HFT | 11 | ARM3, Camo/Decoy, trading and area denial |
| Dozer | 13 | Regular Engineer and specialist |

The Mul wins at pure Order and Gunnery efficiency; Konduktor/Barsuk win at DZ defense. Prefer bodies that solve the actual list's missing role rather than taking two Muls automatically in a slot-constrained list. TAK does not need a large passive support contingent in every mission.

## 7. Inventory and recommendations

[Owned TAK inventory](../../../../inventory/tak.md): **two shared Traktor Mul/Kuryer chassis total**, not two of each. Two dedicated Vystrel models are also owned. The dual Vystrel/Baggage architecture is fully covered. A third shared chassis would permit two Baggage Muls plus one Kuryer; buy only when a list genuinely requires that combination or another three-chassis configuration. Proxy where appropriate without double-counting.

| Profile | Quantity | Classification |
|---|---|---|
| Baggage / Deactivator | 1–2, sometimes 0 | Go-to |
| Katyusha | 0–1 | Budget Guided or speculative option |
| Uragan | 0–1 | Budget Guided / Total Reaction option |

**Bottom line:** the five-point Mul is a force multiplier, not a combat unit. Start a Gunnery list with at least one, consider two with two Vystrels, and spend saved points on Camo pressure and mission specialists. For conventional artillery prefer the Kuryer upgrades when affordable; the armed Traktor retains a distinct Guided niche. SWC and troop slots, rather than the bare Mul's points, are the main listbuilding constraints.
