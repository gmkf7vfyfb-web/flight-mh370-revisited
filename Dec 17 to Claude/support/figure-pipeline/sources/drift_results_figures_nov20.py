"""Ocean drift results figures, 20 Nov 2026 (final drift run, first score of 15 Nov 2026; final end-of-flight hand-off of 7 Nov 2026).
Figure A (three panels, one key): (a) drift-alone density on the 7th arc; (b) log-likelihood by latitude with the satellite and flight
density shaded; (c) satellite and flight density combined with the drift model.
Figure B (two panels, one key): (a) as Figure A (a); (b) impact-position map, 00:19 BTO only (both timings, treatment D7), combined
with the drift model (two ocean models) and the populated-coast Australian non-finds term (relative detection 1.0).
Line styles are the same in every panel: solid = debris finds only; dashed = finds and no finds on populated Australian coasts
(ABS major city and inner regional 1.0, outer regional 0.3, remote 0); dotted = finds and no finds on any Australian coast (all 1.0).
Usage: python drift_results_figures_nov20.py <final-score-node-likelihoods.csv> <au-cases-d20.csv> <handoff.npz> <arc7.csv> <outdir>
"""
import sys, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, label as ndlabel
import jon_helper as J
NLCSV, AUCSV, NPZ, ARC7, OUT = sys.argv[1:6]; os.makedirs(OUT, exist_ok=True)
MM = 1/25.4; WID = 127*MM; NM_KM = 1.852
CN = {"finds": "headline: 20 items; graded weights", "pop": "headline with Australia ratio 1.0",
      "all": "headline with all Australian coasts at 1.0", "popstrict": "headline with populated Australian coasts only at 1.0"}
d = pd.read_csv(NLCSV); au = pd.read_csv(AUCSV)
# validation: the re-scored cases must reproduce the stored first score
for c in (CN["finds"], CN["pop"]):
    a = au[au.case == c].set_index(["model", "node"]).ln_l
    b = d[(d.tag == "d20") & (d.case == c) & (d.part == "full")].set_index(["model", "node"]).ln_l
    assert len(a) == 280 and float((a - b.loc[a.index]).abs().max()) < 1e-6, c
nl = pd.concat([d[(d.tag == "d20") & (d.part == "full") & d.case.isin([CN["finds"], CN["pop"]])],
                au[au.case.isin([CN["all"], CN["popstrict"]])]])
z = dict(np.load(NPZ)); lat = -z["latitude_deg"].astype(float); lon = z["longitude_deg"].astype(float)
def xyz(la, lo):
    la = np.radians(la); lo = np.radians(lo); R = 6371.0
    return np.c_[R*np.cos(la)*np.cos(lo), R*np.cos(la)*np.sin(lo), R*np.sin(la)]
nodes = nl[nl.model == "globcurrent"][["node", "lat", "lon"]].drop_duplicates().sort_values("node").reset_index(drop=True); assert len(nodes) == 140
NT = cKDTree(xyz(nodes.lat.values, nodes.lon.values))
def node_ln(case, m): return nl[(nl.case == case) & (nl.model == m)].set_index("node").loc[nodes.node.values, "ln_l"].values
def idw_lnL(case, la_s, lo):           # la_s degrees south (positive)
    dist, idx = NT.query(xyz(-la_s, lo), k=6); wi = 1/np.maximum(dist, 1.0)**2; wi /= wi.sum(1, keepdims=True)
    v = {m: (wi*node_ln(case, m)[idx]).sum(1) for m in ("globcurrent", "glorys12")}
    return np.logaddexp(v["globcurrent"], v["glorys12"]) - np.log(2), dist[:, 0]
LL = {k: idw_lnL(v, lat, lon)[0] for k, v in CN.items()}
def wnorm(code):
    lw = z["log_weight_"+code].astype(float); ok = np.isfinite(lw); w = np.zeros_like(lw); w[ok] = np.exp(lw[ok]-lw[ok].max()); return w/w.sum()
W = {D: wnorm(D) for D in ("D0", "D7")}
def comb(D, k): w = W[D]*np.exp(LL[k]-LL[k].max()); return w/w.sum()
def kish(w): return float(1/np.sum(w**2))
def wmedian(w): o = np.argsort(lat); return float(np.interp(0.5, np.cumsum(w[o]), lat[o]))
# ---------------------------------------------------------------- (a) drift-alone density on the 7th arc
a7 = pd.read_csv(ARC7); o = np.argsort(a7.lat.values); LA7, LO7 = a7.lat.values[o], a7.lon.values[o]
GRID = np.arange(20.0, 40.5001, 0.05); glo = np.interp(-GRID, LA7, LO7)
DX = 0.05; PLOT = np.arange(18.0, 44.0001, DX)
_, near = idw_lnL(CN["finds"], GRID, glo); COV = near <= 75.0     # arc points within 75 km of a release point (20.0 to 39.25 S)
GC = GRID[COV]
LNSIG = 0.75   # smoothing of ln L along the arc (degrees): the release points are about 1 degree apart along the arc, so finer structure is interpolation ripple
def standalone(k, sig=0.5):
    ln = idw_lnL(CN[k], GC, np.interp(-GC, LA7, LO7))[0]; ln = gaussian_filter1d(ln, LNSIG/DX, mode="nearest")
    p = np.exp(ln-ln.max()); full = np.zeros_like(PLOT)
    i0 = int(np.argmin(np.abs(PLOT-GC[0]))); full[i0:i0+len(GC)] = p
    full = gaussian_filter1d(full, sig/DX, mode="constant"); return full/(full.sum()*DX)
SA = {k: standalone(k) for k in CN}
# ---------------------------------------------------------------- (b) core-weighted log-likelihood by 1-degree band
be = np.arange(20.0, 42.0+1e-9, 1.0); bc = 0.5*(be[1:]+be[:-1]); band = np.digitize(lat, be)-1; okb = (band >= 0) & (band < len(bc))
ess = np.array([(W["D0"][okb & (band == b)].sum()**2/np.sum(W["D0"][okb & (band == b)]**2)) if (okb & (band == b)).any() else 0 for b in range(len(bc))]); use = ess >= 200
def prof(ll, w=W["D0"]):
    m = ll.max(); out = np.full(len(bc), np.nan)
    for b in range(len(bc)):
        s = okb & (band == b)
        if s.any() and w[s].sum() > 0: out[b] = m + np.log(np.sum(w[s]*np.exp(ll[s]-m))/w[s].sum())
    p = np.where(use, out, np.nan); return p - np.nanmax(p)
REL = {k: prof(LL[k]) for k in CN}
# ---------------------------------------------------------------- (c) densities, satellite and flight with and without drift
LATE = np.arange(18.0, 44.0+1e-9, 0.25); LATC = 0.5*(LATE[1:]+LATE[:-1])
def lat_density(w, sig=0.5):
    h, _ = np.histogram(lat, bins=LATE, weights=w); h = h/h.sum()/0.25; dd = gaussian_filter1d(h, sig/0.25, mode="constant"); return dd/(dd.sum()*0.25)
DENS = {"core": lat_density(W["D0"])}
for k in CN: DENS[k] = lat_density(comb("D0", k))
# ---------------------------------------------------------------- map density (arc-aligned, as final_combined_figures.py of 16 Nov)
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
def density(w):
    s, dd = FR; h, _, _ = np.histogram2d(dd, s, bins=[DB, SB], weights=w); h = gaussian_filter(h, (3.0/2.0, 12.0/5.0))/10.0
    v = map_coordinates(h, [((GDIST-DB[0])/2.0-0.5).ravel(), ((GS-SB[0])/5.0-0.5).ravel()], order=1, mode="constant", cval=0.0).reshape(GX.shape); p = v*CELL_NM2; return p/p.sum()
def level(p, sh): s = np.sort(p.ravel())[::-1]; c = np.cumsum(s); return s[min(np.searchsorted(c, sh), len(s)-1)]
def kept(p, sh, min_km2=1000.0):
    m = p >= level(p, sh); lab, n = ndlabel(m, structure=np.ones((3, 3)))
    if n == 0: return m, 0.0
    ar = np.array([CELL_KM2[lab == i].sum() for i in range(1, n+1)]); k = np.isin(lab, 1+np.flatnonzero(ar >= min_km2)); return k, float(p[m & ~k].sum())
def area(p, sh): return float(CELL_KM2[p >= level(p, sh)].sum())
def merc(la): return np.degrees(np.arcsinh(np.tan(np.radians(la))))
YC = merc(gyc)
PC7 = density(W["D7"]); WK7 = comb("D7", "pop"); PK7 = density(WK7)
# ---------------------------------------------------------------- summary table
rows = []
for k, lab in (("finds", "debris finds only"), ("pop", "finds and no finds on populated Australian coasts (1.0 / 0.3 / 0)"),
               ("all", "finds and no finds on all Australian coasts (1.0)"), ("popstrict", "finds and no finds on major city and inner regional coasts only (1.0 / 0 / 0)")):
    p = SA[k]; cdf = np.cumsum(p)*DX; r = REL[k]; i = int(np.nanargmax(r)); sup = bc[(r >= -1.92) & use]; wc = comb("D0", k)
    rows.append(dict(case=lab, drift_alone_peak_S=round(float(PLOT[np.argmax(p)]), 2), drift_alone_median_S=round(float(np.interp(0.5, cdf, PLOT)), 2),
                     drift_alone_north_of_33S=round(float(p[PLOT < 33].sum()*DX), 3), profile_max_band_S=float(bc[i]), profile_support_S=f"{sup.max():g} to {sup.min():g}",
                     profile_rel_lnL_36_5S=round(float(r[bc == 36.5][0]), 2), profile_rel_lnL_39_5S=round(float(r[bc == 39.5][0]), 2),
                     combined_D0_median_S=round(wmedian(wc), 2), combined_D0_mean_S=round(float((wc*lat).sum()), 2), combined_D0_peak_S=round(float(LATC[np.argmax(DENS[k])]), 2),
                     combined_D0_kish_ess=int(round(kish(wc))), combined_D0_north_of_33S=round(float(wc[lat < 33].sum()), 3)))
SUM = pd.DataFrame(rows)
SUM.loc[len(SUM)] = dict(case="satellite and flight data only (Davey model + fuel, log-on event only)", combined_D0_median_S=round(wmedian(W["D0"]), 2),
                         combined_D0_mean_S=round(float((W["D0"]*lat).sum()), 2), combined_D0_peak_S=round(float(LATC[np.argmax(DENS["core"])]), 2),
                         combined_D0_kish_ess=int(round(kish(W["D0"]))), combined_D0_north_of_33S=round(float(W["D0"][lat < 33].sum()), 3))
MAP = dict(treatment="D7 (both 00:19 BTOs only)", drift_case="finds and no finds on populated Australian coasts (1.0 / 0.3 / 0)",
           kish_ess_core=int(round(kish(W["D7"]))), kish_ess_combined=int(round(kish(WK7))), median_S_core=round(wmedian(W["D7"]), 2), median_S_combined=round(wmedian(WK7), 2),
           area50_core_km2=round(area(PC7, .5)), area50_combined_km2=round(area(PK7, .5)), area90_core_km2=round(area(PC7, .9)), area90_combined_km2=round(area(PK7, .9)),
           area99_core_km2=round(area(PC7, .99)), area99_combined_km2=round(area(PK7, .99)), removed_mass_99_combined=round(kept(PK7, .99)[1], 5))
SUM.to_csv(f"{OUT}/drift-results-summary-2026-11-20.csv", index=False); pd.DataFrame([MAP]).to_csv(f"{OUT}/drift-results-map-summary-2026-11-20.csv", index=False)
pd.DataFrame({"latitude_S": PLOT, **{f"drift_alone_{k}": SA[k] for k in CN}}).to_csv(f"{OUT}/drift-alone-density-2026-11-20.csv", index=False, float_format="%.6f")
pd.DataFrame({"band_centre_S": bc, "core_effective_samples": ess.round(0), **{f"rel_lnL_{k}": REL[k] for k in CN}}).to_csv(f"{OUT}/drift-latitude-profile-2026-11-20.csv", index=False, float_format="%.4f")
pd.DataFrame({"latitude_S": LATC, **{f"density_{k}": DENS[k] for k in DENS}}).to_csv(f"{OUT}/combined-latitude-density-2026-11-20.csv", index=False, float_format="%.6f")
print(SUM.T.to_string()); print(pd.Series(MAP).to_string())
# ---------------------------------------------------------------- figures
J.jon_style()
STY = {"finds": dict(ls="-", lw=1.3), "pop": dict(ls=(0, (4.5, 2.0)), lw=1.1), "all": dict(ls=(0, (1.0, 1.4)), lw=1.3)}
LAB = {"finds": "Drift model standalone (two ocean models)", "pop": "Two ocean models and no finds on populated Australian coasts",
       "all": "Two ocean models and no finds on all Australian coasts"}
CORE_FC, CORE_EC = "0.86", "0.50"
XL = (41.0, 20.0); XT = np.arange(40, 19, -4)
def axmm(fig, l, b, w, h): W_, H_ = fig.get_size_inches()/MM; return fig.add_axes([l/W_, b/H_, w/W_, h/H_])
def lat_axis(ax, xlabel=True):
    ax.set_xlim(*XL); ax.set_xticks(XT); ax.tick_params(length=2.5, pad=1.5)
    if xlabel: ax.set_xlabel("Latitude on the 7th arc (°S)", labelpad=2)
def panel_a(ax):
    ax.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    for k in ("finds", "pop", "all"): ax.plot(PLOT, SA[k], color="black", zorder=3, **STY[k])
    ax.set_ylim(0, 0.30); ax.set_yticks(np.arange(0, 0.31, 0.1)); ax.set_ylabel("Probability density (per degree)", labelpad=2); lat_axis(ax)
def key_handles(map_items=False):
    h = [Patch(facecolor=CORE_FC, edgecolor=CORE_EC, lw=0.5, label="Satellite and flight data only")]
    h += [Line2D([], [], color="black", label=LAB[k], **STY[k]) for k in ("finds", "pop", "all")]
    return h
def figA():
    Hmm = 80.0; fig = plt.figure(figsize=(WID, Hmm*MM)); B, H = 26.0, 47.0
    a = axmm(fig, 10.5, B, 29.5, H); b = axmm(fig, 52.0, B, 29.5, H); c = axmm(fig, 94.5, B, 29.5, H)
    panel_a(a); J.letter(a, "(a)", dx=-0.33, dy=1.03)
    # (b): density shaded on the lower axis b2 (right), lines on b (left, transparent, on top)
    b2 = b.twinx(); b.set_zorder(b2.get_zorder()+1); b.patch.set_visible(False)
    b2.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    b2.set_ylim(0, 0.30); b2.set_yticks([]); b2.spines["right"].set_visible(False)
    for k in ("finds", "pop", "all"):
        b.plot(bc, REL[k], color="black", zorder=3, **STY[k])
    for k, ms, fc in (("all", 4.0, "white"), ("pop", 6.0, "white"), ("finds", 3.6, "black")):
        i = int(np.nanargmax(REL[k])); b.plot(bc[i], 0.0, marker="o", ms=ms, mfc=fc, mec="black", mew=0.7, zorder=6, clip_on=False)
    b.set_ylim(-14.5, 0.8); b.set_yticks(np.arange(-14, 1, 2)); b.set_ylabel("Log-likelihood relative to its maximum", labelpad=1); lat_axis(b)
    J.letter(b, "(b)", dx=-0.36, dy=1.03)
    c.fill_between(LATC, 0, DENS["core"], color=CORE_FC, ec=CORE_EC, lw=0.5, zorder=0)
    for k in ("finds", "pop", "all"): c.plot(LATC, DENS[k], color="black", zorder=3, **STY[k])
    c.set_ylim(0, 0.32); c.set_yticks(np.arange(0, 0.31, 0.1)); c.set_ylabel("Probability density (per degree)", labelpad=2); lat_axis(c)
    J.letter(c, "(c)", dx=-0.33, dy=1.03)
    fig.legend(handles=key_handles(), loc="lower center", bbox_to_anchor=(0.5, 0.005), ncol=1, frameon=False, fontsize=7, handlelength=3.0,
               labelspacing=0.3)
    return fig
def figB():
    xl = (85.0, 104.0); yl = (-41.0, -23.0); xr = xl[1]-xl[0]; yr = merc(yl[1])-merc(yl[0]); aw = 62.0; ah = aw*yr/xr
    B = 25.0; Hmm = B + ah + 5.0; fig = plt.figure(figsize=(WID, Hmm*MM))
    a = axmm(fig, 11.0, B + ah - 50.0, 42.0, 50.0); panel_a(a); J.letter(a, "(a)", dx=-0.24, dy=1.02)
    ax = axmm(fig, 63.0, B, aw, ah)
    for x in np.arange(np.ceil(xl[0]), xl[1]+1e-9, 1.0):
        mj = abs(x/2-round(x/2)) < 1e-6; ax.axvline(x, color="0.60" if mj else "0.85", lw=0.35 if mj else 0.2, zorder=0)
    for y in np.arange(np.ceil(yl[0]), yl[1]+1e-9, 1.0):
        mj = abs(y/2-round(y/2)) < 1e-6; ax.axhline(merc(y), color="0.60" if mj else "0.85", lw=0.35 if mj else 0.2, zorder=0)
    for sh, col, lw in ((0.99, "#dcdcdc", 0.35), (0.90, "#a8a8a8", 0.5), (0.50, "#6a6a6a", 0.7)):
        k, _ = kept(PK7, sh); d2 = np.where(k, PK7, 0.0); lev = level(PK7, sh)
        ax.contourf(gxc, YC, d2, levels=[lev, PK7.max()*1.01], colors=[col], zorder=1)
        ax.contour(gxc, YC, d2, levels=[lev], colors=["#2b2b2b"], linewidths=lw, zorder=2)
    k90, _ = kept(PC7, 0.90); ax.contour(gxc, YC, np.where(k90, PC7, 0.0), levels=[level(PC7, 0.90)], colors=["black"], linewidths=0.8, linestyles=[(0, (4, 2))], zorder=4)
    ax.plot(LO7, merc(LA7), color="black", lw=0.9, zorder=5)
    xt = np.arange(86, 104.1, 4); yt = np.arange(-40, -22.9, 2)
    ax.set_xticks(xt); ax.set_xticklabels([f"{x:g}°E" for x in xt]); ax.set_yticks(merc(yt)); ax.set_yticklabels([f"{-y:g}°S" for y in yt])
    ax.set_xlim(xl); ax.set_ylim(merc(yl[0]), merc(yl[1])); ax.set_aspect(1); ax.tick_params(length=2.5, width=0.5, pad=1.5)
    for sp in ("top", "right"): ax.spines[sp].set_visible(True); ax.spines[sp].set_linewidth(0.6)
    J.letter(ax, "(b)", dx=-0.17, dy=1.01)
    h = key_handles() + [Line2D([], [], color="none", label=" ")]
    h += [Patch(facecolor=c_, edgecolor="#2b2b2b", lw=0.5, label=f"{p} % region, satellite, flight and drift data") for p, c_ in ((50, "#6a6a6a"), (90, "#a8a8a8"), (99, "#dcdcdc"))]
    h += [Line2D([], [], color="black", lw=0.8, ls=(0, (4, 2)), label="90 % region, satellite and flight data only"), Line2D([], [], color="black", lw=0.9, label="7th arc at sea level")]
    fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=6.5, handlelength=2.6, columnspacing=1.2, labelspacing=0.3)
    return fig
R = SUM.set_index("case"); KF, KP, KA = R.index[0], R.index[1], R.index[2]
def g(k, c): return R.loc[k, c]
def fmt(n): return f"{int(round(n, -2)):,}"
COMMON = ("Drift model: final ocean drift run, 20 debris items with graded identity weights, mean delay to discovery 20 days, two ocean models "
          "(GlobCurrent and GLORYS12) at equal weight. Dashed lines add no finds on populated Australian coasts: detection on major city and inner regional coasts "
          "equal to the detection on the coasts where debris was found, outer regional coasts 0.3 of it, remote coasts zero. Dotted lines add no finds on all Australian coasts, "
          "all at the detection of the find coasts. ")
CAPA = ("(a) Probability density of the impact latitude on the 7th arc. Grey shading: satellite and flight data only (Davey model with the fuel model, log-on event only). "
        "Lines: drift model alone, with a uniform prior along the 7th arc between 20.0 and 39.25 °S, where the drift release points lie; the log-likelihood is smoothed over 0.75 degree, about half the spacing of the release points. "
        "(b) Log-likelihood of the drift data against latitude on the 7th arc, relative to its maximum; mean of the likelihood over the satellite and flight impact samples "
        "in each band of 1 degree (bands with at least 200 effective samples). Circles mark the maxima: "
        f"{g(KF,'profile_max_band_S'):g} °S (solid and dashed lines) and {g(KA,'profile_max_band_S'):g} °S (dotted line). Shading: satellite and flight data only, drawn to the density scale of (a) and (c). "
        "(c) Probability density of the impact latitude: satellite and flight data only (shading) and the same data combined with the drift model (lines); "
        f"medians {g(KF,'combined_D0_median_S'):.2f}, {g(KP,'combined_D0_median_S'):.2f} and {g(KA,'combined_D0_median_S'):.2f} °S "
        f"for the solid, dashed and dotted lines ({R.loc[R.index[4],'combined_D0_median_S']:.2f} °S without drift). " + COMMON +
        "This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final.")
CAPB = ("(a) As Figure (a) of the three-panel version: probability density of the impact latitude on the 7th arc from the satellite and flight data only (grey shading; "
        "Davey model with the fuel model, log-on event only) and from the drift model alone (lines). "
        "(b) Impact position from the satellite and flight data with both 00:19 burst timing offsets and no burst frequency offsets, combined with the drift model "
        "and with no finds on populated Australian coasts (the dashed-line case of panel (a)). Shading shows the smallest regions that hold 50, 90 and 99 % of the probability; "
        f"the 90 % region covers {fmt(MAP['area90_combined_km2'])} km². The dashed line encloses 90 % of the probability from the satellite and flight data alone "
        f"({fmt(MAP['area90_core_km2'])} km²). " + COMMON +
        "This is the first score of the final drift run; the alternative wind-factor priors have not yet been run, and the result is not final.")
WKA = ("Source posterior: final end-of-flight hand-off of 7 Nov 2026 (501,102 samples), Davey model + fuel, treatment D0 (log-on event, no 00:19 measurement), Kish effective sample size "
       f"{int(R.loc[R.index[4],'combined_D0_kish_ess']):,}. Drift: final run (140 release points, 28 arc latitudes x 5 cross-arc positions, 32 ocean samples, 6,250 particles per class, four classes, "
       "release 00:19:37 UTC, window to 31 Dec 2017); first score 15 Nov 2026 (delay 20 d, kernel 50 km, wind-factor sampling distributions as prior). All-coasts case re-scored 20 Nov 2026 with the same scorer "
       "(headline and populated cases reproduced to 5e-8). Node log-likelihoods interpolated by inverse distance squared from the 6 nearest release points; models mixed as the mean of likelihoods. "
       f"Combined Kish effective sample sizes: finds {int(g(KF,'combined_D0_kish_ess')):,}, populated {int(g(KP,'combined_D0_kish_ess')):,}, all coasts {int(g(KA,'combined_D0_kish_ess')):,}. "
       "Densities: 0.25-degree bins (drift alone 0.05-degree grid), Gaussian smoothing 0.5 degree. Drift-alone curves: values on the arc from the 6 nearest release points, ln L smoothed over 0.75 degree "
       "(release points about 1 degree apart along the arc); peak of the finds-only curve 33.05 S unsmoothed, 33.55 S smoothed. Not independently reviewed.")
WKB = (f"Map: treatment D7 (both 00:19 BTOs, no BFO), Kish effective sample size {MAP['kish_ess_core']:,} before and {MAP['kish_ess_combined']:,} after the drift and Australian terms; "
       f"median latitude {MAP['median_S_core']} S -> {MAP['median_S_combined']} S. Australian detection relative to the find coasts: ABS major city and inner regional 1.0, outer regional 0.3, remote 0. "
       "Density in an arc-aligned frame (5 NM along, 2 NM across), Gaussian smoothing 12 NM along and 3 NM across, 0.025-degree grid, fragments below 1,000 km2 omitted "
       f"(probability removed from the 99 % region {MAP['removed_mass_99_combined']}). Panel (a) uses treatment D0. " + WKA)
if __name__ == "__main__":
    outs = []
    f = figA(); outs += J.save_jon(f, "drift-results-three-panel", CAPA, WKA, outdir=OUT); plt.close(f)
    f = figB(); outs += J.save_jon(f, "drift-results-two-panel-map", CAPB, WKB, outdir=OUT); plt.close(f)
    from PIL import Image
    for p in outs:
        if p.endswith(".png"): im = Image.open(p); print(p, J.greyscale_check(p), im.size, round(im.size[0]/600*25.4, 1), "mm")
