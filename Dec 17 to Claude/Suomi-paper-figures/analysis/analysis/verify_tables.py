"""Verify the Table 1 and impact-energy CSVs against the four saved impact ensembles.
Run from the unpacked data bundle with Python 3 and NumPy.
"""
from pathlib import Path
import csv
import numpy as np
base=Path(__file__).resolve().parents[1]
def read(name):
 with (base/'tables'/name).open() as stream:return list(csv.DictReader(stream))
table=read('Suomi-Table-1.csv');energies=read('Suomi-impact-energy.csv')
def norm(x):
 ok=np.isfinite(x);w=np.zeros(len(x));w[ok]=np.exp(x[ok]-x[ok].max());return w/w.sum()
for fam in ['df','waypoints']:
 for pixel in ['False','True']:
  file=(fam+('-tempered-h150420' if pixel=='True' else '-large-radar')+'-audit.npz')
  with np.load(base/'inputs'/file) as z:
   result=[]
   for spec in ['D7','D8','D9','D10']:
    lp=z[spec].astype(float);w=norm(lp+z['drift']);miss=z['miss'];uns=z['unsearched'];inside=z['inside_R99']
    ev=w@miss;pa=w@((miss-uns)*inside)/ev;pb=w@(uns*inside)/ev
    result.append([ev,pa,pb,1-pa-pb])
    ref=next(v for v in energies if (v['family'],v['pixel'],v['D'])==(fam,pixel,spec));wf=norm(lp);ix=np.argsort(z['ke'])
    med=np.interp(.5,np.cumsum(wf[ix])/wf.sum(),z['ke'][ix]);assert abs(med-float(ref['median_GJ']))<1e-5
   result=np.array(result);weight=result[:,0]/result[:,0].sum();res=np.vstack([np.c_[result,weight],np.r_[result[:,0].mean(),weight@result[:,1:],1.]])
   for v,r in zip(res, [r for r in table if r['family']==fam and r['pixel']==pixel]):
    assert np.allclose(v*100,[float(r[k]) for k in ['Z_pct','PA_pct','PB_pct','PC_pct','treatment_weight_pct']],rtol=0,atol=5e-6)
print('Verified all 20 Table 1 rows, treatment weights and all 16 impact energy medians.')
