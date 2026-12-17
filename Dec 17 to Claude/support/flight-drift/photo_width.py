"""Change the drift uncertainty at the photographic epoch; use the same pairing with Réunion."""
from photo import *
from scipy.ndimage import gaussian_filter
z=np.load(ROOT/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
lat=z['latitude_deg'].astype(float);lon=z['longitude_deg'].astype(float)
tab=per_ocean_d35(pd.read_csv(tabfile),lat,lon);dh=distance_to_hole(lat,lon)<=50
def hpd_at_hole(weights):
 yy=np.arange(-70.,-.01,.1);xx=np.arange(50.,150.01,.1);yc=(yy[:-1]+yy[1:])/2;xc=(xx[:-1]+xx[1:])/2
 h=gaussian_filter(np.histogram2d(lat,lon,[yy,xx],weights=weights)[0],3)
 density=h/np.cos(np.radians(yc))[:,None]
 value=RegularGridInterpolator((yc,xc),density)([[-33.,100.28]])[0]
 return h[density>=value].sum()/h.sum()
rows=[]
for sig in [10,25,50]:
 grid=pd.read_csv('drifter-joint-scores.csv') if sig==25 else pd.concat([grid_scores(f,m,sig) for f,m in [('drift_V0_run1.npz','globcurrent'),('drift_GLORYS_V4_run1.npz','glorys12'),('drift_fine_GC_V0.npz','gc-fine')]],ignore_index=True)
 ss=[]
 for ocean in ['globcurrent','glorys12']:
  v=get_score(grid,lat,lon,ocean,'full')
  with np.errstate(invalid='ignore',divide='ignore'):ss.append(tab[ocean]+np.log(v['p_joint']/v['p_reunion_per_day']))
 with np.errstate(invalid='ignore'):q=np.logaddexp(*ss)-np.log(2)
 for d in ['D7','D10']:
  lw=z['log_weight_'+d]+q; ok=np.isfinite(lw); w=np.zeros(len(lw));w[ok]=np.exp(lw[ok]-logsumexp(lw[ok])); rows.append(dict(width_nm=sig,D=d,median_deg_s=quant(-lat,w),weight_50nm_hole=w[dh].sum(),ess=1/(w@w),largest_weight=w.max(),mass_at_higher_density=hpd_at_hole(w)))
pd.DataFrame(rows).to_csv('photo-width-sensitivity.csv',index=False)
