# MH370 Run J with revised radar and the conditional Suomi observation

The sixteen seeds propagated 56,000,000 flight particles and generated 4,802,153 terminal rows. The analysis admitted 4,438,401 terminal rows under the archived survival, model-family, reachability and finite-position criteria. All sixteen scored terminal archives match the SHA-256 records written at completion.

The production model is Davey + fuel, using the five autopilot modes and the revised radar digitization. The waypoint family is excluded. The hypothesis identifies the Suomi NPP VIIRS day/night-band pixel with the aircraft at 18:55:37.341188 UTC on 7 March 2014. The position at FL380 is 5.35385°N, 94.21238°E. The optical likelihood integrates altitude uniformly over FL150–420, with a 0.40 km residual spatial standard deviation and a 0.30 s timing standard deviation. The sea-level geolocation is 5.36855°N, 94.12915°E. Averaging over height puts the optical centre at 5.35672°N, 94.19261°E. Before timing, the standard deviations are 1.86 km along the viewing direction and 0.40 km across it. The code integrates the likelihood along the 6.29 km parallax segment and applies timing uncertainty in the ground-track direction. The 0.40 km term is a modelling choice informed by the pixel size and published geolocation checks. The filter assimilates this likelihood during each new flight simulation. The subsequent drift and searched-area updates reweight the impact rows. These results condition on the identity of the light as MH370.

The first two Claude smoke overlays applied FL350 fixes at 7.21790°N, 96.31602°E (18:55:01 UTC) and 3.56612°N, 94.33835°E (18:56:07 UTC). Both used different pixels from the published candidate. The later Claude candidate-specific runs are retained in the handoff. The new production likelihood uses the published candidate and its own scan time.

## Change in the impact distribution

The radar-matched pixel-omitted comparison uses four seeds of 700,000 particles each (2.8 million total). The included and omitted ensembles differ in particle budget and tempering settings, so their differences carry Monte Carlo uncertainty. Both satellite-only sensitivities omit the later radar and use four seeds of 175,000 particles each (700,000 per scenario). The archived config and posterior tables identify each comparison.

| Satellite-only sensitivity (four trial seeds) | Pixel omitted (°S) | Pixel included (°S) | Change (° south) | Included 5–95% (°S) |
| --- | --- | --- | --- | --- |
| 00:19 airborne | 36.18 | 34.76 | -1.42 | 23.00–37.04 |
| Impact, no drift | 36.61 | 34.67 | -1.94 | 24.15–37.21 |
| Impact, with drift | 35.32 | 34.45 | -0.87 | 31.23–35.79 |

The following results include the revised radar. The 18:09:37 return was digitised from Iannello’s figure. The 18:22:12 measured return replaces the earlier terminal proxy. Each has a 5 NM positional scale and the archived radar outlier model. The production metadata retains the six discrete returns and four track constraints.

| Treatment | Evidence | Omitted median (°S) | Suomi median (°S) | Suomi 5–95% (°S) | Surface-density peak | Effective seeds / 16 | Omit-one median range (°S) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BTO | Flight | 36.76 | 35.82 | 27.12–37.81 | 35.44°S, 92.31°E | 4.38 | 35.60–36.28 |
| BTO | Flight + drift | 35.44 | 35.29 | 33.06–36.75 | 35.44°S, 92.34°E | 3.32 | 35.18–35.32 |
| BTO | After search non-detection | — | 35.20 | 29.50–36.52 | 35.76°S, 92.56°E | 3.56 | 34.95–35.27 |
| BTO | Drift + conditional photograph | — | 31.27 | 30.28–33.36 | 30.79°S, 97.89°E | 5.75 | 31.19–31.59 |
| Bias | Flight | 36.49 | 35.62 | 27.79–37.35 | 35.54°S, 92.14°E | 3.02 | 35.50–36.53 |
| Bias | Flight + drift | 35.46 | 35.38 | 33.63–36.37 | 35.44°S, 92.34°E | 2.02 | 35.18–35.39 |
| Bias | After search non-detection | — | 35.36 | 30.82–36.25 | 35.44°S, 92.34°E | 2.30 | 35.04–35.37 |
| Bias | Drift + conditional photograph | — | 30.81 | 30.18–31.80 | 30.79°S, 97.74°E | 5.46 | 30.78–30.85 |

Effective seed count is the reciprocal of the sum of squared posterior seed shares. Repeated descendants can give a large particle count while independent seed contributions remain concentrated. The optical-epoch parent and distinct-origin counts are supplied by seed and mode.

## Disconnected credible regions

Across the sixteen seeds, 4,153,343 impact rows have finite BTO-treatment posterior weight. 334 otherwise weighted rows lack a final-packet likelihood. Their impact times span 8.028–8.505 s after the first packet. The second packet was recorded at +8.027 s. These rows receive zero weight in the archived treatment. Across flight, drift, post-search and photo sensitivities, their maximum possible posterior mass is bounded by 0.0167% under BTO and 1.47e-05% under Bias. The bound uses each available first-packet score and the highest allowed missing-packet likelihood. These checks are included in the two final-packet audit tables.

| Treatment | Evidence | Four-seed trial islands | Full-run islands | Full probability inside trial 90% region | 90% area intersection / union |
| --- | --- | --- | --- | --- | --- |
| BTO | flight | 10 | 3 | 71.8% | 45.5% |
| BTO | drift | 4 | 1 | 84.9% | 54.0% |
| BTO | post search | 9 | 4 | 81.3% | 53.8% |
| Bias | flight | 6 | 3 | 61.2% | 37.3% |
| Bias | drift | 4 | 2 | 84.1% | 46.8% |
| Bias | post search | 5 | 8 | 79.0% | 43.0% |

Both ensembles include the same optical hypothesis and revised radar. The earlier pixel-included trial used four seeds of 175,000 particles each, totalling 700,000. The full ensemble uses sixteen seeds of 3.5 million each, totalling 56 million. The comparison uses identical grid spacing, bandwidth, eight-neighbour connectivity and a 0.1% minimum component mass. A change in island count alone cannot establish that the same geographic feature disappeared. The intersection and union use physical cell area. The companion table matches each trial island to the production island with the largest area of overlap.

| Treatment | Evidence | ½ bandwidth | Paper bandwidth | 2× bandwidth | Omit-one range | Largest seed share |
| --- | --- | --- | --- | --- | --- | --- |
| BTO | flight | 3 | 3 | 2 | 2–3 | 40.8% |
| BTO | drift | 1 | 1 | 1 | 1–3 | 49.7% |
| BTO | post search | 5 | 4 | 3 | 2–6 | 47.4% |
| Bias | flight | 5 | 3 | 2 | 3–4 | 53.5% |
| Bias | drift | 2 | 2 | 2 | 2–4 | 69.4% |
| Bias | post search | 10 | 8 | 5 | 6–9 | 64.6% |

The table counts connected components of the 90% highest-density region containing at least 0.1% of the whole plotted posterior. Components that merge with more smoothing or disappear on removal of one seed have weak numerical support as separate search features. The component catalogue also gives peak coordinates and masses at the 50% and 99% levels.

## Lyne and the conditional RNZAF flaperon photograph

Lyne’s proposed point is 33.00°S, 100.28°E. The original 140 releases left this location outside their convex hull, 102.87 NM from the nearest release. The 196-node grid encloses it. Release 36011 at 33.16667°S, 100.16475°E is 11.55 NM away. Its drift-likelihood rank was 87/196 using finds, 74/196 with Australian non-finds, and 1/163 among photo-covered releases under the conditional RNZAF identification. The Australian non-find likelihood uses reporting levels of 1.0 for populated inner coasts, 0.3 for outer coasts and effectively zero for remote coasts. These are drift-only comparisons. The combined position test below uses the nominal point and the impact posterior.

| Treatment | Evidence | Mass at or above local density (%) | Density / peak | Mass within 50 NM | 99% region |
| --- | --- | --- | --- | --- | --- |
| BTO | Flight | 99.999981 | 4.2064e-08 | 1.85167e-05% | outside |
| BTO | Flight + finds | 99.999994 | 4.2025e-09 | 4.80025e-06% | outside |
| BTO | Flight + finds + Australian non-finds | 99.999991 | 4.3608e-09 | 9.52498e-06% | outside |
| BTO | Flight + finds + Australian non-finds + photo | 99.978144 | 4.6381e-05 | 0.0406588% | outside |
| Bias | Flight | 100.000000 | 0 | 0% | outside |
| Bias | Flight + finds | 100.000000 | 0 | 0% | outside |
| Bias | Flight + finds + Australian non-finds | 100.000000 | 0 | 0% | outside |
| Bias | Flight + finds + Australian non-finds + photo | 100.000000 | 0 | 0% | outside |

The nominal-site density uses the nearest 0.025° cell. The 50 NM probability is a direct spherical-distance sum on unsmoothed impact rows. The photo sensitivity uses the joint photo–Réunion likelihood divided by the Réunion marginal within each ocean model before mixing the models. The photographic sensitivity is conditional on the part of the posterior covered by the photo grids.

## Impact energy and predicted acoustic detections

| Treatment | 5th percentile (GJ) | Median (GJ) | Omitted-pixel median (GJ) | 95th percentile (GJ) | 5.6–12.73 GJ (%) |
| --- | --- | --- | --- | --- | --- |
| BTO | 0.37 | 1.19 | 1.11 | 9.64 | 28.5 |
| R600 | 0.37 | 1.12 | 1.30 | 9.52 | 18.9 |
| Observed | 0.62 | 9.12 | 9.31 | 10.77 | 79.1 |
| Bias | 0.85 | 9.13 | 9.14 | 10.42 | 87.3 |

| Margin (dB) | ≥1 station | ≥2 | ≥3 | ≥4 | ≥5 |
| --- | --- | --- | --- | --- | --- |
| 0 | 98.8% | 85.5% | 24.5% | 3.2% | 0.2% |
| 1 | 95.3% | 71.2% | 15.6% | 1.0% | 0.1% |
| 3 | 75.2% | 22.0% | 2.7% | 0.2% | 0.0% |

Figure 9 conditions on the 5.6–12.73 GJ energy band in the paper’s smoothed 99% latitude–energy region under the Bias treatment. It forecasts detectability from archived acoustic transfer and screened backgrounds. The median distance and time to the matched reference simulation are 1.35 km and 1.36 s. Missing recordings contribute zero detections. NEAMS is excluded. No new recording is identified by this forecast.

## Table 1 and search blocks

| Treatment | P(non-detection) | A: searched and missed | B: unsearched inside | C: outside | Change in A vs control (points) | Change in A vs draft (points) |
| --- | --- | --- | --- | --- | --- | --- |
| BTO | 14.8% | 35.8% | 25.8% | 38.4% | +1.1 | +0.2 |
| R600 | 11.8% | 46.5% | 30.4% | 23.1% | +2.8 | -1.6 |
| Observed | 8.2% | 71.0% | 21.7% | 7.3% | -15.6 | +8.6 |
| Bias | 7.3% | 80.2% | 14.8% | 5.0% | -1.5 | +3.2 |
| Mixture | 10.5% | 53.4% | 24.4% | 22.2% | -0.9 | +1.4 |

A, B and C are conditional on non-detection, using the draft’s fixed 154,100 km² reference region (154,123.7 km² on the numerical grid). Their sum is 100%. The mixture starts with equal prior weight for the four endpoint treatments and updates those weights using each treatment’s search non-detection probability. The separate photo-conditional calculation is also in Table-1.csv.

The manuscript’s rounded mixture was A 52.0%, B 22.8% and C 25.3%. The new mixture changes these values by +1.4, +1.6 and -3.1 percentage points respectively. This manuscript comparison also includes the radar update and the drift-grid extension. The separate radar-matched comparison is the closer test of the optical hypothesis.

| Treatment | Rank | Latitude bounds | Longitude bounds | New area (km²) | P(find) | Held-out P(find) range |
| --- | --- | --- | --- | --- | --- | --- |
| BTO | 1 | 35.89–36.51°S | 92.29–93.06°E | 2,385 | 2.73% | 0.41–2.58% |
| BTO | 2 | 34.04–34.96°S | 91.76–92.96°E | 2,550 | 2.31% | 0.52–2.98% |
| BTO | 3 | 35.29–35.96°S | 93.36–94.24°E | 2,478 | 1.90% | 0.91–5.97% |
| BTO | 4 | 33.86–34.79°S | 91.71–92.91°E | 2,543 | 1.42% | 0.20–1.68% |
| Bias | 1 | 35.89–36.51°S | 92.29–93.06°E | 2,385 | 1.05% | 0.10–2.31% |
| Bias | 2 | 36.14–36.76°S | 91.99–92.79°E | 2,383 | 0.50% | 0.01–0.70% |
| Bias | 3 | 32.76–33.91°S | 95.24–96.51°E | 2,482 | 0.47% | 0.00–1.98% |
| Bias | 4 | 33.81–35.19°S | 91.54–93.31°E | 2,436 | 0.41% | 0.00–6.94% |

Each block has approximately 2,500 km² gross area, with at least 95% newly searched area. Success probability includes 0.94 detection probability. Bounds enclose the arc-aligned block. Held-out ranges score blocks selected on the other fifteen seeds. The same-rank block can move between fits. Figure 12’s extent check tests every cell of every pooled block.

## Figures and machine-readable evidence

Figures 2, 3, 5, 6, 7, 8, 9, 11 and 12 are supplied individually as 600 dpi PNGs for Word and 800 dpi greyscale LZW TIFFs at 127 mm. Figure 2 retains the draft route map. A second rendering overlays the historical waypoint density and fit as a reference. Both figures use the same new Davey + fuel production run. Figures 3 and 6 compare endpoint treatments and the effect of drift. Figure 5 propagates debris separately in GlobCurrent and GLORYS12 from the pooled BTO flight-only surface-density peak and marks Lyne’s location. Figure 7 retains the draft Pléiades reference panels and adds the Suomi scenario. Figures 8 and 9 use conditional impact states. Their latitude–energy contours use density per degree of latitude and unit of log10 energy. Figures 11 and 12 show the posterior on fully unsearched ground and the ranked search blocks.

The seed verification table, likelihood checks, contour catalogue, kernel and leave-one-seed sensitivity, Table 1 comparisons, energy and detector fields, unsmoothed search scores and figure extent checks accompany the release.

## Re-ranking the original draft blocks

| Treatment | Draft rank | Omitted-pixel trial rank | Full Suomi rank | Full Suomi P(find) |
| --- | --- | --- | --- | --- |
| BTO | 1 | 3 | 2 | 2.25% |
| BTO | 2 | 2 | 1 | 2.38% |
| BTO | 3 | 4 | 4 | 0.54% |
| BTO | 4 | 1 | 3 | 1.83% |
| Bias | 1 | 3 | 1 | 0.97% |
| Bias | 2 | 1 | 3 | 0.16% |
| Bias | 3 | 2 | 4 | 0.08% |
| Bias | 4 | 4 | 2 | 0.41% |
