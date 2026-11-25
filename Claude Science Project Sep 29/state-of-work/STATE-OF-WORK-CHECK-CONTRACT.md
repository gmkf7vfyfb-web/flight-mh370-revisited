# Independent check of a module state-of-work record (24 Nov 2026)

You are the independent checker. You did not build the record. Do not trust it. Do not edit it. Report what passes and what fails.

## Checks (all rows, not a sample, unless a row cannot be checked; then say why)
1. current-results.csv: for every row, open source_location and read the value by code. Result: match | mismatch (give both values) | source missing | not machine-readable. Check status labels: is a row marked current really the latest (look for later files on any branch or on the Mac)?
2. data-inventory.csv: for every 'not held', 'not used' or 'not published' claim, search the repo extract (all branches), the Mac file list, the artifact store, Google Drive and the recoverable-data list. Result: confirmed | refuted (give where it is held).
3. Suspected defects listed in the README or results: confirm that both values exist where stated.
4. References: for every DOI or URL in the data inventory, confirm that it resolves to the named work (Crossref for DOIs).
5. README: every number in the README must appear in current-results.csv with the same value. Every statement attributed to the researcher must be an exact quote. Flag the words 'ruling' or 'ruled' used for decisions.
6. superseded.csv: confirm each replacement exists.

## Outputs (save with save_artifacts; prefix the module slug)
- <slug>-check.csv: file, row_or_item, check_type, result (pass | fail | unverifiable), evidence (paths, values), note.
- <slug>-check-summary.md: counts per check type and result, then every fail in one line each. ASD-STE100.
No other files. No compute run longer than 10 minutes.
