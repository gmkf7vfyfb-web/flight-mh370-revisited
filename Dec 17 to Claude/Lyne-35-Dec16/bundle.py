from pathlib import Path
import hashlib,zipfile
files={}
for folder in ['expanded','deskstar','impact-particles','original-records','config','diagnostics']:
 for path in Path(folder).rglob('*'):
  if path.is_file() and not path.name.startswith('.'):files[str(path)]=path
for s in ['verify35','expanded_score','lyne35','impact35','support35','plots35','reweight_impact']:
 p=Path('analysis/'+s+'.py');files[str(p)]=p
for name in ['drifter-joint-scores.csv','airborne-archive.csv','airborne-direct.csv','radar-registration.txt','npp-course.csv','grid-coverage.csv']:
 p=Path('results')/name;files[str(p)]=p
files['README.md']=files.pop('expanded/README.md')
p=Path('../MH370-conditional-evidence-196.docx');files[p.name]=p
root=Path('/private/tmp/lyne35-dec16-data')
for p in root.glob('*/out/*.jsonl'):files['coefficients/'+str(p.relative_to(root))]=p
assert len([k for k in files if k.startswith('coefficients/')])==56
sums=[];target=Path('../MH370-expanded-grid-35.zip')
with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for name,p in sorted(files.items()):
  content=p.read_bytes();sums.append(hashlib.sha256(content).hexdigest()+'  '+name);z.writestr(name,content)
 z.writestr('SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(target) as z:
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  digest,name=line.split('  ',1);assert hashlib.sha256(z.read(name)).hexdigest()==digest
 print(len(files),'files verified',target.stat().st_size)
