"""Round 3 for Figures 1 and 2 (pastel scheme of round 2, variant v1).

Figure 1: small pictograms per stage (two attempts: icons in the header vs.
icons as a strip below the header).
Figure 2: the red/blue bar panel is replaced by compact score columns next to
the bit rows (two attempts: numeric columns vs. columns with a small q-dot scale).
Writes output/entwurf3_fig1_v1/v2 and entwurf3_fig2_v1/v2 (.pdf/.png).
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, FancyBboxPatch
from make_fig12 import (INK, GREY, LINE, W_IN, box, arrow, save, STAGES, FIELDS, RECIPES, SCORES, hamming)
from make_fig12_v2 import SCHEMES, DIMS, trace

S = SCHEMES['pastel']


# ------------------------------------------------------------------ pictograms
def icon(ax, kind, cx, cy, w, h, col):
    """Draw a small pictogram centred at (cx, cy) within w x h (data units)."""
    x0, y0 = cx - w / 2, cy - h / 2
    X = lambda u: x0 + u * w
    Y = lambda v: y0 + v * h
    lw = .8
    if kind == 'MV':                     # signal with a gap, bridged by a dotted line
        u = np.linspace(0, .38, 12); ax.plot(X(u), Y(.45 + .12 * np.sin(u * 14)), color=INK, lw=lw, zorder=6)
        u = np.linspace(.62, 1, 12); ax.plot(X(u), Y(.45 + .12 * np.sin(u * 14)), color=INK, lw=lw, zorder=6)
        ax.plot([X(.38), X(.62)], [Y(.45 + .12 * np.sin(.38 * 14)), Y(.45 + .12 * np.sin(.62 * 14))],
                color=col, lw=lw, ls=(0, (1, 1.2)), zorder=6)
    elif kind == 'OUT':                  # cloud of points with one circled outlier
        rng = np.random.default_rng(4); px = rng.uniform(.1, .6, 9); py = rng.uniform(.15, .55, 9)
        ax.scatter(X(px), Y(py), s=1.6, color=INK, zorder=6, lw=0)
        ax.scatter([X(.85)], [Y(.85)], s=2.2, color=col, zorder=6, lw=0)
        ax.add_patch(Circle((X(.85), Y(.85)), .0055, fc='none', ec=col, lw=.6, zorder=6))
    elif kind == 'CAP':                  # screen frame, trace clipped at the border
        ax.add_patch(Rectangle((X(.08), Y(.1)), .84 * w, .75 * h, fc='white', ec=INK, lw=.6, zorder=6))
        u = np.linspace(.08, .92, 20); v = .45 + .55 * np.sin((u - .08) * 7.5)
        ax.plot(X(u), Y(np.clip(v, .1, .85)), color=col, lw=lw, zorder=7)
    elif kind == 'NORM':                 # wide range mapped onto a unit range
        ax.plot([X(0), X(1)], [Y(.8), Y(.8)], color=INK, lw=lw, zorder=6)
        ax.plot([X(.3), X(.7)], [Y(.2), Y(.2)], color=col, lw=lw * 1.4, zorder=6)
        for a, b in [(0, .3), (1, .7)]:
            ax.add_patch(FancyArrowPatch((X(a), Y(.75)), (X(b), Y(.27)), arrowstyle='-|>', mutation_scale=3.5,
                                         color=GREY, lw=.5, zorder=6))
    elif kind == 'FILTER':               # noisy line becomes smooth
        u = np.linspace(0, 1, 40); rng = np.random.default_rng(2)
        ax.plot(X(u), Y(.62 + .1 * np.sin(u * 6) + rng.normal(0, .07, 40)), color=GREY, lw=.5, zorder=6)
        ax.plot(X(u), Y(.35 + .1 * np.sin(u * 6)), color=col, lw=lw * 1.2, zorder=6)
    elif kind == 'METRIC':               # small bar chart (before vs. after)
        for i, (a, b) in enumerate([(.55, .35), (.8, .6), (.4, .5)]):
            ax.add_patch(Rectangle((X(.08 + i * .32), Y(.1)), .1 * w, a * h, fc=GREY, ec='none', zorder=6))
            ax.add_patch(Rectangle((X(.2 + i * .32), Y(.1)), .1 * w, b * h, fc=col, ec='none', zorder=6))


# ------------------------------------------------------------------ Figure 1
def fig1(variant, name):
    fig = plt.figure(figsize=(W_IN, 2.62)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .403); ax.axis('off')
    top = .38
    fi, ei, ti = S['IN']
    box(ax, 0, .07, .118, top - .07, fi, ei)
    ax.text(.059, top - .027, 'Input', ha='center', fontsize=8, weight='bold', color=ti)
    trace(ax, .012, .225, .094, .1, ei)
    ax.text(.059, .185, 'ordered\n$(t,x,y)$ series', ha='center', va='top', fontsize=6.8, linespacing=1.3)
    ax.text(.059, .095, 'gaps · spikes · noise', ha='center', fontsize=6, color=GREY, style='italic')
    x0, cw, gap = .145, .118, .012
    ax.add_patch(FancyBboxPatch((x0 - .006, .062), 5 * cw + 4 * gap + .012, top - .062 + .008,
                                boxstyle='round,pad=0,rounding_size=.012', fc='#FAFAFA', ec='#E1E5E8', lw=.6, zorder=1))
    for k, (key, nm, alts) in enumerate(STAGES):
        f, e, t = S[key]; x = x0 + k * (cw + gap)
        box(ax, x, .07, cw, top - .07, f, e, lw=.7)
        hy = top - .027
        ax.add_patch(Circle((x + .017, hy), .0105, fc=e, ec='none', zorder=4))
        ax.text(x + .017, hy, str(k + 1), ha='center', va='center', fontsize=6.6, color='white', weight='bold', zorder=5)
        ax.text(x + .032, hy, key, va='center', fontsize=7.8, weight='bold', color=t)
        if variant == 1:                 # icon in the free bottom-left corner, next to the count
            box(ax, x + .008, .074, .036, .03, 'white', e, lw=.5, r=.006, z=5)
            icon(ax, key, x + .026, .089, .027, .021, t)
            ny = top - .067; ay0 = top - .118
        else:                            # icon strip under the header
            box(ax, x + .025, top - .088, cw - .05, .04, 'white', e, lw=.5, r=.008, z=5)
            icon(ax, key, x + cw / 2, top - .068, .05, .03, t)
            ny = top - .105; ay0 = top - .155
        ax.text(x + cw / 2, ny, nm, ha='center', va='center', fontsize=6.9)
        step = .041 if variant == 1 else .038
        for j, a in enumerate(alts):
            yy = ay0 - j * step
            box(ax, x + .008, yy, cw - .016, .031 if variant == 1 else .029, 'white', e, lw=.5)
            ax.text(x + cw / 2, yy + (.0155 if variant == 1 else .0145), a, ha='center', va='center', fontsize=6.0)
        ax.text(x + (cw - .02 if variant == 1 else cw / 2), .082, f'× {len(alts)}' if k else f'{len(alts)}',
                ha='right' if variant == 1 else 'center', fontsize=7.5, color=t, weight='bold')
        if k < 4:
            arrow(ax, x + cw + .001, hy, x + cw + gap - .001, hy, ms=6)
    arrow(ax, .119, top - .027, x0 - .001, top - .027, ms=6)
    ax.text(x0 + cw / 2, .045, 'inactive in the audit', ha='center', fontsize=5.8, color=GREY, style='italic')
    ax.text(x0 + 2 * (cw + gap) + cw / 2, .045, 'native coordinates', ha='center', fontsize=5.8, color=GREY, style='italic')
    xo = x0 + 5 * (cw + gap) - gap + .015; wo = 1 - xo
    arrow(ax, xo - .014, top - .027, xo, top - .027, ms=6)
    fo, eo, to = S['OUTP']
    box(ax, xo, .07, wo, top - .07, fo, eo)
    ax.text(xo + .01, top - .027, 'Metrics before/after', va='center', fontsize=7.4, weight='bold', color=to)
    box(ax, xo + wo - .045, .074, .036, .03, 'white', eo, lw=.5, r=.006, z=5) if variant == 1 else None
    icon(ax, 'METRIC', xo + wo - .027, .089, .027, .021, to) if variant == 1 else icon(ax, 'METRIC', xo + wo - .03, .095, .034, .03, to)
    yy = top - .062
    for dname, ms in DIMS:
        ax.add_patch(Rectangle((xo + .008, yy - .0135 * len(ms) - .015), .0035, .0135 * len(ms) + .013, color=eo, lw=0, zorder=3))
        ax.text(xo + .017, yy - .002, dname, fontsize=6.3, color=to, weight='bold', va='top')
        for m in ms:
            yy -= .0135; ax.text(xo + .017, yy - .003, m, fontsize=6.1, va='top')
        yy -= .026
    xa, xb = x0, x0 + 5 * cw + 4 * gap
    ax.plot([xa, xa, xb, xb], [.028, .02, .02, .028], color=GREY, lw=.6)
    ax.text((xa + xb) / 2, .006, r'$4\times4\times2\times3\times3 = 288$ configurations   $\rightarrow$   25 representative pipelines (Figure 2)',
            ha='center', va='center', fontsize=6.9, bbox=dict(fc='white', ec='none', pad=1))
    save(fig, name)


# ------------------------------------------------------------------ Figure 2
def fig2(variant, name, note=True):
    assert all(hamming(RECIPES[c], RECIPES['A']) == SCORES[c][0] and hamming(RECIPES[c], RECIPES['B']) == SCORES[c][1] for c in 'CDE')
    fig = plt.figure(figsize=(W_IN, 2.6)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .4); ax.axis('off')
    sq, sp, gg, x0 = .021, .0055, .016, .105
    ys = {'A': .292, 'B': .254, 'C': .186, 'D': .148, 'E': .11}
    x = x0; fx = []
    for fname, _, lev in FIELDS:
        f, e, t = S[fname]; wf = len(lev) * (sq + sp) - sp
        box(ax, x - .004, .246, wf + .008, .074, f, 'none', r=.006, z=1)
        box(ax, x - .004, .102, wf + .008, .112, f, 'none', r=.006, z=1)
        ax.text(x + wf / 2, .375, fname, ha='center', fontsize=7.2, weight='bold', color=t)
        for j, l in enumerate(lev):
            ax.text(x + j * (sq + sp) + sq / 2 - .003, .328, l, ha='left', va='bottom', fontsize=5.2, color=GREY, rotation=40)
        fx.append(x); x += wf + gg
    xend = x - gg
    # selected row band for D
    box(ax, 0, ys['D'] - .007, 1, sq + .014, '#EEF5E9', 'none', r=.006, z=0)
    for r, y in ys.items():
        sel = r in 'AB'
        ax.text(x0 - .012, y + sq / 2, r, ha='right', va='center', fontsize=8.2, weight='bold' if sel else 'normal', color=INK if sel else GREY)
        near = None if sel else ('A' if SCORES[r][0] <= SCORES[r][1] else 'B')
        for fi, ((fname, _, lev), xf) in enumerate(zip(FIELDS, fx)):
            f, e, t = S[fname]
            for j in range(len(lev)):
                on = RECIPES[r][fi] == j
                ax.add_patch(Rectangle((xf + j * (sq + sp), y), sq, sq, fc=e if on else 'white', ec=e, lw=.5, zorder=3))
            if near is not None and RECIPES[r][fi] != RECIPES[near][fi]:
                wf = len(lev) * (sq + sp) - sp
                ax.add_patch(FancyBboxPatch((xf - .003, y - .004), wf + .006, sq + .008, boxstyle='round,pad=0,rounding_size=.004',
                                            fc='none', ec=S['IN'][2], lw=.8, ls=(0, (2, 1)), zorder=4))
    ax.text(0, ys['A'] + sq / 2 - .019, 'selected', fontsize=6.2, color=S['good'], style='italic', va='center')
    ax.text(0, ys['D'] + sq / 2, 'candidates', fontsize=6.2, color=GREY, style='italic', va='center')
    ax.plot([0, 1], [.229, .229], color=LINE, lw=.6)
    # score columns
    cx = {'dA': xend + .045, 'dB': xend + .09, 'dmin': xend + .14, 'P': xend + .2, 'q': xend + .262}
    hdr = {'dA': '$d_A$', 'dB': '$d_B$', 'dmin': '$d_\\mathrm{min}$', 'P': '$P$', 'q': '$q$'}
    for k, xx in cx.items():
        ax.text(xx, .3, hdr[k], ha='center', fontsize=7.6)
    ax.text((cx['dA'] + cx['q']) / 2, .345, r'$q = d_\mathrm{min} - 0.15\,P$', ha='center', fontsize=7.4,
            bbox=dict(fc=S['OUTP'][0], ec=S['OUTP'][1], lw=.5, boxstyle='round,pad=.35'))
    if variant == 2:
        qx0, qw = cx['q'] + .035, 1 - (cx['q'] + .035) - .01
        qmin, qmax = -16.5, -9.0
        qX = lambda q: qx0 + (q - qmin) / (qmax - qmin) * qw
        ax.plot([qX(qmin), qX(qmax)], [.098, .098], color=GREY, lw=.5)
        for v in (-16, -12, -9):
            ax.plot([qX(v)] * 2, [.095, .101], color=GREY, lw=.5); ax.text(qX(v), .082, f'{v}', ha='center', fontsize=5.4, color=GREY)
        ax.text(qX(-12.75), .3, 'higher = better', ha='center', fontsize=6.2, color=GREY)
    for r in 'CDE':
        y = ys[r] + sq / 2; dA, dB, dmin, P = SCORES[r]; q = dmin - .15 * P; best = r == 'D'
        for k, v in (('dA', dA), ('dB', dB), ('dmin', dmin)):
            ax.text(cx[k], y, f'{v}', ha='center', va='center', fontsize=7.2, weight='bold' if k == 'dmin' else 'normal')
        ax.text(cx['P'], y, f'{P:.2f}', ha='center', va='center', fontsize=7.2)
        ax.text(cx['q'], y, f'{q:.2f}', ha='center', va='center', fontsize=7.4, weight='bold' if best else 'normal',
                color=S['good'] if best else INK)
        if variant == 2:
            ax.plot(qX(q), y, 'o', ms=4.6, mfc=S['good'] if best else 'white', mec=S['good'] if best else INK, mew=.9, zorder=5)
    if variant == 1:
        ax.text(1, ys['D'] + sq / 2, '← selected', ha='right', va='center', fontsize=6.6, color=S['good'], style='italic', weight='bold')
    if note: ax.text(0, .072, 'Dashed: field differs from the nearest selected recipe (2 bits each).  D and E tie on $d_\\mathrm{min}=8$; '
            'D adds less imbalance ($P$) and is selected.', fontsize=6.1, color=GREY, va='center')
    cols = [S['IN'], S['MV'], S['NORM'], S['OUTP']]
    steps = [('Start', '4 predefined recipes', .05), ('Score', '$q$ for all candidates', .055),
             ('Add', 'recipe with highest $q$', .041), ('Stop', '$|S| = 25$ pipelines', .046)]
    sw, sx, yb = .215, .02, (.012 if note else .052)
    for k, ((h, t, off), (f, e, tc)) in enumerate(zip(steps, cols)):
        xx = sx + k * (sw + .035)
        box(ax, xx, yb, sw, .036, f, e)
        ax.text(xx + .01, yb + .018, h, va='center', fontsize=7, weight='bold', color=tc)
        ax.text(xx + .01 + off, yb + .018, t, va='center', fontsize=6.0)
        if k < 3: arrow(ax, xx + sw + .003, yb + .018, xx + sw + .032, yb + .018, ms=6)
    if not note: ax.set_ylim(.045, .4); fig.set_size_inches(W_IN, 2.6 * .355 / .4)
    save(fig, name)


if __name__ == '__main__':
    fig1(1, 'entwurf3_fig1_v1'); fig1(2, 'entwurf3_fig1_v2')
    fig2(1, 'entwurf3_fig2_v1'); fig2(2, 'entwurf3_fig2_v2'); print('ok')
