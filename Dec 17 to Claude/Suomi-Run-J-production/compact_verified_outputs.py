"""Losslessly archive each verified terminal compact array set to bound disk use."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys,hashlib,time,shutil,os,fcntl
r=Path(__file__).resolve().parent
lock=(r/'logs/archive.lock').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
for seed in range(1,17):
 d=r/'terminal'/f'seed-{seed:02d}'
 while not (d/'verified.json').is_file():time.sleep(30)
 src=d/'compact'/f'seed-{seed}';final=d/'verified-compact.zip'
 if final.exists() or not src.exists():continue
 temp=d/'compact.partial';manifest=(src/'SHA256SUMS').read_text();sums={fn:sha for sha,fn in (line.split() for line in manifest.splitlines())}
 with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=2,allowZip64=True) as z:
  for name in [*sums,'SHA256SUMS']:z.write(src/name,name)
 with ZipFile(temp) as z:
  for name,v in sums.items():
   h=hashlib.sha256()
   with z.open(name) as f:
    for b in iter(lambda:f.read(2**20),b''):h.update(b)
   if h.hexdigest()!=v:raise ValueError('Archive checksum mismatch: '+name)
 temp.replace(final);shutil.rmtree(src)
 print('Verified and archived seed',seed,flush=True)
