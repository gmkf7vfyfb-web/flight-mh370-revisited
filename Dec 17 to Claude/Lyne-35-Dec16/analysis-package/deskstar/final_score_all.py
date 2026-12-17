#!/usr/bin/env python3
"""final_score.py - node-level drift log-likelihood of the final ocean drift run from rescored coefficients.
Usage: final_score.py <score_dir (with cfg/meta.json, out/<leg>.jsonl)> <tag> <cases: full|short|gate3|bw> <out_csv>
Estimator (drift_coef.ln_l / rescore_analysis.score, unchanged):
  ln L(node, model) = ln mean_{env, level draw} prod_j term_j,  term_j = p_j q_j/Q_c + (1 - p_j) b_j,
  q_j = nu . a_j, Q_c = nu . A_c, nu = exp(mu + sigma z);  b_j = core-weighted average over nodes (weights wnode.csv) of q_j/Q_c.
p_j = 1 gives the plain term. Levels: find coasts and S1-S6 at the module ramp (ln 0.1, 0.5, 0, 0 by period); populated western
Indian Ocean segments at the ramp; other western Indian Ocean segments at 0.3 x ramp; Australian segments off unless a ratio is set.
"""
import sys, os, json, csv, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drift_coef as dc
D, TAG, CASESET, OUTCSV = sys.argv[1:5]
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"
# env SETI selects the bandwidth set of the rescored file (0 = first listed)
NDRAW=1024; ZSEED=11; RAMP=[-2.302585,-0.693147,0.0,0.0]
AU=['AU-north-east-city-inner','AU-south-city-inner','AU-wa-city-inner','AU-north-east-outer','AU-south-outer','AU-wa-outer',
    'AU-indian-ocean-territories-remote','AU-north-east-remote','AU-south-remote','AU-wa-remote']
POP=['WIO-mozambique-south-and-kzn-north','WIO-eastern-cape','WIO-western-cape']
MODELS=('globcurrent','glorys12')
meta=dc.Meta(f"{D}/cfg/meta.json"); meta.base=np.array(RAMP[:meta.np])
rng=np.random.default_rng(ZSEED); meta.z=rng.standard_normal((NDRAW,len(meta.seg)*meta.np))
if CASESET=="gate3":           # use the module's own 256 draws for the 16 module segments
    mm=dc.Meta(f"{ROOT}/runs/final-globcurrent-1/coefficients-meta.json"); meta.z=np.zeros((mm.z.shape[0],len(meta.seg)*meta.np)); meta.z[:,:mm.z.shape[1]]=mm.z
items={r["object_id"]:r for r in csv.DictReader(open(f"{S}/items-21.csv"))}
items39={r["object_id"]:r for r in csv.DictReader(open(f"{S}/items-39.csv"))}
ids=[f["id"] for f in meta.finds]
def lmean(x,axis=None):
    mx=np.max(x,axis=axis,keepdims=True); mx=np.where(np.isfinite(mx),mx,0.0)
    with np.errstate(divide="ignore"): return np.squeeze(mx,axis=axis)+np.log(np.mean(np.exp(x-mx),axis=axis))
def mu_tiers(moderate=np.log(0.3),populated=0.0,au=None):
    ov={}
    for s in meta.seg:
        if s.startswith("WIO-"): ov[s]=list(meta.base+(populated if s in POP else moderate))
    au=au or {s:-30.0 for s in AU}
    return meta.mu({**ov,**{s:[v]*meta.np for s,v in au.items()}})
def ruled_au(rho,outer=0.3): return {s:(np.log(rho) if "city-inner" in s else (np.log(outer*rho) if "outer" in s else -30.0)) for s in AU}
tab={f["id"]:(f["class"],f["segment"],jj) for c in range(meta.ncls) for jj,j in enumerate(meta.by_class[c]) for f in [meta.finds[j]]}
def terms(setd,part,mu,sel):
    nu=np.exp(mu[None,:]+meta.sigma*meta.z); P=setd[part]
    T=np.full((len(P),nu.shape[0],len(sel)),-np.inf,dtype=np.float64)
    for e,env in enumerate(P):
        for i,fid in enumerate(sel):
            parts=[]
            for fx in ((fid,f"{fid}@c2") if f"{fid}@c2" in tab else (fid,)):
                c,sg,jj=tab[fx]; k=env[c]
                if k is None: parts.append(np.full(nu.shape[0],-np.inf)); continue
                q=nu[:,sg*meta.np:(sg+1)*meta.np]@np.asarray(k["a"][jj]); Q=nu@np.asarray(k["A"])
                with np.errstate(divide="ignore"): parts.append(np.where((q>0)&(Q>0),np.log(np.maximum(q,1e-300))-np.log(np.maximum(Q,1e-300)),-np.inf))
            T[e,:,i]=parts[0] if len(parts)==1 else np.logaddexp(parts[0],parts[1])-np.log(2.0)
    return T
oid=lambda f: f.split(":")[1] if f.startswith("item:") else None
ALL20=[f"item:{o}" for o,r in items.items() if r["used_in_main_result"]=="True"]
NINE=[f"item:{o}" for o,r in items.items() if r["stringent_nine"]=="yes"]
NONCIRC=[f"item:{o}" for o,r in items.items() if r["used_in_main_result"]=="True" and r["identity_uses_prior_drift"]!="yes"]
PW_G={f"item:{o}":float(r["identity_weight_graded"]) for o,r in items.items()}
PW_V2={f"item:{o}":float(r["identity_weight"]) for o,r in items.items()}
c3=lambda sel:[f"{x}@c3" if (x.startswith("item:") and f"{x}@c3" in ids) else x for x in sel]
swap=lambda sel,a,b:[b if x==a else x for x in sel]
MB="item:mossel-bay-engine-cowling-roy"
def w_for(sel,pw): return {f:pw[f.split("@")[0]] for f in sel if f.split("@")[0] in pw}
mu0=mu_tiers()
def case(name,sel,pw,mu=mu0,halves=False): return dict(name=name,sel=sel,pw=w_for(sel,pw),mu=mu,halves=halves)
if CASESET=="gate3":
    off=mu_tiers(moderate=-30.0,populated=-30.0)
    CASES=[case("nine finds, finds only (module levels off)",NINE,{},off,True)]
elif CASESET=="all39":
    ALL39=[f"item:{o}" for o in items39]
    PW39={f"item:{o}":float(r["identity_weight_graded"]) for o,r in items39.items()}
    PW39q={k:(v if items39[k[5:]]["grade_group"]=="main" else 0.25) for k,v in PW39.items()}
    CASES=[case("headline: 20 items; graded weights",ALL20,PW_G,mu0,False),
           case("all 39 items; graded weights; lower grades 0.5",ALL39,PW39,mu0,True),
           case("all 39 items with Australia ratio 1.0",ALL39,PW39,mu_tiers(au=ruled_au(1.0))),
           case("all 39 items with all Australian coasts at 1.0",ALL39,PW39,mu_tiers(au={s:0.0 for s in AU})),
           case("all 39 items; lower grades 0.25",ALL39,PW39q,mu0)]
elif CASESET=="bw":
    CASES=[case("headline",ALL20,PW_G,mu0,False)]
else:
    CASES=[case("headline: 20 items, graded weights",ALL20,PW_G,mu0,True),
           case("20 items, v2 weights (drift-assisted at 0.5)",ALL20,PW_V2,mu0,True),
           case("nine finds, p = 1",NINE,{},mu0,True)]
    if CASESET=="full":
        fresh=[f"fresh:reunion-right-flaperon:1d",f"fresh:mossel-bay-engine-cowling-roy:7d",f"fresh:paindane-right-flap-fairing:7d",f"fresh:mpame-right-flap-fairing:1d"]
        base_items={f"item:reunion-right-flaperon":fresh[0],MB:fresh[1],"item:paindane-right-flap-fairing":fresh[2],"item:mpame-right-flap-fairing":fresh[3]}
        sel_f=[base_items.get(x,x) for x in ALL20]
        CASES+=[case("12 non-circular items, graded weights",NONCIRC,PW_G,mu0),
                case("headline with extra-leeway class for exterior items",c3(ALL20),PW_G),
                case("headline with Mossel Bay on 22 Mar 2016",swap(ALL20,MB,"shadow:mossel-bay-2016-03-22"),{**PW_G,"shadow:mossel-bay-2016-03-22":PW_G[MB]}),
                case("headline with fresh-arrival marks (1, 7, 7, 1 d)",sel_f,{**PW_G,**{v:PW_G[k] for k,v in base_items.items()}}),
                case("headline with Australia ratio 0.5",ALL20,PW_G,mu_tiers(au=ruled_au(0.5))),
                case("headline with Australia ratio 1.0",ALL20,PW_G,mu_tiers(au=ruled_au(1.0))),
                case("headline, other coasts at the find-coast level",ALL20,PW_G,mu_tiers(moderate=0.0)),
                case("headline, other coasts at 0.1",ALL20,PW_G,mu_tiers(moderate=np.log(0.1)))]
for cs in CASES: assert set(cs["sel"])<=set(ids),(cs["name"],set(cs["sel"])-set(ids))
wn={int(r["node"]):float(r["weight"]) for r in csv.DictReader(open(f"{S}/wnode.csv"))}
out=open(OUTCSV,"w"); out.write("tag,case,model,leg,node,lat,lon,part,ln_l\n")
def run_model(m):
    legs=[f"final-{m}-{i}" for i in range(1,21)]
    Tstore={}                  # (case, part) -> {node: T float32}
    info={}
    for leg in legs:
        for l in open(f"{D}/out/{leg}.jsonl"):
            nd=json.loads(l); k=nd["node"]; setd=nd["sets"][int(os.environ.get("SETI","0"))]; info[k]=(leg,nd["lat"],nd["lon"])
            for cs in CASES:
                cname=cs["name"].replace(",",";")
                parts=("full","half_a","half_b") if cs["halves"] else ("full",)
                for part in parts:
                    T=terms(setd,part,cs["mu"],cs["sel"])
                    if cs["pw"] and any(v<1.0 for v in cs["pw"].values()): Tstore.setdefault((cs["name"],part),{})[k]=T.astype(np.float32)
                    else:
                        v=float(lmean(T.sum(2).ravel())); leg_,la,lo=info[k]
                        out.write(f"{TAG},{cname},{m},{leg},{k},{la:.6f},{lo:.6f},{part},{v:.9f}\n")
    for cs in CASES:
        cname=cs["name"].replace(",",";")
        if not (cs["pw"] and any(v<1.0 for v in cs["pw"].values())): continue
        sel=cs["sel"]; p=np.array([cs["pw"].get(f,1.0) for f in sel])
        parts=("full","half_a","half_b") if cs["halves"] else ("full",)
        for part in parts:
            Ts=Tstore.pop((cs["name"],part)); nodes=sorted(Ts)
            tot=sum(wn[k] for k in nodes); bj=np.zeros((NDRAW,len(sel)))
            for k in nodes:
                with np.errstate(over="ignore"): bj+=(wn[k]/tot)*np.exp(Ts[k].astype(np.float64)).mean(0)
            lb=np.log(np.maximum(bj,1e-300)); lp=np.log(np.where(p>0,p,1e-300)); l1p=np.log(np.maximum(1-p,1e-300))
            for k in nodes:
                T=Ts[k].astype(np.float64)
                mix=np.logaddexp(lp[None,None,:]+T,l1p[None,None,:]+lb[None,:,:]); mix=np.where(p[None,None,:]>=1.0,T,mix)
                v=float(lmean(mix.sum(2).ravel())); leg,la,lo=info[k]
                out.write(f"{TAG},{cname},{m},{leg},{k},{la:.6f},{lo:.6f},{part},{v:.9f}\n")
            del Ts
    out.flush()
for m in MODELS: run_model(m)
out.close(); print("done",TAG,CASESET,len(CASES),"cases")
