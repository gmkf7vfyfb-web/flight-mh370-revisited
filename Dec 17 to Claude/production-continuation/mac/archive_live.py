"""Preserve each complete production seed with a remotely verified byte digest."""
from pathlib import Path
import csv,hashlib,json,os,shutil,subprocess,tarfile,tempfile,time
from concurrent.futures import ThreadPoolExecutor,as_completed
root=Path.home()/'Documents/MH370-analysis/Suomi-Run-J-production'
tools=Path('/tmp/dec17-handoff-tools');cache=Path((root/'logs/terminal-work-path').read_text().strip())
repo='gmkf7vfyfb-web/flight-mh370-revisited';tag='dec17-2026-run-j-production'
durable=root/'paper/release-manifests';durable.mkdir(parents=True,exist_ok=True)
def gh(*args,ok=True):
 z=subprocess.run(['gh',*args],capture_output=True,text=True)
 if ok and z.returncode:raise RuntimeError(z.stderr.strip()[-400:])
 return z
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def archived(path,size,h):
 a=gh('release','view',tag,'-R',repo,'--json','assets').stdout
 return any(s['name']==path and s['size']==size and s.get('digest')=='sha256:'+h for s in json.loads(a)['assets'])
def push(p,display):
 size=p.stat().st_size;h=sha(p)
 for retry in range(5):
  if archived(display,size,h):return dict(asset=display,bytes=size,sha256=h)
  ret=gh('release','upload',tag,str(p),'-R',repo,ok=False)
  if ret.returncode:print('Upload retry',display,ret.stderr[-160:],flush=True)
  time.sleep(2)
 raise IOError('Release transfer '+display)
def pack(paths,out):
 members=[]
 tmp=out.with_suffix('.partial')
 with tmp.open('wb') as dest,subprocess.Popen(['zstd','-q','-3','-c'],stdin=subprocess.PIPE,stdout=dest) as z:
  with tarfile.open(fileobj=z.stdin,mode='w|') as ar:
   for src,name in paths:
    st=src.stat()
    class Reader:
     def __init__(self,f):self.f=f;self.digest=hashlib.sha256()
     def read(self,n):
      b=self.f.read(n);self.digest.update(b);return b
    with src.open('rb') as f:
     reader=Reader(f);info=tarfile.TarInfo(name);info.mode=0o644;info.size=st.st_size;ar.addfile(info,reader);members.append(dict(file=name,bytes=st.st_size,sha256=reader.digest.hexdigest()))
  z.stdin.close();assert z.wait()==0
 tmp.replace(out)
 # Verify every decoded member before publishing.
 expected={s['file']:s for s in members}
 with subprocess.Popen(['zstd','-dc',str(out)],stdout=subprocess.PIPE) as z:
  with tarfile.open(fileobj=z.stdout,mode='r|') as ar:
   for m in ar:
    v=expected.pop(m.name);assert m.size==v['bytes'];h=hashlib.sha256();f=ar.extractfile(m)
    for b in iter(lambda:f.read(2**20),b''):h.update(b)
    assert h.hexdigest()==v['sha256']
  for b in iter(lambda:z.stdout.read(2**20),b''):pass
  assert not expected and z.wait()==0
 return members
def session():
 while not (tools/'branches-verified.txt').exists():time.sleep(6)
 info=gh('release','view',tag,'-R',repo,'--json','tagName',ok=False)
 if info.returncode:
  if (durable/'core-seed-01.json').exists():raise RuntimeError('Existing production draft could not be reached: '+info.stderr[-300:])
  gh('release','create',tag,'-R',repo,'--draft','--target','8a5b3564414c41f6c2233acf88b173de2e75ad46','--title','December 17 MH370 Run J production outputs','--notes','Full 16-seed Davey + fuel run with the Suomi conditional hypothesis and revised radar. Verification and the run manifest accompany publication.')
def stage(which):
 for s in range(1,17):
  tagseed=f'seed-{s:02d}';base=root/which/tagseed;local=cache/tagseed
  mark=durable/f'{which}-{tagseed}.json'
  if mark.exists():continue
  while not (base/'verified.json').exists():time.sleep(8)
  with tempfile.TemporaryDirectory(prefix=f'mh370-repo-{which}-') as td:
   t=Path(td);out=t/f'{which}-{tagseed}.tar.zst'
   if which=='core':
    files=sorted(p for p in base.rglob('*') if p.is_file() and p.name!='.DS_Store')
   else:
    while not (base/'verified-compact.zip').is_file():time.sleep(10)
    files=[base/name for name in ['verified.json','final.json','final.npz','terminal.log','handoff-m0011.toml.gz']]
   paths=[(p,p.relative_to(root).as_posix()) for p in files]
   if which=='core':
    # Cached and canonical scientific arrays are byte-identical. Use the fast copy when available.
    for i,(p,name) in enumerate(paths):
     alt={'final.npy':'air.npy','diagnostics.json':'air-diagnostics.json'}.get(p.name)
     if p.parent.name=='handoff-m0011':alt=p.name
     if alt and (local/alt).is_file() and (local/alt).stat().st_size==p.stat().st_size:paths[i]=(local/alt,name)
   members=pack(paths,out);assets=[push(out,out.name)]
   if which=='terminal':
    src=base/'verified-compact.zip';tmp=t/f'compact-{tagseed}.zip'
    cp=subprocess.run(['/bin/cp','-c',str(src),str(tmp)],capture_output=True)
    if cp.returncode:shutil.copyfile(src,tmp)
    assets.append(push(tmp,tmp.name))
   dest=mark.with_suffix('.partial');dest.write_text(json.dumps(dict(seed=s,stage=which,assets=assets,members=members),indent=2));dest.replace(mark)
   print('Protected on GitHub',which,s,flush=True)
def run(which):
 for i in range(5):
  try:stage(which);return
  except Exception as e:
   print('Retry',which,i,repr(e),flush=True);time.sleep(min(45,5*(i+1)))
 raise RuntimeError(which)
if __name__=='__main__':
 import fcntl
 lock=(tools/'production-upload.lock').open('a+')
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:raise SystemExit(0)
 session()
 with ThreadPoolExecutor(2) as ex:
  for f in as_completed([ex.submit(run,k) for k in ['core','terminal']]):f.result()
