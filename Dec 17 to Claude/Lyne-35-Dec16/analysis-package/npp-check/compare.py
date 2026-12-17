import pandas as pd, numpy as np
t=pd.read_csv('npp-check/tension.csv')
t.loc[t.d<.5,['p','sigma']]=np.nan
t.to_csv('npp-check/checked-tension.csv',index=False)
s=t.query('grid==196 and case!="archive"')
a=s[s['case'].str.endswith('radar')].copy();b=s[s['case'].str.endswith('csl')].copy()
for y in [a,b]:y['family']=y['case'].str.split('-').str[0]
c=a.merge(b,on=['family','D','rule','omit','AU'],suffixes=('_no','_npp'))
c['drift_predictive_ratio']=np.exp(c.mean_log_predictive_npp-c.mean_log_predictive_no)
c['delta_lnS']=c.lnS_npp-c.lnS_no
c['delta_overlap']=c.overlap_npp-c.overlap_no
c.to_csv('npp-check/paired.csv',index=False)
print(c.query('omit==0 and (rule=="hybrid" or (AU and D!="D10"))')[['family','D','AU','rule','lnR_no','lnR_npp','lnS_no','lnS_npp','d_no','d_npp','p_no','p_npp','overlap_no','overlap_npp','drift_predictive_ratio']].round(3).to_string(index=False))
print(c.query('omit>0 and AU and rule=="hybrid"').groupby(['family','D'])[['delta_lnS','delta_overlap','drift_predictive_ratio']].agg(['min','max']).round(3))
