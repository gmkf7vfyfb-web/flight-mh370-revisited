from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
base=here.parent
dest=here/'compact-primary'
dest.mkdir(exist_ok=True)
for name in ['waypoints-large-radar','waypoints-tempered-sat-omit','waypoints-tempered-h150420','waypoints-tempered-h150420-sat']:
    root=base if '-large-' in name else here
    for s in (11,12,13,14):
        p=root/(name+'-terminal')/f'final-{s}.npz'
        if not p.with_suffix('.json').exists():continue
        target=dest/(name+'-'+str(s)+'.npz')
        if target.exists():continue
        with (root/name/'bto-bfo'/f'seed-{s}/handoff-m2241/handoff.toml').open() as f:
            z0=next(float(ln.split()[-1]) for ln in f if ln.startswith('log_evidence = '))
        with np.load(p) as z:
            ok=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat'])&np.isfinite(z['lon'])
            logbase=z0+z['lw'][ok].astype(float)+z['C_g75'][ok].astype(float)
            np.savez_compressed(target,latitude=z['lat'][ok],longitude=z['lon'][ok],base_log_weight=logbase,D7=z['D_D7'][ok],D10=z['D_D10'][ok])
