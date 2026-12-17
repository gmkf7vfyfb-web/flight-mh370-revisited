import concurrent.futures,subprocess,sys,time
from pathlib import Path
while not (Path('height-tests.log').exists() and 'test result:' in Path('height-tests.log').read_text()):time.sleep(2)
assert 'test result: ok' in Path('height-tests.log').read_text()
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    fs={pool.submit(subprocess.run,[sys.executable,'fit.py','waypoints',phase,'--tempered','--threads','3','--sensitivity','h150420']+option):(phase,option) for phase in ['core','terminal'] for option in [[],['--sat-only']]}
    for f in concurrent.futures.as_completed(fs):
        print(fs[f],f.result().returncode,flush=True)
