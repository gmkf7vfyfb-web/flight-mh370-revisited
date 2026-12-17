"""Export surface inputs sufficient to reapply either drift model or either observation."""
from pathlib import Path
import numpy as np
def write_rows(case,destination):
 files=sorted(Path(case+'-terminal').glob('final-*.npz'))
 if len(files)!=4:raise RuntimeError('Incomplete '+case)
 destination.mkdir(exist_ok=True,parents=True)
 epoch='m2241' if case.startswith('waypoints') else 'm0011'
 for p in files:
  seed=int(p.stem.split('-')[-1]);handoff=Path(case)/'bto-bfo'/f'seed-{seed}'/('handoff-'+epoch)/'handoff.toml'
  with handoff.open() as inp:
   for line in inp:
    if line.startswith('log_evidence = '):lnz=float(line.split()[-1]);break
   else:raise RuntimeError('Missing handoff evidence')
  z=np.load(p);ok=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat'])&np.isfinite(z['lon'])
  base=z['lw'][ok].astype(float)+lnz+z['C_g75'][ok].astype(float)
  np.savez_compressed(destination/f'{case}-{seed}.npz',latitude=z['lat'][ok],longitude=z['lon'][ok],terminal_row=np.flatnonzero(ok).astype('i4'),base_log_weight=base,D7=z['D_D7'][ok],D10=z['D_D10'][ok])
if __name__=='__main__':
 for family in ['df','waypoints']:
  for state in ['csl','radar']:
   write_rows(family+'-large-'+state,Path('package/impact-particles'))
