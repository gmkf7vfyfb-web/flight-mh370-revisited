import fcntl,os,time,traceback
from pathlib import Path
import finish_index
t=Path('/tmp/dec17-handoff-tools')
with (t/'finish-index.lock').open('a+') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 while not (t/'production-published.json').exists():time.sleep(30)
 for attempt in range(5):
  if (t/'index-published.json').exists():break
  try:
   finish_index.main()
   break
  except Exception:
   traceback.print_exc();time.sleep(45)
