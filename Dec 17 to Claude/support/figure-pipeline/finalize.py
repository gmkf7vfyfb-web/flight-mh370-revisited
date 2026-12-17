from pathlib import Path
import os,subprocess,time
r=Path(__file__).parent.resolve();o=Path.home()/'Documents/MH370-analysis/Suomi-paper-figures'
while not(o/'Supplement-SATCOM-only.tif').exists():time.sleep(3)
py=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3'
geo=Path.home()/'.claude-science/conda/envs/geo/bin/python';ren=Path.home()/'.codex/plugins/cache/openai-primary-runtime/documents/26.1215.10338/skills/documents/render_docx.py'
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':'/tmp/mh370-dec16-analysis/mpl','VECLIB_MAXIMUM_THREADS':'1'}
subprocess.run([str(py),'make_document.py'],cwd=r,env=env,check=True)
from concurrent.futures import ThreadPoolExecutor
def render():subprocess.run([str(py),str(ren),str(o/'Suomi-paper-results.docx'),'--output_dir',str(r/'render-final'),'--emit_pdf'],cwd=r,env=env,check=True)
def pack():subprocess.run([str(geo),'pack.py'],cwd=r,env=env,check=True)
with ThreadPoolExecutor(2) as pool:
 jobs=[pool.submit(f) for f in [pack,render]]
 for job in jobs:job.result()
