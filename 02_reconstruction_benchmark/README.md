# NIMBUS — Controlled Eye-Tracking Preprocessing Benchmark (20 × 5)

Reproducibility materials for the **controlled reconstruction and perturbation experiment** accompanying the NIMBUS study. This folder is part of the [NIMBUS repository](https://github.com/eyetracking-data/Nimbus); see the top-level README for the other protocols.

**Design:** 5 datasets × 20 recordings × 25 original P01–P25 pipelines × 3 coordinate masks × 13 signal conditions = **97,500 evaluation rows**. The published experiments use up to 3,000 samples per recording. The selected 100 recordings are a **deterministic systematic sample**, not a random or exhaustive sample.

## Contents

| Folder | Meaning |
|---|---|
| `notebooks/01_experiment_20x5_executed.ipynb` | Executed experiment notebook; the local raw-data path is replaced by `NIMBUS_DATA_ROOT` |
| `notebooks/02_statistical_analysis_20x5_executed.ipynb` | Executed analysis notebook; regenerates statistics and plots from the bundled derived data without rerunning the 25 pipelines |
| `data/` | 100-source-file manifest and compressed real derived analysis tables; **no raw eye-tracking traces** |
| `results/tables/` | All analytical CSV exports, including per-pipeline metrics, rank and RMSE analyses |
| `results/figures/` | All 83 plots (58 general + 25 pipeline profiles) from the detailed executed analysis |
| `paper_figures/` | Earlier figure exports of this package (the final article figures are produced by `../04_figures/`) |
| `docs/` | Dataset access, experiment protocol, analysis tables, provenance and validation report |
| `additional_analyses/` | Stage attribution (η²), normalisation share, pipeline profile table and recomputed article numbers (`python additional_analyses.py`) |
| `archive/exploratory_night/` | Earlier exploratory one-dataset run (summary only); not used in the article |

## Quick start: inspect and verify existing results

Python 3.11 recommended:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/verify_release.py
jupyter lab
```

From the repository **root**, open `notebooks/02_statistical_analysis_20x5_executed.ipynb`. It has saved outputs. To recompute figures and summary tables, use *Run All*: this reads the included compressed CSVs, **not** the original gaze traces. It may overwrite files in `results/`.

## Re-running the preprocessing experiment (optional, computationally expensive)

Acquire the independently licensed original datasets and arrange their subfolders as documented in `docs/DATA_ACCESS.md`. Set `NIMBUS_DATA_ROOT` to their parent directory (or use `data/raw/`), start Jupyter Lab from the repository root and open `notebooks/01_experiment_20x5_executed.ipynb`. Its configuration selects up to 20 files per dataset and the first 3,000 samples. This reruns preprocessing, writes to `outputs_journal_3mask_20dateien/` (ignored by Git), and **will not reuse the bundled derived results automatically**. It can take considerable time; do not rerun unless raw-data replication is desired.

The `data/*.csv.gz` tables are the analysis-level input of this release (per recording, pipeline, mask and condition). They reproduce all statistics of the article; a full rerun of the preprocessing from raw data is possible with the experiment notebook.

## Scientific scope

- XY, X-only, Y-only masking are **different RMSE definitions** and are analysed separately.
- Missing-value deletion pipelines P01–P06 do not receive arbitrary RMSE penalties: they have undefined held-out reconstruction error and zero coverage on masked target positions.
- The severity scale is disturbance-specific; an outlier severity of 0.20 is **outlier amplitude**, not 20% corrupted points.
- All analyses are descriptive; recordings from the same participant are repeated measurements.
- The corpus-wide intrinsic NIMBUS audit is distinct from this 100-file controlled study; it is in `../01_intrinsic_audit/`.

Details of the protocol are in `docs/EXPERIMENT_PROTOCOL.md`.

## Attribution and licence

Please cite the article, the NIMBUS conference paper and the original eye-tracking datasets (see the top-level README and `CITATION.cff`). Code is under the MIT licence and derived data under CC BY 4.0 (top-level `LICENSE`, `LICENSE-DATA.md`); third-party recordings are not included and remain under the terms of their providers.
