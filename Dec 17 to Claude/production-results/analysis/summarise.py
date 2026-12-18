"""Combine independent seeds for the December Run J paper figures.

Use --seeds with a separate --output for a development check. The production
entry point requires all sixteen original core and terminal verification files.
"""
import argparse,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root));import assess_components as ac
codes=['D7','D8','D9','D10']
def weights(l):
 a=np.asarray(l,dtype=float);ok=np.isfinite(a);w=np.zeros_like(a)
 if not ok.any():raise ValueError('No finite likelihood in ensemble')
 w[ok]=np.exp(a[ok]-logsumexp(a[ok]));return w
def quantiles(a,w,quant):
 ok=np.isfinite(a)&(w>0);ind=np.argsort(a[ok]);return np.interp(quant,np.cumsum(w[ok][ind])/w[ok].sum(),a[ok][ind])
def hpd_at(mass,cell,iy,ix):
 den=mass/cell;peak=np.unravel_index(np.argmax(den),den.shape)
 return 100*float(mass[den>=den[iy,ix]].sum()),float(den[iy,ix]/den[peak]),float(ac.y[peak[0]]),float(ac.x[peak[1]])
def dist_nm(lat,lon):
 p,q=np.deg2rad(lat),np.deg2rad(-33.);d=2*np.arcsin(np.sqrt(np.sin((p-q)/2)**2+np.cos(p)*np.cos(q)*np.sin(np.deg2rad(lon-100.28)/2)**2))
 return 6371*d/1.852
def weight_sum(l):
 return logsumexp(np.where(np.isfinite(l),l,-np.inf))
def run(n,src,out):
 out.mkdir(parents=True,exist_ok=True);seed_ids=np.arange(1,n+1)
 air=[np.load(src/f'seed-{i:02d}-air.npz') for i in seed_ids]
 ae=np.array([float(a['log_evidence']) for a in air]);aw=weights(ae)
 h=sum(w*a['mass'] for w,a in zip(aw,air));lat=air[0]['latitude'];xb=air[0]['band']
 pd.DataFrame(dict(latitude_S=lat,density_per_degree=gaussian_filter1d(h,2)/.05)).to_csv(out/'airborne-latitude.csv',index=False)
 mins=np.array([a['min_chi2'] for a in air]);mn=mins.min(0);mn[~np.isfinite(mn)]=np.nan
 pd.DataFrame(dict(latitude_S=xb,min_chi2=mn,seeds_present=np.isfinite(mins).sum(0),particles=np.array([a['counts'] for a in air]).sum(0))).to_csv(out/'airborne-fit.csv',index=False)
 pd.DataFrame(dict(seed=seed_ids,air_log_evidence=ae,air_posterior_share=aw,air_row_ESS=[float(a['row_ess']) for a in air])).to_csv(out/'airborne-seed-weights.csv',index=False)
 for a in air:a.close()
 parts=[]
 for i in seed_ids:
  with np.load(src/f'seed-{i:02d}-impact.npz') as z:parts.append(pd.DataFrame({k:z[k] for k in z.files}))
 df=pd.concat(parts,ignore_index=True);del parts
 la=df.lat.to_numpy(dtype=float);lo=df.lon.to_numpy(dtype=float);dist=dist_nm(la,lo);near=dist<=50;seeds=df.seed.to_numpy();ke=df.ke.to_numpy();miss=df.miss.to_numpy();uns=df.unsearched.to_numpy();ref=df.inside_R99.to_numpy()
 s,d=ac.regions.arc_frame(la,lo);di=np.searchsorted(ac.db,d,'right')-1;si=np.searchsorted(ac.sb,s,'right')-1
 shape=(len(ac.db)-1,len(ac.sb)-1);good=(di>=0)&(di<shape[0])&(si>=0)&(si<shape[1]);ij=di[good]*shape[1]+si[good]
 iy=np.abs(ac.y+33.).argmin();ix=np.abs(ac.x-100.28).argmin();mr=[];kin=[];table=[];checks=[];curves={};maps={}
 dfields=dict(flight=0.,finds_only=df.finds.to_numpy(),drift=df.drift.to_numpy(),post_search=df.drift.to_numpy()+np.log(miss),drift_photo=df.drift_photo.to_numpy())
 for code in codes:
  base=df[code].to_numpy(dtype=float);w0=weights(base);energy=quantiles(ke,w0,[.05,.5,.95]);qdrop=[quantiles(ke,w0*(seeds!=i),[.5])[0] for i in seed_ids] if n>1 else [energy[1]]
  kin.append(dict(D=code,p05_GJ=energy[0],median_GJ=energy[1],p95_GJ=energy[2],band_pct=100*w0[(ke>=5.6)&(ke<=12.73)].sum(),omit_one_median_min=min(qdrop),omit_one_median_max=max(qdrop)))
  for stage,factor in dfields.items():
   lw=base+factor;w=weights(lw)
   hs=np.bincount(ij,weights=w[good],minlength=np.prod(shape)).reshape(shape)
   density=map_coordinates(gaussian_filter(hs,(1.5,2.4)),ac.coords,order=1,mode='constant',cval=0);mass=density*ac.cell;mass/=mass.sum()
   hpd,rd,py,px=hpd_at(mass,ac.cell,iy,ix);q=quantiles(-la,w,[.05,.5,.95]);shares=np.bincount(seeds,weights=w,minlength=n+1)[1:]
   mr.append(dict(D=code,stage=stage,p05_S=q[0],median_S=q[1],p95_S=q[2],peak_lat=py,peak_lon=px,lyne_HPD_pct=hpd,lyne_relative_density=rd,within_50NM_Lyne_pct=100*w[near].sum(),row_ESS=1/(w@w),seed_ESS=1/(shares@shares),largest_seed=int(np.argmax(shares)+1),largest_seed_share=shares.max(),in_arc_grid_pct=100*w[good].sum(),in_geographic_grid_pct=100*w[(la>=ac.y[0]-.0125)&(la<ac.y[-1]+.0125)&(lo>=ac.x[0]-.0125)&(lo<ac.x[-1]+.0125)].sum(),drift_posterior_photo_domain_pct=100*weights(base+df.drift.to_numpy())[~np.isnan(df.drift_photo.to_numpy())].sum()))
   key=code+'_'+stage;maps[key]=mass.astype('f4');curves[key]=gaussian_filter1d(np.histogram(-la,np.arange(-.025,70.001,.05),weights=w)[0],7)/.05
   if stage in ['flight','drift','post_search']:
    for i in seed_ids:
     hp=root/'diagnostics'/f'seed-{i:02d}-histograms.npz'
     if not hp.is_file():continue
     with np.load(hp) as z:
      lz=weight_sum(lw[seeds==i]);other=float(z[key+'_lz'])
      if not np.isclose(lz,other,rtol=0,atol=5e-5):raise ValueError(f'Independent weight mismatch {key}, seed {i}: {lz} versus {other}')
      checks.append([i,key,lz,other])
   if stage in ['drift','drift_photo']:
    z=float(w@miss);pa=w@((miss-uns)*ref)/z;pb=w@(uns*ref)/z;pc=w@(miss*~ref)/z
    assert np.isclose(pa+pb+pc,1,atol=1e-9)
    table.append(dict(stage=stage,D=code,Z=z,PA=pa,PB=pb,PC=pc))
 pd.DataFrame(mr).to_csv(out/'impact-summary.csv',index=False);pd.DataFrame(kin).to_csv(out/'impact-energy.csv',index=False)
 pd.DataFrame(checks,columns=['seed','case','row_log_evidence','histogram_log_evidence']).to_csv(out/'independent-weight-check.csv',index=False)
 t=pd.DataFrame(table);groups=[]
 for group,v in t.groupby('stage',sort=False):
  v=v.copy();v['treatment_weight']=v.Z/v.Z.sum();w=v.treatment_weight.to_numpy()
  mix=dict(stage=group,D='Mixture',Z=v.Z.mean(),PA=w@v.PA,PB=w@v.PB,PC=w@v.PC,treatment_weight=1.)
  v=pd.concat([v,pd.DataFrame([mix])],ignore_index=True);cols=['Z','PA','PB','PC','treatment_weight'];v[cols]*=100;groups.append(v)
 pd.concat(groups,ignore_index=True).rename(columns={k:k+'_pct' for k in cols}).to_csv(out/'Table-1.csv',index=False)
 np.savez_compressed(out/'impact-maps.npz',x=ac.x,y=ac.y,**maps)
 pd.DataFrame(dict(latitude_S=lat,**curves)).to_csv(out/'impact-latitude.csv',index=False)
 (out/'counts.json').write_text(json.dumps(dict(seeds=n,flight_particles=n*3500000,evaluated_impact_rows=sum(json.loads((root/'terminal'/f'seed-{i:02d}'/'verified.json').read_text())['rows'] for i in seed_ids),admitted_impact_rows=len(df),airborne_seed_ESS=1/np.sum(aw**2)),indent=2))
 print('Validated pooled summaries',n,'seeds;',len(df),'eligible impact rows',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--seeds',type=int,default=16);p.add_argument('--output',type=Path);p.add_argument('--source',type=Path);a=p.parse_args()
 source=a.source or Path((root/'logs/terminal-work-path').read_text().strip())/'paper'
 if a.seeds!=16 and not a.output:raise ValueError('Partial-seed checks require a separate directory')
 for i in range(1,a.seeds+1):
  for stage in ['air','impact']:
   while not (source/f'seed-{i:02d}-{stage}.npz').is_file():time.sleep(5)
 run(a.seeds,source,a.output or root/'paper/results')
