# 01 — Intrinsic audit

Corpus-wide intrinsic audit of the 25 NIMBUS pipelines on five public datasets (article Sections 3 and 5).

| Path | Content |
|---|---|
| `code/nimbus.ipynb` | Pipeline and metric implementation (extraction, 25 pipelines, eight before/after metrics); the notebook of the conference paper |
| `code/pipelines_25.csv` | Definitions of the 25 pipelines P01–P25 (MV, OUT, NORM, Butterworth, Fourier, CAP) |
| `code/select_pipelines.py` | Balanced maximin selection of the 25 pipelines from the 288 configurations (article Section 3.2); reproduces `pipelines_25.csv` exactly |
| `code/pipeline_selection_note.md` | Notes on the 288-configuration space and the selection criterion |
| `code/nimbus_score.py` | Composite index (Eq. 4 of the article): reproduces the published values exactly and writes two comparison variants |
| `code/metric_effects.py` | Metric-wise stage attribution: η² of within-file ranks per stage and median change per stage option (article Table 6) |
| `results/results_full_eval/` | Archived audit export: 406 files × 25 pipelines = 10,150 rows, eight metrics before/after |
| `results/score/` | Output of `nimbus_score.py`: composite index (Table 7, Figure 5), component spread (Section 5.2), SD of the deltas (Table 8), sample-count term and removal shares behind the Isolation-Forest deduction (Section 3.4) |
| `results/metric_effects/` | Output of `metric_effects.py` |
| `results/recording_counts.md` | How many recordings the 406 audit files contain (3,833) |

```bash
cd code
python select_pipelines.py  # reproduces the 25 pipelines and checks them against pipelines_25.csv
python nimbus_score.py      # writes ../results/score/*.csv and checks against the published table
python metric_effects.py    # writes ../results/metric_effects/*.csv
```

**Time base of the audit.** As in the conference paper, `to_seconds` processes the Tobii timestamps (µs) of EyeT4Empathy as milliseconds, so the 10-Hz filters do not act on this dataset in the archived audit. The article reports the audit as computed and states this in Section 4.2. The reconstruction benchmark uses the corrected time base (`02_reconstruction_benchmark/notebooks/01_experiment_20x5_executed.ipynb`, function `extract_series`, branch `d1`).

**Selection of the 25 pipelines.** `select_pipelines.py` implements the criterion of Section 3.2 of the article: one-hot encoding (17 bits), Hamming distance, balance penalty with weight 0.15, and four fixed seed recipes. Identifiers P01–P25 are assigned after sorting by levels and are not a ranking.
