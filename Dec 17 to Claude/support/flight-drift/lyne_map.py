"""Source coverage and area-corrected credible contours for the nominal Lyne site."""
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd, numpy as np
from pathlib import Path
from photo import ROOT,src,tabfile,distance_to_hole
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import ConvexHull
from matplotlib.colors import Normalize
from matplotlib.ticker import MultipleLocator
OUT=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
OUT.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'font.size':9.5,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,'legend.frameon':False,'savefig.dpi':450})
g=pd.read_csv(tabfile).drop_duplicates('node');smoke=pd.read_csv(src/'out/drift_augmented_smoke_results.csv');new=pd.read_csv(src/'out/drift_augmented_design_B_nodes.csv')
z=np.load(ROOT/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
xx=np.arange(50,150.01,.1); yy=np.arange(-70.,-.01,.1)
xc=(xx[1:]+xx[:-1])/2;yc=(yy[1:]+yy[:-1])/2
lat=z['latitude_deg'].astype(float);lon=z['longitude_deg'].astype(float)
records=[]; surfaces={}
for model in ['flight','drift','drift and photo']:
 if model=='flight':
  l=z['log_weight_D7'].astype(float);w=np.exp(l-np.nanmax(l));w/=w.sum();ix=np.arange(len(w))
 else:
  a=np.load('df-D7-photo-'+('off' if model=='drift' else 'on')+'.npy');ix=a[:,0].astype(int);w=a[:,1]
 h=np.histogram2d(lat[ix],lon[ix],[yy,xx],weights=w)[0]
 assert h.sum()>.99999,(model,h.sum())
 for sigma in [.2,.3,.5]:
  # Angular smoothing is specified in grid coordinates and area correction is applied before ranking.
  m=gaussian_filter(h,sigma/.1)
  d=m/np.cos(np.deg2rad(yc))[:,None]
  single=float(RegularGridInterpolator((yc,xc),d)([[-33.,100.28]])[0])
  rank=m[d>=single].sum()/m.sum()
  order=np.argsort(d.ravel())[::-1];acc=np.cumsum(m.ravel()[order])
  thresholds={q:d.ravel()[order[np.searchsorted(acc,q*acc[-1])]] for q in (.9,.95,.99,.999)}
  records.append(dict(treatment=model,sd_deg=sigma,mass_at_higher_density=rank,in_99=rank<=.99,number_within_50NM=np.sum(distance_to_hole(lat[ix],lon[ix])<=50),mass_within_50NM=w[distance_to_hole(lat[ix],lon[ix])<=50].sum()))
  if sigma==.3:surfaces[model]=(d,thresholds)
pd.DataFrame(records).to_csv('lyne-credible-regions.csv',index=False)
fig,axes=plt.subplots(1,2,figsize=(7.05,3.72),sharey=True)
for i,ax in enumerate(axes):
 ax.set_xlim(90,103.8);ax.set_ylim(39.7,28.5);ax.set_xlabel('Longitude (°E)');ax.xaxis.set_major_locator(MultipleLocator(3));ax.yaxis.set_major_locator(MultipleLocator(2))
 ax.set_aspect(1/.83);ax.text(.03,.96,['(a)','(b)'][i],transform=ax.transAxes,va='top',fontsize=12)
axes[0].set_ylabel('Latitude (°S)')
def hull(ax,df,a,b,**kwargs):
 xy=df[[a,b]].drop_duplicates().to_numpy();iv=ConvexHull(xy).vertices;sel=xy[np.r_[iv,iv[0]]];return ax.plot(sel[:,0],-sel[:,1],**kwargs)[0]
ax=axes[0];old=g.rename(columns={'lon':'longitude','lat':'latitude'});extra=new.rename(columns={'lon':'longitude','lat':'latitude'})
p1=hull(ax,old,'longitude','latitude',color='#777777',linestyle='--',linewidth=1.1)
p2=hull(ax,pd.concat([old,extra]),'longitude','latitude',color='#1c4c6a',linewidth=1.25)
q=ax.scatter(smoke.lon_deg,-smoke.lat_deg,c=smoke.ln_l,s=14,cmap='viridis',vmin=-138,vmax=-129,linewidths=.24,edgecolors='white',zorder=3)
for ax in axes:
 ax.scatter(100.28,33,marker='*',s=62,facecolor='white',edgecolor='black',linewidth=.8,zorder=5)
h=axes[1]
hs=[]
for mdl,col,ls in [('flight','#777777',':'),('drift','#212121','--'),('drift and photo','#1c4c6a','-')]:
 d,th=surfaces[mdl];h.contour(xc,-yc,d,levels=[th[.99]],colors=[col],linestyles=ls,linewidths=1.1);hs.append(Line2D([],[],color=col,ls=ls))
fig.subplots_adjust(bottom=.36,top=.98,wspace=.09,left=.087,right=.985)
ax=axes[0];cax=fig.add_axes([.114,.175,.336,.018]);bar=fig.colorbar(q,cax=cax,orientation='horizontal',extend='both',ticks=[-138,-135,-132,-129]);bar.ax.tick_params(labelsize=8,pad=1);bar.set_label('Nine finds and Australian non-finds, ln likelihood',fontsize=9,labelpad=1)
fig.legend([p1,p2],['Original grid','Extended grid'],loc='lower center',ncol=2,bbox_to_anchor=(.282,.005),fontsize=9,columnspacing=1,handlelength=1.7)
star=Line2D([],[],ls='',marker='*',markeredgecolor='black',markerfacecolor='white',markersize=8)
fig.legend([*hs,star],['Flight','Flight + drift','Flight + drift + photo','Lyne source'],loc='center',bbox_to_anchor=(.742,.135),fontsize=9,ncol=2,handlelength=1.6,columnspacing=.9)
fig.savefig(OUT/'MH370-Lyne-source-and-impact.png');plt.close(fig)
