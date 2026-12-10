# SWC COST HEURISTIC RULES

## PURPOSE

Rules are listed by the machine-readable rule tag emitted in `swc_heuristic_rules_json`. Each line briefly explains the table pattern and how the code applies it. The implementation lives in `src/infinity_army_tools_python/cost_analysis.py`.

The heuristic uses broad categories instead of many one-off learned coefficients. When a row matches several categories, the highest applicable base weapon/package cost wins, then Minelayer, Irregular, and peripheral adjustments are applied.

This reformatted version keeps the rule tags machine-readable while making the rule intent easier to scan. It uses bullets and nested bullets only; no tables are used.

## EVALUATION FLOW

- **Step 1: zero-SWC overrides.** Operator options with a parent unit and synchronized peripheral rows can exit before weapon evaluation.

- **Step 2: TAG-specific rules.** TAGs run through their own high-priority overrides before normal weapon rules are inherited or prefixed.

- **Step 3: base weapon or package cost.** The highest applicable base weapon/package cost wins.

- **Step 4: Minelayer adjustment.** Minelayer can add a surcharge, be capped, or be suppressed by existing weapon/package SWC.

- **Step 5: discounts and replacements.** Irregular and REM-peripheral discounts are applied, then peripheral SWC can replace the controller SWC when the peripheral is higher.

## ANALYSIS

### SWC WEAPON COST

This section orders weapon costs from strongest SWC anchors to weakest conditional charges. It describes the current heuristic, not necessarily the final desired game-accurate rule set.

#### 1.5 SWC WEAPONS THAT ARE ALMOST NEVER LOWER INSIDE THE CURRENT HEURISTIC

  * Missile Launcher.
  * Hyper Rapid Magnetic Cannon.
  * Portable Autocannon.
  * Heavy Rocket Launcher.
  * Feuerbach.
  * MULTI Red Fury.
  * Red Fury [Continuous Damage] on non-HI profiles.

* **Explanation**
  * These are the generic non-sniper premium weapons.
  * They usually set the base SWC cost to 1.5.

#### 1.5 SWC WEAPONS WITH NARROW HIGH-COST CONTEXTS
  * Generic Good weapons on HI or VH:
    * Spitfire.
    * Viral Sniper Rifle.
  
* **Explanation**
  * The 1.5 cost usually comes from the weapon being attached to a stronger chassis, durability package, mobility package, visor package, or BS Attack modifier.
  * Red Fury is the most context-sensitive weapon in this group. It has a 1 SWC HI fallback, but several HI/VH upgrade contexts raise it to 1.5.
  * Spitfire is also context-sensitive. It can be 1 SWC on basic or Hidden-only profiles, but selected upgrade packages raise it to 1.5.

#### 1.5 SWC WEAPONS THAT COMMONLY FALL TO 1 SWC BY CONTEXT

  * Heavy Machine Gun.
  * MULTI Heavy Machine Gun.
  * MULTI Sniper Rifle.
  * Plasma Sniper Rifle.
  * Spitfire with HI/VH or Mobile, or with both Hidden and Deployed or certain other conditions
  * Viral Sniper Rifle on HI

* **Explanation**
  * Heavy Machine Gun and MULTI Heavy Machine Gun are 1.5 SWC by default outside low-SWC context.
  * Heavy Machine Gun types drop to 1 SWC when the profile has exactly 1 VITA/STR and a low-SWC contexts
  * MULTI Sniper Rifle and Plasma Sniper Rifle are 1.5 SWC outside Line LI/REM context.
  * The 1.5 cost usually comes from the weapon being attached to a stronger chassis, durability package, mobility package, visor package, or BS Attack modifier or hidden+deployed..

#### 1 SWC MID-TIER WEAPON ANCHORS

  * Generic Good weapons when no higher context applies:
    * Red Fury on HI
    * Spitfire on basic types
    * Katyusha MRL.
    * Uragan MRL.
    * Viral Sniper Rifle.
    * K1 Sniper Rifle
    * AP Thunderbolt [+2B]
    * Some T2 Sniper Rifle

    * Heavy Machine Gun in low-SWC HMG context.
    * MULTI Heavy Machine Gun in low-SWC HMG context.

    * AP+T2 Sniper Rifle on Line Troop basic types.
    * MULTI Sniper Rifle on LI Line Troops or REM Line Troops.
    * Plasma Sniper Rifle on LI Line Troops or REM Line Troops.

    * LI Grenade Launcher on Low-cost Line Troops.

* **Explanation**
  * These are the main 1 SWC weapon anchors.
  * They generally represent weapons that are valuable enough to cost SWC, but not strong enough to be default 1.5 SWC weapons in every context.
  * Good weapons are strongly affected by chassis
  * Sniper Rifle pricing is split by exact weapon name and chassis context.
  * Grenade Launcher pricing is narrow, the 1 SWC version applies only to low-cost LI profiles that are also Line Troops.

#### 0.5 SWC LOW-TIER OR CONDITIONAL WEAPON CHARGES

  * MULTI/K1/Shock AP Marksman Rifle on some conditions
  * Any Sniper Rifle type that is not MULTI, Plasma, Viral, K1, or T2.
  * T2 Sniper Rifle on some conditions
  * Sepsitor Plus.
  
  * Light Rocket Launcher with No Wound Incapacitation and Mimetism [-3].
  * Hidden T2 Thunderbolt/MULTI Marksman Rifle
  * T2 Thunderbolt, All Marksman Rifle, Light Rocket Launcher, Plasma Rifle, Grenade Launcher and Marksmanship or LI/Cheap units
  * Hidden Borderline weapons on LI when the free hidden-borderline rule does not apply.

* **Explanation**
  * These are usually conditional 0.5 SWC charges, not broad weapon-name taxes.
  * REM Good weapons are discounted to 0.5 SWC only on fragile REM chassis with ARM 0 or ARM 1.
  * Borderline weapons usually require another condition before they become 0.5 SWC.
  * Common charging conditions for Borderline weapons include Hidden, Marksmanship, MSV2 plus Mimetism [-3], or No Wound Incapacitation plus Mimetism [-3].

#### WEAPONS AND UTILITIES THAT ARE NOT AUTOMATICALLY CHARGED

* **Applicable weapons and utilities**

  * Borderline weapons by themselves:
    * MULTI Marksman Rifle.
    * K1 Marksman Rifle.
    * Viral Marksman Rifle.
    * AP Marksman Rifle.
    * T2 Marksman Rifle.
    * Shock Thunderbolt [+1B].
    * T2 Thunderbolt.
    * Light Rocket Launcher.
    * Plasma Rifle.
    * Grenade Launcher.
  * Deployable Repeater.
  * E/M Mine.
  * PARA Mine.
  * Viral Mine.
  * CrazyKoala.
  * Dazer.
  * MadTraps.
  * Deployable Cover.
  * Mine Dispenser.
  * Smoke Grenades.
  * Smoke Grenade Launcher.
  * Eclipse Grenades.
  * Eclipse Grenade Launcher.
  * Discoballer.
  * Any weapon not named by a specific weapon, package, Minelayer, TAG, Irregular, or peripheral rule.

* **Explanation**

  * These weapons and utilities can matter through package logic, but they are not broad standalone SWC charges in the current heuristic.
  * Deployable Repeater is listed as a Non-Standard Deployable and can affect Minelayer or hacking-package behavior, but Deployable Repeater alone does not create SWC.
  * Borderline weapons are intentionally weak anchors. They usually need another condition before they become 0.5 SWC.


### SWC EQUIPMENT OR SKILLS COST

- **Hacking Device / Hacking Device Plus / EVO Hacking Device:** usually creates a 0.5 SWC package, unless suppressed by Good/Premium weapons or handled through Minelayer-specific logic.

- **Hacking Device + Minelayer:** remains total 0.5 SWC. It is intentionally not treated as 0.5 for hacking plus another 0.5 for Minelayer.

- **Killer Hacking Device:** is **not** broadly charged. It is charged only when paired with UPGRADE: Oblivion or UPGRADE: Spotlight and Deployable Repeater.

- **Minelayer:** can add SWC through deployed, impersonation, irregular-mobile, infiltration-specialist, or HI/mobile/hidden/specialist deployed packages. It can also be suppressed when a Good/Premium weapon already accounts for SWC.

- **Impersonation:** IMP-2 is a 0.5 package. Impersonation with Monofilament CC Weapon is 1 SWC unless the Minelayer Impersonation package takes over.

- **Hidden, Deployed, and Mobile:** these are not universal costs by themselves. They increase SWC only when paired with specific weapons or packages, such as Spitfire, Borderline weapons, Minelayer, or TAG overrides.

- **Mimetism and MSV:** usually matter as package modifiers, such as Marksman Rifle + MSV2 + Mimetism [-3], Light Rocket Launcher + NWI + Mimetism [-3], Viral Sniper + MSV, or Red Fury HI + Tactical Awareness + MSV.

### SWC CHASSIS COSTS

- **TAGs:** use early overrides and frequently set 1.5 or 2 SWC before normal weapon logic. TAG chassis can raise HRMC, HMG, MULTI HMG Lieutenant, premium weapons, and mid-tier weapon packages.

- **HI and VH:** push Good weapons toward 1.5 SWC. Red Fury on HI has a 1 SWC fallback but rises to 1.5 with the higher-cost Red Fury contexts.

- **REM:** receives special Good-weapon thresholds. ARM 0-1 REM Good weapons are 0.5, while ARM 2+ or unknown ARM REM Good weapons are 1.0. REM peripherals can also receive a heavy-weapon discount.

- **Basic types:** LI, MI, SK, WB, and REM lower or gate several weapon rules, especially Spitfire, HMG, and sniper contexts.

- **Line Troops / Line REM / Line LI:** reduce MULTI/Plasma Sniper Rifle to 1.0 in Line LI/REM context and support low-SWC HMG context. Line Troops also upgrade the low-cost LI Grenade Launcher rule from 0.5 to 1.0.

- **Cheap units:** point cost matters in a few rules. Hidden Borderline weapon can be free at 20 points or less, and LI non-Smoke Grenade Launcher has a low-cost threshold at 21 points or less.

- **Zero-cost chassis/row contexts:** operator rows with a parent unit and synchronized peripheral rows can be forced to 0 SWC before normal evaluation.

### SWC: COMBINATION COSTS

- **Missile Launcher + Minelayer + Hidden:** raises the base to at least 2 SWC.
- **Impersonation + Minelayer:** creates a 1.5 SWC Minelayer package.
- **Minelayer + Deployed / Infiltration Specialist / Irregular Mobile / HI Mobile Hidden Specialist:** creates or contributes to 0.5 SWC surcharges depending on caps and suppressions.

- **TAG + Hidden/Camouflage:** creates a 2 SWC TAG package before normal weapon logic.
- **TAG + ARM 8+ HRMC:** creates a 2 SWC TAG package.
- **TAG + ARM 8+ MULTI HMG + Lieutenant:** creates a 2 SWC TAG package.

- **Spitfire + Mobile or Hidden+Deployed:** creates a 1.5 SWC Spitfire package.
- **Red Fury + HI/VH upgrade context:** rises to 1.5 with Tactical Awareness + MSV, Continuous Damage, 3+ VITA/STR, or Mobile + BS Attack SWC modifier.
- **Viral Sniper Rifle + MSV:** creates a 1.5 SWC sniper package.
- **Marksman Rifle + MSV2 + Mimetism [-3]:** creates a 0.5 SWC package.
- **Light Rocket Launcher + NWI + Mimetism [-3]:** creates a 0.5 SWC package.
- **Borderline weapon + Marksmanship:** creates a 0.5 SWC package.

- **Killer Hacking Device + Oblivion/Spotlight + Deployable Repeater:** creates a 0.5 SWC package.
- **Chain of Command + SymbioMate:** creates a 0.5 SWC package.
- **PT: Mirrorball:** creates a 0.5 SWC package.


### SWC: COMBINATION REBATES

- **Line LI/REM + MULTI or Plasma Sniper Rifle:** reduces the sniper result from 1.5 to 1.0.

- **HMG + low-SWC context:** reduces HMG from 1.5 to 1.0 when the unit has exactly 1 VITA/STR and is Total Reaction REM, Garrison Troops, LI, or Line REM.

- **REM + Good weapon + ARM 0-1:** reduces generic Good weapon cost to 0.5 instead of 1.0.

- **Hidden Borderline weapon + low points:** can be free at 20 points or less, and Hidden T2 Marksman Rifle is also treated as free by the hidden Borderline rule.

- **Hacking Device + Minelayer:** prevents additive charging; the combined package remains total 0.5.

- **Minelayer + Good/Premium weapon already priced:** suppresses extra Minelayer surcharge through `minelayer_weapon_swc_only`.

- **Irregular + eligible positive weapon or Minelayer SWC:** can reduce SWC by 0.5 after base weapon/package costs, with explicit exceptions and clamps.

- **REM peripheral + HMG:** subtracts 0.5 from the peripheral weapon cost.
- **Synchronized peripheral row:** can force the row to 0 SWC through the zero-SWC override.
- **Operator row with parent unit:** can force the row to 0 SWC through the zero-SWC override.

## SHARED CATEGORIES

### WEAPON CATEGORIES

- **Generic premium weapons:** Missile Launcher, Hyper Rapid Magnetic Cannon, Portable Autocannon, Heavy Rocket Launcher, Feuerbach, MULTI Red Fury, and non-HI Red Fury [Continuous Damage].
  - **Implementation:** `_premium_weapon_swc` and `_has_premium_weapon_category` test non-sniper premium weapon names before generic good-weapon handling; MULTI/Plasma Sniper Rifles are routed through contextual sniper rules.

- **Good weapons:** Red Fury, Spitfire, Katyusha MRL, Uragan MRL, and Viral Sniper Rifle.
  - **Implementation:** `_has_good_weapon` excludes MULTI/Plasma Snipers so those go through premium sniper handling.

- **Ok weapons:** Sepsitor Plus, AP Thunderbolt [+2B], and Ok Sniper Rifles.
  - **Implementation:** `_premium_weapon_swc` and `_sniper_weapon_rule` emit the specific half/one SWC rule tags.

- **Ok Sniper Rifles:** Sniper Rifle types that are not MULTI, Plasma, Viral, K1, or T2.
  - **Implementation:** `_has_ok_sniper_rifle` filters the excluded sniper variants before `ok_sniper_rifle_0_5`.

- **Borderline weapons:** MULTI, K1, Viral, AP, or T2 Marksman Rifle; Shock Thunderbolt [+1B]; T2 Thunderbolt; Light Rocket Launcher; Plasma Rifle; Grenade Launcher.
  - **Implementation:** `_has_borderline_weapon` feeds the half-SWC package checks.

### DEPLOYABLES, VISIBILITY, AND MOVEMENT

- **Non-Standard Deployables:** E/M Mine, PARA Mine, Viral Mine, Deployable Repeater, CrazyKoala, Dazer, and MadTraps.
  - **Implementation:** `_has_non_standard_deployable` changes Minelayer surcharge handling.

- **Deployed:** Infiltration or Forward Deployment.
  - **Implementation:** `_has_deployed` checks the row traits.

- **Hidden:** Camouflage or Hidden Deployment.
  - **Implementation:** `_has_hidden` checks the row traits.

- **Mobile:** Forward Deployment [+8 in], Combat Jump, Super-Jump, Tactical Awareness, or NCO.
  - **Implementation:** `_has_mobile` uses `_has_forward_deployment(row, inches=8)`, not +4 in.

- **Vision Control:** Smoke Grenades, Smoke Grenade Launcher, Eclipse Grenades, Eclipse Grenade Launcher, or Discoballer.
  - **Implementation:** `_has_vision_control` supports category columns and SWC packages; MSV checks use `_has_msv(row, level=None)`.

- **Mimetism:** Mimetism [-3] or Mimetism [-6].
  - **Implementation:** `_has_mimetism(row, modifier=None)` supports generic and exact-modifier package checks.

### ROLES AND CHASSIS CATEGORIES

- **Specialist:** Forward Observer, Specialist Operative, or the exported specialist flag where profile context requires it.
  - **Implementation:** `_has_specialist` feeds Minelayer and package rules.

- **High Martial Arts:** Martial Arts Level 3, Level 4, or Level 5.
  - **Implementation:** `_has_high_martial_arts` is used by package checks; the current charged rule is MA5 with Camo/FTO.

- **Basic types:** LI, MI, SK, WB, or REM.
  - **Implementation:** `_is_basic_type` and `_is_line_basic_type` gate Spitfire/HMG/sniper contexts.

- **Premium types:** TAG, VH, or HI.
  - **Implementation:** `_good_weapon_swc`, `_spitfire_weapon_swc`, and TAG overrides use this category for higher weapon costs.

## RULE REFERENCE

### TAG RULES

- `tag_hidden_camo_2_0`
  - **Result:** 2 SWC.
  - **Pattern:** TAG with Camouflage or Hidden Deployment.
  - **Implementation:** `_tag_weapon_swc` returns this before normal weapon rules.

- `tag_hrmc_2_0`
  - **Result:** 2 SWC.
  - **Pattern:** TAG with Hyper Rapid Magnetic Cannon and ARM 8 or higher.
  - **Implementation:** `_tag_weapon_swc` checks HRMC plus `arm >= 8` before generic premium weapons.

- `tag_generic_premium_weapon_1_5`
  - **Result:** 1.5 SWC.
  - **Pattern:** TAG with a generic premium weapon after TAG-specific overrides, including lower-ARM HRMC.
  - **Implementation:** `_tag_weapon_swc` applies this when no higher TAG rule matched.

- `tag_hmg_premium_context_1_5`
  - **Result:** 1.5 SWC.
  - **Pattern:** TAG with any Heavy Machine Gun type when no higher TAG override applies, including non-Lieutenant TAG MULTI HMG with ARM 8 or higher.
  - **Implementation:** `_tag_weapon_swc` handles TAG HMG before normal HMG context rules.

- `tag_multi_hmg_arm_8_plus_lieutenant_2_0`
  - **Result:** 2 SWC.
  - **Pattern:** TAG with MULTI Heavy Machine Gun, ARM 8 or higher, and Lieutenant.
  - **Implementation:** `_tag_weapon_swc` checks `_has_multi_hmg`, `arm >= 8`, and `_has_trait(row, "Lieutenant")`.

- `tag_mid_tier_weapon_1_0`
  - **Result:** 1 SWC.
  - **Pattern:** TAG with MMR, TB, Mk12, or non-MULTI Red Fury; Heavy Rocket Launcher is handled earlier as Premium.
  - **Implementation:** `_tag_weapon_swc` returns this for TAG mid-tier weapons.

- `tag_<weapon_rule>`
  - **Result:** inherited.
  - **Pattern:** TAG weapon-rule tags use the normal weapon tag with a `tag_` prefix when a lower TAG-specific override does not apply.
  - **Implementation:** `_tag_weapon_swc` prefixes inherited rule tags.

### WEAPON RULES

- **Premium and Good weapons:**
  - `generic_premium_weapon_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Generic, non-sniper premium weapons.
    - **Implementation:** `_premium_weapon_swc` returns this for Missile Launcher, HRMC, Portable Autocannon, Heavy Rocket Launcher, Feuerbach, MULTI Red Fury, or non-HI Red Fury [Continuous Damage].

  - `good_weapon_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Good weapons when no higher category applies.
    - **Implementation:** `_good_weapon_swc` returns this for non-REM, non-HI/VH good weapons.

  - `good_weapon_rem_arm_0_1_0_5`
    - **Result:** 0.5 SWC.
    - **Pattern:** Generic Good weapon on REM with ARM 0 or ARM 1.
    - **Implementation:** `_rem_good_weapon_swc` centralizes REM Good weapon thresholds and returns this for ARM <= 1.

  - `good_weapon_rem_arm_2_plus_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Generic Good weapon on REM with ARM 2 or higher, or unknown ARM.
    - **Implementation:** `_rem_good_weapon_swc` centralizes REM Good weapon thresholds and returns this for REM good weapons that are not ARM 0-1.
    
  - `good_weapon_hi_vh_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Generic Good weapon on HI or VH.
    - **Implementation:** `_good_weapon_swc` applies this after Red Fury-specific HI/VH rules.

- **Red Fury:**
  - `red_fury_hi_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Red Fury on HI without a higher Red Fury HI package.
    - **Implementation:** `_good_weapon_swc` sets this base for HI Red Fury.

  - `red_fury_hi_tacware_msv_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Red Fury on HI with Tactical Awareness/TacAware and any Multispectral Visor.
    - **Implementation:** `_red_fury_hi_vh_upgrade_rule` checks `_has_tacware` and `_has_msv`.

  - `red_fury_continuous_damage_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Red Fury on HI when the Red Fury has Continuous Damage.
    - **Implementation:** `_red_fury_hi_vh_upgrade_rule` checks `_has_red_fury_continuous_damage`.

  - `red_fury_hi_vita_3_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Red Fury on HI with 3 or more VITA/STR.
    - **Implementation:** `_red_fury_hi_vh_upgrade_rule` checks `w >= 3`.

  - `red_fury_hi_vh_bs_attack_mobile_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Red Fury on HI or VH with Mobile and BS Attack [+1SD] or BS Attack [Continuous Damage].
    - **Implementation:** `_red_fury_hi_vh_upgrade_rule` checks `_has_mobile` and `_has_bs_attack_swc_modifier`.

- **Heavy Machine Gun:**
  - `hmg_premium_context_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Any Heavy Machine Gun type outside low-SWC HMG context.
    - **Implementation:** `_premium_weapon_swc` emits this when `_is_low_swc_hmg_context` is false.

  - `hmg_low_swc_context_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Any Heavy Machine Gun type on exactly 1 VITA/STR and a low context: Total Reaction REM, Garrison Troops, LI, or Line REM.
    - **Implementation:** `_is_low_swc_hmg_context` requires `w == 1` plus the context check.

- **Sniper rifles:**
  - `sniper_line_good_weapon_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** AP+T2 Sniper Rifle on a Line Troop basic type.
    - **Implementation:** `_sniper_weapon_rule` checks `_has_weapon_with_all("AP", "T2", "Sniper Rifle")` and `_is_line_basic_type`.

  - `multi_plasma_sniper_rifle_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** MULTI Sniper Rifle or Plasma Sniper Rifle outside Line Troop LI/REM context.
    - **Implementation:** `_multi_or_plasma_sniper_swc` returns this before T2/ok-sniper handling, and Irregular does not discount it.

  - `multi_plasma_sniper_rifle_line_li_rem_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** MULTI Sniper Rifle or Plasma Sniper Rifle on LI Line Troops or REM Line Troops.
    - **Implementation:** `_multi_or_plasma_sniper_swc` checks `_is_line_li_or_rem`.

  - `k1_sniper_rifle_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** K1 Sniper Rifle.
    - **Implementation:** `_sniper_weapon_rule` returns this for all K1 Sniper Rifle rows.

  - `ok_sniper_rifle_0_5`
    - **Result:** 0.5 SWC.
    - **Pattern:** Ok Sniper Rifle.
    - **Implementation:** `_sniper_weapon_rule` returns this for `_has_ok_sniper_rifle`.

  - `t2_sniper_rifle_arm_3_plus_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** T2 Sniper Rifle on ARM 3 or higher.
    - **Implementation:** `_t2_sniper_swc` checks `_has_t2_sniper_rifle` and `arm >= 3`.

  - `t2_sniper_rifle_arm_0_2_li_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** T2 Sniper Rifle on LI with ARM 0 to ARM 2, or unknown ARM.
    - **Implementation:** `_t2_sniper_swc` checks LI before the lower-ARM half-SWC rule.

  - `t2_sniper_rifle_arm_0_2_0_5`
    - **Result:** 0.5 SWC.
    - **Pattern:** T2 Sniper Rifle on ARM 0 to ARM 2, or unknown ARM.
    - **Implementation:** `_t2_sniper_swc` returns this for lower ARM T2 sniper rows.

  - `viral_sniper_msv_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Viral Sniper Rifle with any Multispectral Visor.
    - **Implementation:** `_sniper_weapon_rule` checks Viral Sniper and `_has_msv`.

- **Other weapon-specific rules:**
  - `ok_weapon_0_5`
    - **Result:** 0.5 SWC.
    - **Pattern:** Ok weapon such as Sepsitor Plus.
    - **Implementation:** `_premium_weapon_swc` checks ok weapon phrases after higher weapon rules.

  - `ap_thunderbolt_plus_2b_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** AP Thunderbolt [+2B].
    - **Implementation:** `_premium_weapon_swc` calls `_has_ap_thunderbolt_plus_2b`.

  - `li_grenade_launcher_low_cost_0_5`
    - **Result:** 0.5 SWC.
    - **Pattern:** LI with non-Smoke Grenade Launcher and points cost of 21 or less.
    - **Implementation:** `_is_li_low_cost_grenade_launcher` gates this and other LI GL totals.

  - `li_grenade_launcher_line_troops_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Low-cost LI Grenade Launcher on Line Troops.
    - **Implementation:** `_premium_weapon_swc` upgrades the LI GL rule when category is Line Troops.

  - `rem_total_reaction_plasma_rifle_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** REM with Total Reaction and Plasma Rifle.
    - **Implementation:** `_premium_weapon_swc` checks REM type, Total Reaction trait, and Plasma Rifle.

- **Spitfire:**
  - `spitfire_mobile_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Any Spitfire type with a Mobile trait.
    - **Implementation:** `_spitfire_weapon_swc` checks `_has_mobile`.

  - `spitfire_hidden_deployed_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Any Spitfire type with both Hidden and Deployed traits.
    - **Implementation:** `_spitfire_weapon_swc` checks Hidden first, then Deployed.

  - `spitfire_hidden_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Any Spitfire type with a Hidden trait and no Deployed trait.
    - **Implementation:** `_spitfire_weapon_swc` returns this for Hidden-only Spitfire.

  - `spitfire_basic_type_1_0`
    - **Result:** 1 SWC.
    - **Pattern:** Any Spitfire type on LI, MI, SK, WB, or REM.
    - **Implementation:** `_spitfire_weapon_swc` checks `_is_basic_type`.

  - `spitfire_basic_upgrade_1_5`
    - **Result:** 1.5 SWC.
    - **Pattern:** Basic-type Spitfire with Warhorse+Marksmanship, AI Moto, 3+ VITA/STR, or Warhorse+MSV2.
    - **Implementation:** `_has_spitfire_basic_upgrade_package` raises the basic-type Spitfire total.

### PACKAGE AND OVERRIDE RULES

- `standard_or_evo_hacking_device_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Hacking Device, Hacking Device Plus, or EVO Hacking Device, unless the unit has a Good/Premium weapon or Minelayer.
  - **Implementation:** `swc_cost_heuristic` checks `_has_standard_hacking_device`, `_has_minelayer`, and `_has_hacking_device_or_plus`.

- `hacking_device_minelayer_0_5`
  - **Result:** total 0.5 SWC.
  - **Pattern:** Hacking Device or Hacking Device Plus with Minelayer.
  - **Implementation:** `_minelayer_swc_surcharge` plus the inline hacking-device branch prevent additive Minelayer charging.

- `impersonation_imp2_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Impersonation [IMP-2].
  - **Implementation:** `_half_swc_package` checks the exact IMP-2 trait.

- `khd_upgrade_deployable_repeater_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Killer Hacking Device with UPGRADE: Oblivion or UPGRADE: Spotlight and Deployable Repeater.
  - **Implementation:** `_has_khd_upgrade_deployable_repeater_package` checks KHD, the upgrade set, and Deployable Repeater.

- `marksman_rifle_msv2_mim3_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** MULTI, K1, or Shock AP Marksman Rifle with MSV2 and Mimetism [-3].
  - **Implementation:** `_half_swc_package` checks `_has_marksman_msv2_mim3_package`, which uses `_has_msv(row, level=2)` and `_has_mimetism(row, "-3")`.

- `light_rocket_launcher_nwi_mim3_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Light Rocket Launcher with No Wound Incapacitation and Mimetism [-3].
  - **Implementation:** `_half_swc_package` checks `_has_light_rocket_launcher_nwi_mim3`.

- `hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Hidden T2 Thunderbolt, or Hidden MULTI Marksman Rifle with a non-Smoke Grenade Launcher.
  - **Implementation:** `_has_hidden_t2_thunderbolt_or_multi_marksman_grenade_launcher` caps the base package at 0.5.

- `borderline_weapon_hidden_free_0_0`
  - **Result:** 0 SWC.
  - **Pattern:** Hidden Borderline weapon on a unit of 20 points or less, or Hidden T2 Marksman Rifle.
  - **Implementation:** `_half_swc_package` records a free hidden Borderline package.

- `borderline_weapon_hidden_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Hidden Borderline weapon on LI when the free hidden Borderline rule does not apply.
  - **Implementation:** `_half_swc_package` checks LI plus Hidden Borderline.

- `borderline_weapon_marksmanship_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Borderline weapon with Marksmanship.
  - **Implementation:** `_half_swc_package` checks `_has_borderline_weapon` and Marksmanship.

- `martial_arts_l5_camouflage_or_fto_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Martial Arts Level 5 with Camouflage, or Martial Arts Level 5 on an FTO option.
  - **Implementation:** `_half_swc_package` checks `_has_martial_arts_l5_camouflage_or_fto`.

- `chain_of_command_symbiomate_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Chain of Command and SymbioMate.
  - **Implementation:** `_half_swc_package` checks both traits.

- `pt_mirrorball_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** PT: Mirrorball.
  - **Implementation:** `_half_swc_package` checks the equipment/skill phrase.

- `impersonation_monofilament_cc_weapon_1_0`
  - **Result:** 1 SWC.
  - **Pattern:** Impersonation with Monofilament CC Weapon, unless Minelayer Impersonation applies.
  - **Implementation:** `_half_swc_package` skips this when `_has_minelayer` is true.

- `missile_launcher_minelayer_hidden_2_0`
  - **Result:** 2 SWC.
  - **Pattern:** Missile Launcher with Minelayer and Hidden.
  - **Implementation:** `swc_cost_heuristic` raises `base_swc` to at least 2.0.

### MINELAYER RULES

- `minelayer_impersonation_1_5`
  - **Result:** 1.5 SWC.
  - **Pattern:** Impersonation and Minelayer.
  - **Implementation:** `_minelayer_swc_surcharge` returns `MinelayerSWCResult` with the higher impersonation Minelayer surcharge.

- `minelayer_deployed_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Deployed and Minelayer, unless a suppressing package applies.
  - **Implementation:** `_minelayer_swc_surcharge` checks Deployed, current weapon rules, Hacking Device Minelayer, and non-standard deployables; with low-cost LI Grenade Launcher the total is capped at 1 SWC.

- `hi_mobile_hidden_specialist_minelayer_deployed_surcharge_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** HI with Mobile, Hidden, Specialist, and deployed Minelayer.
  - **Implementation:** `_minelayer_swc_surcharge` returns this corrected surcharge tag in `MinelayerSWCResult`.

- `irregular_minelayer_mobile_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Irregular Minelayer with Mobile trait.
  - **Implementation:** `_minelayer_swc_surcharge` can stack this with `minelayer_deployed_0_5` to total 1 SWC.

- `minelayer_infiltration_specialist_0_5`
  - **Result:** 0.5 SWC.
  - **Pattern:** Infiltration, Minelayer, and Specialist.
  - **Implementation:** `_minelayer_swc_surcharge` records the package but keeps deployed plus infiltration specialist at a 0.5 total surcharge.

- `minelayer_weapon_swc_only`
  - **Result:** 0 SWC.
  - **Pattern:** Minelayer surcharge is not added when the unit already has a Good or Premium weapon.
  - **Implementation:** `_minelayer_swc_surcharge` returns zero surcharge with this trace tag and marks the result suppressed/capped.

### OTHER VARIABLES AND TRACE RULES

- `irregular_positive_weapon_or_minelayer_swc_minus_0_5`
  - **Result:** -0.5 SWC.
  - **Pattern:** Irregular unit with eligible positive Ok/Premium weapon SWC.
  - **Implementation:** `swc_cost_heuristic` applies this after weapon/package costs; generic premium rules do not discount, AP Sniper clamps at 0.5, and T2 Sniper only discounts if the result would actually be lower.

- `rem_peripheral_heavy_weapon_minus_0_5`
  - **Result:** -0.5 SWC.
  - **Pattern:** REM Peripheral with any Heavy Machine Gun type.
  - **Implementation:** `swc_cost_heuristic` subtracts 0.5 from that peripheral weapon cost.

- `operator_with_parent_unit_0_0`
  - **Result:** 0 SWC.
  - **Pattern:** Unit option name contains OPERATOR and parent_unit is populated.
  - **Implementation:** `_zero_swc_override` exits early with zero.

- `others_synchronized_peripheral_0_0`
  - **Result:** 0 SWC.
  - **Pattern:** Category Others with Peripheral [Synchronized].
  - **Implementation:** `_zero_swc_override` exits early with zero.

- `peripheral_<n>_swc_<value>`
  - **Result:** informational.
  - **Pattern:** Peripheral heuristic SWC before the higher-of comparison.
  - **Implementation:** `_peripheral_swc_cost` records each parsed peripheral summary in `PeripheralSWC.child_tags`.

- `peripheral_<n>:<rule_tag>`
  - **Result:** informational.
  - **Pattern:** Rule tag emitted by a peripheral summary.
  - **Implementation:** `_peripheral_swc_cost` prefixes the nested peripheral rule trace in `PeripheralSWC.child_tags`.

- `peripheral_highest_swc_<value>`
  - **Result:** informational.
  - **Pattern:** Highest peripheral SWC.
  - **Implementation:** `_peripheral_swc_cost` records the max peripheral SWC in `PeripheralSWC.highest_tag`.

- `peripheral_higher_than_controller_swc_<value>`
  - **Result:** value replacement.
  - **Pattern:** Peripheral SWC is higher than the controller SWC.
  - **Implementation:** `swc_cost_heuristic` replaces the controller prediction with the peripheral value.

- `no_swc_heuristic_match_0_0`
  - **Result:** 0 SWC.
  - **Pattern:** No SWC heuristic matched.
  - **Implementation:** `swc_cost_heuristic` emits this only when the prediction is zero and no other rule tag was recorded.
