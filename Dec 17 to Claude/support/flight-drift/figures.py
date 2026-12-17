"""Word-ready Journal of Navigation graphics. Captions are supplied separately."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from photo import ROOT
OUT=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
OUT.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'mathtext.fontset':'stix','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'font.size':10,'legend.frameon':False,'xtick.major.width':.65,'ytick.major.width':.65,'savefig.dpi':450})
grey='#767676';blue='#174c68';names=['df-large-radar','df-large-csl'];cur=np.load('direct-impact-curves.npz')
def base():return plt.subplots(1,2,figsize=(7.05,2.79),sharex=True,sharey=True,layout=None)
def decorate(fig,axs,labels,items):
    for i,ax in enumerate(axs):
        ax.set_xlabel('Impact latitude (°S)');ax.set_xlim(26,40.5)
        ax.set_xticks([26,28,30,32,34,36,38,40]);ax.text(.025,.94,'(a)' if i==0 else '(b)',transform=ax.transAxes,va='top',fontsize=12)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.set_ylim(bottom=0)
    axs[0].set_ylabel('Probability density (degree$^{-1}$)')
    fig.subplots_adjust(left=.096,right=.99,bottom=.295,top=.975,wspace=.1)
    fig.legend(items,labels,loc='lower center',ncol=2,bbox_to_anchor=(.52,-.006),handlelength=2.5,columnspacing=2.)
def write_lat(names=names, filename="MH370-NPP-conditional-impact.png"):
    fig,axs=base(); lines=[]
    for ax,stage in zip(axs,['flight','drift']):
        for j,name in enumerate(names):
            key=name+'|D7|'+stage
            l,=ax.plot(cur['latitude'],cur[key],color=[grey,blue][j],ls=['--','-'][j],lw=[1.45,1.8][j])
            if ax is axs[0]:lines.append(l)
    decorate(fig,axs,['NPP omitted','NPP light assigned to MH370'],lines)
    fig.savefig(OUT/filename);plt.close(fig)
def photo_plot():
    fig,axs=base();lines=[];bins=np.arange(-20,65.001,.1)
    for ax,D in zip(axs,['D7','D10']):
        z=np.load(ROOT/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
        for j,key in enumerate(['off','on']):
            a=np.load('df-'+D+'-photo-'+key+'.npy');x=-z['latitude_deg'][a[:,0].astype(int)]
            h=np.histogram(x,bins,weights=a[:,1])[0]
            l,=ax.plot((bins[:-1]+bins[1:])/2,gaussian_filter1d(h,4)/.1,color=[grey,blue][j],ls=['--','-'][j],lw=[1.45,1.8][j])
            if ax is axs[0]:lines.append(l)
    decorate(fig,axs,['Photo omitted','Photographed panel assigned to flaperon'],lines)
    fig.savefig(OUT/'MH370-flaperon-photo-drift.png');plt.close(fig)
def maps_plot():
    data=np.load('direct-impact-maps.npz')
    ey,ex=data['lat'],data['lon'];yy=(ey[:-1]+ey[1:])/2;xx=(ex[:-1]+ex[1:])/2
    fig,axs=plt.subplots(1,2,figsize=(7.05,4.10),sharey=True)
    for i,stage in enumerate(['flight','drift']):
        ax=axs[i]
        for j,name in enumerate(names):
            h=gaussian_filter(data[name+'|D7|'+stage],(2,2));d=h/np.cos(np.radians(yy))[:,None]
            order=np.argsort(d.ravel())[::-1];acc=np.cumsum(h.ravel()[order]);thr=d.ravel()[order][np.searchsorted(acc,.9*acc[-1])]
            ax.contour(xx,-yy,d,levels=[thr],colors=[grey,blue][j:j+1],linestyles=['--','-'][j],linewidths=[1.3,1.6][j])
        ax.scatter(100.28,33,marker='+',s=65,lw=1,color='black')
        ax.set_xlim(85,103);ax.set_ylim(40.9,27);ax.set_aspect(1/.83)
        ax.set_xticks([86,90,94,98,102]);ax.set_xlabel('Longitude (°E)')
        ax.text(.04,.95,'(a)' if not i else '(b)',transform=ax.transAxes,va='top',fontsize=12)
    axs[0].set_ylabel('Latitude (°S)')
    fig.legend([Line2D([0],[0],ls='--',color=grey),Line2D([0],[0],color=blue),Line2D([0],[0],ls='none',marker='+',color='k')],['NPP omitted, 90%','NPP assigned, 90%','Lyne source'],loc='lower center',ncol=3)
    fig.subplots_adjust(left=.086,right=.986,bottom=.14,top=.99,wspace=.09)
    fig.savefig(OUT/'MH370-NPP-impact-contours.png');plt.close(fig)
if __name__=='__main__':
    if not (OUT/"MH370-flaperon-photo-drift.png").exists(): photo_plot()
    if not (OUT/'MH370-NPP-conditional-impact.png').exists(): write_lat()
    write_lat(['waypoints-large-radar','waypoints-large-csl'],'MH370-NPP-waypoint-impact.png')
    if not (OUT/'MH370-NPP-impact-contours.png').exists(): maps_plot()
