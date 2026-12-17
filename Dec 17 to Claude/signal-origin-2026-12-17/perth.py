from probe import *
from scipy.signal import spectrogram,welch,find_peaks
times=[2806.45562,3208.35395,4555.30284];logs=[3315,3376,3274]
out=[]
for row in r.records[(r.records.logger.isin(logs))&(r.records.start<7800)].itertuples():
 sid=row.logger;ref=times[logs.index(sid)]
 _,a=r.rd.read_counts(r.rb.R+row.path_under_imos);v=r.pp.decimate(r.rd.volts(a));fs=250;fc,g=r.gain(sid)
 f,ts,S=spectrogram(v,fs,window='hann',nperseg=2500,noverlap=2250,nfft=5000,scaling='density');db=10*np.log10(S/np.interp(f,fc,g)[:,None]);ts+=row.start
 k=(f>=10)&(f<=11.8);l=((f>=9)&(f<10))|((f>11.8)&(f<=12.8))
 j=db[k].argmax(0);vpeak=db[k].max(0);prom=vpeak-np.median(db[l],axis=0);freq=f[k][j]
 out.append([sid,row.start,np.median(freq),np.median(prom),np.mean(prom>10),np.median(vpeak)])
 if row.start<ref<row.stop:
  t=ts-ref;np.savez_compressed(B/f'{sid}.npz',t=t,f=f[:1601],db=db[:1601],v=v,start=row.start)
  print('logger',sid,'hours relative, peak hz, prominence',np.round(np.c_[t[::20],freq[::20],prom[::20]],2).tolist())
  for tag,m in [('all',abs(t)<350),('central',abs(t)<5.05)]:
   s=np.mean(10**(db[:,m]/10),1);d=10*np.log10(s)
   peaks=find_peaks(d,distance=8,prominence=5)[0];ii=peaks[(f[peaks]>=5)&(f[peaks]<=70)];ii=ii[np.argsort(-d[ii])[:12]]
   print(tag,np.round(np.c_[f[ii],d[ii]],2).tolist())
  for bands in [[(8.91,11.22),(11.22,14.13)],[(3.55,17.8)],[(3.55,9.9),(11.8,17.8)],[(9.9,11.8)]]:
   o=np.logical_or.reduce([(f>=a)&(f<b) for a,b in bands]);q=10*np.log10((10**(db[o]/10)).sum(0)*.05);center=np.argmin(abs(t));print(bands,round(q[center]-np.median(q),2),round(np.mean(q>=q[center]),3))
df=pd.DataFrame(out,columns=['logger','start','median_peak_Hz','median_contrast_dB','fraction_above_10dB','median_peak_PSD'])
df.to_csv('tones.csv',index=False);print(df.round(2).to_string(index=False))
