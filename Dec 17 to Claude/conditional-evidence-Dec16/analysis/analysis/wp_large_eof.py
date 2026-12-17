from pathlib import Path
import time,sys,gzip,shutil,subprocess,json
from endflight import env,root,engine,ref,py,nov,extras
(root/'children8.toml').write_text('[terminal]\nchildren=8\n')
(root/'plannedonly.toml').write_text('[hypotheses.end-of-flight.onset]\nmechanism_weights=[1.0,1.0,0.0]\n')
for name in sys.argv[1:]:
 case=root/name; terminal=root/(name+'-terminal');terminal.mkdir(exist_ok=True)
 template=name.replace('-large','')
 chain=[p.replace(template+'-size.toml',name+'-size.toml') for p in json.loads((root/template/'run.json').read_text())['config_paths']]
 for k in [11,12,13,14]:
  while not (case/f'bto-bfo/seed-{k}/diagnostics.json').exists():time.sleep(5)
  prefix=terminal/f'final-{k}'
  if prefix.with_suffix('.json').exists():continue
  with (terminal/f'seed-{k}.log').open('w') as f:
   def call(cmd,cwd):subprocess.run(cmd,cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
   for ep in ['m0011','m2241']:
    handoff=case/f'bto-bfo/seed-{k}/handoff-{ep}';tree=terminal/('snapshot-'+ep)/'bto-bfo';tree.mkdir(parents=True,exist_ok=True)
    q=tree/f'seed-{k}'
    if not q.exists():q.symlink_to(handoff,target_is_directory=True)
    gz=terminal/f'{ep}-{k}.toml.gz'
    with gzip.open(gz,'wb') as out, (handoff/'handoff.toml').open('rb') as inp:shutil.copyfileobj(inp,out)
    raw=terminal/f'raw-{ep}-{k}'; slim=terminal/ep/f'seed-{k}'
    if (slim/'SHA256SUMS').exists():continue
    args=['smoke/snapshot-'+ep,'smoke/terminal']+(['smoke/options-m2241','smoke/arm-v2'] if ep=='m2241' else [])+extras[2:]
    opts=[str(ref/(a.replace('SEED',f'full/seed-{k}')+'.toml')) for a in args]+[str(root/'children8.toml'),str(ref/'smoke/deliberate-control-all4.toml'),str(ref/'smoke/fuel-cue-exact.toml')]
    if ep=='m2241':opts.extend([str(root/'plannedonly.toml'),str(ref/'smoke/score-select-2241.toml'),str(ref/'smoke/onset-window-2241.toml')])
    print(name,k,ep,flush=True)
    call([str(engine/'target/release/mh370'),'terminal',str(tree.parent),*chain,*opts,str(raw)],engine)
    call([py,str(ref/'smoke/slim_impacts.py'),str(raw),str(k),str(slim)],engine)
   call([py,str(nov/'a1gen_final.py'),str(terminal/'m2241'),str(terminal/'m0011'),str(terminal/f'm2241-{k}.toml.gz'),str(terminal/f'm0011-{k}.toml.gz'),str(prefix),str(k)],nov)
