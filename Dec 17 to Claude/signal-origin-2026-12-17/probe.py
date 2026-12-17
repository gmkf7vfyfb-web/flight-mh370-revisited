from pathlib import Path
import numpy as np,pandas as pd,sys,obspy,json
from pyproj import Geod
B=Path(__file__).resolve().parent;H=B.parent; P=H/'hydro-evidence-01dec/inputs/publications';D=H/'hydro-window-tests-01dec/data'
sys.path.insert(0,str(H/'hydro-event-atlas'));import receivers as r
G=Geod(ellps='WGS84');z=np.load(D/'states.npz');w=np.load(D.parent/'results/impact_D10_pooled_0.npz')
i=461063;j=np.where(w['row']==i)[0][0];lon=float(z['longitude_deg'][i]);lat=float(z['latitude_deg'][i]);t0=1169+float(z['impact_s_after_001929'][i])
def geo(x,y):
 a,_,k=G.inv(x,y,lon,lat);return a%360,t0+k/1480
a,t=geo(72.483828,-7.63938)
if __name__=='__main__':
 print(lon,lat,t0,'DGAR',geo(72.4525,-7.4121),'DGS',a,t,w['H08S_0_lo'][j],w['H08S_0_hi'][j])
 for k in ['cells','strict']:
  m=np.load(D/f'{k}_H08S_0.npz')['t'];print(k,len(m),m[:3],m[-3:],m[np.argsort(abs(m-t))[:5]])
 for name in ['cmst2014-30_fig7_HA08S_detections.csv','kadri2019_fig4_bearing_scatter_dots.csv','Stead2014_Fig5_H08_filtered_waveforms.csv']:
  q=pd.read_csv(P/name)
  if name.startswith('Stead'):print(name,q.iloc[:,1].agg(['min','max']));continue
  if name.startswith('kadri'):q=q[q.block.str.startswith('HA_32')].copy();q['time']=3600+q.time_min*60
  else:q['time']=q.t_s_after_0000UTC
  q['err']=abs((q.bearing_deg-a+180)%360-180);v=q[(q.time-t).abs()<=45];print(name,len(q),len(v),v.nsmallest(4,'err').to_string(index=False)[:630]);print('nearest',q[q.err<3].iloc[(q[q.err<3].time-t).abs().argsort()[:2]][['time','bearing_deg']])
 for k in 'de':
  x,y,u,f,e=r.kadri(k);print(k,len(x),np.percentile(y,[0,25,50,75,100]),np.percentile(e,[0,50,100]),f[[0,-1]],np.diff(u).mean())
 print('locations',r.PUB)
