from pathlib import Path
from photo import src,tabfile
from pyproj import Geod
from scipy.spatial import ConvexHull, Delaunay
import pandas as pd,numpy as np
G=Geod(ellps='WGS84')
pt=[100.28,-33.]
old=pd.read_csv(tabfile).drop_duplicates('node')[['node','lat','lon']]
ext=pd.read_csv(src/'out/drift_augmented_design_B_nodes.csv')[['node','lat','lon']]
smo=pd.read_csv(src/'out/drift_augmented_smoke_results.csv').rename(columns={'lat_deg':'lat','lon_deg':'lon'})
rows=[]
for name,frame in [('original 35-item table',old),('extension releases',ext),('combined 196-node grid',pd.concat([old,ext],ignore_index=True)),('nine-item pilot',smo)]:
 xy=frame[['lon','lat']].to_numpy(); d=G.inv(np.full(len(xy),pt[0]),np.full(len(xy),pt[1]),xy[:,0],xy[:,1])[2]/1852
 i=np.argmin(d); rr=frame.iloc[i]; h=Delaunay(xy)
 rows.append(dict(grid=name,size=len(frame),inside=bool(h.find_simplex([pt])[0]>=0),node=int(rr.node),lat=rr.lat,lon=rr.lon,distance_nm=d[i]))
print(pd.DataFrame(rows).to_string(index=False));pd.DataFrame(rows).to_csv('grid-coverage.csv',index=False)
