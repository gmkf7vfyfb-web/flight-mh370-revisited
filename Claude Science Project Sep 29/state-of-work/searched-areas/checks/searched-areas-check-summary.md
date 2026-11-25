# Searched areas: independent check of the state-of-work record (24 Nov 2026)

Checker: independent session. The record was not edited. Inputs: repo extract of 24 Nov 2026 (21 branches), Mac file list (90,589 files), artifact store, Google Drive shared drive 'MH370 Project', recoverable-data list, Crossref, and the web.

## Summary
Abbreviations: ATSB = Australian Transport Safety Bureau; GA = Geoscience Australia; OI = Ocean Infinity; FPR = ATSB First Principles Review (2016); MOT = Malaysia Ministry of Transport.

- All 146 values in current-results.csv match their source files. 118 come from five artifacts. 28 come from repository files. Rounded values match at the stated precision.
- All 146 status labels are supported. No later file replaces a row marked current.
- All cited blob ids match the branch file list. All cited artifact versions are the latest versions.
- Four negative claims are wrong. The most important one: two of the three 'lost' inputs of the 22 Nov computation are in the artifact store under other names.
- Suspected defect 8 in the README is overstated for the same reason. The other eight suspected defects have both values where stated.
- 16 numbers in the README are not in current-results.csv. They are input or source values. Each one exists in a source file.
- current-results.csv attributes decisions to the researcher without his words (116 rows).
- One superseded row names a replacement that was never made.

## Counts per check type
| Check | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1. Status label | 146 | 0 | 0 |
| 1. Value against source file | 146 | 0 | 0 |
| 2. Not held / not used / not published | 21 | 4 | 0 |
| 3. Suspected defects | 8 | 1 | 0 |
| 4. DOI and URL | 14 | 0 | 1 |
| 5. README numbers | 31 | 16 | 0 |
| 5. Researcher attributions | 2 | 1 | 0 |
| 5. Words ruling / ruled | 2 | 0 | 0 |
| 6. Superseded replacements | 23 | 1 | 0 |
| Total | 393 | 23 | 1 |

## Every fail (one line each)
- Inventory row 20 (MOT updates): 'online only' is wrong. Artifacts 6b42aa9c, 02742e37 and ed004e8e hold the statements (7,571 km2; 7,428.54 km2).
- Inventory row 33 (inputs of the 22 Nov computation): 'not held' is wrong for oi.geojson (artifact a14412d9, same feature ids) and node_lik.csv (artifact f995c73d, same columns, tag d35, 140 nodes). arc7.csv has a probable repo equivalent (Nov 8 EOF output/data/arc7-001929-sea-level.csv; columns need renaming).
- Inventory row 35 (legacy search evidence package): 'not used' is wrong for search_footprints.geojson. The same blob 45184f2fae7f is the input of build_oi_2025_layer.py and score_run_j.py (the Ocean Infinity 2025-26 layer). Row 17 says it is in use.
- Bundle manifest: holland-region-arrival-windows-planning-2026-11-24.csv is marked 'not in repo, not on Mac'. An identical file (same SHA-256) is on the Mac in mh370-exchange/hydroacoustics/work-orders-2026-11-22/.
- README suspected defect 8: 'not found anywhere' is overstated. See inventory row 33. A rebuild looks possible after renaming the inputs.
- README number 112,000: not in current-results.csv; value exists in sources ledger line 274 (OI 29 May 2018 statement).
- README number 7,571: not in current-results.csv; value exists in MOT artifacts 6b42aa9c, ed004e8e; run.toml line 49.
- README number 606.7: not in current-results.csv; value exists in FPR artifact 5b08ea64 printed p. 13 table.
- README number 119.29: not in current-results.csv; value exists in FPR artifact 5b08ea64 printed p. 13 table.
- README number 9,696.9: not in current-results.csv; value exists in run.toml line 49.
- README number 0.7808: not in current-results.csv; value exists in run.toml / ocean-infinity-2025.toml line 32.
- README number 9,363.6: not in current-results.csv; value exists in sources ledger line 185.
- README number 0.8086: not in current-results.csv; value is derived: 7571 / 9363.6 = 0.80856.
- README number 6,072: not in current-results.csv; value exists in build_oi_2025_layer.py line 11.
- README number 6,122: not in current-results.csv; value exists in results/decision-2026-27-prelim/README.md line 11.
- README number 771.41: not in current-results.csv; value exists in lib.rs line 50.
- README number 769.3: not in current-results.csv; value exists in sources ledger line 120.
- README number 860: not in current-results.csv; value exists in sources ledger line 29 (ATSB).
- README number 33.2 S 95.3 E: not in current-results.csv; value exists in sources ledger line 220 (33.177 S 95.300 E).
- README number 43 (contacts): not in current-results.csv; value exists in artifact db0ff696, 43 features.
- README number 5-10 min CPU: not in current-results.csv; it is a run-time estimate with no source.
- current-results.csv: 116 rows say 'set by the researcher' or 'researcher request' without his words. The exact words exist in thread 'Searched Areas Results Section Update' and are quoted correctly in earlier-choices.csv.
- superseded.csv row 10 (supplement and A1-branch columns on v1 fields): the stated replacement (re-score on spatial-fields-v2) was not made.

## Unverifiable
- Inventory row 10 URL https://www.atsb.gov.au/investigations/ae-2014-054: the server did not answer (two time-outs). The web index shows the report at other ATSB paths.

## Other observations (not fails)
- Inventory row 8 cites repo file fs_MH370_Phase_2_contacts.json as the holding. That file is service metadata only (0 features). The 43 contacts are in artifact db0ff696.
- The repo holds ISO Sept 28 Status/inputs/search-coverage/samples/gh/data_holidays.geojson. It has four rectangular 'ATSB 2022 Data Review' holiday boxes with round coordinates. They are schematic, not data. The record does not mention them.
- README defect 1 quotes the novelty claim as "not applied to MH370". The source words are "has not been applied to MH370 within a full BTO/BFO particle-filter posterior" (BTO = burst timing offset; BFO = burst frequency offset).
- Three later 24 Nov artifacts (fe6fcd2d, 42ed5bb0, af5a6b0f) are not in current-results.csv. They give other quantities, so no status label is wrong.

## Limits of this check
- 'Not held' searches for files used file names and titles. A copy under a different name can be missed, except where content was compared (rows 20 and 33, the manifest file).
- 'Not published' claims (inventory rows 15 and 21) were tested with one web search each, not exhaustively. These results are provisional.
- The 284 other manifest rows marked 'not in repo, not on Mac' were confirmed by file name only.
- No compute run was longer than 10 minutes. No model was re-run.

Detailed rows: searched-areas-check.csv (one row per check, with paths and values).