# Core state-of-work record: independent check (24 November 2026)

Module: core (the flight estimator, 18:01:49 to 00:19:37 UTC). Checker: independent session. I did not change the record.

## Summary
- I checked all 369 rows of core-current-results.csv by code. 366 match their source files. 3 do not match in the 4th decimal.
- I checked each result group for status. 8 of 58 groups fail. These groups are the Davey reference curve, the older Davey reproduction runs and the fuel-feasibility duplicates.
- I checked 20 "not held / not used / not published" claims. 4 claims are refuted. All 4 make the same error: the internal-v1 fuel grid is in the artifact store, and its sha256 is the same as in the Run J manifest.
- The claim that the free and descent-climb particle files are not held is confirmed. In the artifact store, the seed-1 entries are only references to Mac files that no longer exist. Only derived per-seed extracts are stored there.
- Suspected defect SD-4 does not exist. SD-2 is incomplete. For the other 9 suspected defects and for 1 open item, both values are where the record says.
- All 6 references resolve to the named works.
- 4 README numbers are not in the results table, or are wrong. 1 README count cannot be verified.
- In core-superseded.csv, 219 of 220 replacements exist. 1 does not exist.

## Counts per check type and result
| Check type | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1 status label | 50 | 8 | 0 |
| 1 value | 366 | 3 | 0 |
| 2 not-held/not-used claim | 16 | 4 | 0 |
| 3 suspected defect | 10 | 2 | 0 |
| 4 reference | 6 | 0 | 0 |
| 5 README attribution | 1 | 0 | 0 |
| 5 README format | 0 | 1 | 0 |
| 5 README number | 42 | 4 | 1 |
| 5 ruling words | 1 | 0 | 0 |
| 6 superseded replacement | 219 | 1 | 0 |
| Total | 711 | 23 | 1 |

## Every fail, one line each
1. Results, value, RJ.waypoints.allpart_equal: record 0.9339; exact mean over all 1,352,078 balanced partitions 0.934013. The record value is a 20,000-partition sample. The uncertainty column does not say so.
2. Results, value, RJ.free.allpart_equal: record 0.8725; exact mean over all 24,310 partitions 0.872743 (sample estimate). README s.2 and SD-1 repeat 0.8725.
3. Results, value, RJ.free.allpart_pooled: record 0.8396; exact value 0.839705 (sample estimate). README s.2 and SD-1 repeat 0.8396.
4. Results, status, DAVEY.fig10_3 (5 rows, "current"): these are the hand-copy values. The vector curve became the project Davey reference on 18 Oct 2026 (engine/.sources/davey-2016/README-vector.md; davey2016.toml line 29). Vector values: median 37.433 S, mass 34.5-36.5 S 0.271.
5. Results, status, H.davey2016.bto-bfo (6 rows): this run uses the older ephemeris (satellite-ephemeris.csv). A later reproduction with the Inmarsat states exists (summary-bfo7.json, 15 Oct; Mac summary-7m.json, 30 Oct, 4 x 7M): median -37.9523, shoulder 0.0781. SD-5 quotes the older run.
6. Results, status, H.davey2016_base.bto-bfo (6 rows): same older run as item 5; same later reproduction.
7. Results, status, H.davey2016.bto-only (6 rows): a later 8 x 7M BTO-only run exists (davey-bto-only-2026-10-18, 18 Oct).
8. Results, status, H.davey2016_base.bto-only (6 rows): same as item 7.
9. Results, status, FF15.davey_internal (4 rows, current_with_caveats): the record rationale and core-superseded.csv both say the 30 Oct 4 x 7M run replaces it.
10. Results, status, FF30.davey_internal_rebuild (4 rows): the rationale says "7M per seed". The file has 1,750,000 rows per seed. Values equal FF15. The 7M run replaces it.
11. Results, status, FF30.davey_tables_rebuild (4 rows): the rationale says "7M per seed". The file has 1,750,000 rows per seed. Values pass.
12. Data inventory row 21, internal-v1 fuel grid "NOT HELD": refuted. The artifact store holds the file as 3 artifact entries that resolve to one stored file (versions 2ee08c24-f528-46f2-b945-c10c7f38dcb8, 7b3fa20c-92e5-496e-91c5-59121115ffad, f4656417-8812-401e-b821-5800b1d3e8ec). The file has 8,286,105 bytes. Its sha256 is c5fe32e3523c..., the same as in the Run J manifest.
13. README s.4, "internal-v1 grid (lost; must be rebuilt)": refuted (see the internal-v1 line above).
14. Reproduce s.2 item 2, internal-v1 "NOT HELD in any searched location": refuted (see the internal-v1 line above).
15. Online search log, internal-v1 "NOT FOUND in any location": refuted. A filename search of the artifact store finds it, also without intermediate files.
16. Suspected defect SD-2 is incomplete: all four Run J README shoulders differ from the engine values. Waypoints 0.167 against 0.1662; descent-climb 0.339 against 0.3400. SD-2 gives free and repro only.
17. Suspected defect SD-4 does not exist: the grid is held in the artifact store, with the correct sha256 (see the internal-v1 line above). Next step 2 (rebuild, 10 min) is not necessary.
18. README line 30, "97 result folders": core-superseded.csv has 98 rows under results/ (46 folders and 52 files).
19. README line 34, 0.374: this value is not in core-current-results.csv (it comes from results/run-j/README.md).
20. README line 34, 0.427: this value is not in core-current-results.csv (it comes from results/run-j/README.md).
21. README line 43, 0.998: this value is not in core-current-results.csv; the results value is 0.99817.
22. README format: these abbreviations are not explained at first use: SITA, KL-LSTRP, ACCESS-G, sha256, nat, SD, MANIFEST (builder contract).
23. core-superseded.csv line 133, engine/config/sensitivity/early-families/README.md: the replacement does not exist. The file is not on the working branch ("blob none"). It exists only on hypothesis/hydroacoustics and hypothesis/seabed-search.

Unverifiable (1):
1. README line 45, "148 post-registry core files": this count comes from the builder's artifact search. The search terms and the exclusion rule cannot be repeated exactly.

## Method and limits
- Values: the checker read each source by code. A value passes if the source value, rounded to the number of decimals in the record, is equal to it. The checker recomputed the family posteriors from the pooled log evidence. The checker recomputed the split-half statistics over all balanced partitions (engine/report/model_comparison.py definition; pool weights = engine pool_factors). For each family, this reconstruction gives the reported pooled density again exactly.
- Status: the checker looked for later files on all 21 branches, on the Mac and in the artifact store. There is no later full-scale core run after Run J.
- Claims: for each claim, the checker searched the branch file list and the text extract, the Mac list, the artifact store (filename search with and without intermediate files, and ranked search), the "MH370 Project" Drive (title and full-text search) and the recoverable-data list. The checker did not search the web again for "not published" claims. The record search log is the only source for those claims.
- References: the checker used Crossref for the DOIs, the arXiv API for the Holland preprint, and HTTP requests for the two web sites.
- Interpretation (own choice): README counts and input parameters (for example 12 epochs, 5 fixes, 4.3177 Hz) pass if they agree with their own source file, even when they are not in the results table. Result values that are not in the results table fail.
- The check contract does not ask for checks of core-earlier-choices.csv, core-bundle-manifest.csv or most of core-reproduce.md. The checker did not check them, except where a check-2 claim is in them.
- Artifact-store entries were tested with host.artifact_path. An entry that only references a file on the Mac does not count as held.
- Full evidence for each row: core-check.csv.
