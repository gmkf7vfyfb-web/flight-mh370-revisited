import pickle,glob,numpy as np,pandas as pd,json
L=[]
for f in glob.glob('../eq_valid/*.pkl'):L+=pickle.load(open(f,'rb'))
d=pd.DataFrame(L,columns='event id M km band r9 rfine kfine bg nul'.split())
d=d[d.M>=5]
out={}
for b in [(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]:
    x=d[d.band==b];x=x[np.isfinite(x.r9)]
    N=len(x);c=x[x.r9>=3]
    nulr=np.array([v[0] for n in x.nul for v in n if np.isfinite(v[0])])
    nulf=[ (v[0],v[2]) for n in x.nul for v in n if np.isfinite(v[0])]
    out[str(b)]=dict(N=N,cross=len(c),frac=len(c)/N,null_N=len(nulr),null_cross=int((nulr>=3).sum()),null_frac=float((nulr>=3).mean()))
    print(b,out[str(b)])
x=d[(d.band==(6,8))&np.isfinite(d.r9)]
c=x[x.r9>=3].copy()
print('\n6-8 Hz crossings:',len(c),'events',c.event.nunique(),'stations',c.id.nunique())
print(c.groupby('event').size().to_dict())
print(c.groupby(c.id.str.split('.').str[0]).size().to_dict())
print('stations',c.id.value_counts().head(10).to_dict())
print('r9 quantiles crossings',c.r9.quantile([.1,.5,.9,1]).round(1).to_dict())
print('km crossing median %.0f, all median %.0f'%(c.km.median(),x.km.median()))
# distance bins and magnitude
x=x.assign(hi=x.r9>=3)
print(x.groupby(pd.cut(x.km,[1500,3000,5000,7000,9000,11000])).hi.agg(['size','sum','mean']).round(4))
print(x.groupby(pd.cut(x.M,[5,5.2,5.4,6,7])).hi.agg(['size','sum','mean']).round(4))
# peak time of fine search for crossings vs null crossings
print('argmax time offset (s) of fine-window peak, crossings: ',np.percentile(c.kfine,[5,25,50,75,95]))
print('fraction within |k|<=5:',float((c.kfine.abs()<=5).mean()))
nc=[(v[0],v[2]) for n in x.nul for v in n if np.isfinite(v[0]) and v[0]>=3]
nk=np.array([k for _,k in nc]);print('null crossings',len(nc),'fraction |k|<=5',float((np.abs(nk)<=5).mean()) if len(nk) else None)
# sub-uniform expectation: fraction of ±60 range within ±5 = 11/121
print('uniform expectation',11/121)
# tail-free: how big is the typical crossing ratio vs null
print('null r9>=3 ratio quantiles',np.percentile([v[0] for v in nc],[10,50,90,100]).round(1))
# per-station null rate: do crossing stations have high null rates?
x['nulhi']=[np.nanmean([v[0]>=3 for v in n if np.isfinite(v[0])]) if any(np.isfinite(v[0]) for v in n) else np.nan for n in x.nul]
ps=x.groupby('id').agg(n=('hi','size'),cross=('hi','sum'),nulrate=('nulhi','mean'))
ps=ps[ps.cross>0].sort_values('cross',ascending=False);print(ps.head(15).round(3))
# record-level link: records that cross at P also cross in null windows?
print('P(null crossing | P crossing) = %.3f vs P(null crossing)=%.4f'%(c.nul.apply(lambda n:np.nanmean([v[0]>=3 for v in n if np.isfinite(v[0])])).mean(), (x.nulhi.mean())))
# station-level: same rule on events with no crossing per station: stationwise crossing in P vs null correlation
c.to_csv('../eq_valid_crossings_6-8Hz.csv',index=False)
json.dump(out,open('eq_valid_summary.json','w'),indent=1)
