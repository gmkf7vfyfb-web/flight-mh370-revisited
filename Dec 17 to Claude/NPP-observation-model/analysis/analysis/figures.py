"""Build the latitude PDFs and two-dimensional impact probability contours."""
import argparse,pandas as pd,numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MultipleLocator
from scipy.ndimage import gaussian_filter
parser=argparse.ArgumentParser()
parser.add_argument('score_dir',type=Path)
parser.add_argument('out',type=Path)
a=parser.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'font.size':11,'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.7,'xtick.direction':'out','ytick.direction':'out','savefig.dpi':320,'axes.unicode_minus':False})
design=[('waypoints-tempered-sat-omit','waypoints-tempered-h150420-sat'),('waypoints-large-radar','waypoints-tempered-h150420')]
labels=['SATCOM','SATCOM + revised radar']
cols=['#41464b','#1c6380']
display_limits=[]
for pair in design:
    for key in pair:
        curve=pd.read_csv(a.score_dir/key/'curves.csv')
        for st in ['flight','drift']:
            mass=curve['D7_'+st].cumsum().to_numpy()
            display_limits.extend(curve.latitude_deg_s.to_numpy()[np.searchsorted(mass,mass[-1]*np.array([.0025,.9975]))])
min_lat=min(22,2*np.floor(min(display_limits)/2))
max_lat=max(42,2*np.ceil(max(display_limits)/2))
fig,axs=plt.subplots(2,2,figsize=(7.55,5.05),sharex=True,sharey=True)
for r,(base,light) in enumerate(design):
 for j,stage in enumerate(['flight','drift']):
    ax=axs[r,j]
    for idx,key in enumerate((base,light)):
        c=pd.read_csv(a.score_dir/key/'curves.csv')
        x=c.latitude_deg_s.to_numpy()
        y=c['D7_'+stage].to_numpy()
        if idx and 'D7_'+stage+'_omit_min' in c:
            ax.fill_between(x,c['D7_'+stage+'_omit_min'].to_numpy(),c['D7_'+stage+'_omit_max'].to_numpy(),color=cols[1],alpha=.12,linewidth=0)
        ax.plot(x,y,color=cols[idx],ls='-' if idx else (0,(4,2)),lw=1.6)
    ax.set_xlim(min_lat,max_lat)
    ax.xaxis.set_major_locator(MultipleLocator(4))
    ax.yaxis.set_major_locator(MultipleLocator(.2))
    ax.text(.035,.94,'('+chr(97+r*2+j)+')   '+labels[r],ha='left',va='top',fontsize=9,transform=ax.transAxes)
    if r==0:ax.set_title(['Flight','Flight and debris drift'][j],fontsize=12)
    if r==1:ax.set_xlabel('Impact latitude (°S)')
    if j==0:ax.set_ylabel('Density (per degree)')
highest = max(ax.dataLim.ymax for ax in axs.flat)
axs[0,0].set_ylim(0,highest*1.07)
handles=[Line2D([],[],ls=(0,(4,2)),color=cols[0],lw=1.7),Line2D([],[],color=cols[1],lw=1.7),plt.Rectangle((0,0),1,1,color=cols[1],alpha=.15,lw=0)]
fig.legend(handles,['Pixel omitted','Pixel assigned to MH370','Conditional leave-one-seed-out range'],loc='lower center',frameon=False,ncol=3,fontsize=9,handlelength=2,columnspacing=1.4)
fig.subplots_adjust(left=.09,right=.985,bottom=.17,top=.932,hspace=.20,wspace=.12)
fig.savefig(a.out/'MH370-Suomi-conditional-latitude.png',facecolor='white')
plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(7.55,3.85),sharey=True)
map_bounds=[]
for j,stage in enumerate(['flight','drift']):
 ax=axs[j]
 for idx,key in enumerate(design[1]):
    z=np.load(a.score_dir/key/'maps.npz')
    y=(z['lat_edges'][1:]+z['lat_edges'][:-1])/2
    x=(z['lon_edges'][1:]+z['lon_edges'][:-1])/2
    mass=gaussian_filter(z[stage],3.)
    assert mass.sum()>.995
    density=mass/np.cos(np.radians(y))[:,None]
    order=np.argsort(density.ravel())[::-1]
    cum=np.cumsum(mass.ravel()[order])/mass.sum()
    h=density.ravel()[order]
    for prob, lw in [(.9,.9),(.5,1.8)]:
        level=h[min(np.searchsorted(cum,prob),len(h)-1)]
        if prob==.9:
            iy,ix=np.nonzero(density>=level)
            map_bounds.extend([(x[min(ix)],min(-y[iy])),(x[max(ix)],max(-y[iy]))])
        ax.contour(x,-y,density,levels=[level],colors=[cols[idx]],linestyles=['solid' if idx else 'dashed'],linewidths=lw)
 ax.set_title(['Flight','Flight and debris drift'][j],fontsize=12)
 ax.text(.035,.95,'('+chr(97+j)+')',ha='left',va='top',transform=ax.transAxes)
 ax.set_xlim(82,106);ax.set_ylim(42,26);ax.set_aspect(1/np.cos(np.radians(35.)),adjustable='box')
 ax.xaxis.set_major_locator(MultipleLocator(5));ax.yaxis.set_major_locator(MultipleLocator(4))
 ax.set_xlabel('Longitude (°E)')
 if not j:ax.set_ylabel('Impact latitude (°S)')
bounds=np.array(map_bounds)
for ax in axs:
    ax.set_xlim(min(82,np.floor(bounds[:,0].min()-1)),max(106,np.ceil(bounds[:,0].max()+1)))
    ax.set_ylim(max(42,np.ceil(bounds[:,1].max()+1)),min(26,np.floor(bounds[:,1].min()-1)))
map_handles = [*handles[:2], Line2D([], [], color='0.35', lw=1.8), Line2D([], [], color='0.35', lw=.9)]
fig.legend(map_handles,['Pixel omitted','Pixel assigned to MH370','50% contour','90% contour'],loc='lower center',frameon=False,ncol=4,fontsize=9)
fig.subplots_adjust(left=.075,right=.985,bottom=.17,top=.92,wspace=.15)
fig.savefig(a.out/'MH370-Suomi-conditional-impact-map.png',facecolor='white')
plt.close(fig)
