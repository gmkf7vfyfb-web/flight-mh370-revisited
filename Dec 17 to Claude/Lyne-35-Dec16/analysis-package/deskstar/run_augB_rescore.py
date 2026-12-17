#!/usr/bin/env python3
"""run_augB_rescore.py - score-mode bin-rescore of the 16 augB legs (option B source sampling, +150 and +200 NM lines) with the 39-item
find list (delay 20 d, kernel 50 km), exactly as run_all39.py does for the 40 final legs (same make_all_score_cfg.py logic, only the leg paths differ).
6 threads of subprocesses. Takes the heavy lock. Disk floor 2 GB (ruled floor is 20 MB)."""
import subprocess, os, json, time, fcntl, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"; D=f"{S}/augB-all39-d20"
legs=[f"augB-{m}-{i}" for m in ("globcurrent","glorys12") for i in range(1,9)]
def work(leg):
    if shutil.disk_usage("/home/pete").free<2e9: return dict(leg=leg,error="low disk")
    t=time.time(); subprocess.run(["python3",f"{S}/make_augB_score_cfg.py",leg,"20","50",D],check=True,stdout=subprocess.DEVNULL)
    env=dict(os.environ,DRIFT_RESCORE=f"{D}/cfg/{leg}.toml")
    with open(f"{D}/out/{leg}.log","w") as lf:
        p=subprocess.run([f"{ROOT}/bin-rescore","rescore_entry","--ignored","--nocapture"],env=env,stdout=lf,stderr=subprocess.STDOUT)
    return dict(leg=leg,rc=p.returncode,wall_s=round(time.time()-t,1))
lock=open(os.path.expanduser("~/.mh370-heavy.lock"),"a"); fcntl.flock(lock,fcntl.LOCK_EX)
os.makedirs(f"{D}/out",exist_ok=True)
with ThreadPoolExecutor(6) as ex: rows=list(ex.map(work,legs))
bad=[r for r in rows if r.get("rc",1)!=0]; json.dump(rows,open(f"{D}/score-runs.json","w"),indent=1)
print("rescore bad",len(bad),flush=True)
open(f"{D}/DONE","w").write(f"bad={len(bad)}\n")
