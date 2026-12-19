# Censored (Tobit) regression of earthquake amplitudes: log10 A = a + b(M-4) - n log10(r/1000) - k r/1000 + c_station ; c_station ridge-shrunk.
import pickle,glob,numpy as np,pandas as pd,json
from scipy.optimize import minimize
from scipy.stats import norm
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
rows=[r for f in glob.glob(R+'eq_out/*.pkl') for r in pickle.load(open(f,'rb'))]
df=pd.DataFrame(rows,columns=['ev','id','M','mt','deg','band','noise','P','S']);df['km']=df.deg*111.19
df['sta']=df.id.str.rsplit('.',n=2).str[0]
out={};tab=[]
for ph in 'PS':
  for b,g in df.groupby('band'):
    g=g.dropna(subset=['noise',ph]);g=g[(g.noise>0.05)&(g.noise<2e4)&(g[ph]<1e5)&(g.km>300)]
    stas=sorted(g.sta.unique());si=g.sta.map({s:i for i,s in enumerate(stas)}).values;ns=len(stas)
    det=(g[ph]/g.noise>=2).values
    yd=np.log10(np.sqrt(np.maximum(g[ph]**2-g.noise**2,1e-12))).values
    yc=np.log10(1.732*g.noise).values
    X=np.c_[np.ones(len(g)),(g.M-4).values,-np.log10(g.km/1000).values,-(g.km/1000).values]
    lam=1/0.3**2
    def nll(p):
        th=p[:4];c=p[4:4+ns];ls=p[-1];s=np.exp(ls)
        mu=X@th+c[si]
        z=np.where(det,(yd-mu)/s,(yc-mu)/s)
        ll=np.where(det,norm.logpdf(z)-ls,norm.logcdf(z))
        f=-ll.sum()+0.5*lam*np.sum(c**2)
        # gradient
        dz_dmu=-1/s
        dll_dz=np.where(det,-z,np.exp(norm.logpdf(z)-norm.logcdf(z)))
        gmu=-(dll_dz*dz_dmu)
        gth=X.T@gmu;gc=np.bincount(si,gmu,ns)+lam*c
        dz_dls=-z
        gls=-np.sum(np.where(det,dll_dz*dz_dls-1,dll_dz*dz_dls))
        return f,np.r_[gth,gc,gls]
    p0=np.r_[2.0,0.4,1.5,0.2,np.zeros(ns),np.log(0.4)]
    f0,g0=nll(p0)
    from scipy.optimize import approx_fprime
    gn=approx_fprime(p0,lambda q:nll(q)[0],1e-6);print("gradcheck",np.round(g0[:4],2),np.round(gn[:4],2),round(g0[-1],2),round(gn[-1],2))
    print(ph,b,"f0",f0,"nan grad",np.isnan(g0).sum(),"X nan",np.isnan(X).sum(),"yd nan",np.isnan(yd).sum(),np.isinf(yd[det]).sum(),"yc",np.isnan(yc).sum())
    r=minimize(nll,p0,jac=True,method='L-BFGS-B',options={'maxiter':500})
    th=r.x[:4];c=r.x[4:4+ns];s=np.exp(r.x[-1])
    out[f'{ph}_{b[0]}-{b[1]}']={'n':int(len(g)),'n_det':int(det.sum()),'a':th[0],'mag_coef':th[1],'n_spread':th[2],'kappa_per_1000km':th[3],'sd_log10':s,'stations':dict(zip(stas,map(float,c))),'ok':bool(r.success)}
    tab.append((ph,b,len(g),int(det.sum()),*np.round(th,3),round(s,3),r.success))
for t in tab:print(t)
json.dump(out,open(R+'work/eq_fit.json','w'),indent=0,default=float)
