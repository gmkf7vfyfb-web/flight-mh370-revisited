"""Run the November Davey-plus-fuel terminal model on new 00:11 hand-offs."""
from pathlib import Path
import os,subprocess,sys,json,gzip,shutil,time
root=Path(__file__).resolve().parent
engine=root/'engine'; mod='hypotheses/end-of-flight'
nov=Path.home()/'Downloads/mh370-exchange/end-of-flight/final-2026-11-07'
ref=nov/'repo/Claude Science Project Sep 29/engine'/mod
py=str(Path.home()/'.claude-science/conda/envs/python/bin/python')
env={**os.environ,'RAYON_NUM_THREADS':'6','NUMBA_NUM_THREADS':'3','OMP_NUM_THREADS':'3','OPENBLAS_NUM_THREADS':'1','NUMBA_CACHE_DIR':str(root/'numba-cache'),'PYTHONDONTWRITEBYTECODE':'1','MPLCONFIGDIR':str(root/'mpl'),'A1GEN_SPREAD':'v2','A1GEN_K':'1.5','A1GEN_ST_BOUNDS':'0.5,2.5'}
extras=['smoke/snapshot-m0011','smoke/terminal','full/reference-289','full/descent-idle-floor','SEED','smoke/v2-broad','full/family-b-ditching','full/residual-bank-boeing','smoke/trim-at-loss','full/pushover','full/boeing-sequence','full/b-late-onset-proposal','full/holland-estimable','full/a1-aimed-pitchdown','full/piloted-turns','full/run-i','smoke/within-parent-unnormalised','full/c2-silent-aim','full/dive-branch','full/round3-laws','full/bank-cap-uniform']
for name in (sys.argv[1:] if __name__=='__main__' else []):
    case=root/name
    template=root/name.replace('-large','')
    while not (template/'run.json').is_file():
        time.sleep(7)
    chain=[x.replace(str(template.name)+'-size.toml',name+'-size.toml') for x in json.loads((template/'run.json').read_text())['config_paths']]
    terminal=root/(name+'-terminal'); terminal.mkdir(exist_ok=True)
    for k in ([11,12,13,14] if '-large' in name else [1,2,3,4]):
        while not (case/f'bto-bfo/seed-{k}/diagnostics.json').is_file():time.sleep(6)
        prefix=terminal/f'final-{k}'
        if prefix.with_suffix('.npz').exists():continue
        p=case/f'bto-bfo/seed-{k}/handoff-m0011'
        tree=terminal/'snapshot/bto-bfo';tree.mkdir(exist_ok=True,parents=True)
        q=tree/f'seed-{k}'
        if not q.exists():q.symlink_to(p,target_is_directory=True)
        raw=terminal/f'raw-{k}'; compact=terminal/'compact'/f'seed-{k}'
        opts=[str(ref/(a.replace('SEED',f'full/seed-{k}')+'.toml')) for a in extras]
        print(name,k,'terminal',flush=True)
        with (terminal/f'seed-{k}.log').open('w') as f:
            def call(cmd,cwd):
                subprocess.run(cmd,cwd=cwd,env=env,check=True,stdout=f,stderr=subprocess.STDOUT)
            if not (compact/'SHA256SUMS').is_file():
                call([str(engine/'target/release/mh370'),'terminal',str(tree.parent),*chain,*opts,str(raw)],engine)
                call([py,str(ref/'smoke/compact_impacts.py'),'write',str(raw),str(raw/f'bto-bfo/seed-{k}'),str(compact)],engine)
            gz=terminal/f'handoff-{k}.toml.gz'
            with gzip.open(gz,'wb') as out, (p/'handoff.toml').open('rb') as inp:shutil.copyfileobj(inp,out)
            call([py,str(nov/'a1gen_compact_final.py'),str(compact.parent),str(gz),str(prefix),str(k)],nov)
        print(name,k,'finished',flush=True)
