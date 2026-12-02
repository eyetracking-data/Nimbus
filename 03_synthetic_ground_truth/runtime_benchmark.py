"""Runtime of the 25 NIMBUS pipelines on the synthetic ground-truth corpus.

Uses the same recordings as the composite-index evaluation (synth_v3.py):
five device profiles (30-500 Hz, 10 s each), all 22 conditions
(baseline + 7 disturbance families x 3 severities). To keep the run short,
the first N_SCENES scenes per profile are timed (default 2 -> 220 recordings).

For every recording and pipeline the script measures
  * prep:  preprocessing only (MV -> OUT -> CAP -> NORM -> FILTER),
  * total: preprocessing plus the eight intrinsic metrics of the output.
Single process, one thread (n_jobs=1, BLAS threads = 1), median of REPEATS runs.

Usage:  python runtime_benchmark.py [N_SCENES] [REPEATS]
Output: results/runtime_per_recording.csv.gz, results/table_D_runtime.csv
"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(v, '1')
import sys, time, platform
from pathlib import Path
import numpy as np, pandas as pd
import synth_v3 as V
import nimbus_synth_study as S
from nimbus_pipeline_core import stable_seed

HERE = Path(__file__).resolve().parent
N_SCENES = int(sys.argv[1]) if len(sys.argv) > 1 else 2
REPEATS = int(sys.argv[2]) if len(sys.argv) > 2 else 3


def timed(f, *a):
    ts = []
    for _ in range(REPEATS):
        s = time.perf_counter(); out = f(*a); ts.append(time.perf_counter() - s)
    return float(np.median(ts)), out


def main():
    pipes = S.pipeline_table(); rows = []
    for profile, pr in V.PROFILES.items():
        for scene in range(N_SCENES):
            master = V.latent_scene(scene, pr['task'], key=profile)
            for kind, sev in V.conditions():
                rng = np.random.default_rng(stable_seed(V.SEED, profile, scene, kind, sev))
                t, truth, _ = V.sample(master, pr['fs'], rng=rng)
                obs = V.corrupt(t, truth, profile, kind, sev, rng)
                for p in pipes:
                    prep, (_, internal) = timed(S.process_pipeline, t, obs, p)
                    met, _ = timed(S.intrinsic8, t, internal)
                    rows.append(dict(profile=profile, fs=pr['fs'], n=len(t), scene=scene, kind=kind,
                                     sev=sev, pid=p['pipeline_id'], mv=p['mv'], out=p['outlier'],
                                     norm=p['norm'], filt='BW' if p['butter'] == 'yes' else
                                     'FT' if p['fourier'] == 'yes' else 'none', cap=p['cap'],
                                     prep_ms=prep * 1e3, total_ms=(prep + met) * 1e3))
        print(profile, 'done', flush=True)
    d = pd.DataFrame(rows)
    (HERE / 'results').mkdir(exist_ok=True)
    d.to_csv(HERE / 'results' / 'runtime_per_recording.csv.gz', index=False)
    keys = ['pid', 'mv', 'out', 'norm', 'filt', 'cap']
    tab = d.groupby(keys).agg(prep_median_ms=('prep_ms', 'median'),
                              total_median_ms=('total_ms', 'median'),
                              total_p90_ms=('total_ms', lambda s: s.quantile(.9))).reset_index()
    for prof in V.PROFILES:
        tab[f'total_ms_{prof}'] = d[d.profile == prof].groupby('pid').total_ms.median().values
    tab = tab.round(2)
    tab.to_csv(HERE / 'results' / 'table_D_runtime.csv', index=False)
    print(tab.to_string(index=False))
    print(f'{len(d) // 25} recordings x 25 pipelines, {REPEATS} repeats;',
          platform.machine(), 'Python', platform.python_version(), os.cpu_count(), 'cores')


if __name__ == '__main__':
    main()
