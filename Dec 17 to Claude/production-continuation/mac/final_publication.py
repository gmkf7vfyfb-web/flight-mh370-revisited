"""Stage and verify the finished run and its machine-readable science outputs on GitHub."""
from pathlib import Path
import csv,hashlib,json,os,shutil,subprocess,tarfile,tempfile,time
import archive_live as live
r=live.root;tools=live.tools;repo=live.repo;tag=live.tag;paper=r/'paper';res=paper/'results';work=live.cache;logs=r/'logs'
bare=Path((tools/'git-publish-path').read_text().strip())/'repo.git';folder='Dec 17 to Claude/production-results'
runtime=str(Path.home()/'.claude-science/conda/envs/geo/bin/python');docrun=str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3')
def git(*args,data=None,env=None):
 return subprocess.check_output(['git','-c','credential.helper=','-c','credential.helper=!gh auth git-credential',*args],cwd=bare,input=data,env=env).decode().strip()
def ts():
 import datetime
 return datetime.datetime.now(datetime.timezone.utc).isoformat()
def job():
 while not (logs/'full-paper-complete.txt').exists():time.sleep(30)
 subprocess.run([runtime,str(paper/'write_summary.py')],cwd=r,check=True)
 qa=work/'final-artwork-review'
 proof=res/'artwork-verification.json'
 valid=False
 if proof.is_file():
  saved=json.loads(proof.read_text())
  valid=saved.get('rendered_pages')==10 and saved.get('embedded_images_verified') and all(live.sha(paper/'figures'/z['file'])==z['png_sha256'] and live.sha((paper/'figures'/z['file']).with_suffix('.tif'))==z['tif_sha256'] for z in saved['figures'])
 if not valid:
  subprocess.run([docrun,str(paper/'check_artwork.py'),str(paper/'figures'),str(qa)],cwd=r,check=True)
  shutil.copyfile(qa/'artwork-verification.json',proof)
 print(ts(),'All final images proofed and all source figures present',flush=True)
 # Each raw seed must have a mounted or GitHub-verified archive.
 for n in range(1,17):
  for st in ['core','terminal']:
   while not (live.durable/f'{st}-seed-{n:02d}.json').exists():time.sleep(20)
 with tempfile.TemporaryDirectory(prefix='mh370-final-publication-') as tmpd:
  tmp=Path(tmpd)
  # Per-seed analysis rows, scientific result tables and plots travel together.
  files=[(p,'paper-inputs/'+p.name) for p in sorted((work/'paper').glob('seed-*.npz'))]
  assert len(files)==32
  files += [(p,'results/'+p.relative_to(res).as_posix()) for p in sorted(res.rglob('*')) if p.is_file() and not p.name.startswith('.')]
  files += [(p,'figures/'+p.name) for p in sorted((paper/'figures').glob('Fig-*')) if p.suffix in ['.png','.tif']]
  files += [(p,'diagnostics/'+p.name) for p in sorted((r/'diagnostics').glob('production-*')) if p.is_file()]
  files += [(p,'diagnostics/'+p.name) for p in sorted((r/'diagnostics').glob('seed-*.npz'))]
  files += [(p,'programs/'+p.name) for p in sorted(paper.glob('*.py'))]
  a=tmp/'paper-results-and-per-seed-inputs.tar.zst';members=live.pack(files,a);asset=live.push(a,a.name);print(ts(),'Verified scientific archive',asset,flush=True)
  manifests=[json.loads(f.read_text()) for f in sorted(live.durable.glob('*.json'))];assert len(manifests)==32
  all_assets={};seed_members=[]
  for mark in manifests:
   source=mark.get('archived_in',tag)
   for meta in mark['assets']:
    name=meta['asset'];entry=dict(tag=source,asset=name,bytes=int(meta['bytes']),sha256=meta['sha256'])
    all_assets[(source,name)]=entry
   for m in mark['members']:seed_members.append(dict(stage=mark['stage'],seed=mark['seed'],**m))
  all_assets[(tag,a.name)]=dict(tag=tag,**asset)
  release_sources={}
  for source,_ in all_assets:
   if source not in release_sources:
    release_sources[source]={v['name']:v for v in json.loads(live.gh('release','view',source,'-R',repo,'--json','assets').stdout)['assets']}
  for (source,name),meta in all_assets.items():
   z=release_sources[source][name];assert int(z['size'])==meta['bytes'] and z['digest']=='sha256:'+meta['sha256']
  register=tmp/'production-artifacts.json';register.write_text(json.dumps(dict(verified_utc=ts(),assets=list(all_assets.values()),seed_members=seed_members,paper_archive_members=members),indent=2))
  # A retry may follow a successful manifest transfer. Reuse its verified timestamp.
  if register.name in release_sources.get(tag,{}):
   savedir=tmp/'previous-register';savedir.mkdir()
   live.gh('release','download',tag,'-R',repo,'-p',register.name,'-D',str(savedir))
   previous=json.loads((savedir/register.name).read_text());current=json.loads(register.read_text())
   assert {k:v for k,v in previous.items() if k!='verified_utc'}=={k:v for k,v in current.items() if k!='verified_utc'}
   shutil.copyfile(savedir/register.name,register)
  register_asset=live.push(register,register.name)
  # An index based on the current tip preserves all previous handoff work.
  git('fetch','origin','refs/heads/main:refs/remotes/origin/main','refs/heads/claude-science-sep29:refs/remotes/origin/claude-science-sep29')
  parent=git('rev-parse','refs/remotes/origin/main');assert parent==git('rev-parse','refs/remotes/origin/claude-science-sep29')
  env=dict(os.environ,GIT_INDEX_FILE=str(tmp/'index'));git('read-tree',parent,env=env)
  candidate={}
  for p in (paper/'figures').glob('Fig-*'):candidate['figures/'+p.name]=p
  for p in res.iterdir():
   if p.is_file() and p.suffix.lower() in ['.csv','.json','.md','.npz']:candidate['tables-and-fields/'+p.name]=p
  for p in sorted(paper.glob('*.py')):candidate['analysis/'+p.name]=p
  for p in sorted((r/'diagnostics').glob('production-*')):candidate['diagnostics/'+p.name]=p
  for p in live.durable.glob('*.json'):candidate['seed-manifests/'+p.name]=p
  candidate['production-artifacts.json']=register;candidate['run-spec.json']=r/'run-spec.json'
  for k in ['radar-new.toml','h150420.toml']:candidate['config/'+k]=r/'config'/k
  note=tmp/'README.md'
  note.write_text('# Completed December 17 MH370 production run\n\n'+
   'All 16 Davey + fuel seeds have passed the numerical verification. The run used 56 million flight particles, revised Iannello radar and the conditional Suomi NPP pixel, with FL150–420 altitude uncertainty.\n\n'+
   '[Results and interpretation](tables-and-fields/FINDINGS.md) · [Production release](https://github.com/'+repo+'/releases/tag/'+tag+') · [Artifact register](production-artifacts.json) · [Individual PNGs and TIFFs](figures/) · [Table 1](tables-and-fields/Table-1.csv) · [Search ranking](diagnostics/production-search-ranks.csv)\n\n'+
   'Each release archive has a recorded size and SHA-256 digest. Core archives hold native flight outputs. Terminal archives hold scored impact arrays and metadata. The compact ZIPs preserve native terminal inputs to the final scoring step. The paper archive contains all 16 reduced row sets, paper grids, numerical tables, figure programs and individual publication images. To retrieve a named asset, use `gh release download TAG -R '+repo+' -p FILENAME` with its tag and filename from the register.\n\n'+
   'The earlier [December 17 handoff](../README.md) is a fixed historical snapshot, with the earlier trial artwork, radar, drift, conditional RNZAF photograph, seismic and acoustic evidence. The full production outputs in this directory supersede the trial figures for this hypothesis. Scientific interpretation should retain the independent-seed and bandwidth checks.\n')
  candidate['README.md']=note
  for name,p in candidate.items():
   assert p.stat().st_size<97*2**20,p
   oid=git('hash-object','-w',str(p));git('update-index','--add','--cacheinfo','100644',oid,folder+'/'+name,env=env)
  tree=git('write-tree',env=env);commit=git('-c','user.name=Codex','-c','user.email=codex@users.noreply.github.com','commit-tree',tree,'-p',parent,'-m','Publish the verified 56-million-particle Suomi production result and paper figures')
  git('update-ref','refs/heads/dec17-full-production',commit)
  git('-c','http.version=HTTP/1.1','-c','http.postBuffer=550000000','push','--atomic','origin','refs/heads/dec17-full-production:refs/heads/main','refs/heads/dec17-full-production:refs/heads/claude-science-sep29')
  heads=git('ls-remote','--heads','origin','main','claude-science-sep29').splitlines();assert len(heads)==2 and all(h.startswith(commit+'\t') for h in heads)
  live.gh('release','edit',tag,'-R',repo,'--target',commit,'--draft=false','--latest=false','--notes-file',str(note))
  release=json.loads(live.gh('release','view',tag,'-R',repo,'--json','isDraft,url,assets').stdout);assert not release['isDraft']
  gh_tag=live.gh('api',f'repos/{repo}/git/ref/tags/{tag}','--jq','.object.sha').stdout.strip();assert gh_tag==commit
  assert live.archived(register.name,register_asset['bytes'],register_asset['sha256'])
  (tools/'production-published.json').write_text(json.dumps(dict(commit=commit,url=release['url'],release_assets=len(release['assets']),verified_utc=ts()),indent=2))
  print('Production release verified',commit,release['url'],flush=True)
if __name__=='__main__':
 import fcntl
 lock=(tools/'final-release.lock').open('a+')
 fcntl.flock(lock,fcntl.LOCK_EX)
 if not (tools/'production-published.json').is_file():job()
