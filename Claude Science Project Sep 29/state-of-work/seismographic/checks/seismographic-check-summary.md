# Seismographic module: independent check of the state-of-work record

Date: 25 November 2026. Checker: independent session. The record was not edited.

## Summary (ASD-STE100)
- All 67 values in current-results.csv match their source files. The values were read by code.
- All cited source versions are the latest versions. All SHA-256 values in the record match.
- 66 of 67 status labels are correct. SW-08 has a status that disagrees with its superseded_by field.
- The record says that the island waveforms are not kept. This is partly wrong. 22 island waveform files are in the artifact store, 12 of them full-day records of 8 March 2014.
- This is important for the blind rule (no use of 8 March 2014 records before release). The record does not list these files.
- One Mac file is misidentified as the TSB (Transportation Safety Board of Canada) report. It is the CTBTO (Comprehensive Nuclear-Test-Ban Treaty Organization) Spectrum article by McCormack (2003).
- Four README numbers do not appear in current-results.csv.
- No statement is attributed to the researcher. The words "ruling" and "ruled" do not occur.

## Counts per check type and result

| check type | pass | fail | unverifiable |
|---|---|---|---|
| README content | 0 | 1 | 0 |
| README number | 15 | 4 | 0 |
| README quote | 1 | 0 | 0 |
| README wording | 1 | 1 | 0 |
| completeness | 0 | 2 | 0 |
| inventory accuracy | 1 | 2 | 0 |
| not held / not used claim | 15 | 2 | 1 |
| reference | 14 | 0 | 2 |
| status | 66 | 1 | 0 |
| superseded replacement | 15 | 1 | 0 |
| suspected defect | 4 | 0 | 0 |
| value | 67 | 0 | 0 |
| total | 199 | 14 | 3 |

## Fails (one line each)

- SW-08 (results): status is current_with_caveats, but superseded_by is SW-05. The two fields disagree.
- Inventory row 17: "not held" is partly wrong. Full-day 8 March 2014 records of 12 island stations are in the artifact store (9 of them are in the 274 set).
- Inventory row 18: "not held" is partly wrong. 22 island waveform files are in the artifact store (12 full-day 8 March; 10 of 12 hours, 7 March 18:00 to 8 March 06:00).
- Inventory row 35: the first Raspberry Shake epoch is 2017-01-07 (AM.RED94), not 2017-01-19. The conclusion does not change.
- Inventory row 25: the Mac PDF 010803_issue2_spectrum_internet.pdf is CTBTO Spectrum Issue 2 (McCormack 2003), not the TSB report.
- Inventory: McCormack 2003, Tarvainen 2013 and Ackerley 2022 (published Swissair and aircraft seismic data) are held but not listed. SW rows are not compared with them.
- README section 4: 696 is not in current-results.csv. The count cannot be reproduced.
- README section 4: 135 is not in current-results.csv. The value is correct (register has 135 rows).
- README section 7: 976 is not in current-results.csv. The value is correct (arc file has 976 nodes).
- README section 7: 2.5 GB is not in current-results.csv.
- README sections 3 and 4: the 22 held island waveform files are not named. The blind-rule record is incomplete.
- README: the abbreviations WP7, MoU and GB are not explained at first use.
- Superseded row 9: the 12-hour island records exist as 10 separate files. The replacement (5-day downloads) is not kept, so it cannot be confirmed.
- Results: two seismograph files of 25 Nov 2026 (another session, 18:10) are not captured. One is a new F-35A seismometer test.

## Unverifiable items

- Inventory row 33: the count of 696 recoverable-data rows. The search terms are not given exactly.
- BMKG (Badan Meteorologi, Klimatologi, dan Geofisika) station and dataselect URLs: HTTP 523 (origin unreachable) on 25 November 2026.

## Method and limits

- Sources searched: repo branch file list (21 branches, 205,859 rows) and text extract; Mac list (90,589 files) and direct reads of Mac files; artifact store (18,121 artifacts, filename search with intermediates, and version table); Google Drive shared drive "MH370 Project" (12 queries); recoverable-data list (4,222 rows); web (arXiv API, FDSN service pages, BMKG help page).
- Waveform files of 8 March 2014 were opened for headers, hashes and gap counts only. No signal was evaluated.
- Points not checked: AU.XMIS distance of 5.2 km (ISL-05); the "open path" condition of ISL-03 (not a column of the source file).
- Full evidence for each row is in the check table (seismographic-check.csv).