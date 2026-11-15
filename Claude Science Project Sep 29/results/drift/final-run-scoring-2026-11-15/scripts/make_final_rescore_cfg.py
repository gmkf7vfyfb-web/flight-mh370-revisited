#!/usr/bin/env python3
"""make_final_rescore_cfg.py  (stdlib only; python3.12 tomllib)
Builds a standalone bin-rescore TOML for one leg of the final ocean drift run.
  mode "module"  : the module's own settings (9 scored finds, 60 d delay) - used to validate the scorer
                   against the leg's own coefficients.jsonl.
Usage: make_final_rescore_cfg.py <leg-name> <mode> <out.toml> [<out-jsonl>]
"""
import sys, json, tomllib, re
ROOT="/home/pete/mh370/drift/coef"
leg, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
outj = sys.argv[4] if len(sys.argv)>4 else f"{ROOT}/final/score/{leg}.jsonl"
cfg = tomllib.load(open(f"{ROOT}/final/{leg}.toml","rb"))
dd = cfg["hypotheses"]["debris-drift"]
meta = json.load(open(f"{ROOT}/runs/{leg}/coefficients-meta.json"))
segs = dd["segments"]
assert [s["name"] for s in segs]==meta["segments"], "segment order differs from the module's"
def fmt_boxes(bs): return "[" + ", ".join("[" + ", ".join(repr(float(x)) for x in b) + "]" for b in bs) + "]"
# finds with coordinates: take lon/lat from the validated earlier config, check id/class/times against the module's meta
old = tomllib.load(open(f"{ROOT}/rescore/val-gc1.toml","rb"))
oldf = {f["id"]: f for f in old["finds"]}
finds=[]
for mf in meta["finds"]:
    f = oldf[mf["id"]]
    assert f["class"]==mf["class"] and abs(f["t_start_days"]-mf["t_start_days"])<1e-9 and abs(f["t_end_days"]-mf["t_end_days"])<1e-9, mf["id"]
    finds.append(f)
L=[]
L.append(f'arrivals = ["{ROOT}/runs/{leg}/arrivals.bin"]')
L.append(f'output = "{outj}"')
L.append(f'n_classes = {len(meta["classes"])}')
L.append(f'particles_per_class = {meta["particles_per_class"]}')
L.append(f'window_end_days = {meta["window_end_days"]!r}')
L.append('period_breaks_days = [' + ", ".join(repr(x) for x in meta["period_breaks_days"]) + ']')
L.append(f'delay_days = {float(dd["recovery"]["delay_days"])!r}')
L.append('bandwidths_km = [' + ", ".join(repr(float(x)) for x in [dd["recovery"]["bandwidth_km"]]+dd["recovery"]["extra_bandwidths_km"]) + ']')
L.append("")
for s in segs:
    L += ["[[segments]]", f'name = "{s["name"]}"', "boxes = "+fmt_boxes(s["boxes"]), ""]
for f in finds:
    L += ["[[finds]]", f'id = "{f["id"]}"', f'class = {f["class"]}', f'lon = {f["lon"]!r}', f'lat = {f["lat"]!r}',
          f't_start_days = {f["t_start_days"]!r}', f't_end_days = {f["t_end_days"]!r}', ""]
open(out,"w").write("\n".join(L))
print("wrote", out, len(segs), "segments", len(finds), "finds")
