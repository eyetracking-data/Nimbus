"""NIMBUS synthetic ground-truth extension, version 1.0.

Scientific scope: synthetic eye-movement *proxy*, not recordings from human eyes.
All scenario-level correlations and fitted weights must be grouped by latent scene_id.
Original 25 configurations and original EIGHT intrinsic metric definitions retained.
Historical FIVE-component quality-score orientation and global z parameters are
recovered numerically from 10,150 original NIMBUS rows (see JSON provenance).

Run from an offline Python 3.12/3.13 environment with numpy/pandas/scipy/sklearn.
"""
from __future__ import annotations
import hashlib, json, math, os, time, warnings
from pathlib import Path
from dataclasses import dataclass, asdict
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.signal import butter, sosfiltfilt
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
from nimbus_pipeline_core import fill_missing, scale_fit, filter_1d, stable_seed

HERE=Path(__file__).resolve().parent
SCREEN=np.array([1920.,1080.])
METRICS=['path_length','vel_std','sample_count','vel_mean','shannon_entropy','kl_divergence','gini_coeff','lz_complexity']
FIVE=['delta_path_length','delta_vel_std','delta_vel_mean','delta_sample_count','delta_shannon_entropy']
SIGNS=np.array([-1,-1,-1,-1,+1],dtype=float) # exact historical! counts rewarded when removed
DATASETS=['sim_30Hz','sim_60Hz','sim_120Hz','sim_250Hz','sim_629Hz']
DUR=8.0
LEVELS={
 'low': dict(missing=.05,spike=.01,jitter=2.,drift=10.),
 'medium':dict(missing=.15,spike=.03,jitter=6.,drift=40.),
 'high':dict(missing=.30,spike=.07,jitter=14.,drift=120.),
}
KINDS=['missing','spikes','jitter','drift','mixed']

@dataclass
class Settings:
 mode:str='pilot'
 seed:int=20261021
 duration_s:float=DUR
 n_trajectories:int=3
 frequencies:tuple=(30,60,120,250,629)
 severities:tuple=('low','medium','high')
 kinds:tuple=('missing','spikes','jitter','drift','mixed')
 replicas:int=1
 output_dir:str=''
 iforest_estimators:int=100
 cutoff_hz:float=10.0
 start_traj:int=0
 def tuned(self):
  d=asdict(self)
  if self.mode=='smoke':d.update(n_trajectories=1,frequencies=(60,),severities=('low',),kinds=('missing','spikes'),replicas=1)
  if self.mode=='pilot':d.update(n_trajectories=3,frequencies=(30,120,250),severities=('low','high'),replicas=1)
  if self.mode=='full':d.update(n_trajectories=20,frequencies=(30,60,120,250,629),severities=('low','medium','high'),replicas=2)
  if self.mode not in ('smoke','pilot','full','custom'):raise ValueError('mode must smoke/pilot/full/custom')
  return Settings(**d)
 def outpath(self):
  return Path(self.output_dir).expanduser().resolve() if self.output_dir else HERE/'output'/self.mode


def pipeline_table():
 p=pd.read_csv(HERE/'pipelines_25_original.csv',dtype=str)
 assert len(p)==25 and len(set(p.pipeline_id))==25
 return p.to_dict('records')


def latent_scene(scene_id:int, duration_s:float=8.0, seed:int=20261021):
 """Construct a continuous 2D gaze proxy at 2kHz; return fine timeline,
 gaze truth (px), event labels and event records. Fixed scene reused at each Hz.

 Events: fixations with small correlated physiological micro-motion; saccades
 with minimum-jerk trajectory and amplitude-dependent duration; optional slow
 smooth pursuits. These are *plausible stylized* not biomechanically validated.
 """
 rng=np.random.default_rng(stable_seed(seed,'latent',scene_id))
 dt=.0005; fine_t=np.arange(0,duration_s+dt/2,dt)
 xy=np.empty((len(fine_t),2));label=np.empty(len(fine_t),dtype='U10')
 events=[]; origin=np.array([rng.uniform(350,1570),rng.uniform(200,880)])
 cur=0.
 while cur < duration_s:
  f_d=float(np.clip(rng.lognormal(np.log(.28),.40),.12,.85))
  end=min(duration_s,cur+f_d)
  ind=(fine_t>=cur)&(fine_t<end)
  xy[ind]=origin; label[ind]='fixation'
  events.append(dict(kind='fixation',start_s=round(cur,5),end_s=round(end,5),x0=round(origin[0],2),y0=round(origin[1],2)))
  cur=end
  if cur>=duration_s:break
  if rng.uniform()<.16:
   end=min(duration_s,cur+float(rng.uniform(.25,.65)))
   direction=rng.normal(size=2);direction/=max(np.linalg.norm(direction),1e-8)
   target=np.clip(origin+direction*rng.uniform(70,200),[90,75],SCREEN-[90,75])
   u=np.clip((fine_t[(fine_t>=cur)&(fine_t<end)]-cur)/max(end-cur,1e-5),0,1)
   z=u*u*(3-2*u)
   ind=(fine_t>=cur)&(fine_t<end)
   xy[ind]=origin+z[:,None]*(target-origin);label[ind]='pursuit'
   events.append(dict(kind='pursuit',start_s=round(cur,5),end_s=round(end,5),amplitude_px=round(float(np.linalg.norm(target-origin)),2)))
   origin=target;cur=end
   if cur>=duration_s:break
  dist=float(np.clip(rng.lognormal(np.log(250),.70),35,800))
  theta=float(rng.uniform(0,2*np.pi))
  target=np.clip(origin+dist*np.array([np.cos(theta),np.sin(theta)]),[80,70],SCREEN-[80,70])
  actual=float(np.linalg.norm(target-origin))
  # Approx. 18–75 ms: main-sequence-inspired, not calibrated physiology
  s_d=float(np.clip(.017+.000065*actual,.019,.075))
  end=min(duration_s,cur+s_d)
  ind=(fine_t>=cur)&(fine_t<end);u=np.clip((fine_t[ind]-cur)/max(end-cur,1e-5),0,1)
  ease=10*u**3-15*u**4+6*u**5
  xy[ind]=origin+ease[:,None]*(target-origin);label[ind]='saccade'
  events.append(dict(kind='saccade',start_s=round(cur,5),end_s=round(end,5),amplitude_px=round(actual,2)))
  cur=end;origin=target
 xy[-1]=origin;label[-1]='fixation'
 # Low-amplitude, temporally correlated fixation drift (OU-like), also
 # added during pursuit/saccades in this stylized sensor/eye model.
 tau=.027;alpha=np.exp(-dt/tau);sigma=1.7*np.sqrt(1-alpha**2)
 mic=np.zeros((len(fine_t),2));micro_rng=np.random.default_rng(stable_seed(seed,'micro',scene_id))
 kicks=micro_rng.normal(size=(len(fine_t),2))*sigma
 for i in range(1,len(mic)):mic[i]=alpha*mic[i-1]+kicks[i]
 xy=np.clip(xy+mic,[0,0],SCREEN)
 return fine_t,xy,label,pd.DataFrame(events)


def resample_scene(master,freq:int,duration_s:float=DUR):
 ft,xy,labels,_=master
 t=np.arange(0,duration_s,1/freq,dtype=float)
 y=np.column_stack([np.interp(t,ft,xy[:,0]),np.interp(t,ft,xy[:,1])])
 ids=np.clip(np.searchsorted(ft,t,side='right')-1,0,len(ft)-1)
 return t,y,labels[ids]


def corrupt(t,truth,kind,severity,seed):
 rng=np.random.default_rng(seed); c=LEVELS[severity];a=truth.copy();n=len(a)
 mask=np.zeros(n,bool);spike_mask=np.zeros(n,bool)
 if kind in ('missing','mixed'):
  target=max(1,int(round(n*c['missing'])))
  # A block of ~ 45% of missing samples + random point dropouts.
  block=min(max(1,int(target*.45)),n)
  a0=int(rng.integers(0,n-block+1));mask[a0:a0+block]=True
  rest=target-mask.sum()
  if rest>0:mask[rng.choice(np.flatnonzero(~mask),rest,replace=False)]=True
 if kind in ('spikes','mixed'):
  count=max(1,int(round(n*c['spike'])))
  spike_mask[rng.choice(n,count,replace=False)]=True
  idx=np.flatnonzero(spike_mask)
  ang=rng.uniform(0,2*np.pi,size=len(idx)); mag=rng.uniform(65,1.0*max(80,c['drift']*4),len(idx)) if severity!='low' else rng.uniform(45,100,len(idx))
  a[idx]+=np.column_stack((np.cos(ang),np.sin(ang)))*mag[:,None]
 if kind in ('jitter','mixed'):
  a+=rng.normal(0,c['jitter'],size=a.shape)
 if kind in ('drift','mixed'):
  phase=float(rng.uniform(0,np.pi*2)); direction=rng.normal(size=2);direction/=max(np.linalg.norm(direction),1e-9)
  u=t/max(t[-1],1e-6)
  drift=c['drift']*(.6*(u-.5)*2+.4*np.sin(2*np.pi*u+phase))
  a+=drift[:,None]*direction[None,:]
 a[mask]=np.nan
 return a,dict(injected_missing_rate=float(mask.mean()),injected_spike_rate=float(spike_mask.mean()),jitter_sd_px=(c['jitter'] if kind in ('jitter','mixed') else 0),drift_peak_px=(c['drift'] if kind in ('drift','mixed') else 0)),mask,spike_mask


def _lz_original(x,y,max_n=5000):
 idx=np.flatnonzero(np.isfinite(x)&np.isfinite(y))
 if len(idx)<10:return np.nan
 if len(idx)>max_n:idx=idx[np.linspace(0,len(idx)-1,max_n).astype(int)]
 xx,yy=x[idx],y[idx]
 codes=(xx>np.nanmedian(xx)).astype(int)+2*(yy>np.nanmedian(yy)).astype(int)
 seq=''.join(map(str,codes.tolist()));n=len(seq)
 i=c=0
 while i<n:
  l=1
  while i+l<=n and seq[i:i+l] in seq[:i]:l+=1
  c+=1;i+=l
 return float(c*np.log2(n)/n)


def intrinsic8(t,xy):
 """8 historical formulae, including histogram binning per current signal.
 Reflect native-valued BEFORE & normalized-coordinate AFTER, as in NIMBUS.
 """
 g=np.isfinite(xy).all(axis=1)&np.isfinite(t)
 p=xy[g];tt=t[g];ans={k:np.nan for k in METRICS}
 ans['sample_count']=float(len(tt))
 if len(tt)<10:return ans
 dt=np.diff(tt);dif=np.diff(p,axis=0);ok=dt>0
 dist=np.linalg.norm(dif[ok],axis=1)
 vel=dist/dt[ok]
 if len(vel):
  ans.update(path_length=float(dist.sum()),vel_std=float(vel.std()),vel_mean=float(vel.mean()))
 H=np.histogram2d(p[:,0],p[:,1],bins=32)[0].ravel().astype(float)
 probs=H[H>0]/max(H.sum(),1)
 ans['shannon_entropy']=float(-(probs*np.log2(probs)).sum())
 ans['kl_divergence']=float((probs*np.log2(probs*len(H))).sum())
 r=np.sort(np.sqrt((p*p).sum(axis=1)));n=len(r)
 ans['gini_coeff']=float((2*np.dot(np.arange(1,n+1),r)/(n*r.sum())-(n+1)/n)) if r.sum()>0 else 0.
 ans['lz_complexity']=_lz_original(p[:,0],p[:,1]);return ans


def process_pipeline(t,obs,pipe,iforest_estimators=100,cutoff_hz=10.0):
 """NIMBUS's 25 stages: MV -> OUT -> Cap -> NORM -> filter.
 Return aligned pixel-space output for RMSE AND normalized pipeline output
 for historical intrinsic metrics. Deletions are NaN on original time grid.
 The original published implementation removes missing samples *before* MV;
 this experimental repair preserves gaps, and is NOT a byte-exact rerun.
 """
 n=len(t);a=obs.copy();keep=np.ones(n,bool)
 if pipe['mv']=='delete': keep &= np.isfinite(a).all(axis=1)
 else:a=np.array(fill_missing(a,pipe['mv']),dtype=float,copy=True)
 idx=np.flatnonzero(keep & np.isfinite(a).all(axis=1));bad=np.zeros(len(idx),bool)
 if len(idx)>=3:
  v=a[idx].copy();m=pipe['outlier']
  if m=='iforest' and len(idx)>=20:
   clf=IsolationForest(n_estimators=iforest_estimators,contamination=.01,random_state=0,n_jobs=1)
   bad=clf.fit_predict(v)==-1
  elif m=='zscore':
   sd=v.std(axis=0);sd[sd<1e-12]=1
   bad=(np.abs((v-v.mean(axis=0))/sd)>5).any(axis=1)
  elif m=='winsorize':
   lo,hi=np.percentile(v,[.5,99.5],axis=0);a[idx]=np.clip(v,lo,hi)
  elif m=='delete':pass # historical 'delete' removes invalid rows only
  else:raise ValueError(m)
  keep[idx[bad]]=False
 keep &= np.isfinite(a).all(axis=1)
 idx=np.flatnonzero(keep)
 native=np.full((n,2),np.nan);internal=np.full((n,2),np.nan)
 if len(idx)<3:return native,internal
 v=a[idx].copy()
 if pipe['cap']=='yes':v=np.clip(v,[0,0],SCREEN)
 center,scale=scale_fit(v,pipe['norm']);norm=(v-center)/scale
 method='butter' if pipe['butter']=='yes' else 'fourier' if pipe['fourier']=='yes' else 'none'
 processed=filter_1d(norm,t[idx],method,cutoff_hz)
 internal[idx]=processed
 native[idx]=processed*scale+center
 return native,internal


def evaluate_rmse(t,reference,observed,processed):
 """FULL-GRID RMSE with *fixed assessment-only* linear fill for NaN samples.
 Unlike a made-up deletion penalty, this is a fully specified interpolation
 policy independent of pipeline. Also return observed-only RMSE + retention.
 """
 def complete(a):
  out=a.copy();good=np.isfinite(a).all(axis=1)
  if good.sum()<2:return np.full_like(a,np.nan)
  for j in range(2):out[:,j]=np.interp(t,t[good],a[good,j])
  return out
 v=np.isfinite(processed).all(axis=1)
 rec=complete(processed);base=complete(observed)
 def score(a):return float(np.sqrt(np.mean(np.sum((a-reference)**2,axis=1)))) if np.isfinite(a).all() else np.nan
 return dict(rmse_full_px=score(rec),rmse_raw_px=score(base),rmse_observed_only_px=(float(np.sqrt(np.mean(np.sum((processed[v]-reference[v])**2,axis=1)))) if v.any() else np.nan),retention=float(v.mean()),full_grid_valid=int(np.isfinite(rec).all()))


def input_profile(t,obs):
 valid=np.isfinite(obs).all(axis=1)
 p=obs[valid];tt=t[valid]
 if len(p)<8:return {'observed_missing_rate':float(1-valid.mean()),'observed_outlier_proxy':np.nan,'input_speed_median_px_s':np.nan,'input_speed_iqr_px_s':np.nan,'input_spatial_extent_px':np.nan}
 dt=np.diff(tt);good=dt>0
 speed=np.linalg.norm(np.diff(p,axis=0),axis=1)[good]/dt[good]
 med=np.median(speed);mad=np.median(np.abs(speed-med));proxy=(speed>med+6*max(1.4826*mad,150))
 return dict(observed_missing_rate=float(1-valid.mean()),observed_outlier_proxy=float(proxy.mean()),input_speed_median_px_s=float(med),input_speed_iqr_px_s=float(np.percentile(speed,75)-np.percentile(speed,25)),input_spatial_extent_px=float(np.linalg.norm(np.percentile(p,95,axis=0)-np.percentile(p,5,axis=0))))


def config_manifest(cfg):
 config=asdict(cfg);config['path_note']='All synthetic, no input files from real datasets';config['implementation_version']='nimbus-synth-1.0'
 config['pipelines_sha256']=hashlib.sha256((HERE/'pipelines_25_original.csv').read_bytes()).hexdigest()
 return config


def run_experiment(settings:Settings,*,limit_cases:int|None=None,verbose=True):
 cfg=settings.tuned();out=cfg.outpath();cases_dir=out/'cases';cases_dir.mkdir(parents=True,exist_ok=True)
 manifest=json.loads(json.dumps(config_manifest(cfg)));manifest_file=out/'manifest.json'
 if manifest_file.exists():
  old=json.loads(manifest_file.read_text())
  if old!=manifest:raise RuntimeError('Output contains a different configuration. Change output_dir or mode.')
 else:manifest_file.write_text(json.dumps(manifest,indent=2),encoding='utf8')
 pipes=pipeline_table();done=0;skipped=0;start=time.perf_counter()
 for scene_id in range(cfg.start_traj,cfg.start_traj+cfg.n_trajectories):
  master=latent_scene(scene_id,cfg.duration_s,cfg.seed)
  for fs in cfg.frequencies:
   t,truth,evt=resample_scene(master,fs,cfg.duration_s)
   for kind in cfg.kinds:
    for severity in cfg.severities:
     for replica in range(cfg.replicas):
      case_id=f'scene{scene_id:04d}_fs{fs:03d}_{kind}_{severity}_rep{replica:02d}'
      path=cases_dir/(case_id+'.csv')
      if path.exists():skipped+=1;continue
      badseed=stable_seed(cfg.seed,scene_id,fs,kind,severity,replica)
      obs,actual,_,_=corrupt(t,truth,kind,severity,badseed)
      profile=input_profile(t,obs)
      before=intrinsic8(t,obs)
      raw=evaluate_rmse(t,truth,obs,obs)
      meta=dict(case_id=case_id,scene_id=scene_id,fs_hz=fs,disturbance=kind,severity=severity,replica=replica,random_seed=badseed,**actual,**profile)
      rows=[]
      for pipe in [None]+pipes:
       if pipe is None:
        pid='RAW';processed=obs;internal=obs; after=before
       else:
        pid=pipe['pipeline_id'];processed,internal=process_pipeline(t,obs,pipe,cfg.iforest_estimators,cfg.cutoff_hz)
        after=intrinsic8(t,internal)
       stats=evaluate_rmse(t,truth,obs,processed)
       row=dict(**meta,pipeline_id=pid,**stats)
       for m in METRICS:
        row[m+'_before']=before[m];row[m+'_after']=after[m]
        row['delta_'+m]=after[m]-before[m]
       if pipe is not None:row.update(pipe)
       rows.append(row)
      df=pd.DataFrame(rows)
      if len(df)!=26 or df.pipeline_id.nunique()!=26:raise AssertionError(case_id)
      tmp=path.with_suffix('.tmp');df.to_csv(tmp,index=False);os.replace(tmp,path)
      done+=1
      if verbose and (done==1 or done%5==0):print(f'{done} neue Fälle / {skipped} aus Cache · {case_id} · {time.perf_counter()-start:.1f}s')
      if limit_cases is not None and done>=limit_cases:return dict(new_cases=done,skipped=skipped,path=str(out))
 return dict(new_cases=done,skipped=skipped,elapsed_s=round(time.perf_counter()-start,2),path=str(out))


def combine_cases(path):
 d=Path(path)/'cases';files=sorted(d.glob('*.csv'))
 if not files:raise FileNotFoundError('First run run_experiment(...)')
 return pd.concat([pd.read_csv(f) for f in files],ignore_index=True)


def create_example_dataset(path=None,seed=20261021):
 path=Path(path or HERE/'examples');path.mkdir(exist_ok=True,parents=True)
 scene=latent_scene(17,8.,seed);scene[3].to_csv(path/'synthetic_event_annotations.csv',index=False)
 for freq in (60,250):
  t,xy,evt=resample_scene(scene,freq,8.)
  for kind in ('clean','mixed'):
   if kind=='clean':a=xy
   else:a,_,_,_=corrupt(t,xy,'mixed','medium',stable_seed(seed,17,freq,'mixed','medium',0))
   pd.DataFrame({'time_s':t,'gaze_x_gt_px':xy[:,0],'gaze_y_gt_px':xy[:,1],
                 'gaze_x_observed_px':a[:,0],'gaze_y_observed_px':a[:,1],'event_type':evt}).to_csv(path/f'synthetic_{freq}Hz_{kind}.csv',index=False)
 return path
