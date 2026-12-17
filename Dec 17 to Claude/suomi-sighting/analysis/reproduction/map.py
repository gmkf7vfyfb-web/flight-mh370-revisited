from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from scipy.ndimage import gaussian_filter
from scipy.special import logsumexp
s=Path('/tmp/suomi_match_dec12'); out=Path('/Users/pete/Documents/MH370-analysis/suomi-sighting')
p=np.load('/Users/pete/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
k=pd.read_csv(s/'tables/linked-surface-impacts.csv'); idx=k['handoff_row'].to_numpy(); ds=k['miss_km_FL380'].to_numpy()
fig,axes=plt.subplots(2,2,figsize=(8.1,6.8),sharex=True,sharey=True)
plt.rcParams['font.family']='DejaVu Serif'
xe=np.arange(65,121,.125); ye=np.arange(-52,-12,.10)
xc=(xe[1:]+xe[:-1])/2; yc=(ye[1:]+ye[:-1])/2
def calc(x,y,w):
    h=np.histogram2d(y,x,bins=[ye,xe],weights=w)[0]
    h=gaussian_filter(h,(2.2,2.2))
    area=np.cos(np.deg2rad(yc))[:,None]
    den=h/area
    o=np.argsort(den.ravel())[::-1]; c=np.cumsum(h.ravel()[o])/h.sum()
    return den, den.ravel()[o[np.searchsorted(c,[.90,.50])]]
for row,tr in enumerate(['D7','D10']):
    w=np.exp(p['log_weight_'+tr]-logsumexp(p['log_weight_'+tr]))
    lon=p['longitude_deg'];lat=p['latitude_deg']
    fall,lev=calc(lon,lat,w)
    for col,rad in enumerate([10,25]):
        ax=axes[row,col]; i=idx[ds<=rad]
        z,cl=calc(lon[i],lat[i],w[i]); colors=['#b7d9db','#237885']
        ax.contourf(xc,yc,z,levels=[*cl,z.max()*1.01],colors=colors,antialiased=True)
        ax.contour(xc,yc,fall,levels=lev,colors=['#67635f','#383532'],linewidths=[1.05,1.10],linestyles=['dashed','solid'])
        ax.set_xlim(84.5,100);ax.set_ylim(-40,-30.5);ax.set_aspect(1/np.cos(np.radians(36)))
        ax.set_xticks([86,90,94,98]);ax.set_yticks([-40,-38,-36,-34,-32]);ax.set_yticklabels(['40','38','36','34','32']);ax.tick_params(labelsize=9)
        ax.grid(alpha=.18,lw=.5); ax.set_axisbelow(True)
        if row==0: ax.set_title('Within '+str(rad)+' km at 18:55:37',fontsize=11)
        if col==0: ax.set_ylabel((r'$D_{\mathrm{BTO}}$' if tr=='D7' else r'$D_{\mathrm{Bias}}$')+'\nLatitude (°S)',fontsize=10)
        if row==1: ax.set_xlabel('Longitude (°E)',fontsize=10)
from matplotlib.patches import Patch
fig.legend([Patch(fc='#237885'),Patch(fc='#b7d9db'),Line2D([],[],color='#383532'),Line2D([],[],color='#67635f',ls='--')],['Selected 50%','Selected 90%','Full 50%','Full 90%'],ncol=4,frameon=False,loc='lower center',bbox_to_anchor=(.5,.005))
fig.subplots_adjust(left=.11,right=.98,bottom=.13,top=.92,wspace=.09,hspace=.12)
fig.savefig(out/'Suomi-NPP-impact-map.png',dpi=210,bbox_inches='tight',pad_inches=.14)
