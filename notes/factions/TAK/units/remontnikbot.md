# Remontnikbot V-5 Elektronik — Tartary Army Corps (Infinity N5.3)

**Verdict: A− overall; A+ with a Chain Rifle Irmandinho, A with an independent artillery Engineer.** Take **0–1**, normally as a two-point upgrade to an already useful independent controller. Its value is not limited to repair: an Irmandinho and Servant can attack together in melee, giving the Irmandinho B2 at CC21 with AP CC Weapon for a combined 10 points/0 SWC, one troop slot and two potential independent activations per turn. The key trade-offs are loss of controller Fireteam/Coordinated Order access and dependence on controller survival. Do not buy a controller solely to justify the bot.

**Sources:** [TAK roster](../../../../sectorials/ariadna/tartary-army-corps.md#remontnikbot-v-5-elektronik) · [September Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/d4329bb596ffea5d568eb2435f74366c305a7630/n5/tartary/7.26246.158.json) · [November 25 Army snapshot](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/tartary/7.26329.479.json) · [Peripheral](../../../../rules/5b_Special%20Skills/Peripheral.md) · [Close Combat](../../../../rules/3_Combat/Close_Combat.md) · [Inventory](../../../../inventory/tak.md). Reviewed 30 November 2026. The complete Remontnikbot unit object (ID 1581, group 1, option 1) agrees between both pinned snapshots. The November Irmandinho profile (ID 240, group 1, option 2) was also checked. Broader TAK roster remains partial; this is a targeted verification. Grades are local tactical judgments.

## Verified profile

**ID 1581 · AVA 1 · REM · Peripheral (Servant) · MOV 10–10 cm (4–4"), CC10, BS8, PH9, WIP12, ARM0, BTS0, STR1, S1.**

| Option | Points/SWC | Equipment and skills | Role |
|---:|---|---|---|
| 1 | 2/0 | Courage, Mimetism (-3), Peripheral (Servant), PARA CC Weapon (-3) | Remote recovery, melee assistance and incidental board utility |

The PARA CC Weapon is non-lethal, inflicting Immobilized-A on a failed PH-6 saving roll; the weapon's -3 is an opposing Face to Face MOD when it is used, not an aura transferred to the controller. The bot has no ranged weapon, no independent Order, no independent Doctor/Engineer skill and no Remote Presence listed in its verified profile. Its own WIP12 does not determine recovery success through it.

## Servant mechanics and opportunity cost

- Only a Doctor or Engineer can be assigned the Servant. TAK AVA1 means at most one Remontnikbot across the list.
- The bot and its controller count as one troop for army-list and Combat Group capacity and activate together. Both declare the same Skills, with each performing Idle when it cannot meet the relevant requirements. They need not have the same targets where rules permit.
- There is no operating-distance limit. They can deploy and move along separate legal routes. The controller can remain in Total Cover while the S1 Mimetism bot approaches a casualty.
- The controller can use Doctor or Engineer through its Servant in Silhouette contact with a legal target. The controller rolls its own WIP13 (65% unmodified); only one recovery target per Order. The Servant does not independently become a Specialist Troop, use the controller's MediKit/GizmoKit, or use Deactivator.
- Neither controller nor bot may participate in Fireteams or Coordinated Orders. This is a major cost for an otherwise linked specialist or a solo Dozer using coordinated deployable placement.
- If the controller enters a Null or Isolated State, the bot enters Disconnected at the end of the Order. Isolation of the bot also disconnects it. Loss of the bot alone does not kill the controller.
- Both bodies can draw AROs; each reactive enemy chooses only one activated body as its target. Different enemy troopers may choose differently. The bot is fragile and its low points cost does not make approach routes safe.
- Impetuous on the controller also affects its Peripheral. The bot must observe the applicable movement priorities and skill restrictions during that activation; do not assume it can remain stationary while the Irmandinho advances freely.

Rules: [Peripheral](../../../../rules/5b_Special%20Skills/Peripheral.md) · [N5.3 update](../../../../rules/5b_Special%20Skills/Peripheral_N5.3_Update.md) · [Impetuous](../../../../rules/5b_Special%20Skills/Impetuous.md) · [Engineer](../../../../rules/5b_Special%20Skills/Engineer.md) · [Doctor](../../../../rules/5b_Special%20Skills/Doctor.md).

## Irmandinho + Remontnikbot — A+ melee and utility package

**8-point Chain Rifle Irmandinho + 2-point Remontnikbot = 10/0.** One Irregular Order, one optional Impetuous activation, one troop slot, two physical bodies. The Irmandinho has CC21, PH14, Booty, Engineer, Smoke Grenades, Chain Rifle, D-Charges and AP CC Weapon. Both have 4–4 movement before Booty.

### Confirmed +1 Burst interaction

The pinned [Close Combat With Multiple Troopers](../../../../rules/3_Combat/Close_Combat.md#close-combat-with-multiple-troopers) rule explicitly allows a selected activated Trooper or Peripheral to receive +1B for each qualifying ally or Peripheral in Silhouette contact with its target. Its official example is a Lambda Doctor with a Yudbot (Servant): the Doctor attacks with two CC dice because the Yudbot is in contact with the enemy.

- Move both the Irmandinho and the Remontnikbot into Silhouette contact with the **same enemy**. This can be done in a single Move when both have sufficient movement and legal paths.
- Declare CC Attack; select the Irmandinho as the attacking model. The eligible bot in contact adds +1B. Roll **B2 at CC21 with the Irmandinho's AP CC Weapon**, before opposing modifiers, rather than one CC21 die plus one CC10 die.
- The bot does not make a separate attack, and its PARA weapon's -3 does not modify the Irmandinho's roll. If only the bot can reach contact, it may attack with its own CC10 PARA weapon, but this is a much weaker default.
- A helper in a Null or Immobilized State does not qualify. Contact with the controller alone, or with a different enemy, is insufficient.
- Reactive CC can also receive +1B when both contact the same attacking enemy, are eligible to contribute, and have not declared Dodge, Idle or Reset. Do not assume all AROs or all separate melees receive the bonus.

The AP CC Weapon has PS8, one ARM/2 saving roll per hit in the pinned weapon chart. CC21 gives a favorable base success value and critical potential before MODs; B2 makes the pair a significantly more credible Face to Face threat than a lone warband. No Martial Arts or Berserk: elite CC specialists can still win. Booty can add a more dangerous melee weapon such as DA, EXP or Monofilament; use its applicable weapon rules and modifiers rather than assuming every weapon benefits identically.

### Delivery and tactical priorities

- **Smoke approach:** use the Irmandinho's own smoke to cover a route to contact. During Move + BS Attack, the bot can move but has no ranged weapon, so it cannot throw smoke or shoot. Smoke does not prevent CC attacks once engaged and does not defeat every visibility counter.
- **Independent activation economy:** use the legal Impetuous Move + CC Attack or other permitted movement/attack combinations when safe; the Irregular Order allows more flexible positioning and Engineer work. Both bodies share these activations, not two Orders each.
- **Attack expensive non-melee targets:** a cheap B2 AP attack is attractive against armoured gunfighters and vulnerable support pieces. Even surviving engagement can deny a ranged gun its normal LoF. Geometry, enemy AROs, template exposure, Dodge and the target's CC modifiers still matter.
- **Preserve utility:** the pair can clear states or repair valuable REMs via the Servant; the Irmandinho remains a technical specialist and smoke provider. If the controller is sacrificed early the remaining bot disconnects. If taking two Irmandinhos, one can be the supported melee/recovery piece and the other an expendable trader.
- **Costs:** the extra 2 points are a 25% premium over the Chain Rifle profile but consume no extra troop slot or SWC. The Irmandinho already lacks Fireteam access and is Irregular, so attaching the bot forfeits very little list-building flexibility. The real price is controlling its movement, keeping both bodies alive and allocating the only available Servant.

See [Irmandinhos](irmandinhos.md) · [Close Combat](../../../../rules/3_Combat/Close_Combat.md) · [CC Attack](../../../../rules/3_Combat/CC_Attacks.md) · [Weapon chart](../../../../rules/4_Ammunition%20and%20Weaponry/Weapon_Chart.md).

## Controller selection

All listed controllers have WIP13. Grades assume they operate independently.

| Controller and Servant | Points/SWC | Grade | Best application |
|---|---:|---|---|
| Irmandinho Chain Rifle | 10/0 | **A+** | Smoke-assisted B2 CC21, forward technical utility, shared Impetuous/Irregular activations |
| Dozer basic Rifle | 15/0 | **A** | Cheapest Regular independent artillery recovery package |
| Dozer Blitzen | 16/0 | **A** | Artillery recovery plus situational anti-tech ranged threat |
| 112 on foot | 13/0 | **A−** | Cheapest independent medical recovery |
| Kazak Doktor | 14/0 | **B+** | Independent medical recovery with Rifle |
| Dozer Armed Turret | 17/0 | **B+** | Backline protection/recovery, but cannot coordinate turret placement |
| Frontovik Engineer | 28/0 | **B−** | Expensive fighting Engineer; loses valuable Veterans/Mobility/Line Kazak link access |
| Motorized 112 | 21/0 | **C+** | Separate medical approach possible, but bot has only 4–4 movement versus 8–4 motorcycle |

The motorized 112 is not forbidden from outrunning its Servant: there is no operating-distance limit. The issue is that the bot cannot duplicate the motorcycle's mobility when both must reach a target. A foot Doctor is usually a more economical protected medical controller. The Frontovik's strengths are its combat profile and native Fireteam equivalence; do not give those up merely to add a cheap Servant.

## Recovery targets and medical trade-offs

### Engineer support

| Target | Cost/SWC | Assessment |
|---|---:|---|
| Vystrel Neurocinetics Portable Autocannon | 32/1.5 | High-value reactive anti-armour recovery |
| Vystrel Neurocinetics AP Sniper | 26/0.5 | High-value reactive lane recovery |
| Vystrel active AP Sniper | 23/0.5 | Useful recovery of active gun |
| Kuryer Uragan | 18/1 | Recover reactive capability when still relevant |
| Kuryer Katyusha | 15/1 | Recover useful artillery, not spent deployables |
| Traktor Mul Baggage | 5/0 | Usually not worth a long recovery trip; consider order/Baggage needs |
| Ratnik | Profile dependent | Cancel eligible hacking states; ordinary Engineer cannot heal its VITA or reverse Transmutation |
| Veteran Kazak | Profile dependent | Cancel eligible states, not VITA wounds |

Remote Presence on eligible REM targets permits Command Token rerolls: WIP13 gives 65% unmodified success, 87.75% with one reroll, 95.71% with two, conditional on spending the Tokens. A failed final STR repair inflicts a Wound; failed state clearance does not. Do not confuse the target's Remote Presence with the bot, which lacks it. Engineer cannot restore a destroyed target or heal ordinary organic VITA wounds. A recovery target in Engaged State is not a legal Doctor/Engineer rescue just because the Servant reaches it.

The independent Dozer package is attractive in a Vystrel-heavy list. The competing Gunnery Duo offers Fireteam shooting benefits but cannot include a Servant controller. Use the bot only when alternate repair routes and protection outweigh those bonuses.

### Medical support

TAK's organic infantry can make a Doctor-controlled Servant more useful than an Engineer-controlled one in lists with few valuable REMs. Potential worthwhile patients include Veteran Kazaks, TankHunters, Spetsnazs and Frontoviks; avoid spending many Orders to recover cheap disposable bodies.

- Doctor through a Servant rolls WIP13 (65%).
- A Veteran Kazak PH15 MediKit patient succeeds on 75% of its unmodified patient rolls, before accounting for any ranged hit roll. Use the safer or more reliable delivery route, not merely the raw probability.
- A Servant allows contact Doctor from a different angle while keeping the actual Doctor safe. It does not grant a second independent recovery action or transfer the controller's MediKit to the bot.

See [Dozers](dozers.md) · [Kazak Doktor and 112](kazak-doktor-and-112.md) · [Veteran Kazaks](veteran-kazaks.md).

## Secondary tactical utility

- **Mine or deployable clearance by exposure:** a two-point body can sometimes trigger an eligible enemy deployable rather than risk the controller. Check trigger requirements and template placement; it has no independent Deactivator skill.
- **ARO pressure:** two bodies moving at once can force a single enemy to choose a target. This is not a guarantee of safe movement against multiple AROs, templates or hacking.
- **PARA CC Weapon (-3):** situational Immobilized-A threat when the bot itself attacks; CC10 makes it unreliable. Prefer using it as a Burst helper for the Irmandinho when both reach the same target.
- **Board positioning:** the bot's two points can contribute to applicable scoring or zone control; it does not independently satisfy ordinary Specialist objective requirements. Its small silhouette helps hide it.

## Collection and listbuilding

**Owned: 0 dedicated Remontnikbots; AVA1.** The existing [TAK inventory](../../../../inventory/tak.md) identifies one of the two owned ALEPH Yudbots as an S1 proxy. Use that existing model; no additional purchase is necessary. Do not count it as another physical miniature.

Recommended use:
- Take one with an independent Irmandinho when pursuing a smoke-assisted melee/Engineer package, particularly with another Irmandinho available for trading.
- Take one with an independent Dozer when a valuable artillery REM justifies protected recovery and Gunnery link bonuses are not the priority.
- Take one with a cheap independent foot Doctor in a predominantly infantry list when recovery routes are valuable.
- Skip it when every useful Doctor/Engineer is linked, when coordinated placement is important, or when there is no plausible recovery/melee role.

**Bottom line:** the bot is not an automatic inclusion solely because it is cheap. However, the 10-point Irmandinho + Servant combination is an unusually economical B2 melee threat and forward support package. It substantially broadens the original repair-only assessment without displacing the Dozer's conventional artillery-recovery niche.
