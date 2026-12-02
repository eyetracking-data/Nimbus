# Validation report

The packaged controlled study was checked against **97,500 per-recording evaluation rows**, **100 source recordings** balanced across the five datasets, **25 pipelines**, **three masking protocols**, and **13 signal states**. The supplied source tables' SHA-256 hashes are preserved in `source_DATA_PROVENANCE_SHA256.json`. Embedded notebook outputs were preserved, while local workstation paths in code and visible outputs were removed.

`python scripts/verify_release.py` is the automated repeatable check. This is an **integrity and reproducibility-packaging check**, not an independent full scientific verification of raw preprocessing outputs or historical ADBIS results.

## Direct analysis notebook smoke test

The first two executed code cells of `notebooks/02_statistical_analysis_20x5_executed.ipynb` were re-executed from inside `notebooks/`, locating the repository root and loading all published data. They passed the checks for 100 selected files, 97,500 result rows, absence of duplicate experiment cells, expected participant-cluster counts, and Shannon/KL delta dependence. The full expensive preprocessing notebook was **not rerun**.
