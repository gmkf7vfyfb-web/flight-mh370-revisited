import os,sys,time,subprocess,json,numpy as np
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent
old=Path('/tmp/mh370-dec16-analysis/npp-calibrated')
exe=root/'fit-engine/target/release/mh370'
while not exe.exists():time.sleep(2)
def run(f):
 source=old/(f+'-tempered-h150420')
 cfg=json.loads((source/'run.json').read_text())['config_paths']
 out=root/(f+'-chi')
 with (root/(f+'-chi.log')).open('w') as log:
  subprocess.run([str(exe),*cfg,str(out)],cwd=old.parent/'engine',env={**os.environ,'RAYON_NUM_THREADS':'4'},stdout=log,stderr=subprocess.STDOUT,check=True)
 for s in range(11,15):
  suffix=Path('bto-bfo')/f'seed-{s}'/'final.npy'
  x=np.load(source/suffix,mmap_mode='r');y=np.load(out/suffix,mmap_mode='r')
  assert np.array_equal(x,y[:,:21],equal_nan=True)
 print(f,'reproduced every original posterior row',flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(run,['df','waypoints']))
