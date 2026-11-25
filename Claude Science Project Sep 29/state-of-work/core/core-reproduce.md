# Core module: how to reproduce the current results

Date: 24 November 2026. Scope: core flight estimator 18:01:49 to 00:19:37 UTC (Run J and its checks).

## 1. Environment

- Rust toolchain 1.98.0, profile minimal (`engine/rust-toolchain.toml`). Workspace crates: geo, satcom, flight, hypothesis, mh370, ocean, compose, hypotheses (`engine/Cargo.toml`). Release profile: codegen-units 1, thin LTO.
- Run J binary: tag `run-j` = commit 1244b7c on branch claude-science-sep29; binary sha256 dc18d92759f25599e7244c5df6efeb2decd5a9e7957a5b76772ae51efe506496 (`results/run-j/MANIFEST-*.txt`). Unit tests `cargo test --release -p mh370-flight -p mh370` must pass (`engine/scripts/job-run-j.sh`).
- Python 3.12 with numpy and matplotlib for the report scripts (`engine/Makefile` target `venv`; `environment/requirements-lock.txt`, observed environment Python 3.12.13). The checks in this record ran on Python 3.11.16, numpy 2.4.6, pandas 2.3.3.
- Fuel feasibility rebuild of 30 Oct 2026: binary sha256 17052ae09a080470a9a02248d6350770676e83523b721984b10d9e10364adf71 (`gate.txt` in the Mac folders).

## 2. Inputs that are not in git (restore first)

1. `engine-data.tar.gz`: artifact version 2ba1a5a1-936f-4215-a312-06ef9f80fc6f. sha256 b6372d5072920c34708467585b19b010cf97d79e13327917060773d6b6e7cd8a, equal to the value in the Run J MANIFEST (checked 24 Nov 2026). It holds `data/era5-wind-temperature.bin`, `data/merra2-wind-temperature.bin`, `data/igrf14-declination.bin`, `data/fuel-tables.json` (not redistributable). Unpack: `tar xzf engine-data.tar.gz -C "Claude Science Project Sep 29/engine"` (`results/PROVISIONING.md`).
2. `data/external/fuel-model/internal-v1.json` (sha256 c5fe32e3523cbb50f6c01c860ec1499255ecd71af36b90dcdddb4fe1419d15c8 in the Run J MANIFEST). Held in the artifact store: versions 7b3fa20c-92e5-496e-91c5-59121115ffad and f4656417-8812-401e-b821-5800b1d3e8ec (internal-v1.json) and 2ee08c24-f528-46f2-b945-c10c7f38dcb8 (same bytes, 8,286,105 bytes; sha256 checked 24 Nov 2026). Copy it to `engine/data/external/fuel-model/internal-v1.json`. It is derived from FPPM-confidential cells: keep it out of public hosts. `engine/fuel-model/build_internal.py` rebuilds it from the Ulich workbook (artifact a88414cd-581d-4a84-8da4-bd616cc949d4) if needed.
3. Committed inputs checked against the Run J MANIFEST on 24 Nov 2026 (all equal): `engine/data/satcom-observations.csv` (8ec8c211), `satellite-ephemeris-inmarsat.csv` (3601c96c), `satellite-ephemeris.csv` (4c56c26d), `waypoints.csv` (07891cde), `variants/satcom-observations-bfo432.csv` (e6cd2998), `sampling-region-phase3.csv` (737f4a32), `satcom-1825-sequence.csv` (34f9d353), `waypoints-n877-northern.csv` (c0eeffc0).

## 3. Commands for Run J (from `engine/scripts/job-run-j.sh`; the full chains are in `results/run-j/MANIFEST-*.txt`)

Common chain (COMMON + CX + JX):

    config/davey2016-inmarsat.toml config/sensitivity/no-exhaustion-prior.toml \
    config/sensitivity/fuel-fixes/s1-factor.toml s2-temperature.toml s3-internal.toml s4-ceiling.toml s5-hard-reject.toml s6-tanks.toml \
    config/sensitivity/reference-snapshots.toml config/sensitivity/early-families/radar-full.toml \
    config/sensitivity/fuel-fixes/s7-single-engine.toml s8-hold-taper.toml inop-flow-fix.toml \
    [early-families/speed-envelope-throughout.toml, not for repro] config/sensitivity/handoff-lookahead-d.toml \
    config/sensitivity/run-j/obs-bfo432.toml config/sensitivity/run-j/kx.toml

Family tail: waypoints `early-families/route-sampler.toml run-j/size-sampler.toml`; free `early-families/free.toml run-j/size-free.toml`; descent-climb `early-families/descent-climb.toml run-j/size-dc.toml`; repro `run-j/size-repro.toml`; companions (repro dynamics) end with `run-j/size-repro-r600.toml run-j/companion-r600.toml` or `run-j/size-repro-r600bfo.toml run-j/companion-r600bfo.toml`.

Run: `target/release/mh370 <chain> runs/<name>`; then `python report/convergence.py runs/<name>` and `python report/build_run_j_reports.py`. Gates before any run: `tb-B`, `tb-C` byte-identical to `gates-2026-10-15` references, and regress-seed1 ln Z = -97.51251428262529 (`results/run-j/gates-*.txt`).

Cost on record (`results/run-j/README.md`): waypoints 24 x 7M 8 h 37 min; free 18 x 7M 3 h 56 min; descent-climb 16 x 3.5M 1 h 52 min; repro 16 x 3.5M 1 h 33 min (remote host, 88 threads). Do not rerun on the Mac without the memory guard.

## 4. Checks made for this record (no model runs)

- All values in `core-current-results.csv` are read by code from the source files listed in its `source_location` column. Family posteriors and the ln Bayes factor are recomputed from the pooled ln Z values.
- The all-partition split-half statistic was recomputed from the per-seed densities in `results/run-j/summary-run-j-*.json` as an exact mean over all balanced partitions (each split counted once): 1,352,078 for waypoints (24 seeds), 24,310 for free (18), 6,435 for descent-climb and repro (16), 35 for the companions (8). Equal seed weights reproduce the README values; engine pool factors (the weights of the reported posterior) give lower values. The engine single split is reproduced exactly with pool factors.
- Shoulder mass is the engine value `probability.shoulder`; the Davey Fig. 10.3 shoulder is computed from the reference density with half weight on the two edge bins.

## 5. Inputs and outputs

Inputs: section 2 files, `engine/config/**`, `engine/data/**`, `engine/.sources/**`. Outputs: Mac `~/Downloads/mh370-exchange/core/run-j/<family>/bto-bfo/seed-N/` (final.npy 7,000,000 x 21 float32, route_plans.npy, routes.npy 2000 x 38 x 2, tanks32.npy, early.npy, diagnostics.json); summaries `results/run-j/summary-run-j-*.json`. The free and descent-climb per-seed files are not on the Mac on 24 Nov 2026; only their summaries remain in the repo.
