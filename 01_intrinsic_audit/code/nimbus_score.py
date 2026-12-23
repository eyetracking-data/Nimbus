"""NIMBUS composite index (audit version M0, as in ADBIS 2026), reconstructed and verified.

The GitHub notebook (nimbus.ipynb) computes the eight before/after metrics but
does not contain the composite-score computation. This script reproduces the
published ADBIS values (Table 3, "Mean" column; P23 = 0.200, P07/P22 = 0.199)
exactly from the archived per-file metrics in
../results/results_full_eval/metrics_per_file_8metrics.csv.

Score as published:
  1. Delta_k = metric_after - metric_before for k in
     {path_length, vel_mean, vel_std, sample_count, shannon_entropy}
  2. z_k = (Delta_k - mean_k) / sd_k, pooled over all recording-pipeline rows
     of all five datasets (sd with ddof=1)
  3. Q_{r,p} = mean(-z_PL, -z_VM, -z_VS, -z_SC, +z_H)
     NOTE: -z_SC rewards sample deletion (Delta_SC < 0 for deletion).
  4. Q_d(p) = mean over recordings of dataset d
  5. Qbar(p) = mean of the five dataset scores (equal dataset weights)
  6. Q_adj(p) = Qbar(p) - 0.2 * [p uses Isolation Forest]
     NOTE: study-specific heuristic contained in the published values. It offsets
     the reward that -z_SC gives Isolation Forest for removing a fixed 1 % of the
     samples in almost every recording (article Section 3.4).

Additional variants are written for transparency (not used in the ADBIS paper):
  * sc_penalised:            +z_SC instead of -z_SC, with the 0.2 deduction
  * sc_penalised_no_if:      +z_SC, without the deduction

Outputs (../results/score/):
  score_as_published.csv               index as published (article Table 7, Figure 5)
  score_variant_*.csv                  two comparison variants
  component_spread.csv                 spread of each component across pipelines (Section 5.2)
  delta_sd_by_dataset.csv              SD of the eight deltas per dataset (article Table 8)
  if_deduction_components.csv          sample-count term of IF vs. other pipelines (Section 3.4)
  sample_removal_by_outlier_method.csv share of observations with deleted samples (Section 3.4)

Usage:  python nimbus_score.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
IN = HERE.parent / 'results' / 'results_full_eval' / 'metrics_per_file_8metrics.csv'
OUT = HERE.parent / 'results' / 'score'
DATASETS = ['d1', 'd2', 'd5', 'd6', 'd7']          # paper labels d1..d5
COMPONENTS = ['delta_path_length', 'delta_vel_mean', 'delta_vel_std',
              'delta_sample_count', 'delta_shannon_entropy']
IF_DEDUCTION = 0.2

# Values printed in Table 3 of the ADBIS paper, used as a regression check.
PUBLISHED = {'P23': (0.254, 0.929, -0.357, 0.215, -0.043, 0.200),
             'P07': (0.278, 1.030, -0.234, 0.987, -0.066, 0.199),
             'P22': (0.277, 1.030, -0.234, 0.987, -0.066, 0.199),
             'P21': (0.277, 1.003, -0.274, 0.950, -0.070, 0.177),
             'P10': (0.253, 0.931, -0.357, 0.098, -0.068, 0.171),
             'P05': (0.254, 0.808, -0.323, 0.130, -0.012, 0.171),
             'P09': (0.254, 0.873, -0.407, 0.163, -0.051, 0.166),
             'P16': (0.277, 0.891, -0.270, 0.975, -0.059, 0.163),
             'P06': (0.156, 0.899, -0.404, 0.227, -0.089, 0.158),
             'P08': (0.254, 0.875, -0.407, 0.049, -0.075, 0.139)}


def composite(per_file: pd.DataFrame, sc_sign: int) -> pd.Series:
    orient = {'delta_path_length': -1, 'delta_vel_mean': -1, 'delta_vel_std': -1,
              'delta_sample_count': sc_sign, 'delta_shannon_entropy': +1}
    z = pd.DataFrame({c: orient[c] * (per_file[c] - per_file[c].mean()) / per_file[c].std(ddof=1)
                      for c in COMPONENTS})
    return z.mean(axis=1)


def aggregate(per_file: pd.DataFrame, q: pd.Series, if_deduction: float) -> pd.DataFrame:
    by_ds = q.groupby([per_file['pipeline_id'], per_file['dataset']]).mean().unstack()[DATASETS]
    out = by_ds.copy()
    out['mean_equal_dataset'] = by_ds.mean(axis=1)
    is_if = per_file.groupby('pipeline_id')['outlier'].first().eq('iforest')
    out['isolation_forest'] = is_if
    out['adjusted'] = out['mean_equal_dataset'] - if_deduction * is_if.astype(float)
    return out.sort_values('adjusted', ascending=False)


def main() -> None:
    pf = pd.read_csv(IN)
    OUT.mkdir(parents=True, exist_ok=True)
    print(f'{len(pf)} rows, files per dataset:', pf.groupby('dataset').file.nunique().to_dict())

    published = aggregate(pf, composite(pf, sc_sign=-1), IF_DEDUCTION)
    published.round(6).to_csv(OUT / 'score_as_published.csv')
    aggregate(pf, composite(pf, sc_sign=+1), IF_DEDUCTION).round(6).to_csv(OUT / 'score_variant_sc_penalised.csv')
    aggregate(pf, composite(pf, sc_sign=+1), 0.0).round(6).to_csv(OUT / 'score_variant_sc_penalised_no_if.csv')

    # regression check against the printed ADBIS table (3 decimals)
    worst = 0.0
    for pid, vals in PUBLISHED.items():
        got = list(published.loc[pid, DATASETS]) + [published.loc[pid, 'adjusted']]
        worst = max(worst, max(abs(round(g, 3) - v) for g, v in zip(got, vals)))
    print('max deviation from published Table 3 (rounded to 3 decimals):', worst)
    assert worst < 1e-9 + 0.0011, 'published values not reproduced'

    # spread of each oriented component across pipelines (why only two components matter)
    z = pd.DataFrame({c: (pf[c] - pf[c].mean()) / pf[c].std(ddof=1) for c in COMPONENTS})
    spread = z.groupby([pf['dataset'], pf['pipeline_id']]).mean().groupby(level=0).std().mean()
    spread.rename('sd_across_pipelines_mean_over_datasets').to_csv(OUT / 'component_spread.csv')
    print(spread.round(4).to_string())

    # article Table 8: sample SD of the eight deltas per dataset and pooled
    deltas = ['delta_path_length', 'delta_vel_mean', 'delta_vel_std', 'delta_sample_count',
              'delta_shannon_entropy', 'delta_kl_divergence', 'delta_gini_coeff', 'delta_lz_complexity']
    sd = pf.groupby('dataset')[deltas].std(ddof=1).reindex(DATASETS)
    sd.loc['pooled'] = pf[deltas].std(ddof=1)
    sd.to_csv(OUT / 'delta_sd_by_dataset.csv')

    # article Section 3.4: why the Isolation-Forest deduction exists. Contribution of the
    # sample-count term (-z_SC / 5) to the equal-dataset score, IF pipelines vs. the others,
    # and the share of observations in which each outlier method deletes samples.
    z_sc = -(pf['delta_sample_count'] - pf['delta_sample_count'].mean()) / pf['delta_sample_count'].std(ddof=1) / 5
    sc_term = z_sc.groupby([pf['pipeline_id'], pf['dataset']]).mean().unstack()[DATASETS].mean(axis=1)
    is_if = pf.groupby('pipeline_id')['outlier'].first().eq('iforest')
    total = published['mean_equal_dataset']
    if_tab = pd.DataFrame({
        'mean_sample_count_term': [sc_term[is_if].mean(), sc_term[~is_if].mean()],
        'mean_score_before_deduction': [total[is_if.reindex(total.index)].mean(),
                                        total[~is_if.reindex(total.index)].mean()],
        'n_pipelines': [int(is_if.sum()), int((~is_if).sum())]},
        index=['isolation_forest', 'other_pipelines'])
    if_tab.to_csv(OUT / 'if_deduction_components.csv')
    removal_share = (pf['delta_sample_count'] < 0).groupby(pf['outlier']).mean()
    removal_share.rename('share_of_observations_with_sample_removal').to_csv(OUT / 'sample_removal_by_outlier_method.csv')
    print(if_tab.round(3).to_string())
    print(removal_share.round(3).to_string())


if __name__ == '__main__':
    main()
