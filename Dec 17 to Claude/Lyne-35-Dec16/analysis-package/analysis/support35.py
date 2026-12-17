"""Local mass, leave-one-seed-out and inside-hull sensitivity for the 25 NM photo hypothesis."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import Delaunay
from reweight_impact import levels,photo_terms,photo_grids
out=Path('expanded')
tab=pd.read_csv(out/'expanded-drift35.csv').query("part=='full' and australia!='finds only'")
hull=Delaunay(tab.drop_duplicates('node')[['lat','lon']].values)
grid=photo_grids(pd.read_csv('results/drifter-joint-scores.csv'))
yy=np.arange(-70.,-.01,.1);xx=np.arange(50,150.01,.1);yc=(yy[:-1]+yy[1:])/2;xc=(xx[:-1]+xx[1:])/2
rows=[]
for case in ['df','wp','df-large-radar','df-large-csl','waypoints-large-radar','waypoints-large-csl']:
 if case in ['df','wp']:
  z=np.load(out/'inputs'/(case+'.npz'));a=z['latitude_deg'].astype(float);b=z['longitude_deg'].astype(float);sid=z['seed'];ll=z['log_weight_D7']
 else:
  fs=sorted(Path('impact-particles').glob(case+'-*.npz'));zs=[np.load(f) for f in fs];cat=lambda k:np.concatenate([z[k].astype(float) for z in zs])
  a=cat('latitude');b=cat('longitude');ll=cat('base_log_weight')+cat('D7')
  sid=np.concatenate([np.full(len(z['latitude']),int(f.stem[-2:])) for f,z in zip(fs,zs)])
 xy=np.c_[a,b];inside=hull.find_simplex(xy)>=0
 d=2*3440.065*np.arcsin(np.sqrt(np.sin(np.radians(a+33)/2)**2+np.cos(np.radians(a))*np.cos(np.radians(-33))*np.sin(np.radians(b-100.28)/2)**2))
 near=d<=50;v=levels(tab,a,b)
 with np.errstate(invalid='ignore'):l=ll+np.logaddexp(*[v[m]+photo_terms(grid,m,xy) for m in v])
 w=np.where(np.isfinite(l),np.exp(l-np.nanmax(l)),0);w/=w.sum()
 def check(label,cut):
  u=w*cut;u/=u.sum()
  m=gaussian_filter(np.histogram2d(a,b,[yy,xx],weights=u)[0],3);den=m/np.cos(np.deg2rad(yc))[:,None]
  rank=m[den>=RegularGridInterpolator((yc,xc),den)([[-33.,100.28]])[0]].sum()/m.sum()
  rows.append([case,label,u[near].sum(),rank,1/(u@u),int(np.count_nonzero(u[near])),u[d<=25].sum(),u[d<=100].sum()])
 check('all',True);check('inside hull',inside);check('omit largest local row',np.arange(len(a))!=np.argmax(w*near))
 if len(np.unique(sid))<=50:
  for s in np.unique(sid):check('omit seed '+str(s),sid!=s)
print(pd.DataFrame(rows,columns=['case','test','mass50','hpd','ess','rows50','mass25','mass100']).to_csv(out/'support.csv',index=False))
