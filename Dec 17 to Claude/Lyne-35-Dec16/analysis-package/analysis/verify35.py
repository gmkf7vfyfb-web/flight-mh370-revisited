"""Reconstruct the full-ensemble 35-item scores from saved per-environment coefficients."""
from expanded_score import setup,log_terms,read_legs,logmean,OCEANS
from pathlib import Path
import sys,json,numpy as np,pandas as pd
src=Path('deskstar');root=Path(sys.argv[1]);out=Path('expanded')
meta=json.loads((src/'all39-d20/cfg/meta.json').read_text())
assert meta==json.loads((src/'augB-all39-d20/cfg/meta.json').read_text()) and meta['delay_days']==20
weights=pd.read_csv(src/'wnode.csv').set_index('node').weight
target=pd.read_csv(src/'augB-nodes-d20.csv').query("n_items==35 and part=='full'").set_index(['model','australia','node']).ln_l
result=[]
for ocean in OCEANS:
 for au,label in [(True,'populated Australia 1.0'),(False,'finds only')]:
  nu,layout,pr=setup(src,meta,au)
  def series(sub,prefix,n):
   for nd in read_legs([root/sub/'out'/f'{prefix}-{ocean}-{i}.jsonl' for i in range(1,n+1)]):
    yield nd['node'],log_terms(nd['sets'][0]['full'],nu,layout,meta['n_periods']).astype(float)
  b=np.zeros((1024,35))
  for k,v in series('all39-d20','final',20):b+=weights[k]*np.exp(v).mean(0)
  b/=weights.sum()
  for directory,prefix,n in [('all39-d20','final',20),('augB-all39-d20','augB',8)]:
   for k,v in series(directory,prefix,n):
    with np.errstate(divide='ignore'):score=logmean(np.log(np.exp(v)*pr+b*(1-pr)).sum(-1))
    ref=target.loc[ocean,label,k]
    result.append((ocean,label,k,ref,score,abs(score-ref)))
  print(ocean,label,'maximum difference',max(r[-1] for r in result),flush=True)
  pd.DataFrame(result,columns=['model','australia','node','deskstar_lnL','recomputed_lnL','absolute_error']).to_csv(out/'coefficient-check.csv',index=False)
assert len(result)==784 and max(r[-1] for r in result)<2e-5
