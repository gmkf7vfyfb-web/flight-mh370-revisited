"""Verify cross-file scientific provenance and point the handoff index to completion."""
import json,os,subprocess,tempfile
from pathlib import Path
import numpy as np
import pandas as pd
t=Path('/tmp/dec17-handoff-tools');repo='gmkf7vfyfb-web/flight-mh370-revisited'
r=Path.home()/'Documents/MH370-analysis/Suomi-Run-J-production';p=r/'paper'
b=Path((t/'git-publish-path').read_text().strip())/'repo.git';root='Dec 17 to Claude'
w=Path((r/'logs/terminal-work-path').read_text().strip())
def git(*args,env=None,inp=None):
 return subprocess.check_output(['git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',*args],cwd=b,env=env,input=inp).decode().strip()
def main():
 prod=json.loads((t/'production-published.json').read_text())
 final=prod['commit']
 reg=json.loads(git('show',f'{final}:{root}/production-results/production-artifacts.json'))
 rows=pd.read_csv(p/'results/production-seed-verification.csv').set_index('seed')
 for s in range(1,17):
  core_member=next(z for z in reg['seed_members'] if z['stage']=='core' and z['seed']==s and z['file'].endswith('/final.npy'))
  eof_member=next(z for z in reg['seed_members'] if z['stage']=='terminal' and z['seed']==s and z['file'].endswith('/final.npz'))
  with np.load(w/'paper'/f'seed-{s:02d}-air.npz') as air:
   assert str(air['source_sha256'])==core_member['sha256']
  assert str(rows.loc[s,'terminal_sha256'])==eof_member['sha256']
 assert int(rows.flight_particles.sum())==56000000
 qa=json.loads((p/'results/artwork-verification.json').read_text())
 assert len(qa['figures'])==qa['rendered_pages']==10 and qa['embedded_images_verified']
 for x in qa['figures']:
  f=x['file']
  assert x['png_sha256']==next(z['sha256'] for z in reg['paper_archive_members'] if z['file']=='figures/'+f)
  assert x['tif_sha256']==next(z['sha256'] for z in reg['paper_archive_members'] if z['file']=='figures/'+str(Path(f).with_suffix('.tif')))
 pointer='**Completed production run.** All sixteen flight and impact seeds are verified. The 56-million-particle result, individual PNG and TIFF figures, Table 1, search rankings and scientific data are in [production-results](production-results/). To work directly from the posterior rows, see the [quick start](production-results/QUICKSTART.md). The earlier checkpoint below records what was available when the December 17 handoff was first frozen.\n\n'
 git('fetch','origin','refs/heads/main:refs/remotes/origin/main','refs/heads/claude-science-sep29:refs/remotes/origin/claude-science-sep29')
 tip=git('rev-parse','refs/remotes/origin/main');assert tip==git('rev-parse','refs/remotes/origin/claude-science-sep29')
 subprocess.run(['git','merge-base','--is-ancestor',final,tip],cwd=b,check=True)
 note=git('show',tip+':'+root+'/README.md')+'\n'
 start=note.find('\n')+1
 if pointer not in note:note=note[:start]+'\n'+pointer+note[start:].lstrip('\n')
 quick="""# Working with the completed MH370 run

[Findings and methods](tables-and-fields/FINDINGS.md) · [Individual figures](figures/) · [Table 1](tables-and-fields/Table-1.csv) · [Search rankings](diagnostics/production-search-ranks.csv) · [File register](production-artifacts.json)

## Using the row data

The paper archive contains thirty-two reduced files covering all sixteen seeds, with source hashes, evidence, flight histograms and impact rows. The reader needs Python and NumPy. The excerpt below calculates the BTO-treatment median impact latitude after conditioning on drift, including Australian non-finds. It combines the unnormalised weights across seeds before normalization.

```sh
gh release download dec17-2026-run-j-production -R gmkf7vfyfb-web/flight-mh370-revisited -p paper-results-and-per-seed-inputs.tar.zst -p production-artifacts.json
python3 - <<'PYVERIFY'
import hashlib, json
from pathlib import Path
path = Path('paper-results-and-per-seed-inputs.tar.zst')
register = json.loads(Path('production-artifacts.json').read_text())
entry = next(x for x in register['assets'] if x['asset'] == path.name)
with path.open('rb') as stream:
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
        digest.update(block)
assert path.stat().st_size == entry['bytes'] and digest.hexdigest() == entry['sha256']
PYVERIFY
zstd -dc paper-results-and-per-seed-inputs.tar.zst | tar -xf -
```

```python
from pathlib import Path
import numpy as np

latitude = []
log_weight = []
files = sorted(Path('paper-inputs').glob('seed-*-impact.npz'))
assert len(files) == 16
for source in files:
    with np.load(source) as rows:
        latitude.append(-rows['lat'].astype(float))
        log_weight.append(rows['D7'].astype(float) + rows['drift'])
lat, lw = np.concatenate(latitude), np.concatenate(log_weight)
ok = np.isfinite(lat) & np.isfinite(lw)
lat, lw = lat[ok], lw[ok]
order = np.argsort(lat)
weights = np.exp(lw[order] - lw.max())
cdf = np.cumsum(weights)
print(np.interp(0.5, cdf / cdf[-1], lat[order]), 'degrees south')
```

The endpoint columns `D7`, `D8`, `D9` and `D10` include the flight evidence, terminal model and corresponding endpoint measurements. Use the endpoint column alone for flight-only or add `finds` for recovered debris only. Add `drift` for debris plus Australian non-finds. The separate `drift_photo` column already combines this drift likelihood with the conditional RNZAF photograph–Réunion likelihood. The no-detection update adds `log(miss)` after selecting the evidence scenario. Latitudes in the rows are signed degrees, longitudes are degrees east and energy is in GJ.

The [trial and full island comparison](tables-and-fields/trial-and-production-islands.csv) measures geometric overlap at a common smoothing scale. [Seed contributions](tables-and-fields/impact-summary.csv), [optical-epoch ancestry](tables-and-fields/pixel-ancestry-by-seed-and-mode.csv) and [held-out search scores](diagnostics/production-search-ranks.csv) quantify Monte Carlo sensitivity.

For native arrays, each core and terminal archive and compact ZIP is indexed by tag, filename, byte count and SHA-256 in the register. Each native member also has its own digest. The initial handoff holds the contemporary inputs, drift release simulations, seismic and acoustic work and control runs. The completed figures and paper outputs use the new production ensemble.

[Earlier handoff and data restore instructions](../README.md) · [Run and monitoring source](../production-continuation/) · [Numerical and plotting programs](analysis/)
"""
 check={'production_commit':final,'core_source_hashes_verified':16,'scored_terminal_hashes_verified':16,'proofed_png_tiff_pairs':len(qa['figures']),'flight_particles':int(rows.flight_particles.sum()),'terminal_rows':int(rows.terminal_rows.sum())}
 paths={root+'/README.md':note,root+'/production-results/QUICKSTART.md':quick,root+'/production-results/final-crosscheck.json':json.dumps(check,indent=2)+'\n'}
 with tempfile.TemporaryDirectory() as d:
  env=dict(os.environ,GIT_INDEX_FILE=str(Path(d)/'index'));git('read-tree',tip,env=env)
  for name,content in paths.items():
   oid=git('hash-object','-w','--stdin',inp=content.encode());git('update-index','--add','--cacheinfo','100644',oid,name,env=env)
  tree=git('write-tree',env=env)
  if tree==git('rev-parse',tip+'^{tree}'):commit=tip
  else:
   commit=git('-c','user.name=Codex','-c','user.email=codex@users.noreply.github.com','commit-tree',tree,'-p',tip,'-m','Link the completed production run and verify the posterior archive provenance')
   git('update-ref','refs/heads/dec17-index',commit)
   git('push','--atomic','origin','refs/heads/dec17-index:refs/heads/main','refs/heads/dec17-index:refs/heads/claude-science-sep29')
  refs=git('ls-remote','--heads','origin','main','claude-science-sep29').splitlines();assert len(refs)==2 and all(x.startswith(commit+'\t') for x in refs)
 (t/'index-published.json').write_text(json.dumps(dict(commit=commit,**check),indent=2))
 print('Completed handoff index and independent hash checks',commit,flush=True)
if __name__=='__main__': main()
