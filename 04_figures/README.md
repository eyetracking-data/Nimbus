# 04 — Article figures

The scripts regenerate the figures of the article from the data in the other folders and write them to `output/`.

| Article | File | Script |
|---|---|---|
| Figure 1 (preprocessing workflow) | `output/fig1_ablauf.pdf` | `scripts/make_fig12_final.py` |
| Figure 2 (balanced maximin selection) | `output/fig2_hamming.pdf` | `scripts/make_fig12_final.py` |
| Figure 3 (evaluation workflow) | drawn in LaTeX (TikZ) in the manuscript | — |
| Figure 4 (Gini and Lempel–Ziv effects) | `output/gini_lz.pdf` | `scripts/make_figures.py` |
| Figure 5 (screening scores) | `output/screening_score.pdf` | `scripts/make_figures.py` |
| Figure 6 (metric–RMSE association) | `output/metrik_rmse_korrelationen.pdf` | `scripts/make_figures.py` |
| Figure 7 (RMSE change under disturbances) | `output/rmse_aenderungen.pdf` | `scripts/make_figures.py` |
| Figure 8 (rank stability) | `output/rangstabilitaet.pdf` | `scripts/make_figures.py` |
| Figure 9 (pipeline ranks) | `output/pipeline_raenge.pdf` | `scripts/make_figures.py` |
| Figure 10 (index variants vs. truth) | `../03_synthetic_ground_truth/figures/v3_variants_by_kind.pdf` | `../03_synthetic_ground_truth/figures_v3.py` |
| Supplementary Figure S1 | `../03_synthetic_ground_truth/figures/v3_pipeline_ranks_by_kind.pdf` | `../03_synthetic_ground_truth/figures_v3.py` |

```bash
cd scripts
python make_figures.py        # data figures; run 01_intrinsic_audit/code/nimbus_score.py first
python make_fig12_final.py    # Figures 1 and 2
```

`make_fig12.py`, `make_fig12_v2.py`, and `make_fig12_v3.py` are helper modules imported by `make_fig12_final.py`. Run on their own, they produce the earlier design drafts.

All figures use DejaVu Sans and the width of the Elsevier `cas-sc` text block (165 mm).

**Colour convention.** All heat maps (Figures 6, 7, 9, 10 and S1) use the same blue, cream and red: red marks the direction of higher reconstruction error, blue that of lower error, and cream the neutral value.
