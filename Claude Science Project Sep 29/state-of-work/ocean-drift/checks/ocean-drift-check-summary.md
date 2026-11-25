# Ocean drift: independent check of the state-of-work record (24 Nov 2026)

## Summary
- I checked all 90 rows of the current results. All 90 values agree with their source files.
- All 90 checksums and repository blob ids agree with the files.
- All 90 status labels agree with the latest files on any branch, on the Mac and in the artifact store.
- I checked all 20 'not held' and 'not used' claims (18 in the data inventory, 2 in the README). Four claims are wrong: three in the data inventory and one in the README.
- BRAN2016 (a CSIRO ocean reanalysis), NOAA OISST (sea-surface temperature) and the Durgadoo et al. paper are held. The record says they are not held.
- Two README statements are not correct. Defect D1 ignores a controlled wind-factor test in the record. The Davey et al. (2016) agreement hides a difference in sign.
- Seven researcher quotes are exact. Three statements attribute a decision to the researcher without his words.
- Six README number groups are not in the current results. Their values are correct in other files.
- All 8 references resolve to the named works. All 25 replacements in the superseded list exist.
- Totals: 269 pass, 16 fail, 1 unverifiable, in 286 check rows.

## Method
- Sources: the repository extract (21 branches, frozen 24 Nov), the Mac file list, the artifact store, the Google Drive shared drive 'MH370 Project', the recoverable-data list and Crossref and DataCite.
- I read every value with code from its source file. I did not type values.
- I verified the researcher quotes against the user messages of the threads 'New Ocean Run Definition' and 'Ocean Drift Results Summary and Graphics'.
- Two web pages (Copernicus product page, data.gov.au) are blocked by the network sandbox. I confirmed them by web search.
- I did one extra check that the contract does not ask for: the 3,236 rows of the bundle manifest. All rows agree with the file lists, the artifact store and Drive.

## Counts per check type and result
| Check type | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1 result value | 90 | 0 | 0 |
| 1 status label | 90 | 0 | 0 |
| 1 status rationale | 0 | 1 | 0 |
| 2 not-held / not-used claim | 16 | 4 | 0 |
| 3 suspected defect: both values exist | 8 | 0 | 0 |
| 3 suspected defect: statement | 0 | 1 | 0 |
| 4 reference resolves | 8 | 0 | 0 |
| 5 README claim | 0 | 1 | 0 |
| 5 README number in current-results.csv | 13 | 6 | 1 |
| 5 researcher attribution without quote | 0 | 3 | 0 |
| 5 researcher quote exact | 7 | 0 | 0 |
| 5 words ruling / ruled | 8 | 0 | 0 |
| 6 replacement exists | 25 | 0 | 0 |
| extra: manifest size and blob | 4 | 0 | 0 |

## Fails (one line each)
1. Data inventory, BRAN2016: the record says 'not held'. Drive 'MH370 Project' holds a converted BRAN2016 daily surface-current grid, 7 Mar 2014 to 31 Aug 2016 (bran2016-currents-20140307-20160831.mhgrid, 2.84 GB, folder bran2016).
2. README section 4, BRAN2016: the same 'not held' statement is wrong for the same reason.
3. Data inventory, NOAA OISST (NOAA Optimum Interpolation sea-surface temperature): the record says 'not held as raw file'. The artifact store holds sst.mnmean.nc (version 3edd57c8, 64 MB, 7 Nov 2026), title 'NOAA Optimum Interpolation (OI) SST V2'.
4. Data inventory, Durgadoo et al.: the record says 'not held as a file in repo, Mac, Drive or artifact store'. The artifact store holds durgadoo.pdf (version d0e705e5, 13 pages, 7 Nov 2026). Page 1 is the named paper.
5. README defect D1: the README says no controlled test shows the cause of the 30.0 to 34.54 deg S change. Record row OD-H-1110w is a controlled test: same 84-point run, only the wind-factor prior changed, median 30.0 to 33.2 (wide) and 34.6 (higher) deg S. D1 also compares 12 items with 35 items.
6. README section 2: 'agrees with Davey et al. (2016)'. Our flaperon shift is 0.11 deg south. Davey report a negligible shift to the north. The signs are opposite. The README does not show this.
7. Current results, status rationale: four rows for Mossel Bay and Saint-Luce items say 'agrees with Davey et al. (2016) flaperon result'. Davey treat only the flaperon. The text does not apply to these rows.
8. README number 00:19:37 UTC (release time) is not in current-results.csv. The value is correct in the run configuration.
9. README number 41 items (debris table) is not in current-results.csv. The value is correct (41 rows in debris-evidence-audit.csv).
10. README date 31 Jan 2017 (end of WAVERYS wave data) is not in current-results.csv. The value is correct (Mac files end 20170131).
11. README numbers 1,024 and 2,048 level draws (defect D4) are not in current-results.csv. The values are correct in final_score.py and in the pre-specification.
12. README number 36 GB (defect D6) is not in current-results.csv. The value is correct in the final-run status note.
13. README numbers 0.117 to 0.276 (defect D7) are not in current-results.csv. The range covers only 49 GlobCurrent release points of legs 1 to 7. The README does not say so.
14. Superseded list: 'kept on the researcher's instruction' gives no exact words, thread or date.
15. Earlier choices: 'bins from the researcher's method text' gives no exact words, file, thread or date.
16. README section 6 item 8: 'explicit Stokes leg (approved 11 Nov)' gives no quote in the README. The quote is only in the data inventory.

## Not checked
- Absence of later test results (S1 to S3, drifter beaching test) rests on filename search of the artifact store. It is not a search of file contents.
- Uncertainty texts that are not in the source tables were not checked: the 313 particles per class for the debris-spread rows and the 7 Nov run settings for OD-H-1107.
