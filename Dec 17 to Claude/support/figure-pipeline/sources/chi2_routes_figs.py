"""Smallest satellite chi-squared per 0.5-degree band of 00:19 latitude, in Journal of Navigation form.
Set H (horizontal, latitude along the x axis): 1 Davey + fuel; 2 + Davey model without fuel model;
3 + waypoint/airway; 4 + expanded Mach range. Set V (vertical, latitude along the y axis), same four line sets,
with a second panel: Davey + fuel posterior routes grouped by end latitude and the best-fitting route of six bands.
Inputs: fit_profile_runj_4families.csv (artifact dfd4cd14), fit-profile-davey-fuel-recorded-with-without-0011.csv
(artifact 194c9553, set 'all paths'), best-routes-repro-s1/s2.npy (job 13fca24d, artifact 7d08a48e),
routes.npy of run-j-repro-radar seeds 1-16, satcom observations + Inmarsat ephemeris (arcs), Natural Earth 10 m land."""
import sys, json, textwrap, numpy as np, pandas as pd
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon as MPoly
from matplotlib.collections import PatchCollection, LineCollection
from matplotlib.ticker import MultipleLocator, FuncFormatter
from shapely.geometry import shape, box
import jon_helper as J
J.jon_style()
MM = 1 / 25.4
OUT = 'figs'
LATMIN, LATMAX = -41.0, -8.0
CHIMAX = 20.0

# ---------------- chi-squared profiles ----------------
f4 = pd.read_csv('fit4.csv'); fd = pd.read_csv('fitdavey.csv')
grid = np.round(np.arange(-41.75, -6.99, 0.5), 2)
def prof(df, col):
    s = df.set_index(df['lat_band_centre_deg'].round(2))[col]
    return s.reindex(grid).values
DF = f4[f4.family == 'Davey model + fuel']
fam = {
    'fuel': prof(DF, 'min_chi2'),
    'nofuel': prof(fd[fd.set == 'all paths'], 'min'),
    'wp': prof(f4[f4.family == 'waypoint/airway'], 'min_chi2'),
    'free': prof(f4[f4.family == 'free flight'], 'min_chi2'),
}
lo, hi = prof(DF, 'seed_min_lo'), prof(DF, 'seed_min_hi')
share = prof(DF, 'posterior_mass') * 100
best_fuel = np.nanmin(fam['fuel']); REF = best_fuel + 3.84
assert abs(best_fuel - 5.540382) < 1e-4
STY = {
    'fuel':   dict(color='0', lw=1.3, ls='-'),
    'nofuel': dict(color='0', lw=0.9, ls=(0, (4, 1.6))),
    'wp':     dict(color='0', lw=0.9, ls=(0, (5, 1.5, 1, 1.5))),
    'free':   dict(color='0', lw=1.0, ls=(0, (1, 1.2))),
}
LAB = {
    'fuel':   'Davey model + fuel model, conditional on engine power at 00:11',
    'nofuel': 'Davey model, no fuel model',
    'wp':     'Waypoint/airway hypothesis, same fuel model and condition',
    'free':   'Expanded Mach range, same fuel model and condition',
}
SETS = {1: ['fuel'], 2: ['fuel', 'nofuel'], 3: ['fuel', 'nofuel', 'wp'], 4: ['fuel', 'nofuel', 'wp', 'free']}
SLUG = {1: 'davey-fuel', 2: 'plus-davey-no-fuel', 3: 'plus-waypoints', 4: 'plus-expanded-mach'}

# ---------------- best-fitting routes of six bands (Davey + fuel) ----------------
B = []
for s in (1, 2):
    for r in np.load(f'br/out/best-routes-repro-s{s}.npy'): B.append(np.concatenate([[s], r]))
B = np.array(B)          # col 0 seed, 1 stratum, 2 band south edge, 3 chi2, 4 bto, 5 bfo, 6 lat, 7 lon, ... 13: route pairs
SEL_EDGES = [-38.0, -36.5, -32.5, -27.0, -22.0, -17.5]
best_rows = []
for e in SEL_EDGES:
    sub = B[B[:, 2] == e]; best_rows.append(sub[np.argmin(sub[:, 3])])
T0 = 1394215309.0   # 18:01:49 UTC
T2315 = 1394234102.0  # 23:15:02 UTC, satellite telephone call (frequency data only)
def at(route, t):
    k = int(np.floor((t - T0) / 600)); k = max(0, min(k, len(route) - 2)); fr = (t - (T0 + 600 * k)) / 600
    return route[k] + (route[k + 1] - route[k]) * fr
best_routes = []
for r in best_rows:
    rb = r[13:].reshape(-1, 2); fin = r[6:8]
    best_routes.append(dict(xy=np.vstack([rb[:, ::-1], fin[::-1]]), p2315=at(rb, T2315), lat=fin[0], chi2=r[3],
                            band_c=r[2] + 0.25, seed=int(r[0]), stratum=int(r[1]), bto=r[4], bfo=r[5]))
# ---------------- posterior route sample (Davey + fuel, 16 seeds) ----------------
RUNJ = '/Users/pete/Downloads/mh370-exchange/core/run-j/run-j-repro-radar/bto-bfo/seed-{s}/routes.npy'
R = np.concatenate([np.load(RUNJ.format(s=s)).astype(float) for s in range(1, 17)])
assert R.shape == (32000, 38, 2) and not np.isnan(R).any()
ext = R[:, -1, :] + (R[:, -1, :] - R[:, -2, :]) * (468 / 600)
RX = np.concatenate([R, ext[:, None, :]], axis=1)[:, :, ::-1]     # (lon, lat), 39 points, last = 00:19:37 (straight)
north = RX[:, -1, 1] > -30.0
N_NORTH = int(north.sum()); N_SOUTH = int((~north).sum())
rng = np.random.default_rng(20261120)
south_idx = np.where(~north)[0]; south_pick = rng.choice(south_idx, size=N_SOUTH // 60, replace=False)
K2241 = 28   # 22:41:49 UTC
arcs = dict(np.load('arcs.npz'))
land = json.load(open('/Users/pete/Downloads/mh370-settling-work/settling-engine/geo/ne_10m_land.geojson'))
BOX = box(82, -43, 110, -6)
landg = [g for g in (shape(f['geometry']).intersection(BOX) for f in land['features']) if not g.is_empty]

def flat(v, p): return f"{abs(v):.0f}° S" if v < 0 else (f"{v:.0f}° N" if v > 0 else '0°')
def flon(v, p): return f"{v:.0f}° E"

def chi_handles(keys, vertical):
    h = [Line2D([], [], **STY[k]) for k in keys]; l = [LAB[k] for k in keys]
    h += [Patch(facecolor='0.85', edgecolor='none'), Patch(facecolor='0.55', edgecolor='none'),
          Line2D([], [], color='0.35', lw=0.6, ls=(0, (2, 2)))]
    l += ['Range over four filter runs (Davey model + fuel model)',
          'Share of posterior per 0.5° band (Davey model + fuel model)',
          'Smallest Davey model + fuel model value + 3.84']
    if vertical:
        h += [Line2D([], [], marker='D', ls='', ms=3.5, mfc='0', mec='0')]; l += ['Band of a route in (b)']
    return h, l

def wrap(labels, width): return ['\n'.join(textwrap.wrap(s, width)) for s in labels]

def draw_profiles(ax, keys, vertical):
    for k in keys[::-1]:
        y = np.where(np.isfinite(fam[k]), fam[k], np.nan)
        if vertical: ax.plot(y, grid, zorder=4 if k == 'fuel' else 3, **STY[k])
        else: ax.plot(grid, y, zorder=4 if k == 'fuel' else 3, **STY[k])
    m = np.isfinite(lo) & np.isfinite(hi)
    if vertical: ax.fill_betweenx(grid, np.where(m, lo, np.nan), np.where(m, hi, np.nan), color='0.85', lw=0, zorder=1)
    else: ax.fill_between(grid, np.where(m, lo, np.nan), np.where(m, hi, np.nan), color='0.85', lw=0, zorder=1)
    if vertical: ax.axvline(REF, color='0.35', lw=0.6, ls=(0, (2, 2)), zorder=2)
    else: ax.axhline(REF, color='0.35', lw=0.6, ls=(0, (2, 2)), zorder=2)

# ---------------- captions ----------------
DESC = {
    'fuel': 'The solid line is the Davey model with the fuel model (staggered engine fuel exhaustion, radar data, frequency noise standard deviation 4.32 Hz), conditional on engine power at 00:11.',
    'nofuel': "The dashed line is the Davey model without the fuel model, with Davey's published settings, frequency noise standard deviation 7 Hz and no radar data. Its frequency terms are therefore smaller for the same misfit, and its values are not on the same scale as the other lines.",
    'wp': 'The dash-dot line is the waypoint/airway conditional hypothesis, with the same fuel model and condition.',
    'free': 'The dotted line has an expanded Mach range (0.70 to 0.87 in cruise, 0.45 to 0.87 before 18:40) and an optional turn at 18:22:12, with the same fuel model and condition.',
}
def caption(keys, vertical):
    c = ('The smallest chi-squared of the 19 satellite values (10 timing and 9 frequency values) among all particles in each 0.5° band of latitude at 00:19:37 UTC, '
         'for four independent filter runs of each model. ')
    c += ' '.join(DESC[k] for k in keys) + ' '
    c += ('Light grey: range of the band minimum over the four runs (Davey model + fuel model). Dark grey bars: share of the posterior in each band (Davey model + fuel model). '
          f'The thin dashed {"vertical" if vertical else "horizontal"} line is the smallest value of the Davey model + fuel model ({best_fuel:.1f}, band 37.5° to 38.0° S) plus 3.84. '
          'Values are plotted at the band centre. Values above 20 are off the scale. Radar data are not in the chi-squared. ')
    if vertical:
        c += (f'(b) Posterior routes of the Davey model + fuel model (32,000 routes from 16 runs, positions every 10 minutes, the last 8 minutes drawn straight to 00:19:37). '
              f'Dark grey: all {N_NORTH:,} routes that end north of 30° S, drawn from 22:41 UTC. Light grey: one in 60 of the {N_SOUTH:,} routes that end south of 30° S. '
              'Black: the route with the smallest chi-squared in each of six bands (marked by diamonds in (a)); circles show their positions at 23:15 UTC (satellite telephone call, frequency data only). '
              'The arcs are the satellite timing arcs at 34,000 ft for 22:41 (dotted), 00:11 (dashed) and 00:19 (thick grey). ')
    c += 'Provisional.'
    return c
def working(keys, vertical):
    w = ('Sources: fit_profile_runj_4families.csv (Run J, seeds 1-4 per family, deskstar job f7e8370a output-only fit patch, gates A and B passed). '
         'Davey model + fuel = run-j-repro-radar (16 x 3.5M; profile uses seeds 1-4, 4 x 3.5M), fuel stack, staggered exhaustion, radar, BFO sd 4.32 Hz, power at 00:11. ')
    if 'nofuel' in keys: w += ("No fuel model = run ff-internal (fuel-feasibility rebuild 30 Oct, job ba1648ce, 4 x 1.75M): Davey model, tau 0.1-10 h, prior track 289.7 deg, Inmarsat ephemeris, BFO sd 7 Hz, no radar, fuel recorded but not used, set 'all paths' of table 194c9553. "
                               "Its chi-squared uses 7 Hz; an approximate re-expression at 4.32 Hz (BFO terms x s2/(s2 - 49 + 18.64), s2 = geometric-mean predictive variance per particle) moves its minimum from 2.47 to 3.32 at 31.25 S (not on the chart). ")
    if 'wp' in keys: w += 'Waypoint/airway = run-j-waypoints seeds 1-4 (7M each). '
    if 'free' in keys: w += 'Expanded Mach range = run-j-free seeds 1-4 (7M each; family dropped from Results 30 Oct; minimum 2.51 at 16.75 S rests on posterior mass 3e-7). '
    w += f'Band minimum = min over seeds of per-seed minimum; seed range shaded for Davey + fuel only; bands with fewer than four seeds are kept. Reference line {best_fuel:.2f} + 3.84 = {REF:.2f}. '
    if vertical:
        w += ('(b) routes.npy seeds 1-16 (2,000 resampled draws each, 600 s from 18:01:49), extended 468 s along the last segment (indicative); north/south split on the extended end point at 30 S; '
              'south sample random 1 in 60 (fixed seed). Best routes from best-routes-repro-s1/s2.npy (job 13fca24d; seeds 1-2 only, all five autopilot modes): '
              + '; '.join(f"{abs(b['lat']):.1f} S chi2 {b['chi2']:.2f} (seed {b['seed']}, mode {b['stratum']})" for b in best_routes) +
              '. Arcs: BTO contours at 34,000 ft, satcom-observations.csv and Inmarsat ephemeris (7th arc = 00:19:37 value). Land: Natural Earth 10 m. ')
    w += 'Provisional.'
    return w

# ---------------- horizontal set ----------------
def horizontal(n):
    keys = SETS[n]
    fig = plt.figure(figsize=(127 * MM, 62 * MM))
    ax = fig.add_axes([12 / 127, 12 / 62, 58 / 127, 47 / 62])
    axs = ax.twinx(); axs.set_zorder(0); ax.set_zorder(1); ax.patch.set_visible(False)
    axs.bar(grid, share, width=0.5, color='0.55', lw=0, zorder=0)
    axs.set_ylim(0, 100); axs.set_yticks([0, 10, 20]); axs.spines['right'].set_visible(True); axs.spines['top'].set_visible(False)
    axs.set_ylabel('Share of posterior per\n0.5° band (%)', fontsize=7, labelpad=2); axs.yaxis.set_label_coords(1.09, 0.13)
    axs.tick_params(axis='y', labelsize=7)
    draw_profiles(ax, keys, vertical=False)
    ax.set_xlim(LATMIN, LATMAX); ax.set_ylim(0, CHIMAX)
    ax.xaxis.set_major_locator(MultipleLocator(4)); ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.xaxis.set_major_formatter(FuncFormatter(flat)); ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.set_xlabel('Latitude at 00:19:37 UTC'); ax.set_ylabel('Smallest chi-squared\n(19 satellite values)')
    h, l = chi_handles(keys, vertical=False)
    fig.legend(h, wrap(l, 29), loc='upper left', bbox_to_anchor=(85 / 127, 59.5 / 62), handlelength=2.6, labelspacing=0.55, borderaxespad=0, fontsize=7)
    name = f'fig-chi2-horizontal-{n}-{SLUG[n]}'
    files = J.save_jon(fig, name, caption(keys, False), working(keys, False), outdir=OUT); plt.close(fig)
    return files

# ---------------- vertical set with routes ----------------
LON0, LON1 = 84.0, 108.0
def vertical(n):
    keys = SETS[n]
    H = 81.0; asp = np.cos(np.radians(0.5 * (LATMIN + LATMAX)))
    WMAP = H * (LON1 - LON0) * asp / (LATMAX - LATMIN)
    FH = H + 27.0; x0 = 12.0; wa = 22.0; gap = 3.0
    fig = plt.figure(figsize=(127 * MM, FH * MM))
    ya = 15.0 / FH; ha = H / FH
    ax = fig.add_axes([x0 / 127, ya, wa / 127, ha])
    axm = fig.add_axes([(x0 + wa + gap) / 127, ya, WMAP / 127, ha])
    # (a)
    axs = ax.twiny(); axs.set_zorder(0); ax.set_zorder(1); ax.patch.set_visible(False)
    axs.barh(grid, share, height=0.5, color='0.55', lw=0)
    axs.set_xlim(0, 100); axs.set_xticks([0, 20]); axs.spines['top'].set_visible(True); axs.spines['right'].set_visible(False)
    axs.set_xlabel('Share of posterior\nper 0.5° band (%)', fontsize=7, labelpad=2); axs.tick_params(axis='x', labelsize=7)
    draw_profiles(ax, keys, vertical=True)
    for b in best_routes: ax.plot(b['chi2'], b['band_c'], 'D', ms=3.2, mfc='0', mec='0', zorder=6)
    ax.set_ylim(LATMIN, LATMAX); ax.set_xlim(0, CHIMAX)
    ax.yaxis.set_major_locator(MultipleLocator(5)); ax.yaxis.set_minor_locator(MultipleLocator(1)); ax.yaxis.set_major_formatter(FuncFormatter(flat))
    ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5))
    ax.set_xlabel('Smallest chi-squared\n(19 satellite values)'); ax.set_ylabel('Latitude (at 00:19:37 UTC in (a))')
    fig.text(1.0 / 127, (FH - 3.0) / FH, '(a)', fontsize=8, va='top', ha='left')
    # (b)
    axm.set_xlim(LON0, LON1); axm.set_ylim(LATMIN, LATMAX)
    for sp in ('top', 'right'): axm.spines[sp].set_visible(True)
    axm.xaxis.set_major_locator(MultipleLocator(8)); axm.xaxis.set_minor_locator(MultipleLocator(2)); axm.xaxis.set_major_formatter(FuncFormatter(flon))
    axm.yaxis.set_major_locator(MultipleLocator(5)); axm.yaxis.set_minor_locator(MultipleLocator(1)); axm.tick_params(axis='y', labelleft=False)
    axm.grid(True, which='major', color='0.9', lw=0.3); axm.set_axisbelow(True)
    pats = []
    for g in landg:
        for p in ([g] if g.geom_type == 'Polygon' else [q for q in g.geoms if q.geom_type == 'Polygon']): pats.append(MPoly(np.asarray(p.exterior.coords), closed=True))
    axm.add_collection(PatchCollection(pats, facecolor='0.82', edgecolor='0.5', lw=0.3, zorder=1))
    axm.add_collection(LineCollection([RX[i] for i in south_pick], colors='0.74', linewidths=0.25, zorder=2))
    axm.add_collection(LineCollection([RX[i, K2241:] for i in np.where(north)[0]], colors=[(0.2, 0.2, 0.2, 0.22)], linewidths=0.3, zorder=3))
    ARC = {'m2241': dict(color='0.25', lw=0.6, ls=(0, (1, 1.2))), 'm0011': dict(color='0.25', lw=0.6, ls=(0, (4, 2))), 'm0019b': dict(color='0.5', lw=1.5, ls='-')}
    for k, st in ARC.items():
        a = arcs[k]; a = a[np.argsort(a[:, 0])]; axm.plot(a[:, 1], a[:, 0], zorder=4, solid_capstyle='butt', **st)
    for b in best_routes:
        axm.plot(b['xy'][:, 0], b['xy'][:, 1], color='0', lw=0.85, zorder=5, solid_joinstyle='round')
        axm.plot(b['p2315'][1], b['p2315'][0], 'o', ms=3.0, mfc='white', mec='0', mew=0.7, zorder=6)
    axm.set_xlabel('Longitude'); J.letter(axm, '(b)', dx=0.0, dy=1.02)
    h, l = chi_handles(keys, vertical=True)
    h += [Line2D([], [], color='0', lw=0.85), Line2D([], [], marker='o', ls='', ms=3.0, mfc='white', mec='0', mew=0.7),
          Line2D([], [], color='0.3', lw=0.8), Line2D([], [], color='0.74', lw=0.8),
          Line2D([], [], **ARC['m2241']), Line2D([], [], **ARC['m0011']), Line2D([], [], **ARC['m0019b'])]
    l += ['Route with the smallest chi-squared in its band', 'Position at 23:15 UTC',
          'Routes that end north of 30° S (all, from 22:41 UTC)', 'Routes that end south of 30° S (one in 60)',
          '5th arc, 22:41 UTC', '6th arc, 00:11 UTC', '7th arc, 00:19 UTC']
    xk = x0 + wa + gap + WMAP + 2.0
    fig.legend(h, wrap(l, 23), loc='upper left', bbox_to_anchor=(xk / 127, (15.0 + H + 6.0) / FH), handlelength=2.2, handletextpad=0.5,
               labelspacing=0.45, borderaxespad=0, fontsize=7)
    name = f'fig-chi2-routes-vertical-{n}-{SLUG[n]}'
    files = J.save_jon(fig, name, caption(keys, True), working(keys, True), outdir=OUT); plt.close(fig)
    return files, WMAP, xk

if __name__ == '__main__':
    print('north', N_NORTH, 'south', N_SOUTH, 'south drawn', len(south_pick), 'REF', round(REF, 3))
    for b in best_routes: print('best', round(b['lat'], 3), round(b['chi2'], 3), b['seed'], b['stratum'], 'p2315', np.round(b['p2315'], 2))
    for n in (1, 2, 3, 4):
        fs = horizontal(n); fv, wmap, xk = vertical(n)
        for f in fs + fv:
            if f.endswith('.png'): print(f, J.greyscale_check(f))
    print('map width mm', round(wmap, 1), 'key x mm', round(xk, 1))
