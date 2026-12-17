from impact import *
import sys,itertools
sys.path.insert(0,str(H/'hydro-grid-recheck'))
from scan import Search,D,A
out=[];special=[];summary_rows=[]
for mode in ('seven','two'):
    obj=Search('whole',mode)
    mapping=pd.read_csv(B/f'whole-{mode}.csv.gz')
    catalogue=pd.read_csv(A/'whole'/f'associations-{mode}.csv')
    for idx,g in mapping.groupby('association'):
        r=catalogue.iloc[idx-1]
        ids=g.row.values
        for k,h in itertools.combinations(signals,2):
            both=ids[gates[k][ids]&gates[h][ids]]
            if len(both):
                out.append(dict(bands=mode,association=idx,rank=g.priority.iloc[0],sites=r.sites,clocks=r.receiver_UTC,station1=k,station2=h,rows=' '.join(map(str,both)),**summary(both)))
    for idx in ([22,26,53,55,58,132,144] if mode=='seven' else [1,6]):
        r=catalogue.iloc[idx-1]
        ids=mapping[mapping.association==idx].row.values
        if idx==6:ids=np.array([23490,176893,368557])
        if idx==1:ids=ids[gates['Cocos 155s'][ids]&gates['Mauritius'][ids]]
        if mode=='seven' and idx not in [132,144]:ids=ids[gates['Cocos'][ids]]
        if idx==144:ids=ids[gates['Amsterdam late'][ids]]
        ii=np.searchsorted(obj.ids,ids); assert np.all(obj.ids[ii]==ids)
        cells=json.loads(r.receiver_s);gains=[]
        for st,clock in cells.items():
            lo,hi,_,streams=obj.inputs[st]
            streams=[v for v in streams if len(v[0])]
            u=min(streams,key=lambda v:np.min(abs(v[0]-clock)))
            ot,ob,bg,off=u; j=np.argmin(abs(ot-clock))
            assert abs(ot[j]-clock)<.01
            resid=(lo[ii]+hi[ii])/2+off[ii]-clock
            gains.append(obj.score(st,clock)[:,ii])
            for k,i in enumerate(ids):
                special.append(dict(mode=mode,association=idx,row=i,site=st,clock=utc(clock),residual_s=resid[k],allowance_s=(hi[ii[k]]-lo[ii[k]])/2+5,measured_excess_dB=10*np.log10(ob[j].sum()/bg[j].sum())))
        fits=np.minimum.reduce(gains).max(0)
        g=detail(ids);g['fit_gain_dB']=fits;g['bands']=mode;g['association']=idx
        summary_rows.append(g)
df=pd.DataFrame(out);df.to_csv(B/'two-seismograph-overlaps.csv',index=False)
print(df[df['rank'].between(1,10)][['bands','rank','sites','station1','station2','n','impact50','arc_S50']].to_string(index=False))
p=pd.DataFrame(special);p.to_csv(B/'focused-clock-residuals.csv',index=False)
q=pd.concat(summary_rows);q.to_csv(B/'focused-flight-rows.csv',index=False)
print(p[p.row.isin([461063,23490,176893,368557])].to_string(index=False))
print(q[q.row.isin([461063,23490,176893,368557])].to_string(index=False))
print('Seven band top3 same two seismic sites',df[(df['rank']==3)&(df.bands=='seven')].to_string(index=False))
