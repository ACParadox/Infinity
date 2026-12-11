# Corregidor — Modular list-building blocks

Updated 2026-12-11. [Template](../../../modular-list-building-template.md) · [Faction tactics](../../corregidor.md) · [Curated Fireteams](../corregidor-fireteams.md) · [Roster/chart](../../../../sectorials/nomads/corregidor.md#canonical-fireteam-chart).

## Assembly rules

- Exactly one Command; other categories optional/repeatable within AVA, points, SWC, slots and group limits. No automatic cheerleader, CoC, NCO or recovery purchase.
- All 38 curated FT packages included, three-member Core/Haris, two-member Duo, four explicitly justified FT1 exceptions. One Core, one Haris, unlimited Duos. No optional-mode or Reinforcement content. Surface and Deepspace wildcards are scoped, not shared with Correctional.
- Raw November Army 7.26329.479 exact group/base/option keys, prices and native orders checked. BambaDroid group 3 is independent from Coyote group 1; same group and count dependency. Jazz FTO raw selectable unit wrapper includes group 1 option 2; backend wrapper mapping requires review. RobbyBot state restriction and FT Master rules from curated FT guide apply.
- Current backend registry lacks Corregidor and generic importer collides on first-word family IDs and does not implement scoped wildcard lists. Proposed stable family IDs are explicitly provisional pending integration. No live Army import validation. All linked configurations need backend review; solo mappings reflect verified raw keys, not proof of backend support.
- Cross-listed roles are discovery only. Native R/I/TA/LT/Imp shown; do not count off-table or restricted orders as freely pooled. FT Master conversion at Order Count is conditional. All tactical selections tentative/conditional, not user approvals.
- No automatic large Core; optional expansions S07/D02/C02 remain in the curated guide, to select explicitly only after budget and slot checks.

Suggested architectures: inexpensive Alguacil LT + Correctional FT Master battery + Territorial/Vostok attack; Wildcat +1 LT Order with optional Wildcat or Lobo NCO + independent Moran network; TAG with repair escort plus cheap independent mission pieces. Protect command and Lobo, and keep TAG ancillary inactive while linked.

## command

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-CM-01 | **Alguacil Combi Lieutenant** — Alguacil Combi Lieutenant (296/1/1/10) | 10/0 | 1; 1R + 1LT | Solo; Cheap protected LT; separate lookalike optional. | — | tentative | — |
| CJC-CM-02 | **Wildcat Lieutenant (+1 Order)** — Wildcat Lieutenant (+1 Order) (430/1/1/8) | 25/0 | 1; 1R + 2LT | Solo; Two LT Orders; Wildcat Spitfire or Lobo/Gator NCO optional; avoid linked LT spending own order. | — | tentative | — |
| CJC-CM-03 | **Mobile Brigada BSG Lieutenant** — Mobile Brigada BSG Lieutenant (382/1/1/11) | 27/0 | 1; 1R + 1LT | Solo; Durable 2W command; do not expose unnecessarily. | — | tentative | — |
| CJC-CM-04 | **Mobile Brigada HMG Lieutenant** — Mobile Brigada HMG Lieutenant (382/1/1/12) | 38/1 | 1; 1R + 1LT | Solo; Discounted SWC gun; command risk, solo if using LT Order. | secondary_gunfighter | tentative | — |
| CJC-CM-05 | **Territorial AP Red Fury Lieutenant SO** — Territorial AP Red Fury Lieutenant SO (1893/1/1/5) | 32/1.5 | 1; 1R + 1TA + 1LT | Solo; TA and LT Order; aggressive command, consider CoC. | secondary_gunfighter, specialist | tentative | — |
| CJC-CM-06 | **Territorial AP SMG Engineer Lieutenant** — Territorial AP SMG Engineer Lieutenant (1893/1/1/6) | 28/0 | 1; 1R + 1TA + 1LT | Solo; TA and repair; protect command. | specialist, recovery | tentative | — |

## chain of command

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-CC-01 | **Shifta forward command** — Shifta CoC / Disco (1902/1/1/2) + Territorial AP MMR X-Visor (1893/1/1/4) + Coyote FTO BSG FO (1896/1/1/7) | 69/0 | 3; 3R + 1TA | Surface Core/Haris FT2; CoC only if exposed LT merits it; Disco and Strategic Deployment. | secondary_gunfighter, specialist, combat_support | conditional | S15 |
| CJC-CC-02 | **Lupe Balboa CoC / Smoke** — Lupe Balboa CoC / Smoke (433/1/1/1) | 23/0 | 1; 1R | Solo; Independent succession and E/M; only if command risk warrants it. | combat_support | conditional | — |
| CJC-CC-03 | **Shifta CoC / Disco** — Shifta CoC / Disco (1902/1/1/2) | 21/0 | 1; 1R | Solo; Forward support and succession; avoid mandatory purchase. | combat_support | conditional | — |

## cheerleaders

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-CH-01 | **FT Master order battery** — Lobo BSG / Disco Baller (1579/1/1/1) + Diablo Light Shotgun (1578/1/1/1) + Diablo SMG / Flammenspeer (1578/1/1/4) | 37/0 | 3; 1R + 2I + 2Imp (FT Master converts linked I at Order Count) | Correctional Core/Haris FT3; Three Regular Orders at Order Count when conditions hold, Disco and close assault. | combat_support | tentative | C02 |
| CJC-CH-02 | **Alguacil Combi** — Alguacil Combi (296/1/1/1) | 10/0 | 1; 1R | Solo; Cheap regular order, optional. | — | conditional | — |
| CJC-CH-03 | **Transductor Flash Pulse / Repeater** — Transductor Flash Pulse / Repeater (412/1/1/1) | 7/0 | 1; 1R | Solo; Cheap regular, reactive flash and network. | network_projection | conditional | — |
| CJC-CH-04 | **Salyut Baggage / Repeater** — Salyut Baggage / Repeater (426/1/1/1) | 8/0 | 1; 1R | Solo; Cheap regular plus Baggage, no gun. | network_projection | conditional | — |

## primary gunfighter

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-PG-01 | **Territorial attack and repair** — Territorial AP Red Fury SO (1893/1/1/3) + Territorial AP SMG Engineer (1893/1/1/1) | 60/1.5 | 2; 2R + 2TA | Surface Duo FT2; Two TA Orders, AP Red Fury, Engineer and E/M. | specialist, recovery | tentative | S02 |
| CJC-PG-02 | **Forward assault** — Territorial AP Red Fury SO (1893/1/1/3) + Wildcat NCO Spitfire (430/1/1/7) + Shifta SMG Minelayer (1902/1/1/3) | 77/3 | 3; 3R + 1TA | Surface Core/Haris FT2; NCO/TA, Strategic Deployment and E/M mine; check shared deployment. | specialist, midfield_defense | tentative | S03 |
| CJC-PG-03 | **NCO visor and smoke** — Wildcat NCO Spitfire (430/1/1/7) + Lupe Balboa SO / Smoke (433/1/1/2) | 47/1.5 | 2; 2R | Surface Duo FT2; MSV1 Spitfire and Smoke/E/M specialist; separate declarations. | specialist, combat_support | tentative | S09 |
| CJC-PG-04 | **Heavy firewall assault** — Mobile Brigada HMG (382/1/1/2) + Mobile Brigada HD / Firewall (-6) (382/1/1/9) + Alguacil Paramedic (296/1/1/9) | 86/2 | 3; 3R | Surface Core/Haris FT3; HMG, Firewall (-6) HD, Paramedic. | specialist, recovery, hacking | tentative | S10 |
| CJC-PG-05 | **Vostok gun and recovery** — Vostok FTO Spitfire (1544/1/1/7) + Alguacil FO / deployable repeater (296/1/1/8) + Wildcat BSG Engineer (430/1/1/10) | 68/1 | 3; 3R | Surface Core/Haris FT2; Mimetism (-6) gun, Engineer, FO/repeater. | specialist, recovery, network_projection | tentative | S11 |
| CJC-PG-06 | **Evader gun and repair** — Evader AP Spitfire SO / Firewall (-3) (1543/1/1/2) + Evader BSG Engineer / AP Mine (1543/1/1/7) | 55/1 | 2; 2R | Deepspace Duo FT2; AP Spitfire, firewall, Engineer and mines. | specialist, recovery | tentative | D01 |
| CJC-PG-07 | **Lobo Disco and heavy gun** — Lobo Red Fury NCO / Disco (1579/1/1/5) + Mobile Brigada HMG (382/1/1/2) + Evader BSG Engineer / AP Mine (1543/1/1/7) | 90/2.5 | 3; 3R | Deepspace Core/Haris FT3; NCO/Disco, HMG and Engineer; Lobo counts as Corregidor here. | specialist, recovery, combat_support | tentative | D03 |
| CJC-PG-08 | **Evader and Lupe** — Evader AP Spitfire SO / Firewall (-3) (1543/1/1/2) + Lupe Balboa SO / Smoke (433/1/1/2) | 50/1 | 2; 2R | Deepspace Duo FT2; AP Spitfire/firewall and Smoke/E/M specialist. | specialist, combat_support | tentative | D07 |
| CJC-PG-09 | **Double Gecko** — Gecko MULTI MMR (432/1/1/1) + Gecko Vulkan Shotgun (432/1/1/3) | 103/1 | 2; 2R + 2TA | Geckos Surface Duo FT2; MULTI MMR and Vulkan, two TA activations; costly range split. | — | conditional | GS01 |
| CJC-PG-10 | **Double Gecko repair cell** — Gecko MULTI MMR (432/1/1/1) + Gecko Vulkan Shotgun (432/1/1/3) + Wildcat BSG Engineer (430/1/1/10) | 125/1 | 3; 3R + 2TA | Geckos Surface Haris FT2; Two matching TAGs and Engineer. | specialist, recovery | conditional | GS02 |
| CJC-PG-11 | **Gecko sensor escort** — Gecko MULTI MMR (432/1/1/1) + Stempler FO / Sensor / repeater / TA (408/1/1/2) | 72/1 | 2; 2R + 2TA | Geckos Surface Duo FT1; FT1 exception: fast FO/Sensor/repeater and extra TA activation. | specialist, network_projection, combat_support | conditional | GS03 |
| CJC-PG-12 | **Gecko heavy repair cell** — Gecko MULTI MMR (432/1/1/1) + Gecko Vulkan Shotgun (432/1/1/3) + Evader BSG Engineer / AP Mine (1543/1/1/7) | 127/1 | 3; 3R + 2TA | Geckos Deepspace Haris FT2; Two matching TAGs, Engineer and mines. | specialist, recovery | tentative | GD01 |
| CJC-PG-13 | **Gecko repair escort** — Gecko MULTI MMR (432/1/1/1) + Evader BSG Engineer / AP Mine (1543/1/1/7) | 78/1 | 2; 2R + 1TA | Geckos Deepspace Duo FT1; FT1 exception: Engineer, mines and scoring for one TAG. | specialist, recovery | conditional | GD02 |
| CJC-PG-14 | **Double Iguana skew** — Iguana AP HMG / Mine Dispenser (383/1/1/1) + Iguana AP HMG / Mine Dispenser (383/1/1/1) | 128/3 | 2; 2R + 2TA | Surface Armored Duo FT2; Two AP HMGs, TA and Mine Dispensers; costly matchup-specific. | midfield_defense | conditional | AS01 |
| CJC-PG-15 | **Iguana repair escort** — Iguana AP HMG / Mine Dispenser (383/1/1/1) + Wildcat BSG Engineer (430/1/1/10) | 86/1.5 | 2; 2R + 1TA | Surface Armored Duo FT1; FT1 exception: Engineer and D-Charges. | specialist, recovery, midfield_defense | conditional | AS02 |
| CJC-PG-16 | **Double Gator skew** — Gator MULTI HMG / Mine Dispenser (1580/1/1/1) + Gator MULTI HMG / Mine Dispenser (1580/1/1/1) | 146/3 | 2; 2R + 2TA | Deepspace Armored Duo FT2; Two TA activations; NCOs share LT Order. | midfield_defense | conditional | AD01 |
| CJC-PG-17 | **Gator repair escort** — Gator MULTI HMG / Mine Dispenser (1580/1/1/1) + Wildcat BSG Engineer (430/1/1/10) | 95/1.5 | 2; 2R + 1TA | Deepspace Armored Duo FT1; FT1 exception: Engineer and close-range gun for costly TAG. | specialist, recovery, midfield_defense | conditional | AD02 |
| CJC-PG-18 | **Intruder HMG MSV2** — Intruder HMG MSV2 (395/1/1/2) | 38/1.5 | 1; 1R | Solo; Camo and Mimetism; smoke synergy with independent Jaguars. | — | tentative | — |
| CJC-PG-19 | **Mobile Brigada HMG** — Mobile Brigada HMG (382/1/1/2) | 38/1.5 | 1; 1R | Solo; Independent 2W heavy gun. | — | tentative | — |
| CJC-PG-20 | **Territorial AP Red Fury SO** — Territorial AP Red Fury SO (1893/1/1/3) | 32/1.5 | 1; 1R + 1TA | Solo; Marksmanship, TA and scoring. | specialist | tentative | — |
| CJC-PG-21 | **Gator MULTI HMG / NCO** — Gator MULTI HMG / NCO (1580/1/1/1) | 73/1.5 | 1; 1R + 1TA | Solo; Heavy TAG, TA, mines; NCO spends available LT Order. | — | tentative | — |
| CJC-PG-22 | **Iguana AP HMG / Repeater** — Iguana AP HMG / Repeater (383/1/1/1) | 64/1.5 | 1; 1R + 1TA | Solo; TAG and TA with network; vulnerable to hacking. | network_projection | tentative | — |
| CJC-PG-23 | **Gecko MULTI MMR** — Gecko MULTI MMR (432/1/1/1) | 54/1 | 1; 1R + 1TA | Solo; Lower-cost TAG with TA; RobbyBot optional deployment. | — | tentative | — |

## secondary gunfighter

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-SG-01 | **Territorial precision** — Territorial AP MMR X-Visor (1893/1/1/4) + Alguacil FO / deployable repeater (296/1/1/8) | 41/0 | 2; 2R + 1TA | Surface Duo FT2; Zero-SWC AP MMR/Marksmanship, FO/repeater and TA. | specialist, network_projection | tentative | S01 |
| CJC-SG-02 | **Coyote precision and hacking** — Coyote FTO MULTI MMR FO (1896/1/1/8) + Coyote FTO KHD / E/Mitter (1896/1/1/9) | 49/0 | 2; 2R | Surface Duo FT2; MSV1 MULTI MMR, FO and KHD/Carbonite. | specialist, hacking | tentative | S04 |
| CJC-SG-03 | **Territorial AP MMR X-Visor** — Territorial AP MMR X-Visor (1893/1/1/4) | 29/0 | 1; 1R + 1TA | Solo; Zero-SWC Marksmanship and TA. | — | tentative | — |
| CJC-SG-04 | **Vostok Mk12 / Repeater** — Vostok Mk12 / Repeater (1544/1/1/4) | 38/0 | 1; 1R | Solo; Mimetism (-6) durable remote; non-FTO. | network_projection | tentative | — |
| CJC-SG-05 | **Sombra Red Fury** — Sombra Red Fury (1542/1/1/1) | 36/1 | 1; 1R | Solo; Forward-deployed camouflaged attack. | — | tentative | — |

## aro

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-AR-01 | **Budget ARO and mission** — Alguacil ML (296/1/1/5) + Alguacil FO / deployable repeater (296/1/1/8) + Alguacil Paramedic (296/1/1/9) | 39/1.5 | 3; 3R | Surface Core/Haris FT3; ML, FO/repeater and Paramedic; keep LT separate. | specialist, recovery, network_projection | tentative | S07 |
| CJC-AR-02 | **MSV1 rocket ARO** — Wildcat HRL (430/1/1/3) + Alguacil FO / deployable repeater (296/1/1/8) + Alguacil Paramedic (296/1/1/9) | 45/1.5 | 3; 3R | Surface Core/Haris FT3; HRL, FO/repeater and recovery. | specialist, recovery, network_projection | tentative | S08 |
| CJC-AR-03 | **Evader Feuerbach ARO** — Evader Feuerbach SO / Firewall (-3) (1543/1/1/5) + Alguacil FO / deployable repeater (296/1/1/8) + Alguacil Paramedic (296/1/1/9) | 56/1.5 | 3; 3R | Deepspace Core/Haris FT3; Feuerbach, firewall, FO/repeater and Paramedic. | specialist, recovery, network_projection | tentative | D02 |
| CJC-AR-04 | **Heavy missile and recovery** — Mobile Brigada ML (382/1/1/5) + Alguacil Paramedic (296/1/1/9) + Daktari Doctor (405/1/1/1) | 61/1.5 | 3; 3R | Deepspace Core/Haris FT2; Durable ML, Doctor and Paramedic; mission-dependent redundancy. | specialist, recovery | conditional | D06 |
| CJC-AR-05 | **Intruder MULTI Sniper MSV2** — Intruder MULTI Sniper MSV2 (395/1/1/6) | 38/1.5 | 1; 1R | Solo; Camo visor ARO or active sniper. | — | tentative | — |
| CJC-AR-06 | **Reaktion HMG Total Reaction** — Reaktion HMG Total Reaction (409/1/1/1) | 24/1 | 1; 1R | Solo; Independent 360-degree reactive gun. | secondary_gunfighter | tentative | — |
| CJC-AR-07 | **Warcor Flash Pulse** — Warcor Flash Pulse (50/1/1/1) | 3/0 | 1; 1I | Solo; Cheap disposable Irregular ARO. | — | tentative | — |

## midfield defense

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-MD-01 | **Mine projection** — BambaDroid AP MMR / Mine Dispenser (1896/3/1/1) + Coyote FTO KHD / E/Mitter (1896/1/1/9) + Alguacil FO / deployable repeater (296/1/1/8) | 51/0 | 3; 3R | Surface Core/Haris FT3; AP MMR, Mine Dispenser, KHD, FO and deployable repeater. | secondary_gunfighter, specialist, hacking, network_projection | tentative | S06 |
| CJC-MD-02 | **Cheap smoke and ARO** — Jaguar Chain Rifle / Smoke (404/1/1/1) + Jaguar Panzerfaust / ALR / Smoke (404/1/1/3) | 21/0 | 2; 2R | Correctional Duo FT2; Smoke, Panzerfaust/ALR and melee screen. | combat_support | tentative | C05 |
| CJC-MD-03 | **Moran BSG FO / Repeater / CrazyKoala** — Moran BSG FO / Repeater / CrazyKoala (421/1/1/4) | 15/0.5 | 1; 1R | Solo; Infiltration and turn-zero network/route denial. | specialist, network_projection | tentative | — |
| CJC-MD-04 | **Moran BSG FO / Camo / CrazyKoala** — Moran BSG FO / Camo / CrazyKoala (421/1/1/2) | 16/0.5 | 1; 1R | Solo; Concealed alternative; no Repeater. | specialist | tentative | — |
| CJC-MD-05 | **Vigilante MULTI Rifle Minelayer SO** — Vigilante MULTI Rifle Minelayer SO (1895/1/1/3) | 28/0.5 | 1; 1R | Solo; Camo forward mine and Counterintelligence. | specialist | tentative | — |
| CJC-MD-06 | **Vigilante MULTI Rifle / Armed Turret SO** — Vigilante MULTI Rifle / Armed Turret SO (1895/1/1/4) | 29/0 | 1; 1R | Solo; Forward board control and Counterintelligence. | specialist | tentative | — |
| CJC-MD-07 | **Bandit SMG Minelayer / deployable Repeater** — Bandit SMG Minelayer / deployable Repeater (400/1/1/7) | 25/0.5 | 1; 1I | Solo; Irregular infiltrating Camo network and mines. | network_projection | tentative | — |

## specialist

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-SP-01 | **Stempler mission shell** — Stempler FO / Sensor / repeater / TA (408/1/1/2) + Alguacil HMG (296/1/1/2) + Alguacil Paramedic (296/1/1/9) | 48/1 | 3; 3R + 1TA | Surface Core/Haris FT2; HMG, TA, Sensor/repeater/FO and Paramedic. | secondary_gunfighter, recovery, network_projection, combat_support | tentative | S16 |
| CJC-SP-02 | **Sombra AP SMG FO** — Sombra AP SMG FO (1542/1/1/5) | 29/0 | 1; 1R | Solo; Forward scoring, Camo, mines and NWI. | — | tentative | — |
| CJC-SP-03 | **Alguacil FO / deployable repeater** — Alguacil FO / deployable repeater (296/1/1/8) | 12/0 | 1; 1R | Solo; Cheap backfield specialist. | network_projection | tentative | — |
| CJC-SP-04 | **Shifta Thunderbolt Paramedic** — Shifta Thunderbolt Paramedic (1902/1/1/5) | 21/0 | 1; 1R | Solo; Strategic Deployment and mission utility. | recovery | tentative | — |
| CJC-SP-05 | **Lupe Balboa SO / Smoke** — Lupe Balboa SO / Smoke (433/1/1/2) | 19/0 | 1; 1R | Solo; Smoke and E/M specialist without CoC tax. | combat_support | tentative | — |
| CJC-SP-06 | **Stempler FO / Sensor / Repeater / TA** — Stempler FO / Sensor / Repeater / TA (408/1/1/2) | 18/0 | 1; 1R + 1TA | Solo; Mobile specialist and TA. | network_projection, combat_support | tentative | — |

## recovery

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-RE-01 | **Daktari recovery shell** — Daktari Doctor (405/1/1/1) + Alguacil ML (296/1/1/5) + Wildcat KHD / Jammer (430/1/1/5) | 55/1.5 | 3; 3R | Surface Core/Haris FT2; ML, KHD/Jammer and Doctor. | specialist, hacking, midfield_defense | tentative | S17 |
| CJC-RE-02 | **Clockmaker Engineer** — Clockmaker Engineer (406/1/1/1) | 18/0 | 1; 1R | Solo; WIP15 repair; servant optional separately. | specialist | tentative | — |
| CJC-RE-03 | **Daktari Doctor** — Daktari Doctor (405/1/1/1) | 14/0 | 1; 1R | Solo; Cheap medical recovery; servant optional separately. | specialist | tentative | — |
| CJC-RE-04 | **Clockmaker with Zondbot** — Clockmaker Engineer (406/1/1/1) + Zondbot servant (425/1/1/1) | 21/0 | 1; 1R | Independent package; Parent m1; one slot, 3pt servant for recovery reach. Not linked. | specialist | conditional | — |
| CJC-RE-05 | **Daktari with Zondbot** — Daktari Doctor (405/1/1/1) + Zondbot servant (425/1/1/1) | 17/0 | 1; 1R | Independent package; Parent m1; one slot, no extra order. Not linked. | specialist | conditional | — |

## airborne

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-AB-01 | **Hellcat Spitfire** — Hellcat Spitfire (394/1/1/5) | 26/1.5 | 1; 1R | Solo; Combat Jump/Parachutist attack; off-table order not freely pooled. | secondary_gunfighter | tentative | — |
| CJC-AB-02 | **Hellcat HD** — Hellcat HD (394/1/1/6) | 22/0.5 | 1; 1R | Solo; Airborne specialist and hacking. | specialist, hacking | tentative | — |
| CJC-AB-03 | **Tomcat Engineer** — Tomcat Engineer (415/1/1/4) | 22/0 | 1; 1R | Solo; Parachutist repair and objective play. | specialist, recovery | tentative | — |
| CJC-AB-04 | **Tomcat Doctor** — Tomcat Doctor (415/1/1/7) | 22/0 | 1; 1R | Solo; Parachutist medical recovery. | specialist, recovery | tentative | — |
| CJC-AB-05 | **Bearcat KHD AP SMG** — Bearcat KHD AP SMG (1891/1/1/2) | 29/0 | 1; 1R | Solo; Airborne NWI HI; firewall KHD. | specialist, hacking | tentative | — |
| CJC-AB-06 | **Bearcat Engineer AP SMG** — Bearcat Engineer AP SMG (1891/1/1/3) | 28/0 | 1; 1R | Solo; Airborne repair and scoring. | specialist, recovery | tentative | — |
| CJC-AB-07 | **Meteor Zond BSG FO / Repeater** — Meteor Zond BSG FO / Repeater (411/1/1/2) | 19/0 | 1; 1R | Solo; Airborne Sensor/network/specialist. | specialist, network_projection | tentative | — |
| CJC-AB-08 | **Carlota Engineer** — Carlota Engineer (427/1/1/1) | 28/0 | 1; 1R | Solo; Deployment-zone Parachutist, Adhesive Launcher and repair. | specialist, recovery | tentative | — |

## assassin

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-AS-01 | **Bandit Light Shotgun / Adhesive Launcher** — Bandit Light Shotgun / Adhesive Launcher (400/1/1/3) | 23/0 | 1; 1I | Solo; Irregular Camo infiltrating ambush and CC. | — | tentative | — |
| CJC-AS-02 | **Sombra KHD AP SMG** — Sombra KHD AP SMG (1542/1/1/3) | 33/0 | 1; 1R | Solo; Forward camouflaged cyber/close assault. | specialist, hacking | tentative | — |

## hacking

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-HK-01 | **Jazz network** — Jazz FTO HD+ / Pitcher (1551/1/1/2) + Alguacil HMG (296/1/1/2) + Alguacil FO / deployable repeater (296/1/1/8) | 52/1.5 | 3; 3R | Surface Core/Haris FT2; HD+, Pitcher, FO/repeater and HMG. | secondary_gunfighter, specialist, network_projection | tentative | S13 |
| CJC-HK-02 | **Valerya anti-TAG network** — Valerya Gromoz HD / Pitcher (464/1/1/1) + Alguacil ML (296/1/1/5) + Alguacil FO / deployable repeater (296/1/1/8) | 46/2 | 3; 3R | Surface Core/Haris FT2; Total Control (+1B), Pitcher, ML and repeater. | specialist, network_projection | tentative | S14 |
| CJC-HK-03 | **Vostok heavy hacking** — Vostok FTO Mk12 (1544/1/1/5) + Mobile Brigada HD / Firewall (-6) (382/1/1/9) + Evader BSG Engineer / AP Mine (1543/1/1/7) | 95/0.5 | 3; 3R | Deepspace Core/Haris FT2; Mk12, Firewall (-6) HD and Engineer. | secondary_gunfighter, specialist, recovery | tentative | D05 |
| CJC-HK-04 | **Valerya Gromoz HD Combi / Pitcher** — Valerya Gromoz HD Combi / Pitcher (464/1/1/1) | 19/0.5 | 1; 1R | Solo; Total Control (+1B), Zapper and network. | specialist, network_projection | tentative | — |
| CJC-HK-05 | **Valerya Gromoz HD Boarding Shotgun** — Valerya Gromoz HD Boarding Shotgun (464/1/1/2) | 16/0.5 | 1; 1R | Solo; November 16/0.5 profile; cheaper HD. | specialist | tentative | — |
| CJC-HK-06 | **Vigilante HD / Sensor** — Vigilante HD / Sensor (1895/1/1/1) | 25/0.5 | 1; 1R | Solo; Forward Camo hacker and Counterintelligence. | specialist, combat_support | tentative | — |
| CJC-HK-07 | **Sombra HD / Carbonite** — Sombra HD / Carbonite (1542/1/1/2) | 40/0.5 | 1; 1R | Solo; Durable camouflaged forward hacker. | specialist | tentative | — |
| CJC-HK-08 | **Wildcat KHD / Jammer** — Wildcat KHD / Jammer (430/1/1/5) | 26/0 | 1; 1R | Solo; MSV1, cyber and close control. | specialist, midfield_defense | tentative | — |
| CJC-HK-09 | **Jazz FTO HD+ / Pitcher** — Jazz FTO HD+ / Pitcher (1551/1/1/2) | 22/0.5 | 1; 1R | Solo; HD+ Trinity and Pitcher; raw selectable unit wrapper. | specialist, network_projection | tentative | — |

## network projection

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-NP-01 | **Coyote/BambaDroid** — Coyote FTO MULTI MMR FO (1896/1/1/8) + BambaDroid Thunderbolt FO / repeater (1896/3/1/3) | 39/0 | 2; 2R | Surface Duo FT2; MSV1 gun and FO/repeater; satisfies independent BambaDroid dependency. | secondary_gunfighter, specialist | tentative | S05 |
| CJC-NP-02 | **Moran Combi FO / Repeater / CrazyKoala** — Moran Combi FO / Repeater / CrazyKoala (421/1/1/3) | 17/0.5 | 1; 1R | Solo; Forward network and D-Charges. | specialist, midfield_defense | tentative | — |
| CJC-NP-03 | **Wildcat HD / deployable Repeater** — Wildcat HD / deployable Repeater (430/1/1/4) | 27/0.5 | 1; 1R | Solo; Zero Pain and deployable network. | specialist, hacking | tentative | — |

## assault warband

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-AW-01 | **Massacre Eclipse assault** — Señor Massacre BSG (+1B) / Eclipse (462/1/1/2) + Territorial AP Red Fury SO (1893/1/1/3) + Alguacil FO / deployable repeater (296/1/1/8) | 69/1.5 | 3; 3R + 1TA | Surface Core/Haris FT2; Eclipse, melee and AP gun, FO/repeater. | secondary_gunfighter, specialist, network_projection, combat_support | tentative | S12 |
| CJC-AW-02 | **Budget FT Master raid** — Lobo BSG / Disco Baller (1579/1/1/1) + Diablo Light Shotgun (1578/1/1/1) | 28/0 | 2; 1R + 1I + 1Imp (FT Master converts linked I at Order Count) | Correctional Duo FT2; Disco and cheap 2W assault; FT Master order conversion. | combat_support | tentative | C01 |
| CJC-AW-03 | **NCO correctional strike** — Lobo Red Fury NCO / Disco (1579/1/1/5) + Diablo Light Shotgun (1578/1/1/1) + Diablo SMG / Flammenspeer (1578/1/1/4) | 45/1 | 3; 1R + 2I + 2Imp (FT Master converts linked I at Order Count) | Correctional Core/Haris FT3; Red Fury/NCO and cheap 2W assault; protect Lobo. | secondary_gunfighter, combat_support | tentative | C03 |
| CJC-AW-04 | **Jaguar smoke and Lobo** — Jaguar Chain Rifle / Smoke (404/1/1/1) + Jaguar Panzerfaust / ALR / Smoke (404/1/1/3) + Lobo Breaker / Riotstopper SO / Disco (1579/1/1/3) | 43/0 | 3; 3R | Correctional Core/Haris FT2; Two Jaguars guarantee FT2; Smoke, Panzerfaust, Disco and specialist. | specialist, combat_support | tentative | C04 |
| CJC-AW-05 | **McMurrough Smoke / Chain Rifle** — McMurrough Smoke / Chain Rifle (283/1/1/1) | 23/0 | 1; 1I + 1Imp | Solo; Irregular/Impetuous assault; independent. | combat_support | tentative | — |
| CJC-AW-06 | **Señor Massacre Eclipse / BSG** — Señor Massacre Eclipse / BSG (462/1/1/2) | 25/0 | 1; 1R | Solo; Eclipse and melee/E/M pressure. | combat_support | tentative | — |
| CJC-AW-07 | **Jaguar Chain Rifle / Smoke** — Jaguar Chain Rifle / Smoke (404/1/1/1) | 10/0 | 1; 1R | Solo; Cheap Regular smoke and trading. | combat_support | tentative | — |
| CJC-AW-08 | **Ruby Monday SO / E/M Grenades** — Ruby Monday SO / E/M Grenades (1890/1/1/1) | 19/0 | 1; 1I | Solo; Irregular durable specialist and E/M threat. | specialist | tentative | — |

## indirect fire

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-IF-01 | **Vertigo Guided Missile Launcher** — Vertigo Guided Missile Launcher (410/1/1/1) | 16/1.5 | 1; 1R | Solo; Requires Spotlight/network elsewhere to exploit Guided. | — | conditional | — |

## combat support

| ID | Block / exact members (unit/group/base/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status | FT source |
|---|---|---:|---|---|---|---|---|
| CJC-CS-01 | **TAG pilot support** — TAG-Treiber Gecko Pilot SO / GizmoKit (1853/1/1/1) + Alguacil HMG (296/1/1/2) + Wildcat BSG Engineer (430/1/1/10) | 52/1 | 3; 3R | Deepspace Core/Haris FT2; HMG, TAGCom/GizmoKit specialist, Engineer; same-group Gecko support. | secondary_gunfighter, specialist, recovery | tentative | D04 |
| CJC-CS-02 | **Salyut EVO** — Salyut EVO (426/1/1/2) | 14/0.5 | 1; 1R | Solo; EVO support when REM/airborne plan justifies. | — | conditional | — |
| CJC-CS-03 | **Shifta Minelayer / Strategic Deployment** — Shifta Minelayer / Strategic Deployment (1902/1/1/3) | 17/0 | 1; 1R | Solo; Forward deployment support and E/M mine. | midfield_defense | conditional | — |
| CJC-CS-04 | **TAG-Treiber Gator Pilot SO** — TAG-Treiber Gator Pilot SO (1853/1/1/4) | 11/0 | 1; 1R | Solo; TAGCom support for relevant same-group TAG; not mandatory. | specialist | conditional | — |

## Verification

Raw selectable profile keys, costs, native orders and slot counts checked against November snapshot. All 38 original curated packages retained. Catalog is not a legal full army; backend sectorial integration and live Army testing remain pending.
