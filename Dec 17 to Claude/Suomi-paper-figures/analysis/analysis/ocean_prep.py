from pathlib import Path
import json, os, sys
from netCDF4 import Dataset
import numpy as np
W=Path(__file__).resolve().parent; out=W/'forcing';out.mkdir(exist_ok=True); ocean=Path('/Users/pete/Downloads/mh370-ocean-data')
def dump(name,d):
 p=out/(name+'.json');p.write_text(json.dumps(d));return str(p)
for model,joined in [('glorys12','glorys12/glorys12v1_uo_vo_surface_15-160E.series.json'),('globcurrent','globcurrent/grid/globcurrent_my_p1d_uo_vo_0m_15-160E.series.json'),('era5','era5/era5_u10_v10_3h_15-160E.series.json')]:
 src=ocean/joined;subs=[]
 for i,sub in enumerate(json.loads(src.read_text())['lon_join']):
  chain=src.parent/sub
  parts=[str((chain.parent/x).resolve()) for x in json.loads(chain.read_text())['parts']]
  if model=='era5':
   ext=next((ocean/model).glob('*'+('15-120E' if i==0 else '120-160E')+'*20170201*json'))
  else:
   pattern=('*20170201*nc' if model=='globcurrent' else ('*15-120E*20170201*nc' if i==0 else '*120-160E*20170201*nc'))
   nc=next(x for x in (ocean/model).glob(pattern) if ('120-160E' in x.name)==bool(i))
   j=json.loads(Path(parts[-1]).read_text());outfile=out/(model+str(i)+'.f32')
   with Dataset(nc) as ds, outfile.open('wb') as f:
    from netCDF4 import num2date
    ts=[(v.year,v.month,v.day) for v in num2date(ds['time'][:39],ds['time'].units)]
    from datetime import datetime,timezone
    times=[datetime(*t,12,tzinfo=timezone.utc).timestamp() for t in ts]
    assert times[0]-j['time_unix_s'][-1]==86400
    assert np.allclose(ds['latitude'][:],j['lat']) and np.allclose(ds['longitude'][:],j['lon'])
    for k in range(len(ts)):
     a=np.stack([np.ma.filled(ds[v][k,0],np.nan) for v in ['uo','vo']],axis=-1)
     f.write(a.astype('<f4').tobytes())
   j.update(time_unix_s=times,data_file=str(outfile),description=nc.name);ext=Path(dump(model+str(i),j))
  subs.append(dump(model+str(i)+'.series',{'parts':parts+[str(ext)]}))
 dump(model+'-full.series',{'lon_join':subs})
