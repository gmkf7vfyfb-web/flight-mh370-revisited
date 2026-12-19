import numpy as np
from eq_chain import *
nn=[1.2,1.66]
for bi in (0,1):
    b=BD[bi]
    for lo,hi,Mlo,Mhi in [(300,600,3.5,4.2),(300,600,4.2,7),(600,1189,3.5,4.2),(600,1189,4.2,7),(1189,3791,3.5,4.5),(1189,3791,4.5,7)]:
        x=d[(d.band==b)&(d.km>=lo)&(d.km<hi)&(d.M>=Mlo)&(d.M<Mhi)]
        if len(x)<30:print(BN[bi],lo,hi,Mlo,'N',len(x),'too few');continue
        obs=float((x.P/x.bg>=3).mean())
        f=lambda s:float((predict(x,bi,'P',nn[bi],3e6,s)>=3).mean())-max(obs,0.015)
        try:D=brentq(f,-200,100)
        except Exception:D=np.nan
        print(BN[bi],'km %d-%d M %.1f-%.1f N=%d ev=%d obs %.3f pred0 %.3f D=%.1f dB'%(lo,hi,Mlo,Mhi,len(x),x.ev.nunique(),obs,float((predict(x,bi,'P',nn[bi])>=3).mean()),D))
