# Composer — how to reproduce the current results (24 Nov 2026)

No command below was run for this record (contract: no new model runs; the inputs total about 1 GB of outcome tables plus about 200 GB of upstream module data). Costs are estimates from the notes.

## Environment
- Python: the composer notes do not record the interpreter or package versions. The nearest recorded lock is `environment/requirements-lock.txt` on branch `claude-science-sep29` (Python 3.12.13; numpy 2.3.5, pandas 2.2.3, scipy 1.17.0, matplotlib 3.10.8). Imports used by the composer scripts: numpy, pandas, scipy.stats (chi2, kendalltau), matplotlib. Own choice: treat this lock as the reference environment and record a new lock at the next run.
- Rust (crate `engine/crates/compose`, package `mh370-compose`): toolchain channel 1.98.0 (`engine/rust-toolchain.toml`), edition 2021. The crate is not used by views v3.x; pass 1 used it (`examples/pass1.rs`).
- Paths are hard-coded to the Mac: `views3_common.py` line 22 sets `X = /Users/pete/Downloads/mh370-exchange`. Run on the Mac, or edit a copy.

## Inputs (read-only)
- `~/Downloads/mh370-exchange/composer/run-j-views-v3/work/*.npz` (8 outcome tables, 990,563,971 bytes, built by `build_outcomes_v3.py` / `build_outcomes_v32.py`).
- Upstream folders read by the build scripts: `settling/run-j`, `settling/run-j-a1branch`, `settling/run-j-supplement` (incl. `a1-stratified/eof-convention-weights.json`), `end-of-flight/run-j*`, `pleiades/run-j`, `pleiades/run-j-a1branch`, `searched-areas/run-j-spatial`, `searched-areas/spatial-fields/fields.npz` (superseded on 20 Oct 2026 by `spatial-fields-v2/`; a re-run should read `spatial-fields-v2/` and `run-j-spatial-v2/`), `searched-areas/run-j-a1branch`, `searched-areas/run-j-supplement`, `debris-drift/arclat-north-2026-10-20`, `debris-drift/arclat-ruled-australia-2026-10-21`.
- Code dependencies outside the folder: `results/composer-views-run-j/views_common.py` (imported by `views3_common.py` line 20–21); `engine/hypotheses/seabed-search/spatial/score_spatial_run_j.py` (imported by `build_outcomes_v32.py` line 20–23).

## Commands (from `Claude Science Project Sep 29/results/composer-views-v3-run-j/`)
1. Outcome tables (only if `work/` must be rebuilt): `python build_outcomes_v32.py` (reads the upstream folders; writes `work/supp-ruleB.npz`, `work/supp-a1strat.npz`); v3 tables by `python build_outcomes_v3.py`.
2. Views v3.2 products: `V32=1 DEXT=1 python compose_v3.py OUTDIR 400` (400 seed-bootstrap draws). Outputs: `products-v3.csv`, `sensitivity-v3.csv`, `influence-v3.csv`, `pleiades-odds-v3.csv`, `compare-v2-v3.csv`, `note-tables-v3.md`, maps and pdf npz in OUTDIR. Reference outputs: `v3.2/` (repo) and `composer/run-j-views-v3.2/` (Mac).
3. Figures: `python v3.2/figures_v3.2_render.py` (reads OUTDIR products and maps).
4. Australian variant: `python australia_v32.py` (writes `v3.2-australia/headline-australia-v3.2.csv`, `.md`, `maps-australia-v3.2.npz`).
5. Evidence ledger: from `results/evidence-ledger-v32-2026-11-03/`: `python ledger_v32.py OUTDIR 400` (sets V32=1 DEXT=1 itself; runs compose_v3.py up to its main loop). Outputs: `ledger-subsets-v32.csv`, `ledger-shapley-v32.csv`, `ledger-tension-v32.csv`, `ledger-pairs-v32.csv`, `ledger-arc-masses-v32.npz`, `ledger-meta-v32.json`. Then `python next-steps/next_steps.py` (step 2 reads `next-steps/inputs/calib-cases-hist.tgz`, held in the repo; binary, 1,660,114 bytes). Teaching example: `python demo/ledger_demo.py`.
6. Decision table v2 (pipeline test): `python results/decision-2026-27-prelim-v2/make_prelim_v2.py` (needs the private v3.2 re-run with extra maps; patch is in that folder).
7. Crate tests: from `engine/`: `cargo test -p mh370-compose` (nine tests in `src/tests.rs`). Not run here.

## Checks to apply after a re-run
- `products-v3.csv` D0 DS median -35.78741, 90 % area 435432 km² (CMP-001, CMP-002).
- Ledger Shapley values sum to the total bits in every set (checked here on the stored file: maximum difference 4.4e-16).
- Ledger core, core + drift, core + search and all-evidence medians and 90 % areas equal the composer products (checked here: exact for D1–D5; D0 all evidence differs by −0.18 % in area).

## Estimated cost
- Steps 2–5 on the Mac: about 1–2 h each at 4 processes (pass notes report 0.5–1.5 h per pass); disk below 5 GB.
- Step 1: several hours; reads about 140 GB of module data.
