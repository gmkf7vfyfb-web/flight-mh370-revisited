"""Run the complete paper analysis after the separately verified simulation queues finish."""
import fcntl,os,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];paper=root/'paper';result=paper/'results';logs=root/'logs'
lock=(logs/'paper-completion.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','OMP_NUM_THREADS':'2','MPLCONFIGDIR':'/tmp/mh370-science-mpl','PYTHONUNBUFFERED':'1'}
def run(path,*args):
 with (logs/('paper-'+path.stem+'.log')).open('ab') as log:
  subprocess.run([sys.executable,'-u',str(path),*args],cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
def ensure_analysis():
 for i in range(1,17):
  while not (root/'terminal'/f'seed-{i:02d}'/'verified.json').exists():time.sleep(15)
 # Existing seed workers normally finish within 30 seconds of the terminal queue.
 # Independently fill any missing seed histograms and rankings from cached evidence.
 time.sleep(45)
 cache=Path((logs/'terminal-work-path').read_text().strip());sys.path.insert(0,str(root));import assess_components as ac,rank_blocks as rb
 leaves=[]
 for i in range(1,17):
  home=cache/f'seed-{i:02d}';dest=root/'diagnostics'/f'seed-{i:02d}-histograms.npz'
  if not dest.exists():ac.make_seed(i,home/'scored.npz',home/'handoff.toml',dest)
  rankfile=dest.with_name(dest.name.replace('histograms','search'))
  if not rankfile.exists():rb.make_seed(i,rankfile)
  leaves.append(dest)
 for i in range(9):
  if all((root/'diagnostics'/s).exists() for s in ['production-components.csv','production-search-ranks.csv','production-search-blocks.npz']):break
  time.sleep(30)
 if not (root/'diagnostics/production-components.csv').exists():ac.catalogue(leaves,root/'diagnostics/production-components.csv')
 if not (root/'diagnostics/production-search-blocks.npz').exists():run(root/'rank_blocks.py')
if __name__=='__main__':
 ensure_analysis()
 run(paper/'summarise.py')
 run(paper/'validate.py')
 run(paper/'plot_maps.py')
 run(paper/'plot_drift.py')
 run(paper/'energy_acoustics.py')
 (logs/'full-paper-complete.txt').write_text('Full ensemble, tables, independent numerical validation and nine individual paper figures produced. Check the renders before delivery.\n')
