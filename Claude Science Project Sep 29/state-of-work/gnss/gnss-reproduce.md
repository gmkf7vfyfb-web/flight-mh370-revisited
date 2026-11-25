# GNSS module: how to reproduce the current results

Status date: 24 November 2026. This file describes what exists. No run was repeated for this record (no new physics or model runs).

## 1. Environment

- Python 3.11 in the conda environment `python` of this project (versions on 24 Nov 2026: numpy 2.4.6, pandas 2.3.3, scipy 1.17.1, matplotlib 3.11.2, pyarrow 26.0.0, hatanaka 2.8.1). The versions at run time (3-5 Nov 2026) were not recorded in the artifact metadata.
- Extra packages: `hatanaka` (Hatanaka-compressed RINEX decoding), `ncompress` (Unix .Z files). A vendored copy of hatanaka 2.8.1, ncompress 1.0.2, numpy 2.0.2 and scipy 1.13.1 sits in /Users/pete/Documents/mh370-gnss/python-libs (used by the external reconnaissance scripts).
- No Rust code. No remote compute.

## 2. Where the code is

The GNSS work has no script files in the repository (all 21 branches searched). The code exists only as executed notebook cells in the project database (table `execution_log`) and, for the map, as artifact `coco_v3.py` (version 605e5383-4fe2-431c-80f6-874fe34c1fea). `coco_v3.py` is a fragment: it calls `exec()` on code strings (`S4`, `S5`) and functions (`build`, `gcd_km`, `ring`) defined earlier in session f9ec58b3, so it does not run alone (suspected defect D6).

To recover a cell: in the `repl` tool, `host.query("SELECT source FROM execution_log WHERE id=?", params=[cell_id])` (sources longer than 2,000 characters must be read in pieces with `substr`).

| Output artifact | Version id | Session (frame) | Cell index | Cell id |
|---|---|---|---|---|
| runj-paths-over-gnss-map-coco.png | e841b72b-31a2-4c4a-afc8-20947412e18c | ad232692 | 34 | ff5cc201-4530-4242-adc1-1ddcd15489bf |
| runj-paths-over-gnss-map-coco.pdf | 59aaca01-d8f1-48d4-94e3-9c621b46c587 | ad232692 | 34 | ff5cc201-4530-4242-adc1-1ddcd15489bf |
| runj-cocos-passage-stats.csv | f84fce25-ada0-4b34-86f7-ac34b6a30e6f | ad232692 | 34 | ff5cc201-4530-4242-adc1-1ddcd15489bf |
| runj-paths-cocos-closeup.png | aaffe9e9-00fd-4390-9c61-bebca94e7b53 | ad232692 | 38 | 5889342c-607a-4878-bebe-e32e908849ae |
| runj-paths-cocos-closeup.pdf | b5b8fbe3-5c7f-4f88-af35-f5adfc2c4a05 | ad232692 | 38 | 5889342c-607a-4878-bebe-e32e908849ae |
| coco0660.14o | 2d5ec432-9ac8-40c1-b750-dc120f5bfd7a | ad232692 | 45 | 2be7ef32-376d-456f-860f-90cb21cb927a |
| coco0660_30s_parsed.parquet | 04036387-5e25-42f5-8db3-5a9b464ed8af | ad232692 | 46 | fab79013-e485-4b19-a86b-76d4e5ed982e |
| coco-occultation-satellite-summary.csv | 514c0974-fa47-47e7-a906-a2ba5bb12ecd | ad232692 | 62 | 1bb63d5d-0727-48d2-b94e-c78d8f3687a1 |
| coco-occultation-crossings-below-200kft.csv | 6fc01f59-5afa-414c-b809-181169e4e94a | ad232692 | 62 | 1bb63d5d-0727-48d2-b94e-c78d8f3687a1 |
| coco-tracking-validation.csv | 538c989f-579e-4c5f-b801-d974e9c6c5be | ad232692 | 62 | 1bb63d5d-0727-48d2-b94e-c78d8f3687a1 |
| coco-G18-1hz-2205-2215.csv | 0860810e-dd49-4a91-9cfc-7e0ee452ad61 | ad232692 | 62 | 1bb63d5d-0727-48d2-b94e-c78d8f3687a1 |
| coco-gnss-occultation-geometry.png | a2b1a5ad-2633-4582-9e7f-f44177189edb | ad232692 | 63 | 06305541-638e-4e8d-897f-42ec95582f20 |
| coco-gnss-occultation-geometry.pdf | 24de38b7-53ba-4e06-964d-b0e7d8d89752 | ad232692 | 63 | 06305541-638e-4e8d-897f-42ec95582f20 |
| ca-bundle-sopac.pem | 7a3f3d14-f0fb-4e70-8144-6526d7e6b9dd | ad232692 | 84 | 19f4ae32-655b-4a2f-b6bb-696cabdfcaa2 |
| runj-paths-nw-sumatra-gnss-stations.png | c75c5e48-a88f-47b8-a508-ba30fdeffd98 | ad232692 | 97 | 3124c589-ce48-4442-b7d3-75035b7f1265 |
| runj-paths-nw-sumatra-gnss-stations.pdf | 40b4217b-8f5e-4b7e-9b00-4f6601d625ef | ad232692 | 97 | 3124c589-ce48-4442-b7d3-75035b7f1265 |
| nw-sumatra-gnss-event-summary.csv | 992f5e8c-1618-4df2-b251-76af12c88063 | ad232692 | 116 | f8c19cae-7a88-4028-adc3-2a125efd6edb |
| nw-sumatra-archived-file-properties.csv | bc624ae3-4635-4954-b04e-2ba9c59e4473 | ad232692 | 116 | f8c19cae-7a88-4028-adc3-2a125efd6edb |
| nw-sumatra-station-visibility.csv | f791f0b1-6aa9-490e-b3c9-93cf25193d72 | ad232692 | 116 | f8c19cae-7a88-4028-adc3-2a125efd6edb |
| nw-sumatra-gnss-events-all.csv | b34eb425-03d4-4598-b96a-2367058cf570 | ad232692 | 116 | f8c19cae-7a88-4028-adc3-2a125efd6edb |
| gnss-turn-occultation-proposal.md | e1dce983-11c1-43a4-afca-884e8d10848d | ad232692 | 123 | 615cb552-78ae-494d-b400-6f31fdfebbaf |
| nw-sumatra-gnss-event-geometry.png | e6e2bf32-88c4-4455-8953-1ae440b4eddc | ad232692 | 124 | 45a1af03-865c-4240-932a-553722453e60 |
| nw-sumatra-gnss-event-geometry.pdf | 452db55f-ee4e-425d-bc3f-895e037bc73a | ad232692 | 124 | 45a1af03-865c-4240-932a-553722453e60 |
| cbay-umlh-overlap.csv | 1c0283b8-c000-4c19-b779-49d4fc9836e5 | ad232692 | 125 | 9dd28c90-cda6-4719-b241-d28190210a19 |
| known_flight_track_observations.csv | 358e2ee7-9450-44e2-abdf-d5d5accefafb | ad232692 | 131 | dbb2b01e-418d-477f-bf00-5db17c9ad308 |
| control-known-track-crossings.csv | 01dc5a95-0cfa-430a-b3e6-8362581c7967 | ad232692 | 136 | 8d605592-0875-49e4-9a45-3bd8e21c1f7e |
| control-radar-track-malaysia-rays.csv | 535501e2-99ce-42f6-adad-8345809924e5 | ad232692 | 136 | 8d605592-0875-49e4-9a45-3bd8e21c1f7e |
| hk-mh371-ray-crossings.csv | 40516dd1-1e7d-4c32-979a-2fd3d9d7fa58 | ad232692 | 148 | c5a59036-aa4b-420e-969f-f69edb84551f |
| hk-mh371-control-signals.png | 337ae959-2263-4281-8b81-8db08bdad27d | ad232692 | 149 | 9221d820-e68a-4ee3-a0da-d6e1702fd451 |
| hk-mh371-control-signals.pdf | 427f48d5-9cde-4437-8895-4566ef7cd6bf | ad232692 | 149 | 9221d820-e68a-4ee3-a0da-d6e1702fd451 |
| hk-mh371-control-signal-tests.csv | ad8738e4-465b-49c5-b697-6bad97e9135b | ad232692 | 149 | 9221d820-e68a-4ee3-a0da-d6e1702fd451 |
| gnss-coincidence-rates-by-band.csv | e01b9323-4da8-4e36-9d0c-11f3be72f6b0 | ad232692 | 157 | 25cd5e08-b182-4cdc-af6f-a7efa467a2eb |
| gnss-coincidence-expected-per-pass.csv | ac536b06-5530-43c6-a50a-32f60d6a5c0d | ad232692 | 157 | 25cd5e08-b182-4cdc-af6f-a7efa467a2eb |
| gnss-coincidence-durations.csv | 2c164bdd-68bd-4289-ad15-45d4d97ca772 | ad232692 | 157 | 25cd5e08-b182-4cdc-af6f-a7efa467a2eb |
| gnss-coincidence-capture-by-sampling.csv | c6370112-2fc5-4aa2-925a-ab2d8d96babe | ad232692 | 157 | 25cd5e08-b182-4cdc-af6f-a7efa467a2eb |
| gnss-coincidence-rate-duration.png | 1440b65f-4d9b-437b-bf4a-d049f9def965 | ad232692 | 161 | 1a4f7fad-b983-4ef2-83c1-b4dd2f783a81 |
| gnss-coincidence-rate-duration.pdf | 518aab6a-2472-496a-bf2c-0662695858a8 | ad232692 | 161 | 1a4f7fad-b983-4ef2-83c1-b4dd2f783a81 |
| fig-hydrophones-debris-coco-path-lines-pub.png | 7dded9aa-3a2e-4ac8-a4a7-482e8ba8b4e8 | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| fig-hydrophones-debris-coco-path-lines-work.png | c767493e-46f7-4dad-a777-49b6c9305b89 | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| fig-hydrophones-debris-coco-path-lines-pub-files.zip | a1caa8bb-3052-408d-8dd8-30bd7e07dad4 | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| fig-hydrophones-debris-coco-path-closeup-pub.png | 492dbc77-5e00-4f10-8b24-1679f85cf686 | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| fig-hydrophones-debris-coco-path-closeup-work.png | a929f2a2-996a-4b3d-9aa8-a10a08ead12e | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| fig-hydrophones-debris-coco-path-closeup-pub-files.zip | 09c9fae2-a2b2-4347-b26a-83dba9726bd6 | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| coco-closest-approach-by-family.csv | b8afd4b1-6890-44b5-841a-e126ef18fc9d | f9ec58b3 | 467 | 6ec61036-5710-43df-a743-0861cd102e2c |
| coco_v3.py | 605e5383-4fe2-431c-80f6-874fe34c1fea | f9ec58b3 | 497 | 270582d3-c272-4754-8f18-a5e650babc52 |
| fig-hydrophones-debris-coco-path-corridor-pub.png | 94a2475b-aed7-42aa-ad9e-81f2ff1e6c2e | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| fig-hydrophones-debris-coco-path-corridor-work.png | b5370e57-10cb-435d-a1eb-933dd3cd8aac | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| fig-hydrophones-debris-coco-path-corridor-pub-files.zip | 6b3ab735-8c70-4459-a673-1d67124940f6 | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| fig-hydrophones-debris-gnss3-path-corridor-pub.png | e937bcc8-166d-4555-a685-e9e9ca900d84 | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| fig-hydrophones-debris-gnss3-path-corridor-work.png | 1548c243-657c-4ff6-ad2c-2b128135659d | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| fig-hydrophones-debris-gnss3-path-corridor-pub-files.zip | 920ca4ba-095b-42d2-ad45-16b11565a2d2 | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |
| gnss-stations-closest-approach.csv | ac972b1b-6d78-47f5-9e89-edf9dea06e6a | f9ec58b3 | 498 | d1269ac3-b841-4d7e-b132-535b6da0473a |

Sessions: ad232692 = "Run J Posterior Track Overlay" (3-5 Nov 2026); f9ec58b3 = "Results Section Graphics Support" (map figures, 3-4 Nov 2026); 3e96dcaa = "Find GNSS Hydroacoustic Map Images" (19-20 Nov 2026; maps that add WSPR and seismograph layers to the GNSS map).

## 3. Steps (session ad232692 order)

1. Load Run J paths: `routes.npy` (lat/lon every 600 s from 18:01:49 UTC), `trace.npy` (40 s, 18:22-18:42:40 UTC) and `handoff-m2241/handoff.npy` from /Users/pete/Downloads/mh370-exchange/core/run-j/run-j-waypoints (24 seeds) and run-j-repro-radar (16 seeds). About cells 20-26.
2. COCO passage statistics and overlay maps: about cells 31-38 → runj-cocos-passage-stats.csv, runj-paths-over-gnss-map-coco, runj-paths-cocos-closeup.
3. Downloads (cells 47-54): COCO 1 Hz quarter-hour files from the GA API (signed URLs expire after 1 h), ESA final SP3 for day 066, Cocos sounding 96996 from the University of Wyoming `wsgi/sounding` endpoint. Decode with `hatanaka.decompress`.
4. COCO crossings and ray trace (cells 55-63): satellite positions every second, crossing of the satellite-ray vertical plane by each path, ray height from a 4th-order Runge-Kutta trace through the radiosonde refractivity → coco-occultation-* tables and figure. Run time reported in session: about 2 minutes for the ray table.
5. North-west Sumatra (cells 84-125): SOPAC SuGAr files (CA bundle artifact 7a3f3d14 needed for TLS), Penang sounding 48601 12 UTC, 41 stations, events = |ray height − aircraft height| ≤ Fresnel radius + 10 m → nw-sumatra-* tables, figure and proposal; overlap table (cell 125). Run time reported: about 2 hours on the Mac.
6. Control search (cells 131-136): known-flight track (repo file, blob 0dbf04a1f357), CDDIS 1 Hz listings, radar leg → control-* tables.
7. Hong Kong control (cells 138-149): SatRef 1 Hz hour-e files, King's Park sounding 45004 00 UTC 7 Mar → hk-mh371-* tables and figure.
8. Coincidence Monte Carlo (cells 155-161): 3.6 million 60 s segments at COCO, UMLH, HKKT → gnss-coincidence-* tables and figure.
9. Maps for the paper (session f9ec58b3, cells 467-498): corridor maps with COCO, CBAY and UMLH rings; table gnss-stations-closest-approach.csv.

## 4. Inputs and outputs

Inputs (all held): see gnss-data-inventory.csv rows marked 'in use'. Main ones: /Users/pete/Downloads/mh370-exchange/gnss/{coco-occultation,north-sumatra,hong-kong}/, /Users/pete/Documents/mh370-gnss/ (reconnaissance and external control screen), Run J folders above.
Outputs: the artifacts listed in the table in section 2. The external reconnaissance and control-screen outputs in /Users/pete/Documents/mh370-gnss were produced outside this project's sessions (no producing session found); their scripts (build_inventory.py, verify.py, check_archives.py, control-study/geometry.py, refine.py, regional.py, validate_orbits.py, multi_flight.py) are held there.

## 5. Re-run cost (estimates, not run)

- COCO chain: about 10 minutes including downloads.
- Turn-region chain: about 2 hours on the Mac (session report).
- Hong Kong control: about 15 minutes.
- Coincidence Monte Carlo: run time not recorded.
