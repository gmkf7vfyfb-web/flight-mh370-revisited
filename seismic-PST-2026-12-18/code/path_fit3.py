# Path loss from ridge earthquakes: within-event censored regression of P amplitude (10 s RMS, response removed) on distance. Fixed-effect per event removes magnitude and source.
import pickle,glob,numpy as np,pandas as pd,json
from scipy.optimize import minimize
from scipy.stats import norm
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
rows=[r for f in glob.glob(R+'eq_out2/*.pkl') for r in pickle.load(open(f,'rb'))]
df=pd.DataFrame(rows,columns=['ev','id','M','mt','deg','band','noise','P','S']);df['km']=df.deg*111.19
df=df[(df.noise>0.05)&(df.noise<2e3)&(df.P<1e4)&(df.km>300)].dropna(subset=['noise','P'])
out={}
import sys
PH=sys.argv[1];BB=tuple(int(x) for x in sys.argv[2].split('-'))
for ph in (PH,):
  for b,g in df.groupby('band'):
    if b!=BB:continue
    ev=g.ev.astype(str).values;ue=sorted(set(ev));ei=np.array([ue.index(e) for e in ev])
    det=(g[ph]/g.noise>=2.0).values
    # require events with >=6 detections in this band
    cnt=np.bincount(ei,det.astype(int),len(ue));keep=cnt[ei]>=6
    if keep.sum()<100:continue
    g=g[keep];det=det[keep];ev=ev[keep];ue=sorted(set(ev));ei=np.array([ue.index(e) for e in ev]);ne=len(ue)
    yd=np.log10(np.sqrt(np.maximum(g[ph]**2-g.noise**2,1e-12))).values;yc=np.log10(1.732*g.noise).values
    x1=-np.log10(g.km.values/1000);x2=-(g.km.values/1000)
    for mode in ('n_free',):
        def nll(p):
            c=p[:ne];ls=p[-2];s=np.exp(ls);a=p[-1]
            mu=c[ei]+(a*x1 if mode=='n_free' else x1+a*x2)
            z=np.where(det,(yd-mu)/s,(yc-mu)/s)
            ll=np.where(det,norm.logpdf(z)-ls,norm.logcdf(z));return -ll.sum()
        p0=np.r_[np.full(ne,2.0),np.log(0.4),1.0 if mode=='n_free' else 0.2]
        r=minimize(nll,p0,method='L-BFGS-B',bounds=[(-5,8)]*ne+[(-3,1),(-1,15)])
        # profile CI for slope parameter
        a_hat=r.x[-1];f0=r.fun;grid=np.linspace(max(-1,a_hat-2.5),a_hat+2.5,33);pf=[]
        for av in grid:
            def nll2(q):return nll(np.r_[q,av])
            rr=minimize(nll2,r.x[:-1],method='L-BFGS-B',bounds=[(-5,8)]*ne+[(-3,1)]);pf.append(rr.fun)
        pf=np.array(pf);ok=grid[pf-f0<1.92]
        out[f'{ph}_{b[0]}-{b[1]}_{mode}']={'events':ne,'records':int(len(g)),'detections':int(det.sum()),'est':float(a_hat),'ci95':[float(ok.min()),float(ok.max())],'sd_log10':float(np.exp(r.x[-2]))}
        print(ph,b,mode,'events',ne,'rec',len(g),'det',int(det.sum()),'est %.2f CI [%.2f, %.2f] sd %.2f'%(a_hat,ok.min(),ok.max(),np.exp(r.x[-2])))
json.dump(out,open(R+f'work/pf2/{PH}_{BB[0]}-{BB[1]}.json','w'),indent=1)
