# State of the work, 24-25 November 2026

This folder records the current state of each module of the MH370 Bayesian estimation project. It was built from result files, code and data, not from memory notes. Hydroacoustics is not included: that work is still running and will be recorded when it stops.

## Summary (ASD-STE100)

- Each module has one folder with nine files and a checks folder. The seismographic record was added on 25 November 2026.
- An independent checker checked every record. The builder then corrected the record. The checker checked the corrections. This was done twice.
- Technical decisions in these records follow data and evidence.
- Three small items are still open (section 4).
- Each record states its limits (section 5). Values found with limited searches are provisional.

## 1. Files in each module folder

| File | Content |
|---|---|
| <module>-README.md | One page: what the module does, current result, data used and not used, superseded items, open problems, next steps |
| <module>-current-results.csv | Each current result, its value, source file, commit or blob, status and how the status was found; checked = yes means read from the file by code |
| <module>-data-inventory.csv | Each data set: origin, where it is held, which results use it, and why it is not used if so |
| <module>-earlier-choices.csv | Choices that fixed a value or left data out, with evidence for and against, and a recommendation |
| <module>-online-search-log.csv | Searches for missing data and where each stopped |
| <module>-bundle-manifest.csv | Every file of the module (repo, Mac, Drive, artifact store) with size, checksum or blob, role, and whether it belongs in a bundle |
| <module>-reproduce.md | Environment and commands to reproduce the current results |
| <module>-superseded.csv | Older results and what replaced them |
| <module>-corrections.csv | Each check failure and how it was fixed or why it was rejected |
| checks/ | The checker's files: first check, re-check 1, re-check 2 |

Rules for builders and checkers: [STATE-OF-WORK-CONTRACT.md](STATE-OF-WORK-CONTRACT.md) and [STATE-OF-WORK-CHECK-CONTRACT.md](STATE-OF-WORK-CHECK-CONTRACT.md). The artifact version of every file is in [artifact-versions.csv](artifact-versions.csv). The repository extract used was frozen at commit 88631de302a3 of branch claude-science-sep29 on 24 Nov 2026.

## 2. Results of the checks

| Module | First check: pass / fail / could not check | Re-check 1: pass / fail | Re-check 2: pass / fail |
|---|---|---|---|
| Core | 711 / 23 / 1 | 49 / 4 | 5 / 0 |
| End of flight | 619 / 20 / 4 | 563 / 3 | 3 / 1 |
| Settling | 268 / 41 / 2 | 71 / 3 | 5 / 1 |
| Ocean drift | 269 / 16 / 1 | 17 / 1 | 1 / 0 |
| Searched areas | 393 / 23 / 1 | 144 / 1 | 3 / 0 |
| Pleiades | 577 / 18 / 3 | 28 / 1 | 1 / 0 |
| GNSS | 171 / 10 / 1 | 24 / 0 | 3 / 1 |
| Composer | 322 / 20 / 1 | 48 / 6 | 7 / 0 |
| Paper | 114 / 16 / 4 | 19 / 4 | 5 / 0 |
| Seismographic (added 25 Nov) | 199 / 14 / 3 | 51 / 1 (1 could not check) | not run |
| **Total, nine modules of 24 Nov** | **3444 / 187 / 18** | **963 / 23** | **33 / 3** |

The re-checks covered only the earlier failures and the rows that the builders changed. The most frequent failure in the first check was a claim that data were "not held" or "not used" when the project held or used them.

## 3. Current state by module

### Core

Folder: [core/](core/) ; start with core-README.md.

Run J (16 Oct 2026) is the current core result. The waypoint family takes 0.99817 of the mass; median 37.10 S. The convergence statistic weights seeds equally; with posterior weights, free is 0.839705, not 0.872743. The free and descent-climb particle files are not on the Mac. Under internal-v1, 0.912 of the Davey-model mass has no fuel at 00:10:59. The latest Davey reproduction puts 0.078 at 34.5-36.5 S; the book puts 0.270711.

### End of flight

Folder: [end-of-flight/](end-of-flight/) ; start with end-of-flight-README.md.

The final run of 7 Nov 2026 is the current result. Median impact latitude is 36.4 to 37.2 deg S in all headline treatments, 0.40 to 0.84 deg north of the Davey curve. With both BFOs, 0.86 to 0.93 of impacts are within 25 NM of the 7th arc. The data do not choose between BFO treatments. No independent check of the final outputs exists. One waypoint input folder is missing.

### Settling

Folder: [settling/](settling/) ; start with settling-README.md.

Settling energy-transfer duration on the final hand-off is current: D10 median 0.152 s; steep entries 0.13 s, shallow 4.6 s. Latest seabed products are the 20 Oct run J plus northern supplement and a1-stratified sets; their end-of-flight input is superseded. Engine code is unmerged; 9 Nov results exist only as artifacts. The a_bar lower edge (0.75 g against NACA 0.45 g) is open.

### Ocean drift

Folder: [ocean-drift/](ocean-drift/) ; start with ocean-drift-README.md.

The final drift run (140 release points, 32 ocean samples, to 31 Dec 2017) is complete and scored. With 35 items and finds only, the drift-alone median is 34.54° S and the combined median is 36.26° S. The Australian no-find term moves the combined median to 35.21° S. The tension is not significant (p 0.47; 0.10 with the Australian term). The headline item set and Australian treatment are not the same in all places.

### Searched areas

Folder: [searched-areas/](searched-areas/) ; start with searched-areas-README.md.

The latest search update (22-24 Nov 2026) exists only as artifacts. It uses the 7 Nov end-of-flight run and ATSB detection classes with rho 0. Timing only: Z 0.2152. Holland bias: Z 0.0828. The repository still holds superseded run J results and old detection values. Its three inputs are held under other names. The novelty claim conflicts with the ATSB First Principles Review, Fig. 11.

### Pleiades

Folder: [pleiades/](pleiades/) ; start with pleiades-README.md.

Inputs and likelihood surfaces are current and checked. Run J results are superseded: files state the end-of-flight run J products were withdrawn on 1 Nov and replaced on 7 Nov. The latest conditional exists only as an artifact: mean impact under H 35.44 S 92.09 E, 35.8 NM from CSIRO Part III. Seven suspected defects are listed. The module must be rerun on the final end of flight and committed.

### GNSS

Folder: [gnss/](gnss/) ; start with gnss-README.md.

No GNSS ray to COCO crossed the aircraft height band. Near the final turn, rays meet 1-4 % of paths at CBAY and UMLH (0.08 % for UMLH waypoint paths). Archived files (15 s, GPS only) cannot test them. In Hong Kong, one crossing (HKOH) meets the event criterion during the climb; no signal change is seen. The CBAY position and the use of pressure altitude as true height need a rerun.

### Composer

Folder: [composer/](composer/) ; start with composer-README.md.

Current composed result is views v3.2 on core run J (20 Oct 2026). All evidence, 00:19 data held out: median 35.79 S, 90 % area 435 thousand km2, 0.195 north of 33 S. Core alone: 37.12 S. Drift and searched areas widen the arc from 330 to 680 NM. Core disagrees with the rest at about 2 sigma. Drift and searched-areas inputs predate later module updates. Paper drafts quote superseded run I.

### Paper

Folder: [paper/](paper/) ; start with paper-README.md.

The newest author draft is the NOV 6 DRAFT PDF, exported 22 Nov. It has 25 pages and seven open parts. 52 of 55 result rows agree with a source file. We found 13 suspected defects. Examples: the 81 % Davey overlap is out of date (now 0.825), the debris counts in sections 2.3 and 3.4 disagree, and the radar sigma text is wrong. Most paper inputs are not in the repository.

### Seismographic (added 25 November 2026)

Folder: [seismographic/](seismographic/) ; start with seismographic-README.md.

551 seismometer stations within 3,000 km of the full 7th arc were open on 8 March 2014; 274 returned data, 198 refused by BMKG (HTTP 403; nearest IA.JCJI 10.19 km); nearest with data GE.CISI 25.82 km. Held 8 March 2014 records: 23 three-hour survey records (noise level only) and 22 island records (12 full-day, 10 twelve-hour) used by the 24 Oct island test before the blind rule. Two later Swissair 111 analyses are suspected defects (glitch at 103.3 s). All 14 checker fails corrected; a live seismograph session (371c6157, pre-registered 8 March test) is recorded as live; captured later.

## 4. Items still open after the second re-check

1. End of flight, reproduce.md section 7: the list of names that have no saved definition is partly wrong. Only ARC_LAT, ARC_LON, KE, LAT, LON and SA_SEGS lack a saved definition; YLIM, E, SUM and SA_LS are defined in saved scripts (eofmapfigs.py, c16_restore.py, version 9739fde1). The conclusion stands: the 20-21 Nov figures cannot be rebuilt from the saved code.
2. GNSS, data inventory: the provenance note for Wen, Shi and Li (2026) cites session cell 154, which holds failed page fetches; the source of the author names is the researcher's table in message 150. Authors and title remain unverified.
3. Settling, README: the abbreviation NASA is not written out at first use. The README also names Davey et al. (2016) and Holland (2018) without full reference entries; both are real publications and need entries in the module references.
4. Seismographic, README section 7 step 4 (after its one re-check): a test added in the correction mixes two tests and two costs in one step. The README also cites a manifest row count (327) that is in the manifest, not in current-results.csv.

## 5. Limits that apply to all records

- Google Drive was searched with title and full-text queries, not a full folder listing.
- Most large Mac files were not hashed; they are listed by size or by existing SHA256SUMS files.
- The external Porsche drive and the remote host deskstar could not be read by the builders. "Not on the Mac" does not mean "not held".
- No model runs were made. Proposed tests carry cost estimates that are not measured.
- Each module README and the deviations in each record give the module-specific limits.
- Seismographic: work of session 371c6157 written after 18:10 UTC on 25 Nov 2026 (transfer measurement, pre-registered 8 March 2014 test) is live and not captured. Island waveform files were read for headers, checksums and gaps only, under the blind protocol.
