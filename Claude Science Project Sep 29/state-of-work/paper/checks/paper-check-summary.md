# Paper module: independent check of the state-of-work record (24 Nov 2026)

Checker: independent session. The record was not edited. Detail for every item is in paper-check.csv.

Row codes (PAP-, RES-, DEF-, D, CH-, S) are the row identifiers of the record files. DEF rows are the suspected defects of the README. D rows are data-inventory rows, numbered from D0. CH rows are earlier-choice rows. S rows are superseded rows, numbered from S0.

## Summary
- I checked all 53 rows of paper-current-results.csv against their source files by code.
- 48 rows agree with their sources. 2 rows have a value or provenance error (PAP-15, RES-11). 3 rows have no source (RES-09, RES-32, RES-33).
- Two rows that agree in value have a wrong note: PAP-03 (open sections are understated) and RES-12 (the 93 % in engine/status.md is not an overlap with Davey).
- I checked every "not held", "not used" and "not published" claim in the data inventory. I also checked such claims where they occur in the README, the earlier choices and the reproduce file.
- Two "not held" claims are wrong. The NAV.cls LaTeX template (the journal class file) is in the artifact store. Three of the four "missing" dataset DOIs (Digital Object Identifiers) are in the citation ledger.
- Equations version 6 is not "in the artifact store only". The Mac holds an identical copy.
- 11 of 13 suspected defects are confirmed. DEF-02 and DEF-10 contain wrong statements.
- All 6 DOIs and URLs (web addresses) in the inventory resolve to the named work.
- The README has no researcher quotations. The words "ruling" and "ruled" do not occur in the record.
- All 15 replacements in paper-superseded.csv exist.

## Counts per check type and result
| Check | Pass | Fail | Unverifiable |
|---|---|---|---|
| 1 status latest | 1 | 0 | 0 |
| 1 value vs source | 48 | 4 | 3 |
| 2 not-held/not-used claim | 13 | 6 | 1 |
| 3 suspected defect | 11 | 2 | 0 |
| 4 reference resolves | 6 | 0 | 0 |
| 5 README | 20 | 4 | 0 |
| 6 superseded replacement exists | 15 | 0 | 0 |
| Total | 114 | 16 | 4 |

Check types: 1 = value read from source (and status is latest); 2 = "not held / not used" claim; 3 = suspected defect; 4 = reference resolves; 5 = README numbers, quotations and wording; 6 = superseded item has a replacement.

## Every fail (one line each)
1. paper-current-results.csv / PAP-03 (completeness): Record lists five placeholder sections. Section 5 (Discussion) is also notes only, and the draft has no reference list (template placeholder). The README count "five sections" understates the open text.
2. paper-current-results.csv / PAP-15: Provenance wrong: id, "latest of 3 saves" and date 2026-11-23 do not match the store. Same wrong id ec26a18b in paper-earlier-choices.csv CH-05 and paper-reproduce.md.
3. paper-current-results.csv / RES-11: Record value support "26.5-37.5 S" mismatches source "29.5 to 37.5 S". 26.5-37.5 is the "Headline, Australian ratio 0.5" variant (README line 35). Maximum 33.5 S matches.
4. paper-current-results.csv / RES-12 (how_status claim): Record says "engine/status.md gives overlap 93%". 93 % is seed stability, not overlap with Davey. status.md gives 71 % (base) and 81 % (a variant), the source of the draft 81 %.
5. paper-data-inventory.csv / D4 nav.cls LaTeX template: not held: REFUTED. Same wrong claim in paper-earlier-choices.csv CH-21 ("nav.cls not held") and in the search log.
6. paper-data-inventory.csv / D12 count "citation-ledger.md (6 files)": Count 6 not reproduced; 5 exact-title files (provisional: Drive title search).
7. paper-data-inventory.csv / D13 4 dataset DOIs not in ledger (217 of 221 present): REFUTED for 3 of 4 named DOIs. 217 came from matching whole cell strings with suffix text.
8. paper-README.md / PAP-13 / Current state: equations v6 "in the artifact store only": REFUTED: the Mac holds an identical copy (also v3, v4, v5). paper-reproduce.md "artifact only" for equations v6 is wrong for the .docx.
9. paper-earlier-choices.csv / CH-21 nav.cls not held: REFUTED (same as D4)
10. paper-earlier-choices.csv / CH-06 helper save dates "Nov 22 helper differs from Nov 9/23": No 9 Nov or 23 Nov save exists.
11. paper-README.md / DEF-02: Both values exist (40, 41), but the README and RES-03 say the draft's own grade counts sum to 41. They sum to 40. The defect is that the draft omits the one "no conclusive evidence" item of the audit.
12. paper-README.md / DEF-10: "one save is different from the others" is wrong (all three differ). "JON-RULES.md does not give the ... Times and dpi settings" is wrong in part: it gives Times New Roman and the publisher dpi values; it lacks 127 mm and the 600 dpi / 8 pt figure settings. Mac also holds 2 copies of jon_helper.py.
13. paper-README.md / "50 of the 53 rows were checked ... 3 rows have no source that we could find (RES-09, RES-32, RES-33)": Only RES-09 was searched. RES-32 was not searched (out of scope) and RES-33 was not searched. "no source that we could find" misstates both.
14. paper-README.md / DEF-02 40 / 41: Statement "its own grade counts add up to 41" contradicts the draft (sum 40).
15. paper-README.md / DEF-12 00:19:27, 00:19:38, 00:19:29, 00:19:37: README numbers not in current-results.csv (contract check 5).
16. paper-README.md / DEF-13 years 2015/2016/2014 and Colledge: README numbers not in current-results.csv (bibliographic years; contract check 5).

## Scope and limits
- I checked the 8 record files under contract checks 1 to 6. The check contract has no check type for paper-bundle-manifest.csv (295 KB), the online search log or the reproduce commands. I did not verify those row by row. I checked only the "not held" claims in them (CH-06, CH-21, and the reproduce "artifact only" lines).
- Searches for missing sources (RES-09, RES-33) used text files (.md, .txt, .csv, .json) in the artifact store and the repository extract. Binary files were not searched. These two results are provisional.
- Drive searches used titles (and full text for "navcls"). The Drive count for D12 depends on the search engine.
- The proof-figure counts (PAP-16) depend on the artifact visibility filter. With intermediate files included the counts are 322 and 238, not 320 and 236.
- No model or physics run. No compute run longer than 10 minutes.
