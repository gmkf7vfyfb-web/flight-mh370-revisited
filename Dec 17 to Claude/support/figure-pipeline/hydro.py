from common import *
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from pyproj import Geod
R=D/'hydro-noise-30nov/results'; T=D/'hydro-window-tests-01dec/data'; geod=Geod(ellps='WGS84')
b=np.load(R/'posterior_comparisons.npz'); orig=np.load(E/'end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
N0=len(b['flight_weight']); lat0=orig['latitude_deg'];lon0=orig['longitude_deg'];time0=orig['impact_s_after_001929'];ke0=orig['kinetic_energy_j']/1e9;kz0=orig['vertical_kinetic_energy_j']/1e9
w0=b['weight_in_99'].astype(float); w0/=w0.sum()
base=np.load(R/'six_sites.npz');names=['Cape Leeuwin','Perth Canyon','SW Amsterdam','SE Indian Ridge','Portland','Scott Reef'];keys=['H01W','PerthCanyon','SWAMS3','SSEIR','Portland','ScottReef']
m0=list(base['margins'].astype(float)); daily={}
for st in ['MAD','NCRO','WKER','NEAMS']:
 z=np.load(R/(st+'_narrow.npz'));sg=z['signal'].astype(float);daily[st]=sg-(np.nanmedian(z['hist']) if st=='NEAMS' else float(z['noise_daily']))
 if st!='NEAMS': n=np.load(R/(st+'_local_panels.npz'))['noise']; m0.append(sg-n);names.append(st);keys.append(st)
m0.append(b['diego_local_margin_db'].astype(float));names.append('Diego Garcia South');keys.append('H08S')
m0=np.array(m0)
scale=lambda k,v:np.maximum((k+v)/(0.9+.8164),1e-15)
data_cols=['lat','lon','t_imp','ke','vke','seed','w']
def frame(light):
 name=case('df',light);parts=[]
 for s in range(11,15):
  z=np.load(name.with_name(name.name+'-terminal')/f'final-{s}.npz');h=name/'bto-bfo'/f'seed-{s}/handoff-m0011/handoff.toml'
  logz=next(float(i.split()[-1]) for i in h.read_text().splitlines() if i.startswith('log_evidence = '))
  logw=z['lw'].astype(float)+z['C_g75']+z['D_D10']+logz;v=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(logw+z['lat']+z['ke'])&(z['ke']>0)
  parts.append(np.c_[z['lat'][v],z['lon'][v],z['t_imp'][v],z['ke'][v]/1e9,z['vke'][v]/1e9,np.full(v.sum(),s),logw[v]])
 x=pd.DataFrame(np.vstack(parts),columns=data_cols);x['w']=normalize(x.w);return x
def space(la,lo):return np.c_[la*111,lo*92]
# Acoustic-only transfer at the original location, archived noise and censoring at time of arrival.
# For French reference stations the coupled original simulation supplies both transfer and local availability.
geo0=space(lat0,lon0);ok=np.isfinite(geo0.sum(1)+time0+ke0+kz0)&(ke0>0)
ids=np.flatnonzero(ok);tree=cKDTree(np.c_[geo0[ids]/12,time0[ids]/20])
g0=cKDTree(geo0[ids]); held=ids[::29]; train=np.setdiff1d(ids,held); test_tree=cKDTree(np.c_[geo0[train]/12,time0[train]/20])
def sig(tr,la,lo,sc):
 n=len(la);az,_,dist=geod.inv(np.full(n,float(tr['station_lon'])),np.full(n,float(tr['station_lat'])),lo,la);q=np.c_[az%360,dist]
 dim=(tr['az'],tr['rng']); power=RegularGridInterpolator(dim,tr['power_transfer_dB'],bounds_error=False,fill_value=np.nan)(q)
 ref=1025*1500*1e12/(4*np.pi)*tr['wake_J'].mean(0)
 with np.errstate(divide='ignore',invalid='ignore'):
  return 10*np.log10((10**(power/10)*ref).sum(1)*sc)
labels2=['Cape Leeuwin','Perth Canyon','SW Amsterdam','MAD','[NEAMS]','Diego Garcia South']
# Use the six-station curve denominators and reference noise archived for draft panel b.
zD=np.load(R/'H08S_historical.npz');hist=np.sort(zD['clean'].ravel());hist=hist[np.isfinite(hist)]
def panelB(m,other,dg,ww):
 a=np.array([*m[:3],other['MAD'],other['NEAMS']]);dx=np.arange(-20,15.01,.25);out=[]
 for v in a:
  good=np.isfinite(v);o=np.argsort(v[good]);x=v[good][o];cw=np.r_[0,np.cumsum(ww[good][o])]
  out.append(100*(cw[-1]-cw[np.searchsorted(x,dx,side='right')]))
 out.append([100*np.dot(ww,np.where(np.isfinite(dg),np.searchsorted(hist,dg-t)/len(hist),0.)) for t in dx]);return dx,np.array(out)
def hpdweights(x):
 y=x.lat.to_numpy();v=x.ke.to_numpy();w=x.w.to_numpy();l=np.arange(np.floor(y.min())-.5,np.ceil(y.max())+.5,.25);eb=np.arange(-3,2.01,.05)
 ij=(np.searchsorted(l,y)-1,np.clip(np.searchsorted(eb,np.log10(v))-1,0,len(eb)-2))
 mat=np.histogram2d(y,np.log10(v),bins=[l,eb],weights=w)[0];sm=gaussian_filter(mat,(1.2,1.3));a=np.sort(sm.ravel())[::-1];th=a[np.searchsorted(a.cumsum(),a.sum()*.99)]
 ww=w*gaussian_filter((sm>=th).astype(float),(1.2,1.3))[ij];return ww/ww.sum()
out=[];validation=[];diagnostic=[]
for label in ['archive','control','Suomi']:
 if label=='archive':
  w=w0;ke=ke0;lat=lat0;mar=m0;aux=daily;dg=b['diego_predicted_SEL_db'];fw=b['flight_weight'];seed=orig['seed']
 else:
  x=frame(label=='Suomi');lat=x.lat.values;lo=x.lon.values;ke=x.ke.values;kz=x.vke.values;t=x.t_imp.values;seed=x.seed.values;fw=x.w.values;w=hpdweights(x)
  xy=space(lat,lo);dist,ix=tree.query(np.c_[xy/12,t/20]);idx=ids[ix];sc=scale(ke,kz);refsc=scale(ke0[idx],kz0[idx]);delta=10*np.log10(sc/refsc)
  mar=m0[:,idx]+delta;aux={k:v[idx]+delta for k,v in daily.items()};dg=b['diego_predicted_SEL_db'][idx]+delta
  for j,key in enumerate(keys):
   trp=T/('transfer_'+key+'.npz')
   if trp.exists():
    tr=np.load(trp); change=sig(tr,lat,lo,sc)-sig(tr,lat0[idx],lon0[idx],refsc)
    mar[j]=m0[j,idx]+change
    if key=='H08S':dg=b['diego_predicted_SEL_db'][idx]+change
  # Signed change retains NaN wherever the donor simulation lacked a usable recording.
  print(label,'weighted median donor separation, km and sec',quant(np.linalg.norm(xy-geo0[idx],axis=1),w,.5),quant(abs(t-time0[idx]),w,.5),flush=True)
 band=(ke>=5.6)&(ke<=12.73);wb=w*band;wb/=wb.sum()
 for group,mm in [('Ten recording sites',mar),('Original six sites',mar[:6]),('Original six plus Diego Garcia South',mar[[0,1,2,3,4,5,9]]),('Cape Leeuwin and Perth Canyon',mar[[0,1]])]:
  for region,weights in [('Whole 99% region',w),('Within band',wb),('Below 5.6 GJ',w*(ke<5.6))]:
   weights=weights/weights.sum()
   for margin in [0,1,3]:
    cnt=(mm>margin).sum(0);diagnostic.append([label,group,region,margin,100*weights[cnt>=1].sum(),100*weights[cnt>=2].sum(),100*weights[cnt>=3].sum()])
 for margin in [0,1,3]:
  count=(mar>margin).sum(axis=0);out.append(dict(case=label,threshold_db=margin,energy_band_percent=100*fw[band].sum()/fw.sum(),figure99_band_percent=100*w[band].sum(),at_least_one_pct=100*wb[count>=1].sum(),at_least_two_pct=100*wb[count>=2].sum(),at_least_three_pct=100*wb[count>=3].sum()))
 if label=='Suomi':
  rng=np.random.default_rng(370); ii=rng.choice(len(w),size=2200,p=wb);dx,cv=panelB(mar,aux,dg,wb)
  np.savez_compressed(ROOT/'acoustic-chart.npz',lat=lat[ii],ke=ke[ii],count=(mar[:,ii]>0).sum(0),dx=dx,curves=cv,names=labels2)
 if label=='archive':
  dx,cv=panelB(mar,aux,dg,wb);target=pd.read_csv(D/'hydro-band-localisation/panel-b-curves.csv')
  for k,st in enumerate(labels2):
   a=target[(target.station==st)&(target.margin_dB==0)].band_figure99_pct.iloc[0]
   validation.append((st,a,cv[k,np.argmin(abs(dx))]))
# Hold out original acoustic evaluations to assess donor approximation on network probabilities.
ds,ix=test_tree.query(np.c_[geo0[held]/12,time0[held]/20]);di=train[ix]; 
for m in [0,3]:
 w=w0[held]*((ke0[held]>=5.6)&(ke0[held]<=12.73));w/=w.sum()
 origc=(m0[:,held]>m).any(0); surrogate=(m0[:,di]+10*np.log10(scale(ke0[held],kz0[held])/scale(ke0[di],kz0[di]))>m).any(0)
 validation.append((f'held-out network, {m} dB',100*w@origc,100*w@surrogate))
pd.DataFrame(validation,columns=['diagnostic','reference_pct','recalculated_pct']).to_csv(OUT/'Suomi-acoustic-validation.csv',index=False)
pd.DataFrame(out).to_csv(OUT/'Suomi-acoustic-detection.csv',index=False)

pd.DataFrame(diagnostic,columns=['sample','network','denominator','margin_db','one_or_more_pct','two_or_more_pct','three_or_more_pct']).to_csv(OUT/'Suomi-acoustic-denominators.csv',index=False)
