#!/usr/bin/env python3
"""validate_python_scorer.py  - gate 2 of the scorer: the Python likelihood (drift_coef.ln_l) applied to the RESCORED coefficients of
module mode must equal the module's own node table (nodes.csv) for every node, every likelihood column
(primary levels, 3 other bandwidths, 8 level alternatives, split halves). Run with numpy (venv-arr)."""
import sys, json, csv, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drift_coef as dc
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"
legs=[f"final-{m}-{i}" for m in ("globcurrent","glorys12") for i in range(1,21)]
def f(x):
    try: return float(x)
    except: return float("nan")
rows=[]; worst=[]
for leg in legs:
    meta=dc.Meta(f"{ROOT}/runs/{leg}/coefficients-meta.json")
    alts=meta.alts
    nodes={r["node"]:r for r in map(json.loads,open(f"{S}/mod-{leg}.jsonl"))}
    tab={int(r["node"]):r for r in csv.DictReader(open(f"{ROOT}/runs/{leg}/nodes.csv"))}
    assert set(nodes)==set(tab), (leg,len(nodes),len(tab))
    for k,nd in nodes.items():
        t=tab[k]
        def chk(col,sets_i,part,mu):
            v=dc.ln_l(nd["sets"][sets_i][part],meta,mu); w=f(t[col])
            both_bad=(not np.isfinite(v)) and (not np.isfinite(w))
            d=0.0 if both_bad else abs(v-w)
            rows.append((leg,k,col,v,w,d)); 
        for part,suf in (("full",""),("half_a","_half_a"),("half_b","_half_b")):
            chk("ln_l"+suf,0,part,meta.mu_primary)
            for si,h in ((1,"h25"),(2,"h100"),(3,"h200")):
                col=f"ln_l_{h}{suf}"
                if col in t: chk(col,si,part,meta.mu_primary)
            for name,mu in alts.items():
                col=f"ln_l_lev_{name}{suf}"
                if col in t: chk(col,0,part,mu)
import collections
d=np.array([r[5] for r in rows]); 
print("columns compared:",len(rows),"legs:",len(legs),"max abs diff:",float(d.max()),"count > 1e-6:",int((d>1e-6).sum()),"count > 1e-5:",int((d>1e-5).sum()))
w=sorted(rows,key=lambda r:-r[5])[:5]
for r in w: print(r)
with open(f"{S}/validation-python-scorer.csv","w") as o:
    o.write("leg,node,column,rescored_python,module_nodes_csv,abs_diff\n")
    for r in rows: o.write(",".join(str(x) for x in r)+"\n")
