"""Builds synth_v3.ipynb (run once; then execute with nbconvert)."""
import nbformat as nbf
nb = nbf.v4.new_notebook(); C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s)); code = lambda s: C.append(nbf.v4.new_code_cell(s))

md("""# NIMBUS – Score evaluation on synthetic ground truth (synth v3)

**Why synthetic data.** Accuracy is the distance between measured and *true* gaze position. Recorded
eye-tracking data do not contain the true position: the recorded coordinates carry calibration error,
drift and noise themselves. Precision within fixations and saccade-detection quality likewise need true
event labels. The simulation provides this reference; the real-data reconstruction benchmark of the
article complements it.

**Design.**
* latent eye movement at 2 kHz (fixations with drift and microsaccades, main-sequence saccades with
  post-saccadic oscillation, smooth pursuit) in four task grammars: free viewing, reading, video, desktop
* five device profiles modelled after the NIMBUS datasets (sampling rate, precision noise, native data loss, task)
* 22 conditions per recording: device baseline + 7 disturbance families × 3 severities
  (noise, spikes, blinks, track loss (0,0), gaps, mixed, drift as negative control)
* 16 scenes per profile (0–7 development, 8–15 test) → 1,760 recordings × (25 pipelines + P00 + RAW)
* truth dimensions: RMSE, accuracy (median fixation offset), precision (RMS sample-to-sample within
  fixations), saccade F1 (I-VT, 30 °/s), coverage
* index variants M0–M7 (cumulative modifications of the audit version M0) and the path-length-only reference""")
code("""import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
import synth_v3 as V, eval_v3 as E, figures_v3 as FG
pd.set_option('display.width', 220); pd.set_option('display.max_columns', 30)
RUN_SIMULATION = False      # True: recompute all scenes (~12 min on 2 cores); False: use cached results/cases
if RUN_SIMULATION or not (any((Path('results') / 'cases').glob('*.pkl')) or Path('results/cases.zip').exists()):
    V.run_all(range(16))""")
md("## 1  Example: true and observed signal per device profile (mixed, medium)")
code("""fig, axes = plt.subplots(5, 1, figsize=(9, 10), sharex=True)
for ax, (prof, pr) in zip(axes, V.PROFILES.items()):
    m = V.latent_scene(8, pr['task'], key=prof)
    rng = np.random.default_rng(V.stable_seed(V.SEED, prof, 8, 'mixed', 'medium'))
    t, truth, lab = V.sample(m, pr['fs'], rng=rng); obs = V.corrupt(t, truth, prof, 'mixed', 'medium', rng)
    ax.plot(t, obs[:, 0], '.', ms=1.5, color='#BC7845', label='observed x')
    ax.plot(t, truth[:, 0], lw=0.8, color='#356A85', label='true x')
    ax.set_title(f"{prof}: {pr['fs']} Hz, {pr['task']}", fontsize=9); ax.set_ylabel('x (px)')
axes[0].legend(frameon=False, ncol=2); axes[-1].set_xlabel('time (s)'); plt.tight_layout()""")
md("## 2  Run the evaluation")
code("""d = E.load(); print(len(d), 'rows,', d.case.nunique(), 'recordings x conditions')
A = E.table_A(d); d2, names = E.variants(d); B, r = E.evaluate(d2, names); Ctab = E.table_C(d)
FG.rank_heatmaps(); FG.variant_heatmap(); FG.variant_bars()""")
md("## 3  Table A – ground-truth quality of the 25 pipelines (all scenes)\nMedians over recordings × conditions; ranks within each recording × condition (1 = best of 25).")
code("A.round(2)")
code("pd.read_csv('results/table_A_raw_reference_by_kind.csv', index_col=0).round(2)  # unprocessed signal")
md("### Median ranks per disturbance family")
code("from IPython.display import Image; Image('figures/v3_pipeline_ranks_by_kind.png', width=750)")
md("## 4  Table B – index variants (test scenes 8–15)\n`rho X`: median within-case Spearman between score and the truth dimension (oriented so that higher = better; for coverage, higher = more complete output). M0 (version of the conference paper) agrees with coverage, the modified variants with positional error. Regret: how much worse the pipeline recommended by the score is than the best pipeline.")
code("B.round(2)")
code("pd.read_csv('results/table_B_bootstrap.csv')")
code("Image('figures/v3_variants_overall.png', width=750)")
md("### Variants per disturbance family")
code("pd.read_csv('results/table_B_variants_by_kind.csv', header=[0, 1], index_col=0).round(2)")
code("Image('figures/v3_variants_by_kind.png', width=750)")
md("### Orientations learned for M7 on development scenes\n`weight` = +1/−1 orientation, 0 = component dropped (|ρ| < 0.10).")
code("pd.read_csv('results/m7_orientations.csv').pivot(index='component', columns='kind', values='weight')")
md("## 5  Table C – intrinsic metric changes vs. truth dimensions\nMedian within-case Spearman between the change of a metric and the *error* (RMSE, accuracy error, precision) or F1. Positive values for error targets: larger change ↔ larger error.")
code("Ctab.round(2)")
md("""## 6  Caveats
* The gaze model is stylised (main sequence, drift and microsaccade parameters from the literature range), not fitted to individual recordings; device profiles match sampling rate and native data loss of the NIMBUS datasets, but noise levels are plausible settings, not calibrated measurements.
* Drift is a negative control: no pipeline in the search space can remove it.
* M7 assumes that the expected disturbance family is known; its orientations are learned on development scenes only.""")
nb['cells'] = C
nb.metadata['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
nbf.write(nb, 'synth_v3.ipynb'); print('written')
