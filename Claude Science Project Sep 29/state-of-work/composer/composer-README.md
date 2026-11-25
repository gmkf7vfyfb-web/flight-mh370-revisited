# Composer module — state of work (24 Nov 2026)

Sources: repository extract of 24 Nov 2026 (21 branches; working branch `claude-science-sep29`, head 88631de302a3), Mac file list, artifact store, Google Drive "MH370 Project", recoverable-data list, web. Every number below is in composer-current-results.csv with its source file. Abbreviations are explained at first use.

## What the module does
- The composer combines the likelihood of each evidence module on one shared set of samples.
- The samples are settled seabed outcomes. They come from the core (the flight estimate from satellite data), end of flight and settling.
- Each module gives one log-likelihood per sample. The composer multiplies them and renormalises the weights.
- The ocean model is shared by drift, Pleiades and the Australian term. The composer averages over the two ocean models inside the product. So one ocean is not counted twice.
- A row that a module did not compute is carried at the mean likelihood ratio of its group. It does not gain or lose weight.
- The composer also gives views: each evidence type alone, leave-one-out, influence (KL, the Kullback–Leibler divergence), and the evidence ledger (bits, Shapley shares, tension).
- Code: Rust crate `engine/crates/compose` (stage 4, nine tests, CMP-151) and Python scripts in `results/composer-views-v3-run-j/`. The current results use the Python scripts.

## Current result (views v3.2 on core run J, 20 Oct 2026; status: current with caveats)
- All evidence = core + debris drift (finds only) + searched areas. Treatment D0 = 00:19 data held out (the headline treatment).
- Median seabed latitude 35.79 S. Area of the 90 % HPD region (highest posterior density) 435 thousand km². Probability north of 33 S 0.195. Probability on searched ground 0.255 (CMP-001 to CMP-004).
- Over the six 00:19 treatments, the median is 35.79–36.52 S and the 90 % area is 192–435 thousand km².
- Core alone, D0: median 37.12 S, 90 % area 165 thousand km², north of 33 S 0.035 (CMP-025 to CMP-027).
- Caveat: v3.2 reads the searched-areas fields of 18 Oct (`spatial-fields/`). The searched-areas module replaced them on 20 Oct (`spatial-fields-v2/`, terrain-weight fix). The module reports a very small effect (evidence Z +0.00002 to +0.00008; CMP-155, CMP-156). v3.2 has not read the new fields.
- Evidence ledger (3 Nov 2026, exploratory): core alone gives 2.32 bits along the 7th arc; all evidence gives 1.13 bits. The 90 % arc length grows from 330 NM to 680 NM (NM = nautical mile). So drift and the searched areas widen the result.
- Tension of core against the other evidence: p 0.043, about 2.0 standard deviations (suspiciousness statistic of Handley and Lemos 2019). This is moderate disagreement, not proof of an error.

## Data used
- Core run J, end of flight run J, settling run J, searched areas per-cell field V1, drift October profile 20–40 S, Pleiades run J. All are on the Mac under `~/Downloads/mh370-exchange/` (see composer-data-inventory.csv).
- Composer outcome tables `composer/run-j-views-v3/work/*.npz` (8 files, 990,563,971 bytes, Mac; CMP-150).
- Davey et al. (2016) for the search-success equation of the decision table (Drive file 1U-PJ7rf2ihmrZmov0ujP-TlHoCvPIVA1).
- Endurance runs `results/endurance_*` and the Davey frequency comparison `results/davey-bto-only-2026-10-18`: used for the indicative core split (CMP-097 to CMP-101).
- Staged calibration case files (30 cases): in the repo as `next-steps/inputs/calib-cases-hist.tgz`; used for CMP-131.
- Searched-areas fields v2 (20 Oct 2026, Mac `searched-areas/spatial-fields-v2`): used by the decision tables (make_prelim.py line 39, make_prelim_v2.py line 41; CMP-106 to CMP-111, CMP-129). Composer views v3.2 still read the 18 Oct fields.

## Data held but not used
- Drift module correction of 9 Nov 2026 (twelve items, four periods). The composed products still use the October drift term. With the corrected drift, core × drift gives median 36.69 S and 8.5 % north of 33 S; the composer gives 36.56 S (CMP-049, CMP-133).
- First score of the final drift run (15 Nov 2026, status 'Not final'): headline maximum at 33.5 S, support 29.5–37.5 S (CMP-152 to CMP-154). Not composed.
- Hydroacoustic run J likelihood columns: live; captured later. Zero weight in all products.
- Drift evidence ratios `results/drift-convergence-2026-11-07`.
- Independent check of 27 Oct 2026: artifact store only, not in the repository (CMP-132).

## Superseded
- Pass 0 (run B), pass 1 (run C), pass 2 and 2b (run I), views v2, v3 and v3.1, decision table v1. See composer-superseded.csv.

## Suspected defects
1. The paper drafts (`paper/REFERENCE-DRAFT.md:830`, `paper/proposed-draft/README.md`) quote pass 2 on run I as current. Run I is not converged. Views v3.2 on run J is later. Run I D0: 35.97 S, 432 thousand km². v3.2 D0: 35.79 S, 435 thousand km².
2. The registry (built 26 Oct) lists the run I note as current with caveats and does not list the evidence ledger.
3. The ledger README says it reproduces the composer products exactly. For D0 it does not. All-evidence 90 % area: 434,663 against 435,432 km² (−0.177 %; CMP-135, CMP-136, CMP-002). The D0 medians of core, core + drift, core + search and all evidence also differ, by at most 3.1e-4 degrees (CMP-137). Treatments D1–D5 agree exactly.
4. The band table `satellite-fit-vs-prior-volume-by-band.csv` does not reproduce four rows of `combination-fit-vs-prior-volume.csv` (drift folder). Row 'satellite fit only, flat prior along the arc': table median −31.25, 61.6 % north of 33 S (CMP-114, CMP-115); recomputed −30.75, 66.1 % (CMP-144, CMP-145). The three 'drift × core posterior' rows: percent north of 33 S in the table 7.61, 11.75, 10.64 (CMP-119, CMP-157, CMP-158); recomputed 6.94, 10.61, 9.77 (CMP-146 to CMP-148); medians agree. The core row reproduces exactly. No script produces the table.

## Open problems
- Recompose with the corrected November drift term.
- The searched areas carry 0.525–0.694 of the KL in five treatments (CMP-138 to CMP-141, CMP-143) and 0.498 in D4 (CMP-142). Detection level (rho, q) decides the decision-table ranking.
- Cells below the effective-sample gate: D3 and D4 at 25–20 S; flight-end family A1 north of 33 S.
- The core cannot be split into timing, frequency and fuel on the run J model.
- Staged end-to-end calibration (30 cases): the per-case files are in the repo (`calib-cases-hist.tgz`), but the per-row files were deleted. So the cases cannot be re-scored for new combinations.
- Three different "core" summaries are in use: ledger median −37.12 (CMP-025), drift tension table −37.07 (CMP-149), band table −36.75 (CMP-112). The paper must use one.

## Next steps (proposed; no run made)
1. Recompose v3.2 with the November drift node table: about 1–2 h on the Mac.
2. Regenerate the paper figures and numbers from v3.2: about 2–3 h; no new physics.
3. Commit the 27 Oct check scripts and tables; register the evidence ledger.
4. Read `searched-areas/run-j-spatial-v2` and the final drift score (when final) at the next views build.
5. Run J core split (fuel only; timing only): about 3.5–4 h on deskstar (needs approval).
