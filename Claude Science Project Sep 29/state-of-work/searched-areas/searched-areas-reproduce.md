# Searched areas: how to reproduce the results (state at 24 Nov 2026)

## Environment
- Python 3.12 (repo `environment/README.md`: migration runtime Python 3.12.13; `tomllib` needs Python 3.11 or later).
- Packages (repo `environment/requirements-lock.txt`): numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, matplotlib 3.10.8. Also needed: contourpy and pillow (22 Nov scripts, build_fields.py), rasterio (build_fields.py reads the GA Phase 1 COG through /vsizip).
- Rust toolchain 1.98.0, profile minimal (`Claude Science Project Sep 29/engine/rust-toolchain.toml`), for the `mh370 evaluate` engine and `engine/hypotheses/seabed-search/lib.rs` (Cargo workspace `engine/Cargo.toml`, edition 2021).
- Data root: `~/Downloads/mh370-exchange` (override with environment variable MH370_EXCHANGE in searched_residual_maps.py).

## A. Current results (22-24 Nov 2026) - artifact-only code
Code (artifact store, session "Searched Areas Results Section Update", b4458a4e):
- `searched_residual_maps.py` (version f174b344-53dd-4eb2-9515-158ea68b41da) - detection models atsb, atsb_rho, fixed, variable, simple; summary table.
- `planning_v2.py` (778aa36f-76ca-4190-b5b4-d277a1c94e41) - best boxes and blocks; new-search detection PD = 0.9.
- `search_update_atsb.py` (3ce7f2b1-2ded-408c-b8ea-4dc163a965d8) and `search_update_nov22.py` (f1493521-21b8-447e-be95-bffffb4e904e) - tables and Journal of Navigation (JON) figures.
- `variants_nov24.py` (373b5d6c-82ea-4b20-aae1-05ba0756e564), `unsdens_blocks_variants_nov24.py` (5ccd0249-e956-4aa5-a1aa-e10bf6184bdd) - 24 Nov block and map variants (0.90 and 0.94).
- `jon_helper.py` (several artifact versions; e.g. 02b5b459-84fb-45e4-a350-be263f2aa7b4).

Inputs:
- `~/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz` (sha256 11c4753e3bc43356c77793917cdf9344998256c936fff500a67c652782cc7d39).
- `~/Downloads/mh370-exchange/searched-areas/spatial-fields-v2/fields.npz` (sha256 a26088a9c0b5c568e9f29e66236288b647287cffa50fb1c93e8b6016b5540cc5).
- Coverage rasters `phase2.cov`, `bluefin-2014.cov`, `ocean-infinity-2018.cov`, `ocean-infinity-2025.cov` (repo `engine/hypotheses/seabed-search/coverage/`).
- Not held under these names. Held equivalents: `node_lik.csv` = artifact drift35-node-log-likelihoods-finds-and-populated-australia-2026-11-22.csv (f995c73d-0972-47de-a6ee-76183c5017e4; tag d35, 140 nodes); `oi.geojson` = artifact oi_2025_26_inferred_searched_and_next_area.geojson (a14412d9-e6f7-449d-a02b-4da58e52eff6; same feature ids); `arc7.csv` = probably repo `Nov 8 EOF output/data/arc7-001929-sea-level.csv` (rename columns to lat, lon). Copy them into `<workdir>` under the expected names; identity is confirmed only by a re-run.

Commands (as written in the script headers):
```
python planning_v2.py <workdir> <outdir> analysis
python search_update_nov22.py <workdir> <outdir>      # or search_update_atsb.py, same usage
```
`<workdir>` holds the scripts above plus oi.geojson, arc7.csv, node_lik.csv and the four .cov files. Outputs: searched-residual-summary-atsb-2026-11-22.csv, next-search-planning-v2-atsb-2026-11-22.csv, unsearched-verification-atsb-2026-11-22.csv, search-evidence-likelihood-ratio-timing-only-vs-holland-2026-11-22.csv, residual and block maps. 24 Nov tables (four-blocks-2500-km2-find-probability-2026-11-24.csv, unsearched-probability-ceiling-by-panel-2026-11-24.csv) come from variants_nov24.py / unsdens_blocks_variants_nov24.py. Run time was not recorded.

## B. Repository results (run J, 18-20 Oct 2026) - superseded for the paper
Working directory: `Claude Science Project Sep 29/engine`. Every driver calls `base_guard.check()` (four-campaign base).
```
python hypotheses/seabed-search/base_guard.py
python hypotheses/seabed-search/sweep_run_j.py --src <exchange>/end-of-flight/run-j --out <exchange>/searched-areas/run-j
python hypotheses/seabed-search/score_run_j.py <eof stratum dir> <seed-N> --out <exchange out>/<stratum>/<seed-N>
python hypotheses/seabed-search/reduce_run_j.py <summaries dir> <core run-j dir> <out.json> [<both-burst summaries dir>]
python hypotheses/seabed-search/score_settled_run_j.py <settling stratum dir> --out <exchange out>/<stratum>
python hypotheses/seabed-search/reduce_settled_run_j.py <exchange run-j-settled dir> <settling run-j dir>
python hypotheses/seabed-search/spatial/build_fields.py --bathy ~/Downloads/mh370-ocean-data/ausseabed/mh370_phase1_150m.zip --out <dir>
python hypotheses/seabed-search/spatial/score_spatial_run_j.py <settling stratum dir> --fields <fields.npz>
python hypotheses/seabed-search/spatial/reduce_spatial_run_j.py <run-j-spatial dir> <settling run-j dir>
python hypotheses/seabed-search/supplement/score_supplement.py {arcgrid|reduced|strata|settled} <out>
python hypotheses/seabed-search/a1branch/score_a1branch.py {point|settled} <out dir>
python results/searched-areas-run-j/make_tables.py ; python results/searched-areas-run-j-settled/make_tables.py
```
Inputs: end-of-flight run J and settling run J on the Mac exchange; coverage rasters; frozen caches `ISO Sept 28 Status/inputs/search-coverage/phase2-*.npz`; spatial inputs `engine/hypotheses/seabed-search/spatial/inputs/` (SHA256.json). Outputs: Mac exchange `searched-areas/run-j*`, `spatial-fields-v2`; repo `results/searched-areas-run-j*/`, `results/searched-areas-spatial-detection/`.
Compact end-of-flight files are read through `pleiades/prepare/compact_eval.eval_input` (interim conversion, accepted 11 Oct, approved 18 Oct).

## C. Coverage layers (rebuild)
```
python hypotheses/seabed-search/prepare/build_coverage.py      # GA WFS, GA FeatureServer, GA 5 m zip (5.74 GB); OI 2018 outline from ISO Sept 28 Status/inputs/search-coverage/
python hypotheses/seabed-search/prepare/build_oi_2025_layer.py # band tracing from Sept 27 2026 backup .../combined_panel_versions/search_footprints.geojson
python hypotheses/seabed-search/prepare/build_per_sensor_layers.py
```
Check: fields-v2.json `check_union_reproduces_phase2_cov_max_abs` = 0.0; Phase 2 union 120,486.48 km2.

## Inputs and outputs, summary
- Inputs: GA coverage (official), MH370-CAPTION tracings and AIS (grade C), ATSB Figure 73 render, end-of-flight hand-off, settling samples (run J only), drift node likelihoods (22 Nov).
- Outputs: summary CSVs and maps (artifact store, 22-24 Nov); run J exchange columns and repo notes (superseded).
- Full file list with roles and hashes: searched-areas-bundle-manifest.csv.
