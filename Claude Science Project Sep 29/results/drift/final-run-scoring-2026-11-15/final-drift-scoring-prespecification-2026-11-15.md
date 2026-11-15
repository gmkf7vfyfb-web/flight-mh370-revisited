# Final ocean drift run: pre-specification of the scoring and the frozen wind-factor prior

Written 15 Nov 2026, before any likelihood of the final item set was computed on the final run. Status of each choice:
**Pete's ruling** (stated by Pete), **provisional** (my choice, with reasons; Pete may overrule), **my default** (a technical default).
No score of the final item set on the final run existed when this note was written. The only scorer outputs that exist are the module-mode
validation outputs (the module's own nine finds and settings), which test the code and are not scores of the item set.

## 1. Frozen wind-factor prior (provisional)

The final run samples wide wind-factor distributions. The prior is applied offline. The headline prior is the sampling distribution itself,
so the headline needs no re-weighting (all weights 1; no loss of effective sample size; no clipped-particle problem on GlobCurrent).

| Class (final-run name) | Objects | Wind factor (drawn, before any product offset) | Wind direction, extra leeway |
|---|---|---|---|
| 0 flaperon | Réunion flaperon | fixed 1.2 % (Pete's ruling D-a, D-b: Stokes drift absorbed) | extra leeway Normal(0.10, 0.03) m/s truncated 0 to 1; angle Uniform(-30, 0) deg, left (measured, CSIRO Part II) |
| 1 exterior_wide | low-exposure exterior items | log-normal, median 2.0 %, log s.d. 0.75, truncated 0.3 to 8 % (mean 2.37 %, 5 to 95 % range 0.60 to 5.7 %) | Normal(0, 10) deg |
| 2 interior_wide | high-windage interior items | log-normal, median 3.0 %, log s.d. 0.70, truncated 0.5 to 10 % (mean 3.41 %) | Normal(0, 15) deg |
| 3 exterior_extra_leeway | declared alternative for control-surface shapes | as class 1, plus speed Uniform(0, 0.20) m/s and angle Uniform(-30, +30) deg | Normal(0, 10) deg |

Reasons for choosing the sampling distributions as the headline prior.
1. They span every value that has a source: CSIRO drifter value 1.2 % and the 3 % class; Stokes along-wind fraction 1.23 to 1.30 % (WAVERYS with ERA5);
   our drifter fits 1.36 % (GLORYS12 with ERA5) and 0.75 % (GlobCurrent); the literature range 0 to 5 %.
2. Only the centre of the exterior class has a source (1.2 %, CSIRO Part I section 2.4). A narrow spread or a hard cut is not supported.
   The old production prior (Normal(1.2, 0.3), cut 0.5 to 2 %) is retained as a sensitivity only.
3. No re-weighting is needed, so the headline does not depend on the unconfirmed GlobCurrent offset treatment (offset Uniform(0.60, 0.75) points subtracted and
   floored at zero; 5 to 9 % of exterior draws and 0.6 to 2 % of interior draws fall below it).
4. The ranges were defined on 11 Nov 2026 (ocean-drift-final-run-definition-draft), before any final-run output existed. They were defined after the
   10 Nov hyperparameter inference, which found that the data prefer 2.4 to 3.6 % for the exterior class. The ranges are therefore not blind to that result.
   The sensitivities below are the guard against this.

Sensitivity priors (applied by re-weighting; effective-sample-size fraction reported for each):
- S1 production prior: exterior Normal(1.2, 0.3) cut 0.5 to 2 % (fraction 0.37); interior log-normal(median 2.5, s.d. 0.35) cut 1 to 5 % (fraction 0.63).
- S2 structured prior: wave part Normal(1.25, 0.35) % plus a right-skewed direct part (log-normal, median 0.7 %, log s.d. 0.8), exterior total mean 2.20 %, 5 to 95 % range 1.16 to 3.89 %
  (illustrative parameters; fraction 0.64 on the sampling distribution).
- S3 hierarchical hyperprior (the data inform the exterior median): reported for information. It is not a headline, because the data would choose their own prior.
If S1 to S3 disagree with the headline, the paper says so. The best-fitting prior is not selected.

## 2. Headline scoring settings (provisional unless marked)

| Setting | Headline | Source |
|---|---|---|
| Item set | the 20 items of the twenty-item table (12 non-circular plus 8 identified partly from earlier drift work) | Pete's Section 3.4 draft, 11 Nov |
| Identity weights | graded: confirmed 1.0, almost certain 0.98, highly likely 0.9, likely 0.7 (mixture term p q/Q + (1 - p) b) | Pete's draft; the 0.5 weight for ten drift-assisted items (v2) is a sensitivity |
| Mossel Bay date | 23 Dec 2015 (photographed on the beach); 22 Mar 2016 is a sensitivity | Pete's statement, 10 Nov |
| Dates | find-date intervals as listed in the item table (day or range), capped at the end of the ocean forcing (31 Dec 2017) | my default |
| Delay | exponential, mean 20 days; 10, 40 and 60 days are sensitivities; fresh-arrival marks (1, 3, 7, 10, 14 days) on the item term for the flaperon, Mossel Bay, Paindane and Mpame are sensitivities | Pete suggested a general mean of 10 to 20 days; 20 d is my choice |
| Detection levels, find coasts | module prior ramp: ln 0.1, 0.5, 0, 0 by period (periods end 29 Jul 2015, 1 Mar 2016, 1 Feb 2017) | module default |
| Australian non-detection | off in the headline; sensitivities with relative levels 0.5/0.15/0 and 1.0/0.3/0 (populated/regional/remote) | stored main results; Pete's relative scheme |
| Object class | motion class of the item (flaperon, exterior, interior); extra-leeway class 3 for exterior items is a sensitivity | my default |
| Kernel | 50 km bandwidth; 25, 100 and 200 km sensitivities | module default |
| Ocean models | GlobCurrent and GLORYS12, equal prior weight (mean of the likelihoods) | paper equation 38 |
| Level draws | 2,048 per seed; 256 module draws as a check | scorer default |

## 3. Not decided here

Whether the paper's headline uses the graded or the v2 (drift-assisted 0.5) weights is not ruled; both are computed. The GlobCurrent offset per sample versus per particle is not confirmed;
it affects only the re-weighted sensitivities S1 to S3. The domain-loss check (exit edge is not stored in arrivals.bin) is outside this scorer.

## 4. Clarification added after the first score (no setting changed)

The twenty-item table (`items-21.csv`) has 21 rows. The headline item set is the 20 rows with `used_in_main_result` = True. The 21st row, Sandravinany
(find-date range 1 Oct 2016 to 31 Dec 2017), is outside the headline, as in every earlier main result. It is present in the rescored coefficient files, but no case of the first score uses it.
The settings in sections 1 to 3 are those of version 1 of this note (sha256 e2e5dce52a489dab6596a8002749727044d49246220a593693f03a37102ffb66), saved before any score of the final item set existed.
