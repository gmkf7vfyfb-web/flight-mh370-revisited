from common import *
from reweight_impact import photo_grids,photo_terms
from scipy.ndimage import map_coordinates
from scipy.stats import rankdata
obs=setup();g0=np.load(ROOT/'geo.npz');gx=g0['x'];gy=g0['y'];ref=g0['ref']
def inside(la,lo):
 ix=np.floor((lo-gx[0]+.0125)/.025).astype(int);iy=np.floor((la-gy[0]+.0125)/.025).astype(int)
 a=np.zeros(len(la),bool);sel=(ix>=0)&(ix<len(gx))&(iy>=0)&(iy<len(gy));a[sel]=ref[iy[sel],ix[sel]];return a
rows=[];srows=[];photoout=[];obsair=[]
grid=pd.read_csv(P/'expanded/expanded-drift35.csv').query("part=='full' and australia!='finds only'")
# Use the documented main 25 NM /20 day file.
main=P/'results/drifter-joint-scores.csv'
if main.exists():pg=photo_grids(pd.read_csv(main))
else:raise ValueError('Main photo likelihood missing')
for fam in ['df','waypoints']:
 for pix in [False,True]:
  key=case(fam,pix).name;df=pd.read_pickle(ROOT/(key+'.pkl'));la=df.lat.values.astype(float);lo=df.lon.values.astype(float);seeds=df.seed.values;m,u=obs(la,lo);mask=inside(la,lo)
  h=case(fam,pix)
  for seed in [None,11,12,13,14]:
   vals=[];base=(seeds!=seed) if seed is not None else np.ones(len(seeds),bool)
   for d in DS:
    w=normalize(np.where(base,df[d].values+df.drift.values,-np.inf));z=w@m;a=w@((m-u)*mask)/z;b=w@(u*mask)/z;vals.append([z,a,b,1-a-b]);srows.append([fam,pix,seed or 0,d,z,a,b,1-a-b])
   v=np.array(vals);wt=v[:,0]/v[:,0].sum();mix=wt@v[:,1:];srows.append([fam,pix,seed or 0,'Mixture',v[:,0].mean(),*mix])
  for d in ['D7','D10']:
   f=levels(grid,la,lo);ll=df[d].values;xy=np.c_[la,lo];ph=[f[k]+photo_terms(pg,k,xy) for k in ['globcurrent','glorys12']]
   with np.errstate(invalid='ignore'):pl=np.logaddexp(*ph)-np.log(2)
   chord=np.linalg.norm(xyz(la,lo)-xyz([-33],[100.28]),axis=1);radius=2*6371*np.arcsin(np.minimum(1,chord/12742))/1.852
   # Identical 0.025 degree arc-coordinate density mapper and HPD ordering used in main maps.
   rg=reg.GridMap(la,lo,False);iy=int(np.floor((-33-rg.gy[0]+.0125)/.025));ix=int(np.floor((100.28-rg.gx[0]+.0125)/.025))
   wbase=normalize(ll+df.drift.values)
   for nm,factor in [('Flight',0.),('Drift',df.drift.values),('Drift and RNZAF photo',pl)]:
    w=normalize(ll+factor);mass=rg.interp(w);dens=mass/rg.cell;rank=mass[dens>=dens[iy,ix]].sum()
    local=w[radius<=50];dr=100*local.sum();lom=[100*w[(seeds!=s)&(radius<=50)].sum()/w[seeds!=s].sum() for s in range(11,15)]
    photoout.append([fam,pix,d,nm,quant(-la,w,.5),100*rank,dr,min(lom),max(lom),1/(w@w),local.max()/local.sum() if local.sum() else 0.,100*wbase[~np.isfinite(pl)].sum()])
  arr=[];evi=[]
  for s in range(11,15):
   path=h/'bto-bfo'/f'seed-{s}';v=np.load(path/'final.npy',mmap_mode='r');w=v[:,0];ok=w>0
   ar=np.array([-v[ok,1],np.log(w[ok]/w.sum())+json.loads((path/'diagnostics.json').read_text())['log_evidence'],np.full(ok.sum(),s)]).T;arr.append(ar)
  arr=np.vstack(arr);ww=normalize(arr[:,1]);zz=[quant(arr[:,0],ww*(arr[:,2]!=s),.5) for s in range(11,15)]
  obsair.append([fam,pix,*quant(arr[:,0],ww,[.05,.5,.95]),min(zz),max(zz)])
cols=['family','pixel','omitted_seed','D','Z','PA','PB','PC'];sl=pd.DataFrame(srows,columns=cols);sl.iloc[:,4:]*=100;sl.to_csv(OUT/'Suomi-Table-1-seed-sensitivity.csv',index=False)
pd.DataFrame(photoout,columns=['family','pixel','D','evidence','median_S','Lyne_percentile','mass_50NM_pct','omit_one_low_50NM_pct','omit_one_high_50NM_pct','ESS','largest_local_share','drift_mass_with_no_finite_photo_likelihood_pct']).to_csv(OUT/'Suomi-Lyne-and-RNZAF.csv',index=False)
pd.DataFrame(obsair,columns=['family','pixel','p05_S','median_S','p95_S','omit_one_lo_median_S','omit_one_hi_median_S']).to_csv(OUT/'Suomi-airborne-summary.csv',index=False)
