"""Metric-wise results of the intrinsic audit.
For each metric: share of the variance of within-recording ranks of the delta explained by
each pipeline stage (eta^2, one factor at a time), and the median change per
stage option. Reads ../results/results_full_eval/metrics_per_file_8metrics.csv,
writes ../results/metric_effects/*.csv."""
import os, numpy as np, pandas as pd
here=os.path.dirname(os.path.abspath(__file__))
src=os.path.join(here,'..','results','results_full_eval','metrics_per_file_8metrics.csv')
out=os.path.join(here,'..','results','metric_effects'); os.makedirs(out,exist_ok=True)
d=pd.read_csv(src)
d['filter']=np.where(d.butter.eq('yes'),'butterworth',np.where(d.fourier.eq('yes'),'fourier','none'))
d['rec']=d.dataset+'/'+d.file
M={'path_length':'PL','vel_mean':'VM','vel_std':'VS','sample_count':'SC',
   'shannon_entropy':'H','kl_divergence':'KL','gini_coeff':'G','lz_complexity':'LZ'}
ST={'mv':'MV','outlier':'OUT','norm':'NORM','filter':'FILTER','cap':'CAP'}
rows=[]
for m,ab in M.items():
    # within-recording ranks of the delta (scale-free, ties averaged)
    y=d.groupby('rec')['delta_'+m].rank(method='average'); yc=y-d.groupby('rec')['delta_'+m].transform(lambda v: (len(v)+1)/2)
    tot=(yc**2).sum()
    r={'metric':ab}
    for s,sa in ST.items():
        g=d.assign(yc=yc).groupby(['rec',s])['yc'].transform('mean')
        r[sa]=float((g**2).sum()/tot) if tot>0 else np.nan
    rows.append(r)
eta=pd.DataFrame(rows); eta.to_csv(os.path.join(out,'eta2_by_stage.csv'),index=False)
# relative change for retention; absolute delta for bounded metrics
d['rel_SC']=d.delta_sample_count/d.sample_count_before
med=[]
for s in ST:
    for lv,g in d.groupby(s):
        med.append({'stage':ST[s],'option':lv,
          'SC_rel_median':g.rel_SC.median(),'SC_rel_mean':g.rel_SC.mean(),
          'H_median':g.delta_shannon_entropy.median(),
          'G_median':g.delta_gini_coeff.median(),
          'LZ_median':g.delta_lz_complexity.median(),
          'LZ_zero_share':(g.delta_lz_complexity.abs()<1e-12).mean()})
med=pd.DataFrame(med); med.to_csv(os.path.join(out,'median_change_by_option.csv'),index=False)
pd.set_option('display.width',200)
print(eta.round(3)); print(med.round(4))
