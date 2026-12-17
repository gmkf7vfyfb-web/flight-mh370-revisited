"""Check each published main impact comparison using only the unpacked bundle."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import logsumexp
from reweight_impact import levels,photo_grids,photo_terms
root=Path(__file__).resolve().parents[1]
grid=pd.read_csv(root/'inputs/expanded-drift35.csv').query("part=='full' and australia!='finds only'")
photo=photo_grids(pd.read_csv(root/'inputs/drifter-joint-scores.csv'))
report=pd.read_csv(root/'results/MH370-Suomi-PDF-comparisons.csv')
cases={'waypoints-tempered-h150420-sat':'waypoints-tempered-sat-omit','waypoints-tempered-h150420':'waypoints-large-radar'}
for case in set(cases)|set(cases.values()):
    parts={k:[] for k in ('latitude','longitude','base_log_weight','D7','D10')}
    files=[root/'impact-particles'/f'{case}-{s}.npz' for s in (11,12,13,14)]
    assert all(f.is_file() for f in files),case
    for p in files:
        with np.load(p) as z:
            for k in parts:parts[k].append(z[k].astype(float))
    a={k:np.concatenate(v) for k,v in parts.items()}
    lat,lon=a['latitude'],a['longitude'];ix=np.argsort(-lat);xy=np.c_[lat,lon]
    field=levels(grid,lat,lon)
    combine=lambda x:np.logaddexp(*x)-np.log(2.)
    oceans=['globcurrent','glorys12']
    with np.errstate(invalid='ignore'):
        factors={'flight':0.,'drift':combine([field[m] for m in oceans]),'drift_photo':combine([field[m]+photo_terms(photo,m,xy) for m in oceans])}
    for treatment in ('D7','D10'):
        for stage,v in factors.items():
            lw=a['base_log_weight']+a[treatment]+v
            good=np.isfinite(lw);w=np.zeros(len(lw));w[good]=np.exp(lw[good]-logsumexp(lw[good]))
            c=np.cumsum(w[ix]);q=-lat[ix[np.searchsorted(c,c[-1]*np.array([.05,.5,.95]))]]
            sub=report[(report.endpoint=='impact')&(report.treatment==treatment)&(report.stage==stage)]
            if case in cases:
                row=sub[sub.conditional_run==case].iloc[0];pref='conditional'
            else:
                post=next(k for k,v in cases.items() if v==case)
                row=sub[sub.conditional_run==post].iloc[0];pref='control'
            expected=row[[pref+'_q05_S',pref+'_median_S',pref+'_q95_S']].to_numpy(float)
            np.testing.assert_allclose(q,expected,rtol=0,atol=1e-5)
    print(case,'matched all reported impact quantiles')
