# Controlled NIMBUS experiment: methods and limitations

## Design

- 5 heterogeneous eye-tracking datasets; 20 deterministically selected recordings per dataset (total **100**).
- Up to 3,000 samples from each recording; **25 original P01–P25 pipelines** from 288 factorial combinations.
- 3 held-out coordinate protocols: joint `xy`, `x_only`, `y_only`; 10% of observed positions masked in one phase per recording.
- 13 signal conditions: original (no additional perturbation), plus `missing`, `noise`, `outliers`, `combined` at severities 0.05, 0.10 and 0.20.
- **97,500** per-recording / mask / pipeline / condition results (100 × 3 × 25 × 13).
- 8 intrinsic before/after metrics (path length, mean velocity, velocity SD, effective sample count, Shannon entropy, KL to uniform, radial Gini, Lempel–Ziv complexity).

## Meaning of severity

Do not label all conditions as a uniform 5/10/20% fraction of corrupted samples. In the code, additional missingness is a fraction with gap blocks; Gaussian noise is scaled to coordinate variation; the outlier *count* is approximately 3% of candidate positions while the `severity` controls **amplitude**. Combined applies multiple types. Their severity values are **not physically matched effect sizes**.

## Evaluation

Held-out, originally observed values are reference points for RMSE and coverage, not externally measured true gaze positions. Do not call the result classical gaze accuracy. Missing-value deletion pipelines P01–P06 leave held-out values without reconstructions; their undefined RMSE and low coverage must not be assigned artificial numerical losses. Do not directly pool unnormalised RMSE across datasets or `xy` (2D) vs `x_only`/`y_only` (1D).

## Statistics

The large notebook reports descriptive associations (Spearman / Kendall, multiple metrics and masks), paired changes, ambiguity-aware ranks, tie rates and exploratory participant-cluster bootstraps where subject IDs are identifiable. Multiple rows per participant/recording are not independent subjects. In Hollywood Gaze, the selected 20 files expose only one identifiable participant cluster; no generalisable participant-level CI should be inferred. Shannon entropy and KL relative to the same uniform fixed-size histogram are exactly anti-equivalent in delta form; they are not independent dimensions.

## Two distinct evaluations in the manuscript

1. The **original NIMBUS intrinsic corpus-wide audit** (historically described as 2,317 recording units) is not fully reproduced by this repository folder and uses different source inventory/accounting.
2. This package reproduces the **controlled 100-recording reconstruction/perturbation benchmark**, not the corpus-wide run. Keep those result populations separate. The historical figure of 2,317 recording units must be verified using the original audit run metadata before claiming reproduction.

## Important provenance warning

This archive supplies *real derived tables* and *executed notebooks*. It does **not** supply complete raw gaze series, the 100-file original `results_long.csv` (not present among supplied sources), or an immutable third-party dataset snapshot. Consequently, statistical analyses and plots can be re-created from the included derived inputs, while a faithful *end-to-end replay* of preprocessing requires the separately licensed originals and the original file versions.
