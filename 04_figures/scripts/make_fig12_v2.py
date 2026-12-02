"""Second round of drafts for Figures 1 and 2: colours closer to the original
pastel look. Two colour schemes per figure:
  v1 'pastel'  – original-like pastel fills (rose, cream, light blue, light green, lavender)
  v2 'soft'    – light tints of the article palette with darker outlines
Writes output/entwurf2_fig1_v1/v2 and entwurf2_fig2_v1/v2 (.pdf/.png).
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle
from make_fig12 import (OUT, INK, GREY, LINE, BLUE, TEAL, ORANGE, PURPLE, RUST, W_IN, tint, box, arrow, save,
                        STAGES, FIELDS, RECIPES, SCORES, hamming)

SCHEMES = {
    'pastel': dict(
        IN=('#F8EAEA', '#C98A8F', '#9C4F56'), OUTP=('#F0ECF6', '#9C8DBB', '#5E4F82'),
        MV=('#FBF3DF', '#C9A54E', '#8A6D1F'), OUT=('#FBF3DF', '#C9A54E', '#8A6D1F'),
        CAP=('#E9F0F7', '#7E9CB6', '#3F6283'), NORM=('#EAF2E2', '#8DAE78', '#4F7A3B'),
        FILTER=('#E9F0F7', '#7E9CB6', '#3F6283'),
        BW=('#E9F0F7', '#7E9CB6', '#3F6283'), FT=('#E9F0F7', '#7E9CB6', '#3F6283'),
        q_pos='#7E9CB6', q_neg='#E2B9BC', good='#4F7A3B', dims=None),
    'soft': dict(
        IN=('#F3F4F5', '#AEB7BD', INK), OUTP=('#F3F4F5', '#AEB7BD', INK),
        MV=(tint(TEAL, .10), tint(TEAL, .55), TEAL), OUT=(tint(ORANGE, .12), tint(ORANGE, .55), ORANGE),
        CAP=(tint(RUST, .10), tint(RUST, .5), RUST), NORM=(tint(BLUE, .10), tint(BLUE, .5), BLUE),
        FILTER=(tint(PURPLE, .12), tint(PURPLE, .55), PURPLE),
        BW=(tint(PURPLE, .12), tint(PURPLE, .55), PURPLE), FT=(tint(PURPLE, .12), tint(PURPLE, .55), PURPLE),
        q_pos=tint(BLUE, .75), q_neg=tint(RUST, .4), good=TEAL, dims=None),
}
DIMS = [('Precision', ['Path length', 'Mean velocity', 'Velocity SD']),
        ('Completeness', ['Sample count']),
        ('Spatial plausibility', ['Shannon entropy', 'KL divergence', 'Gini coefficient']),
        ('Temporal consistency', ['Lempel–Ziv complexity'])]


def trace(ax, x, y, w, h, col):
    rng = np.random.default_rng(3); t = np.linspace(0, 1, 120)
    s = np.where(t < .3, .3, np.where(t < .36, .3 + (t - .3) / .06 * .4, np.where(t < .7, .7, .7 - (t - .7) / .05 * .45)))
    s = np.clip(s, .25, .7) + rng.normal(0, .025, len(t)); s[55] += .28; s[[80, 81, 82, 83]] = np.nan
    ax.plot(x + t * w, y + s * h, color=INK, lw=.7, zorder=4)
    ax.plot(x + t[55] * w, y + s[55] * h, 'o', ms=2.3, color=col, zorder=5)


def fig1(scheme, name):
    S = SCHEMES[scheme]
    fig = plt.figure(figsize=(W_IN, 2.55)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .392); ax.axis('off')
    fi, ei, ti = S['IN']
    box(ax, 0, .07, .118, .30, fi, ei)
    ax.text(.059, .343, 'Input', ha='center', fontsize=8, weight='bold', color=ti)
    trace(ax, .012, .215, .094, .1, ei)
    ax.text(.059, .175, 'ordered\n$(t,x,y)$ series', ha='center', va='top', fontsize=6.8, linespacing=1.3)
    ax.text(.059, .095, 'gaps · spikes · noise', ha='center', fontsize=6, color=GREY, style='italic')
    x0, cw, gap = .145, .118, .012
    # light frame around the five stages, as in the original
    ax.add_patch(plt.matplotlib.patches.FancyBboxPatch((x0 - .006, .062), 5 * cw + 4 * gap + .012, .316,
                 boxstyle='round,pad=0,rounding_size=.012', fc='#FAFAFA', ec='#E1E5E8', lw=.6, zorder=1))
    for k, (key, nm, alts) in enumerate(STAGES):
        f, e, t = S[key]; x = x0 + k * (cw + gap)
        box(ax, x, .07, cw, .30, f, e, lw=.7)
        ax.add_patch(Circle((x + .017, .343), .0105, fc=e, ec='none', zorder=4))
        ax.text(x + .017, .343, str(k + 1), ha='center', va='center', fontsize=6.6, color='white', weight='bold', zorder=5)
        ax.text(x + .032, .343, key, va='center', fontsize=7.8, weight='bold', color=t)
        ax.text(x + cw / 2, .307, nm, ha='center', va='center', fontsize=6.9, color=INK)
        for j, a in enumerate(alts):
            yy = .257 - j * .041
            box(ax, x + .008, yy, cw - .016, .032, 'white', e, lw=.5)
            ax.text(x + cw / 2, yy + .016, a, ha='center', va='center', fontsize=6.0)
        ax.text(x + cw / 2, .082, f'× {len(alts)}' if k else f'{len(alts)}', ha='center', fontsize=7.5, color=t, weight='bold')
        if k < 4:
            arrow(ax, x + cw + .001, .343, x + cw + gap - .001, .343, c=GREY, ms=6)
    arrow(ax, .119, .343, x0 - .001, .343, ms=6)
    ax.text(x0 + cw / 2, .045, 'inactive in the audit', ha='center', fontsize=5.8, color=GREY, style='italic')
    ax.text(x0 + 2 * (cw + gap) + cw / 2, .045, 'native coordinates', ha='center', fontsize=5.8, color=GREY, style='italic')
    xo = x0 + 5 * (cw + gap) - gap + .015; wo = 1 - xo
    arrow(ax, xo - .014, .343, xo, .343, ms=6)
    fo, eo, to = S['OUTP']
    box(ax, xo, .07, wo, .30, fo, eo)
    ax.text(xo + wo / 2, .343, 'Metrics before/after', ha='center', fontsize=7.6, weight='bold', color=to)
    yy = .312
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


def fig2(scheme, name):
    S = SCHEMES[scheme]
    assert all(hamming(RECIPES[c], RECIPES['A']) == SCORES[c][0] and hamming(RECIPES[c], RECIPES['B']) == SCORES[c][1] for c in 'CDE')
    fig = plt.figure(figsize=(W_IN, 2.85)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .438); ax.axis('off')
    sq, sp, gg, x0 = .019, .005, .014, .11
    ys = {'A': .33, 'B': .29, 'C': .215, 'D': .175, 'E': .135}
    ax.text(0, .425, 'a', weight='bold', fontsize=9); ax.text(.02, .425, 'One-hot encoding (6 fields, 17 bits)', weight='bold', fontsize=8)
    x = x0; fx = []
    for fname, _, lev in FIELDS:
        f, e, t = S[fname]; wf = len(lev) * (sq + sp) - sp
        box(ax, x - .004, .282, wf + .008, .07, f, 'none', r=.006, z=1)        # selected band
        box(ax, x - .004, .127, wf + .008, .108, f, 'none', r=.006, z=1)       # candidate band
        ax.text(x + wf / 2, .388, fname, ha='center', fontsize=7, weight='bold', color=t)
        for j, l in enumerate(lev):
            ax.text(x + j * (sq + sp) + sq / 2 - .003, .356, l, ha='left', va='bottom', fontsize=5, color=GREY, rotation=40)
        fx.append(x); x += wf + gg
    xend = x - gg
    for r, y in ys.items():
        sel = r in 'AB'
        ax.text(x0 - .012, y + sq / 2, r, ha='right', va='center', fontsize=8, weight='bold' if sel else 'normal', color=INK if sel else GREY)
        near = None if sel else ('A' if SCORES[r][0] <= SCORES[r][1] else 'B')
        for fi, ((fname, _, lev), xf) in enumerate(zip(FIELDS, fx)):
            f, e, t = S[fname]
            for j in range(len(lev)):
                on = RECIPES[r][fi] == j
                ax.add_patch(Rectangle((xf + j * (sq + sp), y), sq, sq, fc=e if on else 'white', ec=e, lw=.5, zorder=3))
            if near is not None and RECIPES[r][fi] != RECIPES[near][fi]:
                wf = len(lev) * (sq + sp) - sp
                ax.add_patch(plt.matplotlib.patches.FancyBboxPatch((xf - .003, y - .004), wf + .006, sq + .008,
                             boxstyle='round,pad=0,rounding_size=.004', fc='none', ec=S['IN'][2], lw=.8, ls=(0, (2, 1)), zorder=4))
        if not sel:
            ax.text(xend + .012, y + sq / 2, f'$d_\\mathrm{{min}}={SCORES[r][2]}$', va='center', fontsize=6.6)
    ax.text(0, ys['A'] + sq / 2, 'selected', fontsize=6, color=S['good'], style='italic', va='center')
    ax.text(0, ys['C'] + sq / 2, 'candidates', fontsize=6, color=GREY, style='italic', va='center')
    ax.plot([0, xend + .07], [.257, .257], color=LINE, lw=.6)
    ax.text(0, .118, 'Dashed: fields in which a candidate differs from its nearest selected recipe;\n'
            'each differing field contributes 2 bits to the Hamming distance $d$.', fontsize=6.1, color=GREY, va='top', linespacing=1.35)
    bx = .665; scale = .0085; zero = bx + .175
    ax.text(bx - .02, .425, 'b', weight='bold', fontsize=9); ax.text(bx, .425, r'Selection score  $q = d_\mathrm{min} - 0.15\,P$', weight='bold', fontsize=8)
    box(ax, bx - .02, .127, 1 - bx + .02, .108, '#FAFAFA', '#E1E5E8', r=.008, z=1)
    for r in 'CDE':
        y = ys[r]; dmin, P = SCORES[r][2], SCORES[r][3]; pen = .15 * P; q = dmin - pen; best = r == 'D'
        ax.add_patch(Rectangle((zero, y + .001), dmin * scale, sq - .002, fc=S['q_pos'], ec='none', zorder=3))
        ax.add_patch(Rectangle((zero - pen * scale, y + .001), pen * scale, sq - .002, fc=S['q_neg'], ec='none', zorder=3))
        ax.plot(zero + q * scale, y + sq / 2, 'o', ms=4.2, mfc='white', mec=INK, mew=1, zorder=5)
        ax.text(zero + 8 * scale + .012, y + sq / 2, f'{q:.3f}', va='center', fontsize=6.8,
                weight='bold' if best else 'normal', color=S['good'] if best else INK)
        ax.text(bx - .008, y + sq / 2, r, va='center', ha='right', fontsize=8, color=GREY)
    ax.plot([zero, zero], [.13, .245], color=INK, lw=.6)
    ax.text(zero + 4 * scale, .247, '$d_\\mathrm{min}$', ha='center', fontsize=6.4)
    ax.text(zero - 9 * scale, .247, '$-0.15\\,P$ (balance)', ha='center', fontsize=6.4)
    ax.text(zero + 8 * scale + .012, .247, '$q$', fontsize=6.6)
    ax.text(zero + 8 * scale + .07, ys['D'] + sq / 2, 'selected', va='center', fontsize=6.4, color=S['good'], style='italic')
    ax.text(bx - .03, .118, 'D and E tie on $d_\\mathrm{min}=8$; D adds less imbalance\nto the field frequencies and is selected.',
            fontsize=6.1, color=GREY, va='top', linespacing=1.35)
    cols = [S['IN'], S['MV'], S['NORM'], S['OUTP']]
    steps = [('Start', '4 predefined recipes', .05), ('Score', '$q$ for every remaining\nconfiguration', .055),
             ('Add', 'recipe with highest $q$\n(ties: fixed order)', .041), ('Stop', '$|S| = 25$ pipelines', .046)]
    sw, sx, yb = .2, .045, .03
    for k, ((h, t, off), (f, e, tc)) in enumerate(zip(steps, cols)):
        x = sx + k * (sw + .04)
        box(ax, x, yb, sw, .052, f, e)
        ax.text(x + .01, yb + .026, h, va='center', fontsize=7, weight='bold', color=tc)
        ax.text(x + .01 + off, yb + .026, t, va='center', fontsize=6.1, linespacing=1.2)
        if k < 3: arrow(ax, x + sw + .004, yb + .026, x + sw + .036, yb + .026, ms=6)
    xl = sx + 2 * (sw + .04) + sw / 2; xr = sx + (sw + .04) + sw / 2
    ax.add_patch(FancyArrowPatch((xl, yb - .002), (xr, yb - .002), connectionstyle='arc3,rad=-0.12', arrowstyle='-|>',
                                 mutation_scale=6, color=GREY, lw=.7))
    ax.text((xl + xr) / 2, .0, 'repeat', ha='center', fontsize=6, color=GREY, style='italic')
    save(fig, name)


if __name__ == '__main__':
    fig1('pastel', 'entwurf2_fig1_v1'); fig1('soft', 'entwurf2_fig1_v2')
    fig2('pastel', 'entwurf2_fig2_v1'); fig2('soft', 'entwurf2_fig2_v2'); print('ok')
