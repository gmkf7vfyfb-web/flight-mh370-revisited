"""Run the full non-waypoint ensemble, with each seed independently resumable."""
from pathlib import Path
from datetime import datetime,timezone
import subprocess,os,json,fcntl,sys
root=Path(__file__).resolve().parent
spec=json.loads((root/'run-spec.json').read_text())
lock=(root/'logs/core.lock').open('a+')
fcntl.flock(lock, fcntl.LOCK_EX if '--wait-for-lock' in sys.argv else fcntl.LOCK_EX | fcntl.LOCK_NB)
reference = Path(spec['working_directory']) / '.sources/davey-2016/fig10-3-bfo-latitude-pdf.csv'
if not reference.is_file():
 raise FileNotFoundError(reference)
def record(seed,state):
 with (root/'logs/core-events.jsonl').open('a') as f:
  f.write(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),seed=seed,state=state))+'\n')
for seed in spec['seeds']:
 out=root/'core'/f'seed-{seed:02d}'
 if (out/'verified.json').exists():continue
 cfg=[(Path(spec['working_directory']) if p.startswith('config/') else root/'config')/p for p in spec['configs']]+[root/'config'/f'seed-{seed:02d}.toml']
 if not (out/'run.json').is_file():
  record(seed,'starting')
  with (root/'logs'/f'core-{seed:02d}.log').open('ab') as log:
   result=subprocess.run([str(root/'bin/mh370'),*map(str,cfg),str(out)],cwd=spec['working_directory'],env={**os.environ,'RAYON_NUM_THREADS':str(spec['threads'])},stdout=log,stderr=subprocess.STDOUT)
  if result.returncode:
   record(seed,'exit '+str(result.returncode));sys.exit(result.returncode)
 if not (out/'summary.json').is_file():
  subprocess.run([str(root/'bin/mh370'), 'summarise', str(out)], cwd=spec['working_directory'], check=True)
 meta=json.loads((out/'run.json').read_text());sam=meta['assumptions']['sampler'];assert sam['particles_per_mode']==spec['particles_per_mode'] and sam['seeds']==[seed]
 base=out/'bto-bfo'/f'seed-{seed}'
 assert (base/'handoff-m0011/handoff.toml').stat().st_size>0 and (base/'final.npy').stat().st_size>0
 (out/'verified.json').write_text(json.dumps(dict(seed=seed,particles=sum(sam['particles_per_mode']),runtime_s=meta['runtime_s'])))
 record(seed,'verified')
