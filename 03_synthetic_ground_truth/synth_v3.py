"""NIMBUS synthetic ground-truth benchmark, version 3 (28.11.2026).

Why synthetic: accuracy (distance to the *true* gaze position), precision and
event-detection quality need a known true trajectory and true event labels.
Recorded data only contain measured coordinates, which carry calibration error,
drift and noise themselves. The simulation therefore provides the reference that
real recordings cannot provide; the real-data reconstruction benchmark in the
article complements it.

Model overview (all units: pixels on a 1920x1080 screen, PPD = 40 px/deg):
  * latent eye movement at 2 kHz with four task grammars
      free_view, reading, video, desktop
  * fixations with OU drift and microsaccades (label 'micro'),
    saccades following the main sequence (duration = 2.2 ms/deg * A + 21 ms,
    skewed velocity profile), post-saccadic oscillation (label 'pso'),
    smooth pursuit (label 'pursuit')
  * five device profiles modelled after the five NIMBUS datasets (sampling rate,
    precision noise, native data loss, task)
  * baseline condition = device-native noise + native blinks only;
    added disturbance families at three severities:
      noise, spikes, blinks, trackloss, gaps, mixed, drift (negative control)
"""
from __future__ import annotations
import time, sys, os
from pathlib import Path
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
import nimbus_synth_study as S
from nimbus_pipeline_core import stable_seed

HERE = Path(__file__).resolve().parent
SEED = 20261129
SCREEN = np.array([1920., 1080.])
PPD = 40.0                      # pixels per degree of visual angle
DUR = 10.0                      # seconds per recording
FINE = 2000.0                   # Hz of the latent signal

# ---------------------------------------------------------------- devices
PROFILES = {
    # name: sampling rate, task, white+AR precision noise (deg RMS), native loss share
    'EyeT-like':      dict(fs=120, task='free_view', noise_deg=0.15, loss=0.067),
    'Autism-like':    dict(fs=60,  task='video',     noise_deg=0.25, loss=0.051),
    'ETDD70-like':    dict(fs=250, task='reading',   noise_deg=0.05, loss=0.039),
    'Hollywood-like': dict(fs=500, task='video',     noise_deg=0.03, loss=0.108),
    'Desktop-like':   dict(fs=30,  task='desktop',   noise_deg=0.40, loss=0.045),
}
KINDS = ['baseline', 'noise', 'spikes', 'blinks', 'trackloss', 'gaps', 'mixed', 'drift']
SEVS = ['low', 'medium', 'high']


# ---------------------------------------------------------------- latent model
def _saccade(rng, p0, p1, fine_dt):
    """Main-sequence saccade with skewed velocity profile and PSO tail."""
    A = np.linalg.norm(p1 - p0) / PPD                       # amplitude in deg
    dur = (2.2 * A + 21.0) / 1000.0                         # Carpenter main sequence
    n = max(3, int(round(dur / fine_dt)))
    u = (np.arange(n) + 0.5) / n
    v = u ** 2 * (1 - u) ** 3.2                             # peak at ~38 % (skewed)
    s = np.cumsum(v); s /= s[-1]
    traj = p0 + s[:, None] * (p1 - p0)
    # post-saccadic oscillation: damped 25 Hz, amplitude 2-4 % of A (max 0.4 deg)
    npso = int(0.025 / fine_dt)
    tt = np.arange(npso) * fine_dt
    amp = min(0.4 * PPD, rng.uniform(0.02, 0.04) * A * PPD) if A > 1.0 else 0.0
    d = (p1 - p0) / max(np.linalg.norm(p1 - p0), 1e-9)
    pso = p1 + (amp * np.exp(-tt / 0.008) * np.sin(2 * np.pi * 25 * tt))[:, None] * d
    return traj, pso


def _fixation(rng, p, dur, fine_dt):
    """Fixation with OU drift around the target and Poisson microsaccades."""
    n = max(1, int(round(dur / fine_dt)))
    xy = np.empty((n, 2)); lab = np.full(n, 'fixation', dtype='U9')
    tau, sd = 0.25, 0.08 * PPD                              # drift ~0.08 deg SD
    a = np.exp(-fine_dt / tau); k = sd * np.sqrt(1 - a * a)
    off = np.zeros(2); i = 0
    next_ms = rng.exponential(1.0) if dur > 0.3 else np.inf  # ~1 microsaccade / s
    while i < n:
        if i * fine_dt >= next_ms and i < n - 30:
            amp = rng.uniform(0.1, 0.6) * PPD
            direc = -off / max(np.linalg.norm(off), 1e-9) if np.linalg.norm(off) > 1 else rng.normal(size=2)
            direc /= max(np.linalg.norm(direc), 1e-9)
            tr, _ = _saccade(rng, p + off, p + off + amp * direc, fine_dt)
            m = min(len(tr), n - i)
            xy[i:i + m] = tr[:m]; lab[i:i + m] = 'micro'
            off = tr[m - 1] - p; i += m
            next_ms = i * fine_dt + rng.exponential(1.0)
            continue
        off = a * off + rng.normal(0, k, 2)
        xy[i] = p + off; i += 1
    return xy, lab, p + off


def _clip(p, margin=60):
    return np.clip(p, [margin, margin], SCREEN - margin)


def latent_scene(scene_id: int, task: str, duration=DUR, seed=SEED, key=''):
    rng = np.random.default_rng(stable_seed(seed, 'latent', task, key, scene_id))
    fdt = 1.0 / FINE
    XY = []; LAB = []
    t_now = 0.0
    if task == 'reading':
        line_h = 1.2 * PPD; x0, x1 = 300.0, 1620.0
        y = rng.uniform(250, 350); p = np.array([x0 + rng.uniform(0, 40), y])
    else:
        p = _clip(np.array([rng.uniform(300, 1620), rng.uniform(200, 880)]))
    fix_med = dict(free_view=0.28, reading=0.22, video=0.35, desktop=0.30)[task]
    amp_med = dict(free_view=5.0, video=6.0, desktop=4.0)
    while t_now < duration:
        fd = float(np.clip(rng.lognormal(np.log(fix_med), 0.40), 0.08, 1.2))
        xy, lab, p_end = _fixation(rng, p, fd, fdt)
        XY.append(xy); LAB.append(lab); t_now += len(xy) * fdt
        p = p_end
        # optional smooth pursuit
        pursuit_p = dict(free_view=0.0, reading=0.0, video=0.25, desktop=0.12)[task]
        if rng.uniform() < pursuit_p:
            dur = rng.uniform(0.2, 0.6)
            speed = rng.uniform(5, 15) if task == 'video' else rng.uniform(10, 25)   # deg/s
            direc = np.array([0.0, 1.0]) if task == 'desktop' else rng.normal(size=2)
            direc /= np.linalg.norm(direc)
            n = int(dur / fdt); tt = np.arange(1, n + 1) * fdt
            tr = p + (speed * PPD * tt)[:, None] * direc
            tr = np.clip(tr, [40, 40], SCREEN - 40)
            XY.append(tr); LAB.append(np.full(n, 'pursuit', dtype='U9')); t_now += n * fdt
            p = tr[-1]
        # next saccade target
        if task == 'reading':
            if p[0] > x1 - 60:                                  # return sweep
                tgt = np.array([x0 + rng.uniform(0, 60), p[1] + line_h])
                if tgt[1] > 950: tgt[1] = rng.uniform(250, 350)
            elif rng.uniform() < 0.15:                          # regression
                tgt = p + [-rng.uniform(0.8, 2.5) * PPD, 0]
            else:
                tgt = p + [rng.lognormal(np.log(2.0), 0.35) * PPD, rng.normal(0, 0.1 * PPD)]
        else:
            A = float(np.clip(rng.lognormal(np.log(amp_med[task]), 0.6), 0.8, 25))
            th = rng.uniform(0, 2 * np.pi)
            tgt = p + A * PPD * np.array([np.cos(th), np.sin(th)])
        tgt = _clip(tgt)
        tr, pso = _saccade(rng, p, tgt, fdt)
        XY += [tr, pso]; LAB += [np.full(len(tr), 'saccade', dtype='U9'), np.full(len(pso), 'pso', dtype='U9')]
        t_now += (len(tr) + len(pso)) * fdt
        p = pso[-1]
    xy = np.vstack(XY); lab = np.concatenate(LAB)
    n = int(duration * FINE)
    return np.arange(n) * fdt, xy[:n], lab[:n]


def sample(master, fs, duration=DUR, rng=None):
    ft, xy, lab = master
    t = np.arange(0, duration, 1.0 / fs)
    if rng is not None:                                        # small timestamp jitter
        t = t + rng.normal(0, 0.02 / fs, len(t)); t[0] = 0; t = np.sort(t)
    y = np.column_stack([np.interp(t, ft, xy[:, 0]), np.interp(t, ft, xy[:, 1])])
    ids = np.clip(np.searchsorted(ft, t, side='right') - 1, 0, len(ft) - 1)
    return t, y, lab[ids]


# ---------------------------------------------------------------- disturbances
def _ar1(n, sd, rho, rng):
    e = rng.normal(0, sd * np.sqrt(1 - rho ** 2), size=(n, 2)); x = np.zeros((n, 2)); x[0] = rng.normal(0, sd, 2)
    for i in range(1, n): x[i] = rho * x[i - 1] + e[i]
    return x


def _noise(n, sd, rng):
    """Precision noise with white and coloured share; returns px."""
    return 0.5 * rng.normal(0, sd, (n, 2)) + 0.85 * _ar1(n, sd, 0.6, rng)


def _blink(a, nanm, t, rng, st, dur):
    edge = rng.uniform(0.02, 0.04); A = rng.uniform(30, 150)
    pre = (t >= st - edge) & (t < st); gap = (t >= st) & (t < st + dur)
    post = (t >= st + dur) & (t < st + dur + 1.5 * edge)
    a[pre, 1] += A * ((t[pre] - (st - edge)) / edge)            # lid pulls y down
    a[post, 1] += A * 0.7 * np.exp(-(t[post] - (st + dur)) / (edge / 2))
    nanm[gap] = True


def corrupt(t, truth, profile, kind, sev, rng):
    pr = PROFILES[profile]; n = len(t); a = truth.copy(); nanm = np.zeros(n, bool)
    k = SEVS.index(sev) if sev in SEVS else 0
    # device baseline: precision noise + native blinks to reach the profile's loss share
    a += _noise(n, pr['noise_deg'] * PPD, rng)
    target = pr['loss'] * DUR; used = 0.0
    while used < target:
        dur = rng.uniform(0.10, 0.30); st = rng.uniform(0.3, DUR - 0.5)
        _blink(a, nanm, t, rng, st, dur); used += dur
    if kind in ('noise', 'mixed'):
        a += _noise(n, [0.10, 0.25, 0.50][k if kind == 'noise' else 1] * PPD, rng)
    if kind in ('spikes', 'mixed'):
        m = max(2, int(round(n * [.005, .01, .02][k])))
        for i in rng.choice(n - 5, m, replace=False):
            L = 1 if rng.uniform() < .5 else int(rng.integers(2, 5)); ang = rng.uniform(0, 2 * np.pi)
            a[i:i + L] += rng.uniform(100, 500) * np.array([np.cos(ang), np.sin(ang)])
    if kind in ('blinks', 'mixed'):
        for _ in range(max(1, rng.poisson([1.5, 3.0, 5.0][k]))):
            _blink(a, nanm, t, rng, rng.uniform(0.3, DUR - 0.6), rng.uniform(0.08, 0.25))
    if kind in ('trackloss', 'mixed'):
        for _ in range([1, 3, 6][k]):
            L = int(rng.integers(3, 16)); i = int(rng.integers(0, n - L)); a[i:i + L] = [0., 0.]
    if kind == 'gaps':                                          # long tracking losses (NaN)
        share = [0.02, 0.05, 0.10][k]; L = max(2, int(share * n / 2))
        for _ in range(2):
            i = int(rng.integers(0, n - L)); nanm[i:i + L] = True
    if kind == 'drift':                                         # negative control
        u = t / t[-1]; dv = rng.normal(size=2); dv /= np.linalg.norm(dv)
        a += ([10, 40, 120][k] * (u - .5) * 2)[:, None] * dv
    a[nanm] = np.nan
    return a


# ---------------------------------------------------------------- evaluation
def complete(t, a):
    out = a.copy(); g = np.isfinite(a).all(1)
    if g.sum() < 2: return None
    for j in range(2): out[:, j] = np.interp(t, t[g], a[g, j])
    return out


def metrics(t, xy, edges=None):
    g = np.isfinite(xy).all(1); p = xy[g]; tt = t[g]; o = {'N': float(len(tt))}
    if len(tt) < 10: return o, edges
    dt = np.diff(tt); d = np.linalg.norm(np.diff(p, axis=0), axis=1); ok = dt > 0; v = d[ok] / dt[ok]
    o.update(PL=d.sum(), VM=v.mean(), VS=v.std())
    own = [np.linspace(p[:, j].min(), p[:, j].max() + 1e-9, 33) for j in range(2)]
    if edges is None: edges = own
    for tag, e in (('Hself', own), ('Hfix', edges)):
        H = np.histogram2d(p[:, 0], p[:, 1], bins=e)[0].ravel(); pr = H[H > 0] / max(H.sum(), 1)
        o[tag] = -(pr * np.log2(pr)).sum()
    return o, edges


SACC_THR = 30.0 * PPD           # I-VT threshold 30 deg/s


def truth_dims(t, truth, labels, est_complete, est_raw):
    """Ground-truth quality dimensions of a pipeline output."""
    r = dict(rmse=np.nan, rmse_obs=np.nan, acc_fix=np.nan, prec_fix=np.nan, f1_sacc=np.nan,
             coverage=float(np.isfinite(est_raw).all(1).mean()))
    ok = np.isfinite(est_raw).all(1)
    if ok.any(): r['rmse_obs'] = float(np.sqrt(np.mean(np.sum((est_raw[ok] - truth[ok]) ** 2, 1))))
    if est_complete is None: return r
    e = est_complete
    r['rmse'] = float(np.sqrt(np.mean(np.sum((e - truth) ** 2, 1))))
    idx = np.flatnonzero(labels == 'fixation')
    segs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1) if len(idx) else []
    offs, s2s = [], []
    for s in segs:
        if len(s) < 3: continue
        offs.append(np.linalg.norm(e[s].mean(0) - truth[s].mean(0)))
        s2s.append(np.mean(np.sum(np.diff(e[s], axis=0) ** 2, 1)))
    if offs: r['acc_fix'] = float(np.median(offs))
    if s2s: r['prec_fix'] = float(np.sqrt(np.mean(s2s)))
    v = np.r_[0, np.linalg.norm(np.diff(e, axis=0), axis=1) / np.maximum(np.diff(t), 1e-6)]
    use = ~np.isin(labels, ['micro', 'pso'])                    # ambiguous samples excluded
    pred = (v > SACC_THR) & use; true = (labels == 'saccade') & use
    tp = (pred & true).sum(); r['f1_sacc'] = float(2 * tp / max(pred.sum() + true.sum(), 1))
    return r


P00 = dict(pipeline_id='P00', mv='interp', outlier='none', norm='none', butter='no', fourier='no', cap='no')


def run_case(profile, scene, kind, sev, master=None, pipes=None):
    pr = PROFILES[profile]
    pipes = pipes or S.pipeline_table()
    master = master or latent_scene(scene, pr['task'], key=profile)
    rng = np.random.default_rng(stable_seed(SEED, profile, scene, kind, sev))
    t, truth, labels = sample(master, pr['fs'], rng=rng)
    obs = corrupt(t, truth, profile, kind, sev, rng)
    b, edges = metrics(t, obs); b8 = S.intrinsic8(t, obs)
    base = dict(profile=profile, fs=pr['fs'], task=pr['task'], scene=scene, kind=kind, sev=sev)
    rows = []
    raw = truth_dims(t, truth, labels, complete(t, obs), obs)
    rows.append(dict(**base, pid='RAW', **{'g_' + k: v for k, v in raw.items()}))
    for pipe in [P00] + pipes:
        if pipe['pipeline_id'] == 'P00':
            nat = complete(t, obs); nat = obs.copy() if nat is None else nat; internal = nat
        else:
            nat, internal = S.process_pipeline(t, obs, pipe)
        an, _ = metrics(t, nat, edges); ai, _ = metrics(t, internal, None)
        a8 = S.intrinsic8(t, internal)
        g = truth_dims(t, truth, labels, complete(t, nat), nat)
        r = dict(**base, pid=pipe['pipeline_id'], mv=pipe['mv'], out=pipe['outlier'], norm=pipe['norm'],
                 filt='BW' if pipe['butter'] == 'yes' else 'FT' if pipe['fourier'] == 'yes' else 'none',
                 cap=pipe['cap'], **{'g_' + k: v for k, v in g.items()})
        for kk in ['N', 'PL', 'VM', 'VS', 'Hself', 'Hfix']:
            r['b_' + kk] = b.get(kk, np.nan); r['n_' + kk] = an.get(kk, np.nan); r['i_' + kk] = ai.get(kk, np.nan)
        for m in ['kl_divergence', 'gini_coeff', 'lz_complexity']:
            r['b8_' + m] = b8[m]; r['i8_' + m] = a8[m]
        rows.append(r)
    return rows


def conditions():
    return [('baseline', '-')] + [(k, s) for k in KINDS[1:] for s in SEVS]


def run_scene(args):
    profile, scene, outdir = args
    path = Path(outdir) / f'{profile}_scene{scene:02d}.pkl'
    if path.exists(): return str(path)
    pipes = S.pipeline_table(); master = latent_scene(scene, PROFILES[profile]['task'], key=profile)
    rows = []
    for kind, sev in conditions():
        rows += run_case(profile, scene, kind, sev, master, pipes)
    tmp = path.with_suffix('.tmp'); pd.DataFrame(rows).to_pickle(tmp); os.replace(tmp, path)
    return str(path)


def run_all(scenes=range(16), profiles=tuple(PROFILES), outdir=HERE / 'results' / 'cases', processes=2):
    from multiprocessing import Pool
    Path(outdir).mkdir(parents=True, exist_ok=True)
    jobs = [(p, s, str(outdir)) for s in scenes for p in profiles]
    t0 = time.time()
    with Pool(processes) as pool:
        for i, f in enumerate(pool.imap_unordered(run_scene, jobs)):
            print(f'{i + 1}/{len(jobs)} {Path(f).name} {time.time() - t0:.0f}s', flush=True)


def load_all(outdir=HERE / 'results' / 'cases'):
    outdir = Path(outdir); z = outdir.parent / 'cases.zip'
    if not any(outdir.glob('*.pkl')) and z.exists():           # cached results shipped as one archive
        import zipfile; outdir.mkdir(parents=True, exist_ok=True); zipfile.ZipFile(z).extractall(outdir)
    return pd.concat([pd.read_pickle(f) for f in sorted(Path(outdir).glob('*.pkl'))], ignore_index=True)


if __name__ == '__main__':
    s0, s1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 16)
    run_all(range(s0, s1))
