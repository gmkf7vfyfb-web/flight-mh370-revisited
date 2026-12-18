"""Retain verified results and finish the paper if the interactive client disconnects."""
from pathlib import Path
import datetime,fcntl,json,os,shutil,subprocess,sys,time,traceback
root=Path(__file__).resolve().parents[1];logs=root/'logs'
sys.path.insert(0,str(root));from terminal_local_io import copy_local,cache_root
from collect_seed import air,impacts,digest
work=cache_root(root);papers=work/'paper';papers.mkdir(exist_ok=True)
def guarded(name):
 with (logs/name).open('a+') as f:
  try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:return True
 return False
def log(s):
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),s,flush=True)
def launch(script,logname):
 with (logs/logname).open('ab') as logf:
  return subprocess.Popen(['/usr/bin/caffeinate','-i',sys.executable,'-u',str(script)],cwd=root,stdin=subprocess.DEVNULL,stdout=logf,stderr=subprocess.STDOUT,start_new_session=True)
def durable(p):
 d=root/'diagnostics/paper-seeds'/p.name;d.parent.mkdir(exist_ok=True)
 if not d.is_file():
  tmp=d.with_suffix('.recovery');shutil.copyfile(p,tmp);assert digest(tmp)==digest(p);tmp.replace(d)
def prepare(s):
 name=f'seed-{s:02d}';home=work/name;home.mkdir(exist_ok=True)
 c=root/'core'/name;ter=root/'terminal'/name
 if not (c/'verified.json').is_file():return
 hand=c/'bto-bfo'/f'seed-{s}'/'handoff-m0011'
 if not (ter/'verified.json').is_file() and not (ter/'compact'/f'seed-{s}'/'SHA256SUMS').is_file():
  for f in ['handoff.toml','handoff.npy']:copy_local(hand/f,home/f)
 a=papers/(name+'-air.npz');z=papers/(name+'-impact.npz')
 if not a.is_file() and time.time()-(c/'verified.json').stat().st_mtime>120:
  origin=c/'bto-bfo'/f'seed-{s}'
  for src,dst in [('final.npy','air.npy'),('diagnostics.json','air-diagnostics.json')]:copy_local(origin/src,home/dst)
  air(s,home,a);log(f'Recovered flight paper inputs for {s}')
 if a.is_file():durable(a)
 marker=ter/'verified.json'
 if not marker.is_file():return
 if not (home/'scored.npz').is_file() and time.time()-marker.stat().st_mtime>15:
  copy_local(ter/'final.npz',home/'scored.npz');assert digest(home/'scored.npz')==json.loads(marker.read_text())['sha256']
 if not z.is_file() and time.time()-marker.stat().st_mtime>150:
  copy_local(hand/'handoff.toml',home/'handoff.toml');impacts(s,home,z);log(f'Recovered impact paper inputs for {s}')
 if z.is_file():durable(z)
def main():
 lock=(logs/'output-supervisor.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 last={};retry={}
 while not (logs/'full-paper-complete.txt').is_file():
  for n in range(1,17):
   if time.monotonic()<last.get(n,0):continue
   try:prepare(n)
   except Exception as ex:
    log(f'Seed {n} cache: {ex!r}');last[n]=time.monotonic()+60
  for name,script,lockname in [('terminal-archive',root/'compact_verified_outputs.py','archive.lock'),('paper',root/'paper/run_all.py','paper-completion.lock')]:
   if guarded(lockname) or time.monotonic()<retry.get(name,0):continue
   if name=='terminal-archive' and all((root/'terminal'/f'seed-{i:02d}'/'verified-compact.zip').exists() for i in range(1,17)):continue
   child=launch(script,name+'-supervised.log');log(f'Restarted {name} process {child.pid}');retry[name]=time.monotonic()+300
  time.sleep(30)
 log('All numerical verification and figure jobs finished.')
if __name__=='__main__':main()
