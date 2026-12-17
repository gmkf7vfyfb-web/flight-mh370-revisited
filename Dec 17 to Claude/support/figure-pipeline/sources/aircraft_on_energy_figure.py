"""Impact kinetic energy of the end-of-flight posterior with the nine Kadri (2024) aircraft added (27 Nov 2026).
Standalone rebuild of build_E in energy_figures_build.py (20 Nov 2026): panels (a) and (b) are the joint distribution of impact latitude and
total kinetic energy at impact (smallest 50, 90, 99 % regions), panel (c) is the cumulative distribution of energy for four treatments of the 00:19 data.
Inputs: eof-final-handoff-df.npz (weights exp(log_weight_<D>), non-finite weights set to zero, energy = kinetic_energy_j / 1e9 GJ) and the
nine-aircraft table (kinetic_energy_total_MJ, with _low and _high where a range is held).
Treatments: D7 = both timings only; D8 = timings and the first 00:19 frequency as observed; D9 = both frequencies as observed; D10 = both frequencies with the Holland bias.
"""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from scipy.ndimage import gaussian_filter as gf
import jon_helper as J

W = 127.0; MM = 1/25.4
EMIN, EMAX = 0.25, 13.0
TINTS = {0.99: 0.88, 0.9: 0.70, 0.5: 0.42}
ELAB = "Impact kinetic energy (GJ)"
LB = np.arange(-40.5, -23.4, 0.25)
CURVES = [('D7', 'BTO measurements only', dict(color='k', lw=1.1, ls='-')),
          ('D8', 'BTO + R600 BFO as observed', dict(color='0.55', lw=0.9, ls='-')),
          ('D9', 'BTO + both BFO as observed', dict(color='0.35', lw=0.9, ls=(0, (1.0, 1.2)))),
          ('D10', 'BTO + both BFO, Holland bias', dict(color='k', lw=1.1, ls=(0, (4, 1.6))))]
AIRCRAFT_LABEL = "Nine aircraft detections (Kadri, 2024)"

def load_posterior(npz_path):
    z = np.load(npz_path, allow_pickle=False)
    KE = z['kinetic_energy_j'].astype(np.float64)/1e9; LAT = z['latitude_deg'].astype(np.float64)
    w = {}
    for D in ('D7', 'D8', 'D9', 'D10'):
        lw = z['log_weight_'+D].astype(np.float64); ok = np.isfinite(lw)
        x = np.zeros_like(lw); x[ok] = np.exp(lw[ok]-lw[ok].max()); w[D] = x/x.sum()
    return KE, LAT, w

def load_aircraft(csv_path):
    df = pd.read_csv(csv_path)
    a = df.groupby('aircraft', sort=False).agg(total_MJ=('kinetic_energy_total_MJ', 'first'), low_MJ=('kinetic_energy_total_MJ_low', 'first'),
                                               high_MJ=('kinetic_energy_total_MJ_high', 'first'), vertical_MJ=('kinetic_energy_vertical_MJ', 'first'),
                                               source=('kinetic_energy_total_source', 'first')).reset_index()
    a['E_GJ'] = a.total_MJ/1e3; a['lo_GJ'] = a.low_MJ/1e3; a['hi_GJ'] = a.high_MJ/1e3
    a = a.sort_values('E_GJ').reset_index(drop=True)
    a['rank'] = np.arange(1, len(a)+1); a['plotting_position'] = (a['rank']-0.5)/len(a)
    a['bound_only'] = a.aircraft.eq('AB Aviation 1103')
    return a

class Post:
    def __init__(self, KE, LAT, w):
        self.KE, self.LAT, self.w = KE, LAT, w
        o = np.argsort(KE); self.ke_sorted = KE[o]
        self.cdf = {D: np.cumsum(w[D][o])/w[D].sum() for D in w}
        self.EB = np.linspace(np.log10(EMIN), np.log10(EMAX), 46)
    def ecdf(self, D): return self.ke_sorted, self.cdf[D]
    def F(self, D, E):
        """P(energy <= E) under treatment D (right-continuous empirical distribution)."""
        i = np.searchsorted(self.ke_sorted, E, side='right'); return 0.0 if i == 0 else float(self.cdf[D][i-1])
    def joint(self, D):
        h, _, _ = np.histogram2d(self.LAT, np.log10(self.KE), bins=[LB, self.EB], weights=self.w[D]); h = gf(h, [1.2, 1.3]); return h/h.sum()

def lev_of(d, p):
    s = np.sort(d.ravel())[::-1]; c = np.cumsum(s); return s[min(np.searchsorted(c, p), len(s)-1)]

def mm_axes(fig, Ht, l, b, w, h): return fig.add_axes([l/W, b/Ht, w/W, h/Ht])
def label_above(ax, s_): ax.text(0.0, 1.025, s_, transform=ax.transAxes, ha='left', va='bottom', fontsize=8, clip_on=False)
def fig_legend(fig, Ht, hs, ls, x_mm, ytop_mm, ncol=1, fs=7, **kw):
    k = dict(frameon=False, fontsize=fs, handlelength=2.2, handleheight=1.0, labelspacing=0.3, borderaxespad=0.0, handletextpad=0.5, columnspacing=1.4); k.update(kw)
    l = fig.legend(hs, ls, loc='upper left', bbox_to_anchor=(x_mm/W, 1-ytop_mm/Ht), bbox_transform=fig.transFigure, ncol=ncol, **k)
    fig.canvas.draw(); bb = l.get_window_extent().transformed(fig.transFigure.inverted()); return l, (bb.x0*W, bb.x1*W, (1-bb.y1)*Ht, (1-bb.y0)*Ht)

YT = [0.003, 0.01, 0.03, 0.1, 0.3, 1, 3, 10]
YT_LAB = ['0.003', '0.01', '0.03', '0.1', '0.3', '1', '3', '10']

def joint_panel(ax, P, D, left, ylo, yt=YT):
    d = P.joint(D); xc = 0.5*(LB[1:]+LB[:-1]); yc = 0.5*(P.EB[1:]+P.EB[:-1]); big = d.max()*1.01
    for p in (0.99, 0.9, 0.5):
        l = lev_of(d, p); ax.contourf(xc, yc, d.T, levels=[l, big], colors=[str(TINTS[p])], zorder=2)
        ax.contour(xc, yc, d.T, levels=[l], colors='k', linewidths=(0.5 if p == 0.5 else 0.35), zorder=3)
    ax.set_xlim(-40.5, -23.5); ax.set_ylim(ylo, np.log10(EMAX))
    ax.set_xticks([-40, -36, -32, -28, -24]); ax.set_xticklabels(['40', '36', '32', '28', '24'])
    ax.set_yticks(np.log10(yt)); ax.set_yticklabels([('%g' % v) for v in yt] if left else [''] * len(yt))
    ax.tick_params(labelsize=7, length=2.5, width=0.5, pad=1.5); ax.grid(color='0.9', lw=0.3, zorder=0); ax.set_axisbelow(True)
    ax.set_xlabel("Latitude of impact (°S)", fontsize=7.5, labelpad=2)
    if left: ax.set_ylabel(ELAB, fontsize=7.5, labelpad=2)
    for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)

MK = dict(marker='o', ms=3.6, mfc='k', mec='white', mew=0.45, ls='')
MK_OPEN = dict(marker='o', ms=3.6, mfc='white', mec='k', mew=0.7, ls='')

def rug_positions(a, x0=1.0, dx=0.045, tol=0.045):
    """Right-edge positions; a point within tol (decades) of the previous one is moved left by dx, so that near-equal energies stay visible."""
    xs = {}; prev_y = None; k = 0
    for _, r in a.sort_values('E_GJ').iterrows():
        y = np.log10(r.E_GJ)
        k = k+1 if (prev_y is not None and y-prev_y < tol) else 0
        xs[r.aircraft] = x0-dx*(k % 3); prev_y = y
        if (not r.bound_only) and np.isfinite(r.lo_GJ) and np.log10(r.hi_GJ/r.lo_GJ) > 0.1: xs[r.aircraft] = x0-2*dx   # a wide bar (F-35A) gets its own column
    return xs

def draw_bars(ax, a, x_of, zorder=6):
    """Vertical range bars where the table holds a range: F-35A (900 +/- 200 MJ), Sriwijaya 182, AB Aviation 1103 (bound)."""
    for _, r in a.iterrows():
        if np.isfinite(r.lo_GJ) and np.isfinite(r.hi_GJ):
            x = x_of(r); ax.plot([x, x], np.log10([r.lo_GJ, r.hi_GJ]), color='k', lw=0.6, zorder=zorder-1, solid_capstyle='butt', clip_on=False)
            for y in (r.lo_GJ, r.hi_GJ): ax.plot([x-0.012, x+0.012], [np.log10(y)]*2, color='k', lw=0.6, zorder=zorder-1, clip_on=False)

def draw_points(ax, a, x_of, zorder=6, ylo=None, ms=None):
    """Points at their energy; with ylo set, aircraft below the axis get a downward triangle on the bottom edge instead."""
    for _, r in a.iterrows():
        kw = dict(MK_OPEN if r.bound_only else MK)
        if ms: kw['ms'] = ms
        if ylo is not None and np.log10(r.E_GJ) < ylo:
            ax.plot([x_of(r)], [ylo], marker='v', ms=4.4, mfc='k', mec='white', mew=0.45, ls='', zorder=zorder, clip_on=False)
        else:
            ax.plot([x_of(r)], [np.log10(r.E_GJ)], zorder=zorder, clip_on=False, **kw)

def build(P, a, version, compact=False, curve_right=125.8):
    """version: 'ecdf' (points at their rank on the cumulative scale), 'curves' (points on each curve at their own energy),
    'rug' (points on the right edge of (c) plus a dashed line at the largest aircraft energy across the three panels).
    compact=True keeps the 20 Nov axis (0.25 to 13 GJ) and marks aircraft below it with downward triangles."""
    if compact: left, hmm, ylo, yt = 10.5, 38.0, np.log10(EMIN), [0.3, 1, 3, 10]
    else: left, hmm, ylo, yt = 14.5, 52.0, np.log10(0.0025), YT
    gap, right, top, below = 2.0, 3.0, 5.0, 31.0
    wm = (W-left-2*gap-right)/3.0; Ht = top+hmm+below; fig = plt.figure(figsize=(W*MM, Ht*MM)); y0 = below
    xa = left; xb = left+wm+gap; xc = left+2*wm+2*gap
    axa = mm_axes(fig, Ht, xa, y0, wm, hmm); axb = mm_axes(fig, Ht, xb, y0, wm, hmm); axc = mm_axes(fig, Ht, xc, y0, wm, hmm)
    joint_panel(axa, P, 'D7', True, ylo, yt); joint_panel(axb, P, 'D10', False, ylo, yt)
    ymax_all = a.E_GJ.max()
    if version == 'rug':
        for ax in (axa, axb, axc):
            ax.axhline(np.log10(ymax_all), color='0.25', lw=0.55, ls=(0, (2.2, 1.6)), zorder=2.5)
    for nm, lab, st in CURVES:
        x, c = P.ecdf(nm); axc.plot(c, np.log10(x), zorder=4, **st)
    axc.set_ylim(ylo, np.log10(EMAX)); axc.set_xlim(0, 1.0)
    axc.set_yticks(np.log10(yt)); axc.set_yticklabels([''] * len(yt)); axc.minorticks_off()
    axc.set_xticks([0, 0.5, 1.0]); axc.set_xticklabels(['0', '0.5', '1.0']); axc.set_xlabel("Cumulative probability", fontsize=7.5, labelpad=2)
    axc.tick_params(labelsize=7, length=2.5, width=0.5, pad=1.5); axc.grid(color='0.88', lw=0.3, zorder=0); axc.set_axisbelow(True)
    for s_ in ('top', 'right'): axc.spines[s_].set_visible(False)
    yl = ylo if compact else None
    if version == 'ecdf':
        x_of = lambda r: r.plotting_position
        draw_bars(axc, a[a.E_GJ.apply(np.log10) >= ylo], x_of); draw_points(axc, a, x_of, ylo=yl)
    elif version == 'curves':
        for D in ('D7', 'D8', 'D9', 'D10'):
            for _, r in a.iterrows():
                if compact and np.log10(r.E_GJ) < ylo: continue
                axc.plot([P.F(D, r.E_GJ)], [np.log10(r.E_GJ)], zorder=6, clip_on=False, **dict(MK_OPEN if r.bound_only else MK, ms=3.2))
        if compact:    # aircraft below the axis: one triangle each on the bottom edge, at cumulative probability 0 (all four curves)
            for _, r in a[a.E_GJ.apply(np.log10) < ylo].iterrows():
                axc.plot([0.0], [ylo], marker='v', ms=4.4, mfc='k', mec='white', mew=0.45, ls='', zorder=6, clip_on=False)
    elif version == 'rug':
        xs = rug_positions(a); x_of = lambda r: xs[r.aircraft]
        draw_bars(axc, a[a.E_GJ.apply(np.log10) >= ylo], x_of); draw_points(axc, a, x_of, ylo=yl)
    for ax, s_ in ((axa, '(a)'), (axb, '(b)'), (axc, '(c)')): label_above(ax, s_)
    hs2 = [Line2D([], [], **st) for _, _, st in CURVES]+[Line2D([], [], **MK)]; ls2 = [lab for _, lab, _ in CURVES]+[AIRCRAFT_LABEL]
    l2, b2 = fig_legend(fig, Ht, hs2, ls2, xc, Ht-(y0-10.5), ncol=1)
    w_ = b2[1]-b2[0]; l2.remove(); l2, b2 = fig_legend(fig, Ht, hs2, ls2, curve_right-w_, Ht-(y0-10.5), ncol=1)
    hs = [Patch(fc=str(TINTS[p]), ec='k', lw=0.4) for p in (0.5, 0.9, 0.99)]
    l1, b1 = fig_legend(fig, Ht, hs, ["50 % region", "90 % region", "99 % region"], 1.0, Ht-(y0-10.5), ncol=3, columnspacing=1.2, handlelength=1.8)
    return fig, (axa, axb, axc), dict(Ht=Ht, wm=wm, region_key=b1, curve_key=b2)


# ---- chosen layout (27 Nov 2026): set 4 with closed regions, logarithmic-scale label, dots on the lower edge for aircraft below the axis
STEP = (np.log10(13) - np.log10(EMIN))/45          # width of one energy cell in log10 energy (0.0381)
Y_LO, Y_HI = 0.17, 16.0                            # energy axis in GJ; the 99 % regions close inside these limits
X_LO, X_HI = -41.0, -23.0                          # latitude axis (negative = south)

def closed_joint(P, D, npad=3):
    """The 20 Nov 2026 joint density of latitude and energy (same cells, same smoothing, same 50, 90 and 99 % levels), padded AFTER smoothing with
    empty cells on every side, so that each region closes with an outline at the edge of the data instead of being cut by the axes."""
    d = P.joint(D); levels = {p: lev_of(d, p) for p in (0.99, 0.9, 0.5)}
    xc = 0.5*(LB[1:]+LB[:-1]); yc = 0.5*(P.EB[1:]+P.EB[:-1]); dx = xc[1]-xc[0]; dy = yc[1]-yc[0]
    dp = np.pad(d, npad, mode='constant', constant_values=0.0)
    xp = np.r_[xc[0]-dx*np.arange(npad, 0, -1), xc, xc[-1]+dx*np.arange(1, npad+1)]
    yp = np.r_[yc[0]-dy*np.arange(npad, 0, -1), yc, yc[-1]+dy*np.arange(1, npad+1)]
    return dp, xp, yp, levels

def region_extent(P, D):
    dp, xp, yp, levels = closed_joint(P, D); out = {}
    for p, l in levels.items():
        ix, iy = np.where(dp >= l); out[p] = (xp[ix].min(), xp[ix].max(), 10**yp[iy].min(), 10**yp[iy].max())
    return out

def joint_panel_closed(ax, P, D, left):
    d, xc, yc, levels = closed_joint(P, D); big = d.max()*1.01
    for p in (0.99, 0.9, 0.5):
        l = levels[p]; ax.contourf(xc, yc, d.T, levels=[l, big], colors=[str(TINTS[p])], zorder=2)
        ax.contour(xc, yc, d.T, levels=[l], colors='k', linewidths=(0.5 if p == 0.5 else 0.35), zorder=3)
    ax.set_xlim(X_LO, X_HI); ax.set_ylim(np.log10(Y_LO), np.log10(Y_HI))
    yt = [0.3, 1, 3, 10]
    ax.set_xticks([-40, -36, -32, -28, -24]); ax.set_xticklabels(['40', '36', '32', '28', '24'])
    ax.set_yticks(np.log10(yt)); ax.set_yticklabels([('%g' % v) for v in yt] if left else [''] * len(yt))
    ax.tick_params(labelsize=7, length=2.5, width=0.5, pad=1.5); ax.grid(color='0.9', lw=0.3, zorder=0); ax.set_axisbelow(True)
    ax.set_xlabel("Latitude of impact (°S)", fontsize=7.5, labelpad=2)
    if left: ax.set_ylabel(ELAB_LOG, fontsize=7.5, labelpad=2)
    for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)

ELAB_LOG = "Impact kinetic energy (GJ, logarithmic scale)"

def build_final(P, a, curve_right=125.8, left=10.5, hmm=44.0, top=5.0, below=31.0, gap=2.0, right=3.0):
    ylo, yhi = np.log10(Y_LO), np.log10(Y_HI)
    wm = (W-left-2*gap-right)/3.0; Ht = top+hmm+below; fig = plt.figure(figsize=(W*MM, Ht*MM)); y0 = below
    xa = left; xb = left+wm+gap; xc = left+2*wm+2*gap
    axa = mm_axes(fig, Ht, xa, y0, wm, hmm); axb = mm_axes(fig, Ht, xb, y0, wm, hmm); axc = mm_axes(fig, Ht, xc, y0, wm, hmm)
    joint_panel_closed(axa, P, 'D7', True); joint_panel_closed(axb, P, 'D10', False)
    for nm, lab, st in CURVES:
        x, c = P.ecdf(nm); axc.plot(c, np.log10(x), zorder=4, **st)
    yt = [0.3, 1, 3, 10]
    axc.set_ylim(ylo, yhi); axc.set_xlim(0, 1.0); axc.set_yticks(np.log10(yt)); axc.set_yticklabels([''] * len(yt)); axc.minorticks_off()
    axc.set_xticks([0, 0.5, 1.0]); axc.set_xticklabels(['0', '0.5', '1.0']); axc.set_xlabel("Cumulative probability", fontsize=7.5, labelpad=2)
    axc.tick_params(labelsize=7, length=2.5, width=0.5, pad=1.5); axc.grid(color='0.88', lw=0.3, zorder=0); axc.set_axisbelow(True)
    for s_ in ('top', 'right'): axc.spines[s_].set_visible(False)
    x_of = lambda r: r.plotting_position
    inside = a[a.E_GJ.apply(np.log10) >= ylo]
    draw_bars(axc, inside, x_of)
    for _, r in a.iterrows():     # aircraft below the axis: a dot on the lower edge at its cumulative probability (energy not shown)
        y = np.log10(r.E_GJ) if np.log10(r.E_GJ) >= ylo else ylo
        axc.plot([x_of(r)], [y], zorder=6, clip_on=False, **MK)
    for ax, s_ in ((axa, '(a)'), (axb, '(b)'), (axc, '(c)')): label_above(ax, s_)
    hs2 = [Line2D([], [], **st) for _, _, st in CURVES]+[Line2D([], [], **MK)]; ls2 = [lab for _, lab, _ in CURVES]+[AIRCRAFT_LABEL]
    l2, b2 = fig_legend(fig, Ht, hs2, ls2, xc, Ht-(y0-10.5), ncol=1)
    w_ = b2[1]-b2[0]; l2.remove(); l2, b2 = fig_legend(fig, Ht, hs2, ls2, curve_right-w_, Ht-(y0-10.5), ncol=1)
    hs = [Patch(fc=str(TINTS[p]), ec='k', lw=0.4) for p in (0.5, 0.9, 0.99)]
    l1, b1 = fig_legend(fig, Ht, hs, ["50 % region", "90 % region", "99 % region"], 1.0, Ht-(y0-10.5), ncol=3, columnspacing=1.2, handlelength=1.8)
    fig.canvas.draw()
    yl = axa.yaxis.label.get_window_extent().transformed(fig.transFigure.inverted())
    return fig, (axa, axb, axc), dict(Ht=Ht, wm=wm, region_key=b1, curve_key=b2, ylabel_y=(yl.y0*Ht, yl.y1*Ht), ylabel_x=(yl.x0*W, yl.x1*W))
