# Citation ledger of 22 November 2026

This folder holds the master citation ledger written on 22 November 2026. It is added as new files.
The earlier ledger (`paper/CITATIONS-LEDGER.md`, 278 entries, 12 October 2026) and the generated `paper/references.bib` are not changed.

## Files

| File | Content |
|---|---|
| `CITATIONS-LEDGER-2026-11-22.md` | Report: counts, tiers, grades, verification classes, entries that need a check, and the library table. |
| `MH370-citation-ledger-2026-11-22.csv` | The 1,153 entries with all fields (key, other keys, tier, grade, verification, reference text, DOI, notes). |
| `references-ledger-2026-11-22.bib` | BibTeX for the same 1,153 entries. |
| `MH370-citation-candidates-tier3-2026-11-22.csv` | Search candidates that nobody has read (tier 3). They are not in the ledger. |
| `MH370-citation-mentions-unresolved-2026-11-22.csv` | Mentions in project text that could not be turned into one identifiable source. |

## Rules for use

- The `.bib` file is in this sub-folder on purpose. `paper/build_citation_library.py` reads the `.bib` files directly in `paper/` and not those in sub-folders, so it does not read this file. Do not move the file into `paper/` without checking that script first.
- DOI means digital object identifier. A DOI that resolves shows that the record exists and that its title agrees with ours. It does not show that the work supports the claim it is cited for.
- Tier 1: cited in project outputs, or named in project text as a source the work uses. Tier 2: consulted in the hydroacoustic literature review, or found as a DOI in working files.
- Grades and tiers were assigned by rule from entry type, publisher, URL and author. Confirm them before use.
- Entries marked INCOMPLETE in the notes column give an organisation and a title but no date, number or URL. Complete them before they enter the paper.
- Not mined for this ledger: Pete's Google Drive, the `deskstar` machine, and chunk 9 of `paper/REFERENCE-DRAFT.md`.
- Reference length (printed pages) was not measured.

Committed on 22 November 2026 at Pete's request, on branch `claude-science-sep29`.
