"""Impact energies and conditional acoustic forecasts, using every eligible production impact."""
from pathlib import Path
import argparse,json,sys
import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from pyproj import Geod
from plot_maps import root,assets,mm,legend,handle,keys,letter,export,hpd,plt
from summarise import weights,quantiles
labels=['Cape Leeuwin','Perth Canyon','SW Amsterdam','SE Indian Ridge','Portland','Scott Reef','MAD','NCRO','WKER','Diego Garcia South']
station_keys=['H01W','PerthCanyon','SWAMS3','SSEIR','Portland','ScottReef','MAD','NCRO','WKER','H08S']
geod=Geod(ellps='WGS84')
def scale(k,v):return np.maximum((k+v)/(0.9+.8164),1e-15)
def coordinates(lat,lon):return np.c_[lat*111,lon*92]
def energygrid(lat,ke,w,lb,eb):
 ok=(ke>0)&np.isfinite(ke+lat)&(w>0);h=np.histogram2d(lat[ok],np.log10(ke[ok]),bins=(lb,eb),weights=w[ok])[0];assert h.sum()>.995
 return gaussian_filter(h,(1.2,1.3))
def contour_limits(lb,eb,fields):
 left,right,bottom,top=-41.,-23.,.18,17.
 counts=[]
 for field in fields:
  sorted_values=np.sort(field.ravel())[::-1]
  threshold=sorted_values[np.searchsorted(np.cumsum(sorted_values),.99*field.sum())]
  ix,iy=np.where(field>=threshold)
  left=min(left,lb[ix.min()]-.15);right=max(right,lb[ix.max()+1]+.15)
  bottom=min(bottom,10**(eb[iy.min()]-.025));top=max(top,10**(eb[iy.max()+1]+.025))
  counts.append((ix,iy))
 return (left,right,bottom,top),counts
def set_contour_limits(axis,extent):
 left,right,bottom,top=extent
 xt=np.arange(4*np.ceil(left/4),right+.001,4)
 axis.set_xticks(xt,[f'{-v:g}' for v in xt]);axis.set(xlim=(left,right),ylim=(bottom,top))
def energy_axis(a,lb,eb,m):
 lx=(lb[1:]+lb[:-1])/2;e=10**((eb[1:]+eb[:-1])/2)
 hpd(a,lx,e,m.T,np.ones_like(m.T));a.set_yscale('log');a.set(xlim=(-41,-23),ylim=(.18,17),xlabel='Impact latitude (°S)')
 a.set_xticks([-40,-36,-32,-28,-24],['40','36','32','28','24']);a.set_yticks([.3,1,3,10],['0.3','1','3','10']);a.grid(True,lw=.33,color='.85');a.set_axisbelow(True);a.minorticks_off();a.spines[['top','right']].set_visible(False)
def energy(df,res,out):
 lb=np.arange(-50.125,-9.8,.25);eb=np.arange(-2.5,1.56,.05);lat=df.lat.to_numpy(dtype=float);ke=df.ke.to_numpy(dtype=float)
 f,aa=plt.subplots(1,3,figsize=(127*mm,72*mm));f.subplots_adjust(.1,.27,.944,.948,wspace=.16)
 style=['-','--',':','-.'];cols=['k','.45','.3','.15'];fields={};q=np.linspace(.001,.999,700)
 for j,code in enumerate(['D7','D8','D9','D10']):
  w=weights(df[code]);quant=quantiles(ke,w,q);fields[code+'quantiles']=quant
  aa[2].plot(q,quant,ls=style[j],c=cols[j],lw=.88)
  if code in ['D7','D10']:
   idx=0 if code=='D7' else 1;field=energygrid(lat,ke,w,lb,eb);fields[code]=field;energy_axis(aa[idx],lb,eb,field);letter(aa[idx],'ab'[idx])
 ext,count=contour_limits(lb,eb,[fields['D7'],fields['D10']])
 for ax in aa[:2]:set_contour_limits(ax,ext)
 checked=[]
 x_centres=(lb[1:]+lb[:-1])/2;e_centres=10**((eb[1:]+eb[:-1])/2)
 for code,ax,(ix,iy) in zip(['D7','D10'],aa[:2],count):
  left,right=ax.get_xlim();bottom,top=ax.get_ylim()
  shown=(x_centres[ix]>left)&(x_centres[ix]<right)&(e_centres[iy]>bottom)&(e_centres[iy]<top)
  assert shown.all()
  checked.append(dict(D=code,HPD_99_cells=len(ix),visible_HPD_99_cells=int(shown.sum()),southern_latitude=left,northern_latitude=right,min_energy_GJ=bottom,max_energy_GJ=top))
 pd.DataFrame(checked).to_csv(res/'Figure-8-9-extent-check.csv',index=False)
 aa[0].set_ylabel('Impact kinetic energy (GJ)');aa[1].tick_params(labelleft=False)
 a=aa[2];ref=pd.read_csv(assets/'sources/nine-aircraft-all-rows-energy-and-first-look-2026-11-24.csv').drop_duplicates('aircraft').sort_values('kinetic_energy_total_MJ')
 for j,(_,r) in enumerate(ref.iterrows()):
  xpos=(j+.5)/len(ref);v=r.kinetic_energy_total_MJ/1000;lo=r.kinetic_energy_total_MJ_low/1000;hi=r.kinetic_energy_total_MJ_high/1000
  if np.isfinite(lo+hi) and lo>0 and hi>=lo:
   a.vlines(xpos,lo,hi,lw=.55,color='k');a.hlines([lo,hi],xpos-.014,xpos+.014,lw=.55,color='k')
  a.plot(xpos,v,marker='o',ms=2.8,ls='',mfc='white' if r.aircraft=='AB Aviation 1103' else 'black',mec='k',mew=.45,clip_on=False)
 order_values=np.array([fields[code+'quantiles'] for code in ['D7','D8','D9','D10']])
 reference_values=ref[['kinetic_energy_total_MJ_low','kinetic_energy_total_MJ','kinetic_energy_total_MJ_high']].to_numpy(dtype=float)/1000
 positive=reference_values[np.isfinite(reference_values)&(reference_values>0)]
 vmin=min(.18,float(positive.min())/1.15,float(order_values.min())/1.05)
 vmax=max(17.,float(positive.max())*1.1,float(order_values.max())*1.05)
 a.set(xlim=(0,1),ylim=(vmin,vmax),yscale='log',xlabel='Cumulative probability')
 yt=10.**np.arange(np.ceil(np.log10(vmin)),np.floor(np.log10(vmax))+1)
 a.set_yticks(yt,[f'{v:g}' for v in yt]);a.yaxis.tick_right();a.spines['left'].set_visible(False);a.set_xticks([0,.5,1]);a.grid(True,lw=.33,c='.85');a.minorticks_off();a.spines['top'].set_visible(False);letter(a,'c')
 legend(f,[*keys(),*[handle(s,c) for s,c in zip(style,cols)],handle('',marker='o')],['50%','90%','99%',r'$D_{BTO}$',r'$D_{R600}$',r'$D_{Observed}$',r'$D_{Bias}$','Nine aircraft (Kadri, 2024)'],4,size=6)
 export(f,out,'Fig-08-Suomi-impact-energy');np.savez_compressed(res/'Figure-8-fields.npz',lat_edges=lb,logenergy_edges=eb,quantile_probabilities=q,**fields)
 return lb,eb,fields['D10'],ext
def acoustic(df,res,out,bins):
 R=root.parent/'hydro-noise-30nov/results';T=root.parent/'hydro-window-tests-01dec/data'
 b=np.load(R/'posterior_comparisons.npz');orig=np.load(Path.home()/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
 la0=orig['latitude_deg'];lo0=orig['longitude_deg'];t0=orig['impact_s_after_001929'];k0=orig['kinetic_energy_j']/1e9;v0=orig['vertical_kinetic_energy_j']/1e9
 xy=coordinates(la0,lo0);good=np.isfinite(xy.sum(1)+t0+k0+v0)&(k0>0);ids=np.flatnonzero(good);tree=cKDTree(np.c_[xy[ids]/12,t0[ids]/20])
 m=list(np.load(R/'six_sites.npz')['margins'].astype(float))
 for st in ['MAD','NCRO','WKER']:m.append(np.load(R/(st+'_narrow.npz'))['signal']-np.load(R/(st+'_local_panels.npz'))['noise'])
 m.append(b['diego_local_margin_db'].astype(float));m=np.array(m)
 transfer={}
 for j,key in enumerate(station_keys):
  path=T/f'transfer_{key}.npz'
  if path.exists():
   with np.load(path) as tr:
    transfer[j]=(float(tr['station_lon']),float(tr['station_lat']),RegularGridInterpolator((tr['az'],tr['rng']),tr['power_transfer_dB'],bounds_error=False,fill_value=np.nan),1025*1500*1e12/(4*np.pi)*tr['wake_J'].mean(0))
 def power(model,la,lo,sc):
  x,y,interp,ref=model;az,_,dist=geod.inv(np.full(len(la),x),np.full(len(la),y),lo,la);tr=interp(np.c_[az%360,dist])
  with np.errstate(divide='ignore',invalid='ignore'):return 10*np.log10((10**(tr/10)*ref).sum(1)*sc)
 wf=weights(df.D10);ok=np.isfinite(df.lat+df.lon+df.t_imp+df.ke+df.vke)&(df.ke>0)&(wf>0);retained=wf[ok].sum();df=df.loc[ok];w=wf[ok]/retained
 lat,lon,k,v,t=[df[c].to_numpy(dtype=float) for c in ['lat','lon','ke','vke','t_imp']]
 le=np.arange(np.floor(lat.min())-.5,np.ceil(lat.max())+.5,.25);ee=np.arange(-3,2.01,.05);lk=np.log10(k);mat=np.histogram2d(lat,lk,bins=(le,ee),weights=w)[0]
 sm=gaussian_filter(mat,(1.2,1.3));vals=np.sort(sm.ravel())[::-1];th=vals[np.searchsorted(vals.cumsum(),vals.sum()*.99)];soft=gaussian_filter((sm>=th).astype(float),(1.2,1.3))
 ij=(np.clip(np.searchsorted(le,lat)-1,0,len(le)-2),np.clip(np.searchsorted(ee,lk)-1,0,len(ee)-2))
 f99=w*soft[ij];f99/=f99.sum();band=(k>=5.6)&(k<=12.73);wb=f99*band;wb/=wb.sum()
 # The display draws 2,200 weighted points. All probability calculations use the full sample.
 plot_idx=np.random.default_rng(370).choice(len(wb),2200,p=wb);plot_count=np.zeros(2200,int)
 margin=np.array([0,1,3]);thresh=np.arange(-20.,15.01,.25);fractions=np.zeros((len(margin),5));curves=np.zeros((len(labels),len(thresh)))
 available=np.zeros(len(labels));donor_dist=np.empty(len(w));donor_time=np.empty(len(w));N=40000
 for i in range(0,len(w),N):
  sl=slice(i,i+N);ll,lo,k1,v1,t1=lat[sl],lon[sl],k[sl],v[sl],t[sl];pos=coordinates(ll,lo);_,idx=tree.query(np.c_[pos/12,t1/20]);don=ids[idx]
  sc=scale(k1,v1);refsc=scale(k0[don],v0[don]);delta=10*np.log10(sc/refsc);mar=m[:,don]+delta
  donor_dist[sl]=np.linalg.norm(pos-xy[don],axis=1);donor_time[sl]=abs(t1-t0[don])
  for j,model in transfer.items():mar[j]=m[j,don]+power(model,ll,lo,sc)-power(model,la0[don],lo0[don],refsc)
  ww=wb[sl]
  for j,y in enumerate(mar):
   inds=np.flatnonzero(np.isfinite(y));order=inds[np.argsort(y[inds])];cum=np.r_[0,np.cumsum(ww[order])];curves[j]+=cum[-1]-cum[np.searchsorted(y[order],thresh,side='right')];available[j]+=ww[inds].sum()
  for j,db in enumerate(margin):
   count=(mar>db).sum(0);fractions[j]+=[ww[count>=q].sum() for q in range(1,6)]
   if db==0:
    take=(plot_idx>=i)&(plot_idx<i+len(ww));plot_count[take]=count[plot_idx[take]-i]
 assert np.all(np.diff(fractions,axis=1)<=1e-10) and np.all(np.diff(fractions,axis=0)<=1e-10) and np.all(np.diff(curves,axis=1)<=1e-10)
 summary=pd.DataFrame(fractions*100,columns=[f'at_least_{i}_stations_pct' for i in range(1,6)]);summary.insert(0,'margin_dB',margin);summary.to_csv(res/'Figure-9-network.csv',index=False)
 pd.DataFrame(dict(margin_dB=thresh,**{name:curves[j]*100 for j,name in enumerate(labels)})).to_csv(res/'Figure-9-station-curves.csv',index=False)
 met=dict(retained_D10_weight=retained,energy_band_fraction=float(w[band].sum()),energy_band_fraction_in_99=float(f99[band].sum()),donor_km_quantiles=quantiles(donor_dist,f99,[.5,.95]).tolist(),donor_time_s_quantiles=quantiles(donor_time,f99,[.5,.95]).tolist(),usable_weight_by_station=dict(zip(labels,available)),missing_NEAMS_excluded=True,threshold_reference='station-specific screened local arrival background')
 (res/'Figure-9-coverage.json').write_text(json.dumps(met,indent=2))
 lb,eb,grid,extent=bins;f,aa=plt.subplots(1,2,figsize=(127*mm,67*mm));f.subplots_adjust(.094,.34,.978,.965,wspace=.35);a,bb=aa;energy_axis(a,lb,eb,grid);set_contour_limits(a,extent);a.set_ylabel('Impact kinetic energy (GJ)')
 mk=['o','o','s','^'];colors=['.83','.60','.33','k']
 for n in range(4):
  use=np.minimum(plot_count,3)==n;a.scatter(lat[plot_idx[use]],k[plot_idx[use]],s=2.3 if n<2 else 3.8,marker=mk[n],color=colors[n],lw=0,alpha=.65)
 for bd in [5.6,12.73]:a.axhline(bd,c='.2',lw=.5);a.annotate(f'{bd:g}',(extent[1]-.10,bd),ha='right',va='bottom',fontsize=5.3,bbox=dict(fc='white',ec='none',pad=.2))
 letter(a,'a');sty=['-','--',':','-.',(0,(5,2))];jj=np.argsort(-curves[:,np.flatnonzero(thresh==0)[0]],kind='stable')[:5]
 pd.DataFrame(dict(rank=np.arange(1,6),station=[labels[j] for j in jj],share_at_zero_margin_pct=100*curves[jj,np.flatnonzero(thresh==0)[0]])).to_csv(res/'Figure-9-displayed-stations.csv',index=False)
 for j,ls in zip(jj,sty):bb.plot(thresh,100*curves[j],ls=ls,lw=.8,c='.12')
 bb.set(xlim=(-20,15),ylim=(0,102),xlabel='Margin above background (dB)',ylabel='Share within energy band (%)');bb.grid(True,lw=.3,c='.84');bb.spines[['top','right']].set_visible(False);letter(bb,'b')
 legend(f,[*keys(),*[handle(s) for s in sty],*[handle('',c,marker=m1) for c,m1 in zip(colors,mk)]],['50%','90%','99%',*[labels[j] for j in jj],'0 sites','1 site','2 sites','3+ sites'],4,size=5.8)
 export(f,out,'Fig-09-Suomi-acoustic-forecast')
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--seeds',type=int,default=16);parser.add_argument('--source',type=Path);parser.add_argument('--results',type=Path,default=root/'paper/results');parser.add_argument('--output',type=Path,default=root/'paper/figures');args=parser.parse_args()
 source=args.source or Path((root/'logs/terminal-work-path').read_text().strip())/'paper';parts=[]
 for i in range(1,args.seeds+1):
  with np.load(source/f'seed-{i:02d}-impact.npz') as z:parts.append(pd.DataFrame({k:z[k] for k in ['D7','D8','D9','D10','lat','lon','ke','vke','t_imp']}))
 df=pd.concat(parts,ignore_index=True);del parts;grids=energy(df,args.results,args.output);acoustic(df,args.results,args.output,grids)
if __name__=='__main__':main()
