"""Airborne latitude at the final satellite burst from full core particle arrays."""
from pathlib import Path
import json
import numpy as np,pandas as pd
from scipy.ndimage import gaussian_filter1d
from scipy.special import logsumexp
from figures import OUT,grey,blue,base,decorate,plt
bins=np.arange(-90.,90.0001,.1);mids=(bins[1:]+bins[:-1])/2
fig,axes=base();lines=[];ord={'latitude_S':mids}
for ax,fam in zip(axes,['df','waypoints']):
 for i,cond in enumerate(['radar','csl']):
  case=f'{fam}-large-{cond}';hist=[];lz=[]
  for k in range(11,15):
   p=Path(case)/'bto-bfo'/f'seed-{k}';a=np.load(p/'final.npy',mmap_mode='r');wt=a[:,0].astype(float);wt/=wt.sum()
   hist.append(np.histogram(-a[:,1],bins,weights=wt)[0]);lz.append(json.loads((p/'diagnostics.json').read_text())['log_evidence'])
  w=np.exp(lz-logsumexp(lz));v=gaussian_filter1d(w@np.array(hist),4)/.1;ord[case]=v
  line,=ax.plot(mids,v,ls=['--','-'][i],lw=[1.45,1.8][i],c=[grey,blue][i])
  if ax is axes[0]:lines.append(line)
decorate(fig,axes,['NPP omitted','NPP light assigned to MH370'],lines)
for ax in axes:ax.set_xlabel('Airborne latitude at 00:19:37 (°S)')
fig.savefig(OUT/'MH370-NPP-0019-airborne.png');plt.close(fig)
pd.DataFrame(ord).to_csv('airborne-latitude-curves.csv',index=False)
