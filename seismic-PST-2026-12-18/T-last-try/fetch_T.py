# Longer windows (origin-60 .. origin+4200 s) for T-capable stations only; 63 ridge events (no 8 March).
import os,time,threading,urllib.request,urllib.error,datetime as dt
import pandas as pd
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
fed=open(R+'work/fedcatalog_routing.txt').read().splitlines()
centers={};cur=None
for l in fed:
    if l.startswith('DATACENTER='): cur=l.split('=')[1].split(',')[0]; centers[cur]={'url':None,'ch':[]}
    elif l.startswith('DATASELECTSERVICE='): centers[cur]['url']=l.split('=',1)[1]
    elif l.strip() and ' ' in l and cur: centers[cur]['ch'].append(l.split()[:4])
WANT={('G','AIS'),('G','PAF'),('II','COCO'),('AU','XMI'),('II','DGAR'),('AU','MTKN'),('S1','AUALB'),('S1','AUMAZ'),('G','CRZF'),('IU','CASY'),('GE','MNAI'),('GE','CISI')}
e=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').dropna(subset=['Time']).rename(columns={'#EventID':'EventID'})
e=e[e.Magnitude>=3.5]; e=e[~e.Time.str.startswith('2014-03-08')]
os.makedirs(R+'T_mseed',exist_ok=True);lg=open(R+'work/logs/fetch_T.log','a');lk=threading.Lock()
def log(m):
    with lk: lg.write(f"{dt.datetime.utcnow().isoformat()} {m}\n");lg.flush()
jobs={}
for name,c in centers.items():
    chs=[ch for ch in c['ch'] if (ch[0],ch[1]) in WANT]
    if chs: jobs[name]=(c['url'].replace('http://service.earthscope.org','https://service.earthscope.org'),chs)
print({k:[(c[0],c[1]) for c in v[1]] for k,v in jobs.items()})
def run(name):
    url,chs=jobs[name]
    for _,ev in e.iterrows():
        t=dt.datetime.fromisoformat(ev.Time);fn=f"{R}T_mseed/{name}_{ev.EventID}.mseed"
        if os.path.exists(fn):continue
        a=(t-dt.timedelta(seconds=60)).strftime('%Y-%m-%dT%H:%M:%S');b=(t+dt.timedelta(seconds=4200)).strftime('%Y-%m-%dT%H:%M:%S')
        body="".join(f"{n} {s} {l} {ch} {a} {b}\n" for n,s,l,ch in chs);buf=b"";ok=True
        for att in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(url+"query",data=body.encode(),method="POST"),timeout=900) as r: buf=r.read()
                ok=True;break
            except urllib.error.HTTPError as ex:
                if ex.code==204: buf=b"";ok=True;break
                log(f"{name} {ev.EventID} HTTP {ex.code}");ok=False;time.sleep(10*(att+1))
            except Exception as ex: log(f"{name} {ev.EventID} err {ex!r}");ok=False;time.sleep(10*(att+1))
        if ok:
            open(fn+".part","wb").write(buf);os.rename(fn+".part",fn);log(f"{name} {ev.EventID} ok {len(buf)}")
ts=[threading.Thread(target=run,args=(n,)) for n in jobs];[t.start() for t in ts];[t.join() for t in ts];log("ALL DONE")
