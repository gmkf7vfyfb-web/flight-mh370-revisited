# Paper module: how to reproduce this record and the paper products (24 Nov 2026)

## Environment
- Python 3 (Claude Science `python` environment) with pandas, numpy and PyMuPDF (`pymupdf`). No Rust toolchain is needed for this module.
- The build reads only. It reads the repository text extract (all 21 branches, frozen on 24 Nov 2026), the Mac file list, the artifact store (`host.artifact_path`), and `~/Downloads` for the author drafts.
- Drive: the shared drive "MH370 Project" (id 0AIIMBW0I0YR6Uk9PVA) is searched through the Google Drive connector, from the `repl` tool. The search writes `handoff/drive_paper.json`.

## Commands that rebuild the eight files
1. In `repl`, run `search_files` on the Drive with the query `'0AIIMBW0I0YR6Uk9PVA' in ancestors and (title contains 'Draft' or 'Journal of Navigation' or 'Revisited' or 'equation' or 'JON' or 'citation' or 'reference' or 'paper' or 'Dissertation' or 'budget' or 'caption')`. Save the result list to `handoff/drive_paper.json`.
2. In the `python` kernel, run:
   - `exec(open('paper_state_build.py').read())`. This writes `paper-current-results.csv`.
   - `exec(open('paper_manifest_build.py').read())`. This writes `paper-bundle-manifest.csv`.
   - `exec(open('paper_tables_build.py').read())`. This writes the data inventory, the earlier choices, the online search log and the superseded list.
3. The README and this file are written by hand from those CSV files.

## How the paper products themselves are made (current versions)
| Product | Command or script | Inputs | Outputs | Where held |
|---|---|---|---|---|
| Generated bibliography and the October ledger | `python paper/build_citation_library.py`, then `python paper/write_citation_outputs.py` | module `*references*.bib` files; `paper/references-paper-added.bib` | `paper/references.bib`, `paper/CITATIONS-LEDGER.md` | repo |
| Master ledger of 22 Nov | personal skill `jon-citation-ledger` (helper `kernel.py`) | project text, module bibliographies, Crossref | `paper/ledger-2026-11-22/*` | repo |
| Word reference lists of 22 Nov | same skill | ledger CSV; author draft | `MH370-JON-references-currently-cited-2026-11-22.docx`, `MH370-JON-missing-citations-and-updated-references-2026-11-22.docx` | artifact store; Mac `~/Downloads` holds files of the same names with different sizes (49,905 and 70,556 bytes against 50,186 and 70,917), so they are not identical copies |
| Page budget of 23 Nov | session code (not saved as a script) | author draft; Lyne (2024); Crossref | `MH370-page-budget-2026-11-23.md`, `MH370-JON-long-reference-papers-2026-11-23.csv` | artifact only (not in ~/Downloads or the Mac inventory) |
| Equations v6 | `build_equations_v6.py` (artifact) | equations v5 files (artifacts) | `MH370-equations-JON-form-v6.docx`, `-word-paste-v6.txt`, `-navcls-v6.tex`, `equation-numbers-v5-to-v6.csv` | artifact store; the .docx also on Mac `~/Downloads` (identical, sha256 348d27f823ca) |
| Assistant PROPOSED draft v2 (superseded) | `python paper/proposed-draft/build_draft_v2.py` | `paper/REFERENCE-DRAFT.md`; run I figures | `proposed-draft-v2.tex`, `.docx` | repo |
| JON-form figures | `jon_helper.py` (personal skill `jon-figures`; newest artifact save 2781499d; 3 distinct contents in 7 saves), called by the module figure scripts, for example `jon_figures_nov14.py` and `routes_pdf_chi2_v4_changes.py` | module result tables | `-word.png` (600 dpi), `.pdf`, `-proof.png`, `-caption.txt`, `-working.png` | mostly artifact only |
| Author draft | the author, in Word, from `Flight_MH370_Revisited_Journal_of_Navigation_Template.docx` | module texts and figures | `NOV 6 DRAFT Flight MH370 Revisited.pdf` | Mac `~/Downloads`; artifact d4122e70 |

## Inputs and outputs of this record
- Inputs: the repository text extract (artifact v62b20e07), the Mac file list (artifact v32bfc887), the list of data recovered from publications (artifact v25335411), and the artifacts that are named in each CSV row.
- Outputs: `paper-README.md`, `paper-current-results.csv`, `paper-data-inventory.csv`, `paper-earlier-choices.csv`, `paper-online-search-log.csv`, `paper-bundle-manifest.csv`, `paper-reproduce.md` and `paper-superseded.csv`.
- The three build scripts (`paper_state_build.py`, `paper_manifest_build.py`, `paper_tables_build.py`) are in the workspace of this session. They are not one of the eight files. Ask for them if you need them.

## LaTeX class
- The NAV.cls class file (NAV author template, Version 1.0, 2019) is held as artifact da0d0dc3 (saved 29 Oct 2026, registered as an intermediate). No fragment has been compiled with it.

## Limits
- No model or physics was run. Each value was read from its file.
- Binary files that are not in the text extract were read from the artifact store or the Mac.
- The time needed to build the page budget of 23 Nov is not recorded. Its numbers were taken as they are written in that file.
