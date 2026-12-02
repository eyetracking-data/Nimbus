#!/usr/bin/env python3
"""Fast integrity checks for the published NIMBUS controlled 20x5 data package."""
from pathlib import Path
from collections import Counter
import hashlib, json, sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def check(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print('OK:', msg)

def main():
    for name in ['per_recording.csv.gz','ranking_per_recording.csv.gz','metric_correlation_per_recording.csv.gz','tie_diagnostics.csv','dataset_inventory.csv','pipelines_25.csv']:
        check((ROOT/'data'/name).exists(), 'data/' + name)
    hashes=json.loads((ROOT/'docs/source_DATA_PROVENANCE_SHA256.json').read_text(encoding='utf-8'))
    for filename,sha in hashes.items():
        actual=hashlib.sha256((ROOT/'data'/filename).read_bytes()).hexdigest()
        check(actual==sha, 'original SHA256: '+filename)
    d=pd.read_csv(ROOT/'data/per_recording.csv.gz')
    i=pd.read_csv(ROOT/'data/dataset_inventory.csv')
    m=pd.read_csv(ROOT/'data/metric_correlation_per_recording.csv.gz')
    check(len(d)==97500, '97,500 main evaluation rows')
    check(len(i)==100, '100 source recordings')
    check(d[['dataset_code','file']].drop_duplicates().shape[0]==100, '100 unique recording files')
    check(d.groupby('dataset_code').file.nunique().to_dict()=={x:20 for x in ['d1','d2','d5','d6','d7']},'20 recordings per dataset')
    check(set(d.mask_protocol)=={'xy','x_only','y_only'}, 'all three mask protocols')
    check(d.pipeline_id.nunique()==25,'25 original pipelines')
    check(d.groupby(['dataset_code','file','mask_protocol']).size().eq(325).all(),'13 conditions x 25 pipelines per recording and mask')
    check(len(m)==62400, '62,400 metric association summaries')
    check((d.delta_shannon_entropy + d.delta_kl_divergence).dropna().abs().max()<1e-9,'KL vs Shannon delta identity')
    figs=list((ROOT/'results/figures').glob('*.png'))
    profiles=list((ROOT/'results/figures/pipeline_profiles_25').glob('P*_profil.png'))
    check(len(figs)==58,'58 main analysis figures')
    check(len(profiles)==25,'25 pipeline profiles')
    tables=list((ROOT/'results/tables').glob('*.csv'))
    check(len(tables)>=39, 'analysis CSV tables present')
    check(len(list((ROOT/'paper_figures').glob('*.png')))>=13,'paper figure exports present')
    for f in ['01_experiment_20x5_executed.ipynb','02_statistical_analysis_20x5_executed.ipynb']:
        check((ROOT/'notebooks'/f).is_file(),'notebooks/'+f)
    print('\nPASS: main controlled NIMBUS 20x5 package is internally consistent.')

if __name__=='__main__':main()
