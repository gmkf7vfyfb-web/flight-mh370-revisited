from artwork import *
import importlib.util
from matplotlib.colors import LogNorm

def fig5():
 sys.path.insert(0,str(ROOT/'sources'))
 import drift_debris_spread_strip_nov21 as strip
 dtype=np.dtype([(k,'u1') for k in ('release','env','cls','fate')]+[(k,'<f4') for k in ('day','bx','by','x0','y0','x1','y1','x2','y2')])
 models=[np.fromfile(ROOT/(s+'.bin'),dtype) for s in ['globcurrent','glorys12']]
 assert all(len(z)==40064 for z in models)
 bins=(np.arange(-50,5.01,.5),np.arange(15,165.01,.5))
 def calc(_,rel,k,days):
  maps=[]
  for z in models:
   be=np.isfinite(z['day'])&(z['day']<=days)
   def hist(la,lo):
    return np.histogram2d(la,lo,bins=bins)[0]/len(z)
   maps.append([hist(z['y'+str(k)],z['x'+str(k)]),hist(z['by'][be],z['bx'][be])])
  return np.mean(maps,axis=0)
 strip.grids_from=calc
 co=strip.gshhg_polys('/Users/pete/Downloads/mh370-ocean-data/gshhg/gshhs_l.b')
 finds=pd.read_csv(P/'expanded/items35.csv');assert len(finds)==35
 f,stats,h=strip.fig_strip2(None,co,0,[0,1,2],[365,730,1095],(92.2375,-35.3625),finds=finds,dates=['2015-03-08','2016-03-07','2017-03-07'])
 for j,a in enumerate(f.axes[:3]):
  a.plot(100.28,-33.,ls='',marker='D',ms=3.1,mfc='white',mec='black',mew=.65,zorder=8)
  if j==0:a.annotate('Lyne',(100.28,-33),xytext=(113,-43),fontsize=6.5,zorder=9,ha='center',bbox=dict(fc='white',ec='none',pad=.25,alpha=.9),arrowprops=dict(arrowstyle='-',lw=.55,shrinkA=0,shrinkB=2))
 f.set_figheight((h+3.6)*MM)
 for a in f.axes[:3]:
  loc=a.get_position(); a.set_position([loc.x0,(loc.y0*h+3.6)/(h+3.6),loc.width,loc.height*h/(h+3.6)])
 f.legends[0].get_texts()[2].set_text('Release point (Suomi\nflight-only peak)')
 pd.DataFrame(stats,columns=['afloat_in_display_fraction','first_beached_in_display_fraction'],index=[1,2,3]).rename_axis('year').to_csv(OUT/'Suomi-ocean-snapshots.csv')
 save(f,'Fig-05-Suomi-drift-release')

def score():
 rows=[]
 for fam in ['df','waypoints']:
  for seed in range(11,15):
   q=np.load(ROOT/(fam+'-chi')/'bto-bfo'/f'seed-{seed}'/'final.npy');q=q[q[:,0]>0]
   assert q.shape[1]==22 and np.isfinite(q[:,21]).all()
   t=pd.DataFrame({'band_s':np.floor(-q[:,1]*2)/2+.25,'min_chi2':q[:,-1]})
   u=t.groupby('band_s').min_chi2.agg(['min','size']).reset_index();u['family']=fam;u['seed']=seed;rows.append(u)
 d=pd.concat(rows);d.to_csv(OUT/'Suomi-SATCOM-fit-by-seed.csv',index=False);return d

def fig2():
 tab=pd.read_csv(Path.home()/'Downloads/lat0019-figures-v5/curves-lat0019-density-per-degree-v2.csv')
 tmin=score();fita=pd.read_csv(ROOT/'sources/fit-profile-davey-fuel-recorded-with-without-0011.csv').query("set=='all paths'")
 fitn=pd.read_csv(ROOT/'sources/fit_profile_runj_4families.csv')
 new={}
 for fam in ['df','waypoints']:
  for pix in [True,False]:
   p=np.load(ROOT/(case(fam,pix).name+'-air.npy'))
   new[fam,pix]=curve(p[:,0],normalize(p[:,1]),.1)
 dd=pd.DataFrame({'latitude_S':new['df',True][0],**{k+'_'+('Suomi' if p else 'control'):v[1] for (k,p),v in new.items()}})
 dd.to_csv(OUT/'Suomi-airborne-curves.csv',index=False)
 for wp,stem in [(True,'Fig-02-Suomi-with-waypoints'),(False,'Fig-02-Suomi-instead-of-waypoints')]:
  fig=plt.figure(figsize=(127*MM,110*MM));cropaxis(fig,[0,.146,.357,.850],'high2.png',(0,0,.357,.875))
  b=fig.add_axes([.450,.590,.266,.243]);c=fig.add_axes([.450,.213,.266,.276]);d=fig.add_axes([.811,.213,.171,.68]);dt=d.twiny()
  cols=list(tab.columns)
  # Draft traces and matched updated family contrast.
  specs=[(-tab[cols[0]],tab[cols[1]],'Davey et al. (2016)','--','k',.7),(-tab[cols[0]],tab[cols[2]],'Davey reproduction','-','.62',.9),(-tab[cols[0]],tab[cols[4]],'Davey + fuel (draft)','-','.32',1.0)]
  if wp:specs.append((-tab[cols[0]],tab[cols[-1]],'Waypoint/airway (draft)','-.','.38',.85))
  specs.append((*new['df',True],'Davey + fuel + Suomi','-','black',1.1))
  if wp:specs.append((*new['waypoints',True],'Waypoints + Suomi',(0,(1,1)),'black',.95))
  lines=[]
  for xx,yy,label,ls,col,lw in specs:
   h,=b.plot(xx,yy,ls=ls,c=col,lw=lw);c.plot(xx,np.where(yy>1e-6,yy,np.nan),ls=ls,c=col,lw=lw);lines.append(h)
  for a,xlim in [(b,(42,32)),(c,(42,20))]:
   a.set(xlim=xlim,xlabel='Latitude (°S)',ylabel='Density (per degree)');a.spines[['top','right']].set_visible(False);a.grid(True,lw=.35,color='.86');a.set_axisbelow(True)
  b.set_ylim(0,max(.60,1.06*max(np.max(np.asarray(v)[(np.asarray(z)>32)&(np.asarray(z)<42)]) for z,v,*_ in specs)));c.set_yscale('log');c.set_ylim(.0001,max(2.,b.get_ylim()[1]*1.1));c.set_yticks([.0001,.01,1],['0.0001','0.01','1']);c.minorticks_off();b.set_xticks([40,38,36,34,32]);c.set_xticks([40,35,30,25,20]);lab(b,'b');lab(c,'c')
  fig.legend(handles=lines,labels=[s[2] for s in specs],loc='lower center',bbox_to_anchor=(.578,.838),fontsize=6.0,handlelength=1.9,labelspacing=.12,handletextpad=.4)
  lat,dens=new['df',True];d.fill_betweenx(lat,0,dens,facecolor='.82',edgecolor='.4',lw=.48);d.set(ylim=(40.4,24),xlim=(0,max(.48,1.04*dens[(lat>24)&(lat<40.5)].max())),xlabel='Posterior density\n(per degree)');d.set_yticks([25,30,35,40],['25° S','30° S','35° S','40° S']);d.xaxis.set_major_locator(MultipleLocator(.25));d.spines['right'].set_visible(False);dt.spines['right'].set_visible(False);dt.set_xlabel('Smallest SATCOM\nchi-squared',fontsize=7.3,labelpad=1.5)
  dt.plot(fita['min'],-fita.lat_band_centre_deg,c='.52',lw=.7,ls='-.')
  vv=fitn[fitn.family=='Davey model + fuel'];dt.plot(vv.min_chi2,-vv.lat_band_centre_deg,c='.42',lw=.75,ls='--')
  dt.axvline(vv.min_chi2.min()+3.84,ls=':',c='.65',lw=.55)
  if 'no fuel' in ' '.join(fitn.family.unique()):
   v=fitn[fitn.family.str.contains('no fuel')];dt.plot(v.min_chi2,-v.lat_band_centre_deg,c='.58',lw=.6,ls='-.')
  for fam,ls in [('df','-')]+([('waypoints',(0,(1,1)))] if wp else []):
   yy=tmin[tmin.family==fam].groupby('band_s')['min'].min(); yy=yy.reindex(np.arange(23.75,40.76,.5));dt.plot(yy,yy.index,ls=ls,color='black',lw=.9)
  use=tmin.loc[tmin.band_s.between(24,40)&(tmin.family.isin(['df','waypoints'] if wp else ['df'])),'min'];top=max(18,np.ceil(use.quantile(.94)/5)*5);dt.set_xlim(0,top);dt.xaxis.set_major_locator(MultipleLocator(5));lab(dt,'d')
  hd=[L(c='.65'),Line2D([],[],color='black',marker='o',ms=3,mfc='white',lw=.7),*patches(),L('--'),Patch(fc='.82',ec='.4'),L('--','.45'),L('-','k')]
  tx=['Sampled routes','Lowest chi-squared route','50% region','90% region','99% region','Searched area','Suomi posterior density (d)','Draft + fuel fit (d)','Suomi fit (d)']
  hd.append(L('-.','.52'));tx.append('Draft no-fuel fit (d)')
  if wp:hd.append(L((0,(1,1))));tx.append('Waypoints + Suomi fit (d)')
  lg(fig,hd,tx,ncol=3,bbox_to_anchor=(.5,.006),fontsize=5.9);save(fig,stem)
if __name__=='__main__':fig5();fig2()
