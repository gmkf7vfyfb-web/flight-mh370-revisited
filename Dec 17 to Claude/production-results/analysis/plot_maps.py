"""Render production Figures 2, 3, 6, 7, 11 and 12 using the manuscript figure dimensions."""
from pathlib import Path
import argparse,os,sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator,FuncFormatter,MaxNLocator
from PIL import Image
from io import BytesIO
root=Path(__file__).resolve().parents[1]
assets=Path(os.environ.get('MH370_FIGURE_REFERENCES','/tmp/suomi-figures-dec16'))
mm=1/25.4
plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral'],'mathtext.fontset':'stix','font.size':7,'axes.labelsize':7.5,'xtick.labelsize':6.5,'ytick.labelsize':6.5,'axes.linewidth':.55,'xtick.major.width':.5,'ytick.major.width':.5,'xtick.major.size':2.5,'ytick.major.size':2.5,'xtick.major.pad':2,'ytick.major.pad':2,'legend.fontsize':6.2,'legend.frameon':False,'savefig.facecolor':'white'})
colors=['.88','.68','.40']
def handle(ls='-',color='k',lw=.9,marker=None):
 return Line2D([],[],ls=ls,c=color,lw=lw,marker=marker,ms=3)
def keys():
 return [Patch(fc=c,ec='.25',lw=.4) for c in reversed(colors)]
def letter(a,s):
 a.text(.035,.963,'('+s+')',transform=a.transAxes,ha='left',va='top',fontsize=8,bbox=dict(fc='white',ec='none',pad=.35,alpha=.9),zorder=20)
def legend(f,items,labels,ncol,y=.002,size=6.2):
 return f.legend(items,labels,loc='lower center',bbox_to_anchor=(.5,y),fontsize=size,frameon=False,ncol=ncol,handlelength=1.7,handletextpad=.42,columnspacing=.9,labelspacing=.4)
def export(f,out,name):
 out.mkdir(parents=True,exist_ok=True)
 assert abs(f.get_figwidth()*25.4-127)<.01
 for dpi,ext in [(600,'png'),(800,'tif')]:
  img=BytesIO();f.savefig(img,format='png',dpi=dpi,facecolor='white');img.seek(0)
  g=Image.open(img).convert('L')
  p=out/(name+'.'+ext)
  if ext=='png':g.save(p,dpi=(dpi,dpi),optimize=True)
  else:g.save(p,compression='tiff_lzw',dpi=(dpi,dpi))
  with Image.open(p) as check:assert check.mode=='L' and abs(check.width/dpi*25.4-127)<.02 and all(abs(d-dpi)<.1 for d in check.info['dpi'])
 plt.close(f)
def levels(m,cell):
 den=m/np.asarray(cell);inds=np.argsort(den.ravel())[::-1];v=den.ravel()[inds];cs=np.cumsum(m.ravel()[inds]);h=np.array([v[np.searchsorted(cs,cs[-1]*q)] for q in [.99,.9,.5]])
 return den,h
def hpd(a,x,y,m,cell,style='all'):
 k,h=levels(m,cell);assert np.all(np.diff(h)>0)
 if style=='90':a.contour(x,y,k,levels=[h[1]],colors='.16',linewidths=.85,linestyles='--');return
 if style=='99':a.contourf(x,y,k,levels=[h[0],k.max()*1.001],colors=[colors[0]]);return
 a.contourf(x,y,k,levels=[*h,k.max()*1.001],colors=colors,antialiased=True);a.contour(x,y,k,levels=h,colors='.25',linewidths=.38)
def bounds(x,y,masks,pad=.45):
 ix=[];iy=[]
 for m in masks:
  jj,ii=np.nonzero(m);assert len(jj);ix.extend([ii.min(),ii.max()]);iy.extend([jj.min(),jj.max()])
 return (x[min(ix)]-pad,x[max(ix)]+pad,y[min(iy)]-pad,y[max(iy)]+pad)
def geoaxis(ax,ext,arc,dx=4):
 ax.set(xlim=ext[:2],ylim=ext[2:]);ax.set_aspect(1/np.cos(np.deg2rad(np.mean(ext[2:]))),adjustable='box')
 ax.xaxis.set_major_locator(MultipleLocator(dx));ax.yaxis.set_major_locator(MultipleLocator(dx))
 ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}°E'));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{-v:g}°S'))
 ax.grid(True,lw=.32,color='.82');ax.set_axisbelow(True);ax.plot(arc.lon,arc.lat,c='.14',lw=.55)
def crop(f,rect,src,box):
 a=f.add_axes(rect);im=Image.open(assets/src);w,h=im.size
 a.imshow(im.crop(tuple(round(c*n) for c,n in zip(box,[w,h,w,h]))),aspect='auto');a.axis('off')
def fig2(results,out,*,draft_waypoints=False):
 tab=pd.read_csv(Path.home()/'Downloads/lat0019-figures-v5/curves-lat0019-density-per-degree-v2.csv')
 new=pd.read_csv(results/'airborne-latitude.csv');fit=pd.read_csv(results/'airborne-fit.csv')
 families=pd.read_csv(assets/'sources/fit_profile_runj_4families.csv');old=families.query("family=='Davey model + fuel'");nofuel=families[families.family.str.contains('no fuel',case=False)]
 c=tab.columns; xx=-tab[c[0]].to_numpy()
 specs=[(xx,tab[c[1]],'Davey et al. (2016)','--','.08',.7),(xx,tab[c[2]],'Davey reproduction','-','.68',.85),(xx,tab[c[4]],'Davey + fuel (draft)','-','.40',.85),(new.latitude_S,new.density_per_degree,'Davey + fuel, revised radar and Suomi','-','k',1.05)]
 if draft_waypoints:
  wpcol=next(key for key in tab.columns if 'waypoint/airway' in key)
  specs.insert(-1,(xx,tab[wpcol],'Waypoint/airway (draft)',':','.28',.92))
 f=plt.figure(figsize=(127*mm,112*mm));crop(f,[0,.145,.35,.843],'high2.png',(0,0,.357,.875))
 b=f.add_axes([.462,.594,.254,.235]);cc=f.add_axes([.462,.223,.254,.255]);d=f.add_axes([.823,.223,.16,.625]);dt=d.twiny()
 hh=[]
 for x,y,title,ls,col,lw in specs:
  hh.extend(b.plot(x,y,ls=ls,color=col,lw=lw));cc.plot(x,np.where(y>0,y,np.nan),ls=ls,color=col,lw=lw)
 for a,lim in [(b,(42,32)),(cc,(42,20))]:
  a.set(xlim=lim,xlabel='Latitude (°S)',ylabel='Density (per degree)');a.spines[['top','right']].set_visible(False);a.grid(True,lw=.32,c='.84');a.set_axisbelow(True)
 b.set_ylim(0,max(.6,max(np.max(np.asarray(y)[(np.asarray(x)>32)&(np.asarray(x)<42)]) for x,y,*_ in specs)*1.08));cc.set_yscale('log');cc.set_ylim(.0001,max(2.,b.get_ylim()[1]*1.1));cc.set_yticks([.0001,.01,1],['0.0001','0.01','1']);cc.minorticks_off();b.set_xticks([40,38,36,34,32]);cc.set_xticks([40,35,30,25,20])
 letter(b,'b');letter(cc,'c')
 f.legend(hh,[s[2] for s in specs],loc='lower center',bbox_to_anchor=(.532,.844),fontsize=5.9,handlelength=1.5,handletextpad=.4,labelspacing=.2)
 d.fill_betweenx(new.latitude_S,0,new.density_per_degree,fc='.80',ec='.42',lw=.4)
 d.set(ylim=(40.5,24),xlim=(0,max(.48,1.04*new.density_per_degree[new.latitude_S.between(24,40.5)].max())),xlabel='Posterior density\n(per degree)')
 d.set_yticks([25,30,35,40],['25°S','30°S','35°S','40°S']);d.xaxis.set_major_locator(MaxNLocator(nbins=3,steps=[1,2,2.5,5,10]))
 dt.set_xlabel('Smallest SATCOM\nchi-squared',labelpad=2,fontsize=7);dt.plot(old.min_chi2,-old.lat_band_centre_deg,'--',color='.45',lw=.7);dt.plot(fit.min_chi2,fit.latitude_S,color='k',lw=.8)
 if draft_waypoints:
  wp=families[families.family=='waypoint/airway'];assert len(wp)
  dt.plot(wp.min_chi2,-wp.lat_band_centre_deg,ls=(0,(4,1,1,1)),color='.30',lw=.65)
 if len(nofuel):dt.plot(nofuel.min_chi2,-nofuel.lat_band_centre_deg,ls='-.',color='.55',lw=.65)
 visible=fit.loc[fit.latitude_S.between(24,40.5),'min_chi2'];dt.axvline(fit.min_chi2.min()+3.84,ls=':',c='.4',lw=.55)
 dt.set_xlim(0,max(15,5*np.ceil(visible.max()/5)));dt.xaxis.set_major_locator(MaxNLocator(nbins=3,steps=[1,2,5,10],integer=True));letter(dt,'d')
 items=[handle(color='.6'),Line2D([],[],color='k',marker='o',mfc='white',ms=3,lw=.7),*keys(),handle('--'),Patch(fc='.8',ec='.45'),handle('--','.45'),handle(),handle(':','.4')]
 names=['Sampled routes','Lowest chi-squared route','50% region','90% region','99% region','Searched area','Suomi density (d)','Draft + fuel fit (d)','Suomi fit (d)','Suomi minimum + 3.84 (d)']
 if len(nofuel):items.append(handle('-.','.55'));names.append('Draft no-fuel fit (d)')
 if draft_waypoints:
  items.append(handle((0,(4,1,1,1)),'.30'));names.append('Draft waypoint fit (d)')
 legend(f,items,names,3,size=5.7)
 export(f,out,'Fig-02-Suomi-airborne-with-draft-waypoints' if draft_waypoints else 'Fig-02-Suomi-airborne')
def fig6(results,out):
 from scipy.ndimage import gaussian_filter1d
 sys.path.insert(0,str(root/'diagnostic-inputs'));from reweight_impact import levels as drift_scores
 fid=pd.read_csv(results/'impact-latitude.csv');ctrl=pd.read_pickle(assets/'df-large-radar.pkl');arc=pd.read_csv(root/'diagnostic-inputs/arc7.csv').sort_values('lat')
 f=plt.figure(figsize=(127*mm,80*mm));a=f.add_axes([.102,.25,.86,.70]);ins=a.inset_axes([.59,.61,.38,.35]);t=pd.read_csv(root/'diagnostic-inputs/expanded-drift35.csv').query("part=='full'")
 along=np.arange(20,40.51,.05);longitude=np.interp(-along,arc.lat,arc.lon);lines=[];names=[]
 for name,sty in [('finds only','--'),('incl','-')]:
  select=t.australia.eq('finds only')==(name=='finds only');v=drift_scores(t[select],-along,longitude);l=np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2);l-=l.max();p=np.exp(l);p/=np.trapezoid(p,along)
  ins.plot(along,l,ls=sty,color='.25',lw=.55);lines+=a.plot(along,p,ls=sty,color='.47',lw=.72);names.append('Drift, finds only' if name=='finds only' else 'Drift, with Australian non-finds')
 for mode,ls,col in [('flight','-','.66'),('drift','--','.43')]:
  l=(ctrl.D7+(ctrl.drift if mode=='drift' else 0.)).to_numpy();o=np.isfinite(l);w=np.zeros_like(l);w[o]=np.exp(l[o]-l[o].max());w/=w.sum();v=gaussian_filter1d(np.histogram(-ctrl.lat,np.arange(-.025,70.001,.05),weights=w)[0],7)/.05
  if mode=='flight':a.fill_between(fid.latitude_S,0,v,color='.90',zorder=0)
  lines+=a.plot(fid.latitude_S,v,ls=ls,color=col,lw=.82);names.append(('Flight and drift' if mode=='drift' else 'Flight')+', pixel omitted')
 for mode,style,label in [('flight','-.','Flight, Suomi'),('drift','-','Flight and drift, Suomi')]:
  lines+=a.plot(fid.latitude_S,fid['D7_'+mode],ls=style,c='k',lw=1.);names.append(label)
 a.set(xlim=(41,19.5),ylim=(0,None),xlabel='Impact latitude (°S)',ylabel='Probability density (per degree)');ins.set(xlim=(40,24),ylim=(-8.5,.5),ylabel='Relative log likelihood');ins.tick_params(labelsize=5.3,pad=1);ins.yaxis.label.set_size(5.6)
 for z in [a,ins]:z.spines[['top','right']].set_visible(False)
 letter(a,'a');letter(ins,'b');legend(f,lines,names,2,size=6);export(f,out,'Fig-06-Suomi-flight-and-drift')
def maps(results,out,with_rank=True,rankfile=None):
 data=np.load(results/'impact-maps.npz');geo=np.load(root/'diagnostic-inputs/geo.npz');x,y,cell=data['x'],data['y'],geo['cell'];old=np.load(assets/'blocks.npz');arc=pd.read_csv(root/'diagnostic-inputs/arc7.csv').sort_values('lat')
 def mask(m):
  den,h=levels(m,cell);return den>=h[0]
 def foot(a):a.contour(old['x'],old['y'],old['uns'].astype(float),levels=[.5],colors='.38',linestyles='--',linewidths=.44)
 codes=['D7','D8','D10'];ext=bounds(x,y,[mask(data[k+'_flight']) for k in codes])
 panel_width=(.992-.080)*127/3.18;panel_height=panel_width*(ext[3]-ext[2])/(ext[1]-ext[0])/np.cos(np.deg2rad(np.mean(ext[2:])));height=max(46,min(76,panel_height+14));f,axs=plt.subplots(1,3,figsize=(127*mm,height*mm));f.subplots_adjust(.080,10/height,.992,1-4/height,wspace=.1)
 for j,(a,code,title) in enumerate(zip(axs,codes,[r'$D_{BTO}$',r'$D_{R600}$',r'$D_{Bias}$'])):
  hpd(a,x,y,data[code+'_flight'],cell);foot(a);geoaxis(a,ext,arc);letter(a,'abc'[j]);a.set_title(title,fontsize=7)
  if j:a.tick_params(labelleft=False)
 legend(f,[*keys(),handle('--','.38'),handle()],['50%','90%','99%','Searched area','7th arc'],5);export(f,out,'Fig-03-Suomi-impact')
 control=np.load(assets/'df-large-radar-spatial.npz')['D7drift']
 f=plt.figure(figsize=(127*mm,117*mm));crop(f,[.00,.207,.49,.774],'high7.png',(0,.00,.486,.94));crop(f,[.50,.585,.49,.393],'high7.png',(.488,.00,.983,.67))
 a=f.add_axes([.566,.172,.40,.371]);hpd(a,x,y,data['D7_drift'],cell);hpd(a,x,y,control,cell,'90');ext=bounds(x,y,[mask(data['D7_drift']),levels(control,cell)[0]>=levels(control,cell)[1][1]])
 geoaxis(a,ext,arc);letter(a,'c')
 legend(f,[*keys(),handle('--'),handle('',marker='x'),Line2D([],[],ls='none',marker='o',mfc='white',mec='k',ms=3,mew=.65),handle('-','.45'),handle(':','.4'),handle('-.','.35'),handle((0,(1,1.6)),'.15')],['50%','90%','99%','90% with pixel omitted (c)','Pléiades object cluster','COSMO-SkyMed contact','ATSB Phase 2','Ocean Infinity 2018','Ocean Infinity 2025–26','Inferred next area'],3,size=5.8)
 export(f,out,'Fig-07-Suomi-and-Pleiades')
 if not with_rank:return
 blocks=np.load(rankfile or root/'diagnostics/production-search-blocks.npz');xx,yy=blocks['x'],blocks['y'];poly=old['poly'];u=geo['u']>=1-1e-9
 codes=['D10','D7'];panels={};masks=[];bounds_to_add=[]
 for code in codes:
  m=data[code+'_post_search'].astype(float)*u;m/=m.sum();panels[code]=m;masks.append(mask(m))
  bounds_to_add.append(bounds(xx,yy,[blocks[f'{code}_{i}'] for i in range(1,5)],.65))
 ext=bounds(x,y,masks,.65)
 ext=(min(ext[0],poly[:,0].min()-.4,*[b[0] for b in bounds_to_add]),max(ext[1],poly[:,0].max()+.4,*[b[1] for b in bounds_to_add]),min(ext[2],poly[:,1].min()-.4,*[b[2] for b in bounds_to_add]),max(ext[3],poly[:,1].max()+.4,*[b[3] for b in bounds_to_add]))
 from matplotlib.ticker import MaxNLocator
 checks=[]
 for num in [11,12]:
  f,axs=plt.subplots(1,2,figsize=(127*mm,84*mm));f.subplots_adjust(.082,.20,.994,.94,wspace=.12)
  for j,(a,code) in enumerate(zip(axs,codes)):
   hpd(a,x,y,panels[code],cell,'99' if num==12 else 'all');a.contour(xx,yy,old['uns'].astype(float),levels=[.5],colors='.45',linewidths=.38)
   a.plot(poly[:,0],poly[:,1],c='.2',ls='--',lw=.7);geoaxis(a,ext,arc)
   if num==12:
    labels=[]
    for rk in range(1,5):
     m=blocks[f'{code}_{rk}'];jj,ii=np.where(m);xp=xx[ii];yp=yy[jj];inside=(xp>ext[0])&(xp<ext[1])&(yp>ext[2])&(yp<ext[3]);assert inside.all();checks.append([code,rk,len(jj),int(inside.sum())])
     a.contour(xx,yy,m.astype(float),levels=[.5],colors='k',linewidths=.72);labels.append((xp.mean(),yp.mean(),rk))
    # Give each rank a separate vertical position in the clear right margin.
    ordered=sorted(labels,key=lambda v:v[1]);tx=ext[1]-.06*(ext[1]-ext[0]);adj=[];gap=(ext[3]-ext[2])*.055
    for _,yp,_ in ordered:adj.append(max(yp,adj[-1]+gap if adj else ext[2]+gap))
    for k in reversed(range(len(adj))):adj[k]=min(adj[k],adj[k+1]-gap if k+1<len(adj) else ext[3]-.8*gap)
    for (xp,yp,rk),ty in zip(ordered,adj):
     a.annotate(str(rk),(xp,yp),xytext=(tx,ty),ha='center',va='center',fontsize=6,bbox=dict(boxstyle='circle,pad=.14',fc='white',ec='.25',lw=.4),arrowprops=dict(arrowstyle='-',lw=.42,color='.2',shrinkA=1.8,shrinkB=.5))
   letter(a,'ab'[j]);a.set_title([r'$D_{Bias}$',r'$D_{BTO}$'][j],fontsize=7)
   if j:a.tick_params(labelleft=False)
  items=keys() if num==11 else [Patch(fc=colors[0],ec='.65'),Patch(fc='none',ec='.12')]
  desc=['50%','90%','99%'] if num==11 else ['99% of unsearched probability','Ranked 2,500 km² block']
  legend(f,[*items,handle('-','.45',.42),handle('--'),handle()],desc+['Searched area','Inferred Ocean Infinity area','7th arc'],3,size=6)
  export(f,out,'Fig-'+str(num)+('-Suomi-unsearched-ground' if num==11 else '-Suomi-ranked-search-blocks'))
 pd.DataFrame(checks,columns=['D','rank','cells','cells_in_figure']).to_csv(results/'Figure-12-extent-check.csv',index=False)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=root/'paper/results');p.add_argument('--output',type=Path,default=root/'paper/figures');p.add_argument('--skip-ranking',action='store_true');a=p.parse_args()
 fig2(a.results,a.output);fig2(a.results,a.output,draft_waypoints=True);fig6(a.results,a.output);maps(a.results,a.output,not a.skip_ranking)
