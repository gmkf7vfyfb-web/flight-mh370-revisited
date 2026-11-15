import subprocess, resource, sys, time
t=time.time(); log=sys.argv[1]; cmd=sys.argv[2:]
with open(log,"w") as lf: p=subprocess.run(cmd,stdout=lf,stderr=subprocess.STDOUT)
ru=resource.getrusage(resource.RUSAGE_CHILDREN)
open(log+".done","w").write(f"rc={p.returncode} wall_s={time.time()-t:.1f} maxrss_gb={ru.ru_maxrss/1e6:.2f}\n")
