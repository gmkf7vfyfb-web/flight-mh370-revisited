# Paper module: state of work (24 November 2026)

Scope: the paper for The Journal of Navigation (JON). This covers the drafts, section texts, equations documents, figure rules and scripts, the citation ledger, the reference lists and the page budget. Sources: repository branch `claude-science-sep29` (head 88631de) and 20 other branches, the artifact store, the Mac, and the Google Drive shared drive "MH370 Project". Hydroacoustics is live and is not in this record ("live; captured later").

## What the module does
- It holds the author draft and the material that supports it.
- It keeps the JON author rules in `paper/JON-RULES.md`.
- It builds the citation ledger and the reference lists.
- It records the result that each statement in the paper uses.

## Current state (values read by code; see paper-current-results.csv)
- The newest author draft is "NOV 6 DRAFT Flight MH370 Revisited.pdf". It was exported on 22 Nov 2026 and has 25 pages (PAP-01). It is newer in content than the "NOV 12 Snapshot" Word file.
- Seven parts of the draft are only headings, notes or template text. These are sections 3.7, 4.3, 4.5, 4.6 and 4.7, section 5 (notes only) and the reference list (template entry). The abstract is placeholder text (PAP-03).
- The draft cites 74 references, which is 5.00 Word pages. With the proposed additions there are 114 references, which is 7.97 Word pages (PAP-04, PAP-05).
- The master citation ledger has 1,153 entries. Of these, 802 have verified metadata and 295 are not verified (PAP-06, PAP-07).
- The newest equations document is version 6, with 68 numbered equations. It is in the artifact store, and an identical copy is on the Mac in `~/Downloads`. The repository has only version 4 (PAP-13, PAP-14).
- The end-of-flight, chi-squared, satellite-count and tension statements in the draft agree with their source tables (RES-01 to RES-07, RES-13 to RES-22).
- 52 of the 55 rows were checked against a source file. Three rows are not checked. For RES-09 we searched for a source and found none. RES-32 (hydroacoustics) was not searched because it is out of scope. RES-33 (Pléiades) was not traced in this pass.

## Suspected defects (both values are given in the CSV files)
1. DEF-01: The draft gives 81 % overlap with Davey et al. (2016), Fig. 10.3. The current value is 0.825, against the vector-recovered curve (RES-12).
2. DEF-02: Section 2.3 of the draft says 40 debris items were assessed (21 plus 19). The grade counts in section 3.4 add up to 41, which agrees with the audit table. Section 2.3 leaves out one item (RES-03).
3. DEF-03: The item set changes in the drift text. Section 3.4 says 39 items and section 4.4 says 35 items. Some of the values come from the 20-item headline table (RES-05, RES-10, RES-36).
4. DEF-04: Equation (35) of version 6 gives a mean discovery delay of 60 days. The scorer and the draft use 20 days (RES-30).
5. DEF-05: The draft says the radar standard deviation is 5.0 NM (nautical miles). The configuration uses 3.0 NM and 1.5 NM in some places, plus a 10 % outlier term (RES-23).
6. DEF-06: The searched-area table in the draft uses 0.9 for the other campaigns. The replacement text of 22 Nov uses 0.95 (RES-27).
7. DEF-07: The draft gives the drift domain as 15–150 E. The handover file gives 15–160 E (RES-29).
8. DEF-08: The generated `references.bib` has 280 entries. The generated `CITATIONS-LEDGER.md` says 278 (PAP-11).
9. DEF-09: The draft compares chi-squared values that were computed with different noise levels (7 Hz and 4.32 Hz) (RES-14).
10. DEF-10: There is no single figure helper in the repository. The store holds seven saves of `jon_helper.py` with three different contents. The newest save has the same content as the 9 Nov save and the personal skill "jon-figures". Two copies are also on the Mac. `JON-RULES.md` gives Times New Roman and the publisher dpi (dots per inch) values, but it does not give the 127 mm width or the 600 dpi and 8 pt settings that the helper uses (PAP-15).
11. DEF-11: Most paper inputs are artifacts only. 236 of the 320 JON-form figure proofs are not in the repository or on the Mac (PAP-16).
12. DEF-12: Section 4.2 of the draft gives the times 00:19:27 and 00:19:38. Elsewhere the draft gives 00:19:29 and 00:19:37 (RES-37).
13. DEF-13: The draft gives some years and names wrongly. For example, "Davey et al. (2015)" should be 2016, and "Ashton … College … (2014)" should be "Colledge" and 2015. These are listed in artifact a4fe14fa but are not yet corrected in the draft (RES-38).

## Data held but not used
These are the NOV 12 Snapshot draft, the Drive citation ledgers of Sept 2026, 1,232 tier-3 candidates, 402 unresolved mentions, and the paper drafts from before the project (paper-data-inventory.csv).

## Superseded
These are the assistant PROPOSED draft and `PAPER-BUDGET.md` (both built on run I), the 278-entry ledger, equations versions 1–5, and the earlier author drafts (paper-superseded.csv).

## Open problems and next steps
1. Fix DEF-01 to DEF-13 in the draft text.
2. Choose one debris item set. Then take all the drift values in the draft from the tables for that set.
3. Commit the following to `paper/`: equations version 6, the NAV.cls class file (held as artifact da0d0dc3), the reference lists of 22 Nov, the page budget of 23 Nov, one figure helper, and the figures that the draft uses.
4. Ask the Editorial Office (journal@rin.org.uk) if the references count toward the 20 pages. Measure the figure width in a current issue.
5. Find the source of the 99 % areas in the draft (528,000 and 396,000 km²).
