import sys,json,os,subprocess
from pathlib import Path
folder=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
for row in json.load(sys.stdin):
 p=folder/row['file_name']
 for a in [*row['xattrs'],{'name':'user.library-file-id','value':row['library_file_id']}]:
  name,val=a['name'],a['value']
  before=subprocess.run(['xattr','-p',name,str(p)],capture_output=True,text=True)
  if name=='user.library-file-id' and before.returncode==0 and before.stdout.strip()!=val: raise ValueError('Library identity conflict')
  subprocess.run(['xattr','-w',name,val,str(p)],check=True)
  assert subprocess.check_output(['xattr','-p',name,str(p)],text=True).strip()==val
 print(p.name,'verified')
