# End of flight: independent check of the state-of-work record (24 Nov 2026)

## Summary

- I checked all 484 rows of the results file by code. All 484 values agree with their source files.
- The status labels are correct. No later version of any source table exists.
- The record does not name the later end-of-flight figure sets (15 Nov and 20 Nov 2026). Their numbers agree with the hand-off.
- Nine "not held" or "not digitised" statements are wrong. The documents or data are held.
- The most important error: the Davey et al. (2016) 7th-arc latitude curve is already extracted from the PDF vectors and adopted (18 Oct 2026). The record says it is not digitised.
- The ATSB report of 3 Dec 2015, the ATSB update of 2 Nov 2016, the ATSB First Principles Review and the Lyne paper are held.
- The record gives the Lyne paper the year 2022. The correct year is 2024 (Journal of Navigation 77(2):201-218).
- The README says that no independent check was done. An independent review before production exists (7 Nov 2026).
- Eight README numbers are correct but are not in the results file. The check rule requires them there.
- All 11 suspected defects are confirmed at the stated places. All 89 replacements in the superseded file exist.
- All five DOIs (digital object identifiers) and four URLs resolve to the named works.

Abbreviations: ATSB = Australian Transport Safety Bureau. BTO = burst timing offset. BFO = burst frequency offset. ESS = effective sample size. DOI = digital object identifier. PDF = probability density function (or, for a file, portable document format). SD = suspected defect.

## Counts per check type and result

| check type | pass | fail | unverifiable |
|---|---|---|---|
| 1-status-later-files | 0 | 1 | 0 |
| 1-value-and-status | 484 | 0 | 0 |
| 2-not-held-claim | 13 | 9 | 4 |
| 3-suspected-defect | 11 | 0 | 0 |
| 4-reference | 8 | 1 | 0 |
| 5-readme-number | 12 | 8 | 0 |
| 5-readme-quote | 1 | 0 | 0 |
| 5-readme-statement | 0 | 1 | 0 |
| 5-ruling-words | 1 | 0 | 0 |
| 6-replacement-exists | 89 | 0 | 0 |
| total | 619 | 20 | 4 |

## Every fail (one line each)

1. Results, README, manifest: the later end-of-flight figure sets (20 Nov 2026 eof-impact-*, about 60 artifacts; 15 Nov final-run-impact-map-*) are not named. Their numbers agree with the hand-off.
2. Data inventory row 9: "curve values not extracted" is wrong. Davey Fig. 10.3 (bottom) 7th-arc latitude PDF is vector-extracted and adopted: engine/.sources/davey-2016/fig10-3-bto-bfo-latitude-pdf-vector.csv (blob 5e1922e4e2e8); artifact d9b61257.
3. Data inventory row 10: ATSB 3 Dec 2015 report "not held" is wrong. Held as artifact 5ccd966e (version 7203665a) and on the Mac under ~/Documents/ACADEMIC/.../Scanned for Excel Summary Sheet/.
4. Data inventory row 11: ATSB 2 Nov 2016 update and First Principles Review "not held" is wrong. Update on Drive (title match) and Mac ~/Documents; Review as artifact 1d6c952f and Mac ~/Documents.
5. Data inventory row 21: Lyne PDF "not held" is wrong. Held at Mac ~/Downloads/resolution/agents/alternative_redteam/sources/lyne_2024.pdf (artifact 8bd46d86) and as text artifact 6247aae3.
6. Data inventory row 23: "ATSB report text not held" is wrong. Drive holds ATSB debris examination reports 1-5 and the 2 Nov 2016 update.
7. README "Data held but not used": "7th-arc PDF curve (not digitised)" is wrong (see row 9 above). Next step 5 (digitise the curve) is already done.
8. Search log G2: "no numeric peak; curve must be digitised; curve not extracted" is wrong. README-vector.md gives median 37.433 S, 95 % interval 39.208-34.818 S, peak 0.352.
9. Search log G3: Lyne paper "not held in repo, Mac or Drive" is wrong (Mac and artifact store, as above).
10. Search log G5: ATSB 3 Dec 2015 report "not held as a file" is wrong (artifact 5ccd966e; Mac ~/Documents).
11. Data inventory row 21: the year "Lyne (2022)" is wrong. Crossref and the held PDF give 2024, Journal of Navigation 77(2):201-218, doi:10.1017/S0373463324000262. No DOI is given in the record.
12. README "Nine headline treatments": 9 is not in current-results.csv (value correct in eof-treatments.csv).
13. README "52 airliner dive and upset cases": not in current-results.csv (value correct: 52 rows in artifact 76db848a).
14. README "89 rows" superseded: not in current-results.csv (value correct).
15. README SD1 "80.18 GB": not in current-results.csv (value correct, registry 26 Oct).
16. README SD2 "about Mach 1.0": not in current-results.csv (hand-off median max Mach 0.985-0.990 for no-pilot dives).
17. README SD4 "10 T15 values": 10 is not in current-results.csv (value correct in the pre-registration).
18. README SD6 "10,306 bytes" and "10,412 bytes": not in current-results.csv (values correct).
19. README next step 4 "7 Hz" and "62 us": not in current-results.csv (values in earlier-choices.csv and eof-spec.json).
20. README "No independent check has been done": incomplete. An independent pre-production review exists (artifact 6ed3a13c version 21b5528c, verdict NO-GO, findings fixed or declared). No check of the final outputs was found.

## Unverifiable items

- end-of-flight-online-search-log.csv | G5 "no published spread found" (log-on lag sd): A "not published" claim about a quantity cannot be closed by file search; no source for the sd was found in the spec (eof-spec.json line 190 says "sd 42 s has no source").
- end-of-flight-earlier-choices.csv | row 8 "No published frequency for log-on causes": not closable by file search; no counter-source found
- end-of-flight-earlier-choices.csv | row 29 "Geometry not published" (Ocean Infinity 2025-26 polygons): no official polygon found in repo, Mac list, Drive or artifact store (artifact caption_vessel_tracks_2026-10-17.geojson is a project inference)
- end-of-flight-superseded.csv | row 82 First-round Nov 8 figure candidates "not in repo (README: not included in this folder)": Nov 8 EOF output/README.md does not contain the words "not included"; line 14 says only that request/03 rejected the first round. File names of the candidates are not given, so absence cannot be tested.

## Key assumptions and modelling choices of this check

- Weighted quantiles: inverse of the cumulative normalised weight with linear interpolation (own choice). The lower-step quantile gives the same values at the precision the record reports.
- Value match: exact string, or equal after rounding the source to the decimals of the record (own choice).
- Searched-area totals (EOF-R481 to EOF-R484): the record values are reproduced only with 1 degree = 111.12 km (60 NM). With the mean Earth radius 6,371.0 km (the radius Nov 8 code/eofmaps.py uses for distances), the totals are 0.13 % larger (Ocean Infinity 2025-26: 7,571 km2, equal to the published value). Marked pass; the convention is not stated in the record.
- Rule 5: clock times, dates, item-ID ranges, hashes, list numbers and citation years are not counted as README numbers (own choice).
- "Not held" searches covered: repo extract (21 branches), the Mac file list, direct reads of Mac paths named in the recoverable-data list (including ~/Documents and ~/Downloads/resolution, outside the Mac list), the artifact store, Google Drive (all files the connector sees, including the shared drive MH370 Project) and the recoverable-data list. The external archive drive was not reachable.
- Two ATSB URLs timed out on direct request. They are confirmed through the web search index only.
- Data rows are numbered from 1, header excluded.
