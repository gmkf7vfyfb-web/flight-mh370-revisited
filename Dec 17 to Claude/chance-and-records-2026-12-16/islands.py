"""Sensitivity to selecting any pair from the network's island subset."""
import search as s
from search import np,pd,B,im,itertools
from records import A,U0
d=pd.read_csv(next(A.glob('*/v09045b45*csv'))).query('path_class4=="island"').reset_index(drop=True)
rng=np.random.default_rng(37021);N=200000;u={k:rng.random(N) for k in set(d.site_cluster)};samples={};actual={}
# Rotate the observed peak through the allowable starts by a common fraction at stations on the same island.
for i,r in d.iterrows():
 a=int(r.w90_start-U0.timestamp);b=int(r.w90_end-U0.timestamp)-30;w=30
 if r.network_station=='II.DGAR':a,b,w=3700,4560,15
 g=np.arange(a,b+1,5);p=int((r.t_max_s-U0.timestamp-a)/5)
 assert g[p]==r.t_max_s-U0.timestamp
 s.grid.append(g);s.windows.append(w);s.arr.append(im.stamp+im.dist(r.longitude,r.latitude)/1.48)
 samples[i]=(p+(u[r.site_cluster]*len(g)).astype('i4'))%len(g);actual[i]=p
res=[];events=[]
for k,n in [(2,2),(4,1)]:
 data=pd.read_csv(B/f'expanded-{k}.csv.gz',dtype={'rows':str})
 groups=[np.fromstring(r,sep=' ',dtype=int) for r in data.rows]
 anyhit=np.zeros(N,bool);obs=[]
 for a,b in itertools.combinations(d.index,2):
  if d.site_cluster[a]==d.site_cluster[b]:continue
  hit=s.raster(a+6,b+6,groups,n)>=n;anyhit|=hit[samples[a],samples[b]]
  if hit[actual[a],actual[b]]:obs.append('/'.join([d.network_station[a],d.network_station[b]]))
 print(k,anyhit.mean(),len(obs),obs,flush=True);res.append([k,anyhit.sum(),N,anyhit.mean(),' '.join(obs)]);events.append(anyhit)
for key,h in [('both',events[0]&events[1]),('either',events[0]|events[1])]:res.append([key,h.sum(),N,h.mean(),''])
pd.DataFrame(res,columns=['hydrophones','hits','trials','fraction','actual_pairs']).to_csv(B/'island-rotation.csv',index=False)
