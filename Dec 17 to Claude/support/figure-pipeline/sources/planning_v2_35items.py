#!/usr/bin/env python3
"""Planning v2 (17 Nov 2026): best box of unsearched ground, probability of success against area, value of a second look, your 50 % thought experiment.
Usage: python planning_v2.py <workdir> <outdir> analysis|lib      (figures: planning_v2_figures.py)
Needs searched_residual_maps.py (same folder). Detection chance of a new search P_D = 0.9 (Davey eq. 11.2).
Scoring: probability of success of a region = P_D x (sum of the residual sample weights inside the region): exact for the model, no smoothing.
Regions are CHOSEN on the smoothed residual density (best cells) or on the raw sample mass per cell (boxes); the split test chooses on one half of the
samples (even or odd seed) and scores on the other half."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
WORK = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
STAGE = sys.argv[3] if len(sys.argv) > 3 else "analysis"
sys.argv = [sys.argv[0], str(WORK), str(OUT)]
sys.path.insert(0, str(WORK))
import searched_residual_maps as S
from matplotlib.path import Path as MPath
from scipy.ndimage import distance_transform_edt

PD = 0.9; AREA = 7500.0; NM_KM = S.NM_KM; MIN_UNS = 0.95
gj = json.load(open(WORK / "oi.geojson"))
feat = [f for f in gj["features"] if f["properties"]["id"] == "OI2025_inferred_next_area"][0]
PLAN = MPath(np.array(feat["geometry"]["coordinates"][0][0]))
inside_plan_samples = PLAN.contains_points(np.c_[S.lon_n, S.lat_n])
plan_cells = PLAN.contains_points(np.c_[S.GX.ravel(), S.GY.ravel()]).reshape(S.GX.shape); plan_area_grid = float(S.CELL_KM2[plan_cells].sum())
s_in = S.GS[plan_cells]; band_len_nm = float(s_in.max() - s_in.min()); band_w_nm = float(S.CELL_NM2[plan_cells].sum() / band_len_nm)
STRIP_W = band_w_nm; STRIP_L = (AREA / NM_KM ** 2) / STRIP_W

def P_parts(la, lo, model):
    la = la.ravel(); lo = lo.ravel()
    c = {k: S.bilin(a, g[0], g[1], g[2], la, lo) for k, (a, g) in S.COV.items()}
    if model == "simple":
        d = [0.95 * c["p2"], 0.9 * c["bf"], 0.9 * S.F_OI["oi2018"] * c["oi2018"], 0.9 * S.F_OI["oi2025"] * c["oi2025"]]
        m = np.prod([1 - x for x in d], axis=0); rho = np.zeros(m.shape)
    elif model == "fixed":
        d = [0.945 * c["p2"], 0.9 * c["bf"], 0.9 * S.F_OI["oi2018"] * c["oi2018"], 0.9 * S.F_OI["oi2025"] * c["oi2025"]]
        m = np.prod([1 - x for x in d], axis=0); rho = np.full(m.shape, 0.05)
    else:
        g = {k: S.bilin(a, *S.G5, la, lo) for k, a in S.G.items()}; g["w"] = g.pop("w1") + 1.0
        d = [0.95 * (g["p2"] - g["p2f_fig"]) + 0.70 * g["p2f_fig"], 0.9 * c["bf"], 0.9 * g["oi2018"], 0.9 * g["oi2025"]]
        m = np.prod([1 - x for x in d], axis=0); rho = 0.05 * np.minimum(g["w"], 19.0)
    return m, rho, c
PG = {}; RHOG = {}; FS = {}; US = {}
for k in ("fixed", "variable", "simple"):
    m, rho, c = P_parts(S.GY, S.GX, k); PG[k] = (rho + (1 - rho) * m).reshape(S.GX.shape); RHOG[k] = rho.reshape(S.GX.shape)
    if k == "fixed": CG = {kk: v.reshape(S.GX.shape) for kk, v in c.items()}
    ms, rs, _ = P_parts(S.lat_n, S.lon_n, k); Ps = rs + (1 - rs) * ms; US[k] = Ps >= 1 - 1e-9
    FS[k] = np.where(US[k], 1.0, np.clip((Ps - rs) / np.maximum(Ps, 1e-12), 0, 1))     # second-look factor at each sample (option B)
UNS = {k: PG[k] >= 1 - 1e-9 for k in PG}
def FG(k): return np.where(UNS[k], 1.0, np.clip((PG[k] - RHOG[k]) / np.maximum(PG[k], 1e-12), 0, 1))    # second-look factor per cell (option B)

NY, NX = S.GX.shape; DXG = S.gxc[1] - S.gxc[0]; DYG = S.gyc[1] - S.gyc[0]
IX = np.round((S.lon_n - S.gxc[0]) / DXG).astype(int); IY = np.round((S.lat_n - S.gyc[0]) / DYG).astype(int)
ON = (IX >= 0) & (IX < NX) & (IY >= 0) & (IY < NY); FLAT = (IY * NX + IX)[ON]
def rawcell(w, f=None):
    ww = (w if f is None else w * f)[ON]; return np.bincount(FLAT, weights=ww, minlength=NY * NX).reshape(NY, NX)
def raw_pos(msk, w, f=None): return PD * float(rawcell(w, f)[msk].sum())

def best_cells(p, allowed, area=AREA):
    idx = np.flatnonzero(allowed.ravel()); dens = (p.ravel()[idx] / S.CELL_KM2.ravel()[idx]); order = idx[np.argsort(-dens)]
    ca = np.cumsum(S.CELL_KM2.ravel()[order]); k = np.searchsorted(ca, area)
    sel = np.zeros(p.size, bool); sel[order[:k]] = True
    return sel.reshape(p.shape), float(p.ravel()[order[:k]].sum())
def gain_curve(p, allowed, areas, w, f=None):
    idx = np.flatnonzero(allowed.ravel()); dens = p.ravel()[idx] / S.CELL_KM2.ravel()[idx]; order = idx[np.argsort(-dens)]
    ca = np.cumsum(S.CELL_KM2.ravel()[order]); cm = np.cumsum(rawcell(w, f).ravel()[order]); return PD * np.interp(areas, ca, cm)
def arc_raster(vals):
    h, _, _ = np.histogram2d(S.GDIST.ravel(), S.GS.ravel(), bins=[S.DB, S.SB], weights=vals.ravel()); return h
def integ(h): return np.pad(np.cumsum(np.cumsum(h, 0), 1), ((1, 0), (1, 0)))
def winsum(ii, nd, ns): return ii[nd:, ns:] - ii[:-nd, ns:] - ii[nd:, :-ns] + ii[:-nd, :-ns]
AT_II = integ(arc_raster(S.CELL_KM2))
def best_box(m_cell, uns, min_uns=MIN_UNS, area=AREA):
    """Rectangle in the arc frame (parallel to the 7th arc), width 6-48 NM, area within 3 % of 7,500 km2, at least min_uns unsearched; scored on unsearched cells only."""
    M = integ(arc_raster(m_cell * uns)); AU = integ(arc_raster(S.CELL_KM2 * uns)); table = []; best = None
    for nd in range(3, 25):
        ns = max(int(round(area / NM_KM ** 2 / (2 * nd) / 5.0)), 1)
        if nd >= M.shape[0] - 1 or ns >= M.shape[1] - 1: continue
        wm = winsum(M, nd, ns); wa = winsum(AU, nd, ns); wt = winsum(AT_II, nd, ns)
        base = (wt > 0.97 * area) & (wt < 1.03 * area); ok = base & (wa >= min_uns * wt); row = dict(width_nm=2 * nd, length_nm=5 * ns)
        for tag, msk in (("free", base), ("min_uns", ok)):
            if msk.any():
                v = np.where(msk, wm, -1); i, j = np.unravel_index(np.argmax(v), v.shape)
                row[f"mass_{tag}"] = float(wm[i, j]); row[f"uns_share_{tag}"] = float(wa[i, j] / wt[i, j]); row[f"area_{tag}"] = float(wt[i, j]); row[f"win_{tag}"] = (i, j, nd, ns)
            else: row[f"mass_{tag}"] = np.nan
        table.append(row)
        if row["mass_min_uns"] == row["mass_min_uns"] and (best is None or row["mass_min_uns"] > best["mass_min_uns"]): best = row
    i, j, nd, ns = best["win_min_uns"]; d0, d1, s0, s1 = S.DB[i], S.DB[i + nd], S.SB[j], S.SB[j + ns]
    mask = (S.GS >= s0) & (S.GS < s1) & (S.GDIST >= d0) & (S.GDIST < d1)
    return mask, best, pd.DataFrame(table)
def select_box(w, uns): return best_box(rawcell(w), uns)
def best_strip_old(p, allowed):
    h = arc_raster(p * allowed); nd = int(round(STRIP_W / 2.0)); ns = int(round(STRIP_L / 5.0)); win = winsum(integ(h), nd, ns)
    i, j = np.unravel_index(np.argmax(win), win.shape); d0, d1 = S.DB[i], S.DB[i + nd]; s0, s1 = S.SB[j], S.SB[j + ns]
    return (S.GS >= s0) & (S.GS < s1) & (S.GDIST >= d0) & (S.GDIST < d1)
def centroid(mask, w):
    r = rawcell(w); ww = r * mask; return float((ww * S.GY).sum() / ww.sum()), float((ww * S.GX).sum() / ww.sum())
SEED = S.z["seed"].astype(int); HALF = {0: SEED % 2 == 0, 1: SEED % 2 == 1}
DY = 0.025 * 111.19; DX = 0.025 * 111.19 * np.cos(np.radians(36.0))
LAYER_DIST = {k: distance_transform_edt(~(CG[k] > 0), sampling=(DY, DX)) for k in ("p2", "bf", "oi2018", "oi2025")}

if STAGE == "analysis":
    rows = []; boxw = []; verif = []; gain = []
    areas = np.array([1000, 2500, 5000, 6185, 7500, 10000, 15000, 20000, 30000, 40000, 60000], float)
    for D in ("D7", "D8", "D10"):
        for ev in ("core", "drift", "finds"):
            for pdk in ("fixed", "variable", "simple"):
                wres = S.RES[(D, ev, pdk)]; p = S.DENS_RES[(D, ev, pdk)]; uns = UNS[pdk]; f = FG(pdk); fs = FS[pdk]; one = np.ones_like(uns); sm = S.SUM[(S.SUM.treatment == D) & (S.SUM.evidence == ev) & (S.SUM.detection == pdk)].iloc[0]
                ins = inside_plan_samples
                m_in = float(wres[ins].sum()); se = float(np.sqrt(np.sum(wres ** 2 * (ins - m_in) ** 2)))
                c_sel, c_cm = best_cells(p, uns); a_sel, _ = best_cells(p, one); b_sel, _ = best_cells(p * f, one); bx_mask, bx, bx_tab = select_box(wres, uns); bxm = bx_mask & uns
                strip = best_strip_old(p, uns); s_tot = float(S.CELL_KM2[strip].sum()); s_uns = float(S.CELL_KM2[strip & uns].sum())
                pre = S.DENS_PRE[(D, ev)]; s_sel, s_mass = best_cells(pre, ~uns); u_sel, u_mass = best_cells(pre, uns)
                cv = {k: [] for k in ("cells", "box", "any", "plan", "optB")}
                for h in (0, 1):
                    wa = S.norm(wres * HALF[h]); wb = S.norm(wres * HALF[1 - h]); pa = S.density(wa)
                    cs, _ = best_cells(pa, uns); asl, _ = best_cells(pa, one); bs, _ = best_cells(pa * f, one); bma, _, _ = select_box(wa, uns)
                    cv["cells"].append(raw_pos(cs, wb)); cv["any"].append(raw_pos(asl, wb)); cv["optB"].append(raw_pos(bs, wb, fs)); cv["box"].append(raw_pos(bma & uns, wb)); cv["plan"].append(PD * float(wb[ins].sum()))
                cb_lat, cb_lon = centroid(bxm, wres); cc_lat, cc_lon = centroid(c_sel, wres)
                pos_c = raw_pos(c_sel, wres); pos_a = raw_pos(a_sel, wres); pos_b = raw_pos(b_sel, wres, fs)
                rows.append(dict(treatment=D, evidence=ev, detection=pdk,
                    pos_planned=PD * m_in, pos_planned_se=PD * se, pos_planned_split=float(np.mean(cv["plan"])),
                    pos_best_cells_unsearched=pos_c, pos_best_cells_split=float(np.mean(cv["cells"])), pos_best_cells_smoothed_density=PD * c_cm,
                    pos_best_box=raw_pos(bxm, wres), pos_best_box_split=float(np.mean(cv["box"])), box_width_nm=bx["width_nm"], box_length_nm=bx["length_nm"], box_area_km2=bx["area_min_uns"], box_unsearched_share=bx["uns_share_min_uns"],
                    box_centroid_lat=cb_lat, box_centroid_lon=cb_lon, cells_centroid_lat=cc_lat, cells_centroid_lon=cc_lon,
                    old_strip_total_area_km2=s_tot, old_strip_unsearched_area_km2=s_uns, old_strip_pos_unsearched_only=raw_pos(strip & uns, wres), old_strip_pos_all_ground_in_rectangle=raw_pos(strip, wres),
                    pos_any_ground_flat_pd=pos_a, pos_any_ground_flat_pd_split=float(np.mean(cv["any"])), share_any_ground_best_on_searched=float(1 - S.CELL_KM2[a_sel & uns].sum() / S.CELL_KM2[a_sel].sum()),
                    breakeven_second_pass_detection=pos_c / pos_a,
                    pos_any_ground_option_b=pos_b, pos_any_ground_option_b_split=float(np.mean(cv["optB"])), share_option_b_best_on_searched=float(1 - S.CELL_KM2[b_sel & uns].sum() / S.CELL_KM2[b_sel].sum()),
                    prior_density_ratio_best_searched_over_best_unsearched=float((s_mass / S.CELL_KM2[s_sel].sum()) / (u_mass / S.CELL_KM2[u_sel].sum())),
                    p_miss_median_on_phase2=float(np.median(PG[pdk][(CG["p2"] > 0.99)])), second_pass_factor_median_on_phase2=float(np.median(f[(CG["p2"] > 0.99)])),
                    searched_and_missed_share=float(sm.searched_share_after), p_search_misses=float(sm.probability_search_misses), kish_ess_residual=float(S.kish(wres))))
                bx_tab.insert(0, "treatment", D); bx_tab.insert(1, "evidence", ev); bx_tab.insert(2, "detection", pdk); boxw.append(bx_tab.drop(columns=[c for c in bx_tab.columns if c.startswith("win_")]))
                for tag, ff, alw, pp in (("unsearched_only", None, uns, p), ("all_ground_option_b", fs, one, p * f), ("all_ground_flat", None, one, p)):
                    for a_, c_ in zip(areas, gain_curve(pp, alw, areas, wres, ff)): gain.append(dict(treatment=D, evidence=ev, detection=pdk, ranking=tag, area_km2=a_, pos=c_))
                print(D, ev, pdk, "planned %.4f box %.4f (split %.4f; %d x %d NM, uns %.3f) cells %.4f (split %.4f) strip16Nov-all-ground %.4f -> unsearched-only %.4f [uns %.0f of %.0f km2] any %.4f optB %.4f" % (
                    PD * m_in, rows[-1]["pos_best_box"], rows[-1]["pos_best_box_split"], bx["width_nm"], bx["length_nm"], bx["uns_share_min_uns"], pos_c, rows[-1]["pos_best_cells_split"], rows[-1]["old_strip_pos_all_ground_in_rectangle"], rows[-1]["old_strip_pos_unsearched_only"], s_uns, s_tot, pos_a, pos_b), flush=True)
                if ev == "drift" and pdk == "variable":
                    for nm, msk in (("best cells, any shape", c_sel), ("best box", bxm)):
                        a = S.CELL_KM2[msk]; w_ = a / a.sum(); dd = np.minimum.reduce([LAYER_DIST[k] for k in LAYER_DIST])[msk]
                        near = np.argmin(np.vstack([LAYER_DIST[k][msk] for k in ("p2", "bf", "oi2018", "oi2025")]), axis=0)
                        def wq(x, q): o = np.argsort(x); c = np.cumsum(w_[o]); return float(np.interp(q, c, x[o]))
                        verif.append(dict(treatment=D, region=nm, area_km2=float(a.sum()), cells_with_zero_coverage_in_all_layers_share=float((uns[msk] * w_).sum()),
                            dist_to_searched_km_p05=wq(dd, .05), dist_median=wq(dd, .5), share_within_5km=float(w_[dd <= 5].sum()), share_within_10km=float(w_[dd <= 10].sum()), share_within_20km=float(w_[dd <= 20].sum()),
                            nearest_is_atsb=float(w_[near == 0].sum()), nearest_is_bluefin=float(w_[near == 1].sum()), nearest_is_oi2018_inferred=float(w_[near == 2].sum()), nearest_is_oi2025_inferred=float(w_[near == 3].sum())))
    pd.DataFrame(rows).to_csv(OUT / "next-search-planning-v2.csv", index=False, float_format="%.5f")
    pd.concat(boxw).to_csv(OUT / "best-box-by-width.csv", index=False, float_format="%.5f")
    pd.DataFrame(verif).to_csv(OUT / "unsearched-verification.csv", index=False, float_format="%.4f")
    pd.DataFrame(gain).to_csv(OUT / "gain-curve.csv", index=False, float_format="%.5f")
    pr = []
    for pdk in ("fixed", "variable", "simple"):
        for D in ("D7", "D8", "D10"):
            for ev in ("core", "drift", "finds"):
                w = S.RES[(D, ev, pdk)]; ins = inside_plan_samples; us = US[pdk]
                pr.append(dict(treatment=D, evidence=ev, detection=pdk, polygon_area_km2=plan_area_grid, polygon_unsearched_area_km2=float(S.CELL_KM2[plan_cells & UNS[pdk]].sum()),
                    pos_all_residual_mass=PD * w[ins].sum(), pos_unsearched_part_only=PD * w[ins & us].sum(), pos_searched_part_flat=PD * w[ins & ~us].sum(), pos_option_b=PD * (w[ins] * FS[pdk][ins]).sum()))
    pd.DataFrame(pr).to_csv(OUT / "planned-area-pos-strict.csv", index=False, float_format="%.5f")
    rs = []; m_s = (S.P_FIX - 0.05) / 0.95; m_g = (PG["fixed"] - 0.05) / 0.95; unf = UNS["fixed"]; onef = np.ones_like(unf)
    for D in ("D7", "D8", "D10"):
        for ev in ("core", "drift", "finds"):
            for rho in (0.0, 0.02, 0.05, 0.10, 0.25):
                P_s = rho + (1 - rho) * m_s; w = S.norm(S.PRE[(D, ev)] * P_s); Z = float((S.PRE[(D, ev)] * P_s).sum()); p = S.density(w)
                Pg = rho + (1 - rho) * m_g; f = np.where(unf, 1.0, np.clip((Pg - rho) / np.maximum(Pg, 1e-12), 0, 1)); fs_ = np.where(P_s >= 1 - 1e-9, 1.0, np.clip((P_s - rho) / np.maximum(P_s, 1e-12), 0, 1))
                cs, _ = best_cells(p, unf); asl, _ = best_cells(p, onef); bs, _ = best_cells(p * f, onef); bm_, _, _ = select_box(w, unf)
                rs.append(dict(treatment=D, evidence=ev, rho=rho, p_search_misses=Z, pos_planned=PD * float(w[inside_plan_samples].sum()), pos_best_cells_unsearched=raw_pos(cs, w), pos_best_box=raw_pos(bm_ & unf, w),
                               pos_any_ground_flat_pd=raw_pos(asl, w), pos_any_ground_option_b=raw_pos(bs, w, fs_), second_look_detection_on_atsb_ground=PD * float(np.median(f[CG["p2"] > 0.99])),
                               breakeven_second_pass_detection=raw_pos(cs, w) / raw_pos(asl, w), share_option_b_best_on_searched=float(1 - S.CELL_KM2[bs & unf].sum() / S.CELL_KM2[bs].sum())))
    pd.DataFrame(rs).to_csv(OUT / "pos-vs-rho.csv", index=False, float_format="%.5f")
    # ---- Pete's thought experiment (17 Nov): search exactly the 50 % region of the PDF with a 0.05 chance of missing, find nothing; then rank the next 7,500 km2
    te = []
    for D in ("D7", "D8", "D10"):
        for ev in ("core", "drift", "finds"):
            pre = S.DENS_PRE[(D, ev)]; lev = S.level(pre, 0.5); A = pre >= lev; mA = float(pre[A].sum())
            for pm in (0.05, 0.102):
                post = np.where(A, pre * pm, pre); Z = float(post.sum()); post = post / Z
                u_sel, u_mass = best_cells(post, ~A); r_sel, r_mass = best_cells(post, A)
                te.append(dict(treatment=D, evidence=ev, miss_probability_in_searched_region=pm, mass_in_searched_region_before=mA, region_area_km2=float(S.CELL_KM2[A].sum()),
                    probability_search_misses=Z, posterior_mass_in_searched_region=float(post[A].sum()),
                    pos_best_unsearched_7500=PD * u_mass, pos_best_researched_7500_independent_look=PD * r_mass, breakeven_second_look_detection=PD * u_mass / r_mass,
                    prior_density_ratio_best_inside_over_best_outside=float((pre[r_sel].sum() / S.CELL_KM2[r_sel].sum()) / (pre[u_sel].sum() / S.CELL_KM2[u_sel].sum())),
                    prior_density_ratio_needed=1.0 / pm))
    pd.DataFrame(te).to_csv(OUT / "thought-experiment-50pct.csv", index=False, float_format="%.5f")
    print("analysis done")
