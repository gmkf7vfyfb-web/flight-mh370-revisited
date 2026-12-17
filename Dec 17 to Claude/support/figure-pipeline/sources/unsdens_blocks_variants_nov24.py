#!/usr/bin/env python3
"""Driver, 24 Nov 2026: trial versions of the unsearched-ground maps and the five-best-blocks maps (Journal of Navigation form),
plus the data for blocks 1 and 2 of panel (a) and the 2,500 km2 versus 7,500 km2 comparison.
Usage: python unsdens_blocks_variants_nov24.py <workdir> <outdir_for_tables_and_search_update> <figure_dir>
Needs search_update_atsb.py and variants_nov24.py in the current directory and the planning CSVs copied into <outdir>."""
import sys, os, glob, shutil
import numpy as np, pandas as pd
workdir, outdir, figdir = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(outdir, exist_ok=True); os.makedirs(figdir, exist_ok=True)
for f in glob.glob("out_atsb/*.csv"): shutil.copy(f, outdir)
sys.path.insert(0, os.getcwd()); sys.argv = ["search_update_atsb.py", workdir, outdir]
import search_update_atsb as U
S, PL, J = U.S, U.PL, U.J
import matplotlib.pyplot as plt
exec(open("variants_nov24.py").read(), globals())
HK = U.HK; N = len(S.lon_n)
TL = {"D7": "timing only", "D8": "timing and 00:19:29 frequency as recorded", "D10": "timing and frequency with the Holland bias"}

def norm1(x): return x/x.sum()
def box_row(D, mask, ev="drift"):
    w = S.RES[(D, ev, HK)]; w = w/w.sum()
    ii = np.zeros(N, bool); ii[np.flatnonzero(PL.ON)] = mask.ravel()[PL.FLAT]
    p = w[ii].sum(); se = np.sqrt((w**2*((ii.astype(float)-p)**2)).sum())
    area = float(S.CELL_KM2[mask].sum()); uns = float(S.CELL_KM2[mask & U.UNSV].sum())/area
    dens = (S.DENS_RES[(D, ev, HK)]/S.CELL_KM2)[mask]; kish_in = (w[ii].sum()**2)/(w[ii]**2).sum() if ii.any() else 0; g = U.box_geom(mask)
    return dict(area_km2=round(area), unsearched_share=round(uns, 3), lat_from=g["lat_min"], lat_to=g["lat_max"], lon_from=g["lon_min"], lon_to=g["lon_max"], pos_pct=100*0.9*p, pos_se_pct=100*0.9*se,
                pos_per_1000km2_pct=100*0.9*p/area*1000, peak_cell_density_per_1000km2_pct=100*0.9*float(dens.max())*1000, samples_inside=int(ii.sum()), effective_samples_inside=round(float(kish_in)), ii=ii, w=w)
def blocks_area(D, area, n, ev="drift"):
    w = S.RES[(D, ev, HK)]; uns = U.UNSV.copy(); out = []; cum = 0.0
    for i in range(n):
        m, bx, _ = PL.best_box(PL.rawcell(w), uns, area=area); mm = m & uns; pos = PL.raw_pos(mm, w); cum += pos; g = U.box_geom(mm)
        out.append(dict(rank=i+1, mask=mm, pos=pos, cum=cum, width_nm=bx["width_nm"], length_nm=bx["length_nm"], rect_km2=float(S.CELL_KM2[m].sum()), area_km2=float(S.CELL_KM2[mm].sum()), lat_from=g["lat_min"], lat_to=g["lat_max"], lon_from=g["lon_min"], lon_to=g["lon_max"]))
        uns = uns & ~m
    return out
def split_test(D, area, nblocks, ev="drift"):
    w = S.RES[(D, ev, HK)]; res = []
    for h in (0, 1):
        wsel = norm1(w*PL.HALF[h]); wsc = norm1(w*PL.HALF[1-h]); uns = U.UNSV.copy(); tot = 0.0
        for i in range(nblocks):
            m, bx, _ = PL.best_box(PL.rawcell(wsel), uns, area=area); mm = m & uns; tot += PL.raw_pos(mm, wsc); uns = uns & ~m
        res.append(tot)
    return float(np.mean(res))

B25 = {D: blocks_area(D, 2500.0, 15) for D in ("D7", "D10")}; B75 = {D: blocks_area(D, 7500.0, 5) for D in ("D7", "D10")}
boxA, boxB = U.BB5["D7"][0]["mask"], U.BB5["D7"][1]["mask"]

# ---- captions
PLAN_TXT = {"black": " The dashed line outlines the planned Ocean Infinity area (inferred); it is treated as unsearched ground, is not shaded white and is not used as evidence.",
            "white": " The dashed white line outlines the planned Ocean Infinity area (inferred); it is treated as unsearched ground, is not shaded white and is not used as evidence.", "whitesolid": " The thin white line outlines the planned Ocean Infinity area (inferred); it is treated as unsearched ground, is not shaded white and is not used as evidence.", "whitedot": " The dotted white line outlines the planned Ocean Infinity area (inferred); it is treated as unsearched ground, is not shaded white and is not used as evidence.", "halo": ""}
def cap_unsdens(searched, planned, Ds=("D7", "D10")):
    c = U.unsdens_caption(Ds); old = "Ground that has been searched is shown white with hatching and is excluded."; assert old in c
    new = ("Ground that has been searched (by the ATSB, Bluefin-21 and Ocean Infinity) is shown white with hatching and is excluded." if searched == "hatch" else "Ground that has been searched (by the ATSB, Bluefin-21 and Ocean Infinity) is shown as one white area and is excluded.")
    return c.replace(old, new + PLAN_TXT[planned])
def cap_blocks75(searched, planned):
    c = U.blocks_caption(("D7", "D10")); old = "ground that has been searched is shown white with hatching."; assert old in c
    k0 = "at least 95 % unsearched, chosen to hold"; assert k0 in c; c = c.replace(k0, "of which at least 95 % is unsearched (only the unsearched part is scored and counted), chosen to hold")
    c = c.replace(old, "ground that has been searched is shown white with hatching." if searched == "hatch" else "ground that has been searched is shown as one white area.")
    k = "Numbers beside the blocks give the order of choice; thin lines join a number to its block."; assert k in c
    return c.replace(k, k + PLAN_TXT[planned])
def cap_blocks25(blocks, planned, Ds=("D7", "D10"), n=5, with_area=False):
    word = {4: "four", 5: "five"}[n]
    def seg(D):
        bl = blocks[D][:n]
        part = "; ".join(f"{b['rank']}: {100*b['pos']:.1f} % ({b['width_nm']} × {b['length_nm']} NM, {b['area_km2']:,.0f} km², {-b['lat_from']:.1f}–{-b['lat_to']:.1f} °S)" if with_area else
                         f"{b['rank']}: {100*b['pos']:.1f} % ({b['width_nm']} × {b['length_nm']} NM, {-b['lat_from']:.1f}–{-b['lat_to']:.1f} °S)" for b in bl)
        return part + f"; all {word} together {100*bl[-1]['cum']:.1f} %" + (f" in {sum(x['area_km2'] for x in bl):,.0f} km²" if with_area else "")
    segs = ". ".join(f"({'ab'[i]}) {seg(D)}" for i, D in enumerate(Ds))
    return (f"The {word} best blocks of unsearched ground for a new search when the blocks may be small, chosen one after another: each block is a rectangle parallel to the 7th arc with an area of 2,500 km² (within 3 %), of which at least 95 % is unsearched (only the unsearched part is scored and counted), chosen to hold the most remaining probability without overlapping the blocks already chosen. "
            f"Probability of success of each block (detection chance 0.9): {segs}. Light grey shows the smallest region holding 99 % of the remaining probability on unsearched ground; ground that has been searched is shown as one white area. Numbers beside the blocks give the order of choice; thin lines join a number to its block."
            + PLAN_TXT[planned] + f" {U._treat(Ds)} " + U._EVID() + U._TAIL)

# ---- legends
def row_unsdens(searched_item, planned_item, arc=True):
    r1 = [("label", "Unsearched area probability density:"), ("patch", dict(fc="#555555", ec="#1a1a1a", lw=0.4), "50 %"), ("patch", dict(fc="#a8a8a8", ec="#1a1a1a", lw=0.4), "90 %"), ("patch", dict(fc="#dcdcdc", ec="#1a1a1a", lw=0.4), "99 %")]
    return [r1, [searched_item, planned_item] + ([("line", dict(color="black", lw=0.8), "7th arc (00:19:29, sea level)")] if arc else [])]
SRCH_WHITE = ("patch", dict(fc="white", ec="0.2", lw=0.45), "Searched area")
PLAN_BLACK_ROW = ("line", dict(color="black", lw=1.1, ls=(0, (3, 1.6))), "Planned Ocean Infinity area (inferred)")
ARC_ROW = ("line", dict(color="black", lw=0.8), "7th arc (00:19:29, sea level)")
PLAN_WHITESOLID_ROW = ("whiteline", dict(lw=0.45, ls="-"), "Planned Ocean Infinity area (inferred)")
PLAN_WHITEDOT_ROW = ("whiteline", dict(lw=1.5, ls=(0, (1, 1.7))), "Planned Ocean Infinity area (inferred)")
rows_blocks = lambda lab: [[("patch", dict(fc="#e4e4e4", ec="0.3", lw=0.4), "99 % of the unsearched-area probability"), ("line", dict(color="black", lw=1.3), lab)], [SRCH_WHITE, PLAN_BLACK_ROW, ARC_ROW]]
base_long = U.unsdens_legend(); blocks_long = U.blocks_legend()
specs = {
 "unsearched-regions-jon-1-as-attached-layout": (lambda ax, D: draw_unsdens2(ax, D, "hatch", "halo"), long_legend(base_long), cap_unsdens("hatch", "halo")),
 "unsearched-regions-jon-2-no-white-at-planned-area-black-line": (lambda ax, D: draw_unsdens2(ax, D, "hatch", "black"), long_legend(base_long), cap_unsdens("hatch", "black")),
 "unsearched-regions-jon-3-no-white-at-planned-area-white-line": (lambda ax, D: draw_unsdens2(ax, D, "hatch", "white"), long_legend(base_long, "white"), cap_unsdens("hatch", "white")),
 "unsearched-regions-jon-4-searched-ground-white-compact-legend": (lambda ax, D: draw_unsdens2(ax, D, "white", "black"), ("rows", row_unsdens(SRCH_WHITE, PLAN_BLACK_ROW)), cap_unsdens("white", "black")),
 "unsearched-regions-jon-5-searched-ground-white-planned-area-white-dotted-line": (lambda ax, D: draw_unsdens2(ax, D, "white", "whitedot"), ("rows", row_unsdens(SRCH_WHITE, PLAN_WHITEDOT_ROW)), cap_unsdens("white", "whitedot")),
 "unsearched-regions-jon-6-searched-ground-white-planned-area-white-solid-thin-line": (lambda ax, D: draw_unsdens2(ax, D, "white", "whitesolid"), ("rows", row_unsdens(SRCH_WHITE, PLAN_WHITESOLID_ROW)), cap_unsdens("white", "whitesolid")),
 "unsearched-regions-jon-6-flipped-holland-bias-first-searched-ground-white-planned-area-white-solid-thin-line": (lambda ax, D: draw_unsdens2(ax, D, "white", "whitesolid"), ("rows", row_unsdens(SRCH_WHITE, PLAN_WHITESOLID_ROW)), cap_unsdens("white", "whitesolid", ("D10", "D7"))),
 "four-blocks-jon-1-2500-km2-holland-bias-first-searched-ground-white-compact-legend": (lambda ax, D: draw_blocks2(ax, D, B25[D][:4], "white", "black", min_rad=0.9), ("rows", rows_blocks("Best blocks, 2,500 km² each, numbered in order")), cap_blocks25(B25, "black", ("D10", "D7"), 4, True)),
 "five-blocks-jon-1-7500-km2-hatched-searched-ground": (lambda ax, D: draw_blocks2(ax, D, U.BB5[D], "hatch", "black"), long_legend(blocks_long), cap_blocks75("hatch", "black")),
 "five-blocks-jon-2-7500-km2-searched-ground-white-compact-legend": (lambda ax, D: draw_blocks2(ax, D, U.BB5[D], "white", "black"), ("rows", rows_blocks("Best blocks, 7,500 km² each, numbered in order")), cap_blocks75("white", "black")),
 "five-blocks-jon-3-2500-km2-searched-ground-white-compact-legend": (lambda ax, D: draw_blocks2(ax, D, B25[D][:5], "white", "black", min_rad=0.9), ("rows", rows_blocks("Best blocks, 2,500 km² each, numbered in order")), cap_blocks25(B25, "black")),
}
ORDER = {"four-blocks-jon-1-2500-km2-holland-bias-first-searched-ground-white-compact-legend": ("D10", "D7"), "unsearched-regions-jon-6-flipped-holland-bias-first-searched-ground-white-planned-area-white-solid-thin-line": ("D10", "D7")}
for name, (dr, leg, cap) in specs.items():
    fig = make_fig(dr, ORDER.get(name, ("D7", "D10")), leg); files = J.save_jon(fig, name, cap, "Trial version for comparison.", outdir=figdir); plt.close(fig)
    print(name, [J.greyscale_check(f) for f in files if f.endswith("proof.png")])

# ---- tables
rows1 = []
for D in ("D7", "D8", "D10"):
    pair = []
    for tag, m in (("block 1 in panel (a): inboard, west of the 7th arc", boxA), ("block 2 in panel (a): outboard, east of the 7th arc", boxB)):
        r = box_row(D, m); pair.append(r)
        rows1.append(dict(treatment=TL[D], box=tag, area_km2=r["area_km2"], unsearched_share=r["unsearched_share"], latitude_from_S=-r["lat_from"], latitude_to_S=-r["lat_to"], longitude_from_E=round(r["lon_from"], 2), longitude_to_E=round(r["lon_to"], 2),
                          probability_of_success_pct=round(r["pos_pct"], 3), standard_error_pct=round(r["pos_se_pct"], 3), probability_of_success_per_1000_km2_pct=round(r["pos_per_1000km2_pct"], 3),
                          peak_cell_density_per_1000_km2_pct=round(r["peak_cell_density_per_1000km2_pct"], 3), samples_inside=r["samples_inside"], effective_samples_inside=r["effective_samples_inside"]))
    a, b = pair; d = a["ii"].astype(float) - b["ii"].astype(float); w = a["w"]; dm = (w*d).sum(); se = np.sqrt((w**2*(d-dm)**2).sum())
    rows1.append(dict(treatment=TL[D], box="difference: block 1 minus block 2", probability_of_success_pct=round(100*0.9*dm, 3), standard_error_pct=round(100*0.9*se, 3)))
pd.DataFrame(rows1).to_csv(figdir + "/blocks-1-and-2-in-panel-a-density-data-2026-11-24.csv", index=False)
cmp_rows = []
for D in ("D7", "D10"):
    for (n_small, n_big) in ((3, 1), (6, 2), (15, 5)):
        cmp_rows.append(dict(treatment=TL[D], total_area_km2=int(7500*n_big), blocks_of_7500_km2=n_big, blocks_of_2500_km2=n_small, success_pct_7500_blocks=round(100*B75[D][n_big-1]["cum"], 2), success_pct_2500_blocks=round(100*B25[D][n_small-1]["cum"], 2),
                             success_pct_7500_blocks_chosen_on_half_scored_on_other_half=round(100*split_test(D, 7500.0, n_big), 2), success_pct_2500_blocks_chosen_on_half_scored_on_other_half=round(100*split_test(D, 2500.0, n_small), 2)))
pd.DataFrame(cmp_rows).to_csv(figdir + "/priority-blocks-2500-versus-7500-km2-equal-effort-2026-11-24.csv", index=False)

rows4 = []
for D in ("D10", "D7"):
    for b in B25[D][:4]:
        rows4.append(dict(panel=("a" if D == "D10" else "b"), treatment=TL[D], rank=b["rank"], width_nm=b["width_nm"], length_nm=b["length_nm"], width_km=round(b["width_nm"]*S.NM_KM, 1), length_km=round(b["length_nm"]*S.NM_KM, 1),
                          rectangle_area_km2=round(b["rect_km2"]), rectangle_deviation_from_2500_pct=round(100*(b["rect_km2"]/2500.0-1), 1), counted_unsearched_area_km2=round(b["area_km2"]), probability_of_success_pct=round(100*b["pos"], 2), cumulative_probability_pct=round(100*b["cum"], 2),
                          latitude_from_S=round(-b["lat_from"], 2), latitude_to_S=round(-b["lat_to"], 2), longitude_from_E=round(b["lon_from"], 2), longitude_to_E=round(b["lon_to"], 2)))
pd.DataFrame(rows4).to_csv(figdir + "/four-blocks-2500-km2-sizes-2026-11-24.csv", index=False)
