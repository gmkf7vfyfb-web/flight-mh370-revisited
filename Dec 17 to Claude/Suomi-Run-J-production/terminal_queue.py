"""Propagate each verified full-size core handoff with the archived November terminal model."""
from pathlib import Path
import fcntl,gzip,hashlib,json,os,shutil,subprocess,sys,time
from datetime import datetime,timezone
root=Path(__file__).resolve().parent
spec=json.loads((root/'run-spec.json').read_text())
engine=Path(spec['working_directory'])
nov=Path.home()/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07'
ref=nov/'repo/Claude Science Project Sep 29/engine/hypotheses/end-of-flight'
python=str(Path.home()/'.claude-science/conda/envs/python/bin/python')
env={**os.environ,'RAYON_NUM_THREADS':'8','NUMBA_NUM_THREADS':'4','OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1','NUMBA_CACHE_DIR':str(root/'terminal/numba-cache'),'MPLCONFIGDIR':str(root/'terminal/mpl'),'PYTHONDONTWRITEBYTECODE':'1','A1GEN_SPREAD':'v2','A1GEN_K':'1.5','A1GEN_ST_BOUNDS':'0.5,2.5'}
lock=(root/'logs/terminal.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def record(seed,event):
 with (root/'logs/terminal-events.jsonl').open('a') as f:
  f.write(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),seed=seed,event=event))+'\n')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for buf in iter(lambda:f.read(4194304),b''):h.update(buf)
 return h.hexdigest()
for seed in spec['seeds']:
 core=root/'core'/f'seed-{seed:02d}'
 while not (core/'verified.json').exists():time.sleep(15)
 base=root/'terminal'/f'seed-{seed:02d}';base.mkdir(exist_ok=True)
 if (base/'verified.json').exists():continue
 handoff=core/'bto-bfo'/f'seed-{seed}'/'handoff-m0011';tree=base/'snapshot'/'bto-bfo'
 tree.mkdir(parents=True,exist_ok=True)
 link=tree/f'seed-{seed}'
 if not link.exists():link.symlink_to(handoff,target_is_directory=True)
 gz=base/'handoff-m0011.toml.gz';raw=base/'raw';slim=base/'compact'/f'seed-{seed}';out=base/'final'
 with (base/'terminal.log').open('ab') as log:
  def run(args,cwd):
   subprocess.run(list(map(str,args)),cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
  if not gz.exists():
   temp=gz.with_suffix('.partial')
   with gzip.open(temp,'wb',compresslevel=2) as target,(handoff/'handoff.toml').open('rb') as source:shutil.copyfileobj(source,target,length=1048576)
   temp.replace(gz)
  chain=[(engine if p.startswith('config/') else root/'config')/p for p in spec['configs']]+[root/'config'/f'seed-{seed:02d}.toml']
  opts=[ref/(p.replace('SEED',f'full/seed-{seed}')+'.toml') for p in json.loads((root/'config/terminal-files.json').read_text())]
  record(seed,'starting terminal')
  if not (slim/'SHA256SUMS').exists():
   if not (raw/'run.json').exists():run([root/'bin/mh370','terminal',tree.parent,*chain,*opts,raw],engine)
   run([python,ref/'smoke/compact_impacts.py','write',raw,raw/'bto-bfo'/f'seed-{seed}',slim],engine)
  for line in (slim/'SHA256SUMS').read_text().splitlines():
   expected,filename=line.split();assert digest(slim/filename)==expected
  if not out.with_suffix('.json').exists():run([python,nov/'a1gen_compact_final.py',slim.parent,gz,out,seed],nov)
  import numpy as np
  with np.load(out.with_suffix('.npz')) as z:
   needed=['lat','lon','ke','lw','C_g75','lostc','o_reached','fam','D_D7','D_D8','D_D9','D_D10']
   assert all(len(z[k])==len(z['lat'])>0 for k in needed)
   assert np.isfinite(z['lat']).any()
  # Keep checked compact outputs and final weights. Discard only scratch created by this queue.
  if raw.is_dir():shutil.rmtree(raw)
  (base/'verified.json').write_text(json.dumps(dict(seed=seed,sha256=digest(out.with_suffix('.npz')),rows=len(np.load(out.with_suffix('.npz'))['lat']))))
  record(seed,'verified')
