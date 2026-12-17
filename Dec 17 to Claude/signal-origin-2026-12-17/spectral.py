from probe import *
sys.path.insert(0,str(H/'hydro-grid-recheck'));from scan import Search
obj=Search('whole','seven')
bands=np.load(D/'transfer_H01W.npz')['band_hz'];print(bands)
rows=[]
for label,ids,mode,n in [('H1',[176893,368557],'two',6),('H2',[461063],'seven',132)]:
 clocks=json.loads(pd.read_csv(H/f'hydro-grid-recheck/whole/associations-{mode}.csv').iloc[n-1].receiver_s)
 for idx in ids:
  l=np.where(obj.ids==idx)[0][0]
  for trial in ['original','all seven','omit 10 at Perth','omit 10 and 12.5 at Perth']:
   scores=[]
   for st,c in clocks.items():
    keep=np.ones(7,bool)
    if mode=='two' and trial!='all seven':keep[:]=False;keep[4:6]=True
    if st=='PerthCanyon' and trial.startswith('omit'):keep[4]=False;keep[5]='and' not in trial
    if not keep.any():break
    lo,hi,p,streams=obj.inputs[st]
    u,o,b,off=next(s for s in streams if np.min(abs(s[0]-c))<.001);k=np.argmin(abs(u-c))
    diff=10*np.log10(o[k]/b[k]);delta=10*np.log10(o[:,keep].sum(1)/b[:,keep].sum(1));obs=delta[k]
    fit=np.sqrt(np.mean(diff[keep]**2))-np.sqrt(np.mean((diff[keep]-10*np.log10(1+obj.shape[:,keep]*p[l,keep]/b[k,keep]))**2,axis=1))
    scores.append(fit if obs>0 else np.full(len(fit),-np.inf))
    if trial=='original':
     print(label,idx,st,round(c,2),'energy',round(obs,2),'band dB',diff.round(2),'rank',sum(delta>=obs),len(delta),'peak offset',round((lo[l]+hi[l])/2+off[l]-c,2))
     rows.append([label,idx,st,c,obs,*diff,sum(delta>=obs),len(delta),(lo[l]+hi[l])/2+off[l]-c])
   else:
    v=np.min(scores,axis=0);print(idx,trial,round(v.max(),5),obj.labels[v.argmax()],np.round(np.array(scores)[:,v.argmax()],4))
pd.DataFrame(rows,columns=['case','row','site','seconds','energy_excess_dB',*[str(x)+'Hz_dB' for x in bands],'rank','cells','predicted_minus_clock_s']).to_csv('receiver-check.csv',index=False)
for idx in [176893,368557,461063]:
 la=float(z['latitude_deg'][idx]);lo=float(z['longitude_deg'][idx]);tr=np.load(D/'transfer_H01W.npz');az=G.inv(float(tr['station_lon']),float(tr['station_lat']),lo,la)[0]%360
 q=pd.read_csv(P/'cmst2014-30_fig5_HA01_detections.csv');ref=2675 if idx!=461063 else 3065;near=q[abs(q.t_s_after_0000UTC-ref)<40]
 print(idx,'cape az',az,len(near),near[['utc','bearing_deg']].head().values)
