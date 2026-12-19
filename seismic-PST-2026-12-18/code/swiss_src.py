import sys,os,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy import UTCDateTime as U
H=os.path.expanduser('~/Documents/MH370-research/swissair111-seismic/')
st=read(H+'CN_LMN_19980903.mseed').select(channel='BHZ');inv=read_inventory(H+'CN_LMN_19980903_StationXML.xml')
tr=st[0].copy();T0=U('1998-09-03T01:31:18');fs=tr.stats.sampling_rate
x=tr.data.astype(float);t=tr.stats.starttime
res={}
for b in BANDS:
    g=gain(inv,tr.id,t,[np.sqrt(b[0]*b[1])])[0]
    y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),x-x.mean())/g*1e9
    def rms(a,c):
        i0=int((T0+a-t)*fs);i1=int((T0+c-t)*fs);return float(np.sqrt(np.mean(y[i0:i1]**2)))
    noise=rms(-300,-30);P=rms(27.0,37.0);S=rms(47.8,57.8)
    res[f'{b[0]}-{b[1]}']={'noise_nms':noise,'P_nms':P,'S_nms':S,'P_snr_db':20*np.log10(P/noise),'S_snr_db':20*np.log10(S/noise),'gain_counts_per_ms':float(g)}
json.dump(res,open(R+'work/swissair_source.json','w'),indent=1)
for k,v in res.items():print(k,{a:round(c,2) for a,c in v.items()})
