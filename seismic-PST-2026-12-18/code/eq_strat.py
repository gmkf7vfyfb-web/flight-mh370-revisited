import pickle,glob,numpy as np,pandas as pd,os
from scipy.stats import poisson,binom
L=[]
for f in glob.glob('../eq_valid/*.pkl'):L+=pickle.load(open(f,'rb'))
d=pd.DataFrame(L,columns='event id M km band r9 rfine kfine bg nul'.split())
out=[]
for b in [(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]:
    x=d[(d.band==b)&np.isfinite(d.r9)].copy()
    x['pn']=[np.mean([v[0]>=3 for v in n if np.isfinite(v[0])]) if any(np.isfinite(v[0]) for v in n) else np.nan for n in x.nul]
    x=x[np.isfinite(x.pn)];x['hi']=x.r9>=3
    # pooled null rate and expected count (rate from all null windows, shrinks per-record noise)
    nl=np.array([v[0] for n in x.nul for v in n if np.isfinite(v[0])]);rate=(nl>=3).mean()
    obs=int(x.hi.sum());exp=rate*len(x)
    pv=poisson.sf(obs-1,exp)
    print(b,'N',len(x),'obs',obs,'null rate %.4f expected %.1f  P(>=obs)=%.3g'%(rate,exp,pv))
    if b==(6,8):
        # per-station-mean null: expected from each station's own null rate (shrunk: station null windows pooled)
        sn=x.groupby('id').apply(lambda g:pd.Series(dict(n=len(g),nn=sum(np.isfinite(v[0]) for nl_ in g.nul for v in nl_),nh=sum(v[0]>=3 for nl_ in g.nul for v in nl_ if np.isfinite(v[0])))))
        x=x.merge(sn,left_on='id',right_index=True);x['ps']=(x.nh+rate*5)/(x.nn+5)
        print('  expected with station-specific (shrunk) null rates: %.1f'%x.ps.sum())
        for nm,bins in [('M',[5,5.2,5.4,6,7]),('km',[1500,3000,5000,7000,9000])]:
            g=x.groupby(pd.cut(x[nm],bins),observed=True).agg(N=('hi','size'),obs=('hi','sum'),exp=('ps','sum'))
            g['p']=[poisson.sf(o-1,e) for o,e in zip(g.obs,g.exp)];print(g.round(3).to_string())
        g=x.groupby('event').agg(N=('hi','size'),obs=('hi','sum'),exp=('ps','sum'));g['p']=[poisson.sf(o-1,e) for o,e in zip(g.obs,g.exp)];print(g.round(3).to_string())
        # overlap with Pete's 23
        pj=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/ridge-23-2026-12-18/joined.csv'))
        p23=pj[(pj.ratio>=3)&(pj.band=='(6, 8)')] if 'band' in pj else None
        p23=pj[pj.ratio>=3]
        k=set(zip(p23.ev.astype(str),p23.id));mine=set(zip(x[x.hi].event,x[x.hi].id))
        print('  Pete crossings in joined.csv',len(k),'; mine',len(mine),'; overlap',len(k&mine),'; mine only',len(mine-k),'; Pete only',len(k-mine))
        print('  mine-only (new on complete data): ',sorted(mine-k))
