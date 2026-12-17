from common import *
rows=[]
for fam in ['df','waypoints']:
 for code in DS:
  for ev in ['flight','drift']:
   med=[]
   for pix in [False,True]:
    z=np.load(ROOT/(case(fam,pix).name+'-audit.npz'));lw=z[code]+(z['drift'] if ev=='drift' else 0.);w=normalize(lw);se=z['seed'];x=-z['lat'];slist=[quant(x,w,.5),*[quant(x,w*(se!=s),.5) for s in range(11,15)]];med.append(np.array(slist))
   delta=med[1]-med[0];rows.append([fam,code,ev,med[0][0],med[1][0],delta[0],delta[1:].min(),delta[1:].max()])
pd.DataFrame(rows,columns=['family','D','evidence','omitted_median_S','included_median_S','delta_degrees_south','paired_omit_one_min_delta','paired_omit_one_max_delta']).to_csv(OUT/'Suomi-impact-median-changes.csv',index=False)
