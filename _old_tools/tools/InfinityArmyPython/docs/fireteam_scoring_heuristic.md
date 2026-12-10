# Fireteam Scoring Heuristic

The Fireteam scorer ranks valid Infinity Fireteams after chart validation. It assumes the Fireteam already passed table, wildcard, FTO, AVA, member eligibility, and Fireteam-type checks.

The current scorer is role-package based. A high score should come from one clear primary job plus members that directly support that job. Broad utility flags still exist for output/debug visibility, but they are intentionally weak and capped so they cannot carry a Fireteam by themselves.

The scoring shape is:

```text
base structure score
+ selected primary role-package score
+ direct support score for that package
+ small capped secondary utility
- redundancy and opportunity-cost penalties
```

Three-trooper recommendations from a table that allows both Core and Haris are emitted once as `core/haris`. Four- and five-trooper recommendations from that table stay as `core`.

## Weight Configuration

`fireteam_score_weights`, `fireteam_category_caps`, and `fireteam_quality_weights` can be tuned from config. The main `infinity_army_tools_config.json` may set `fireteam_score_weights_path`, resolved relative to that config file, and `score-fireteams` also accepts `--fireteam-score-weights-file` for an ad hoc override. The separate file can be either a flat score-weight object or a structured object containing `fireteam_category_caps`, `fireteam_quality_weights`, `primary_role_package_weights`, `fireteam_score_weights`, and `fireteam_efficiency_weights`.

Weights are merged in this order: built-in defaults, config `fireteam_score_weights_path`, inline config `fireteam_score_weights` / `fireteam_quality_weights` / `fireteam_category_caps`, then the CLI weight file when supplied. Unknown keys still fail validation so misspelled scoring knobs do not silently do nothing.

## Category Caps

Positive weights are grouped into capped categories. Negative weights and expensive-team penalty reducers remain uncapped.

- `structure_score`: 0.7
- `attack_score`: 2.6
- `range_score`: 0.3
- `support_score`: 0.7
- `mission_utility_score`: 0.8
- `command_score`: 0.5
- `defense_score`: 1.1
- `movement_support_score`: 0.05
- `role_package_score`: 2.5
- `direct_synergy_score`: 1.6
- `efficiency_score`: 1.8

The capped positive total is normalized by Fireteam size so Haris and Core teams do not score higher only because they can include more members.

## Primary Plan Priority

`FT Plan` is the selected primary-purpose slug. The selector checks plans in this order:

1. `tag_support`
2. `reactive_aro_anchor`
3. `long_range_active_gunfighting`
4. `command_shell`
5. `midfield_assault`
6. `short_range_assault`
7. `specialist_attack_package`
8. `budget_long_range_active_gunfighting`
9. `budget_reactive_aro_anchor`
10. `budget_midfield_assault`
11. `cheap_dz_defense`
12. `mixed_active_reactive_anchor`
13. `double_threat_gunfighting`
14. `utility_delivery_package`

`mixed_active_reactive_anchor` and `double_threat_gunfighting` are normally secondary plans. They become primary only when there are two distinct credible pieces, both are supported, neither is redundant, and no cleaner single-purpose plan dominates.

## Role Packages

The role package is the main reason the Fireteam exists:

- `tag_support`: TAG or major STR model plus real support that enables the TAG, such as Engineer/GizmoKit, cheap Sensor specialist REM, cheap repeater/specialist REM, cheap order support, or non-competing mission utility.
- `reactive_aro_anchor`: durable or credible primary ARO piece, often with deployable defense, Minelayer, Number 2, cheap filler, Sensor, or medical support.
- `long_range_active_gunfighting`: a primary active gun projects force from 24-32+ inches and is helped by cheap specialists, Sensor, vision control, deployable defense, repair/medical support, or order support.
- `budget_long_range_active_gunfighting`: a real but lower-quality active gun, such as a line-troop HMG, that can be worth a Fireteam only with efficient cheap support.
- `budget_reactive_aro_anchor`: a real but lower-quality ARO weapon that should not outrank a true Neurocinetics/Total Reaction/MSV/durable anchor.
- `midfield_assault`: an attacker pushes into 8-24 inches with tools such as deployment advantage, Albedo, Drop Bears, Specialist Operative, templates, vision control, Sensor, deployables, or repeater/hacker support.
- `budget_midfield_assault`: a useful lower-quality midfield piece plus direct support. It is not a full assault plan by itself.
- `short_range_assault`: close-range pressure from templates, CC, grenades, shotguns, or close-assault delivery.
- `specialist_attack_package`: a specialist is also a credible active, assault, or secondary attack piece.
- `cheap_dz_defense`: low-cost members protect the deployment zone with mines, templates, cheap ARO, Sensor, Decoy, or cheap specialist utility.
- `command_shell`: actual Lieutenant plus Decoy or Chain of Command protection, an FT Master profile with its bracket target, or a command piece with two cheap defensive shell members.
- `utility_delivery_package`: low-primary-purpose Duo/package that delivers vision control, Pitcher, FastPanda, repeater, or similar utility with a cheap partner.

NCO is not a `command piece` by itself. It remains an order-support signal (`order bonus`, `LT plus NCO`, and related labels), but a lone NCO should not create a command-shell plan or command-piece penalty/reward.

## Attack And Range

Active and reactive attack flags use explicit weapon families and role gates instead of removed precomputed unit-profile offensive score columns. Strong weapons can qualify directly, especially on TAGs, HI, STR models, and unusual profiles.

Primary active weapons are limited to HMG, AP HMG, Spitfire, AP Spitfire, Red Fury, HRMC, and Portable Autocannon families. These also trigger `high-burst active piece`.

Secondary active weapons include Sniper Rifle, Marksman Rifle, and Plasma Rifle families. They can add secondary active/range coverage but do not become primary active pieces by themselves. MULTI Rifles and Mk12s can contribute medium-range coverage but do not qualify as primary active pieces.

Primary ARO weapons are non-disposable Missile Launcher, Heavy Rocket Launcher, Feuerbach, Portable Autocannon, and Sniper Rifle families. Disposable weapons such as Panzerfaust do not qualify active attack, reactive attack, primary ARO, or long-range anchor roles by themselves.

`BS Attack [+1SD]` is an ARO enabler only with primary ARO weapon families: Missile Launcher, Heavy Rocket Launcher, Feuerbach, Portable Autocannon, or any Sniper Rifle type. It does not make active-only weapons such as Spitfire, Red Fury, or HMG become reactive/primary ARO pieces unless the profile also has a true conversion skill such as Neurocinetics or Total Reaction.

### Anchor Quality Gates

Weapon family eligibility is only the first gate. The scorer also computes active and ARO anchor quality so a cheap line-troop HMG or bare missile launcher cannot score like an elite anchor.

Active anchor quality starts from a primary active weapon, then adds configured credit for point tier, BS 13/14+, Mimetism/Marksmanship/MSV, `BS Attack [-3]`, Albedo, Tactical Awareness/NCO, Warhorse, TAG/HI/STR body, Regeneration/NWI/Dogged, deployable defense, and specialist assault utility. It subtracts for low-cost or basic line-troop platforms that lack modifiers.

ARO anchor quality starts from a primary ARO weapon, then adds configured credit for Neurocinetics/Total Reaction, qualifying `BS Attack [+1SD]`, Mimetism/Marksmanship/MSV, `BS Attack [-3]`, Albedo, Warhorse, durable bodies, BS 13/14+, point tier, and elite body traits. It subtracts for low-cost or basic line-troop platforms without defensive/reactive support.

Quality thresholds are also configurable through `fireteam_quality_weights`:

- `primary active piece` / `primary ARO piece`: quality 2.0 or higher
- `budget active piece` / `budget ARO piece`: quality from 1.0 up to, but not including, 2.0
- `weak active piece` / `weak ARO piece`: qualifying weapon family below 1.0

Budget anchors can still form recommendations, but they use lower-value budget plans and receive budget-plan penalties. Weak anchors are exposed in the output for debugging and should not carry a high score by themselves.

Range flags are low-weight coverage:

- `short range`: CC/direct templates, PH 13+ attack grenades, or eligible 8-inch weapons.
- `medium range`: credible attack/ARO access around 16-24 inches.
- `long range`: credible attack/ARO access around 32+ inches.

### Midfield Assault Quality Gates

`midfield_assault` is quality-gated like active and ARO roles. A model must first have a medium- or short-range fighting tool, then also bring a mission role, deployable defense, assault skill, forward role, or primary active weapon.

Midfield quality credits medium-range weapons, short-range pressure, primary or secondary active weapons, Specialist/Forward Observer/Hacker utility, deployable defense, Mimetism/Albedo/MSV/Marksmanship/Stealth, `BS Attack [-3]`, forward deployment or marker-state delivery, strong CC/direct templates, and enough point cost to be a credible anchor.

Quality penalties apply when the piece is only secondary-active without deployables, is expensive without primary active or deployables, or brings a long-range weapon without a forward role.

Thresholds are configurable through `fireteam_quality_weights`:

- `primary midfield assault piece`: quality 2.0 or higher
- `budget midfield assault piece`: quality from 1.2 up to, but not including, 2.0
- `weak midfield assault piece`: quality below 1.2

Examples:

```text
Crux Knight Spitfire + Drop Bears + Specialist = primary midfield assault
Quinn MULTI Marksman Rifle + FO + MSV1 = budget midfield utility
Emily with mostly short-range utility = support/filler, not a primary midfield assault anchor
Black AIR K1 FO = budget midfield utility, not a full assault anchor
```

A full `midfield_assault` Fireteam should normally not include a non-elite long-range active gun unless that gun directly supports the same plan. Random line-troop HMGs in midfield assault teams are penalized.

## Support And Mission Utility

Support flags score most when they support the selected primary plan:

- Medical support gets its meaningful bonus when another high-value VITA member exists.
- Engineer/GizmoKit support gets its meaningful bonus when another STR/REM/TAG member exists.
- A cheap utility specialist is best when it brings another useful tool such as vision control, Sensor, deployable defense, templates, order support, or repeater access.
- Extra specialists are capped and can be penalized when they do not support the primary plan.

Duplicate support tools are penalized:

- second Hacker without a repeater/network plan
- second Doctor/Paramedic
- second Engineer/GizmoKit
- second broad vision-control tool

Hacking is useful, but standalone hacking utility is weighted lower than cheap vision control, cheap specialists, medical/repair support, and direct plan support.

### Hacker Utility In Fireteams

Hackers are useful, but being in a Fireteam does not automatically improve their main hacking job. A hacker can often work from the deployment zone or alone, and Fireteam +1 SD is usually less important for hacking than it is for guns.

A hacker scores well in a Fireteam only when it also brings one of:

- good gun
- Pitcher, FastPanda, deployable repeater, or repeater-network package
- TinBot / Firewall protection plan
- primary or budget attack role
- mission specialist utility that directly supports the primary Fireteam plan
- DZ defense through deployables or short-range tools

A generic hacker should not count as DZ defense by itself. Two hackers in one Fireteam are usually redundant and are penalized unless there is a clear repeater-network or defensive hacking plan.

## Support Efficiency And Anchor Quality

The scorer distinguishes between useful support and efficient support.

A support piece is not automatically good because it has Doctor, Paramedic, Engineer, GizmoKit, deployables, NCO, Sensor, or repeater utility. Support is valuable when it is cost-efficient for the Fireteam's selected primary plan, and the selected plan's anchor quality is determined by the configured `fireteam_quality_weights`.

### Anchor Quality

An anchor is considered an apex or elite anchor when its configured active, ARO, or midfield quality gate makes it credible, or when it is one of:

- 32+ points
- TAG or major STR model
- elite active gunfighter
- credible high-value ARO piece
- high-value VITA/STR target for medical or repair support

Cheap active guns can still form good Fireteams, but they should usually be supported by cheap utility, not expensive named support pieces.

### Efficient Support

Efficient support usually means one or more of:

- cheap specialist
- cheap Sensor
- cheap vision control
- cheap Paramedic or Engineer
- cheap Minelayer or deployable defense
- cheap Decoy or command protection
- cheap repeater/hacker utility
- cheap order support

Cheap support is normally 18 points or less. Expensive support is normally 23 points or more and should only score well when supporting an apex/elite anchor.

Examples of efficient support shells:

```text
primary active gun + cheap Sensor/vision specialist + cheap Paramedic
primary ARO piece + cheap Minelayer + cheap specialist
TAG + Pathfinder-style fast specialist Sensor REM
FT Master + its listed irregular target
budget active gun + very cheap mission/defense support
```

Examples of inefficient support:

```text
cheap active gun + expensive named support
TAG + second active gunfighter
TAG + fast Mimetism REM active gunfighter competing for the same orders
FT Master without its bracket target
forward assault unit + static sniper ARO piece
static long-range ARO + mobile/order-hungry specialist
expensive Doctor/Paramedic without an elite VITA target
expensive Engineer/GizmoKit without a STR/TAG/REM target
```

The scorer applies penalties for expensive support for a cheap anchor, expensive utility for a cheap anchor, expensive Doctor/Paramedic for a non-elite VITA target, expensive support in a Duo without an elite target, FT Master without its bracket target, TAG paired with a second active gunfighter instead of real support, static ARO pieces paired with forward assault pieces, and static long-range ARO pieces paired with mobile/order-hungry specialists.

## Defense, Vision, And Deployables

Deployable defense is separate from generic short-range presence:

- `deployable defense`: mines, Drop Bears, MadTraps, Koalas, deployable repeaters, WildParrots, Cybermines, or similar area denial.
- `minelayer or mine dispenser`: Minelayer or Mine Dispenser specifically.
- `cheap DZ defense shell`: cheap model with deployables, templates, Sensor, or cheap ARO.

Discoballs and Discoballers are vision-control tools, not deployable defense.

Cheap DZ defense explicitly requires defensive utility and cannot be satisfied by a long-range-only ARO weapon by itself. A bare cheap missile launcher is a weak ARO candidate, not a good DZ shell, unless it also brings mines, templates, Sensor, Decoy, hacking/repeater utility, or similar defensive value.

Vision control is valuable when it supports a plan:

- `vision control`: Smoke, Eclipse, Discoball/Discoballer, or Hacking Device Plus.
- `cheap vision control`: 15-point-or-cheaper vision-control source.
- Smoke plus MSV has its own synergy flag.
- Eclipse and Discoball are not treated as Smoke-plus-MSV.
- Disco/Eclipse support is penalized when the Fireteam is mostly a static primary ARO plan and lacks an active/assault use for it.

### Vision Control Efficiency

Vision control is strongest when paired with an active attacker, midfield assault piece, short-range assault piece, or specialist mission plan.

Vision control is much less valuable in a mostly static long-range ARO Fireteam because the ARO piece often stays fixed and does not spend orders attacking through the visual state.

Duplicate vision control of the same type is normally overkill. Two Discoballers, two Smoke sources, or two Eclipse sources are penalized unless they support clearly separate active plans.

Examples:

```text
Discoball + Crux Knight = useful
Discoball + Griffin HMG = useful
Discoball + Black AIR Sniper static ARO = low value
Two Fennec FO/Sensor/Discoballers = usually overkill
```

## Command And Order Signals

Command-shell logic is deliberately strict. These are command/order signals, not all primary plans:

- `Chain of Command`
- `Counterintelligence`
- `LT duplicate`
- `LT plus Decoy`
- `LT plus Chain of Command`
- `LT plus NCO`
- `Strategos/LT order`
- `FT Master regularized order`
- `cheap regularized order`
- `cheap command shell`

`command piece` is reserved for Lieutenant, Strategos, Chain of Command, Counterintelligence, Decoy, or FT Master bracket text. NCO is excluded from `command piece` and `cheap command shell`.

`FT Master regularized order` requires an FT Master profile linked with a matching irregular unit named in its brackets, such as `FT Master [Jackals]` with a Jackal. `cheap regularized order` applies when that regularized irregular partner costs 10 points or less. `FT Master non-target member` penalizes extra members that are not the FT Master profile or one of its bracket targets.

A `command_shell` primary plan requires one of:

- actual Lieutenant plus Decoy
- actual Lieutenant plus Chain of Command protection
- FT Master plus its bracket target
- command piece plus two cheap defensive shell members

Standalone Chain of Command, Counterintelligence, Strategos, or NCO does not create a command-shell plan by itself.

## FT Master Opportunity Cost

FT Master profiles are scored around their bracket target.

An FT Master profile with `FT Master [Jackals]` should be rewarded when the Fireteam contains Jackals. It should be penalized when it does not.

Rules:

- FT Master + listed target: strong command/order shell
- FT Master + cheap listed target: additional bonus
- FT Master + two listed targets: additional bonus
- FT Master without listed target: major opportunity-cost penalty
- FT Master with only unrelated wildcard/mercenary/defense partner: penalty

A generic cheap defensive partner does not make an FT Master command shell by itself.

## TAG Support Specifics

`tag_support` means the TAG is being enabled. It does not mean "TAG plus any good model."

Good TAG support includes:

- real Engineer/GizmoKit support
- cheap Sensor specialist REM
- cheap repeater/specialist REM
- cheap order or mission utility
- specialist support that does not compete with the TAG's active-turn role

A fast REM with a primary active weapon is not automatically good TAG support. If the partner is also a high-burst active gunfighter, it is usually competing with the TAG for orders rather than enabling it.

Examples:

```text
TAG + Pathfinder-style Sensor specialist REM = strong support
TAG + Engineer = strong support
TAG + Bulleteer-style Spitfire REM = usually weak or redundant support
TAG + elite assault bodyguard = possible but lower value than cheap mission/support utility
```

TAG partner penalties are global, not only part of the selected `tag_support` plan. A non-TAG high-burst active gunfighter, fast active REM, or Mimetism REM active gunfighter paired with a TAG is treated as a competing second attacker unless it is clearly serving a different support role.

## Expensive Teams

Cost-risk penalties are uncapped:

- `100+ total points`
- `2+ super expensive units`
- `2+ 60-point TAGs`
- `2+ 70-point TAGs`

`expensive team coherent plan` is a penalty reducer, not a normal support bonus. It only matters when a cost penalty is active and the expensive member is actually enabled by a TAG/STR plan, elite attack support plan, supported double-threat plan, command anchor plan, hacking protection/network plan, or smoke/eclipse/discoball assault plan.

It does not trigger for two expensive pieces doing the same job in the same range band, unsupported expensive support, TAG/HI pieces without repair/protection/order/visibility/repeater/secondary-role support, or 100+ point teams with only generic Fireteam bonuses.

## Off-Plan Penalties

The scorer penalizes members that do not support the selected primary plan:

- expensive member not supporting primary plan
- command piece outside a command-shell plan
- secondary active piece not supporting primary plan
- extra specialist not supporting primary plan
- duplicate primary active or ARO role in the same range band
- expensive support without a target
- support without supported target
- long-range ARO added to a short/midfield active plan without a defensive role
- active attack piece inside a cheap-DZ-defense plan
- static long-range ARO plus active anchor
- static long-range ARO plus forward active/assault piece
- static ARO plus mobile/order-hungry specialist
- missing expected Fireteam Bonus Level 2 when same-size alternatives from that table can keep the bonus
- elite anchors paired without an available Fireteam Bonus Level 2 identity

These penalties are the main guardrail against random wildcard utility or expensive named profiles floating to the top.

### Expensive Filler Penalties

Expensive members that only add Fireteam Bonus, short-range utility, or generic filler value are penalized when they do not support the selected primary plan.

This is especially important in ARO Fireteams. A long-range ARO anchor wants cheap DZ defense, Minelayers, deployables, Sensor, Number 2, Doctor support, or cheap specialist support. It usually does not want an expensive short-range-only member.

Examples:

```text
Black AIR MULTI Sniper + Fennec Minelayer = good support
Black AIR MULTI Sniper + Emily only adding short-range/FT Bonus = weak support
Black AIR MULTI Sniper + Discoball only = low-value unless an active plan also exists
```

## Output And Debug

Each recommendation writes:

- `FT Plan`
- `score_debug`
- five `FT unit N` columns
- boolean advantage/penalty columns

`score_debug` preserves selected member identities, duplicate display names, per-member flags, team flags, raw category scores before caps, caps applied, normalized positive score, negative contributions, expensive-team reducers, final score, and all plan candidates with reasons.

Each `FT unit N` value keeps the exact option display name first, then appends a ` - ` suffix with what that specific unit contributes to this Fireteam, for example:

```text
'GRIFFIN': [Feuerbach, Pulzar] - reactive attack, primary ARO, long anchor, long range, FT Bonus
```

Speed is not listed in per-unit labels because it is a whole-team compatibility signal rather than something one model contributes.
