# Ocean drift: how to reproduce the current results (24 Nov 2026)

Status of this recipe: assembled from files; not re-run in this session (no compute run longer than 10 minutes was allowed). Where a step depends on files that are not in the repository, the step says so.

## 1. Environment
- Rust: toolchain 1.98.0, profile minimal (`engine/rust-toolchain.toml`, branch `claude-science-sep29`). Workspace members include `crates/ocean` and `hypotheses` (`engine/Cargo.toml`).
- Drift crate source: `engine/hypotheses/debris-drift/` exists only on branch `hypothesis/debris-drift` (head 8d8e99a03afc, 10 Nov 2026) and, older, on `hypothesis/debris-drift-smoke-wide`. It is not on the working branch.
- Final-run binary: `~/mh370/drift/coef/bin-final` on deskstar (sha256 starts bce5c0ca, from `ocean-drift-final-run-status-2026-11-11.md` s.2). It was built from `coef/engine` plus one option (`always_transport`). That option is not in any branch of the repository (checked by text search of the full extract). The committed source therefore cannot rebuild the final binary. Recover `coef/engine` and `coef/lib-before-final.rs` from deskstar and commit them first.
- Scorer binary: `~/mh370/drift/coef/bin-rescore` on deskstar (module recovery code in rescore mode).
- Python 3 with numpy, pandas, scipy (cKDTree); stdlib `tomllib` (Python 3.11 or later). Exact package versions on deskstar were not recorded in the files read.
- Machine: deskstar, 94 threads; one transport leg peaks at 14.5-15.0 GB (GlobCurrent) and about 25 GB projected (GLORYS12V1); one `bin-rescore` job peaks at 2.3 GB; full numpy scoring peaks at 5.5 GB.

## 2. Inputs
| Input | Where |
|---|---|
| Final-run leg configurations (40 TOML files) | artifact 377e0467-6fb0-486f-8810-3935c0f4a04b (`final-run-configs-2026-11-11.tgz`); deskstar `~/mh370/drift/coef/final/*.toml` |
| Chain and leg checker | artifacts bae06a64 (`chain_final.sh`), ec8caa75 (`checkleg.py`) |
| Release points (140) | artifact 4d12c8f3 (`release-points-final-run-140.csv`) |
| Forcing manifests `*_to2017.series.json` (GlobCurrent 0 m, GLORYS12V1 0.494 m, ERA5 10 m) | deskstar `~/.claude-science-scratch/ocean/...` only; raw NetCDF on Mac `~/Downloads/mh370-ocean-data/{globcurrent,glorys12,era5}/` |
| Coastline | GSHHG `gshhs_f.b` (Mac `~/Downloads/mh370-ocean-data/gshhg/`; deskstar copy in config) |
| Item table (21 items, 15 Nov) | repo `claude-science-sep29:Claude Science Project Sep 29/results/drift/final-run-scoring-2026-11-15/tables/items-21.csv` |
| Item table (39 items, 20 Nov) | artifact 6628f864 (`items-39.csv`) |
| Satellite and flight samples | Mac `~/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz` |
| Rescore segment definitions (R3, 25 segments) | deskstar `~/mh370/drift/coef/rescore/cfg-run3/` and `rescore/cfg/R3-allcoasts-4periods-meta.json` (not in repo) |

## 3. Commands
1. Transport (about 53 h for 40 legs at 80 min each; do not repeat unless needed):
   `setsid nohup bash ~/mh370/drift/coef/final/chain_final.sh > ~/mh370/drift/coef/runs/final-chain.out 2>&1 < /dev/null &`
   Outputs: `~/mh370/drift/coef/runs/final-<model>-<n>/` (`arrivals.bin`, `coefficients.jsonl`, `coefficients-meta.json`, `nodes.csv`, `responses.json`, `LEG-OK`).
2. Validation gates (scripts in repo `results/drift/final-run-scoring-2026-11-15/scripts/`):
   `python3 make_final_rescore_cfg.py ...`, `python3 run_validation_all.py`, `python3 compare_coefficients.py`, `python3 validate_python_scorer.py`.
   Outputs: `tables/gate1-*.csv`, `gate2-*.csv`, `gate3-*.csv`.
3. Score-mode coefficients for each delay and bandwidth setting:
   `python3 run_score_all.py [d20,d60,d10,d40,d20bw]` (calls `make_final_score_cfg.py <leg> <delay_days> <bandwidths> <out_dir>` and `bin-rescore rescore_entry --ignored --nocapture` with `DRIFT_RESCORE=<cfg>`; 48-110 s per leg; about 0.4 GB per setting).
4. Node likelihoods (20-item case set, 15 Nov): `python3 final_score.py ...` (NDRAW = 1024, seed 11; line 16). Output: `tables/final-score-node-likelihoods.csv`.
5. Latitude profile: `python3 final_profile.py <score csv list> <out dir>`. Outputs: `tables/final-score-latitude-profile.csv`, `final-score-latitude-summary.csv`.
6. 39-, 35-, 26-item and Australian cases (20-21 Nov): artifacts 7a912a9b (`make_all_score_cfg.py`), 22db1844 (`final_score_all.py`), c65c2f69 (`run_all39.py`), 36cd807a (`final_score_au.py`), 17893592 (`loo_score.py`), 350eaa43 (`single_item_score.py`), ae9a3683 (`tension_arc10nm_nov21.py`). These scripts are not in the repository. Outputs: artifacts 4ac98709, d5ec97fb, 9143c52d, a6560243, 45759861, c4592735, 69aef770, c856e7a3, 78a86c00, 21af7da1, caff5279, 66d2219e, 5bf83b6d.
7. Debris spread figure: artifact 29627242 (`drift_debris_spread_strip_nov21.py`); the 21 Nov reduced run (313 particles per class and sample) was run on deskstar; cell counts in artifacts f7092e21 and 4aa07fc7. An earlier version of the script was found incomplete by a reviewer (thread "Ocean Drift Results Summary and Graphics"); use version 29627242.

## 4. Outputs that define the current result
- `results/drift/final-run-scoring-2026-11-15/tables/*` (repo).
- Artifacts listed in step 6 (artifact store only).
- `ocean-drift-current-results.csv` gives each number with its file.

## 5. Known gaps for reproduction
- Final binary source not committed (section 1).
- Converted 2017 forcing grids and the final arrivals (about 36 GB) exist only on deskstar.
- Rescore segment configuration R3 is only on deskstar.
- Python package versions are not recorded.
