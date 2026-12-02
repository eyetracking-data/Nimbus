"""Drafts for Figure 1 (preprocessing workflow) and Figure 2 (balanced maximin
selection) in the style and palette of the other article figures.

Writes output/entwurf_fig1_A.pdf, entwurf_fig1_B.pdf, entwurf_fig2_A.pdf,
entwurf_fig2_B.pdf (+ PNG previews).
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from matplotlib.colors import to_rgb

OUT = Path(__file__).resolve().parent.parent / 'output'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'text.color': '#28343C',
                     'pdf.fonttype': 42, 'savefig.facecolor': 'white'})
INK, GREY, LINE = '#28343C', '#65717A', '#C9D0D4'
BLUE, TEAL, ORANGE, PURPLE, OLIVE, RUST = '#356A85', '#3C8575', '#BC7845', '#89739C', '#8B8747', '#A24D47'
STAGE = dict(MV=TEAL, OUT=ORANGE, CAP=RUST, NORM=BLUE, FILTER=PURPLE)
W_IN = 6.5                                     # 165 mm text width


def tint(c, a):                                # mix colour with white
    r = np.array(to_rgb(c)); return tuple(1 - a * (1 - r))


def box(ax, x, y, w, h, fc, ec, lw=0.6, r=0.012, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}',
                                fc=fc, ec=ec, lw=lw, zorder=z, mutation_aspect=1))


def arrow(ax, x0, y0, x1, y1, c=GREY, lw=0.8, ms=7):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=ms,
                                 color=c, lw=lw, zorder=3, shrinkA=0, shrinkB=0))


def save(fig, name):
    fig.savefig(OUT / f'{name}.pdf', bbox_inches='tight', pad_inches=0.02)
    fig.savefig(OUT / f'{name}.png', bbox_inches='tight', pad_inches=0.02, dpi=220)
    plt.close(fig)


STAGES = [('MV', 'Missing values', ['Mean', 'LOCF', 'KNN', 'Deletion']),
          ('OUT', 'Outliers', ['z-score', 'Isolation Forest', 'Winsorisation', 'Invalid pairs']),
          ('CAP', 'Capping', ['Off', 'Clip to screen']),
          ('NORM', 'Normalisation', ['Robust (MAD)', 'z-score', 'Min–max']),
          ('FILTER', 'Filtering', ['None', 'Butterworth', 'Fourier'])]
DIMS = [('Precision', BLUE, ['Path length', 'Mean velocity', 'Velocity SD']),
        ('Completeness', TEAL, ['Sample count']),
        ('Spatial plausibility', ORANGE, ['Shannon entropy', 'KL divergence', 'Gini coefficient']),
        ('Temporal consistency', PURPLE, ['Lempel–Ziv complexity'])]


def gaze_trace(ax, x, y, w, h, clean=False):
    rng = np.random.default_rng(3); t = np.linspace(0, 1, 120)
    s = np.where(t < .3, .3, np.where(t < .36, .3 + (t - .3) / .06 * .4, np.where(t < .7, .7, .7 - (t - .7) / .05 * .45)))
    s = np.clip(s, .25, .7)
    if not clean:
        s = s + rng.normal(0, .025, len(t)); s[55] += .28; s[[80, 81, 82, 83]] = np.nan
    ax.plot(x + t * w, y + s * h, color=INK if not clean else BLUE, lw=0.7, zorder=4)
    if not clean:
        ax.plot(x + t[55] * w, y + s[55] * h, 'o', ms=2.2, color=RUST, zorder=5)


# =============================================================== Figure 1, A
def fig1_A():
    fig = plt.figure(figsize=(W_IN, 2.55)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .392); ax.axis('off')
    H = .392
    # input
    box(ax, 0.0, .07, .118, .30, '#F4F5F6', LINE)
    ax.text(.059, .345, 'Input', ha='center', fontsize=8, weight='bold')
    gaze_trace(ax, .012, .215, .094, .1)
    ax.text(.059, .175, 'ordered\n$(t,x,y)$ series', ha='center', va='top', fontsize=6.8, color=INK, linespacing=1.3)
    ax.text(.059, .095, 'gaps · spikes · noise', ha='center', fontsize=6, color=GREY, style='italic')
    # stages
    x0, cw, gap = .145, .118, .012
    counts = []
    for k, (key, name, alts) in enumerate(STAGES):
        c = STAGE[key]; x = x0 + k * (cw + gap)
        box(ax, x, .07, cw, .30, tint(c, .07), tint(c, .45))
        box(ax, x, .315, cw, .055, c, c)
        ax.text(x + cw / 2, .343, f'{k + 1}  {key}', ha='center', va='center', color='white', fontsize=7.6, weight='bold')
        ax.text(x + cw / 2, .298, name, ha='center', va='center', fontsize=6.9, color=c, weight='bold')
        for j, a in enumerate(alts):
            yy = .255 - j * .041
            box(ax, x + .008, yy, cw - .016, .032, 'white', tint(c, .55), lw=.5)
            ax.text(x + cw / 2, yy + .016, a, ha='center', va='center', fontsize=6.3)
        ax.text(x + cw / 2, .082, f'× {len(alts)}' if k else f'{len(alts)}', ha='center', fontsize=7.5, color=c, weight='bold')
        counts.append(len(alts))
        if k < 4:
            arrow(ax, x + cw + .001, .343, x + cw + gap - .001, .343, c=GREY, ms=6)
    arrow(ax, .119, .343, x0 - .001, .343, ms=6)
    ax.text(x0 + 0 * (cw + gap) + cw / 2, .052, 'inactive in the audit', ha='center', fontsize=5.8, color=GREY, style='italic')
    ax.text(x0 + 2 * (cw + gap) + cw / 2, .052, 'native coordinates', ha='center', fontsize=5.8, color=GREY, style='italic')
    # output
    xo = x0 + 5 * (cw + gap) - gap + .015
    arrow(ax, xo - .014, .343, xo, .343, ms=6)
    wo = 1 - xo
    box(ax, xo, .07, wo, .30, '#F4F5F6', LINE)
    ax.text(xo + wo / 2, .345, 'Metrics before/after', ha='center', fontsize=7.6, weight='bold')
    yy = .312
    for dname, dc, ms in DIMS:
        ax.add_patch(Rectangle((xo + .008, yy - .012 * len(ms) - .016), .0035, .012 * len(ms) + .014, color=dc, lw=0, zorder=3))
        ax.text(xo + .017, yy - .002, dname, fontsize=6.3, color=dc, weight='bold', va='top')
        for m in ms:
            yy -= .0135; ax.text(xo + .017, yy - .003, m, fontsize=6.1, va='top')
        yy -= .026
    # combinatorics brace
    xa, xb = x0, x0 + 5 * cw + 4 * gap
    ax.plot([xa, xa, xb, xb], [.03, .022, .022, .03], color=GREY, lw=.6)
    ax.text((xa + xb) / 2, .006, r'$4\times4\times2\times3\times3 = 288$ configurations   $\rightarrow$   25 representative pipelines (Figure 2)',
            ha='center', va='center', fontsize=6.9, color=INK,
            bbox=dict(fc='white', ec='none', pad=1))
    save(fig, 'entwurf_fig1_A')


# =============================================================== Figure 1, B (row layout)
def fig1_B():
    fig = plt.figure(figsize=(W_IN, 2.35)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .3615); ax.axis('off')
    top, rh = .335, .058
    xs, xl, xc = .17, .30, .135
    box(ax, 0, .03, .145, .305, '#F4F5F6', LINE)
    ax.text(.0725, .31, 'Input', ha='center', fontsize=8, weight='bold')
    gaze_trace(ax, .015, .2, .115, .085)
    ax.text(.0725, .17, 'ordered $(t,x,y)$\nseries with gaps,\nspikes, and noise', ha='center', va='top', fontsize=6.6, linespacing=1.3)
    for k, (key, name, alts) in enumerate(STAGES):
        c = STAGE[key]; y = top - (k + 1) * rh
        box(ax, xs, y + .006, .1, rh - .012, c, c)
        ax.text(xs + .05, y + rh / 2, f'{k + 1}  {key}', ha='center', va='center', color='white', weight='bold', fontsize=7.4)
        ax.text(xs + .108, y + rh / 2, name, va='center', fontsize=6.7, color=c, weight='bold')
        cx = .418
        for a in alts:
            wa = .0052 * len(a) + .015
            box(ax, cx, y + .011, wa, rh - .022, tint(c, .1), tint(c, .55), lw=.5)
            ax.text(cx + wa / 2, y + rh / 2, a, ha='center', va='center', fontsize=5.9)
            cx += wa + .007
        ax.text(.785, y + rh / 2, f'× {len(alts)}' if k else f'{len(alts)}', va='center', ha='right', fontsize=7.3, color=c, weight='bold')
        if k < 4:
            arrow(ax, xs + .05, y + .006, xs + .05, y - .006, ms=5)
    arrow(ax, .146, top - rh / 2, xs - .001, top - rh / 2, ms=6)
    ax.plot([.755, .79], [.04, .04], color=INK, lw=.5)
    ax.text(.785, .025, '288', ha='right', fontsize=7.6, weight='bold', va='center')
    ax.text(.17, .025, 'One alternative per stage defines a configuration; 25 are evaluated (Figure 2).', fontsize=6.2, color=GREY, style='italic', va='center')
    xo = .805
    arrow(ax, .79, top - 2.5 * rh, xo - .001, top - 2.5 * rh, ms=6)
    box(ax, xo, .03, 1 - xo, .305, '#F4F5F6', LINE)
    ax.text(xo + (1 - xo) / 2, .31, 'Metrics before/after', ha='center', fontsize=7.6, weight='bold')
    yy = .285
    for dname, dc, ms in DIMS:
        ax.add_patch(Rectangle((xo + .01, yy - .0135 * len(ms) - .014), .004, .0135 * len(ms) + .012, color=dc, lw=0))
        ax.text(xo + .021, yy, dname, fontsize=6.3, color=dc, weight='bold', va='top')
        for m in ms:
            yy -= .0145; ax.text(xo + .021, yy - .002, m, fontsize=6.1, va='top')
        yy -= .026
    save(fig, 'entwurf_fig1_B')


# =============================================================== Figure 2 data
FIELDS = [('MV', TEAL, ['Mean', 'LOCF', 'KNN', 'Del.']), ('OUT', ORANGE, ['z', 'IF', 'Win.', 'Inv.']),
          ('NORM', BLUE, ['Rob.', 'z', 'MM']), ('BW', PURPLE, ['off', 'on']), ('FT', PURPLE, ['off', 'on']),
          ('CAP', RUST, ['off', 'on'])]
RECIPES = {  # field levels (index into FIELDS)
    'A': [0, 0, 0, 0, 0, 0], 'B': [2, 1, 2, 1, 0, 1],
    'C': [0, 0, 0, 0, 0, 1], 'D': [1, 2, 1, 0, 1, 0], 'E': [0, 1, 1, 0, 1, 1]}
NAMES = {'A': 'Mean · z-score · Robust · – · cap off', 'B': 'KNN · I. Forest · Min–max · BW · cap on',
         'C': 'Mean · z-score · Robust · – · cap on', 'D': 'LOCF · Winsor · z-score · FT · cap off',
         'E': 'Mean · I. Forest · z-score · FT · cap on'}
SCORES = {'C': (2, 8, 2, 117.72), 'D': (8, 12, 8, 116.52), 'E': (8, 8, 8, 117.16)}   # dA, dB, dmin, P


def hamming(a, b):
    return 2 * sum(x != y for x, y in zip(a, b))


# =============================================================== Figure 2, A (bit encoding + q bars)
def fig2_A():
    assert all(hamming(RECIPES[c], RECIPES['A']) == SCORES[c][0] and hamming(RECIPES[c], RECIPES['B']) == SCORES[c][1] for c in 'CDE')
    fig = plt.figure(figsize=(W_IN, 2.85)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .438); ax.axis('off')
    sq, sp, gg = .019, .005, .014
    x0 = .11; rows = ['A', 'B', 'C', 'D', 'E']; ys = {'A': .33, 'B': .29, 'C': .215, 'D': .175, 'E': .135}
    ax.text(0, .425, 'a', weight='bold', fontsize=9); ax.text(.02, .425, 'One-hot encoding (6 fields, 17 bits)', weight='bold', fontsize=8)
    # field headers
    x = x0; fx = []
    for fname, c, lev in FIELDS:
        wfield = len(lev) * (sq + sp) - sp
        ax.text(x + wfield / 2, .388, fname, ha='center', fontsize=7, weight='bold', color=c)
        for j, l in enumerate(lev):
            ax.text(x + j * (sq + sp) + sq / 2 - .003, .356, l, ha='left', va='bottom', fontsize=5, color=GREY, rotation=40)
        fx.append(x); x += wfield + gg
    xend = x - gg
    for r in rows:
        y = ys[r]; sel = r in 'AB'
        ax.text(x0 - .012, y + sq / 2, r, ha='right', va='center', fontsize=8, weight='bold' if sel else 'normal', color=INK if sel else GREY)
        near = None if sel else ('A' if SCORES[r][0] <= SCORES[r][1] else 'B')
        for f, ((fname, c, lev), xf) in enumerate(zip(FIELDS, fx)):
            diff = (near is not None) and RECIPES[r][f] != RECIPES[near][f]
            for j in range(len(lev)):
                on = RECIPES[r][f] == j
                ax.add_patch(Rectangle((xf + j * (sq + sp), y), sq, sq, fc=c if on else 'white',
                                       ec=c if on else LINE, lw=.5, zorder=3))
            if diff:
                wfield = len(lev) * (sq + sp) - sp
                ax.add_patch(FancyBboxPatch((xf - .003, y - .004), wfield + .006, sq + .008, boxstyle='round,pad=0,rounding_size=.004',
                                            fc='none', ec=RUST, lw=.8, zorder=4, ls=(0, (2, 1))))
        if not sel:
            ax.text(xend + .012, y + sq / 2, f'$d_\\mathrm{{min}}={SCORES[r][2]}$', va='center', fontsize=6.6)
    ax.text(0, ys['A'] + sq / 2, 'selected', fontsize=6, color=TEAL, style='italic', va='center')
    ax.text(0, ys['C'] + sq / 2, 'candidates', fontsize=6, color=GREY, style='italic', va='center')
    ax.plot([0, xend + .07], [.257, .257], color=LINE, lw=.6)
    ax.text(0, .125, 'Dashed: fields in which a candidate differs from its nearest selected recipe;'
            '\neach differing field contributes 2 bits to the Hamming distance $d$.', fontsize=6.1, color=GREY, va='top', linespacing=1.35)
    # panel b: q decomposition
    bx = .665
    ax.text(bx - .02, .425, 'b', weight='bold', fontsize=9); ax.text(bx, .425, r'Selection score  $q = d_\mathrm{min} - 0.15\,P$', weight='bold', fontsize=8)
    scale = .0085; zero = bx + .175
    for r in 'CDE':
        y = ys[r]; dmin, P = SCORES[r][2], SCORES[r][3]; pen = .15 * P; q = dmin - pen
        ax.add_patch(Rectangle((zero, y + .001), dmin * scale, sq - .002, fc=BLUE, ec='none', zorder=3))
        ax.add_patch(Rectangle((zero - pen * scale, y + .001), pen * scale, sq - .002, fc=tint(RUST, .55), ec='none', zorder=3))
        ax.plot(zero + q * scale, y + sq / 2, 'o', ms=4.2, mfc='white', mec=INK, mew=1, zorder=5)
        best = r == 'D'
        ax.text(zero + 8 * scale + .012, y + sq / 2, f'{q:.3f}', va='center', fontsize=6.8, weight='bold' if best else 'normal',
                color=TEAL if best else INK)
        ax.text(bx - .012, y + sq / 2, r, va='center', ha='right', fontsize=8, color=GREY)
    ax.plot([zero, zero], [.125, .245], color=INK, lw=.6)
    ax.text(zero + 4 * scale, .245, '$d_\\mathrm{min}$', ha='center', fontsize=6.4, color=BLUE)
    ax.text(zero - 9 * scale, .245, '$-0.15\\,P$ (balance)', ha='center', fontsize=6.4, color=RUST)
    ax.text(zero + 8 * scale + .012, .245, '$q$', fontsize=6.6)
    ax.text(zero + 8 * scale + .07, ys['D'] + sq / 2, 'selected', va='center', fontsize=6.4, color=TEAL, style='italic')
    ax.text(bx - .03, .125, 'D and E tie on $d_\\mathrm{min}=8$; D adds less imbalance\nto the field frequencies and is selected.',
            fontsize=6.1, color=GREY, va='top', linespacing=1.35)
    # loop strip
    steps = [('Start', '4 predefined recipes', .05), ('Score', '$q$ for every remaining\nconfiguration', .055),
             ('Add', 'recipe with highest $q$\n(ties: fixed order)', .041), ('Stop', '$|S| = 25$ pipelines', .046)]
    sw, sx, yb = .2, .045, .03
    for k, (h, t, off) in enumerate(steps):
        x = sx + k * (sw + .04)
        c = [TEAL, BLUE, BLUE, TEAL][k]
        box(ax, x, yb, sw, .052, tint(c, .1), tint(c, .6))
        ax.text(x + .01, yb + .026, h, va='center', fontsize=7, weight='bold', color=c)
        ax.text(x + .01 + off, yb + .026, t, va='center', fontsize=6.1, linespacing=1.2)
        if k < 3: arrow(ax, x + sw + .004, yb + .026, x + sw + .036, yb + .026, ms=6)
    xl = sx + 2 * (sw + .04) + sw / 2; xr = sx + 1 * (sw + .04) + sw / 2
    ax.add_patch(FancyArrowPatch((xl, yb - .002), (xr, yb - .002), connectionstyle='arc3,rad=-0.12', arrowstyle='-|>',
                                 mutation_scale=6, color=GREY, lw=.7))
    ax.text((xl + xr) / 2, .0, 'repeat', ha='center', fontsize=6, color=GREY, style='italic')
    save(fig, 'entwurf_fig2_A')


# =============================================================== Figure 2, B (compact table with inline bars)
def fig2_B():
    fig = plt.figure(figsize=(W_IN, 2.2)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, .338); ax.axis('off')
    cols = [('MV', .14), ('OUT', .215), ('NORM', .29), ('BW', .355), ('FT', .40), ('CAP', .445)]
    labels = {0: ['Mean', 'LOCF', 'KNN', 'Del.'], 1: ['z-score', 'I. Forest', 'Winsor', 'Invalid'],
              2: ['Robust', 'z-score', 'Min–max'], 3: ['off', 'on'], 4: ['off', 'on'], 5: ['off', 'on']}
    yrow = {'A': .27, 'B': .235, 'C': .175, 'D': .14, 'E': .105}
    for (cname, x), (_, c, _) in zip(cols, FIELDS):
        ax.text(x, .305, cname, ha='center', fontsize=7.2, weight='bold', color=c)
    ax.text(.505, .305, '$d_A$', ha='center'); ax.text(.545, .305, '$d_B$', ha='center')
    ax.text(.59, .305, '$d_\\mathrm{min}$', ha='center'); ax.text(.645, .305, '$P$', ha='center')
    ax.text(.82, .305, r'$q = d_\mathrm{min} - 0.15\,P$', ha='center')
    ax.plot([0, 1], [.207, .207], color=LINE, lw=.6)
    for r, y in yrow.items():
        sel = r in 'AB'
        ax.text(.0, y, ('Selected ' if sel else 'Candidate ') + r, va='center', fontsize=7.2, weight='bold' if sel else 'normal')
        near = None if sel else ('A' if SCORES[r][0] <= SCORES[r][1] else 'B')
        for f, ((cname, x), (_, c, _)) in enumerate(zip(cols, FIELDS)):
            lv = RECIPES[r][f]; on = cname in ('BW', 'FT', 'CAP') and lv == 1
            w = .066 if f < 3 else .038
            diff = near is not None and RECIPES[near][f] != lv
            box(ax, x - w / 2, y - .013, w, .026, tint(c, .35 if on or f < 3 else .06), RUST if diff else tint(c, .6), lw=.9 if diff else .5)
            ax.text(x, y, labels[f][lv], ha='center', va='center', fontsize=6.2)
        if not sel:
            dA, dB, dmin, P = SCORES[r]; q = dmin - .15 * P
            for v, x in zip([dA, dB, dmin], [.505, .545, .59]):
                ax.text(x, y, f'{v}', ha='center', va='center', fontsize=7, weight='bold' if (r == 'D') else 'normal')
            ax.text(.645, y, f'{P:.2f}', ha='center', va='center', fontsize=7)
            z, s = .80, .0048
            ax.add_patch(Rectangle((z, y - .009), dmin * s, .018, fc=BLUE, ec='none'))
            ax.add_patch(Rectangle((z - .15 * P * s, y - .009), .15 * P * s, .018, fc=tint(RUST, .55), ec='none'))
            ax.plot(z + q * s, y, 'o', ms=3.8, mfc='white', mec=INK, mew=.9, zorder=4)
            ax.text(.93, y, f'{q:.3f}', va='center', fontsize=7, weight='bold' if r == 'D' else 'normal', color=TEAL if r == 'D' else INK)
    ax.plot([.80, .80], [.09, .195], color=INK, lw=.5)
    ax.text(0, .06, 'Rust outline: field differs from the nearest selected recipe (2 bits each). D and E tie on $d_\\mathrm{min}=8$; '
            'D has the smaller balance penalty and is selected.', fontsize=6.2, color=GREY, va='center')
    steps = ['Start: 4 predefined recipes', 'Score all candidates', 'Add highest $q$', 'Repeat until 25']
    for k, t in enumerate(steps):
        x = .02 + k * .245; c = [TEAL, BLUE, BLUE, TEAL][k]
        box(ax, x, 0, .205, .036, tint(c, .1), tint(c, .6)); ax.text(x + .1025, .018, t, ha='center', va='center', fontsize=6.3)
        if k < 3: arrow(ax, x + .207, .018, x + .243, .018, ms=6)
    save(fig, 'entwurf_fig2_B')


if __name__ == '__main__':
    fig1_A(); fig1_B(); fig2_A(); fig2_B(); print('drafts written to', OUT)
