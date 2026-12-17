from probe import *
from scipy.signal import find_peaks
q=np.load(H/'hydro-noise-30nov/inputs/october-h08s/series.npz');x,e,u,res,g=[q['d/'+k] for k in ('tg','e','ts','res','gm')]
dist=np.min(abs(x[:,None]-u),1);y=e[dist>1.5];s=(np.maximum(res,0)-np.median(y))/(1.4826*np.median(abs(y-np.median(y))))
k=find_peaks(np.where(g,s,-np.inf),height=3,distance=120)[0]
print('array forecast',np.load(D/'forecast_H08S.npz')['t'][461063]/10,'constant speed',t,'ground speed model',geo(72.4525,-7.4121)[1])
print('residual peaks',len(k),[(round(float(x[j]),2),round(float(s[j]),2)) for j in k if abs(x[j]-t)<45])
for c in [4106.7,t,4142.5-(geo(72.4525,-7.4121)[1]-t)]:
 print('clock',c,'within 2s max after gates',s[(abs(x-c)<2)&g].max())
d=pd.read_csv(H/'hydro-noise-30nov/results/H08S_event_windows.csv').query('panel=="d"')
for col in ['screened_mean_plot_Pa2','template_residual_after_mask_dB_re_plot_Pa2']:
 print(col,[(round(d.t_s.iloc[j]),round((d[col]>=d[col].iloc[j]).mean(),3)) for j in range(49,54)])
# Test how common comparable DG waveforms are, using nonoverlapping controls and a peak-centred 6 s template.
from scipy.signal import butter,sosfiltfilt,correlate
R=H/'dgar-calibration-2026-11-25/replay_inputs'
iv=obspy.read_inventory(str(R/'DGAR-response-epochs.txt'),format='RESP')
dg=np.load('dg.npz');tt=dg['t'];temp=dg['v'][:,(tt>=4139.5)&(tt<4145.5)].copy();tmpl=np.sqrt(np.sum(temp**2)/120)
def measure(v):
 p=correlate(np.sum(v*v,0),np.ones(120),mode='valid');amp=np.sqrt(np.maximum(0,p)/120)
 cc=np.sum([correlate(a,b,mode='valid') for a,b in zip(v,temp)],axis=0)/np.sqrt(p*np.sum(temp**2))
 return amp,cc
rows=[]
for file in sorted(R.glob('*18_43*.mseed')):
 st=obspy.read(str(file));vel=[]
 for c in ['BH1','BH2','BHZ']:
  tr=st.select(channel=c)[0];tr.detrend('linear').taper(max_percentage=.05,max_length=30);tr.remove_response(inventory=iv,output='VEL',pre_filt=(.05,.1,8,9),water_level=None,zero_mean=False,taper=False)
  vel.append(tr.data*1e9)
 v=sosfiltfilt(butter(4,[2,6],fs=20,btype='bandpass',output='sos'),vel)
 amp,cc=measure(v);peaks=find_peaks(amp,distance=20*15)[0];peaks=peaks[(peaks>700)&(peaks<len(amp)-700)]
 for i in peaks:rows.append([tr.stats.starttime.day,i/20+603,amp[i],np.max(abs(cc[i-40:i+41]))])
tab=pd.DataFrame(rows,columns=['day','UTC_s','vector_RMS_nm_s','max_abs_corr_within_2s']);tab.to_csv('dg-amplitude-peaks.csv',index=False)
print('target 6s',tmpl,'other peaks at least as large by date',tab[tab.vector_RMS_nm_s>=tmpl].groupby('day').size().to_dict())
print(tab.nlargest(6,'vector_RMS_nm_s'))
