"""Package final numeric products and their input configuration records."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sqlite3, shutil, csv, json, os, hashlib
from photo import src, tabfile, ROOT
from compact_rows import write_rows
import pandas as pd
import numpy as np
from scipy.ndimage import gaussian_filter1d
out=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
pkg=Path('package');pkg.mkdir(exist_ok=True); art=next((ROOT/'.claude-science/orgs').glob('*/artifacts/proj_9cc1a5a85f63'))
def copy(source,dest):
 dest=pkg/dest;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
u=pd.read_csv('direct-impact-seeds.csv')
u=u[u['case'].str.contains('-large-')].copy()
u['model']=u['case'].str.split('-large-').str[0]
u['identification']=u['case'].str.split('-large-').str[1]
w=u.pivot(index=['model','D','stage','seed'],columns='identification',values='other_seeds_median').reset_index()
w['northward_shift_deg']=w.radar-w.csl
w.to_csv('paired-omit-one.csv',index=False)
for name in ['paired-omit-one.csv','direct-impact-summary.csv','direct-impact-seeds.csv','direct-impact-curves.npz','direct-impact-maps.npz','airborne-direct.csv','airborne-archive.csv','photo-paired-summary.csv','drifter-joint-scores.csv','photo-width-sensitivity.csv','lyne-credible-regions.csv','expanded-grid-photo-node-sensitivity.csv','grid-support.txt','source-nodes.txt','radar_rows.csv.gz']:
 copy(name,'results/'+name)
for name in ['photo-paired-summary.csv','photo-width-sensitivity.csv','lyne-credible-regions.csv']:
 copy(Path('recovery60')/name,'results/60-day-delay/'+name)
for name in ['direct.py','large.py','wp_large.py','endflight.py','wp_endflight.py','wp_large_eof.py','summarize.py','airborne.py','radar.py','photo.py','compact_rows.py','reweight_impact.py','australia.py','photo_width.py','support.py','grid_audit.py','source_nodes.py','joint_photo_plot.py','export_map.py','expanded_score.py','course.py','airborne_figure.py','figures.py','lyne_map.py']:
 copy(name,'analysis/'+name)
for name in ['radar-new.toml','radar-csl.toml','df-large-csl-size.toml','df-large-radar-size.toml','waypoints-large-csl-size.toml','waypoints-large-radar-size.toml']:
 copy(name,'config/'+name)
copy('build-provenance.json','config/build-provenance.json')
for path in art.glob('*/*radar-fix-per-fix-outlier.patch'):copy(path,'config/radar-fix-per-fix-outlier.patch')
for n in ['L1_e0-light.toml','L2_e0-light.toml','run-j-smoke-with-suomi-npp-light-summary.csv']:
 copy(next(art.glob('*/*'+n)),'original-records/claude-light-smoke/'+n)
for n in ['drift_augmented_design_B_nodes.csv','drift_augmented_smoke_results.csv','drift_smoke_hole_vs_arc_joint_likelihood.csv','drift_smoke_hole_vs_arc_per_find.csv','end_of_flight_vs_PL_hole.csv','sighting_update_with_ratio.csv']:
 copy(src/'out'/n,'original-records/'+n)
copy(src/'handoff/augB_legs.json','original-records/augB_legs.json')
copy(tabfile,'original-records/native-drift35-node-log-likelihoods.csv')
copy(src/'REPORT-lyne-conditional-hypotheses-2026-12-09.md','original-records/Claude-Lyne-photo-9-Dec.md')
copy('scope.md','README.md')
copy('deskstar-project.md','deskstar-project.md')
copy('camera.csv','original-records/RNZAF-frame-log-extract.csv')
copy('/tmp/suomi_match_dec12/tables/README.txt','original-records/NASA-pixel-and-archive-notes.txt')
for c in ['df','waypoints']:
 for a in ['radar','csl']:
  n=c+'-large-'+a;root=Path(n)
  write_rows(n,pkg/'impact-particles')
  copy(root/'run.json','config/'+n+'/run.json')
  for p in (root/'bto-bfo').glob('seed-*/diagnostics.json'):copy(p,'diagnostics/'+n+'/'+p.parent.name+'.json')
  for p in Path(n+'-terminal').glob('final-*.json'):copy(p,'diagnostics/'+n+'/terminal-'+p.name)
db=next((ROOT/'.claude-science/orgs').glob('*/operon-cli.db'))
con=sqlite3.connect('file:'+str(db)+'?mode=ro&immutable=1',uri=True)
rec=con.execute("select body from memories where subject_project_id=? and body like '%AUGB CHAIN FINISHED%'",('proj_9cc1a5a85f63',)).fetchone()[0]
(pkg/'original-records/deskstar-completion-note.txt').write_text('Claude project record checked on 11 December 2026.\n\n'+rec+'\n')
ac=np.load('direct-impact-curves.npz')
pd.DataFrame({k:ac[k] for k in ac.files}).to_csv(pkg/'results/impact-latitude-curves.csv',index=False)
bins=np.arange(-20,65.001,.1);rc={'latitude_S':(bins[:-1]+bins[1:])/2}
for f in ('df','wp'):
 z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{f}.npz')
 for d in ['D7','D10']:
  for a in ['off','on']:
   v=np.load(f'{f}-{d}-photo-{a}.npy');h=np.histogram(-z['latitude_deg'][v[:,0].astype(int)],bins,weights=v[:,1])[0];rc[f+'|'+d+'|photo '+a]=gaussian_filter1d(h,4)/.1
pd.DataFrame(rc).to_csv(pkg/'results/photo-latitude-curves.csv',index=False)
for p in out.glob('*.png'):copy(p,'figures/'+p.name)
for n in ['radar-registration.txt','grid-coverage.csv','Australian-nonfind-sensitivity.csv','Lyne-credible-contours.geojson','npp-course.csv','paper-table.csv','airborne-latitude-curves.csv']:
 if Path(n).exists():copy(n,'results/'+n)
extra=Path('expanded-production')
if extra.exists():
 for p in extra.glob('*'):
  if p.is_file():copy(p,'expanded-production/'+p.name)
files=sorted(p for p in pkg.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt')
(pkg/'SHA256SUMS.txt').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(pkg))+'\n' for p in files))
outzip=out/'MH370-conditional-analysis.zip'
with ZipFile(outzip,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for p in [*files,pkg/'SHA256SUMS.txt']:z.write(p,p.relative_to(pkg))
with ZipFile(outzip) as z:
 assert z.testzip() is None
print('ZIP members',len(files)+1,'bytes',outzip.stat().st_size)
