# Point Cost Experiment Results And Implementation Design

## Experiment Setup

Source data:

- `_output/_units/unit_profiles.parquet`
- 6,317 generated profile rows before cost-model preparation
- 2,585 prepared cost-model rows after canonical duplicate collapse and aggregate-row exclusion

Validation method:

- Primary metric: grouped-by-unit-family validation
- Split strategy: `GroupKFold(unit_family)`
- Baseline model: current committed point estimator
- Output artifacts from this experiment pass:
  - `_output/cost_analysis/.manual/point_cost_experiment_results.csv`
  - `_output/cost_analysis/.manual/point_cost_experiment_design.md`

The experiment runner is intentionally under `.manual` because it is exploratory tooling, not production code.

## Baseline

| Metric | Value |
| --- | ---: |
| Grouped MAE | 3.0143 |
| Grouped RMSE | 4.1183 |
| Median absolute error | 2.2717 |
| Average accuracy percentage | 87.5893 |
| Within 1 point | 0.2530 |
| Within 2 points | 0.4522 |
| Within 3 points | 0.6197 |

## Best Results

| Experiment | Grouped MAE | Delta MAE | Average accuracy percentage | Decision |
| --- | ---: | ---: | ---: | --- |
| Combined stack with current type/silhouette residual correction | 2.9910 | -0.0232 | 87.7370 | Best pure MAE, but keeps silhouette context |
| Combined stack without residual correction | 2.9990 | -0.0153 | 87.7659 | Preferred design because it removes silhouette and has best percentage accuracy |
| SWC weapon taxonomy + no same-unit score deltas | 2.9946 | -0.0196 | 87.6692 | Useful support result |
| SWC weapon taxonomy + template context | 2.9950 | -0.0193 | 87.7015 | Useful support result |
| SWC weapon taxonomy + character flag | 2.9983 | -0.0160 | 87.6600 | Useful support result |
| SWC weapon taxonomy alone | 2.9998 | -0.0145 | 87.6353 | Clear individual keep |
| Winning no-residual stack + non-mercenary categories | 2.9969 | -0.0174 | 87.6693 | Useful support result |
| Winning no-residual stack + all categories | 2.9961 | -0.0182 | 87.6807 | Keep because it improves primary grouped MAE and average accuracy |
| Winning stack + all categories + 1% training outlier filter | 2.9991 | +0.0030 | 87.6075 | Reject as default because it does not improve MAE or average accuracy |
| Grid-search winner: Huber c=4, ridge alpha=13, pairwise scale=1.75 | 2.9853 | -0.0290 | 87.7848 | Keep because it has the best average accuracy percentage |
| Grid-search winner with Impetuous constrained non-negative | 3.0245 | +0.0102 | 87.6482 | Keep as a domain constraint: Impetuous should not directly reduce point cost, but may carry positive context cost |

The current type plus silhouette residual correction gives the absolute lowest MAE when combined with the new feature stack, but its benefit over the no-residual version is only about 0.008 MAE. Because silhouette was explicitly marked as removable unless it helps materially, the preferred implementation should remove that residual correction layer.

## Keep

Implement the no-silhouette combined stack:

1. Add SWC weapon taxonomy point features based on `docs/swc_cost_heuristics.md`.
2. Add template context features.
3. Bucket troop-type point features as exact `HI`, `TAG`, `VH`, and `REM`; collapse other troop types into `LI/MI/SK/WB`.
4. Remove category, cube, hackable, raw weapon-band-score, Shasvastii, peripheral count, and peripheral order-efficiency point features.
5. Remove same-unit generated score delta features.
6. Remove the current type/silhouette residual correction from point predictions and validation.
7. Keep a configurable training-outlier filter available for experiments, but leave it disabled by default.

This expected design improves grouped MAE from 3.0143 to about 2.9961. Average accuracy percentage is about 87.6807, which is above baseline.

With the baseline-family handling fixed, the 1% training-outlier filter does not improve grouped MAE or average percentage accuracy versus no outlier filter. It slightly improves within-1-point and within-3-point accuracy, so the default is now 0%.

A 5% sensitivity check selected the exact top 129 first-pass residual-percentage rows. It also worsened grouped MAE and average percentage accuracy versus no outlier filter, although it slightly improved within-1-point and within-2-point accuracy.

A 20% sensitivity check selected 517 rows and worsened every grouped validation metric, so it is too aggressive for this dataset.

The compact model/hyperparameter grid tested:

- robust ridge with Huber thresholds `c=2`, `c=3`, `c=3.5`, `c=4`, and `c=4.5`
- plain ridge without Huber reweighting
- ridge alpha values around `4`, `6`, `8`, `10`, `11`, `12`, `13`, `14`, `16`, and `20`
- minimum feature counts `1` and `2`
- pairwise blend scale values around `0.75` through `2.0`
- outlier percentages `0` and `1`, plus earlier sensitivity checks at `5` and `20`

The winning production defaults are:

```text
ridge_alpha = 10.0
robust_huber_c = 2.5
pairwise_blend_scale = 1.75
point_training_outlier_percentage = 0.0
```

These are tuned for the grouped-by-unit-family average accuracy percentage, not for random row-split accuracy.

## Follow-up Accuracy Experiments

After the exact-weapon output cleanup and reduced feature set, several additional point-model changes were tested one by one against grouped-by-unit-family validation. The baseline for this pass was:

```text
grouped_mae ~= 3.2356
average_accuracy_percentage ~= 86.5782
within_2_points_accuracy ~= 0.4337
```

The individual results were:

| Experiment | Grouped MAE | Average accuracy percentage | Decision |
| --- | ---: | ---: | --- |
| Visible quality interactions | 3.2242 | 86.6291 | Keep |
| Stronger Huber outlier down-weighting, `c=2.5` | 3.2323 | 86.6189 | Keep as support |
| Stronger confidence-based pairwise blend | 3.2393 | 86.6040 | Keep only in winning stack |
| Conservative type/role residual correction | 3.2313 | 86.5999 | Keep only in winning stack |
| Hierarchical exact-feature backoff, `k=10` | 3.2374 | 86.5961 | Drop from final stack |
| Soft exact-first shrinkage | 6.8308+ | 70.5078 or worse | Drop |
| Nonlinear chassis tiers | 3.2705 | 86.4712 | Drop |
| Alternative family baseline choices | 3.3000+ | 85.9190 or worse | Drop |
| Conservative/selective pairwise variants | 3.2470+ | 86.4931 or worse | Drop |

The best combined stack was visible quality interactions, stronger Huber down-weighting, stronger pairwise blending, and conservative residual correction:

```text
grouped_mae ~= 3.2173
average_accuracy_percentage ~= 86.7321
within_2_points_accuracy ~= 0.4244
```

A small retune around that stack selected `ridge_alpha = 10.0`, `robust_huber_c = 2.5`, and `pairwise_blend_scale = 1.75`:

```text
grouped_mae ~= 3.2090
average_accuracy_percentage ~= 86.7793
within_2_points_accuracy ~= 0.4186
```

Use the domain constraint that Impetuous should not directly reduce point cost by clamping these features to non-negative coefficients while keeping their rows in training:

```text
chassis:flag:impetuous
chassis:negative_quality:impetuous_*
loadout:negative_quality:impetuous_*
```

The category experiment results were:

| Experiment | Grouped MAE | Average accuracy percentage | Decision |
| --- | ---: | ---: | --- |
| Non-mercenary categories alone | 3.0142 | 87.5115 | Too small alone |
| Winning no-residual stack + non-mercenary categories | 2.9969 | 87.6693 | Useful support result |
| Winning no-residual stack + all categories | 2.9961 | 87.6807 | Keep |
| Winning stack + non-mercenary categories + current residual correction | 2.9857 | 87.6781 | Do not use because it keeps the residual correction layer |

## Keep Existing Behavior

Keep canonical duplicate collapse.

- No canonical duplicate collapse worsened grouped MAE to 3.1232.
- It also dropped average accuracy percentage to 84.8629.
- Duplicate/shared profiles should therefore stay collapsed for training.

Keep aggregate structural rows out of fitting.

- Including peripheral, pilot/operator, proxy, inactive, and secondary transmutation rows worsened grouped MAE to 3.1461.
- These rows can still be estimated or reported separately, but they should not train the core point model.

Keep generated score columns generally.

- Removing all generated score features worsened grouped MAE to 3.1214.
- Removing weapon-band scores worsened grouped MAE to 3.0693.
- Removing score-tier features worsened grouped MAE to 3.0398.
- Only same-unit score deltas should be removed from the tested score features.

## Drop For Now

Do not implement these as point-model features from this pass:

- Broad fireteam access and combo features: grouped MAE 3.0527.
- SWC exception label point-context features: grouped MAE 3.0226.
- Deployable context features: grouped MAE 3.0258.
- Additional hacking/repeater context features: grouped MAE 3.0226.
- Specialist WIP tier features: grouped MAE 3.0408.
- Additional durability class features for NWI, Dogged, Remote Presence, and Transmutation: grouped MAE 3.0201.
- Expanded negative trait context features: grouped MAE 3.0169.
- Removing impetuous negative-quality tags by itself: grouped MAE 3.0578.
- Constraining Impetuous point-cost features to non-negative values worsened grouped MAE to 3.0245 and average accuracy to 87.6482, but it prevents the model from assigning a large direct Impetuous discount. The plain Impetuous flag currently lands at 0 points, while context such as `impetuous_premium_weapon` can still become positive.

These results do not mean the concepts are wrong. They mean the tested broad encodings did not improve grouped validation enough to keep. Revisit them later with narrower outlier-driven features.

## Implementation Design

### 1. SWC Weapon Taxonomy Features

Add a helper near the existing weapon role/family feature code:

```text
_add_swc_weapon_taxonomy_features(row, features)
```

It should emit grouped point-estimation features, not SWC predictions:

```text
loadout:swc_weapon_class:premium_1_5_anchor
loadout:swc_weapon_class:contextual_1_5_or_1_anchor
loadout:swc_weapon_class:mid_1_anchor
loadout:swc_weapon_class:low_0_5_or_conditional
loadout:swc_weapon_class:not_automatic_swc_charge
```

The taxonomy should mirror the `SWC WEAPON COST` section in `docs/swc_cost_heuristics.md`, without using raw SWC as a predictor.

### 2. Template Context Features

Add a helper after profile-role features are available:

```text
_add_template_context_features(row, features)
```

Emit features for:

```text
direct_template_cheap_trader
impact_template_cheap_trader
direct_template_premium_platform
impact_template_premium_platform
direct_template_warband_trader
impact_template_warband_trader
direct_template_deployment
impact_template_deployment
```

Use conservative thresholds matching the experiment:

- Cheap trader: points <= 15
- Premium platform: points >= 30 or active gunfighter role
- Warband trader: existing `warband_trader` profile role
- Deployment: existing deployment skill role

### 3. Troop Type Features

Keep only coarse troop-type chassis features:

```text
chassis:type:HI
chassis:type:TAG
chassis:type:VH
chassis:type:REM
chassis:type:LI/MI/SK/WB
```

Do not emit category point features. Do not emit separate `LI`, `MI`, `SK`, or `WB` point features.

### 4. Remove Noisy Or Redundant Features

Remove or disable these point-model features:

```text
chassis:flag:cube
chassis:flag:hackable
chassis:category:*
loadout:skill:Shasvastii
loadout:peripheral:peripheral_count
loadout:peripheral:peripheral_order_efficiency
loadout:weapon_band_score:*
```

Keep derived score and score-tier features, but stop adding raw per-range weapon-band-score features directly.

### 5. Mimetism Level Features

Represent Mimetism as either `Mimetism3` or `Mimetism6` instead of cumulative level flags:

```text
loadout:skill_level_flag:mimetism_3
loadout:skill_level_flag:mimetism_6
```

Do not emit `mimetism_l4_or_better`, `mimetism_l5_or_better`, or `mimetism_l6_or_better`.

### 6. Exact Item First, Backoff Second

Fit exact option-item features before broad similar features:

```text
exact_weapon:*
skill:*
equipment:*
```

Broad backoff features such as weapon family, weapon role, ammo, skill role, skill level, and equipment role should fit residual signal after exact item features. This keeps loadout estimates from assigning the same option-specific weapon/skill/equipment cost to both exact item rows and similar role/family rows.

In `cost_feature_estimates`, display weapon estimates only as:

```text
exact_weapon:<weapon name>
```

Each exact weapon estimate should add the modeled contributions from the exact weapon, primary/secondary/generic weapon bucket, weapon family, weapon role, weapon trait, and ammo features for that weapon. Hide the component weapon rows from the public feature estimate output.

### 7. Remove Same-Unit Score Delta Features

Remove or disable:

```text
SAME_UNIT_SCORE_DELTA_COLUMNS
```

The model should keep score tiers, but stop adding:

```text
loadout:same_unit_score_delta:...
```

### 8. Remove Residual Correction Layer

Remove point-prediction adjustment from:

```text
_troop_type_residual_corrections
_apply_troop_type_residual_corrections
```

or leave the helpers available for internal diagnostics while no longer applying them to final point predictions or grouped validation.

Reason:

- The current type plus silhouette correction has the best MAE by a very small margin.
- The no-correction winning stack still beats baseline and has the best average accuracy percentage.
- Removing it keeps silhouette out of point estimation.

Residual pattern reporting by troop type can remain diagnostic, but it should not adjust predictions.

### 9. Training Outlier Filter

Run point fitting in two passes:

1. Fit the normal model.
2. Score prepared rows and calculate `absolute_residual_percentage`.
3. Exclude the configurable top percentage from coefficient fitting.
4. Refit the model and still score/report all prepared rows.

Default:

```text
point_training_outlier_percentage = 0.0
```

Implementation details:

- The percentage is configurable through the cost-analysis API, pipeline options, and CLI.
- `0` disables the filter.
- Percentages must be less than `100`.
- The row count is calculated with `floor(profile_count * percentage / 100)` so tiny fixtures do not drop rows accidentally.
- Excluded rows are marked in reports with `point_training_outlier`.
- Pairwise delta fitting should also skip pairs where either row was marked as a training outlier.
- If a family baseline row is marked as an outlier, choose a non-outlier row as that family's training baseline when available instead of suppressing the whole family's loadout training signal.

## Test Plan

Add focused tests for:

1. SWC weapon taxonomy feature emission for representative weapons from each bucket.
2. Template context feature emission for cheap templates, premium template platforms, warbands, and deployment templates.
3. Unit categories emit chassis category features.
4. `Mercenary Troops` emits the same category-style feature as other categories.
5. Same-unit score delta features are no longer emitted.
6. Cost validation no longer applies troop-type/silhouette residual correction.
7. Canonical duplicate collapse still dedupes repeated sectorial rows.
8. Aggregate structural rows still stay out of fitting.
9. Configured training outliers are marked and excluded from fitting.

Then run:

```powershell
.\.poetry-bootstrap\Scripts\poetry.exe run pytest tests/test_cost_analysis.py
.\.poetry-bootstrap\Scripts\poetry.exe run pytest
.\.poetry-bootstrap\Scripts\poetry.exe run ruff check .
```

After implementation, regenerate cost-analysis output and check that grouped validation remains near:

```text
grouped_mae ~= 2.9990
average_accuracy_percentage ~= 87.7659
```

With all categories included, the measured target is instead:

```text
grouped_mae ~= 2.9961
average_accuracy_percentage ~= 87.6807
```

With no training-outlier filter, the measured all-category result is:

```text
grouped_mae ~= 2.9961
average_accuracy_percentage ~= 87.6807
within_1_point_accuracy ~= 0.2368
within_2_points_accuracy ~= 0.4549
within_3_points_accuracy ~= 0.6193
```

With a 1% training-outlier filter after the baseline-family fix, the measured result is:

```text
grouped_mae ~= 2.9991
average_accuracy_percentage ~= 87.6075
within_1_point_accuracy ~= 0.2433
within_2_points_accuracy ~= 0.4545
within_3_points_accuracy ~= 0.6217
```

With a 5% training-outlier filter after the baseline-family fix, the measured result was:

```text
grouped_mae ~= 2.9970
average_accuracy_percentage ~= 87.5659
within_1_point_accuracy ~= 0.2468
within_2_points_accuracy ~= 0.4561
within_3_points_accuracy ~= 0.6205
```

With a 20% training-outlier filter after the baseline-family fix, the measured result was:

```text
grouped_mae ~= 3.1267
average_accuracy_percentage ~= 86.7415
within_1_point_accuracy ~= 0.2364
within_2_points_accuracy ~= 0.4333
within_3_points_accuracy ~= 0.5907
```

With the kept grid-search winner, the measured grouped result was:

```text
grouped_mae ~= 2.9853
average_accuracy_percentage ~= 87.7848
within_1_point_accuracy ~= 0.2526
within_2_points_accuracy ~= 0.4642
within_3_points_accuracy ~= 0.6217
```
