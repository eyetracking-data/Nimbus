"""Figures for synth v3 (style matches the article figures)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from pathlib import Path

HERE = Path(__file__).resolve().parent; R = HERE / 'results'; F = HERE / 'figures'; F.mkdir(exist_ok=True)
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.labelsize': 7.5,
    'axes.titlesize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
    'axes.linewidth': .55, 'axes.edgecolor': '#65717A', 'axes.labelcolor': '#28343C',
    'text.color': '#28343C', 'xtick.color': '#28343C', 'ytick.color': '#28343C',
    'pdf.fonttype': 42, 'savefig.facecolor': 'white'})
INK = '#28343C'
BLUE, ORANGE, RUST = '#356A85', '#BC7845', '#A24D47'
# Same colour convention and heat-map style as 04_figures/scripts/make_figures.py:
# blue = towards lower error, red = towards higher error, cream = neutral;
# white cell borders, no frame, no colour-bar outline.
DIV = LinearSegmentedColormap.from_list('div', [RUST, '#F4F1EC', BLUE])
SEQ = LinearSegmentedColormap.from_list('seq', [BLUE, '#F4F1EC', RUST])
KLAB = {'baseline': 'Baseline', 'noise': 'Noise', 'spikes': 'Spikes', 'blinks': 'Blinks',
        'trackloss': 'Track loss', 'gaps': 'Gaps', 'mixed': 'Mixed', 'drift': 'Drift'}
MM = 1 / 25.4


def heat_panel(ax, h, cmap, norm, fmt, white, title, ylabels, fontsize=6.4, lw=.6):
    nr, nc = h.shape
    mesh = ax.pcolormesh(np.arange(nc + 1), np.arange(nr + 1), h.values, cmap=cmap, norm=norm,
                         edgecolors='white', linewidth=lw)
    ax.set(ylim=(nr, 0), xticks=np.arange(nc) + .5, yticks=np.arange(nr) + .5)
    ax.set_xticklabels([KLAB[c] for c in h.columns], rotation=30, ha='right', rotation_mode='anchor')
    ax.set_yticklabels(h.index if ylabels else [])
    ax.tick_params(length=0, pad=2.5)
    ax.set_title(title, loc='left', pad=5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for i in range(nr):
        for j in range(nc):
            v = h.values[i, j]
            ax.text(j + .5, i + .5, fmt(v), ha='center', va='center', fontsize=fontsize,
                    color='white' if white(v) else INK)
    return mesh


def colourbar(fig, mesh, rect, ticks, label):
    cb = fig.colorbar(mesh, cax=fig.add_axes(rect), ticks=ticks)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=6.8, length=2)
    cb.set_label(label, fontsize=7)


def save(fig, name):
    fig.savefig(F / f'{name}.pdf'); fig.savefig(F / f'{name}.png', dpi=300)
    plt.close(fig)


def rank_heatmaps():
    fig = plt.figure(figsize=(165 * MM, 150 * MM))
    norm = matplotlib.colors.Normalize(1, 25)
    for i, (f, title) in enumerate([('rmse', '(a) RMSE rank'), ('acc', '(b) Accuracy-error rank')]):
        h = pd.read_csv(R / f'table_A_rank_{f}_by_kind.csv', index_col=0)
        ax = fig.add_axes([.07 if i == 0 else .49, .1, .38, .85])
        mesh = heat_panel(ax, h, SEQ, norm, lambda v: f'{v:.0f}' if v == int(v) else f'{v:.1f}',
                          lambda v: v < 5 or v > 21, title, i == 0, fontsize=6.0, lw=.4)
    colourbar(fig, mesh, [.9, .1, .012, .85], [1, 5, 10, 15, 20, 25], 'Median rank (1 = best of 25)')
    save(fig, 'v3_pipeline_ranks_by_kind')


def variant_heatmap():
    t = pd.read_csv(R / 'table_B_variants_by_kind.csv', header=[0, 1], index_col=0)
    fig = plt.figure(figsize=(165 * MM, 66 * MM))
    for i, (key, title) in enumerate([('rho RMSE', r'(a) $\rho$(score, $-$RMSE)'),
                                      ('rho Accuracy', r'(b) $\rho$(score, $-$accuracy error)')]):
        ax = fig.add_axes([.275 if i == 0 else .58, .21, .285, .69])
        mesh = heat_panel(ax, t[key], DIV, TwoSlopeNorm(0, -1, 1), lambda v: f'{v:.2f}',
                          lambda v: abs(v) > .6, title, i == 0, fontsize=5.6)
    colourbar(fig, mesh, [.89, .21, .012, .69], [-1, -.5, 0, .5, 1], 'Median within-recording Spearman ρ')
    save(fig, 'v3_variants_by_kind')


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
    plt.close(fig)


if __name__ == '__main__':
    rank_heatmaps(); variant_heatmap(); variant_bars(); print('figures written to', F)
