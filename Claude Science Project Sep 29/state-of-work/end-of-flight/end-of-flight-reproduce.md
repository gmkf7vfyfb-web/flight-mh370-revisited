# End of flight: how to reproduce the current results (state of work, 24 Nov 2026)

## 1. Environment
- Python 3.11.16 with numpy 2.4.6, scipy 1.17.1, pandas 2.3.3, matplotlib 3.11.2, numba 0.68.0, pillow. These are the versions of the interpreter named in `run1_final.sh` (`/Users/pete/.claude-science/conda/envs/python/bin/python`), read on 24 Nov 2026.
- Rust toolchain 1.98.0 (`engine/rust-toolchain.toml`). It is needed only to regenerate the Run J rows that the final run re-uses (piloted and planned-descent trajectories). The final run does not call Rust.
- Hardware used: Mac, 64 GB, 18 cores. `final_queue.py` runs at most 2 seed processes at once and starts a new one only when free memory is at least 40 %.

## 2. Inputs (all read-only)
| Input | Where | Note |
|---|---|---|
| Run J core hand-offs at 00:10:59 (and 22:41 for waypoints) | Mac `mh370-exchange/core/run-j/run-j-repro-radar/bto-bfo/` (7.38 GB), `core/run-j/run-j-waypoints/bto-bfo/` (49.34 GB) | large-file reference |
| Run J end-of-flight rows (Davey model + fuel) | Mac `mh370-exchange/end-of-flight/run-j/run-j-repro-radar/` (24.7 GB) | read by `a1gen_compact_final.py` |
| Run J joined V2 rows (waypoints, J0011 and J2241 arms) | Mac `mh370-exchange/end-of-flight/run-j-joined-v2/` | **ABSENT from the Mac on 24 Nov 2026** (registry 26 Oct: 319 files, 80.18 GB). The waypoint run cannot be repeated until this folder is restored. |
| 00:19 observations | repo `engine/data/variants/satcom-observations-bfo432.csv` (rows m0019a, m0019b) | read by `a1gen_final.py` line 213 |
| Boeing 777 simulator traces | repo `ISO Sept 28 Status/inputs/end-of-flight/2018-08-19-eof-sims.zip` (sha256 e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db) | read by `eof_fast_lib.py` line 11 |
| Boeing runs table | artifact 23f70536 = repo `Nov 8 EOF output/descent-0019/data-and-code/boeing-end-of-flight-runs-table.csv` | `a1gen_final.py` line 32 reads the artifact-store path; point it at the repo copy |
| Case data | artifact 76db848a `prior-airliner-dives-all-cases.csv` | not in the repo |
| Specification | `eof-final-spec.json` (Mac) = repo `results/end-of-flight/eof-publication-run-2026-11-07/eof-spec.json` | the artifact copy 0a1e7103 is an earlier 10,306-byte version |

## 3. Final run of 7 Nov 2026 (code on the Mac and in the repo bundle `results/end-of-flight/eof-publication-run-2026-11-07/eof-code-2026-11-07.tar.gz`)
The code is not in the engine tree. It hard-codes `/Users/pete/Downloads/mh370-exchange/...` paths. To run it elsewhere, edit `W`, `E` and `FINAL` at the top of each script.
```
cd /Users/pete/Downloads/mh370-exchange/end-of-flight/final-2026-11-07
python case_prior.py                    # case-prior.json and Test A (pre-registered)
python test_b_kernel_boeing.py          # prereg/test-b-kernel-vs-boeing.csv (Test B)
OUT=<workspace>/out python final_queue.py   # 16 Davey + fuel seeds (run1_final.sh df N) then 24 waypoint seeds (run1_final.sh wp N)
python pool_final.py <workspace>/out <workspace>/results   # treatments, variants, pooled draws, hand-offs
python report_final.py                  # eof-final-run-report.md
python figures_final.py <results> <figs>; python figures_maps.py; python figures_paper.py
```
- `run1_final.sh df N` runs `a1gen_compact_final.py`, which runs `a1gen_final.py` with `A1GEN_ONLY_FE=1`. `run1_final.sh wp N` runs `a1gen_final.py` directly. Both set `A1GEN_SPREAD=v2 A1GEN_K=1.5 A1GEN_ST_BOUNDS=0.5,2.5` and 4 threads.
- `a1gen_final.py` is a generated file (`make_final.py` patches `a1gen_d5.py`). Use the saved `a1gen_final.py`; do not regenerate it.
- Run time: not recorded in the files. The queue log in `out/` holds the start and end times of each seed.
- Outputs: `results/eof-final-treatments.csv`, `eof-final-variants.csv`, `eof-final-handoff-df.npz` (sha256 11c4753e3bc43356c77793917cdf9344998256c936fff500a67c652782cc7d39), `eof-final-handoff-wp.npz` (sha256 c7db0bbf68c0b2ad1872c402dfe0c155b0ab93cc04b0ed21bebe2f027d089acb), `pooled-draws-*.npy`, `out/*.npz` (per-seed components; needed for variants).

## 4. Paper tables and figures of 9 Nov 2026 (self-contained; no Mac paths)
```
cd "Claude Science Project Sep 29/Nov 8 EOF output"
pip install numpy scipy pandas matplotlib pillow
python code/make_figures.py        # eofn-01..12 and results/eof-results-metrics-davey-fuel.csv (about 25 s)
python code/make_tables.py         # results/eof-results-summary-table.csv
python descent-0019/data-and-code/descent0019_charts.py descent-0019/data-and-code <out>   # seven 00:19 descent-rate charts (about 50 s)
```
Inputs: `data/` (hand-offs, sidecars, coverage grid, arcs, treatment tables). Outputs: `figures/`, `descent-0019/figures/`, `results/`.

## 5. Checks made by this audit (24 Nov 2026, no model runs)
- The Mac hand-off `eof-final-handoff-df.npz` has git blob 8172581f1377, the same as the repo file `Nov 8 EOF output/data/eof-handoff-davey-fuel.npz`; its sha256 equals the `handoff_sha256` in the settling sidecar json.
- Weighted medians of impact latitude and shares within 25 NM, recomputed from the hand-off weights, agree with `eof-treatments.csv` within 0.006 deg and 0.002 (rows "Recheck from hand-off" in `end-of-flight-current-results.csv`).
- Hand-off integrity: 0 rows that do not reach the sea, 0 latitudes out of range, 0 negative descent-positive flight-path angles.
- 258 of 258 files listed in the Mac `SHA256SUMS` files under `end-of-flight/` match their computed sha256.

## 6. Inputs and outputs, short list
- Inputs: section 2.
- Outputs (current): `results/end-of-flight/eof-publication-run-2026-11-07/*`, `Nov 8 EOF output/*`, Mac `final-2026-11-07/results/*`.

## 7. Later figures of 20-21 Nov 2026 (artifact store only): NOT reproducible from the held code
- Session c6a0f6f9 built descent-rate, impact PDF and energy figures from the same hand-off files. Its scripts and plotted-number tables are artifacts, not repo files. The bundle manifest lists each one with its version id.
- The scripts are kernel cells saved one by one. They are not standalone programs, and no script order or command line was saved.
- `energy_figures_build.py` (artifact 83b37eeb, latest version 8ec94895) uses 15 names that it does not define: ARC_LAT, ARC_LON, E, KE, LAT, LON, MM, SA_LS, SA_SEGS, SUM, W, XLIM, YLIM, clean_mask, setup_map. `three_panel_build_v4.py` (version 4a16a1fd) uses 13 such names: ARC_LAT, ARC_LON, MM, W, XLIM, XMAX_A, YLIM, YMAX_A, draw_bands, draw_chart3, draw_searched, keys3, setup_map.
- Some are defined in other saved cells (checked by this audit with a regex search for the definitions in all 32 saved scripts): MM, W, XLIM, clean_mask, setup_map and draw_searched in `eofmapfigs.py` (version 3c1aeffe); draw_bands, draw_chart3, keys3, XMAX_A and YMAX_A in `three_panel_build_v3.py` (version 54b8b67e).
- No saved script defines ARC_LAT, ARC_LON, E, KE, LAT, LON, SA_LS, SA_SEGS, SUM or YLIM (10 names). The header of `energy_figures_build.py` (line 4) says that it expects KE, LON, LAT and SUM from the kernel. These names were built in kernel cells that were not saved.
- Proposed test: write one standalone script that loads `Nov 8 EOF output/data/eof-handoff-*.npz`, the arcs and the coverage grid, and defines the missing names. Then check it against `impact-energy-summary-by-treatment.csv` and `cumulative-and-map-numbers-by-treatment.csv`. Estimated cost: 1-2 h, no model run.
- The region areas of these figures use their own grid. They differ from `results/eof-results-metrics-davey-fuel.csv` (README open problem 12).
