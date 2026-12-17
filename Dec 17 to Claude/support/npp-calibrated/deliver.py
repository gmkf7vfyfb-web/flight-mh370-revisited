"""Collect the completed comparisons. All latitudes in the tables are degrees south."""
from pathlib import Path
import pandas as pd,numpy as np,zipfile,shutil,json,hashlib
here=Path(__file__).resolve().parent
out=Path('/Users/pete/Documents/MH370-analysis/NPP-observation-model')
out.mkdir(exist_ok=True,parents=True)
arch=Path('/Users/pete/Documents/MH370-analysis/Lyne-35-Dec16/analysis-package')
cases=[p.parent.name for p in sorted((here/'scores').glob('*/complete'))]
table=pd.concat([pd.read_csv(here/'scores'/c/'summary.csv') for c in cases],ignore_index=True)
controls={'waypoints-tempered-h150420-sat':'waypoints-tempered-sat-omit','waypoints-tempered-h150420':'waypoints-large-radar','waypoints-tempered-sat':'waypoints-tempered-sat-omit','waypoints-tempered':'waypoints-large-radar','df-tempered':'df-large-radar','df-pixel':'df-large-radar','waypoints-pixel':'waypoints-large-radar','waypoints-tempered-raw':'waypoints-large-radar','waypoints-tempered-wide':'waypoints-large-radar','waypoints-large-csl':'waypoints-large-radar','df-large-csl':'df-large-radar'}
comparisons=[]
for post,pre in controls.items():
    if not {pre,post}.issubset(cases):continue
    after=table[table['case']==post]
    before=table[table['case']==pre]
    both=before.merge(after,on=['endpoint','treatment','stage'],suffixes=('_control','_csl'))
    for _,r in both.iterrows():
        diff=np.array([r['without_'+str(i)+'_csl']-r['without_'+str(i)+'_control'] for i in range(11,15)])
        comparisons.append(dict(conditional_run=post,control_run=pre,endpoint=r.endpoint,treatment=r.treatment,stage=r.stage,control_q05_S=r.p05_s_control,control_median_S=r.median_s_control,control_q95_S=r.p95_s_control,conditional_q05_S=r.p05_s_csl,conditional_median_S=r.median_s_csl,conditional_q95_S=r.p95_s_csl,delta_south_degrees=r.median_s_csl-r.median_s_control,paired_omit_one_delta_min=diff.min(),paired_omit_one_delta_max=diff.max(),control_37_38S_percent=100*r.p37_38s_control,conditional_37_38S_percent=100*r.p37_38s_csl,conditional_max_seed_percent=100*r.largest_seed_mass_csl,conditional_row_ess=r.row_ess_csl))
pd.DataFrame(comparisons).to_csv(out/'MH370-Suomi-PDF-comparisons.csv',index=False,float_format='%.8g')
table.to_csv(here/'all-runs.csv',index=False)
curves=pd.concat([pd.read_csv(here/'scores'/c/'curves.csv').assign(case=c) for c in cases],ignore_index=True)
curves.to_csv(here/'latitude-densities.csv',index=False,float_format='%.8g')
docs=[('fit.py','analysis/fit.py'),('reproduce_primary.py','analysis/reproduce_primary.py'),('altitude_figure.py','analysis/altitude_figure.py'),('collect_impact_rows.py','analysis/collect_impact_rows.py'),('compare.py','analysis/compare.py'),('audit.py','analysis/audit.py'),('geometry.py','analysis/geometry.py'),('figures.py','analysis/figures.py'),('deliver.py','analysis/deliver.py'),('pixel-geometry.json','pixel-geometry.json'),('height-geometry.json','height-geometry.json'),('h150420.toml','config/FL150-FL420-uniform.toml'),('height-tests.log','checks/height-marginal-test.txt'),('raw.toml','config/peak-ray.toml'),('wide.toml','config/wide.toml'),('all-runs.csv','results/all-runs.csv'),('airborne-sensitivity.csv','results/airborne-sensitivity.csv'),('airborne_sensitivity.py','analysis/airborne_sensitivity.py'),('latitude-densities.csv','results/latitude-densities.csv'),('tests.log','checks/rust-unit-test.txt'),('audit.log','checks/consistency.txt'),('methods.md','README.md')]
for f in (here/'engine/hypotheses/suomi-light').glob('*'):docs.append((f,'hypotheses/suomi-light/'+f.name))
for case in cases:
    new='-large-' not in case
    run=(here if new else here.parent)/case
    docs.append((run/'run.json','runs/'+case+'/run.json'))
    for p in sorted((run/'bto-bfo').glob('seed-*/diagnostics.json')):
        docs.append((p,'runs/'+case+'/'+p.parent.name+'-diagnostics.json'))
    for src in ['maps.npz','diagnostics.csv']:
        if (here/'scores'/case/src).stat().st_size>1:
            docs.append((here/'scores'/case/src,'results/'+case+'/'+src))
    docs.append((run.with_name(case+'-size.toml'),'config/'+case+'-size.toml'))
docs.extend([(arch/'expanded/expanded-drift35.csv','inputs/expanded-drift35.csv'),(arch/'results/drifter-joint-scores.csv','inputs/drifter-joint-scores.csv'),(arch/'analysis/reweight_impact.py','analysis/reweight_impact.py'),(here.parent/'radar-new.toml','config/radar-new.toml'),(here.parent/'radar-csl.toml','config/radar-csl.toml'),(out/'MH370-Suomi-PDF-comparisons.csv','results/MH370-Suomi-PDF-comparisons.csv')])
with zipfile.ZipFile(out/'MH370-Suomi-observation-analysis.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as bundle:
    for src,arc in docs:bundle.write(here/src,arc)
    for p in sorted(out.glob('*.png')):bundle.write(p,'figures/'+p.name)
    for p in sorted((here/'compact-primary').glob('*.npz')):bundle.write(p,'impact-particles/'+p.name)
