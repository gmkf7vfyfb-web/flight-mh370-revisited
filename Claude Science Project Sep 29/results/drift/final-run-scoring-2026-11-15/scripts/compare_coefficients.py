#!/usr/bin/env python3
"""compare_coefficients.py <rescored.jsonl> <module coefficients.jsonl>
Walks both coefficient trees (node -> sets[bandwidth] -> full/half_a/half_b -> ... -> a, A) and reports the largest
relative difference of the leaf numbers (floor 1e-12 of the row scale), the number of nodes, leaves and structure mismatches."""
import sys, json, math
def load(p):
    d={}
    for l in open(p):
        r=json.loads(l); d[r["node"]]=r
    return d
A=load(sys.argv[1]); B=load(sys.argv[2])
stats={"leaves":0,"max_rel":0.0,"max_abs":0.0,"struct":0,"worst":None}
def walk(x,y,path):
    if isinstance(x,dict) and isinstance(y,dict):
        for k in x:
            if k in y: walk(x[k],y[k],path+"/"+k)
    elif isinstance(x,list) and isinstance(y,list):
        if len(x)!=len(y): stats["struct"]+=1; return
        for i,(u,v) in enumerate(zip(x,y)): walk(u,v,path+f"[{i}]")
    elif isinstance(x,(int,float)) and isinstance(y,(int,float)) and not isinstance(x,bool):
        stats["leaves"]+=1; ad=abs(x-y); sc=max(abs(x),abs(y),1e-12)
        rd=ad/sc if sc>1e-12 else 0.0
        if rd>stats["max_rel"]: stats["max_rel"]=rd; stats["worst"]=(path,x,y)
        stats["max_abs"]=max(stats["max_abs"],ad)
    elif type(x)!=type(y): stats["struct"]+=1
common=sorted(set(A)&set(B))
for k in common: walk(A[k]["sets"],B[k]["sets"],f"node{k}")
print({"nodes_rescored":len(A),"nodes_module":len(B),"nodes_common":len(common),**{k:stats[k] for k in ("leaves","struct","max_rel","max_abs")},"worst":stats["worst"]})
