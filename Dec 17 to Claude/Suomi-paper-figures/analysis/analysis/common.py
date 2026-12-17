from pathlib import Path
import numpy as np, pandas as pd, json,sys
from scipy.special import logsumexp
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.spatial import cKDTree
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
D=Path('/Users/pete/Documents/MH370-analysis')
OUT=D/'Suomi-paper-figures'; OUT.mkdir(exist_ok=True)
A=Path('/tmp/mh370-dec16-analysis'); N=A/'npp-calibrated'
E=Path('/Users/pete/Downloads/mh370-exchange')
P=D/'Lyne-35-Dec16/analysis-package'
sys.path.insert(0,str(P/'analysis'));from reweight_impact import levels
sys.path.insert(0,str(ROOT/'search'));import regions as reg
from prior_inputs import normalize,xyz,read_cov,sample_grid
arc=pd.read_csv(ROOT/'search/inputs/arc7.csv').sort_values('lat')
DS=['D7','D8','D9','D10']
def case(fam,light):
 return N/(fam+'-tempered-h150420') if light else A/(fam+'-large-radar')
def build(fam,light):
 name=case(fam,light); term=name.with_name(name.name+'-terminal'); rows=[]; ar=[]
 for s in (11,12,13,14):
  h=name/'bto-bfo'/f'seed-{s}'; ep='m0011' if fam=='df' else 'm2241'
  lnz=next(float(i.split()[-1]) for i in (h/f'handoff-{ep}/handoff.toml').read_text().splitlines() if i.startswith('log_evidence = '))
  z=np.load(term/f'final-{s}.npz')
  ok=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat'])&np.isfinite(z['lon'])
  b=z['lw'][ok].astype(float)+z['C_g75'][ok].astype(float)+lnz
  rows.append(pd.DataFrame(dict(lat=z['lat'][ok],lon=z['lon'][ok],ke=z['ke'][ok]/1e9,seed=s,**{d:b+z['D_'+d][ok] for d in DS})))
  f=np.load(h/'final.npy',mmap_mode='r'); w=f[:,0].astype(float);sel=w>0
  ar.append(np.array([-f[sel,1],np.log(w[sel]/w.sum())+json.loads((h/'diagnostics.json').read_text())['log_evidence']]).T)
 df=pd.concat(rows,ignore_index=True)
 grid=pd.read_csv(P/'expanded/expanded-drift35.csv').query("part=='full'")
 for a,gr in grid.groupby('australia'):
  v=levels(gr,df.lat.values.astype(float),df.lon.values.astype(float))
  df['finds' if a=='finds only' else 'drift']=np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2)
 df.to_pickle(ROOT/(name.name+'.pkl'));np.save(ROOT/(name.name+'-air.npy'),np.concatenate(ar))
def quant(x,w,q):
 o=np.argsort(x); c=np.cumsum(w[o]); return np.interp(q,c/c[-1],x[o])
def curve(x,w,h=.1,dx=.05):
 b=np.arange(-.025,70.001,dx);return (b[:-1]+b[1:])/2,gaussian_filter1d(np.histogram(x,b,weights=w)[0].astype(float),h/dx)/dx
def setup():
 reg.arc=arc; u=xyz(arc.lat,arc.lon)/6371;reg.tree=cKDTree(u);reg.s7=np.r_[0,np.cumsum(2*6371/1.852*np.arcsin(np.clip(np.linalg.norm(np.diff(u,axis=0),axis=1)/2,0,1)))];reg.s7-=np.interp(-40,arc.lat,reg.s7)
 fields=np.load(ROOT/'search/inputs/phase2_fields.npz');reg.grid=[float(fields[k]) for k in ['south','west','step']];reg.phase=fields['p2'].astype(float)
 covs=[read_cov(ROOT/'search/inputs'/v) for v in ['bluefin-2014.cov','ocean-infinity-2018.cov','ocean-infinity-2025.cov']]
 def obs(lat,lon):
  miss=np.ones_like(lat,dtype=float);uns=miss.copy()
  for (field,grid),factor in zip([(reg.phase,reg.grid),*covs],[1.,1.,112000/126009.25172384387,7571/9696.977040345913]):
   c=sample_grid(field,grid,lat,lon)*factor;miss*=1-.94*c;uns*=1-c
  return miss,uns
 reg.probabilities=obs
 return obs
if __name__=='__main__':
 for f in ['df','waypoints']:
  for light in [True,False]:build(f,light)

def normalize(logw):
 v=np.asarray(logw,dtype=float)
 ok=np.isfinite(v)
 if not ok.any():raise ValueError('No finite particle weights')
 w=np.zeros_like(v);w[ok]=np.exp(v[ok]-logsumexp(v[ok]));return w
