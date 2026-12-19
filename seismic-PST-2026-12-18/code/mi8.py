import sys,os,numpy as np,json
sys.path.insert(0,'/Volumes/Porsche 1TB Backup/MH370-seismic/work')
from common import BANDS,sosfiltfilt,butter,read,read_inventory
from obspy import UTCDateTime as U,Stream
T0=U('2017-10-26T13:08:04')   # impact, 15:08:04 local (UTC+2), NSIA report 2020/04
st=read('brbb.mseed').select(component='Z');inv=read_inventory('resp.xml')
res={}
for sta in ('BRBB','BRBA'):
    s=st.select(station=sta);s.merge(method=1,fill_value=0);tr=s[0];fs=tr.stats.sampling_rate;t=tr.stats.starttime;x=tr.data.astype(float)
    r=inv.get_response(tr.id,t)
    for b in BANDS:
        fc=np.sqrt(b[0]*b[1]);g=abs(r.get_evalresp_response_for_frequencies(np.array([fc]),output='VEL')[0])
        y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),x-x.mean())/g*1e9   # nm/s
        def rms(a,c):i=int((T0+a-t)*fs);j=int((T0+c-t)*fs);return float(np.sqrt(np.mean(y[i:j]**2)))
        # noise blocks (10 s) from -420 to -60 s, and +120 to +900 s after
        nb=np.array([rms(a,a+10) for a in list(range(-420,-60,10))]);post=np.array([rms(a,a+10) for a in range(120,900,10)])
        win=[(a,rms(a,a+10)) for a in range(-20,60,5)]
        pk=max(win,key=lambda z:z[1])
        res[f'{sta}_{b[0]}-{b[1]}']={'noise_med':float(np.median(nb)),'noise_max':float(nb.max()),'noise_p99':float(np.quantile(np.r_[nb,post],0.99)),'peak10s_rms':pk[1],'peak_start_s':pk[0],'ratio_peak_over_noise_max':pk[1]/float(nb.max()),'post_med':float(np.median(post))}
for k,v in res.items():print(k,{a:round(c,3) for a,c in v.items()})
json.dump(res,open('mi8_amplitudes.json','w'),indent=1)
