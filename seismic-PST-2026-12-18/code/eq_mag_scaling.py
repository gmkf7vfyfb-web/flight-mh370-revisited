# Exponent-free scaling: per-event detection fraction at the impact distance range (1189-3791 km) vs magnitude; Swissair vs quake source amplitude via the Brune spectrum.
import numpy as np,json
from eq_chain import *
dd=d[(d.km>=1189)&(d.km<=3791)&(d.bg>0.05)&(d.bg<2e3)&(d.P<1e4)]
res={}
for bi,b in enumerate(BD):
    x=dd[dd.band==b];g=x.groupby('ev').apply(lambda t:pd.Series(dict(M=t.M.iloc[0],N=len(t),f=(t.P/t.bg>=3).mean(),med=(t.P/t.bg).median())))
    g=g[g.N>=15].sort_values('M')
    null=g[g.M<4.6].f.median()
    print('\n',BN[bi],'events with >=15 records at 1189-3791 km:',len(g),' median fraction for M<4.6 (noise floor): %.3f'%null)
    top=g[g.M>=4.9];print(' '.join('M%.1f:%.2f(N%d)'%(m,f,n) for m,f,n in zip(top.M,top.f,top.N)))
    # lowest magnitude with fraction >= null+0.04 sustained
    ok=g[(g.f>=null+0.04)&(g.M>=4.6)]
    Mst=float(ok.M.min()) if len(ok) else None
    res[BN[bi]]=dict(null=float(null),M_star=Mst,n_events=len(g),M_max=float(g.M.max()))
print()
for bi,b in enumerate(BD):
    r=res[BN[bi]];Mmeq=None
    ph='P';Mst=r['M_star'] if r['M_star'] else r['M_max']
    Aq=A_q(b,Mst,ph);Meq=brentq(lambda m:A_q(b,m,ph)-Asw[ph][BN[bi]],-1,7)
    gap=20*np.log10(Aq/Asw[ph][BN[bi]])
    r.update(M_eq_swissair=float(Meq),A_q_star_nms=float(Aq),A_sw_nms=float(Asw[ph][BN[bi]]),gap_dB=float(gap),bound=('lower bound: no event up to M%.1f detected'%r['M_max']) if not r['M_star'] else 'detected')
    print(BN[bi],'M* %s (max M tested %.1f) | Swissair Brune-equiv M %.2f | quake source at M* vs Swissair at 173 km: %.1f vs %.2f nm/s => impact must be %.0f dB stronger than Swissair%s'%(r['M_star'],r['M_max'],Meq,Aq,Asw[ph][BN[bi]],gap,'' if r['M_star'] else ' (at least)'))
json.dump(res,open('eq_mag_scaling.json','w'),indent=1)
