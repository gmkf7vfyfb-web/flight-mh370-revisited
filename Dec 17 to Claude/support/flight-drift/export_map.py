"""Export complete contour lines in geographic coordinates, including off-panel islands."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.special import logsumexp
from photo import ROOT
z=np.load(ROOT/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
edges_y=np.arange(-70,-.01,.1); edges_x=np.arange(50,150.01,.1)
ys=(edges_y[1:]+edges_y[:-1])/2;xs=(edges_x[1:]+edges_x[:-1])/2
f=[];lat=z['latitude_deg'];lon=z['longitude_deg']
for label in ('Flight','Flight + drift','Flight + drift + photo'):
 if label=='Flight':
  idx=np.arange(len(lat));l=z['log_weight_D7'].astype(float);w=np.exp(l-logsumexp(l))
 else:
  arr=np.load('df-D7-photo-'+('on' if label.endswith('photo') else 'off')+'.npy');idx=arr[:,0].astype(int);w=arr[:,1]
 h=gaussian_filter(np.histogram2d(lat[idx],lon[idx],[edges_y,edges_x],weights=w)[0],3)
 d=h/np.cos(np.radians(ys))[:,None];ix=np.argsort(d.ravel())[::-1];u=np.cumsum(h.ravel()[ix])
 for prob in (.5,.9,.95,.99):
  level=d.ravel()[ix[np.searchsorted(u,u[-1]*prob)]]
  fig,ax=plt.subplots();cn=ax.contour(xs,ys,d,levels=[level]);lines=[s.round(5).tolist() for s in cn.allsegs[0] if len(s)>1];plt.close(fig)
  f.append({'type':'Feature','properties':{'evidence':label,'probability':prob,'sigma_degrees':.3,'archive':'Davey + fuel, 7 November D7'},'geometry':{'type':'MultiLineString','coordinates':lines}})
f.append({'type':'Feature','properties':{'name':'Lyne proposed source'},'geometry':{'type':'Point','coordinates':[100.28,-33]}})
Path('Lyne-credible-contours.geojson').write_text(json.dumps({'type':'FeatureCollection','features':f},separators=(',',':'))+'\n')
