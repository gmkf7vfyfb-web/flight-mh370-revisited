# MH370 location hypotheses after the seabed searches
27 November 2026. This package evaluates all four requested treatments of the two observations at 00:19 using the same archived flight samples, drift evidence and seabed campaign fields. The input files needed to repeat the calculation are included.

## Reading the numbers

Open headline.csv for the four main results. A is the probability that one or more completed sonar campaigns covered the principal wreck site and missed it. B is the probability that no campaign covered it and it lies inside the stated region. C is the probability that no campaign covered it and it lies outside. All three are conditional on an unsuccessful search, the specified flight and observation models, and the other evidence.

In headline.csv, the region uses the fully updated PDF, including unsuccessful seabed searches. The columns pre_reference_B and pre_reference_C use an alternative boundary, frozen immediately before the seabed non-detection update. The search outcome still enters the scores for both boundaries. The total mass outside the post-search 99% map is 1%. Some outside sites have been covered and belong to A. An alternative flight model could put the site in any of the three cells. No prior probability for model failure has been assigned.

The response variable is the sampled surface-impact position, used as a proxy for the principal seabed wreck location. The calculation has no settling displacement, March 2014 aerial surface-search update or candidate acoustic event. The archive contains 501,102 rows. The drift term uses the 35-item record, populated Australian coastal non-finds and the original equal mixture of GlobCurrent and GLORYS12 likelihoods.

## Methods and outputs

For each location, c_j is the probability that campaign j surveyed the site and d_j is its detection probability including this coverage. The pre-search trajectory weights w sum to one. Under conditional independence at a location the search miss probability is F = product(1-d_j) and no coverage has probability U = product(1-c_j). The evidence for the failed search is Z = sum(w F). Conditional weights w(F-U)/Z represent covered misses and w U/Z represent unsearched sites. Splitting the second measure at the contour gives B and C.

The four treatments D7, D8, D9 and D10 all use both 00:19 timings. They respectively omit both frequencies, include only R600 as observed, include both as observed, or use the archived Holland-type start-up offset distributions for both. The underlying treatment specification is included. The flight weights are taken from the end-of-flight handoff of 7 November. The drift and detection provenance is from 22 November. Three common pre-search 99% classifications reproduce the 27 November coverage-weighted Claude results at their reported precision.

Each row of results.csv carries the following additional information.

- post_density draws the region on the sum of the two separately smoothed, correctly normalised covered-miss and uncovered components. Geographic cells are ranked by posterior probability per square kilometre. The grid resolution is 0.025 degrees. Arc-aligned histogram bins are 5 NM along and 2 NM across the arc, with Gaussian smoothing of 12 and 3 NM. Small changes to order of smoothing and normalisation explain sub-0.1% differences from the earlier post-search area report.
- pre_density uses that same grid, bandwidth and density ranking but freezes the contour using flight and drift weights only. B, C and outside_any for this fixed contour are evaluated on the individual, post-search weighted trajectories.
- pre_archive reproduces the narrower project mapping window and ranks cells by mass, as in Claude's archived pre-search comparison. Effective area differences are small at 99%. Tails and disjoint components depend on sampling and smoothing. The 99.9% and 99.99% outputs are numerical sensitivities. Their nominal coverage has no external calibration.
- subset marks full sample, two disjoint seed halves, or ±25% smoothing-width changes. Kish effective sample sizes account for weight concentration and do not establish calibration. The D9 seed splits give 63.9% and 69.2% for A. They are sensitivity estimates, not confidence limits.
- pre_coverage is the maximum integrated detection probability if every previously covered site could be detected perfectly. p_detect_given_covered is the flight- and drift-weighted conditional detection probability on such sites. recoverable_phase2_ideal is a theoretical ceiling on the conditional chance of discovery if every missed site within the Australian Phase 2 coverage could now be detected. The formula is sum[w(c_2-d_2) product(j other than 2)(1-d_j)]/Z. It does not predict AI performance.
- Z_if_all_covered_PD99 assumes every campaign achieves conditional detection 0.99 on its actual covered ground. A_if_OI_PD90 and Z_if_OI_PD90 apply 0.90 to the two OI campaigns with footprints held fixed. A_if_extra_unrecognisable05 and the matching Z assume a distinct target class of 5% impossible to detect on all campaigns while retaining the same detection rates for the rest. This is an uncalibrated sensitivity.
- The public Phase 2 valid-data mosaic and digitised lower-confidence overlay supply the search quality field. Detailed per-holiday correspondence with the raster has not been established. Bluefin coverage comes from display polygons. The OI coverage layers use project tracings and area factors 0.889 and 0.7808. The parameter ledger supplies the original sources and limitations.

## Reproduce

Use Python 3.11 or newer with NumPy, SciPy and pandas. From the extracted directory run:

    python compare.py input_paths.json

The program regenerates results.csv and sources.json. The latter hashes the portable input extracts. original_sources.json hashes the full original calculation inputs. The portable arrays retain the original precision. No flight trajectories are generated in this step.

## Sources

- [GitHub project record of the seabed likelihood and original data](https://github.com/gmkf7vfyfb-web/flight-mh370-revisited/blob/0c2a36952a38118659304d258d4c2c817e93d6c1/Claude%20Science%20Project%20Sep%2029/state-of-work/searched-areas/searched-areas-README.md)
- [ATSB, The Operational Search for MH370, pp. 95–96, Fig. 73](https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf)
- [Australian Phase 2 raw and processed sonar collection](https://researchdata.edu.au/the-search-flight-processed-data/4062902)
- [Geoscience Australia review of existing sonar imagery, 2022](https://www.atsb.gov.au/sites/default/files/media/5781197/mh370-data-review-2022-final-report-v2.pdf)
- [Stone et al., Search for the Wreckage of Air France Flight AF 447, section 4.4](https://arxiv.org/abs/1405.4720)
- [Malaysia, 2018 safety investigation report](https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf)
- [Malaysia, 2025–26 operational update to families](https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf)
- [Ocean Infinity, 2018 donation to GEBCO Seabed 2030](https://oceaninfinity.com/news/ocean-infinity-donates-120000-square-kilometres-of-data-for-missing-malaysian-airliner-to-gebco-seabed-2030-project/)
- [Character et al., Deep Learning for Detection of Underwater Aircraft Wrecks from US Conflicts, 2025](https://doi.org/10.5334/jcaa.179)
