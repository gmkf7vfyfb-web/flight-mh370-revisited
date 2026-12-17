from pathlib import Path
from scipy.special import logsumexp
import numpy as np,pandas as pd,json
from summarize import weighted
from radar import km
src=Path('/tmp/suomi_match_dec12')
r=pd.read_csv(src/'tables/ranked-trajectories.csv')
rad=pd.read_csv('radar_rows.csv.gz')
d=pd.merge(r,rad,on=['seed','route_row'],how='inner')
d=d[((d.model=='Waypoints')&(d.family=='run-j-waypoints'))|((d.model=='Davey + fuel')&(d.family=='run-j-repro-radar'))]
z=[]
for fam,r in d.groupby('model'):
    geom=pd.MultiIndex.from_frame(r[['seed','lat185537','lon185537']]).factorize()[0]
    for name,rat in [('original',np.ones(len(r))),('endpoint update',r.endpoint_ratio),('endpoint and playback',r.ratio_with_180937)]:
        base=r.route_archive_weight.to_numpy()*np.asarray(rat)
        for hyp,factor in [('none',np.ones(len(r))),('1 NM Gaussian',np.exp(-.5*(r.miss_km_FL380/1.852)**2)),('5 km radius',r.miss_km_FL380<=5),('10 km radius',r.miss_km_FL380<=10),('25 km radius',r.miss_km_FL380<=25)]:
            w=base*factor;w=np.asarray(w/w.sum());x=-r.lat001937.to_numpy();g=np.bincount(geom,weights=w)
            qt=weighted(x,w);z.append(dict(family=fam,radar=name,NPP=hyp,q05=qt[0],median=qt[1],q95=qt[2],early_geometry_ess=1/np.sum(g*g),median_miss_180937_nm=weighted(r.miss_180937_nm.to_numpy(),w,(.5,))[0],miss_180937_under5nm=w[r.miss_180937_nm<5].sum()))
pd.DataFrame(z).to_csv('airborne-archive.csv',index=False)
z=[]
for name in ['df-csl','df-radar','df-large-csl','df-large-radar','waypoints-csl','waypoints-radar','waypoints-large-csl','waypoints-large-radar']:
    pieces=[]
    for p in sorted((Path(name)/'bto-bfo').glob('seed-*')):
        if not (p/'diagnostics.json').exists() or not (p/'final.npy').exists():continue
        a=np.load(p/'final.npy',mmap_mode='r');d=json.loads((p/'diagnostics.json').read_text());k=int(p.name[5:])
        lat=-a[:,1];w=a[:,0].astype(float);w/=w.sum();v=weighted(lat,w)
        pos=[ep['ess_after_update'] for m in d['modes'] for ep in m['epochs'] if ep['epoch']=='csl']
        z.append(dict(case=name,seed=k,q05=v[0],median=v[1],q95=v[2],lnz=d['log_evidence'],min_csl_ess=min(pos,default=np.nan),max_csl_ess=max(pos,default=np.nan)))
        pieces.append((lat,w,d['log_evidence']))
    if pieces:
        mix=np.array([v[2] for v in pieces]);mix=np.exp(mix-logsumexp(mix))
        v=weighted(np.concatenate([a for a,b,l in pieces]),np.concatenate([p*b for p,(a,b,l) in zip(mix,pieces)]))
        z.append(dict(case=name,seed='pooled',q05=v[0],median=v[1],q95=v[2],lnz=np.nan,min_csl_ess=np.nan,max_csl_ess=np.nan))
pd.DataFrame(z).to_csv('airborne-direct.csv',index=False)
