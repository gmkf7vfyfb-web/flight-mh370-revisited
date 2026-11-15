
"""Latitude metric for the FINAL scoring of the final ocean drift run (pre-specified settings, note a7d1b754).
Input : score CSVs written by final_score.py (tag, case, model, leg, node, lat, lon, part, ln_l)
        eof-final-handoff-df.npz (Davey model + fuel samples, headline treatment D0)
Output: final-score-latitude-profile.csv, final-score-latitude-summary.csv, final-score-node-likelihoods.csv
Method (as for the first look): inverse-distance-squared interpolation of node ln L to the Davey+fuel samples (6 nearest of 140 nodes, floor 1 km),
core-weighted mean likelihood in 1-degree bands (core effective size >= 200 -> 24 to 40 S), equal-weight mean of the two ocean models."""
import numpy as np, pandas as pd, sys, glob
from scipy.spatial import cKDTree
files=sys.argv[1].split(","); OUT=sys.argv[2]
NPZ="/Users/pete/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz"
L=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
z=np.load(NPZ); lw=z["log_weight_D0"].astype(float); w=np.exp(lw-lw.max()); w/=w.sum()
lat=-z["latitude_deg"].astype(float); lon=z["longitude_deg"].astype(float)
def xyz(la,lo):
    la=np.radians(la); lo=np.radians(lo); R=6371.0
    return np.c_[R*np.cos(la)*np.cos(lo),R*np.cos(la)*np.sin(lo),R*np.sin(la)]
nodes=L[(L.model=="globcurrent")][["node","lat","lon"]].drop_duplicates().sort_values("node").reset_index(drop=True)
assert len(nodes)==140
tree=cKDTree(xyz(nodes.lat.values,nodes.lon.values)); dist,idx=tree.query(xyz(-lat,lon),k=6)
wi=1.0/np.maximum(dist,1.0)**2; wi/=wi.sum(axis=1,keepdims=True)
BAND=1.0; be=np.arange(20.0,42.0+1e-9,BAND); bc=(be[:-1]+be[1:])/2; band=np.digitize(lat,be)-1; ok=(band>=0)&(band<len(bc))
ess=np.array([(w[ok&(band==b)].sum()**2/np.sum(w[ok&(band==b)]**2)) if (ok&(band==b)).any() else 0.0 for b in range(len(bc))]); mass=np.array([w[ok&(band==b)].sum() for b in range(len(bc))])
use=ess>=200
def profile(ll):
    m=ll.max(); out=np.full(len(bc),np.nan)
    for b in range(len(bc)):
        s=ok&(band==b)
        if s.any(): out[b]=m+np.log(np.sum(w[s]*np.exp(ll[s]-m))/w[s].sum())
    return out
rows=[]; sums=[]
for (tag,case,part),g in L.groupby(["tag","case","part"]):
    vals={}
    for m in ("globcurrent","glorys12"):
        gm=g[g.model==m].set_index("node").loc[nodes.node.values,"ln_l"].values
        vals[m]=(wi*gm[idx]).sum(axis=1)
    for ms,ll in (("mix",np.logaddexp(vals["globcurrent"],vals["glorys12"])-np.log(2)),("gc",vals["globcurrent"]),("gl",vals["glorys12"])):
        p=profile(ll); pp=np.where(use,p,np.nan); k=int(np.nanargmax(pp)); d=pp-pp[k]
        for i in range(len(bc)): rows.append((tag,case,part,ms,bc[i],mass[i],ess[i],p[i],d[i]))
        sup=bc[(d>=-1.92)&use]
        sums.append((tag,case,part,ms,bc[k],sup.min(),sup.max(),float(mass[(d>=-1.92)&use].sum()),float(d[np.searchsorted(bc,36.5)]) if use[np.searchsorted(bc,36.5)] else np.nan,float(d[np.searchsorted(bc,39.5)]) if use[np.searchsorted(bc,39.5)] else np.nan))
P=pd.DataFrame(rows,columns=["tag","case","part","models","band_centre_S","core_mass","core_ess","ln_mean_likelihood","rel_ln_likelihood"])
P.to_csv(OUT+"final-score-latitude-profile.csv",index=False,float_format="%.5f")
S=pd.DataFrame(sums,columns=["tag","case","part","models","argmax_band_centre_S","support_lo_S","support_hi_S","core_mass_in_support","rel_lnL_at_36.5","rel_lnL_at_39.5"])
S.to_csv(OUT+"final-score-latitude-summary.csv",index=False,float_format="%.4f")
L.to_csv(OUT+"final-score-node-likelihoods.csv",index=False,float_format="%.7f")
pd.set_option("display.width",250,"display.max_colwidth",70)
print(S[(S.part=="full")&(S.models=="mix")].round(3).to_string(index=False))
