"""Run the position-conditioned core and the original terminal scenarios from a local Run J installation."""
from pathlib import Path
import argparse, json, os, subprocess, sys, time
here = Path(__file__).resolve().parent
root = here.parent
engine = root/'engine'
binary = here/'engine/target/release/mh370'
pixel = here/'engine/hypotheses/suomi-light/run.toml'
parser=argparse.ArgumentParser()
parser.add_argument('family', choices=['waypoints','df'])
parser.add_argument('phase', choices=['core','terminal'])
parser.add_argument('--threads', type=int, default=5)
parser.add_argument('--tempered',action='store_true')
parser.add_argument('--sensitivity',choices=['nominal','raw','wide','h150420'],default='nominal')
parser.add_argument('--sat-only',action='store_true')
parser.add_argument('--omit',action='store_true')
a=parser.parse_args()
old=a.family+'-large-csl'
name=a.family+('-tempered' if a.tempered else '-pixel')+('' if a.sensitivity=='nominal' else '-'+a.sensitivity)
if a.sensitivity!='nominal':
    pixel=here/(a.sensitivity+'.toml')
if a.sat_only: name+='-sat'
if a.omit: name+='-omit'
run=here/name
cfg=here/(name+'-size.toml')
chain=json.loads((root/old/'run.json').read_text())['config_paths'][:-2]+[str(root/'radar-new.toml'),str(pixel),str(cfg)]
if a.sat_only:
    chain=[v for v in chain if not v.endswith(('radar-full.toml','radar-new.toml'))]
if a.omit:
    chain.remove(str(pixel))
env={**os.environ,'RAYON_NUM_THREADS':str(a.threads)}
def call(args,cwd,out,env):
    subprocess.run(list(map(str,args)), cwd=cwd,stdout=out,stderr=subprocess.STDOUT,check=True,env=env)
if a.phase=='core':
    settings=(root/(old+'-size.toml')).read_text().replace(old,name)
    if a.tempered:
        settings=settings.replace('[100000,50000,250000,50000,250000]','[25000,12500,62500,12500,62500]')
        if not a.omit: settings += '\n[sampler]\ntemper_epochs = ["csl"]\ntemper_stages = 16\ntemper_target_ess = 0.35\ntemper_max_stages = 32\n'
    if a.sensitivity=='h150420':
        settings=settings.replace('temper_epochs = ["csl"]','temper_epochs = ["m1839","csl","m1941","m2041","m2141","m2241","m0011"]')
    cfg.write_text(settings)
    with (here/(name+'.log')).open('w') as f:
        call([binary,*chain,run],engine,f,env)
else:
    import gzip,shutil
    sys.path.insert(0,str(root))
    from endflight import ref,py,nov,extras,env as terminal_env
    env={**terminal_env,'RAYON_NUM_THREADS':'2','NUMBA_NUM_THREADS':'2','OMP_NUM_THREADS':'2'}
    terminal=here/(name+'-terminal')
    terminal.mkdir(exist_ok=True)
    for k in (11,12,13,14):
        core=run/'bto-bfo'/f'seed-{k}'
        while not (core/'diagnostics.json').exists():
            time.sleep(5)
        prefix=terminal/f'final-{k}'
        if prefix.with_suffix('.json').exists(): continue
        with (terminal/f'seed-{k}.log').open('w') as f:
            for ep in (['m2241','m0011'] if a.family=='waypoints' else ['m0011']):
                tree=terminal/('snapshot-'+ep+'-'+str(k))/'bto-bfo'
                tree.mkdir(exist_ok=True, parents=True)
                handoff=core/('handoff-'+ep)
                q=tree/f'seed-{k}'
                if not q.exists(): q.symlink_to(handoff, target_is_directory=True)
                gz=terminal/f'{ep}-{k}.toml.gz'
                with gzip.open(gz,'wb') as dst,(handoff/'handoff.toml').open('rb') as src:shutil.copyfileobj(src,dst)
                raw=terminal/f'raw-{ep}-{k}'
                slim=terminal/ep/f'seed-{k}'
                args=extras if ep=='m0011' else ['smoke/snapshot-m2241','smoke/terminal','smoke/options-m2241','smoke/arm-v2']+extras[2:]
                opts=[ref/(s.replace('SEED',f'full/seed-{k}')+'.toml') for s in args]
                if a.family=='waypoints':
                    opts.extend([root/'children8.toml',ref/'smoke/deliberate-control-all4.toml',ref/'smoke/fuel-cue-exact.toml'])
                if ep=='m2241':
                    opts.extend([root/'plannedonly.toml',ref/'smoke/score-select-2241.toml',ref/'smoke/onset-window-2241.toml'])
                if not (slim/'SHA256SUMS').is_file():
                    call([binary,'terminal',tree.parent,*chain,*opts,raw],engine,f,env)
                    if a.family=='waypoints': call([py,ref/'smoke/slim_impacts.py',raw,k,slim],engine,f,env)
                    else: call([py,ref/'smoke/compact_impacts.py','write',raw,raw/f'bto-bfo/seed-{k}',slim],engine,f,env)
            if a.family=='waypoints':
                call([py,nov/'a1gen_final.py',terminal/'m2241',terminal/'m0011',terminal/f'm2241-{k}.toml.gz',gz,prefix,k],nov,f,env)
            else:
                call([py,nov/'a1gen_compact_final.py',terminal/'m0011',gz,prefix,k],nov,f,env)
