"""Ablate the Australian reporting term in the 140-node 35-item baseline and photo sensitivity."""
from photo import *
from scipy.special import logsumexp
from scipy.spatial import Delaunay
result=[]; tab=pd.read_csv(tabfile);grid=pd.read_csv('drifter-joint-scores.csv');srcnodes=tab.drop_duplicates('node');hull=Delaunay(srcnodes[['lon','lat']].to_numpy())
for fam in ('df','wp'):
 z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{fam}.npz')
 lat=z['latitude_deg'].astype(float);lon=z['longitude_deg'].astype(float);hole=distance_to_hole(lat,lon)<=50
 inside=hull.find_simplex(np.c_[lon,lat])>=0
 photo={}
 for ocean in ('globcurrent','glorys12'):
  p=get_score(grid,lat,lon,ocean,'full')
  with np.errstate(divide='ignore',invalid='ignore'):photo[ocean]=np.log(p['p_joint']/p['p_reunion_per_day'])
 domain=(~np.isnan(photo['globcurrent']))&(~np.isnan(photo['glorys12']))
 nodes=tab[(tab.tag=='d35')&(tab.part=='full')]
 for au in (False,True):
  case='d35 populated Australia 1.0' if au else 'd35 finds only'
  sub=nodes[nodes['case']==case].copy();sub['case']='d35 populated Australia 1.0';base=per_ocean_d35(sub,lat,lon)
  for add in (False,True):
   with np.errstate(invalid='ignore'):v=np.logaddexp(*[base[m]+(photo[m] if add else 0.) for m in ('globcurrent','glorys12')])-np.log(2)
   for D in ('D7','D10'):
    lw=z['log_weight_'+D].astype(float)+v;w=np.zeros(len(lw));k=domain&np.isfinite(lw);w[k]=np.exp(lw[k]-logsumexp(lw[k]))
    result.append(dict(family=fam,D=D,Australian_nonfinds=au,photo=add,median_deg_s=quant(-lat,w),mass_50nm=w[hole].sum(),mass_outside_140node_hull=w[~inside].sum(),effective_rows=1/(w@w)))
pd.DataFrame(result).to_csv('Australian-nonfind-sensitivity.csv',index=False)
