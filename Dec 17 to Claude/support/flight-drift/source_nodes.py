from photo import *
from scipy.special import logsumexp

grid=pd.read_csv('drifter-joint-scores.csv')
s=pd.read_csv(src/'out/drift_augmented_smoke_results.csv')
g=get_score(grid,s.lat_deg.to_numpy(),s.lon_deg.to_numpy(),'globcurrent','full')
s['photo_given_reunion']=g['p_joint']/g['p_reunion_per_day']
# Use the explicitly simulated 33.0 S,100.28 E release for the named hole. The module lattice node is 0.9 NM away.
i=s.index[s.line=='named: hole'][0]
exact=grid[(grid.lon==100.28)&(grid.model=='globcurrent')&(grid.part=='full')].iloc[0]
s.loc[i,'photo_given_reunion']=exact.conditional_photo
s['lnL_with_photo']=s.ln_l+np.log(s.photo_given_reunion)
s.to_csv('expanded-grid-photo-node-sensitivity.csv',index=False)
q=s[s.lnL_with_photo.notna()];a=q[q.nominal==0]
for key in ['ln_l','lnL_with_photo']:
 h=q.loc[i,key]; n=len(a); print(key,'common covered nodes',len(q),'of',len(s),'arc',n,'hole rank',int((q[key]>h).sum())+1,'relative to arc mean',np.exp(h-logsumexp(a[key])+np.log(n)),'to best arc',np.exp(h-a[key].max()))
