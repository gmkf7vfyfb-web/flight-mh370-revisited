from pathlib import Path
import numpy as np, pandas as pd, zipfile, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.ndimage import gaussian_filter1d
from scipy.special import logsumexp
from pyproj import Geod
wdir=Path('/tmp/suomi_match_dec12')
out=Path('/Users/pete/Documents/MH370-analysis/suomi-sighting');out.mkdir(parents=True,exist_ok=True)
files=Path('/Users/pete/Downloads/mh370-exchange')
data=wdir/'tables'; data.mkdir(exist_ok=True)
geod=Geod(ellps='WGS84')
def distance(xy,height):
    h=np.broadcast_to(height,len(xy))/38000
    return geod.inv(xy[:,1],xy[:,0],94.1292+.0832*h,5.3686-.0147*h)[2]/1000
def weights(z): return np.exp(z-logsumexp(z))
def quant(x,w):
    ii=np.flatnonzero(w>0); ii=ii[np.argsort(x[ii])]
    if not len(ii):return np.full(3,np.nan)
    c=np.cumsum(w[ii]); return x[ii[np.searchsorted(c,c[-1]*np.array([.05,.5,.95]))]]
def effective(w):
    return w.sum()**2/(w@w) if np.any(w) else 0
def pdf(ax,lat,w,color,label,style='-',width=1.8):
    b=np.arange(-10,61.0001,.1); h=np.histogram(lat,b,weights=w.astype(float))[0]
    norm=h.sum()
    if norm:
        y=gaussian_filter1d(h/norm/.1,4)
        ax.plot((b[:-1]+b[1:])/2,y,style,color=color,lw=width,label=label)
        return y
def plotstyle(ax):
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',lw=.45,color='#d6d6d6');ax.set_axisbelow(True)
    ax.set_xlim(24,41);ax.set_xticks(np.arange(24,42,2));ax.margins(y=.05)
    ax.tick_params(length=3)
plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'axes.labelsize':10,'figure.dpi':130,'savefig.dpi':205})
base='#514e4c'; linked='#86817e'; colors={5:'#8064a2',10:'#b45018',25:'#126e7c'}
def save(fig,name):
    fig.savefig(out/name,bbox_inches='tight',pad_inches=.12);plt.close(fig)
def legend(fig,labels):
    fig.legend([Line2D([],[],color=c,ls=s,lw=2) for _,c,s in labels],[a for a,c,s in labels],loc='lower center',ncol=len(labels),frameon=False,bbox_to_anchor=(.5,-.005),columnspacing=1.65,handlelength=2.1)
def start():
    fig,ax=plt.subplots(1,2,figsize=(9.3,3.55),sharex=True,sharey=True)
    fig.subplots_adjust(left=.084,right=.986,bottom=.265,top=.91,wspace=.08)
    return fig,ax
def summary(label,c,t,mask,lat,w,seed,geom):
    ww=w[mask]; lat=lat[mask]; q=quant(lat,ww)
    loc,inv=np.unique(geom[mask],axis=0,return_inverse=True)
    mass=np.bincount(inv.ravel(),weights=ww)
    rec=dict(model=label,position=c,radius_km=t,draws=int(sum(mask)),seeds=len(np.unique(seed[mask])),distinct_early_paths=len(loc),weight_share=ww.sum(),row_ess=effective(ww),early_path_ess=effective(mass),south_lat_q05=q[0],south_lat_q50=q[1],south_lat_q95=q[2],share_north32=ww[lat<32].sum()/ww.sum() if ww.sum() else np.nan,share_37_38=ww[(lat>=37)&(lat<38)].sum()/ww.sum() if ww.sum() else np.nan)
    return rec
fig,axes=start()
stats=[]; near=[]; baseline=[]
for ax,key,label in zip(axes,['run-j-repro-radar','run-j-waypoints'],['Davey + fuel','Waypoints']):
    x=np.load(wdir/(key+'.npy'));e=np.load(wdir/(key+'-end.npy'))
    w=weights(x[:,10]);lat=-e[:,1]; d=distance(x[:,2:4],38000); alt=distance(x[:,2:4],x[:,4]); cubic=distance(x[:,6:8],38000)
    g=x[:,[0,15,16,17,18]]
    bins=np.arange(-10,61.00001,.1); midpoint=(bins[:-1]+bins[1:])/2
    h=(w[::2000]*2000)@np.load(wdir/(key+'-fullhist.npy')); h/=h.sum()
    ax.plot(midpoint,gaussian_filter1d(h/.1,4),color=base,lw=1.7)
    print(label,'core full q',quant(midpoint,h))
    for t in [5,10,25]:
        mask=d<=t
        if mask.sum()>2: pdf(ax,lat[mask],w[mask],colors[t],str(t),width=1.7)
        elif mask.any(): ax.scatter(lat[mask],np.full(mask.sum(),.03),marker='|',s=65,transform=ax.get_xaxis_transform(),c=colors[t],clip_on=False,zorder=5)
    for name,dd in [('FL380',d),('Last recorded altitude',alt),('Cubic FL380',cubic)]:
        for t in [1,2,5,10,25,50,np.inf]:
            stats.append(summary(label,name,t,dd<=t,lat,w,x[:,0],g))
    ax.set_title(label);plotstyle(ax);ax.set_xlabel('Latitude at 00:19:37 (°S)')
    q=pd.DataFrame(dict(model=label,seed=x[:,0].astype(int),route_row=x[:,1].astype(int),core_final_row=e[:,0].astype(int),mode=e[:,5].astype(int),initial_particle=e[:,4].astype(int),lat185537=x[:,2],lon185537=x[:,3],last_recorded_alt_ft=x[:,4],miss_km_FL380=d,miss_km_alt_proxy=alt,miss_km_cubic_FL380=cubic,lat001937=e[:,1],lon001937=e[:,2],route_archive_weight=w))
    q=q.sort_values('miss_km_FL380');q['rank_in_model']=np.arange(1,len(q)+1);near.append(q);print(q[['seed','route_row','miss_km_FL380','miss_km_alt_proxy','miss_km_cubic_FL380','lat001937','lon001937']].head(3).to_string(index=False))
    print('best alt',q.sort_values('miss_km_alt_proxy')[['seed','route_row','last_recorded_alt_ft','miss_km_alt_proxy','lat001937','lon001937']].head(1).to_string(index=False))
axes[0].set_ylim(0, 1.06*max(np.max(line.get_ydata()) for ax in axes for line in ax.lines))
axes[0].set_ylabel('Probability density (per degree)')
legend(fig,[('Full core posterior',base,'-'),('Within 25 km',colors[25],'-'),('Within 10 km',colors[10],'-'),('Within 5 km',colors[5],'-')])
save(fig,'Suomi-NPP-0019-latitude.png')
pd.concat(near).to_csv(data/'ranked-trajectories.csv',index=False,float_format='%.11g')
pd.DataFrame(stats).to_csv(data/'trajectory-summary.csv',index=False,float_format='%.10g')
p=np.load(files/'end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
g=np.load(wdir/'df_surfgeom.npy');xy=.62*g[:,1:3]+.38*g[:,3:5]; d=distance(xy,38000); alt=distance(xy,g[:,0]); avail=np.isfinite(d)
lat=-p['latitude_deg'].astype(float); seed=p['seed']; geo=np.c_[seed,g[:,1:5]]
fig,axes=start(); ss=[]
collect={'handoff_row':np.arange(len(d)), 'seed':seed,'miss_km_FL380':d,'last_recorded_alt_ft':g[:,0],'miss_km_alt_proxy':alt,'lat185537':xy[:,0],'lon185537':xy[:,1],'impact_lat':-lat,'impact_lon':p['longitude_deg'],'impact_s_after_001929':p['impact_s_after_001929'],'impact_KE_j':p['kinetic_energy_j']}
for ax,treat,title in zip(axes,['D7','D10'],[r'(a)  $D_{\mathrm{BTO}}$',r'(b)  $D_{\mathrm{Bias}}$']):
    w=weights(p['log_weight_'+treat]);collect['full_weight_'+treat]=w
    print(treat,'full',quant(lat,w),'linked',quant(lat[avail],w[avail]),w[avail].sum())
    pdf(ax,lat,w,base,'Full',width=1.65);pdf(ax,lat[avail],w[avail],linked,'Linked','--',1.45)
    for t in [25,10]:
        k=d<=t;pdf(ax,lat[k],w[k],colors[t],str(t))
    for name,dd in [('FL380',d),('Last recorded altitude',alt)]:
        for t in [5,10,25,50,np.inf]:
            k=avail&(dd<=t)
            ss.append(summary(treat,name,t,k,lat,w,seed,geo))
    ax.set_title(title);plotstyle(ax);ax.set_xlabel('Surface-impact latitude (°S)')
axes[0].set_ylim(0, 1.06*max(np.max(line.get_ydata()) for ax in axes for line in ax.lines))
axes[0].set_ylabel('Probability density (per degree)')
legend(fig,[('Full impact posterior',base,'-'),('All linked impacts',linked,'--'),('Within 25 km',colors[25],'-'),('Within 10 km',colors[10],'-')])
save(fig,'Suomi-NPP-impact-latitude.png')
pd.DataFrame(ss).to_csv(data/'impact-summary.csv',index=False,float_format='%.10g')
pd.DataFrame(collect).loc[avail].sort_values('miss_km_FL380').to_csv(data/'linked-surface-impacts.csv',index=False,float_format='%.11g')
print(pd.DataFrame(stats).query('position=="FL380" & radius_km<=25').to_string(index=False))
print(pd.DataFrame(ss).query('position=="FL380" & radius_km<=25').to_string(index=False))
