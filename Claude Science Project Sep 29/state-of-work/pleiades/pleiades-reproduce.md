# Pléiades module: how to reproduce the current results

## Environment
- Rust toolchain 1.98.0 (`Claude Science Project Sep 29/engine/rust-toolchain.toml`), crate `mh370-hypotheses` (workspace `engine/hypotheses/Cargo.toml`), shared ocean crate `mh370-ocean`.
- Python 3 with numpy, pandas, scipy, matplotlib (imports counted in `engine/hypotheses/pleiades/prepare/*.py`: numpy 43, pandas 25, scipy 7, matplotlib 3 files). The scripts record no version pins.
- Code: `claude-science-sep29:Claude Science Project Sep 29/engine/hypotheses/pleiades/` (60 files). Do not use the `hypothesis/pleiades` branch copy (48 files; 12 run J scripts missing; older `build_columns.py`).
- Machine: Mac, 64 GB. Run J scoring used 2-4 worker processes (run notes).

## Inputs (all must be present)
- `engine/hypotheses/pleiades/data/ga-rec2017-13-objects.csv`, `targets-3km.csv`, `cosmo-contacts.csv`, `acquisition-times.csv` (repo).
- Forcing on the Mac (sha256 checked 24 Nov against `results/ocean-data-manifest.md`):
  - `~/Downloads/mh370-ocean-data/glorys12/glorys12v1_uo_vo_surface_15-120E_50-0S_20140307-20140430.nc` (a1b91221...) and derived `.f32` (466ffb32...);
  - `~/Downloads/mh370-ocean-data/globcurrent/globcurrent_my_p1d_uo_vo_err_0m_20140307-20170131.nc` (4aa9366d...);
  - `~/Downloads/mh370-ocean-data/era5/era5_u10_v10_3h_15-120E_50-0S_20140307-20141231.f32` (1e5fd870...).
- Transport-error values: `run.toml` / `run-wide.toml` (from `results/ocean-transport-error-gdp-replay.json`).
- Impacts: `~/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{df,wp}.npz` (current upstream, UNCHECKED).

## Step 1: release tables (old 85-103 E box held as artifacts; wide box must be regenerated)
```
cd "Claude Science Project Sep 29/engine"
PLEIADES_CURRENT=<glorys12|globcurrent-p1d> PLEIADES_EXPORT_TAG=<tag> \
  cargo test --release -p mh370-hypotheses -- --ignored pleiades_export
```
Output: `engine/runs/pleiades/wide/release-grid*.f32/.toml` (gitignored). Held: artifact 19364d56-400d-4fcf-bd58-323c494b39e1 `release-grid.f32` (old box; sha256 a2f501f2..., which differs from af04a2d7... in data-manifest.md) and artifact 7a31b36c-a8c5-4cc0-88c9-d43f1c5654e9 `release-grid-globcurrent-p1d.f32` (old box). The wide-box tables and their hashes were not found.

## Step 2: likelihood surfaces
- The hook exports `likelihood-surface` and `cosmo-surface` (`lib.rs`, grid box 78-115 E, 45-5 S, 0.05 deg via `PLEIADES_SURFACE_BOX`).
- `python prepare/rho_surface.py <surface dir> <out dir> 0 0.25 0.5` writes the joint surfaces; the product-relative GlobCurrent versions (`-gcrel`) follow the toml note (windage offset 0.60 / 0.675 / 0.75 % U10).
- Check: 16 files against `~/Downloads/mh370-exchange/pleiades/run-j/SHA256SUMS` (all 16 matched on 24 Nov). If the hashes match, steps 1-2 can be skipped: the held surfaces are the current product.

## Step 3: conditional on the current end of flight (artifact script, not yet committed)
Save artifact ba601e7c-92c8-4408-b33d-957898b69266 (Python script: Pleiades conditional on the final end-of-flight core) to the workspace as `pleiades_conditional_final_core.py`, then run:
```
python pleiades_conditional_final_core.py <nodes.npz> <out_dir>
```
The script reads `~/Downloads/mh370-exchange/pleiades/next-run-d-he/surfaces` (identical to run-j/surfaces) and `~/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{df,wp}.npz`. Outputs: the two check CSVs whose saved versions are artifact 3141900e-08a8-448a-ab31-bc9f27c1e7e3 (Pleiades conditional on the final end-of-flight core) and artifact ca930c24-3469-4479-ac35-227ba9eab6ec (Pleiades and drift on the final end-of-flight core). `<nodes.npz>` comes from the drift thread's node-table script (artifact only; its filename contains a restricted word) (not in the repo).

## Superseded run J chain (provenance only)
```
python prepare/score_runj.py drive WORKDIR EXCHANGE_OUT NPROC
python prepare/aggregate_runj.py WORKDIR OUT_DIR
python prepare/score_runj_joined.py K WORKDIR EXCHANGE_OUT        # K = 1..23
python prepare/aggregate_runj_joined.py WORKDIR OUT_JSON
python prepare/runj_tables.py pleiades-runj-table.json pleiades-runj-joined-v2.json OUT_MD
python prepare/score_supplement.py drive WORKDIR NPROC ; python prepare/aggregate_supplement.py WORKDIR OUT_JSON
python prepare/score_runj_a1branch.py drive WORKDIR EXCHANGE_OUT NPROC ; python prepare/aggregate_runj_a1branch.py WORKDIR OUT_JSON
python results/pleiades/finds-test/reduce_seed.py K seed-K.npz ; python results/pleiades/finds-test/aggregate.py REPO EXCHANGE out.csv out-summary.json
```
Outputs: `results/pleiades/run-j/pleiades-runj-table.json`, `pleiades-runj-joined-v2.json`, `run-j-supplement/pleiades-supplement-underH.json`, `run-j-a1branch/pleiades-a1branch-stratified.json`, `finds-test/finds-test-runj.csv`. The four JSON files in the repo equal the Mac exchange copies (sha256 checked 24 Nov).

## Two-epoch test (current, negative)
`python prepare/d5_real.py <module dir> <cosmo-tracks.csv> <outdir>`; tests `prepare/test_twoepoch.py`. Needs `cosmo-tracks.csv`: held as artifact 644f142e-50f3-4d16-adea-7b23cedca68e (sha256 cced4a95..., equal to data-manifest.md:88); or regenerate in step 1. Output in repo: `results/pleiades/rerun-measured/d5-two-epoch-measured-spread.csv`.

## Tests to keep passing
`cargo test --offline -p mh370-hypotheses` (transport ports, normalisation of p(y|s), seed independence, enumeration counts, injection-recovery: brief section 5). Not run in this audit (no compute runs allowed).
