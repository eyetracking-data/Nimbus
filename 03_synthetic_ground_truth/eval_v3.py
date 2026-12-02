"""Evaluation of synth v3: ground-truth quality of the 25 pipelines and of the
composite-index variants M0-M7.

Outputs (results/):
  table_A_pipelines_overall.csv      25 pipelines x (RMSE, accuracy, precision, saccade F1, coverage)
  table_A_pipelines_by_kind.csv      same, per disturbance family (long format)
  table_A_rank_rmse_by_kind.csv      median within-case RMSE rank, pipeline x kind (heatmap source)
  table_A_rank_acc_by_kind.csv       median within-case accuracy rank, pipeline x kind
  table_A_by_profile.csv             medians per device profile
  table_B_variants.csv               variants: median rho with each truth dimension (incl. coverage), regret, hit rates (test scenes)
  table_B_variants_by_kind.csv       rho(score, -RMSE), rho(score, -accuracy error) and rho(score, coverage) per kind
  table_B_bootstrap.csv              scene-bootstrap 95% CIs for the main rho values
  table_C_metric_truth_rho.csv       each intrinsic metric change vs. truth dimensions, per kind
  m7_orientations.csv                orientations learned for M7 on development scenes
  per_case_variant_scores.csv.gz     per case and variant (for further analysis)
Development scenes 0-7 are used only to fit pooled z parameters (M3, M4) and the
M7 orientations; all variant results are reported on test scenes 8-15.
"""
import json, numpy as np, pandas as pd, warnings
from pathlib import Path
from scipy.stats import spearmanr
warnings.filterwarnings('ignore')
import synth_v3 as V

HERE = Path(__file__).resolve().parent; OUT = HERE / 'results'; OUT.mkdir(exist_ok=True)
TARGETS = {'RMSE': ('g_rmse', -1), 'Accuracy': ('g_acc_fix', -1),
           'Precision': ('g_prec_fix', -1), 'Saccade F1': ('g_f1_sacc', 1),
           'Coverage': ('g_coverage', 1)}
ORDER_K = V.KINDS


def load():
    d = V.load_all()
    d['case'] = d.profile + '_' + d.scene.astype(str) + '_' + d.kind + '_' + d.sev
    d['split'] = np.where(d.scene < 8, 'dev', 'test')
    return d


def table_A(d):
    P = d[~d.pid.isin(['RAW'])].copy()
    cols = {'g_rmse': 'RMSE (px)', 'g_acc_fix': 'Accuracy error (px)', 'g_prec_fix': 'Precision RMS-S2S (px)',
            'g_f1_sacc': 'Saccade F1', 'g_coverage': 'Coverage'}
    overall = P.groupby('pid')[list(cols)].median().rename(columns=cols)
    cfg = P.drop_duplicates('pid').set_index('pid')[['mv', 'out', 'norm', 'filt', 'cap']]
    overall = cfg.join(overall)
    for c, lab in [('g_rmse', 'RMSE rank'), ('g_acc_fix', 'Accuracy rank')]:
        P[lab] = P[P.pid != 'P00'].groupby('case')[c].rank()
        overall[lab + ' (median)'] = P.groupby('pid')[lab].median()
    overall.round(3).to_csv(OUT / 'table_A_pipelines_overall.csv')
    bk = P.groupby(['kind', 'pid'])[list(cols)].median().rename(columns=cols).reset_index()
    bk.round(3).to_csv(OUT / 'table_A_pipelines_by_kind.csv', index=False)
    for c, f in [('RMSE rank', 'rmse'), ('Accuracy rank', 'acc')]:
        h = P[P.pid != 'P00'].pivot_table(index='pid', columns='kind', values=c, aggfunc='median')[ORDER_K]
        h.to_csv(OUT / f'table_A_rank_{f}_by_kind.csv')
    bp = P.groupby(['profile', 'pid'])[list(cols)].median().rename(columns=cols).reset_index()
    bp.round(3).to_csv(OUT / 'table_A_by_profile.csv', index=False)
    raw = d[d.pid == 'RAW'].groupby('kind')[list(cols)].median().rename(columns=cols)
    raw.round(3).to_csv(OUT / 'table_A_raw_reference_by_kind.csv')
    return overall


def within(x, case):
    return x.groupby(case).transform(lambda s: (s - s.mean()) / s.std() if s.std() > 0 else s * 0)


def variants(d):
    d = d[d.pid != 'RAW'].copy()
    cal = json.load(open(HERE / 'historical_score_calibration.json'))
    hm = dict(zip(['PL', 'VS', 'VM', 'N', 'H'], zip(cal['means'], cal['sds'])))
    IF = (d.out == 'iforest').astype(float); dev = d.split == 'dev'; case = d.case
    z_hist = lambda x, k: (x - hm[k][0]) / hm[k][1]
    z_dev = lambda x: (x - x[dev].mean()) / x[dev].std()
    W = lambda x: within(x, case)
    old = {k: d['i_' + k] - d['b_' + k] for k in ['PL', 'VM', 'VS', 'N']}; old['H'] = d.i_Hself - d.b_Hself
    nat = {k: d['n_' + k] - d['b_' + k] for k in ['PL', 'VM', 'VS', 'N']}
    lg = {k: np.log(d['n_' + k] / d['b_' + k]) for k in ['PL', 'VM', 'VS']}
    ret = d.n_N / d.b_N; Hfix = d.n_Hfix - d.b_Hfix; Hself = d.n_Hself - d.b_Hself

    def hist(sc):
        return (-z_hist(old['PL'], 'PL') - z_hist(old['VM'], 'VM') - z_hist(old['VS'], 'VS')
                + sc * z_hist(old['N'], 'N') + z_hist(old['H'], 'H')) / 5
    Sx = {}
    Sx['M0 version 1 (ADBIS)'] = hist(-1) - 0.2 * IF
    Sx['M1 + SC penalised'] = hist(+1) - 0.2 * IF
    Sx['M2 + no IF deduction'] = hist(+1)
    Sx['M3 + native coordinates'] = (-z_dev(nat['PL']) - z_dev(nat['VM']) - z_dev(nat['VS']) + z_dev(nat['N']) + z_dev(Hself)) / 5
    Sx['M4 + fixed bins'] = (-z_dev(nat['PL']) - z_dev(nat['VM']) - z_dev(nat['VS']) + z_dev(nat['N']) + z_dev(Hfix)) / 5
    Sx['M5 + relative, within recording'] = (-W(lg['PL']) - W(lg['VM']) - W(lg['VS']) + W(ret) + W(Hfix)) / 5
    Sx['M6 + entropy reversed'] = (-W(lg['PL']) - W(lg['VM']) - W(lg['VS']) + W(ret) - W(Hfix)) / 5
    # M7: orientation and inclusion per disturbance family, learned on dev scenes
    comps = {'log PL': lg['PL'], 'log VM': lg['VM'], 'log VS': lg['VS'], 'retention': ret, 'entropy (fixed bins)': Hfix}
    ori = []
    for k in ORDER_K:
        mk = dev & (d.kind == k)
        for name, x in comps.items():
            rr = [spearmanr(x[i], -d.g_rmse[i])[0] for _, i in d[mk & (d.pid != 'P00')].groupby('case').groups.items()]
            rho = float(np.nanmedian(rr)); w = float(np.sign(rho)) if abs(rho) >= 0.10 else 0.0
            ori.append(dict(kind=k, component=name, median_rho_dev=round(rho, 3), weight=w))
    ori = pd.DataFrame(ori); ori.to_csv(OUT / 'm7_orientations.csv', index=False)
    m7 = pd.Series(0.0, index=d.index); nw = pd.Series(0.0, index=d.index)
    Z = {n: W(x) for n, x in comps.items()}
    for _, r in ori.iterrows():
        if r.weight == 0: continue
        sel = d.kind == r.kind
        m7[sel] += r.weight * Z[r.component][sel]; nw[sel] += 1
    Sx['M7 + condition-aware orientation'] = m7 / nw.replace(0, np.nan)
    Sx['Reference: path length only'] = -W(lg['PL'])
    for k, v in Sx.items(): d[k] = v
    return d, list(Sx)


def evaluate(d, names):
    T = d[(d.split == 'test') & (d.pid != 'P00')]
    p00 = d[d.pid == 'P00'].set_index('case')
    res = []
    rng = np.random.default_rng(7)
    for case, g in T.groupby('case'):
        g = g.dropna(subset=['g_rmse', 'g_acc_fix'])
        if len(g) < 5: continue
        best_r, med_r = g.g_rmse.min(), g.g_rmse.median(); best_a = g.g_acc_fix.min()
        meta = dict(case=case, profile=g.profile.iloc[0], scene=g.scene.iloc[0], kind=g.kind.iloc[0], sev=g.sev.iloc[0])
        for s in names + ['Random choice', 'Interpolation only (P00)']:
            row = dict(meta, variant=s)
            if s == 'Random choice':                       # expectation over a uniform pick
                row['Regret RMSE %'] = float((100 * (g.g_rmse - best_r) / best_r).mean())
                row['Regret accuracy %'] = float((100 * (g.g_acc_fix - best_a) / max(best_a, 1e-9)).mean())
                row['Better than median'] = float((g.g_rmse < med_r).mean())
                res.append(row); continue
            elif s.startswith('Interpolation'):
                pr, pa = p00.loc[case, 'g_rmse'], p00.loc[case, 'g_acc_fix']
            else:
                x = g[s]; pick = x.idxmax(); pr, pa = g.loc[pick, 'g_rmse'], g.loc[pick, 'g_acc_fix']
                for tn, (col, sg) in TARGETS.items():
                    y = sg * g[col]; m = y.notna() & x.notna()
                    row['rho ' + tn] = spearmanr(x[m], y[m])[0] if m.sum() > 3 and x[m].nunique() > 1 else np.nan
            row['Regret RMSE %'] = 100 * (pr - best_r) / best_r
            row['Regret accuracy %'] = 100 * (pa - best_a) / max(best_a, 1e-9)
            row['Better than median'] = float(pr < med_r)
            res.append(row)
    r = pd.DataFrame(res)
    r.to_csv(OUT / 'per_case_variant_scores.csv.gz', index=False)
    order = names + ['Random choice', 'Interpolation only (P00)']
    agg = {c: (c, 'median') for c in ['rho RMSE', 'rho Accuracy', 'rho Precision', 'rho Saccade F1', 'rho Coverage', 'Regret RMSE %', 'Regret accuracy %']}
    agg['Better than median'] = ('Better than median', 'mean')
    B = r.groupby('variant').agg(**agg).reindex(order)
    B.round(3).to_csv(OUT / 'table_B_variants.csv')
    bk = r[r.variant.isin(names)].pivot_table(index='variant', columns='kind', values='rho RMSE', aggfunc='median').reindex(names)[ORDER_K]
    ba = r[r.variant.isin(names)].pivot_table(index='variant', columns='kind', values='rho Accuracy', aggfunc='median').reindex(names)[ORDER_K]
    bc = r[r.variant.isin(names)].pivot_table(index='variant', columns='kind', values='rho Coverage', aggfunc='median').reindex(names)[ORDER_K]
    pd.concat({'rho RMSE': bk, 'rho Accuracy': ba, 'rho Coverage': bc}, axis=1).round(3).to_csv(OUT / 'table_B_variants_by_kind.csv')
    # scene-cluster bootstrap (scene x profile clusters)
    r['cluster'] = r.profile + '_' + r.scene.astype(str); cl = r.cluster.unique(); boot = []
    for s in names:
        rs = r[r.variant == s]; groups = {c: rs[rs.cluster == c] for c in cl}
        for tn in ['rho RMSE', 'rho Accuracy']:
            bs = [pd.concat([groups[c] for c in rng.choice(cl, len(cl))])[tn].median() for _ in range(500)]
            boot.append(dict(variant=s, target=tn, median=rs[tn].median(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)))
    rng_cov = np.random.default_rng(8)                     # separate stream: keeps the RMSE/accuracy intervals unchanged
    for s in names:
        rs = r[r.variant == s]; groups = {c: rs[rs.cluster == c] for c in cl}
        bs = [pd.concat([groups[c] for c in rng_cov.choice(cl, len(cl))])['rho Coverage'].median() for _ in range(500)]
        boot.append(dict(variant=s, target='rho Coverage', median=rs['rho Coverage'].median(), lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5)))
    pd.DataFrame(boot).round(3).to_csv(OUT / 'table_B_bootstrap.csv', index=False)
    return B, r


def table_C(d):
    P = d[~d.pid.isin(['RAW', 'P00'])].copy()
    ch = {'Path length': np.log(P.n_PL / P.b_PL), 'Mean velocity': np.log(P.n_VM / P.b_VM),
          'Velocity SD': np.log(P.n_VS / P.b_VS), 'Sample count': P.n_N / P.b_N,
          'Entropy (fixed bins)': P.n_Hfix - P.b_Hfix, 'Entropy (self-binned)': P.n_Hself - P.b_Hself,
          'KL divergence': P.i8_kl_divergence - P.b8_kl_divergence, 'Gini': P.i8_gini_coeff - P.b8_gini_coeff,
          'Lempel-Ziv': P.i8_lz_complexity - P.b8_lz_complexity}
    out = []
    for name, x in ch.items():
        P['_x'] = x
        for (k, case), g in P.groupby(['kind', 'case']):
            for tn, (col, sg) in TARGETS.items():
                m = g[col].notna() & g._x.notna()
                if m.sum() > 3 and g._x[m].nunique() > 1:
                    out.append(dict(metric=name, kind=k, target=tn, rho=spearmanr(g._x[m], g[col][m])[0]))
    C = pd.DataFrame(out).groupby(['metric', 'target', 'kind']).rho.median().unstack('kind')[ORDER_K]
    C.round(3).to_csv(OUT / 'table_C_metric_truth_rho.csv')
    return C


if __name__ == '__main__':
    d = load(); print('rows', len(d), 'cases', d.case.nunique())
    A = table_A(d); d2, names = variants(d); B, r = evaluate(d2, names); C = table_C(d)
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
    print(A.round(2)); print(B.round(2))
