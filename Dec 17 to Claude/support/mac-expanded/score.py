"""Score new release legs in the same scale as the archived 35-item node likelihoods.

Run with the project's Python environment. The scorer reads the old all39-d20 coefficient
set for the unrelated-item backgrounds. Existing transport and November scores stay intact.
The reference CSV is the archive included in original-records in this analysis package.
"""
from argparse import ArgumentParser
from pathlib import Path
import csv
import fcntl
import json
import os
import re
import subprocess
import tempfile
import numpy as np

OCEANS=('globcurrent','glorys12')
POPULATED={'WIO-mozambique-south-and-kzn-north','WIO-eastern-cape','WIO-western-cape'}
PARTS=('full','half_a','half_b')
def read_csv(p):
    with p.open() as f:return list(csv.DictReader(f))
def read_legs(paths):
    for path in paths:
        with path.open() as inp:
            for line in inp:
                if line.strip():yield json.loads(line)
def film_new_legs(root,raw,old,work):
    for ocean in OCEANS:
        template=(old/'cfg'/f'final-{ocean}-1.toml').read_text()
        if 'delay_days = 20' not in template: raise ValueError('Expected 20-day recovery configuration')
        for i in range(1,9):
            leg=f'augB-{ocean}-{i}'; source=raw/leg; output=work/(leg+'.jsonl')
            if not output.is_file():
                meta=json.loads((source/'coefficients-meta.json').read_text()); original=json.loads((old/'cfg/meta.json').read_text())
                if len(meta['classes'])!=len(original['classes']) or meta['period_breaks_days']!=original['period_breaks_days'] or meta['window_end_days']!=original['window_end_days']:raise ValueError('Transport configuration mismatch in '+leg)
                arrival=(source/'arrivals.bin').resolve(strict=True);partial=output.with_suffix('.partial')
                cfg=re.sub(r'^arrivals\s*=.*$',lambda _:'arrivals = ['+json.dumps(str(arrival))+']',template,count=1,flags=re.M)
                cfg=re.sub(r'^output\s*=.*$',lambda _:'output = '+json.dumps(str(partial)),cfg,count=1,flags=re.M)
                cfg=re.sub(r'^particles_per_class\s*=.*$',f"particles_per_class = {int(meta['particles_per_class'])}",cfg,count=1,flags=re.M)
                conf=work/(leg+'.toml');conf.write_text(cfg)
                subprocess.run([str(root/'bin-rescore'),'rescore_entry','--ignored','--nocapture'],env={**os.environ,'DRIFT_RESCORE':str(conf)},check=True)
                ids=[row['node'] for row in read_legs([partial])]
                design_ids={int(row['node']) for row in read_csv(source/'nodes.csv')}
                if len(ids)!=7 or set(ids)!=design_ids:raise ValueError('Rescored nodes disagree with transport in '+leg)
                partial.replace(output)
def setup(source,meta,au):
    segments=meta['segments'];npd=meta['n_periods'];ramp=np.array([-2.302585,-.693147,0.,0.])[:npd]
    means=[]
    for s in segments:
        v=ramp
        if s.startswith('WIO-') and s not in POPULATED:v=ramp+np.log(.3)
        if s.startswith('AU-'):
            level=0 if 'city-inner' in s else np.log(.3) if 'outer' in s else -30.
            v=np.full(npd,level if au else -30.)
        means.extend(v)
    z=np.random.default_rng(11).standard_normal((1024,len(means)))
    nu=np.exp(np.array(means)[None,:]+meta['levels']['sigma']*z)
    loc={}
    for c in range(len(meta['classes'])):
        fs=[f for f in meta['finds'] if f['class']==c]
        for j,f in enumerate(fs):loc[f['id']]=(c,j,int(f['segment'])*npd)
    items=[r for r in read_csv(source/'items-39.csv') if not r['object_id'].startswith('saint-luce')]
    if len(items)!=35:raise ValueError('Expected the approved 35-item subset')
    ids=['item:'+r['object_id'] for r in items]
    layouts=[[loc[i]]+([loc[i+'@c2']] if i+'@c2' in loc else []) for i in ids]
    probs=np.array([float(r['identity_weight_graded']) for r in items])
    return nu,layouts,probs
def log_terms(coeff,nu,layout,npd):
    out=np.empty((len(coeff),len(nu),len(layout)),np.float32)
    for j,env in enumerate(coeff):
        totals=[nu@np.asarray(c['A']) if c is not None else None for c in env]
        for it,components in enumerate(layout):
            lik=[]
            for cls,index,offset in components:
                if env[cls] is None:
                    lik.append(np.zeros(len(nu)));continue
                num=nu[:,offset:offset+npd]@np.asarray(env[cls]['a'][index])
                lik.append(np.divide(num,totals[cls],out=np.zeros(len(nu)),where=totals[cls]>0))
            with np.errstate(divide='ignore'):out[j,:,it]=np.log(np.mean(lik,axis=0))
    return out
def logmean(data):
    m=data.max()
    return float(m+np.log(np.exp(data-m).mean())) if np.isfinite(m) else float(m)
def main():
    p=ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path.home()/'mh370/drift/coef');p.add_argument('--raw',type=Path);p.add_argument('--work',type=Path,required=True);p.add_argument('--reference',type=Path,required=True);a=p.parse_args()
    work=a.work.resolve();work.mkdir(parents=True,exist_ok=True); src=a.root/'final/score'; old=src/'all39-d20'; raw=a.raw or a.root/'runs'
    meta=json.loads((old/'cfg/meta.json').read_text());wn={int(r['node']):float(r['weight']) for r in read_csv(src/'wnode.csv')}
    ref={(r['model'],r['case'],r['part'],int(r['node'])):float(r['ln_l']) for r in read_csv(a.reference) if r['tag']=='d35'}
    with (work/'.mh370-drift.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX);film_new_legs(a.root,raw,old,work)
        rows=[]
        for ocean in OCEANS:
            original=[old/'out'/f'final-{ocean}-{i}.jsonl' for i in range(1,21)]
            new=[work/f'augB-{ocean}-{i}.jsonl' for i in range(1,9)]
            for au,label in [(False,'d35 finds only'),(True,'d35 populated Australia 1.0')]:
                nu,layout,prob=setup(src,meta,au)
                for part in PARTS:
                    bg=np.zeros((len(nu),len(prob)));total=0.
                    for nd in read_legs(original):
                        wt=wn[int(nd['node'])];v=log_terms(nd['sets'][0][part],nu,layout,meta['n_periods'])
                        bg+=wt*np.exp(v.astype(float)).mean(0);total+=wt
                    bg/=total
                    for kind,legs in [('original',original),('extension',new)]:
                        seen=set()
                        for nd in read_legs(legs):
                            node=int(nd['node'])
                            if node in seen:raise ValueError(f'Duplicate {ocean} node {node}')
                            seen.add(node);tk=log_terms(nd['sets'][0][part],nu,layout,meta['n_periods']).astype(float)
                            with np.errstate(divide='ignore'):
                                mix=np.logaddexp(tk+np.log(prob),np.log(bg)+np.log1p(-prob))
                            ll=logmean(mix.sum(-1))
                            if not np.isfinite(ll) or (kind=='original' and not np.isclose(ll,ref[(ocean,label,part,node)],rtol=0,atol=2e-5)):raise ValueError(f'Original 35-item check failed at {node}: {ll}')
                            rows.append(['d35',label,ocean,node,nd['lat'],nd['lon'],part,ll,kind])
                        if len(seen)!=(140 if kind=='original' else 56):raise ValueError('Incomplete release grid')
                print(ocean,label,'complete',flush=True)
        with tempfile.NamedTemporaryFile(mode='w',dir=work,delete=False,newline='') as f:
            writer=csv.writer(f);writer.writerow(['tag','case','model','node','lat','lon','part','ln_l','grid']);writer.writerows(rows)
        Path(f.name).replace(work/'expanded-drift35.csv')
if __name__=='__main__':main()
