"""Regenerate all data figures of the NIMBUS journal article in one common style.

Reads only the verified primary data in the project folder:
  01_intrinsic_audit/results/results_full_eval/metrics_per_file_8metrics.csv
  01_intrinsic_audit/results/score/score_as_published.csv   (run nimbus_score.py first)
  02_reconstruction_benchmark/data/per_recording.csv.gz
  02_reconstruction_benchmark/data/ranking_per_recording.csv.gz
  02_reconstruction_benchmark/data/pipelines_25.csv
  02_reconstruction_benchmark/results/tables/paper_all_metric_rmse_correlations_by_dataset_mask_condition.csv

Writes PDFs to ../output/. Figure widths equal the text width of the
Elsevier cas-sc template at 12 pt (165 mm), so text in the figures is printed
at its nominal size (7-8 pt). The two diagrams (ablauf.pdf, hamming_auswahl.pdf)
are not generated here.

Usage: python make_figures.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent
PROJ = HERE.parents[1]
ORIG = PROJ / '01_intrinsic_audit' / 'results'
EXT = PROJ / '02_reconstruction_benchmark'
OUT = HERE.parent / 'output'
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- style ----
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.labelsize': 7.5,
    'axes.titlesize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
    'axes.linewidth': .55, 'axes.edgecolor': '#65717A', 'axes.labelcolor': '#28343C',
    'text.color': '#28343C', 'xtick.color': '#28343C', 'ytick.color': '#28343C',
    'grid.color': '#E2E6E8', 'grid.linewidth': .45, 'lines.linewidth': 1.15,
    'lines.markersize': 3.2, 'pdf.fonttype': 42, 'savefig.facecolor': 'white'})
INK = '#28343C'
BLUE, TEAL, ORANGE, PURPLE, OLIVE, RUST = '#356A85', '#3C8575', '#BC7845', '#89739C', '#8B8747', '#A24D47'
DS = ['d1', 'd2', 'd5', 'd6', 'd7']
DS_NAMES = ['EyeT4Empathy', 'Autism', 'ETDD70', 'Hollywood', 'Desktop']
DS_SHORT = ['EyeT4', 'Autism', 'ETDD70', 'Hollywood', 'Desktop']
DS_COLORS = dict(zip(DS, [BLUE, ORANGE, TEAL, PURPLE, OLIVE]))
DS_MARKERS = dict(zip(DS, ['o', 's', '^', 'D', 'v']))
STATES = ['missing', 'noise', 'outliers', 'combined']
STATE_NAMES = ['Missingness', 'Noise', 'Outliers', 'Combined']
MET = ['path_length', 'vel_mean', 'vel_std', 'sample_count', 'shannon_entropy',
       'kl_divergence', 'gini_coeff', 'lz_complexity']
MET_NAMES = ['Path length', 'Mean velocity', 'Velocity SD', 'Sample count',
             'Shannon entropy', 'KL divergence', 'Gini coefficient', 'Lempel–Ziv']
PIDS = [f'P{i:02}' for i in range(1, 26)]
REC = PIDS[6:]                                   # reconstruction-capable P07-P25
# Colour convention for all heat maps of the article (also figures_v3.py):
# red = towards higher reconstruction error, blue = towards lower error, cream = neutral.
CREAM = '#F4F1EC'
CORR = LinearSegmentedColormap.from_list('signed', [BLUE, CREAM, RUST], N=256)   # rho(dM, RMSE)
ERR = LinearSegmentedColormap.from_list('error', [CREAM, RUST], N=256)          # RMSE increase
RANK = LinearSegmentedColormap.from_list('rank', [BLUE, CREAM, RUST], N=256)     # 1 = lowest RMSE
MM = 1 / 25.4


def fig(w, h):
    return plt.figure(figsize=(w * MM, h * MM))


def clean(ax, grid='y'):
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(width=.5, length=2.5, pad=2.5)
    ax.set_axisbelow(True)
    if grid:
        ax.grid(axis=grid)


def save(f, name):
    f.savefig(OUT / f'{name}.pdf')
    plt.close(f)
    print('wrote', name)


def heat_text(ax, arr, fmt, light_above):
    for r in range(arr.shape[0]):
        for k in range(arr.shape[1]):
            v = arr[r, k]
            ax.text(k + .5, r + .5, fmt(v), ha='center', va='center', fontsize=6.6,
                    color='white' if light_above(v) else INK)


# ------------------------------------------------------------ load data ----
cfg = pd.read_csv(EXT / 'data' / 'pipelines_25.csv').set_index('pipeline_id')
audit = pd.read_csv(ORIG / 'results_full_eval' / 'metrics_per_file_8metrics.csv')
score = pd.read_csv(ORIG / 'score' / 'score_as_published.csv', index_col=0)
rec = pd.read_csv(EXT / 'data' / 'per_recording.csv.gz')
rnk = pd.read_csv(EXT / 'data' / 'ranking_per_recording.csv.gz')
cor = pd.read_csv(EXT / 'results' / 'tables' /
                  'paper_all_metric_rmse_correlations_by_dataset_mask_condition.csv')

# ------------------------------------------- 1 screening score (ADBIS) ----
s = score.sort_values('adjusted', ascending=False)
f = fig(165, 55)
ax = f.add_axes([.075, .27, .915, .60])
x = np.arange(len(s))
is_if = s['isolation_forest'].astype(bool).to_numpy()
ax.bar(x[is_if], s['mean_equal_dataset'][is_if], width=.68, facecolor='none',
       edgecolor=BLUE, linewidth=.7, linestyle=(0, (2, 1.5)), zorder=2)
ax.bar(x, s['adjusted'], width=.68, color=np.where(is_if, ORANGE, BLUE), zorder=3)
ax.axhline(0, color=INK, lw=.6)
ax.set(xticks=x, xlim=(-.7, len(s) - .3), ylabel='Screening score')
ax.set_xticklabels(s.index, rotation=90)
clean(ax)
ax.legend(handles=[Patch(color=BLUE, label='Score (no Isolation Forest)'),
                   Patch(color=ORANGE, label='Isolation Forest, after 0.2 deduction'),
                   Patch(facecolor='none', edgecolor=BLUE, linestyle=(0, (2, 1.5)),
                         label='Isolation Forest, before deduction')],
          loc='lower center', bbox_to_anchor=(.5, 1.0), frameon=False, fontsize=6.8, ncol=3,
          handlelength=1.6, columnspacing=1.6)
save(f, 'screening_score')

# ------------------------------------------- 2 Gini / LZ (ADBIS) ----------
g = audit.groupby('pipeline_id').delta_gini_coeff.agg(['mean', 'std']).reindex(PIDS)
f = fig(165, 80)
ax = f.add_axes([.085, .58, .9, .34])
ax.bar(np.arange(25), g['mean'] / g['std'], color=BLUE, width=.66)
ax.axhline(0, color=INK, lw=.55)
ax.set(xlim=(-.7, 24.7), xticks=[], ylabel='Mean ΔGini / SD')
ax.set_title('(a) Standardised Gini change', loc='left', pad=4)
clean(ax)
ax = f.add_axes([.085, .17, .9, .32])
ax.boxplot([audit.loc[audit.pipeline_id == p, 'delta_lz_complexity'].dropna() for p in PIDS],
           positions=np.arange(25), widths=.5, patch_artist=True, showfliers=False, whis=1.5,
           boxprops={'facecolor': '#DCE8ED', 'edgecolor': BLUE, 'linewidth': .6},
           medianprops={'color': BLUE, 'linewidth': 1}, whiskerprops={'color': BLUE, 'linewidth': .55},
           capprops={'color': BLUE, 'linewidth': .55})
ax.axhline(0, color=INK, lw=.55)
ax.set(xlim=(-.7, 24.7), xticks=np.arange(25), ylabel='ΔLempel–Ziv')
ax.set_xticklabels(PIDS, rotation=90)
ax.set_title('(b) Recording-level Lempel–Ziv change', loc='left', pad=4)
clean(ax)
save(f, 'gini_lz')

# ------------------------------------ 3 metric-RMSE association heatmap ---
q = cor[(cor.mask_protocol == 'xy') & np.isclose(cor.severity, .2) & (cor.delta_type == 'signed')]
f = fig(165, 104)
for i, (st, title) in enumerate(zip(STATES, ['Added missingness', 'Gaussian noise',
                                              'Coordinate outliers', 'Combined disturbances'])):
    arr = (q[q.state == st].pivot(index='metric', columns='dataset_code', values='median_spearman')
           .reindex(index=MET, columns=DS).to_numpy())
    ax = f.add_axes([.155 if i % 2 == 0 else .565, .585 if i < 2 else .115, .28, .32])
    mesh = ax.pcolormesh(np.arange(6), np.arange(9), arr, cmap=CORR, vmin=-1, vmax=1,
                         edgecolors='white', linewidth=.6)
    ax.set(ylim=(8, 0), xticks=np.arange(5) + .5, yticks=np.arange(8) + .5)
    ax.set_yticklabels(MET_NAMES if i % 2 == 0 else [])
    ax.set_xticklabels(DS_SHORT, rotation=30, ha='right', rotation_mode='anchor')
    ax.tick_params(length=0, pad=2.5)
    ax.set_title(f'({chr(97 + i)}) {title}', loc='left', pad=5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    heat_text(ax, arr, lambda v: f'{v:+.2f}' if abs(v) >= .005 else '0.00', lambda v: abs(v) >= .7)
cax = f.add_axes([.875, .115, .012, .79])
cb = f.colorbar(mesh, cax=cax, ticks=[-1, -.5, 0, .5, 1])
cb.outline.set_visible(False)
cb.ax.tick_params(labelsize=6.8, length=2)
cb.set_label('Median within-recording Spearman ρ (ΔM vs. RMSE)', fontsize=7)
save(f, 'metrik_rmse_korrelationen')

# --------------------------------------------- 4 relative RMSE change ----
xy = rec[(rec.mask_protocol == 'xy') & rec.pipeline_id.isin(REC)]
base = xy[xy.state == 'original'][['file', 'pipeline_id', 'rmse_xy']].rename(columns={'rmse_xy': 'b'})
pert = xy[(xy.state != 'original') & np.isclose(xy.severity, .2)].merge(base, on=['file', 'pipeline_id'])
pert['rel'] = 100 * (pert.rmse_xy / pert.b - 1)
arr = (pert.groupby(['dataset_code', 'file', 'state']).rel.median()
       .groupby(['dataset_code', 'state']).median().unstack().reindex(index=DS, columns=STATES).T.to_numpy())
f = fig(165, 40)
ax = f.add_axes([.13, .17, .72, .78])
mesh = ax.pcolormesh(np.arange(6), np.arange(5), arr, cmap=ERR, vmin=0, vmax=220,
                     edgecolors='white', linewidth=.8)
ax.set(ylim=(4, 0), xticks=np.arange(5) + .5, yticks=np.arange(4) + .5)
ax.set_xticklabels(DS_NAMES)
ax.set_yticklabels(STATE_NAMES)
ax.tick_params(length=0, pad=3)
for sp in ax.spines.values():
    sp.set_visible(False)
heat_text(ax, arr, lambda v: f'{v:+.1f}%', lambda v: v > 140)
cax = f.add_axes([.875, .17, .012, .78])
cb = f.colorbar(mesh, cax=cax, ticks=[0, 100, 200])
cb.outline.set_visible(False)
cb.ax.tick_params(labelsize=6.8, length=2)
cb.set_label('RMSE change (%)', fontsize=7)
save(f, 'rmse_aenderungen')

# --------------------------------------------- 5 rank stability ----------
r = rnk[rnk.mask_protocol == 'xy'].groupby(['dataset_code', 'state', 'severity']).spearman_rho.median()
f, axs = plt.subplots(1, 4, figsize=(165 * MM, 50 * MM), sharey=True)
f.subplots_adjust(left=.075, right=.99, bottom=.36, top=.88, wspace=.12)
for ax, st, title in zip(axs, STATES, STATE_NAMES):
    for d in DS:
        v = r.loc[(d, st)].sort_index()
        ax.plot(v.index, v.values, color=DS_COLORS[d], marker=DS_MARKERS[d], clip_on=False)
    ax.axhline(0, color=INK, lw=.5)
    ax.set(title=title, xticks=[.05, .1, .2], xticklabels=['0.05', '0.10', '0.20'], ylim=(-.2, 1.03))
    ax.set_xlabel('Nominal level s', fontsize=7)
    clean(ax)
axs[0].set_ylabel('Rank stability (ρ)')
f.legend(handles=[Line2D([0], [0], color=DS_COLORS[d], marker=DS_MARKERS[d], label=n)
                  for d, n in zip(DS, DS_NAMES)],
         loc='lower center', ncol=5, frameon=False, fontsize=7, bbox_to_anchor=(.53, 0))
save(f, 'rangstabilitaet')

# --------------------------------------------- 6 rank map -----------------
xy = xy.copy()
xy['rk'] = xy.groupby(['file', 'state', 'severity']).rmse_xy.rank()
mv_short = {'mean': 'mean', 'locf': 'LOCF', 'knn': 'KNN'}
labels = [f"{p} · {mv_short[cfg.loc[p, 'mv']]}" + (' · cap' if cfg.loc[p, 'cap'] == 'yes' else '')
          for p in REC]
f = fig(165, 98)
for i, (st, sev, title) in enumerate([('original', 0., '(a) Masked baseline'),
                                      ('outliers', .2, '(b) Coordinate outliers, s = 0.20')]):
    sub = xy[(xy.state == st) & np.isclose(xy.severity, sev)]
    arr = (sub.groupby(['pipeline_id', 'dataset_code']).rk.median().unstack()
           .reindex(index=REC, columns=DS).to_numpy())
    ax = f.add_axes([.155 if i == 0 else .54, .16, .34, .76])
    mesh = ax.pcolormesh(np.arange(6), np.arange(20), arr, cmap=RANK, vmin=1, vmax=19,
                         edgecolors='white', linewidth=.4)
    ax.set(ylim=(19, 0), xticks=np.arange(5) + .5, yticks=np.arange(19) + .5)
    ax.set_yticklabels(labels if i == 0 else [], fontsize=6.6)
    ax.set_xticklabels(DS_SHORT, rotation=30, ha='right', rotation_mode='anchor')
    ax.tick_params(length=0, pad=2.5)
    ax.set_title(title, loc='left', pad=5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    heat_text(ax, arr, lambda v: f'{v:.0f}' if v == int(v) else f'{v:.1f}', lambda v: v < 4 or v > 16)
    for p in ['P14', 'P15']:
        ax.add_patch(Rectangle((0, REC.index(p)), 5, 1, fill=False, edgecolor=INK, linewidth=.9))
cax = f.add_axes([.905, .16, .012, .76])
cb = f.colorbar(mesh, cax=cax, ticks=[1, 5, 10, 15, 19])
cb.outline.set_visible(False)
cb.ax.tick_params(labelsize=6.8, length=2)
cb.set_label('Median rank (1 = lowest RMSE)', fontsize=7)
save(f, 'pipeline_raenge')
