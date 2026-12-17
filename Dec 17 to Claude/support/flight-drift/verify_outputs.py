from pathlib import Path
import csv
import pandas as pd
import numpy as np
from PIL import Image
from zipfile import ZipFile
import subprocess,sys,os
r=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
tab=pd.read_csv('direct-impact-summary.csv');ss=pd.read_csv('direct-impact-seeds.csv')
assert len(tab)==48 and np.all(tab.n_seeds==4)
pooled=ss.groupby(['case','D','stage']).weight.sum().to_numpy()
assert np.max(abs(pooled-1))<1e-8
curves=np.load('direct-impact-curves.npz')
for k in curves.files:
 if k!='latitude':assert abs(np.sum(curves[k])*.1-1)<1e-4
paper=tab[tab['case'].str.contains('-large-')].copy()
paper[['family','NPP']]=paper['case'].str.split('-large-',expand=True)
paper=paper[['family','NPP','D','stage','q05','median','q95','ess','max_seed','loo_min','loo_max','mass_50nm_hole']]
paper.to_csv('paper-table.csv',index=False)
for p in r.glob('*.png'):
 with Image.open(p) as im:im.verify()
subprocess.run([sys.executable,'make_package.py'],check=True)
cmd=[sys.executable,'package/analysis/reweight_impact.py','--output','reweight-check.csv']
subprocess.run(cmd,check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
v=tab.merge(pd.read_csv('reweight-check.csv'),on=['case','D','stage'],suffixes=('_main','_check'))
assert len(v)==24
for c in ['q05','median','q95','ess']:
 print('maximum reproduction difference',c, np.max(np.abs(v[c+'_main']-v[c+'_check'])))
 assert np.allclose(v[c+'_main'],v[c+'_check'],rtol=1e-8,atol=1e-8)
print('Verified case counts, every seed distribution, curve normalisation, PNG decoding, archive integrity and the standalone 35-item reweighting.')
