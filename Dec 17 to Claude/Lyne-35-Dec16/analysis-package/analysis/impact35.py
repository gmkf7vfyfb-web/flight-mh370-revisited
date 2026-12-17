"""Reweight the archived and revised-radar ensembles. Run from the package root."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logsumexp
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import Delaunay
from reweight_impact import levels,photo_grids,photo_terms
out=Path('expanded');od=out/'inputs'
tab=pd.read_csv(out/'expanded-drift35.csv').query("part=='full'")
au=tab[tab.australia!='finds only']; hull=Delaunay(au.drop_duplicates('node')[['lat','lon']].values)
models=['globcurrent','glorys12']
fields={(25,20):photo_grids(pd.read_csv('results/drifter-joint-scores.csv'))}
for k in [(10,20),(50,20),(25,60)]:fields[k]=photo_grids(pd.read_csv(od/f'photo-{k[0]}-{k[1]}.csv'))
yy=np.arange(-70.,-.01,.1);xx=np.arange(50,150.01,.1);yc=(yy[:-1]+yy[1:])/2;xc=(xx[:-1]+xx[1:])/2
bins=np.arange(-20,65.001,.1)
summ=[];curves={'latitude':(bins[1:]+bins[:-1])/2};maps={'lat':yy,'lon':xx}
def norm(ll):
 ok=np.isfinite(ll);w=np.zeros(len(ll));w[ok]=np.exp(ll[ok]-logsumexp(ll[ok]));return w
def mix(l):return np.logaddexp(*l)-np.log(2)
def run(name):
 if name in ['df','wp']:
  z=np.load(od/(name+'.npz'));lat=z['latitude_deg'].astype(float);lon=z['longitude_deg'].astype(float)
  lw={d:z['log_weight_'+d] for d in ['D7','D10']};sid=z['seed']
 else:
  fs=sorted(Path('impact-particles').glob(name+'-*.npz'));assert len(fs)==4
  zs=[np.load(f) for f in fs];cat=lambda k:np.concatenate([z[k].astype(float) for z in zs])
  lat=cat('latitude');lon=cat('longitude');lw={d:cat('base_log_weight')+cat(d) for d in ['D7','D10']}
  sid=np.concatenate([np.full(len(z['latitude']),int(f.stem[-2:])) for f,z in zip(fs,zs)])
 coords=np.c_[lat,lon]; inside=hull.find_simplex(coords)>=0
 a,b=np.radians(lat),np.radians(-33.)
 near=2*3440.065*np.arcsin(np.sqrt(np.sin((a-b)/2)**2+np.cos(a)*np.cos(b)*np.sin(np.radians(lon-100.28)/2)**2))<=50
 order=np.argsort(-lat)
 def fl(t):
  fields0=levels(t,lat,lon);return np.array([fields0[m] for m in models])
 drift=fl(au);factors={'flight':0.,'finds':mix(fl(tab[tab.australia=='finds only'])),'drift':mix(drift)}
 for k,gr in fields.items():
  with np.errstate(invalid='ignore'):factors[f'photo{k[0]}d{k[1]}']=mix(drift+np.array([photo_terms(gr,m,coords) for m in models]))
 domain=~np.isnan(factors['photo25d20']);factors['drift_common']=np.where(domain,factors['drift'],-np.inf)
 for D in ['D7','D10']:
  for stage,factor in factors.items():
   w=norm(lw[D]+factor);key=name+'|'+D+'|'+stage
   def quant(w,p):
    c=np.cumsum(w[order]);return -lat[order[np.searchsorted(c,c[-1]*np.array(p))]]
   qt=quant(w,[.05,.5,.95]);local=w[near].sum()
   r=dict(case=name,D=D,stage=stage,q05=qt[0],median=qt[1],q95=qt[2],ess=1/(w@w),max_row=w.max(),mass50=local,largest_local_share=w[near].max()/local if local else np.nan,local_rows=(w[near]>0).sum(),outside_hull=w[~inside].sum(),outside_photo=w[~domain].sum())
   if name not in ['df','wp']:
    loo=[quant(w*(sid!=s),[.5])[0] for s in np.unique(sid)]
    r.update(loo_low=min(loo),loo_high=max(loo),max_seed=max(w[sid==s].sum() for s in np.unique(sid)))
   h=np.histogram2d(lat,lon,[yy,xx],weights=w)[0];assert h.sum()>.99999,(key,h.sum())
   if D=='D7' and stage in ['flight','drift','photo25d20','drift_common']:maps[key]=h
   for sd in ([.2,.3,.5] if D=='D7' else [.3]):
    mass=gaussian_filter(h,sd/.1);density=mass/np.cos(np.deg2rad(yc))[:,None]
    d0=RegularGridInterpolator((yc,xc),density)([[-33.,100.28]])[0]
    rank=mass[density>=d0].sum()/mass.sum()
    r[f'hpd_{sd}']=rank
   curves[key]=gaussian_filter1d(np.histogram(-lat,bins,weights=w)[0],4)/.1
   summ.append(r)
 print('complete',name,flush=True)
 pd.DataFrame(summ).to_csv(out/'impact-comparison.csv',index=False)
for case in ['df','wp','df-large-radar','df-large-csl','waypoints-large-radar','waypoints-large-csl']:run(case)
np.savez_compressed(out/'impact-maps.npz',**maps);np.savez_compressed(out/'impact-curves.npz',**curves)
