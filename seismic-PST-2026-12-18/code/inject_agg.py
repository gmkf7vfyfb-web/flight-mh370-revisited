import pickle,glob,numpy as np,collections,json
from scipy.special import ndtr
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
ns=np.load(R+'work/noise_summary2.npz');stas=list(ns['stas']);BANDS=[(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]
acc=collections.defaultdict(lambda:[0,0.0]);RHO=None
for f in glob.glob(R+'inject/*.pkl'):
    d=pickle.load(open(f,'rb'));RHO=d['rho'];qs=d['qs']
    for (sta,ph,b,hh),(hits,tr) in d['res'].items():
        a=acc[(sta,ph,b,hh)];a[0]=a[0]+hits;a[1]+=tr
out={}
for qi,q in enumerate(qs):
    E=np.zeros(len(RHO));M=np.zeros(len(RHO));T=0
    for (sta,ph,b,hh),(hits,tr) in acc.items():
        if tr<20:continue
        si=stas.index(sta);bi=BANDS.index(b)
        th=ns['thq'][si,bi,hh,qi];th99=ns['thq'][si,bi,hh,-1]
        if q<=0.9:mu,sg=ns['muA'][si,bi,hh],ns['sgA'][si,bi,hh]
        else:mu,sg=ns['muB'][si,bi,hh],ns['sgB'][si,bi,hh]
        A=RHO*th99;x=np.sqrt(np.maximum(th**2-A**2,1e-6));pm=1-ndtr((np.log(x)-mu)/sg)
        E+=hits[:,qi];M+=pm*tr;T+=tr
    out[float(q)]={'rho_vs_theta99.67':RHO.tolist(),'empirical':(E/T).round(4).tolist(),'model':(M/T).round(4).tolist(),'trials_per_rho':T}
    print('q=%.4f trials %d'%(q,T));print('  rho   ',RHO.round(2).tolist());print('  empir ',(E/T).round(3).tolist());print('  model ',(M/T).round(3).tolist())
json.dump(out,open(R+'work/gate/injection_vs_model.json','w'),indent=1)
