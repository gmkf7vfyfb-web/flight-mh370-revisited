"""Compare the paired endpoints using the existing 196-node ocean likelihood surface."""
from pathlib import Path
from argparse import ArgumentParser
import json,sys
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import Delaunay
parser=ArgumentParser()
parser.add_argument('--project',type=Path,required=True,help='Parent of original Run J run folders')
parser.add_argument('--expanded',type=Path,required=True,help='Expanded 35-item analysis package')
parser.add_argument('--output',type=Path,required=True)
parser.add_argument('cases',nargs='+')
a=parser.parse_args()
a.output.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(a.expanded/'analysis'))
from reweight_impact import levels,photo_grids,photo_terms
grid=pd.read_csv(a.expanded/'expanded/expanded-drift35.csv').query("part=='full' and australia!='finds only'")
assert set(grid.groupby('model').node.nunique())=={196}
hull=Delaunay(grid.drop_duplicates('node')[['lat','lon']].values)
photo=photo_grids(pd.read_csv(a.expanded/'results/drifter-joint-scores.csv'))
latbins=np.arange(-80.,80.01,.10)
ybin=np.arange(-65.,.01,.1)
xbin=np.arange(55.,135.01,.1)
def weighted_quantile(x,w,order):
    cum=np.cumsum(w[order])
    return x[order[np.searchsorted(cum,cum[-1]*np.array([.05,.5,.95]))]]
def norm(l):
    good=np.isfinite(l)
    if not good.any(): raise RuntimeError('empty distribution')
    w=np.zeros(len(l));w[good]=np.exp(l[good]-logsumexp(l[good]))
    return w
def summary(x,logw,k,order):
    w=norm(logw);q=weighted_quantile(x,w,order)
    r={'p05_s':q[0],'median_s':q[1],'p95_s':q[2],'p37_38s':w[(x>=37)&(x<38)].sum(),'row_ess':1/np.inner(w,w),'largest_row_mass':w.max()}
    for s in sorted(set(k)):
        subset=(k==s);tag=str(int(s))
        r['mass_seed_'+tag]=w[subset].sum()
        drop=np.where(subset,-np.inf,logw)
        r['without_'+tag]=weighted_quantile(x,norm(drop),order)[1] if np.isfinite(drop).any() else np.nan
        v=x[subset]
        if np.isfinite(logw[subset]).any():
            r['median_seed_'+tag]=weighted_quantile(v,norm(logw[subset]),np.argsort(v))[1]
        else:
            r['median_seed_'+tag]=np.nan
    r['largest_seed_mass']=max(r[z] for z in r if z.startswith('mass_seed_'))
    return r,w
for name in a.cases:
    dest=a.output/name
    if (dest/'complete').exists(): continue
    case=(a.project/name if '-large-' in name else a.project/'npp-calibrated'/name)
    terminal=case.with_name(case.name+'-terminal')
    seeds=(11,12,13,14)
    if not all((terminal/f'final-{s}.json').exists() for s in seeds):continue
    dest.mkdir(exist_ok=True)
    source='m2241' if name.startswith('waypoints') else 'm0011'
    parts=[];air=[];diag=[]
    for s in seeds:
        core=case/'bto-bfo'/f'seed-{s}'
        with (core/('handoff-'+source)/'handoff.toml').open() as f:
            lnz=next(float(ln.split()[-1]) for ln in f if ln.startswith('log_evidence = '))
        rep=json.loads((core/'diagnostics.json').read_text())
        for mode in rep['modes']:
            epoch=next((ep for ep in mode['epochs'] if ep['epoch']=='csl'),None)
            if epoch:
                diag.append({'seed':s,'mode':mode['mode'],'mode_posterior_airborne':mode['posterior_probability'],'epoch_ess':epoch['ess_after_update'],'number_parents_last_resample':epoch.get('distinct_parents'),'distinct_initial_draws':epoch.get('distinct_origins'),'tempering_stages':len(epoch.get('temper_stage_ess',[]) or []),'log_evidence_increment':epoch['log_evidence_increment']})
        core_rows=np.load(core/'final.npy',mmap_mode='r')
        w=core_rows[:,0].astype(float);w=w/w.sum()
        valid=w>0
        # Initial particles are nested by seed and initial mode (stratum).
        lab=(core_rows[valid,12].astype(np.int64)<<32)+core_rows[valid,11].astype(np.int64)
        _,idx=np.unique(lab,return_inverse=True);gw=np.bincount(idx.ravel(),weights=w[valid])
        air.append((-core_rows[valid,1].astype(float),np.log(w[valid])+rep['log_evidence'],np.full(valid.sum(),s),1/np.inner(gw,gw)))
        with np.load(terminal/f'final-{s}.npz') as z:
            ok=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat'])&np.isfinite(z['lon'])
            base=z['lw'][ok].astype(float)+lnz+z['C_g75'][ok].astype(float)
            parts.append((z['lat'][ok].astype(float),z['lon'][ok].astype(float),np.full(ok.sum(),s),base+z['D_D7'][ok],base+z['D_D10'][ok]))
    y,l,k=[np.concatenate(x) for x in zip(*[row[:3] for row in air])]
    q,w=summary(y,l,k,np.argsort(y))
    q['effective_initial_ancestors']=1/sum(q['mass_seed_'+str(s)]**2/row[-1] for s,row in zip(seeds,air))
    rows=[dict(case=name,endpoint='airborne',treatment='core',stage='flight',**q)]
    centres=(latbins[1:]+latbins[:-1])/2
    curves={'latitude_deg_s':centres}
    def curve(lat,w): return gaussian_filter1d(np.histogram(lat,latbins,weights=w)[0].astype(float),4)/.1
    curves['airborne']=curve(y,w)
    lat,lon,k,l7,l10=[np.concatenate(x) for x in zip(*parts)]
    xy=np.c_[lat,lon];inside=hull.find_simplex(xy)>=0
    ocean=levels(grid,lat,lon)
    mix=lambda x,y:np.logaddexp(x,y)-np.log(2)
    drift=mix(ocean['globcurrent'],ocean['glorys12'])
    with np.errstate(invalid='ignore'):
        ph=mix(*(ocean[m]+photo_terms(photo,m,xy) for m in ['globcurrent','glorys12']))
    maps={'lat_edges':ybin,'lon_edges':xbin}
    order=np.argsort(-lat)
    for d,l in [('D7',l7),('D10',l10)]:
        for stage,v in [('flight',0.),('drift',drift),('drift_photo',ph)]:
            q,w=summary(-lat,l+v,k,order)
            q['mass_outside_drift_hull']=w[~inside].sum()
            q['mass_outside_photo_coverage']=w[np.isnan(ph)].sum()
            rows.append(dict(case=name,endpoint='impact',treatment=d,stage=stage,**q))
            curves[d+'_'+stage]=curve(-lat,w)
            if d=='D7':
                variants=[]
                for seed in seeds:
                    wr=w*(k!=seed)
                    variants.append(curve(-lat,wr/wr.sum()))
                curves[d+'_'+stage+'_omit_min']=np.min(variants,axis=0)
                curves[d+'_'+stage+'_omit_max']=np.max(variants,axis=0)
            if d=='D7':maps[stage]=np.histogram2d(lat,lon,bins=[ybin,xbin],weights=w)[0]
    pd.DataFrame(rows).to_csv(dest/'summary.csv',index=False)
    pd.DataFrame(diag).to_csv(dest/'diagnostics.csv',index=False)
    pd.DataFrame(curves).to_csv(dest/'curves.csv',index=False)
    np.savez_compressed(dest/'maps.npz',**maps)
    (dest/'complete').write_text(name+'\n')
    print('Finished',name,flush=True)
