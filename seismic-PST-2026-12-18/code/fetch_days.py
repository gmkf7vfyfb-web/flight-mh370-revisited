import sys,os,time,threading,urllib.request,urllib.error,datetime
OUT="/Volumes/Porsche 1TB Backup/MH370-seismic/mseed"
fed=open('/Volumes/Porsche 1TB Backup/MH370-seismic/work/fedcatalog_routing.txt').read().splitlines()
centers={};cur=None
for l in fed:
    if l.startswith('DATACENTER='): cur=l.split('=')[1].split(',')[0]; centers[cur]={'url':None,'ch':[]}
    elif l.startswith('DATASELECTSERVICE='): centers[cur]['url']=l.split('=',1)[1]
    elif l.strip() and ' ' in l and cur: centers[cur]['ch'].append(l.split()[:4])
days=[d for d in (20,27)];_=[8]+[d for d in range(1,32) if d not in (8,)]
os.makedirs(OUT,exist_ok=True)
logf=open(os.path.join(os.path.dirname(OUT),'fetch.log'),'a');lk=threading.Lock()
def log(m):
    with lk: logf.write(f"{datetime.datetime.utcnow().isoformat()} {m}\n");logf.flush()
def run(name):
    c=centers[name]
    url=c['url'].replace('http://service.earthscope.org','https://service.earthscope.org')
    for d in days:
        fn=f"{OUT}/{name}_201403{d:02d}.mseed"
        if os.path.exists(fn): continue
        body="".join(f"{n} {s} {l} {ch} 2014-03-{d:02d}T00:00:00 2014-03-{d:02d}T04:30:00\n" for n,s,l,ch in c['ch'])
        for att in range(5):
            try:
                req=urllib.request.Request(url+"query",data=body.encode(),method="POST")
                with urllib.request.urlopen(req,timeout=900) as r, open(fn+".part","wb") as f:
                    while True:
                        b=r.read(1<<20)
                        if not b:break
                        f.write(b)
                os.rename(fn+".part",fn);log(f"{name} day {d} ok {os.path.getsize(fn)}");break
            except urllib.error.HTTPError as e:
                if e.code==204: open(fn,'wb').close();log(f"{name} day {d} 204 no data");break
                log(f"{name} day {d} HTTP {e.code} attempt {att}");time.sleep(10*(att+1))
            except Exception as e:
                log(f"{name} day {d} err {e!r} attempt {att}");time.sleep(10*(att+1))
        else: log(f"{name} day {d} FAILED")
ts=[threading.Thread(target=run,args=('GEOFON',))]
[t.start() for t in ts];[t.join() for t in ts];log("ALL DONE")
