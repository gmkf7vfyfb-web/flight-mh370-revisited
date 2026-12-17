from records import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
f,r=src[-1];iv=ob.read_inventory(str(r),format='RESP');z=np.load(B/'DGAR.npz')
fig,axes=plt.subplots(3,2,figsize=(13.7,8.1));fig.subplots_adjust(left=.079,right=.904,bottom=.13,top=.83,hspace=.64,wspace=.22)
fig.text(.069,.94,'H2    Diego Garcia   /   Three seismic components',size=20,weight='bold',color='#102e44')
fig.text(.069,.883,'II.DGAR.00    •    8 March 2014    •    Seconds from 01:08:50 UTC    •    Detector window 0 to +15 s',size=12,color='#476072')
out={}
for i,key in enumerate(['Z','1','2']):
 tr=ob.read(str(f)).select(component=key)[0];v=tr.copy().detrend('linear').taper(max_percentage=.05,max_length=30)
 v.remove_response(inventory=iv,output='VEL',pre_filt=(.05,.1,8.,9.),water_level=None,zero_mean=False,taper=False)
 at=4130;fs=20;t0=v.stats.starttime-U0;ic=round((at-t0)*fs)
 ff,tt,sz=spectrogram(v.data[ic-620:ic+620]*1e9,fs=fs,nperseg=40,noverlap=38,window='hann')
 m=(ff>=1)&(ff<=8);tt=tt-31+t0+ic/fs-at
 db=10*np.log10(sz[m]);out[key]=db;out['ts']=tt;out['f']=ff[m]
 if i==0:np.testing.assert_allclose(z['db'],db)
 a,b=axes[i]
 a.plot(z['t'],z[key],lw=.7,color='#05746e');a.set_title('BH'+key+('    Vertical' if i==0 else '    Horizontal '+key),loc='left',weight='bold',color='#102e44')
 a.set_axisbelow(True);a.grid(alpha=.2);a.set_ylabel('nm/s');a.set_ylim(-575,575)
 im=b.pcolormesh(tt,ff[m],db,cmap='inferno',vmin=5,vmax=60,shading='nearest');b.set_title('Velocity spectrum',loc='left',color='#102e44');b.set_ylabel('Hz');b.set_ylim(1,8)
 for ax in [a,b]:
  ax.set_xlim(-30,30);ax.spines[['right','top']].set_visible(False);ax.tick_params(colors='#476072');ax.set_xticks(np.arange(-30,31,10))
  ax.plot(0,1.03,'v',ms=5,color='#b34627',transform=ax.get_xaxis_transform(),clip_on=False)
cb=fig.colorbar(im,cax=fig.add_axes([.918,.24,.012,.50]));cb.set_label('dB re 1 (nm/s)²/Hz')
fig.text(.069,.045,'Ground velocity filtered at 2–6 Hz, with one amplitude scale for all three traces. Spectra use two-second Hann windows.',size=11,color='#476072')
fig.savefig(B/'H2-Diego-Garcia.png',dpi=175);fig.savefig('/private/tmp/mh370-dg-review.png',dpi=75)
np.savez_compressed(B/'DGAR-spectra.npz',**out)
