# 30 s energies (dB re (1 nm/s)^2 s) in 2.82-7.08 Hz at T-capable stations on a control-day file (00:00-04:30 UTC).
import sys,os,pickle,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
f=sys.argv[1];o=R+'T_ctrl/'+os.path.basename(f)+'.pkl'
if os.path.exists(o):sys.exit()
WANT=[('G','AIS'),('G','PAF'),('II','COCO'),('AU','XMI'),('II','DGAR'),('AU','MTKN'),('S1','AUALB'),('S1','AUMAZ'),('G','CRZF'),('IU','CASY'),('GE','MNAI'),('GE','CISI')]
inv=load_inv();st=read(f);st=st.select(component='Z');out={}
from obspy import Stream
for n,s in WANT:
    sub=Stream([t for t in st if t.stats.network==n and t.stats.station==s])
    if not len(sub):continue
    sub=safe_merge(sub)
    for tr in sub:
        fs=tr.stats.sampling_rate
        if fs<20:continue
        x=np.ma.filled(tr.data.astype(float),np.nan)
        if np.isnan(x).mean()>.2:continue
        x=np.nan_to_num(x-np.nanmean(x))
        g=gain(inv,tr.id,tr.stats.starttime,[np.sqrt(2.82*7.08)])
        if g is None or not g[0]>0:continue
        y=sosfiltfilt(butter(4,[2.82,7.08],'bp',fs=fs,output='sos'),x)/g[0]*1e9
        n30=int(30*fs);nb=len(y)//n30
        e=(y[:nb*n30].reshape(nb,n30)**2).sum(1)/fs   # (nm/s)^2 s per 30 s
        out[tr.id]=dict(t0=tr.stats.starttime.timestamp,E30=10*np.log10(np.maximum(e,1e-9)).astype(np.float32))
os.makedirs(R+'T_ctrl',exist_ok=True);pickle.dump(out,open(o,'wb'));print(os.path.basename(f),list(out))
