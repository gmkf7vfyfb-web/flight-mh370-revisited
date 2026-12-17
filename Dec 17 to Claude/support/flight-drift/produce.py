"""Publish strictly after the required number of independent terminal runs is on disk."""
import subprocess,sys,time,os
from pathlib import Path
p=Path(__file__).resolve().parent
cases=['df-csl','df-radar','df-large-csl','df-large-radar','waypoints-csl','waypoints-radar','waypoints-large-csl','waypoints-large-radar']
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':str(p/'mpl')}
for case in cases:
 while len(list((p/(case+'-terminal')).glob('final-*.json')))<4:time.sleep(10)
subprocess.run([sys.executable,'summarize.py',*cases],env=env,check=True)
subprocess.run([sys.executable,'airborne.py'],env=env,check=True)
subprocess.run([sys.executable,'figures.py'],env=env,check=True)
