from common import *
from concurrent.futures import ThreadPoolExecutor
import subprocess,os
def work(omit):
 args=[sys.executable,'fit.py','df','core','--threads','3','--tempered','--sensitivity','h150420','--sat-only']+(['--omit'] if omit else [])
 for phase in ['core','terminal']:
  args[3]=phase;subprocess.run(args,cwd=N,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'},check=True)
 name='df-tempered-h150420-sat'+('-omit' if omit else '')
 return name
if __name__=='__main__':
 with ThreadPoolExecutor(2) as t:print(list(t.map(work,[True,False])),flush=True)
