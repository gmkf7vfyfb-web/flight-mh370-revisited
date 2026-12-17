from common import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator,FuncFormatter
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from PIL import Image
from scipy.ndimage import gaussian_filter
import matplotlib.patheffects as pe
MM=1/25.4
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral'],'mathtext.fontset':'stix','font.size':7,'axes.titlesize':7,'axes.labelsize':7.5,'xtick.labelsize':6.5,'ytick.labelsize':6.5,'axes.linewidth':.55,'xtick.major.width':.5,'ytick.major.width':.5,'xtick.major.size':2.5,'ytick.major.size':2.5,'xtick.major.pad':1.8,'ytick.major.pad':1.8,'legend.fontsize':6.3,'legend.frameon':False,'savefig.facecolor':'white'})
L=lambda ls='-',c='k',lw=.9,m=None:Line2D([],[],ls=ls,c=c,lw=lw,marker=m,ms=3)
def patches():return [Patch(facecolor=c,edgecolor='.2',linewidth=.4) for c in ['.42','.70','.87']]
def save(f,n):
 f.savefig(OUT/(n+'.png'),dpi=600,facecolor='white')
 # Line/tone artwork for print, 127 mm final width, true greyscale and LZW compression.
 from io import BytesIO
 buf=BytesIO();f.savefig(buf,format='png',dpi=800,facecolor='white');buf.seek(0);im=Image.open(buf).convert('L');im.save(OUT/(n+'.tif'),compression='tiff_lzw',dpi=(800,800))
 plt.close(f)
def lab(ax,s):
 ax.text(.025,.974,'('+s+')',transform=ax.transAxes,va='top',ha='left',fontsize=8,path_effects=[pe.withStroke(linewidth=2,foreground='white')],zorder=12)
def lg(f,hd,labels,**kw):
 f.legend(hd,labels,loc='lower center',frameon=False,columnspacing=.95,handletextpad=.45,handlelength=1.65,labelspacing=.4,**kw)
def cropaxis(f,rect,src,box):
 a=f.add_axes(rect);im=Image.open(ROOT/src);w,h=im.size
 a.imshow(im.crop(tuple(round(c*n) for c,n in zip(box,[w,h,w,h]))),aspect='auto');a.axis('off');return a
geo=np.load(ROOT/'geo.npz'); x,y,cell=geo['x'],geo['y'],geo['cell'];bl=np.load(ROOT/'blocks.npz')
maps=np.load(ROOT/'df-tempered-h150420-spatial.npz')
def levels(mass,cell):
 k=mass/cell;v=k.ravel();o=np.argsort(v)[::-1];cum=mass.ravel()[o].cumsum();return [v[o[np.searchsorted(cum,cum[-1]*z)]] for z in (.99,.9,.5)],k
def pdf(ax,m,xx=x,yy=y,cl=cell,fill=True,only90=False):
 a,k=levels(m.astype(float),cl);a=np.unique(a)
 if only90:
  ax.contour(xx,yy,k,levels=[a[1]],colors='black',linestyles='--',linewidths=.75);return
 if fill:ax.contourf(xx,yy,k,levels=[*a,k.max()*1.001],colors=['.87','.70','.42'],antialiased=True)
 ax.contour(xx,yy,k,levels=a,colors='.23',linewidths=.4)
def mapax(ax,ext=(85.5,104,-40.7,-23),step=4):
 ax.set(xlim=ext[:2],ylim=ext[2:]);ax.set_aspect(1/np.cos(np.deg2rad(33)),adjustable='box')
 ax.xaxis.set_major_locator(MultipleLocator(step));ax.yaxis.set_major_locator(MultipleLocator(step));ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}°E'));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{-v:g}°S'))
 ax.grid(True,lw=.35,color='.79',alpha=.8);ax.set_axisbelow(True)
 ax.plot(arc.lon,arc.lat,c='.12',lw=.6)
def footprints(ax):
 ax.contour(bl['x'],bl['y'],bl['uns'].astype(float),levels=[.5],colors='.28',linestyles='--',linewidths=.4)
def fig3():
 f,aa=plt.subplots(1,3,figsize=(127*MM,57.4*MM));f.subplots_adjust(.075,.19,.992,.985,wspace=.065)
 for j,(a,code) in enumerate(zip(aa,['D7','D8','D10'])):
  pdf(a,maps[code+'flight']);footprints(a);mapax(a);lab(a,'abc'[j])
  if j:a.tick_params(labelleft=False)
  a.text(.97,.92,'7th arc',ha='right',transform=a.transAxes,fontsize=6.0)
 lg(f,[*patches(),L('--')],['50%','90%','99%','Searched area'],ncol=4,bbox_to_anchor=(.5,.0));save(f,'Fig-03-Suomi-impact')
def fig6():
 f=plt.figure(figsize=(127*MM,78*MM));a=f.add_axes([.095,.24,.87,.72]);ins=a.inset_axes([.56,.56,.417,.40])
 g=pd.read_pickle(ROOT/'df-tempered-h150420.pkl');old=pd.read_pickle(ROOT/'df-large-radar.pkl')
 latgrid=np.arange(20,40.51,.05);lon=np.interp(-latgrid,arc.lat,arc.lon); tab=pd.read_csv(P/'expanded/expanded-drift35.csv').query("part=='full'")
 from reweight_impact import levels as lev
 lines=[];names=[]
 for it,sty in [('finds only','--'),('nonfind','-')]:
  d=tab[tab.australia.eq('finds only')==(it=='finds only')];vv=lev(d,-latgrid,lon);ll=np.logaddexp(vv['globcurrent'],vv['glorys12'])-np.log(2);ll-=np.max(ll)
  density=np.exp(ll);density/=np.trapezoid(density,latgrid);ins.plot(latgrid,ll,ls=sty,color='.12',lw=.6)
  lines+=a.plot(latgrid,density,ls=sty,color='.42',lw=.65);names+=['Drift, finds only' if it=='finds only' else 'Drift, with Australian non-finds']
 for df,term,sty,col,st in [(old,False,'-','.77','Flight, pixel omitted'),(old,True,'--','.57','Flight and drift, pixel omitted'),(g,False,'-.','.08','Flight, Suomi'),(g,True,'-','black','Flight and drift, Suomi')]:
  xx,v=curve(-df.lat.values,normalize(df.D7.values+(df.drift.values if term else 0)),.35)
  if df is old and not term:a.fill_between(xx,0,v,color='.88',zorder=0)
  lines+=a.plot(xx,v,ls=sty,color=col,lw=.95);names.append(st)
 a.set(xlim=(41,19.5),ylim=(0,None),xlabel='Impact latitude (°S)',ylabel='Probability density (per degree)');ins.set(xlim=(40,24),ylim=(-8.5,.5),ylabel='Relative log likelihood');ins.tick_params(labelsize=5.3,pad=1);ins.set_facecolor('white');ins.spines[['top','right']].set_visible(False);a.spines[['top','right']].set_visible(False);lab(a,'a');lab(ins,'b')
 lg(f,lines,names,ncol=2,bbox_to_anchor=(.5,0),fontsize=5.8);save(f,'Fig-06-Suomi-flight-and-drift')
def fig7():
 f=plt.figure(figsize=(127*MM,117*MM))
 cropaxis(f,[.0,.202,.495,.780],'high7.png',(0,.00,.487,.915))
 cropaxis(f,[.50,.583,.49,.397],'high7.png',(.488,.00,.983,.67))
 a=f.add_axes([.561,.165,.402,.374]);pdf(a,maps['D7drift']);pdf(a,np.load(ROOT/'df-large-radar-spatial.npz')['D7drift'],only90=True);mapax(a,(86.3,103,-40.5,-25.5));a.set_aspect('auto');lab(a,'c')
 lg(f,[*patches(),L('--'),L('',m='x'),L('',m='o'),L('-',c='.45'),L(':',c='.4'),L('-.',c='.35'),L((0,(1,1.6)),c='.15')],['50%','90%','99%','90% before added evidence','Pléiades object cluster','COSMO-SkyMed contact','ATSB Phase 2','Ocean Infinity 2018','Ocean Infinity 2025–26','Inferred next area'],ncol=3,bbox_to_anchor=(.5,.00),fontsize=5.8)
 save(f,'Fig-07-Suomi-and-Pleiades')
def energy_field(df,d):
 la=df.lat.to_numpy();ke=df.ke.to_numpy();w=normalize(df[d].to_numpy());good=(ke>0)&(w>0)
 lb=np.arange(-50.125,-9.8,.25);eb=np.arange(-2.5,1.56,.05)
 h=np.histogram2d(la[good],np.log10(ke[good]),bins=(lb,eb),weights=w[good])[0];sm=gaussian_filter(h,(1.2,1.3));assert h.sum()>.995
 return (lb[:-1]+lb[1:])/2,10**((eb[1:]+eb[:-1])/2),sm
def eng(ax,df,d):
 la,e,m=energy_field(df,d);pdf(ax,m.T,la,e,np.ones_like(m.T));ax.set_yscale('log');ax.set(xlim=(-41,-23),ylim=(.18,17),xlabel='Impact latitude (°S)');ax.set_xticks([-40,-36,-32,-28,-24],['40','36','32','28','24']);ax.set_yticks([.3,1,3,10],['0.3','1','3','10']);ax.grid(True,lw=.33,color='.85');ax.set_axisbelow(True);ax.minorticks_off();ax.spines[['top','right']].set_visible(False)
def fig8():
 df=pd.read_pickle(ROOT/'df-tempered-h150420.pkl');f,axs=plt.subplots(1,3,figsize=(127*MM,71*MM));f.subplots_adjust(.095,.275,.992,.955,wspace=.12)
 styles=['-','-',':','-.'];colors=['k','.55','.3','k']
 for a,d,l in zip(axs[:2],['D7','D10'],'ab'):eng(a,df,d);lab(a,l)
 axs[0].set_ylabel('Impact kinetic energy (GJ, log scale)');axs[1].tick_params(labelleft=False)
 a=axs[2]
 for d,ls,c in zip(DS,styles,colors):
  w=normalize(df[d]);q=np.linspace(.001,.999,700);a.plot(q,quant(df.ke.values,w,q),ls=ls,color=c,lw=.85)
 ref=pd.read_csv(ROOT/'sources/nine-aircraft-all-rows-energy-and-first-look-2026-11-24.csv').drop_duplicates('aircraft').sort_values('kinetic_energy_total_MJ');val=ref.kinetic_energy_total_MJ.to_numpy()/1000
 for i,(_,r) in enumerate(ref.iterrows()):
  xp=(i+.5)/len(val);low=r.kinetic_energy_total_MJ_low/1000;high=r.kinetic_energy_total_MJ_high/1000
  if np.isfinite(low+high) and high>.18:
   a.vlines(xp,max(.18,low),high,color='k',lw=.55);a.hlines([max(.18,low),high],xp-.014,xp+.014,color='k',lw=.55)
  a.plot(xp,max(.18,val[i]),ls='',marker='o',ms=2.8,mfc='white' if r.aircraft=='AB Aviation 1103' else 'black',mec='black',mew=.45,clip_on=False)
 a.set(xlim=(0,1),ylim=(.18,17),yscale='log',xlabel='Cumulative probability');a.set_xticks([0,.5,1]);a.set_yticks([.3,1,3,10]);a.tick_params(labelleft=False);a.grid(True,lw=.33,color='.85');a.minorticks_off();lab(a,'c');a.spines[['top','right']].set_visible(False)
 lg(f,[*patches(),*[L(s,c) for s,c in zip(styles,colors)],L('',m='o')],['50%','90%','99%','$D_{BTO}$','$D_{R600}$','$D_{Observed}$','$D_{Bias}$','Nine aircraft (Kadri, 2024)'],ncol=4,bbox_to_anchor=(.5,-.00),fontsize=6.2);save(f,'Fig-08-Suomi-impact-energy')
def fig9():
 df=pd.read_pickle(ROOT/'df-tempered-h150420.pkl');h=np.load(ROOT/'acoustic-chart.npz');f,axs=plt.subplots(1,2,figsize=(127*MM,65*MM));f.subplots_adjust(.09,.36,.980,.96,wspace=.34);a,bb=axs;eng(a,df,'D10');a.set_ylabel('Impact kinetic energy (GJ)');a.axhline(5.6,lw=.5,color='.18');a.axhline(12.73,lw=.5,color='.18');a.set_ylim(.18,17)
 for bound in [5.6,12.73]:a.annotate(f'{bound:g}',(-23.1,bound),ha='right',va='bottom',fontsize=5.3,bbox=dict(fc='white',ec='none',pad=.2),zorder=11)
 mk=['o','o','s','^']
 for n in range(4):
  take=np.minimum(h['count'],3)==n;a.scatter(h['lat'][take],h['ke'][take],s=2.5 if n<2 else 4,marker=mk[n],color=['.85','.58','.30','k'][n],alpha=.55,lw=0)
 lab(a,'a')
 stys=['-','--',':',(0,(3,1,1,1)),(0,(1,1)),(0,(5,2))];cc=['k','.14','.26','.30','.50','.45']
 for yy,ls,c in zip(h['curves'],stys,cc):bb.plot(h['dx'],yy,ls=ls,c=c,lw=.85)
 bb.set(xlim=(-20,15),ylim=(0,102),xlabel='Required margin above background (dB)',ylabel='Share within energy band (%)');bb.grid(True,lw=.35,c='.83');bb.spines[['top','right']].set_visible(False);lab(bb,'b')
 lg(f,[*patches(),*[L(ls,c) for ls,c in zip(stys,cc)],*[L('',str(c),m=mk[k]) for k,c in enumerate([.85,.58,.30,0])]],['50%','90%','99%',*h['names'],'0 sites','1 site','2 sites','3+ sites'],ncol=5,fontsize=5.7,bbox_to_anchor=(.5,.010));save(f,'Fig-09-Suomi-acoustic-forecast')
def fig_search():
 for n in [11,12]:
  f,aa=plt.subplots(1,2,figsize=(127*MM,70*MM));f.subplots_adjust(.075,.155,.99,.99,wspace=.14)
  for j,(a,d) in enumerate(zip(aa,['D10','D7'])):
   cx=np.ix_((y>-45)&(y<-20),(x>84)&(x<108));v=maps[d+'post'][cx].copy()*bl['uns'];v/=v.sum();xx=bl['x'];yy=bl['y'];cc=cell[cx]
   if n==11:pdf(a,v,xx,yy,cc)
   else:
    lev,z=levels(v,cc);a.contourf(xx,yy,z,[lev[0],z.max()*1.001],colors=['.87'])
    for rank in range(1,5):
     m=bl[d+str(rank)];a.contour(xx,yy,m.astype(float),[.5],colors='k',linewidths=.78)
     yc,xc=np.where(m);xp=xx[xc].mean();yp=yy[yc].mean()
     a.annotate(str(rank),(xp,yp),xytext=([7,-9,8,-10][rank-1],[6,-4,-7,7][rank-1]),textcoords='offset points',fontsize=6,bbox=dict(boxstyle='circle,pad=.1',fc='white',ec='.3',lw=.45),arrowprops=dict(arrowstyle='-',lw=.45,color='k'))
   a.contour(xx,yy,bl['uns'].astype(float),[.5],colors='.4',linewidths=.43);pp=bl['poly'];a.plot(pp[:,0],pp[:,1],c='.2',ls='--',lw=.75);mapax(a,(87,102.4,-39.6,-27.6),step=4);lab(a,'ab'[j])
   if j:a.tick_params(labelleft=False)
  handles=patches() if n==11 else [Patch(facecolor='.87',ec='.7'),Patch(facecolor='none',ec='k')]
  lg(f,handles+[L('-','.4',.43),L('--'),L('-')],(['50%','90%','99%'] if n==11 else ['99% of unsearched probability','Ranked 2,500 km² block'])+['Searched area','Inferred Ocean Infinity area','7th arc'],ncol=3,bbox_to_anchor=(.5,-.005),fontsize=6)
  save(f,'Fig-'+str(n)+('-Suomi-unsearched-ground' if n==11 else '-Suomi-ranked-search-blocks'))
if __name__=='__main__':
 for fn in [fig3,fig6,fig7,fig8,fig9,fig_search]:fn();print(fn.__name__,flush=True)
