"""Three geographic hypotheses under the four November 7 final handoff treatments."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
import regions as r
from prior_inputs import xyz, read_cov, sample_grid, normalize, drift_scores, filehash

def main(path):
    source_paths={k:Path(v).expanduser() for k,v in json.loads(path.read_text()).items()}
    archive=np.load(source_paths['df'])
    la=archive['latitude_deg'].astype(float)
    lo=archive['longitude_deg'].astype(float)
    seeds=archive['seed']
    fields=np.load(source_paths['fields'])
    r.grid=[float(fields[k]) for k in ['south','west','step']]
    r.phase=fields['p2'].astype(float)
    r.poor=r.phase*fields['f_fig']
    r.others=[read_cov(source_paths[k]) for k in ['bluefin','oi18','oi25']]
    miss,unc=r.probabilities(la,lo)
    c2=sample_grid(r.phase,r.grid,la,lo)
    low=sample_grid(r.poor,r.grid,la,lo)
    bf,oi18,oi25=[sample_grid(*source,la,lo)*factor for source,factor in zip(r.others,[1,.889,.7808])]
    m2=1-.95*c2+.25*low
    mother=(1-.95*bf)*(1-.95*oi18)*(1-.95*oi25)
    assert np.allclose(m2*mother,miss)
    drift=drift_scores(pd.read_csv(source_paths['drift']),la,lo)['drift']
    r.arc=pd.read_csv(source_paths['arc']).sort_values('lat')
    unit=xyz(r.arc.lat,r.arc.lon)/6371
    r.tree=cKDTree(unit)
    r.s7=np.r_[0,np.cumsum(2*6371/1.852*np.arcsin(np.clip(np.linalg.norm(np.diff(unit,axis=0),axis=1)/2,0,1)))]
    r.s7-=np.interp(-40,r.arc.lat,r.s7)
    rows=[]
    for reference in ["pre_archive","pre_density","post_density"]:
        legacy=reference=="pre_archive"
        geom=r.GridMap(la,lo,legacy)
        for branch in ['D7','D8','D9','D10']:
            raw=normalize(archive['log_weight_'+branch].astype(float)+drift)
            samples=[('full',raw,1)]
            if reference=="post_density":
                for parity in [0,1]:
                    subs=raw*(seeds%2==parity)
                    samples.append(('seed parity '+str(parity),subs/subs.sum(),1))
                samples.extend([('bandwidth 0.75',raw,.75),('bandwidth 1.25',raw,1.25)])
            for subset,w,bw in samples:
                z=np.sum(w*miss)
                covered=w*(miss-unc)/z
                uncovered=w*unc/z
                a=covered.sum()
                assert np.isclose(a+uncovered.sum(),1)
                if reference.startswith("pre"):
                    grid_pdf=geom.interp(w,bw)
                else:
                    joint_a=a*geom.interp(covered,bw)
                    joint_u=(1-a)*geom.interp(uncovered,bw)
                    grid_pdf=joint_a+joint_u
                detect_90_oi=m2*(1-.95*bf)*(1-.90*oi18)*(1-.90*oi25)
                for q in [.99,.999,.9999]:
                    mask=geom.region(grid_pdf,q,not legacy)
                    inside=geom.membership(mask)
                    if reference.startswith("pre"):
                        b=uncovered[inside].sum()
                        c=uncovered[~inside].sum()
                        outside=(covered+uncovered)[~inside].sum()
                    else:
                        b=joint_u[mask].sum()
                        c=joint_u[~mask].sum()
                        outside=grid_pdf[~mask].sum()
                    assert abs(a+b+c-1)<1e-9
                    rows.append(dict(branch=branch,reference=reference,subset=subset,q=q,
                         area_km2=geom.cell[mask].sum(),A=a,B=b,C=c,outside_any=outside,Z=z,
                         pre_coverage=1-w@unc,p_detect_given_covered=(1-z)/(1-w@unc),
                         ess_pre=1/(w@w),ess_post=1/np.sum((w*miss/z)**2),max_weight_post=np.max(w*miss/z),
                         recoverable_phase2_ideal=(w*((m2-(1-c2))*mother)).sum()/z,
                         Z_if_all_covered_PD99=w@((1-.99*c2)*(1-.99*bf)*(1-.99*oi18)*(1-.99*oi25)),
                         A_if_OI_PD90=1-(w@unc)/(w@detect_90_oi),Z_if_OI_PD90=w@detect_90_oi,
                         A_if_extra_unrecognisable05=1-(w@unc)/(.05+.95*z),Z_if_extra_unrecognisable05=.05+.95*z))
            pd.DataFrame(rows).to_csv('results.csv',index=False,float_format='%.12g')
    Path('sources.json').write_text(json.dumps({k:{'name':v.name,'sha256':filehash(v)} for k,v in source_paths.items()},indent=2))

if __name__=='__main__':
    main(Path(sys.argv[1]))
