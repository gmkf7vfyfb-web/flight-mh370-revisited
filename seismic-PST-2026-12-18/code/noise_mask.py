# Which catalogued earthquakes put arrivals inside the control-day noise windows (00:00-04:30 UTC, March 2014 except 8th)? Mask them and recompute thresholds.
import pickle,glob,numpy as np,pandas as pd,os,sys,collections
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
BANDS=[(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]
Tt=np.load(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/ak135.npy'))
net=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'))
ll={('.'.join(i.split('.')[:2])):(la,lo) for i,la,lo in zip(net.id,net.lat,net.lon)}
def gc(l):return np.arctan(.99330562*np.tan(np.radians(l)))
def ddeg(a,b,c,d):
    a,c=gc(a),gc(c);return np.degrees(np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1)))
isc=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').rename(columns={'#EventID':'EventID'})
isc=isc[['Time','Latitude','Longitude','Magnitude']].assign(src='ISC box')
us=pd.read_csv(R+'catalog/usgs_2014-03_M5.csv')[['time','latitude','longitude','mag']];us.columns=['Time','Latitude','Longitude','Magnitude'];us['src']='USGS global'
ev=pd.concat([isc,us]);ev=ev[ev.Time.notna()&(ev.Time.astype(str)!='nan')];ev['t']=[pd.Timestamp(str(x).replace('Z','')).tz_localize('UTC').timestamp() for x in ev.Time]
ev=ev[(ev.t>=pd.Timestamp('2014-03-01',tz='UTC').timestamp())&(ev.t<pd.Timestamp('2014-04-01',tz='UTC').timestamp())]
MASKPAD=(-20,240)   # seconds relative to P ... S+240
def masks(sta,t0,n):
    """boolean mask over n 10 s blocks starting t0 for events whose P..S+240 s window touches"""
    m=np.zeros(n,bool);hit=[]
    if sta not in ll:return m,hit
    la,lo=ll[sta];t=t0+10*np.arange(n)
    for _,e in ev.iterrows():
        d=ddeg(e.Latitude,e.Longitude,la,lo)
        if d>97:continue
        tp=e.t+np.interp(d,Tt[:,0],Tt[:,1]);ts=e.t+np.interp(d,Tt[:,0],Tt[:,2])
        a,b=tp+MASKPAD[0],ts+MASKPAD[1]
        if b<t0 or a>t0+10*n:continue
        k=(t+10>=a)&(t<=b);m|=k;hit.append((e.Time,e.Magnitude,e.src,int(k.sum())))
    return m,hit
if __name__=='__main__':
    acc=collections.defaultdict(list);acc0=collections.defaultdict(list);tot=0;masked=0;hits=collections.Counter();evhit=collections.defaultdict(int)
    for f in sorted(glob.glob(R+'noise/*.pkl')):
        day=pd.Timestamp(os.path.basename(f).split('_')[1][:8]).tz_localize('UTC').timestamp()
        for tid,r in pickle.load(open(f,'rb')).items():
            sta='.'.join(tid.split('.')[:2])
            if not r['b']:continue
            n=len(next(iter(r['b'].values())))
            m,hit=masks(sta,day+r['t0'],n)
            for h in hit:evhit[(h[0],h[1],h[2])]+=h[3]
            tot+=n;masked+=int(m.sum())
            for b,v in r['b'].items():
                h=((r['t0']+10*np.arange(len(v)))//3600).astype(int)
                for hh in range(0,3):
                    sel=h==hh
                    x0=v[sel];x0=x0[np.isfinite(x0)&(x0>0)]
                    x=v[sel&~m];x=x[np.isfinite(x)&(x>0)]
                    if len(x0):acc0[(sta,b,hh)].append(x0)
                    if len(x):acc[(sta,b,hh)].append(x)
    print('blocks',tot,'masked',masked,'= %.2f%%'%(100*masked/tot))
    top=sorted(evhit.items(),key=lambda kv:-kv[1])[:12]
    print('events with arrivals inside control windows (block-station counts):',len(evhit))
    for k,v in top:print(' ',k,v)
    QS=[0.75,0.90,0.95,0.99,0.9967];ratios={q:[] for q in QS}
    stas=sorted({k[0] for k in acc0});out={}
    for key in acc0:
        if key not in acc:continue
        x0=np.concatenate(acc0[key]);x=np.concatenate(acc[key])
        if len(x0)<50 or len(x)<50:continue
        for q in QS:ratios[q].append(np.quantile(x,q)/np.quantile(x0,q))
    for q in QS:
        r=np.array(ratios[q]);print('threshold change (masked/unmasked) at q=%.4f: median %.3f, 95th pct %.3f, max %.3f'%(q,np.median(r),np.percentile(r,95),r.max()))
