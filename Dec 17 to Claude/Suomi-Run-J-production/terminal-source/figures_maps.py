"""Impact HPD maps (50/90/99 % of probability) for the final end-of-flight run, Pete's grey-band house style.
Working versions in colour arcs with footnotes; Journal of Navigation versions greyscale, 127 mm, no title or footnotes."""
import sys, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from scipy.ndimage import gaussian_filter
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figures_final as F
L = F.L; MM = F.MM; WID = F.WID; RES = F.RES; FIG = F.FIG
BANDS = [(0.99, "#dcdcdc", 0.5), (0.90, "#a8a8a8", 0.7), (0.50, "#6a6a6a", 0.9)]
LAT0, LAT1, LON0, LON1, DG = -43.0, -30.5, 84.0, 98.0, 0.05
ASP = 1 / np.cos(np.radians(37.0))
H = {f: dict(np.load(f"{RES}/eof-final-handoff-{f}.npz")) for f in ("df", "wp")}
_arcs = {}
def arcs():
    if not _arcs:
        la = np.linspace(-44, -28, 81)
        _arcs["7"] = (la, np.array([L.arc_lon("m0019a", x, 0.0, 18400.0) for x in la]))
        _arcs["6"] = (la, np.array([L.arc_lon("m0011", x, 35000.0, 18040.0) for x in la]))
    return _arcs
def density(fam, D, sig=2.0):
    Z = H[fam]; lw = Z["log_weight_" + D]; ok = np.isfinite(lw); w = np.exp(lw[ok] - lw[ok].max()); w /= w.sum()
    ess = 1 / np.sum(w ** 2)
    xe = np.arange(LON0, LON1 + 1e-9, DG); ye = np.arange(LAT0, LAT1 + 1e-9, DG)
    h, _, _ = np.histogram2d(Z["longitude_deg"][ok], Z["latitude_deg"][ok], bins=[xe, ye], weights=w)
    d = gaussian_filter(h.T, sig); d /= d.sum()
    s = np.sort(d.ravel())[::-1]; c = np.cumsum(s)
    lev = {p: s[min(np.searchsorted(c, p), len(s) - 1)] for p, _, _ in BANDS}
    # areas (km2) of each HPD region
    yc = 0.5 * (ye[1:] + ye[:-1]); cell = (DG * 111.32) ** 2 * np.cos(np.radians(yc))[:, None] * np.ones((1, len(xe) - 1))
    area = {p: float(cell[d >= lev[p]].sum()) for p in lev}
    return xe, ye, d, lev, area, ess, w.sum()
def draw(ax, fam, D, jon, label=None):
    xe, ye, d, lev, area, ess, _ = density(fam, D)
    xc = 0.5 * (xe[1:] + xe[:-1]); yc = 0.5 * (ye[1:] + ye[:-1])
    for p, col, lw in BANDS:
        ax.contourf(xc, yc, d, levels=[lev[p], d.max() * 1.01], colors=[col], zorder=1)
        ax.contour(xc, yc, d, levels=[lev[p]], colors=["#2b2b2b"], linewidths=lw * 0.6, zorder=2)
    A = arcs(); la7, lo7 = A["7"]; la6, lo6 = A["6"]
    ax.plot(lo7, la7, color="black" if jon else "#b16286", lw=0.9, ls="-", zorder=3)
    ax.plot(lo6, la6, color="0.35" if jon else "#4a6fa5", lw=0.8, ls="--", zorder=3)
    ax.set_xlim(85.5, 96.5); ax.set_ylim(-41.5, -32.5); ax.set_aspect(ASP)
    ax.set_xticks([87, 89, 91, 93, 95]); ax.set_xticklabels([f"{x}°E" for x in [87, 89, 91, 93, 95]])
    ax.set_yticks([-40, -38, -36, -34]); ax.set_yticklabels([f"{-y}°S" for y in [-40, -38, -36, -34]])
    if label: ax.text(0.03, 0.97, label, transform=ax.transAxes, va="top", ha="left", fontsize=7, zorder=4,
                      bbox=dict(facecolor="white", edgecolor="none", pad=0.5) if not jon else None)
    return area, ess
def legend_handles(jon):
    h = [Patch(facecolor=c, edgecolor="#2b2b2b", lw=0.5, label=f"{int(p*100)} % of probability") for p, c, _ in BANDS[::-1]]
    h += [Line2D([], [], color="black" if jon else "#b16286", lw=0.9, label="7th arc (00:19:29, sea level)"),
          Line2D([], [], color="0.35" if jon else "#4a6fa5", lw=0.8, ls="--", label="6th arc (00:10:59, 35,000 ft)")]
    return h
SIX = ["D13", "D0", "D7", "D8", "D9", "D10"]
NAMES = {"D13": "No data after 00:11", "D0": "Log-on event only", "D7": "Both 00:19 timings", "D8": "Timings + first frequency",
         "D9": "Both frequencies as recorded", "D10": "Both frequencies, Holland offset", "D14": "Holland offset, zero floor",
         "D11": "Offset on second frequency only", "D12": "Offset on second frequency, zero floor"}
STATS = {}
def fig_grid(fam, jon=False):
    w = WID if jon else 160 * MM
    fig, axs = plt.subplots(2, 3, figsize=(w, w * 0.80), sharex=True, sharey=True)
    for ax, D, let in zip(axs.flat, SIX, "abcdef"):
        area, ess = draw(ax, fam, D, jon, f"({let})" if jon else f"({let}) {NAMES[D]}")
        STATS[(fam, D)] = (area, ess)
    for ax in axs[0]: ax.tick_params(labelbottom=False)
    axs[1, 1].legend(handles=legend_handles(jon), loc="upper center", ncol=3, frameon=False, fontsize=6, bbox_to_anchor=(0.5, -0.16))
    fig.subplots_adjust(left=0.08, right=0.99, top=0.99, bottom=0.17, wspace=0.06, hspace=0.04)
    fig._b0 = 0.17; fig._bj = 0.17; return fig
def fig_overlay(fam, jon=False):
    w = WID if jon else 160 * MM
    fig, ax = plt.subplots(figsize=(w * 0.62 if jon else w * 0.7, w * 0.62 if jon else w * 0.7))
    sty = {"D7": ("0.55", (0, (4, 2))), "D9": ("0.3", (0, (1, 1))), "D10": ("0.0", "-")}
    hs = []
    for D, (c, ls) in sty.items():
        xe, ye, d, lev, area, ess, _ = density(fam, D)
        xc = 0.5 * (xe[1:] + xe[:-1]); yc = 0.5 * (ye[1:] + ye[:-1])
        ax.contour(xc, yc, d, levels=sorted([lev[0.99], lev[0.90], lev[0.50]]), colors=[c], linewidths=[0.5, 0.8, 1.2], linestyles=[ls])
        hs.append(Line2D([], [], color=c, ls=ls, lw=1.0, label=NAMES[D]))
    A = arcs(); ax.plot(A["7"][1], A["7"][0], color="0.6" if jon else "#b16286", lw=0.6, ls="-.")
    ax.set_xlim(86.5, 95.5); ax.set_ylim(-40.5, -32.5); ax.set_aspect(ASP)
    ax.set_xticks([87, 89, 91, 93, 95]); ax.set_xticklabels([f"{x}°E" for x in [87, 89, 91, 93, 95]])
    ax.set_yticks([-40, -38, -36, -34]); ax.set_yticklabels([f"{-y}°S" for y in [-40, -38, -36, -34]])
    hs.append(Line2D([], [], color="0.6" if jon else "#b16286", lw=0.6, ls="-.", label="7th arc (sea level)"))
    ax.legend(handles=hs, loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=False, fontsize=6)
    fig.subplots_adjust(left=0.12, right=0.62, top=0.98, bottom=0.12); fig._b0 = 0.12; fig._bj = 0.12; return fig
if __name__ == "__main__":
    ROUTE = {"df": "Davey model with the fuel model", "wp": "waypoint model"}
    for fam in ("df", "wp"):
        cap = (f"Impact position, {ROUTE[fam]}, under six treatments of the 00:19 satellite data: (a) no data after 00:11; (b) log-on event only; "
               "(c) both timing values; (d) both timing values and the first frequency; (e) both frequencies as recorded; (f) both frequencies with "
               "Holland's start-up offset. Shading shows the smallest regions holding 50, 90 and 99 % of the probability. The solid line is the 7th arc "
               "at sea level; the dashed line is the 6th arc at 35,000 ft." + (" Panel (e) rests on few effective samples and is provisional." if fam in ("df", "wp") else ""))
        F.save(fig_grid(fam), f"eof-impact-hpd-{fam}", cap, F.COMMON_P + " Grey bands hold 50, 90 and 99 % of the impacts.", F.COMMON_T + " Density: weighted 0.05 deg histogram, Gaussian smoothing 2 cells (0.1 deg).", lambda fam=fam: fig_grid(fam, True))
        cap2 = (f"Impact regions holding 50, 90 and 99 % of the probability (inner to outer lines), {ROUTE[fam]}, for three treatments of the 00:19 data. "
                "The thin dash-dot line is the 7th arc at sea level.")
        F.save(fig_overlay(fam), f"eof-impact-hpd-overlay-{fam}", cap2, F.COMMON_P + " The lines compare three uses of the 00:19 data.", F.COMMON_T, lambda fam=fam: fig_overlay(fam, True))
        print("saved", fam)
    # all scenarios: one JON-style PDF per scenario (no title, no note on the image), with an index table
    import zipfile, csv
    SLUG = {"D13": "no-data-after-0011", "D0": "logon-event-only", "D7": "both-timings", "D8": "timings-first-frequency", "D9": "both-frequencies-as-recorded",
            "D10": "both-frequencies-holland-offset", "D14": "holland-offset-zero-floor", "D11": "offset-second-frequency", "D12": "offset-second-frequency-zero-floor"}
    RS = {"df": "davey-fuel", "wp": "waypoints"}
    rows = []
    with zipfile.ZipFile(f"{FIG}/eof-impact-hpd-all-scenarios.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        for fam in ("df", "wp"):
            for D in ["D13", "D0", "D7", "D8", "D9", "D10", "D14", "D11", "D12"]:
                fig, ax = plt.subplots(figsize=(WID * 0.75, WID * 0.75))
                area, ess = draw(ax, fam, D, True); STATS[(fam, D)] = (area, ess)
                ax.legend(handles=legend_handles(True), loc="upper left", bbox_to_anchor=(1.02, 1.0), frameon=False, fontsize=6)
                fig.subplots_adjust(left=0.12, right=0.62, top=0.97, bottom=0.08)
                fn = f"impact-hpd-{RS[fam]}-{SLUG[D]}.pdf"; fig.savefig(f"{FIG}/{fn}", bbox_inches="tight"); plt.close(fig); zf.write(f"{FIG}/{fn}", fn)
                rows.append(dict(file=fn, route=ROUTE[fam], treatment=NAMES[D], area_50_km2=round(area[0.5]), area_90_km2=round(area[0.9]), area_99_km2=round(area[0.99]), effective_samples=round(ess)))
        with open(f"{FIG}/eof-impact-hpd-index.csv", "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
        zf.write(f"{FIG}/eof-impact-hpd-index.csv", "index.csv")
    json.dump({f"{k[0]}-{k[1]}": dict(area_km2={str(p): round(a) for p, a in v[0].items()}, ess=round(v[1])) for k, v in STATS.items()}, open(f"{RES}/eof-impact-hpd-areas.json", "w"), indent=1)
    print(json.dumps({f"{k[0]}-{k[1]}": [round(v[0][0.5]), round(v[0][0.9]), round(v[0][0.99]), round(v[1])] for k, v in STATS.items()}))
