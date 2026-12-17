from probe import *
sys.path[:0]=[str(H/'hydro-grid-recheck'),str(H/'seismic-hydro-crosscheck-2026-12-16')]
from scan import Search
import impact as im
for mode,num,stations in [('seven',132,['Amsterdam early','Diego Garcia']),('two',6,['Cocos','Mauritius'])]:
 obj=Search('whole',mode);clocks=json.loads(pd.read_csv(H/f'hydro-grid-recheck/whole/associations-{mode}.csv').iloc[num-1].receiver_s)
 seism=(im.gates[stations[0]]&im.gates[stations[1]])[obj.ids]
 good=np.minimum.reduce([obj.score(s,c) for s,c in clocks.items()]).max(0)>0
 valid=np.ones(len(obj.ids),bool);vv=[]
 for s,c in clocks.items():
  lo,hi,p,streams=obj.inputs[s];off=next(off for u,o,b,off in streams if min(abs(u-c))<.001)
  v=(lo+hi)/2+off-c;vv.append(abs(v));valid&=abs(v)<14
  for r0 in np.where(seism&good)[0]:
   print(mode,s,obj.ids[r0],round(v[r0],2),'nominal',round(c+v[r0],2))
 print('counts',mode,'seismic',seism.sum(),'acoustic',good.sum(),'joint',sum(seism&good),'14s acoustic',sum(good&valid),'14s joint',sum(seism&good&valid),'best abs max (s)',np.min(np.max(vv,axis=0)[good]))
 for threshold in [5,10,14,15,20,25,30]:
  print('timing',mode,threshold,sum(good&seism&(np.max(vv,axis=0)<=threshold)))
 obj.score.cache_clear()
