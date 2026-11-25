# Composer state-of-work record: independent check (24 Nov 2026)

Scope: all eight record files. All 134 rows of current-results.csv. All absence claims ('not held', 'not used', 'not published', 'not on Mac', 'artifact only', 'no script') in all eight files.
Sources searched: repo extract of 21 branches (frozen 24 Nov 2026), branch file list (205,859 rows), Mac file list (90,589 files), artifact store, Google Drive shared drive 'MH370 Project', recoverable-data list (4,222 rows), Crossref, one web search.

Terms: CMP-nnn is a row identifier in current-results.csv. D0 to D5 are the six treatments of the 00:19 satellite data (D0 held out; D1 timing only; D2 timing and raw frequency; D3 both frequency values as recorded; D4 as D3 with the Holland transient bias; D5 two frequency values with that bias). KL is the Kullback–Leibler divergence. Z is the model evidence. w_rho is the terrain weight of the sonar detection level. 'Blob identifier' is the git content hash of a file.

## Summary (ASD-STE100)
- All 134 values in current-results.csv agree with their source files. The check read each value by code.
- All 133 repository blob identifiers agree with the branch file list and with the files.
- All stated uncertainties agree with their source columns.
- Composer views v3.2 is the latest composition. No later composition exists on any branch, on the Mac or in the artifact store.
- v3.2 reads the per-cell searched-areas fields that were superseded on 20 Oct 2026. The source gives the effect as very small. The record does not state this caveat.
- A later drift run exists (15 Nov 2026, first score, not final). The record does not mention it.
- The staged calibration case files (hist.json, truth.json, case-stats.json) are in the repository. The record says that they are not held.
- The Davey frequency-model comparison is used (CMP-101). The endurance runs are used (CMP-097 to CMP-100). The record says that they are not used.
- The README says the searched areas carry half or more of the KL (Kullback–Leibler divergence) in every treatment. This is false for treatment D4 (share 0.498).
- Five README numbers are not in current-results.csv. All five are true in their own source files.
- The four suspected defects are real. Defects 3 and 4 are larger in scope than the record states.
- All four references resolve at Crossref to the named works. All superseded items have a replacement.
- The README has no quotes of the researcher. The words 'ruling' and 'ruled' occur only in file and folder names.

## Counts per check type and result

| Check | pass | fail | unverifiable |
|---|---|---|---|
| 1. Results: status label | 131 | 4 | 0 |
| 1. Results: caveat completeness | 0 | 1 | 0 |
| 1. Results: value read from source | 134 | 0 | 0 |
| 2. Not held / not used / not published claims | 23 | 7 | 0 |
| 3. Suspected defects | 4 | 2 | 0 |
| 4. References (Crossref, Drive) | 5 | 0 | 0 |
| 5. README quotes of the researcher | 1 | 0 | 0 |
| 5. README numbers in results | 12 | 6 | 1 |
| 5. Words 'ruling' / 'ruled' | 1 | 0 | 0 |
| 6. Superseded: replacement exists | 11 | 0 | 0 |
| Total | 322 | 20 | 1 |

## Every fail (one line each)

1. CMP-116 (status): a later drift-alone result exists (results/drift/final-run-scoring-2026-11-15, 15 Nov 2026, maximum 33.5 S, 'Not final'). The record does not mention it.
2. CMP-117 (status): same as CMP-116.
3. CMP-131 (status basis): the record says the case-stats are not held. The repo holds them (next-steps/inputs/calib-cases-hist.tgz, 1,660,114 bytes). The value 29/30 is correct.
4. CMP-001 to CMP-066 (caveats): v3.2 reads searched-areas/spatial-fields/fields.npz. The Mac marks it superseded on 20 Oct 2026 by spatial-fields-v2 (w_rho fix; Z changes +0.00002 to +0.00008). The record omits this caveat.
5. CMP-067 to CMP-096 (status text): 'reproduces composer v3.2 products' is wrong. The D0 all-evidence 90 % area differs by −0.177 %, and four D0 medians differ by up to 3.1e-4°.
6. Inventory row 16: 'raw case files not held in repo'. Refuted: hist.json, truth.json and case-stats.json per case are in the repo tar file.
7. Inventory row 19: 'not used'. Refuted: next_steps.py line 46 uses davey-bto-only-2026-10-18 for CMP-101.
8. Inventory row 11: size 9.5 GB is wrong. The three hydroacoustic folders hold 26.45 GB (9.43 + 7.48 + 9.54).
9. Inventory (completeness): the 15 Nov 2026 final drift run is not listed in any record file.
10. README line 47: 'raw case files are only on deskstar'. Refuted, as in fail 6.
11. README line 30: endurance runs are listed as 'held but not used'. Refuted: they give CMP-097 to CMP-100.
12. current-results.csv CMP-131 absence claim: refuted, as in fail 6.
13. README defect 3 (scope): the D0 medians of core, core + drift and core + search also differ from v3.2 (by −1.1e-5 to −1.0e-4°). The record names only the area.
14. README defect 4 (scope): the three 'drift × core posterior' rows also do not reproduce from the band table (6.94 against 7.61 %; 10.61 against 11.75 %; 9.77 against 10.64 %). The medians agree.
15. README number 434,663 km² and −0.18 %: not in current-results.csv. The value is true in ledger-subsets-v32.csv.
16. README numbers −30.75 and 66.1 % (recomputed): not in current-results.csv. The recomputation agrees (−30.75, 66.085 %).
17. README number −37.07 (drift tension table core median): not in current-results.csv. The value is true (−37.069943).
18. README number 0.99 GB: not in current-results.csv. The value is true (990,563,971 bytes, 8 npz).
19. README number 'nine tests': not in current-results.csv. The value is true (9 tests in tests.rs).
20. README statement 'half or more of the KL in every treatment': false. D4 share is 0.4978 (influence-v3.csv, flag False).

## Unverifiable

- README time estimates 1–2 h and 2–3 h have no source file. The estimate 3.5–4 h is in the next-steps README.

## Limits of this check

- Binary files are not in the repo extract. The check did not open calib-cases-hist.tgz. Its content is taken from next_steps.py, which reads it.
- Google Drive was searched by title and full text with search_files. A file with an unusual name can be missed.
- The web search for the 2025–26 polygons was one query.
- The check did not test whether the 15 Nov drift run supersedes the 9 Nov drift term. Its README says 'Not final'.
- Defect 4 scope: the 'x core' rows may come from a finer-resolution calculation. No script is held, so the check cannot confirm this.
- No compute run was longer than 10 minutes. The record was not edited.
