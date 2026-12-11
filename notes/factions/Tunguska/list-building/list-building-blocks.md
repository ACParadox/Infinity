# Tunguska — Modular list-building blocks

Updated 2026-12-11. [Template](../../../modular-list-building-template.md) · [Faction tactics](../../tunguska.md) · [Curated Fireteams](../tunguska-fireteams.md) · [Canonical chart](../../../../sectorials/nomads/tunguska.md#canonical-fireteam-chart) · [November Army export](https://github.com/massayoshi/infinity-army-backup/blob/e2a8532270a039796db45bd07b1d111dc7bc8311/n5/tunguska/7.26329.479.json).

## Assembly rules

- Exactly one Command; other categories optional/repeatable. Cross-listed roles are one purchase. One Core, one Haris, unlimited Duos. Default Core three; larger Cores and three FT1 VATRA Duos are conditional, not default.
- All 62 curated teams retained once; 26 standard leaders. November raw group/base/option IDs, costs, SWC and native Orders checked against Army 7.26329.479; tactical labels and tags from repository notes.
- Tunguska is not in current backend registry. Family IDs follow November importer fallback (securitate, spetskorp, hollow, vatra, bounty, nayemnik). No backend audit or live Army list validation; provisional selections, no automatic defaults or collection filter.
- Zondnautica compound purchases, PuppetBot controller relation and Zondbot Servant attachment require backend integration review; excluded from mapped status. No optional-mode or reinforcement profiles. Included alternate forms and peripherals not charged twice.
- R/I/TA/LT/Imp are native Orders, not all spendable together. Hidden/airborne Orders conditional; Impetuous Orders unusable while linked. NCO is an outlet, not new Order generation. Respect whole-list AVA, slots and SWC. Smoke, Eclipse and White Noise are distinct.

Suggested architectures: protected LT and optional Puppet Master, economical REM orders, Securitate hacker network with optional Guided, Hollow Men/Kriza assault with Clockmaker, or independent Szalamandra with repair. Spetskorp and Nayemnik Duos provide compact specialist/vision/repair options. Don't buy every role separately or sacrifice scoring for expensive redundant guns.

## command — choose exactly one

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-CM-01 | **Securitate Combi LT** — Securitate Combi LT (434/1/10) | 13/0 | 1; 1R + 1LT | Solo / compound; Protected WIP14 budget command; optional NCO outlet. | — | tentative |
| TUN-CM-02 | **Alguacil Combi LT** — Alguacil Combi LT (296/1/10) | 10/0 | 1; 1R + 1LT | Solo / compound; Cheapest LT; keep hidden from attack. | — | tentative |
| TUN-CM-03 | **Interventor HD+ LT** — Interventor HD+ LT (407/1/5) | 21/0.5 | 1; 1R + 1LT | Solo / compound; WIP15/BTS9 command with White Noise; avoid exposing LT to network attack. | hacking | tentative |
| TUN-CM-04 | **Interventor HD+/FastPanda LT** — Interventor HD+/FastPanda LT (407/1/6) | 23/0.5 | 1; 1R + 1LT | Solo / compound; Command and optional projection; protect LT. | hacking, network_projection | tentative |
| TUN-CM-05 | **Kriza HMG LT** — Kriza HMG LT (954/1/5) | 45/1.5 | 1; 1R + 1LT | Solo / compound; Active heavy command; risk of Loss of Lieutenant. | primary_gunfighter | conditional |
| TUN-CM-06 | **Mobile Brigada BSG LT** — Mobile Brigada BSG LT (382/1/11) | 27/0 | 1; 1R + 1LT | Solo / compound; Armored command alternative. | — | tentative |
| TUN-CM-07 | **Grenzer Biometric Visor LT** — Grenzer Biometric Visor LT (393/1/9) | 28/0 | 1; 1R + 1LT | Solo / compound; Sensorless protected visor command alternative. | — | tentative |

## chain of command

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-CC-01 | **Kulak CoC** — Kulak CoC (1761/1/3) | 23/0 | 1; 1R | Solo / compound; Separate command insurance; protect from early trading. | specialist | tentative |
| TUN-CC-02 | **Kulak / Securitate — Securitate trio** — Kulak CoC (1761/1/3) + Securitate Feuerbach (434/1/3) + Securitate Paramedic (434/1/9) | 60/1 | 3; 3R | Securitate haris / core FT3 (TUN-FT-07); CoC shelter with gun and recovery; separate LT required. | specialist, recovery | tentative |

## cheerleaders

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-CH-01 | **Puppet Master Counterintelligence** — Puppet Master Counterintelligence (1098/1/1) | 11/0 | 1; 1R | Solo / compound; 11-point Regular and Counterintelligence; no PuppetBots needed. | combat_support | tentative |
| TUN-CH-02 | **Alguacil Combi** — Alguacil Combi (296/1/1) | 10/0 | 1; 1R | Solo / compound; Optional cheap Regular. | — | tentative |
| TUN-CH-03 | **Securitate BSG/Repeater** — Securitate BSG/Repeater (434/1/5) | 13/0 | 1; 1R | Solo / compound; Regular and local network; standalone only if not already linked. | network_projection | tentative |
| TUN-CH-04 | **Budget REM Order foundation** — 2 × Transductor Flash Pulse/Repeater (412/1/1) + Salyut Baggage/Repeater (426/1/1) | 22/0 | 3; 3R | Package, not FT; Three inexpensive Regular Orders and flash/repeater coverage; optional, not automatic. Shared Salyut AVA2. | combat_support, network_projection | tentative |

## primary gunfighter

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-PG-01 | **Szalamandra AP HRMC** — Szalamandra AP HRMC (420/1/1) | 68/2 | 1; 1R | Solo / compound; Independent TAG centerpiece; NCO, not TA; included RobbyBot no extra order. | — | tentative |
| TUN-PG-02 | **Kriza HMG** — Kriza HMG (954/1/2) | 45/1.5 | 1; 1R | Solo / compound; Independent B5 active attacker without FT cost. | — | tentative |
| TUN-PG-03 | **Anaconda AP Spitfire** — Anaconda AP Spitfire (300/1/1) | 59/1.5 | 1; 1R + 1TA | Solo / compound; Independent TA TAG alternative; repair support recommended. | — | tentative |
| TUN-PG-04 | **Vostok Mk12/Repeater** — Vostok Mk12/Repeater (1544/1/4) | 38/0 | 1; 1R | Solo / compound; Independent Mimetism(-6) gun; non-FTO has Repeater. | network_projection | tentative |
| TUN-PG-05 | **Securitate — Securitate trio** — Securitate HMG (434/1/2) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 49/1 | 3; 3R | Securitate haris / core FT3 (TUN-FT-01); Budget HMG, native Repeater and Paramedic. | specialist, network_projection, recovery | tentative |
| TUN-PG-06 | **Rounder / Kulak — Securitate trio** — Rounder Red Fury (1762/1/3) + Kulak KHD/Disco (1761/1/5) + Securitate Paramedic (434/1/9) | 61/1 | 3; 3R | Securitate haris / core FT3 (TUN-FT-04); Red Fury, KHD/Eclipse and recovery. | specialist, hacking, recovery, combat_support | tentative |
| TUN-PG-07 | **Rounder / Securitate — Securitate trio** — Rounder HD/Trinity (1762/1/4) + Securitate HMG (434/1/2) + Securitate BSG/Repeater (434/1/5) | 55/1.5 | 3; 3R | Securitate haris / core FT3 (TUN-FT-05); HMG, Trinity HD and Repeater. | specialist, hacking, network_projection | tentative |
| TUN-PG-08 | **Tsyklon FTO — Securitate trio** — Tsyklon FTO Feuerbach/Pitcher (423/1/2) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 57/1 | 3; 3R | Securitate haris / core FT2 (TUN-FT-14); Long-range Feuerbach/Pitcher and matching escorts; external Engineer. | specialist, network_projection, recovery | tentative |
| TUN-PG-09 | **Vostok FTO — Securitate trio** — Vostok FTO Mk12 (1544/1/5) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 63/0 | 3; 3R | Securitate haris / core FT2 (TUN-FT-15); Mimetism(-6) gun with Repeater elsewhere in link; external Engineer. | specialist, network_projection, recovery | tentative |
| TUN-PG-10 | **Tsyklon FTO / Interventor / Kulak — Securitate 5-body Core** — Securitate BSG/Repeater (434/1/5) + Interventor BSG HD+ (407/1/3) + Tsyklon FTO Spitfire/Pitcher (423/1/1) + Kulak KHD/Disco (1761/1/5) + Securitate Paramedic (434/1/9) | 92/1.5 | 5; 5R | Securitate core FT3 (TUN-FT-18); Optional five-body Core: HD+, KHD/Eclipse, Spitfire/Pitcher and recovery; only FT3. | specialist, hacking, network_projection, recovery, combat_support | conditional |
| TUN-PG-11 | **Vostok FTO / Fiddler FTO / Cheerkiller — Spetskorp trio** — Vostok FTO Spitfire (1544/1/7) + Fiddler FTO Engineer/Drop Bears (1564/1/1) + Cheerkiller SMG SO (1541/1/4) | 77/1 | 3; 3R | Spetskorp haris / core FT2 (TUN-FT-27); Spitfire with Engineer and SO; matching escorts. | specialist, recovery | tentative |
| TUN-PG-12 | **Tsyklon FTO / Cheerkiller — Spetskorp trio** — Tsyklon FTO Spitfire/Pitcher (423/1/1) + Tsyklon FTO Feuerbach/Pitcher (423/1/2) + Cheerkiller SMG SO (1541/1/4) | 69/2 | 3; 3R | Spetskorp haris / core FT2 (TUN-FT-28); Twin Tsyklons supply FT2; dual Pitcher guns plus SO. | specialist, network_projection | tentative |
| TUN-PG-13 | **Hollow Man — Hollow Men Duo** — Hollow Man Spitfire (1092/1/4) + Hollow Man BSG SO (1092/1/8) | 50/1.5 | 2; 2R | Hollow Men duo FT2 (TUN-FT-30); Mobile Spitfire and cheap SO; repair externally. | specialist | tentative |
| TUN-PG-14 | **Kriza Borac / Hollow Man — Hollow Men trio** — Kriza Borac HMG (954/1/2) + Hollow Man HD/TinBot (1092/1/7) + Hollow Man BSG SO (1092/1/8) | 95/2 | 3; 3R | Hollow Men haris / core FT2 (TUN-FT-34); B5 HMG/BS Attack(-3), Firewall/HD and SO; native pair. | specialist, hacking | tentative |
| TUN-PG-15 | **Kriza Borac / Perseus / Hollow Man — Hollow Men trio** — Kriza Borac HMG (954/1/2) + Hollow Man BSG SO (1092/1/8) + Perseus Breaker Combi/Smoke (1101/1/3) | 99/1.5 | 3; 3R | Hollow Men haris / core FT2 (TUN-FT-35); HMG, smoke and SO; Hollow Man and Perseus match. | specialist, combat_support | tentative |
| TUN-PG-16 | **Stempler FTO / Hollow Man — Hollow Men trio** — Stempler FTO FO/Sensor/Repeater (408/1/3) + Hollow Man Spitfire (1092/1/4) + Hollow Man BSG SO (1092/1/8) | 67/1.5 | 3; 3R | Hollow Men haris / core FT2 (TUN-FT-36); Sensor/FO/Repeater and Spitfire with two matching HI. | specialist, network_projection, combat_support | tentative |
| TUN-PG-17 | **Hollow Man / Perseus — Hollow Men 4-body Core** — Hollow Man Spitfire (1092/1/4) + Hollow Man HD/TinBot (1092/1/7) + Hollow Man BSG SO (1092/1/8) + Perseus Breaker Combi/Smoke (1101/1/3) | 112/2 | 4; 4R | Hollow Men core FT4 (TUN-FT-39); Optional four-body Core: +1 BS, smoke, Firewall/HD and SO. | specialist, hacking, combat_support | conditional |
| TUN-PG-18 | **Kriza Borac — VATRA Duo** — Kriza Borac HMG (954/1/2) + Kriza Borac Mk12 (954/1/3) | 93/1.5 | 2; 2R | VATRA duo FT2 (TUN-FT-40); Two matching heavy guns; costly skew, no specialist. | — | tentative |
| TUN-PG-19 | **Anaconda / Kulak — VATRA Duo** — Anaconda AP Spitfire (300/1/1) + Kulak KHD/Disco (1761/1/5) | 79/1.5 | 2; 2R + 1TA | VATRA duo FT1 (TUN-FT-41); FT1 exception: Tactical Awareness AP TAG with KHD/Disco Eclipse; external Engineer. | specialist, hacking, combat_support | conditional |
| TUN-PG-20 | **Anaconda / Kulak — VATRA Duo** — Anaconda HMG (300/1/2) + Kulak CoC (1761/1/3) | 82/1.5 | 2; 2R + 1TA | VATRA duo FT1 (TUN-FT-42); FT1 exception: HMG TAG with Chain of Command; separate LT and external Engineer. | chain_of_command | conditional |
| TUN-PG-21 | **Kriza Borac / Kulak — VATRA Duo** — Kriza Borac HMG (954/1/2) + Kulak KHD/Disco (1761/1/5) | 65/1.5 | 2; 2R | VATRA duo FT1 (TUN-FT-43); FT1 exception: B5 HMG with KHD/Eclipse escort; cheaper than two Krizas. | specialist, hacking, combat_support | conditional |
| TUN-PG-22 | **Mobile Brigada / Authorized Bounty Hunter — Bounty Hunters trio** — Mobile Brigada HMG (382/1/2) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 62/1.5 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-48); BS13 HMG with cheap Regular matching pair; external recovery. | — | tentative |
| TUN-PG-23 | **Vostok FTO / Fiddler FTO / Stempler FTO — Nayemnik trio** — Vostok FTO Mk12 (1544/1/5) + Fiddler FTO Engineer/Drop Bears (1564/1/1) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 81/0 | 3; 3R | Nayemnik haris FT2 (TUN-FT-60); Mk12 gun, internal Engineer and FO/Sensor/Repeater. | specialist, network_projection, recovery, combat_support | tentative |
| TUN-PG-24 | **Tsyklon FTO / Fiddler FTO / Stempler FTO — Nayemnik trio** — Tsyklon FTO Feuerbach/Pitcher (423/1/2) + Fiddler FTO Engineer/Drop Bears (1564/1/1) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 75/1 | 3; 3R | Nayemnik haris FT2 (TUN-FT-61); Feuerbach/Pitcher with Engineer and Sensor/FO. | specialist, network_projection, recovery, combat_support | tentative |

## secondary gunfighter

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-SG-01 | **Cheerkiller MSV2 Shock MMR** — Cheerkiller MSV2 Shock MMR (1541/1/5) | 24/0 | 1; 1R | Solo / compound; Independent visor gun; normal Smoke support. | — | tentative |
| TUN-SG-02 | **Rounder MULTI MMR** — Rounder MULTI MMR (1762/1/2) | 24/0.5 | 1; 1R | Solo / compound; MSV1/Marksmanship NCO backup gun. | — | tentative |
| TUN-SG-03 | **Tsyklon Feuerbach/Pitcher** — Tsyklon Feuerbach/Pitcher (423/1/4) | 31/1 | 1; 1R | Solo / compound; Forward Deployment non-FTO, independent AP/DA pressure. | network_projection | tentative |
| TUN-SG-04 | **Sforza Viral/Holoprojector** — Sforza Viral/Holoprojector (198/1/1) | 26/0 | 1; 1R | Solo / compound; Independent Viral/adhesive threat; non-FTO forward deployment. | midfield_defense | tentative |
| TUN-SG-05 | **Zondnautica Spitfire/Smoke** — Zondnautica Spitfire/Smoke (1091/compound/1) | 25/1.5 | 1; 1R + 1Imp | Solo / compound; Fast gun and smoke; ZondMate included. **Review:** Selectable top-level compound option; no five-component selectable profile in current group importer. Do not substitute disabled component profiles. | combat_support | conditional |
| TUN-SG-06 | **Rounder / Securitate — Securitate trio** — Rounder MULTI MMR (1762/1/2) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 52/0.5 | 3; 3R | Securitate haris / core FT3 (TUN-FT-03); MSV1 Marksmanship/NCO marksman, Repeater and Paramedic. | specialist, network_projection, recovery | tentative |
| TUN-SG-07 | **Cheerkiller — Spetskorp Duo** — Cheerkiller MSV2 Shock MMR (1541/1/5) + Cheerkiller SMG SO (1541/1/4) | 38/0 | 2; 2R | Spetskorp duo FT2 (TUN-FT-19); Compact MSV2 gun plus SO; no SWC. | specialist | tentative |
| TUN-SG-08 | **Grenzer / Cheerkiller — Spetskorp trio** — Grenzer Red Fury (393/1/5) + Cheerkiller SMG SO (1541/1/4) + Cheerkiller LSG/Pulzar (1541/1/1) | 54/1 | 3; 3R | Spetskorp haris / core FT3 (TUN-FT-22); MSV1 Red Fury, SO and template guard. | specialist | tentative |
| TUN-SG-09 | **Switcher FTO / Cheerkiller — Spetskorp Duo** — Switcher FTO Thunderbolt (1848/1/2) + Cheerkiller SMG SO (1541/1/4) | 41/0 | 2; 2R + 1TA | Spetskorp duo FT2 (TUN-FT-23); Tactical Awareness Thunderbolt/E/M and specialist. | specialist | tentative |
| TUN-SG-10 | **Authorized Bounty Hunter — Bounty Hunters Duo** — Authorized Bounty Hunter Spitfire (49/1/4) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) | 33/1 | 2; 2R | Bounty Hunters duo FT2 (TUN-FT-44); Spitfire and Riotstopper; two Regular matching hunters. | — | tentative |
| TUN-SG-11 | **Motorized Bounty Hunter — Bounty Hunters Duo** — Motorized Bounty Hunter Red Fury (1565/1/3) + Motorized Bounty Hunter BSG/Riotstopper (1565/1/1) | 24/0.5 | 2; 2I + 2Imp | Bounty Hunters duo FT2 (TUN-FT-46); Fast Red Fury and Riotstopper; both Irregular. | — | tentative |
| TUN-SG-12 | **Sforza FTO / Authorized Bounty Hunter — Bounty Hunters trio** — Sforza FTO Viral/Adhesive (198/1/2) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 47/0 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-52); Viral/adhesive gun, NCO and cheap Regular escorts; ABH pair guarantees FT2. | — | tentative |
| TUN-SG-13 | **Sforza FTO — Bounty Hunters trio** — Sforza FTO Viral/Adhesive/Albedo (198/1/3) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 50/0 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-53); Albedo variant against MSV; ABH pair guarantees FT2. | — | tentative |

## aro

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-AR-01 | **Triggerman Neurocinetics MSR** — Triggerman Neurocinetics MSR (1855/1/4) | 47/1.5 | 1; 1R | Solo / compound; Dedicated reactive sniper; costly. | — | tentative |
| TUN-AR-02 | **Grenzer Marksmanship MSR** — Grenzer Marksmanship MSR (393/1/8) | 32/1.5 | 1; 1R | Solo / compound; MSV1 reactive lane; useful independently. | — | tentative |
| TUN-AR-03 | **Reaktion HMG Total Reaction** — Reaktion HMG Total Reaction (409/1/1) | 24/1 | 1; 1R | Solo / compound; Independent TR bot; Engineer/EVO support optional. | — | tentative |
| TUN-AR-04 | **Warcor Flash Pulse** — Warcor Flash Pulse (50/1/1) | 3/0 | 1; 1I | Solo / compound; 3-point Irregular ARO, no Regular Order. | — | tentative |
| TUN-AR-05 | **Spektr Hidden MULTI Sniper** — Spektr Hidden MULTI Sniper (402/1/3) | 32/1.5 | 1; 1R | Solo / compound; Hidden reactive angle; Regular Order unavailable while hidden. | assassin | tentative |
| TUN-AR-06 | **Securitate — Securitate trio** — Securitate Feuerbach (434/1/3) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 50/1 | 3; 3R | Securitate haris / core FT3 (TUN-FT-02); Feuerbach ARO/anti-armor and recovery. | specialist, network_projection, recovery | tentative |
| TUN-AR-07 | **Kulak — Securitate trio** — Kulak HRL (1761/1/1) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 48/1 | 3; 3R | Securitate haris / core FT3 (TUN-FT-06); HRL defense, Paramedic and Repeater. | specialist, network_projection, recovery | tentative |
| TUN-AR-08 | **Triggerman — Securitate trio** — Triggerman Neurocinetics MSR (1855/1/4) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 75/1.5 | 3; 3R | Securitate haris / core FT2 (TUN-FT-16); Neurocinetics ARO with cumulative +1SD; not active high-Burst gun. | specialist, network_projection, recovery | tentative |
| TUN-AR-09 | **Grenzer — Securitate trio** — Grenzer Marksmanship MSR (393/1/8) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 60/1.5 | 3; 3R | Securitate haris / core FT2 (TUN-FT-17); Marksmanship MSV1 sniper and medical recovery. | specialist, network_projection, recovery | tentative |
| TUN-AR-10 | **Grenzer — Spetskorp Duo** — Grenzer Marksmanship MSR (393/1/8) + Cheerkiller LSG/Pulzar (1541/1/1) | 44/1.5 | 2; 2R | Spetskorp duo FT2 (TUN-FT-20); Marksmanship sniper with cheap Pulzar guard. | — | tentative |
| TUN-AR-11 | **Grenzer / Cheerkiller — Spetskorp Duo** — Grenzer ML (393/1/4) + Cheerkiller SMG SO (1541/1/4) | 42/1.5 | 2; 2R | Spetskorp duo FT2 (TUN-FT-21); Missile ARO and cheap specialist. | specialist | tentative |
| TUN-AR-12 | **Switcher FTO / Grenzer — Spetskorp Duo** — Switcher FTO AP SMG FO (1848/1/3) + Grenzer Marksmanship MSR (393/1/8) | 52/1.5 | 2; 2R + 1TA | Spetskorp duo FT2 (TUN-FT-24); Tactical Awareness FO and sniper; E/M support. | specialist | tentative |
| TUN-AR-13 | **Grenzer / Switcher FTO / Cheerkiller — Spetskorp 4-body Core** — Grenzer Marksmanship MSR (393/1/8) + Cheerkiller LSG/Pulzar (1541/1/1) + Cheerkiller SMG SO (1541/1/4) + Switcher FTO AP SMG FO (1848/1/3) | 78/1.5 | 4; 4R + 1TA | Spetskorp core FT4 (TUN-FT-29); Optional four-body Core: FT4 sniper, Tactical Awareness FO and SO. | specialist | conditional |
| TUN-AR-14 | **Hollow Man — Hollow Men Duo** — Hollow Man ML (1092/1/3) + Hollow Man BSG SO (1092/1/8) | 49/1.5 | 2; 2R | Hollow Men duo FT2 (TUN-FT-31); Missile ARO and scoring HI. | specialist | tentative |
| TUN-AR-15 | **Grenzer / Hollow Man — Hollow Men trio** — Grenzer Marksmanship MSR (393/1/8) + Hollow Man HD/TinBot (1092/1/7) + Hollow Man BSG SO (1092/1/8) | 82/2 | 3; 3R | Hollow Men haris / core FT2 (TUN-FT-38); MSV1 sniper, Firewall/HD and SO; no internal Engineer. | specialist, hacking | tentative |
| TUN-AR-16 | **Authorized Bounty Hunter — Bounty Hunters Duo** — Authorized Bounty Hunter Sniper (49/1/3) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 31/0.5 | 2; 2R | Bounty Hunters duo FT2 (TUN-FT-45); Budget sniper and adhesive roadblock. | — | tentative |
| TUN-AR-17 | **Grenzer / Authorized Bounty Hunter / Motorized Bounty Hunter — Bounty Hunters trio** — Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Motorized Bounty Hunter BSG/Riotstopper (1565/1/1) + Grenzer Marksmanship MSR (393/1/8) | 52/1.5 | 3; 2R + 1I + 1Imp | Bounty Hunters haris FT3 (TUN-FT-47); Three matching identities; sniper and cheap guards, mixed order/movement. | — | tentative |
| TUN-AR-18 | **Triggerman — Bounty Hunters trio** — Triggerman Neurocinetics MSR (1855/1/4) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 71/1.5 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-55); Cheap matching escorts for expensive Neurocinetics ARO. | — | tentative |

## midfield defense

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-MD-01 | **Heckler Jammer/FastPanda** — Heckler Jammer/FastPanda (1095/1/1) | 23/0 | 1; 1R | Solo / compound; Forward denial and network; one-use camouflage. | network_projection | tentative |
| TUN-MD-02 | **Heckler BSG/E/Marat** — Heckler BSG/E/Marat (1095/1/2) | 20/0 | 1; 1R | Solo / compound; Template and anti-heavy trading. | assault_warband | tentative |
| TUN-MD-03 | **Switcher AP SMG FO/MadTraps** — Switcher AP SMG FO/MadTraps (1848/1/4) | 21/0 | 1; 1R + 1TA | Solo / compound; Non-FTO TA scoring and perimeter denial. | specialist | tentative |
| TUN-MD-04 | **Spektr Minelayer** — Spektr Minelayer (402/1/9) | 33/1 | 1; 1R | Solo / compound; Hidden/marker midfield mine package. | assassin | tentative |
| TUN-MD-05 | **Tsyklon Spitfire/Pitcher Minelayer** — Tsyklon Spitfire/Pitcher Minelayer (423/1/5) | 31/1 | 1; 1R | Solo / compound; Forward-deployed non-FTO gun and CrazyKoala; repair support. | secondary_gunfighter, network_projection | tentative |

## specialist

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-SP-01 | **Stempler FO/Sensor/Repeater TA** — Stempler FO/Sensor/Repeater TA (408/1/2) | 18/0 | 1; 1R + 1TA | Solo / compound; Independent mobile scoring and network; non-FTO. | network_projection, combat_support | tentative |
| TUN-SP-02 | **TAG-Treiber KHD** — TAG-Treiber KHD (1853/1/3) | 10/0 | 1; 1R | Solo / compound; Cheap scoring KHD; optional TAGCom with matching TAG. | hacking, combat_support | tentative |
| TUN-SP-03 | **Miranda E/Mitter SO** — Miranda E/Mitter SO (51/1/3) | 28/0 | 1; 1R | Solo / compound; Mimetism(-6) anti-heavy specialist and PARA Mine. | midfield_defense | tentative |
| TUN-SP-04 | **Spektr BSG FO** — Spektr BSG FO (402/1/7) | 29/0 | 1; 1R | Solo / compound; Hidden/infiltrating mission specialist. | assassin | tentative |
| TUN-SP-05 | **Zondnautica HD/Smoke** — Zondnautica HD/Smoke (1091/compound/3) | 23/0.5 | 1; 1R + 1Imp | Solo / compound; Fast hacker/scorer with smoke and ZondMate. **Review:** Selectable top-level compound option; no five-component selectable profile in current group importer. Do not substitute disabled component profiles. | combat_support | conditional |
| TUN-SP-06 | **Puppet Master + FO PuppetBot** — Puppet Master Counterintelligence (1098/1/1) + PuppetBot FO (1098/2/2) | 20/0 | 1; 1R | Package, not FT; Cheap remote objective footprint; PuppetBot has no Regular Order. **Review:** Exact group 2 profile IDs known; PuppetBot control relation, no-slot/no-order semantics and shared activation require backend integration review. | midfield_defense | conditional |
| TUN-SP-07 | **Puppet Master + FO and AP MMR PuppetBots** — Puppet Master Counterintelligence (1098/1/1) + PuppetBot FO (1098/2/2) + PuppetBot AP MMR (1098/2/3) | 34/0 | 1; 1R | Package, not FT; Scoring plus independent attack option; no extra Regular Orders. **Review:** Exact group 2 profile IDs known; PuppetBot control relation, no-slot/no-order semantics and shared activation require backend integration review. | midfield_defense, secondary_gunfighter | conditional |
| TUN-SP-08 | **Puppet Master + Red Fury and FO PuppetBots** — Puppet Master Counterintelligence (1098/1/1) + PuppetBot Red Fury (1098/2/1) + PuppetBot FO (1098/2/2) | 36/1.5 | 1; 1R | Package, not FT; Active attack plus scoring; no extra Regular Orders. **Review:** Exact group 2 profile IDs known; PuppetBot control relation, no-slot/no-order semantics and shared activation require backend integration review. | midfield_defense, secondary_gunfighter | conditional |
| TUN-SP-09 | **Jelena Kovač / Securitate — Securitate trio** — Jelena Kovač MULTI/Sensor SO (1550/1/2) + Securitate HMG (434/1/2) + Securitate Paramedic (434/1/9) | 57/1 | 3; 3R + 1TA | Securitate haris / core FT3 (TUN-FT-08); Tactical Awareness Sensor/SO plus HMG and Paramedic. | recovery, combat_support | tentative |
| TUN-SP-10 | **TAG-Treiber / Securitate — Securitate trio** — TAG-Treiber KHD (1853/1/3) + Securitate HMG (434/1/2) + Securitate BSG/Repeater (434/1/5) | 44/1 | 3; 3R | Securitate haris / core FT2 (TUN-FT-13); 10pt KHD/SO and TAGCom if supporting separate TAG; economical escort. | hacking, network_projection, combat_support | tentative |
| TUN-SP-11 | **Stempler FTO / Hollow Man — Hollow Men trio** — Stempler FTO FO/Sensor/Repeater (408/1/3) + Stempler FTO FO/Sensor/Repeater (408/1/3) + Hollow Man BSG SO (1092/1/8) | 55/0 | 3; 3R | Hollow Men haris / core FT2 (TUN-FT-37); Matching Stemplers plus mandatory Hollow Man SO; zero SWC. | network_projection, combat_support | tentative |
| TUN-SP-12 | **Miranda Ashcroft / Authorized Bounty Hunter — Bounty Hunters trio** — Miranda Ashcroft E/Mitter/PARA Mine (51/1/3) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 52/0 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-51); Mimetism(-6) E/Mitter SO, PARA Mine and cheap guards; ABH pair guarantees FT2. | — | tentative |
| TUN-SP-13 | **Perseus / Stempler FTO — Nayemnik Duo** — Perseus MULTI/Smoke (1101/1/2) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 51/0 | 2; 2R | Nayemnik duo FT2 (TUN-FT-58); MULTI/Smoke and network/sensor scoring. | network_projection, combat_support | tentative |
| TUN-SP-14 | **Perseus / Fiddler FTO / Stempler FTO — Nayemnik trio** — Perseus Breaker Combi/Smoke (1101/1/3) + Fiddler FTO Engineer/Drop Bears (1564/1/1) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 79/0 | 3; 3R | Nayemnik haris FT3 (TUN-FT-62); Matching smoke/assault, technical recovery and FO/Sensor team. | network_projection, recovery, combat_support | tentative |

## recovery

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-RE-01 | **Clockmaker Engineer** — Clockmaker Engineer (406/1/1) | 18/0 | 1; 1R | Solo / compound; WIP15 repair; direct access to REM/TAG/HI with STR. | — | tentative |
| TUN-RE-02 | **Daktari Doctor** — Daktari Doctor (405/1/1) | 14/0 | 1; 1R | Solo / compound; Recover eligible Wound-based infantry. | — | tentative |
| TUN-RE-03 | **Clockmaker Engineer + Zondbot** — Clockmaker Engineer (406/1/1) + Zondbot Servant (425/1/1) | 21/0 | 1; 1R | Package, not FT; Repair with a separately purchased Servant; verify backend recognition of Zondbot as zero-slot Servant. **Review:** Current importer servant slug allowlist does not include Zondbot; exact raw IDs known but attachment/slot handling requires integration. | — | conditional |
| TUN-RE-04 | **Daktari Doctor + Zondbot** — Daktari Doctor (405/1/1) + Zondbot Servant (425/1/1) | 17/0 | 1; 1R | Package, not FT; Medical reach with a separately purchased Servant; verify backend recognition of Zondbot. **Review:** Current importer servant slug allowlist does not include Zondbot; exact raw IDs known but attachment/slot handling requires integration. | — | conditional |
| TUN-RE-05 | **Fiddler FTO / Cheerkiller — Spetskorp Duo** — Fiddler FTO Engineer/Drop Bears (1564/1/1) + Cheerkiller MSV2 Shock MMR (1541/1/5) | 53/0 | 2; 2R | Spetskorp duo FT2 (TUN-FT-25); MSV2 gun and Engineer/Drop Bears; both Super-Jump. | specialist | tentative |
| TUN-RE-06 | **Fiddler FTO / Stempler FTO — Nayemnik Duo** — Fiddler FTO Engineer/Drop Bears (1564/1/1) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 46/0 | 2; 2R | Nayemnik duo FT2 (TUN-FT-57); Engineer plus repairable FO/Sensor/Repeater; compact mission team. | specialist, network_projection, combat_support | tentative |

## airborne

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-AD-01 | **Raoul Spector Combat Jump BSG** — Raoul Spector Combat Jump BSG (1069/1/1) | 33/0 | 1; 1I | Solo / compound; Irregular airborne assault/SO; not FTO; off-table order conditional. | assassin, specialist | tentative |
| TUN-AD-02 | **Meteor Combat Jump BSG** — Meteor Combat Jump BSG (411/1/2) | 19/0 | 1; 1R | Solo / compound; Airborne FO/Sensor/Repeater; order conditional off-table. | specialist, network_projection | tentative |

## assassin

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-AS-01 | **Spektr Hidden KHD** — Spektr Hidden KHD (402/1/6) | 30/0 | 1; 1R | Solo / compound; Infiltrating hidden cyber strike; order conditional. | hacking, specialist | tentative |
| TUN-AS-02 | **Spektr Hidden HD** — Spektr Hidden HD (402/1/8) | 32/0.5 | 1; 1R | Solo / compound; Hidden hacking angle and scoring. | hacking, specialist | tentative |

## hacking

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-HK-01 | **Mary Problems HD/KHD/Pitcher** — Mary Problems HD/KHD/Pitcher (1099/1/1) | 27/0.5 | 1; 1R | Solo / compound; Independent dual-device attacker with Oblivion +1B and Trinity AP. | network_projection, specialist | tentative |
| TUN-HK-02 | **Interventor HD+ BSG** — Interventor HD+ BSG (407/1/3) | 18/0.5 | 1; 1R | Solo / compound; Economical WIP15 White Noise/HD+. | specialist | tentative |
| TUN-HK-03 | **Interventor KHD/FastPanda** — Interventor KHD/FastPanda (407/1/7) | 18/0 | 1; 1R | Solo / compound; Trinity(-3), independent counter-hacking and projection. | network_projection, specialist | tentative |
| TUN-HK-04 | **Kulak KHD/Disco** — Kulak KHD/Disco (1761/1/5) | 20/0 | 1; 1R | Solo / compound; Carbonite and Eclipse; no HD+ White Noise. | combat_support, specialist | tentative |
| TUN-HK-05 | **Interventor — Securitate trio** — Interventor BSG HD+/FastPanda (407/1/4) + Interventor KHD/FastPanda (407/1/7) + Securitate BSG/Repeater (434/1/5) | 51/0.5 | 3; 3R | Securitate haris / core FT2 (TUN-FT-11); HD+ White Noise, Trinity(-3) KHD, FastPandas and native Repeater; Interventor pair. | specialist, network_projection, combat_support | tentative |
| TUN-HK-06 | **Interventor / Securitate — Securitate trio** — Interventor KHD/FastPanda (407/1/7) + Securitate HMG (434/1/2) + Securitate BSG/Repeater (434/1/5) | 52/1 | 3; 3R | Securitate haris / core FT2 (TUN-FT-12); HMG and Repeater-backed KHD; Securitate pair. | specialist, network_projection | tentative |
| TUN-HK-07 | **Hollow Man — Hollow Men trio** — Hollow Man MULTI/Pitcher (1092/1/2) + Hollow Man HD/TinBot (1092/1/7) + Hollow Man BSG SO (1092/1/8) | 76/0.5 | 3; 3R | Hollow Men haris / core FT3 (TUN-FT-32); Pitcher, HD/Firewall and SO; repair externally. | specialist, network_projection | tentative |
| TUN-HK-08 | **Mobile Brigada / Authorized Bounty Hunter — Bounty Hunters trio** — Mobile Brigada HD/TinBot (382/1/9) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 60/0.5 | 3; 3R | Bounty Hunters haris FT2 (TUN-FT-49); HD/Firewall(-6) with cheap guards. | specialist | tentative |

## network projection

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-NP-01 | **Spektr Deployable Repeater** — Spektr Deployable Repeater (402/1/4) | 28/0 | 1; 1R | Solo / compound; Infiltrating hidden network delivery. | midfield_defense, assassin | tentative |

## assault warband

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-AW-01 | **Zellenkrieger Pulzar/Smoke** — Zellenkrieger Pulzar/Smoke (1747/1/2) | 8/0 | 1; 1I + 1Imp | Solo / compound; Cheap Irregular smoke/CC trader. | — | tentative |
| TUN-AW-02 | **Denma Smoke/Chain Rifle** — Denma Smoke/Chain Rifle (1749/1/1) | 12/0 | 1; 1R + 1Imp | Solo / compound; Regular Impetuous smoke and CC threat. | — | tentative |
| TUN-AW-03 | **Motorized BH BSG/Riotstopper** — Motorized BH BSG/Riotstopper (1565/1/1) | 8/0 | 1; 1I + 1Imp | Solo / compound; Fast Irregular roadblock; no Regular Order. | midfield_defense | tentative |
| TUN-AW-04 | **Perseus Breaker Combi/Smoke** — Perseus Breaker Combi/Smoke (1101/1/3) | 33/0 | 1; 1R | Solo / compound; Independent Mimetism(-6) smoke/CC attack. | — | tentative |
| TUN-AW-05 | **Zondnautica BSG/Smoke** — Zondnautica BSG/Smoke (1091/compound/2) | 17/0 | 1; 1R + 1Imp | Solo / compound; Fast smoke, template and ZondMate package. **Review:** Selectable top-level compound option; no five-component selectable profile in current group importer. Do not substitute disabled component profiles. | combat_support | conditional |
| TUN-AW-06 | **Wolfgang — Securitate trio** — Wolfgang MULTI/E/M Grenades (1555/1/1) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 61/0 | 3; 3R | Securitate haris / core FT3 (TUN-FT-09); Durable assault, E/M and medical escort. | specialist, network_projection, recovery | tentative |
| TUN-AW-07 | **Perseus — Securitate trio** — Perseus MULTI/Smoke (1101/1/2) + Securitate BSG/Repeater (434/1/5) + Securitate Paramedic (434/1/9) | 62/0 | 3; 3R | Securitate haris / core FT3 (TUN-FT-10); Smoke, Mimetism(-6), Repeater and recovery. | specialist, network_projection, recovery, combat_support | tentative |
| TUN-AW-08 | **Raoul Spector FTO / Cheerkiller — Spetskorp trio** — Raoul Spector FTO MULTI/Drop Bears (1069/1/3) + Cheerkiller SMG SO (1541/1/4) + Cheerkiller LSG/Pulzar (1541/1/1) | 60/0 | 3; 3R | Spetskorp haris / core FT3 (TUN-FT-26); Mimetism(-6) assault/SO and cheap matching escorts. | specialist | tentative |
| TUN-AW-09 | **Perseus / Hollow Man — Hollow Men Duo** — Perseus Breaker Combi/Smoke (1101/1/3) + Hollow Man BSG SO (1092/1/8) | 54/0 | 2; 2R | Hollow Men duo FT2 (TUN-FT-33); Smoke/Mimetism(-6) assault and durable SO. | specialist, combat_support | tentative |
| TUN-AW-10 | **Denma Connolly / Authorized Bounty Hunter — Bounty Hunters trio** — Denma Connolly Smoke/Chain Rifle (1749/1/1) + Authorized Bounty Hunter Spitfire (49/1/4) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) | 45/1 | 3; 3R + 1Imp | Bounty Hunters haris FT2 (TUN-FT-50); Smoke/CC assault, Spitfire and Riotstopper; ABH pair. | combat_support | tentative |
| TUN-AW-11 | **Wolfgang / Authorized Bounty Hunter — Bounty Hunters trio** — Wolfgang MULTI/E/M Grenades (1555/1/1) + Authorized Bounty Hunter BSG/Riotstopper (49/1/2) + Authorized Bounty Hunter SMG/Akrylat (49/1/5) | 57/0 | 3; 3R | Bounty Hunters haris FT3 (TUN-FT-54); MULTI/E/M close assault with inexpensive matching hunters. | — | tentative |
| TUN-AW-12 | **Perseus / Fiddler FTO — Nayemnik Duo** — Perseus Breaker Combi/Smoke (1101/1/3) + Fiddler FTO Engineer/Drop Bears (1564/1/1) | 62/0 | 2; 2R | Nayemnik duo FT2 (TUN-FT-56); Smoke/Mimetism(-6) assault plus Engineer and D-Charges. | specialist, recovery, combat_support | tentative |
| TUN-AW-13 | **Raoul Spector FTO / Fiddler FTO / Stempler FTO — Nayemnik trio** — Raoul Spector FTO MULTI/Drop Bears (1069/1/3) + Fiddler FTO Engineer/Drop Bears (1564/1/1) + Stempler FTO FO/Sensor/Repeater (408/1/3) | 80/0 | 3; 3R | Nayemnik haris FT3 (TUN-FT-59); Mimetism(-6) assault, Engineer and FO/Sensor/Repeater; two native escorts. | specialist, network_projection, recovery, combat_support | tentative |

## indirect fire

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-IF-01 | **Vertigo Guided ML** — Vertigo Guided ML (410/1/1) | 16/1.5 | 1; 1R | Solo / compound; Select only if network/Spotlight and target plan justify. | — | tentative |

## combat support

| ID | Block / exact members (unit/group/option) | Pts/SWC | Slots; native Orders | Formation / purpose | Cross-listed roles | Status |
|---|---|---:|---|---|---|---|
| TUN-CS-01 | **Salyut EVO** — Salyut EVO (426/1/2) | 14/0.5 | 1; 1R | Solo / compound; Supportware for REMs; shares AVA with baggage bots. | hacking | tentative |
| TUN-CS-02 | **Stempler FO/Sensor/Repeater** — Stempler FO/Sensor/Repeater (408/1/1) | 15/0 | 1; 1R | Solo / compound; Budget independent Sensor and mission support. | specialist, network_projection | tentative |
| TUN-CS-03 | **Puppet Master Minelayer/Counterintelligence** — Puppet Master Minelayer/Counterintelligence (1098/1/2) | 13/0 | 1; 1R | Solo / compound; Command protection with mine; alternative to basic Master. | midfield_defense, cheerleaders | tentative |

## Conversion and validation

Exact profile keys are stored in the companion JSON. Review-only entries must not be auto-selected. All 62 curated Fireteam quotes matched November points/SWC. Existing app registry and raw importer need Tunguska integration; no local Python importer/tests executed.
