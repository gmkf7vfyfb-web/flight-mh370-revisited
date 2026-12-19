# Real-waveform injection: Swissair P and S waveforms (band-passed, response removed) added to control-day records at random times;
# detection = any 10 s block overlapping the injection exceeds the station's own threshold (quantile QV of block RMS, same station/band/hour).
import sys,os,pickle,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from obspy import UTCDateTime as U
f=sys.argv[1];o=R+'inject/'+os.path.basename(f)+'.pkl'
if os.path.exists(o):sys.exit()
rng=np.random.default_rng(abs(hash(f))%2**32)
sel=[l.strip() for l in open(R+'work/inject_stations.csv').read().split()[1:]]
ns=np.load(R+'work/noise_summary2.npz');stas=list(ns['stas']);qs=list(ns['qs']);thq=ns['thq']
RHO=np.array([0.25,0.4,0.55,0.7,0.85,1.0,1.25,1.6,2.0,3.0])
# templates: Swissair Z, response removed per band, 40 Hz
H=os.path.expanduser('~/Documents/MH370-research/swissair111-seismic/')
swz=read(H+'CN_LMN_19980903.mseed').select(channel='BHZ')[0];sinv=read_inventory(H+'CN_LMN_19980903_StationXML.xml');T0=U('1998-09-03T01:31:18')
tmpl={}
for bi,b in enumerate(BANDS):
    g=gain(sinv,swz.id,swz.stats.starttime,[np.sqrt(b[0]*b[1])])[0];x=swz.data.astype(float)
    y=sosfiltfilt(butter(4,b,'bp',fs=40.,output='sos'),x-x.mean())/g*1e9
    for ph,a in (('P',27.0),('S',47.8)):
        i=int((T0+a-swz.stats.starttime)*40);seg=y[i:i+400].copy();seg*=np.hanning(400)**0.25 if False else 1;tmpl[(ph,bi)]=seg/np.sqrt(np.mean(seg**2))
inv=load_inv();st=safe_merge(robust_read(f));res={}
for tr in st:
    if tr.stats.channel[-1]!='Z':continue
    sta=tr.stats.network+'.'+tr.stats.station
    if sta not in sel or sta not in stas:continue
    fs=tr.stats.sampling_rate;si=stas.index(sta)
    x=np.ma.filled(tr.data.astype(float),np.nan);bad=np.isnan(x);x=np.nan_to_num(x-np.nanmean(x))
    t0=tr.stats.starttime;day0=t0.__class__(t0.year,t0.month,t0.day);off=float(t0-day0)
    for bi,b in enumerate(BANDS):
        if b[1]>0.8*fs/2:continue
        g=gain(inv,tr.id,t0,[np.sqrt(b[0]*b[1])])
        if g is None or not g[0]>0:continue
        y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),x)/g[0]*1e9
        n=int(10*fs);nb=len(y)//n
        for ph in 'PS':
            tp=np.interp(np.arange(400)/40.,np.arange(400)/40.,tmpl[(ph,bi)]);tt=np.arange(int(10*fs))/fs
            tpl=np.interp(tt,np.arange(400)/40.,tmpl[(ph,bi)])
            tpl=tpl/np.sqrt(np.mean(tpl**2))
            for hh in (0,1):
                th_=thq[si,bi,hh,:]            # thresholds for each QS
                if not np.all(np.isfinite(th_)):continue
                hits=np.zeros((len(RHO),len(qs)));tr_=0
                for _ in range(25):
                    ton=rng.uniform(hh*3600+300,hh*3600+3300)-off;i0=int(ton*fs)
                    if i0<0 or i0+n+2*n>len(y):continue
                    blk0=i0//n;seg=slice(blk0*n,(blk0+3)*n)
                    if bad[seg].any():continue
                    tr_+=1
                    for ri,rho in enumerate(RHO):
                        yy=y[seg].copy();yy[i0-blk0*n:i0-blk0*n+n]+=rho*th_[-1]*tpl     # rho relative to the 99.67 % threshold
                        bm=np.sqrt((yy.reshape(3,n)**2).mean(1)).max()
                        hits[ri]+=bm>th_
                key=(sta,ph,b,hh);a=res.get(key)
                res[key]=(hits+(a[0] if a else 0),tr_+(a[1] if a else 0))
os.makedirs(R+'inject',exist_ok=True);pickle.dump({'rho':RHO,'qs':qs,'res':res},open(o,'wb'));print(f,len(res))
