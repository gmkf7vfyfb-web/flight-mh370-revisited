# Test 1: carry the Swissair-referenced chain to the ridge earthquakes (Brune omega^2 source) and compare predicted vs measured crossing fractions.
import pickle,glob,numpy as np,pandas as pd,json,sys
from scipy.optimize import brentq
sw=json.load(open('swissair_source.json'));BN=['1-3','2-4','4-6','6-8','8-10','10-12'];BD=[(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]
Asw={ph:{b:np.sqrt(max(sw[b][ph+'_nms']**2-sw[b]['noise_nms']**2,1e-6)) for b in BN} for ph in 'PS'}
rows=[r for f in glob.glob('../eq_out2/*.pkl') for r in pickle.load(open(f,'rb'))]
d=pd.DataFrame(rows,columns='ev id M mt deg band bg P S'.split());d['km']=d.deg*111.19
d=d[(d.bg>0)&np.isfinite(d.P)]
rho=2800.;al=6500.;be=3700.;Qc=500.;T=10.;R0=173.4e3;h=10e3;Rh=np.hypot(R0,h)
def A_q(band,M,ph,dsig=3e6):
    """band RMS velocity (nm/s) of a Brune source at hypocentral distance Rh, P or S, free surface x2, avg radiation"""
    M0=10**(1.5*M+9.1);v=al if ph=='P' else be;rad=0.44 if ph=='P' else 0.60
    fc=0.49*be*(dsig/M0)**(1/3.)
    f=np.linspace(band[0],band[1],200)
    U=rad*2*M0/(4*np.pi*rho*v**3*Rh)/(1+(f/fc)**2)*np.exp(-np.pi*f*Rh/(Qc*v))
    V=2*np.pi*f*U
    return np.sqrt(2*np.trapz(V**2,f)/T)*1e9
def predict(df,band_i,ph,n,dsig=3e6,shift_db=0.):
    b=BD[band_i];Ms=np.unique(df.M.round(2));tab={m:A_q(b,m,ph,dsig) for m in Ms}
    A=df.M.round(2).map(tab).values*(R0/1e3/df.km.values)**n*10**(shift_db/20)
    r=np.sqrt(1+(A/df.bg.values)**2);return r
if __name__=='__main__':
    ns={'mid':[1.2,1.66,1,1,1,1],'low':[0.91,1.19,.5,1,1,1],'high':[1.5,2.12,.98,1.5,1.5,1.5]}
    out={}
    for case,nn in ns.items():
      for ds in (1e6,3e6,1e7):
        for bi,b in enumerate(BD):
            x=d[d.band==b]
            xs=x[(x.M>=5.5)&(x.km>=1189)&(x.km<=3791)]  # strong, impact distance range
            xa=x[(x.M>=5)&(x.km>=1500)]
            obs=float((xs.P/xs.bg>=3).mean());obsa=float((xa.P/xa.bg>=3).mean())
            pr=predict(xs,bi,'P',nn[bi],ds);pa=predict(xa,bi,'P',nn[bi],ds)
            fp=float((pr>=3).mean());fpa=float((pa>=3).mean())
            # dB shift that brings predicted fraction down to observed (or to null level 0.015 when observed is at null)
            tgt=max(obsa,0.015)
            f=lambda s:float((predict(xa,bi,'P',nn[bi],ds,s)>=3).mean())-tgt
            try:D=brentq(f,-200,100)
            except Exception:D=np.nan
            out[f'{case}_ds{int(ds/1e6)}_{BN[bi]}']=dict(N_imp=len(xs),obs_imp=obs,pred_imp=fp,N_far=len(xa),obs_far=obsa,pred_far=fpa,D_dB=D)
            if case=='mid' and ds==3e6:print(BN[bi],'impact range M>=5.5 N=%d obs %.3f pred %.3f | M>=5,>=1500 km N=%d obs %.3f pred %.3f | shift to match: %.1f dB'%(len(xs),obs,fp,len(xa),obsa,fpa,D))
    json.dump(out,open('eq_chain.json','w'),indent=1)
    for case in ns:
        print(case,{k.split('_',2)[2]:round(v['D_dB'],1) for k,v in out.items() if k.startswith(case+'_ds3')})
    print('stress drop sensitivity (mid):',{ds:{k.split('_',2)[2]:round(out[f'mid_ds{ds}_{k.split("_",2)[2]}']['D_dB'],1) for k in out if k.startswith('mid_ds3')} for ds in (1,3,10)})
    print('Swissair noise-subtracted source nm/s at 173 km',{ph:{b:round(v,2) for b,v in Asw[ph].items()} for ph in 'PS'})
    print('Brune M5.5 at 173 km (P) per band',[round(A_q(b,5.5,'P'),0) for b in BD],' M1.4:',[round(A_q(b,1.4,'P'),3) for b in BD])
