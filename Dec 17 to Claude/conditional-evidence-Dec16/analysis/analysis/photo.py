"""Score the March 28 photograph and later Réunion recovery on the same drifter."""
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.special import logsumexp
from scipy.spatial import cKDTree
import sys
ROOT=Path.home()
src=next((ROOT/'.claude-science/orgs').glob('*/workspaces/b5277*'))
tabfile=next((ROOT/'.claude-science/orgs').glob('*/artifacts/*/*/*drift35-node-log-likelihoods*'))
sys.path.insert(0,str(ROOT/'Downloads/MH370_updated_search_regions_2026-11-27'))
from prior_inputs import xyz

def timestamp(*args): return datetime(*args,tzinfo=timezone.utc).timestamp()
def distance_nm(a,b):
    p1=np.deg2rad(a);p2=np.deg2rad(-32.476367)
    s=np.sin((p1-p2)/2)**2+np.cos(p1)*np.cos(p2)*np.sin(np.deg2rad(b-97.824467)/2)**2
    return 2*3440.065*np.arcsin(np.sqrt(np.clip(s,0,1)))

def grid_scores(fn,model,sig=25,delay_days=20):
    z=np.load(src/fn)
    t0=1394237977.0
    f=(timestamp(2014,3,28,4,7,38)-t0)/21600-80
    tlast=int((timestamp(2015,7,29)-t0)/21600)*21600
    n=int(z['npart']); lat,lon=z['src_lat'],z['src_lon']; a=z['slat']; b=z['slon']
    d=distance_nm((1-f)*a[0].astype(float)+f*a[1],(1-f)*b[0].astype(float)+f*b[1]).reshape(-1,n)
    arrivals=z['arr'].astype(float).reshape(-1,n)
    R=np.where(arrivals>0,np.exp(-(tlast-arrivals)/(delay_days*86400))/delay_days,0)
    K=np.nan_to_num(np.exp(-.5*(d/sig)**2)/(2*np.pi*sig**2),nan=0)
    rows=[]
    for part,sel in [('full',slice(None)),('first',slice(0,n//2)),('second',slice(n//2,None))]:
        rs=R[:,sel];ks=K[:,sel];j=rs*ks
        rows.append(pd.DataFrame({'lat':lat,'lon':lon,'model':model,'part':part,'sigma_nm':sig,'p_photo_per_nm2':ks.mean(1),'p_reunion_per_day':rs.mean(1),'p_joint':j.mean(1),'conditional_photo':np.divide(j.sum(1),rs.sum(1),out=np.full(len(j),np.nan),where=rs.sum(1)>0),'joint_ess':np.divide(j.sum(1)**2,(j**2).sum(1),out=np.zeros(len(j)),where=(j**2).sum(1)>0),'reunion_n':(rs>0).sum(1),'n':rs.shape[1]}))
    return pd.concat(rows)

def per_ocean_d35(table,lat,lon):
    table=table[(table.tag=='d35')&(table.part=='full')&(table['case']=='d35 populated Australia 1.0')]
    nodes=table[['node','lat','lon']].drop_duplicates().sort_values('node')
    dist,idx=cKDTree(xyz(nodes.lat,nodes.lon)).query(xyz(lat,lon),k=6)
    w=np.maximum(dist,1)**-2; w/=w.sum(1,keepdims=True)
    return {k:np.sum(w*g.set_index('node').loc[nodes.node,'ln_l'].to_numpy()[idx],axis=1) for k,g in table.groupby('model')}

def interp(g,lat,lon):
    # Interpolate joint and recovery likelihoods separately to retain their ratio.
    yy=np.sort(g.lat.unique());xx=np.sort(g.lon.unique())
    result={}
    for f in ['p_joint','p_reunion_per_day']:
        vals=g.pivot(index='lat',columns='lon',values=f).reindex(index=yy,columns=xx).to_numpy()
        result[f]=RegularGridInterpolator((yy,xx),vals,bounds_error=False,fill_value=np.nan)(np.c_[lat,lon])
    return result

def get_score(g,lat,lon,model,part):
    gc=g[(g.model==model)&(g.part==part)].iloc[:361] # coarse 19 x 19 grid, then four named nodes
    r=interp(gc,lat,lon)
    if model=='globcurrent':
        fine=g[(g.model=='gc-fine')&(g.part==part)]
        f=interp(fine,lat,lon)
        for k in f:
            r[k]=np.where(np.isfinite(f[k]),f[k],r[k])
    return r

def quant(x,w):
    idx=np.argsort(x);u=np.cumsum(w[idx]);return x[idx[np.searchsorted(u,.5*u[-1])]]
def calculate():
    grids=pd.concat([grid_scores(f,m) for f,m in [('drift_V0_run1.npz','globcurrent'),('drift_GLORYS_V4_run1.npz','glorys12'),('drift_fine_GC_V0.npz','gc-fine')]],ignore_index=True)
    grids.to_csv('drifter-joint-scores.csv',index=False)
    table=pd.read_csv(tabfile);reports=[]
    for fam in ['df','wp']:
        z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{fam}.npz')
        lat=z['latitude_deg'].astype(float); lon=z['longitude_deg'].astype(float)
        old=per_ocean_d35(table,lat,lon)
        for p in ['full','first','second']:
            before=np.logaddexp(old['globcurrent'],old['glorys12'])-np.log(2)
            score=[]
            for ocean in ['globcurrent','glorys12']:
                r=get_score(grids,lat,lon,ocean,p)
                with np.errstate(invalid='ignore',divide='ignore'):
                    score.append(old[ocean]+np.log(r['p_joint']/r['p_reunion_per_day']))
            with np.errstate(invalid='ignore'):
                joint=np.logaddexp(*score)-np.log(2)
            domain=np.isfinite(score[0])&np.isfinite(score[1])
            # Positive score inside the shared field. Include zero joint probability as a modelled zero.
            domain=(~np.isnan(score[0]))&(~np.isnan(score[1]))
            for D in ['D7','D10']:
                lw=z['log_weight_'+D].astype(float); wb=np.exp(lw+before-logsumexp(lw+before))
                common=wb[domain].sum()
                dh=distance_to_hole(lat,lon)<50
                for typ,sc in [('drift, no photo',before),('drift and photo',joint)]:
                    keep=domain&np.isfinite(lw+sc)
                    l=lw[keep]+sc[keep];w=np.exp(l-logsumexp(l)); a=lat[keep]
                    reports.append(dict(family=fam,D=D,split=p,case=typ,covered_baseline_mass=common,median_deg_S=quant(-a,w),ess=1/(w@w),mass_50NM=w[dh[keep]].sum(),largest_weight=w.max()))
                    if p=='full':np.save(f'{fam}-{D}-photo-'+('on' if typ.endswith('and photo') else 'off')+'.npy',np.column_stack([np.flatnonzero(keep),w]))
    pd.DataFrame(reports).to_csv('photo-paired-summary.csv',index=False)
def distance_to_hole(lat,lon):
    a,b=np.radians(lat),np.radians(-33.)
    return 2*3440.065*np.arcsin(np.sqrt(np.sin((a-b)/2)**2+np.cos(a)*np.cos(b)*np.sin(np.radians(lon-100.28)/2)**2))
if __name__=='__main__':calculate()
