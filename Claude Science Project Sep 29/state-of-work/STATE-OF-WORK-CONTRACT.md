# State-of-work evidence book: contract for each module track (24 Nov 2026)

## Purpose
Record the CURRENT state of one module of the MH370 Bayesian estimation project, from files, code and data, so that the work can continue in a clean repository and another model can pick it up.

## Evidence order (decisions follow this, not instructions or memory)
1. Primary data (measured; held, or obtainable online).
2. Official reports and peer-reviewed publications.
3. Project computations reproducible from code and data in the files.
4. Assumptions: label them, and state their effect.

## Hard rules
- Memory notes are NOT a source. You may use search_memory only to find leads; every fact you record must be confirmed in a file, a publication or a dataset, and you cite that file.
- Do not use the words 'ruling', 'ruled' or 'Pete's rule'. If you cite the researcher, give his exact words with thread and date, or do not cite him. Your own decisions are labelled 'own choice: <reason>'.
- Never record 'not held', 'not published' or 'unknown' unless you searched ALL of: the repo extract (all branches), the Mac inventory, the artifact store (host.artifacts), the Google Drive shared drive 'MH370 Project' (Google Drive connector), the recoverable-data list, and the web. Write where each search stopped.
- Every number in current-results.csv is read from its source file by code, not typed. Set checked=yes only then.
- A result that reverses earlier work or a publication is flagged as a suspected defect, with both values side by side.
- No compute run longer than 10 minutes; no new physics or model runs. Propose tests instead, with an estimated cost.
- Do not push to GitHub, do not edit Pete's folders, do not message other threads. Read-only on the Mac folders.
- Hydroacoustics is LIVE and out of scope. Where your module uses hydroacoustic inputs or outputs, list them with status 'live; captured later'.
- Professional, plain language. ASD-STE100 for README.md (short sentences, one idea each; explain every abbreviation at first use).

## Inputs
- Repo extract (frozen 24 Nov, all 21 branches, text and tables up to 25 MB): artifact marker given in the task. Untar it in your workspace.
- File list of every branch with size and blob id: inside the extract (github-branch-files-2026-11-24.csv).
- Mac file list (90,589 files under ~/Downloads/mh370-*): marker given in the task. You may read those Mac paths directly (read-only).
- Data recovered from publications (merged list): marker given in the task.
- Artifact store: host.artifacts(search=...) in python; read with host.artifact_path(version_id).
- Google Drive: load skill mcp-google-drive and use the connector from repl.

## Outputs (save each with save_artifacts; filenames prefixed with the module slug)
1. <slug>-README.md: one page. What the module does; current result (few numbers with sources); data used; data held but not used; superseded items; open problems; next steps.
2. <slug>-current-results.csv: item_id, quantity, value, units, uncertainty, source_location (repo path with branch, or Mac path), commit_or_blob, date, status (current | current_with_caveats | superseded | unknown), superseded_by, how_status_was_determined, checked (yes/no).
3. <slug>-data-inventory.csv: dataset, description, origin (publication, agency, DOI or URL), held_where (repo path | Mac path | Drive file id | artifact version | not held), used_by (item_ids or 'not used'), reason_not_used, evidence_basis, action (in use | add | not usable because ... | obtain online), searched_where.
4. <slug>-earlier-choices.csv: choice, where (file:line or config key), value, effect on results, evidence_for, evidence_against, data_excluded_by_it, recommendation (keep | reopen | test), test_and_cost.
5. <slug>-online-search-log.csv: gap, query, source, date, result, stopped_where.
6. <slug>-bundle-manifest.csv: path, location (repo | Mac | Drive | artifact), size_bytes, blob_or_sha256, role (code | input | output | sample | doc), current (yes/no), bundle (include | large-file-reference | exclude), note.
7. <slug>-reproduce.md: environment (Python version and packages, Rust toolchain if used), commands that reproduce the current results and figures, which files are inputs and which are outputs.
8. <slug>-superseded.csv: old_item, location, replaced_by, date, reason.
Keep the set to these eight files. No figures.
