from pathlib import Path
import csv, gzip, hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path.home()/'Documents/MH370-analysis/Suomi-Run-J-production'
work=Path((root/'logs/terminal-work-path').read_text().strip())
assets=root.parent/'Dec17-repository/Dec 17 to Claude/bulk'
rows={r['file']:r for r in csv.DictReader((assets/'members.csv').open())}
arows={r['asset']:r for r in csv.DictReader((assets/'assets.csv').open())}
sys.path.insert(0,str(root))
from terminal_local_io import copy_local
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
 return h.hexdigest()
def historical():
 wanted={}
 for s in [1,2,3]:
  loc=work/f'seed-{s:02d}'; loc.mkdir(exist_ok=True)
  base=f'{root.name}/core/seed-{s:02d}/bto-bfo/seed-{s}/'
  paths={'final.npy':'air.npy','diagnostics.json':'air-diagnostics.json'}
  if s<3:paths['handoff-m0011/handoff.toml']='handoff.toml'
  for k,filename in paths.items():
   row=rows[base+k]
   if not (loc/filename).exists():wanted.setdefault(row['asset'],{})[row['file']]=(loc/filename,row)
 for asset,names in wanted.items():
  with tempfile.TemporaryDirectory(dir=work) as td:
   subprocess.run(['gh','release','download','dec17-2026-claude-handoff','--repo','gmkf7vfyfb-web/flight-mh370-revisited','-p',asset,'-D',td],check=True)
   p=Path(td)/asset
   assert sha(p)==arows[asset]['sha256']
   with subprocess.Popen(['zstd','-dc',str(p)],stdout=subprocess.PIPE) as stream:
    with tarfile.open(fileobj=stream.stdout,mode='r|') as tf:
     for item in tf:
      if item.name in names:
       dest,row=names.pop(item.name)
       tmp=dest.with_suffix('.capture')
       with tmp.open('wb') as f:shutil.copyfileobj(tf.extractfile(item),f,2**20)
       assert sha(tmp)==row['sha256'];tmp.replace(dest)
    for chunk in iter(lambda:stream.stdout.read(2**20),b''):pass
    assert stream.wait()==0 and not names
   print('Recovered and verified',asset,flush=True)
def flight():
 for s in range(4,17):
  loc=work/f'seed-{s:02d}';loc.mkdir(exist_ok=True)
  seed=root/'core'/loc.name
  while not (seed/'verified.json').exists():time.sleep(4)
  for src,dst in [('final.npy','air.npy'),('diagnostics.json','air-diagnostics.json')]:
   copy_local(seed/'bto-bfo'/f'seed-{s}'/src,loc/dst)
  print('Secured flight',s,flush=True)
def terminal():
 for s in range(1,17):
  loc=work/f'seed-{s:02d}';loc.mkdir(exist_ok=True)
  seed=root/'terminal'/loc.name
  while not (seed/'verified.json').exists():time.sleep(3)
  md=json.loads((seed/'verified.json').read_text())
  dst=loc/'scored.npz'
  copy_local(seed/'final.npz',dst)
  assert sha(dst)==md['sha256']
  print('Secured terminal',s,md['rows'],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as executor:
  tasks=[executor.submit(fn) for fn in [flight,terminal,historical]]
  from concurrent.futures import as_completed
  for future in as_completed(tasks):
   try:future.result()
   except Exception as error:print('CAPTURE ERROR',repr(error),flush=True)
