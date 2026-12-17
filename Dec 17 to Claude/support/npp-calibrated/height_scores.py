from pathlib import Path
import time,subprocess,sys,os
r=Path(__file__).resolve().parent
seeds=(11,12,13,14)
for c in ['waypoints-tempered-h150420','waypoints-tempered-h150420-sat']:
    while not all((r/(c+'-terminal')/f'final-{s}.json').is_file() for s in seeds):time.sleep(12)
    subprocess.run([sys.executable,r/'compare.py','--project',r.parent,'--expanded','/Users/pete/Documents/MH370-analysis/Lyne-35-Dec16/analysis-package','--output',r/'scores',c],env={**os.environ,'OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'},check=True)
