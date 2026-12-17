#!/usr/bin/env python3
"""make_all_score_cfg.py  (stdlib only) - 39-item variant of make_final_score_cfg.py (20 Nov 2026): all scorable audit items,
unknown object types as an equal mixture of classes 1 and 2; no extra-leeway copies, date shadows or fresh marks.
Original docstring follows.

Builds the standalone bin-rescore TOML and the matching meta JSON for the FINAL scoring of the final ocean drift run.
  make_final_score_cfg.py <leg> <delay_days> <bandwidths comma list> <out_dir>
Writes <out_dir>/cfg/<leg>.toml, <out_dir>/cfg/meta.json (identical for every leg), outputs go to <out_dir>/out/<leg>.jsonl.
Design (everything contestable is applied offline, none of it in the transport):
  * 4 classes as transported: 0 flaperon, 1 exterior_wide, 2 interior_wide, 3 exterior_extra_leeway;
  * period breaks and window end of the final run (29 Jul 2015, 1 Mar 2016, 1 Feb 2017; to 31 Dec 2017);
  * 25 coast segments: the module's 16 (6 find coasts, 10 Australian) plus 9 western Indian Ocean segments of run R3;
  * finds: the 21 items of the twenty-item table; each exterior item is also listed on class 3 ('@c3', the extra-leeway
    alternative); date alternatives and fresh-arrival marks as separate entries ('shadow:'/'fresh:'); dates are intervals
    [start of first day, end of last day], capped at the window end;
  * identity weights, item subsets, levels, Australian ratios and wind-factor priors are applied afterwards in Python.
"""
import sys, os, json, tomllib, csv, datetime as dt
ROOT="/home/pete/mh370/drift/coef"; S=f"{ROOT}/final/score"
leg, delay, bws, outdir = sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")], sys.argv[4]
os.makedirs(f"{outdir}/cfg",exist_ok=True); os.makedirs(f"{outdir}/out",exist_ok=True)
leg_cfg=tomllib.load(open(f"/home/pete/mh370/drift/lyne/augB/{leg}.toml","rb"))["hypotheses"]["debris-drift"]
mm=json.load(open(f"{ROOT}/runs/{leg}/coefficients-meta.json"))
r3=tomllib.load(open(f"{ROOT}/rescore/cfg-run3/R3--wide3-globcurrent-1.toml","rb"))
r3m=json.load(open(f"{ROOT}/rescore/cfg/R3-allcoasts-4periods-meta.json"))
segs=r3["segments"]; names=[s["name"] for s in segs]
assert names==r3m["segments"] and names[:16]==mm["segments"]
for a,b in zip(leg_cfg["segments"],segs[:16]): assert a["name"]==b["name"] and a["boxes"]==b["boxes"], a["name"]
T0=dt.datetime(2014,3,8,0,19,37,tzinfo=dt.timezone.utc); WEND=mm["window_end_days"]
def day(s):
    d=dt.date.fromisoformat(s); return (dt.datetime(d.year,d.month,d.day,tzinfo=dt.timezone.utc)-T0).total_seconds()/86400.0
def inbox(lon,lat):
    for i,s in enumerate(segs):
        for b in s["boxes"]:
            if b[0]<=lon<=b[1] and b[2]<=lat<=b[3]: return i
    return None
CLS={"flaperon":0,"low_exposure_exterior":1,"high_windage_interior":2}
items=list(csv.DictReader(open(f"{S}/items-39.csv")))
finds=[]
def add(fid,cls,lon,lat,t0,t1,fresh=None):
    t1=min(t1,WEND); assert t1>t0,(fid,t0,t1)
    f=dict(id=fid,**{"class":cls},lon=lon,lat=lat,t_start_days=t0,t_end_days=t1)
    if fresh: f["fresh_days"]=fresh
    finds.append(f)
for it in items:
    oid=it["object_id"]; lon=float(it["longitude_deg"]); lat=float(it["latitude_deg"]); mc=it["motion_class"]
    t0=day(it["discovery_start"]); t1=day(it["discovery_end"])+1.0
    if mc=="unknown_mixture":      # unknown object type: scored as an equal mixture of the exterior and interior classes
        add(f"item:{oid}",1,lon,lat,t0,t1); add(f"item:{oid}@c2",2,lon,lat,t0,t1)
    else:
        add(f"item:{oid}",CLS[mc],lon,lat,t0,t1)
for f in finds:
    f["segment"]=inbox(f["lon"],f["lat"]); assert f["segment"] is not None, ("no segment",f["id"],f["lon"],f["lat"])
# cross-check segment indices against the validated R3 meta for the items it holds
r3seg={f["id"]:f["segment"] for f in r3m["finds"]}
for f in finds:
    if f["id"] in r3seg: assert r3seg[f["id"]]==f["segment"],(f["id"],r3seg[f["id"]],f["segment"])
def fmt_boxes(bs): return "[" + ", ".join("[" + ", ".join(repr(float(x)) for x in b) + "]" for b in bs) + "]"
L=[f'arrivals = ["{ROOT}/runs/{leg}/arrivals.bin"]',f'output = "{outdir}/out/{leg}.jsonl"',f'n_classes = {len(mm["classes"])}',
   f'particles_per_class = {mm["particles_per_class"]}',f'window_end_days = {WEND!r}',
   'period_breaks_days = ['+", ".join(repr(x) for x in mm["period_breaks_days"])+']',f'delay_days = {delay!r}',
   'bandwidths_km = ['+", ".join(repr(x) for x in bws)+']',""]
for s in segs: L+=["[[segments]]",f'name = "{s["name"]}"',"boxes = "+fmt_boxes(s["boxes"]),""]
for f in finds:
    L+=["[[finds]]",f'id = "{f["id"]}"',f'class = {f["class"]}',f'lon = {f["lon"]!r}',f'lat = {f["lat"]!r}',f't_start_days = {f["t_start_days"]!r}',f't_end_days = {f["t_end_days"]!r}']
    if "fresh_days" in f: L.append(f'fresh_days = {f["fresh_days"]!r}')
    L.append("")
open(f"{outdir}/cfg/{leg}.toml","w").write("\n".join(L))
meta=dict(shadow_finds=[],segments=names,n_periods=mm["n_periods"],period_breaks_days=mm["period_breaks_days"],window_end_days=WEND,classes=mm["classes"],
          finds=[dict(id=f["id"],**{"class":f["class"]},segment=f["segment"],t_start_days=f["t_start_days"],t_end_days=f["t_end_days"],fresh_days=f.get("fresh_days")) for f in finds],
          particles_per_class=mm["particles_per_class"],levels=r3m["levels"],delay_days=delay,bandwidths_km=bws)
json.dump(meta,open(f"{outdir}/cfg/meta.json","w"))
print(leg,"toml",len(segs),"segments",len(finds),"finds; delay",delay,"bandwidths",bws)
