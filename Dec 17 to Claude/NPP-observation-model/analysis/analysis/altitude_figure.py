"""Spatial footprint of the published optical location with FL150–420 unknown."""
from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.special import ndtr
from scipy.stats import norm
from matplotlib.ticker import MultipleLocator
o=Path('/Users/pete/Documents/MH370-analysis/NPP-observation-model')
s=.40;z=np.radians(37.40);unit=np.array([np.sin(np.radians(98.23)),np.cos(np.radians(98.23))])
step=.0003048*np.tan(z)
bounds=step*(np.array([15000,42000])-28500)
v=np.linspace(-5.5,5.5,701)
e,n=np.meshgrid(v,v)
u=unit[0]*e+unit[1]*n;c=unit[1]*e-unit[0]*n
f=norm.pdf(c,scale=s)*(ndtr((u-bounds[0])/s)-ndtr((u-bounds[1])/s))/np.ptp(bounds)
mass=np.sort(f.ravel())[::-1];cdf=np.cumsum(mass)/mass.sum()
q=lambda p:mass[np.searchsorted(cdf,p)]
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral','DejaVu Serif'],'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'xtick.direction':'out','ytick.direction':'out'})
fig,(ax,bx)=plt.subplots(1,2,figsize=(8.,3.2),gridspec_kw={'width_ratios':[1.22,1]})
col='#1c6380'
ax.contourf(e,n,f,levels=[q(.95),q(.5),f.max()+1e-7],colors=['#d9e9ee','#91bac9'])
ax.contour(e,n,f,levels=[q(.95),q(.5)],colors=[col,col],linewidths=[.9,1.25])
for h,label,off in [(15000,'FL150',(-.16,-.69)),(28500,'FL285',(.0,-.82)),(42000,'FL420',(.12,.65))]:
 p=unit*((h-28500)*step)
 ax.plot(*p,'o',ms=3.4,color='#20323a');ax.annotate(label,xy=p,xytext=p+off,ha='center',fontsize=9)
ax.set_aspect('equal');ax.set_xlim(-4.7,4.7);ax.set_ylim(-2.45,2.45)
ax.set_xlabel('East from mean position (km)');ax.set_ylabel('North from mean position (km)')
ax.xaxis.set_major_locator(MultipleLocator(2));ax.yaxis.set_major_locator(MultipleLocator(1))
ax.text(.02,.965,'(a)',transform=ax.transAxes,va='top')
x=np.linspace(-5,5,1001)
bx.plot(x,(ndtr((x-bounds[0])/s)-ndtr((x-bounds[1])/s))/np.ptp(bounds),color=col,lw=1.7,label='Along viewing direction')
bx.plot(x,norm.pdf(x,scale=s),color='#41464b',ls=(0,(4,2)),lw=1.5,label='Across viewing direction')
bx.set_xlabel('Offset from mean position (km)');bx.set_ylabel('Marginal density (per km)')
bx.set_xlim(-5,5);bx.set_ylim(0,1.12);bx.text(.025,.975,'(b)',transform=bx.transAxes,va='top')
bx.legend(loc='upper right',frameon=False,fontsize=8,handlelength=2.2,borderaxespad=.4)
fig.subplots_adjust(left=.075,right=.985,bottom=.18,top=.97,wspace=.36)
fig.savefig(o/'MH370-Suomi-altitude-likelihood.png',dpi=300,facecolor='white')
