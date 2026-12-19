import numpy as np,json
from eq_chain import *
nP=[1.2,1.66,1,1,1,1];nS=[0.91,1,1,1,1,1];out={}
for ph,nn in (('P',nP),('S',nS)):
  for bi,b in enumerate(BD):
    x=d[(d.band==b)&(d.M>=5)&(d.km>=1500)&np.isfinite(d[ph])]
    obs=float((x[ph]/x.bg>=3).mean());r={}
    for ds in (1e6,3e6,1e7):
        f=lambda s:float((predict(x.assign(P=x[ph]) ,bi,ph,nn[bi],ds,s)>=3).mean())-max(obs,0.015)
        r[int(ds/1e6)]=brentq(f,-200,100)
    out[f'{ph}_{BN[bi]}']=dict(obs=obs,N=len(x),D=r)
    print(ph,BN[bi],'N',len(x),'obs %.3f'%obs,'D(dB) for stress drop 1/3/10 MPa:',{k:round(v,1) for k,v in r.items()})
json.dump(out,open('eq_chain4.json','w'),indent=1)
# Brune-equivalent magnitude of Swissair per band (P): magnitude whose source gives the same band RMS at 173 km
for ph in 'PS':
    print(ph,'Swissair Brune-equivalent magnitude per band (3 MPa):',[round(brentq(lambda m:A_q(BD[i],m,ph)-Asw[ph][BN[i]],-1,7),2) for i in range(6)])
