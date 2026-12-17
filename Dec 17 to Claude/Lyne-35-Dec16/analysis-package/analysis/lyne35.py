"""Validate the production table and compare the Lyne site and adjacent release with the grid."""
from pathlib import Path
import json
import numpy as np,pandas as pd
from scipy.spatial import Delaunay,cKDTree
from scipy.special import logsumexp
from scipy.interpolate import LinearNDInterpolator
from pyproj import Geod
from reweight_impact import levels,xyz,photo_terms,photo_grids
out=Path('expanded');out.mkdir(exist_ok=True)
models=['globcurrent','glorys12'];site=np.array([[-33.,100.28]])
raw=pd.read_csv('deskstar/augB-nodes-d20.csv')
ids=json.load(open('deskstar/augB-nodes-d20-subsets.json'))['drop Saint-Luce items']
items=pd.read_csv('deskstar/items-39.csv')
assert len(set(ids))==35 and ids==[x for x in items.object_id if not x.startswith('saint-luce')]
items[items.object_id.isin(ids)].to_csv(out/'items35.csv',index=False)
t=raw[raw.n_items==35].copy()
assert set(t.subset)=={'drop Saint-Luce items'}
t['case']='d35 '+t.australia;t['tag']='d35'
a=pd.read_csv('original-records/native-drift35-node-log-likelihoods.csv').query("tag=='d35'")
b=pd.read_csv('original-records/drift_augmented_design_B_nodes.csv')
coords=t[['node','lat','lon']].drop_duplicates().sort_values('node').reset_index(drop=True)
assert len(coords)==196 and len(t)==2352 and np.isfinite(t.ln_l).all()
for key,g in t.groupby(['model','case','part']):
 assert len(g)==196 and set(g.node)==set(a.node)|set(b.node)
z=t.merge(a,on=['model','case','node','part'],validate='1:1')
assert len(z)==1680 and np.array_equal(z.ln_l_x,z.ln_l_y)
bb=coords.merge(b,on='node')
assert len(bb)==56 and np.allclose(bb.lat_x,bb.lat_y,atol=1e-6,rtol=0) and np.allclose(bb.lon_x,bb.lon_y,atol=1e-6,rtol=0)
t['grid']=np.where(t.node.isin(b.node),'extension','original')
t.to_csv(out/'expanded-drift35.csv',index=False)
coords['grid']=np.where(coords.node.isin(b.node),'extension','original')
xy=coords[['lat','lon']].values
coords['distance_nm']=Geod(ellps='WGS84').inv(np.full(196,100.28),np.full(196,-33.),xy[:,1],xy[:,0])[2]/1852
hull=Delaunay(xy);assert hull.find_simplex(site)[0]>=0
nearest=coords.distance_nm.argmin()
assert coords.node[nearest]==36011
d,i=cKDTree(xyz(*xy.T)).query(xyz(*site.T),k=6)
w=d[0]**-2;w/=w.sum()
coords.iloc[i[0]].assign(interpolation_weight=w).to_csv(out/'neighbours.csv',index=False)
photo=pd.read_csv('results/drifter-joint-scores.csv');grids=photo_grids(photo)
rows=[]
def assess(ll,point,method):
 ok=np.isfinite(ll); assert np.isfinite(point)
 best=np.nanargmax(ll)
 rows.append(dict(au=au,part=part,photo=ph,model=model,method=method,lnL=point,rank_if_inserted=1+int((ll>point).sum()),n_releases=int(ok.sum()),relative_to_peak=np.exp(point-ll[best]),relative_to_mean=np.exp(point-logsumexp(ll[ok])+np.log(ok.sum())),best_node=coords.node[best],best_lat=xy[best,0],best_lon=xy[best,1]))
for au in ['finds only','populated Australia 1.0']:
 for part in ['full','half_a','half_b']:
  g=t[(t.australia==au)&(t.part==part)]
  ll=g.pivot(index='node',columns='model',values='ln_l').loc[coords.node,models].values
  pt=np.array([levels(g,*site.T)[m][0] for m in models])
  lin=LinearNDInterpolator(hull,ll)(site)[0]
  for ph in [False,True]:
   l=ll.copy();p=pt.copy();s=lin.copy()
   if ph:
    for j,m in enumerate(models):
     l[:,j]+=photo_terms(grids,m,xy)
     v=photo_terms(grids,m,site)[0];p[j]+=v;s[j]+=v
   with np.errstate(invalid='ignore'):
    for model,v,r,u in [(m,l[:,j],p[j],s[j]) for j,m in enumerate(models)]+[('mixture',np.logaddexp(*l.T)-np.log(2),np.logaddexp(*p)-np.log(2),np.logaddexp(*s)-np.log(2))]:
     assess(v,v[nearest],'nearest');assess(v,r,'six-neighbour');assess(v,u,'linear triangle')
     if part=='full' and model=='mixture':
      key=('AU' if au.startswith('pop') else 'finds')+('_photo' if ph else '')
      coords[key+'_lnL']=v;coords[key+'_rank']=pd.Series(v).rank(ascending=False);coords[key+'_vs_peak']=np.exp(v-np.nanmax(v))
coords['AU_factor']=np.exp(coords.AU_lnL-coords.finds_lnL)
coords.sort_values('AU_rank').to_csv(out/'release-ranking.csv',index=False)
q=pd.DataFrame(rows)
q.to_csv(out/'site-comparison.csv',index=False)
print(q.query("model=='mixture' and (part=='full' or (au!='finds only' and not photo and method=='nearest'))").to_string(index=False))
print(coords.iloc[nearest]);print('weights',w)
# The named flaperon-only simulation at the exact coordinates is an independent sensitivity.
at=photo.query('lat==-33 and lon==100.28 and part=="full"').copy()
base=q.query('method=="six-neighbour" and part=="full" and au=="populated Australia 1.0" and not photo and model!="mixture"')
at=at.merge(base[['model','lnL']],on='model',validate='1:1')
at['paired_lnL']=at.lnL+np.log(at.conditional_photo)
at['mixture_vs_best_photo_release']=np.exp(logsumexp(at.paired_lnL)-np.log(2)-coords.AU_photo_lnL.max())
at.to_csv(out/'named-photo-check.csv',index=False)
