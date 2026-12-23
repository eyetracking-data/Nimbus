# 03 — Synthetic ground-truth evaluation (v3)

This folder evaluates the 25 pipelines and examines which pipelines the composite-index variants M0–M7 recommend, against a **known truth** (article Sections 4.4 and 8, Supplementary Material). The truth dimensions are coverage (completeness), RMSE, accuracy, precision, and saccade F1.

## Why synthetic data
Accuracy is the distance to the *true* gaze position. Recorded data contain only measured coordinates, which carry calibration error, drift, and noise themselves, and they have no true event labels. The reconstruction benchmark on recorded data (`02_reconstruction_benchmark/`) therefore measures only how well *recorded* positions are recovered. The simulation provides the reference that recorded data cannot: the true trajectory, true events, and controlled disturbances. No real recordings are used here.

## Model (`synth_v3.py`)
* Latent gaze signal at 2 kHz, 10 s per recording, 1920 × 1080 screen, 40 px/°.
* Fixations with Ornstein–Uhlenbeck drift (SD ≈ 0.08°) and microsaccades (≈ 1/s, 0.1–0.6°; label `micro`).
* Saccades follow the main sequence (duration = 2.2 ms/° · A + 21 ms) with a skewed velocity profile and a post-saccadic oscillation (label `pso`). Smooth pursuit occurs in video and in desktop scrolling.
* Four task grammars: `free_view`, `reading` (lines, 15 % regressions, return sweeps), `video`, `desktop`.
* Five device profiles modelled on the NIMBUS datasets:

| Profile | Hz | Task | Precision noise | Native data loss |
|---|---|---|---|---|
| EyeT4Empathy-like | 120 | free_view | 0.15° | 6.7 % |
| Eye-Tracking Autism-like | 60 | video | 0.25° | 5.1 % |
| ETDD70-like | 250 | reading | 0.05° | 3.9 % |
| Hollywood Gaze-like | 500 | video | 0.03° | 10.8 % |
| Desktop Activities-like | 30 | desktop | 0.40° | 4.5 % |

  Sampling rate and data loss follow the dataset table of the article. The noise levels are plausible settings, not calibrated measurements.
* Each recording has 22 conditions: **baseline** (device noise and native blinks only) plus 7 disturbance families × 3 levels:
  * `noise` (+0.10/0.25/0.50°)
  * `spikes` (0.5/1/2 % of samples, 100–500 px)
  * `blinks` (with eyelid artefact)
  * `trackloss` (bursts reported as (0,0))
  * `gaps` (2/5/10 % long NaN gaps)
  * `mixed`
  * `drift` (negative control)
* There are 16 scenes per profile (scenes 0–7 for development, 8–15 for testing). This gives 1,760 recordings × conditions and 47,520 rows: the 25 pipelines, P00 (interpolation only), and RAW.

## Truth dimensions
* **Coverage**: share of the time grid for which the pipeline returns a sample (completeness).
* **RMSE** (px) over the full time grid. Samples that a pipeline removes are linearly interpolated for this evaluation only; the rule is fixed and the same for all pipelines. The output also contains `g_rmse_obs` (output samples only) and `g_coverage`.
* **Accuracy**: median offset between estimated and true fixation centroids (px).
* **Precision**: RMS sample-to-sample distance within true fixations (px).
* **Saccade F1**: I-VT at 30 °/s against the true labels. Microsaccades and PSO are excluded.

## Index variants (`eval_v3.py`, cumulative)
* **M0**: audit version, Eq. 4 of the article and the index of the conference paper (sample count rewarded, −0.2 for Isolation Forest, pooled z-standardisation with the audit means and SDs from `historical_score_calibration.json`).
* **M1**: M0 + sample count penalised.
* **M2**: M1 without the Isolation-Forest deduction.
* **M3**: M2 with native coordinates.
* **M4**: M3 with fixed histogram bins.
* **M5**: M4 with relative log changes, z-standardised within each recording.
* **M6**: M5 with the entropy orientation reversed.
* **M7**: M6 with an orientation learned per component and disturbance family on the development scenes (|ρ| ≥ 0.10).
* **Reference**: path length only.

Evaluation on the test scenes uses four quantities:
* Spearman ρ between score and truth dimension across the 25 pipelines within each recording × condition
* regret of the pipeline the score ranks first
* share of recordings in which that pipeline is better than the median pipeline
* cluster bootstrap over the 40 profile × scene clusters of the test split (500 resamples; coverage uses a separate random stream so that the RMSE and accuracy intervals are unchanged)

## Main results (`results/table_B_variants.csv`, test scenes, median ρ; higher = better)

Each variant of the index serves a different quality goal. The audit version (M0) agrees with **completeness** (coverage) and recommends pipelines that keep the recording complete, mainly by imputation. The modified variants recommend pipelines with low **positional error**, high precision and good event detection, at the cost of completeness under the imputation methods of the search space (mean, KNN, LOCF). Linear interpolation (P00) returns complete outputs with an RMSE close to the deletion pipelines, so completeness itself need not raise positional error.

| Variant | ρ Coverage | ρ RMSE [95 % CI] | ρ Accuracy | ρ Precision | ρ Saccade F1 | Regret RMSE | Regret Acc. | > Median |
|---|---|---|---|---|---|---|---|---|
| M0 audit version | 0.47 | −0.14 [−0.17, −0.10] | −0.33 | −0.26 | −0.29 | 89 % | 23 % | 39 % |
| M1 + SC penalised | **0.62** | −0.25 | −0.37 | −0.30 | −0.30 | 183 % | 26 % | 23 % |
| M2 + no IF deduction | 0.32 | −0.45 | −0.47 | −0.45 | −0.50 | 185 % | 25 % | 22 % |
| M3 + native coordinates | 0.48 | −0.23 | −0.30 | 0.02 | 0.01 | 60 % | 22 % | 70 % |
| M4 + fixed bins | 0.57 | −0.28 | −0.42 | −0.11 | −0.10 | 66 % | 24 % | 74 % |
| M5 + relative, within recording | 0.41 | 0.23 | −0.01 | 0.56 | 0.66 | 40 % | 16 % | 95 % |
| M6 + entropy reversed | 0.09 | 0.38 | 0.21 | 0.75 | 0.84 | 38 % | 13 % | 90 % |
| M7 + condition-aware orientation | −0.39 | **0.64** [0.61, 0.67] | **0.33** | **0.86** | 0.82 | 2.5 % | 11.5 % | **98 %** |
| Path length only | −0.23 | 0.55 | 0.26 | 0.84 | **0.89** | 2.0 % | 11.4 % | 97 % |
| Random choice | – | – | – | – | – | 137 % | 20 % | 48 % |
| Interpolation only (P00) | – | – | – | – | – | 8 % | 4 % | 90 % |

## Runtime (`results/table_D_runtime.csv`, article Section 3.2)
Measured on 220 synthetic recordings (5 profiles × 2 scenes × 22 conditions; 10 s each, 300–5,000 samples), one CPU core, median of 3 runs, preprocessing plus the eight intrinsic metrics:

* Pipelines without Isolation Forest: median 1–2 ms per recording.
* The seven pipelines with Isolation Forest (P03, P04, P07, P16, P20–P22): about 100 ms per recording.
* All 25 pipelines together: about 0.7 s per recording; the full corpus of 1,760 recordings takes about 21 min on one core.
* KNN imputation is fast for these short recordings but grows roughly quadratically with recording length (about 4 s at 30,000 samples in a separate test).

The table also gives the 90 % quantile and the median per device profile. Absolute times depend on the hardware (here: x86_64, Python 3.13).

## Files
* `synth_v3.py`: model, disturbances, pipelines, truth dimensions, and the full run (`python synth_v3.py 0 16`, about 11 min on 2 cores).
* `eval_v3.py`: tables A/B/C, the variants, M7, and the bootstrap (`python eval_v3.py`, about 2 min).
* `figures_v3.py`: figures in `figures/`. `v3_variants_by_kind.pdf` is article Figure 10, and `v3_pipeline_ranks_by_kind.pdf` is Supplementary Figure S1.
* `synth_v3.ipynb`: executed notebook with all steps. By default it loads the stored simulation.
* `build_notebook.py`: rebuilds the notebook.
* `runtime_benchmark.py`: runtime of the 25 pipelines on the synthetic corpus (`python runtime_benchmark.py 2 3`, about 9 min on one core). Output: `results/table_D_runtime.csv` and `results/runtime_per_recording.csv.gz`.
* `results/`: all tables. `results/cases.zip` holds the raw rows per profile × scene (80 pickles) and is unpacked to `results/cases/` on first use.
* `nimbus_synth_study.py`, `nimbus_pipeline_core.py`, `pipelines_25_original.csv`, `historical_score_calibration.json`: pipeline implementation and the standardisation parameters of the audit.

## Limitations
* The gaze model is stylised: its parameters lie in ranges reported in the literature but are not fitted to individual recordings.
* The profile noise levels are settings, not measurements.
* Removed samples are evaluated after a fixed linear interpolation, which favours deletion over mean or KNN imputation.
* M7 assumes that the expected disturbance family is known.
