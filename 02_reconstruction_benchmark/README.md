# NIMBUS — Controlled Eye-Tracking Preprocessing Benchmark (20 × 5)

Reproducibility materials for the **controlled reconstruction and perturbation experiment** accompanying the NIMBUS study. This folder is part of the [NIMBUS repository](https://github.com/eyetracking-data/Nimbus); see the top-level README for the other protocols.

**Actual completed design:** 5 datasets × 20 recordings × 25 original P01–P25 pipelines × 3 coordinate masks × 13 signal conditions = **97,500 evaluation rows**. The published experiments use up to 3,000 samples per recording. The selected 100 recordings are a **deterministic systematic sample**, not a random or exhaustive sample.

## Contents

| Folder | Meaning |
|---|---|
| `notebooks/01_experiment_20x5_executed.ipynb` | **Actual executed experiment notebook**; local raw-data path replaced by `NIMBUS_DATA_ROOT`, otherwise scientific configuration preserved |
| `notebooks/02_statistical_analysis_20x5_executed.ipynb` | **Executed corrected analysis notebook**; regenerate statistics/plots using bundled derived data, without rerunning 25 preprocessing pipelines |
| `data/` | 100-source-file manifest and compressed real derived analysis tables; **no raw eye-tracking traces** |
| `results/tables/` | All analytical CSV exports, including per-pipeline metrics, rank and RMSE analyses |
| `results/figures/` | All 83 plots (58 general + 25 pipeline profiles) from the detailed executed analysis |
| `paper_figures/` | Earlier figure exports of this package (the final article figures are produced by `../04_figures/`) |
| `docs/` | Dataset access, definitions, methods, known limitations, provenance and release checklist |
| `additional_analyses/` | Stage attribution (η²), normalisation share, pipeline profile table and recomputed article numbers (`python additional_analyses.py`) |
| `archive/exploratory_night/` | Optional notebook and *summary only* of incomplete one-dataset night run; **not a main-paper result** |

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

**Important:** The original 100-file `results_long.csv` was not supplied with this set of uploads. Accordingly the `data/*.csv.gz` tables are the earliest available analysis-level input in this release; they suffice for reproducing the analysis notebook, but do not independently prove every preprocessing implementation step. The code notebook supports such a fresh rerun if the raw source data are available.

## Scientific scope

- XY, X-only, Y-only masking are **different RMSE definitions** and are analysed separately.
- Missing-value deletion pipelines P01–P06 do not receive arbitrary RMSE penalties: they have undefined held-out reconstruction error and zero coverage on masked target positions.
- The severity scale is disturbance-specific; an outlier severity of 0.20 is **outlier amplitude**, not 20% corrupted points.
- Report descriptive study results cautiously; repeated files from the same subject and unequal clustering restrict generalisation.
- The corpus-wide intrinsic NIMBUS audit is distinct from this 100-file controlled study; it is in `../01_intrinsic_audit/`.

Read `docs/EXPERIMENT_PROTOCOL.md` and `docs/RELEASE_CHECKLIST.md` **before public release**.

## Attribution and licence

The initial NIMBUS methods and the 25 configurations belong to the existing project. Cite the original NIMBUS conference publication as well as the relevant original eye-tracking datasets. The authors must choose the licence for new code and derived data; this package deliberately includes **no blanket licence for third-party recordings**.
