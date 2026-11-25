# Settling state-of-work record: independent check (24 Nov 2026)

## Summary
- I checked all 118 rows of the current-results file. I read each value by code from its source file.
- All 118 values agree with their sources. No value is wrong.
- 28 status labels fail. A later product exists, a caveat is missing, or the stated registry status is wrong.
- The largest gap: the A1 results of 19 Oct (RJ-34 to RJ-45) are not the latest. A later A1 product of 20 Oct is on the Mac and in the repository README. The record does not include it.
- I checked all 15 claims of 'not held' or 'not used'. 14 are confirmed. One is refuted: NACA TN 3946 is the 1957 edition of NACA Report 1347, and that report is held and used.
- Of the 9 suspected defects in the README, 7 are confirmed with both values. Defect 1 has a wrong example. Defect 5 has a wrong range (17.4 %, not 17.5 %).
- Two suspected defects are missing from the record (the run J D5 table fault and the A1 change of 20 Oct).
- All 9 identifiers (DOI, NTRS, arXiv) resolve to the named works.
- The words 'ruling' and 'ruled' do not occur. Two statements are attributed to the researcher without his exact words.
- I reproduced two claims that had no saved evidence: the energy-transfer quantiles (ET-01 to ET-06) and the break-up probabilities (P9-01 to P9-06). Both agree to 4 significant figures or 4 decimals.

Abbreviations: ESS = effective sample size (Kish). EX = the exchange folder /Users/pete/Downloads/mh370-exchange. A1 = the flight-end family 'cruise to fuel exhaustion, then no control'. D0-D14 = 00:19 data treatments (run J and the final end-of-flight run use the same letters). NTRS = NASA Technical Reports Server. ET, RJ, CL, FE, P9, IM, SU = item groups of the current-results file.

## Counts per check type
| Check | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1 how-claim | 0 | 1 | 0 |
| 1 status | 90 | 28 | 0 |
| 1 value | 118 | 0 | 0 |
| 2 not-held/not-used | 15 | 1 | 0 |
| 3 suspected defect | 7 | 4 | 0 |
| 4 reference | 9 | 0 | 1 |
| 5 README / wording | 12 | 7 | 0 |
| 6 superseded | 17 | 0 | 1 |

Total: 268 pass, 41 fail, 2 unverifiable (311 check rows).

Check types: 1 value = the number against its source file. 1 status = whether a row marked current is the latest. 1 how-claim = a factual claim in the status reason. 2 = 'not held / not used / not published' claims. 3 = suspected defects. 4 = references. 5 = README numbers and wording. 6 = superseded replacements.

## Every fail (one line each)
- settling-current-results.csv | RJ-01 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current.
- settling-current-results.csv | RJ-02 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current.
- settling-current-results.csv | RJ-03 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current.
- settling-current-results.csv | RJ-04 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current.
- settling-current-results.csv | RJ-05 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current.
- settling-current-results.csv | RJ-06 | 1 status: A later product exists (run J plus northern supplement, 20 Oct; RJ-46..51). The record does not say which one is current. The D5 table caveat is missing.
- settling-current-results.csv | RJ-12 | 1 status: The run J D5 table caveat (calibration-smoke fault F1) is missing.
- settling-current-results.csv | RJ-18 | 1 status: The run J D5 table caveat (calibration-smoke fault F1) is missing.
- settling-current-results.csv | RJ-24 | 1 status: The run J D5 table caveat (calibration-smoke fault F1) is missing.
- settling-current-results.csv | RJ-28 | 1 status: The run J D5 table caveat (calibration-smoke fault F1) is missing.
- settling-current-results.csv | RJ-34 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D0' share 0.1696 (EoF convention 0.169), row ESS 410,962.
- settling-current-results.csv | RJ-35 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D1 row ESS 414,137, A1 area 23.2.
- settling-current-results.csv | RJ-36 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D2 share 0.226, ESS 43,703.
- settling-current-results.csv | RJ-37 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D3 share 0.084, ESS 6,022.
- settling-current-results.csv | RJ-38 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D4 share 0.276, ESS 39,473.
- settling-current-results.csv | RJ-39 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D5 share 0.053, ESS 4,636.
- settling-current-results.csv | RJ-40 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D0' A1 area 39.8 (vs 35.1).
- settling-current-results.csv | RJ-41 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D1 A1 area 23.2 (vs 21.1).
- settling-current-results.csv | RJ-42 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D2 A1 area 19.4 (vs 19.1).
- settling-current-results.csv | RJ-43 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D3 A1 area 19.6 (vs 17.1).
- settling-current-results.csv | RJ-44 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D4 A1 area 24.8 (vs 23.5).
- settling-current-results.csv | RJ-45 | 1 status: Not the latest A1 value. The 20 Oct a1-stratified product supersedes it: D5 A1 area 20.7 (vs 17.7).
- settling-current-results.csv | RJ-46 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | RJ-47 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | RJ-48 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | RJ-49 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | RJ-50 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | RJ-51 | 1 status: The record says the registry status is CURRENT_WITH_CAVEATS. The registry gives UNCHECKED.
- settling-current-results.csv | CL-01..CL-18 | 1 how-claim: The claim of exact agreement with artifact 72a9c8d6 is false for the afloat share (CL-03: 0.405 here, 0.403 in the artifact). The claim 'only class-level table on the real ocean' is false: the 18 Oct Kadri/Haixun table is also one.
- settling-data-inventory.csv | #22 NACA TN 3946: not held | 2 not-held/not-used: Refuted. NACA TN 3946 (1957) is the same work as NACA Report 1347 (1958). That report is held on the Mac and used. The search did not cover all sources.
- settling-README.md | Defect 1 treatment codes | 3 suspected defect: The example is wrong. Run J D3 and final D3 use the same 00:19 data by their labels. Final D6-D14 have no run J equivalent.
- settling-README.md | Defect 5 afloat share 14.2-14.5 % of elements vs 17.5-19.0 % | 3 suspected defect: The mass range is 17.4-19.0 %, not 17.5-19.0 % (RJ-09 = 0.174).
- settling-README.md | Not in record: run J D5 table fault | 3 suspected defect: Missing defect. Run J D5 used the earlier D5 table (ln Z -29.168 against -29.186; fault F1 of the calibration smoke test).
- settling-README.md | Not in record: A1-branch (19 Oct) vs a1-stratified (20 Oct) | 3 suspected defect: Missing defect. The 20 Oct A1 product changes the 19 Oct values (D3 A1 area 17.1 to 19.6; D0 A1 area 35.1 to 39.8 thousand km2).
- settling-README.md | Current result: 'Steep entries are about 0.1-0.2 s; shallow  | 5 README / wording: The value 0.1-0.2 s is not in current-results.csv.
- settling-README.md | Current result: afloat 14.2-14.5 % of elements; 17.5-19.0 %  | 5 README / wording: The mass range must read 17.4-19.0 %.
- settling-README.md | Open problems: settling the final hand-off 30-60 min, 10-15  | 5 README / wording: The estimate is not in current-results.csv and has no source.
- settling-README.md | Suspected defects 4 and 8, 3: 0.41/0.07, 0.455/0.154, 50 vs  | 5 README / wording: These numbers are not in current-results.csv. Check 3 confirms them in their sources.
- all record files | Researcher attribution: settling-earlier-choices.csv 'x0.5 a | 5 README / wording: Earlier-choices attributes a decision to the researcher without his exact words. The source is a paraphrase in run.toml.
- all record files | Researcher attribution: settling-superseded.csv 'Ownership m | 5 README / wording: Superseded attributes a decision to the researcher without his exact words.
- settling-README.md | README abbreviations explained at first use | 5 README / wording: Many abbreviations are not explained (for example GLORYS12V1, ERA5, TEOS-10, WOA23, G-bf). Outside the six checks.

## How I checked
- Sources: repository extract of 24 Nov (21 branches), Mac file list (90,589 files) and Mac files read directly, artifact store (17,421 artifacts), Google Drive (search by title and full text), recoverable-data list (4,222 rows), NTRS, Crossref and arXiv.
- Values: parsed from JSON, CSV and Markdown tables by code. I compared each value at the precision printed in the record.
- Reproductions: weighted quantiles and Kish ESS from the Mac final hand-off (log_weight_D7, D9, D10) and the energy-transfer sidecar. Break-up probabilities from the logistic rule in breakup.rs with the breakup.toml constants (8, 100 and 110 m/s; width 0.2).
- Hashes: SHA-256 of both hand-off files and both sidecars, recomputed. All agree with SHA256SUMS.
- Limits: the repository extract has no binary files and no git history. I did not check the bundle manifest, the reproduce file or the earlier-choices file row by row, because the check contract does not ask for it. I checked the researcher attributions in all eight files.
