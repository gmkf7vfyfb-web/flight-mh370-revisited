from impact import *
import sys
sys.path.insert(0,str(H/'hydro-grid-recheck'))
from scan import Search,D
A=H/'hydro-grid-recheck'
here=Path.home()/'.claude-science/orgs/9db41e8b-db54-4736-82b9-d77e2a9ad222/artifacts/proj_9cc1a5a85f63'
picks=pd.read_csv(here/'50eee5bb-d971-4926-87e5-a57112d2856d/ve8bb3e6b_royer-table5-picks-long.csv')
positions=pd.read_csv(d/'hydroacoustics/clean-sheet-2026-11-13/item4b-royer-lists/results/receivers.csv').set_index('element')
picks=picks[(picks.event_type=='B')&picks.used_in_inversion]
assert len(picks)==7
temp=np.zeros(len(lat)); residuals={}
for r in picks.itertuples():
    st=positions.loc[r.hydrophone_column]
    R=dist(st.lon_deg_royer,st.lat_deg_royer)
    residuals[r.hydrophone_column]=stamp+R/1.48-r.arrival_s_after_0000_8Mar
    dev=np.maximum.reduce([stamp+R/1.52-r.arrival_s_after_0000_8Mar,r.arrival_s_after_0000_8Mar-stamp-R/1.45,np.zeros(len(stamp))])
    temp=np.maximum(temp,dev)
for name,sel in [('all marine',sea),('Cocos',gates['Cocos']),('Cocos 155s',gates['Cocos 155s'])]:
    i=np.argmin(np.where(sel,temp,np.inf))
    print('Royer B seven picks',name,'minimum extra seconds needed at worst site',round(temp[i],3),'row',i,'count within 30s slack',np.sum(sel&(temp<=30)))
print('B nominal residuals for published source',[(r.hydrophone_column,round(r.range_km/1.48-r.travel_time_s,2)) for r in picks.itertuples()])
out=[]
for mode in ['seven','two']:
    rows=pd.read_csv(B/('whole-'+mode+'.csv.gz')); tab=pd.read_csv(A/'whole'/f'associations-{mode}.csv')
    arr=stamp+ranges['Cocos']/1.48
    for name,m in [('all',rows),('top10',rows[rows.priority.between(1,10)])]:
        ids=m.row.unique()
        print(mode,name,'COCO unique ids by speed',[(v,int(gate('Cocos',v)[ids].sum())) for v in [1.45,1.48,1.52]],'long',gates['Cocos 155s'][ids].sum())
        # Descriptive local clock shifts. Adjacent overlapping windows are dependent.
        counts=np.array([np.sum((arr[ids]>=3150+k)&(arr[ids]<3180+k)) for k in range(-300,301,5)])
        print(name,'target vs median of 120 adjacent shifts and number >=',counts[60],np.median(np.delete(counts,60)),np.sum(np.delete(counts,60)>=counts[60]))
    for key,q in rows.groupby('association'):
        rr=tab.iloc[key-1];ids=q.row.to_numpy()
        for sn,mask in gates.items():
            shared=ids[mask[ids]]
            if len(shared)==0:continue
            out.append(dict(bands=mode,entry=key,rank=q.priority.iloc[0],sites=rr.sites,clocks=rr.receiver_UTC,signal=sn,rows=' '.join(map(str,shared)),**summary(shared)))
    print('Ranked overlaps')
    for p in (1,3,9):
        ids=rows[rows.priority==p].row.to_numpy()
        print(mode,p,'time range',utc(arr[ids].min()),utc(arr[ids].max()),'long & Mauritius',sum((gates['Cocos 155s']&gates['Mauritius'])[ids]))
        if mode=='seven' and p==3:print(detail(ids)[['row','source_UTC','arc_S','Cocos_UTC','Amsterdam early_UTC','Diego Garcia_UTC']].to_string(index=False))
pd.DataFrame(out).to_csv(B/'shared-rows-by-signal.csv.gz',index=False)
seven=Search('whole','seven');two=Search('whole','two')
samples=[23490,176893,368557,393640,398698,17751,21386]
for row in samples:
    print('row',row,'impact',utc(stamp[row]),'arc',south[row],'Cocos/Mauritius residuals',*[round(stamp[row]+ranges[k][row]/1.48-sec(signals[k][2]),3) for k in ['Cocos','Mauritius']])
rows=pd.read_csv(B/'whole-two.csv.gz')
idlist=rows.loc[rows.association==6,'row'].to_numpy()
sel=idlist[(abs(stamp[idlist]+ranges['Cocos'][idlist]/1.48-3150)<=15)&(abs(stamp[idlist]+ranges['Mauritius'][idlist]/1.48-3770)<=15)]
print('Alternative centred ±15, two-band pair 6, shared rows',len(sel))
print(detail(sel).iloc[:,:10].to_string(index=False))
for obj in [seven,two]:
    clocks={'H01W':2675.,'PerthCanyon':2806.455620765686}
    fit=np.minimum.reduce([obj.score(k,c) for k,c in clocks.items()]).max(0)
    print(obj.mode,'both positive rows',np.sum(fit>0))
    for st,clock in clocks.items():
        lo,hi,_,streams=obj.inputs[st];x=min(streams,key=lambda q:np.min(np.abs(q[0]-clock)) if len(q[0]) else 1e10)
        t0,ob,bg,offset=x;j=np.argmin(abs(t0-clock));assert abs(t0[j]-clock)<.01
        print(st,'excess dB',10*np.log10(ob[j].sum()/bg[j].sum()),'residuals prediction minus cell center')
        for i in samples[:3]:
            h=np.flatnonzero(obj.ids==i).item()
            print(i,'nominal',round((lo[h]+hi[h])/2+offset[h]-clock,2),'allowance',round((hi[h]-lo[h])/2+5,2),'common score',fit[h])
    if obj.mode=='two':
        found=detail(idlist[gates['Cocos'][idlist]])
        found.to_csv(B/'Cape-Perth-Cocos.csv',index=False)
