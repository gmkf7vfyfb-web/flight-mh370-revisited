"""Monitor the two locked production queues and record recovery attempts and heartbeats."""
from pathlib import Path
import datetime
import fcntl
import json
import os
import shutil
import subprocess
import sys
import time

root=Path(__file__).resolve().parent
logs=root/'logs'
runtime=Path(sys.executable)
def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()
def record(filename,obj):
    with (logs/filename).open('a') as f:
        f.write(json.dumps(obj)+'\n')
def running(stage):
    with (logs/(stage+'.lock')).open('a+') as fd:
        try:
            fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False
def launch(stage):
    script=root/('core_queue.py' if stage=='core' else 'terminal_queue.py')
    with (logs/(stage+'-monitor-recovery.log')).open('ab') as fd:
        child=subprocess.Popen([str(runtime),'-u',str(script)],cwd=root,stdin=subprocess.DEVNULL,
            stdout=fd,stderr=subprocess.STDOUT,start_new_session=True)
    return child.pid
def main():
    lock=(logs/'production-monitor.lock').open('a+')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    retries={}
    last_heartbeat=0
    last=None
    while True:
        status={'utc':now(),'free_gib':round(shutil.disk_usage(root).free/2**30,1)}
        both_finished=True
        for stage in ['core','terminal']:
            verified=sorted(int(p.parent.name[5:]) for p in (root/stage).glob('seed-*/verified.json'))
            active=running(stage)
            status[stage]={'verified':verified,'active':active}
            if verified==list(range(1,17)):
                continue
            both_finished=False
            seed=next(n for n in range(1,17) if n not in verified)
            key=(stage,seed)
            count,previous=retries.get(key,(0,0))
            if not active and status['free_gib']>=4.5 and time.monotonic()-previous>=min(600,30*2**min(count,5)) and count<5:
                pid=launch(stage);retries[key]=(count+1,time.monotonic())
                record('monitor-events.jsonl',{'utc':now(),'stage':stage,'seed':seed,'attempt':count+1,'worker':pid})
        corestatus=(status['core'],status['terminal'])
        if corestatus!=last or time.monotonic()-last_heartbeat>=300:
            record('monitor-heartbeats.jsonl',status);last_heartbeat=time.monotonic();last=corestatus
        if both_finished:
            return
        time.sleep(30)
if __name__=='__main__':
    main()
