"""Additional analyses for the journal article (reconstruction benchmark, 20 x 5).

All inputs are the released derived tables in ../data. Outputs go to ./out.

1. stage_attribution.csv   Share of the variance of within-recording RMSE ranks
                            (P07-P25, XY masking) explained by each pipeline stage
                            (eta^2 of a one-way grouping), per signal condition.
                            Used in the article: MV dominates at baseline, capping
                            under outliers.
2. normalisation_share.csv  Share of within-recording variance of each metric delta
                            explained by the normalisation method (baseline, XY).
                            Shows that the Gini delta mainly encodes the
                            normalisation origin.
3. pipeline_profile.csv / pipeline_profile_rows.tex
                            Median ranks (baseline, outliers s=0.20) and median
                            paired relative RMSE changes (s=0.20) per pipeline;
                            rows for the article table.
4. checks.txt               Numbers quoted in the article, recomputed.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'data'
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
REC = [f'P{i:02}' for i in range(7, 26)]

d = pd.read_csv(DATA / 'per_recording.csv.gz').merge(pd.read_csv(DATA / 'pipelines_25.csv'), on='pipeline_id')
d['filter'] = np.where(d.butter == 'yes', 'butterworth', np.where(d.fourier == 'yes', 'fourier', 'none'))
xy = d[(d.mask_protocol == 'xy') & d.pipeline_id.isin(REC)].copy()
xy['rank'] = xy.groupby(['file', 'state', 'severity']).rmse_xy.rank()


def eta2(df, value, group):
    tot = ((df[value] - df[value].mean()) ** 2).sum()
    within = ((df[value] - df.groupby(group)[value].transform('mean')) ** 2).sum()
    return 1 - within / tot


# 1 stage attribution
rows = []
for st, sev in [('original', 0.0), ('missing', .2), ('noise', .2), ('outliers', .2), ('combined', .2)]:
    q = xy[(xy.state == st) & np.isclose(xy.severity, sev)]
    row = {'state': st, 'severity': sev}
    for stage in ['mv', 'outlier', 'norm', 'filter', 'cap']:
        row[f'eta2_{stage}'] = eta2(q, 'rank', stage)
    for mv, v in q.groupby('mv')['rank'].median().items():
        row[f'median_rank_mv_{mv}'] = v
    rows.append(row)
pd.DataFrame(rows).round(3).to_csv(OUT / 'stage_attribution.csv', index=False)

# 2 normalisation share of metric deltas (within recording)
o = d[(d.state == 'original') & (d.mask_protocol == 'xy')].copy()
rows = []
for m in ['delta_path_length', 'delta_vel_mean', 'delta_vel_std', 'delta_sample_count',
          'delta_shannon_entropy', 'delta_gini_coeff', 'delta_lz_complexity']:
    o['c'] = o[m] - o.groupby('file')[m].transform('mean')          # remove recording level
    o['g'] = o.groupby(['file', 'norm'])[m].transform('mean') - o.groupby('file')[m].transform('mean')
    share = 1 - ((o['c'] - o['g']) ** 2).sum() / (o['c'] ** 2).sum()
    rows.append({'metric': m, 'within_recording_share_explained_by_norm': share})
pd.DataFrame(rows).round(3).to_csv(OUT / 'normalisation_share.csv', index=False)

# 3 pipeline profile
base = xy[xy.state == 'original'][['file', 'pipeline_id', 'rmse_xy']].rename(columns={'rmse_xy': 'b'})
pert = xy[(xy.state != 'original') & np.isclose(xy.severity, .2)].merge(base, on=['file', 'pipeline_id'])
pert['rel'] = 100 * (pert.rmse_xy / pert.b - 1)
prof = pert.groupby(['pipeline_id', 'state']).rel.median().unstack()[['missing', 'noise', 'outliers', 'combined']]
prof['rank_base'] = xy[xy.state == 'original'].groupby('pipeline_id')['rank'].median()
prof['rank_out'] = xy[(xy.state == 'outliers') & np.isclose(xy.severity, .2)].groupby('pipeline_id')['rank'].median()
cfg = pd.read_csv(DATA / 'pipelines_25.csv').set_index('pipeline_id')
prof = prof.join(cfg)
prof.round(3).to_csv(OUT / 'pipeline_profile.csv')
short = {'mean': 'mean', 'locf': 'LOCF', 'knn': 'KNN', 'iforest': 'IF', 'winsorize': 'wins.',
         'zscore': 'z', 'delete': 'del.', 'robust': 'robust', 'minmax': 'min--max'}


def fmt(v):
    return f'{v:+.1f}' if abs(v) >= .05 else f'{v:+.2f}'


with open(OUT / 'pipeline_profile_rows.tex', 'w') as fh:
    for p, r in prof.iterrows():
        filt = 'BW' if r.butter == 'yes' else ('FT' if r.fourier == 'yes' else '--')
        fh.write(f"{p} & {short[r.mv]} & {short[r.outlier]} & {filt} & {'yes' if r.cap == 'yes' else 'no'} & "
                 f"{r.rank_base:g} & {r.rank_out:g} & {fmt(r.missing)} & {fmt(r.noise)} & "
                 f"{fmt(r.outliers)} & {fmt(r.combined)} \\\\\n")

# 4 checks of numbers quoted in the article
lines = []
rk = pd.read_csv(DATA / 'ranking_per_recording.csv.gz')
st = rk[(rk.mask_protocol == 'xy') & np.isclose(rk.severity, .2)].groupby(['dataset_code', 'state']).spearman_rho.median().unstack()
lines.append('rank stability xy s=0.20 (dataset medians)\n' + st.round(3).to_string())
ds_med = (pert.groupby(['dataset_code', 'file', 'state']).rel.median()
          .groupby(['dataset_code', 'state']).median().unstack())
lines.append('relative RMSE change xy s=0.20 (dataset medians of recording medians)\n' + ds_med.round(1).to_string())
q = xy[xy.state == 'original'].pivot(index='file', columns='pipeline_id', values='rmse_xy')
lines.append(f'P14<P15 baseline: {(q.P14 < q.P15).sum()}, P15<P14: {(q.P15 < q.P14).sum()}, tie: {(q.P14 == q.P15).sum()}')
q = xy[(xy.state == 'outliers') & np.isclose(xy.severity, .2)].pivot(index='file', columns='pipeline_id', values='rmse_xy')
lines.append(f'P14<P15 outliers: {(q.P14 < q.P15).sum()}, P15<P14: {(q.P15 < q.P14).sum()}, tie: {(q.P14 == q.P15).sum()}')
p7 = xy[xy.pipeline_id == 'P07'].set_index(['file', 'state', 'severity']).rmse_xy
p22 = xy[xy.pipeline_id == 'P22'].set_index(['file', 'state', 'severity']).rmse_xy
lines.append(f'max |RMSE(P07)-RMSE(P22)| under XY: {(p7 - p22.reindex(p7.index)).abs().max():.2e}')
(OUT / 'checks.txt').write_text('\n\n'.join(lines))
print((OUT / 'checks.txt').read_text())
print(pd.read_csv(OUT / 'stage_attribution.csv').to_string())
print(pd.read_csv(OUT / 'normalisation_share.csv').to_string())
