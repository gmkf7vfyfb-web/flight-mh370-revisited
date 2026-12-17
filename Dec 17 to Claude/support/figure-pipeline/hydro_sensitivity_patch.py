from pathlib import Path
p=Path('hydro.py')
t=p.read_text().replace('out=[];validation=[]','out=[];validation=[];diagnostic=[]')
a=" for margin in [0,1,3]:\n  count="
b=""" for group,mm in [('Ten recording sites',mar),('Original six sites',mar[:6]),('Original six plus Diego Garcia South',mar[[0,1,2,3,4,5,9]]),('Cape Leeuwin and Perth Canyon',mar[[0,1]])]:
  for region,weights in [('Whole 99% region',w),('Within band',wb),('Below 5.6 GJ',w*(ke<5.6))]:
   weights=weights/weights.sum()
   for margin in [0,1,3]:
    cnt=(mm>margin).sum(0);diagnostic.append([label,group,region,margin,100*weights[cnt>=1].sum(),100*weights[cnt>=2].sum(),100*weights[cnt>=3].sum()])
 for margin in [0,1,3]:
  count="""
assert a in t;t=t.replace(a,b)
t+="\npd.DataFrame(diagnostic,columns=['sample','network','denominator','margin_db','one_or_more_pct','two_or_more_pct','three_or_more_pct']).to_csv(OUT/'Suomi-acoustic-denominators.csv',index=False)\n";p.write_text(t)
