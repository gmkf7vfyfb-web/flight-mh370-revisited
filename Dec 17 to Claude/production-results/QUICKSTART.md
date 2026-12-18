# Working with the completed MH370 run

[Findings and methods](tables-and-fields/FINDINGS.md) · [Individual figures](figures/) · [Table 1](tables-and-fields/Table-1.csv) · [Search rankings](diagnostics/production-search-ranks.csv) · [File register](production-artifacts.json)

## Using the row data

The paper archive contains thirty-two reduced files covering all sixteen seeds, with source hashes, evidence, flight histograms and impact rows. The reader needs Python and NumPy. The excerpt below calculates the BTO-treatment median impact latitude after conditioning on drift, including Australian non-finds. It combines the unnormalised weights across seeds before normalization.

```sh
gh release download dec17-2026-run-j-production -R gmkf7vfyfb-web/flight-mh370-revisited -p paper-results-and-per-seed-inputs.tar.zst -p production-artifacts.json
python3 - <<'PYVERIFY'
import hashlib, json
from pathlib import Path
path = Path('paper-results-and-per-seed-inputs.tar.zst')
register = json.loads(Path('production-artifacts.json').read_text())
entry = next(x for x in register['assets'] if x['asset'] == path.name)
with path.open('rb') as stream:
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
        digest.update(block)
assert path.stat().st_size == entry['bytes'] and digest.hexdigest() == entry['sha256']
PYVERIFY
zstd -dc paper-results-and-per-seed-inputs.tar.zst | tar -xf -
```

```python
from pathlib import Path
import numpy as np

latitude = []
log_weight = []
files = sorted(Path('paper-inputs').glob('seed-*-impact.npz'))
assert len(files) == 16
for source in files:
    with np.load(source) as rows:
        latitude.append(-rows['lat'].astype(float))
        log_weight.append(rows['D7'].astype(float) + rows['drift'])
lat, lw = np.concatenate(latitude), np.concatenate(log_weight)
ok = np.isfinite(lat) & np.isfinite(lw)
lat, lw = lat[ok], lw[ok]
order = np.argsort(lat)
weights = np.exp(lw[order] - lw.max())
cdf = np.cumsum(weights)
print(np.interp(0.5, cdf / cdf[-1], lat[order]), 'degrees south')
```

The endpoint columns `D7`, `D8`, `D9` and `D10` include the flight evidence, terminal model and corresponding endpoint measurements. Use the endpoint column alone for flight-only or add `finds` for recovered debris only. Add `drift` for debris plus Australian non-finds. The separate `drift_photo` column already combines this drift likelihood with the conditional RNZAF photograph–Réunion likelihood. The no-detection update adds `log(miss)` after selecting the evidence scenario. Latitudes in the rows are signed degrees, longitudes are degrees east and energy is in GJ.

The [trial and full island comparison](tables-and-fields/trial-and-production-islands.csv) measures geometric overlap at a common smoothing scale. [Seed contributions](tables-and-fields/impact-summary.csv), [optical-epoch ancestry](tables-and-fields/pixel-ancestry-by-seed-and-mode.csv) and [held-out search scores](diagnostics/production-search-ranks.csv) quantify Monte Carlo sensitivity.

For native arrays, each core and terminal archive and compact ZIP is indexed by tag, filename, byte count and SHA-256 in the register. Each native member also has its own digest. The initial handoff holds the contemporary inputs, drift release simulations, seismic and acoustic work and control runs. The completed figures and paper outputs use the new production ensemble.

[Earlier handoff and data restore instructions](../README.md) · [Run and monitoring source](../production-continuation/) · [Numerical and plotting programs](analysis/)
