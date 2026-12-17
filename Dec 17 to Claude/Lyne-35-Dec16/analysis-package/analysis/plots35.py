from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import LogNorm
from scipy.ndimage import gaussian_filter
import numpy as np,pandas as pd,json
from scipy.spatial import ConvexHull
out=Path('expanded');figs=out/'figures';figs.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'mathtext.fontset':'stix','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'font.size':10,'legend.frameon':False,'savefig.dpi':400})
navy='#154d69';grey='#656665';rust='#ac4617'
g=pd.read_csv(out/'release-ranking.csv')
fig,axs=plt.subplots(1,2,figsize=(7.05,3.98),sharey=True)
for j,ax in enumerate(axs):
 ax.set(xlim=(85,109.5),ylim=(42.5,18.5),xticks=[86,91,96,101,106],yticks=[20,25,30,35,40],xlabel='Longitude (°E)')
 ax.set_aspect(1/.85)
 ax.set_title(['(a)  35 items and Australian non-finds','(b)  Also assigning the photo'][j],fontsize=10.1)
 for df,ls in [(g,'-'),(g[g.grid=='original'],'--')]:
  xy=df[['lon','lat']].to_numpy();iv=ConvexHull(xy).vertices;p=xy[np.r_[iv,iv[0]]];ax.plot(p[:,0],-p[:,1],lw=.7,ls=ls,color='#828d94',zorder=0)
 col=g[['AU_vs_peak','AU_photo_vs_peak'][j]];ok=col.notna()
 ax.scatter(g.lon[~ok],-g.lat[~ok],marker='x',s=9,lw=.6,color='#a3a3a3')
 sc=ax.scatter(g.lon[ok],-g.lat[ok],c=col[ok],s=15,cmap='viridis_r',norm=LogNorm(.0001,1,clip=True),edgecolors='white',linewidths=.28)
 ax.scatter(100.28,33,facecolors='none',edgecolors=rust,s=106,lw=1.2,zorder=5)
 ax.annotate('Lyne',xy=(100.86,33.45),xytext=(103.4,36.7),color=rust,fontsize=10,arrowprops=dict(arrowstyle='-',color=rust,lw=.85,shrinkA=0,shrinkB=2))
axs[0].set_ylabel('Latitude (°S)')
fig.subplots_adjust(left=.078,right=.994,bottom=.277,top=.926,wspace=.07)
bar=fig.colorbar(sc,cax=fig.add_axes([.244,.112,.55,.023]),orientation='horizontal',ticks=[.0001,.001,.01,.1,1])
bar.ax.set_xticklabels(['≤0.01%','0.1%','1%','10%','100%']);bar.ax.tick_params(labelsize=8.5,pad=2);bar.set_label('Likelihood relative to the best release in each panel',fontsize=9.5,labelpad=2)
fig.savefig(figs/'MH370-Lyne-drift35.png');plt.close(fig)
maps=np.load(out/'impact-maps.npz');x=maps['lon'];y=maps['lat'];x=(x[1:]+x[:-1])/2;y=(y[1:]+y[:-1])/2
features=[]
def contours(case,stage,prob=.99):
 h=gaussian_filter(maps[case+'|D7|'+stage],3);den=h/np.cos(np.radians(y))[:,None];ids=np.argsort(den.ravel())[::-1];cs=np.cumsum(h.ravel()[ids]);threshold=den.ravel()[ids[np.searchsorted(cs,cs[-1]*prob)]]
 return den,threshold
fig,axs=plt.subplots(1,2,figsize=(7.05,3.35),sharey=True)
for j,(ax,case) in enumerate(zip(axs,['df','df-large-radar'])):
 ax.set(xlim=(89,104),ylim=(40,28),xticks=[90,93,96,99,102],yticks=[28,30,32,34,36,38,40],xlabel='Longitude (°E)')
 ax.set_aspect(1/.83);ax.set_title(['(a)  November archive','(b)  Revised radar, four seeds'][j],fontsize=10.5)
 for stage,co,ls in [('drift',grey,'--'),('photo25d20',navy,'-')]:
  den,th=contours(case,stage)
  if stage.startswith('photo'):ax.contourf(x,-y,den,levels=[th,den.max()+1],colors=['#dfedf2'])
  ax.contour(x,-y,den,levels=[th],colors=[co],linestyles=[ls],linewidths=[1.12])
 ax.scatter(100.28,33,marker='*',s=83,facecolor=rust,edgecolors='white',linewidths=.5,zorder=5)
axs[0].set_ylabel('Latitude (°S)')
fig.subplots_adjust(left=.08,right=.99,top=.915,bottom=.235,wspace=.08)
fig.legend([Line2D([],[],ls='--',color=grey),Line2D([],[],color=navy),Line2D([],[],ls='',marker='*',markersize=9,color=rust)],['Flight and drift','Flight, drift and photo','Lyne site'],loc='lower center',ncol=3,bbox_to_anchor=(.52,-.009),fontsize=9.6)
fig.savefig(figs/'MH370-Lyne-impact99.png');plt.close(fig)
for case in ['df','wp','df-large-radar','df-large-csl','waypoints-large-radar','waypoints-large-csl']:
 for stage in ['flight','drift','photo25d20']:
  fig,ax=plt.subplots()
  for prob in [.9,.95,.99]:
   den,th=contours(case,stage,prob);cn=ax.contour(x,y,den,levels=[th])
   lines=[s.round(6).tolist() for s in cn.allsegs[0] if len(s)>1]
   features.append(dict(type='Feature',properties=dict(case=case,stage=stage,D='D7',probability=prob,sd_deg=.3),geometry=dict(type='MultiLineString',coordinates=lines)))
  plt.close(fig)
features.append(dict(type='Feature',properties=dict(name='Lyne site'),geometry=dict(type='Point',coordinates=[100.28,-33.])))
(out/'contours.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),separators=(',',':')))
cur=np.load(out/'impact-curves.npz')
def plot(name,pairs,titles,legend):
 fig,axs=plt.subplots(1,2,figsize=(7.05,2.8),sharex=True,sharey=True)
 for ax,pair,title in zip(axs,pairs,titles):
  for i,key in enumerate(pair):ax.plot(cur['latitude'],cur[key],ls=['--','-'][i],color=[grey,navy][i],lw=[1.4,1.7][i])
  ax.set(xlim=(26,40.5),xticks=np.arange(26,41,2),xlabel='Impact latitude (°S)');ax.set_ylim(0,1.075*max(cur[k].max() for pair0 in pairs for k in pair0));ax.set_title(title,fontsize=10.3)
 axs[0].set_ylabel('Probability density (degree$^{-1}$)')
 fig.subplots_adjust(left=.097,right=.99,bottom=.275,top=.9,wspace=.1)
 fig.legend(axs[0].lines,legend,loc='lower center',ncol=2,bbox_to_anchor=(.52,-.012),fontsize=9.6)
 fig.savefig(figs/name);plt.close(fig)
for fam,name in [('df','conditional'),('waypoints','waypoint')]:
 plot('MH370-NPP-'+name+'-impact.png',[[fam+'-large-'+hyp+'|D7|'+s for hyp in ['radar','csl']] for s in ['flight','drift']],['(a)  Flight and satellite data','(b)  Adding 35-item drift'],['NPP omitted','NPP light assigned to MH370'])
legend=['Photo omitted','Photographed panel assigned to flaperon']
plot('MH370-flaperon-photo-drift.png',[['df|'+d+'|'+s for s in ['drift_common','photo25d20']] for d in ['D7','D10']],['(a)  Timing only','(b)  Timing and frequency'],legend)
plot('MH370-joint-NPP-and-photo.png',[['df-large-'+h+'|D7|'+s for s in ['drift_common','photo25d20']] for h in ['radar','csl']],['(a)  NPP omitted','(b)  NPP assigned to MH370'],legend)
