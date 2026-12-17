from common import *
from matplotlib.path import Path as MPath
from scipy.ndimage import gaussian_filter
geo=np.load(ROOT/'geo.npz'); gx=geo['x'];gy=geo['y']; selx=(gx>84)&(gx<108);sely=(gy>-45)&(gy<-20);take=np.ix_(sely,selx);x=gx[selx];y=gy[sely];cell=geo['cell'][take].astype(float);s=geo['s'][take];d=geo['dist'][take];uns=geo['u'][take]>=1-1e-9
X,Y=np.meshgrid(x,y);ar=cell.shape;db=np.arange(-200,202,2);sb=np.arange(-350,1551,5)
ds=np.searchsorted(db,d.ravel(),'right')-1;ss=np.searchsorted(sb,s.ravel(),'right')-1
shape=len(db)-1,len(sb)-1;ok=(ds>=0)&(ds<shape[0])&(ss>=0)&(ss<shape[1]);idx=ds[ok]*shape[1]+ss[ok]
def agg(v):
 return np.bincount(idx,weights=v.ravel()[ok],minlength=np.prod(shape)).reshape(shape)
def integ(h):return np.pad(h.cumsum(0).cumsum(1),((1,0),(1,0)))
def rect(a,i,j):return a[i:,j:]-a[:-i,j:]-a[i:,:-j]+a[:-i,:-j]
area=integ(agg(cell))
old=pd.read_csv(ROOT/'blocks/block-cells.csv').query('min_unsearched_pct==95')
gt=json.loads((ROOT/'sources/oi_2025_26_inferred_searched_and_next_area.geojson').read_text())
poly=next(np.array(f['geometry']['coordinates'][0][0]) for f in gt['features'] if f['properties']['id']=='OI2025_inferred_next_area')
rows=[];oldrows=[]; plans=[];masks={}
for pix in [False,True]:
 name=case('df',pix).name
 for code,panel in [('D10','a'),('D7','b')]:
  z=np.load(ROOT/(name+'-'+code+'-planning.npz'));w=z['w']; xx=z['lon'];yy=z['lat'];seed=z['seed']
  ix=np.rint((xx-x[0])/.025).astype(int);iy=np.rint((yy-y[0])/.025).astype(int)
  valid=(ix>=0)&(ix<len(x))&(iy>=0)&(iy<len(y));indices=np.nonzero(valid)[0];pos=iy[valid]*len(x)+ix[valid]
  def raster(w):return np.bincount(pos,weights=w[valid],minlength=X.size).reshape(X.shape)
  def samplemask(m):
   v=np.zeros(len(w),bool);v[indices]=m.ravel()[pos];return v
  h=raster(w); eligible=uns.copy()
  op=MPath(poly).contains_points(np.c_[xx,yy]);plans.append([pix,code,94*w[op].sum()])
  for rank in range(1,5):
   M=integ(agg(h*eligible));U=integ(agg(cell*eligible));best=(-1,None)
   for nd in range(3,25):
    ns=max(1,round(2500/(1.852**2*2*nd*5)))
    prob=rect(M,nd,ns);full=rect(area,nd,ns);new=rect(U,nd,ns)
    val=np.where((full>2425)&(full<2575)&(new>=.95*full),prob,-1)
    loc=np.unravel_index(np.argmax(val),val.shape)
    if val[loc]>best[0]:best=(val[loc],(*loc,nd,ns))
   i,j,nd,ns=best[1];m=(d>=db[i])&(d<db[i+nd])&(s>=sb[j])&(s<sb[j+ns]);new=m&eligible
   assert abs(h[new].sum()-best[0])<1e-7
   v=samplemask(new);drop=[94*w[v&(seed!=k)].sum()/w[seed!=k].sum() for k in range(11,15)]
   rows.append(dict(pixel=pix,D=code,rank=rank,success_pct=94*w[v].sum(),min_omit_one_pct=min(drop),max_omit_one_pct=max(drop),gross_km2=cell[m].sum(),new_km2=cell[new].sum(),lat_s=-np.average(Y[m],weights=cell[m]),lon_e=np.average(X[m],weights=cell[m]),width_nm=2*nd,length_nm=5*ns,west=X[m].min(),east=X[m].max(),south=Y[m].min(),north=Y[m].max()))
   if pix:masks[code+str(rank)]=m
   eligible&=~m
  for rk,df in old[old.panel==panel].groupby('rank'):
   active=df[df.scored_new_ground];ai=np.rint((active.longitude.values-x[0])/.025).astype(int);bi=np.rint((active.latitude.values-y[0])/.025).astype(int)
   oldrows.append(dict(pixel=pix,D=code,draft_rank=rk,success_pct=94*h[bi,ai].sum()))
t=pd.DataFrame(rows);t['cumulative_success_pct']=t.groupby(['pixel','D']).success_pct.cumsum();t.to_csv(OUT/'Suomi-search-blocks.csv',index=False)
t=pd.DataFrame(oldrows);t['new_rank_among_draft_blocks']=t.groupby(['pixel','D']).success_pct.rank(ascending=False,method='min').astype(int);t.to_csv(OUT/'Suomi-original-block-ranks.csv',index=False)
pd.DataFrame(plans,columns=['pixel','D','planned_success_pct']).to_csv(OUT/'Suomi-planned-area.csv',index=False)
np.savez_compressed(ROOT/'blocks.npz',x=x,y=y,uns=uns,poly=poly,**masks)
v=pd.read_csv(ROOT/'table-values.csv'); oldrows=np.array([[14.8,35.6,21.4,43.,34.5],[11.4,48.1,27.9,24.,26.5],[9.2,62.4,23.5,14.,21.3],[7.6,77.,16.7,6.3,17.7],[10.8,52.,22.8,25.3,100.]])
tabs=[]
for (fam,pix),group in v.groupby(['family','pixel']):
 t=group.set_index('D').loc[DS,['Z','A','B','C']].copy();t['treatment_weight']=t.Z/t.Z.sum();t.loc['Mixture']=np.r_[t.Z.mean(),t.treatment_weight@t[['A','B','C']],1.]
 for i,(d,row) in enumerate(t.iterrows()):
  tabs.append(dict(family=fam,pixel=pix,D=d,**dict(zip(['Z_pct','PA_pct','PB_pct','PC_pct','treatment_weight_pct'],100*row.values)),**dict(zip(['draft_Z_pct','draft_PA_pct','draft_PB_pct','draft_PC_pct','draft_weight_pct'],oldrows[i]))))
pd.DataFrame(tabs).to_csv(OUT/'Suomi-Table-1.csv',index=False)
