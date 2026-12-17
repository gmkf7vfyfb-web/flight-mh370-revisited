"""Recheck the archived primary water-entry search. Run with NumPy and pyproj.
Reads only existing project data. Prints the audit to standard output.
The posterior-mean comparison is an exploratory addition on 2026-12-16.
"""
from pathlib import Path
import csv
import datetime as dt
import hashlib
import io
import sys
import zipfile
import numpy as np
import pyproj

base = Path(__file__).resolve().parents[1] / 'seismic-detection'
downloads = Path.home() / 'Downloads'
source = downloads / 'mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz'
print('2026-12-16 seismic audit. Deterministic, no random sampling. UTC. WGS84.')
print(sys.version, 'NumPy', np.__version__, 'pyproj', pyproj.__version__)
def read(path):
    print(path, hashlib.sha256(path.read_bytes()).hexdigest())
    return path
e = np.load(read(source))
b = np.load(read(base / 'direct_network_basis.npz'))
s = np.load(read(base / 'MH370_seismic_likelihood.npz'))
l = np.load(read(downloads / 'seismic-likelihood-by-row-2026-11-26.npz'))
assert str(l['handoff_sha256']) == hashlib.sha256(source.read_bytes()).hexdigest()
for key in ('latitude_deg', 'longitude_deg', 'impact_s_after_001929'):
    np.testing.assert_array_equal(e[key], b[key])
np.testing.assert_array_equal(s['row'], np.arange(501102))
np.testing.assert_array_equal(s['marine'], b['marine'])
np.testing.assert_array_equal(s['log_weight_D10'], e['log_weight_D10'])
marine = np.flatnonzero(b['marine'])
lat, lon = b['latitude_deg'][marine], b['longitude_deg'][marine]
t = 1169. + b['impact_s_after_001929'][marine]
print('Marine rows', len(marine), 'rows with native predictions', l['has_prediction'].sum())
weights = {}
band = (e['latitude_deg'] >= -38) & (e['latitude_deg'] <= -36)
for model in ['D10','D7']:
    w = np.exp(e['log_weight_' + model].astype(float))
    w /= w.sum()
    weights[model] = w[marine] / w[marine].sum()
    print(model, '36–38 S baseline and separate sensitivities (%)')
    for name, lr in [('baseline', np.ones_like(w)), ('five weak', s['weak_null_LR']),
                     ('five strong', s['strong_null_LR']), ('100 sites', l['likelihood_ratio_primary'])]:
        print(name, round(100 * np.sum((w * lr)[band]) / np.sum(w * lr), 5))

z = zipfile.ZipFile(read(base / 'MH370_primary_full_arc_checkpoint.zip'))
sites = ['G.AIS', 'II.COCO', 'G.PAF', 'G.CRZF']
coords = {r['station']:r for r in csv.DictReader(io.StringIO(z.read('march_blocks/windows_all_stations.csv').decode()))}
dist = []
for site in sites:
    c = coords[site]
    dist.append(pyproj.Geod(ellps='WGS84').inv(np.full(len(lat),float(c['lon'])),
                np.full(len(lat),float(c['lat'])),lon,lat)[2] / 1000)
speeds = [1.45, 1.48, 1.52]
cells = np.concatenate([np.rint((t + np.array(dist)/v - 15)/5).T.astype('i4') for v in speeds])
unique, inverse = np.unique(cells, axis=0, return_inverse=True)
inverse = inverse.ravel()
print('Unique four-site 5-second timing tuples', len(unique))
assert len(unique) == 1034810
# Equal speed weights for the additional diagnostic only. Equivalent rows share a score.
mass = {k:np.bincount(inverse, weights=np.tile(v/3,3), minlength=len(unique)) for k,v in weights.items()}
with read(base / 'seismic_only_search.csv').open() as f:
    old = {int(r['day']):r for r in csv.DictReader(f) if float(r['coverage'])>=0.90}
results = []
check = {k:[] for k in weights}
for day, saved in sorted(old.items()):
    mid = int(dt.datetime(2014,3,day,tzinfo=dt.timezone.utc).timestamp()/5)
    values = []
    for j, site in enumerate(sites):
        filename = f"march_blocks/data/blk/{site.split('.')[1]}_201403{day:02d}.npz"
        with np.load(io.BytesIO(z.read(filename))) as data:
            rms = np.sqrt(np.convolve(data['E'],np.ones(6),'valid')/30)
            offset = mid - int(data['k0'])
        bg = rms[max(0,offset+60):max(0,min(len(rms),offset+1500))]
        assert np.isfinite(bg).sum() >= 720
        index = offset + unique[:,j]
        ok = (index>=0) & (index<len(rms))
        x = np.full(len(index),np.nan)
        x[ok] = rms[index[ok]] / np.nanmedian(bg)
        values.append(x)
    x = np.array(values).T
    valid = np.isfinite(x).all(axis=1)
    score = np.sort(x,axis=1)[:,-2]
    i = np.argmax(np.where(valid,score,-np.inf))
    np.testing.assert_allclose([valid.mean(),score[i]], [float(saved['coverage']),float(saved['score'])], rtol=1e-9)
    if day == 8:
        print('Winning UTC centers in seconds, station order', sites, unique[i]*5+15)
        print('Relative RMS',x[i])
        print('Rows and speed indices matching winning tuple',[(int(marine[k%len(marine)]), speeds[k//len(marine)]) for k in np.flatnonzero(inverse==i)][:15])
        print('Mass of winning time tuple', {k:float(v[i]) for k,v in mass.items()})
        print('Mass of all ties at maximum', {k:float(v[valid & (score==score[i])].sum()) for k,v in mass.items()})
    # Compare the matched score with independent draws from each site's own
    # predicted-time distribution, conditional on the same speed. Preserve each
    # station's amplitude distribution, breaking only the common flight row.
    # Integrate P(second highest > u) exactly over the empirical support.
    def independent_mean(y, w):
        levels, inv = np.unique(y, return_inverse=True)
        inv = inv.reshape(y.shape)
        cdf = np.array([np.cumsum(np.bincount(inv[:,j],weights=w,minlength=len(levels))) for j in range(y.shape[1])])
        below = np.prod(cdf,axis=0)
        for j in range(y.shape[1]):
            below += (1-cdf[j])*np.prod(np.delete(cdf,j,axis=0),axis=0)
        return levels[0] + np.sum((1-below[:-1])*np.diff(levels))
    assert valid.all()
    for model,w in weights.items():
        expected = []
        for speed_index in range(3):
            y = x[inverse.reshape(3,-1)[speed_index]]
            expected.append(independent_mean(y, w))
        v = mass[model]
        matched = np.sum(v*score)
        marginals = np.sum(x*v[:,None],axis=0)
        leave = [np.sum(v*np.sort(np.delete(x,j,axis=1),axis=1)[:,1]) for j in range(4)]
        check[model].append([day,matched,np.mean(expected),matched-np.mean(expected),*marginals,*leave])
    results.append([day, score[i]] + [np.sum(score[valid]*v[valid])/v[valid].sum() for v in mass.values()])
print('Day, original maximum, exploratory posterior-mean score D10, D7')
for row in results:
    print(row[0], *[round(float(x),7) for x in row[1:]])
r = np.array(results)
for j, label in enumerate(['Original maximum','D10 weighted mean','D7 weighted mean'],1):
    print(label, 'rank (1 strongest)', (r[:,j]>=r[r[:,0]==8,j][0]).sum(), 'of', len(r))
print('All eligible daily maxima match the original table. No raw waveforms reprocessed.')
print('Additional exploratory comparisons, not independent confirmation.')
for name, data in check.items():
    a = np.array(data)
    print(name, 'day, matched, independent, difference, marginal means (sites in listed order), leave-one-out (same order)')
    for row in data:
        print(int(row[0]), *[round(float(x),7) for x in row[1:]])
    print('March 8 ranks, highest first for each column after day', np.sum(a[:,1:]>=a[a[:,0]==8,1:],axis=0))
