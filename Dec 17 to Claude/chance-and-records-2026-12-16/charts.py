"""Receiver records on native sampling grids. All clocks on 8 March 2014 UTC."""
from pathlib import Path
import sys,numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
B=Path(__file__).resolve().parent;H=B.parent;sys.path.insert(0,str(H/'hydro-event-atlas'))
import receivers as r
r.span=30
mpl.rcParams.update({'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#acbcc3','axes.labelcolor':'#344960','xtick.color':'#344960','ytick.color':'#344960','axes.linewidth':.7,'font.size':10,'axes.unicode_minus':True})
ink='#102e44';mut='#476072';accent='#05746e';sea='#095580';red='#b34627'
sets=[ [('H01W','Cape Leeuwin',2675),('PerthCanyon','Perth Canyon',2806.455620765686),('COCO','Cocos Islands',3150),('OLIV','Mauritius',3770)],
[('H01W','Cape Leeuwin',3065),('PerthCanyon','Perth Canyon',3208.3539526462555),('SSEIR','Southeast Indian Ridge',2735),('Portland','Portland',4555.302844285965),('AIS','Amsterdam Island',2220),('DGAR','Diego Garcia',4130)] ]
def utc(t):
 s=int(t);return f'{s//3600:02d}:{s//60%60:02d}:{t%60:06.3f}'.rstrip('0').rstrip('.')
def hydro(st,at):
 p,S,pt,sp=r.recv(st,at);assert len(S)==1
 ts,f,z=S[0];z=z.copy();mask=np.zeros(len(ts),bool)
 if st in ['H01W','SSEIR']:
  name='H01W2' if st=='H01W' else st
  a=np.load(H/'hydro-grid-recheck/appendix-grid-masks.npz')
  for k in range(1,5):
   key=f'{name}_{k}';q=np.load(H/f'hydro-noise-30nov/results/{name}_strip{k}.npz')
   mask|=np.isin(ts,a[key+'_t'][a[key]|q['catalog_mask']|q['train_mask']])
  z[:,mask]=np.nan
 if p:
  assert len(p)==1 and p[0][2] is None
  t,y,_=p[0];unit='Pa'
 else:
  k=(f>=3.55)&(f<=17.8);y=10*np.log10(np.sum(10**(z[k]/10),0)*abs(np.median(np.diff(f))));t=ts;unit='dB re 1 µPa'
 return t-at,y,ts-at,f,z,pt,sp,unit
def make(h,rows):
 n=len(rows);height=2.31*n+1.73
 fig=plt.figure(figsize=(13.7,height),facecolor='white')
 fig.text(.061,1-.27/height,'MH370     /     08 MARCH 2014     •     UTC                                     RECEIVER RECORDS     /     0'+str(h),color=accent,size=10,weight='bold')
 fig.text(.061,1-.62/height,['H1    Cocos and Mauritius','H2    Amsterdam and Diego Garcia'][h-1],size=21,color=ink,weight='bold')
 fig.text(.061,1-.88/height,'Seconds from the listed time at each site.  Zero marks the acoustic cell centre or the start of the seismic window.',size=11,color=mut)
 for i,(st,name,at) in enumerate(rows):
  base=height-1.02-2.31*i
  y0=(base-1.86)/height;ht=1.30/height
  a=fig.add_axes([.072,y0,.386,ht]);b=fig.add_axes([.528,y0,.373,ht]);cb=fig.add_axes([.912,y0,.009,ht])
  seismic=st in ['COCO','OLIV','AIS','DGAR']
  if seismic:
   d=np.load(B/f'{st}.npz');t,y,ts,f,z=[d[k] for k in ['t','Z','ts','f','db']]
   unit='nm/s';desc={'COCO':'II.COCO.10','OLIV':'3E.OLIV','AIS':'G.AIS.00','DGAR':'II.DGAR.00'}[st]
   pt=desc+'   ·   vertical velocity, '+('2–6 Hz' if st=='DGAR' else '2.82–7.08 Hz')
   sp='Vertical velocity    /    dB re 1 (nm/s)²/Hz';vmin,vmax=5,60
  else:
   t,y,ts,f,z,pt,sp,unit=hydro(st,at)
   if st=='H01W':pt='H01W   ·   pressure traced from Kadri (2024)'
   elif st=='SSEIR':pt='Royer   ·   3.55–17.8 Hz level only, no waveform'
   else:pt=pt.replace(', ','   ·   pressure, ')
   sp=('Royer display' if st in ['H01W','SSEIR'] else 'IMOS pressure')+'    /    dB re 1 µPa²/Hz';vmin,vmax=65,105
   np.savez_compressed(B/f'H{h}-{st}.npz',t=t,y=y,ts=ts,f=f,db=z)
  inventory.append([h,st,utc(at),at,pt,unit,sp,len(t),len(ts),int(np.isfinite(z).any(0).sum()),np.nanmax(abs(y))])
  fig.text(.072,(base-.20)/height,name,color=ink,weight='bold',size=13)
  fig.text(.458,(base-.20)/height,utc(at)+' UTC',color=ink,ha='right',size=11,weight='bold')
  fig.text(.072,(base-.43)/height,pt,size=10,color=mut)
  fig.text(.528,(base-.43)/height,sp,size=10,color=mut)
  if st=='SSEIR':a.plot(t,y,'o-',color=sea,lw=1.45,ms=3)
  else:
   a.plot(t,y,color=accent if seismic else sea,lw=.52 if len(t)>3000 else .73)
   top=1.07*np.max(abs(y));a.set_ylim(-top,top)
  a.set_ylabel(unit);a.set_axisbelow(True);a.grid(axis='both',alpha=.46,color='#c4d3d9',lw=.62);a.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5))
  b.set_facecolor('#e2e9ed');img=b.pcolormesh(ts,f,z,cmap='inferno',vmin=vmin,vmax=vmax,shading='nearest',rasterized=True)
  b.set_ylabel('Hz');b.set_ylim((1,8) if seismic else (2,25));b.set_yticks([2,4,6,8] if seismic else [5,10,15,20,25])
  cbar=fig.colorbar(img,cax=cb,ticks=[10,25,40,55] if seismic else [65,75,85,95,105]);cbar.outline.set_visible(False);cb.tick_params(labelsize=8,length=2)
  for axis in (a,b):
   axis.tick_params(labelsize=9,pad=3,length=2);axis.set_xlim(-30,30);axis.set_xticks(np.arange(-30,31,10))
   axis.plot(0,1.03,marker='v',ms=5,color=red,transform=axis.get_xaxis_transform(),clip_on=False)
   axis.get_xticklabels()[3].set_color(red);axis.get_xticklabels()[3].set_weight('bold')
  if i<n-1:fig.add_artist(plt.Line2D([.06,.95],[y0-.32/height]*2,transform=fig.transFigure,color='#d6e2e6',lw=.9))
 note='Seismic windows last 30 s.' if h==1 else 'Diego Garcia used a 15 s, three-component detector. Other seismic windows last 30 s.'
 fig.text(.065,.44/height,note+'  Vertical traces show ground motion. Each trace has its own scale.',size=9.5,color=ink)
 fig.text(.065,.21/height,'IMOS uses calibrated recordings. Published traces and spectra retain print resolution. Grey areas mark missing or screened columns.',size=9.5,color=mut)
 fig.savefig(B/f'H{h}-records.png',dpi=185)
 fig.savefig('/private/tmp/mh370-review-h'+str(h)+'.png',dpi=83)
 plt.close(fig)
inventory=[]
for j,rows in enumerate(sets,1):make(j,rows)
pd.DataFrame(inventory,columns=['H','site','UTC','seconds','trace','units','spectrum','samples','columns','usable_columns','max_abs']).to_csv(B/'inventory.csv',index=False)
