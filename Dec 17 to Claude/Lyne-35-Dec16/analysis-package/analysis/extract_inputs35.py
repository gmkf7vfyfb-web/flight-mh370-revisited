from photo import *
od=Path('expanded/inputs');od.mkdir(exist_ok=True,parents=True)
for fam in ['df','wp']:
 z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{fam}.npz')
 np.savez_compressed(od/f'{fam}.npz',**{k:z[k] for k in ['latitude_deg','longitude_deg','log_weight_D7','log_weight_D10','seed']})
files=[('drift_V0_run1.npz','globcurrent'),('drift_GLORYS_V4_run1.npz','glorys12'),('drift_fine_GC_V0.npz','gc-fine')]
for f,m in files:
 z=np.load(src/f);print(m,z['arr'].max(),timestamp(2015,7,29)-1394237977.)
for sig,delay in [(10,20),(50,20),(25,60)]:
 t=pd.concat([grid_scores(f,m,sig,delay) for f,m in files],ignore_index=True)
 t[t.part=='full'].to_csv(od/f'photo-{sig}-{delay}.csv',index=False)
