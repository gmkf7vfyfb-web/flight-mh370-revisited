"""Resume the single pending computation once the owner has imported the deskstar inputs."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import time

base = Path('/tmp/mh370-dec16-analysis')
source = Path('/Users/pete/Documents/MH370-analysis/deskstar-drift')
host = base / 'mac-expanded'
work = host / 'verified'
work.mkdir(exist_ok=True)
ready = source / 'deskstar-transfer-complete.json'
while not ready.exists():
    time.sleep(10)
record = json.loads(ready.read_text())
if record['missing']:
    print("Missing expected inputs on deskstar:", *record['missing'], sep='\n', flush=True)
    sys.exit(2)
for group in ('inputs', 'tables'):
    for name, reported in record[group].items():
        path = source / name
        if not path.is_file() or path.stat().st_size != reported:
            sys.exit(f"Transferred size differs for {name}")
print('Import verified against the remote inventory. Scoring the extended grid.', flush=True)
args = [sys.executable, str(host/'score.py'), '--root', str(host), '--work', str(work),
        '--reference', str(base/'package/original-records/native-drift35-node-log-likelihoods.csv')]
subprocess.run(args, cwd=host, check=True)
score = work/'expanded-drift35.csv'
with score.open() as stream:
    scored = list(csv.DictReader(stream))
if len(scored)!=196*2*2*3:
    sys.exit("Native scores are incomplete")
subprocess.run([sys.executable, str(base/'package/analysis/reweight_impact.py'), '--nodes', str(score),
                '--output', str(work/'reweighted-impact.csv')], cwd=base/'package', check=True)
print('Native drift-node and impact tables are available in', work, flush=True)
