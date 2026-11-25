# Ocean drift module: state of work (24 November 2026)

Sources: repository extract of 24 Nov 2026 (21 branches), Mac file list of 24 Nov, artifact store, Google Drive "MH370 Project", the recoverable-data list and the web. Memory notes are not used as sources. Each number below is in `ocean-drift-current-results.csv` with its item id, file and checksum.

## 1. What the module does
- The module calculates the likelihood of the debris finds for each impact position on the 7th arc. The 7th arc is the line of equal satellite range at 00:19 UTC.
- It releases simulated floating objects on the arc at 00:19:37 UTC on 8 March 2014 (OD-T09). It moves them with ocean current and 10 m wind (forward drift).
- It records every beaching. It then scores the find places and dates of the debris items against the beachings.
- It also scores "no finds" on Australian coasts. This term is optional.
- Two ocean models are used with equal prior weight: Copernicus-GlobCurrent (satellite-based current) and GLORYS12V1 (ocean reanalysis). The wind is ERA5.
- Stokes drift (wave drift) is not modelled on its own. It is part of the wind factor. The wind factor is the fraction of the 10 m wind speed that moves the object.

## 2. Current result
- Transport: the final run of 11-13 Nov 2026. It has 40 legs, 140 release points, 32 ocean samples per point and 6,250 particles per class and sample. It runs to 31 Dec 2017 (items OD-T01 to OD-T08).
- Scorer: three checks pass. The largest relative difference is 2.2e-8 (OD-V01 to OD-V03).
- Item set used in the paper figures: 35 items. These are the 39 items that can be scored, less the 4 Saint-Luce items. This set was chosen on 20 Nov, after the 39-item result was seen. The pre-specified headline of 15 Nov is 20 items.
- Debris finds only, 35 items: drift-alone median 34.54° S. Combined with the satellite and flight data (no 00:19 data): median 36.26° S (OD-I35-finds-a, -b).
- With no finds on populated Australian coasts, 35 items: drift-alone median 32.57° S. Combined median 35.21° S (OD-I35-pop-a, -b).
- 20 items, finds only: drift-alone median 33.74° S; band of maximum 33.5° S; support 29.5 to 37.5° S (OD-I20-finds-a, OD-R01, OD-R02).
- Tension (35 items, no 00:19 data): ln S = +0.25, p = 0.471 with finds only; ln S = -0.51, p = 0.103 with the Australian term (OD-S-35-not, OD-S-35-included). ln S is the log "suspiciousness" of Handley and Lemos (2019).
- The flaperon alone moves the combined median by -0.11° (south) (OD-X-reunion-ri-finds). Davey et al. (2016, p. 109) also find a negligible shift, but to the north. Both shifts are negligible. Their signs are opposite.
- Convergence: the 39-item GLORYS12V1 halves give maxima at 29.5° S and 34.5° S. That case is not converged (OD-C02).

## 3. Data used
- GlobCurrent daily 0 m current, GLORYS12V1 surface current and ERA5 wind, 8 Mar 2014 to 31 Dec 2017. Raw files are on the Mac. The converted 2017 grids are only on deskstar.
- GSHHG coastline. Global Drifter Program drifters for calibration: undrogued wind fit 1.364 % (GLORYS12V1) and 0.752 % (GlobCurrent) (OD-W-GLORYS, OD-W-GlobCu).
- Debris item table (41 items, 39 scorable; OD-T10), from the Malaysian MOT debris summaries and the ATSB debris reports.
- Satellite and flight samples: end-of-flight hand-off of 7 Nov (Davey model with fuel).
- Australian coast tiers from ABS Remoteness Areas 2021 (ABS: Australian Bureau of Statistics).

## 4. Data held but not used
- WAVERYS Stokes drift (to 31 Jan 2017 only; OD-T11). BRAN2016 (a CSIRO ocean reanalysis): a converted daily surface-current grid to 31 Aug 2016 (OD-T16) is on the Drive. It is not used because of its licence. OSCAR v2 (comparison only). GLORYS12V1 profiles. Hourly GlobCurrent for March 2014.
- Barnacle reports (Malaysian Safety Investigation Report, Appendices 2.6A and 2.6B).
- 2014 aerial and surface search polygons and probability of detection (artifact store).
- Not held: the raw BRAN2016 NetCDF files (removed from the Mac), GlobCurrent 15 m and component fields, raw ABS boundaries. See `ocean-drift-data-inventory.csv`.

## 5. Superseded items
- All results of the 84-point runs of 7-10 Nov. One example: drift-alone median 30.0° S on 10 Nov (OD-H-1110).
- The Oct pilot, the production run, run A, run J and the drift columns for runs C to J. The 8 Nov rescoring was withdrawn (defect: detection levels did not change with time). List: `ocean-drift-superseded.csv`.

## 6. Open problems (suspected defects are marked D)
1. D: The drift-alone median goes from 30.0° S (10 Nov, 12 items) to 34.54° S (final run, 35 items). A controlled test on the same 84-point run changed only the wind-factor prior. The median moved to 33.2° S (wide prior) and 34.6° S (higher prior) (OD-H-1110w). So the wind-factor prior explains most of the change. The item set (12 against 35) and the new transport also changed. Their effects are not separated.
2. D: The headline is not the same in all places. The pre-specified headline is 20 items with the Australian term off. On 11 Nov the researcher wrote "1. As a declared alternative" for the Australian term (thread "New Ocean Run Definition"). But the paper map and the search planning use 35 items with the populated-Australia term.
3. D: The final-run binary was built from code that is not in the repository. The option `always_transport` is in no branch. The final configurations are only in the artifact store (377e0467).
4. D: The scorer uses 1,024 level draws (OD-T12). The pre-specification states 2,048 (OD-T13). Earlier work showed bias at low draw counts.
5. D: The 39-item GLORYS12V1 halves do not agree (29.5° S and 34.5° S).
6. D: There is only one copy of the final-run arrivals (about 36 GB, estimate; OD-T14; on deskstar). The 20-22 Nov results are only in the artifact store.
7. D: The loss of particles through the domain edges is 0.117 to 0.276 (OD-T15). This range is only for 49 GlobCurrent release points (legs 1 to 7). At the three points shared with earlier runs, it is about two times the earlier values. The model does not store the exit edge.
8. These tests were not done: the beaching rule against drifters, the regional ocean error, the explicit Stokes leg (the researcher wrote "4. Yes on both optional legs.", thread "New Ocean Run Definition", frame f8a4f79a, user message 86, 11 Nov 2026), and the wind-factor prior sensitivities S1 to S3.

## 7. Next steps (no new transport is necessary, except for the Stokes leg)
1. Write a dated addendum to the pre-specification. Give one headline item set and one headline Australian treatment. Show 20, 26, 35 and 39 items together.
2. Commit the final-run source, the configurations and the 15-22 Nov scripts to `hypothesis/debris-drift`. Copy the arrivals to a second disk.
3. Score again with 16,384 level draws. Run S1 to S3. Do the drifter beaching-rule test and the regional ocean-error replay. Each takes 1 to 2 h of CPU time (estimate).
4. Run the explicit Stokes leg (5 to 8 h on deskstar, estimate). Get the WAVERYS files for February to December 2017 first.
5. Update the methods draft for four object classes, four detection periods and the fresh-arrival marks.

Related files: `ocean-drift-current-results.csv`, `ocean-drift-data-inventory.csv`, `ocean-drift-earlier-choices.csv`, `ocean-drift-online-search-log.csv`, `ocean-drift-bundle-manifest.csv`, `ocean-drift-reproduce.md`, `ocean-drift-superseded.csv`.
