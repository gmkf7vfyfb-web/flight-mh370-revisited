"""Two controlled comparisons of the RNZAF assignment on identical flight/radar processing."""
from figures import OUT,base,decorate,plt,grey,blue
import numpy as np
cur=np.load('direct-impact-curves.npz');fig,axes=base();lines=[]
for ax,fam in zip(axes,['df-large-radar','df-large-csl']):
 for i,stage in enumerate(['drift','drift and photo']):
  line,=ax.plot(cur['latitude'],cur[f'{fam}|D7|{stage}'],ls=['--','-'][i],color=[grey,blue][i],lw=[1.45,1.8][i])
  if ax is axes[0]:lines.append(line)
decorate(fig,axes,['Photo omitted','Photographed panel assigned to flaperon'],lines)
fig.savefig(OUT/'MH370-joint-NPP-and-photo.png');plt.close(fig)
