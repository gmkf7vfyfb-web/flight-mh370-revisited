"""tension_arc10nm_nov21.py - evidence ratio R and suspiciousness S (Handley and Lemos 2019) on 10 NM bins along the 7th arc, 20-40 S (21 Nov 2026).
Run after the top part of drift_pleiades_figures_nov21.py (cfg_drift35.json) has been executed into namespace NS.
Prior: uniform per unit arc length (161 bins of 10 NM from 40 S to 20 S).
A = satellite and flight (hand-off log weights, D0/D7/D8/D10): L_A(bin) = P_A(bin)/prior(bin).
B = drift (or Pleiades): L_B(bin) = core-weighted mean of the per-sample inverse-distance-interpolated likelihood in the bin
    (two ocean models averaged); bins with core Kish ESS < 30 use the on-arc interpolated value ('hybrid' rule; 'onarc' rule = on-arc everywhere).
ln R = ln Z_AB - ln Z_A - ln Z_B;  ln S = ln R - (KL_A + KL_B - KL_AB);  d = d_A + d_B - d_AB (Bayesian model dimensionality, 2 Var_P ln L);
p = chi2.sf(d - 2 ln S, d), quoted only when d >= 0.5; p_at_d1 uses d = 1 as a reference calibration.
"""
import numpy as np
from scipy import stats
# bins: s along arc (NM from 40 S) from NS['arc_frame']; edges = np.arange(0, s20, 10.0); pi = 1/nb
def HL(LA,LB):
    post=lambda L:(lambda p:p/p.sum())(pi*L); pA,pB,pAB=post(LA),post(LB),post(LA*LB)
    KL=lambda p: float(np.sum(np.where(p>0,p*np.log(np.maximum(p,1e-300)/pi),0)))
    def dim(p,L): lL=np.log(np.maximum(L,1e-300)); m=(p*lL).sum(); return 2*float((p*(lL-m)**2).sum())
    lnR=float(np.log((pi*LA*LB).sum())-np.log((pi*LA).sum())-np.log((pi*LB).sum())); lnS=lnR-(KL(pA)+KL(pB)-KL(pAB))
    d=dim(pA,LA)+dim(pB,LB)-dim(pAB,LA*LB)
    if d<=0: return dict(lnR=lnR,lnS=lnS,d=d,p=np.nan,sigma=np.nan)
    x=d-2*lnS; p=float(stats.chi2.sf(x,d)) if x>0 else 1.0
    return dict(lnR=lnR,lnS=lnS,d=d,p=p,sigma=float(stats.norm.isf(p/2)) if p<1 else 0.0)

def LA_of(w):
    m=binsum(w); return m/m.sum()/pi, float(w[inside].sum())

def binsum(w): return np.bincount(bi[inside],weights=w[inside],minlength=nb)

def ll_pair(t,part):
    out_s={}; out_a={}
    for m in ("globcurrent","glorys12"):
        v=t[(t.part==part)&(t.model==m)].set_index("node").loc[nodes.node.values,"ln_l"].values
        out_s[m]=(wi*v[idx]).sum(1); out_a[m]=(wA*v[iA]).sum(1)
    f=lambda o: np.logaddexp(o["globcurrent"],o["glorys12"])-np.log(2)
    return f(out_s), f(out_a)

def LB_bins(ll_s, ll_a, wcore, ess_min=30, mode="hybrid"):
    mx=max(ll_s.max(),ll_a.max())
    num=binsum(wcore*np.exp(ll_s-mx)); den=binsum(wcore); ess=binsum(wcore)**2/np.maximum(binsum(wcore**2),1e-300)
    onarc=np.exp(ll_a-mx)
    if mode=="onarc": return onarc
    return np.where(ess>=ess_min, num/np.maximum(den,1e-300), onarc)

def LB_generic(ll_s,ll_a,wcore,mode="hybrid",ess_min=30):
    ll_s=np.where(np.isfinite(ll_s),ll_s,-np.inf); mx=np.nanmax(np.r_[ll_s[np.isfinite(ll_s)],ll_a[np.isfinite(ll_a)]])
    num=binsum(wcore*np.exp(ll_s-mx)); den=binsum(wcore); ess=den**2/np.maximum(binsum(wcore**2),1e-300); onarc=np.exp(ll_a-mx)
    return onarc if mode=="onarc" else np.where(ess>=ess_min,num/np.maximum(den,1e-300),onarc)
