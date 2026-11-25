# Pléiades state-of-work record: independent check (24 November 2026)

Checker: independent. The record was not edited. Contract: STATE-OF-WORK-CHECK-CONTRACT.md (24 Nov 2026).

## Summary
- I checked all 171 rows of the current-results file.
- For each row, I read the value from its source file by code.
- 169 of 171 values agree with their source. 2 values fail.
- 1 row gives the wrong checksum for its source file.
- 2 rows have the status "current with caveats", but a later product exists.
- I checked all "not held", "not used" and "not published" claims in all eight files (26 claims).
- 9 of the 26 claims are wrong. The record says that some data are not held, but the project holds them.
- Data that the record says is not held are: cosmo-tracks.csv, the old release tables, the 2014 orbit element sets (TLE: two-line element sets) for Pléiades-1A and COSMO-SkyMed.
- 1 suspected defect compares two values from different estimators.
- All 5 DOIs (digital object identifiers) and 2 URLs resolve to the named works.
- All 23 replacements in the superseded list exist.

## Counts per check type and result

| Check type | Pass | Fail | Unverifiable |
|---|---|---|---|
| C1 provenance | 170 | 1 | 0 |
| C1 quote | 0 | 1 | 0 |
| C1 status | 169 | 2 | 0 |
| C1 value | 169 | 2 | 0 |
| C2 not-held/not-used claim | 17 | 9 | 0 |
| C3 suspected defect | 7 | 1 | 0 |
| C4 reference | 7 | 0 | 3 |
| C5 README | 15 | 2 | 0 |
| C6 replacement | 23 | 0 | 0 |
| Total | 577 | 18 | 3 |

Check types: C1 = current-results rows (value, provenance, status, quote); C2 = not-held / not-used / not-published claims; C3 = suspected defects; C4 = DOIs and URLs; C5 = README numbers, quotes, words; C6 = superseded replacements.

## Every fail, one line each

1. [C1 provenance] PL-SF-01: the row cites the .toml file but gives the sha256 of the .f32 file (044a4d1a...). The .toml sha256 is f71216d5...
2. [C1 value] PL-RJ-NC: label says "largest share, any cell". The value 1.32e-06 is the largest at the headline setting only. The largest in the file is 1.6245e-05 (setting gcrel-0, cell D0 x C1).
3. [C1 status] PL-D39-A90: status "current with caveats" is wrong. A later product of the same quantity exists: drift35 (35 items, 20-22 Nov) and panel (b) CSV v29484a76 (22 Nov).
4. [C1 status] PL-D39-SRCH: same status error as PL-D39-A90.
5. [C1 value] PL-CMP-CSIRO-RJ: record gives 30.7 NM. Recomputed distance is 30.75 NM (sphere) or 30.81 NM (WGS84 ellipsoid). Both round to 30.8 NM.
6. [C1 quote] Current-results, how-status text of PL-D39-* and PL-D20-*: the quote "not the final result" is not in the cited captions (v9e7539aa, v0bef70c2). Those captions say "the result is not final". The quoted phrase is in the close-up captions (vcbe79869, v7375f189).
7. [C2 not-held/not-used claim] Data inventory row 9: "not held" is wrong in part. cosmo-tracks.csv is held as artifact v644f142e; its sha256 (cced4a95...) equals data-manifest.md:88. The old-box release tables are held as artifacts v19364d56 and v7a31b36c. The wide-box tables were not found.
8. [C2 not-held/not-used claim] Data inventory row 19: "comparison only" is wrong. The prior-work BRAN2016 grid is read by s11_western_reach.py:69 and rerun_reference.py:237. It gives the superseded rows PL-S11-30 and PL-S11-103.
9. [C2 not-held/not-used claim] Data inventory row 25: "not held; obtain online" is wrong. The repo file results/satellite-coverage-2014-03/data/tle-2014-03.csv holds Space-Track element sets for Pléiades-1A (85 sets) and COSMO-SkyMed 1-4 (84-94 sets each), 1-28 Mar 2014. Only the Mac list was searched.
10. [C2 not-held/not-used claim] README "held but not used": BRAN2016 prior-work tables. Wrong in part: the superseded rows PL-S11-* use them (see line 8).
11. [C2 not-held/not-used claim] README "held but not used": searched-area columns. Wrong: the record's own rows PL-PB-SRCH, PL-D39-SRCH, PL-POS-D0 and PL-RC0-* use searched-area data.
12. [C2 not-held/not-used claim] README line 48 "release tables (not held)". Wrong in part (see line 7).
13. [C2 not-held/not-used claim] Reproduce step 1 "release tables (not held)". Wrong in part (see line 7).
14. [C2 not-held/not-used claim] Reproduce, two-epoch test: "cosmo-tracks.csv (not held)" is wrong. Artifact v644f142e is that file (sha256 equals data-manifest.md:88).
15. [C2 not-held/not-used claim] Earlier choices row 21 "tables ... not held". Wrong in part (see line 7).
16. [C3 suspected defect] README defect 1 pairs two different estimators. 2,517 is the run J total (all strata, 7 Hz). 1,741 is the supplement "production alone" value (4.3177 Hz). The source (run-j-supplement/README.md:40-41) compares 1,741 with 2,503 (production alone, 7 Hz).
17. [C5 README] README numbers 17,973,019 and 17,973,396 bytes are not in current-results.csv. The values are correct (Drive metadata; data-manifest.md:14).
18. [C5 README] README does not explain these abbreviations at first use: D0, D5, D7, D10, F1-F4, A1-branch, the PL-* item codes, CSIRO (builder contract rule; outside the six checks).

## Limits of this check
- Drive searches used titles and full text. They do not list every file of the shared drive.
- I did not fetch the CSIRO 2017 press release from the web. No URL is given for it.
- I did not check the date column of current-results.
- The bundle manifest is not one of the six checks. An automatic test matched 371 of its 1,597 rows to the branch and Mac lists, with no size or blob mismatch. 1,178 rows could not be matched, because their location field gives "+20 branches". The other 48 rows (43 of them artifact rows) were not tested.
- I did not run any model. No compute ran longer than 10 minutes.
- Three references give an agency name without a DOI or URL. I could not check them.

## Observation (not counted)
- The Pléiades brief (threads/master-prompts/pleiades.md, header) has a standing rule on labels, dated 22 Oct 2026. The rule says that a label such as "not held" needs the researcher's approval.
- The record uses "not held" in 10 places (data inventory 5, earlier choices 2, reproduce 2, README 1). I found no approval for these labels in the record.
- Artifact filenames that contain a restricted word are described in the record, not named. Example: pleiades-conditional-ruled-core.csv is given as "Pleiades conditional on the final end-of-flight core". The version id is correct, so each file can be found.