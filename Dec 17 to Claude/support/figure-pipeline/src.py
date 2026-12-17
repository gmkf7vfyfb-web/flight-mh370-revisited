from pathlib import Path
import sqlite3,sys,shutil
root=Path(__file__).resolve().parent
db=sqlite3.connect(root/'sources.db')
def path(n):
 r=db.execute('select path from files where name=? order by modified desc limit 1',(n,)).fetchone()
 if r:return Path(r[0])
 raise FileNotFoundError(n)
def search(pattern):
 return [q[0] for q in db.execute('select distinct name from files where name like ? order by name',(pattern,))]
if __name__=='__main__':
 (root/'sources').mkdir(exist_ok=True)
 for n in sys.argv[1:]:
  for k in search(n):
   shutil.copyfile(path(k),root/'sources'/k)
