"""Conditional arrival-time gates on original flight rows. Clocks UTC on 2014-03-08."""
from pathlib import Path
import numpy as np,pandas as pd, json, hashlib
from pyproj import Geod
B=Path(__file__).resolve().parent; H=B.parent
d=Path.home()/'Downloads/mh370-exchange'
source=d/'end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz'
arc=json.loads((d/'hydroacoustics/clean-sheet-2026-11-13/reference/arc7_small_circle.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest()==arc['sha256_handoff']
e=np.load(source); z=np.load(H/'hydro-window-tests-01dec/data/states.npz')
for k in ('latitude_deg','longitude_deg','impact_s_after_001929','log_weight_D10','log_weight_D7'):
    np.testing.assert_allclose(e[k],z[k],rtol=1e-6,equal_nan=True)
geo=Geod(ellps='WGS84')
lat=e['latitude_deg'].astype(float); lon=e['longitude_deg'].astype(float)
stamp=1169.+e['impact_s_after_001929'].astype(float)
sea=np.load(H/'seismic-detection/direct_network_basis.npz')['marine']
def wgt(code):
    w=np.where(sea,np.exp(e['log_weight_'+code].astype(float)),0.);return w/w.sum()
w=wgt('D10');w7=wgt('D7')
def project(lon,lat):
    x=np.full_like(lon,arc['centre_lon'],dtype=float);y=np.full_like(lat,arc['centre_lat'],dtype=float)
    az,_,r=geo.inv(x,y,lon,lat)
    px,py,_=geo.fwd(x,y,az,np.full_like(lon,arc['radius_nm']*1852,dtype=float))
    return -py,px,r/1000-arc['radius_nm']*1.852
south,ax,off=project(lon,lat)
original=pd.read_csv(H/'hydro-event-atlas/compatible.csv')
np.testing.assert_allclose(south[original.row],-original.arc_lat,atol=.00001)
def utc(v):
    if not np.isfinite(v):return ''
    n=round(v);return f'{n//3600:02d}:{n//60%60:02d}:{n%60:02d}'
def sec(c):
    a,b,c=map(float,c.split(':'));return 3600*a+60*b+c
def dist(x,y):
    return geo.inv(np.full_like(lon,x),np.full_like(lat,y),lon,lat)[2]/1000
def summary(ids,weight=w):
    ids=np.asarray(ids)
    if ids.dtype==bool:ids=np.flatnonzero(ids)
    ids=ids[weight[ids]>0]
    if not len(ids):return dict(n=0,mass_pct=0)
    u=weight[ids];v=u/u.sum();s=dict(n=len(ids),mass_pct=100*u.sum(),effective_rows=1/(v@v))
    for name,arr in [('impact',stamp),('arc_S',south),('surface_S',-lat),('surface_E',lon)]:
        order=np.argsort(arr[ids]);c=np.cumsum(u[order]);v=arr[ids[order[np.searchsorted(c,c[-1]*np.array([.05,.5,.95]))]]]
        for k,val in zip(['05','50','95'],v):s[name+k]=utc(val) if name=='impact' else round(float(val),5)
    return s
signals={'Cocos':(96.8349,-12.1901,'00:52:30',30),'Amsterdam early':(77.569186,-37.79635,'00:37:00',30),'Amsterdam late':(77.569186,-37.79635,'00:54:10',30),'Christmas':(105.6884,-10.4501,'00:57:41',2),'Mauritius':(57.74253,-20.30122,'01:02:50',30),'Diego Garcia':(72.4525,-7.4121,'01:08:50',15)}
ranges={k:dist(x,y) for k,(x,y,c,l) in signals.items()}
def gate(k,v=1.48,shift=0,width=None):
    x,y,c,l=signals[k];a=stamp+ranges[k]/v;start=sec(c)+shift
    return sea&(a>=start)&(a<start+(width or l))
gates={k:gate(k) for k in signals}
gates['Cocos 155s']=gate('Cocos',width=155)
gates['Cocos +/-15s']=gate('Cocos',shift=-15)
gates['Cocos +/-60s']=gate('Cocos',shift=-60,width=120)
for key in list(signals)[1:]:gates['Cocos + '+key]=gates['Cocos']&gates[key]
bpoints=[('Royer B',99.922,-35.224,1290.6),('Project alternative B',100.1,-35.6,1296.)]
def detail(ids):
    a=pd.DataFrame(dict(row=ids,source_UTC=list(map(utc,stamp[ids])),arc_S=south[ids],impact_S=-lat[ids],impact_E=lon[ids],D10=w[ids],D7=w7[ids],energy_GJ=e['kinetic_energy_j'][ids]/1e9))
    for name,r in ranges.items():
        x=stamp[ids]+r[ids]/1.48
        a[name+'_UTC']=list(map(utc,x));a[name+'_residual_s']=x-sec(signals[name][2])
    return a
if __name__=='__main__':
    rec=[]
    for code,wt in [('D10',w),('D7',w7)]:
        for k,ok in gates.items():rec.append(dict(model=code,signal=k,speed=1.48,**summary(ok,wt)))
        for k in signals:
            for v in [1.45,1.52]:rec.append(dict(model=code,signal=k,speed=v,**summary(gate(k,v),wt)))
    df=pd.DataFrame(rec);df.to_csv(B/'signal-inferences.csv',index=False)
    print(df[(df.speed==1.48)][['model','signal','n','mass_pct','impact05','impact50','impact95','arc_S05','arc_S50','arc_S95','surface_S50','surface_E50']].to_string(index=False))
    roy=[]
    for label,x,y,t in bpoints:
        a,p,o=project(x,y)
        rr=dist(x,y); near=sea&(abs(stamp-t)<=30)
        st=signals['Cocos'];km=geo.inv(x,y,st[0],st[1])[2]/1000
        print(label,a,p,o,km,utc(t+km/1.48),utc(t+km/1.52),utc(t+km/1.48+150),'min within 30s',rr[near].min(),'min any',rr[sea].min())
        for cutoff in (10,25,50,100,200,300,500):
            mask=near&(rr<=cutoff)
            roy.append(dict(name=label,radius_km=cutoff,origin=utc(t),arc_S=a,arc_E=p,offset_km=o,Cocos_nominal=utc(t+km/1.48),Cocos_min=utc(t+km/1.52),Cocos_max=utc(t+km/1.48+150),marine_rows=mask.sum(),Cocos_rows=(mask&gates['Cocos']).sum(),**summary(mask)))
        print('nearest at time',detail(np.flatnonzero(near)[np.argsort(rr[near])[:1]]).iloc[:,:10].to_string(index=False))
        print('spatial box',np.sum(sea&(abs(lat-y)<=.076)&(abs(lon-x)<=.022)&(abs(stamp-t)<=1.533)))
    pd.DataFrame(roy).to_csv(B/'Royer-B.csv',index=False)
    print('Cocos',[(v,summary(gate('Cocos',v))) for v in [1.45,1.52]])
