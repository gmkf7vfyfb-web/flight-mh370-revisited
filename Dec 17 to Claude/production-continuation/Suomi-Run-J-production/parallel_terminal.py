"""Process ready independent terminal seeds in spare capacity, preserving the serial queue.

Each job executes the same queue program in a private directory. A completed seed
is installed by an exclusive atomic rename. A serial worker that has already
claimed that seed retains sole ownership of its files.
"""
from pathlib import Path
import ctypes,datetime,errno,fcntl,hashlib,json,os,shutil,subprocess,sys,tempfile,time
from terminal_local_io import cache_root,copy_local
r=Path(__file__).resolve().parent
def log(s):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),s,flush=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*2**20),b''):h.update(b)
 return h.hexdigest()
def exclusive(source,dest):
 lib=ctypes.CDLL(None,use_errno=True);rename=lib.renamex_np;rename.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
 if rename(os.fsencode(source),os.fsencode(dest),4)==0:return True
 e=ctypes.get_errno()
 if e in [errno.EEXIST,errno.ENOTEMPTY]:return False
 raise OSError(e,os.strerror(e),str(dest))
def check_exclusive(dir):
 with tempfile.TemporaryDirectory(dir=dir) as d:
  p=Path(d);(p/'a').mkdir();(p/'b').mkdir();(p/'b/owner').write_text('serial')
  assert not exclusive(p/'a',p/'b') and (p/'b/owner').read_text()=='serial'
  assert exclusive(p/'a',p/'c') and (p/'c').is_dir()
def ready(seed,cache):
 dest=r/'terminal'/f'seed-{seed:02d}'
 if dest.exists():return 'skip'
 if not (r/'core'/dest.name/'verified.json').is_file():return 'wait'
 inputs=cache/dest.name
 if not all((inputs/n).is_file() for n in ['handoff.toml','handoff.npy']):return 'wait'
 if shutil.disk_usage(cache).free<15*2**30:return 'wait'
 serial=next((n for n in range(1,17) if not (r/'terminal'/f'seed-{n:02d}'/'verified.json').is_file()),17)
 if serial>=seed:return 'skip' if dest.exists() else 'wait'
 if seed-serial<2:return 'skip'
 base=r/'terminal'/f'seed-{serial:02d}'
 # Start simulation while the serial job scores its previous native simulation.
 if ((cache/base.name/'raw/run.json').exists() or (base/'raw/run.json').exists() or (base/'compact'/f'seed-{serial}'/'SHA256SUMS').exists() or (r/'core/seed-16/verified.json').exists()):return 'ready'
 return 'wait'
def process(n,cache):
 name=f'seed-{n:02d}';dest=r/'terminal'/name
 with tempfile.TemporaryDirectory(prefix=f'mh370-independent-{n}-',dir=cache) as t:
  h=Path(t);(h/'logs').mkdir();(h/'terminal').mkdir()
  for kid in ['core','config','bin']:(h/kid).symlink_to(r/kid,target_is_directory=True)
  for src in ['terminal_queue.py','terminal_local_io.py']:
   copy_local(r/src,h/src);assert sha(r/src)==sha(h/src)
  spec=json.loads((r/'run-spec.json').read_text());spec['seeds']=[n];(h/'run-spec.json').write_text(json.dumps(spec))
  private=h/'work';local=private/name;local.mkdir(parents=True);(h/'logs/terminal-work-path').write_text(str(private)+'\n')
  for fn in ['handoff.toml','handoff.npy']:copy_local(cache/name/fn,local/fn)
  (h/'terminal/numba-cache').symlink_to(r/'terminal/numba-cache',target_is_directory=True)
  log(f'Running independent terminal seed {n}')
  with (r/'logs'/f'parallel-{n:02d}.log').open('ab') as fd:
   subprocess.run(['/usr/bin/nice','-n','8',sys.executable,'-u',str(h/'terminal_queue.py')],cwd=h,stdout=fd,stderr=subprocess.STDOUT,check=True)
   archive=(r/'compact_verified_outputs.py').read_text()
   marker='for seed in range(1,17):';assert archive.count(marker)==1
   script=h/'compact_verified_outputs.py';script.write_text(archive.replace(marker,f'for seed in [{n}]:'))
   subprocess.run([sys.executable,'-u',str(script)],cwd=h,stdout=fd,stderr=subprocess.STDOUT,check=True)
  base=h/'terminal'/name;meta=json.loads((base/'verified.json').read_text());assert meta['seed']==n and meta['rows']>0 and sha(base/'final.npz')==meta['sha256']
  assert (base/'verified-compact.zip').is_file()
  # Documents and the work directory are normally on the same APFS filesystem.
  try:published=exclusive(base,dest)
  except OSError as exc:
   if exc.errno!=errno.EXDEV:raise
   with tempfile.TemporaryDirectory(prefix='.staging-',dir=dest.parent) as holder:
    localcopy=Path(holder)/name;shutil.copytree(base,localcopy);assert sha(localcopy/'final.npz')==meta['sha256']
    published=exclusive(localcopy,dest)
  if published:
   assert sha(dest/'final.npz')==meta['sha256']
   with (r/'logs/terminal-events.jsonl').open('a') as f:f.write(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seed=n,event='verified',worker='independent terminal queue'))+'\n')
   log(f'Verified and installed seed {n} with {meta["rows"]} rows')
  else:log(f'Serial worker claimed {n} first; its result is retained')
def main():
 lock=(r/'logs/parallel-terminal.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 cache=cache_root(r);check_exclusive(cache);log('Exclusive publication test passed')
 for n in [7,9,11,13,15]:
  while True:
   state=ready(n,cache)
   if state!='wait':break
   time.sleep(15)
  if state=='skip':continue
  try:process(n,cache)
  except Exception as exc:log(f'Isolated seed {n}: {exc!r}. The serial queue remains responsible.')
if __name__=='__main__':main()
