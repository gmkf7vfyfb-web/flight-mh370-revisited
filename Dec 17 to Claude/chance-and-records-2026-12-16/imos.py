"""Exchange observed and local reference spectra together at fixed candidate clocks."""
from search import *
def instrument(sid,t,days):
 blocks=[]
 for day in days:
  z=np.load(D/f'cells_{sid}_{day}.npz');u=z['t']+86400*day
  # Other 15-minute cycles, nearest live cell to the original phase. No extrapolated observations.
  for ix in np.unique(np.rint((u-t)/900).astype(int)):
   j=np.argmin(abs(u-t-900*ix))
   if abs(u[j]-t-900*ix)<=5.01:blocks.append((ix,u[j],z['obs'][j],z['bg'][j]))
 return {r[0]:r[1:] for r in blocks}
out=[]
for mode,no,a,b,cut,n,loggers in [('two',6,0,1,1.235236,2,{'PerthCanyon':3315}),('seven',132,2,3,.069847204,1,{'PerthCanyon':3376,'Portland':3274})]:
 obj=Search('whole',mode);t=json.loads(pd.read_csv(A/'whole'/f'associations-{mode}.csv').iloc[no-1].receiver_s)
 keep=(im.gates[sites[a]]&im.gates[sites[b]])[obj.ids]
 base=np.minimum.reduce([obj.score(s,c) for s,c in t.items() if s not in loggers])
 for s in loggers:
  lo,hi,p,streams=obj.inputs[s]
  off=next(off for u,o,q,off in streams if np.min(abs(u-t[s]))<1e-4)
  keep&=(lo+off<t[s]+5)&(hi+off>t[s]-5)
 keep&=base.max(0)>0
 print('fixed subset',mode,keep.sum())
 days=[0] if mode=='two' else range(-7,8)
 series={s:instrument(l,t[s],days) for s,l in loggers.items()}
 for j in sorted(set.intersection(*(set(r) for r in series.values()))):
  score=base[:,keep].copy()
  for s,d in series.items():
   tm,o,bg=d[j];o=o[obj.band];bg=bg[obj.band]
   diff=10*np.log10(o/bg);signal=obj.shape[:,None,:]*obj.inputs[s][2][None,keep,:]
   sc=np.sqrt(np.mean(diff**2))-np.sqrt(np.mean((diff-10*np.log10(1+signal/bg))**2,axis=2))
   if o.sum()<=bg.sum():sc*=0
   score=np.minimum(score,sc)
  best=score.max(0)
  if j==0:
   print('recovered',obj.ids[keep][best>=cut-1e-6],best[best>=cut-1e-6]);assert sum(best>=cut-1e-6)==n
  out.append([mode,j,series['PerthCanyon'][j][0],series['Portland'][j][0] if 'Portland' in series else None,(best>0).sum(),(best>=cut-1e-6).sum(),sum(best>=cut-1e-6)>=n])
 obj.score.cache_clear()
df=pd.DataFrame(out,columns=['bands','shift_cycles','Perth_seconds','Portland_seconds','positive','gain_rows','comparable'])
df.to_csv(B/'imos-swaps.csv',index=False)
print(df[df.shift_cycles!=0].groupby('bands').comparable.agg(['sum','size','mean']))
print(df[(df.shift_cycles!=0)&(df.Perth_seconds>=0)&(df.Perth_seconds<86400)].groupby('bands').comparable.agg(['sum','size','mean']))
