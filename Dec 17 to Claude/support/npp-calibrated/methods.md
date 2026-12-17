# Suomi NPP conditional impact estimate

The observation hypothesis is that MH370 directly produced the Candidate Suomi Light on 7 March 2014. The comparison omits the light in the control and uses it once in the conditional fit. There is no imposed heading, turn time, onward track, radiance likelihood or numerical prior probability for the identification.

## Image and calibration

Iannello reports Ulich and Bodin’s suggested FL380 aircraft position at 5.35385°N, 94.21238°E. The corresponding NASA Collection 2 peak pixel is at 5.3685508°N, 94.1291504°E, zero-based row 873, column 1310. The NASA radiance data show 0.989 nW/cm²/sr in this pixel and 0.548 in the adjacent row to the south. Pixel-centre spacings are 0.742 km along scan and 0.754 km along track. These measurements come from VNP02DNB.A2014066.1854.002.2021021045509 and VNP03DNB.A2014066.1854.002.2021021011458. The geometry audit includes product hashes. The Earth-view midpoint is 18:55:37.341188 UTC. The scan extends from 18:55:37.059288 to 18:55:37.623088. The code uses a Gaussian timing allowance of 0.30 s about the midpoint. This allows the full known scan offset within one nominal standard deviation. An exact detector-column time could refine the epoch. At 250 m/s the timing allowance adds 75 m along the aircraft ground track.

Uniform sampling within one 0.75 km pixel gives about 0.22 km standard deviation per axis before pointing, image centroid and atmospheric effects. Iannello reports five same-pass ADS-B radial residuals between 0.06 and 0.25 NM (0.11–0.46 km) after correction for viewing geometry. NOAA’s Platform Holly validation found a 29 m *mean bias* across 28 looks in March–April 2015 and about half a pixel single-point uncertainty. The spatial scale of 0.40 km is a deliberately conservative per-coordinate standard deviation for the optical location at a known height. It includes sampling and geolocation together. The evidence does not establish 0.40 km as a measured aircraft error standard deviation. The 2015 platform is a fixed target. The five aircraft checks are reported matchups and carry their own track errors and possible selection effects.

## Observation model

The headline comparison assumes an unknown optical-source altitude uniformly distributed between FL150 and FL420, as specified for this sensitivity. Its mean is FL285 and its standard deviation is 7,794 ft. Relative to the investigators’ FL380 anchor, the mean position is 2.214 km towards 278.23° true, at 5.35672°N, 94.19261°E. The source centres span 6.292 km from FL150 to FL420. The parallax standard deviation is 1.816 km along the viewing direction (98.23°/278.23°). Combined with the 0.40 km image term, the major and minor standard deviations are 1.860 and 0.400 km before timing. The 0.30 s timing term adds about 0.075 km in the direction of travel at 250 m/s, in quadrature. A circular 1.9 km standard deviation is a conservative approximation where directional errors cannot be represented.

We integrate the normalized two-dimensional, timing-marginalised Gaussian exactly over the uniform height interval. Express the location on axes along and across the viewing direction. The across-ray residual has a one-dimensional normal density. Conditional on that residual, the along-ray factor is the difference of two normal cumulative probabilities divided by the 6.292 km interval length. This treats height as an independent optical nuisance in a two-dimensional position measurement and applies the 0.40 km optical sigma only once. It changes the image likelihood and does not replace the flight dynamics' existing altitude prior for the entire flight. With this estimate the along-ray distribution has flatter shoulders than a Gaussian with the same variance. Its central 95% interval before timing extends approximately 3.15 km each side of the FL285 centre.

As a separate physically coupled sensitivity, the optical calculation uses the flight particle’s actual simulated altitude at the epoch. These runs retain the established Run J flight envelope and are not a simulation of trajectories throughout FL150–FL420. The following implementation details also describe these comparisons.


The per-trajectory-altitude run is anchored on the investigators’ published FL380 point. For each simulated trajectory at the observation epoch, shift this reference position by (h − 38,000 ft) × 0.0003048 km/ft × tan(37.40°) towards azimuth 98.23° true. One thousand feet changes the horizontal correction by 0.233 km. The local east–north residual is the simulated aircraft position minus this height-specific target. The code uses WGS84 radii of curvature. Model flight level is used as a geometric-height proxy for differential parallax. No independent height variance is added to the pixel variance. At FL380 the local geometric ray from the brightest pixel alone gives 5.35708°N, 94.20822°E, 0.583 km from the published reference. We tested both. A second sensitivity uses 0.80 km at the published reference. The earlier 1 NM comparator used fixed FL380 and a fixed time, so its difference from the main fit includes those assumptions.

For a local ground velocity vector v in km/s and residual r in km, the likelihood is the normalized bivariate normal density of r with covariance (0.40 km)² I + (0.30 s)² vvᵀ. This analytically integrates a Gaussian time error under locally constant velocity. The determinant term is retained for each particle. Condition on the location at 18:55, propagate each trajectory through the remaining SATCOM epochs and the existing end-of-flight model, and evaluate drift at the resulting surface impact. Satellite range-rate or direction is not inferred from the light. All five autopilot modes enter each flight family.

## Comparison design

The waypoint SATCOM-only runs omit every primary radar measurement after the common 18:01:49 radar-derived initial state. They retain the model's waypoint prior, fuel and power assumptions. The revised-radar runs use the same SATCOM terms and the revised radar chain through 18:22. The Davey-plus-fuel family is recorded separately. Both terminal treatments retain the earlier Inmarsat BTO and BFO data. D7 applies the two final BTOs. D10 also uses both final BFOs with the existing Holland startup-bias treatment. The airborne row gives the core state at 00:19:37, which is distinct from the surface impact produced by the subsequent end-of-flight calculation.

“Drift” uses the 196-node, 35-item source likelihood, Australian non-finds, and the two ocean models with equal prior weights. The established six-neighbour interpolation evaluates each ocean’s log likelihood before their likelihoods are averaged. Drift is applied once at impact. “Drift_photo” additionally conditions on the hypothesised RNZAF photo being the same flaperon subsequently recovered on Réunion, using the existing 25 NM and 20-day settings. It uses only the available photo domain. The joint photo/drift likelihood is evaluated separately within each ocean and avoids counting the flaperon recovery twice. The main drift and no-drift panels omit the RNZAF assignment. No acoustic or seabed-survey non-detection likelihood is applied.

The established Run J configuration uses revision 1244b7c6f0843b9f7f5a8621c577fd1ef4943c23. The new optional suomi-light observation module is in this bundle. Four seeds (11–14) are used per scenario. The tempered runs use 175,000 initial particles per seed and apply the optical likelihood in adaptive fractional steps with resampling and transition proposals. The recorded powers end at one. For FL150–FL420, adaptive tempering is used at the optical epoch and at the six existing tempering epochs. The direct cross-check uses 700,000 particles per seed and applies the likelihood in a single step. Counts after resampling include copies of the same early trajectory. Initial ancestry, endpoint row weights and paired seed omission statistics are supplied to assess Monte Carlo uncertainty. Terminal handoffs use 3,000 rows per seed per epoch. Seeds are pooled by evidence, with each terminal draw's likelihood and proposal correction. The provided conditional effect is a change under a specified identification. Inferring the probability that the light really was MH370 would additionally need the chance-source and candidate-selection processes.

## Reading the files

MH370-Suomi-PDF-comparisons.csv has one baseline/conditional pair per endpoint, model and evidence treatment. Latitudes are positive degrees south. Negative median differences mean a northward change. The p05 and p95 columns are equal-tailed 90% credible intervals. Paired omit-one columns give the range of median changes obtained by omitting the same random seed from both distributions. They describe variability among replicates. Epoch lists and tempering schedules can differ between arms, so a matched seed number does not imply identical simulated paths. Endpoints in one branch can share ancestry. A narrow leave-one-out range cannot show that an unrepresented path family has been adequately sampled.

The optical-footprint figure shows the 50% and 95% spatial highest-density contours at left and the separate along- and across-view marginal densities at right. The figure omits the small velocity-dependent timing term.

The main chart uses the FL150–FL420 optical marginal and shows D7 waypoint surface-impact latitude, with the upper row using the SATCOM-only comparison and the lower row adding the revised radar data. It uses 0.10° bins smoothed with a 0.40° Gaussian solely for display. Shading spans the four curves obtained by omitting one seed in the conditional scenario. The comparison table uses unsmoothed weights and all latitudes. The map uses the revised radar set and D7 treatment. Thin lines enclose 90% and heavy lines 50% of the impact probability. The map densities were smoothed at 0.30° on a 0.10° grid and corrected for geographic cell area before calculating the contour thresholds. The extent is cropped for viewing. Quantiles and mass integrals use the full saved ensembles.

The run names identify each comparison.

| Suffix | Meaning |
|---|---|
| large-radar | Established revised-radar control |
| large-csl | Earlier 1 NM fixed-height comparison |
| tempered | Published-centre fit with the adaptive sampler |
| pixel | Same calibrated likelihood applied in one step |
| raw | NASA peak-centre geometry |
| wide | 0.80 km image scale |
| h150420 | FL150–FL420 uniform optical altitude marginal |
| sat | Post-initial radar omitted |
| omit | Image omitted |
 The grouped CSV gives both terminal treatments, individual-seed medians, omitted-seed medians, seed weights, row ESS, and the fraction of impact weight outside the drift hull. The pooled airborne row also includes the effective number of founding particles. The bundle contains the weighted impact rows needed to reproduce the primary FL150–FL420 comparisons. Re-running flight dynamics from scratch requires the original Run J data and the end-of-flight model.

## Sources

Victor Iannello (13 December 2026), *Was MH370 Detected by an Earth Observation Satellite?* https://mh370.radiantphysics.com/2026/12/13/was-mh370-detected-by-an-earth-observation-satellite/

NOAA / JPSS (2015), *J1 VIIRS DNB Calibration/Validation*, Platform Holly validation, slides 7–8 of the DNB session. https://www.star.nesdis.noaa.gov/jpss/documents/meetings/2015/SJASTM/Session6a-VIIRS.pdf

NASA LAADS DAAC, Suomi NPP VIIRS Collection 2 Day/Night Band radiance and geolocation. https://doi.org/10.5067/VIIRS/VNP02DNB.002 and https://doi.org/10.5067/VIIRS/VNP03DNB.002

Liao, L. B., Weiss, S., Mills, S. and Hauss, B. (2013). Suomi NPP VIIRS day-night band on-orbit performance. *Journal of Geophysical Research: Atmospheres*, 118, 12705–12718. https://doi.org/10.1002/2013JD020475

## Verification from the bundle

From the unpacked bundle, run `python analysis/reproduce_primary.py` with NumPy, pandas and SciPy. This independently recomputes the main impact quantiles for both satellite treatments and all three drift treatments from the included impact coordinates and log weights.
