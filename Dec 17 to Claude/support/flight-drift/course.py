from pathlib import Path
from radar import G
import numpy as np,pandas as pd
arch=Path('/tmp/suomi_match_dec12')
near=pd.read_csv(arch/'tables/ranked-trajectories.csv');rb=pd.read_csv('radar_rows.csv.gz')
rows=[]
for n,m in [('run-j-repro-radar','Davey + fuel'),('run-j-waypoints','Waypoints')]:
 x=np.load(arch/(n+'.npy')); k=near[near.model==m].merge(rb[rb.family==n],on=['route_row','seed']).set_index(['seed','route_row'])
 i=pd.MultiIndex.from_arrays(x[:,0:2].astype(int).T);r=k.loc[i]; b,_,_=G.inv(x[:,-3],x[:,-4],x[:,-1],x[:,-2]); south=np.cos(np.radians(b))<0
 for rn,rf in [('original',np.ones(len(r))),('revised',r.ratio_with_180937.to_numpy())]:
  for width,kern in [('none',np.ones(len(r))),('1 NM Gaussian',np.exp(-.5*(r.miss_km_FL380.to_numpy()/1.852)**2)),('10 km radius',(r.miss_km_FL380<=10).to_numpy())]:
   w=r.route_archive_weight.to_numpy()*rf*kern;w/=w.sum()
   rows.append(dict(family=m,radar=rn,position=width,southbound_archived_weight=w[south].sum(),course_window_UTC='18:51:49–19:01:49'))
pd.DataFrame(rows).to_csv('npp-course.csv',index=False)
