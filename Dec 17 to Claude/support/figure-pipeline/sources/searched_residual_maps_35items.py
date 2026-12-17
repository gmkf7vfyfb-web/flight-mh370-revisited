#!/usr/bin/env python3
"""Residual impact-position maps after the seabed searches (16 Nov 2026).

Eight maps = 2 treatments of the 00:19 data (D7 = both timings only, BTO only; D10 = both timings and both frequencies with the
Holland start-up bias added) x 2 evidence sets (satellite and flight data only; satellite and flight data combined with the final
ocean-drift score, two ocean models at equal prior weight) x 2 detection models (fixed; variable per cell).

Residual weight of an impact sample = (end-of-flight weight) x (drift likelihood, if used) x P(no find | impact position).
P(no find) = rho + (1 - rho) * prod_k (1 - d_k), d_k = q_k c_k  (same formulae as seabed-search/spatial/score_spatial_run_j.py):
  FIXED    = published base V0: Phase 2 q 0.945 on the 0.01 deg raster, Bluefin-21 q 0.9, Ocean Infinity 2018 / 2025-26 uniform
             coverage fractions 0.889 / 0.7808 with q 0.9, rho 0.05 flat.
  VARIABLE = V1 central on spatial-fields-v2 (20 Oct 2026 correction): Phase 2 q = 0.95 (1 - f) + 0.70 f with f the ATSB Figure 73
             lower-confidence fraction, Ocean Infinity coverage density from slow ship fixes, rho = 0.05 x terrain weight (GA Phase 1 bathymetry).
The factor is evaluated at the impact position (not the settled seabed position). Off searched ground the factor is exactly 1.

Usage: python searched_residual_maps.py <workdir with inputs> <outdir>
"""
import os, sys, json, struct
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch
from matplotlib.lines import Line2D
from matplotlib.path import Path as MPath
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates, label as ndlabel, binary_closing
import contourpy

WORK = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(WORK))
import jon_helper as J

EX = Path(os.environ.get("MH370_EXCHANGE", Path.home() / "Downloads/mh370-exchange"))
HANDOFF = EX / "end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz"
FIELDS = EX / "searched-areas/spatial-fields-v2/fields.npz"
MM = 1 / 25.4; WID = 127 * MM; NM_KM = 1.852

# ------------------------------------------------------------------ inputs
z = dict(np.load(HANDOFF))
lat_n = z["latitude_deg"].astype(np.float64); lon_n = z["longitude_deg"].astype(np.float64)    # latitude negative south
lat = -lat_n; N = len(lat)
assert N == 501102


def read_cov(p):
    b = Path(p).read_bytes(); assert b[:8] == b"MH370COV"
    _, s, w, st, r, c, n = struct.unpack("<IdddIII", b[8:48])
    rec = np.frombuffer(b[48:48 + 3 * n], dtype=[("v", "u1"), ("n", "<u2")])
    return np.repeat(rec["v"], rec["n"]).reshape(r, c) / 255.0, (s, w, st, r, c)


def bilin(a, s, w, st, la, lo):
    r, c = a.shape
    y = (la - s) / st - 0.5; x = (lo - w) / st - 0.5
    i0 = np.floor(y).astype(np.int64); j0 = np.floor(x).astype(np.int64); fy = y - i0; fx = x - j0
    def at(i, j):
        ok = (i >= 0) & (i < r) & (j >= 0) & (j < c); v = np.zeros(len(i)); v[ok] = a[i[ok], j[ok]]; return v
    return at(i0, j0) * (1 - fy) * (1 - fx) + at(i0 + 1, j0) * fy * (1 - fx) + at(i0, j0 + 1) * (1 - fy) * fx + at(i0 + 1, j0 + 1) * fy * fx


COV = {k: read_cov(WORK / f"{f}.cov") for k, f in (("p2", "phase2"), ("bf", "bluefin-2014"), ("oi2018", "ocean-infinity-2018"), ("oi2025", "ocean-infinity-2025"))}
Fz = np.load(FIELDS); G5 = (float(Fz["south"]), float(Fz["west"]), float(Fz["step"]))
p2f = Fz["p2"].astype(np.float64)
G = {"p2": p2f, "p2f_fig": p2f * Fz["f_fig"], "w1": Fz["w_rho"].astype(np.float64) - 1.0, "oi2018": Fz["oi2018"].astype(np.float64), "oi2025": Fz["oi2025"].astype(np.float64)}
c01 = {k: bilin(a, g[0], g[1], g[2], lat_n, lon_n) for k, (a, g) in COV.items()}
g5 = {k: bilin(a, *G5, lat_n, lon_n) for k, a in G.items()}; g5["w"] = g5.pop("w1") + 1.0     # w = 1 off the 0.005 deg grid

# ------------------------------------------------------------------ search factors at the impact positions
F_OI = {"oi2018": 0.889, "oi2025": 0.7808}
d_fix = [0.945 * c01["p2"], 0.9 * c01["bf"], 0.9 * F_OI["oi2018"] * c01["oi2018"], 0.9 * F_OI["oi2025"] * c01["oi2025"]]
m = np.ones(N)
for x in d_fix: m = m * (1 - x)
P_FIX = 0.05 + 0.95 * m
SF_FIX = 1 - np.prod([1 - c01["p2"], 1 - c01["bf"], 1 - F_OI["oi2018"] * c01["oi2018"], 1 - F_OI["oi2025"] * c01["oi2025"]], axis=0)
cf = g5["p2f_fig"]; c5 = g5["p2"]
d_var = [0.95 * (c5 - cf) + 0.70 * cf, 0.9 * c01["bf"], 0.9 * g5["oi2018"], 0.9 * g5["oi2025"]]
m = np.ones(N)
for x in d_var: m = m * (1 - x)
rho_var = 0.05 * np.minimum(g5["w"], 0.95 / 0.05); P_VAR = rho_var + (1 - rho_var) * m
SF_VAR = 1 - np.prod([1 - c5, 1 - c01["bf"], 1 - g5["oi2018"], 1 - g5["oi2025"]], axis=0)
d_sim = [0.95 * c01["p2"], 0.9 * c01["bf"], 0.9 * F_OI["oi2018"] * c01["oi2018"], 0.9 * F_OI["oi2025"] * c01["oi2025"]]
m = np.ones(N)
for x in d_sim: m = m * (1 - x)
P_SIM = m
PF = {"fixed": P_FIX, "variable": P_VAR, "simple": P_SIM}; SF = {"fixed": SF_FIX, "variable": SF_VAR, "simple": SF_FIX}
assert np.all((P_FIX > 0) & (P_FIX <= 1)) and np.all((P_VAR > 0) & (P_VAR <= 1)) and np.all((P_SIM > 0) & (P_SIM <= 1))

# ------------------------------------------------------------------ drift likelihood (as final_combined_figures.py): headline = 20 items, graded weights, finds only
nl = pd.read_csv(WORK / "node_lik.csv")
def xyz(la, lo):
    la = np.radians(la); lo = np.radians(lo); R = 6371.0
    return np.c_[R * np.cos(la) * np.cos(lo), R * np.cos(la) * np.sin(lo), R * np.sin(la)]
nodes = nl[nl.model == "globcurrent"][["node", "lat", "lon"]].drop_duplicates().sort_values("node").reset_index(drop=True); assert len(nodes) == 140
dist, idx = cKDTree(xyz(nodes.lat.values, nodes.lon.values)).query(xyz(lat_n, lon_n), k=6)
wi = 1.0 / np.maximum(dist, 1.0) ** 2; wi /= wi.sum(axis=1, keepdims=True)
def sample_lnL(tag, case, part="full"):
    g = nl[(nl.tag == tag) & (nl.case == case) & (nl.part == part)]; v = {}
    for mm in ("globcurrent", "glorys12"):
        gm = g[g.model == mm].set_index("node").loc[nodes.node.values, "ln_l"].values; v[mm] = (wi * gm[idx]).sum(axis=1)
    return np.logaddexp(v["globcurrent"], v["glorys12"]) - np.log(2)       # equal prior weight on the two ocean models
LLS = {"finds": sample_lnL("d35", "d35 finds only"), "pop": sample_lnL("d35", "d35 populated Australia 1.0")}
LL = LLS["pop"]

def wnorm(code):
    lw = z["log_weight_" + code].astype(float); ok = np.isfinite(lw); w = np.zeros_like(lw); w[ok] = np.exp(lw[ok] - lw[ok].max()); return w / w.sum()
W = {D: wnorm(D) for D in ("D7", "D8", "D10")}
def norm(w): return w / w.sum()
PRE = {}      # pre-search weights
for D in W:
    PRE[(D, "core")] = W[D]
    for _k, _ll in (("drift", LLS["pop"]), ("finds", LLS["finds"])):
        _ok = np.isfinite(_ll); PRE[(D, _k)] = norm(W[D] * np.exp(np.where(_ok, _ll - _ll[_ok].max(), -np.inf)))
RES = {}      # residual weights
for (D, ev), w in PRE.items():
    for pdk in PF: RES[(D, ev, pdk)] = norm(w * PF[pdk])

# ------------------------------------------------------------------ arc-aligned density (as the 8 Nov end-of-flight maps)
a7 = pd.read_csv(WORK / "arc7.csv"); o = np.argsort(a7.lat.values); LA7, LO7 = a7.lat.values[o], a7.lon.values[o]
def uv(la, lo): p, l = np.radians(la), np.radians(lo); return np.c_[np.cos(p) * np.cos(l), np.cos(p) * np.sin(l), np.sin(p)]
def gc_nm(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2); dl = np.radians(lo2 - lo1); a = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a)) / NM_KM
TREE = cKDTree(uv(LA7, LO7)); S7 = np.r_[0, np.cumsum(gc_nm(LA7[:-1], LO7[:-1], LA7[1:], LO7[1:]))]; S7 -= np.interp(-40.0, LA7, S7)
def arc_frame(la, lo):
    c, i = TREE.query(uv(la, lo)); d = 2 * np.arcsin(np.clip(c / 2, 0, 1)) * 6371.0 / NM_KM; return S7[i], np.sign(lo - np.interp(la, LA7, LO7)) * d
GD = 0.025; gxe = np.arange(84.0, 108.0 + 1e-9, GD); gye = np.arange(-45.0, -20.0 + 1e-9, GD); gxc = 0.5 * (gxe[1:] + gxe[:-1]); gyc = 0.5 * (gye[1:] + gye[:-1])
GX, GY = np.meshgrid(gxc, gyc); GS, GDIST = [a.reshape(GX.shape) for a in arc_frame(GY.ravel(), GX.ravel())]
CELL_KM2 = (GD * 60) ** 2 * np.cos(np.radians(gyc))[:, None] * np.ones((1, len(gxc))) * NM_KM ** 2; CELL_NM2 = CELL_KM2 / NM_KM ** 2
SB = np.arange(-350, 1551, 5.0); DB = np.arange(-200, 200.01, 2.0); FR = arc_frame(lat_n, lon_n)
def density(w):
    s, d = FR; h, _, _ = np.histogram2d(d, s, bins=[DB, SB], weights=w); h = gaussian_filter(h, (3.0 / 2.0, 12.0 / 5.0)) / 10.0
    v = map_coordinates(h, [((GDIST - DB[0]) / 2.0 - 0.5).ravel(), ((GS - SB[0]) / 5.0 - 0.5).ravel()], order=1, mode="constant", cval=0.0).reshape(GX.shape); p = v * CELL_NM2; return p / p.sum()
def level(p, sh): s = np.sort(p.ravel())[::-1]; c = np.cumsum(s); return s[min(np.searchsorted(c, sh), len(s) - 1)]
MIN_KM2 = 1000.0
def kept(p, sh):
    mk = p >= level(p, sh); lab, n = ndlabel(mk, structure=np.ones((3, 3)))
    if n == 0: return mk, 0.0
    ar = np.array([CELL_KM2[lab == i].sum() for i in range(1, n + 1)]); k = np.isin(lab, 1 + np.flatnonzero(ar >= MIN_KM2)); return k, float(p[mk & ~k].sum())
def area(p, sh): return float(CELL_KM2[p >= level(p, sh)].sum())
def kish(w): return float(1 / np.sum(w ** 2))
def wmedian(w): oo = np.argsort(lat); return float(np.interp(0.5, np.cumsum(w[oo]), lat[oo]))
def merc(la): return np.degrees(np.arcsinh(np.tan(np.radians(la))))
YC = merc(gyc)

DENS_PRE = {k: density(w) for k, w in PRE.items()}
DENS_RES = {k: density(w) for k, w in RES.items()}

# ------------------------------------------------------------------ summary and validation
TXT_D = {"D7": "both 00:19 burst timing offsets (BTO) only, no burst frequency offset (BFO) data", "D8": "both 00:19 BTOs and the R600 BFO (00:19:29) as observed, no Holland bias, no second BFO", "D10": "both 00:19 BTOs and both BFOs, with the Holland transient bias added"}
LAB_D = {"D7": "BTO only", "D8": "BTO and R600 BFO as observed", "D10": "Holland bias on both"}
LAB_E = {"core": "satellite and flight data only", "drift": "satellite and flight data with drift model"}
rows = []
for (D, ev), wpre in PRE.items():
    row_pre = dict(treatment=D, evidence=ev, stage="before searches", detection="none", kish_ess=round(kish(wpre)), median_S=round(wmedian(wpre), 2), mean_S=round(float((wpre * lat).sum()), 2),
                   north_of_33S=round(float(wpre[lat < 33].sum()), 4), area50_km2=round(area(DENS_PRE[(D, ev)], .5)), area90_km2=round(area(DENS_PRE[(D, ev)], .9)), area99_km2=round(area(DENS_PRE[(D, ev)], .99)))
    rows.append(row_pre)
    for pdk in PF:
        wr = RES[(D, ev, pdk)]; pr = DENS_RES[(D, ev, pdk)]
        Zs = float((wpre * PF[pdk]).sum()); sf_b = float((wpre * SF[pdk]).sum()); sf_a = float((wr * SF[pdk]).sum())
        rows.append(dict(treatment=D, evidence=ev, stage="after searches", detection=pdk, kish_ess=round(kish(wr)), median_S=round(wmedian(wr), 2), mean_S=round(float((wr * lat).sum()), 2),
                         north_of_33S=round(float(wr[lat < 33].sum()), 4), area50_km2=round(area(pr, .5)), area90_km2=round(area(pr, .9)), area99_km2=round(area(pr, .99)),
                         probability_search_misses=round(Zs, 4), searched_share_before=round(sf_b, 4), searched_share_after=round(sf_a, 4),
                         share_before_on_phase2=round(float(wpre[c01["p2"] > 0].sum()), 4), share_before_on_oi2018=round(float(wpre[c01["oi2018"] > 0].sum()), 4),
                         share_before_on_oi2025=round(float(wpre[c01["oi2025"] > 0].sum()), 4), share_before_on_bluefin=round(float(wpre[c01["bf"] > 0].sum()), 4),
                         removed_mass_99=round(kept(pr, .99)[1], 5)))
SUM = pd.DataFrame(rows); SUM.to_csv(OUT / "searched-residual-summary.csv", index=False)

print(SUM.to_string())

# ------------------------------------------------------------------ searched-area layers (hatching)
def clean_mask(a, thr=0.0, close=3, min_hole=200, min_obj=30):
    mk = a > thr
    if close > 1: mk = binary_closing(mk, structure=np.ones((close, close)))
    lab, n = ndlabel(mk); sz = np.bincount(lab.ravel()); keep = sz >= min_obj; keep[0] = False; mk = keep[lab]
    inv = ~mk; lab, n = ndlabel(inv); sz = np.bincount(lab.ravel()); small = sz < min_hole; small[0] = False; mk = mk | small[lab]
    return mk
def mask_path(mk, s, w, st):
    r, c = mk.shape; pad = np.zeros((r + 2, c + 2)); pad[1:-1, 1:-1] = mk
    lon = w + (np.arange(-1, c + 1) + 0.5) * st; la = s + (np.arange(-1, r + 1) + 0.5) * st
    cg = contourpy.contour_generator(lon, merc(la), pad, fill_type=contourpy.FillType.OuterCode)
    pts, codes = cg.filled(0.5, 1.5)
    return MPath(np.concatenate(pts), np.concatenate(codes))
LAYERS = {}
for k in ("p2", "bf", "oi2018", "oi2025"):
    a, g = COV[k]; LAYERS[k] = mask_path(clean_mask(a, close=(1 if k == "bf" else 3)), g[0], g[1], g[2])
gj = json.load(open(WORK / "oi.geojson"))
def poly_path(feat):
    pts, codes = [], []
    for poly in feat["geometry"]["coordinates"]:
        for ring in poly:
            xy = np.array(ring); xy = np.c_[xy[:, 0], merc(xy[:, 1])]
            pts.append(xy); codes.append(np.r_[MPath.MOVETO, np.full(len(xy) - 2, MPath.LINETO), MPath.CLOSEPOLY])
    return MPath(np.concatenate(pts), np.concatenate(codes))
PLANNED = poly_path([f for f in gj["features"] if f["properties"]["id"] == "OI2025_inferred_next_area"][0])

J.jon_style(); mpl.rcParams["hatch.linewidth"] = 0.25
