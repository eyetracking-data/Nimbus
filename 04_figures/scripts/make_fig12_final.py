"""Final Figures 1 and 2 (pastel scheme; icons drawn directly, no frames).
Writes output/fig1_ablauf.pdf and output/fig2_hamming.pdf (+ PNG previews)."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
from make_fig12 import INK, GREY, LINE, W_IN, box, arrow, save, STAGES, FIELDS, RECIPES, SCORES, hamming
from make_fig12_v2 import SCHEMES, DIMS, trace
import make_fig12_v3 as V3

S = SCHEMES['pastel']


def icon(ax, kind, cx, cy, w, h, col, base):
    """Line pictograms in the style of the input trace: ink lines, stage colour for the key element."""
    X = lambda u: cx - w / 2 + u * w
    Y = lambda v: cy - h / 2 + v * h
    if kind == 'MV':        # sample sequence with missing samples (open circles) being filled
        u = np.linspace(.04, .96, 11); v = .5 + .22 * np.sin(u * 5.5)
        miss = np.zeros(11, bool); miss[4:7] = True
        ax.plot(X(u[:5]), Y(v[:5]), color=INK, lw=.8, zorder=6); ax.plot(X(u[6:]), Y(v[6:]), color=INK, lw=.8, zorder=6)
        ax.plot(X(u[3:8]), Y(v[3:8]), color=col, lw=.8, ls=(0, (1.2, 1.2)), zorder=6)
        ax.scatter(X(u[~miss]), Y(v[~miss]), s=5, color=INK, zorder=7, lw=0)
        ax.scatter(X(u[miss]), Y(v[miss]), s=6, facecolors='white', edgecolors=col, lw=.8, zorder=7)
    elif kind == 'OUT':     # trace with one spike, spike marked in stage colour
        rng = np.random.default_rng(5); u = np.linspace(0, 1, 40); v = .35 + .05 * rng.normal(size=40)
        v[22] = .95
        ax.plot(X(u), Y(v), color=INK, lw=.8, zorder=6)
        ax.add_patch(Circle((X(u[22]), Y(.95)), .0058, fc='none', ec=col, lw=.9, zorder=7))
    elif kind == 'CAP':     # trace clipped at dashed screen bounds
        u = np.linspace(0, 1, 80); v = .5 + .62 * np.sin(u * 2 * np.pi)
        ax.plot([X(0), X(1)], [Y(.9), Y(.9)], color=col, lw=.8, ls=(0, (2, 1.5)), zorder=6)
        ax.plot([X(0), X(1)], [Y(.1), Y(.1)], color=col, lw=.8, ls=(0, (2, 1.5)), zorder=6)
        ax.plot(X(u), Y(v), color=GREY, lw=.6, alpha=.5, zorder=5)
        ax.plot(X(u), Y(np.clip(v, .1, .9)), color=INK, lw=.9, zorder=6)
    elif kind == 'NORM':    # wide, off-centre distribution rescaled to a narrow centred one
        u = np.linspace(0, 1, 120)
        ax.plot(X(u), Y(.08 + .5 * np.exp(-((u - .66) / .2) ** 2)), color=GREY, lw=.8, zorder=6)
        ax.plot(X(u), Y(.08 + .88 * np.exp(-((u - .36) / .09) ** 2)), color=col, lw=1.0, zorder=6)
        ax.plot([X(0), X(1)], [Y(.08), Y(.08)], color=INK, lw=.6, zorder=6)
    elif kind == 'FILTER':  # noisy trace and smoothed trace
        rng = np.random.default_rng(2); u = np.linspace(0, 1, 70); base = .5 + .28 * np.sin(u * 7)
        ax.plot(X(u), Y(base + rng.normal(0, .09, 70)), color=GREY, lw=.6, zorder=5)
        ax.plot(X(u), Y(base), color=col, lw=1.1, zorder=6)
    elif kind == 'METRIC':  # before/after bar pairs
        for i, (a, b) in enumerate([(.55, .35), (.85, .6), (.4, .55), (.7, .45)]):
            ax.add_patch(Rectangle((X(.03 + i * .25), Y(.05)), .09 * w, a * .9 * h, fc=GREY, ec='none', zorder=6))
            ax.add_patch(Rectangle((X(.13 + i * .25), Y(.05)), .09 * w, b * .9 * h, fc=col, ec='none', zorder=6))
        ax.plot([X(0), X(1)], [Y(.05), Y(.05)], color=INK, lw=.6, zorder=6)


def fig1():
    fig = plt.figure(figsize=(W_IN, 2.28)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .351); ax.axis('off')
    top, bot = .345, .008
    fi, ei, ti = S['IN']
    box(ax, 0, bot, .118, top - bot, fi, ei)
    ax.text(.059, top - .027, 'Input', ha='center', fontsize=8, weight='bold', color=ti)
    trace(ax, .014, top - .125, .09, .075, ei)
    ax.text(.059, .15, 'ordered\n$(t,x,y)$ series', ha='center', va='top', fontsize=6.8, linespacing=1.3)
    ax.text(.059, .045, 'gaps, spikes, noise', ha='center', fontsize=5.6, color=GREY, style='italic')
    x0, cw, gap = .145, .118, .012
    ax.add_patch(FancyBboxPatch((x0 - .006, bot - .006), 5 * cw + 4 * gap + .012, top - bot + .012,
                                boxstyle='round,pad=0,rounding_size=.012', fc='#FAFAFA', ec='#E1E5E8', lw=.6, zorder=1))
    for k, (key, nm, alts) in enumerate(STAGES):
        f, e, t = S[key]; x = x0 + k * (cw + gap)
        box(ax, x, bot, cw, top - bot, f, e, lw=.7)
        hy = top - .027
        ax.add_patch(Circle((x + .017, hy), .0105, fc=e, ec='none', zorder=4))
        ax.text(x + .017, hy, str(k + 1), ha='center', va='center', fontsize=6.6, color='white', weight='bold', zorder=5)
        ax.text(x + .032, hy, key, va='center', fontsize=7.8, weight='bold', color=t)
        icon(ax, key, x + cw / 2, top - .075, .066, .042, t, f)
        ax.text(x + cw / 2, top - .118, nm, ha='center', va='center', fontsize=6.9)
        for j, a in enumerate(alts):
            yy = top - .165 - j * .037
            box(ax, x + .008, yy, cw - .016, .029, 'white', e, lw=.5)
            ax.text(x + cw / 2, yy + .0145, a, ha='center', va='center', fontsize=6.0)
        ax.text(x + cw / 2, bot + .012, f'× {len(alts)}' if k else f'{len(alts)}', ha='center', fontsize=7.5, color=t, weight='bold')
        if k < 4:
            arrow(ax, x + cw + .001, hy, x + cw + gap - .001, hy, ms=6)
    arrow(ax, .119, top - .027, x0 - .007, top - .027, ms=6)
    xo = x0 + 5 * (cw + gap) - gap + .015; wo = 1 - xo
    arrow(ax, xo - .009, top - .027, xo, top - .027, ms=6)
    fo, eo, to = S['OUTP']
    box(ax, xo, bot, wo, top - bot, fo, eo)
    ax.text(xo + wo / 2, top - .027, 'Metrics before/after', ha='center', va='center', fontsize=7.4, weight='bold', color=to)
    icon(ax, 'METRIC', xo + wo / 2, top - .075, .07, .04, to, fo)
    yy = top - .108
    for dname, ms in DIMS:
        ax.add_patch(Rectangle((xo + .012, yy - .0128 * len(ms) - .014), .0035, .0128 * len(ms) + .012, color=eo, lw=0, zorder=3))
        ax.text(xo + .021, yy - .001, dname, fontsize=6.2, color=to, weight='bold', va='top')
        for m in ms:
            yy -= .0128; ax.text(xo + .021, yy - .002, m, fontsize=6.0, va='top')
        yy -= .022
    save(fig, 'fig1_ablauf')


def fig2():
    V3.fig2(1, 'fig2_hamming', note=False)


if __name__ == '__main__':
    fig1(); fig2(); print('ok')
