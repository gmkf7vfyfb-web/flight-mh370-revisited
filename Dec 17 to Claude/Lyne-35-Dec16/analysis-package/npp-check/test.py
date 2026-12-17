from pathlib import Path
import numpy as np,pandas as pd,sys
from scipy.spatial import cKDTree
from scipy.special import logsumexp
import hl
sys.path.insert(0,'analysis')
from reweight_impact import xyz,levels
od=Path('npp-check')
arc=pd.read_csv(od/'arc7.csv').sort_values('lat')
la,lo=arc.lat.values,arc.lon.values
u=xyz(la,lo)/6371
s=np.r_[0,np.cumsum(2*np.arcsin(np.linalg.norm(np.diff(u,axis=0),axis=1)/2)*6371/1.852)]
s-=np.interp(-40,la,s);tree=cKDTree(u)
edges=np.arange(0,np.interp(-20,la,s),10.);cen=edges[:-1]+5;nb=len(cen);hl.pi=np.full(nb,1/nb)
print(nb,len(edges),s[-1])
alat,alon=np.interp(cen,s,la),np.interp(cen,s,lo)
def norm(l):
 ok=np.isfinite(l);w=np.zeros_like(l);w[ok]=np.exp(l[ok]-logsumexp(l[ok]));return w
def mix(t,a,b):return np.logaddexp(*levels(t,a,b).values())-np.log(2)
def source(case):
 if case=='archive':
  z=np.load(Path.home()/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
  return z['latitude_deg'].astype(float),z['longitude_deg'].astype(float),z['seed'],{D:z['log_weight_'+D] for D in ['D0','D7','D10']}
 files=sorted(Path('impact-particles').glob(case+'-*.npz'));zz=[np.load(f) for f in files]
 cat=lambda k:np.concatenate([z[k].astype(float) for z in zz])
 ss=np.concatenate([np.full(len(z['latitude']),int(f.stem[-2:])) for z,f in zip(zz,files)])
 d0=[]
 for f,z in zip(files,zz):
  ff=od/(f.stem+'.npy')
  if not ff.exists():
   raw=np.load('/private/tmp/mh370-dec16-analysis/'+case+'-terminal/final-'+f.stem[-2:]+'.npz')
   assert np.allclose(raw['D_D7'][z['terminal_row']],z['D7'],equal_nan=True)
   np.save(ff,raw['D_D0'][z['terminal_row']])
  d0.append(np.load(ff))
 return cat('latitude'),cat('longitude'),ss,{D:cat('base_log_weight')+(np.concatenate(d0) if D=='D0' else cat(D)) for D in ['D0','D7','D10']}
t=pd.read_csv('expanded/expanded-drift35.csv').query("part=='full'")
rows=[];ref={}
for case in ['archive','df-large-radar','df-large-csl','waypoints-large-radar','waypoints-large-csl']:
 a,b,seed,lws=source(case)
 bi=np.searchsorted(edges,s[tree.query(xyz(a,b)/6371)[1]],side='right')-1
 inside=(bi>=0)&(bi<nb)
 def bins(w):return np.bincount(bi[inside],weights=w[inside],minlength=nb)
 for size in ([140,196] if case=='archive' else [196]):
  for typ,tab in t.groupby('australia'):
   if size==140:tab=tab[tab.grid=='original']
   ll=mix(tab,a,b);l_arc=mix(tab,alat,alon);shift=max(ll.max(),l_arc.max());on=np.exp(l_arc-shift)
   for D,l in lws.items():
    full=norm(l)
    for omit in ([0] if case=='archive' else [0,11,12,13,14]):
     w=full*(seed!=omit) if omit else full;w=w/w.sum()
     m=bins(w);pa=m/m.sum();LA=pa/hl.pi
     ess=m**2/np.maximum(bins(w*w),1e-300)
     hy=np.where(ess>=30,bins(w*np.exp(ll-shift))/np.maximum(m,1e-300),on)
     if case=='archive':ref[size,typ,D]=hy
     for rule,lb in [('hybrid',hy),('onarc',on),('fixed',ref[size,typ,D])]:
      res=hl.HL(LA,lb);pb=lb/lb.sum()
      res.update(case=case,grid=size,AU=typ!='finds only',D=D,omit=omit,rule=rule,overlap=np.minimum(pa,pb).sum(),inside_mass=m.sum(),mean_log_predictive=logsumexp(ll[w>0]+np.log(w[w>0])),hybrid_bins=int((ess>=30).sum()))
      rows.append(res)
 print(case,flush=True)
 pd.DataFrame(rows).to_csv(od/'tension.csv',index=False)
