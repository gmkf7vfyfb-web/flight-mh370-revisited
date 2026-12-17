from impact import *
import sys
sys.path.insert(0,str(H/'hydro-grid-recheck'))
from scan import Search,D,E,SITES
rec=[];hits=[]
def log(kind,st,c,ids,bearing=None):
    ids=np.asarray(ids);s=ids[gates['Cocos'][ids]]
    r=dict(kind=kind,site=st,UTC=c,bearing=bearing,**summary(ids))
    r.update({k:int(m[ids].sum()) for k,m in gates.items()})
    r.update({'joint_'+k:v for k,v in summary(s).items()})
    if len(ids):
        arr=stamp[ids]+ranges['Cocos'][ids]/1.48
        r.update(earliest_Cocos=utc(arr.min()),latest_Cocos=utc(arr.max()))
    rec.append(r)
    hits.extend((kind,st,c,i) for i in s)
tab=pd.read_csv(H/'hydro-event-atlas/Kadri-clock-audit.csv').iloc[:19]
obj=Search('whole','seven');ids=obj.ids
tr=np.load(D/'transfer_H01W.npz')
angles=geo.inv(np.full(len(ids),tr['station_lon']),np.full(len(ids),tr['station_lat']),lon[ids],lat[ids])[0]%360
lo,hi,_,streams=obj.inputs['H01W']
for r in tab.itertuples():
    t=sec(r.UTC)
    ok=(lo<=t+5)&(hi>=t-5)&(abs((angles-r.bearing+180)%360-180)<=3)
    assert ok.sum()==r.n_time_bearing,(r.UTC,ok.sum(),r.n_time_bearing)
    log('Kadri time and bearing','H01W',r.UTC,ids[ok],r.bearing)
    good=np.zeros(len(ids),bool)
    for stream,*_ in streams:
        for ct in stream[abs(stream-t)<=5.01]:
            good |= (obj.score('H01W',ct).max(0)>0)
    log('Kadri plus clean seven-band fit','H01W',r.UTC,ids[ok&good],r.bearing)
for st in SITES:
    table=pd.read_csv(E/'results'/f'cells_{st}.csv')
    for row in table[(table.observed_over_background_dB>0)&(table.score>0)].itertuples():
        ok=obj.score(st,row.seconds).max(0)>0
        log('Single-site, clean seven-band fit',st,row.UTC,ids[ok])
pd.DataFrame(rec).to_csv(B/'single-and-Kadri.csv',index=False)
pd.DataFrame(hits,columns=['kind','site','UTC','row']).to_csv(B/'single-overlap.csv.gz',index=False)
print(pd.DataFrame(rec).query("kind=='Kadri time and bearing' or UTC in ['00:53:48','01:32:35','01:01:31','00:48:51','00:39:15']").loc[:,['kind','site','UTC','n','impact50','arc_S50','Cocos','Cocos 155s','earliest_Cocos','latest_Cocos']].to_string(index=False))
# Recover all clean co-occurrences before selecting the best 12 pairs per configuration.
for mode in ['seven','two']:
    if mode=='two':obj=Search('whole',mode)
    for site in SITES:obj.profile_st(site)
    print(mode,obj.counts,flush=True)
    ok=np.stack([obj.profiles[st][2] for st in SITES])
    n=ok.sum(axis=0);mx=n.max(axis=0)
    print('counts, Cocos overlaps',[(k,int((mx==k).sum()),int(((mx==k)&gates['Cocos'][ids]).sum())) for k in range(2,7)])
    outputs=[]
    for h,i in zip(*np.where((n>=2)&gates['Cocos'][ids][None,:])):
        names=[st for st in SITES if obj.profiles[st][2][h,i]]
        clocks=[utc(obj.cells[st].seconds.iloc[obj.profiles[st][1][h,i]]) for st in names]
        gain=min(obj.profiles[st][0][h,i] for st in names)
        outputs.append((ids[i],obj.labels[h],len(names),'/'.join(names),'/'.join(clocks),gain))
    a=pd.DataFrame(outputs,columns=['row','shape','n_sites','sites','clocks','gain'])
    a=a.sort_values('gain',ascending=False).drop_duplicates(['row','sites','clocks']).merge(detail(a.row.unique()),on='row')
    a.to_csv(B/f'full-profile-{mode}.csv.gz',index=False)
    print(a.sort_values(['n_sites','gain'],ascending=False).iloc[:5,:10].to_string(index=False))
