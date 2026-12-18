"""Bound the effect of terminal rows with a missing final measurement prediction."""

from pathlib import Path
import argparse
import csv
import numpy as np
import pandas as pd
from scipy.special import logsumexp, expit


def gaussian_ceiling(sigma):
    return -np.log(np.sqrt(2 * np.pi) * sigma)


def logtotal(values):
    return logsumexp(values[np.isfinite(values)])


def analyse(root, n, output):
    cache=Path((root/'logs/terminal-work-path').read_text().strip())
    with (root/'model/data/variants/satcom-observations-bfo432.csv').open() as stream:
        obs={v['epoch_id']:v for v in csv.DictReader(stream)}
    cap29=gaussian_ceiling(float(obs['m0019a']['bto_sd_us']))
    cap37=gaussian_ceiling(float(obs['m0019b']['bto_sd_us']))
    bfo_sd=float(obs['m0019a']['bfo_sd_hz'])
    cap_bfo=gaussian_ceiling(bfo_sd)
    assert float(obs['m0019b']['bfo_sd_hz'])==float(obs['m0019a']['bfo_sd_hz'])
    checks=[]
    probabilities=[]
    for seed in range(1,n+1):
        name=f'seed-{seed:02d}'
        with (cache/name/'handoff.toml').open() as stream:
            ev=next(float(line.split()[-1]) for line in stream if line.startswith('log_evidence = '))
        with np.load(cache/name/'scored.npz') as raw, np.load(cache/'paper'/f'{name}-impact.npz') as reduced:
            take=(~raw['lostc']) & np.isin(raw['fam'],[1,2,3]) & (raw['o_reached']>=.5) & np.isfinite(raw['lat']+raw['lon'])
            assert np.array_equal(reduced['lat'],raw['lat'][take])
            base=raw['lw'][take].astype(float)+raw['C_g75'][take].astype(float)+ev
            # Round the stored float32 limits outwards before using them as likelihood bounds.
            d1_native=raw['D_D1'][take]
            d2_native=raw['D_D2'][take]
            d1=np.nextafter(d1_native,np.float32(np.inf)).astype(float)
            d2=np.nextafter(d2_native,np.float32(np.inf)).astype(float)
            d1_lo=np.nextafter(d1_native,np.float32(-np.inf)).astype(float)
            # For a Gaussian with SD >= bfo_sd, the largest possible shifted log density
            # is bounded by B - max(sqrt(B-l0)-offset/(sqrt(2)*bfo_sd),0)^2.
            # B is the highest permitted log density and l0 is the unshifted log density.
            # The published model averages offsets of 17..130 Hz plus 0..6 Hz.
            first_bias=np.full(len(d1),cap_bfo)
            valid=np.isfinite(d1_native)&np.isfinite(d2_native)
            gap=np.sqrt(np.maximum(0.,cap_bfo-(d2[valid]-d1_lo[valid])))
            first_bias[valid]=cap_bfo-np.maximum(0.,gap-136/(np.sqrt(2)*bfo_sd))**2
            first_bto=np.where(np.isfinite(d1),d1,cap29)
            first_bto_bfo=np.where(np.isfinite(d2),d2,first_bto+cap_bfo)
            upper={'D7':first_bto+cap37,'D8':first_bto_bfo+cap37,
                   'D9':first_bto_bfo+cap37+cap_bfo,'D10':first_bto+first_bias+cap37+cap_bfo}
            for treatment in upper:
                final=raw['D_'+treatment][take]
                assert not np.isposinf(final).any() and not np.isposinf(base).any()
                missed=np.isfinite(base)&np.isnan(final)
                # Check the analytic ceiling against recorded, defined scores in the same
                # model family as the missing rows. Float32 archives require rounding slack.
                check=np.isfinite(final)&(raw['fam'][take]==1)&np.isfinite(upper[treatment])
                tolerance=np.maximum(1e-3,1e-5*np.abs(final[check]))
                assert np.all(final[check]<=upper[treatment][check]+tolerance), treatment
                event_times=raw['t_imp'][take][missed]
                checks.append(dict(seed=seed,D=treatment,eligible_rows=int(take.sum()),
                    finite_weight_rows=int(np.isfinite(reduced[treatment]).sum()),
                    nan_endpoint_rows=int(np.isnan(final).sum()),
                    nan_endpoint_and_finite_model_weight=int(missed.sum()),
                    with_valid_final_vertical_speed=int(np.isfinite(raw['o_vs37'][take][missed]).sum()),
                    earliest_impact_after_first_burst_s=float(event_times.min()) if len(event_times) else np.nan,
                    latest_impact_after_first_burst_s=float(event_times.max()) if len(event_times) else np.nan))
                factors={'flight':0.,'drift':reduced['drift'],'post_search':reduced['drift']+np.log(reduced['miss']),'drift_photo':reduced['drift_photo']}
                for stage,additional in factors.items():
                    retained=logtotal(reduced[treatment].astype(float)+additional)
                    potential=logtotal((base+upper[treatment]+additional)[missed])
                    probabilities.append(dict(seed=seed,D=treatment,stage=stage,retained=retained,upper=potential))
    pd.DataFrame(checks).to_csv(output/'endpoint-finite-weight-audit.csv',index=False)
    frame=pd.DataFrame(probabilities)
    rows=[]
    for (treatment,stage),g in frame.groupby(['D','stage'],sort=False):
        actual=logsumexp(g.retained);extra=logsumexp(g.upper)
        rows.append(dict(D=treatment,stage=stage,retained_log_weight=actual,
            missing_rows_log_weight_upper_bound=extra,
            missing_posterior_mass_upper_bound_pct=100*expit(extra-actual)))
    pd.DataFrame(rows).to_csv(output/'missing-final-packet-bounds.csv',index=False)


def main():
    root=Path(__file__).resolve().parents[1]
    parser=argparse.ArgumentParser()
    parser.add_argument('--seeds',type=int,default=16)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.seeds!=16 and not args.output:raise ValueError('Use a separate output directory for a subset.')
    analyse(root,args.seeds,args.output or root/'paper/results')


if __name__=='__main__':
    main()
