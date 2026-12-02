"""Selection of the 25 NIMBUS pipelines (article Section 3.2).

Balanced maximin selection over the 288-configuration design space. This is the
selection cell of the original notebook (nimbus.ipynb, cell 1), with English comments.
It reproduces pipelines_25.csv exactly:

    python select_pipelines.py
"""
import numpy as np
import pandas as pd
from itertools import product

# ---------------------------
# 1) Design space (288 configurations)
# ---------------------------
MV      = ["mean", "delete", "knn", "locf"]
OUT     = ["iforest", "zscore", "winsorize", "delete"]
NORM    = ["robust", "minmax", "zscore"]
BUTTER  = ["no", "yes"]
FOURIER = ["no", "yes"]
CAP     = ["no", "yes"]

def build_design():
    rows = []
    for mv, out, norm, bw, ft, cap in product(MV, OUT, NORM, BUTTER, FOURIER, CAP):
        # rule: Butterworth and Fourier are never combined
        if bw == "yes" and ft == "yes":
            continue
        rows.append(dict(mv=mv, outlier=out, norm=norm, butter=bw, fourier=ft, cap=cap))
    df = pd.DataFrame(rows).reset_index().rename(columns={"index": "candidate_id"})
    assert len(df) == 288, f"Unexpected size: {len(df)} (should be 288)."
    return df

design = build_design()

# one-hot encoding for Hamming distances (17 bits)
one_hot = pd.get_dummies(design[["mv","outlier","norm","butter","fourier","cap"]], drop_first=False)
X = one_hot.values.astype(int)

# ---------------------------
# 2) Balanced maximin selection
# ---------------------------
RANDOM_SEED = 42
rng = np.random.default_rng(RANDOM_SEED)
N_PICK = 25

# target counts t_j = 25/|Lev_j| per level
target_counts = {
    "mv":      {l: N_PICK/len(MV) for l in MV},
    "outlier": {l: N_PICK/len(OUT) for l in OUT},
    "norm":    {l: N_PICK/len(NORM) for l in NORM},
    "butter":  {l: N_PICK/len(BUTTER) for l in BUTTER},
    "fourier": {l: N_PICK/len(FOURIER) for l in FOURIER},
    "cap":     {l: N_PICK/len(CAP) for l in CAP},
}

# weight of the balance penalty
LAMBDA = 0.15

def hamming_to_set(vec, mat):
    # minimum Hamming distance of candidate vec to the selected set mat
    # (mat shape: k x F)
    return np.sum(np.abs(mat - vec), axis=1).min() if mat.size else np.inf

def balance_penalty(counts_after):
    # P(c;S): sum over all levels of (n + I - t)^2 / t
    pen = 0.0
    for col, targets in target_counts.items():
        for level, tgt in targets.items():
            diff = counts_after[col].get(level, 0) - tgt
            # dividing by sqrt(t) before squaring gives (n + I - t)^2 / t
            pen += (diff / np.sqrt(tgt + 1e-9))**2
    return pen

def update_counts(counts, row):
    new_counts = {k: v.copy() for k, v in counts.items()}
    for col in ["mv","outlier","norm","butter","fourier","cap"]:
        lvl = row[col]
        new_counts[col][lvl] = new_counts[col].get(lvl, 0) + 1
    return new_counts

# four fixed seed recipes (all exist, so the random fallback is never used)
def safe_pick(query):
    idx = design.query(query).index
    if len(idx) == 0:
        return int(rng.integers(0, len(design)))
    return int(idx[0])

seed_idxs = [
    safe_pick("mv=='mean' and outlier=='zscore' and norm=='robust' and butter=='no' and fourier=='no' and cap=='no'"),
    safe_pick("mv=='knn' and outlier=='iforest' and norm=='minmax' and butter=='yes' and fourier=='no' and cap=='yes'"),
    safe_pick("mv=='locf' and outlier=='winsorize' and norm=='zscore' and butter=='no' and fourier=='yes' and cap=='no'"),
    safe_pick("mv=='delete' and outlier=='delete' and norm=='robust' and butter=='no' and fourier=='no' and cap=='yes'"),
]

picked = []
picked_set = set()
counts = {k: {} for k in target_counts.keys()}

# add seeds
for si in seed_idxs:
    if si not in picked_set:
        picked.append(si)
        picked_set.add(si)
        counts = update_counts(counts, design.loc[si])

# greedy maximin loop: add the candidate with the highest q = d_min - 0.15 P
Xpicked = X[picked] if picked else np.empty((0, X.shape[1]), dtype=int)

while len(picked) < N_PICK:
    remaining = [i for i in range(len(design)) if i not in picked_set]
    # strict '>' keeps the first candidate in design order on ties
    best_idx = None
    best_score = -1e9
    for ci in remaining:
        # Hamming
        dmin = hamming_to_set(X[ci], Xpicked)
        # Balance-Penalty
        cand_counts = update_counts(counts, design.loc[ci])
        pen = balance_penalty(cand_counts)
        score = dmin - LAMBDA * pen
        if score > best_score:
            best_score = score
            best_idx = ci
    # accept
    picked.append(best_idx)
    picked_set.add(best_idx)
    counts = update_counts(counts, design.loc[best_idx])
    Xpicked = X[picked]  # update matrix

subset = design.loc[picked].copy().reset_index(drop=True)

# sort by levels and assign identifiers P01-P25 (not a ranking)
subset = subset.sort_values(["mv","outlier","norm","butter","fourier","cap"]).reset_index(drop=True)
subset["pipeline_id"] = [f"P{str(i+1).zfill(2)}" for i in range(len(subset))]

# output
print(subset[["pipeline_id","mv","outlier","norm","butter","fourier","cap"]])

# export
subset[["pipeline_id","mv","outlier","norm","butter","fourier","cap"]].to_csv("pipelines_25_reproduced.csv", index=False)
latex_table = subset[["pipeline_id","mv","outlier","norm","butter","fourier","cap"]].to_latex(index=False, escape=True)
with open("pipelines_25_reproduced.tex","w", encoding="utf-8") as f:
    f.write(latex_table)
print("\nSaved: pipelines_25_reproduced.csv, pipelines_25_reproduced.tex")

ref = pd.read_csv("pipelines_25.csv")
same = ref.equals(subset[["pipeline_id","mv","outlier","norm","butter","fourier","cap"]].reset_index(drop=True))
print("Identical to pipelines_25.csv:", same)
