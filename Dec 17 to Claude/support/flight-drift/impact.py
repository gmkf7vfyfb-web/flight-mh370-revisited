"""Evaluate conditional impact latitude on identifiable archived trajectories."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from pyproj import Geod
from scipy.ndimage import gaussian_filter1d
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from photo import ROOT,tabfile,per_ocean_d35
from radar import km

work=Path('/tmp/suomi_match_dec12')
rad=pd.read_csv('radar_rows.csv.gz')
table=pd.read_csv(tabfile)
summary=[]; curves={};linkage=[]
bins=np.arange(-20,65.05,.1)
def stats(x,w,g,seeds):
    w=w/w.sum();order=np.argsort(x);cum=np.cumsum(w[order]);qs=x[order][np.searchsorted(cum,[.05,.5,.95])]
    gw=np.bincount(g,weights=w);sw=np.bincount(seeds,weights=w)
    return dict(q05=qs[0],median=qs[1],q95=qs[2],row_ess=1/(w@w),geometry_ess=1/(gw@gw),seed_ess=1/(sw@sw),share_37_38=w[(x>=37)&(x<38)].sum())
def curve(x,w):
    h=np.histogram(x,bins,weights=w/w.sum())[0]
    assert h.sum()>.9999
    return gaussian_filter1d(h,.4/.1)/.1
def run(fam,name):
    z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{fam}.npz')
    g=np.load(work/'df_surfgeom.npy' if fam=='df' else 'wp_surfgeom.npy')
    lat=z['latitude_deg'].astype(float);lon=z['longitude_deg'].astype(float)
    geo_key=['seed','alt','lat0','lon0','lat1','lon1']
    seeds=z['seed'].astype(int);geom=pd.DataFrame(np.column_stack((seeds,g)),columns=geo_key)
    routes=np.load(work/(name+'.npy'))
    rr=pd.DataFrame(np.c_[routes[:,0],routes[:,[4,15,16,17,18]],routes[:,1]],columns=geo_key+['route_row'])
    rr=rr.merge(rad[rad.family==name],on=['seed','route_row'],validate='one_to_one')
    # Require consistent earlier radar residuals for every route carrying this sighting-epoch geometry.
    for c in ['endpoint_ratio','ratio_with_180937']:
        m=rr.groupby(geo_key)[c].agg(['min','max'])
        m[c]=np.where(np.isclose(m['min'],m['max'],rtol=1e-6),m['min'],np.nan)
        geom=geom.join(m[[c]],on=geo_key)
    mask=np.all(np.isfinite(g),axis=1)&geom.ratio_with_180937.notna().values
    if fam=='wp': mask&=z['family_code']!=3 # planned descents originate in a different 22:41 hand-off
    q=geom.loc[mask,geo_key]
    groups=pd.MultiIndex.from_frame(q).factorize()[0]
    zpos=.62*g[mask,1:3]+.38*g[mask,3:5]
    miss=km(zpos,[5.35385,94.21238])
    sc=per_ocean_d35(table,lat,lon);drift=np.logaddexp(sc['globcurrent'],sc['glorys12'])-np.log(2)
    for D in ['D7','D10']:
        wraw=z['log_weight_'+D].astype(float)
        for ds,ld in [('flight',np.zeros(len(lat))),('drift',drift)]:
            b=wraw+ld
            linked_mass=np.exp(logsumexp(b[mask])-logsumexp(b))
            linkage.append(dict(family=fam,D=D,stage=ds,rows=mask.sum(),mass=linked_mass))
            for radar,rat in [('original',np.ones(mask.sum())),('published endpoint',geom.endpoint_ratio.values[mask]),('published endpoint and playback',geom.ratio_with_180937.values[mask])]:
                lw=b[mask]+np.log(rat)
                for key,lk in [('no NPP',np.zeros(len(miss))),('CSL 1 NM Gaussian',-.5*(miss/1.852)**2),('CSL 5 km radius',np.where(miss<=5,0.,-np.inf)),('CSL 10 km radius',np.where(miss<=10,0.,-np.inf)),('CSL 25 km radius',np.where(miss<=25,0.,-np.inf))]:
                    ix=np.isfinite(lw+lk)
                    if not ix.any():continue
                    v=lw[ix]+lk[ix];w=np.exp(v-logsumexp(v));x=-lat[mask][ix];sd=seeds[mask][ix]
                    row=dict(family=fam,D=D,stage=ds,radar=radar,NPP=key,**stats(x,w,groups[ix],sd))
                    # Leave-one-seed-out medians detect concentration masked by row ESS.
                    sm=[]
                    for i in np.unique(sd):
                        ok=sd!=i
                        if w[ok].sum()>1e-15:sm.append(stats(x[ok],w[ok],groups[ix][ok],sd[ok])['median'])
                    row.update(loo_median_min=min(sm,default=np.nan),loo_median_max=max(sm,default=np.nan));summary.append(row)
                    if D=='D7' and radar=='published endpoint and playback':
                        curves[fam,ds,key]=curve(x,w)
            if D=='D7':
                w=np.exp(b-logsumexp(b))
                curves[fam,ds,'full original radar']=curve(-lat,w)
for fam,name in [('df','run-j-repro-radar'),('wp','run-j-waypoints')]:run(fam,name)
pd.DataFrame(summary).to_csv('NPP-impact-sensitivity.csv',index=False);pd.DataFrame(linkage).to_csv('linkage.csv',index=False)
np.savez_compressed('impact-curves.npz',latitude=(bins[:-1]+bins[1:])/2,**{'|'.join(k):v for k,v in curves.items()})
