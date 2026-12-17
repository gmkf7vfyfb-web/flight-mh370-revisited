"""Exact matched-clock randomization, conditional on measured December spectra."""
from pathlib import Path
import sys,json,itertools
import numpy as np,pandas as pd
B=Path(__file__).resolve().parent; H=B.parent; X=H/'seismic-hydro-crosscheck-2026-12-16'
sys.path[:0]=[str(X),str(H/'hydro-grid-recheck')]
import impact as im
from scan import Search,SITES,A,D
# Earliest and last admissible start (full duration inside original w90, DGAR per protocol).
sites=['Cocos','Mauritius','Amsterdam early','Diego Garcia','Christmas','Amsterdam late']
grid=[np.arange(a,b+1,s) for a,b,s in [(2845,3800,5),(3585,4210,5),(1835,2655,5),(3700,4560,5),(3175,4203,1),(2875,3695,5)]]
windows=[im.signals[s][-1] for s in sites]
obs=[int(im.sec(im.signals[s][2])) for s in sites]
arr=[im.stamp+im.ranges[s]/1.48 for s in sites]
pos=[np.searchsorted(g,c) for g,c in zip(grid,obs)]
assert all(g[i]==c for g,i,c in zip(grid,pos,obs))
def bounds(i,r):
 x=arr[i][r];return np.searchsorted(grid[i],x-windows[i],'right'),np.searchsorted(grid[i],x,'right')
def raster(i,j,sets,n):
 # Accumulate row rectangles by acoustic clock set. Maximize across sets, never sum repeats.
 size=len(grid[i])+1,len(grid[j])+1
 out=np.zeros(size,'i4')
 for rows in sets:
  if len(rows)<n:continue
  a,b=bounds(i,rows);c,d=bounds(j,rows);m=(a<b)&(c<d)
  if m.sum()<n:continue
  v=np.zeros(size,'i4')
  for y,z,sign in [(a,c,1),(b,c,-1),(a,d,-1),(b,d,1)]:np.add.at(v,(y[m],z[m]),sign)
  np.maximum(out,v.cumsum(0).cumsum(1),out=out,casting='unsafe')
 return out[:-1,:-1]
def score_groups(obj,cat,mode,number,threshold):
 mem=pd.read_csv(X/f'whole-{mode}.csv.gz')
 raw={};good={}
 for no,r in cat.iterrows():
  if r.kind!='full' or r.n_sites<number:continue
  ids=mem.loc[mem.association==no,'row'].to_numpy()
  raw[no]=ids
  if r.gain<threshold-1e-6:continue
  ix=np.searchsorted(obj.ids,ids);assert np.array_equal(obj.ids[ix],ids)
  gain=np.minimum.reduce([obj.score(k,t)[:,ix] for k,t in json.loads(r.receiver_s).items()]).max(0)
  assert (gain>0).all()
  good[no]=ids[gain>=threshold-1e-6]
 return raw,good
def expand(obj,k,threshold):
 # All eligible clocks, including suboptimal clocks. Enforce a common shape on each row.
 pieces=[]
 for idx,s in enumerate(SITES):
  lo,hi,p,streams=obj.inputs[s];recs=[]
  for t,o,b,off in streams:
   valid=np.isfinite(lo+hi+off)
   if not valid.any():continue
   for c in t[(t>=np.min((lo+off)[valid])-5)&(t<=np.max((hi+off)[valid])+5)&(o.sum(1)>b.sum(1))]:
    v=Search.score.__wrapped__(obj,s,c)
    rows=np.where(v.max(0)>=threshold-1e-6)[0]
    if len(rows):
     mask=(v[:,rows]>=threshold-1e-6).T @ (1<<np.arange(len(v)))
     recs.append(pd.DataFrame({'idx':rows,'mask':mask,'clock':c}))
  pieces.append(pd.concat(recs,ignore_index=True) if recs else pd.DataFrame(columns=['idx','mask','clock']))
 print('positive cell rows',list(map(len,pieces)),flush=True)
 out=[];keys=[]
 for group in itertools.combinations(range(len(SITES)),k):
  x=pieces[group[0]].rename(columns={'clock':'c0'})
  for h,j in enumerate(group[1:],1):
   if not len(x):break
   x=x.merge(pieces[j].rename(columns={'clock':f'c{h}','mask':'m'}),on='idx')
   x['mask']=x['mask']&x.m
   x=x.loc[x['mask']>0].drop(columns='m')
  if not len(x):continue
  for c,q in x.groupby([f'c{i}' for i in range(k)]):
   out.append(obj.ids[q.idx.unique()]);keys.append(json.dumps(dict(zip([SITES[i] for i in group],c))))
 pd.DataFrame({'clocks':keys,'n':[len(r) for r in out],'rows':[' '.join(map(str,r)) for r in out]}).to_csv(B/f'expanded-{k}.csv.gz',index=False)
 return out
def run():
 rng=np.random.default_rng(3701612);N=1000000
 sample=[rng.integers(len(g),size=N) for g in grid];sample[5]=sample[2]
 results=[];hist={};either={};paired={}
 for h,mode,num,assoc,n,i,j,thr in [('H1','two',2,6,2,0,1,1.235236),('H2','seven',4,132,1,2,3,.069847204)]:
  obj=Search('whole',mode);print(h,'started',flush=True)
  cat=pd.read_csv(A/'whole'/f'associations-{mode}.csv');cat.index+=1
  raw,good=score_groups(obj,cat,mode,num,thr)
  print(h,len(raw),len(good),len(good[assoc]),flush=True)
  obj.score.cache_clear()
  large=expand(obj,num,thr)
  for label,groups in [('named-positive',[raw[assoc]]),('named-gain',[good[assoc]]),('catalogue-positive',list(raw.values())),('catalogue-gain',list(good.values())),('expanded-gain',large)]:
   m=raster(i,j,groups,n);key=h+'_'+label
   assert m[pos[i],pos[j]]>=n
   hist[key]=m;hit=m>=n
   results.append([h,label,'fixed',len(groups),int(hit.sum()),hit.size,hit.mean(),int(m[pos[i],pos[j]])])
   print(results[-1],flush=True)
   if label.startswith('named'):continue
   event=np.zeros(N,bool)
   for a,b in itertools.combinations(range(6),2):
    if (a,b)==(2,5):continue
    u=raster(a,b,groups,n)
    event|=u[sample[a],sample[b]]>=n
    if (a,b)==(0,1) or (a,b)==(2,3):assert np.array_equal(u,m) if (a,b)==(i,j) else True
    if (a,b)==(2,3):
     results.append([h,label,'any pair of four',len(groups),None,N,None,None])
   sub=np.logical_or.reduce([raster(a,b,groups,n)[sample[a],sample[b]]>=n for a,b in itertools.combinations(range(4),2)])
   results[-1][4]=int(sub.sum());results[-1][6]=sub.mean()
   results.append([h,label,'any pair of six windows',len(groups),int(event.sum()),N,event.mean(),None])
   print(results[-2:],flush=True)
   either.setdefault(label,[]).append(event);paired.setdefault(label,[]).append(sub)
  del obj
 for scope,db in [('six windows',either),('four stations',paired)]:
  for key,(a,b) in db.items():
   for op,ev in [('either',a|b),('both',a&b)]:results.append([op,key,scope,None,int(ev.sum()),N,ev.mean(),None])
 pd.DataFrame(results,columns=['case','hydro_screen','seismic_selection','sets','hits','trials','fraction','actual_max_rows']).to_csv(B/'clock-tests.csv',index=False)
 np.savez_compressed(B/'matrices.npz',**hist)
if __name__=='__main__':run()
