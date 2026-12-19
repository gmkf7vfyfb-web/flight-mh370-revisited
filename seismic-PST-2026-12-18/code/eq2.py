import sys,os,glob,pickle,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy import UTCDateTime as U
ev=sys.argv[1];o=R+f'eq_out2/{ev}.pkl'
if os.path.exists(o):sys.exit()
cat=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').rename(columns={'#EventID':'EventID'});e=cat[cat.EventID.astype(str)==ev].iloc[0]
T0=U(e.Time);inv=load_inv();Tt=np.load(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/ak135.npy'))
sta=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'))
sx=dict(zip(sta.id.str.replace('..','.',regex=False),zip(sta.lat,sta.lon)))
def gc(l):return np.arctan(.99330562*np.tan(np.radians(l)))
def ddeg(a,b,c,d):
    a,c=gc(a),gc(c);return np.degrees(np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1)))
rows=[]
st=read(sorted(glob.glob(R+f'eq_mseed/*_{ev}.mseed'))[0]) if False else None
from obspy import Stream
st=Stream()
for f in glob.glob(R+f'eq_mseed/*_{ev}.mseed'):
    if os.path.getsize(f)>0:st+=read(f)
st=safe_merge(st.select(component='Z'))
for tr in st:
    key=tr.stats.network+'.'+tr.stats.station
    k2=[k for k in sx if k.startswith(key+'.')]
    if not k2:continue
    la,lo=sx[k2[0]];d=ddeg(e.Latitude,e.Longitude,la,lo)
    if d>97 or d<0.05:continue
    tp=np.interp(d,Tt[:,0],Tt[:,1]);ts=np.interp(d,Tt[:,0],Tt[:,2]);fs=tr.stats.sampling_rate
    x=np.ma.filled(tr.data.astype(float),np.nan)
    if np.isnan(x).mean()>.2 or len(x)<fs*300:continue
    x=np.nan_to_num(x-np.nanmean(x));t0=tr.stats.starttime
    for b in BANDS:
        if b[1]>0.8*fs/2:continue
        g=gain(inv,tr.id,t0,[np.sqrt(b[0]*b[1])])
        if g is None or not g[0]>0:continue
        y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),x)/g[0]*1e9
        def rms(a,c):
            i0=int((T0+a-t0)*fs);i1=int((T0+c-t0)*fs)
            return float(np.sqrt(np.mean(y[max(i0,0):i1]**2))) if i0>=0 and i1<=len(y) and i1>i0 else np.nan
        nz=rms(tp-110,tp-20)
        pm=np.nanmax([rms(tp+s,tp+s+10) for s in range(-4,5)]);sm=np.nanmax([rms(ts+s,ts+s+10) for s in range(-4,5)]) if ts+14<1800 else np.nan
        rows.append((ev,tr.id,e.Magnitude,e.MagType,d,b,nz,pm,sm))
os.makedirs(R+'eq_out2',exist_ok=True);pickle.dump(rows,open(o,'wb'));print(ev,len(rows))
