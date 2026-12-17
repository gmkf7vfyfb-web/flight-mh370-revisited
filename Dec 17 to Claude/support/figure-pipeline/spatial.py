from common import *
from scipy.ndimage import map_coordinates
obs=setup()
H=ROOT/'search/inputs'
old=np.load(H/'trajectory_weights.npz')
la=old['latitude_deg'].astype(float);lo=old['longitude_deg'].astype(float)
from prior_inputs import drift_scores
ll=drift_scores(pd.read_csv(H/'drift35-node-log-likelihoods-finds-and-populated-australia-2026-11-22.csv'),la,lo)['drift']
geom=reg.GridMap(la,lo,False)
pre=lambda d:normalize(old['log_weight_'+d].astype(float)+ll)
reg99=geom.region(geom.interp(pre('D10')),.99,True)
print('Fixed area',geom.cell[reg99].sum(),flush=True)
def measures(w,m,u,inside):
 Z=w@m
 return np.array([Z,w@((m-u)*inside)/Z,w@(u*inside)/Z,w@(m*~inside)/Z])
target=np.array([[14.8,35.6,21.4,43.0],[11.4,48.1,27.9,24.0],[9.2,62.4,23.5,14.0],[7.6,77.,16.7,6.3]])
m,u=obs(la,lo);inside=geom.membership(reg99)
for i,d in enumerate(DS):
 w=pre(d); z=w@m
 am=geom.interp(w*(m-u));b=geom.interp(w*u);t=1-w@u/z
 print('Baseline',d,np.round(measures(w,m,u,inside)*100,2),np.round(100*np.array([z,t*am[reg99].sum(),(1-t)*b[reg99].sum(),1-t*am[reg99].sum()-(1-t)*b[reg99].sum()]),2),flush=True)
# Reuse common geography, with identical cell lookup and arc smoothing for each ensemble.
def attach(g,lat,lon):
 s,d=reg.arc_frame(lat,lon)
 si=np.floor((s-g.sb[0])/5).astype(int);di=np.floor((d-g.db[0])/2).astype(int)
 g.keep=(si>=0)&(si<g.hist_shape[1])&(di>=0)&(di<g.hist_shape[0]);g.index=di[g.keep]*g.hist_shape[1]+si[g.keep]
 g.ix=np.floor((lon-(g.gx[0]-.0125))/.025).astype(int);g.iy=np.floor((lat-(g.gy[0]-.0125))/.025).astype(int);g.onmap=(g.ix>=0)&(g.ix<len(g.gx))&(g.iy>=0)&(g.iy<len(g.gy))
by=[]; en=[]; modes=[]; footprint=[];tables=[]
xx,yy=np.meshgrid(geom.gx,geom.gy);S,DIST=reg.arc_frame(yy.ravel(),xx.ravel())
np.savez_compressed(ROOT/'geo.npz',x=geom.gx,y=geom.gy,u=geom.unswept.astype('f'),cell=geom.cell.astype('f'),s=S.reshape(geom.shape).astype('f'),dist=DIST.reshape(geom.shape).astype('f'),ref=reg99)
for fam in ['df','waypoints']:
 for pix in [True,False]:
  name=case(fam,pix).name
  df=pd.read_pickle(ROOT/(name+'.pkl'));lat=df.lat.values.astype(float);lon=df.lon.values.astype(float);ke=df.ke.values.astype(float);seed=df.seed.values
  attach(geom,lat,lon);m,u=obs(lat,lon);inside=geom.membership(reg99); maps={}
  for d in DS:
   for st in ['flight','drift']:
    w=normalize(df[d].values+(df.drift.values if st=='drift' else 0.))
    g=geom.interp(w);maps[d+st]=g.astype('f')
    j,i=np.unravel_index(np.argmax(g/geom.cell),g.shape)
    modes.append(dict(family=fam,pixel=pix,D=d,stage=st,mode_lat=geom.gy[j],mode_lon=geom.gx[i],median_s=quant(-lat,w,.5),ess=1/(w@w),largest_seed=max(w[seed==k].sum() for k in set(seed))))
    if st=='flight':
     def eg(v):
      return quant(ke,v,[.05,.5,.95])
     en.append(dict(family=fam,pixel=pix,D=d,q05=eg(w)[0],median_GJ=eg(w)[1],q95=eg(w)[2],band_pct=100*w[(ke>=5.6)&(ke<=12.73)].sum(),omit_one_medians=' / '.join('%.3f'%eg(w*(seed!=k))[1] for k in sorted(set(seed)))))
    if st=='drift':
     z=w@m; wpost=w*m/z
     # Historical table is defined on smoothed masses; retain direct-row diagnostic too.
     A=1-w@u/z
     gA=geom.interp(w*(m-u));gB=geom.interp(w*u)
     _,pa,pb,_ = measures(w,m,u,inside)
     by.append(dict(family=fam,pixel=pix,D=d,Z=z,A=pa,B=pb,C=1-pa-pb,raw_a=measures(w,m,u,inside)[1],row_ESS=1/(wpost@wpost)))
     maps[d+'post']=geom.interp(wpost).astype('f')
     np.savez_compressed(ROOT/(name+'-'+d+'-planning.npz'),lat=lat,lon=lon,w=wpost,seed=seed)
  np.savez_compressed(ROOT/(name+'-spatial.npz'),**maps)
  print(name,'done',flush=True)
pd.DataFrame(by).to_csv(ROOT/'table-values.csv',index=False)
pd.DataFrame(en).to_csv(OUT/'Suomi-impact-energy.csv',index=False)
pd.DataFrame(modes).to_csv(OUT/'Suomi-impact-modes.csv',index=False)
