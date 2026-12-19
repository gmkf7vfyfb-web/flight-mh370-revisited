import pickle,glob,numpy as np,pandas as pd
L=[]
for f in glob.glob('../eq_validS/*.pkl'):L+=pickle.load(open(f,'rb'))
d=pd.DataFrame(L,columns='event id M km band bg P S0 sp Ssh'.split())
# partial-data eq_out for the original fit quality cuts (bg 0.05..2e3 nm/s, P<1e4) -> same measurements at P
d=d[(d.M>=5)&(d.km>=1500)]
res={}
for b in [(1,3),(2,4),(4,6),(6,8)]:
    x=d[d.band==b].copy()
    base=len(x)
    q=x[(x.bg>0.05)&(x.bg<2e3)&(x.P<1e4)&(x.sp>150)]
    q=q[np.isfinite(q.S0)&np.isfinite(q.P)]
    q=q[[all(np.isfinite(v) for v in s.values()) for s in q.Ssh]]
    Pc=int((q.P/q.bg>=3).sum());Sc=int((q.S0/q.bg>=3).sum())
    sh=[int((q.Ssh.map(lambda s:s[o])/q.bg>=3).sum()) for o in (-80,-60,-40,-20,20,40,60,80)]
    Sc2=int((q.S0/q.bg>=2).sum());sh2=[int((q.Ssh.map(lambda s:s[o])/q.bg>=2).sum()) for o in (-80,-60,-40,-20,20,40,60,80)]
    print(b,'records meeting quality cuts, S-P>150 s, complete windows: %d (of %d)'%(len(q),base),'| P crossings(>=3) %d | S crossings %d vs shifted controls %s mean %.1f | S>=2: %d vs %s mean %.1f'%(Pc,Sc,sh,np.mean(sh),Sc2,sh2,np.mean(sh2)))
    res[str(b)]=dict(N=len(q),P=Pc,S=Sc,shifts=sh,S2=Sc2,shifts2=sh2)
import json;json.dump(res,open('eq_S_count.json','w'),indent=1)
# P crossings at 6-8 and 1-3 without/with the amplitude limits, all records (no S requirement)
for b in [(1,3),(6,8)]:
    x=d[(d.band==b)&np.isfinite(d.P)&(d.bg>0)];a=int((x.P/x.bg>=3).sum());xq=x[(x.bg>0.05)&(x.bg<2e3)&(x.P<1e4)];c=int((xq.P/xq.bg>=3).sum())
    print(b,'P crossings all records %d of %d; with amplitude limits (bg 0.05-2000 nm/s, P<1e4) %d of %d'%(a,len(x),c,len(xq)))
