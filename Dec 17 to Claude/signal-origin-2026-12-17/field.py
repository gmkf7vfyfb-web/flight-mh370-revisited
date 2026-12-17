from probe import *
from scipy.signal import butter,sosfiltfilt,welch,find_peaks
from obspy import UTCDateTime as U
from scipy.ndimage import uniform_filter1d
A=next((Path.home()/'.claude-science/orgs').glob('*/artifacts/proj_9cc*'))
def old(k):return next(A.glob('*/v*_'+k))
zz=np.load('dg.npz');tt=zz['t'];V=zz['v'];p=np.load(H/'hydro-noise-30nov/inputs/october-h08s/series.npz')
x=p['d/tg'];y=p['d/p'];e=p['d/e'];u=p['d/ts'];xx=np.arange(-5,5,.05)
J=G.inv(72.483828,-7.63938,72.4525,-7.4121)
print('hydro -> land',J)
for az in [35.76,113.5,156.48]:
 lag=-np.cos(np.radians(J[0]-az))*J[2]/1480;print('assumed',az,'lag',lag,'shots mapped to land',(u+lag)[abs(u+lag-4142)<13])
print('DGS observed picked',[(round(tm,2),round(np.interp(tm,x,e),2)) for tm in u[abs(u-t)<28]])
print('DGS median 0.25s peak power',np.percentile(np.interp(u,x,e),[10,50,90]))
for k in ['d','e']:
 times=p[k+'/ts'];times=times[(times>=p[k+'/tg'][0]+5)&(times<p[k+'/tg'][-1]-5)]
 for band in [(2,6),(4,8)]:
  vel=sosfiltfilt(butter(4,band,fs=20,btype='bandpass',output='sos'),zz['vel'])
  amp=uniform_filter1d((vel**2).sum(0),size=30)
  # Examine land energy by phase at the measured cadence, omitting 30 s near burst.
  for dep in [False,True]:
   good=times[abs(times-4142)>30] if dep else times
   curves=np.interp(good[:,None]+xx,tt,amp);med=np.median(curves,0)
   print('pulse fold',k,band,dep,'n',len(good),'max-min dB',round(10*np.log10(med.max()/med.min()),2),'peak lag mod 10',round(xx[med.argmax()],2))
print('H08S quarter-sec residual rank',[(q, np.mean(p['d/res']>=np.max(p['d/res'][abs(x-q)<1.5]))) for q in [t,4126,4129.62]])
for k in ['d','e']:
 ta=p[k+'/tg'];pp=p[k+'/e'];print(k,'median gap',np.median(np.diff(p[k+'/ts'])))
# regional earthquake screen
us=pd.read_csv(next(A.glob('*/v63ccf9a2*')));us['s']=(pd.to_datetime(us.time,utc=True)-pd.Timestamp('2014-03-08',tz='UTC')).dt.total_seconds()
for station,X,Y,clk in [('DG',72.4525,-7.4121,4142),('COCO',96.8349,-12.1901,3150),('OLIV',57.74253,-20.30122,3770)]:
 dist=G.inv(np.full(len(us),X),np.full(len(us),Y),us.longitude.values,us.latitude.values)[2]/1000
 print(station,'earthquakes T speed 1.40 to 1.55',us[(us.s+dist/1.55<clk+60)&(us.s+dist/1.4>clk-60)][['time','mag','place']].to_string(index=False))
st=obspy.read(str(Path.home()/'Downloads/fdsnws.mseed-28'))
iv=obspy.read_inventory(str(H/'seismic-detection/field_records/query-4.xml'))
sigs={}
def get(tr,iv,c):
 fs=int(tr.stats.sampling_rate);t0=tr.stats.starttime-U('2014-03-08');tr.trim(U('2014-03-08')+c-380,U('2014-03-08')+c+380);tr.detrend('linear').taper(.05)
 tr.remove_response(inventory=iv,output='VEL',pre_filt=(.05,.1,8.,9.),water_level=None,zero_mean=False,taper=False)
 v=sosfiltfilt(butter(4,[2.8172691,7.0822567],fs=fs,btype='bandpass',output='sos'),tr.data)*1e9
 t=tr.times()+float(tr.stats.starttime-U('2014-03-08'))-c
 j=np.argmin(abs(t+300));q=np.sqrt((v[j:j+600*fs].reshape(-1,fs)**2).mean(1));sigs[tr.stats.station]=q
 a1=np.median(q[:270]);print(tr.id,'1s median baseline',round(a1,2),'30s RMS ratios in dB, from -60 through +180',np.round(10*np.log10(np.mean(q[240:480].reshape(-1,30)**2,1)/np.mean(q[:270]**2)),1))
for tr in st:get(tr,iv,3770)
for code,c in [('II.COCO',3150),('G.AIS',2220)]:
 f=next(A.glob('*/v*_'+code+'.*.BHZ.20140308.mseed'));tr=obspy.read(str(f))[0];get(tr,obspy.read_inventory(str(old(code+'.xml') if code=='II.COCO' else old('G.AIS.00.BHZ.response.xml'))),c)
np.savez_compressed('envelopes.npz',**sigs)
