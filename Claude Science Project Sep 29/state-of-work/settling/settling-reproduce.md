# Settling: how to reproduce the current results (24 Nov 2026)

Scope: ocean settling (break-up at water entry, energy-transfer duration, descent to the seabed, seabed wreckage field).
Hydroacoustics is out of scope here (live; captured later).

## 1. Environment

| Item | Value | Where it is recorded |
|---|---|---|
| Rust toolchain | 1.98.0 (aarch64-apple-darwin) | `rust-toolchain` files (channel = "1.98.0"); PATH in `results/settling-run-j/scripts/run_j_stratum.sh` |
| Settling engine | `Claude Science Project Sep 29/engine/hypotheses/settling/` at branch `hypothesis/settling`, head 9330d4c (10 Oct 2026). Not on `claude-science-sep29` (18 commits not merged; registry entry settling.code.branch-hypothesis-settling) | branch file list |
| Shared ocean crate | `engine/crates/ocean/` (owner: ocean transport) | branch file list |
| Python | 3.11 (the Mac work directories hold `cpython-311` caches); packages numpy, pandas, matplotlib, Pillow, pytest | imports in `results/settling/energy-transfer-m1-2026-11-08/code/*.py` |
| Threads | settling 2-6 threads under `lockf -k /tmp/.mh370-heavy.lock`; energy transfer single process | run J README; work order section 7 |

No exact package versions are pinned in the settling result folders. Own choice: record this as a gap, not invent versions.

## 2. Energy-transfer duration at water entry (current; items ET-01 to ET-11)

Inputs (read only): `EX:end-of-flight/final-2026-11-07/results/eof-final-handoff-{df,wp}.npz`
(SHA-256 11c4753e3bc43356c77793917cdf9344998256c936fff500a67c652782cc7d39 and c7db0bbf68c0b2ad1872c402dfe0c155b0ab93cc04b0ed21bebe2f027d089acb; verified 24 Nov).
EX = `/Users/pete/Downloads/mh370-exchange`.

```
cd "Claude Science Project Sep 29/results/settling/energy-transfer-m1-2026-11-08"
PYTHONPATH=code python code/build_sidecars.py $EX/end-of-flight/final-2026-11-07/results <out>
PYTHONPATH=code python code/summarise.py $EX/end-of-flight/final-2026-11-07/results <out> settling-energy-transfer-summary.csv
PYTHONPATH=code python code/abar_sensitivity.py ...        # a_bar lower edge 0.45 g
python code/naca_tr1347_transport_runs.py                   # writes naca-ditching-average-deceleration.csv
python code/make_figures.py ...                             # settling-tau90-cdf, settling-abar-source-check
HANDOFF_DIR=... SIDECAR_DIR=<out> pytest code/              # 11 tests
```
Outputs: `<out>/settling-energy-transfer-m1-{df,wp}.npz` (expected SHA-256 e72e393aa47e53b816d629b1bb6d500cd5aeee8cc3c565f527e538e61077da59 / 2dc17b01b58a8f0c7bc81788905ed12a73a4e72fa4aecf1158b9d91bab6bf6bb),
summary CSV, sensitivity CSV, figures. The exact argument lists of the sensitivity and figure scripts are in each script's usage line.
Check done on 24 Nov: weighted 5/50/95 % of tau90 and ESS for D7, D9, D10 on both route models recomputed from the sidecars and the hand-off; agreement to 4 significant figures.

## 3. Seabed wreckage samples, run J (items RJ-01 to RJ-66; RJ-01..06 and RJ-34..45 superseded by the 20 Oct supplement products RJ-46..66)

Inputs: `EX:end-of-flight/run-j/<stratum>/seed-k/impacts32.npy`, `EX:core/run-j/<stratum>/`, ocean products in
`/Users/pete/Downloads/mh370-ocean-data/` (manifests named in `run.toml` [hypotheses.settling.shared]).
Free-flight and descent-climb end-of-flight inputs are no longer on the Mac (24 Nov inventory): those two strata cannot be re-run as they are.

```
WK=<work dir>   # scripts expect /Users/pete/Downloads/mh370-settling-work-j; use a workspace copy
cp results/settling-run-j/scripts/* $WK/ ; git worktree add $WK/settling-engine hypothesis/settling (9330d4c)
sh $WK/run_j.sh            # calls run_j_stratum.sh per stratum: wf_runj.py prep -> cargo test --release
                           #   -p mh370-hypotheses settling::tests::wreckage_field -- --ignored -> render -> publish
sh $WK/run_j_bb.sh         # both-burst waypoints folder (D2-D5)
python3 scripts/check_lnz.py ; python3 scripts/check_elements.py ; python3 scripts/build_note_j.py
```
Outputs: `EX:settling/run-j/<stratum>/` (`<tag>_impacts.f64`, `<tag>_elements.f64`, `<tag>_draws.npz`, `<tag>_source.npy`, README.txt, SHA256SUMS, READY),
JSON summaries and figures in `results/settling-run-j/`. Wall time 18 Oct: 29 min for four strata, 4 min for both-burst; disk 9.6 GiB exchange + 4.6 GiB work.
A1-branch: `results/settling-run-j-a1branch/scripts/run_a1.sh`, `wf_a1branch.py`, `check_elements_a1.py`, `comp_a1.py`.
Supplement (current for waypoints: rule-B totals RJ-46..51; a1-stratified A1 RJ-52..60 and totals RJ-61..66, outputs `EX:settling/run-j-supplement/{ruleB-waypoints,a1-stratified}/`): `results/settling-run-j-supplement/scripts/run_supp.sh`, `run_supp_a1.sh`, `wf_supp*.py`, `repro_check.py`, `comp_supp.py`, `eofconv.py`.
Write paths in these scripts are hard-coded to `/Users/pete/Downloads/...`; run edited copies that write to a workspace.

## 4. Class offsets, field extent, implosion events (current with caveats; CL, FE, IM items)

```
cd settling-engine   # hypothesis/settling d1e32ab (d6-real-289 baseline; OSCAR/GlobCurrent variants at 9330d4c) / 9823b4e (field extent) / 8492de7 (implosion events)
SETTLING_REPORT_POINTS="..." cargo test --release -p mh370-hypotheses settling::tests::report_real -- --ignored
cargo test --release -p mh370-hypotheses settling::tests::implosion_events_real -- --ignored
python results/settling-field-extent-289/field_extent.py
```
Generators: `tests.rs` lines 1005 (`report_real`), 1141 (`implosion_events_real`), 1181 (`wreckage_field`) on hypothesis/settling.
Impact points are those of reference-289 and the 295.66 deg prior map (superseded inputs; see settling-superseded.csv).

## 5. Artifact-only results of 9 and 16 Nov (P9 items)

Code: artifact `make_settling_figures.py` (version 4523def4-a526-446c-8305-50b058f020f0). Not in the repository.
Breakup-type probabilities (P9-01 to P9-06) were reproduced on 24 Nov with the rule of `breakup.toml` lines 31-35 applied to the final hand-off:
P(intact) = L(ln(8/V_d)/0.2) L(ln(100/V)/0.2), P(fragmented) = (1 - P(intact)) L(ln(V/110)/0.2), with V and V_d from the kinetic energies and mass.

## 6. Inputs and outputs, by item group

| Group | Inputs | Outputs |
|---|---|---|
| ET | final hand-offs (EX end-of-flight/final-2026-11-07); NACA PDFs (EX settling/energy-transfer-m1-2026-11-08/sources) | sidecars (EX), summary and sensitivity CSVs, figures |
| RJ | end-of-flight run J, A1-branch and supplement tables; core run J; ocean products | EX settling/run-j*, JSON summaries, figures |
| CL, FE, IM | reference-289 and 295.66 deg impact points; ocean products | sensitivity CSVs, field-extent JSON, implosion_events.csv.gz |
| P9 | final hand-offs; breakup.toml; GA Record 2017/13 object list | artifact CSVs and figures |
