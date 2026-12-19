import pickle,glob,numpy as np,pandas as pd,os
L=[]
for f in glob.glob('../eq_valid/*.pkl'):L+=pickle.load(open(f,'rb'))
d=pd.DataFrame(L,columns='event id M km band r9 rfine kfine bg nul'.split())
sta=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'))
sta['id']=sta.id.astype(str);ll=dict(zip(sta.id,zip(sta.lat,sta.lon)))
def hav(a,b):
    a=np.radians(a);b=np.radians(b);h=np.sin((b[0]-a[0])/2)**2+np.cos(a[0])*np.cos(b[0])*np.sin((b[1]-a[1])/2)**2
    return 2*6371*np.arcsin(np.sqrt(h))
ev=d[d.event=='610593245']
for tgt in ['GE.BKNI..BHZ','IN.SHL..HHZ']:
    print('\n',tgt)
    for b in [(1,3),(6,8)]:
        r=ev[(ev.id==tgt)&(ev.band==b)]
        print(b,r[['km','r9','rfine','kfine','bg']].round(2).to_dict('records'),'null r9',[round(v[0],2) for v in r.nul.iloc[0]] if len(r) else None)
    c=ll.get(tgt)
    near=[(i,round(hav(c,ll[i])),) for i in ev.id.unique() if i in ll and i!=tgt and hav(c,ll[i])<400]
    for i,k in sorted(near,key=lambda z:z[1]):
        rr=ev[(ev.id==i)&(ev.band==(6,8))];r1=ev[(ev.id==i)&(ev.band==(1,3))]
        print('  neighbour',i,k,'km  6-8 r9 %.2f (peak t %+d s) | 1-3 r9 %.2f'%(rr.r9.iloc[0],rr.kfine.iloc[0],r1.r9.iloc[0]))
    # same-distance peers (±600 km)
    pe=ev[(ev.band==(6,8))&(abs(ev.km-ev[ev.id==tgt].km.iloc[0])<600)&(ev.id!=tgt)]
    print('  peers within ±600 km range:',len(pe),'with r9>=3:',int((pe.r9>=3).sum()),' median r9 %.2f'%pe.r9.median())
    pe=ev[(ev.band==(1,3))&(abs(ev.km-ev[ev.id==tgt].km.iloc[0])<600)&(ev.id!=tgt)]
    print('  peers 1-3 Hz r9>=3:',int((pe.r9>=3).sum()),'of',len(pe),' median r9 %.2f'%pe.r9.median())
