from search import *
shifts=pd.read_csv(B/'real-window-peaks.csv.gz');v=np.load(B/'matrices.npz')
for h,i,j,a,b,n,k,m in [('H1',0,1,'COCO','OLIV',2,2,'two'),('H2',2,3,'AIS','DGAR',1,4,'seven')]:
 x=shifts[shifts.station==a].merge(shifts[shifts.station==b],on='offset_s')
 for kind in ['catalogue-gain','expanded-gain']:
  x[kind]=v[h+'_'+kind][np.searchsorted(grid[i],x.mapped_peak_UTC_s_x),np.searchsorted(grid[j],x.mapped_peak_UTC_s_y)]
  sh=x.loc[x[kind]>=n,'offset_s'].to_numpy()
  print(h,kind,len(sh),'runs',1+sum(np.diff(sh)>5),'first 10',sh[:10])
 x.to_csv(B/f'{h}-joint-shifts.csv',index=False)
 obj=Search('whole',m);tt=pd.read_csv(B/f'expanded-{k}.csv.gz',dtype={'rows':str});observed=[]
 for r in tt.itertuples():
  y=json.loads(r.clocks);ix=np.fromstring(r.rows,sep=' ',dtype=int)
  score=np.minimum.reduce([obj.score(s,t) for s,t in y.items()]).max(0)
  assert np.array_equal(np.sort(ix),np.sort(obj.ids[score>=([1.235236,.069847204][i//2]-1e-6)]))
  ok=ix[im.gates[sites[i]][ix]&im.gates[sites[j]][ix]]
  if len(ok)>=n:observed.append((y,ok.tolist()))
 print(h,len(observed),observed[:2])
 obj.score.cache_clear()
