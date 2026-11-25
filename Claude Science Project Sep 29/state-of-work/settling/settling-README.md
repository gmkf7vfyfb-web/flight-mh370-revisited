# Settling (ocean settling): state of work, 24 Nov 2026

Registry status words: UNCHECKED (no independent check), CURRENT_WITH_CAVEATS (current, with stated limits). ln Z: log evidence. SHA-256: file checksum.

Every value below comes from `settling-current-results.csv` (item number in brackets). An independent verifier has not yet set any of them to CURRENT.

Abbreviations, in order of use:
- ESS: effective sample size (Kish).
- tau90: time between 5 % and 95 % of the energy transfer at water entry.
- a_bar: mean deceleration of a shallow water entry.
- EX: the exchange folder `/Users/pete/Downloads/mh370-exchange`.
- Run J: the end-of-flight run of 16-18 Oct 2026. Final hand-off: the end-of-flight result of 7 Nov 2026.
- D7, D9, D10 (final hand-off): D7 = both 00:19 timings; D9 = both timings and both frequencies as recorded; D10 = D9 with the Holland start-up offset (17 Hz floor).
- BTO: burst timing offset. BFO: burst frequency offset. R600 and R1200: the satellite log-on messages at 600 bit/s (00:19:29) and 1,200 bit/s (00:19:37).
- Run J D0'-D5: the run J 00:19 treatments, all built on the 00:19:29 timing (R600 BTO). D0' = held out; D3 = both frequencies as recorded; D4 and D5 = Holland bias added.
- GLORYS12V1: Copernicus global ocean reanalysis at 1/12 degree. ERA5: ECMWF atmospheric reanalysis (10 m wind). AusSeabed: Geoscience Australia MH370 Phase 1 bathymetry, 150 m. GEBCO_2026: General Bathymetric Chart of the Oceans grid. TEOS-10: Thermodynamic Equation of Seawater 2010. WOA23: World Ocean Atlas 2023. OSCAR: Ocean Surface Current Analysis Real-time. HYCOM GOFS 3.1: Hybrid Coordinate Ocean Model, Global Ocean Forecast System 3.1.
- NACA: National Advisory Committee for Aeronautics. NTRS: NASA Technical Reports Server. ATSB: Australian Transport Safety Bureau. ARAIB: Aviation and Railway Accident Investigation Board (Korea).
- A1: flight-end family "cruise to fuel exhaustion, then no control". G-bf: the gap that rows with break-up in the air are settled from the intact impact point.
- ss-A4: hydroacoustics secondary-source tables of 22 Nov.
- Report series: NACA RM = Research Memorandum, TN = Technical Note; NASA TM = Technical Memorandum, SP = Special Publication. ECMWF: European Centre for Medium-Range Weather Forecasts. GlobCurrent: Copernicus GlobCurrent surface-current product.
- MH370: Malaysia Airlines flight 370. AF447: Air France flight 447 (2009). Asiana 991: Asiana Airlines cargo flight 991 (2011).
- Davey model: the flight model of Davey et al. (2016). Holland offset: the BFO start-up offset proposed by Holland (2018).
- Item prefixes in `settling-current-results.csv`: ET = energy transfer; RJ = run J seabed products; CL = resting offsets by class; P9 = 9 and 16 Nov artifact results; DF = values behind the suspected defects.

## What the module does
- Settling starts at first water contact. It ends at first contact of each piece with the seabed.
- It is a transform. It adds no likelihood.
- It computes the duration of the energy transfer at water entry.
- It draws a break-up type (intact, broken, fragmented) from contact speed and descent speed.
- It builds a field of six piece classes. It moves each piece by carry, float drift and current.
- It sinks each piece through the GLORYS12V1 column to the seabed (AusSeabed, then GEBCO_2026).
- Pieces afloat after 48 h go to drift. Searched areas reads the seabed pieces.

## Current result
- Energy transfer, final hand-off, D10, Davey model with fuel: median tau90 0.1524 s; 5-95 % in ET-03. Waypoints: 0.158 s (ET-06).
- Steep entries (30 deg or more), D10: median 0.135 s and 0.133 s (ET-12, ET-14). Shallow entries (10 deg or less): median 4.65 s and 4.61 s (ET-13, ET-15).
- With a_bar down to 0.45 g, the 95 % value is 7.042 s and 8.115 s (ET-07, ET-08).
- NACA Report 1347 transport averages are 0.45 to 2.64 g (damaged models, ET-09). The model uses 0.75 g as its lower edge.
- Break-up type under D10, Davey model with fuel: intact / broken / fragmented 0.050 / 0.045 / 0.905 (P9-03).
- Seabed, waypoints, D0', run J plus northern supplement: 90 % area 160.2 (run J alone) -> 165.1 thousand km2 (RJ-46).
- Settled offsets and the small growth of the 90 % area by settling are in the uncertainty column of RJ-07..28.
- Afloat beyond 48 h: element share 0.1418-0.1449 (RJ-29..33; range in DF-06); mass share 0.1745 to 0.1899 (DF-06).
- Resting offsets by class are in CL-01..18.
- These numbers do not locate the aircraft. The break-up table is an educated estimate.

## Data used
- Final hand-offs (SHA-256 checked). End-of-flight run J, A1-branch and supplement tables.
- GLORYS12V1, ERA5, AusSeabed, GEBCO_2026, TEOS-10. Analogues table (19 cases).
- NACA Report 1347 (also issued in 1957 as NACA TN 3946), RM SL9H05a, RM SL8K18, NASA TM X-2445.
- Details: `settling-data-inventory.csv`.

## Data held but not used (7)
- The final hand-off as seabed input. The transform has not been run on it.
- NACA Report 1347 Tables 3-37 digitisation (16 Nov). ARAIB 2015 (Asiana 991). ss-A4 tables (live; captured later). In-flight break-up evidence (6 Nov). EARTH Magazine (secondary). Pre-29 Sep snapshot.
- Used only in sensitivities: Copernicus GlobCurrent, OSCAR, WOA23.
- Not held: NACA RM SL55K08 (not retrieved — ask Pete), NASA SP-270, Anderson 2018 shipwreck report, HYCOM GOFS 3.1 field, run I inputs, run J free-flight and descent-climb inputs.

## Superseded
- First pass, D6 pages, reference-289 fields, core (b), runs C, D, H and I: replaced by run J.
- Run J waypoints alone (RJ-01..06): replaced by run J plus northern supplement (RJ-46..48 for D0'-D2; RJ-61..63 for D3-D5, which also replace the rule-B totals RJ-49..51).
- A1-branch of 19 Oct (RJ-34..45): replaced by the a1-stratified product of 20 Oct (RJ-52..60).
- The end-of-flight energy-transfer note of 11 Oct: replaced by the settling note of 8 Nov.
- The end-of-flight input of all run J products is superseded. No settling replacement exists yet.
- Full list: `settling-superseded.csv`.

## Suspected defects (11)
1. Treatment codes. By label, run J D0'-D4 correspond to final D0-D4 (final D1-D6 are sensitivities). Run J D5 and final D5 have different labels; equivalence is not shown. The final headline sets D7-D14 (both timings) have no run J equivalent. Do not compare a run J product with a final set of the same letter without checking the label.
2. Registry v1 marks runs C, D, H and I CURRENT_WITH_CAVEATS. Run J replaces them.
3. NACA RM SL9H05a: the 11 Oct note quoted 1.7 g; the report gives about 1 1/2 g at 9 deg (DF-02).
4. Fate of pieces: P(at least one afloat piece >= 23 m2) is 0.41, 0.07 (as coded) vs 0.455, 0.154 (independent) (DF-03).
5. Afloat share: elements and mass differ (RJ-29..33 against DF-06). Texts must say which.
6. Engine code is only on the unmerged branch hypothesis/settling. The 9 Nov and 16 Nov results are only artifacts.
7. Run I inputs and run J free-flight and descent-climb inputs are not on the Mac. Those products cannot be re-run.
8. AF447 bodies: 50 vs more than 60 (DF-04). The occupants anchor uses 50 of 228.
9. The energy-transfer manifest records a dirty working tree at run time.
10. Run J D5 products used the earlier D5 table: ln Z -29.168 vs -29.186 (DF-01).
11. The 20 Oct A1 product changes the 19 Oct values: D3 A1 area 17.1 (RJ-43) to 19.6 (RJ-55) thousand km2; D0' A1 area 35.1 (RJ-40) to 39.8 (RJ-52) thousand km2.

## Open problems
- Settle the final hand-off. It needs compute approval. The cost estimate is in `settling-earlier-choices.csv`.
- Decide the a_bar lower edge (0.75 g or 0.45 g).
- Break-up in the air is not modelled (G-bf).
- Floating pieces: the drift finds need 210 to 250 long-floating pieces (DF-05). The intact table gives 85.9 (P9-13).
- Shipwreck positive controls and floating-item counts (work of 17 Oct) are not started.
- GlobCurrent as second ocean value is not applied.

## Next steps
1. Merge the settling engine into the clean repository with its tests.
2. Commit the 9 Nov and 16 Nov artifact-only results with their code.
3. Run settling on both final hand-offs, with descriptive treatment names.
4. Run the break-up constant, independent-fate and Stokes tests (`settling-earlier-choices.csv`).
5. Read NASA SP-270, ATSB 2017 and Anderson 2018 (`settling-online-search-log.csv`).

Files: `settling-current-results.csv`, `settling-data-inventory.csv`, `settling-earlier-choices.csv`, `settling-online-search-log.csv`, `settling-bundle-manifest.csv`, `settling-reproduce.md`, `settling-superseded.csv`, `settling-corrections.csv`.
