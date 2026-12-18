"""Build auditable paper inputs from each complete production seed.

The 00:19 airborne array and 00:11 handoff have different evidences.
The optical and radar likelihoods are already in the flight weights.
"""
from pathlib import Path
import argparse, hashlib, json, os, sys, time
import numpy as np
import pandas as pd
from scipy.special import logsumexp
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'diagnostic-inputs'))
from prior_inputs import read_cov,sample_grid
from reweight_impact import levels,photo_grids,photo_terms
from scipy.ndimage import gaussian_filter1d
p=root/'diagnostic-inputs';table=pd.read_csv(p/'expanded-drift35.csv').query("part=='full'")
geo=np.load(p/'geo.npz')
x,y=geo['x'],geo['y'];ref=geo['ref']
fields=np.load(p/'phase2_fields.npz');cg=[float(fields[k]) for k in ['south','west','step']]
coverage=[(fields['p2'].astype(float),cg),*[read_cov(p/k) for k in ['bluefin-2014.cov','ocean-infinity-2018.cov','ocean-infinity-2025.cov']]]
exposure=[1.,1.,112000/126009.25172384387,7571/9696.977040345913]
photo_path=root.parent/'Lyne-35-Dec16/analysis-package/results/drifter-joint-scores.csv'
photo=photo_grids(pd.read_csv(photo_path))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*2**20),b''):h.update(b)
 return h.hexdigest()
def save(path,**arrays):
 tmp=path.with_suffix('.partial')
 with tmp.open('wb') as f:np.savez_compressed(f,**arrays)
 tmp.replace(path)
def air(s,home,out):
 src=home/'air.npy';original=np.load(src,mmap_mode='r')
 assert original.shape==(3500000,22)
 evidence=json.loads((home/'air-diagnostics.json').read_text())['log_evidence']
 bins=np.arange(-.025,70.001,.05);bands=np.arange(0,70.01,.5)
 h=np.zeros(len(bins)-1);fit=np.full(len(bands)-1,np.inf);n=np.zeros(len(fit),np.int64)
 tot=0.;ss=0.
 for begin in range(0,len(original),250000):
  a=original[begin:begin+250000];ok=a[:,0]>0
  w=a[ok,0].astype(float);lat=-a[ok,1].astype(float);chi=a[ok,21].astype(float)
  assert np.isfinite(w+lat+chi).all()
  h+=np.histogram(lat,bins,weights=w)[0];tot+=w.sum();ss+=w@w
  j=np.searchsorted(bands,lat,side='right')-1;k=(j>=0)&(j<len(fit))
  np.minimum.at(fit,j[k],chi[k]);np.add.at(n,j[k],1)
 assert .999<h.sum()/tot<=1.000001
 save(out,latitude=(bins[1:]+bins[:-1])/2,mass=h/tot,band=(bands[1:]+bands[:-1])/2,min_chi2=fit,counts=n,log_evidence=evidence,row_ess=tot**2/ss,source_sha256=digest(src))
def impacts(s,home,out):
 src=home/'scored.npz';hand=home/'handoff.toml'
 with hand.open() as stream:ev=next(float(line.split()[-1]) for line in stream if line.startswith('log_evidence = '))
 verify=json.loads((root/'terminal'/home.name/'verified.json').read_text());assert verify['sha256']==digest(src)
 with np.load(src) as z:
  lat=z['lat'];lon=z['lon'];k=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(lat+lon)
  la=lat[k].astype(float);lo=lon[k].astype(float);base=z['lw'][k].astype(float)+z['C_g75'][k].astype(float)+ev
  ds={d:base+z['D_'+d][k] for d in ['D7','D8','D9','D10']}
  vals=dict(lat=lat[k],lon=lon[k],ke=z['ke'][k]/1e9,vke=z['vke'][k]/1e9,t_imp=z['t_imp'][k],seed=np.full(k.sum(),s,dtype=np.int8),**ds)
  assert len(lat)==verify['rows']
 for key in ['finds','drift','drift_photo']:vals[key]=np.empty(len(la))
 for start in range(0,len(la),50000):
  sl=slice(start,start+50000);xy=np.c_[la[sl],lo[sl]]
  for name,t in table.groupby('australia'):
   v=levels(t,la[sl],lo[sl]);key='finds' if name=='finds only' else 'drift'
   assert set(v)=={'globcurrent','glorys12'}
   vals[key][sl]=np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2)
   if key=='drift':
    with np.errstate(invalid='ignore',divide='ignore'):
     pair=[v[m]+photo_terms(photo,m,xy) for m in ['globcurrent','glorys12']]
     vals['drift_photo'][sl]=np.logaddexp(*pair)-np.log(2)
 miss=np.ones(len(la));u=np.ones(len(la))
 for (f,g),fac in zip(coverage,exposure):
  c=fac*sample_grid(f,g,la,lo);miss*=1-.94*c;u*=1-c
 assert np.all((miss>=u-1e-12)&(miss<=1+1e-12)&(u>=-1e-12))
 ix=np.floor((lo-(x[0]-.0125))/.025).astype(int);iy=np.floor((la-(y[0]-.0125))/.025).astype(int)
 inside=np.zeros(len(la),bool);ok=(ix>=0)&(ix<len(x))&(iy>=0)&(iy<len(y));inside[ok]=ref[iy[ok],ix[ok]]
 vals.update(miss=miss,unsearched=u,inside_R99=inside)
 assert np.isfinite(vals['D7']).any() and np.isfinite(vals['D10']+vals['drift']).any()
 save(out,**vals)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['air','impact']);parser.add_argument('--source',type=Path);parser.add_argument('--dest',type=Path);args=parser.parse_args()
 work=args.source or Path((root/'logs/terminal-work-path').read_text().strip())
 dest=args.dest or work/'paper';dest.mkdir(parents=True,exist_ok=True)
 other=root/'diagnostics/paper-seeds';other.mkdir(exist_ok=True)
 for n in range(1,17):
  home=work/f'seed-{n:02d}';out=dest/f'seed-{n:02d}-{args.stage}.npz'
  need=['air.npy','air-diagnostics.json'] if args.stage=='air' else ['scored.npz','handoff.toml']
  if not out.exists():
   while not all((home/k).is_file() for k in need):time.sleep(5)
   (air if args.stage=='air' else impacts)(n,home,out)
  import shutil
  otherfile=other/out.name
  if not otherfile.exists():
   tmp=otherfile.with_suffix('.partial');shutil.copyfile(out,tmp);assert digest(out)==digest(tmp);tmp.replace(otherfile)
  print('Secured',args.stage,n,out.stat().st_size,flush=True)
if __name__=='__main__':main()
