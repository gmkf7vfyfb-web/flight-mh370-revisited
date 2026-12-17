"""Pool the four full 00:19:37 airborne arrays independently of the terminal model."""
from pathlib import Path
import json
import numpy as np,pandas as pd
from scipy.special import logsumexp
here=Path(__file__).resolve().parent
rows=[]
for case in ['waypoints-tempered','waypoints-tempered-raw','waypoints-tempered-wide','waypoints-tempered-sat','waypoints-tempered-sat-omit','waypoints-tempered-h150420','waypoints-tempered-h150420-sat','waypoints-large-radar']:
 r=here.parent if '-large-' in case else here
 fs=[r/case/'bto-bfo'/f'seed-{s}' for s in [11,12,13,14]]
 if not all((f/'diagnostics.json').is_file() for f in fs):continue
 ys=[];logs=[];ss=[]
 for f in fs:
    d=json.loads((f/'diagnostics.json').read_text())
    z=np.load(f/'final.npy',mmap_mode='r');w=z[:,0].astype(float);w/=w.sum();ok=w>0
    ys.append(-z[ok,1].astype(float));logs.append(np.log(w[ok])+d['log_evidence']);ss.append(np.full(ok.sum(),d['seed']))
 y=np.concatenate(ys);l=np.concatenate(logs);seed=np.concatenate(ss);ix=np.argsort(y)
 def quant(omit=None):
    w=np.exp(l-logsumexp(l)); w[seed==omit]=0.
    cs=np.cumsum(w[ix]);return y[ix[np.searchsorted(cs,cs[-1]*np.array([.05,.5,.95]))]]
 q=quant();om=[quant(k)[1] for k in (11,12,13,14)]
 rows.append(dict(case=case,p05_S=q[0],median_S=q[1],p95_S=q[2],omit_one_median_low_S=min(om),omit_one_median_high_S=max(om)))
tab=pd.DataFrame(rows);tab.to_csv(here/'airborne-sensitivity.csv',index=False);print(tab.round(2).to_string(index=False))
