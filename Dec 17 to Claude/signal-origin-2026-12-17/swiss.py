from pathlib import Path
from scipy.signal import butter,sosfiltfilt,spectrogram,welch
import numpy as np,obspy,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
P=Path.home()/'Downloads/mh370-inputs/seismic/swissair111';st=obspy.read(str(P/'fdsnws.mseed'));iv=obspy.read_inventory(str(P/'query.xml'))
ref=obspy.UTCDateTime('1998-09-03T01:31:18');fs=40
ink='#112d45';mut='#425a70';teal='#00756e';blue='#195391';red='#b14c2c'
mpl.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#bac7d2','font.size':10,'xtick.color':mut,'ytick.color':mut,'axes.labelcolor':ink})
def save(fig,name):
 fig.savefig(name+'.png',dpi=180);fig.savefig('/private/tmp/'+name+'-preview.png',dpi=78)
def run():
 fig=plt.figure(figsize=(13,9.8));fig.text(.075,.948,'Swissair 111    /    The recorded seismic arrivals',size=21,weight='bold',color=ink)
 fig.text(.075,.907,'CN.LMN  •  Caledonia Mountain, New Brunswick  •  173 km from impact  •  3 September 1998  •  40 samples/s',size=11,color=mut)
 fig.text(.075,.87,'Ground velocity in nm/s, filtered at 3–15 Hz. Time zero is the TSB impact estimate of 01:31:18 UTC.',color=mut,size=11)
 data={};F=[];N=[];spec=[]
 for i,(c,label) in enumerate(zip('ZNE',['Vertical','North','East'])):
  tr=st.select(component=c)[0];tr.detrend('demean').taper(.02);tr.remove_response(inventory=iv,output='VEL',pre_filt=(.2,.5,15,18),water_level=60)
  t=tr.times()+float(tr.stats.starttime-ref);x=tr.data*1e9;v=sosfiltfilt(butter(4,[3,15],fs=40,btype='bandpass',output='sos'),x)
  a=fig.add_axes([.078,.71-i*.133,.85,.102]);m=(t>=-10)&(t<=95);a.plot(t[m],v[m],color=blue,lw=.55)
  a.set_ylabel(label);a.set_ylim(-28,28);a.set_yticks([-20,0,20]);a.set_xlim(-10,95);a.set_xticks(np.arange(-10,96,10));a.set_xticklabels([]);a.grid(alpha=.16)
  for dt,txt in [(27.53,'P   +27.5 s'),(48.3,'S   +48.3 s')]:
   a.plot(dt,1.025,marker='v',ms=5,transform=a.get_xaxis_transform(),clip_on=False,color=red)
   if i==0:a.text(dt,1.13,txt,transform=a.get_xaxis_transform(),ha='center',color=red,weight='bold')
  data[c]=x[m];data[c+'t']=t[m]
  f,u,s=spectrogram(x[(t>=-12.001)&(t<96.999)],fs,window='hann',nperseg=80,noverlap=76,nfft=160);u-=12;j=(u>=-10)&(u<=95);k=(f>=1)&(f<=15);spec.append(s[k][:,j])
  for buf,win in [(F,(27,72)),(N,(-240,-15))]:
   xx=x[(t>=win[0])&(t<win[1])];ff,d=welch(xx,fs,nperseg=160,noverlap=120,nfft=320);buf.append(d)
 a=fig.add_axes([.078,.249,.85,.169]);db=10*np.log10(np.sum(spec,0));im=a.pcolormesh(u[j],f[k],db,cmap='inferno',vmin=-12,vmax=20,shading='nearest');a.set_xlim(-10,95);a.set_ylim(1,15);a.set_ylabel('Hz');a.set_xticks(np.arange(-10,96,10));a.set_xlabel('Seconds after impact');a.text(.015,.89,'Three-component power',color='white',transform=a.transAxes,weight='bold')
 cb=fig.colorbar(im,cax=fig.add_axes([.938,.249,.011,.169]));cb.ax.tick_params(labelsize=8)
 a=fig.add_axes([.078,.061,.85,.113]);F=np.sum(F,axis=0);N=np.sum(N,axis=0);a.plot(ff,10*np.log10(F),color=teal,lw=1.7,label='Arrival interval  +27 to +72 s');a.plot(ff,10*np.log10(N),color='#8293a3',lw=1.5,label='Background  −240 to −15 s');a.set_xlim(1,15);a.set_ylim(-12,32);a.set_ylabel('PSD (dB)');a.legend(loc='upper right',ncol=2,fontsize=9,frameon=False);a.set_xlabel('Frequency (Hz)');a.grid(alpha=.22)
 fig.text(.926,.194,'Both power scales use dB re 1 (nm/s)²/Hz',color=mut,ha='right',size=9)
 for l,h in [(1,2),(2,4),(4,6),(6,8),(8,10),(10,12),(12,15)]:
  sel=(ff>=l)&(ff<h);print(l,h,round(10*np.log10(F[sel].sum()/N[sel].sum()),2))
 np.savez_compressed('Swissair-LMN.npz',**data,frequency=ff,arrival_psd=F,background_psd=N,spec_db=db,spec_t=u[j],spec_f=f[k]);save(fig,'Swissair-LMN')
if __name__=='__main__':run()
