from probe import *
from scipy.signal import butter,sosfiltfilt,correlate,find_peaks,welch
from scipy.signal.windows import hann
from obspy import UTCDateTime as U
Q=H/'seismic-detection';R=H/'dgar-calibration-2026-11-25/replay_inputs';inv=obspy.read_inventory(str(R/'DGAR-response-epochs.txt'),format='RESP');A=next((Path.home()/'.claude-science/orgs').glob('*/artifacts/proj_9cc*'))
def old(k):return next(A.glob('*/v*_'+k))
day=U('2014-03-08');peakt=4142.5
def loadfile(path):
 st=obspy.read(str(path));assert not st.get_gaps();ch=[];raw=[]
 for c in ['BH1','BH2','BHZ']:
  tr=st.select(channel=c)[0];assert tr.stats.sampling_rate==20
  raw.append(tr.data.copy());tr.detrend('linear').taper(max_percentage=.05,max_length=30)
  tr.remove_response(inventory=inv,output='VEL',pre_filt=(.05,.1,8,9),water_level=None,zero_mean=False,taper=False)
  ch.append(tr.data*1e9)
 return tr.stats.starttime,np.array(ch),np.array(raw)
def bp(x,lo=2,hi=6,fs=20):
 return sosfiltfilt(butter(4,[lo,hi],fs=fs,btype='bandpass',output='sos'),x)
tstart,vel,raw=loadfile(Q/'DGAR_20140308.mseed');tt=tstart-day+np.arange(vel.shape[1])/20;v=bp(vel)
ang=np.deg2rad([359.5,89.9]);rot=np.stack([np.cos(ang),np.sin(ang)],1)
def axis(x):
 ne=np.linalg.solve(rot,x[:2]);val,vec=np.linalg.eigh((ne@ne.conj().T).real);return np.degrees(np.arctan2(vec[1,-1],vec[0,-1]))%180,1-val[0]/val[-1]
ix=np.argmin(abs(tt-4130));ff=np.fft.rfftfreq(100,.05);mask=(ff>=2)&(ff<6);corr=[]
for no,c in enumerate(['BH1','BH2','BHZ']):
 ar=raw[no,ix:ix+300].reshape(3,100);s=np.fft.rfft((ar-ar.mean(1,keepdims=True))*hann(100,sym=False))[:,mask];resp=inv.get_response('II.DGAR.00.'+c,day+4130).get_evalresp_response_for_frequencies(ff[mask],output='VEL')
 corr.append((s/resp).ravel())
print('protocol axis, linearity',axis(np.array(corr)),'H2',geo(72.4525,-7.4121))
for lo,hi in [(2,6),(2,4),(4,6),(6,8)]:
 V=bp(vel,lo,hi)
 for st,l in [(4130,15),(4140,5),(4141.5,2),(4139,2)]:
  x=V[:,(tt>=st)&(tt<st+l)];print(lo,hi,st,l,np.round(axis(x),2),np.round(np.sqrt((x*x).mean(1)),1))
i=np.argmin(abs(tt-4139.5));temp=v[:,i:i+120];temp-=temp.mean(1,keepdims=True)
def search(x):
 y=np.sum([correlate(a,b,mode='valid') for a,b in zip(x,temp)],0)
 z=correlate(np.sum(x*x,0),np.ones(120),mode='valid');cc=y/np.sqrt(z*(temp**2).sum())
 return cc,np.sqrt(z/120)
rows=[]
for p in [Q/'DGAR_20140308.mseed',*sorted(R.glob('*18_43*.mseed'))]:
 if p.parent==Q:start=tstart;x=v
 else:start,u,_=loadfile(p);x=bp(u)
 c,amp=search(x);ts=np.arange(len(c))/20+3+float(start-U(start.year,start.month,start.day));good=(ts>ts[0]+35)&(ts<ts[-1]-35)
 if start.day==8:
  good&=abs(ts-peakt)>15;print('target rms',amp[i]);np.savez_compressed('dg.npz',t=tt,v=v,vel=vel,ts=ts,amp=amp,cc=c)
 peaks=find_peaks(np.where(good,abs(c),0),distance=120)[0];peaks=peaks[good[peaks]]
 print(start,'largest corr',np.max(abs(c[peaks])),'louder peaks',sum(amp[peaks]>=np.sqrt((temp**2).sum()/120)))
 for k in peaks:rows.append((start.day,ts[k],c[k],amp[k]))
df=pd.DataFrame(rows,columns=['day','seconds','corr','nm_s']);df.to_csv('dg-recurrence.csv',index=False);print(df.loc[df['corr'].abs().nlargest(5).index])
tr=obspy.read(str(old('II.DGAR.10.BHZ.20140308.mseed')),starttime=day+3850,endtime=day+4400)[0];iv=obspy.read_inventory(str(old('II.DGAR.xml')))
tr.detrend('linear').taper(.05);tr.remove_response(inventory=iv,output='VEL',pre_filt=(.05,.1,15,18),water_level=None,zero_mean=False,taper=False)
u=tr.data*1e9;clock=tr.times()+float(tr.stats.starttime-day)
s=(tt>=4139)&(tt<4146)
print('sensor 10 vs 00',np.corrcoef(np.interp(tt[s],clock,bp(u,fs=40)),v[-1,s])[0,1])
for band in [(1,2),(2,4),(4,6),(6,8),(8,12),(12,15)]:
 y=bp(u,*band,fs=40);print('DGAR.10',band,10*np.log10(np.mean(y[abs(clock-peakt)<2]**2)/np.mean(y[(abs(clock-peakt)>15)&(abs(clock-peakt)<125)]**2)))
np.savez_compressed('dg10.npz',t=clock,v=u)
