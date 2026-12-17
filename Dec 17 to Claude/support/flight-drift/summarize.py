"""Pool independent runs using evidence through 00:11 and the November end-of-flight weights."""
from pathlib import Path
import re,sys,json
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from photo import tabfile,per_ocean_d35,get_score,distance_to_hole
grid=pd.read_csv('drifter-joint-scores.csv'); tab=pd.read_csv(tabfile)
bins=np.arange(-20,65.0001,.10);mids=(bins[1:]+bins[:-1])*.5
edgeslat=np.arange(-55.,-12,.13);edgeslon=np.arange(70.,120.,.16)

def weighted(x,w,prob=(.05,.5,.95)):
    idx=np.argsort(x);cs=np.cumsum(w[idx]);return x[idx[np.searchsorted(cs,cs[-1]*np.asarray(prob))]]
def case_summary(case):
    terminal=Path(case+'-terminal')
    jf=sorted(terminal.glob('final-*.json'))
    if not jf:return None
    seeds=[int(f.stem.split('-')[-1]) for f in jf]
    rows=[];srows=[]; dens={}; maps={}
    parts=[]
    for k in seeds:
        epoch='m2241' if case.startswith('waypoints') else 'm0011'
        p=Path(case)/f'bto-bfo/seed-{k}/handoff-{epoch}/handoff.toml'
        with p.open() as f:
            for line in f:
                if line.startswith('log_evidence = '):lnz=float(line.split()[-1]);break
            else:raise ValueError(p)
        z=np.load(terminal/f'final-{k}.npz')
        keep=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat'])&np.isfinite(z['lon'])
        def col(n):return z[n][keep].astype(float)
        w=col('lw')+lnz+col('C_g75')
        parts.append(np.column_stack([np.full(keep.sum(),k),col('lat'),col('lon'),w+col('D_D7'),w+col('D_D10')]))
    data=np.concatenate(parts)
    sid=data[:,0].astype(int);lat=data[:,1];lon=data[:,2]
    os=per_ocean_d35(tab,lat,lon); ld=np.logaddexp(os['globcurrent'],os['glorys12'])-np.log(2)
    pf={}
    for o in os:
        p=get_score(grid,lat,lon,o,'full')
        with np.errstate(divide='ignore',invalid='ignore'):pf[o]=os[o]+np.log(p['p_joint']/p['p_reunion_per_day'])
    with np.errstate(invalid='ignore'): lp=np.logaddexp(pf['globcurrent'],pf['glorys12'])-np.log(2)
    for j,D in enumerate(['D7','D10']):
        raw=data[:,3+j];raw=np.where(np.isfinite(raw),raw,-np.inf)
        for stage,ll in [('flight',raw),('drift',raw+ld),('drift and photo',raw+lp)]:
            ok=np.isfinite(ll);w=np.zeros(len(ll));w[ok]=np.exp(ll[ok]-logsumexp(ll[ok]))
            qt=weighted(-lat,w);seedw=np.bincount(sid,weights=w)
            sm=[]
            for k in seeds:
                ix=sid==k
                med=weighted(-lat[ix],w[ix],(.5,))[0] if w[ix].sum()>0 else np.nan
                lom=weighted(-lat[~ix],w[~ix],(.5,))[0] if w[~ix].sum()>0 else np.nan
                srows.append(dict(case=case,D=D,stage=stage,seed=k,weight=w[ix].sum(),median=med,other_seeds_median=lom))
                if np.isfinite(lom):sm.append(lom)
            rows.append(dict(case=case,D=D,stage=stage,n_seeds=len(seeds),q05=qt[0],median=qt[1],q95=qt[2],ess=1/np.sum(w*w),seed_ess=1/np.sum(seedw*seedw),max_seed=seedw.max(),loo_min=min(sm,default=np.nan),loo_max=max(sm,default=np.nan),frac_37_38=w[(-lat>=37)&(-lat<38)].sum(),mass_50nm_hole=w[distance_to_hole(lat,lon)<=50].sum()))
            h=np.histogram(-lat,bins,weights=w)[0];assert h.sum()>.9999;dens[case+'|'+D+'|'+stage]=gaussian_filter1d(h,4)/.1
            h=np.histogram2d(lat,lon,bins=[edgeslat,edgeslon],weights=w)[0];maps[case+'|'+D+'|'+stage]=h
    return rows,srows,dens,maps
if __name__=='__main__':
    allrows=[];allseeds=[];curves={};maps={}
    for name in sys.argv[1:]:
        out=case_summary(name)
        if out:
            r,s,c,m=out;allrows+=r;allseeds+=s;curves.update(c);maps.update(m)
    pd.DataFrame(allrows).to_csv('direct-impact-summary.csv',index=False);pd.DataFrame(allseeds).to_csv('direct-impact-seeds.csv',index=False)
    np.savez_compressed('direct-impact-curves.npz',latitude=mids,**curves);np.savez_compressed('direct-impact-maps.npz',lat=edgeslat,lon=edgeslon,**maps)
