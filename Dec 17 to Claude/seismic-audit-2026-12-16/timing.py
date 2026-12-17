"""Timing cross-check for the reported Cocos and Amsterdam Island transients."""
from pathlib import Path
import numpy as np
from pyproj import Geod
import datetime
e=np.load(Path.home()/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
lat=e['latitude_deg'].astype(float)
lon=e['longitude_deg'].astype(float)
t=1169+e['impact_s_after_001929'].astype(float)
def arrival(x,y):
    return t+Geod(ellps='WGS84').inv(np.full(len(lat),x),np.full(len(lat),y),lon,lat)[2]/1480.
a=arrival(77.569186,-37.79635)
c=arrival(96.8349,-12.1901)
for model in ('D10','D7'):
    w=np.exp(e['log_weight_'+model].astype(float))
    w/=w.sum()
    def q(x,weights):
        i=np.argsort(x)
        return x[i][np.searchsorted(np.cumsum(weights[i])/weights.sum(),[.05,.5,.95])]
    def clock(x):
        return [str(datetime.timedelta(seconds=round(float(k)))) for k in x]
    print(model,'arrival quantiles 5/50/95% UTC at 1.48 km/s')
    print('Amsterdam',clock(q(a,w)),'Cocos',clock(q(c,w)))
    print('Amsterdam minus Cocos in seconds',q(a-c,w))
    print('For context only, using observed 30 s maximum at Cocos, no propagation allowance')
    inside=(c>=3150)&(c<=3180)
    print('Cocos 00:52:30 to 00:53:00 mass', w[inside].sum(), 'conditional Amsterdam quantiles',clock(q(a,w*inside)))
    for start in (2220,3250):
        print('Joint mass with Amsterdam 30 s interval starting',clock([start]),w[inside & (a>=start)&(a<=start+30)].sum())
print('These are model arrival fractions, not probabilities of attribution.')
