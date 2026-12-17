from pathlib import Path
import os, subprocess
here=Path(__file__).resolve().parent
engine=here/'engine'
S='config/sensitivity'
X=f'{S}/fuel-fixes'
F=f'{S}/early-families'
J=f'{S}/run-j'
common=['config/davey2016-inmarsat.toml',f'{S}/no-exhaustion-prior.toml']+[f'{X}/{p}.toml' for p in ('s1-factor','s2-temperature','s3-internal','s4-ceiling','s5-hard-reject','s6-tanks')]+[f'{S}/reference-snapshots.toml',f'{F}/radar-full.toml']+[f'{X}/{p}.toml' for p in ('s7-single-engine','s8-hold-taper','inop-flow-fix')]
rad=(engine/F/'radar-full.toml').read_text().split('[hypotheses.radar-fix]')[1].split('tracks =')[0].strip().replace('6.5779, longitude_deg = 96.3410','6.572, longitude_deg = 96.324').replace('  { epoch = "r1336"', '  { epoch = "r0937", unix_s = 1394215777.0, latitude_deg = 6.0617, longitude_deg = 98.1082, sd_nm = 5.0 },\n  { epoch = "r1336"')
for fix in [True,False]:
    conf='[hypotheses.radar-fix]\n'+rad[:-1]+ ('  { epoch = "csl", unix_s = 1394218537.0, latitude_deg = 5.35385, longitude_deg = 94.21238, sd_nm = 1.0, outlier_fraction = 0.0 },\n' if fix else '')+']\n'
    (here/('radar-csl.toml' if fix else 'radar-new.toml')).write_text(conf)
import sys
for family in ['waypoints']:
    chain=common+([f'{F}/speed-envelope-throughout.toml'] if family=='waypoints' else [])+[f'{S}/handoff-lookahead-d.toml',f'{J}/obs-bfo432.toml',f'{J}/kx.toml']+([f'{F}/route-sampler.toml',f'{J}/size-sampler.toml'] if family=='waypoints' else [f'{J}/size-repro.toml'])
    for fix in [sys.argv[1]=='csl']:
        name='waypoints-large'+('-csl' if fix else '-radar')
        cfg=here/(name+'-size.toml')
        cfg.write_text(f'name = "{name}"\nparticles_per_mode = [100000,50000,250000,50000,250000]\nseeds = [11,12,13,14]\n[output]\nhandoff_rows = 3000\nroute_samples = 500\n')
        with (here/(name+'.log')).open('w') as f:
            print('Starting',name,flush=True)
            subprocess.run([str(engine/'target/release/mh370'),*chain,str(here/('radar-csl.toml' if fix else 'radar-new.toml')),str(cfg),str(here/name)],cwd=engine,stdout=f,stderr=subprocess.STDOUT,check=True,env={**os.environ,'RAYON_NUM_THREADS':'5'})
