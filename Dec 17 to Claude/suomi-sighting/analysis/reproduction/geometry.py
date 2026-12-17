from pathlib import Path
import numpy as np,pandas as pd, h5py,json
from pyproj import Geod
from datetime import datetime,timedelta,timezone
s=Path('/tmp/suomi_match_dec12'); table=s/'tables'
raw=Path('/Users/pete/.claude-science/orgs/9db41e8b-db54-4736-82b9-d77e2a9ad222/workspaces/8fc921fd-1de9-4119-bd14-e5588a26492d/viirs')
with h5py.File(next(raw.glob('VNP03*.nc'))) as f:
    g=f['geolocation_data'];la=g['latitude'][:];lo=g['longitude'][:]
    row,col=np.unravel_index(np.argmin((la-5.3686)**2+((lo-94.1292)*np.cos(np.deg2rad(5.3686)))**2),la.shape)
    plon=float(lo[row,col]);plat=float(la[row,col])
    az=float(g['sensor_azimuth'][row,col])*.01; zen=float(g['sensor_zenith'][row,col])*.01
    t=float(f['scan_line_attributes/ev_mid_time'][row//16]); moment=datetime(1993,1,1,tzinfo=timezone.utc)+timedelta(seconds=t-8)
geod=Geod(ellps='WGS84')
def dist(q,h):
    lat=q.lat185537.to_numpy(); lon=q.lon185537.to_numpy()
    n=len(q);height=np.broadcast_to(h,n); s0=height*.3048*np.tan(np.deg2rad(zen))
    lon0,lat0,_=geod.fwd(np.full(n,plon),np.full(n,plat),np.full(n,az),s0)
    return geod.inv(lon,lat,lon0,lat0)[2]/1000
print('pixel',row,col,plat,plon,zen,az,moment)
rows=[]
for name in ['ranked-trajectories','linked-surface-impacts']:
    p=table/(name+'.csv'); q=pd.read_csv(p)
    q['miss_km_NASA_FL380']=dist(q,38000)
    q['miss_km_NASA_alt_proxy']=dist(q,q.last_recorded_alt_ft)
    q.to_csv(p,index=False,float_format='%.11g')
    groups=q.groupby('model') if name=='ranked-trajectories' else [('D7',q),('D10',q)]
    for model,r in groups:
        for c in ['miss_km_NASA_FL380','miss_km_NASA_alt_proxy']:
            for rad in [1,5,10,25]:
                sel=r[c]<=rad; u=r.loc[sel]; w=u['route_archive_weight' if name=='ranked-trajectories' else 'full_weight_'+model].to_numpy()
                v=-u['lat001937' if name=='ranked-trajectories' else 'impact_lat'].to_numpy()
                if len(u) and w.sum(): o=np.argsort(v); med=v[o[np.searchsorted(np.cumsum(w[o]),w.sum()*.5)]]
                else:med=np.nan
                rows.append((model,c,rad,len(u),w.sum(),med))
res=pd.DataFrame(rows,columns=['model','distance','radius_km','draws','weight_share','median_south_lat'])
res.to_csv(table/'NASA-geometry-sensitivity.csv',index=False)
print(res.query('radius_km==10').to_string(index=False))
