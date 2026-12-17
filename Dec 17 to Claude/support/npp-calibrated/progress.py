from pathlib import Path
import json
from numpy import array,exp,log,logaddexp,isfinite,isnan,isin,argsort,searchsorted,cumsum
import numpy as np,pandas as pd,sys
from scipy.special import logsumexp
here=Path(__file__).resolve().parent
expdir=Path('/Users/pete/Documents/MH370-analysis/Lyne-35-Dec16/analysis-package')
sys.path.insert(0,str(expdir/'analysis'))
from reweight_impact import levels
grid=pd.read_csv(expdir/'expanded/expanded-drift35.csv').query("part=='full' and australia!='finds only'")
for c in ['waypoints-tempered-h150420','waypoints-tempered-h150420-sat','waypoints-tempered-sat-omit','waypoints-large-radar']:
 root=here.parent if '-large-' in c else here
 cache=here/'progress'/c;cache.mkdir(exist_ok=True,parents=True)
 for s in (11,12,13,14):
    final=root/(c+'-terminal')/f'final-{s}.npz'
    row=cache/f'seed-{s}.json'
    if final.with_suffix('.json').exists() and not row.exists():
      z=np.load(final);ok=~z['lostc']&isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&isfinite(z['lat'])&isfinite(z['lon'])
      lat=z['lat'][ok].astype(float);lon=z['lon'][ok].astype(float);order=argsort(-lat)
      oc=levels(grid,lat,lon);dr=logaddexp(oc['globcurrent'],oc['glorys12'])-log(2)
      out={}
      for st,v in [('flight',0),('drift',dr)]:
       lw=(z['lw'][ok].astype(float)+z['C_g75'][ok].astype(float)+z['D_D7'][ok].astype(float)+v)
       if not isfinite(lw).any():continue
       lw=np.where(isfinite(lw),lw,-np.inf);w=exp(lw-logsumexp(lw))
       out[st]=float(-lat[order[searchsorted(cumsum(w[order]),.5)]])
      row.write_text(json.dumps(out))
 print(c,[(p.stem,json.loads(p.read_text())) for p in sorted(cache.glob('seed-*.json'))],flush=True)
