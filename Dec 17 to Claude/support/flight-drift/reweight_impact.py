"""Apply a 35-item node table and paired flaperon likelihoods to the saved impact rows.

From the unpacked ZIP: python analysis/reweight_impact.py --output results/reweighted.csv
For the extended grid, also pass --nodes /path/to/expanded-drift35.csv.
"""
from pathlib import Path
from argparse import ArgumentParser
import numpy as np,pandas as pd
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
from scipy.special import logsumexp
def xyz(lat,lon):
 p=np.deg2rad(lat);l=np.deg2rad(lon)
 return 6371*np.c_[np.cos(p)*np.cos(l),np.cos(p)*np.sin(l),np.sin(p)]
def levels(table,lat,lon):
 coords=table[['node','lat','lon']].drop_duplicates().sort_values('node')
 d,i=cKDTree(xyz(coords.lat,coords.lon)).query(xyz(lat,lon),k=6)
 w=np.maximum(d,1)**-2;w/=w.sum(1,keepdims=True)
 return {m:(g.set_index('node').loc[coords.node,'ln_l'].to_numpy()[i]*w).sum(1) for m,g in table.groupby('model')}
def photo_grids(tab):
 grids={}
 for m in ['globcurrent','glorys12','gc-fine']:
  g=tab[(tab.model==m)&(tab.part=='full')];g=g.iloc[:361] if m!='gc-fine' else g
  ss=[]
  for field in ('p_joint','p_reunion_per_day'):
   a=g.pivot(index='lat',columns='lon',values=field).sort_index().sort_index(axis=1)
   ss.append(RegularGridInterpolator((a.index,a.columns),a.to_numpy(),bounds_error=False,fill_value=np.nan))
  grids[m]=ss
 return grids
def photo_terms(grids,m,xy):
 both=[f(xy) for f in grids[m]]
 if m=='globcurrent':
  fine=[f(xy) for f in grids['gc-fine']]
  both=[np.where(np.isfinite(f),f,b) for b,f in zip(both,fine)]
 with np.errstate(invalid='ignore',divide='ignore'):return np.log(both[0]/both[1])
def main():
 p=ArgumentParser(description=__doc__);root=Path(__file__).resolve().parents[1]
 p.add_argument('--nodes',type=Path,default=root/'original-records/native-drift35-node-log-likelihoods.csv')
 p.add_argument('--output',type=Path,required=True);p.add_argument('--archive',type=Path,default=root)
 a=p.parse_args()
 tab=pd.read_csv(a.nodes);tab=tab[(tab['case']=='d35 populated Australia 1.0')&(tab.part=='full')&(tab.tag=='d35')]
 if tab.model.nunique()!=2 or tab.groupby('model').node.nunique().nunique()!=1:raise ValueError('Inconsistent ocean grids')
 grids=photo_grids(pd.read_csv(a.archive/'results/drifter-joint-scores.csv'));result=[]
 for fam in ['df','waypoints']:
  for hyp in ['radar','csl']:
   case=f'{fam}-large-{hyp}';files=sorted((a.archive/'impact-particles').glob(case+'-*.npz'))
   if len(files)!=4:raise ValueError('Incomplete '+case)
   blocks={key:[] for key in ['lat','lon','D7','D10']}
   for src in files:
    z=np.load(src);blocks['lat'].append(z['latitude'].astype(float));blocks['lon'].append(z['longitude'].astype(float))
    for d in ('D7','D10'):blocks[d].append(z['base_log_weight']+z[d])
   data={k:np.concatenate(v) for k,v in blocks.items()}
   lat,lon=data['lat'],data['lon'];order=np.argsort(-lat);fields=levels(tab,lat,lon)
   xy=np.c_[lat,lon];parts=[fields[m]+photo_terms(grids,m,xy) for m in ['globcurrent','glorys12']]
   with np.errstate(invalid='ignore'):
    factors=[0.,np.logaddexp(fields['globcurrent'],fields['glorys12'])-np.log(2), np.logaddexp(*parts)-np.log(2)]
   for d in ['D7','D10']:
    for stage,v in zip(['flight','drift','drift and photo'],factors):
     ll=data[d]+v;ok=np.isfinite(ll);w=np.zeros(len(ll));w[ok]=np.exp(ll[ok]-logsumexp(ll[ok]))
     q=(-lat[order])[np.searchsorted(np.cumsum(w[order]),[.05,.5,.95])]
     result.append(dict(case=case,D=d,stage=stage,q05=q[0],median=q[1],q95=q[2],ess=1/(w@w)))
 pd.DataFrame(result).to_csv(a.output,index=False)
if __name__=='__main__':main()
