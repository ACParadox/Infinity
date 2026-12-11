# Hassassin Bahram — Modular list-building blocks

Updated 2026-12-11. [Template](../../../modular-list-building-template.md) · [Faction tactics](../../hassassin-bahram.md) · [Curated Fireteams](../hassassin-bahram-fireteams.md) · [Roster and canonical chart](../../../../sectorials/haqqislam/hassassin-bahram.md#fireteams) · [November Army source](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/hassassin-bahram/7.26329.479.json).

## Assembly rules

- Choose exactly one Command; all other categories optional/repeatable subject to AVA, points, SWC and slots. No automatic support purchases or cheerleader quotas.
- Three-member default Core/Haris, two-member Duo. Optional four/five-body Core expansions are separate configurations, never default. One Core, one Haris, unlimited Duos; same Combat Group; FT2 +1 SD, not Burst.
- All 29 curated Fireteams included; only the two Shakush FT1 exceptions. Shakush Jandab is included, not separately purchased; leave undeployed/Disconnected/Null while linked. Nasmat servants add no slots/orders and require parent; no linked controller with connected servant.
- November 25 raw Army 7.26329.479 exact profile keys, prices, AVA and orders used; local roster is partial with older baseline plus corrections. No Spec-Ops or Reinforcements. Hidden/airborne Orders subject to deployment rules; TA and LT are restricted.
- Daylami AVA 2 across Regular and Irregular options. Yara/Shakush/Sunduqbut November price changes applied. Rafiq and Claire FTO excluded from Fireteams.
- Current backend SECTORIALS registry does not include Hassassin Bahram; family IDs ghulam, hassassin, shakush follow current importer fallback. JSON conversion is pending backend integration and live Army audit. Recommendations unreviewed or conditional, not user-approved.

Recommended architectures: economical Ghulam Core + Muyib or Asawira attack + independent Farzan/Shujae/Fiday; Yara smoke Haris + Barid network and concealed defense; solo Shakush or repair Duo + inexpensive infantry. Do not stack expensive HI/TAG teams at the expense of asymmetric threats and Orders.

## command

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-CM-01 | **Budget Ghulam Lieutenant** — Ghulam Rifle LT (301/11) | 11/0 | 1; 1R + 1LT | Solo; Minimum cost, keep protected; optional NCO Ghulam 301/14. | — | unreviewed |
| HB-CM-02 | **Extra command token Ghulam** — Ghulam LT (+1 Command Token) (301/19) | 15/0 | 1; 1R + 1LT | Solo; Protected command; extra token, not an extra LT Order. | — | unreviewed |
| HB-CM-03 | **Barid hacker Lieutenant** — Barid HD/Pitcher LT (337/4) | 16/1 | 1; 1R + 1LT | Solo; Protected cyber command; exposure through enemy repeaters. | hacking, network_projection, specialist | conditional |
| HB-CM-04 | **Barid FO Lieutenant** — Barid FO/Pitcher LT (337/5) | 12/0 | 1; 1R + 1LT | Solo; Low-cost specialist command; separate from lookalikes. | specialist, network_projection | unreviewed |
| HB-CM-05 | **Yara counterintelligence Lieutenant** — Yara AP MMR MSV2 LT (1548/3) | 26/0 | 1; 1R + 1LT | Solo; Counterintelligence and MSV2 gun; keep solo if using personal LT Order. | primary_gunfighter, combat_support | unreviewed |
| HB-CM-06 | **Yara advanced Lieutenant** — Yara AP MMR Strategic Deployment LT (1548/4) | 27/0 | 1; 1R + 1LT | Solo; Strategic Deployment; command exposure makes this conditional. | primary_gunfighter, combat_support | conditional |
| HB-CM-07 | **Asawira assault Lieutenant** — Asawira AP Spitfire LT (329/10) | 38/1.5 | 1; 1R + 1LT | Solo; Durable BS14 attacker; optional Farzan CoC if exposed. | primary_gunfighter, assault_warband | unreviewed |
| HB-CM-08 | **Muyib smoke Lieutenant** — Muyib Smoke GL LT (327/11) | 21/1 | 1; 1R + 1LT | Solo; Smoke utility; personal LT Order breaks a Fireteam. | combat_support | unreviewed |
| HB-CM-09 | **Bokhtar gun Lieutenant** — Bokhtar FTO Red Fury TA LT (1589/5) | 46/1.5 | 1; 1R + 1TA + 1LT | Solo; TA gun with personal LT Order; use solo unless deliberate link plan. | primary_gunfighter | unreviewed |

## chain of command

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-CC-01 | **Farzan succession insurance** — Farzan Chain of Command (332/1) | 24/0 | 1; 1R | Solo; Protected infiltrating CoC; optional for aggressive LT, not compulsory. | midfield_defense | unreviewed |

## cheerleaders

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-CH-01 | **Ghulam regular order** — Ghulam Rifle (301/1) | 11/0 | 1; 1R | Solo; Low-cost Regular body; optional DZ guard. | — | unreviewed |
| HB-CH-02 | **Fanous flashbot** — Fanous Flash Pulse (318/1) | 7/0 | 1; 1R | Solo; Cheap Regular Order, flash ARO and Repeater. | aro, network_projection | unreviewed |
| HB-CH-03 | **Kameel baggage** — Kameel Baggage/Repeater (334/1) | 8/0 | 1; 1R | Solo; Cheap Regular Order, Baggage and Repeater. | network_projection, combat_support | unreviewed |
| HB-CH-04 | **Regular Daylami Panzerfaust** — Daylami Regular Light Shotgun/Panzerfaust Camouflage (1 Use) (323/10) | 11/0 | 1; 1R | Solo; November Regular option; forward deployment/infiltration risk, AVA 2. | midfield_defense, aro | unreviewed |

## primary gunfighter

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-PG-01 | **Solo Asawira AP Spitfire** — Asawira AP Spitfire (329/4) | 38/1.5 | 1; 1R | Solo; BS14 durable anti-heavy attacker, independent movement. | assault_warband | unreviewed |
| HB-PG-02 | **Solo Bokhtar Red Fury** — Bokhtar FTO Red Fury TA (1589/1) | 46/1.5 | 1; 1R + 1TA | Solo; Mobile MSV1/Mimetism gun; no link movement constraints. | secondary_gunfighter | unreviewed |
| HB-PG-03 | **Solo Shakush HMG** — Shakush HMG (Continuous Damage) (1546/1) | 60/1.5 | 1; 1R + 1TA | Solo; TA TAG, Jandab included; optional repair support. | secondary_gunfighter | unreviewed |
| HB-PG-04 | **Solo Shakush AP Spitfire** — Shakush AP Spitfire (1546/2) | 58/1.5 | 1; 1R + 1TA | Solo; Midrange anti-heavy TA TAG; Jandab included. | secondary_gunfighter | unreviewed |
| HB-PG-05 | **Sunduqbut AP ambush** — Sunduqbut AP Spitfire (1590/2) | 46/1.5 | 1; 1R | Solo; Camouflage (1 Use), Decoy and Surprise Attack; forward gun. | assassin, midfield_defense | unreviewed |
| HB-PG-06 | **Solo Yara AP marksman** — Yara AP MMR MSV2 (1548/1) | 26/0 | 1; 1R | Solo; Zero SWC MSV2 with Continuous Damage and Counterintelligence; smoke optional. | secondary_gunfighter, combat_support | unreviewed |
| HB-PG-07 | **Ghulam economical gun** — Ghulam HMG (301/2) + Ghulam Doctor (+3) (301/8) + Ghulam FO (301/9) | 47/1 | 3; 3R | Ghulam core/haris FT3; Budget HMG, recovery and scoring. | specialist, recovery, cheerleaders | unreviewed |
| HB-PG-07 (optional 1) | **Ghulam economical gun — optional 4-body Core** — Ghulam HMG (301/2) + Ghulam Doctor (+3) (301/8) + Ghulam FO (301/9) + Leila Sharif KHD/Shock MMR (849/1) | 69/1 | 4; 4R | Ghulam core FT4; Explicit optional expansion only; adds matching identities and specialist utility at additional cost. Never auto-select. | specialist, recovery, cheerleaders | conditional |
| HB-PG-07 (optional 2) | **Ghulam economical gun — optional 5-body Core** — Ghulam HMG (301/2) + Ghulam Doctor (+3) (301/8) + Ghulam FO (301/9) + Leila Sharif KHD/Shock MMR (849/1) + Yasbir FTO Viral Rifle SO (341/1) | 94/1 | 5; 5R | Ghulam core FT5; Explicit optional expansion only; adds matching identities and specialist utility at additional cost. Never auto-select. | specialist, recovery, cheerleaders | conditional |
| HB-PG-08 | **Yara smoke gun** — Yara Haddad AP MMR MSV2 (1548/1) + Ghulam NCO Smoke GL (301/14) + Ghulam Doctor (+3) (301/8) | 56/1 | 3; 3R | Ghulam core/haris FT2; MSV2 and Continuous Damage with NCO smoke; separate smoke and shooting Orders. | combat_support, recovery | unreviewed |
| HB-PG-09 | **Muyib Spitfire specialist** — Muyib Spitfire TA (327/5) + Lasiq Viral Rifle FO (328/5) | 54/1.5 | 2; 2R + 1TA | Hassassin Bahram duo FT2; TA Spitfire with inexpensive Viral FO; no SWC beyond Spitfire. | specialist | unreviewed |
| HB-PG-10 | **Govad heavy toolbox** — Govad HMG (304/2) + Govad Engineer (304/9) | 53/1.5 | 2; 2R | Hassassin Bahram duo FT2; MSV1 HMG with Engineer, AP Rifle, mine and D-Charges. | specialist, recovery | unreviewed |
| HB-PG-11 | **Bahram combined arms** — Muyib Spitfire TA (327/5) + Govad Engineer (304/9) + Lasiq Viral Rifle FO (328/5) | 79/1.5 | 3; 3R + 1TA | Hassassin Bahram haris/core FT3; TA Spitfire, Engineer and FO; full Bahram identity. | specialist, recovery | unreviewed |
| HB-PG-11 (optional 1) | **Bahram combined arms — optional 4-body Core** — Muyib Spitfire TA (327/5) + Govad Engineer (304/9) + Lasiq Viral Rifle FO (328/5) + Leila Sharif KHD/Shock MMR (849/1) | 101/1.5 | 4; 4R + 1TA | Hassassin Bahram core FT4; Explicit optional expansion only; adds matching identities and specialist utility at additional cost. Never auto-select. | specialist, recovery | conditional |
| HB-PG-11 (optional 2) | **Bahram combined arms — optional 5-body Core** — Muyib Spitfire TA (327/5) + Govad Engineer (304/9) + Lasiq Viral Rifle FO (328/5) + Leila Sharif KHD/Shock MMR (849/1) + Yasbir FTO Viral Rifle SO (341/1) | 126/1.5 | 5; 5R + 1TA | Hassassin Bahram core FT5; Explicit optional expansion only; adds matching identities and specialist utility at additional cost. Never auto-select. | specialist, recovery | conditional |
| HB-PG-12 | **Asawira budget attack** — Asawira AP Spitfire (329/4) + Muyib Doctor (+3) (327/7) + Lasiq Viral Rifle FO (328/5) | 86/1.5 | 3; 3R | Hassassin Bahram haris/core FT2; BS14 AP Spitfire with Doctor and FO; two Bahram identities grant FT2. | recovery, specialist | unreviewed |
| HB-PG-13 | **Asawira armored breach** — Asawira AP Spitfire (329/4) + Asawira BSG Doctor (+3) (329/6) + Lasiq Viral Rifle FO (328/5) | 95/1.5 | 3; 3R | Hassassin Bahram haris/core FT2; Two Asawira supply FT2; durable AP/shotgun/CC and Doctor, plus Viral FO. | recovery, specialist, assault_warband | unreviewed |
| HB-PG-14 | **Asawira Disco assault** — Asawira BSG/Disco Baller (329/3) + Muyib Spitfire TA (327/5) + Leila Sharif KHD/Shock MMR (849/1) | 86/1.5 | 3; 3R + 1TA | Hassassin Bahram haris/core FT2; Disco Baller, TA Spitfire, KHD and E/M Mine; two Bahram identities. | combat_support, hacking, specialist | unreviewed |
| HB-PG-15 | **Bokhtar supported gun** — Bokhtar FTO Red Fury TA (1589/1) + Muyib Doctor (+3) (327/7) + Leila Sharif KHD/Shock MMR (849/1) | 94/1.5 | 3; 3R + 1TA | Hassassin Bahram haris/core FT2; MSV1/Mimetism TA Red Fury, Doctor and KHD; two Bahram identities. Keep coherency despite Super-Jump. | recovery, hacking | conditional |
| HB-PG-16 | **Bokhtar scoring support** — Bokhtar FTO Viral Rifle Paramedic TA (1589/2) + Muyib Spitfire TA (327/5) + Lasiq Viral Rifle FO (328/5) | 99/1.5 | 3; 3R + 2TA | Hassassin Bahram haris/core FT2; Two TA profiles, Paramedic and FO; two Bahram identities. Ground-bound escorts limit jet propulsion. | specialist, recovery | conditional |
| HB-PG-17 | **Twin Bokhtar** — Bokhtar FTO Red Fury TA (1589/1) + Bokhtar FTO Viral Rifle Paramedic TA (1589/2) | 91/1.5 | 2; 2R + 2TA | Hassassin Bahram duo FT2; Two TA, MSV1/Mimetism HI and mobile Paramedic; expensive but retains shared mobility. | specialist, recovery | conditional |
| HB-PG-18 | **Yara smoke toolbox** — Yara Haddad AP MMR MSV2 (1548/1) + Muyib Smoke GL (327/2) + Leila Sharif KHD/Shock MMR (849/1) | 69/1 | 3; 3R | Hassassin Bahram haris/core FT2; MSV2 Continuous Damage, smoke and KHD; two Bahram identities. Smoke and attack are separate Orders. | combat_support, hacking | unreviewed |
| HB-PG-19 | **Twin Shakush** — Shakush HMG (Continuous Damage) (1546/1) + Shakush AP Spitfire (1546/2) | 118/3 | 2; 2R + 2TA | Shakush duo FT2; FT2 TAG skew with complementary heavy weapons and two TA; expensive and vulnerable to hacking. | — | conditional |
| HB-PG-20 | **Shakush TA escort** — Shakush AP Spitfire (1546/2) + Muyib HRL TA (327/6) | 80/3 | 2; 2R + 2TA | Shakush duo FT1; FT1 exception: second TA activation, HRL long range and TAG AP Spitfire midrange; Muyib cannot repair the TAG; movement mismatch. | aro | conditional |

## secondary gunfighter

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-SG-01 | **Sunduqbut Viral mine gun** — Sunduqbut Viral Rifle (+1B) Minelayer (1590/3) | 40/0.5 | 1; 1R | Solo; Viral threat, Decoy and mine control. | midfield_defense | unreviewed |
| HB-SG-02 | **Áyyār concealed AP marksman** — Áyyār AP Marksman Rifle Hidden Deployment (779/5) | 39/0 | 1; 1R | Solo; Hidden specialist; beware orders not pooled while hidden. | specialist, assassin | unreviewed |
| HB-SG-03 | **Asawira Viral rifle** — Asawira Viral Rifle (329/2) | 35/0 | 1; 1R | Solo; Close-range durable Viral threat; no SWC. | assault_warband | unreviewed |
| HB-SG-04 | **Lasiq Viral scoring** — Lasiq Viral MMR (AP) (328/3) + Lasiq Viral Rifle FO (328/5) | 47/0.5 | 2; 2R | Hassassin Bahram duo FT2; AP Viral MMR plus Viral FO; both have Mimetism and Climbing Plus. | specialist | unreviewed |

## aro

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-AR-01 | **Nadhir hidden Flammenspeer** — Nadhir SMG/Flammenspeer Hidden Deployment (1545/3) | 20/0 | 1; 1R | Solo; Concealed disposable ARO and FO; hidden Order unavailable initially. | midfield_defense, specialist | unreviewed |
| HB-AR-02 | **Nadhir hidden Panzerfaust** — Nadhir Rifle/Panzerfaust Hidden Deployment (1545/2) | 23/0 | 1; 1R | Solo; Concealed anti-heavy ARO. | midfield_defense, specialist | unreviewed |
| HB-AR-03 | **Shihab HMG TR** — Shihab HMG Total Reaction (316/1) | 23/1 | 1; 1R | Solo; 360-degree TR lane guard. | — | unreviewed |
| HB-AR-04 | **Sunduqbut Feuerbach** — Sunduqbut Neurocinetics Feuerbach (1590/4) | 43/1.5 | 1; 1R | Solo; Forward camouflaged high-impact reactive gun. | midfield_defense | unreviewed |
| HB-AR-05 | **Sunduqbut Viral reactive** — Sunduqbut Neurocinetics Viral Rifle (+1B) (1590/5) | 38/0 | 1; 1R | Solo; Shorter-range reactive denial. | midfield_defense | unreviewed |
| HB-AR-06 | **Warcors flash pulse** — Warcors Flash Pulse (50/1) | 3/0 | 1; 1I | Solo; Three-point Irregular flash guard. | — | unreviewed |
| HB-AR-07 | **Ghulam ARO screen** — Ghulam Missile Launcher (301/4) + Ghulam Doctor (+3) (301/8) + Ghulam Rifle (301/1) | 43/1.5 | 3; 3R | Ghulam core/haris FT3; Missile ARO, doctor and inexpensive reserve; protect the doctor from templates. | recovery, cheerleaders | unreviewed |
| HB-AR-08 | **Muyib rocket recovery** — Muyib HRL TA (327/6) + Muyib Doctor (+3) (327/7) | 48/1.5 | 2; 2R + 1TA | Hassassin Bahram duo FT2; TA HRL lane control plus Doctor; advance only when appropriate. | recovery | unreviewed |
| HB-AR-09 | **Govad AP recovery** — Govad AP Sniper (304/4) + Muyib Doctor (+3) (327/7) | 52/0.5 | 2; 2R | Hassassin Bahram duo FT2; MSV1 AP sniper with Doctor; lane control and fallback. | recovery | unreviewed |
| HB-AR-10 | **Lasiq sniper security** — Lasiq Viral Sniper (328/2) + Muyib Viral Mine Minelayer (327/4) | 50/1 | 2; 2R | Hassassin Bahram duo FT2; Viral sniper with Viral Mine Minelayer and Panzerfaust for area denial. | midfield_defense | unreviewed |
| HB-AR-11 | **Bahram ARO and hacking** — Muyib HRL TA (327/6) + Govad KHD (304/7) + Lasiq Viral Rifle FO (328/5) | 67/1.5 | 3; 3R + 1TA | Hassassin Bahram haris/core FT3; TA HRL, MSV1 KHD/E/Mitter and Viral FO; three matching identities. | hacking, specialist | unreviewed |

## midfield defense

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-MD-01 | **Shujae E/M mine ambush** — Shujae E/M Mine Minelayer (2) Hidden Deployment (1547/3) | 27/0 | 1; 1R | Solo; Forward concealed E/M control and Flammenspeer. | specialist, aro | unreviewed |
| HB-MD-02 | **Shujae shock mine ambush** — Shujae Shock Mine Minelayer (2) Hidden Deployment (1547/2) | 27/0 | 1; 1R | Solo; Concealed route denial with shotgun. | specialist | unreviewed |
| HB-MD-03 | **Farzan Viral mines** — Farzan Viral Mine Minelayer (332/2) | 21/0.5 | 1; 1R | Solo; Infiltrating camouflage mine denial. | — | unreviewed |
| HB-MD-04 | **Daylami disposable ambush** — Daylami Irregular Camo (1 Use) Infiltration Panzerfaust (323/6) | 8/0 | 1; 1I | Solo; Cheap disposable anti-heavy ARO; November AVA 2. | aro | unreviewed |
| HB-MD-05 | **Ghazi Jammer** — Ghazi Chain Rifle/Jammer (340/3) | 6/0 | 1; 1I + 1IMPETUOUS | Solo; Cheap Irregular/Impetuous area denial. | assault_warband | unreviewed |

## specialist

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-SP-01 | **Farzan FO** — Farzan Forward Observer (332/3) | 22/0 | 1; 1R | Solo; Camouflaged infiltrating scorer with mines and D-Charges. | midfield_defense | unreviewed |
| HB-SP-02 | **Shujae AP rifle objective** — Shujae AP Rifle Hidden Deployment SO (1547/1) | 29/0 | 1; 1R | Solo; Hidden forward scorer with AP rifle and D-Charges. | assassin | unreviewed |
| HB-SP-03 | **Rafiq sensor FO** — Rafiq Sensor/Repeater FO (315/1) | 13/0 | 1; 1R | Solo; Fast sensor, Repeater and scoring. | network_projection, combat_support | unreviewed |
| HB-SP-04 | **Sayiq budget specialist** — Sayiq SO/GizmoKit (1849/1) | 9/0 | 1; 1R | Solo; Nine-point specialist, TAGCom support; no Engineer skill. | recovery | unreviewed |
| HB-SP-05 | **Ghulam cheap FO** — Ghulam FO (301/9) | 12/0 | 1; 1R | Solo; Inexpensive independent objective and flash pulse. | — | conditional |
| HB-SP-06 | **Sayiq budget objective shell** — Sayiq Shakush Pilot/GizmoKit (1849/1) + Ghulam HMG (301/2) + Ghulam Doctor (+3) (301/8) | 44/1 | 3; 3R | Ghulam core/haris FT2; Nine-point SO/GizmoKit with HMG and Doctor; useful with a Shakush elsewhere. | recovery, primary_gunfighter | unreviewed |
| HB-SP-07 | **Yasbir objective assault** — Yasbir FTO Viral Rifle/SO/Drop Bears (341/1) + Ghulam NCO Smoke GL (301/14) + Ghulam Doctor (+3) (301/8) | 55/1 | 3; 3R | Ghulam haris/core FT3; Viral close gun, Holomask, mines and SO with smoke and Doctor. | assault_warband, combat_support, recovery | unreviewed |
| HB-SP-08 | **Yasbir Viral toolbox** — Yasbir FTO Viral Rifle/SO/Drop Bears (341/1) + Govad Engineer (304/9) | 50/0 | 2; 2R | Hassassin Bahram duo FT2; Viral/CC specialist and Engineer with complementary mines and charges. | recovery, assault_warband | unreviewed |

## recovery

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-RE-01 | **Avicenna independent Doctor** — Avicenna Doctor (+3) (491/1) | 28/0 | 1; 1R | Solo; Premium NWI recovery and fast movement. | specialist | conditional |
| HB-RE-02 | **Ghulam budget Doctor** — Ghulam Doctor (+3) (301/8) | 15/0 | 1; 1R | Solo; Cheap recovery; optional Nasmat only outside Fireteam. | specialist | unreviewed |
| HB-RE-03 | **Najjarun Engineer** — Najjarun Engineer (314/1) | 15/0 | 1; 1R | Solo; Independent repair, D-Charges and Deactivator. | specialist, combat_support | unreviewed |
| HB-RE-04 | **Claire independent Doctor** — Claire Lazhari Doctor (2W)/Disco Baller (1894/1) | 33/0 | 1; 1R | Solo; Premium medical and visibility support; no legal Bahram FT entry. | specialist, combat_support | conditional |
| HB-RE-05 | **Najjarun remote repair** — Najjarun Engineer (314/1) + Nasmat Peripheral (Servant) (333/1) | 18/0 | 1; 1R | Independent package; Engineer with one attached servant; servant adds no slot or Order. Cannot link controller while connected. | specialist, combat_support | unreviewed |
| HB-RE-06 | **Ghulam remote medical recovery** — Ghulam Doctor (+3) (301/8) + Nasmat Peripheral (Servant) (333/1) | 18/0 | 1; 1R | Independent package; Doctor with one attached servant; no extra slot or Order; keep outside links. | specialist | unreviewed |
| HB-RE-07 | **Avicenna recovery shell** — Avicenna Doctor (+3) (491/1) + Ghulam HMG (301/2) + Ghulam NCO Smoke GL (301/14) | 63/2 | 3; 3R | Ghulam core/haris FT2; Premium NWI Doctor, HMG and NCO smoke; slower Ghulams constrain movement. | primary_gunfighter, combat_support, specialist | unreviewed |
| HB-RE-08 | **Shakush repair escort** — Shakush HMG (Continuous Damage) (1546/1) + Sayiq Shakush Pilot/GizmoKit (1849/1) | 69/1.5 | 2; 2R + 1TA | Shakush duo FT1; FT1 exception: nine-point SO/GizmoKit repair escort with TAGCom and shared movement; no shooting bonus. GizmoKit is not Engineer. | primary_gunfighter, specialist | conditional |

## airborne

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-AB-01 | **Ragik assault drop** — Ragik Combat Jump Spitfire (307/3) | 29/1.5 | 1; 1R | Solo; Airborne attack; Order availability conditional. | secondary_gunfighter | conditional |
| HB-AB-02 | **Ragik hacker drop** — Ragik Combat Jump HD (307/4) | 25/0.5 | 1; 1R | Solo; Airborne hacker specialist with D-Charges. | hacking, specialist | unreviewed |
| HB-AB-03 | **Bokhtar airborne gun** — Bokhtar Parachutist Red Fury TA (1589/3) | 52/1.5 | 1; 1R + 1TA | Solo; Independent airborne gun; non-FTO. | secondary_gunfighter | unreviewed |
| HB-AB-04 | **Bokhtar airborne paramedic** — Bokhtar Parachutist Paramedic TA (1589/4) | 49/0 | 1; 1R + 1TA | Solo; Mobile airborne scorer and recovery; non-FTO. | specialist, recovery | unreviewed |
| HB-AB-05 | **Yasbir airborne specialist** — Yasbir Parachutist Viral Rifle SO (341/3) | 29/0 | 1; 1R | Solo; Decoy and surprise flank; not FTO. | assassin, specialist | unreviewed |

## assassin

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-AS-01 | **Fiday mine assassin** — Fiday Impersonation Rifle/Shotgun/Smoke/Mine (312/3) | 26/0 | 1; 1R | Solo; Impersonation pressure and mine threat. | midfield_defense, assault_warband | unreviewed |
| HB-AS-02 | **Fiday cheap shotgun** — Fiday Impersonation Boarding Shotgun/Smoke (312/4) | 23/0 | 1; 1R | Solo; Economical close assassination. | assault_warband | unreviewed |
| HB-AS-03 | **Al-Djabel elite assassin** — Hussein Al-Djabel Impersonation Viral CCW/Smoke (335/1) | 33/0 | 1; 1R | Solo; MA4 close assassination and continuous damage. | assault_warband | unreviewed |
| HB-AS-04 | **Áyyār hidden Thunderbolt** — Áyyār AP Thunderbolt Hidden Deployment SO (779/2) | 39/0 | 1; 1R | Solo; Concealed gun and specialist with Zapper. | secondary_gunfighter, specialist | unreviewed |

## hacking

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-HK-01 | **Barid hacking device** — Barid HD/Pitcher (337/1) | 16/0.5 | 1; 1R | Solo; Cheap active hacking and ranged network. | network_projection, specialist | unreviewed |
| HB-HK-02 | **Barid killer hacker** — Barid KHD/Pitcher (337/2) | 14/0 | 1; 1R | Solo; Trinity (-3) and Pitcher. | network_projection, specialist | unreviewed |
| HB-HK-03 | **Leila counterhacker** — Leila KHD/Firewall (-3) (849/1) | 22/0 | 1; 1R | Solo; Carbonite, Firewall and E/M Mine; no Pitcher. | specialist, midfield_defense | unreviewed |
| HB-HK-04 | **Barid independent network pair** — Barid HD/Pitcher (337/1) + Barid KHD/Pitcher (337/2) | 30/0.5 | 2; 2R | Independent package; Independent cyber pair; avoid concentrating both in one position. | network_projection, specialist | unreviewed |
| HB-HK-05 | **Barid dual network** — Barid HD/Pitcher (337/1) + Barid KHD/Pitcher (337/2) + Ghulam Rifle (301/1) | 41/0.5 | 3; 3R | Ghulam core/haris FT2; Two Barids share identity; HD/KHD and Pitcher coverage, inexpensive anchor. | network_projection, specialist | unreviewed |
| HB-HK-06 | **Barid budget network** — Barid HD/Pitcher (337/1) + Ghulam Doctor (+3) (301/8) + Ghulam Rifle (301/1) | 42/0.5 | 3; 3R | Ghulam core/haris FT2; HD/Pitcher, Doctor and low-cost anchor; two Ghulams supply FT2. | network_projection, recovery, specialist | unreviewed |
| HB-HK-07 | **Leila pitcher-counter escort** — Leila Sharif KHD/Shock MMR (849/1) + Muyib Spitfire TA (327/5) | 54/1.5 | 2; 2R + 1TA | Hassassin Bahram duo FT2; TA gunfighter, KHD with Firewall (-3), E/M Mine and D-Charges; Leila has no Pitcher. | primary_gunfighter, specialist | unreviewed |

## network projection

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-NP-01 | **Barid inexpensive pitcher** — Barid FO/Pitcher (337/3) | 12/0 | 1; 1R | Solo; Cheap network extension without hacker. | specialist | unreviewed |
| HB-NP-02 | **Ghulam deployable repeater** — Ghulam Deployable Repeater/E/M Mine (301/10) | 13/0 | 1; 1R | Solo; Low-cost route and network control. | midfield_defense | unreviewed |

## assault warband

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-WB-01 | **Ghazi smoke trader** — Ghazi Chain Rifle/Smoke (340/1) | 5/0 | 1; 1I + 1IMPETUOUS | Solo; Cheap smoke and close trading. | combat_support, midfield_defense | unreviewed |
| HB-WB-02 | **Ghazi E/Marat** — Ghazi Chain Rifle/E/Marat (340/2) | 5/0 | 1; 1I + 1IMPETUOUS | Solo; Cheap anti-heavy template. | midfield_defense | unreviewed |
| HB-WB-03 | **McMurrough breakthrough** — McMurrough Smoke/Chain Rifle (+1B) (283/1) | 23/0 | 1; 1I + 1IMPETUOUS | Solo; Fast two-wound Dogged warband with strong CC. | assassin, combat_support | unreviewed |

## indirect fire

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-IF-01 | **Shaytaniyah guided** — Shaytaniyah Guided Missile Launcher (317/1) | 16/1.5 | 1; 1R | Solo; Guided strike requires target designation/network; buy support separately. | aro | unreviewed |

## combat support

| ID | Package / exact unit-option IDs | Pts/SWC | Slots; Orders | Formation / use | Secondary roles | Status |
|---|---|---:|---|---|---|---|
| HB-CS-01 | **Ghulam NCO smoke** — Ghulam NCO Smoke GL (301/14) | 15/1 | 1; 1R | Solo; NCO can spend eligible LT Order; smoke support, no automatic purchase. | assault_warband | unreviewed |
| HB-CS-02 | **Kameel EVO** — Kameel EVO Hacking Device (334/2) | 14/0.5 | 1; 1R | Solo; Supportware for compatible REM/airborne strategy; optional. | hacking | unreviewed |
| HB-CS-03 | **Ghulam smoke and firewall** — Ghulam NCO Smoke GL (301/14) + Ghulam Doctor (+3) (301/8) + Leila Sharif KHD/Shock MMR (849/1) | 52/1 | 3; 3R | Ghulam core/haris FT3; NCO smoke, Doctor, KHD with Firewall (-3); all share Ghulam. | hacking, recovery, specialist | unreviewed |

## Validation

95 blocks, 99 configurations; 29 curated teams and four/five-body optional expansions for two Core foundations. Exact selectable November raw IDs, prices, SWC, orders, per-package AVA, FT family/anchor and identity levels checked programmatically. Backend registration and live Army import not performed. No user approval inferred.
