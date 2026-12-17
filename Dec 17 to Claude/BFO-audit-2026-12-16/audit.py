"""Run with the project Python, NumPy, pandas, SciPy and rustc 1.98.0.
Read-only diagnostics. No particle sampling or posterior fit. Outputs audit.json.
"""
import sys, os, json, hashlib, subprocess as sp, tempfile, math
from pathlib import Path as P
import numpy as np, scipy, pandas
from scipy.special import logsumexp
root=P(__file__).resolve().parent
home=P.home()
ex=home/'Downloads/mh370-exchange'
nov=ex/'end-of-flight/final-2026-11-07'
data=nov/'repo/Claude Science Project Sep 29/engine/data'
base=home/'Projects/MH370/research/sept-29-Claude Code-advances/code'
late=home/'Downloads/mh370-settling-work-j/settling-engine'
engine=P('/private/tmp/mh370-dec16-analysis/engine')
sys.path.insert(0,str(nov))
import eof_fast_lib as lib
os.environ['RUSTUP_TOOLCHAIN']='1.98.0'
def call(*args):
    return sp.check_output(list(map(str,args)),text=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
res=dict(kind='Numerical reproduction and sign diagnostics, no posterior rerun',python=sys.version,numpy=np.__version__,scipy=scipy.__version__,pandas=pandas.__version__,rustc=call('rustc','--version').strip(),
sources=['https://arxiv.org/pdf/1702.02432#page=2','https://doi.org/10.1017/S037346331400068X','https://doi.org/10.1007/978-981-10-0379-0_5'],
coordinates='Signed degrees, east and north positive, vertical speed positive upward. Descent bounds positive down.',
recorded_hz=[182,-2],level_flight_hz=[260,280],error_predicted_minus_measured_hz=[-28,18],noise_sd_run_j=4.3177,
cutoff='Cruise BFO through 00:10:59 UTC. Final bursts separately at 00:19:29.416 and 00:19:37.443 UTC.',
randomness='Deterministic, fixed probes and existing saved rows. Archived seeds listed below.')
k=1646652500/299792458*.508*math.sin(math.radians(38.8))
res['Holland_Hz_per_100fpm']=k
res['rates_order']=['south minimum','north minimum','south maximum','north maximum']
res['rates']=[]
for hyp,m,lo,hi,ref in [('warm-up',182,17,136,[3900,5100,13600,14800]),('warm-up',-2,17,130,[14800,15900,24100,25300]),('none',182,0,0,[2900,4100,5600,6800]),('none',-2,0,0,[13800,14900,16500,17600])]:
    for label,x,y,den in [('published',-18,28,1.7),('Section III-A convention',-28,18,1.7),('Section III-A and full coefficient',-28,18,k),('published signs and full coefficient',-18,28,k)]:
        lower,upper=m-hi+x,m-lo+y
        bounds=[(p-b)*100/den for b in [upper,lower] for p in (260,280)]
        rounded=[round(z/100)*100 for z in bounds]
        if label=='published': assert rounded==ref
        res['rates'].append(dict(treatment=label,observed_hz=m,startup=hyp,startup_hz=[lo,hi],adjusted_hz=[lower,upper],fpm=bounds,nearest100=rounded))
res['published_midpoint_accel_g']=((13800+25300)-(2900+14800))/2*.00508/8/9.80665
res['differential_g_unchanged_level_and_equal_noise']=[x*100/k*.00508/8.027/9.80665 for x in (178,184)]
t=np.array([5953,9555,13177,16772,18793,22150])
res['linear_fit_0019_Hz']=float(np.polyval(np.polyfit(t,[111,141,168,204,217.275862069,252],1),22660))
res['common_probe']='Both Rust modules and November Python run with the same satellite inputs at 37.2 S, 89.64043622 E, 35000 ft, 450 kt due south, bias 150 Hz. Vectors are level BFO and changes for -1000 and +1000 ft/min, in Hz.'
res['hashes']={str(f):sha(f) for f in [nov/'eof_fast_lib.py',nov/'a1gen_final.py',data/'satellite-ephemeris-inmarsat.csv',data/'satcom-observations.csv',root/'probe.rs']}
res['probes']={}
for src in [base,late]+([engine] if engine.exists() else []):
    with tempfile.TemporaryDirectory() as td:
        tmp=P(td)
        libs=[]
        for name in ['geo','satcom']:
            rs=src/f'crates/{name}/src/lib.rs'
            res['hashes'][str(rs)]=sha(rs)
            o=tmp/f'lib{name}.rlib'
            call('rustc','--edition','2021','--crate-name',name,'--crate-type','rlib',rs,*libs,'-o',o)
            if name=='satcom':
                call('rustc','--edition','2021','--test',rs,*libs,'-o',tmp/'tests')
                res.setdefault('unit_tests',{})[str(src)]=call(tmp/'tests').strip().splitlines()[-1]
            libs+=['--extern',f'{name}={o}']
        call('rustc','--edition','2021',root/'probe.rs',*libs,'-L',tmp,'-o',tmp/'probe')
        rows=call(tmp/'probe',data/'satcom-observations.csv',data/'satellite-ephemeris-inmarsat.csv').splitlines()
        result={s[0]:list(map(float,s[1:])) for s in (row.split(',') for row in rows)}
        assert abs(result['KLIA'][0]-88)<0.5 and abs(result['ideal'][0])<1e-8
        res['probes'][str(src)]=result
if engine.exists():
    res['build_record']=read(engine.parent/'build-provenance.json')
    assert sha(engine/'crates/satcom/src/lib.rs')==sha(late/'crates/satcom/src/lib.rs')
    assert sha(engine/'target/release/mh370')==res['build_record']['executable_sha256']
for ep in ['m0019a','m0019b']:
    b=lib.bfo_v(ep,*map(np.asarray,[-37.2,89.64043621961909,35000.,-450.,0.,[0.,-1000.,1000.]]))+150
    b[1:]-=b[0]
    assert b[1]<0<b[2] and all(np.max(abs(b-test[ep]))<1e-8 for test in res['probes'].values())
    res.setdefault('Python_probe',{})[ep]=b.tolist()
res['cruise']={}
for p in [base/'runs/davey2016/run.json',*sorted((ex/'core/run-j').glob('*/run.json'))]:
    d=read(p); a=d['observations'][0]['assignment']
    assert all(a[f'm0019{i}.bto']=='cruise filter' and f'm0019{i}.bfo' not in a for i in 'ab')
    assert 'm0011.bfo' in a
    res['cruise'][str(p)]=dict(revision=d['code_revision'],files=d['config_paths'],vertical_rate=d['assumptions']['dynamics'].get('bfo_vertical_rate','zero per original filter source'),bfo_sd=d['epochs'][-3]['bfo_sd_hz'],assignment=a)
# Independent bivariate Gaussian with common bias covariance, integrated over
# shared warm-up by product quadrature. Reproduce the two-frequency plus R600
# timing term stored before the November scorer adds the second timing term.
x,wx=np.polynomial.legendre.leggauss(64); y,wy=np.polynomial.legendre.leggauss(16)
s2=(73.5+56.5*x[:,None]);s1=s2+3+3*y
lw=np.log(wx[:,None]*wy/4)
res['archive_method']='First 8192 rows per seed. Unweighted regression of predicted BFO (observation minus innovation) on vertical speed where available, as a sign diagnostic only. Independently check up to 16 finite stored joint log likelihoods per seed against a two-dimensional Gaussian with covariance from the 00:11 bias and quadrature over second offset U[17,130] Hz and independent first-minus-second U[0,6] Hz. Compressed archives use float32.'
res['archive']=[]
for f in ['run-j-repro-radar','run-j-waypoints']:
    for p in sorted((ex/'end-of-flight/run-j'/f).glob('seed-*/impacts32.npy')):
        seed=p.parent.name
        meta=read(p.parent/'run.json'); i=meta['impact_columns'].index
        a=np.load(p,mmap_mode='r')[:8192]
        g=lambda name: a[:,i(name)].astype(float)
        parent=np.load(ex/'core/run-j'/f/'bto-bfo'/seed/'handoff-m0011/handoff.npy',mmap_mode='r')
        item=dict(family=f,seed=seed,terminal_revision=meta['code_revision'],path=str(p))
        for ep,m in [('m0019a',182),('m0019b',-2)]:
            v=g('latent:state_'+ep+'_vertical_speed_fpm')
            z=m-g('bfo_innovation_hz:'+ep)
            ok=np.isfinite(v+z)
            slope=np.polyfit(v[ok],z[ok],1)[0]*1000
            item[ep]=dict(rows=int(ok.sum()),Hz_per_1000_fpm=slope)
            assert 14<slope<21,(f,seed,slope)
        actual=g('loglik:both/startup-offset')
        ids=np.flatnonzero(np.isfinite(actual)&(actual>-200))[:16]
        assert len(ids)>0
        err=[]
        for row in ids:
            v=float(parent[int(a[row,i('parent')]),9])
            var=4.3177**2+v
            det=var**2-v**2
            ra=a[row,i('bfo_innovation_hz:m0019a')]-s1
            rb=a[row,i('bfo_innovation_hz:m0019b')]-s2
            timing=float(a[row,i('bto_residual_us:m0019a')])
            ll=-.5*(timing/63)**2-math.log(63*math.sqrt(2*math.pi))
            ll+=logsumexp(lw-.5*(var*(ra**2+rb**2)-2*v*ra*rb)/det)-math.log(2*math.pi*math.sqrt(det))
            err.append(float(abs(ll-actual[row])))
        item.update(scores=len(err),max_abs_loglik_difference=max(err))
        assert max(err)<0.001,(f,seed,item)
        res['archive'].append(item)
assert len(res['archive'])==40
(root/'audit.json').write_text(json.dumps(res,indent=2)+'\n')
print(res['unit_tests'],res['Python_probe'],res['differential_g_unchanged_level_and_equal_noise'])
for f in ['run-j-repro-radar','run-j-waypoints']:
    rows=[r for r in res['archive'] if r['family']==f]
    slopes=[r[e]['Hz_per_1000_fpm'] for r in rows for e in ['m0019a','m0019b']]
    print(f,len(rows),min(slopes),max(slopes),sum(r['scores'] for r in rows),max(r['max_abs_loglik_difference'] for r in rows))
