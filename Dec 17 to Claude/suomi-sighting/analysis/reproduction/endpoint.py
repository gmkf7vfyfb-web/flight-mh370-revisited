from pathlib import Path
import numpy as np,json
root=Path('/Users/pete/Downloads/mh370-exchange/core/run-j')
out=Path('/tmp/suomi_match_dec12')
offsets=np.loadtxt(out/'resample_offsets.txt')
for fam in ['run-j-repro-radar','run-j-waypoints']:
 x=np.load(out/(fam+'.npy')); full_stats=[]; link=[]
 for p in sorted((root/fam/'bto-bfo').glob('seed-*'),key=lambda x:int(x.name[5:])):
  s=int(p.name[5:]); u=offsets[s-1]; info=json.loads((p/'diagnostics.json').read_text()); n=np.array(info['particles_per_mode']); prob=np.array([m['posterior_probability'] for m in info['modes']])
  mode=np.searchsorted(np.cumsum(prob)*2000,np.arange(2000)+u[0]); a=np.load(p/'final.npy',mmap_mode='r')
  chosen=[]; offset=0
  for i in range(5):
   mass=np.asarray(a[offset:offset+n[i],0],float)
   cdf=np.cumsum(mass); cdf/=cdf[-1]; count=(mode==i).sum()
   picks=np.searchsorted(cdf*2000,np.arange(count)+u[1+i]); chosen.extend(picks+offset)
   offset+=n[i]
  ind=np.array(chosen); rr=a[ind]; assert np.array_equal(rr[:,12],mode)
  xy=np.load(p/'routes.npy',mmap_mode='r')[:,0,:]
  keys=np.c_[rr[:,12],rr[:,11]]
  # All descendants of the same initial particle have exactly the same initial position.
  uniq=np.unique(np.c_[keys,xy],axis=0)
  if len(uniq)!=len(np.unique(keys,axis=0)): print('origin mismatch',fam,s,len(uniq)-len(np.unique(keys,axis=0)))
  # Compare terminal speeds implied by the 468 s elapsed since the last saved polyline point.
  last=x[x[:,0]==s,13:15]; speed=np.hypot((rr[:,1]-last[:,0])*111,(rr[:,2]-last[:,1])*111*np.cos(np.deg2rad(last[:,0])))*3600/468
  if np.max(speed)>1550: print('speed outlier',fam,s,np.sum(speed>1550),np.max(speed))
  link.append(np.c_[ind,rr[:,1],rr[:,2],rr[:,3],rr[:,11],rr[:,12],speed])
  h,_=np.histogram(-a[:,1],bins=np.arange(-10,61,.1),weights=None) if False else (None,None)
  # Weight the full posterior without rounding accumulations in float32.
  bins=np.arange(-10,61.00001,.1); slots=np.clip(np.searchsorted(bins,-a[:,1],'right')-1,0,len(bins)-2)
  full_stats.append(np.bincount(slots,weights=a[:,0],minlength=len(bins)-1))
  print(fam,s,'ok',flush=True) if s%8==0 else None
 np.save(out/(fam+'-end.npy'),np.concatenate(link)); np.save(out/(fam+'-fullhist.npy'),np.array(full_stats))
