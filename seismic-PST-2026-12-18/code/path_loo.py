# Leave-one-event-out of the within-event censored path fit (same selection rules as path_fit.py), complete data eq_out2.
import pickle,glob,numpy as np,pandas as pd,json,sys
from scipy.optimize import minimize
from scipy.stats import norm
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
PH=sys.argv[1];BB=tuple(int(x) for x in sys.argv[2].split('-'))
rows=[r for f in glob.glob(R+'eq_out2/*.pkl') for r in pickle.load(open(f,'rb'))]
df=pd.DataFrame(rows,columns=['ev','id','M','mt','deg','band','noise','P','S']);df['km']=df.deg*111.19
df=df[(df.noise>0.05)&(df.noise<2e3)&(df.P<1e4)&(df.km>300)].dropna(subset=['noise','P'])
g0=df[df.band==BB].copy()
def fit(g):
    ev=g.ev.astype(str).values;ue=sorted(set(ev));ei=np.array([ue.index(e) for e in ev])
    det=(g[PH]/g.noise>=2.0).values
    cnt=np.bincount(ei,det.astype(int),len(ue));keep=cnt[ei]>=6
    if keep.sum()<100:return None
    g=g[keep];det=det[keep];ev=ev[keep];ue=sorted(set(ev));ei=np.array([ue.index(e) for e in ev]);ne=len(ue)
    yd=np.log10(np.sqrt(np.maximum(g[PH]**2-g.noise**2,1e-12))).values;yc=np.log10(1.732*g.noise).values
    x1=-np.log10(g.km.values/1000)
    def nll(p):
        c=p[:ne];ls=p[-2];s=np.exp(ls);a=p[-1];mu=c[ei]+a*x1
        z=np.where(det,(yd-mu)/s,(yc-mu)/s);return -np.where(det,norm.logpdf(z)-ls,norm.logcdf(z)).sum()
    p0=np.r_[np.full(ne,2.0),np.log(0.4),1.0]
    r=minimize(nll,p0,method='L-BFGS-B',bounds=[(-5,8)]*ne+[(-3,1),(-1,15)])
    return float(r.x[-1]),ne,list(ue)
full=fit(g0)
if full is None:sys.exit()
res=dict(full=full[0],n_events=full[1],loo={})
for e in full[2]:
    r=fit(g0[g0.ev.astype(str)!=e])
    res['loo'][e]=None if r is None else r[0]
v=np.array([x for x in res['loo'].values() if x is not None])
res['min']=float(v.min());res['max']=float(v.max());res['sd']=float(v.std())
res['dominant']=sorted(res['loo'],key=lambda e:-abs(res['loo'][e]-res['full']) if res['loo'][e] is not None else 0)[:3]
import os;os.makedirs(R+'work/loo',exist_ok=True)
json.dump(res,open(R+f'work/loo/{PH}_{BB[0]}-{BB[1]}.json','w'),indent=1)
print(PH,BB,'full %.2f  LOO min %.2f max %.2f sd %.2f  dominant %s'%(res['full'],res['min'],res['max'],res['sd'],res['dominant']),flush=True)
