from pathlib import Path
import numpy as np,pandas as pd,obspy as ob,sys,zipfile,io
from scipy.signal import butter,sosfiltfilt,spectrogram,windows
from obspy import UTCDateTime as U
B=Path(__file__).resolve().parent; H=B.parent; S=H/'seismic-detection'
A=next((Path.home()/'.claude-science/orgs').glob('*/artifacts/proj_9cc1a5a85f63'))
def old(x):return next(A.glob('*/v*_'+x))
U0=U('2014-03-08')
cfg=[('COCO',3150,2845,3800,30),('OLIV',3770,3585,4210,30),('AIS',2220,1835,2655,30),('DGAR',4130,3700,4560,15)]
src=[(old('II.COCO.10.BHZ.20140308.mseed'),old('II.COCO.xml')),(Path.home()/'Downloads/fdsnws.mseed-28',S/'field_records/query-4.xml'),(old('G.AIS.00.BHZ.20140308.mseed'),old('G.AIS.00.BHZ.response.xml')),(S/'DGAR_20140308.mseed',H/'dgar-calibration-2026-11-25/replay_inputs/DGAR-response-epochs.txt')]
def seismic():
 for (code,at,start,last,duration),(f,r) in zip(cfg,src):
  dg=code=='DGAR';iv=ob.read_inventory(str(r),format='RESP' if dg else 'STATIONXML')
  st=ob.read(str(f)).select(station=code)
  assert not st.get_gaps()
  tr=st.select(component='Z')[0];fs=int(tr.stats.sampling_rate)
  lo,hi=(2,6) if dg else (2.8172691,7.0822567)
  power=[];xyz={}
  for tr in st:
   print(tr,flush=True)
   if dg:
    q=tr.data.reshape(-1,100);w=windows.hann(100,sym=False)
    ff=np.fft.rfftfreq(100,.05);k=(ff>=2)&(ff<6)
    resp=iv.get_response(tr.id,U0+at).get_evalresp_response_for_frequencies(ff[k],output='VEL')
    z=np.fft.rfft((q-q.mean(1,keepdims=True))*w)[:,k]/resp
    power.append((abs(z)**2).sum(1)*2e18/(100*(w*w).sum()))
   v=tr.copy().detrend('linear').taper(max_percentage=.05,max_length=30)
   v.remove_response(inventory=iv,output='VEL',pre_filt=(.05,.1,8.,9.),water_level=None,zero_mean=False,taper=False)
   u=v.data*1e9
   vd=sosfiltfilt(butter(4,[lo,hi],fs=fs,btype='bandpass',output='sos'),u)
   t0=v.stats.starttime-U0;ic=round((at-t0)*fs);sl=slice(ic-30*fs,ic+30*fs)
   t=(np.arange(len(vd))[sl]/fs+t0-at);xyz[tr.id[-1]]=vd[sl]
   if tr.id.endswith('Z'):
    fz,tz,sz=spectrogram(u[ic-31*fs:ic+31*fs],fs=fs,nperseg=2*fs,noverlap=2*fs-max(1,fs//10),window='hann')
    kk=(fz>=1)&(fz<=8);tz=tz-31+t0+ic/fs-at;fz=fz[kk];sz=10*np.log10(sz[kk])
   if not dg:
    base=max(0,round(t0)+40);base=(base+4)//5*5;ix=round((base-t0)*fs)
    power=[(vd[ix:ix+((len(vd)-ix-40*fs)//(5*fs))*5*fs].reshape(-1,5*fs)**2).mean(1)]
  if dg:base=round(t0)
  x=np.sum(power,axis=0);w=duration//5;ener=np.sqrt(np.convolve(x,np.ones(w)/w,'valid'));cl=base+np.arange(len(ener))*5
  assert np.isfinite(ener).all()
  peak=cl[np.where((cl>=start)&(cl<=last),ener,-1).argmax()]
  print(code,'peak',peak,'RMS',ener[cl==peak], 'expected',at,'Z 1s strongest',np.argmax((xyz['Z'].reshape(60,-1)**2).mean(1))-30,flush=True)
  np.savez_compressed(B/f'{code}.npz',t=t,f=fz,ts=tz,db=sz,cell=cl,rms=ener,**xyz)
  assert peak==at
def controls():
 mats=np.load(B/'matrices.npz');tab=[];sets={}
 for j,(code,at,start,last,dur) in enumerate(cfg):
  z=np.load(B/f'{code}.npz');x=z['rms'];t=z['cell'];n=1+(last-start)//5
  a=np.lib.stride_tricks.sliding_window_view(x,n);c=t[:len(a)];valid=(c+last-start+dur<=start)|(c>=last+dur)
  peaks=a.argmax(1);sets[j]=peaks[valid];sets[j,'c']=c[valid]-start
  for off,idx,rms in zip(c[valid]-start,sets[j],a.max(1)[valid]):tab.append([code,off,idx*5+start,rms])
 pd.DataFrame(tab,columns=['station','offset_s','mapped_peak_UTC_s','peak_nm_s']).to_csv(B/'real-window-peaks.csv.gz',index=False)
 res=[]
 for k,h in [(0,'H1'),(2,'H2')]:
  _,ia,ib=np.intersect1d(sets[k,'c'],sets[k+1,'c'],return_indices=True)
  for method,x,y in [('shift together',sets[k][ia],sets[k+1][ib]),('shift independently',sets[k][:,None],sets[k+1])]:
   for key in mats.files:
    if not key.startswith(h):continue
    v=mats[key][x,y]>=(2 if h=='H1' else 1)
    res.append([key,method,len(sets[k]),len(sets[k+1]),v.sum(),v.size,v.mean()])
  print(h,'shifts',len(ia))
 df=pd.DataFrame(res,columns=['test','method','windows_a','windows_b','hits','trials','fraction']);df.to_csv(B/'real-controls.csv',index=False);print(df.to_string(index=False))
if __name__=='__main__':seismic();controls()
