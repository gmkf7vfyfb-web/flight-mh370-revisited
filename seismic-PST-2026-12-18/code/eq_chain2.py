import numpy as np,json
from eq_chain import *
nn=[1.2,1.66,1,1,1,1]
res={}
for bi in (0,1):
    b=BD[bi]
    for lo,hi,Mlo in [(1189,2500,5),(2500,3791,5),(1189,3791,5),(3791,6000,5),(6000,9000,5),(1189,3791,5.5)]:
        x=d[(d.band==b)&(d.km>=lo)&(d.km<hi)&(d.M>=Mlo)]
        if len(x)<30:continue
        obs=float((x.P/x.bg>=3).mean())
        f=lambda s:float((predict(x,bi,'P',nn[bi],3e6,s)>=3).mean())-max(obs,0.015)
        try:D=brentq(f,-200,100)
        except Exception:D=np.nan
        # also S
        xs=x[np.isfinite(x.S)];obsS=float((xs.S/xs.bg>=3).mean())
        fS=lambda s:float((predict(xs.assign(P=xs.S),bi,'S',nn[bi],3e6,s)>=3).mean())-max(obsS,0.015) if False else 0
        print(BN[bi],'km %d-%d M>=%.1f N=%d events=%d obs %.3f -> D=%.1f dB'%(lo,hi,Mlo,len(x),x.ev.nunique(),obs,D))
        res[f'{BN[bi]}_{lo}-{hi}_M{Mlo}']=dict(N=len(x),obs=obs,D=D)
json.dump(res,open('eq_chain2.json','w'),indent=1)
