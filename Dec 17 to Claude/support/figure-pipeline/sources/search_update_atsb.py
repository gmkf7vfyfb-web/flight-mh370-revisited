#!/usr/bin/env python3
"""Searched-areas update, 22 Nov 2026 (Journal of Navigation figures and tables).
Usage:  python search_update_nov22.py <workdir> <outdir>
<workdir> holds: searched_residual_maps.py (35-item patch), planning_v2.py (35-item patch, run first: python planning_v2.py <workdir> <outdir> analysis),
                 jon_helper.py, oi.geojson, arc7.csv, node_lik.csv (with tag d35), phase2.cov, bluefin-2014.cov, ocean-infinity-2018.cov, ocean-infinity-2025.cov.
Inputs read from ~/Downloads/mh370-exchange: end-of-flight hand-off (7 Nov 2026) and searched-areas/spatial-fields-v2/fields.npz.
Writes: residual PDF maps (single and two-panel), best-box maps (single and two-panel), detection-model three-panel figure, and the tables."""
import sys, os, json
import numpy as np, pandas as pd
from pathlib import Path
WORK = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(WORK)); sys.argv = [sys.argv[0], str(WORK), str(OUT)]
import searched_residual_maps as S
sys.argv = [sys.argv[0], str(WORK), str(OUT), "lib"]
import planning_v2 as PL
import matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Patch
from matplotlib.lines import Line2D
from matplotlib.path import Path as MPath
from matplotlib.colors import Normalize, LinearSegmentedColormap
import contourpy
J = S.J; J.LEAD.update({"residual-pdf-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft can still be, after the searches found nothing. Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is the only remaining-probability map that shows both treatments side by side.", "residual-pdf-timing-only-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft can still be, after the searches found nothing. It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel map, drawn full size for one treatment.", "residual-pdf-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft can still be, after the searches found nothing. It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel map, drawn full size for one treatment.", "residual-pdf-holland-bias-inset-notch-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft can still be, after the searches found nothing. It uses 00:19 timing and frequency with the Holland bias. Panel (b) is a close-up of the notch in the ATSB search boundary near 36 °S, 92 to 93 °E. WHY IT IS UNIQUE: It is the only map with a close-up of the notch.", "best-box-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: The best single box of unsearched seabed (7,500 km²) for a new search. Grey shading is the probability of success per 1,000 km². Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is the only map that names one box to search, for both treatments.", "best-box-timing-only-35-items-australian-no-finds": "WHAT THIS IS: The best single box of unsearched seabed (7,500 km²) for a new search. It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel best-box map, drawn full size.", "best-box-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: The best single box of unsearched seabed (7,500 km²) for a new search. It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel best-box map, drawn full size.", "combined-impact-pdf-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft hit the sea, before the search results are used. Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is the only map made without the searches. Compare it with the remaining-probability maps to see what the searches changed.", "combined-impact-pdf-timing-only-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft hit the sea, before the search results are used. It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel map, drawn full size.", "combined-impact-pdf-holland-bias-35-items-australian-no-finds": "WHAT THIS IS: A map of where the aircraft hit the sea, before the search results are used. It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel map, drawn full size.", "detection-model-three-panel-position-dependent-detection": "WHAT THIS IS: The detection probabilities used for the seabed searches, and how much they change the result. WHY IT IS UNIQUE: It is the only figure about the detection model. It has no 00:19 treatment.", "where-to-search-ranked-bands-two-panel-timing-only-and-holland-bias": "WHAT THIS IS: Unsearched seabed in four nested bands, from the best 2,500 km² (black) to the best 30,000 km² (light grey). The bands can have any shape. Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It shows how the probability of success grows as more seabed is searched.", "where-to-search-ranked-bands-timing-only": "WHAT THIS IS: Unsearched seabed in four nested bands, from the best 2,500 km² (black) to the best 30,000 km² (light grey). It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel bands map, drawn full size.", "where-to-search-ranked-bands-holland-bias": "WHAT THIS IS: Unsearched seabed in four nested bands, from the best 2,500 km² (black) to the best 30,000 km² (light grey). It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel bands map, drawn full size.", "where-to-search-unsearched-ground-probability-regions-two-panel-timing-only-and-holland-bias": "WHAT THIS IS: Where the aircraft most likely is on seabed that was never searched. Searched seabed is left out. Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It shows the shape of the unsearched probability. It is not a search plan.", "where-to-search-unsearched-ground-probability-regions-timing-only": "WHAT THIS IS: Where the aircraft most likely is on seabed that was never searched. Searched seabed is left out. It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel map, drawn full size.", "where-to-search-unsearched-ground-probability-regions-holland-bias": "WHAT THIS IS: Where the aircraft most likely is on seabed that was never searched. Searched seabed is left out. It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel map, drawn full size.", "where-to-search-five-best-blocks-two-panel-timing-only-and-holland-bias": "WHAT THIS IS: Five separate 7,500 km² boxes of unsearched seabed, numbered in the order to search them. Panel (a) uses 00:19 timing only. Panel (b) uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is the only map that gives a search sequence.", "where-to-search-five-best-blocks-timing-only": "WHAT THIS IS: Five separate 7,500 km² boxes of unsearched seabed, numbered in the order to search them. It uses 00:19 timing only. WHY IT IS UNIQUE: It is panel (a) of the two-panel blocks map, drawn full size.", "where-to-search-five-best-blocks-holland-bias": "WHAT THIS IS: Five separate 7,500 km² boxes of unsearched seabed, numbered in the order to search them. It uses 00:19 timing and frequency with the Holland bias. WHY IT IS UNIQUE: It is panel (b) of the two-panel blocks map, drawn full size."}); J.jon_style(); mpl.rcParams["hatch.linewidth"] = 0.25
MM = 1/25.4; WID = 127*MM; PD_ = PL.PD; HK = "atsb"; UNSV = PL.UNS[HK]; UNSF = PL.UNS["fixed"]; UNS_OLD = PL.UNS["variable"]
NY, NX = S.GX.shape; DXG = S.gxc[1]-S.gxc[0]; DYG = S.gyc[1]-S.gyc[0]
IX = np.round((S.lon_n - S.gxc[0])/DXG).astype(int); IY = np.round((S.lat_n - S.gyc[0])/DYG).astype(int)
ON = (IX >= 0) & (IX < NX) & (IY >= 0) & (IY < NY)
def SR(D, ev, stage, pdk="none"): return S.SUM[(S.SUM.treatment == D) & (S.SUM.evidence == ev) & (S.SUM.stage == stage) & (S.SUM.detection == pdk)].iloc[0]

# ------------------------------------------------------------------ tables
def band_of_samples(D, ev, cuts):
    p = S.DENS_PRE[(D, ev)]; lev = [S.level(p, c) for c in cuts]
    pv = np.zeros(len(S.lat_n)); pv[ON] = p[IY[ON], IX[ON]]; b = np.full(len(pv), len(cuts), int)
    for j in range(len(cuts)-1, -1, -1): b = np.where(pv >= lev[j], j, b)
    return np.where(ON, b, len(cuts))
# searched ground as in the drift results table: union of ATSB Phase 2 (>= 0.5), Ocean Infinity 2018 (>= 0.5) and the Ocean Infinity 2025-26 band polygon,
# 0.005 degree binary mask averaged onto the 0.025 degree map grid (240,500 km2)
Fz = np.load(os.path.expanduser("~/Downloads/mh370-exchange/searched-areas/spatial-fields-v2/fields.npz"))
s0, w0, stp = float(Fz["south"]), float(Fz["west"]), float(Fz["step"]); ny, nx = Fz["p2"].shape
la5 = s0 + stp*(np.arange(ny)+0.5); lo5 = w0 + stp*(np.arange(nx)+0.5)
gj = json.load(open(WORK/"oi.geojson")); POLY = {f["properties"]["id"]: np.array(f["geometry"]["coordinates"][0][0]) for f in gj["features"]}
LON5, LAT5 = np.meshgrid(lo5, la5)
band5 = MPath(POLY["OI2025_inferred_searched_band"]).contains_points(np.c_[LON5.ravel(), LAT5.ravel()]).reshape(ny, nx)
U = ((Fz["p2"] >= 0.5) | (Fz["oi2018"] >= 0.5) | band5).astype(float)
r0 = int(round((-40.2 - (-45.0))/0.025)); c0 = int(round((85.0 - 84.0)/0.025)); nr, nc = ny//5, nx//5
FRAC = np.zeros(S.GX.shape); FRAC[r0:r0+nr, c0:c0+nc] = U.reshape(nr, 5, nc, 5).mean(axis=(1, 3))
assert abs(float((FRAC*S.CELL_KM2).sum()) - 240502) < 5
fr_s = np.zeros(len(S.lat_n)); fr_s[ON] = FRAC[IY[ON], IX[ON]]; srch_s = fr_s >= 0.5
rows = []
for D in ("D7", "D8", "D10"):
    for ev in ("core", "finds", "drift"):
        wpre = S.PRE[(D, ev)]; b = band_of_samples(D, ev, [0.6, 0.99]); labels = ["0-60", "60-99", "beyond 99"]
        for pdk in ("atsb", "atsb_rho", "variable", "fixed", "simple"):
            P = S.PF[pdk]; Z = float((wpre*P).sum())
            for j, lab in enumerate(labels):
                for sname, sm in (("searched", srch_s), ("not searched", ~srch_s)):
                    mm = (b == j) & sm
                    rows.append(dict(treatment=D, evidence=ev, detection=pdk, band=lab, ground=sname, prior_probability=float(wpre[mm].sum()),
                                     posterior_probability_given_no_find=float((wpre*P)[mm].sum())/Z, probability_search_finds_nothing_Z=Z))
pd.DataFrame(rows).to_csv(OUT/"posterior-partition-2x2-by-band-2026-11-22.csv", index=False, float_format="%.5f")
rows = []
for D in ("D7", "D10"):
    for ev in ("core", "drift"):
        p = S.DENS_PRE[(D, ev)]; lev = [S.level(p, c) for c in (0.6, 0.99)]; b1 = p >= lev[0]; b2 = (p >= lev[1]) & ~b1
        for name, m in (("0-60", b1), ("60-99", b2)):
            tot = float(S.CELL_KM2[m].sum()); srch = float((FRAC*S.CELL_KM2)[m].sum())
            rows.append(dict(treatment=D, evidence=ev, band=name, total_km2=tot, searched_km2=srch, unsearched_km2=tot-srch, searched_pct=100*srch/tot, unsearched_pct=100*(tot-srch)/tot))
pd.DataFrame(rows).to_csv(OUT/"search-2x2-area-by-band-2026-11-22.csv", index=False, float_format="%.1f")

# ------------------------------------------------------------------ best boxes
def box_geom(mask):
    ys, xs = np.where(mask); la = S.gyc[ys]; lo = S.gxc[xs]; d = S.GDIST[mask]; s = S.GS[mask]
    return dict(lat_min=float(la.min()), lat_max=float(la.max()), lon_min=float(lo.min()), lon_max=float(lo.max()), d_min=float(d.min()), d_max=float(d.max()), area=float(S.CELL_KM2[mask].sum()))
new = pd.read_csv(OUT/"next-search-planning-v2.csv")
LL20 = S.sample_lnL("d20", "headline: 20 items; graded weights"); BOX = {}; OLD = {}; BOXV = {}
for D in ("D7", "D8", "D10"):
    ok = np.isfinite(LL20); w_old = S.norm(S.norm(S.W[D]*np.exp(np.where(ok, LL20-LL20[ok].max(), -np.inf)))*S.PF["variable"])
    OLD[D] = PL.select_box(w_old, UNS_OLD)[0] & UNS_OLD
    for ev in ("core", "finds", "drift"):
        w = S.RES[(D, ev, HK)]; m, bx, _ = PL.select_box(w, UNSV); BOX[(D, ev)] = (m & UNSV, bx)
        wv = S.RES[(D, ev, "variable")]; mv, _, _ = PL.select_box(wv, UNS_OLD); BOXV[(D, ev)] = mv & UNS_OLD
rows = []
for D in ("D7", "D8", "D10"):
    for ev in ("core", "finds", "drift"):
        w = S.RES[(D, ev, HK)]; m, bx = BOX[(D, ev)]; g = box_geom(m); r = new[(new.treatment == D) & (new.evidence == ev) & (new.detection == HK)].iloc[0]
        rows.append(dict(treatment=D, evidence=ev, kish_ess_residual=round(r.kish_ess_residual), best_box_width_nm=bx["width_nm"], best_box_length_nm=bx["length_nm"], best_box_area_km2=round(g["area"]),
            best_box_unsearched_share=round(float(bx["uns_share_min_uns"]), 3), best_box_lat_from=g["lat_min"], best_box_lat_to=g["lat_max"], best_box_lon_from=g["lon_min"], best_box_lon_to=g["lon_max"],
            best_box_side_of_arc=("west (inboard)" if g["d_max"] < 0 else "east (outboard)"), best_box_dist_from_arc_nm=f"{g['d_min']:.0f} to {g['d_max']:.0f}",
            pos_best_box=float(r.pos_best_box), pos_best_box_split_half_test=float(r.pos_best_box_split), pos_box_of_17_nov=PL.raw_pos(OLD[D], w), pos_box_of_earlier_per_cell_model_22_nov=PL.raw_pos(BOXV[(D, ev)], w), pos_planned_area=float(r.pos_planned), pos_planned_area_se=float(r.pos_planned_se),
            pos_best_cells_any_shape=float(r.pos_best_cells_unsearched), searched_and_missed_share=float(r.searched_and_missed_share), p_search_misses=float(r.p_search_misses)))
BBT = pd.DataFrame(rows); BBT.to_csv(OUT/"next-search-best-box-by-evidence-2026-11-22.csv", index=False, float_format="%.5f")
rows = []
for D in ("D7", "D8", "D10"):
    for ev in ("core", "finds", "drift"):
        for pdk in ("atsb", "atsb_rho", "fixed", "variable"):
            r = SR(D, ev, "after searches", pdk); pr = new[(new.treatment == D) & (new.evidence == ev) & (new.detection == pdk)].iloc[0]
            rows.append(dict(treatment=D, evidence={"core": "satellite and flight only", "finds": "plus drift finds (35 items)", "drift": "plus drift finds and Australian no-finds"}[ev],
                detection_model={"atsb": "ATSB classes for all searches (headline): 0.95 / 0.70 / 0, no unfindable share", "atsb_rho": "ATSB classes plus unfindable share 0.05", "fixed": "earlier single values: Phase 2 0.945, others 0.9, unfindable 0.05", "variable": "earlier per-cell: ATSB classes on Phase 2 only, others 0.9, unfindable 0.05 x terrain weight"}[pdk],
                prob_search_finds_nothing=float(r.probability_search_misses), searched_and_missed_share=float(r.searched_share_after), median_lat_S_after=float(r.median_S), area90_after_km2=float(r.area90_km2),
                kish_ess_after=int(r.kish_ess), pos_best_box=float(pr.pos_best_box), best_box_width_nm=int(pr.box_width_nm), best_box_length_nm=int(pr.box_length_nm),
                best_box_centroid_lat=float(pr.box_centroid_lat), best_box_centroid_lon=float(pr.box_centroid_lon), pos_planned_area=float(pr.pos_planned), pos_best_cells_any_shape=float(pr.pos_best_cells_unsearched)))
pd.DataFrame(rows).to_csv(OUT/"detection-model-sensitivity-2026-11-22.csv", index=False, float_format="%.5f")


# ------------------------------------------------------------------ evidence from the searches, timing-only against Holland bias, by unfindable share
rho_t = pd.read_csv(OUT/"pos-vs-rho-35-items-2026-11-22.csv") if (OUT/"pos-vs-rho-35-items-2026-11-22.csv").exists() else pd.read_csv(OUT/"pos-vs-rho.csv")
rows = []
for ev in ("core", "drift"):
    for r_ in (0.0, 0.02, 0.05, 0.10, 0.25):
        a_ = rho_t[(rho_t.treatment == "D7") & (rho_t.evidence == ev) & np.isclose(rho_t.rho, r_)].iloc[0]; b_ = rho_t[(rho_t.treatment == "D10") & (rho_t.evidence == ev) & np.isclose(rho_t.rho, r_)].iloc[0]
        rows.append(dict(evidence=ev, rho=r_, prob_search_finds_nothing_timing_only=a_.p_search_misses, prob_search_finds_nothing_holland=b_.p_search_misses, ratio_timing_only_over_holland=a_.p_search_misses/b_.p_search_misses))
pd.DataFrame(rows).to_csv(OUT/"search-evidence-likelihood-ratio-timing-only-vs-holland-2026-11-22.csv", index=False, float_format="%.4f")

# ------------------------------------------------------------------ figure helpers
HATCH = {"p2": "/////", "bf": "+++++", "oi2018": "\\\\\\\\\\", "oi2025": "xxxxx"}
def axmm(fig, l, b, w, h):
    W_, H_ = fig.get_size_inches()/MM; return fig.add_axes([l/W_, b/H_, w/W_, h/H_])
def grid(ax, xl, yl):
    for x in np.arange(np.ceil(xl[0]/0.5)*0.5, xl[1]+1e-9, 0.5):
        mj = abs(x/2-round(x/2)) < 1e-6; ax.axvline(x, color="0.60" if mj else "0.88", lw=0.35 if mj else 0.2, zorder=0)
    for y in np.arange(np.ceil(yl[0]/0.5)*0.5, yl[1]+1e-9, 0.5):
        mj = abs(y/2-round(y/2)) < 1e-6; ax.axhline(S.merc(y), color="0.60" if mj else "0.88", lw=0.35 if mj else 0.2, zorder=0)
def finish_axes(ax, xl, yl, xstep=2, ystep=2, fs=7):
    xt = np.arange(np.ceil(xl[0]/xstep)*xstep, xl[1]+1e-9, xstep); yt = np.arange(np.ceil(yl[0]/ystep)*ystep, yl[1]+1e-9, ystep)
    ax.set_xticks(xt); ax.set_xticklabels([f"{x:g}°E" for x in xt]); ax.set_yticks(S.merc(yt)); ax.set_yticklabels([f"{-y:g}°S" for y in yt])
    ax.set_xlim(xl); ax.set_ylim(S.merc(yl[0]), S.merc(yl[1])); ax.set_aspect(1); ax.tick_params(length=2.5, width=0.5, pad=1.5, labelsize=fs)
    for sp in ("top", "right"): ax.spines[sp].set_visible(True); ax.spines[sp].set_linewidth(0.6)
def draw_layers(ax):
    for k, h in HATCH.items():
        ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.2", lw=0, hatch=h, zorder=3)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.1", lw=0.45, zorder=4))
    ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="black", lw=0.0, hatch="....", zorder=3)); ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="black", lw=1.0, ls=(0, (3, 1.6)), zorder=6))
def grid_path(mask):
    pad = np.zeros((mask.shape[0]+2, mask.shape[1]+2)); pad[1:-1, 1:-1] = mask
    x = np.r_[S.gxc[0]-S.GD, S.gxc, S.gxc[-1]+S.GD]; y = np.r_[S.merc(S.gyc[0]-S.GD), S.YC, S.merc(S.gyc[-1]+S.GD)]
    cg = contourpy.contour_generator(x, y, pad, fill_type=contourpy.FillType.OuterCode); pts, codes = cg.filled(0.5, 1.5)
    return MPath(np.concatenate(pts), np.concatenate(codes))
TXT = {"D7": "both 00:19 burst timing offsets only (the measured signal delays between the aircraft and the satellite), no frequency data",
       "D10": "both 00:19 burst timing offsets and both burst frequency offsets (the measured Doppler shifts), with the Holland start-up bias added to the frequency offsets"}
DRIFT_TXT = ("the drift model (final ocean drift run, 35 of the 39 scorable debris items with the four Saint-Luce finds in Madagascar removed, graded identity weights, mean delay to discovery 20 days, "
             "two ocean models, GlobCurrent and GLORYS12, at equal weight) and the absence of finds on populated Australian coasts (detection on city and inner regional coasts equal to that where debris was found, outer regional coasts 0.3 of it, remote coasts zero)")
DET_TXT = ("the detection probabilities defined by the Australian Transport Safety Bureau (ATSB, 2017): 0.95 where the sonar coverage is of high confidence (the ATSB rating of more than 95 per cent), 0.70 where it is of lower confidence (the ATSB rating of 70 per cent on average) and zero in data gaps and on unsearched ground; the Bluefin-21 and Ocean Infinity searches, which the ATSB did not rate, are given 0.95 on the ground they covered")
WORK_COMMON = ("Source: Davey model with the fuel model, end-of-flight hand-off of 7 Nov 2026 (501,102 samples). Residual weight = hand-off weight × drift likelihood × P(no find at the impact position), P = Π(1 − P_D,k) over the searches k, P_D,k the detection probability of search k (no unfindable share), exactly 1 off searched ground; evaluated at the impact position, not the settled seabed position. "
               "Drift: 35 items (Saint-Luce removed), identity weights 1.0/0.98/0.9/0.7/0.5, delay 20 d, GlobCurrent and GLORYS12 at equal prior weight, interpolated from the 6 nearest of 140 release points; Australian non-finds: populated-coast ratio 1.0 (cities and inner regional), outer regional 0.3, remote 0 (a declared alternative, not the headline). "
               "Detection: ATSB confidence-of-detection classes (ATSB 2017, The Operational Search for MH370, pp. 95–96 and Figure 73): Phase 2 P_D = 0.95 (1 − f) + 0.70 f on covered ground, f the cell-wise ATSB lower-confidence fraction (spatial-fields-v2; high confidence is the ATSB's > 95 %, lower confidence its 70 % on average, range 50–90 %), zero in data gaps and off coverage; Bluefin-21 0.95 × coverage; Ocean Infinity 2018 and 2025–26 0.95 × traced coverage × reported-area fraction (0.889 and 0.7808). No unfindable share (ρ = 0, a sensitivity of 0.05 is tabulated) and no terrain weight. Ocean Infinity coverage is inferred (grade C) and included as best estimate. "
               "Density: weighted histogram in an arc-aligned frame (5 NM along, 2 NM across), Gaussian 12 NM along and 3 NM across, 0.025° grid; smallest regions; fragments below 1,000 km² omitted from the drawing. Surface (aircraft and ship) search not included. Not independently reviewed.")
def k100(v): return f"{int(round(v, -2)):,}"
OUTF = str(OUT)

# ------------------------------------------------------------------ residual PDF maps
XLR, YLR = (85.0, 104.0), (-40.8, -22.0)
def draw_residual(ax, key, xl, yl, xstep=2):
    D, ev, pdk = key; pr = S.DENS_PRE[(D, ev)]; pk = S.DENS_RES[key]; grid(ax, xl, yl)
    for sh, col, lw in ((0.99, "#dcdcdc", 0.35), (0.90, "#a8a8a8", 0.5), (0.50, "#6a6a6a", 0.7)):
        k, _ = S.kept(pk, sh); d2 = np.where(k, pk, 0.0); lev = S.level(pk, sh)
        ax.contourf(S.gxc, S.YC, d2, levels=[lev, pk.max()*1.01], colors=[col], zorder=1); ax.contour(S.gxc, S.YC, d2, levels=[lev], colors=["#2b2b2b"], linewidths=lw, zorder=2)
    k90, _ = S.kept(pr, 0.90); ax.contour(S.gxc, S.YC, np.where(k90, pr, 0.0), levels=[S.level(pr, 0.90)], colors=["black"], linewidths=0.9, linestyles=[(0, (4, 2))], zorder=7)
    draw_layers(ax); ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.9, zorder=8); finish_axes(ax, xl, yl, xstep=xstep)
def residual_legend_handles():
    h = [Patch(facecolor=c, edgecolor="#2b2b2b", lw=0.5, label=f"{p} % of remaining probability") for p, c in ((50, "#6a6a6a"), (90, "#a8a8a8"), (99, "#dcdcdc"))]
    h += [Line2D([], [], color="black", lw=0.9, ls=(0, (4, 2)), label="90 % region before the searches"), Line2D([], [], color="black", lw=0.9, label="7th arc (00:19:29, sea level)")]
    h += [Patch(facecolor="white", edgecolor="0.15", hatch=HATCH["p2"], lw=0.45, label="ATSB search, 2014–2017"), Patch(facecolor="white", edgecolor="0.15", hatch=HATCH["bf"], lw=0.45, label="Bluefin-21 search, 2014"),
          Patch(facecolor="white", edgecolor="0.15", hatch=HATCH["oi2018"], lw=0.45, label="Ocean Infinity 2018 (inferred)"), Patch(facecolor="white", edgecolor="0.15", hatch=HATCH["oi2025"], lw=0.45, label="Ocean Infinity 2025–26 searched (inferred)"),
          Patch(facecolor="white", edgecolor="black", hatch="....", lw=1.0, ls=(0, (3, 1.6)), label="Ocean Infinity planned area (inferred, not evidence)")]
    return h
def residual_single(D, ev="drift", pdk=HK):
    xr = XLR[1]-XLR[0]; yr = S.merc(YLR[1])-S.merc(YLR[0]); aw = 112.0; ah = aw*yr/xr; Hmm = ah+31+5
    fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 12, 31, aw, ah); draw_residual(ax, (D, ev, pdk), XLR, YLR)
    fig.legend(handles=residual_legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.6, handlelength=2.6, handleheight=1.0, labelspacing=0.35); return fig
def residual_double(Da, Db, ev="drift", pdk=HK):
    xr = XLR[1]-XLR[0]; yr = S.merc(YLR[1])-S.merc(YLR[0]); aw = 52.0; ah = aw*yr/xr; legH = 21; Hmm = ah+legH+11
    fig = plt.figure(figsize=(WID, Hmm*MM)); a1 = axmm(fig, 10.5, legH+6, aw, ah); a2 = axmm(fig, 10.5+aw+9, legH+6, aw, ah)
    draw_residual(a1, (Da, ev, pdk), XLR, YLR, xstep=4); draw_residual(a2, (Db, ev, pdk), XLR, YLR, xstep=4); a2.set_yticklabels([])
    J.letter(a1, "(a)", dx=-0.01, dy=1.01); J.letter(a2, "(b)", dx=-0.01, dy=1.01)
    fig.legend(handles=residual_legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.6, handlelength=2.6, handleheight=1.0, labelspacing=0.3); return fig
def resid_caption_single(D):
    a = SR(D, "drift", "before searches"); b = SR(D, "drift", "after searches", HK)
    thin = (f" The estimate rests on {round(b.kish_ess):,} effective samples, so the outer regions are approximate.") if b.kish_ess < 10000 else ""
    return (f"Impact position of the aircraft after the seabed searches, from the satellite and flight data (Davey model with the fuel model; 00:19 data: {TXT[D]}) combined with {DRIFT_TXT}. The probability of each position is multiplied by the probability that the searches did not find the wreck there, using {DET_TXT}, and then rescaled. "
            f"Shading shows the smallest regions holding 50, 90 and 99 % of the remaining probability. The dashed line encloses 90 % of the probability before the searches ({k100(a.area90_km2)} km²; after the searches {k100(b.area90_km2)} km²). "
            "Hatching shows the traced search areas of the ATSB (2014–2017), of the Bluefin-21 vehicle (2014) and of Ocean Infinity (2018 and 2025–26); the two Ocean Infinity areas are inferred from vessel tracks and published maps, not official. "
            "The dotted outline marks the next planned Ocean Infinity area; it is shown for information and is not used as evidence. The solid curve is the 7th arc at sea level. "
            f"Before the searches {100*b.searched_share_before:.0f} % of the probability lies on searched ground (weighted by the fraction of ground covered); the searches would miss the aircraft with probability {b.probability_search_misses:.2f}. "
            f"Median latitude {b.median_S:.2f} °S after the searches ({a.median_S:.2f} °S before).{thin} The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Mercator projection.")
def resid_caption_double():
    a7 = SR("D7", "drift", "before searches"); b7 = SR("D7", "drift", "after searches", HK); a10 = SR("D10", "drift", "before searches"); b10 = SR("D10", "drift", "after searches", HK)
    return (f"Impact position of the aircraft after the seabed searches, from the satellite and flight data (Davey model with the fuel model) combined with {DRIFT_TXT}. "
            f"The probability of each position is multiplied by the probability that the searches did not find the wreck there, using {DET_TXT}, and then rescaled. "
            f"(a) 00:19 data: {TXT['D7']}; the 90 % region covers {k100(a7.area90_km2)} km² before the searches and {k100(b7.area90_km2)} km² after them; median latitude {b7.median_S:.2f} °S ({a7.median_S:.2f} °S before); the searches would miss the aircraft with probability {b7.probability_search_misses:.2f}. "
            f"(b) 00:19 data: {TXT['D10']}; {k100(a10.area90_km2)} km² before and {k100(b10.area90_km2)} km² after; median latitude {b10.median_S:.2f} °S ({a10.median_S:.2f} °S before); miss probability {b10.probability_search_misses:.2f}; this estimate rests on {int(b10.kish_ess):,} effective samples, so its outer regions are approximate. "
            "Shading shows the smallest regions holding 50, 90 and 99 % of the remaining probability; the dashed line encloses 90 % of the probability before the searches. Hatching shows the traced search areas of the ATSB (2014–2017), of the Bluefin-21 vehicle (2014) and of Ocean Infinity (2018 and 2025–26); the two Ocean Infinity areas are inferred, not official. "
            "The dotted outline is the next planned Ocean Infinity area, shown for information and not used as evidence. The solid curve is the 7th arc at sea level. The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Mercator projection.")
def resid_working(D):
    a = SR(D, "drift", "before searches"); b = SR(D, "drift", "after searches", HK)
    return WORK_COMMON + f" Treatment {D}: Kish effective sample size {round(a.kish_ess):,} before and {round(b.kish_ess):,} after the searches; 90 % region {int(a.area90_km2):,} km² before, {int(b.area90_km2):,} km² after; miss probability {b.probability_search_misses:.4f}; searched share {b.searched_share_before:.3f} before, {b.searched_share_after:.3f} after."


# ------------------------------------------------------------------ after-searches map with an inset of the notch in the ATSB boundary
NOTCH = ((91.55, 93.45), (-36.95, -35.75))
INSET_HATCH = {"p2": "///", "bf": "++", "oi2018": "\\\\", "oi2025": "xx"}
INSET_FILL = {"p2": ("1.0", 0.50), "bf": ("1.0", 0.50), "oi2018": ("1.0", 0.35), "oi2025": ("0.35", 0.30)}
INSET_EDGE = {"p2": dict(ls="-", lw=1.1), "bf": dict(ls=(0, (1, 1.2)), lw=1.3), "oi2018": dict(ls=(0, (4, 1.6)), lw=1.1), "oi2025": dict(ls=(0, (5, 1.2, 1, 1.2)), lw=1.3)}
def draw_inset_axes(ax, key, xl, yl):
    D, ev, pdk = key; pr = S.DENS_PRE[(D, ev)]; pk = S.DENS_RES[key]
    for x in np.arange(np.ceil(xl[0]/0.25)*0.25, xl[1]+1e-9, 0.25):
        mj = abs(x-round(x)) < 1e-6; ax.axvline(x, color="0.55" if mj else "0.90", lw=0.4 if mj else 0.25, zorder=0)
    for y in np.arange(np.ceil(yl[0]/0.25)*0.25, yl[1]+1e-9, 0.25):
        mj = abs(y-round(y)) < 1e-6; ax.axhline(S.merc(y), color="0.55" if mj else "0.90", lw=0.4 if mj else 0.25, zorder=0)
    for sh, col in ((0.99, "#dcdcdc"), (0.90, "#a8a8a8"), (0.50, "#6a6a6a")):
        k, _ = S.kept(pk, sh); d2 = np.where(k, pk, 0.0); lev = S.level(pk, sh); ax.contourf(S.gxc, S.YC, d2, levels=[lev, pk.max()*1.01], colors=[col], zorder=1)
    old = mpl.rcParams["hatch.linewidth"]; mpl.rcParams["hatch.linewidth"] = 0.45
    for k in ("p2", "bf", "oi2018", "oi2025"):
        fc, al = INSET_FILL[k]
        if al > 0: ax.add_patch(PathPatch(S.LAYERS[k], fc=fc, ec="none", lw=0, alpha=al, zorder=3))
        ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.15", lw=0, hatch=INSET_HATCH[k], zorder=4)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.05", zorder=5, **INSET_EDGE[k]))
    mpl.rcParams["hatch.linewidth"] = old
    for sh, lw in ((0.99, 0.8), (0.90, 1.1), (0.50, 1.5)):
        k, _ = S.kept(pk, sh); ax.contour(S.gxc, S.YC, np.where(k, pk, 0.0), levels=[S.level(pk, sh)], colors=["#2b2b2b"], linewidths=lw, linestyles=["-"], zorder=7)
    k90, _ = S.kept(pr, 0.90); ax.contour(S.gxc, S.YC, np.where(k90, pr, 0.0), levels=[S.level(pr, 0.90)], colors=["black"], linewidths=1.4, linestyles=[(0, (5, 2.5))], zorder=8)
    ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="white", lw=3.0, zorder=8)); ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="black", lw=1.2, ls=(0, (3, 1.6)), zorder=9))
    ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=1.2, zorder=10)
    xt = [92.0, 93.0]; yt = [-36.5, -36.0]
    ax.set_xticks(xt); ax.set_xticklabels([f"{x:g}°E" for x in xt]); ax.set_yticks(S.merc(np.array(yt))); ax.set_yticklabels([f"{-y:g}°S" for y in yt])
    ax.set_xlim(xl); ax.set_ylim(S.merc(yl[0]), S.merc(yl[1])); ax.set_aspect(1); ax.tick_params(length=2.5, width=0.5, pad=1.5, labelsize=6.5)
    for lab in ax.get_yticklabels(): lab.set_bbox(dict(fc="white", ec="none", pad=0.6))
    for sp in ax.spines.values(): sp.set_visible(True); sp.set_linewidth(1.0)
def residual_single_inset(D, ev="drift", pdk=HK, win=NOTCH):
    xr = XLR[1]-XLR[0]; yr = S.merc(YLR[1])-S.merc(YLR[0]); aw = 112.0; ah = aw*yr/xr; Hmm = ah+31+5
    fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 12, 31, aw, ah); draw_residual(ax, (D, ev, pdk), XLR, YLR); J.letter(ax, "(a)", dx=-0.095, dy=1.0)
    (x0, x1), (y0, y1) = win; iw = 52.0; ih = iw*(S.merc(y1)-S.merc(y0))/(x1-x0); il = 12+12.0; ib = 31+ah-3.0-ih
    ins = axmm(fig, il, ib, iw, ih); draw_inset_axes(ins, (D, ev, pdk), win[0], win[1]); J.letter(ins, "(b)", dx=0.0, dy=1.0)
    ax.add_patch(plt.Rectangle((x0, S.merc(y0)), x1-x0, S.merc(y1)-S.merc(y0), fc="none", ec="black", lw=1.1, zorder=20))
    W_, H_ = fig.get_size_inches()/MM
    for (px, py), (qx, qy) in (((x0, S.merc(y1)), (il/W_, ib/H_)), ((x1, S.merc(y1)), ((il+iw)/W_, ib/H_))):
        cp = mpl.patches.ConnectionPatch(xyA=(px, py), coordsA=ax.transData, xyB=(qx, qy), coordsB=fig.transFigure, color="black", lw=0.6, zorder=19); fig.add_artist(cp)
    fig.legend(handles=residual_legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.6, handlelength=2.6, handleheight=1.0, labelspacing=0.35); return fig
def inset_caption(D):
    return (resid_caption_single(D).replace("Mercator projection.", "") + "(a) Whole region. (b) Close-up of the notch in the boundary of the ATSB search area near 36 °S, 92 °E, where the ground between the ATSB, Bluefin-21 and Ocean Infinity areas was not searched; the rectangle in (a) marks its extent. "
            "The searched ground in (b) is marked by an outline for each search and by tint and hatching: ATSB (2014–2017) a solid outline with diagonal lines on light grey, Bluefin-21 a dotted outline with crossed lines, Ocean Infinity 2018 (inferred) a dashed outline with opposite diagonal lines on mid grey, and Ocean Infinity 2025–26 (inferred) a dash-dot outline with crosses on dark grey; ground with none of these marks is unsearched. The remaining-probability regions are drawn with heavier lines in (b). Mercator projection.")

# ------------------------------------------------------------------ best-box maps
XLB, YLB = (85.8, 96.2), (-40.6, -31.6)
CASEB = {}
for D in ("D7", "D10"):
    key = (D, "drift", HK); p = S.DENS_RES[key]
    CASEB[D] = dict(p=p, box=BOX[(D, "drift")][0], V=100*PD_*p/S.CELL_KM2*1000.0, r=BBT[(BBT.treatment == D) & (BBT.evidence == "drift")].iloc[0])
VMAXB = 0.40; GREY = LinearSegmentedColormap.from_list("posgrey", ["#f4f4f4", "#c8c8c8", "#8f8f8f", "#4a4a4a", "#000000"]); HB = {k: HATCH[k] for k in ("p2", "oi2018", "oi2025")}
def _ann(ax, text, xy, xytext, col):
    ax.annotate(text, xy=xy, xytext=(xytext[0], S.merc(xytext[1])), textcoords="data", fontsize=6.5, ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.6, color=col, shrinkA=0, shrinkB=0), bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=col, lw=0.5), zorder=20)
def draw_box_map(ax, D, label_pos, xstep):
    c = CASEB[D]; grid(ax, XLB, YLB); V = np.ma.masked_where((~UNSV) | (c["V"] < 0.01), c["V"])
    ax.pcolormesh(S.gxc, S.YC, V, cmap=GREY, norm=Normalize(0, VMAXB), shading="nearest", rasterized=True, zorder=1)
    for k, h in HB.items():
        ax.add_patch(PathPatch(S.LAYERS[k], fc="white", ec="none", lw=0, alpha=0.92, zorder=3)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.35", lw=0, hatch=h, zorder=4)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.15", lw=0.4, zorder=5))
    for sh, lw, ls in ((0.99, 0.6, ":"), (0.90, 0.8, "--"), (0.50, 1.1, "-")):
        pk = c["p"]; k, _ = S.kept(pk, sh); ax.contour(S.gxc, S.YC, np.where(k, pk, 0.0), levels=[S.level(pk, sh)], colors=["#1a1a1a"], linewidths=lw, linestyles=[ls], zorder=6)
    ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="white", lw=2.6, zorder=7)); ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="black", lw=1.2, ls=(0, (3, 1.6)), zorder=8))
    bp = grid_path(c["box"]); ax.add_patch(PathPatch(bp, fc="none", ec="white", lw=3.0, zorder=9)); ax.add_patch(PathPatch(bp, fc="none", ec="black", lw=1.5, zorder=10))
    ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.8, zorder=8); finish_axes(ax, XLB, YLB, xstep=xstep)
    ys, xs = np.where(c["box"]); bla = float(np.mean(S.gyc[ys])); blo = float(np.mean(S.gxc[xs])); pcx, pcy = float(np.mean(S.PLANNED.vertices[:, 0])), float(np.mean(S.PLANNED.vertices[:, 1]))
    _ann(ax, "Best box", (blo, S.merc(bla)), label_pos[0], "black"); _ann(ax, "Planned area", (pcx, pcy), label_pos[1], "0.3")
def box_legend_handles():
    return [Patch(facecolor="white", edgecolor="0.15", hatch=HB["p2"], lw=0.4, label="ATSB search, 2014–2017"), Patch(facecolor="white", edgecolor="0.15", hatch=HB["oi2018"], lw=0.4, label="Ocean Infinity 2018 (inferred)"),
            Patch(facecolor="white", edgecolor="0.15", hatch=HB["oi2025"], lw=0.4, label="Ocean Infinity 2025–26 (inferred)"), Line2D([], [], color="black", lw=0.8, label="7th arc (00:19:29, sea level)"),
            Line2D([], [], color="black", lw=1.2, ls=(0, (3, 1.6)), label="Planned Ocean Infinity area (inferred)"), Line2D([], [], color="#1a1a1a", lw=1.1, ls="-", label="50 % of remaining probability"),
            Line2D([], [], color="#1a1a1a", lw=0.8, ls="--", label="90 % of remaining probability"), Line2D([], [], color="#1a1a1a", lw=0.6, ls=":", label="99 % of remaining probability"), Line2D([], [], color="black", lw=1.5, label="Best box of unsearched ground, 7,500 km²")]
def cbar(fig, l, b, w):
    cax = axmm(fig, l, b, w, 2.8); cb = fig.colorbar(mpl.cm.ScalarMappable(norm=Normalize(0, VMAXB), cmap=GREY), cax=cax, orientation="horizontal"); cb.ax.tick_params(length=2, width=0.4, labelsize=7, pad=1.5)
    cb.set_label("Probability of success per 1,000 km² searched (%), detection chance 0.9", fontsize=7, labelpad=2)
LP = {"D7": ((86.1, -33.6), (89.0, -31.9)), "D10": ((93.8, -39.2), (86.1, -31.9))}; LP2 = {"D7": ((85.9, -33.7), (87.6, -31.9)), "D10": ((92.8, -39.4), (85.9, -31.9))}
def box_single(D):
    xr = XLB[1]-XLB[0]; yr = S.merc(YLB[1])-S.merc(YLB[0]); aw = 112.0; ah = aw*yr/xr; legH = 33; Hmm = ah+legH+11
    fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 12, legH+9, aw, ah); draw_box_map(ax, D, LP[D], 2); cbar(fig, 25, legH-1.5, 76)
    fig.legend(handles=box_legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=6.6, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2, handlelength=2.6, labelspacing=0.25); return fig
def box_double(Da="D7", Db="D10"):
    xr = XLB[1]-XLB[0]; yr = S.merc(YLB[1])-S.merc(YLB[0]); aw = 52.0; ah = aw*yr/xr; legH = 33; Hmm = ah+legH+13
    fig = plt.figure(figsize=(WID, Hmm*MM)); a1 = axmm(fig, 10.5, legH+9, aw, ah); a2 = axmm(fig, 10.5+aw+9, legH+9, aw, ah)
    draw_box_map(a1, Da, LP2[Da], 4); draw_box_map(a2, Db, LP2[Db], 4); a2.set_yticklabels([]); J.letter(a1, "(a)", dx=-0.01, dy=1.01); J.letter(a2, "(b)", dx=-0.01, dy=1.01)
    cbar(fig, 25, legH-1.5, 76); fig.legend(handles=box_legend_handles(), loc="lower center", ncol=2, frameon=False, fontsize=6.6, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2, handlelength=2.6, labelspacing=0.25); return fig
def side_txt(r): return "west of the 7th arc (inboard)" if r.best_box_side_of_arc.startswith("west") else "east of the 7th arc (outboard)"
def box_part(D):
    r = CASEB[D]["r"]
    return (f"best box {int(r.best_box_width_nm)} nautical miles across and {int(r.best_box_length_nm)} nautical miles along, {r.best_box_area_km2:,.0f} km², {100*r.best_box_unsearched_share:.0f} % unsearched, {side_txt(r)} between {-r.best_box_lat_from:.1f} and {-r.best_box_lat_to:.1f} °S: "
            f"probability of success {100*r.pos_best_box:.1f} % ({100*r.pos_best_box_split_half_test:.1f} % when chosen on half of the samples and scored on the other half); planned area {100*r.pos_planned_area:.2f} % (standard error {100*r.pos_planned_area_se:.2f} %); "
            f"best 7,500 km² of any shape, an upper bound, {100*r.pos_best_cells_any_shape:.1f} %; searched ground still holds {100*r.searched_and_missed_share:.0f} % of the remaining probability (searched and missed), which is not counted")
BOXDESC = TXT
COMMON_BOX = ("Where a new search of unsearched seabed would pay most, after the past searches. Evidence: the satellite and flight data (Davey model with the fuel model) combined with " + DRIFT_TXT + ", and the probability that the past searches missed the wreck, using " + DET_TXT + ". "
              "Grey shading shows the probability of success per 1,000 km² searched, with a detection chance of 0.9; unshaded ground has less than 0.01 % per 1,000 km². Hatched ground is searched (ATSB 2014 to 2017; Ocean Infinity 2018 and 2025 to 2026, both inferred, not official) and is not shaded by probability of success. "
              "Lines show the smallest regions holding 50, 90 and 99 % of the remaining probability. The heavy black outline is the best box of unsearched ground, a rectangle parallel to the 7th arc with an area of 7,500 km² (within 3 %) and at least 95 % unsearched; only its unsearched ground is counted. The dashed outline is the planned Ocean Infinity area (inferred; not used as evidence). ")
TAIL_BOX = " The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Detection is evaluated at the impact position. Mercator projection."
def box_caption_single(D):
    thin = (f" This estimate rests on {round(CASEB[D]['r'].kish_ess_residual):,} effective samples, so the position and probability of the box are uncertain.") if CASEB[D]["r"].kish_ess_residual < 10000 else ""
    return COMMON_BOX.replace("Evidence: the satellite and flight data (Davey model with the fuel model)", f"Evidence: the satellite and flight data (Davey model with the fuel model; 00:19 data: {BOXDESC[D]})") + "Results: " + box_part(D) + "." + thin + TAIL_BOX
def box_caption_double():
    return COMMON_BOX + f"(a) 00:19 data: {BOXDESC['D7']}; " + box_part("D7") + f". (b) 00:19 data: {BOXDESC['D10']}; " + box_part("D10") + f". Panel (b) rests on {round(CASEB['D10']['r'].kish_ess_residual):,} effective samples, so the position and probability of its box are uncertain." + TAIL_BOX
WORK_BOX = (WORK_COMMON + " Probability of success = 0.9 × sum of the residual sample weights inside the region (Davey eq. 11.2; planning detection 0.9 from Stone et al.), exact for the model. Unsearched = cell centre on no searched layer (ATSB Phase 2, Bluefin-21, Ocean Infinity 2018 and 2025–26). "
            "Best box: rectangle in the arc frame, width 6 to 48 NM in 2 NM steps, length for 7,500 km² (±3 %), at least 95 % unsearched, ranked on raw sample mass per cell; split test: chosen on even-seed samples and scored on odd-seed samples, and the reverse. "
            "Shading: smoothed residual density (0.025° cells) as probability of success per 1,000 km²; scale capped at 0.4 %. Planned area: traced inboard band (grade C; 6,185 km² on the grid). Best-box choice changes with the evidence set (see the table of best boxes by evidence).")


# ------------------------------------------------------------------ maps for choosing where to search next (unsearched ground only)
XLW, YLW = (87.0, 101.2), (-39.2, -28.2)          # window of the "where to search next" maps: holds every ranked block of both treatments
BANDS = (2500.0, 7500.0, 15000.0, 30000.0)
BAND_GREY = ("#000000", "#555555", "#9a9a9a", "#d2d2d2")
def ranked_bands(D, ev="drift"):
    w = S.RES[(D, ev, HK)]; p = S.DENS_RES[(D, ev, HK)]; idx = np.flatnonzero(UNSV.ravel()); dens = p.ravel()[idx]/S.CELL_KM2.ravel()[idx]; order = idx[np.argsort(-dens)]
    ca = np.cumsum(S.CELL_KM2.ravel()[order]); out = []
    for a_ in BANDS:
        k = np.searchsorted(ca, a_); sel = np.zeros(p.size, bool); sel[order[:k]] = True; sel = sel.reshape(p.shape); out.append((a_, sel, PL.raw_pos(sel, w)))
    return out
def _sm(D): return float(BBT[(BBT.treatment == D) & (BBT.evidence == "drift")].searched_and_missed_share.iloc[0])
def _us(D): return PU[D][1]/float(S.RES[(D, "drift", HK)].sum())      # share of the remaining probability on ground with no coverage in any search (cell-free of every layer)
def unsearched_density(D, ev="drift"):
    w = S.RES[(D, ev, HK)]; wu = w*PL.US[HK].astype(float)
    pu = S.density(S.norm(wu))*UNSV; pu = pu/pu.sum(); return pu, float(wu.sum())
def best_blocks(D, ev="drift", n=5):
    w = S.RES[(D, ev, HK)]; uns = UNSV.copy(); out = []; cum = 0.0
    for i in range(n):
        m, bx, _ = PL.select_box(w, uns); mm = m & uns; pos = PL.raw_pos(mm, w); cum += pos; g = box_geom(mm)
        out.append(dict(rank=i+1, mask=mm, pos=pos, cum=cum, width_nm=bx["width_nm"], length_nm=bx["length_nm"], area_km2=float(S.CELL_KM2[mm].sum()), lat_from=g["lat_min"], lat_to=g["lat_max"], lon_from=g["lon_min"], lon_to=g["lon_max"]))
        uns = uns & ~m
    return out
def searched_layers(ax, strong=False):
    old = mpl.rcParams["hatch.linewidth"]; mpl.rcParams["hatch.linewidth"] = 0.4
    for k in ("p2", "bf", "oi2018", "oi2025"):
        ax.add_patch(PathPatch(S.LAYERS[k], fc="white", ec="none", lw=0, alpha=0.92, zorder=3)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.35", lw=0, hatch=INSET_HATCH[k] if k != "p2" else "//", zorder=4)); ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec="0.05", zorder=5, **{**INSET_EDGE[k], "lw": INSET_EDGE[k]["lw"]*0.8}))
    mpl.rcParams["hatch.linewidth"] = old
def planned_arc(ax):
    ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="white", lw=2.6, zorder=7)); ax.add_patch(PathPatch(S.PLANNED, fc="none", ec="black", lw=1.1, ls=(0, (3, 1.6)), zorder=8)); ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.8, zorder=9)
def searched_legend():
    return [Patch(facecolor="white", edgecolor="0.15", hatch="//", lw=0.6, label="ATSB search, 2014–2017"), Patch(facecolor="white", edgecolor="0.15", hatch="++", lw=0.6, label="Bluefin-21 search, 2014"),
            Patch(facecolor="white", edgecolor="0.15", hatch="\\\\", lw=0.6, label="Ocean Infinity 2018 (inferred)"), Patch(facecolor="white", edgecolor="0.15", hatch="xx", lw=0.6, label="Ocean Infinity 2025–26 (inferred)"),
            Line2D([], [], color="black", lw=0.8, label="7th arc (00:19:29, sea level)"), Line2D([], [], color="black", lw=1.1, ls=(0, (3, 1.6)), label="Planned Ocean Infinity area (inferred)")]
def _legH(handles, ncol): return 3.7*int(np.ceil(len(handles)/ncol))+3.0
def two_panel_frame(draw, legend_handles, ncol=2, xl=None, yl=None):
    xl = xl or XLW; yl = yl or YLW; legH = _legH(legend_handles, ncol)
    xr = xl[1]-xl[0]; yr = S.merc(yl[1])-S.merc(yl[0]); aw = 52.0; ah = aw*yr/xr; Hmm = ah+legH+12
    fig = plt.figure(figsize=(WID, Hmm*MM)); a1 = axmm(fig, 10.5, legH+8, aw, ah); a2 = axmm(fig, 10.5+aw+9, legH+8, aw, ah)
    for ax, D in ((a1, "D7"), (a2, "D10")): grid(ax, xl, yl); draw(ax, D); finish_axes(ax, xl, yl, xstep=4)
    a2.set_yticklabels([]); J.letter(a1, "(a)", dx=-0.01, dy=1.01); J.letter(a2, "(b)", dx=-0.01, dy=1.01)
    fig.legend(handles=legend_handles, loc="lower center", ncol=ncol, frameon=False, fontsize=6.6, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2, handlelength=2.6, labelspacing=0.25); return fig
def single_frame(draw, D, legend_handles, ncol=2, xl=None, yl=None):
    xl = xl or XLW; yl = yl or YLW; legH = _legH(legend_handles, ncol)
    xr = xl[1]-xl[0]; yr = S.merc(yl[1])-S.merc(yl[0]); aw = 108.0; ah = aw*yr/xr; Hmm = ah+legH+12
    fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 13, legH+8, aw, ah); grid(ax, xl, yl); draw(ax, D); finish_axes(ax, xl, yl, xstep=2)
    fig.legend(handles=legend_handles, loc="lower center", ncol=ncol, frameon=False, fontsize=6.6, bbox_to_anchor=(0.5, 0.0), columnspacing=1.2, handlelength=2.6, labelspacing=0.25); return fig
RB = {D: ranked_bands(D) for D in ("D7", "D10")}; PU = {D: unsearched_density(D) for D in ("D7", "D10")}; BB5 = {D: best_blocks(D) for D in ("D7", "D10")}
def draw_bands(ax, D):
    for (a_, sel, pos), col in sorted(zip(RB[D], BAND_GREY), key=lambda t: -t[0][0]):
        ax.contourf(S.gxc, S.YC, sel.astype(float), levels=[0.5, 1.5], colors=[col], zorder=1)
    searched_layers(ax); planned_arc(ax)
def bands_legend():
    return [Patch(facecolor=c, edgecolor="0.2", lw=0.4, label=f"Best {int(a_):,} km² of unsearched ground") for a_, c in zip(BANDS, BAND_GREY)] + searched_legend()
def _lab(Ds, i): return f"({'ab'[i]}) " if len(Ds) > 1 else ""
def _treat(Ds): return " ".join(f"{_lab(Ds, i)}00:19 data: {TXT[D]}." for i, D in enumerate(Ds))
_TAIL = "The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Mercator projection."
_EVID = lambda: f"Satellite and flight data (Davey model with the fuel model) combined with {DRIFT_TXT}, and the past searches evaluated with {DET_TXT}. "
def bands_caption(Ds=("D7", "D10")):
    t = "; ".join(f"{_lab(Ds, i)}" + ", ".join(f"{int(a_):,} km²: {100*pos:.1f} %" for a_, sel, pos in RB[D]) for i, D in enumerate(Ds))
    sm = " and ".join(f"{100*(1-_us(D)):.0f} % in {('('+'ab'[i]+')') if len(Ds) > 1 else 'this map'}" for i, D in enumerate(Ds))
    return ("Where to search next, ranked. The ground that has not been searched is divided into four nested bands by the probability of success per km², from the best 2,500 km² (black) to the best 30,000 km² (lightest grey). Each band includes the darker bands inside it. "
            "Ground that has been searched is shown white with hatching and is not ranked. Probability of success is the detection chance of a new search (0.9) times the remaining probability that the aircraft is inside the band, after the past searches. "
            f"Cumulative probability of success of each band: {t}. {_treat(Ds)} " + _EVID() +
            f"Ground that was covered by a search, in whole or in part, still holds {sm} of the remaining probability (searched and missed); it is not ranked here. " + _TAIL)
def draw_unsdens(ax, D):
    pu, _ = PU[D]
    for sh, col, lw in ((0.99, "#dcdcdc", 0.35), (0.90, "#a8a8a8", 0.5), (0.50, "#555555", 0.7)):
        k, _ = S.kept(pu, sh); d2 = np.where(k, pu, 0.0); lev = S.level(pu, sh); ax.contourf(S.gxc, S.YC, d2, levels=[lev, pu.max()*1.01], colors=[col], zorder=1); ax.contour(S.gxc, S.YC, d2, levels=[lev], colors=["#1a1a1a"], linewidths=lw, zorder=2)
    searched_layers(ax); planned_arc(ax)
def unsdens_legend():
    return [Patch(facecolor=c, edgecolor="#1a1a1a", lw=0.4, label=f"{p} % of the probability on unsearched ground") for p, c in ((50, "#555555"), (90, "#a8a8a8"), (99, "#dcdcdc"))] + searched_legend()
def unsdens_caption(Ds=("D7", "D10")):
    sh = " and ".join(f"{100*_us(D):.0f} % in {('('+'ab'[i]+')') if len(Ds) > 1 else 'this map'}" for i, D in enumerate(Ds))
    return ("Where the aircraft most likely is on ground that has not been searched. The remaining probability (after the past searches) is restricted to unsearched ground and rescaled to one; shading shows the smallest regions of unsearched ground holding 50, 90 and 99 % of it. "
            f"Ground that has been searched is shown white with hatching and is excluded. Ground with no coverage in any search holds {sh} of the remaining probability; the rest lies on ground that was covered in whole or in part (searched and missed). {_treat(Ds)} " + _EVID() + _TAIL)
def place_labels(ax, blocks):
    """Numbered circles beside each block with a thin leader line; positions chosen so that no two labels are closer than 1.0 degree."""
    placed = []; xl, yl = XLW, (S.merc(YLW[0]), S.merc(YLW[1])); ang = np.deg2rad(np.arange(0, 360, 30))
    for b in blocks:
        cx, cy = b["cx"], b["cy"]; choice = (cx, cy, 0.0)
        for rad in (0.0, 0.9, 1.5, 2.1, 2.7):
            cands = [(cx+rad*np.cos(a_), cy+rad*np.sin(a_)) for a_ in (ang if rad > 0 else [0.0])]
            ok = [(x, y) for x, y in cands if xl[0]+0.5 < x < xl[1]-0.5 and yl[0]+0.5 < y < yl[1]-0.5 and all(np.hypot(x-px, y-py) >= 1.0 for px, py in placed)]
            if ok: choice = (ok[0][0], ok[0][1], rad); break
        x, y, rad = choice; placed.append((x, y))
        if rad > 0: ax.plot([cx, x], [cy, y], color="black", lw=0.5, zorder=12)
        ax.text(x, y, str(b["rank"]), fontsize=7, ha="center", va="center", zorder=13, bbox=dict(boxstyle="circle,pad=0.12", fc="white", ec="black", lw=0.6))
def draw_blocks(ax, D):
    pu, _ = PU[D]; k, _ = S.kept(pu, 0.99); ax.contourf(S.gxc, S.YC, np.where(k, pu, 0.0), levels=[S.level(pu, 0.99), pu.max()*1.01], colors=["#e4e4e4"], zorder=1)
    searched_layers(ax); planned_arc(ax)
    for b in BB5[D]:
        bp = grid_path(b["mask"]); ax.add_patch(PathPatch(bp, fc="#cfcfcf", ec="none", alpha=0.0, zorder=9)); ax.add_patch(PathPatch(bp, fc="none", ec="white", lw=2.8, zorder=10)); ax.add_patch(PathPatch(bp, fc="none", ec="black", lw=1.3, zorder=11))
        ys, xs = np.where(b["mask"]); b["cx"], b["cy"] = float(np.mean(S.gxc[xs])), S.merc(float(np.mean(S.gyc[ys])))
    place_labels(ax, BB5[D])
def blocks_legend():
    return [Patch(facecolor="#e4e4e4", edgecolor="0.3", lw=0.4, label="99 % of the probability on unsearched ground"), Line2D([], [], color="black", lw=1.3, label="Best blocks of unsearched ground, 7,500 km² each, numbered in order")] + searched_legend()
def blocks_caption(Ds=("D7", "D10")):
    def seg(D):
        return "; ".join(f"{b['rank']}: {100*b['pos']:.1f} % ({b['width_nm']} × {b['length_nm']} NM, {-b['lat_from']:.1f}–{-b['lat_to']:.1f} °S)" for b in BB5[D]) + f"; all five together {100*BB5[D][-1]['cum']:.1f} %"
    segs = ". ".join(f"{_lab(Ds, i)}{seg(D)}" for i, D in enumerate(Ds))
    return ("The five best blocks of unsearched ground for a new search, chosen one after another: each block is a rectangle parallel to the 7th arc with an area of 7,500 km² (within 3 %), at least 95 % unsearched, chosen to hold the most remaining probability without overlapping the blocks already chosen. "
            f"Probability of success of each block (detection chance 0.9): {segs}. Light grey shows the smallest region holding 99 % of the remaining probability on unsearched ground; ground that has been searched is shown white with hatching. Numbers beside the blocks give the order of choice; thin lines join a number to its block. {_treat(Ds)} " + _EVID() + _TAIL)

# ------------------------------------------------------------------ detection model figure (ATSB classes)
cover = (Fz["p2"] >= 0.5).astype(float); qcell = 0.95*(1-Fz["f_fig"].astype(float))+0.70*Fz["f_fig"].astype(float)
blk = lambda a: a.reshape(nr, 5, nc, 5).mean(axis=(1, 3)); cov_b = blk(cover); q_b = blk(qcell*cover)/np.maximum(cov_b, 1e-9); mask_b = cov_b >= 0.5
LATc = S.gyc[r0:r0+nr]; LONc = S.gxc[c0:c0+nc]
PD_ALL = 1.0 - PL.PG[HK]                                  # probability that the four searches together detect a wreck lying at the cell centre
d_s = 100*(S.DENS_RES[("D7", "drift", HK)] - S.DENS_RES[("D7", "drift", "fixed")]); ds_sub = d_s[r0:r0+nr, c0:c0+nc]; DS_MAX = float(np.abs(ds_sub).max())
XL3, YL3 = (85.4, 96.0), (-40.3, -32.5)
def three_panel():
    xr = XL3[1]-XL3[0]; yr = S.merc(YL3[1])-S.merc(YL3[0]); aw = 33.5; ah = aw*yr/xr; bot = 15.0; Hmm = ah+bot+6
    fig = plt.figure(figsize=(WID, Hmm*MM)); axs = [axmm(fig, 11+i*(aw+4.0), bot, aw, ah) for i in range(3)]
    ext_x = np.r_[LONc-0.0125, LONc[-1]+0.0125]; ext_y = np.r_[S.merc(LATc-0.0125), S.merc(LATc[-1]+0.0125)]
    cm_a = LinearSegmentedColormap.from_list("qa", ["#000000", "#7a7a7a", "#f4f4f4"]); cm_b = LinearSegmentedColormap.from_list("pb", ["#f4f4f4", "#8a8a8a", "#000000"]); cm_c = LinearSegmentedColormap.from_list("dc", ["#000000", "#9a9a9a", "#e6e6e6", "#ffffff"])
    for ax in axs: grid(ax, XL3, YL3)
    ima = axs[0].pcolormesh(ext_x, ext_y, np.ma.masked_where(~mask_b, q_b), cmap=cm_a, norm=Normalize(0.70, 0.95), rasterized=True, zorder=2)
    imb = axs[1].pcolormesh(S.gxc, S.YC, np.ma.masked_where(PD_ALL < 0.005, PD_ALL), cmap=cm_b, norm=Normalize(0.0, 0.95), shading="nearest", rasterized=True, zorder=2)
    lim = float(np.ceil(DS_MAX*1000/5)*5/1000)
    imc = axs[2].pcolormesh(ext_x, ext_y, np.ma.masked_where(np.abs(ds_sub) < 0.02*lim, ds_sub), cmap=cm_c, norm=Normalize(-lim, lim), rasterized=True, zorder=2)
    for ax in axs: ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.7, zorder=8); finish_axes(ax, XL3, YL3, xstep=4, ystep=2, fs=6.5)
    for ax in axs[1:]: ax.set_yticklabels([])
    for ax, l in zip(axs, "abc"): J.letter(ax, f"({l})", dx=-0.01, dy=1.01)
    for ax, im, lab, tk in ((axs[0], ima, "ATSB detection probability,\nATSB Phase 2 ground", [0.70, 0.80, 0.90]), (axs[1], imb, "Detection probability,\nall four searches", [0, 0.5, 0.95]), (axs[2], imc, "Change in probability\n(percentage points)", [-lim, 0, lim])):
        pos = ax.get_position(); cax = fig.add_axes([pos.x0+0.08*pos.width, 8.2*MM/(Hmm*MM), 0.84*pos.width, 2.4*MM/(Hmm*MM)]); cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_ticks(tk); cb.ax.tick_params(length=2, width=0.4, labelsize=6, pad=1); cb.set_label(lab, fontsize=6.5, labelpad=1)
    return fig
CAP3 = ("Detection probabilities used for the seabed searches. (a) Detection probability on the ground covered by the ATSB search (2014 to 2017): the ATSB rated high-confidence sonar coverage as more than 95 % likely to detect the debris field (0.95 is used) and lower-confidence coverage as 70 % on average (range 50 to 90 %); "
        "the share of lower-confidence coverage in each 0.025° cell is taken from the ATSB map of lower-probability-of-detection areas; the average over the covered ground is 0.944, which agrees with the 0.945 obtained from the printed percentages of the ATSB report (97.4 % high confidence, 2.1 % lower confidence and 0.5 % data gaps over the whole area; ATSB, 2017, Figure 73, p. 96). Data gaps and unsearched ground have zero detection probability and are not shaded. "
        "(b) Probability that the four searches together (ATSB 2014 to 2017, Bluefin-21 2014, Ocean Infinity 2018 and 2025 to 2026) detect a wreck lying at each place. The ATSB did not rate the Bluefin-21 and Ocean Infinity searches: the high-confidence value 0.95 is applied to the ground they covered, and the Ocean Infinity coverage is the reported area (0.889 of the traced 2018 outline, 0.7808 of the traced 2025 to 2026 band), which is inferred, not official. "
        f"(c) Change in the remaining probability of impact, in percentage points of the total in each 0.025° cell, when the ATSB detection probabilities replace the earlier fixed set of values (0.945 on the ATSB ground, 0.9 on the others, and 0.05 of wrecks assumed unfindable): satellite and flight data (00:19 data: both burst timing offsets only) combined with the 35-item drift model and the absence of finds on populated Australian coasts, smoothed (Gaussian, 12 nautical miles along and 3 across the 7th arc). Dark cells lose probability and light cells gain it; the largest change is {DS_MAX:.3f} percentage points. The black curve is the 7th arc at sea level. Mercator projection.")
WORK3 = ("Source: ATSB 2017, The Operational Search for MH370 (AE-2014-054), pp. 95–96 and Figure 73 (printed percentages by area: red 98.7/1.1/0.2, orange 91.5/7.8/0.7, yellow 97.8/1.1/1.1, purple 97.9/1.5/0.6, combined 97.4/2.1/0.5 high/lower/gaps); definitions: high confidence > 95 %, lower confidence 70 % on average (range 50–90 %), data gaps 0 %. "
         "Fields: spatial-fields-v2 (0.005° grid averaged to the 0.025° map grid over ATSB Phase 2 ground with coverage ≥ 0.5); P_D = 0.95 (1 − f) + 0.70 f. Panel (b): 1 − P(no find) at the cell centre, P(no find) = Π(1 − P_D,k) over Phase 2, Bluefin-21 (0.95 × coverage), Ocean Infinity 2018 (0.95 × 0.889 × traced coverage) and 2025–26 (0.95 × 0.7808 × traced coverage). "
         "Panel (c): D7 (both timings only) × 35-item drift × populated-coast Australian non-finds; ATSB model (ρ = 0) minus earlier fixed model (Phase 2 0.945, others 0.9, ρ 0.05 flat); each residual density normalised to 1. Replaces the 22 Nov three-panel figure, which used an unfindable share scaled by a terrain weight that the ATSB does not support. Not independently reviewed.")

# ------------------------------------------------------------------ pre-search combined PDF (satellite, flight, drift and Australian no-finds)
LAYER_STY = {"p2": dict(color="0.35", lw=0.5, ls="-"), "bf": dict(color="0.35", lw=0.5, ls=(0, (1, 1.2))), "oi2018": dict(color="0.35", lw=0.5, ls=(0, (4, 1.6))), "oi2025": dict(color="black", lw=0.6, ls=(0, (5, 1.2, 1, 1.2)))}
def layer_lines(ax):
    for k, st in LAYER_STY.items(): ax.add_patch(PathPatch(S.LAYERS[k], fc="none", ec=st["color"], lw=st["lw"], ls=st["ls"], zorder=5))
def draw_pre(ax, D, ev="drift", xl=XLR, yl=YLR, xstep=2):
    pr = S.DENS_PRE[(D, ev)]; grid(ax, xl, yl)
    for sh, col, lw in ((0.99, "#dcdcdc", 0.35), (0.90, "#a8a8a8", 0.5), (0.50, "#6a6a6a", 0.7)):
        k, _ = S.kept(pr, sh); d2 = np.where(k, pr, 0.0); lev = S.level(pr, sh)
        ax.contourf(S.gxc, S.YC, d2, levels=[lev, pr.max()*1.01], colors=[col], zorder=1); ax.contour(S.gxc, S.YC, d2, levels=[lev], colors=["#2b2b2b"], linewidths=lw, zorder=2)
    layer_lines(ax); ax.plot(S.LO7, S.merc(S.LA7), color="black", lw=0.9, zorder=8); finish_axes(ax, xl, yl, xstep=xstep)
def pre_legend():
    h = [Patch(facecolor=c, edgecolor="#2b2b2b", lw=0.5, label=f"{p} % of probability") for p, c in ((50, "#6a6a6a"), (90, "#a8a8a8"), (99, "#dcdcdc"))]
    h += [Line2D([], [], color="black", lw=0.9, label="7th arc (00:19:29, sea level)")]
    h += [Line2D([], [], label="ATSB search, 2014–2017", **LAYER_STY["p2"]), Line2D([], [], label="Bluefin-21 search, 2014", **LAYER_STY["bf"]),
          Line2D([], [], label="Ocean Infinity 2018 (inferred)", **LAYER_STY["oi2018"]), Line2D([], [], label="Ocean Infinity 2025–26 searched (inferred)", **LAYER_STY["oi2025"])]
    return h
def pre_single(D):
    xr = XLR[1]-XLR[0]; yr = S.merc(YLR[1])-S.merc(YLR[0]); aw = 112.0; ah = aw*yr/xr; Hmm = ah+24+5
    fig = plt.figure(figsize=(WID, Hmm*MM)); ax = axmm(fig, 12, 24, aw, ah); draw_pre(ax, D)
    fig.legend(handles=pre_legend(), loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.6, handlelength=2.6, labelspacing=0.3); return fig
def pre_double(Da="D7", Db="D10"):
    xr = XLR[1]-XLR[0]; yr = S.merc(YLR[1])-S.merc(YLR[0]); aw = 52.0; ah = aw*yr/xr; legH = 19; Hmm = ah+legH+11
    fig = plt.figure(figsize=(WID, Hmm*MM)); a1 = axmm(fig, 10.5, legH+6, aw, ah); a2 = axmm(fig, 10.5+aw+9, legH+6, aw, ah)
    draw_pre(a1, Da, xstep=4); draw_pre(a2, Db, xstep=4); a2.set_yticklabels([]); J.letter(a1, "(a)", dx=-0.01, dy=1.01); J.letter(a2, "(b)", dx=-0.01, dy=1.01)
    fig.legend(handles=pre_legend(), loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 0.0), columnspacing=1.6, handlelength=2.6, labelspacing=0.3); return fig
def pre_caption_single(D):
    a = SR(D, "drift", "before searches"); c = SR(D, "core", "before searches"); b = SR(D, "drift", "after searches", HK)
    thin = (f" The estimate rests on {round(a.kish_ess):,} effective samples, so the outer regions are approximate.") if a.kish_ess < 10000 else ""
    return (f"Impact position of the aircraft before the seabed searches are taken into account, from the satellite and flight data (Davey model with the fuel model; 00:19 data: {TXT[D]}) combined with {DRIFT_TXT}. "
            f"Shading shows the smallest regions holding 50, 90 and 99 % of the probability. The 90 % region covers {k100(a.area90_km2)} km² (satellite and flight data alone: {k100(c.area90_km2)} km²). Median latitude {a.median_S:.2f} °S ({c.median_S:.2f} °S without the drift model). "
            "Thin lines show the traced search areas of the Australian Transport Safety Bureau (ATSB, 2014–2017), of the Bluefin-21 vehicle (2014) and of Ocean Infinity (2018 and 2025–26); the two Ocean Infinity areas are inferred from vessel tracks and published maps, not official. "
            f"The solid curve is the 7th arc at sea level. {100*b.searched_share_before:.0f} % of this probability lies on searched ground (weighted by the fraction of ground covered).{thin} The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Mercator projection.")
def pre_caption_double():
    a7 = SR("D7", "drift", "before searches"); c7 = SR("D7", "core", "before searches"); a10 = SR("D10", "drift", "before searches"); c10 = SR("D10", "core", "before searches")
    b7 = SR("D7", "drift", "after searches", HK); b10 = SR("D10", "drift", "after searches", HK)
    return (f"Impact position of the aircraft before the seabed searches are taken into account, from the satellite and flight data (Davey model with the fuel model) combined with {DRIFT_TXT}. "
            f"(a) 00:19 data: {TXT['D7']}; the 90 % region covers {k100(a7.area90_km2)} km² (without the drift model: {k100(c7.area90_km2)} km²); median latitude {a7.median_S:.2f} °S ({c7.median_S:.2f} °S without the drift model). "
            f"(b) 00:19 data: {TXT['D10']}; {k100(a10.area90_km2)} km² ({k100(c10.area90_km2)} km² without the drift model); median latitude {a10.median_S:.2f} °S ({c10.median_S:.2f} °S without); this estimate rests on {int(a10.kish_ess):,} effective samples, so its outer regions are approximate. "
            "Shading shows the smallest regions holding 50, 90 and 99 % of the probability. Thin lines show the traced search areas of the Australian Transport Safety Bureau (ATSB, 2014–2017), of the Bluefin-21 vehicle (2014) and of Ocean Infinity (2018 and 2025–26); the two Ocean Infinity areas are inferred, not official. "
            f"The solid curve is the 7th arc at sea level. Of the probability, {100*b7.searched_share_before:.0f} % in (a) and {100*b10.searched_share_before:.0f} % in (b) lies on searched ground (weighted by the fraction of ground covered). The drift model is the first score of the final run and is not independently reviewed; this is not the final result. Mercator projection.")
def pre_working(tag):
    return ("Source: Davey model with the fuel model, end-of-flight hand-off of 7 Nov 2026 (501,102 samples); weight = hand-off weight × drift likelihood. Drift: 35 items (Saint-Luce removed), identity weights 1.0/0.98/0.9/0.7/0.5, delay 20 d, GlobCurrent and GLORYS12 at equal prior weight, interpolated from the 6 nearest of 140 release points; "
            "Australian non-finds: populated-coast ratio 1.0 (cities and inner regional), outer regional 0.3, remote 0 (a declared alternative, not the headline). Density: weighted histogram in an arc-aligned frame (5 NM along, 2 NM across), Gaussian 12 NM along and 3 NM across, 0.025° grid; smallest regions; fragments below 1,000 km² omitted from the drawing. "
            "Search outlines: ATSB Phase 2 and Ocean Infinity 2018 at coverage ≥ 0.5, Bluefin-21 display polygon, Ocean Infinity 2025–26 inferred band (grade C). Reproduces the 21 Nov drift-thread regions (D7 90 % region 115,155 km², Kish effective sample size 40,942; D10 99 % region 155,234 km²). " + tag + " Not independently reviewed.")

if __name__ == "__main__":
    made = []
    if os.environ.get("INSET_ONLY"):
        f = residual_single_inset("D10"); made += J.save_jon(f, "residual-pdf-holland-bias-inset-notch-35-items-australian-no-finds", inset_caption("D10"), resid_working("D10"), outdir=OUTF); plt.close(f)
        for p in made:
            if p.endswith(".png"): print(os.path.basename(p), J.greyscale_check(p))
        raise SystemExit(0)
    f = residual_double("D7", "D10"); made += J.save_jon(f, "residual-pdf-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds", resid_caption_double(), resid_working("D7").replace("Treatment D7", "(a) timing only (D7); (b) Holland bias on both frequencies (D10); treatment (a)"), outdir=OUTF); plt.close(f)
    for D, nm in (("D7", "timing-only"), ("D10", "holland-bias")):
        f = residual_single(D); made += J.save_jon(f, f"residual-pdf-{nm}-35-items-australian-no-finds", resid_caption_single(D), resid_working(D), outdir=OUTF); plt.close(f)
    f = residual_single_inset("D10"); made += J.save_jon(f, "residual-pdf-holland-bias-inset-notch-35-items-australian-no-finds", inset_caption("D10"), resid_working("D10"), outdir=OUTF); plt.close(f)
    f = box_double(); made += J.save_jon(f, "best-box-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds", box_caption_double(), WORK_BOX + " (a) = timing only (D7); (b) = Holland bias on both frequencies (D10).", outdir=OUTF); plt.close(f)
    for D, nm in (("D7", "timing-only"), ("D10", "holland-bias")):
        f = box_single(D); made += J.save_jon(f, f"best-box-{nm}-35-items-australian-no-finds", box_caption_single(D), WORK_BOX + f" Treatment {D}.", outdir=OUTF); plt.close(f)
    f = pre_double(); made += J.save_jon(f, "combined-impact-pdf-two-panel-timing-only-and-holland-bias-35-items-australian-no-finds", pre_caption_double(), pre_working("(a) timing only (D7); (b) Holland bias on both frequencies (D10)."), outdir=OUTF); plt.close(f)
    for D, nm in (("D7", "timing-only"), ("D10", "holland-bias")):
        f = pre_single(D); made += J.save_jon(f, f"combined-impact-pdf-{nm}-35-items-australian-no-finds", pre_caption_single(D), pre_working(f"Treatment {D}."), outdir=OUTF); plt.close(f)
    WN = {"bands": (" Ranking: unsearched cells ordered by smoothed residual density per km²; bands are the first 2,500, 7,500, 15,000 and 30,000 km² of that order; scored exactly (0.9 × residual sample mass in the band)."),
          "unsdens": (" Residual weights of samples on unsearched cells only (cell centre on no searched layer), density as the other maps, restricted to unsearched cells and rescaled to one."),
          "blocks": (" Blocks chosen greedily with the previous blocks treated as searched; rank 1 equals the best box of the best-box map.")}
    NEWMAPS = (("bands", "where-to-search-ranked-bands", draw_bands, bands_legend, bands_caption), ("unsdens", "where-to-search-unsearched-ground-probability-regions", draw_unsdens, unsdens_legend, unsdens_caption),
               ("blocks", "where-to-search-five-best-blocks", draw_blocks, blocks_legend, blocks_caption))
    for key, nm, dr, lg, cp in NEWMAPS:
        f = two_panel_frame(dr, lg()); made += J.save_jon(f, nm + "-two-panel-timing-only-and-holland-bias", cp(), WORK_BOX + WN[key] + " (a) timing only (D7); (b) Holland bias on both frequencies (D10).", outdir=OUTF); plt.close(f)
        for D, dn in (("D7", "timing-only"), ("D10", "holland-bias")):
            f = single_frame(dr, D, lg()); made += J.save_jon(f, f"{nm}-{dn}", cp((D,)), WORK_BOX + WN[key] + f" Treatment {D}.", outdir=OUTF); plt.close(f)
    rows = [dict(treatment=D, kind="five best blocks", **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in b.items() if k not in ("mask", "cx", "cy")}) for D in ("D7", "D10") for b in BB5[D]]
    rows += [dict(treatment=D, kind="ranked band", rank=i+1, area_km2=a_, pos=pos) for D in ("D7", "D10") for i, (a_, sel, pos) in enumerate(RB[D])]
    pd.DataFrame(rows).to_csv(OUT/"where-to-search-ranked-blocks-and-bands-2026-11-22.csv", index=False)
    if True:
        f = three_panel(); made += J.save_jon(f, "detection-model-three-panel-position-dependent-detection", CAP3, WORK3, outdir=OUTF); plt.close(f)
    for p in made:
        if p.endswith(".png"): print(os.path.basename(p), J.greyscale_check(p))
