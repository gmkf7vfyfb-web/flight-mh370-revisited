from pathlib import Path
import sys, time, os,subprocess,zipfile
here=Path(__file__).resolve().parent
folder=Path('/Users/pete/Documents/MH370-analysis/NPP-observation-model')
required=['waypoints-tempered-h150420','waypoints-tempered-h150420-sat','waypoints-tempered-sat-omit','waypoints-large-radar']
env={**os.environ,'MPLCONFIGDIR':str(here.parent/'mpl'),'OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'}
while not all((here/'scores'/case/'complete').exists() for case in required):time.sleep(15)
def run(*args,file=None):
    subprocess.run([sys.executable,*(str(arg) for arg in args)],cwd=here,env=env,check=True,stdout=file)
with (here/'audit.log').open('w') as f:run('audit.py',file=f)
run('figures.py',here/'scores',folder)
run('collect_impact_rows.py')
assert len(list((here/'compact-primary').glob('*.npz')))==16
run('deliver.py')
with zipfile.ZipFile(folder/'MH370-Suomi-observation-analysis.zip') as z:
    assert z.testzip() is None
    tmp=here/'packed-check'
    for p in z.namelist():
        if p.startswith(('analysis/','impact-particles/','inputs/')) or p=='results/MH370-Suomi-PDF-comparisons.csv':z.extract(p,tmp)
with (here/'bundle-check.log').open('w') as f:run(tmp/'analysis/reproduce_primary.py',file=f)
print('Primary PDF comparison, figures and self-contained numerical check finished.',flush=True)
