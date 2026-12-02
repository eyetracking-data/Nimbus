"""Numerical preprocessing helpers adapted from the previous NIMBUS IS notebook.
The 25 original pipeline configurations are in pipelines_25_original.csv.
No real eye-tracking data and no filesystem access in these helpers.
"""
from hashlib import sha256
import warnings
import numpy as np
import pandas as pd
from scipy.signal import butter,sosfiltfilt
from sklearn.impute import KNNImputer


def stable_seed(base,*parts):
 value='|'.join([str(base),*map(str,parts)])
 return int.from_bytes(sha256(value.encode('utf8')).digest()[:4],'little')


def fill_missing(arr,method):
 a=np.asarray(arr,float).copy()
 if method=='mean':
  for j in range(2):
   finite=np.isfinite(a[:,j]);mean=float(a[finite,j].mean()) if finite.any() else 0.
   a[~finite,j]=mean
 elif method=='locf':
  a=pd.DataFrame(a).ffill().bfill().fillna(0).to_numpy(float)
 elif method=='knn':
  if len(a)==0:return a
  if (np.isfinite(a).sum(axis=0)==0).any():return fill_missing(a,'locf')
  blank=~np.isfinite(a).any(axis=1)
  if blank.any():a[blank]=np.nanmean(a,axis=0)
  if np.isfinite(a).all():return a
  b=KNNImputer(n_neighbors=5,weights='distance').fit_transform(a)
  a=b if b.shape==a.shape else fill_missing(a,'locf')
 else:raise ValueError(method)
 return a


def scale_fit(a,name):
 center=np.zeros(2);scale=np.ones(2)
 for j in range(2):
  v=a[:,j]
  if name=='robust':
   med=np.median(v);mad=np.median(abs(v-med))
   center[j]=med;scale[j]=1.4826*mad if mad>1e-9 else np.std(v)
  elif name=='zscore':center[j]=np.mean(v);scale[j]=np.std(v)
  elif name=='minmax':center[j]=np.min(v);scale[j]=np.max(v)-np.min(v)
  else:raise ValueError(name)
  if not np.isfinite(scale[j]) or scale[j]<1e-10:scale[j]=1.
 return center,scale


def filter_1d(a,t,method,cutoff_hz=10.0):
 if method=='none' or len(a)<16:return a
 dt=np.diff(t);dt=dt[(dt>0)&np.isfinite(dt)]
 if len(dt)==0:return a
 fs=1/np.median(dt)
 if not np.isfinite(fs) or fs<=2*cutoff_hz:return a
 if method=='butter':
  sos=butter(2,cutoff_hz,fs=fs,btype='low',output='sos')
  try:return sosfiltfilt(sos,a,axis=0)
  except ValueError:return a
 if method=='fourier':
  f=np.fft.rfftfreq(len(a),d=1/fs);z=np.fft.rfft(a,axis=0);z[f>cutoff_hz]=0
  return np.fft.irfft(z,n=len(a),axis=0)
 raise ValueError(method)
