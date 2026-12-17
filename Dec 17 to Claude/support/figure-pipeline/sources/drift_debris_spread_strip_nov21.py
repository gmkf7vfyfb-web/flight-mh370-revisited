"""JON figure: spread of floating debris at 1, 2 and 3 years from the peak of the satellite and flight distribution (21 Nov 2026).
Data: peak-globcurrent.json and peak-glorys12.json (aggregate2.py output of the snapshot harness, rule 'identity', 3 output times),
produced on deskstar in ~/mh370/drift/snap3 from the final-run engine (coef/engine) and final-<model>-1.toml with particles_per_class = 313,
32 ocean samples (env_seeds 301-332), release 89.713 E 37.238 S at 1394237977 (00:19:37 UTC 8 Mar 2014),
output times 1425773977 (8 Mar 2015), 1457309977 (7 Mar 2016), 1488845977 (7 Mar 2017).
Layout: one horizontal strip of three square panels (37 mm), 127 x 51.5 mm; grey log shading 0.001-0.05 % per 0.5-degree cell;
black dots = share ashore by the panel date (area proportional); white star = release point; GSHHG low-resolution coast.
"""
import json, struct, numpy as np, matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D
MM = 1/25.4
GREY_CM = LinearSegmentedColormap.from_list("afloat", [(0, "0.82"), (1, "0.02")])

def gshhg_polys(path, bbox=(10, 165, -55, 8)):
    b = open(path, 'rb').read(); off = 0; out = []
    while off < len(b):
        h = struct.unpack_from('>11i', b, off); off += 44; n = h[1]; lvl = h[2] & 255
        s, nn = h[5]/1e6, h[6]/1e6
        pts = np.frombuffer(b, '>i4', 2*n, off).reshape(n, 2)/1e6; off += 8*n
        if lvl != 1 or nn < bbox[2] or s > bbox[3]: continue
        x = pts[:, 0].copy(); x[x > 180] -= 360
        if x.max() < bbox[0] or x.min() > bbox[1]: continue
        if x.max() - x.min() < 100: out.append(np.c_[x, pts[:, 1]])
    return out

def grids_from(JJ, rel, k, days):
    """Mean over ocean models of the afloat share (output time k) and ashore share (beached by `days`) per 0.5-degree cell."""
    af = np.zeros((110, 300)); be = np.zeros((110, 300))
    for j in JJ:
        nj = sum(v for kk, v in j['n'].items() if kk.split('|')[0] == str(rel))
        for kk, L in j['afloat'].items():
            g, e, kt = kk.split('|')
            if g == str(rel) and int(kt) == k:
                for a, b_, n in L: af[b_ + 100, a - 30] += n/nj
        for kk, L in j['beach'].items():
            if kk.split('|')[0] == str(rel):
                for a, b_, d, n in L:
                    if d <= days: be[b_ + 100, a - 30] += n/nj
    return af/len(JJ), be/len(JJ)

def fig_strip2(JJ, polys, rel, ks, days, rp, vmax=5e-4, xl=(20, 160), yl=(-50, 5), finds=None, dates=None):
    """One horizontal strip of three square 37 mm panels. finds: DataFrame with longitude_deg, latitude_deg, discovery_start (debris finds used);
    dates: panel dates (ISO). Finds made by the panel date are white triangles, later finds small grey triangles. Returns (fig, stats, height_mm)."""
    L0, S_, G = 9.5, 37.0, 2.2; KEY = 13.0 if finds is None else 15.5; TOP = 1.5
    Hf = KEY + S_ + TOP; fig = plt.figure(figsize=(127*MM, Hf*MM)); ax_ = lambda l, b, w, h: fig.add_axes([l/127, b/Hf, w/127, h/Hf])
    norm = LogNorm(1e-5, vmax); stats = []
    for i, (k, dd) in enumerate(zip(ks, days)):
        ax = ax_(L0 + i*(S_ + G), KEY, S_, S_); af, be = grids_from(JJ, rel, k, dd)
        ax.pcolormesh(np.arange(15, 165.01, 0.5), np.arange(-50, 5.01, 0.5), np.where(af > 0, af, np.nan), norm=norm, cmap=GREY_CM, shading="flat", rasterized=True, zorder=1)
        for P in polys: ax.fill(P[:, 0], P[:, 1], facecolor="0.93", edgecolor="0.45", lw=0.25, zorder=2)
        yy, xx = np.nonzero(be)
        ax.scatter(15 + xx*0.5 + 0.25, -50 + yy*0.5 + 0.25, s=np.clip(be[yy, xx]*400, 0.15, 12), facecolor="black", edgecolor="none", zorder=3)
        ax.plot(rp[0], rp[1], marker="*", ms=5.5, mfc="white", mec="black", mew=0.5, zorder=5)
        if finds is not None:
            import pandas as pd
            fd = pd.to_datetime(finds.discovery_start) <= pd.Timestamp(dates[i]); u = lambda m: finds[m].drop_duplicates(["longitude_deg", "latitude_deg"])
            later = u(~fd); early = u(fd)
            ax.plot(later.longitude_deg, later.latitude_deg, ls="none", marker="^", ms=2.4, mfc="0.55", mec="0.55", mew=0.3, zorder=6)
            ax.plot(early.longitude_deg, early.latitude_deg, ls="none", marker="^", ms=3.6, mfc="white", mec="black", mew=0.55, zorder=6)
        ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("auto")
        ax.set_xticks([30, 60, 90, 120, 150]); ax.set_xticklabels(["30°E", "", "90°E", "", "150°E"]); ax.set_yticks([-40, -20, 0])
        ax.set_yticklabels(["40°S", "20°S", "0°"] if i == 0 else [])
        for sp in ("top", "right"): ax.spines[sp].set_visible(True); ax.spines[sp].set_linewidth(0.6)
        ax.tick_params(length=2, pad=1, labelsize=6.5)
        ax.text(0.03, 0.97, "(%s)" % "abc"[i], transform=ax.transAxes, ha="left", va="top", fontsize=8, zorder=7, bbox=dict(fc="white", ec="none", pad=0.6))
        stats.append((float(af.sum()), float(be.sum())))
    cax = ax_(L0, 3.0 if finds is None else 5.0, 40, 1.8); cb = fig.colorbar(mpl.cm.ScalarMappable(norm=norm, cmap=GREY_CM), cax=cax, orientation="horizontal")
    cb.set_ticks([1e-5, 1e-4, 5e-4]); cb.set_ticklabels(["0.001 %", "0.01 %", "0.05 %"]); cb.ax.tick_params(labelsize=6, length=1.8, pad=0.8)
    cb.set_label("Share of objects afloat in each 0.5° cell", fontsize=6.3, labelpad=1.2); cb.ax.xaxis.set_label_position("top")
    hh = [Line2D([], [], ls="none", marker="o", ms=2.8, mfc="black", mec="none", label="Objects ashore by this date\n(dot area proportional to share)"),
          Line2D([], [], ls="none", marker="*", ms=5.5, mfc="white", mec="black", mew=0.5, label="Release point (peak of the\nsatellite and flight distribution)")]
    if finds is not None:
        hh += [Line2D([], [], ls="none", marker="^", ms=3.6, mfc="white", mec="black", mew=0.55, label="Debris find used, found\nby this date"),
               Line2D([], [], ls="none", marker="^", ms=2.4, mfc="0.55", mec="0.55", mew=0.3, label="Debris find used, found\nafter this date")]
        hh = [hh[0], hh[2], hh[1], hh[3]]
    fig.legend(handles=hh, loc="lower left", bbox_to_anchor=((L0 + 44)/127, 0.2/Hf), ncol=2, frameon=False, fontsize=6.3, handletextpad=0.3, columnspacing=0.9, borderaxespad=0, labelspacing=0.35)
    return fig, stats, Hf

if __name__ == "__main__":
    # Usage: python drift_debris_spread_strip_nov21.py PEAK_GLOBCURRENT_JSON PEAK_GLORYS12_JSON GSHHG_L_B JON_HELPER_DIR OUTDIR [ITEMS_CSV SUBSETS_JSON]
    import sys, gzip, os
    gc, gl, gsh, jdir, out = sys.argv[1:6]
    sys.path.insert(0, jdir); import jon_helper as J; J.jon_style()
    load = lambda f: json.load(gzip.open(f) if f.endswith(".gz") else open(f))
    JJ = [load(gl), load(gc)]
    finds = None
    if len(sys.argv) > 7:   # optional: ITEMS_CSV SUBSETS_JSON (35-item set = 'drop Saint-Luce items')
        import pandas as pd
        it = pd.read_csv(sys.argv[6]); keep = json.load(open(sys.argv[7]))["drop Saint-Luce items"]; finds = it[it.object_id.isin(keep)]
    fig, st, Hf = fig_strip2(JJ, gshhg_polys(gsh), 0, [0, 1, 2], [365, 730, 1095], (89.713, -37.238), finds=finds, dates=["2015-03-08", "2016-03-07", "2017-03-07"])
    print("afloat/ashore per panel:", [(round(a, 4), round(b, 4)) for a, b in st], "height mm", round(Hf, 1))
    os.makedirs(out, exist_ok=True); fig.savefig(f"{out}/drift-debris-spread-1-2-3-years-word.png", dpi=600, facecolor="white"); fig.savefig(f"{out}/drift-debris-spread-1-2-3-years.pdf", facecolor="white")
