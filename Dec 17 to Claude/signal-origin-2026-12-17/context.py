from probe import *
from swiss import *
from scipy.signal import find_peaks
from scipy.ndimage import uniform_filter1d
def page(title,sub,n,height):
 fig,axes=plt.subplots(n,1,figsize=(13,height))
 fig.subplots_adjust(left=.09,right=.935,top=1-1.48/height,bottom=.88/height,hspace=.63)
 fig.text(.075,1-.43/height,title,size=20,color=ink,weight='bold');fig.text(.075,1-.78/height,sub,size=11,color=mut)
 return fig,axes
def pointer(ax,x=0):
 ax.plot(x,1.02,marker='v',ms=6,color=red,transform=ax.get_xaxis_transform(),clip_on=False)
def style(ax,title,y,lim):
 ax.set_title(title,loc='left',fontsize=11,color=ink,pad=9,weight='bold');ax.set_xlim(*lim);ax.set_ylabel(y);ax.grid(axis='y',alpha=.17)
fig,ax=page('Diego Garcia    /    Can the hydrophones confirm the burst?', '8 March 2014 UTC     •     The two clocks share one axis. Zero is H2’s predicted arrival at the southern hydrophones.',4,10.)
pp=np.load(H/'hydro-noise-30nov/inputs/october-h08s/series.npz')
x,y,e,res,gm,shot=[pp['d/'+k] for k in ('tg','p','e','res','gm','ts')]
lim=(-48,56)
ax[0].plot(x-t,y,lw=.65,color=blue);style(ax[0],'H08S   •   Published pressure trace with recurring survey pulses','Pa',lim);pointer(ax[0])
for c in shot[abs(shot-t)<60]:ax[0].plot(c-t,0.97,'|',transform=ax[0].get_xaxis_transform(),color='#ce9952',ms=7)
m=(np.min(abs(x[:,None]-shot),1)>1.5);bg=e[m];z=(np.maximum(res,0)-np.median(bg))/(1.4826*np.median(abs(bg-np.median(bg))));pk=find_peaks(np.where(gm,z,-np.inf),height=3,distance=120)[0]
print('residual peaks',len(pk),[(round(x[i],3),round(z[i],2)) for i in pk if abs(x[i]-t)<40])
ax[1].plot(x-t,np.where(gm,z,np.nan),color=teal,lw=1);ax[1].axhline(3,alpha=.55,lw=.85,ls='--',color=mut)
ax[1].set_ylim(-2,max(5,z[gm&(abs(x-t)<58)].max()+.4));style(ax[1],'H08S   •   Residual after template subtraction and cadence screening','Robust score',lim);pointer(ax[1])
for k in pk[abs(x[pk]-t)<50]:ax[1].plot(x[k]-t,z[k],'o',ms=4,color=red)
dg=np.load('dg.npz');ts=dg['t'];V=dg['v'];c=geo(72.4525,-7.4121)[1];sel=abs(ts-t)<65
ax[2].plot(ts[sel]-t,V[2,sel],lw=.72,color=teal);style(ax[2],'II.DGAR   •   Vertical ground velocity at 2–6 Hz, predicted at +16.5 s','nm/s',lim);pointer(ax[2],c-t)
k=np.load('dg10.npz');f,u,s=spectrogram(k['v'],40,nperseg=80,noverlap=76,window='hann');u+=k['t'][0];o=(f>=1)&(f<=15);ref=np.median(s[o][:,(abs(u-4142)>20)&(abs(u-4142)<150)],axis=1)
im=ax[3].pcolormesh(u-t,f[o],10*np.log10(s[o]/ref[:,None]),vmin=-6,vmax=24,shading='nearest',cmap='inferno');style(ax[3],'II.DGAR   •   Second seismometer, vertical power relative to local background (dB)','Hz',lim);ax[3].set_ylim(1,15);pointer(ax[3],c-t)
cb=fig.colorbar(im,cax=fig.add_axes([.948,.088,.009,ax[3].get_position().height]));cb.ax.tick_params(labelsize=8)
for a0 in ax:a0.set_xticks(np.arange(-40,51,10))
ax[3].set_xlabel('Seconds from 01:08:37.84 UTC');fig.text(.08,.018,'Triangles mark predictions. Gold ticks are picked pulses. Grey dashed line marks the residual screen. Gaps show excluded data.',size=9.8,color=mut)
save(fig,'Diego-crosscheck')
fig,ax=page('Perth Canyon    /    The 10.8 Hz feature in context','8 March 2014 UTC    •    Full recorder files around both selections. The triangles mark the selected 10-second cell centres.',3,8.8)
for i,(sid,txt) in enumerate([(3315,'H1   •   00:46:46 UTC, logger 3315'),(3376,'H2   •   00:53:28 UTC, logger 3376')]):
 d=np.load(str(sid)+'.npz');f=d['f'];u=d['t'];y=d['db'];o=(f>=7)&(f<=16)
 im=ax[i].pcolormesh(u,f[o],y[o],vmin=65,vmax=105,cmap='inferno',shading='nearest');style(ax[i],txt,'Hz',(u.min(),u.max()));pointer(ax[i]);ax[i].set_ylim(7,16);ax[i].set_yticks([8,10,12,14,16]);pos=ax[i].get_position();cb=fig.colorbar(im,cax=fig.add_axes([.947,pos.y0,.01,pos.height]));cb.ax.tick_params(labelsize=8)
 for n in range(1,7):
  m=(abs(f-10.8*n)<.25);l=(abs(f-10.8*n)>.35)&(abs(f-10.8*n)<.85)
  print(sid,n,'median band-vs-shoulder dB',round(float(np.median(10*np.log10(np.mean(10**(y[m]/10),0)/np.mean(10**(y[l]/10),0)))),2))
 mid=np.argmin(abs(u));ax[2].plot(f,y[:,mid],lw=1.25,color=[teal,blue][i],label='H'+str(i+1))
ax[2].set_ylim(45,110);style(ax[2],'Power spectrum of each selected 10-second cell','PSD (dB)',(3.5,18));ax[2].set_xlabel('Frequency (Hz)');ax[2].legend(loc='upper right',ncol=2,frameon=False);ax[2].axvspan(10.55,11.05,color='#edb343',alpha=.24)
fig.text(.079,.02,'Top axes show seconds from each listed time. All power scales use dB re 1 µPa²/Hz. Gold shading marks the band removed in the sensitivity test.',fontsize=9.5,color=mut);save(fig,'Perth-context')
fig,ax=page('H1    /    How local was the Mauritius signal?','Vertical motion at 2.82–7.08 Hz    •    One-second RMS relative to each station’s own median during the earlier baseline.',3,8.4)
data=np.load('envelopes.npz')
for i,names in enumerate([['COCO'],['OLIV'],['COLR','DARY','FORE','NPRK']]):
 for nm,col in zip(names,[teal,blue,'#b36039','#756898']):
  q=data[nm];db=20*np.log10(q/np.median(q[:270]));ax[i].plot(np.arange(-300,300)+.5,db,lw=1,color=col,label=nm)
 ax[i].set_ylim(-16,42);style(ax[i],['Cocos   •   00:52:30 UTC','Mauritius, OLIV   •   01:02:50 UTC','Four other Mauritius stations   •   01:02:50 UTC'][i],'dB',(-90,180));pointer(ax[i]);ax[i].axvspan(0,30,alpha=.12,color='#e6a830')
ax[2].legend(loc='upper right',ncol=4,frameon=False);ax[2].set_xlabel('Seconds from the listed UTC time');fig.text(.085,.022,'Gold shading marks each selected interval. The four lower traces use the same clock as OLIV. Station sensitivity and local ground conditions vary.',color=mut,size=9.5);save(fig,'H1-context')
