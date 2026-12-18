"""Losslessly compact archived, inactive waypoint trial scratch; preserve exact local restoration."""
import argparse,csv,hashlib,json,os,subprocess,tempfile
from pathlib import Path
tmp=Path('/private/tmp/mh370-dec16-analysis')
register=Path.home()/'Documents/MH370-analysis/Dec17-repository/Dec 17 to Claude/bulk/members.csv'
audit=Path('/tmp/dec17-handoff-tools/waypoint-scratch-compression.jsonl')
def digest(stream):
 h=hashlib.sha256()
 for block in iter(lambda:stream.read(4*1024*1024),b''):h.update(block)
 return h.hexdigest()
def name_of(path):
 relative=path.relative_to(tmp)
 if relative.parts[0]=='npp-calibrated':return 'support/'+relative.as_posix()
 return 'support/flight-drift/'+relative.as_posix()
def restore():
 if not audit.is_file():return
 for line in audit.read_text().splitlines():
  row=json.loads(line);src=tmp/row['path'];archive=src.with_suffix('.npy.zst')
  if src.is_file():
   if archive.is_file():
    with src.open('rb') as current:assert digest(current)==row['sha256']
    assert archive.stat().st_size==row['compressed_bytes']
    archive.unlink()
   continue
  assert 'waypoints' in row['path'] and archive.is_file()
  temp=src.with_suffix('.restoring')
  with temp.open('wb') as f:subprocess.run(['zstd','-qdc',str(archive)],stdout=f,check=True)
  with temp.open('rb') as f:assert digest(f)==row['sha256']
  os.utime(temp,ns=(row['mtime_ns'],row['mtime_ns']));temp.replace(src)
  assert archive.stat().st_size==row['compressed_bytes'];archive.unlink()
def pack():
 indexed={a['file']:a for a in csv.DictReader(register.open())}
 saved=0;count=0
 for src in sorted(tmp.rglob('impacts.npy')):
  if 'waypoints' not in src.as_posix() or 'raw-m' not in src.as_posix():continue
  if src.is_symlink() or not src.resolve().is_relative_to(tmp):continue
  name=name_of(src);row=indexed.get(name)
  if not row:continue
  st=src.stat()
  if st.st_size!=int(row['bytes']):continue
  with src.open('rb') as stream:
   if digest(stream)!=row['sha256']:continue
  archive=src.with_suffix('.npy.zst');partial=archive.with_suffix('.zst.partial')
  if not archive.exists():
   with partial.open('wb') as fd:
    subprocess.run(['zstd','-q','-1','-T1','-c',str(src)],stdout=fd,check=True)
   if partial.stat().st_size>=.9*st.st_size:
    partial.unlink();continue
   partial.replace(archive)
  with subprocess.Popen(['zstd','-qdc',str(archive)],stdout=subprocess.PIPE) as child:
   assert digest(child.stdout)==row['sha256'] and child.wait()==0
  assert src.stat().st_mtime_ns==st.st_mtime_ns and src.stat().st_ino==st.st_ino
  meta=dict(path=src.relative_to(tmp).as_posix(),sha256=row['sha256'],remote_release_asset=row['asset'],mtime_ns=st.st_mtime_ns,bytes=st.st_size,compressed_bytes=archive.stat().st_size)
  with audit.open('a') as f:
   f.write(json.dumps(meta)+'\n');f.flush();os.fsync(f.fileno())
  src.unlink();saved+=st.st_size-archive.stat().st_size;count+=1
  if count%12==0:print('Verified and compacted',count,'archived waypoint scratch arrays;',round(saved/2**30,2),'GiB saved',flush=True)
 print('Completed',count,'scratch arrays,',saved,'bytes saved.',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--restore',action='store_true');args=a.parse_args()
 if args.restore:restore()
 else:pack()
