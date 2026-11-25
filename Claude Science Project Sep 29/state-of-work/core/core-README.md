# Core module: state of work (24 November 2026)

Module slug: core. Scope: the flight estimator from 18:01:49 to 00:19:37 UTC (Coordinated Universal Time). Sources: repository extract of 24 Nov 2026 (21 branches), Mac file list, artifact store, Google Drive "MH370 Project", recovered-data list, web. Memory notes were not used as sources.

Terms used below:
- BTO: burst timing offset (a range measurement from the satellite log). BFO: burst frequency offset (a Doppler measurement).
- SATCOM: satellite communication. SITA: Société Internationale de Télécommunications Aéronautiques, the company whose ground-station log holds the raw bursts.
- ERA5: the fifth ECMWF (European Centre for Medium-Range Weather Forecasts) reanalysis. ACCESS-G: the global model of the Australian Community Climate and Earth-System Simulator. Davey et al. (2016) used ACCESS-G.
- IGRF-14: International Geomagnetic Reference Field, 14th generation.
- Run J: the tenth full-scale run of the core estimator (runs are named A to J).
- MANIFEST: the files results/run-j/MANIFEST-*.txt. They give the hash of every Run J input.
- sha256: a SHA-256 file hash. nat: natural-log unit of log evidence.
- SD: suspected defect.
- KL-LSTRP: the name of a Geoscience Australia radar data set. It runs from Kuala Lumpur to "LSTRP", the label of its last radar point at 18:22:12.

## 1. What the module does
- It is a particle filter (a Monte Carlo Bayesian estimator) written in Rust, with Python report scripts.
- It uses BTO and BFO data, radar fixes from 18:04 to 18:22, ERA5 weather, IGRF-14 magnetic declination and a fuel model (internal-v1).
- It tests four early-flight route families: Davey reproduction ("repro"), free turn, descent-climb, and waypoint routes.
- It gives the latitude probability density at 00:19:37. It hands states at 22:41 and 00:11 to later modules.

## 2. Current result: Run J (16 Oct 2026, tag run-j, commit 1244b7c)
- Waypoint family: median latitude -37.097 deg (95 % interval -37.65 to -33.045). Mass at 34.5-36.5 S: 0.1662. Source: results/run-j/summary-run-j-waypoints.json.
- Family probabilities at equal prior: waypoints 0.99817, free 0.00126, repro 0.00033, descent-climb 0.00024. The combined result is in practice the waypoint result.
- Davey et al. (2016) Fig. 10.3, vector-recovered curve (project reference since 18 Oct 2026): median -37.433 deg. Mass at 34.5-36.5 S: 0.270711.
- Fuel check: under internal-v1, 0.9117 of the Davey-model mass has no fuel at 00:10:59. Source: Mac, 30 Oct 2026, 4 seeds x 7 million particles.
- Convergence statistic (mean split-half overlap over all balanced seed partitions): free 0.872743 with equal seed weights. With the weights of the reported posterior it is 0.839705.
- All numbers: core-current-results.csv (385 rows; 379 read from data files by code).

## 3. Data used
- SATCOM table, 12 epochs, with the BFO sigma 4.3177 Hz variant. Inmarsat satellite states (Ashton et al. 2015).
- Radar fixes (5 positions, 4 across-track bands). ERA5 and IGRF-14 grids (artifact engine-data.tar.gz). Fuel grid internal-v1 (artifact store). Waypoint tables.
- Details and locations: core-data-inventory.csv (38 datasets).

## 4. Data held but not used
- SITA received-power workbook. Inmarsat-3F1 position workbooks. Geoscience Australia KL-LSTRP radar track. Civil primary radar appendices.
- Not held: military raw radar (never released). ACCESS-G weather (available on request only).

## 5. Superseded items
- 100 items under results/ (48 folders, 52 files). Also the 25 Sep status page (engine/status.md), the hand-copied Davey curve, and 121 older blobs on other branches. List: core-superseded.csv (224 rows).

## 6. Suspected defects and open problems
1. SD-1. The convergence statistic weights seeds equally. The posterior weights seeds by their evidence. With posterior weights: free 0.839705 (not 0.872743); descent-climb 0.8516 (not 0.8711).
2. SD-2. All four Run J README shoulder values differ from the engine values. Waypoints 0.167 against 0.1662. Free 0.374 against 0.3757. Descent-climb 0.339 against 0.34. Repro 0.427 against 0.4286.
3. SD-3. The free and descent-climb particle files are not on the Mac. The registry of 26 Oct listed core/run-j as 946 files; the Mac now has 596.
4. SD-4. The latest Davey reproduction (Inmarsat states, 4 x 7M) does not match the book. Shoulder 0.0781 against 0.270711. Median -37.9523 against -37.433.
5. SD-5. The Davey-model posterior is not fuel-feasible under internal-v1 (0.9117 dry before 00:10:59). The book has no fuel constraint.
6. SD-6. BTO-only check against Davey: shoulder 0.0723 against 0.1009. Median -37.6359 against -38.4409.
7. SD-7. The Run J summaries compare with the hand-copied Davey curve. The configuration now names the vector curve.
8. SD-8. engine/status.md still says a pooling defect is not fixed. All later summaries pool by stratum.
9. SD-9. results/core-model-stages.md: the fuel time base at 18:01:49 is wrong (registry defect core.D-fuel-audit-F9).
- Open: the waypoint family takes 0.99817 at equal family prior. Its evidence advantage falls from 8.02 to 5.242 nat when the radar is conditioned on.
- Open: the region north of 33 S is limited by Monte Carlo error (README prediction 5 failed).
- Open: 148 post-registry core files (late-turn, manoeuvre prior, 00:19 and 18:25 BFO treatments) are only in the artifact store. The internal-v1 fuel grid is only in the artifact store.

## 7. Next steps
1. Decide the convergence acceptance with posterior weights (no compute).
2. Find the free and descent-climb files, or record that only summaries remain.
3. Put the 30 Oct fuel-feasibility runs, the November analyses and a private copy of internal-v1 into the project archive.
4. Run the tests in core-earlier-choices.csv (9 choices to reopen or test).

Companion files: core-current-results.csv, core-data-inventory.csv, core-earlier-choices.csv, core-online-search-log.csv, core-bundle-manifest.csv, core-reproduce.md, core-superseded.csv, core-corrections.csv.
