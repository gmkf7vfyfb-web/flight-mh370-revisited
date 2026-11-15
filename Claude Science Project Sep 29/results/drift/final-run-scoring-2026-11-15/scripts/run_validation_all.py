#!/usr/bin/env python3
"""run_validation_all.py  - rescore every final leg in MODULE mode (module's own settings) and compare with the leg's own
coefficients.jsonl. Gate for the scorer. Parallel workers = floor((36 GiB - 10 GiB) / peak RSS) capped at 6 (peak 2.25 GB measured)."""
import subprocess, sys, os, json, time, fcntl, resource
from concurrent.futures import ThreadPoolExecutor
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"
legs=[f"final-{m}-{i}" for m in ("globcurrent","glorys12") for i in range(1,21)]
def work(leg):
    t=time.time(); toml=f"{S}/mod-{leg}.toml"; outj=f"{S}/mod-{leg}.jsonl"
    subprocess.run(["python3",f"{S}/make_final_rescore_cfg.py",leg,"module",toml,outj],check=True,stdout=subprocess.DEVNULL)
    env=dict(os.environ,DRIFT_RESCORE=toml)
    with open(f"{S}/mod-{leg}.log","w") as lf:
        p=subprocess.run([f"{ROOT}/bin-rescore","rescore_entry","--ignored","--nocapture"],env=env,stdout=lf,stderr=subprocess.STDOUT)
    ru=resource.getrusage(resource.RUSAGE_CHILDREN)
    c=subprocess.run(["python3",f"{S}/compare_coefficients.py",outj,f"{ROOT}/runs/{leg}/coefficients.jsonl"],capture_output=True,text=True)
    d=eval(c.stdout.strip()) if c.returncode==0 and c.stdout.strip().startswith("{") else {"error":c.stderr[-300:]}
    d.update(leg=leg,rc=p.returncode,wall_s=round(time.time()-t,1),maxrss_gb=round(ru.ru_maxrss/1e6,2))
    d.pop("worst",None); return d
if __name__=="__main__":
    lock=open(os.path.expanduser("~/.mh370-heavy.lock"),"a"); fcntl.flock(lock,fcntl.LOCK_EX)
    nw=int(sys.argv[1]) if len(sys.argv)>1 else 6
    rows=[]
    with ThreadPoolExecutor(nw) as ex:
        for d in ex.map(work,legs):
            rows.append(d); print(json.dumps(d),flush=True)
    json.dump(rows,open(f"{S}/validation-module-mode.json","w"),indent=1)
    open(f"{S}/validation-module-mode.done","w").write("ALL-DONE\n")
