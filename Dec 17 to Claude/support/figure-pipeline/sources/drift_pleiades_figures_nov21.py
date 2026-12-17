"""Drift results figure (stacked latitude panels + impact map with searched areas) and Pleiades hypothesis close-up, 20 Nov 2026.
Inputs : node log-likelihood CSV (tag, case, model, node, lat, lon, part, ln_l), case names for finds-only / populated / all coasts,
         final end-of-flight hand-off (Davey model + fuel), 7th arc table, searched-areas fields (spatial-fields-v2),
         OI 2025-26 inferred geojson, Pleiades joint surface (rho 0.25, product-relative GlobCurrent windage), GA object clusters, COSMO contacts.
Usage  : python drift_pleiades_figures_nov20.py <config.json> <outdir>
"""
import sys, os, json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, label as ndlabel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import jon_helper as J
CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
MM = 1/25.4; WID = 127*MM; NM_KM = 1.852
CN = CFG["cases"]                                        # {"finds": name, "pop": name, "all": name}
NITEMS = CFG["n_items"]
KEYS = tuple(k for k in ("finds", "pop", "all") if k in CN); KEYS_DRAW = tuple(k for k in ("pop", "all", "finds") if k in CN)
def MXT(mx): return (f"{mx['finds']:g}, {mx['pop']:g} and {mx['all']:g} °S" if "all" in mx else f"{mx['finds']:g} and {mx['pop']:g} °S")
nl = pd.read_csv(CFG["node_csv"]); nl = nl[(nl.part == "full") & nl.case.isin(list(CN.values()))]
for k, v in CN.items(): assert (nl.case == v).sum() == 280, (k, v, (nl.case == v).sum())
z = dict(np.load(CFG["handoff"])); lat = -z["latitude_deg"].astype(float); lon = z["longitude_deg"].astype(float)
def xyz(la, lo):
    la = np.radians(la); lo = np.radians(lo); R = 6371.0
    return np.c_[R*np.cos(la)*np.cos(lo), R*np.cos(la)*np.sin(lo), R*np.sin(la)]
nodes = nl[nl.model == "globcurrent"][["node", "lat", "lon"]].drop_duplicates().sort_values("node").reset_index(drop=True); assert len(nodes) == 140
NT = cKDTree(xyz(nodes.lat.values, nodes.lon.values))
def node_ln(case, m): return nl[(nl.case == case) & (nl.model == m)].set_index("node").loc[nodes.node.values, "ln_l"].values
def idw_lnL(case, la_s, lo):
    dist, idx = NT.query(xyz(-la_s, lo), k=6); wi = 1/np.maximum(dist, 1.0)**2; wi /= wi.sum(1, keepdims=True)
    v = {m: (wi*node_ln(case, m)[idx]).sum(1) for m in ("globcurrent", "glorys12")}
    return np.logaddexp(v["globcurrent"], v["glorys12"]) - np.log(2), dist[:, 0]
LL = {k: idw_lnL(v, lat, lon)[0] for k, v in CN.items()}
def wnorm(code):
    lw = z["log_weight_"+code].astype(float); ok = np.isfinite(lw); w = np.zeros_like(lw); w[ok] = np.exp(lw[ok]-lw[ok].max()); return w/w.sum()
W = {D: wnorm(D) for D in ("D0", "D7")}
def reweight(w, ll): ok = np.isfinite(ll); x = w*np.exp(np.where(ok, ll-ll[ok].max(), -np.inf)); return x/x.sum()
def comb(D, k): return reweight(W[D], LL[k])
def kish(w): return float(1/np.sum(w**2))
def wmedian(w): o = np.argsort(lat); return float(np.interp(0.5, np.cumsum(w[o]), lat[o]))
# ---------------------------------------------------------------- latitude panels (as drift_results_figures_nov20.py)
a7 = pd.read_csv(CFG["arc7"]); o = np.argsort(a7.lat.values); LA7, LO7 = a7.lat.values[o], a7.lon.values[o]
GRID = np.arange(20.0, 40.5001, 0.05); DX = 0.05; PLOT = np.arange(18.0, 44.0001, DX)
_, near = idw_lnL(CN["finds"], GRID, np.interp(-GRID, LA7, LO7)); GC = GRID[near <= 75.0]; LNSIG = 0.75
def standalone(k, sig=0.5):
    ln = idw_lnL(CN[k], GC, np.interp(-GC, LA7, LO7))[0]; ln = gaussian_filter1d(ln, LNSIG/DX, mode="nearest")
    p = np.exp(ln-ln.max()); full = np.zeros_like(PLOT); i0 = int(np.argmin(np.abs(PLOT-GC[0]))); full[i0:i0+len(GC)] = p
    full = gaussian_filter1d(full, sig/DX, mode="constant"); return full/(full.sum()*DX)
SA = {k: standalone(k) for k in CN}
be = np.arange(20.0, 42.0+1e-9, 1.0); bc = 0.5*(be[1:]+be[:-1]); band = np.digitize(lat, be)-1; okb = (band >= 0) & (band < len(bc))
ess = np.array([(W["D0"][okb & (band == b)].sum()**2/np.sum(W["D0"][okb & (band == b)]**2)) if (okb & (band == b)).any() else 0 for b in range(len(bc))]); use = ess >= 200
mass = np.array([W["D0"][okb & (band == b)].sum() for b in range(len(bc))])
def prof(ll, w=W["D0"]):
    m = ll.max(); out = np.full(len(bc), np.nan)
    for b in range(len(bc)):
        s = okb & (band == b)
        if s.any() and w[s].sum() > 0: out[b] = m + np.log(np.sum(w[s]*np.exp(ll[s]-m))/w[s].sum())
    p = np.where(use, out, np.nan); return p - np.nanmax(p)
REL = {k: prof(LL[k]) for k in CN}
LATE = np.arange(18.0, 44.0+1e-9, 0.25); LATC = 0.5*(LATE[1:]+LATE[:-1])
def lat_density(w, sig=0.5):
    h, _ = np.histogram(lat, bins=LATE, weights=w); h = h/h.sum()/0.25; dd = gaussian_filter1d(h, sig/0.25, mode="constant"); return dd/(dd.sum()*0.25)
DENS = {"core": lat_density(W["D0"])}
# ---------------------------------------------------------------- map machinery (arc-aligned density, as final_combined_figures.py)
def uv(la, lo): p, l = np.radians(la), np.radians(lo); return np.c_[np.cos(p)*np.cos(l), np.cos(p)*np.sin(l), np.sin(p)]
def gc_nm(la1, lo1, la2, lo2):
    p1, p2 = np.radians(la1), np.radians(la2); dl = np.radians(lo2-lo1); a = np.sin((p2-p1)/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
    return 2*6371.0*np.arcsin(np.sqrt(a))/NM_KM
TREE = cKDTree(uv(LA7, LO7)); S7 = np.r_[0, np.cumsum(gc_nm(LA7[:-1], LO7[:-1], LA7[1:], LO7[1:]))]; S7 -= np.interp(-40.0, LA7, S7)
def arc_frame(la, lo):
    c, i = TREE.query(uv(la, lo)); dd = 2*np.arcsin(np.clip(c/2, 0, 1))*6371.0/NM_KM; return S7[i], np.sign(lo-np.interp(la, LA7, LO7))*dd
GD = 0.025; gxe = np.arange(84.0, 108.0+1e-9, GD); gye = np.arange(-45.0, -20.0+1e-9, GD); gxc = 0.5*(gxe[1:]+gxe[:-1]); gyc = 0.5*(gye[1:]+gye[:-1])
GX, GY = np.meshgrid(gxc, gyc); GS, GDIST = [x.reshape(GX.shape) for x in arc_frame(GY.ravel(), GX.ravel())]
CELL_KM2 = (GD*60)**2*np.cos(np.radians(gyc))[:, None]*np.ones((1, len(gxc)))*NM_KM**2; CELL_NM2 = CELL_KM2/NM_KM**2
SB = np.arange(-350, 1551, 5.0); DB = np.arange(-200, 200.01, 2.0); FR = arc_frame(z["latitude_deg"].astype(float), z["longitude_deg"].astype(float))
def density(w, sa=12.0, sx=3.0):
    s, dd = FR; h, _, _ = np.histogram2d(dd, s, bins=[DB, SB], weights=w); h = gaussian_filter(h, (sx/2.0, sa/5.0))/10.0
    v = map_coordinates(h, [((GDIST-DB[0])/2.0-0.5).ravel(), ((GS-SB[0])/5.0-0.5).ravel()], order=1, mode="constant", cval=0.0).reshape(GX.shape); p = v*CELL_NM2; return p/p.sum()
def level(p, sh): s = np.sort(p.ravel())[::-1]; c = np.cumsum(s); return s[min(np.searchsorted(c, sh), len(s)-1)]
def kept(p, sh, min_km2=1000.0):
    m = p >= level(p, sh); lab, n = ndlabel(m, structure=np.ones((3, 3)))
    if n == 0: return m, 0.0
    ar = np.array([CELL_KM2[lab == i].sum() for i in range(1, n+1)]); k = np.isin(lab, 1+np.flatnonzero(ar >= min_km2)); return k, float(p[m & ~k].sum())
def area(p, sh): return float(CELL_KM2[p >= level(p, sh)].sum())
def merc(la): return np.degrees(np.arcsinh(np.tan(np.radians(la))))
YC = merc(gyc)
# ---------------------------------------------------------------- searched areas
F = np.load(CFG["fields"]); ny, nx = F["p2"].shape; s0, w0, stp = float(F["south"]), float(F["west"]), float(F["step"])
FLAT = s0 + stp*(np.arange(ny)+0.5); FLON = w0 + stp*(np.arange(nx)+0.5)
from scipy.ndimage import binary_fill_holes
def clean(field, min_hole_km2=500.0, min_part_km2=200.0):
    m = gaussian_filter(field.astype(float), 2) >= 0.5; cell = (stp*111.2)**2*np.cos(np.radians(36.0))
    holes = binary_fill_holes(m) & ~m; lab, n = ndlabel(holes)
    if n: sz = np.bincount(lab.ravel())*cell; small = np.isin(lab, np.flatnonzero(sz < min_hole_km2)) & (lab > 0); m = m | small
    lab, n = ndlabel(m)
    if n: sz = np.bincount(lab.ravel())*cell; m = np.isin(lab, np.flatnonzero(sz >= min_part_km2)) & (lab > 0)
    return gaussian_filter(m.astype(float), 1.0)
P2 = clean(F["p2"]); OI18 = clean(F["oi2018"])
GEO = json.load(open(CFG["oi_geojson"])); POLY = {f["properties"]["id"]: np.array(f["geometry"]["coordinates"][0][0]) for f in GEO["features"]}
from matplotlib.path import Path as MPath
def sample_inside(poly): return MPath(poly).contains_points(np.c_[lon, -lat])
def field_at(Fv, la_s, lo):
    i = np.clip(((-la_s - s0)/stp).astype(int), 0, ny-1); j = np.clip(((lo - w0)/stp).astype(int), 0, nx-1)
    inside = (-la_s >= s0) & (-la_s < s0+ny*stp) & (lo >= w0) & (lo < w0+nx*stp); return np.where(inside, Fv[i, j], 0.0)
IN = {"p2": field_at(F["p2"], lat, lon) >= 0.5, "oi2018": field_at(F["oi2018"], lat, lon) >= 0.5,
      "oi2025": sample_inside(POLY["OI2025_inferred_searched_band"]), "next": sample_inside(POLY["OI2025_inferred_next_area"])}
IN["any_searched"] = IN["p2"] | IN["oi2018"] | IN["oi2025"]
SEARCH_STY = {"p2": dict(color="0.30", lw=0.45, ls="-"), "oi2018": dict(color="0.30", lw=0.45, ls=(0, (2.0, 1.2))),
              "oi2025": dict(color="black", lw=0.6, ls=(0, (5.0, 1.2, 1.0, 1.2))), "next": dict(color="black", lw=0.75, ls=(0, (0.8, 1.0)))}
SEARCH_LAB = {"p2": "Seabed searched, ATSB Phase 2 (2014-2017)", "oi2018": "Seabed searched, Ocean Infinity 2018",
              "oi2025": "Seabed searched, Ocean Infinity 2025-26 (inferred)", "next": "Next Ocean Infinity area (inferred, not searched)"}
def draw_search(ax, which=("p2", "oi2018", "oi2025", "next")):
    if "p2" in which: ax.contour(FLON, merc(FLAT), P2, levels=[0.5], colors=[SEARCH_STY["p2"]["color"]], linewidths=SEARCH_STY["p2"]["lw"], linestyles=["solid"], zorder=6)
    if "oi2018" in which:
        cs = ax.contour(FLON, merc(FLAT), OI18, levels=[0.5], colors=[SEARCH_STY["oi2018"]["color"]], linewidths=SEARCH_STY["oi2018"]["lw"], zorder=6)
        cs.set_linestyle([SEARCH_STY["oi2018"]["ls"]])
    for k, pid in (("oi2025", "OI2025_inferred_searched_band"), ("next", "OI2025_inferred_next_area")):
        if k in which: p = POLY[pid]; ax.plot(p[:, 0], merc(p[:, 1]), zorder=7, **SEARCH_STY[k])
def search_handles(which=("p2", "oi2018", "oi2025", "next")): return [Line2D([], [], label=SEARCH_LAB[k], **SEARCH_STY[k]) for k in which]
def graticule(ax, xl, yl, minor=0.5, major=2.0):
    for x in np.arange(np.ceil(xl[0]/minor)*minor, xl[1]+1e-9, minor):
        mj = abs(x/major-round(x/major)) < 1e-6; ax.axvline(x, color="0.62" if mj else "0.86", lw=0.35 if mj else 0.2, zorder=0)
    for y in np.arange(np.ceil(yl[0]/minor)*minor, yl[1]+1e-9, minor):
        mj = abs(y/major-round(y/major)) < 1e-6; ax.axhline(merc(y), color="0.62" if mj else "0.86", lw=0.35 if mj else 0.2, zorder=0)
SHADES = ((0.99, "#e2e2e2", 0.3), (0.90, "#b4b4b4", 0.45), (0.50, "#787878", 0.6))
def draw_regions(ax, pk):
    for sh, col, lw in SHADES:
        k, _ = kept(pk, sh); d2 = np.where(k, pk, 0.0); lev = level(pk, sh)
        ax.contourf(gxc, YC, d2, levels=[lev, pk.max()*1.01], colors=[col], zorder=1)
        ax.contour(gxc, YC, d2, levels=[lev], colors=["#333333"], linewidths=lw, zorder=2)
def draw_ref90(ax, pc):
    k90, _ = kept(pc, 0.90); ax.contour(gxc, YC, np.where(k90, pc, 0.0), levels=[level(pc, 0.90)], colors=["black"], linewidths=0.8, linestyles=[(0, (4, 2))], zorder=4)
def map_axes(ax, xl, yl, xstep, ystep, minor):
    graticule(ax, xl, yl, minor=minor, major=min(xstep, ystep))
    ax.plot(LO7, merc(LA7), color="black", lw=0.9, zorder=5)
    xt = np.arange(np.ceil(xl[0]/xstep)*xstep, xl[1]+1e-9, xstep); yt = np.arange(np.ceil(yl[0]/ystep)*ystep, yl[1]+1e-9, ystep)
    ax.set_xticks(xt); ax.set_xticklabels([f"{x:g}°E" for x in xt]); ax.set_yticks(merc(yt)); ax.set_yticklabels([f"{-y:g}°S" for y in yt])
    ax.set_xlim(xl); ax.set_ylim(merc(yl[0]), merc(yl[1])); ax.set_aspect(1); ax.tick_params(length=2.5, width=0.5, pad=1.5)
    for sp in ("top", "right"): ax.spines[sp].set_visible(True); ax.spines[sp].set_linewidth(0.6)
def region_handles(lab_regions, lab_ref):
    h = [Patch(facecolor=c_, edgecolor="#333333", lw=0.5, label=f"{int(round(p*100))} % region, {lab_regions}") for p, c_, _ in SHADES[::-1]]
    return h + [Line2D([], [], color="black", lw=0.8, ls=(0, (4, 2)), label=lab_ref), Line2D([], [], color="black", lw=0.9, label="7th arc at sea level")]
# ---------------------------------------------------------------- products
MAPK = CFG.get("map_case", "pop")
PC7 = density(W["D7"]); WK7 = comb("D7", MAPK); PK7 = density(WK7)
J0 = CFG["pleiades_surface"]; mt = {}
for line in open(J0+".toml"):
    k_, v_ = line.split(" = ", 1); mt[k_] = v_.strip()
nlat_, nlon_ = int(mt["nlat"]), int(mt["nlon"]); lon0, lat0, st = float(mt["lon0"]), float(mt["lat0"]), float(mt["step_deg"])
JS = np.fromfile(J0+".f32", "<f4").reshape(2, nlat_, nlon_).astype(float)
ii = np.floor((-lat-(lat0-st/2))/st).astype(int); jj = np.floor((lon-(lon0-st/2))/st).astype(int)
okg = (ii >= 0) & (ii < nlat_) & (jj >= 0) & (jj < nlon_); ic, jc = np.clip(ii, 0, nlat_-1), np.clip(jj, 0, nlon_-1)
sH = np.stack([JS[0, ic, jc], JS[1, ic, jc]]); sH = np.where(np.isfinite(sH) & okg[None, :], sH, -np.inf)
LH = np.logaddexp(sH[0], sH[1]) - np.log(2)
PD = CFG.get("pleiades_core", "D0"); PKD = CFG.get("pleiades_drift_case", "finds")
W_noH = comb(PD, PKD); W_H = reweight(W_noH, LH); W_Honly = reweight(W[PD], LH)
P_noH = density(W_noH); P_H = density(W_H)
rows = []
def summ(name, w, p):
    r = dict(case=name, kish_ess=int(round(kish(w))), mean_lat_S=round(float((w*lat).sum()), 2), mean_lon_E=round(float((w*lon).sum()), 2), median_lat_S=round(wmedian(w), 2),
             area50_km2=round(area(p, .5)), area90_km2=round(area(p, .9)), area99_km2=round(area(p, .99)))
    for k in ("p2", "oi2018", "oi2025", "any_searched", "next"): r[f"prob_in_{k}"] = round(float(w[IN[k]].sum()), 4)
    rows.append(r)
summ(f"D7 satellite and flight only", W["D7"], PC7); summ(f"D7 + drift {NITEMS} items ({MAPK})", WK7, PK7)
summ(f"{PD} satellite and flight + drift {NITEMS} items ({PKD})", W_noH, P_noH); summ(f"{PD} + drift {NITEMS} items ({PKD}) + Pleiades hypothesis", W_H, P_H)
summ(f"{PD} + Pleiades hypothesis (no drift)", W_Honly, density(W_Honly))
SUM = pd.DataFrame(rows); SUM.to_csv(f"{OUT}/{CFG['tag']}-map-summary.csv", index=False); print(SUM.T.to_string())
LSUM = []
for k in CN:
    p = SA[k]; cdf = np.cumsum(p)*DX; r = REL[k]; i = int(np.nanargmax(r)); wc = comb("D0", k)
    LSUM.append(dict(case=k, name=CN[k], drift_alone_peak_S=round(float(PLOT[np.argmax(p)]), 2), drift_alone_median_S=round(float(np.interp(0.5, cdf, PLOT)), 2),
                     profile_max_band_S=float(bc[i]), profile_support=f"{bc[(r >= -1.92) & use].max():g} to {bc[(r >= -1.92) & use].min():g}",
                     rel_lnL_36_5=round(float(r[bc == 36.5][0]), 2), rel_lnL_39_5=round(float(r[bc == 39.5][0]), 2),
                     core_mean_rel_lnL=round(float(np.log(np.sum(mass[use]*np.exp(r[use]))/mass[use].sum())), 2),
                     combined_D0_median_S=round(wmedian(wc), 2), combined_D0_mean_S=round(float((wc*lat).sum()), 2), combined_D0_kish=int(round(kish(wc)))))
LSUM = pd.DataFrame(LSUM); LSUM.to_csv(f"{OUT}/{CFG['tag']}-latitude-summary.csv", index=False); print(LSUM.T.to_string())
# ---------------------------------------------------------------- styles
J.jon_style()
STY = {"finds": dict(ls="-", lw=1.3), "pop": dict(ls=(0, (4.5, 2.0)), lw=1.1), "all": dict(ls=(0, (1.0, 1.4)), lw=1.3)}
LAB = {"finds": "Drift model standalone (two ocean models)", "pop": "Two ocean models and no finds on populated Australian coasts",
       "all": "Two ocean models and no finds on all Australian coasts"}
CORE_FC, CORE_EC = "0.86", "0.50"
def axmm(fig, l, b, w, h): W_, H_ = fig.get_size_inches()/MM; return fig.add_axes([l/W_, b/H_, w/W_, h/H_])
def lat_axis(ax, xlabel=True):
    ax.set_xlim(41.0, 22.0); ax.set_xticks(np.arange(40, 21, -4)); ax.tick_params(length=2.5, pad=1.5)
    if xlabel: ax.set_xlabel("Latitude on the 7th arc (°S)", labelpad=2)
    else: ax.tick_params(labelbottom=False)

MK = {"finds": dict(marker="o", mfc="black", ms=3.6), "pop": dict(marker="o", mfc="white", ms=5.6), "all": dict(marker="s", mfc="white", ms=4.6)}
def panel_b(b, fig, ylab_right=True, two_line=False, shade=True, label_fs=6.5):
    """Log-likelihood lines on b; satellite and flight density on a right-hand axis scaled so its peak sits at the height of the maxima; peak labels."""
    for k in KEYS: b.plot(bc, REL[k], color="black", zorder=3, **STY[k])
    mx = {k: float(bc[int(np.nanargmax(REL[k]))]) for k in KEYS}
    for k in KEYS_DRAW:
        b.plot(mx[k], 0.0, ls="none", mec="black", mew=0.7, zorder=6+(k == "finds"), clip_on=False, **MK[k])
    lo_ = np.floor(min(np.nanmin(REL[k]) for k in KEYS)/2)*2; ymin, ymax = lo_-0.5, -lo_*0.16
    b.set_ylim(ymin, ymax); b.set_yticks(np.arange(0, lo_-0.1, -4 if lo_ < -9 else -2)); b.set_ylabel("Log-likelihood\nrelative to maximum" if two_line else "Log-likelihood relative to maximum", labelpad=2)
    if shade:
        b2 = b.twinx(); b.set_zorder(b2.get_zorder()+1); b.patch.set_visible(False)
        pk = float(DENS["core"].max()); frac0 = (0-ymin)/(ymax-ymin); top = pk/frac0
        b2.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0); b2.set_ylim(0, top)
        step = 0.1 if top > 0.25 else 0.05; b2.set_yticks(np.arange(0, top+1e-9, step)); b2.spines["right"].set_visible(True); b2.spines["right"].set_linewidth(0.6)
        b2.tick_params(length=2.5, pad=1.5)
    if shade and ylab_right: b2.set_ylabel("Density (per degree)", labelpad=1.5, rotation=270, va="bottom")
    # peak labels: one per distinct latitude, grey 6.5 pt, same height; a second row only where labels would overlap
    peaks = sorted(set([round(v, 1) for v in mx.values()] + ([round(float(LATC[np.argmax(DENS["core"])]), 1)] if shade else [])), reverse=True)
    W_ = b.get_window_extent().width; x0, x1 = b.get_xlim(); mm_per_deg = (W_/fig.dpi*25.4)/abs(x1-x0)
    ytxt = [0.30*(ymax), 0.72*(ymax), 1.14*(ymax)]; lastx = [None]*len(ytxt)
    for p in peaks:                                            # first row whose previous label is at least 8.5 mm away
        row = next((r for r in range(len(ytxt)) if lastx[r] is None or abs(lastx[r]-p)*mm_per_deg >= 8.5), len(ytxt)-1)
        b.text(p, ytxt[row], f"{p:.1f} °S", ha="center", va="bottom", fontsize=label_fs, color="0.40", zorder=8, clip_on=False)
        lastx[row] = p
    return mx
def figC():
    xl, yl = (86.0, 102.0), (-41.0, -23.0); yr = merc(yl[1])-merc(yl[0]); aw = 60.0; ah = aw*yr/(xl[1]-xl[0])
    KEY = 42.0; Hmm = KEY + ah + 6.0; fig = plt.figure(figsize=(WID, Hmm*MM)); B = KEY
    hb = (ah - 9.0)/2.0
    b = axmm(fig, 14.0, B, 32.0, hb); a = axmm(fig, 14.0, B + hb + 9.0, 32.0, hb)
    a.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    for k in KEYS: a.plot(PLOT, SA[k], color="black", zorder=3, **STY[k])
    ytop = max(0.30, np.ceil(max(np.nanmax(SA[k]) for k in KEYS)*10*1.05)/10); a.set_ylim(0, ytop); a.set_yticks(np.arange(0, ytop+1e-9, 0.1)); a.set_ylabel("Probability density\n(per degree)", labelpad=2); lat_axis(a, xlabel=False)
    J.letter(a, "(a)", dx=-0.36, dy=1.02)
    mx = panel_b(b, fig, two_line=True); lat_axis(b)
    J.letter(b, "(b)", dx=-0.36, dy=1.02)
    c = axmm(fig, 127.0 - aw - 2.0, B, aw, ah)
    draw_regions(c, PK7); draw_ref90(c, PC7); draw_search(c); map_axes(c, xl, yl, 4.0, 2.0, 1.0)
    J.letter(c, "(c)", dx=-0.20, dy=1.005)
    h1 = [Patch(facecolor=CORE_FC, edgecolor=CORE_EC, lw=0.5, label="Satellite and flight data only")] + [Line2D([], [], color="black", label=LAB[k], mec="black", mew=0.7, **{**STY[k], **MK[k]}) for k in KEYS]
    h2 = region_handles("satellite, flight and drift data", "90 % region, satellite and flight data only") + search_handles()
    blank = Line2D([], [], color="none", label=" ")
    left = h1 + [blank]*(len(h2)-len(h1)) if len(h2) > len(h1) else h1
    fig.legend(handles=left + h2, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.3, handlelength=2.6, columnspacing=1.0, labelspacing=0.22)
    return fig, mx
def figP():
    xl, yl = (88.0, 96.0), (-38.0, -32.0); yr = merc(yl[1])-merc(yl[0]); aw = 112.0; ah = aw*yr/(xl[1]-xl[0])
    KEY = 24.0; Hmm = KEY + ah + 4.0; fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 11.0, KEY, aw, ah)
    draw_regions(ax, P_H); draw_ref90(ax, P_noH); draw_search(ax); map_axes(ax, xl, yl, 1.0, 1.0, 0.25)
    tg = pd.read_csv(CFG["targets"]); tg = tg[tg.arm == "rating5"]
    ax.plot(tg.lon, merc(tg.lat), ls="none", marker="x", ms=4.0, mew=0.9, color="black", zorder=9)
    cc = pd.read_csv(CFG["cosmo"]); ax.plot(cc.longitude, merc(cc.latitude), ls="none", marker="o", ms=4.0, mfc="white", mec="black", mew=0.8, zorder=9)
    h = region_handles("satellite, flight and drift data, with the Pléiades hypothesis", "90 % region without the Pléiades hypothesis")
    h += search_handles() + [Line2D([], [], ls="none", marker="x", ms=4.0, mew=0.9, color="black", label="Pléiades object clusters (rating 5), 23 March 2014"),
                             Line2D([], [], ls="none", marker="o", ms=4.0, mfc="white", mec="black", mew=0.8, label="COSMO-SkyMed radar contacts, 21 March 2014")]
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.3, handlelength=2.6, columnspacing=1.0, labelspacing=0.22)
    return fig
def figD():
    xlc, ylc = (86.0, 102.0), (-41.0, -23.0); xld, yld = (88.0, 96.0), (-38.0, -32.0); aw = 60.0
    ahc = aw*(merc(ylc[1])-merc(ylc[0]))/(xlc[1]-xlc[0]); ahd = aw*(merc(yld[1])-merc(yld[0]))/(xld[1]-xld[0]); G = 9.0
    KEY = 36.0; R = ahc + G + ahd; Hmm = KEY + R + 6.0; fig = plt.figure(figsize=(WID, Hmm*MM)); B = KEY
    hb = (R - G)/2.0; xl0 = 13.0; lw_ = 33.0
    b = axmm(fig, xl0, B, lw_, hb); a = axmm(fig, xl0, B + hb + G, lw_, hb)
    a.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    for k in KEYS: a.plot(PLOT, SA[k], color="black", zorder=3, **STY[k])
    ytop = max(0.30, np.ceil(max(np.nanmax(SA[k]) for k in KEYS)*10*1.05)/10)
    a.set_ylim(0, ytop); a.set_yticks(np.arange(0, ytop+1e-9, 0.1)); a.set_ylabel("Probability density (per degree)", labelpad=2); lat_axis(a, xlabel=False)
    J.letter(a, "(a)", dx=-0.27, dy=1.01)
    mx = panel_b(b, fig); lat_axis(b)
    J.letter(b, "(b)", dx=-0.27, dy=1.01)
    x0 = 127.0 - aw - 4.0
    c = axmm(fig, x0, B + ahd + G, aw, ahc)
    draw_regions(c, PK7); draw_ref90(c, PC7); draw_search(c); map_axes(c, xlc, ylc, 4.0, 2.0, 1.0)
    J.letter(c, "(c)", dx=-0.19, dy=1.005)
    d = axmm(fig, x0, B, aw, ahd)
    draw_regions(d, P_H); draw_ref90(d, P_noH); draw_search(d); map_axes(d, xld, yld, 2.0, 1.0, 0.5)
    tg = pd.read_csv(CFG["targets"]); tg = tg[tg.arm == "rating5"]
    d.plot(tg.lon, merc(tg.lat), ls="none", marker="x", ms=3.5, mew=0.8, color="black", zorder=9)
    cc = pd.read_csv(CFG["cosmo"]); d.plot(cc.longitude, merc(cc.latitude), ls="none", marker="o", ms=3.5, mfc="white", mec="black", mew=0.7, zorder=9)
    J.letter(d, "(d)", dx=-0.19, dy=1.01)
    h1 = [Patch(facecolor=CORE_FC, edgecolor=CORE_EC, lw=0.5, label="Satellite and flight data only")] + [Line2D([], [], color="black", label=LAB[k], mec="black", mew=0.7, **{**STY[k], **MK[k]}) for k in KEYS]
    h1 += [Line2D([], [], ls="none", marker="x", ms=3.5, mew=0.8, color="black", label="Pléiades object clusters (rating 5), 23 March 2014"),
           Line2D([], [], ls="none", marker="o", ms=3.5, mfc="white", mec="black", mew=0.7, label="COSMO-SkyMed radar contacts, 21 March 2014"),
           Line2D([], [], color="black", lw=0.9, label="7th arc at sea level")]
    h2 = [Patch(facecolor=c_, edgecolor="#333333", lw=0.5, label=f"{int(round(p*100))} % region") for p, c_, _ in SHADES[::-1]]
    h2 += [Line2D([], [], color="black", lw=0.8, ls=(0, (4, 2)), label="90 % region before the added evidence")] + search_handles()
    blank = Line2D([], [], color="none", label=" ")
    n = max(len(h1), len(h2)); h1 += [blank]*(n-len(h1)); h2 += [blank]*(n-len(h2))
    fig.legend(handles=h1 + h2, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.3, handlelength=2.6, columnspacing=1.0, labelspacing=0.22)
    return fig, mx
def line_key():
    h = [Patch(facecolor=CORE_FC, edgecolor=CORE_EC, lw=0.5, label="Satellite and flight data only")]
    return h + [Line2D([], [], color="black", label=LAB[k], mec="black", mew=0.7, **{**STY[k], **MK[k]}) for k in KEYS]
def draw_a(a, ytop=None):
    a.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    for k in KEYS: a.plot(PLOT, SA[k], color="black", zorder=3, **STY[k])
    if ytop is None: ytop = max(0.30, np.ceil(max(np.nanmax(SA[k]) for k in KEYS)*10*1.05)/10)
    a.set_ylim(0, ytop); a.set_yticks(np.arange(0, ytop+1e-9, 0.1)); a.set_ylabel("Probability density (per degree)", labelpad=2)
    return ytop
def figLines():
    Hmm = 76.0; fig = plt.figure(figsize=(WID, Hmm*MM)); B = 24.0; H = 46.0
    a = axmm(fig, 12.0, B, 47.0, H); b = axmm(fig, 75.0, B, 40.0, H)
    draw_a(a); lat_axis(a); J.letter(a, "(a)", dx=-0.22, dy=1.02)
    mx = panel_b(b, fig, two_line=False); lat_axis(b); J.letter(b, "(b)", dx=-0.30, dy=1.02)
    fig.legend(handles=line_key(), loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.5, handlelength=2.6, columnspacing=1.2, labelspacing=0.25)
    return fig, mx
def figMaps():
    xlc, ylc = (86.0, 102.0), (-41.0, -23.0); xld, yld = (88.0, 96.0), (-38.0, -32.0); aw = 50.0
    ahc = aw*(merc(ylc[1])-merc(ylc[0]))/(xlc[1]-xlc[0]); ahd = aw*(merc(yld[1])-merc(yld[0]))/(xld[1]-xld[0])
    KEY = 31.0; Hmm = KEY + ahc + 5.0; fig = plt.figure(figsize=(WID, Hmm*MM)); top = KEY + ahc
    c = axmm(fig, 11.0, KEY, aw, ahc); draw_regions(c, PK7); draw_ref90(c, PC7); draw_search(c); map_axes(c, xlc, ylc, 4.0, 2.0, 1.0)
    J.letter(c, "(a)", dx=-0.20, dy=1.005)
    d = axmm(fig, 11.0 + aw + 11.0, top - ahd, aw, ahd); draw_regions(d, P_H); draw_ref90(d, P_noH); draw_search(d); map_axes(d, xld, yld, 2.0, 1.0, 0.5)
    tg = pd.read_csv(CFG["targets"]); tg = tg[tg.arm == "rating5"]
    d.plot(tg.lon, merc(tg.lat), ls="none", marker="x", ms=3.5, mew=0.8, color="black", zorder=9)
    cc_ = pd.read_csv(CFG["cosmo"]); d.plot(cc_.longitude, merc(cc_.latitude), ls="none", marker="o", ms=3.5, mfc="white", mec="black", mew=0.7, zorder=9)
    J.letter(d, "(b)", dx=-0.20, dy=1.01)
    h1 = [Patch(facecolor=c_, edgecolor="#333333", lw=0.5, label=f"{int(round(p*100))} % region") for p, c_, _ in SHADES[::-1]]
    h1 += [Line2D([], [], color="black", lw=0.8, ls=(0, (4, 2)), label="90 % region before the added evidence"), Line2D([], [], color="black", lw=0.9, label="7th arc at sea level"),
           Line2D([], [], ls="none", marker="x", ms=3.5, mew=0.8, color="black", label="Pléiades object clusters (rating 5), 23 March 2014"),
           Line2D([], [], ls="none", marker="o", ms=3.5, mfc="white", mec="black", mew=0.7, label="COSMO-SkyMed radar contacts, 21 March 2014")]
    h2 = search_handles(); blank = Line2D([], [], color="none", label=" "); h2 += [blank]*(len(h1)-len(h2))
    fig.legend(handles=h1 + h2, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.3, handlelength=2.4, columnspacing=1.0, labelspacing=0.25)
    return fig
def figInset():
    Hmm = 84.0; fig = plt.figure(figsize=(WID, Hmm*MM)); B = 22.0; H = 58.0
    a = axmm(fig, 13.0, B, 110.0, H)
    under = (PLOT <= 31.0)                                      # latitudes beneath the inset (inset spans about 31-21 S)
    mxu = max(np.nanmax(SA[k][under]) for k in KEYS); mxv = max(max(np.nanmax(SA[k]) for k in SA), float(DENS["core"].max()))
    ytop = np.ceil(max(mxv*1.05, mxu/0.50)*10)/10
    draw_a(a, ytop=ytop); a.set_xlim(41.0, 20.0); a.set_xticks(np.arange(40, 19, -2)); a.set_xlabel("Latitude on the 7th arc (°S)", labelpad=2); a.tick_params(length=2.5, pad=1.5)
    ins = axmm(fig, 13.0 + 110.0*0.55, B + H*0.54, 110.0*0.42, H*0.42); ins.patch.set_facecolor("white"); ins.patch.set_alpha(1.0); ins.set_zorder(5)
    for k in KEYS: ins.plot(bc, REL[k], color="black", zorder=3, **{**STY[k], "lw": STY[k]["lw"]*0.85})
    mx = {k: float(bc[int(np.nanargmax(REL[k]))]) for k in KEYS}
    for k in KEYS_DRAW: ins.plot(mx[k], 0.0, ls="none", mec="black", mew=0.6, zorder=6+(k == "finds"), clip_on=False, **{**MK[k], "ms": MK[k]["ms"]*0.8})
    lo_ = np.floor(min(np.nanmin(REL[k]) for k in KEYS)/2)*2; ins.set_ylim(lo_-0.5, -lo_*0.30)
    ins.set_yticks(np.arange(0, lo_-0.1, -4 if lo_ < -9 else -2)); ins.set_xlim(41.0, 22.0); ins.set_xticks(np.arange(40, 21, -4))
    ins.tick_params(labelsize=6, length=2, pad=1); ins.set_ylabel("Log-likelihood\nrelative to maximum", fontsize=6.5, labelpad=1); ins.set_xlabel("Latitude (°S)", fontsize=6.5, labelpad=1)
    last = None; row = 0
    for p in sorted(set(round(v, 1) for v in mx.values()), reverse=True):
        row = 1 if (last is not None and abs(last-p) < 3.0 and row == 0) else 0
        ins.text(p, -lo_*(0.03 if row == 0 else 0.17), f"{p:.1f} °S", ha="center", va="bottom", fontsize=6, color="0.40"); last = p
    J.letter(ins, "(b)", dx=-0.30, dy=1.0); J.letter(a, "(a)", dx=-0.09, dy=1.01)
    fig.legend(handles=line_key(), loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.5, handlelength=2.6, columnspacing=1.2, labelspacing=0.25)
    return fig, mx

if __name__ == "__main__":
    R = SUM.set_index("case"); L_ = LSUM.set_index("case"); fmt = lambda n: f"{int(round(n, -2)):,}"
    rD7, rK7, rN, rH = R.iloc[0], R.iloc[1], R.iloc[2], R.iloc[3]
    fC, mx = figC()
    AUS = ("Dashed lines add no finds on populated Australian coasts: detection on major city and inner regional coasts equal to the detection on the coasts where "
           "debris was found, outer regional coasts 0.3 of it, remote coasts zero. " + ("Dotted lines add no finds on all Australian coasts, all at the detection of the find coasts. " if "all" in CN else ""))
    DRIFT = CFG.get("drift_text") or (f"Drift model: final ocean drift run, all {NITEMS} scorable debris items, identity weights 1.0 (confirmed), 0.98 (almost certain), 0.9 (highly likely), 0.7 (likely) "
             "and 0.5 (all lower grades), mean delay to discovery 20 days, two ocean models (GlobCurrent and GLORYS12) at equal weight. ")
    SRCH = ("Search outlines: ATSB Phase 2 sonar coverage and Ocean Infinity 2018 coverage (the project's coverage fields, outline at half coverage); "
            "Ocean Infinity 2025-26 searched band and next area, both inferred from vessel tracks (community tracing, not official geometry). ")
    capC = ("(a) Probability density of the impact latitude on the 7th arc: satellite and flight data only (grey shading; Davey model with the fuel model, log-on event only) "
            "and drift model alone (lines; uniform prior along the 7th arc between 20.0 and 39.25 °S, log-likelihood smoothed over 0.75 degree). "
            "(b) Log-likelihood of the drift data against latitude on the 7th arc, relative to its maximum; mean of the likelihood over the satellite and flight impact samples in each band of "
            f"1 degree. Markers show the maxima ({MXT(mx)} for the solid, dashed{' and dotted' if 'all' in mx else ''} lines). Shading and right-hand axis: satellite and flight data, peak at {LATC[np.argmax(DENS['core'])]:.1f} °S; the right-hand axis (probability density per degree) is scaled so that this peak sits at the height of the maxima. "
            "(c) Impact position from the satellite and flight data with both 00:19 burst timing offsets and no burst frequency offsets, combined with the drift model and no finds on populated "
            f"Australian coasts (the dashed case). Shading shows the smallest regions that hold 50, 90 and 99 % of the probability; the 90 % region covers {fmt(rK7.area90_km2)} km² "
            f"({fmt(rD7.area90_km2)} km² for the satellite and flight data alone, dashed outline). " + SRCH + DRIFT + AUS +
            "This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final." + CFG.get("caution", ""))
    wkC = (f"Hand-off of 7 Nov 2026 (501,102 samples). (a), (b): treatment log-on only, Kish ESS {kish(W['D0']):,.0f}. (c): treatment both 00:19 BTOs, ESS {int(rD7.kish_ess):,} -> {int(rK7.kish_ess):,}; "
           f"median {rD7.median_lat_S} -> {rK7.median_lat_S} S; probability on searched seabed {rD7.prob_in_any_searched:.3f} -> {rK7.prob_in_any_searched:.3f}; in the next OI area {rD7.prob_in_next:.3f} -> {rK7.prob_in_next:.3f}. "
           f"Drift: final run, cases {', '.join(repr(v) for v in CN.values())}; " + CFG.get("drift_note", "unknown object types scored as an equal mixture of the exterior and interior wind-factor classes; Riake Aug 2018 (after the window) and the undated Riake cabin partition not scored. ") +
           "Search coverage fields: spatial-fields-v2 (20 Oct 2026), outline at 0.5 after 2-cell smoothing; "
           "holes under 500 km2 filled and fragments under 200 km2 dropped for the outline only; the fields end at 24.5 S and 103 E. Bluefin-21 (2014) lies north of the map. Not independently reviewed.")
    outs = J.save_jon(fC, f"{CFG['tag']}-stacked-latitude-and-map", capC, wkC, outdir=OUT); plt.close(fC)
    fP = figP()
    capP = ("Impact position of the aircraft under the Pléiades hypothesis: the objects imaged by Pléiades on 23 March 2014 (rating 5) and the four COSMO-SkyMed radar contacts of 21 March 2014 "
            "are assumed to be debris of the aircraft, and their positions are drifted back to the time of impact. Shading shows the smallest regions that hold 50, 90 and 99 % of the probability "
            f"from the satellite and flight data (Davey model with the fuel model, log-on event only), the drift model and the Pléiades hypothesis together; the 90 % region covers {fmt(rH.area90_km2)} km². "
            f"The dashed line encloses 90 % of the probability without the Pléiades hypothesis ({fmt(rN.area90_km2)} km²). Crosses: clusters of the rating-5 Pléiades objects (3 km). "
            "Circles: COSMO-SkyMed contacts. " + SRCH + DRIFT + "Australian non-finds are not included. "
            f"Of the probability under the hypothesis, {100*rH.prob_in_any_searched:.0f} % lies on searched seabed and {100*rH.prob_in_next:.0f} % in the next Ocean Infinity area. "
            "The result is conditional on the hypothesis and gives no probability that the hypothesis is true. This is the first score of the final drift run and is not the final result." + CFG.get("caution", ""))
    wkP = (f"Pléiades surface joint-surface-rho0.25-gcrel (transport-error correlation 0.25, GlobCurrent product-relative windage, both ocean models equal weight, COSMO pass marginalised), exact cell lookup "
           f"(0.05 deg) of the hand-off samples. ESS: {int(rN.kish_ess):,} without, {int(rH.kish_ess):,} with the hypothesis. Mean position {rH.mean_lat_S} S {rH.mean_lon_E} E (without {rN.mean_lat_S} S {rN.mean_lon_E} E). "
           f"Hypothesis without drift: mean {R.iloc[4].mean_lat_S} S {R.iloc[4].mean_lon_E} E, ESS {int(R.iloc[4].kish_ess):,}. Density smoothing 12 NM along, 3 NM across the arc, as the other impact maps. "
           f"Probability on Phase 2 {rH.prob_in_p2:.3f}, OI 2018 {rH.prob_in_oi2018:.3f}, OI 2025-26 band {rH.prob_in_oi2025:.3f}, next area {rH.prob_in_next:.3f}. No search non-detection applied. Not independently reviewed.")
    outs += J.save_jon(fP, f"{CFG['tag']}-pleiades-closeup", capP, wkP, outdir=OUT); plt.close(fP)
    fD, mxd = figD()
    capD = ("(a), (b) and (c) as in the figure of the latitude panels and impact map: "
            "(a) probability density of the impact latitude on the 7th arc, satellite and flight data only (grey shading; Davey model with the fuel model, log-on event only) and drift model alone (lines; "
            "uniform prior along the 7th arc between 20.0 and 39.25 °S, log-likelihood smoothed over 0.75 degree); "
            f"(b) log-likelihood of the drift data against latitude, relative to its maximum, mean over the satellite and flight impact samples in 1-degree bands; markers show the maxima ({MXT(mxd)}), and the shading (right-hand axis, probability density per degree) is the satellite and flight density, peak at {LATC[np.argmax(DENS['core'])]:.1f} °S, scaled to sit at the height of the maxima; "
            "(c) impact position from the satellite and flight data with both 00:19 burst timing offsets and no burst frequency offsets, combined with the drift model and no finds on populated Australian coasts "
            f"(90 % region {fmt(rK7.area90_km2)} km²; dashed: satellite and flight data alone, {fmt(rD7.area90_km2)} km²). "
            "(d) Impact position under the Pléiades hypothesis: the rating-5 Pléiades objects (crosses, clusters of 3 km) and the four COSMO-SkyMed contacts (circles) are assumed to be debris of the aircraft and are drifted back "
            "to the time of impact; satellite and flight data (log-on event only), drift model (finds only) and the hypothesis together "
            f"(90 % region {fmt(rH.area90_km2)} km²; dashed: without the hypothesis, {fmt(rN.area90_km2)} km²). "
            f"Under the hypothesis, {100*rH.prob_in_any_searched:.0f} % of the probability lies on searched seabed and {100*rH.prob_in_next:.0f} % in the next Ocean Infinity area. "
            "Shading in (c) and (d) shows the smallest regions that hold 50, 90 and 99 % of the probability. " + SRCH + DRIFT + AUS +
            "(d) is conditional on the hypothesis and gives no probability that it is true. This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final." + CFG.get("caution", ""))
    outs += J.save_jon(fD, f"{CFG['tag']}-latitude-map-and-pleiades", capD, wkC + " (d): " + wkP, outdir=OUT); plt.close(fD)
    fL, mxl = figLines()
    capL = ("(a) Probability density of the impact latitude on the 7th arc: satellite and flight data only (grey shading; Davey model with the fuel model, log-on event only) and drift model alone "
            "(lines; uniform prior along the 7th arc between 20.0 and 39.25 °S, log-likelihood smoothed over 0.75 degree). "
            f"(b) Log-likelihood of the drift data against latitude on the 7th arc, relative to its maximum; mean of the likelihood over the satellite and flight impact samples in 1-degree bands. Markers show the maxima ({MXT(mxl)}). "
            f"Shading and right-hand axis: satellite and flight density (peak {LATC[np.argmax(DENS['core'])]:.1f} °S), scaled so that its peak sits at the height of the maxima. " + DRIFT + AUS +
            "This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final." + CFG.get("caution", ""))
    outs += J.save_jon(fL, f"{CFG['tag']}-latitude-panels-side-by-side", capL, wkC.split(" (c):")[0] + " Not independently reviewed.", outdir=OUT); plt.close(fL)
    fM = figMaps()
    capM = ("(a) Impact position from the satellite and flight data with both 00:19 burst timing offsets and no burst frequency offsets, combined with the drift model and no finds on populated Australian coasts "
            f"(90 % region {fmt(rK7.area90_km2)} km²; dashed: satellite and flight data alone, {fmt(rD7.area90_km2)} km²). "
            "(b) Impact position under the Pléiades hypothesis: the rating-5 Pléiades objects (crosses, clusters of 3 km) and the four COSMO-SkyMed contacts (circles) are assumed to be debris of the aircraft and are drifted back "
            f"to the time of impact; satellite and flight data (log-on event only), drift model (finds only) and the hypothesis together (90 % region {fmt(rH.area90_km2)} km²; dashed: without the hypothesis, {fmt(rN.area90_km2)} km²). "
            f"Under the hypothesis, {100*rH.prob_in_any_searched:.0f} % of the probability lies on searched seabed and {100*rH.prob_in_next:.0f} % in the next Ocean Infinity area. "
            "Shading shows the smallest regions that hold 50, 90 and 99 % of the probability. " + SRCH + DRIFT +
            "Panel (b) is conditional on the hypothesis and gives no probability that it is true. This is the first score of the final drift run and is not the final result." + CFG.get("caution", ""))
    outs += J.save_jon(fM, f"{CFG['tag']}-maps-side-by-side", capM, "(a): " + wkC.split(" (c): ")[1] + " (b): " + wkP, outdir=OUT); plt.close(fM)
    fI, mxi = figInset()
    capI = ("(a) Probability density of the impact latitude on the 7th arc: satellite and flight data only (grey shading; Davey model with the fuel model, log-on event only) and drift model alone "
            "(lines; uniform prior along the 7th arc between 20.0 and 39.25 °S, log-likelihood smoothed over 0.75 degree). "
            f"(b) Inset: log-likelihood of the drift data against latitude on the 7th arc, relative to its maximum, in 1-degree bands, with the same line styles; markers and labels show the maxima ({MXT(mxi)}). " + DRIFT + AUS +
            "This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final." + CFG.get("caution", ""))
    outs += J.save_jon(fI, f"{CFG['tag']}-latitude-density-with-inset", capI, wkC.split(" (c):")[0] + " Not independently reviewed.", outdir=OUT); plt.close(fI)
    from PIL import Image
    for p in outs:
        if p.endswith(".png"): im = Image.open(p); print(p, J.greyscale_check(p), im.size, round(im.size[0]/600*25.4, 1), "mm")
