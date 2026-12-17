"""Revised two-panel figure (Pete, 20 Nov 2026): (a) smallest satellite chi-squared per 0.5-degree band of 00:19:37 latitude,
Davey model + fuel model and Davey model without fuel model, with the smoothed Davey model + fuel posterior density on a
secondary axis drawn over its central 99 % interval; (b) all 32,000 Davey model + fuel posterior routes in one grey tone
(density proportional to the posterior) and the single route with the lowest chi-squared. 40 S to 20 S. Keys under the panels.
Inputs: fit4.csv (artifact dfd4cd14), fitdavey.csv (artifact 194c9553), curves-lat0019-density-per-degree-v2.csv (package v6,
b20fa34b; Run J column = run-j-repro-radar summary.json density, 0.05 deg grid, 0.1 deg smoothing), routes.npy seeds 1-16,
best-routes-repro-s2.npy (job 13fca24d), arcs.npz (BTO contours at 34,000 ft)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.collections import LineCollection
from matplotlib.ticker import MultipleLocator, FuncFormatter
import matplotlib.patheffects as pe
import jon_helper as J
J.jon_style()
MM = 1 / 25.4
LAT0, LAT1 = -40.0, -24.0
LON0, LON1 = 84.0, 104.0
NAME = 'fig-chi2-routes-vertical-2-plus-davey-no-fuel'

# (a) profiles: band minimum over all particles of all runs of each model
f4 = pd.read_csv('fit4.csv'); fd = pd.read_csv('fitdavey.csv')
grid = np.round(np.arange(-41.75, -6.99, 0.5), 2)
def prof(df, col): return df.set_index(df['lat_band_centre_deg'].round(2))[col].reindex(grid).values
fuel = prof(f4[f4.family == 'Davey model + fuel'], 'min_chi2')
nofuel = prof(fd[fd.set == 'all paths'], 'min')
best = np.nanmin(fuel); REF = best + 3.84
assert abs(best - 5.540382) < 1e-4
# smoothed posterior density, Davey model + fuel model
C = pd.read_csv('../w2/pkg6/lat0019-figures-v6/curves-lat0019-density-per-degree-v2.csv')
col = [c for c in C.columns if 'Run J' in c and 'staggered' in c][0]
dl = C.latitude_deg.values; dd = C[col].values
cdf = np.cumsum(dd) * 0.05; cdf /= cdf[-1]
q005, q995 = np.interp(0.005, cdf, dl), np.interp(0.995, cdf, dl)
inside = (dl >= q005) & (dl <= q995)
PEAK_AT = 17.5                                   # chi-squared value at which the density peak sits
DTOP = dd.max() * 20.0 / PEAK_AT

# (b) routes
RUNJ = '/Users/pete/Downloads/mh370-exchange/core/run-j/run-j-repro-radar/bto-bfo/seed-{s}/routes.npy'
R = np.concatenate([np.load(RUNJ.format(s=s)).astype(float) for s in range(1, 17)])
assert R.shape == (32000, 38, 2) and not np.isnan(R).any()
ext = R[:, -1, :] + (R[:, -1, :] - R[:, -2, :]) * (468 / 600)
RX = np.concatenate([R, ext[:, None, :]], axis=1)[:, :, ::-1]
B = np.load('br/out/best-routes-repro-s2.npy'); row = B[(B[:, 1] == -38.0) & (B[:, 0] == 2)][0]
assert abs(row[2] - best) < 1e-5
best_xy = np.vstack([row[12:].reshape(-1, 2)[:, ::-1], row[5:7][::-1]])
arcs = dict(np.load('arcs.npz'))

def flat(v, p): return f"{abs(v):.0f}° S"
def flon(v, p): return f"{v:.0f}° E"

# layout (mm): widths of the two panels in the old proportion 22 : 53.6, sharing the freed key width
X0, GAP, XR = 11.0, 2.5, 1.5
span = 127 - X0 - GAP - XR
WA = span * 22 / (22 + 53.6); WB = span - WA
asp = np.cos(np.radians(0.5 * (LAT0 + LAT1)))
H = WB * (LAT1 - LAT0) / ((LON1 - LON0) * asp)
BOT_KEY, BOT_AX, TOP = 11.5, 8.5, 9.0
FH = BOT_KEY + BOT_AX + H + TOP
fig = plt.figure(figsize=(127 * MM, FH * MM))
y0 = (BOT_KEY + BOT_AX) / FH
ax = fig.add_axes([X0 / 127, y0, WA / 127, H / FH])
axm = fig.add_axes([(X0 + WA + GAP) / 127, y0, WB / 127, H / FH])

# ---- (a)
axd = ax.twiny(); axd.set_zorder(0); ax.set_zorder(1); ax.patch.set_visible(False)
axd.fill_betweenx(dl[inside], 0, dd[inside], color='0.86', lw=0)
axd.plot(dd[inside], dl[inside], color='0.45', lw=0.6)
axd.set_xlim(0, DTOP); axd.xaxis.set_major_locator(MultipleLocator(0.2)); axd.xaxis.set_minor_locator(MultipleLocator(0.1))
axd.spines['top'].set_visible(True); axd.spines['right'].set_visible(False)
axd.set_xlabel('Posterior density (per degree)', fontsize=7, labelpad=2); axd.tick_params(axis='x', labelsize=7, pad=1)
ax.plot(nofuel, grid, color='0', lw=0.9, ls=(0, (4, 1.6)), zorder=3)
ax.plot(fuel, grid, color='0', lw=1.3, zorder=4)
ax.axvline(REF, color='0.35', lw=0.6, ls=(0, (2, 2)), zorder=2)
ax.text(REF + 0.5, -24.4, 'Lowest\n+ 3.84', fontsize=7, color='0.25', ha='left', va='top')
ax.set_ylim(LAT0, LAT1); ax.set_xlim(0, 20)
ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_minor_locator(MultipleLocator(1)); ax.yaxis.set_major_formatter(FuncFormatter(flat))
ax.xaxis.set_major_locator(MultipleLocator(5)); ax.set_xlabel('Smallest chi-squared', labelpad=2); ax.set_ylabel('Latitude', labelpad=2)
ax.tick_params(axis='x', pad=1)
fig.text(0.5 / 127, (FH - 1.0) / FH, '(a)', fontsize=8, va='top', ha='left')

# ---- (b)
axm.set_xlim(LON0, LON1); axm.set_ylim(LAT0, LAT1)
for sp in ('top', 'right'): axm.spines[sp].set_visible(True)
axm.xaxis.set_major_locator(MultipleLocator(5)); axm.xaxis.set_minor_locator(MultipleLocator(1)); axm.xaxis.set_major_formatter(FuncFormatter(flon))
axm.yaxis.set_major_locator(MultipleLocator(5)); axm.yaxis.set_minor_locator(MultipleLocator(1)); axm.tick_params(axis='y', labelleft=False)
axm.tick_params(axis='x', pad=1)
axm.grid(True, which='major', color='0.85', lw=0.3, zorder=2.5)
# route density: length of route per 0.04 deg cell, summed over equal-weight draws (proportional to the posterior)
CELL = 0.04
nx, ny = int(round((LON1 - LON0) / CELL)), int(round((LAT1 - LAT0) / CELL))
def density(routes):
    dens = np.zeros((ny, nx))
    for i0 in range(0, len(routes), 4000):
        P = routes[i0:i0 + 4000]; a = P[:, :-1, :]; b = P[:, 1:, :]
        seg = np.hypot(*(b - a).transpose(2, 0, 1)); nstep = 60
        t = (np.arange(nstep) + 0.5) / nstep
        pts = a[:, :, None, :] + (b - a)[:, :, None, :] * t[None, None, :, None]
        w = np.broadcast_to((seg / nstep)[:, :, None], pts.shape[:3])
        x = pts[..., 0].ravel(); y = pts[..., 1].ravel(); ww = w.ravel()
        k = (x >= LON0) & (x < LON1) & (y >= LAT0) & (y < LAT1)
        np.add.at(dens, (((y[k] - LAT0) / CELL).astype(int), ((x[k] - LON0) / CELL).astype(int)), ww[k])
    return dens / CELL   # approximately the number of routes crossing the cell
north = RX[:, -1, 1] > -30.0; N_NORTH = int(north.sum())
K2241 = 28   # 22:41:49 UTC
# base layer: every route except the late part (from 22:41) of the routes that end north of 30 S
base_routes = [RX[i] for i in np.where(~north)[0]] + [RX[i, :K2241 + 1] for i in np.where(north)[0]]
def density_list(routes):
    dens = np.zeros((ny, nx))
    for r in routes:
        a = r[:-1]; b = r[1:]; seg = np.hypot(*(b - a).T); t = (np.arange(60) + 0.5) / 60
        pts = a[:, None, :] + (b - a)[:, None, :] * t[None, :, None]
        w = np.broadcast_to((seg / 60)[:, None], pts.shape[:2])
        x = pts[..., 0].ravel(); y = pts[..., 1].ravel(); ww = w.ravel()
        k = (x >= LON0) & (x < LON1) & (y >= LAT0) & (y < LAT1)
        np.add.at(dens, (((y[k] - LAT0) / CELL).astype(int), ((x[k] - LON0) / CELL).astype(int)), ww[k])
    return dens / CELL
d_base = density_list(base_routes)
GAMMA_FLOOR = 0.18
DARK = float(sys.argv[1]) if len(sys.argv) > 1 else 0.66     # darkest grey of the route shading (0 = black, 1 = white)
LMAX = np.log1p(d_base.max())
def shade(d):
    tone = np.where(d > 0, GAMMA_FLOOR + (1 - GAMMA_FLOOR) * np.log1p(d) / LMAX, 0.0)
    return 1 - tone * (1 - DARK)
img = shade(d_base)
axm.imshow(img, extent=(LON0, LON1, LAT0, LAT1), origin='lower', cmap='gray', vmin=0, vmax=1, interpolation='bilinear', zorder=2, aspect='auto')
# front layer: the late part of the northern routes, as lines in the same grey as the darkest shading
NA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45
lcn = LineCollection([RX[i, K2241:] for i in np.where(north)[0]], colors=[(DARK, DARK, DARK, NA)], linewidths=0.3, zorder=2.6)
lcn.set_rasterized(True); axm.add_collection(lcn)
CAP = 0
ALPHA = 'log density'
ARC = {'m2241': dict(color='0.2', lw=0.6, ls=(0, (1, 1.2))), 'm0011': dict(color='0.2', lw=0.6, ls=(0, (4, 2))), 'm0019b': dict(color='0.55', lw=1.5, ls='-')}
for k, st in ARC.items():
    a = arcs[k]; a = a[np.argsort(a[:, 0])]; axm.plot(a[:, 1], a[:, 0], zorder=3, solid_capstyle='butt', **st)
axm.plot(best_xy[:, 0], best_xy[:, 1], color='0', lw=1.0, zorder=5, path_effects=[pe.Stroke(linewidth=2.4, foreground='white'), pe.Normal()])
axm.annotate(f"{abs(row[5]):.1f}° S", xy=(row[6], row[5]), xytext=(row[6] + 0.35, row[5] - 0.25), fontsize=7, ha='left', va='top', zorder=6)
axm.set_xlabel('Longitude', labelpad=2)
fig.text((X0 + WA + GAP) / 127, (FH - 1.0) / FH, '(b)', fontsize=8, va='top', ha='left')

# ---- keys under each panel
ky = (BOT_KEY - 0.5) / FH
fig.legend([Patch(facecolor='0.86', edgecolor='0.45', lw=0.6), Line2D([], [], color='0', lw=1.3), Line2D([], [], color='0', lw=0.9, ls=(0, (4, 1.6)))],
           ['Davey model + fuel: posterior density', 'Davey model + fuel: chi-squared', 'Davey model, no fuel: chi-squared'],
           loc='upper left', bbox_to_anchor=(0.5 / 127, ky), handlelength=1.6, handletextpad=0.5, labelspacing=0.3, borderaxespad=0, fontsize=7)
xb = (X0 + WA + GAP) / 127
fig.legend([Patch(facecolor='0.6', edgecolor='none'), Line2D([], [], color='0', lw=1.0)],
           ['Posterior routes, Davey model + fuel', 'Route with the lowest chi-squared'],
           loc='upper left', bbox_to_anchor=(xb, ky), handlelength=1.8, handletextpad=0.5, labelspacing=0.3, borderaxespad=0, fontsize=7)
fig.legend([Line2D([], [], **ARC['m2241']), Line2D([], [], **ARC['m0011']), Line2D([], [], **ARC['m0019b'])],
           ['5th arc, 22:41 UTC', '6th arc, 00:11 UTC', '7th arc, 00:19 UTC'],
           loc='upper left', bbox_to_anchor=(xb + 52 / 127, ky), handlelength=2.0, handletextpad=0.5, labelspacing=0.3, borderaxespad=0, fontsize=7)

cap = (f"(a) The smallest chi-squared of the 19 satellite values (10 timing and 9 frequency values) among all particles of all filter runs in each 0.5° band of latitude at 00:19:37 UTC, plotted at the band centre. "
       "Solid line: the Davey model with the fuel model (staggered engine fuel exhaustion, radar data, frequency noise standard deviation 4.32 Hz), conditional on engine power at 00:11; the posterior density is conditional on the same. "
       "Dashed line: the Davey model without the fuel model, with Davey's published settings, frequency noise standard deviation 7 Hz and no radar data; its frequency terms are therefore smaller for the same misfit, and its values are not on the same scale as the solid line. "
       f"The dotted vertical line is the lowest value of the solid line ({best:.1f}, band 37.5° to 38.0° S) plus 3.84. Radar data are not in the chi-squared. "
       f"Grey area: the posterior density of the latitude at 00:19:37 UTC for the Davey model with the fuel model (upper scale), drawn over its central 99 % interval ({abs(q005):.1f}° to {abs(q995):.1f}° S). "
       f"(b) All 32,000 posterior routes of the Davey model with the fuel model, shown as the number of routes crossing each 0.04° cell on a logarithmic grey scale; from 22:41 UTC the {N_NORTH:,} routes that end north of 30° S are drawn in front, in the same grey, so that their late left turn can be seen (positions every 10 minutes; the last 8 minutes drawn straight to 00:19:37). "
       f"Black: the route with the lowest chi-squared ({best:.1f}), which ends at {abs(row[5]):.1f}° S {row[6]:.1f}° E. The arcs are satellite timing arcs at 34,000 ft. Provisional.")
work = ("Sources: (a) fit_profile_runj_4families.csv (dfd4cd14; Davey + fuel = run-j-repro-radar seeds 1-4, 4 x 3.5M, deskstar job f7e8370a fit patch) and "
        "fit-profile-davey-fuel-recorded-with-without-0011.csv (194c9553, set 'all paths' = run ff-internal, 4 x 1.75M, job ba1648ce; tau 0.1-10 h, prior track 289.7 deg, BFO sd 7 Hz, no radar). "
        "Line = minimum over all particles of the runs, per 0.5 deg band. Approximate 4.32 Hz re-expression of the no-fuel line moves its minimum from 2.47 to 3.32 at 31.25 S (not drawn). "
        f"Density: run-j-repro-radar summary.json (16 seeds), 0.05 deg grid, 0.1 deg engine smoothing; central 99 % = {q005:.2f} to {q995:.2f}; peak {dd.max():.3f} per degree at {dl[dd.argmax()]:.2f}, placed at chi2 {PEAK_AT}. "
        f"(b) routes.npy seeds 1-16 (2,000 resampled draws each, equal weight, 600 s from 18:01:49), extended 468 s along the last segment (indicative); density = route length per 0.04 deg cell / cell size (approximately routes crossing the cell), tone = 0.18 + 0.82 log(1+n)/log(1+n_max), darkest grey {DARK}, bilinear display; base layer = all routes except the part after 22:41:49 of the {N_NORTH} routes ending north of 30 S, which is drawn in front as lines of grey {DARK} at opacity {NA} (a single line matches the light end of the scale, stacked lines reach the darkest grey).  "
        f"Best route: best-routes-repro-s2.npy (job 13fca24d), seed 2, true-track mode, chi2 {row[2]:.2f} = BTO {row[3]:.2f} + BFO {row[4]:.2f}. "
        "The no-fuel model has a lower band minimum, but on the 7 Hz scale and with no stored route, so the drawn route is the lowest on the 4.32 Hz scale. Arcs: BTO contours at 34,000 ft. Provisional.")
files = J.save_jon(fig, NAME, cap, work, outdir='figs2'); plt.close(fig)
for f_ in files:
    if f_.endswith('.png'): print(f_, J.greyscale_check(f_))
print('H mm', round(H, 1), 'FH mm', round(FH, 1), 'WA', round(WA, 1), 'WB', round(WB, 1), 'q', round(q005, 2), round(q995, 2), 'DTOP', round(DTOP, 3))
