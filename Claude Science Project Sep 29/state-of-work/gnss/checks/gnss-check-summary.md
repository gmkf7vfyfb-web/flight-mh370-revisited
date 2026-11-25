# GNSS module: independent check of the state-of-work record (24 November 2026)

Abbreviations: GNSS = Global Navigation Satellite System. README = the record's summary file. DOI = Digital Object Identifier. URL = web address. CBAY = GNSS station at Campbell Bay, Great Nicobar. UMLH = GNSS station near Banda Aceh. HKOH, HKNP = Hong Kong GNSS stations. SuGAr = Sumatran GPS Array. ATC = air traffic control. FTP = File Transfer Protocol.

## Scope
- I checked all 54 rows of gnss-current-results.csv. I read each value from its source file by code.
- I checked all 23 'not held', 'not used' or 'held only in' claims in gnss-data-inventory.csv (16 rows).
- I searched the repo extract (21 branches), the Mac file list, the Documents/mh370-gnss folder, the artifact store, the Google Drive shared drive 'MH370 Project', the recoverable-data list and the web.
- I checked the 6 suspected defects in the README.
- I checked 5 DOIs with Crossref and 9 URLs.
- I checked the README numbers and the researcher quotations, and I looked for the words 'ruling' and 'ruled'.
- I checked that all 9 replacements in gnss-superseded.csv exist.
- I did not edit the record.

## Counts
| Check | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1 status label | 54 | 0 | 0 |
| 1 value vs source | 54 | 0 | 0 |
| 2 inventory consistency | 0 | 1 | 0 |
| 2 not held/not used claim | 21 | 2 | 0 |
| 3 suspected defect | 5 | 1 | 0 |
| 4 reference | 13 | 1 | 1 |
| 5 README number | 13 | 4 | 0 |
| 5 README statement | 0 | 1 | 0 |
| 5 researcher quote | 1 | 0 | 0 |
| 5 ruling words | 1 | 0 | 0 |
| 6 replacement exists | 9 | 0 | 0 |
| Total | 171 | 10 | 1 |

## Fails (one line each)
1. Inventory row 23 (ATC-Caption-2025 v2) says 'not used by project results'. This is false. The repo branch claude-science-sep29 uses it in results/n571-traffic-oct11/ (README.md line 3 and n571-traffic-1825-1839.csv). The README repeats the error.
2. Inventory row 33 (Silber et al. 2024) says it is held in the recoverable-data list only. This is false. The artifact store holds Silber2024.pdf (version e84b186a), Silber2024.txt and six extracted tables (frame 07b34b25).
3. Inventory row 15 (CBAY coordinates) lists used_by GNSS-R08c. GNSS-R08c is UMLH. The CBAY row is GNSS-R08b.
4. README defect 2 gives the Hong Kong pressure-to-true offset as about 570 m. The held file hk-mh371-control-signal-tests.csv (version ad8738e4) gives 592-599 m for all five stations. I found 570 m in no source file (searched: the Hong Kong test file, CONTROL-CANDIDATES.md, and store text files of 3-6 Nov).
5. Inventory row 30 (Wen, Shi and Li 2026) says 'title and DOI only'. No DOI is recorded. The repo citation ledger of 22 Nov lists the item as a memory fragment that needs identification. A web search found no such paper.
6. README gives the Fresnel radius as about 100-280 m. This range is not in current-results.csv. No checked file gives 280 m; the proposal gives 100-250 m.
7. README number 570 m is not in current-results.csv (same error as defect 2).
8. README CBAY numbers (7.05/93.93, 7.005/93.937, 5.06 km) are not in current-results.csv. The values themselves are correct.
9. README counts (24 and 16 seeds, 12 Hong Kong stations, ten other 30 s files) are not in current-results.csv. The values agree with their sources. Minor.
10. README says no Hong Kong ray came close enough to test detection. HKOH true-altitude miss is 104 m. Its Fresnel radius is 101.8 m (external station-ranking.csv). The module event criterion is Fresnel radius + 10 m (about 112 m). By that criterion HKOH is an event geometry. Provisional: the Fresnel radius is from pressure-altitude geometry.

## Other findings (not fails)
- All 54 values in current-results.csv agree with their source files (code comparison). All cited versions are the latest versions. No later file exists in the store, the repo (21 branches) or the Mac lists.
- GNSS-R11 gives the refracted ray height (43,479.5 ft). The geometric height on the same crossing is 43,085.2 ft. Geometric is the stated primary case. The paired altitude is 35,000 ft, so there is no event.
- GNSS-R09 states a window of 20:30-22:45 UTC. The G12 first crossing in the source is 20:22:38 UTC.
- GNSS-R06b and GNSS-R07b repeat the status text of R06a and R07a (copy errors in the text, not in the values).
- GNSS-R21 says 'mean of 3 stations'. The source file has no station column, so this cannot be checked.
- Inventory row 8 says that IGRA v2 (Integrated Global Radiosonde Archive) was not searched, but its searched_where column lists the web. The 'not held' claim is correct.
- Inventory row 34: arc_line_of_sight.py is on branch hypothesis/hydroacoustics, not on claude-science-sep29.
- Superseded row 8 cites messages 410 and 418. The correction is in messages 412 and 416 of session ad232692.
- The Mac copy of station-visibility.csv does not have the two PBRI rows that the artifact has. The CBAY values are the same.
- The SuGAr FTP address ftp://eos.ntu.edu.sg/SugarData did not resolve from the sandbox. Feng et al. (2015) print this address. Later papers give ftp://ftp.earthobservatory.sg/SugarData.

## Limits of this check
- The Google Drive check used 28 keyword queries, not a full listing of the drive.
- The Gahalaut et al. (2008) full text is closed access. I read the CBAY table values from the publisher page through web search.
- For README numbers, I did not check dates, version identifiers, list numbers, abbreviation definitions or time estimates for future work.
- Full evidence for each item is in gnss-check.csv.
