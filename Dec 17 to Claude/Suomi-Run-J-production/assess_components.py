"""Quantify disconnected HPD components by seed and smoothing scale without creating artwork."""
from pathlib import Path
import json,sys,os,time,argparse,csv
import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter,map_coordinates,label
from scipy.special import logsumexp
from scipy.spatial import cKDTree
r=Path(__file__).resolve().parent
p=r/'diagnostic-inputs';sys.path.insert(0,str(p))
from prior_inputs import xyz,read_cov,sample_grid
from reweight_impact import levels
import regions
arc=pd.read_csv(p/'arc7.csv').sort_values('lat');unit=xyz(arc.lat,arc.lon)/6371
regions.arc=arc;regions.tree=cKDTree(unit);regions.s7=np.r_[0,np.cumsum(2*6371/1.852*np.arcsin(np.clip(np.linalg.norm(np.diff(unit,axis=0),axis=1)/2,0,1)))];regions.s7-=np.interp(-40,arc.lat,regions.s7)
geo=np.load(p/'geo.npz');x,y,cell=geo['x'],geo['y'],geo['cell'];db=np.arange(-600,902,2);sb=np.arange(-850,2101,5)
coords=np.array([(geo['dist']-db[0])/2-.5,(geo['s']-sb[0])/5-.5])
dr=pd.read_csv(p/'expanded-drift35.csv').query("part=='full' and australia!='finds only'")
coverage=np.load(p/'phase2_fields.npz');cg=[float(coverage[k]) for k in ['south','west','step']]
fields=[(coverage['p2'].astype(float),cg),*[read_cov(p/k) for k in ['bluefin-2014.cov','ocean-infinity-2018.cov','ocean-infinity-2025.cov']]]
def make_seed(seed,zpath,hand,out):
 with hand.open() as handle:
  ev=next(float(l.split()[-1]) for l in handle if l.startswith('log_evidence = '))
 with np.load(zpath) as z:
  la=z['lat'];lo=z['lon'];sel=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(la+lo)
  la=la[sel].astype(float);lo=lo[sel].astype(float);base=z['lw'][sel].astype(float)+z['C_g75'][sel]+ev
  s,d=regions.arc_frame(la,lo);hists={}
  factors=[]
  for start in range(0,len(la),100000):
   sl=slice(start,start+100000);v=levels(dr,la[sl],lo[sl]);factors.append(np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2))
  drift=np.concatenate(factors);miss=np.ones(len(la))
  for (f,g),fac in zip(fields,[1.,1.,112000/126009.25172384387,7571/9696.977040345913]):miss*=1-.94*fac*sample_grid(f,g,la,lo)
  for D in ['D7','D8','D9','D10']:
   for stage,v in [('flight',0.),('drift',drift),('post_search',drift+np.log(miss))]:
    name=D+'_'+stage;lw=base+z['D_'+D][sel]+v;lw=np.where(np.isfinite(lw),lw,-np.inf);lz=logsumexp(lw);assert np.isfinite(lz)
    w=np.exp(lw-lz);hists[name]=np.histogram2d(d,s,bins=(db,sb),weights=w)[0];hists[name+'_lz']=lz
    hists[name+'_ess']=1/(w@w);hists[name+'_wmax']=w.max()
 with out.with_suffix('.partial').open('wb') as f:np.savez_compressed(f,**hists)
 out.with_suffix('.partial').replace(out)
def catalogue(keys,out):
 rows=[];seeds=[np.load(z) for z in keys];pp=np.ones((3,3),int)
 for D in ['D7','D8','D9','D10']:
  for st in ['flight','drift','post_search']:
   key=D+'_'+st;ev=np.array([z[key+'_lz'] for z in seeds]);points=np.arange(len(ev))
   subsets=[('all',points)]+[(f'omit-{n+1}',points[points!=n]) for n in points] if len(ev)>1 else [('all',points)]
   for group,inds in subsets:
    ws=np.exp(ev[inds]-logsumexp(ev[inds]));h=sum(w*seeds[i][key] for w,i in zip(ws,inds))
    for bw in ([.5,1.,2.] if group=='all' else [1.]):
     sm=gaussian_filter(h,(bw*1.5,bw*2.4));density=map_coordinates(sm,coords,order=1,mode='constant',cval=0);mass=density*cell;mass/=mass.sum()
     order=np.argsort(density.ravel())[::-1];acc=np.cumsum(mass.ravel()[order])
     for target in [.5,.9,.99]:
      threshold=density.ravel()[order[np.searchsorted(acc,target)]];labs,n=label(density>=threshold,structure=pp);frac=np.bincount(labs.ravel(),weights=mass.ravel(),minlength=n+1)[1:];ids=np.argsort(frac)[::-1]+1
      for rank,k in enumerate(ids,1):
       jj,ii=np.nonzero(labs==k);imax=np.argmax(density[jj,ii]);rows.append((D,st,group,bw,target,rank,100*frac[k-1],y[jj[imax]],x[ii[imax]],100*h.sum()))
 tmp=out.with_suffix('.partial')
 with tmp.open('w') as f:
  w=csv.writer(f);w.writerow(['D','stage','seeds','bandwidth_factor','credible_level','component_rank','mass_percent','peak_latitude','peak_longitude','in_arc_grid_percent']);w.writerows(rows)
 tmp.replace(out)
 for z in seeds:z.close()
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
 if args.check:
  old=Path('/tmp/mh370-dec16-analysis/npp-calibrated/df-tempered-h150420');s=11;base=r/'diagnostics/check-seed-11.npz'
  make_seed(s,old.with_name(old.name+'-terminal')/'final-11.npz',old/'bto-bfo/seed-11/handoff-m0011/handoff.toml',base);catalogue([base],r/'diagnostics/trial-seed-11-components.csv')
 else:
  paths=[]
  for s in range(1,17):
   d=r/'terminal'/f'seed-{s:02d}';base=r/'diagnostics'/f'seed-{s:02d}-histograms.npz'
   while not(d/'verified.json').exists():time.sleep(20)
   if not base.exists():make_seed(s,d/'final.npz',r/'core'/f'seed-{s:02d}'/'bto-bfo'/f'seed-{s}'/'handoff-m0011/handoff.toml',base)
   paths.append(base)
  catalogue(paths,r/'diagnostics/production-components.csv')
