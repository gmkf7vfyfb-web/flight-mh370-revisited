import sys,os,glob,pickle,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy import UTCDateTime as U, Stream
inv=load_inv()
net=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'));ll={'.'.join(i.split('.')[:2]):(la,lo) for i,la,lo in zip(net.id,net.lat,net.lon)}
WANT=[('G','AIS'),('G','PAF'),('II','COCO'),('AU','XMI'),('II','DGAR'),('AU','MTKN'),('S1','AUALB'),('S1','AUMAZ'),('G','CRZF'),('IU','CASY'),('GE','MNAI'),('GE','CISI')]
def gcd(a,b,c,d):
    a,c=np.radians(a),np.radians(c);return 6371*np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1))
WB=20  # 600 s window = 20 blocks of 30 s
# control thresholds: max E30 over any 600 s window on control days
ctrl={}
for f in glob.glob(R+'T_ctrl/*.pkl'):
    for tid,r in pickle.load(open(f,'rb')).items():
        e=r['E30'];ctrl.setdefault(tid,[]).append(e)
thr={};cmax={}
for tid,L in ctrl.items():
    m=[]
    for e in L:
        for i in range(0,len(e)-WB,10):m.append(e[i:i+WB].max())
    m=np.array(m);cmax[tid]=m;thr[tid]=np.quantile(m,.99)
cat=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').dropna(subset=['Time']).rename(columns={'#EventID':'EventID'});cat=cat[cat.Magnitude>=3.5];cat=cat[~cat.Time.str.startswith('2014-03-08')]
rows=[]
for _,ev in cat.iterrows():
    st=Stream()
    for f in glob.glob(R+f'T_mseed/*_{ev.EventID}.mseed'):
        if os.path.getsize(f)>0:st+=read(f)
    if not len(st):continue
    st=safe_merge(st.select(component='Z'));T0=U(ev.Time)
    for tr in st:
        key=tr.stats.network+'.'+tr.stats.station
        if key not in ll or tr.id not in thr:continue
        la,lo=ll[key];d=gcd(ev.Latitude,ev.Longitude,la,lo);tT=d/1.48;fs=tr.stats.sampling_rate
        if fs<20 or len(tr.data)<fs*600:continue
        x=np.ma.filled(tr.data.astype(float),np.nan);x=np.nan_to_num(x-np.nanmean(x))
        g=gain(inv,tr.id,tr.stats.starttime,[np.sqrt(2.82*7.08)])
        if g is None or not g[0]>0:continue
        y=sosfiltfilt(butter(4,[2.82,7.08],'bp',fs=fs,output='sos'),x)/g[0]*1e9
        t0=tr.stats.starttime-T0  # seconds relative to origin
        def E30(a):  # energy in 30 s starting a s after origin
            i0=int((a-t0)*fs);i1=i0+int(30*fs)
            return 10*np.log10(max((y[i0:i1]**2).sum()/fs,1e-9)) if i0>=0 and i1<=len(y) else np.nan
        a0=tT-150;ts=np.arange(a0,a0+600-30+1,10)
        es=np.array([E30(a) for a in ts])
        if not np.isfinite(es).any():continue
        k=np.nanargmax(es)
        # reference: same statistic in the 600 s before P (noise at this record)
        rows.append((ev.EventID,ev.Magnitude,key,tr.id,d,tT,es[k],ts[k]-tT,thr[tr.id],es[k]-thr[tr.id]))
df=pd.DataFrame(rows,columns='ev M sta id km tT E30max peak_rel thr margin'.split());df.to_csv(R+'work/T/T_detect.csv',index=False)
print({tid:round(float(v),1) for tid,v in thr.items()})
print('control windows per station',{tid:len(m) for tid,m in cmax.items()})
df['det']=df.margin>0
g=df.groupby('sta').agg(N=('ev','size'),Ndet=('det','sum'),Mmin_det=('M',lambda s:s[df.loc[s.index,'det']].min() if df.loc[s.index,'det'].any() else np.nan),dmin=('km','min'),dmax=('km','max'));print(g.round(0).to_string())
