from pathlib import Path
import hashlib,json,time,numpy as np
r=Path.home()/'Documents/MH370-analysis/Suomi-Run-J-production'
cache=Path((r/'logs/terminal-work-path').read_text().strip()).resolve()
assert cache.name.startswith('mh370-run-j-active-')
for n in range(1,17):
 name=f'seed-{n:02d}';seed=cache/name;meta=r/'paper/release-manifests'/('core-'+name+'.json')
 while not (meta.is_file() and (cache/'paper'/f'{name}-air.npz').is_file() and (r/'terminal'/name/'verified.json').is_file()):time.sleep(15)
 data=json.loads(meta.read_text());record=next(z for z in data['members'] if z['file'].endswith('/final.npy'))
 with np.load(cache/'paper'/f'{name}-air.npz') as z:
  assert str(z['source_sha256'])==record['sha256']
 for fname in ['air.npy','handoff.npy']:
  src=seed/fname
  if src.is_file() and src.resolve().parent==seed:
   suffix='/final.npy' if fname=='air.npy' else '/handoff-m0011/handoff.npy'
   original=next(item for item in data['members'] if item['file'].endswith(suffix))
   h=hashlib.sha256()
   with src.open('rb') as stream:
    for block in iter(lambda:stream.read(4*1024*1024),b''):h.update(block)
   assert h.hexdigest()==original['sha256'] and src.stat().st_size==original['bytes']
   src.unlink()
 print('Removed verified scratch clones',n,flush=True)
