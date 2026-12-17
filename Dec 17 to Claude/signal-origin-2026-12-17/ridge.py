from probe import *
from swiss import *
for i in range(1,5):
 q=np.load(H/f'hydro-noise-30nov/results/SSEIR_strip{i}.npz');u=q['shot_t']
 if np.min(abs(q['t']-2735))<1:break
x=q['t'];prev=u[(u>=2535)&(u<=2715)]
slope,intercept=np.polyfit(np.arange(len(prev)),prev,1);pred=intercept+slope*np.arange(len(prev)+10)
v=r.strip['SSEIR',i];f=v['f'];y=v['db'];l=(f>=3.55)&(f<=17.8);h=(f>=20)&(f<=50)
print('shots',len(prev),'period',slope,'rms',np.std(prev-pred[:len(prev)]),'future',pred[len(prev):][:5])
p=10*np.log10(np.mean(10**(y[l]/10),axis=0));high=np.mean(y[h],axis=0)
print('observed',[(round(x[k],2),round(p[k],2),round(high[k],2),bool(q['train_mask'][k])) for k in np.where(abs(x-2735)<7)[0]])
print('nominal',x[abs(x-2714.7)<.8],q['train_mask'][abs(x-2714.7)<.8])
fig,ax=plt.subplots(3,1,figsize=(13,7.8),sharex=True);fig.subplots_adjust(left=.079,right=.93,top=.805,bottom=.15,hspace=.48)
fig.text(.072,.934,'Southeast Indian Ridge    /    What precedes the peak?',weight='bold',size=20,color=ink)
fig.text(.072,.88,'Royer’s published spectrogram   •   8 March 2014 UTC   •   The selected cell centre is 00:45:35, at zero.',color=mut,size=11)
for a0,title in zip(ax,['Printed spectral density (dB re 1 µPa²/Hz)','3.55–17.8 Hz   •   Mean spectral density in linear power, shown in dB','20–50 Hz   •   Mean printed level in dB']):
 a0.set_xlim(-115,43);a0.set_title(title,weight='bold',size=10.5,loc='left',color=ink);a0.plot(0,1.04,'v',color=red,transform=a0.get_xaxis_transform(),clip_on=False)
 a0.plot(-20.3,1.04,'v',color=blue,transform=a0.get_xaxis_transform(),clip_on=False)
a0=ax[0];m=(x>=2617)&(x<2783);im=a0.pcolormesh(x[m]-2735,f,y[:,m],cmap='inferno',vmin=70,vmax=100,shading='nearest');a0.set_ylim(2,50);a0.set_ylabel('Hz');pos=a0.get_position();fig.colorbar(im,cax=fig.add_axes([.94,pos.y0,.009,pos.height]))
for a0,value in zip(ax[1:],[p,high]):
 a0.plot(x-2735,value,'-',lw=1.15,color=teal);a0.set_ylabel('dB');a0.set_ylim(value[m].min()-.6,value[m].max()+.8)
 for j,time in enumerate(pred):
  if 2619<time<2778:a0.plot(time-2735,.035,'|',ms=9,color=blue if j<len(prev) else '#ca882e',transform=a0.get_xaxis_transform())
ax[2].set_xlabel('Seconds from 00:45:35 UTC')
fig.text(.075,.032,'Blue triangle = forecast, red = selection. Blue ticks fit 18 earlier pulses. Gold ticks extrapolate their cadence. The latter are predictions only.',color=mut,size=9.8)
save(fig,'Ridge-context')
