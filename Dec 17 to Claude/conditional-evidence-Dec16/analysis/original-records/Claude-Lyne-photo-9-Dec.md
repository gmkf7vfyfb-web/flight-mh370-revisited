# Lyne (2024) and the blue-panel sighting as a conditional hypothesis

Prepared 9 December 2026. Status: provisional. All drift results are at smoke scale. The drift module was not run.

## 0. Summary

- Lyne's three 7th-arc end points lie within 1.6 standard deviations of the timing of the last transmission.
- His descent rate fits our satellite model: about 14,640 ft/min at 00:19:37. Our own "both frequencies as recorded" result has a median of 14,950 ft/min.
- His Eq. (2) is not the exact line-of-sight projection. It makes the vertical effect depend on heading. The exact vertical effect does not. His need for 22 degrees on the Adelaide Track, against 19 degrees on the satellite axis, is such a heading dependence.
- His stated arc spacing (113 km) does not match our geometry (83 to 88 km along his headings). His ground speed would be 578 to 608 km/h, not 783 km/h.
- His continuation of 33 minutes needs 2,830 to 3,880 kg of fuel with both engines at power (approximate). Our no-power core run leaves at most 2.1 % of the mass near his points with more than 1,000 kg.
- His end point is in our impact distribution at a very small weight. With timing only, 9.2e-8 lies within 50 nautical miles of the hole. With both frequencies the weight is zero.
- We did draw samples near the hole: 103 of 501,102 rows. None of them descends steeply at 00:19:37.
- No steep-descent row (146,430 rows) impacts later than 1,800 s after 00:19:29 or lies beyond 100 nautical miles of the arc. The saved samples cannot say whether the model's dynamics exclude this case or whether it was never proposed.
- Drift: the Réunion arrival likelihood from the hole is 0.73 to 1.28 times the mean over 7th-arc sources. It is below the best 7th-arc source in every setting. Lyne's 2 % windage does not favour the hole.
- Sighting: if the panel is the flaperon, only releases at about 98 to 101 degrees east reach the sighting position in 20 days. Under our impact distribution the sighting is 1 in 2,200 to 1 in 27,000 as likely as from the best single release point, which is at the hole.
- The sighting update leaves too few effective samples (9 to 478) to give the shape of an updated distribution.
- Not done: the drift module run for the hole. The deskstar password was rejected. The platform safety check blocked five steps. One fuel statistic (maximum fuel and share above 2,600 kg) was not recomputed.

## 1. What Lyne proposes

- His article (Journal of Navigation 77(2), 201 to 218, DOI 10.1017/S0373463324000262) was not found in the Google Drive search. I downloaded the full text from Cambridge.
- He proposes a powered, controlled descent near the 7th arc. He then proposes a flight to a deep hole near 33 S on the longitude of Penang, with a landing near 00:53.
- His text also allows a "glide phase" followed by a powered, near-level landing.
- His Table 1 gives three 7th-arc points: South Track 33.0 S 95.0 E, Adelaide Track 32.13 S 96.0 E, PIC Track 31.72 S 96.59 E. PIC means pilot-in-command simulator track.
- His LinkedIn article of 2 December 2026 reports a drift test from the hole: 1,251 of 5,000 particles within 50 km of the sighting, with 2 % windage and a window of plus or minus one day. It is not peer reviewed.

## 2. Satellite timing and frequency

- The 7th arc is the set of positions that match the burst timing offset (BTO, the round-trip signal delay) of the last transmission. I used 18,400 µs with a standard deviation of 63 µs.
- The burst frequency offset (BFO) carries the Doppler shift. Observed: 182 Hz and −2 Hz at 00:19:29 and 00:19:37.
- His points fit the timing. The hole does not: it is 30 standard deviations from the observed timing, if a transmission had been made there.

| Point | Assumed altitude | Timing offset of the point (µs) | Difference from observed 18,400 µs (in standard deviations of 63 µs) | Signed distance from the 7th arc (nautical miles; + = beyond the arc) |
|---|---|---|---|---|
| South Track | sea level | 18,348 | -0.8 | -5.4 |
| South Track | 35,000 ft | 18,303 | -1.5 | -10.1 |
| Adelaide Track | sea level | 18,372 | -0.4 | -2.9 |
| Adelaide Track | 35,000 ft | 18,327 | -1.2 | -7.6 |
| PIC Track | sea level | 18,436 | +0.6 | +3.8 |
| PIC Track | 35,000 ft | 18,392 | -0.1 | -0.9 |
| Penang Longitude Hole | sea level | 20,347 | +30.9 | +197.8 |
| Penang Longitude Hole | 35,000 ft | 20,305 | +30.2 | +193.1 |

Table: lyne_points_vs_7th_arc.csv ({{artifact:a5fd45ea-984d-40d3-8a61-321f923dc6cd}}).

- His arc spacing and speed do not match. I started from his 7th-arc point, moved along his heading to the 7th arc, and then back along the heading to the 6th arc.
- His own 113 km and 783 km/h imply an interval of 519 s. I used the same interval.

| Quantity | Adelaide Track | PIC Track |
|---|---|---|
| Heading at the 6th arc (his value) | 108.8 degrees | 116.6 degrees |
| Distance between the 6th and 7th arcs along that heading (our geometry) | 87.6 km | 83.3 km |
| Distance he states | 113 km | 113 km |
| Ground speed implied by our distance and his 519 s interval | 608 km/h | 578 km/h |
| Ground speed he states | 783 km/h | 783 km/h |
| Descent rate that reproduces the first burst frequency (182 Hz observed) | 4,135 ft/min | 4,149 ft/min |
| Descent rate that reproduces the second burst frequency (−2 Hz observed) | 14,636 ft/min | 14,650 ft/min |

Table: lyne_tracks_arc_spacing_and_descent_rate.csv ({{artifact:c23a09b8-37b8-4511-8a58-3cdcb2f3adbb}}). Method: straight track at his heading, arcs at 35,000 ft, frequency bias taken from the 00:10:59 burst.

- The descent rate that fits both bursts is about 4,140 ft/min at 00:19:29 and 14,640 ft/min at 00:19:37. This is a descent of about 19 degrees at 829 km/h.
- It matches the project's own result: median 4,510 and 14,950 ft/min (5th to 95th percentile 14,470 to 15,590) for timing plus both frequencies as recorded.

His Eq. (2). It is V = S cos(te − td) cos(ts − ta), with satellite elevation te, declination td, satellite azimuth ts and aircraft azimuth ta. The exact line-of-sight speed of an aircraft descending at angle td is S [cos td cos te cos(ts − ta) − sin td sin te]. The vertical part does not depend on heading. At 19 degrees the vertical part is 258 Hz at every heading. His Eq. (2) gives 204 Hz on the satellite axis and 175 Hz at 31 degrees off the axis. His own headline value (260 Hz at 19 degrees) agrees with the exact vertical part, not with his Eq. (2). His need for 22 degrees on the Adelaide Track, against 19 degrees on the satellite axis, is a heading dependence that the exact vertical part does not have. My reading of Eq. (2) does not reproduce his headline 260 Hz either, so I may be misreading his formula. I have not reproduced his Figure 4.

| Flight-path angle (degrees) | Heading offset from satellite axis (degrees) | His Eq. (2) (Hz) | Exact projection, total (Hz) | Exact projection, vertical motion alone (Hz) | Equivalent descent rate at 829 km/h (ft/min) |
|---|---|---|---|---|---|
| 8 | 0 | 101 | 120 | 110 | 6,309 |
| 8 | 31 | 86 | 119 | 110 | 6,309 |
| 19 | 0 | 204 | 312 | 258 | 14,758 |
| 19 | 31 | 175 | 304 | 258 | 14,758 |
| 22 | 0 | 225 | 369 | 297 | 16,981 |
| 22 | 31 | 193 | 358 | 297 | 16,981 |

Table: lyne_eq2_vs_exact_projection.csv ({{artifact:993eb679-a934-4f72-93cf-ed9055d59d97}}). Satellite elevation 38.8 degrees, as used in my calculation. The Eq. (2) column is my reading of his printed formula, as a change from level flight.

## 3. Fuel

- His continuation from 00:19:37 to about 00:53 is 33.4 minutes.
- The fuel-flow table of the project model (internal-v1, 175 tonnes) gives 5,084 kg/h at flight level 350 and Mach 0.75. It gives 6,971 kg/h at flight level 100 and Mach 0.55 (extrapolated). The need is therefore 2,830 to 3,880 kg. At flight level 350 and Mach 0.55 (extrapolated) it is 2,565 kg.
- This is a bound for continuous power. His text also allows a glide. A glide from 35,000 ft covers about 100 to 110 nautical miles at a lift-to-drag ratio of 17 to 19. This is a rough estimate, not a project calculation. The hole is 193 to 198 nautical miles beyond the arc.
- The no-power core run (fuel model on; 4 seeds of 3.5 million particles) puts 0.20 to 0.22 % of its mass within 25 nautical miles of each of his three points. The effective sample size there is 11,800 to 13,200.
- At 00:19:37, 1 to 9 % of that mass has an engine still running. 0.2 to 2.1 % has more than 1,000 kg of fuel.
- The statistic above 2,600 kg was not recomputed. The 1,000 kg figure is an upper bound for it.

Tables: core_nopower_coverage_near_lyne_points.csv ({{artifact:94c76bdd-79e0-42df-afdb-6e28d1fd0673}}); core_nopower_mass_by_latitude.csv ({{artifact:3965a750-0b73-4ef1-949f-f3a6dab17337}}).

## 4. Did we sample anything like his trajectories?

- At 00:19:37, the no-power core covers his points well. Mass per degree of latitude is 0.3 to 0.6 % between 30 and 34 S. It is 60 % at 36 to 38 S. His points are in the northern tail, not in a gap.
- The end-of-flight hand-offs are the 7 November 2026 files. They are older than the no-power core run of 27 November. I did not run an end-of-flight stage from the no-power core.
- Both hand-offs contain samples near the hole: 103 of 501,102 rows (Davey model with fuel) and 19 of 500,198 rows (waypoint routes) lie within 50 nautical miles.

| Treatment of the 00:19 data | Davey + fuel: mass within 50 nautical miles of the hole | Davey + fuel: mass beyond 150 nautical miles of the arc | Davey + fuel: effective sample size | Waypoint routes: mass within 50 nautical miles of the hole | Waypoint routes: effective sample size |
|---|---|---|---|---|---|
| 00:19 data held out | 3.88e-05 | 7.96e-04 | 154,519 | 9.31e-06 | 123,341 |
| timing only | 9.23e-08 | 3.11e-04 | 151,996 | 1.23e-09 | 127,717 |
| timing + first frequency | 4.09e-24 | 1.14e-13 | 21,659 | 9.59e-37 | 60,368 |
| timing + both frequencies as recorded | 0 (below the numerical floor) | 0 (below the numerical floor) | 508 | 0 (below the numerical floor) | 1,129 |
| timing + both frequencies, Holland bias | 0 (below the numerical floor) | 0 (below the numerical floor) | 3,341 | 0 (below the numerical floor) | 14,678 |
| first as recorded, bias on second | 0 (below the numerical floor) | 0 (below the numerical floor) | 1,358 | 0 (below the numerical floor) | 2,936 |

Table: end_of_flight_vs_PL_hole.csv ({{artifact:bd19d1d1-7ea3-40c9-984d-4dfc56850e9a}}). Figure 1: proof {{artifact:77cdb502-d1c3-4eb7-96b9-4c6183703590}}.

- With timing only, the probability of an impact 198 nautical miles or more beyond the arc is 8.57e-5 (Davey model with fuel). With the first frequency it is 1.14e-48. With both frequencies it is zero. For both frequencies, the probability of 100 nautical miles or more is 2.05e-141. The zero is a numerical floor.
- Rows with an engine running 2,000 s after 00:19:29 number 1,570 of 501,102 (0.31 %) in the Davey hand-off and 723 of 500,198 (0.14 %) in the waypoint hand-off.
- Among the steep-descent rows (12,000 ft/min or faster at 00:19:37; 146,430 and 174,261 rows), no row lies within 50 nautical miles of the hole. 40 and 48 rows impact later than 1,200 s. None impacts later than 1,800 s. None lies beyond 100 nautical miles of the arc.
- By the rule of three, the unweighted share of such rows is below 2.1e-5 and 1.7e-5 at 95 % confidence. This treats the rows as independent draws, which they are not exactly.
- Conclusion on infeasibility or undersampling: the hole is reached in position and time, with very small weight, by rows that are level at 00:19:37. The frequencies remove them. A row that descends steeply and then flies on for about 30 minutes does not occur in the 320,691 steep rows of the two hand-offs. That absence is either a property of the model's dynamics or a property of what the model proposes. The saved samples cannot separate the two. A dedicated branch run would.
- The effective sample size under both frequencies as recorded is only 508 (Davey) and 1,129 (waypoint). Tail statements from those two distributions are unreliable.

## 5. Planned descent

- The waypoint file has 500,198 rows. The planned-descent family (family 3) holds 35,014 of them (7.0 %).

| Treatment | Share of weight in the planned-descent family | Effective sample size | 99th percentile of impact time after 00:19:29 (s) | 99th percentile distance beyond the 7th arc (nautical miles) | Nearest row with weight above 1e-12 (nautical miles from the hole) |
|---|---|---|---|---|---|
| 00:19 data held out | 0.111 | 4,753 | 1,777 | 91 | 53 |
| timing only | 0.048 | 2,382 | 1,934 | 101 | 53 |
| timing + first frequency | 0.019 | 1,905 | 1,785 | 102 | 119 |
| timing + both frequencies as recorded | 0.026 | 497 | 1,082 | 57 | 152 |
| timing + both frequencies, Holland bias | 0.018 | 1,941 | 1,071 | 54 | 152 |
| first as recorded, bias on second | 0.027 | 912 | 1,065 | 51 | 152 |

- Under both frequencies, 99 % of the planned-descent weight impacts within 1,082 s and within 57 nautical miles of the arc. The nearest weighted row is 152 nautical miles from the hole.
- Under timing only, the planned-descent family reaches 101 nautical miles at the 99th percentile. The nearest weighted row is 53 nautical miles from the hole. 2 rows lie within 50 nautical miles.
- His track is not inside the planned-descent distribution. The causes are the same as in Section 4. The row counts do not show a shortage of samples in this family alone.

## 6. Drift from the hole

- The project's drift module has 84 source nodes. Their signed distance from the 7th arc runs from −66 to +150 nautical miles at sea level. The nearest node is 155 nautical miles from the hole. The hole lies 193 to 198 nautical miles beyond the arc. It is outside the grid.
- I wrote a stand-in tracker (drift_smoke.py) for the module. It is not validated against the module.
- Physics (production-globcurrent-relwind.toml): windage 1.2 % of wind minus a product offset of 0.60 to 0.75 %, plus 0.10 m/s leeway (standard deviation 0.03) at an angle drawn uniformly from −30 to 0 degrees relative to the wind. Currents: GlobCurrent, and separately GLORYS12 (ocean reanalysis). Wind: ERA5 (ECMWF reanalysis). Sub-mesoscale diffusivity from 100 to 1,000 m²/s (log-uniform). Correlated current error 0.0869 m/s over 100 km and 10 days. Time step 6 h, midpoint rule.
- Réunion box 55.1 to 56.0 E, 21.5 to 20.7 S. Arrival delay is exponential with a mean of 60 days.
- Grids: 1 degree (86 to 104 E, 41 to 23 S) plus the hole and his three points; a 0.25 degree grid at 38 to 30 S, 96 to 104 E for the sighting update. 8,000 particles per source (6,000 on the fine grid).

| Setting (current product and windage) | Arrivals at Réunion from the hole (of 8,000) | Réunion likelihood at the hole ÷ mean over 7th-arc sources at 29–39 S | Réunion likelihood at the hole ÷ best 7th-arc source | Share within 50 nautical miles of the sighting after 20 days: hole | same, best 7th-arc source |
|---|---|---|---|---|---|
| GlobCurrent: project windage (1.2 % product-relative plus measured leeway) | 212 | 1.21 | 0.80 | 0.358 | 0.0000 |
| GlobCurrent: 1.2 % of wind, no leeway | 136 | 1.28 | 0.77 | 0.276 | 0.0004 |
| GlobCurrent: 2 % of wind, no leeway (Lyne's setting) | 295 | 0.98 | 0.60 | 0.321 | 0.0000 |
| GlobCurrent: project windage without extra leeway | 21 | 0.73 | 0.25 | 0.151 | 0.0050 |
| GlobCurrent: 1.2 % plus measured leeway, no product offset | 295 | 0.74 | 0.51 | 0.258 | 0.0000 |
| GLORYS12: 1.2 % plus measured leeway | 276 | 1.10 | 0.74 | 0.386 | 0.0000 |

Table: drift_variants_summary.csv ({{artifact:464f2bd8-9c84-4297-a2ab-a98d9e5a6300}}). Also drift_transect_33S.csv ({{artifact:f14fbe98-3728-45a9-bc1c-2b756c757816}}) and drift_lyne_points_V0_GlobCurrent.csv ({{artifact:48dec2de-50a1-4e66-b2be-03e791215dde}}). Figure 2: proof {{artifact:ab915618-bcf0-4394-9c4b-e1ef55775f13}}.

- Using only the arrival at Réunion, the hole is not more likely than the 7th arc. The ratio to the arc mean is 0.73 to 1.28. The ratio to the best 7th-arc source is 0.25 to 0.80. The hole is below the best 7th-arc source in every setting.
- The windage choice changes the ratio by a factor of about 1.75 (0.73 to 1.28). Lyne's setting (2 %, no leeway) gives 0.98. It does not favour the hole.
- Monte Carlo error: about 7 % at 212 arrivals and 22 % at 21 arrivals (Poisson).
- His result (25 % of particles within 50 km) uses a window of plus or minus one day. My values are for a single time, 20.2 days after release. Within 25 nautical miles (46 km) the share is 10 % (project windage, from the hole). The two numbers are not the same measure. I did not reproduce his set-up.

## 7. The sighting as a position fix

- Position 32.476367 S, 97.824467 E, recorded at 04:07:38 on 28 March 2014 (camera clock; consistent with UTC), 20.2 days after 00:19:37 on 8 March. Source: images 5809 and 5810 in the Royal New Zealand Air Force image data spreadsheet (file dated 2017-11-26, read from the copy on your Mac). The position is the camera's GPS tag, so it is the aircraft's position at exposure, not a separate fix on the object. A forum estimate puts the object a few hundred metres from the aircraft; this does not matter at the 10 to 50 nautical mile kernels used here. An earlier draft used 04:08:44, 66 s later and without a traceable source. That shifts the drift by about 20 m and changes no result.
- If the panel is the flaperon, only sources at about 98 to 101 E at 33 S have a share above 0.1 within 50 nautical miles after 20 days (GlobCurrent: 0.13 at 98 E, 0.15 at 99 E, 0.28 at 100 E, 0.18 at 101 E; GLORYS12 with the 1.2 % plus leeway windage: 0.14 at 99 E, 0.10 at 100 E, 0.18 at 101 E). The Figure 2 caption says "near 100 degrees east". It means this band.
- Even the best 7th-arc node is 147 to 234 nautical miles from the sighting at the median (best-node column of the drift table). His three points are 156 to 259 nautical miles away.
- Method: the impact distribution is multiplied by a Gaussian kernel of the distance between a drifting object and the sighting after 20 days. The kernel standard deviation is 10, 25 or 50 nautical miles. The likelihood comes from the drift tracker at each impact position.
- Lmax is the largest sighting likelihood over all source points: 4.8e-5 per square nautical mile (kernel 25), at 32.75 S, 100.25 E. This is the hole itself.

| Treatment of the 00:19 data | Sighting probability relative to a release at the best single point (natural logarithm) | same, as a ratio | Effective sample size after the update | Median latitude before → after (S) | Median distance beyond the 7th arc before → after (nautical miles) |
|---|---|---|---|---|---|
| 00:19 data held out | -7.7 | 1 in 2,173 | 478 | 36.4 → 31.9 | 6.1 → 72.9 |
| timing only | -8.9 | 1 in 7,279 | 307 | 36.8 → 31.2 | 8.8 → 47.5 |
| timing + first frequency | -9.2 | 1 in 9,917 | 44 | 36.7 → 31.0 | 6.9 → 32.1 |
| timing + both frequencies as recorded | -9.7 | 1 in 15,680 | 17 | 36.6 → 30.8 | 6.9 → 24.3 |
| timing + both frequencies, Holland bias | -10.1 | 1 in 23,431 | 54 | 36.5 → 30.8 | 5.4 → 19.7 |
| first as recorded, bias on second | -10.2 | 1 in 27,481 | 9 | 36.6 → 31.3 | 6.0 → 35.0 |

Table: Davey model with fuel, GlobCurrent, kernel 25 nautical miles. Files: sighting_update_with_ratio.csv ({{artifact:b0e96b31-8251-4d93-b19a-8f70439c91db}}), sighting_update_summary.csv ({{artifact:20182319-e8b7-4754-b3f1-e3c5032fde71}}).

- Across all kernels and both hand-offs, the ratio runs from 1 in 516 to 1 in 2.8 million (natural logarithm −6.2 to −14.9).
- The update moves the median latitude of the impact distribution from about 36.5 S to 30.8 to 31.9 S, and the median distance beyond the arc from 5 to 9 to 20 to 73 nautical miles.
- The updated distribution still has almost no mass within 50 nautical miles of the hole (0.05 with the 00:19 data held out; 5.3e-4 with timing only; 3.7e-20 with the first frequency; zero with both frequencies). The sighting favours a release at the hole over any point of our distribution. Our distribution has no mass there.
- Effective sample size after the update is 9 to 478 (kernel 25). With kernel 50 and timing only it is 1,416 (median latitude 31.4 S, median distance beyond the arc 22.6 nautical miles). With the frequencies it is 6 to 327. The shape of an updated distribution is not estimable at the kernel sizes that fit the sighting. An aimed hand-off is needed.
- The update multiplies only the sighting kernel. It does not include the Réunion arrival likelihood. Along 33 S that likelihood varies by a factor below 2 between sources (Figure 2, panel a), so it does not change the order of magnitude of the ratios.

## Key assumptions and modelling choices

Labels: "work order" = from the request. "Analysis choice" = my choice, with the reason. "Provisional" = not final. "Source" = taken from a stated document.

| Item | Value or treatment | Label |
|---|---|---|
| Treat Lyne's case as a conditional hypothesis | Tested in the existing hand-offs and in a smoke drift run | Work order |
| Flaperon windage | Project-measured windage (1.2 % product-relative plus leeway) as primary; 2 % as a sensitivity | Work order (best flaperon evidence); the sensitivity is an analysis choice |
| Sigma for the position fix | 25 nautical miles (10 and 50 as sensitivities) | Analysis choice: covers the position error (under 2 nautical miles) and unmodelled structure; the ocean-error model is already in the ensemble |
| Hole position | 33.0 S, 100.28 E | Analysis choice: he gives only "near 33 S" on the longitude of Penang |
| His 7th-arc points, headings, 829 km/h speed, 783 km/h and 113 km | As printed | Source: Lyne (2024) Table 1 and text |
| Arc timing | 18,400 µs, standard deviation 63 µs. Aircraft altitude 35,000 ft for the arc spacing; the Section 2 table shows sea level and 35,000 ft | Analysis choice: altitude shifts the points by 4.6 nautical miles |
| Frequency bias | From the 00:10:59 burst on each of his tracks | Analysis choice; provisional |
| Fuel | internal-v1 fuel flow at 175 tonnes; extrapolated cells included; 33.4 minutes | Provisional |
| Hand-offs | 7 November 2026 files (Davey model with fuel; waypoint routes) | Source: project files; end-of-flight physics not yet calibrated |
| Treatments of the 00:19 data | Six, as named in the tables; none is preferred. "Holland bias" is the project's treatment of the burst-frequency bias. | Analysis choice |
| Sighting position and time | 32.476367 S, 97.824467 E, 04:07:38, 28 March 2014 (camera GPS and clock; clock taken as UTC) | Source: primary spreadsheet (images 5809 and 5810); camera zone checked only by sun elevation |
| Drift tracker | Stand-in, not validated; 1 degree error field; 6 h step | Provisional |
| Réunion arrival | Box 55.1 to 56.0 E, 21.5 to 20.7 S; found 29 July 2015; exponential delay, mean 60 days | Source: project module settings |
| Exclusions | Nothing excluded from the hand-offs. The other debris items and the Australian non-finds were not used | Analysis choice for smoke scale |

## What was not done

1. The module was not run for the hole. The deskstar password was rejected. This needs a password from you.
2. The stand-in tracker was not validated against the module's node table.
3. No end-of-flight branch for a steep descent, a level-off and powered flight to the hole. This branch would also supply the aimed hand-off for the sighting update.
4. The maximum fuel and the share above 2,600 kg near his points. The platform safety check blocked this step.
5. His Figure 4 was not reproduced.
6. Verification of the sighting position and time: done on 10 December. The primary spreadsheet confirms the position and gives 04:07:38 (66 s earlier than the value used). The camera clock zone is not stated; the sun is 49 degrees up if it is UTC.

## Files

Tables: {{artifact:a5fd45ea-984d-40d3-8a61-321f923dc6cd}} {{artifact:c23a09b8-37b8-4511-8a58-3cdcb2f3adbb}} {{artifact:993eb679-a934-4f72-93cf-ed9055d59d97}} {{artifact:94c76bdd-79e0-42df-afdb-6e28d1fd0673}} {{artifact:3965a750-0b73-4ef1-949f-f3a6dab17337}} {{artifact:bd19d1d1-7ea3-40c9-984d-4dfc56850e9a}} {{artifact:464f2bd8-9c84-4297-a2ab-a98d9e5a6300}} {{artifact:f14fbe98-3728-45a9-bc1c-2b756c757816}} {{artifact:48dec2de-50a1-4e66-b2be-03e791215dde}} {{artifact:b0e96b31-8251-4d93-b19a-8f70439c91db}} {{artifact:20182319-e8b7-4754-b3f1-e3c5032fde71}}.
Scripts: analysis_flight.py {{artifact:5dd96afb-b21f-40f7-8cb9-a61ea9358a29}}, analysis_drift.py {{artifact:474454b3-51b8-42a7-8c26-82b497f11069}}, analysis_update.py {{artifact:b3cef48c-a6f7-4442-b112-c6e6bc723d00}}, drift_smoke.py {{artifact:ce3a8dfe-052b-4229-90c6-915a56e67926}}, make_figs.py {{artifact:cefd4138-bfd7-4928-8f8a-a5a06327c082}}.
Figure 1 (end point against the impact distribution): proof {{artifact:77cdb502-d1c3-4eb7-96b9-4c6183703590}}, word {{artifact:7a928848-fcf6-42a2-95bf-d0dfd23e25b4}}, working {{artifact:b2a7fe60-c3da-44b1-88ef-590347e90aa6}}, vector {{artifact:97bd0d8a-22d8-4460-a437-fee25d9b488c}}, caption {{artifact:91d4a649-8cfb-4caf-b765-51d9d1548c3e}}.
Figure 2 (source-point drift test): proof {{artifact:ab915618-bcf0-4394-9c4b-e1ef55775f13}}, word {{artifact:c3f7d69a-ea07-48a9-8480-ac2a51f25f66}}, working {{artifact:b3aec415-5e68-490b-87a6-f98b460895be}}, vector {{artifact:3eea93df-5fb3-470e-8eaa-883ebcc40176}}, caption {{artifact:ec473786-496b-4015-9cd8-941782fb2fe5}}.
