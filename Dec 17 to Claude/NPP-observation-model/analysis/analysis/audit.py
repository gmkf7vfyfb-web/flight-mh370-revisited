"""Compare the new numerical results, verify configurations, and reproduce the published controls."""
from pathlib import Path
import json,hashlib,sys
import pandas as pd,numpy as np
from scipy.integrate import quad
from scipy.stats import norm
here=Path(__file__).resolve().parent
root=here.parent
exp=Path('/Users/pete/Documents/MH370-analysis/Lyne-35-Dec16/analysis-package')
old=pd.read_csv(exp/'expanded/impact-comparison.csv')
err=[]
for p in (here/'scores').glob('*/summary.csv'):
 c=p.parent.name
 z=pd.read_csv(p)
 assert all((z.p05_s<=z.median_s)&(z.median_s<=z.p95_s))
 assert np.allclose(z[[f'mass_seed_{s}' for s in range(11,15)]].sum(1),1.,rtol=0,atol=3e-8)
 if '-large-' in c:
    b=z.query("endpoint=='impact'").copy();b['stage']=b.stage.replace({'drift_photo':'photo25d20'})
    j=b.merge(old,left_on=['case','stage','treatment'],right_on=['case','stage','D'])
    assert len(j)==6
    err.append(np.max(np.abs(j[['p05_s','median_s','p95_s']].values-j[['q05','median','q95']].values)))
 else:
    manifest=json.loads((here/c/'run.json').read_text())
    epochs=[e['id'] for e in manifest['epochs']]
    assert ('csl' in epochs) == ('omit' not in c)
    assert ('r0937' in epochs) == ('-sat' not in c)
    assert len([e for e in epochs if e=='csl'])<=1
    if 'h150420' in c:
        fix=manifest['config']['hypotheses']['suomi-light']
        assert fix['uniform_height_ft']==[15000,42000]
        assert fix['sigma_km']==.40 and fix['sigma_seconds']==.30
        assert abs(fix['unix_s']-1394218537.341188)<1e-5
    for f in range(11,15):
        rep=json.loads((here/c/'bto-bfo'/f'seed-{f}'/'diagnostics.json').read_text())
        if '-tempered' in c and 'omit' not in c:
            for m in rep['modes']:
                ep=next(ep for ep in m['epochs'] if ep['epoch']=='csl')
                assert abs(ep['temper_stage_beta'][-1]-1)<1e-12
    for pth in [here/'scores'/c/'curves.csv']:
        curves=pd.read_csv(pth)
        for key in ['D7_flight','D7_drift','D7_drift_photo','airborne']:
            assert abs(curves[key].sum()*.1-1)<.0002,(c,key,curves[key].sum()*.1)
# Independently integrate the moving fix in time in km and seconds.
e,n,ve,vn,s,st=.45,-.15,.09,.22,.4,.30
ll=lambda t:norm.pdf(e-ve*t,scale=s)*norm.pdf(n-vn*t,scale=s)*norm.pdf(t,scale=st)
numeric=quad(ll,-4.,4.,epsabs=1e-12)[0]
cov=s*s*np.eye(2)+st**2*np.outer([ve,vn],[ve,vn]);r=np.array([e,n])
analytic=np.exp(-.5*r@np.linalg.solve(cov,r))/(2*np.pi*np.sqrt(np.linalg.det(cov)))
assert abs(analytic-numeric)<1e-11
print('Max control quantile error in degrees:',max(err))
print('Time marginalisation numerical density error per square kilometre:',abs(analytic-numeric))
