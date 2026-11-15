#!/usr/bin/env python3
"""run_score_all.py - score-mode bin-rescore of the 40 final legs for each (tag, delay, bandwidths) setting, 6 threads of subprocesses
(peak RSS about 2.3 GB each). Stops at once if free disk falls below 10 GB (the ruled floor is 20 MB; this is a safe margin)."""
import subprocess, sys, os, json, time, fcntl, shutil
from concurrent.futures import ThreadPoolExecutor
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"
legs=[f"final-{m}-{i}" for m in ("globcurrent","glorys12") for i in range(1,21)]
SETTINGS=[("d20",20,"50"),("d60",60,"50"),("d10",10,"50"),("d40",40,"50"),("d20bw",20,"25,100,200")]
def work(a):
    tag,delay,bw,leg=a
    if shutil.disk_usage("/home/pete").free<10e9: return dict(tag=tag,leg=leg,error="low disk")
    d=f"{S}/{tag}"; t=time.time()
    subprocess.run(["python3",f"{S}/make_final_score_cfg.py",leg,str(delay),bw,d],check=True,stdout=subprocess.DEVNULL)
    env=dict(os.environ,DRIFT_RESCORE=f"{d}/cfg/{leg}.toml")
    with open(f"{d}/out/{leg}.log","w") as lf:
        p=subprocess.run([f"{ROOT}/bin-rescore","rescore_entry","--ignored","--nocapture"],env=env,stdout=lf,stderr=subprocess.STDOUT)
    return dict(tag=tag,leg=leg,rc=p.returncode,wall_s=round(time.time()-t,1),bytes=os.path.getsize(f"{d}/out/{leg}.jsonl") if os.path.exists(f"{d}/out/{leg}.jsonl") else 0)
if __name__=="__main__":
    lock=open(os.path.expanduser("~/.mh370-heavy.lock"),"a"); fcntl.flock(lock,fcntl.LOCK_EX)
    only=sys.argv[1].split(",") if len(sys.argv)>1 else None
    for tag,delay,bw in SETTINGS:
        if only and tag not in only: continue
        os.makedirs(f"{S}/{tag}/out",exist_ok=True)
        with ThreadPoolExecutor(6) as ex: rows=list(ex.map(work,[(tag,delay,bw,l) for l in legs]))
        bad=[r for r in rows if r.get("rc",1)!=0]
        json.dump(rows,open(f"{S}/{tag}/score-runs.json","w"),indent=1)
        open(f"{S}/{tag}/DONE","w").write(f"bad={len(bad)}\n"); print(tag,"done bad",len(bad),flush=True)
