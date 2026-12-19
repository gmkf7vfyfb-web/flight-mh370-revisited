# Validation of far-field earthquake P-window crossings (Pete's rule: P-window RMS / pre-P RMS >= 3).
# Same measurement as eq.py, plus: pre-arrival null windows (D s earlier), fine-resolution peak time.
import sys,os,glob,pickle,numpy as np,pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy import UTCDateTime as U, Stream
ev=sys.argv[1];o=R+f'eq_validS/{ev}.pkl'
if os.path.exists(o):sys.exit()
cat=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').rename(columns={'#EventID':'EventID'});e=cat[cat.EventID.astype(str)==ev].iloc[0]
T0=U(e.Time);inv=load_inv();Tt=np.load(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/ak135.npy'))
sta=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'))
sx=dict(zip(sta.id.str.replace('..','.',regex=False),zip(sta.lat,sta.lon)))
def gc(l):return np.arctan(.99330562*np.tan(np.radians(l)))
def ddeg(a,b,c,d):
    a,c=gc(a),gc(c);return np.degrees(np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1)))
st=Stream()
for f in glob.glob(R+f'eq_mseed/*_{ev}.mseed'):
    if os.path.getsize(f)>0:st+=read(f)
st=safe_merge(st.select(component='Z'))
DS=[150,250,350,450,550,650]
rows=[]
for tr in st:
    key=tr.stats.network+'.'+tr.stats.station
    k2=[k for k in sx if k.startswith(key+'.')]
    if not k2:continue
    la,lo=sx[k2[0]];d=ddeg(e.Latitude,e.Longitude,la,lo)
    if d>97 or d*111.19<1500:continue
    tp=np.interp(d,Tt[:,0],Tt[:,1]);ts=np.interp(d,Tt[:,0],Tt[:,2]);fs=tr.stats.sampling_rate
    x=np.ma.filled(tr.data.astype(float),np.nan)
    if np.isnan(x).mean()>.2 or len(x)<fs*300:continue
    x=np.nan_to_num(x-np.nanmean(x));t0=tr.stats.starttime
    for b in BANDS:
        if b[1]>0.8*fs/2:continue
        g=gain(inv,tr.id,t0,[np.sqrt(b[0]*b[1])])
        if g is None or not g[0]>0:continue
        y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),x)/g[0]*1e9
        cs=np.concatenate([[0],np.cumsum(y**2)])
        def rms(a,c):
            i0=int(round((T0+a-t0)*fs));i1=int(round((T0+c-t0)*fs))
            return float(np.sqrt((cs[i1]-cs[i0])/(i1-i0))) if i0>=0 and i1<=len(y) and i1>i0 else np.nan
        def stat(tc):
            bg=rms(tc-110,tc-20)
            sh=[rms(tc+s,tc+s+10) for s in range(-4,5)]
            fine=np.array([rms(tc+s,tc+s+10) for s in range(-60,61)])
            if not np.isfinite(bg) or bg<=0 or not np.isfinite(sh).any():return (np.nan,)*4
            k=np.nanargmax(fine)
            return (np.nanmax(sh)/bg, np.nanmax(fine)/bg, k-60, bg)
        bg=rms(tp-110,tp-20)
        def mx(tc):
            sh=[rms(tc+s_,tc+s_+10) for s_ in range(-4,5)]
            return np.nanmax(sh) if np.isfinite(sh).any() else np.nan
        P=mx(tp);S0=mx(ts);Ssh={o:mx(ts+o) for o in (-80,-60,-40,-20,20,40,60,80)}
        rows.append((ev,tr.id,e.Magnitude,d*111.19,b,bg,P,S0,ts-tp,Ssh))
os.makedirs(R+'eq_validS',exist_ok=True);pickle.dump(rows,open(o,'wb'));print(ev,len(rows))
