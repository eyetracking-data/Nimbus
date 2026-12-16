# NIMBUS — Auditing Eye-Tracking Preprocessing Pipelines

Code, derived data and result tables for the article

> J. Landes, M. Klettke. *Auditing Eye-Tracking Preprocessing Pipelines: Intrinsic Quality Metrics, Reconstruction Performance, and Perturbation Robustness.* Submitted to *Information Systems* (VSI: ADBIS 2026).

It extends the conference paper

> J. Landes, M. Klettke. *Auditing Eye-Tracking Preprocessing Pipelines Using Intrinsic Data Quality Metrics.* In: *Advances in Databases and Information Systems (ADBIS 2026)*, LNCS 16937, pp. 320–336. Springer, Cham, 2027. https://doi.org/10.1007/978-3-032-39820-8_21

NIMBUS (*Noise-Informed Metric-Based Upstream Screening*) evaluates 25 representative preprocessing pipelines from a space of 288 configurations (missing values → outliers → capping → normalisation → filtering). It uses eight intrinsic before/after metrics and a composite index, and evaluates them in three protocols. Each protocol has its own folder:

| Folder | Protocol | Article |
|---|---|---|
| [`01_intrinsic_audit/`](01_intrinsic_audit) | Corpus-wide intrinsic audit: 406 files with 3,833 recordings from five public datasets; composite index; stage attribution (η²) | Sections 3 and 5 |
| [`02_reconstruction_benchmark/`](02_reconstruction_benchmark) | Controlled reconstruction benchmark: 100 recordings × 3 masks × 13 signal conditions × 25 pipelines = 97,500 evaluations | Sections 4.3, 6 and 7 |
| [`03_synthetic_ground_truth/`](03_synthetic_ground_truth) | Synthetic ground-truth evaluation: 1,760 simulated recordings with known true gaze; index variants M0–M7; pipeline runtime | Sections 3.2, 4.4 and 8, Supplementary Material |
| [`04_figures/`](04_figures) | Scripts that regenerate the figures of the article from the folders above | all figures |

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 1  intrinsic audit: pipeline selection, composite index and stage attribution
cd 01_intrinsic_audit/code && python select_pipelines.py && python nimbus_score.py && python metric_effects.py && cd ../..

# 2  reconstruction benchmark: integrity check and additional analyses from the derived tables
cd 02_reconstruction_benchmark && python scripts/verify_release.py
cd additional_analyses && python additional_analyses.py && cd ../..

# 3  synthetic ground truth: tables A/B/C and figures from the stored simulation (about 2 min)
cd 03_synthetic_ground_truth && python eval_v3.py && python figures_v3.py && cd ..
#    full re-simulation (about 11 min on 2 cores): python synth_v3.py 0 16

# 4  article figures
cd 04_figures/scripts && python make_figures.py && python make_fig12_final.py
```

All scripts reproduce the stored tables and figures exactly. Python 3.11 was used.

## Where to find each result of the article

| Article | Result file | Produced by |
|---|---|---|
| Table 3 (recordings per audit file) | `01_intrinsic_audit/results/recording_counts.md` | — |
| Table 6 (stage attribution, audit) | `01_intrinsic_audit/results/metric_effects/eta2_by_stage.csv`, `median_change_by_option.csv` | `01_intrinsic_audit/code/metric_effects.py` |
| Table 7, Figure 5 (composite index) | `01_intrinsic_audit/results/score/score_as_published.csv` | `01_intrinsic_audit/code/nimbus_score.py` |
| Section 3.4 (Isolation-Forest deduction) | `01_intrinsic_audit/results/score/if_deduction_components.csv`, `sample_removal_by_outlier_method.csv` | `01_intrinsic_audit/code/nimbus_score.py` |
| Table 8 (SD of the deltas) | `01_intrinsic_audit/results/score/delta_sd_by_dataset.csv` | `01_intrinsic_audit/code/nimbus_score.py` |
| Section 5.2 (component spread) | `01_intrinsic_audit/results/score/component_spread.csv` | `01_intrinsic_audit/code/nimbus_score.py` |
| Section 3.2, Figure 2 (selection of the 25 pipelines) | `01_intrinsic_audit/code/pipelines_25.csv` | `01_intrinsic_audit/code/select_pipelines.py` |
| Figure 6, Table 9 (metric–RMSE association) | `02_reconstruction_benchmark/results/tables/paper_metric_rmse_correlation_equal_dataset_medians_xy020.csv`, `paper_all_metric_rmse_correlations_by_dataset_mask_condition.csv` | `02_reconstruction_benchmark/notebooks/02_statistical_analysis_20x5_executed.ipynb` |
| Figure 7 (RMSE change) | `02_reconstruction_benchmark/results/tables/paper_pipeline_rmse_relative_change_by_dataset_and_perturbation_xy020.csv` | same notebook |
| Figure 8 (rank stability) | `02_reconstruction_benchmark/results/tables/09_ranking_stability_aggregated.csv` | same notebook |
| Figure 9, Table 10 (pipeline ranks and profiles) | `02_reconstruction_benchmark/additional_analyses/out/pipeline_profile.csv` | `02_reconstruction_benchmark/additional_analyses/additional_analyses.py` |
| Section 7.3 (decisive stage, η²) | `02_reconstruction_benchmark/additional_analyses/out/stage_attribution.csv` | same script |
| Section 5.1 (normalisation share of ΔGini) | `02_reconstruction_benchmark/additional_analyses/out/normalisation_share.csv` | same script |
| Table 11, Figure 10 (index variants vs. truth) | `03_synthetic_ground_truth/results/table_B_variants.csv`, `table_B_variants_by_kind.csv`, `table_B_bootstrap.csv` | `03_synthetic_ground_truth/eval_v3.py` |
| Section 8 (single metrics vs. truth) | `03_synthetic_ground_truth/results/table_C_metric_truth_rho.csv` | `03_synthetic_ground_truth/eval_v3.py` |
| Section 3.2 (runtime) | `03_synthetic_ground_truth/results/table_D_runtime.csv` | `03_synthetic_ground_truth/runtime_benchmark.py` |
| Supplementary Table S1, Figure S1 | `03_synthetic_ground_truth/results/table_A_pipelines_overall.csv`, `figures/v3_pipeline_ranks_by_kind.pdf` | `eval_v3.py`, `figures_v3.py` |
| All figures | `04_figures/output/` | see [`04_figures/README.md`](04_figures/README.md) |

Tables 1, 2, 4, 5 and 12 describe the method and contain no computed values.

## Data

The five eye-tracking datasets are third-party data and are **not** redistributed here. Obtain them from their original sources and cite them:

| Dataset | Source | Reference |
|---|---|---|
| EyeT4Empathy | https://doi.org/10.1038/s41597-022-01862-w | Lencastre et al., *Scientific Data* 9, 752 (2022) |
| Eye-Tracking Autism | https://figshare.com/articles/dataset/Eye_tracking_Dataset_to_Support_the_Research_on_Autism_Spectrum_Disorder/20113592 | Cilia et al., SDAIH 2022, https://doi.org/10.5220/0011540900003523 |
| ETDD70 | https://doi.org/10.5281/zenodo.13332134 | Sedmidubský et al., SISAP 2024, https://doi.org/10.1007/978-3-031-75823-2_3 |
| Hollywood Gaze | https://osf.io/g64tk/ | Costela & Woods, *Data in Brief* 25, 103991 (2019) |
| Desktop Activities | https://www.kaggle.com/datasets/namratasri01/eye-movement-data-set-for-desktop-activities | Srivastava et al., *Proc. ACM IMWUT* 2(4), 189 (2018) |

The expected folder layout for raw-data reruns is described in [`02_reconstruction_benchmark/docs/DATA_ACCESS.md`](02_reconstruction_benchmark/docs/DATA_ACCESS.md). All analyses in this repository can be reproduced from the included **derived** tables without raw data. The synthetic data in `03_synthetic_ground_truth/` contain no real recordings.

## Notes

* Pipeline identifiers P01–P25 denote fixed recipes, not a ranking. Their definitions are in `01_intrinsic_audit/code/pipelines_25.csv`, identical in all folders.
* `01_intrinsic_audit/code/nimbus_score.py` reproduces the composite index of the conference paper exactly (Eq. 4 of the article, including the study-specific deduction of 0.2 for Isolation Forest pipelines).
* Dataset codes `d1, d2, d5, d6, d7` = EyeT4Empathy, Eye-Tracking Autism, ETDD70, Hollywood Gaze, Desktop Activities.

## Citation

Please cite the article and the conference paper (see `CITATION.cff`), as well as the original datasets.

## Licence

* Code (`*.py`, `*.ipynb`): MIT licence, see [`LICENSE`](LICENSE).
* Derived data, result tables and figures: CC BY 4.0, see [`LICENSE-DATA.md`](LICENSE-DATA.md).
* The original eye-tracking datasets are not included and remain under the terms of their providers.
