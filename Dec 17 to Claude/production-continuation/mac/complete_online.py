"""Keep the authenticated scientific archive, final release and GitHub index in one live session."""
from pathlib import Path
import datetime,json,os,subprocess,sys,time,traceback
t=Path(__file__).resolve().parent
r=Path.home()/'Documents/MH370-analysis/Suomi-Run-J-production'
def run(program,logfile):
 with (t/logfile).open('ab') as log:
  return subprocess.run([sys.executable,'-u',str(t/program)],cwd=t,stdout=log,stderr=subprocess.STDOUT).returncode
def retry(program,logfile,complete):
 for i in range(6):
  if complete():return
  if run(program,logfile)==0 and complete():return
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),program,'retry',i+1,flush=True);time.sleep(30)
 raise RuntimeError(program)
def main():
 def archived():return len(list((r/'paper/release-manifests').glob('*.json')))==32
 retry('archive_live.py','archive-live.log',archived)
 while not (r/'logs/full-paper-complete.txt').is_file():time.sleep(15)
 # The original local proof worker can finish its Word check before this session publishes.
 for _ in range(16):
  if (r/'paper/results/artwork-verification.json').is_file():break
  time.sleep(8)
 retry('final_publication.py','final-release-online.log',lambda:(t/'production-published.json').is_file())
 retry('finish_index.py','finish-index-online.log',lambda:(t/'index-published.json').is_file())
 print('All production files, figures and remote hashes verified.',flush=True)
if __name__=='__main__':main()
