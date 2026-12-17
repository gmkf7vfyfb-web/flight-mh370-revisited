from common import *
import hashlib,zipfile
obs=setup();geo=np.load(ROOT/'geo.npz');g=geo['ref'];gx=geo['x'];gy=geo['y']
for fam in ['df','waypoints']:
 for pix in [False,True]:
  name=case(fam,pix).name;p=pd.read_pickle(ROOT/(name+'.pkl'));lat=p.lat.values.astype(float);lon=p.lon.values.astype(float);m,u=obs(lat,lon)
  ix=np.floor((lon-gx[0]+.0125)/.025).astype(int);iy=np.floor((lat-gy[0]+.0125)/.025).astype(int);inside=(ix>=0)&(ix<len(gx))&(iy>=0)&(iy<len(gy));inside[inside]=g[iy[inside],ix[inside]]
  vals={k:p[k].values for k in ['lat','lon','seed','ke','drift',*DS]};vals.update(miss=m,unsearched=u,inside_R99=inside)
  np.savez_compressed(ROOT/(name+'-audit.npz'),**vals)
