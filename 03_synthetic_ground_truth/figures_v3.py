"""Figures for synth v3 (style matches the article figures)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from pathlib import Path

HERE = Path(__file__).resolve().parent; R = HERE / 'results'; F = HERE / 'figures'; F.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.titlesize': 8,
                     'axes.linewidth': 0.6, 'savefig.dpi': 300})
BLUE, ORANGE, RUST = '#356A85', '#BC7845', '#A24D47'
# Same colour convention as 04_figures/scripts/make_figures.py:
# blue = towards lower error, red = towards higher error, cream = neutral.
DIV = LinearSegmentedColormap.from_list('div', [RUST, '#F4F1EC', BLUE])
SEQ = LinearSegmentedColormap.from_list('seq', [BLUE, '#F4F1EC', RUST])
KLAB = {'baseline': 'Baseline', 'noise': 'Noise', 'spikes': 'Spikes', 'blinks': 'Blinks',
        'trackloss': 'Track loss', 'gaps': 'Gaps', 'mixed': 'Mixed', 'drift': 'Drift'}


def rank_heatmaps():
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 5.2), sharey=True)
    for ax, f, title in zip(axes, ['rmse', 'acc'], ['RMSE rank', 'Accuracy-error rank']):
        h = pd.read_csv(R / f'table_A_rank_{f}_by_kind.csv', index_col=0)
        im = ax.imshow(h.values, cmap=SEQ, vmin=1, vmax=25, aspect='auto')
        ax.set_xticks(range(h.shape[1])); ax.set_xticklabels([KLAB[c] for c in h.columns], rotation=45, ha='right')
        ax.set_yticks(range(h.shape[0])); ax.set_yticklabels(h.index)
        for i in range(h.shape[0]):
            for j in range(h.shape[1]):
                v = h.values[i, j]; ax.text(j, i, f'{v:.0f}', ha='center', va='center', fontsize=5.6,
                                            color='white' if (v < 6 or v > 20) else '#222')
        ax.set_title(title)
    cb = fig.colorbar(im, ax=axes, fraction=0.03, pad=0.02); cb.set_label('median rank (1 = best of 25)')
    fig.savefig(F / 'v3_pipeline_ranks_by_kind.pdf', bbox_inches='tight'); fig.savefig(F / 'v3_pipeline_ranks_by_kind.png', bbox_inches='tight')


def variant_heatmap():
    t = pd.read_csv(R / 'table_B_variants_by_kind.csv', header=[0, 1], index_col=0)
    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.9), sharey=True)
    for ax, key in zip(axes, ['rho RMSE', 'rho Accuracy']):
        h = t[key]
        im = ax.imshow(h.values, cmap=DIV, norm=TwoSlopeNorm(0, -1, 1), aspect='auto')
        ax.set_xticks(range(h.shape[1])); ax.set_xticklabels([KLAB[c] for c in h.columns], rotation=45, ha='right')
        ax.set_yticks(range(h.shape[0])); ax.set_yticklabels(h.index)
        for i in range(h.shape[0]):
            for j in range(h.shape[1]):
                v = h.values[i, j]; ax.text(j, i, f'{v:.2f}', ha='center', va='center', fontsize=5.8,
                                            color='white' if abs(v) > 0.6 else '#222')
        ax.set_title({'rho RMSE': r'$\rho$(score, $-$RMSE)', 'rho Accuracy': r'$\rho$(score, $-$accuracy error)'}[key])
    cb = fig.colorbar(im, ax=axes, fraction=0.03, pad=0.02); cb.set_label('median within-case Spearman')
    fig.savefig(F / 'v3_variants_by_kind.pdf', bbox_inches='tight'); fig.savefig(F / 'v3_variants_by_kind.png', bbox_inches='tight')


def variant_bars():
    B = pd.read_csv(R / 'table_B_variants.csv', index_col=0)
    names = [n for n in B.index if n.startswith('M') or n.startswith('Reference')]
    cols = ['rho RMSE', 'rho Accuracy', 'rho Precision', 'rho Saccade F1']
    fig, ax = plt.subplots(figsize=(6.5, 2.6))
    x = np.arange(len(names)); w = 0.2
    for i, (c, col) in enumerate(zip(cols, [BLUE, ORANGE, '#3C8575', '#6E5A8A'])):
        ax.bar(x + (i - 1.5) * w, B.loc[names, c], w, color=col, label=c.replace('rho ', ''))
    ax.axhline(0, color='#444', lw=0.6); ax.set_xticks(x)
    ax.set_xticklabels([n.split(' ')[0] if n.startswith('M') else 'PL only' for n in names])
    ax.set_ylabel('median within-case Spearman'); ax.set_ylim(-1, 1)
    ax.legend(ncol=4, frameon=False, loc='upper left', fontsize=6.5)
    for s in ['top', 'right']: ax.spines[s].set_visible(False)
    fig.savefig(F / 'v3_variants_overall.pdf', bbox_inches='tight'); fig.savefig(F / 'v3_variants_overall.png', bbox_inches='tight')


if __name__ == '__main__':
    rank_heatmaps(); variant_heatmap(); variant_bars(); print('figures written to', F)
