from impact import *
import zipfile
G=H/'hydro-grid-recheck'
E=H/'hydro-evidence-01dec/results'
frames=[];matched=[]
def compare(label,sets):
    for key,priority,site,clock,ids in sets:
        ids=np.unique(np.asarray(ids,dtype=int))
        c=ids[gates['Cocos'][ids]]
        a=dict(catalogue=label,entry=key,rank=priority,sites=site,receiver_UTC=clock,rows=len(ids),total_D10_pct=100*w[ids].sum(),shared_rows=' '.join(map(str,c)))
        a.update({k:ok[ids].sum() for k,ok in gates.items()})
        a.update({'Cocos at '+str(v):gatev[ids].sum() for v,gatev in speeds.items()})
        a.update(summary(c));frames.append(a)
        if len(c):
            matched.extend((label,key,priority,site,clock,j) for j in c)
speeds={v:gate('Cocos',v) for v in (1.45,1.52)}
def emit(label,name,raw):
    out=[]
    for key,tbl in raw.groupby('association'):
        r=name.iloc[key-1]
        out.append((key,tbl.priority.iloc[0],r.sites,r.receiver_UTC,tbl.row.values))
    compare(label,out)
for rule,mode in [('whole','seven'),('whole','two'),('archive','seven'),('padded','seven'),('padded','two')]:
    label=rule+'-'+mode
    data=pd.read_csv(B/(label+'.csv.gz'))
    tab=pd.read_csv(G/rule/f'associations-{mode}.csv')
    emit(label,tab,data)
    print(label,'all/overlap',len(tab),data.row.nunique(),data.loc[gates['Cocos'][data.row],'row'].nunique())
    if label=='whole-seven':base=data.copy()
old=pd.read_csv(H/'hydro-summary-01dec/MH370-review-priorities.csv')
compare('original-12',[(j,j,old.iloc[j-1].sites,old.iloc[j-1].arrival_UTCs,a.row.values) for j,a in original.groupby('priority')])
for variant in ('','mass99','stress','diego_half'):
    group=pd.read_csv(E/variant/'coincident_rows.csv.gz')
    compare('initial-'+(variant or 'full'),[(j,0,str(j)+' hydrophone sites','',t.row.values) for j,t in group.groupby('max_sites')])
with zipfile.ZipFile(next((H/'hydro-expanded-energy').glob('*.zip'))) as zf:
    for level in ['2','3']:
        df=pd.read_csv(zf.open('expanded-rows-'+level+'dB.csv'))
        items=[]
        for n,(cols,subset) in enumerate(df.groupby(['site_A','site_B','cell_A_s','cell_B_s']),1):
            a,b,c,d=cols;items.append((n,0,a+'/'+b,utc(c)+'/'+utc(d),subset.row.values))
        compare('expanded energy '+level+'dB',items)
with zipfile.ZipFile(next((H/'cape-portland-association').glob('*.zip'))) as zf:
    df=pd.read_csv(zf.open('data/all-source-fits.csv'))
    compare('Cape-Portland fuels',[(j,0,'H01W/Portland',a+'/'+b,group.row.values) for j,((a,b),group) in enumerate(df.groupby(['Cape','Portland']),1)])
m=pd.DataFrame(frames);m.to_csv(B/'association-check.csv',index=False)
print(m.groupby('catalogue').agg(total=('entry','size'),any_Cocos=('Cocos',lambda c:(c>0).sum()),long_Cocos=('Cocos 155s',lambda c:(c>0).sum())).to_string())
sel=m[(m['rank']>0)&m.catalogue.isin(['whole-seven','whole-two','original-12'])].sort_values(['catalogue','rank'])
sel.to_csv(B/'ranked-check.csv',index=False)
print(sel[['catalogue','rank','sites','rows',*signals,'Cocos 155s','Cocos +/-15s','Cocos + Mauritius','impact50','arc_S50']].to_string(index=False))
print(m[(m.catalogue=='whole-seven')&(m.Cocos>0)].sort_values('mass_pct',ascending=False)[['entry','rank','sites','receiver_UTC','rows','Cocos','mass_pct','impact50','arc_S50','Cocos + Mauritius']].head(16).to_string(index=False))
mt=pd.DataFrame(matched,columns=['catalogue','entry','rank','sites','clocks','row'])
mt.merge(detail(mt.row.unique()),on='row').to_csv(B/'all-Cocos-matches.csv.gz',index=False)
p=mt[mt.catalogue=='whole-seven'];p.merge(detail(p.row.unique()),on='row').to_csv(B/'clean-seven-Cocos.csv',index=False)
for key in ['whole-seven','whole-two','original-12']:
    c=mt[mt.catalogue==key].row.unique()
    print(key,'unique',summary(c),'Mauritius',summary(c[gates['Mauritius'][c]]))
for k in list(signals)[1:]:
    ids=base.row.unique()
    print('Cocos +',k,ids[gates['Cocos + '+k][ids]].size)
