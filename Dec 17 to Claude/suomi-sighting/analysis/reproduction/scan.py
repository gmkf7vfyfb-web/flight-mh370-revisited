from pathlib import Path
import numpy as np, json,sys
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from datetime import datetime,timezone
root=Path('/Users/pete/Downloads/mh370-exchange/core/run-j')
for family in ['run-j-repro-radar','run-j-waypoints']:
 paths=sorted((root/family/'bto-bfo').glob('seed-*'),key=lambda x:int(x.name[5:]))
 box=[]
 for p in paths:
  r=np.load(p/'routes.npy').astype(float)
  tr=np.load(p/'trace.npy').astype(float)
  frac=228/600
  lin=r[:,5]*(1-frac)+r[:,6]*frac
  u=frac
  herm=(2*u**3-3*u**2+1)*r[:,5]+(u**3-2*u**2+u)*(r[:,6]-r[:,4])/2+(-2*u**3+3*u**2)*r[:,6]+(u**3-u**2)*(r[:,7]-r[:,5])/2
  alt=tr[:,-1,2]
  target=np.array([5.3686,94.1292])+alt[:,None]/38000*np.array([-.0147,.0832])
  dn=(lin-target)*np.array([110.585,110.835])
  dis=np.linalg.norm(dn,axis=1)
  lz=json.loads((p/'diagnostics.json').read_text())['log_evidence']
  last=r[:,-1]
  box.append(np.column_stack([np.full(len(r),int(p.name[5:])),np.arange(len(r)),lin,alt,dis,herm, r[:,-1]+(r[:,-1]-r[:,-2])*(468/600),np.full(len(r),lz),dn,last,r[:,5],r[:,6]]))
 x=np.concatenate(box)
 np.save('/tmp/suomi_match_dec12/'+family+'.npy',x)
 print(family,len(x),'range',np.quantile(x[:,5],[0,.001,.01,.1,.5,.9,1]))
 for t in [1,2,5,10,25,50]:
  k=x[:,5]<=t
  print(t,k.sum(),len(np.unique(x[k,2:4],axis=0)),np.unique(x[k,0]),np.round(np.quantile(x[k,8],[.05,.5,.95]),2) if k.any() else '')
 print('top',x[np.argmin(x[:,5])])
