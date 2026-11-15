# Final ocean drift run: scorer build, validation and first score (15 Nov 2026)

Status: scorer built and validated (three gates). First score of the pre-specified headline and its sensitivities computed.
Pre-specification, written and saved before any final-item score existed: `final-drift-scoring-prespecification-2026-11-15.md` (frozen wind-factor prior, headline settings).
Not final: the wind-prior sensitivities S1 to S3 (re-weighting) are not yet run, and the GlobCurrent offset treatment (per sample or per particle) is not confirmed.

## What the scorer does
1. `make_final_score_cfg.py` writes, for each of the 40 legs, a standalone `bin-rescore` TOML: 4 classes, the final run's period breaks (29 Jul 2015, 1 Mar 2016, 1 Feb 2017), window end 31 Dec 2017,
   25 coast segments (the module's 16 plus 9 western Indian Ocean segments), and 49 finds (21 items; extra-leeway copies of the 16 exterior items; Mossel Bay 22 Mar 2016; 11 fresh-arrival marks).
   Dates are intervals (start of the first day to the end of the last day), capped at the window end.
2. `bin-rescore` (the module's own recovery code) turns `arrivals.bin` into coefficients; delay and kernel bandwidth are set per run (delay 10, 20, 40, 60 d at 50 km; 25, 100, 200 km at 20 d).
3. `final_score.py` computes the node-level log-likelihood, with identity weights p (term = p q/Q + (1 - p) b, b the core-weighted average of q/Q over the 140 nodes), detection levels (module ramp ln 0.1, 0.5, 0, 0),
   and the Australian ratio. 1,024 level draws, seed 11. Cases are listed in the script.
4. `final_profile.py` interpolates node values to the Davey model + fuel samples (headline treatment, 6 nearest nodes, inverse distance squared, floor 1 km) and forms the core-weighted mean likelihood in 1-degree bands
   (core effective size at least 200, so 24 to 40 S; two ocean models with equal prior weight).

## Validation gates (tables in `tables/`)
| Gate | Test | Result |
|---|---|---|
| 1 | `bin-rescore` in module mode on all 40 final legs against each leg's own `coefficients.jsonl` | 280 nodes, 31,395,840 values, max relative difference 2.2e-8 (f32 weight storage), 0 structure mismatches |
| 2 | Python `drift_coef.ln_l` on the rescored coefficients against every likelihood column of each leg's `nodes.csv` | 10,080 columns, max absolute difference 5.3e-7 (rounding of the CSV), none above 1e-6 |
| 3 | Score-mode scorer (item-table finds, 25 segments, delay 60 d, module draws, all non-find segments off) against the module's finds-only column | 840 values (280 nodes x 3 parts), max absolute difference 5.1e-7 |

Cost: one `bin-rescore` job peaks at 2.3 GB and takes 48 to 110 s per leg; the numpy scoring of the full case set peaks at 5.5 GB and takes about 7 min. Six jobs in parallel ran without memory trouble (cgroup 36 GiB, no OOM kill).

## First score (delay 20 d; two ocean models; drift alone, release latitude on the seventh arc)
Maximum of the core-weighted likelihood by 1-degree band and the support (relative ln L >= -1.92); table `tables/final-score-latitude-summary.csv`.

| Case | Maximum (S) | Support (S) | Core mass in support |
|---|---|---|---|
| Headline: 20 items, graded identity weights | 33.5 | 29.5 to 37.5 | 0.875 |
| 20 items, v2 weights (ten drift-assisted items at 0.5) | 34.5 | 26.5 to 38.5 | 0.977 |
| 12 non-circular items, graded | 34.5 | 26.5 to 38.5 | 0.977 |
| Nine finds, p = 1 | 34.5 | 26.5 to 39.5 | 0.990 |
| Headline, Australian ratio 0.5 (populated 0.5, regional 0.15) | 33.5 | 26.5 to 37.5 | 0.898 |
| Headline, Australian ratio 1.0 (populated 1.0, regional 0.3) | 33.5 | 26.5 to 35.5 | 0.374 |
| Headline, extra-leeway class for exterior items | 34.5 | 30.5 to 39.5 | 0.954 |
| Headline, Mossel Bay on 22 Mar 2016 | 33.5 | 31.5 to 38.5 | 0.929 |
| Headline, fresh-arrival marks (1, 7, 7, 1 d) | 34.5 | 28.5 to 37.5 | 0.884 |
| Headline, other coasts at 0.1 / at the find-coast level | 33.5 / 33.5 | 28.5 to 38.5 / 30.5 to 38.5 | 0.963 / 0.941 |

Delay sensitivity (headline, maximum): 10 d 34.5; 20 d 33.5; 40 d 32.5; 60 d 32.5. Kernel sensitivity (headline, 20 d): 25 km 33.5; 100 km 33.5; 200 km 34.5.
Relative ln L of the headline at the 36.5 S band (the core density peak is at 36.6 S): -0.89; at 39.5 S: -3.76.
Split halves of the ocean realisations (headline, two models): maxima 33.5 and 34.5. The top of the profile is flat: the direction of the result is robust, the position of the maximum is not converged to better than about 1 to 2 degrees.
Per-model maxima differ more (GLORYS12 halves 29.5 and 31.5), so single-model statements are not supported at this sample size.

## Files
- `scripts/`: the scripts above, plus `make_final_rescore_cfg.py` (module mode), `run_validation_all.py`, `compare_coefficients.py`, `validate_python_scorer.py`, `run_score_all.py`, `timed.py`, `drift_coef.py`.
  On deskstar they live in `~/mh370/drift/coef/final/score/`; the coefficient outputs (about 0.4 GB per setting) stay there.
- `tables/`: gate tables, `items-21.csv`, `wnode.csv` (core weights of the 140 nodes), summary, profile and node-level likelihoods.
- deskstar `/dev/shm` is full (64 MB): batch runners use threads, not a process pool.
