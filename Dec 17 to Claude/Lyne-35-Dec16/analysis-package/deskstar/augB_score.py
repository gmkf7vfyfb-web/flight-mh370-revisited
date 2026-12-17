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
D, D2, TAG, OUTCSV = sys.argv[1:5]; CASESET="all39"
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

# ---------------------------------------------------------------- leave-one-out / leave-group-out on the 39-item set (20 Nov 2026)
# Terms are computed ONCE per node, part and level prior for all 39 items; every subset is then a column selection.
# b_j (unrelated-debris term) depends only on the item and the level prior, so it is shared by all subsets.
ALL39=[f"item:{o}" for o in items39]; P39=np.array([float(items39[o]["identity_weight_graded"]) for o in items39])
G={o:items39[o] for o in items39}
def sel_idx(pred): return [i for i,o in enumerate(items39) if pred(o,G[o])]
SUBSETS={"all 39":list(range(39)), "headline 20":sel_idx(lambda o,r: r["in_headline20"]=="True")}
for i,o in enumerate(items39): SUBSETS[f"drop {o}"]=[j for j in range(39) if j!=i]
grp={"drop all lower grades (keep 21 likely or better)":lambda o,r: r["grade_group"]=="main",
     "drop unidentified":lambda o,r: r["official_classification"]!="unidentified",
     "drop possible":lambda o,r: r["official_classification"]!="possible",
     "drop unconfirmed":lambda o,r: r["official_classification"]!="unconfirmed",
     "drop no conclusive evidence":lambda o,r: r["official_classification"]!="no conclusive evidence",
     "drop Tanzania (Pemba and Kidagaa)":lambda o,r: r["country"]!="Tanzania",
     "drop unknown object type":lambda o,r: r["motion_class"]!="unknown_mixture",
     "drop lower grades in Madagascar":lambda o,r: not (r["grade_group"]=="lower" and r["country"]=="Madagascar"),
     "drop all Madagascar":lambda o,r: r["country"]!="Madagascar",
     "drop Saint-Luce items":lambda o,r: not o.startswith("saint-luce"),
     "drop Riake items":lambda o,r: not o.startswith("riake"),
     "headline 20 without Pemba":lambda o,r: r["in_headline20"]=="True" and o!="pemba-right-outboard-flap"}
for k,f in grp.items(): SUBSETS[k]=sel_idx(f)
SUBSETS={k:v for k,v in SUBSETS.items() if k in ("drop Saint-Luce items","all 39","headline 20")}
MUS={"finds only":mu0,"populated Australia 1.0":mu_tiers(au=ruled_au(1.0))}
wn={int(r["node"]):float(r["weight"]) for r in csv.DictReader(open(f"{S}/wnode.csv"))}
out=open(OUTCSV,"w"); out.write("tag,subset,n_items,australia,model,node,lat,lon,part,ln_l\n")
json.dump({k:[list(items39)[i] for i in v] for k,v in SUBSETS.items()},open(OUTCSV.replace(".csv","-subsets.json"),"w"),indent=0)
for m in MODELS:
    legs=[f"final-{m}-{i}" for i in range(1,21)]; T={}; info={}
    for leg in legs:
        for l in open(f"{D}/out/{leg}.jsonl"):
            nd=json.loads(l); k=nd["node"]; setd=nd["sets"][0]; info[k]=(nd["lat"],nd["lon"])
            for an,mu in MUS.items():
                for part in ("full","half_a","half_b"): T[(an,part,k)]=terms(setd,part,mu,ALL39).astype(np.float32)
    nodes=sorted(info); tot=sum(wn[k] for k in nodes)
    NFINAL=len(nodes)
    for leg in [f"augB-{m}-{i}" for i in range(1,9)]:
        for l in open(f"{D2}/out/{leg}.jsonl"):
            nd=json.loads(l); k=nd["node"]; setd=nd["sets"][0]; assert k not in info, ("node id clash",k); info[k]=(nd["lat"],nd["lon"])
            for an,mu in MUS.items():
                for part in ("full","half_a","half_b"): T[(an,part,k)]=terms(setd,part,mu,ALL39).astype(np.float32)
    nodes_all=sorted(info); print("nodes final",NFINAL,"all",len(nodes_all),flush=True)
    for an in MUS:
        for part in ("full","half_a","half_b"):
            bj=np.zeros((NDRAW,39))
            for k in nodes:
                with np.errstate(over="ignore"): bj+=(wn[k]/tot)*np.exp(T[(an,part,k)].astype(np.float64)).mean(0)
            lb=np.log(np.maximum(bj,1e-300)); lp=np.log(P39); l1p=np.log(np.maximum(1-P39,1e-300))
            for k in nodes_all:
                Tk=T[(an,part,k)].astype(np.float64)
                mix=np.logaddexp(lp[None,None,:]+Tk,l1p[None,None,:]+lb[None,:,:]); mix=np.where(P39[None,None,:]>=1.0,Tk,mix)
                for sn,ix in SUBSETS.items():
                    v=float(lmean(mix[:,:,ix].sum(2).ravel())); la,lo=info[k]
                    out.write(f"{TAG},{sn},{len(ix)},{an},{m},{k},{la:.6f},{lo:.6f},{part},{v:.9f}\n")
    del T; out.flush(); print("model done",m,flush=True)
out.close(); print("done",len(SUBSETS),"subsets")
