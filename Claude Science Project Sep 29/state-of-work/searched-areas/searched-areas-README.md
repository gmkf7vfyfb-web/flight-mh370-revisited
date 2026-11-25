# Searched areas (seabed search non-detection): state of work, 24 Nov 2026

Record built from files, code and data only. Repo extract frozen 24 Nov 2026 (working branch claude-science-sep29, head 88631de302a3; branch hypothesis/seabed-search head c6501cd11dab). Abbreviations: ATSB = Australian Transport Safety Bureau; GA = Geoscience Australia; OI = Ocean Infinity; LPD = lower probability of detection (ATSB class); Z = probability that all searches find nothing, averaged over the impact distribution; rho = probability that the wreck cannot be detected even where the sonar looked; AIS = ship position reports; PDF = probability density function; D7, D8, D10 = the 00:19 treatments timing only, timing plus the recorded 00:19:29 frequency, and timing and frequency with the Holland transient bias.

## What the module does
- It treats the seabed searches as evidence. The searches did not find the wreck.
- It multiplies the impact distribution by P(no find | position) (Davey et al. 2016, eq. 11.1).
- P(no find) = rho + (1 - rho) x product over campaigns of (1 - detection probability x covered fraction).
- Four campaigns: ATSB Phase 2 (2014-2017), Bluefin-21 (2014), OI 2018, OI 2025-26.
- The OI layers are community tracings (MH370-CAPTION, grade C). They are in the base. "Without OI" is a labelled sensitivity.
- The planned next OI area is a map layer only. It is never evidence.

## Current result (22-24 Nov 2026; artifact-only, not in the repository)
- Input: end-of-flight final run of 7 Nov 2026 (Davey model with fuel model).
- Detection model (headline): ATSB classes 0.95 / 0.70 / 0 on Phase 2, by cell; 0.95 x reported-area fraction on Bluefin-21 and OI; rho = 0.
- Timing only (D7), satellite and flight alone: Z = 0.2152; share on searched ground 0.8323 before, 0.2566 after (SA-N22-D7-core-atsb-*).
- Holland bias added (D10), satellite and flight alone: Z = 0.0828; share on searched ground 0.9737 before, 0.747 after.
- With rho = 0.05: D7 Z = 0.2544; D10 Z = 0.1287.
- Four best 2,500 km2 unsearched blocks, new-search detection 0.90: cumulative find 6.52 % (timing only), 2.05 % (Holland bias). Planned OI area: 3.09 % and 0.27 %.
- Sources: artifacts 5e02d710 (summary), 00aa9002 (blocks), 69ef7ad2 (parameter provenance), f0dc2601 (Methods 3.6 text). Status: current with caveats.
- Last repository result: run J (18-20 Oct 2026), 00:19 values held out (D0'), Z = 0.3101 impact point, 0.3113 settled. Superseded for the paper.

## Data used
- GA Phase 2 valid-pixel coverage (5 m mosaics, cached at 0.001 degree): 120,486.48 km2 union; deep tow 103,921.45 km2.
- GA Bluefin-21 display polygons; ATSB 2017 Figure 73 (printed p. 96); MH370-CAPTION OI tracings and AIS tracks; OI and Malaysian area statements (112,000 km2; 7,571 km2; 7,428.54 km2 remaining).
- Full list: searched-areas-data-inventory.csv (36 datasets).

## Data held but not used (11)
- ATSB 2016 First Principles Review (Mac and artifact store). It gives LPD 606.7 km2 and gaps 119.29 km2. Its Fig. 11 already removes searched areas from the satellite PDF.
- ATSB 2017 Appendices D and E (inside the held PDF). GA Phase 2 contacts (43). Definition-of-search-areas reports. GlobusMax 2018 blog analyses.
- Surface-search data (GA/AMSA polygons, CSIRO POD): held here, owned by ocean drift.

## Superseded
- Reference-289, runs B, C, D-he, H, I and J products; per-cell fields v1; 16-19 Nov residual maps. See searched-areas-superseded.csv (24 items).

## Suspected defects (both values side by side)
1. Novelty claim ("not applied to MH370") against ATSB First Principles Review 2016, p. 20, Fig. 11 (search areas removed from the satellite PDF), GlobusMax 2018 and arniXIII/mh370 v1.2.
2. OI 2025-26 band area: 9,696.9 km2 in run.toml (f 0.7808) against 9,363.6 km2 geodesic in the source ledger (f would be 0.8086).
3. 22 Nov detection credit: past OI search 0.95; a new OI search 0.90 or 0.94.
4. Phase 2 data gaps: "not established" (22 Nov provenance file) against "already out of c" (18 Oct spatial note).
5. Stale records: hypothesis.toml summary (Z 0.7335, OI 2018 as a variant) and seabed-search-INDEX.md ("never merged") against the four-campaign run.toml.
6. Composer views v3-v3.2 and evidence ledger v32 read superseded v1 columns: 00:19 held out, per-cell model Z 0.30912 (v1) against 0.30920 (v2).
7. Planned OI area polygon 6,072 / 6,122 / 6,185 km2 against the official remainder 7,428.54 km2.
8. The 22-24 Nov results and code are artifacts only, not in the repository. The scripts read node_lik.csv, oi.geojson and arc7.csv from a session folder. Equivalents are held under other names: artifacts f995c73d (drift node table, tag d35, 140 nodes) and a14412d9 (Ocean Infinity polygons, same feature ids), and the repo file Nov 8 EOF output/data/arc7-001929-sea-level.csv (columns to rename). A rebuild looks possible after renaming; it has not been tested.
9. Bluefin-21 area from the same GA polygons: 771.41 km2 (module note) against 769.3 km2 (source ledger); ATSB states 860 km2.

## Open problems
- Commit the 22-24 Nov code, inputs and tables; update run.toml and base_guard.py to the 22 Nov detection values. Copy artifacts f995c73d and a14412d9 and the repo arc7 file under the names the scripts expect.
- Independent review of the ATSB-class (rho 0) headline model.
- Make detection credit consistent for past and new OI searches.
- Obtain the GA 2022 Data Review (LPD polygons near 33.2 S 95.3 E) and test the Figure 73 proxy.
- Narrow the novelty claim and cite the First Principles Review Fig. 11.
- Passive acoustic (ULD) search term is not built.
- Hydroacoustic inputs (Haixun 01, Kadri locality): live; captured later.

## Next steps
- Copy the three inputs under the expected names, commit, then re-run search_update_atsb.py. Run time was not recorded.
- Report rho 0 / 0.05 and without-OI beside each headline number.
