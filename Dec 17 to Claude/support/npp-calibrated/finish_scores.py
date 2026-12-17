from pathlib import Path
import sys,time,subprocess,os
here=Path(__file__).resolve().parent
cases=['df-pixel','waypoints-pixel','df-tempered','waypoints-tempered','waypoints-tempered-raw','waypoints-tempered-wide','waypoints-tempered-sat','waypoints-tempered-sat-omit']
while cases:
    for c in cases.copy():
        if (here/'scores'/c/'complete').exists():
            cases.remove(c)
            continue
        if all((here/(c+'-terminal')/f'final-{s}.json').exists() for s in (11,12,13,14)):
            subprocess.run([sys.executable,here/'compare.py','--project',here.parent,'--expanded','/Users/pete/Documents/MH370-analysis/Lyne-35-Dec16/analysis-package','--output',here/'scores',c],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'})
            cases.remove(c)
    if cases:time.sleep(12)
