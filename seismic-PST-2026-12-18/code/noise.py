import sys,numpy as np,os,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
f=sys.argv[1];o=R+'noise/'+os.path.basename(f)+'.pkl'
if os.path.exists(o):sys.exit()
inv=load_inv();st=safe_merge(robust_read(f))
res={}
for tr in st:
    if tr.stats.channel[-1]!='Z':continue
    t0=tr.stats.starttime;day0=t0.__class__(t0.year,t0.month,t0.day)
    b=band_rms_blocks(tr,inv)
    # block start offset in seconds from 00:00 of the file's day, for hour assignment
    res[tr.id]={'t0':float(t0-day0),'fs':tr.stats.sampling_rate,'b':b}
os.makedirs(R+'noise',exist_ok=True);pickle.dump(res,open(o,'wb'))
print(f,len(res),'traces')
