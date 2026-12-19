import os,time,threading,urllib.request,urllib.error,datetime as dt
import pandas as pd
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
fed=open('/Volumes/Porsche 1TB Backup/MH370-seismic/work/fedcatalog_routing.txt').read().splitlines()
centers={};cur=None
for l in fed:
    if l.startswith('DATACENTER='): cur=l.split('=')[1].split(',')[0]; centers[cur]={'url':None,'ch':[]}
    elif l.startswith('DATASELECTSERVICE='): centers[cur]['url']=l.split('=',1)[1]
    elif l.strip() and ' ' in l and cur: centers[cur]['ch'].append(l.split()[:4])
e=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').dropna(subset=['Time']).rename(columns={'#EventID':'EventID'})
e=e[e.Magnitude>=3.5]; e=e[~e.Time.str.startswith('2014-03-08')]
lg=open(R+'work/logs/fetch_eq.log','a');lk=threading.Lock()
def log(m):
    with lk: lg.write(f"{dt.datetime.utcnow().isoformat()} {m}\n");lg.flush()
def run(name):
    c=centers[name];url=c['url'].replace('http://service.earthscope.org','https://service.earthscope.org')
    for _,ev in e.iterrows():
        t=dt.datetime.fromisoformat(ev.Time);fn=f"{R}eq_mseed/{name}_{ev.EventID}.mseed"
        if os.path.exists(fn):continue
        a=(t-dt.timedelta(seconds=120)).strftime('%Y-%m-%dT%H:%M:%S');b=(t+dt.timedelta(seconds=1800)).strftime('%Y-%m-%dT%H:%M:%S')
        chunks=[c['ch'][i:i+12] for i in range(0,len(c['ch']),12)]
        okall=True;buf=b""
        for ck in chunks:
            body="".join(f"{n} {s} {l} {ch} {a} {b}\n" for n,s,l,ch in ck)
            for att in range(5):
                try:
                    with urllib.request.urlopen(urllib.request.Request(url+"query",data=body.encode(),method="POST"),timeout=900) as r: buf+=r.read()
                    break
                except urllib.error.HTTPError as ex:
                    if ex.code==204: break
                    log(f"{name} {ev.EventID} HTTP {ex.code}");time.sleep(10*(att+1))
                except Exception as ex: log(f"{name} {ev.EventID} err {ex!r}");time.sleep(10*(att+1))
            else: okall=False
        if okall:
            open(fn+".part","wb").write(buf);os.rename(fn+".part",fn);log(f"{name} {ev.EventID} ok {len(buf)}")
ts=[threading.Thread(target=run,args=(n,)) for n in centers];[t.start() for t in ts];[t.join() for t in ts];log("ALL DONE")
