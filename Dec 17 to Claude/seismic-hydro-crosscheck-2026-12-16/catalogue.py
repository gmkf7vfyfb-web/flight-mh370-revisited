"""Reconstruct membership for all archived candidate clocks using December's own score function."""
from pathlib import Path
import sys,json,os
import numpy as np,pandas as pd
from functools import lru_cache
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'hydro-grid-recheck'))
from scan import Search,A,E,FRENCH
marks=pd.read_csv(E/'results/kadri2019_isolated_bearings.csv')
for rule,mode in [('whole','seven'),('whole','two'),('archive','seven'),('padded','seven'),('padded','two')]:
    obj=Search(rule,mode)
    tab=pd.read_csv(A/rule/f'associations-{mode}.csv')
    cand=pd.read_csv(A/rule/f'candidates-{mode}.csv')
    @lru_cache(None)
    def bitsets(st,t):
        v=Search.score.__wrapped__(obj,st,t)
        return np.packbits(v>0,axis=1)
    @lru_cache(None)
    def french(st,clock):
        q=np.load(A/rule/f'{"restricted" if mode=="seven" else "strict"}_{st}_0.npz')
        fc=np.load(FRENCH/f'{st}.npz');arr=fc['arrival'][obj.ids];guard=obj.win['sampling_guard_s'][obj.sub]
        if mode=='seven':u=10**(fc['signal'][obj.ids,None].astype(float)/10);bands=[0]
        else:u=np.load(A/f'{st}_two_band_forecast.npz')['power'][obj.ids];bands=[4,5]
        i=np.flatnonzero(q['t']==clock)[0];o=q['obs'][i,bands];b=q['bg'][i,bands]
        d=10*np.log10(o/b);sc=np.sqrt(np.mean(d*d))-np.sqrt(np.mean((d-10*np.log10(1+u/b))**2,axis=1))
        return np.packbits((np.abs(arr-clock)<14+guard)&np.isfinite(sc)&(sc>0))
    records=[]
    for i,r in enumerate(tab.itertuples(),1):
        clocks=json.loads(r.receiver_s)
        if r.kind=='French narrow':
            st=next(k for k in clocks if k!='H01W')
            ok=np.unpackbits(bitsets('H01W',clocks['H01W'])[0]&french(st,clocks[st]))[:len(obj.ids)].astype(bool)
        else:
            bits=np.bitwise_and.reduce([bitsets(st,t) for st,t in clocks.items() if st!='H08S' or r.kind!='bearing only'])
            ok=np.unpackbits(np.bitwise_or.reduce(bits,axis=0))[:len(obj.ids)].astype(bool)
            if np.isfinite(r.direction):
                m=marks[abs(marks.bearing-r.direction)<.001].iloc[0]
                lo,hi,*_=obj.inputs['H08S']
                ok&=(lo<=m.utc_s+15)&(hi>=m.utc_s-15)&(abs((obj.bearing-m.bearing+180)%360-180)<=3)
        rows=obj.ids[ok]
        assert len(rows)==r.n_rows and r.row in rows and np.isclose(obj.w[ok].sum(),r.mass,rtol=1e-5,atol=1e-14),(rule,mode,i,r.n_rows,len(rows),r)
        k=cand.index[(cand.receiver_s==r.receiver_s)&(cand.kind==r.kind)&(cand.row==r.row)]
        records.extend((i,int(k[0])+1 if len(k) else 0,int(j)) for j in rows)
    pd.DataFrame(records,columns=['association','priority','row']).to_csv(B/f'{rule}-{mode}.csv.gz',index=False)
    print(rule,mode,len(tab),len(cand),len(records),len(set(r[-1] for r in records)),flush=True)
    bitsets.cache_clear();french.cache_clear();del obj
