"""Rank blocks from the completed impacts, retaining independent held-out seed scores."""
from assess_components import r,p,geo,regions,fields,sample_grid,levels,dr,logsumexp
import numpy as np, pandas as pd
import time,csv
from pathlib import Path
xx=(geo['x']>84)&(geo['x']<108); yy=(geo['y']>-45)&(geo['y']<-20)
ix=np.ix_(yy,xx); x=geo['x'][xx];y=geo['y'][yy];cell=geo['cell'][ix].astype(float)
X,Y=np.meshgrid(x,y); s=geo['s'][ix];d=geo['dist'][ix];eligible=geo['u'][ix]>=1-1e-9
db=np.arange(-200,202,2);sb=np.arange(-350,1551,5);shape=(len(db)-1,len(sb)-1)
di=np.searchsorted(db,d.ravel(),'right')-1;si=np.searchsorted(sb,s.ravel(),'right')-1
ok=(di>=0)&(di<shape[0])&(si>=0)&(si<shape[1]);index=di[ok]*shape[1]+si[ok]
def sums(z):
 h=np.bincount(index,weights=z.ravel()[ok],minlength=np.prod(shape)).reshape(shape)
 return np.pad(h.cumsum(0).cumsum(1),((1,0),(1,0)))
def rect(a,i,j):return a[i:,j:]-a[:-i,j:]-a[i:,:-j]+a[:-i,:-j]
area=sums(cell)
def optimise(h,active):
 mass=sums(h*active);new=sums(cell*active);best=-1.;box=None
 for nd in range(3,25):
  ns=max(1,round(2500/(1.852**2*2*nd*5)))
  gross=rect(area,nd,ns);valid=(gross>2425)&(gross<2575)&(rect(new,nd,ns)>=.95*gross)
  score=np.where(valid,rect(mass,nd,ns),-1.);i,j=np.unravel_index(score.argmax(),score.shape)
  if score[i,j]>best:best=score[i,j];box=(i,j,nd,ns)
 i,j,nd,ns=box;mask=(d>=db[i])&(d<db[i+nd])&(s>=sb[j])&(s<sb[j+ns])
 assert abs(best-h[mask&active].sum())<1e-7
 return mask
def make_seed(n,out):
 q=r/'terminal'/f'seed-{n:02d}'/'final.npz';h=r/'core'/f'seed-{n:02d}'/'bto-bfo'/f'seed-{n}'/'handoff-m0011/handoff.toml'
 # Prefer the verified, retained inputs used by the paper reduction.
 cache_marker=r/'logs/terminal-work-path'
 if cache_marker.is_file():
  local=Path(cache_marker.read_text().strip())/f'seed-{n:02d}'
  if (local/'scored.npz').is_file():q=local/'scored.npz'
  if (local/'handoff.toml').is_file():h=local/'handoff.toml'
 with h.open() as f:ev=next(float(l.split()[-1]) for l in f if l.startswith('log_evidence = '))
 with np.load(q) as z:
  la=z['lat'];lo=z['lon'];sel=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(la+lo)
  la=la[sel].astype(float);lo=lo[sel].astype(float);base=z['lw'][sel].astype(float)+z['C_g75'][sel]+ev
  for begin in range(0,len(la),100000):
   sl=slice(begin,begin+100000);v=levels(dr,la[sl],lo[sl]);base[sl]+=np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2)
  for (field,g),f in zip(fields,[1,1,112000/126009.25172384387,7571/9696.977040345913]):
   base+=np.log1p(-.94*f*sample_grid(field,g,la,lo))
  col=np.rint((lo-x[0])/.025).astype(int);row=np.rint((la-y[0])/.025).astype(int);valid=(col>=0)&(col<len(x))&(row>=0)&(row<len(y));flat=row[valid]*len(x)+col[valid];arr={}
  for D in ['D7','D10']:
   lw=base+z['D_'+D][sel];lw=np.where(np.isfinite(lw),lw,-np.inf);lz=logsumexp(lw);w=np.exp(lw-lz)
   arr[D]=np.bincount(flat,weights=w[valid],minlength=X.size).reshape(X.shape);arr[D+'_lz']=lz
 with out.with_suffix('.partial').open('wb') as f:np.savez_compressed(f,**arr)
 out.with_suffix('.partial').replace(out)
if __name__=='__main__':
 leaves=[]
 for n in range(1,17):
  path=r/'diagnostics'/f'seed-{n:02d}-search.npz'
  while not (r/'terminal'/f'seed-{n:02d}'/'verified.json').exists():time.sleep(30)
  if not path.exists():make_seed(n,path)
  leaves.append(path)
 rows=[];masks={}
 for D in ['D7','D10']:
  grids=[];ev=[]
  for path in leaves:
   with np.load(path) as z:grids.append(z[D]);ev.append(z[D+'_lz'].item())
  ev=np.array(ev)
  for held in [0,*range(1,17)]:
   inds=[i for i in range(16) if i+1!=held]
   weights=np.exp(ev[inds]-logsumexp(ev[inds]));pooled=sum(w*grids[i] for w,i in zip(weights,inds))
   new=eligible.copy()
   for rk in range(1,5):
    box=optimise(pooled,new);tested=box&new
    row={'D':D,'held_out_seed':held,'rank':rk,'train_find_pct':94*pooled[tested].sum(),'test_find_pct':94*grids[held-1][tested].sum() if held else np.nan,'new_km2':cell[tested].sum(),'gross_km2':cell[box].sum(),'south':Y[box].min(),'north':Y[box].max(),'west':X[box].min(),'east':X[box].max()}
    rows.append(row)
    if not held:masks[D+'_'+str(rk)]=box
    new&=~box
 pd.DataFrame(rows).to_csv(r/'diagnostics/production-search-ranks.csv',index=False)
 np.savez_compressed(r/'diagnostics/production-search-blocks.npz',x=x,y=y,**masks)
