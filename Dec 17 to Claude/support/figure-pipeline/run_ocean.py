import pathlib,json,time,subprocess,os,re
import numpy as np
W=pathlib.Path(__file__).resolve().parent
while 'df-tempered-h150420 done' not in (W/'spatial.log').read_text():time.sleep(2)
p=np.load(W/'df-tempered-h150420-spatial.npz')['D7flight'];g=np.load(W/'geo.npz')
assert np.isclose(p.sum(),1)
j,i=np.unravel_index(np.argmax(p/g['cell']),p.shape);y=float(g['y'][j]);x=float(g['x'][i]);print('release',x,y,flush=True)
(W/'release.toml').write_text(f'releases = [[{x}, {y}, 1394237977.0]]\ntimes = [1425773977.0, 1457309977.0, 1488845977.0]\n')
exe=next(f for f in (W/'ocean-engine/target/release/deps').glob('mh370_hypotheses-*') if f.suffix!='.d')
for model in ['globcurrent','glorys12']:
 text=(W/'sources'/('final-'+model+'-1.toml')).read_text()
 for k,val in [('current_manifest',W/'forcing'/(model+'-full.series.json')),('wind10_manifest',W/'forcing/era5-full.series.json'),('gshhg_path',pathlib.Path('/Users/pete/Downloads/mh370-ocean-data/gshhg/gshhs_f.b'))]:
  text=re.sub('^'+k+' = .*$',k+' = "'+str(val)+'"',text,flags=re.M)
 text=text.replace('particles_per_class = 6250','particles_per_class = 313').replace('threads = 88','threads = 6')
 text=re.sub(r'^always_transport = .*$', '', text, flags=re.M)
 cfg=W/(model+'.toml');cfg.write_text(text)
 with (W/(model+'.log')).open('w') as f:
  subprocess.run([exe,'::snapshots','--ignored','--nocapture','--test-threads=1'],env={**os.environ,'DRIFT_CONFIG':str(cfg),'SNAP_SPEC':str(W/'release.toml'),'SNAP_OUT':str(W/(model+'.bin'))},cwd=W/'ocean-engine',stdout=f,stderr=subprocess.STDOUT,check=True)
 assert (W/(model+'.bin')).stat().st_size==32*4*313*40
