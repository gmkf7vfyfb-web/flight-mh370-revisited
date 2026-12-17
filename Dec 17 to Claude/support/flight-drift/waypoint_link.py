from pathlib import Path
import numpy as np, pandas as pd, json,sys
root=Path('/Users/pete/Downloads/mh370-exchange'); out=Path('/tmp/suomi_match_dec12')
fam='run-j-waypoints'
R=root/'core/run-j'/fam
E=root/'end-of-flight/run-j'/fam
archive=np.load(root/'end-of-flight/final-2026-11-07/results/eof-final-handoff-wp.npz')
x=np.load(out/(fam+'.npy')); ends=np.load(out/(fam+'-end.npy'))
def bits(a):
 a=np.asarray(a,dtype=np.float32).copy()
 a[np.isnan(a)]=np.nan
 return a.view(np.uint32)
def label(kk,s):
 d=R/'bto-bfo'/f'seed-{s}'
 h=np.load(d/'handoff-m0011/handoff.npy'); diag=json.loads((d/'diagnostics.json').read_text())
 e=ends[kk]; xx=x[kk]
 # Source group is an identical upstream saved geometry plus the latest recorded altitude.
 g, geom=np.unique(xx[:,[4,15,16,17,18]],axis=0,return_inverse=True); geom=geom.ravel()
 labels=np.full(len(h),-1,dtype=int)
 for m,info in enumerate(diag['modes']):
  last=info['epochs'][-2:]
  assert [a['epoch'] for a in last]==['m0019a','m0019b']
  if any(a['resampled'] for a in last):continue
  a=np.flatnonzero(e[:,5]==m); ih=np.flatnonzero(h[:,6]==m)
  if not len(a) or not len(ih):continue
  j=e[a,0].astype(int)-sum(diag['particles_per_mode'][:m]); jp=h[ih,12].astype(int)
  assert np.all(np.diff(j)>=0)
  idxhand=np.argsort(jp); ih=ih[idxhand]; jp=jp[idxhand]
  # Physical state after the 00:11 resampling. A clone group shares its entire pre-00:11 history.
  st, state=np.unique(h[ih][:,[1,2,3,10]],axis=0,return_inverse=True); state=state.ravel()
  lo=np.searchsorted(jp,j,side='right')-1; hi=np.searchsorted(jp,j,side='left')
  ok=(lo>=0)&(hi<len(ih)); lo=np.clip(lo,0,len(ih)-1); hi=np.clip(hi,0,len(ih)-1)
  ok &= (state[lo]==state[hi]) & (h[ih[lo],10]==e[a,4])
  anchors=pd.DataFrame(dict(state=state[lo[ok]],geom=geom[a[ok]])).groupby('state').geom.agg(['min','max'])
  assert (anchors['min']==anchors['max']).all()
  lookup=np.full(len(st),-1);lookup[anchors.index]=anchors['min']
  L=lookup[state]
  # Only bracket equal saved geometry within one root. The systematic resampler preserves order.
  rr=np.searchsorted(j,jp,'left');ll=np.searchsorted(j,jp,'right')-1
  ok=(rr<len(j))&(ll>=0); rr=np.clip(rr,0,len(j)-1);ll=np.clip(ll,0,len(j)-1)
  ok &= (geom[a[ll]]==geom[a[rr]]) &(e[a[ll],4]==e[a[rr],4]) &(e[a[ll],4]==h[ih,10])
  assert np.all((L[ok]<0)|(L[ok]==geom[a[ll[ok]]]))
  L[ok]=geom[a[ll[ok]]]; labels[ih]=L
 return g,labels,h
# Each retained primary and kernel impact preserves the archived mass and first/final flameout fields from its input row.
def keys(ffirst,ffinal,mass):
 return pd.DataFrame(dict(first=bits(ffirst),final=bits(ffinal),mass=bits(mass)))
seeds=archive['seed']; ffirst=archive['first_flameout_s_after_001929']; ffinal=archive['final_flameout_s_after_001929']; mass=archive['mass_kg']
outx=np.full((len(seeds),5),np.nan)
for s in range(1,25):
 g,labs,h=label(x[:,0]==s,s)
 p=E/f'seed-{s}'; a=np.load(p/'impacts32.npy',mmap_mode='r')
 origp=np.load(p/'parents32.npy',mmap_mode='r')
 c=json.loads((p/'run.json').read_text()); col=c['impact_columns'].index
 t0=c['compact']['T0_unix_s']; t29=1394237969.416
 parent=a[:,col('parent')].astype(int)
 assert np.array_equal(origp[:,0],np.arange(len(h)))
 # Check the ancestry table is from this core handoff, normalising each weight vector.
 w=h[:,0]*np.exp(h[:,13]); wp=origp[:,1].astype(float)
 assert np.array_equal(origp[:,2],h[:,6])
 tau=a[::991,col('latent:davey_tau_h')]; tmask=np.isfinite(tau)
 assert tmask.sum()>0 and np.allclose(tau[tmask],h[parent[::991][tmask],5],rtol=2e-6)
 final=a[:,col('t_realised_flameout_s')].astype(float)+t0
 first=np.where(a[:,col('latent:ap_loss_config')]==2,a[:,col('t_onset_s')].astype(float)+t0,final)
 df=keys(first-t29,final-t29,a[:,col('mass_kg')])
 # Check all possible input parents with the same key agree on the early path. Unknown disqualifies.
 df['geom']=labs[parent]
 groups=df.groupby(['first','final','mass'],sort=False).geom.agg(['min','max'])
 pick=np.flatnonzero(seeds==s); test=keys(ffirst[pick],ffinal[pick],mass[pick]).join(groups,on=['first','final','mass'])
 valid=(test['min']>=0)&(test['min']==test['max'])
 outx[pick[valid]]=g[test.loc[valid,'min'].astype(int)]
 print('seed',s,'lineage states %',round(100*np.mean(labs>=0),2),'archive signature %',round(100*test['min'].notna().mean(),2),'confirmed early %',round(100*valid.mean(),2),flush=True)
 np.save(Path('/tmp/mh370-dec16-analysis/wp_surfgeom.npy'),outx)
