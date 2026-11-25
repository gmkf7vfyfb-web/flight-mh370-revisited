# End of flight: state of work (24 Nov 2026; corrected after the independent check)

Abbreviations: BTO = burst timing offset (satellite timing value). BFO = burst frequency offset (satellite frequency value). ESS = effective sample size. PDF = probability density function. NM = nautical mile. GJ = gigajoule. ATSB = Australian Transport Safety Bureau. Davey + fuel = the Davey et al. (2016) route model with the project fuel model. Treatment codes (D7, D10 and others) are defined in `eof-spec.json`; each code is written out below. Row numbers (EOF-Rnnn) point to `end-of-flight-current-results.csv`.

## What the module does
- The module starts from the route posterior at 00:10:59.
- It simulates the aircraft from the last powered phase to the sea.
- It has three families: no pilot after fuel exhaustion, piloted after fuel exhaustion, and planned descent (waypoint route only).
- It weights each path by the 00:19 log-on data. There are 9 headline treatments on each route model (EOF-R574-EOF-R575).
- It gives impact samples (position, time, energy, attitude) with one weight per treatment. Settling, drift, searched areas and hydroacoustics use these samples.

## Current result (final run of 7 Nov 2026; tables of 9 Nov 2026; figures of 9-21 Nov 2026)
- Source: `results/end-of-flight/eof-publication-run-2026-11-07/` and `Nov 8 EOF output/` (branch claude-science-sep29, head 88631de302a3).
- Later figures (20-21 Nov, session c6a0f6f9) are held in the artifact store only. Their tables are in EOF-R485-EOF-R557. Their region areas use a different grid from the 9 Nov table.
- Median impact latitude (Davey + fuel): 36.42 to 36.82 deg S in every headline treatment. Waypoint route: 36.77 to 37.22 deg S. (EOF-R001 to EOF-R297)
- Both 00:19 BTOs, no BFO: median 36.82 deg S; 0.73 of impacts within 25 NM of the 7th arc.
- Both BTOs and both BFOs with the Holland transient bias added (17 Hz floor): median 36.51 deg S; 0.93 within 25 NM; ln B +0.31 nat (90 % seed interval +0.18 to +0.46) against both BFOs as observed.
- All ln B between BFO treatments are below 1 nat. The data do not choose between them.
- The split between no-pilot and piloted families depends on the priors. Report it only as a conditional result.
- No-pilot impacts under the bias treatment: 99th percentile distance 15.0 NM from the 7th arc. This agrees with the ATSB statement of 15 NM.
- The published Davey et al. (2016) Fig. 10.3 curve has its median at 37.43 deg S (EOF-R587-EOF-R592). The final-run median is further north (EOF-R597-EOF-R600). With both 00:19 BTOs the shift is 0.61 deg (Davey + fuel) and 0.40 deg (waypoints). With no 00:19 data it is 0.84 deg and 0.66 deg.
- This audit recomputed the medians and the within-25-NM shares from the hand-off files. They agree with the tables.
- Status: current with caveats. An independent review was made before production (7 Nov, artifact 6ed3a13c). Its verdict was no-go with one blocker. The blocker and the other findings were fixed or declared. Nobody has checked the final outputs independently. The registry has no entry for this run.

## Data used
- 00:19 SATCOM (satellite communication) log values; Boeing 777 simulator runs (10 cases); 52 airliner dive and upset cases (EOF-R576); Holland (2018) bias bounds; Run J core hand-offs; Run J end-of-flight rows; searched-area coverage grid; Davey et al. (2016) Fig. 10.3 curve (for comparison). Details: `end-of-flight-data-inventory.csv`.

## Data held but not used
- Debris reports and ELT (emergency locator transmitter) evidence: break-up is a settling term, and ELT has no likelihood. 6-DOF (six degrees of freedom) simulator and ESDU glide band: calibration failed. Boeing FCOM (flight crew operations manual) and upset references. Third-party end-of-flight studies. Lyne (2024), Journal of Navigation: controlled-descent reading, not modelled. Drift-module impact maps of 15 Nov. Flight FZ1073 dive record: in a figure only, not in the case prior (EOF-R558-EOF-R573).

## Superseded
- All earlier end-of-flight results (Run C, Run I, Run J, both-burst, supplement, joined V2): 89 rows in `end-of-flight-superseded.csv` (EOF-R577).
- The Run J uncontrolled-descent law is withdrawn. Its Boeing gate failed in all three rounds.
- The 7 Nov map areas are superseded by the 9 Nov areas.

## Open problems (suspected defects marked SD)
1. SD: the waypoint input folder `end-of-flight/run-j-joined-v2` (80.18 GB, EOF-R578) is absent from the Mac. The waypoint run cannot be repeated.
2. SD: no-pilot dive energy (median about 9.2 GJ) is at or above the Boeing range (6.4 to 9.0 GJ). The median of the largest Mach number is 0.99 to 1.00 (EOF-R579-EOF-R582).
3. SD: the kernel test against Boeing passes 15 of 16, but peak descent is high (simulation 6 outside the central 90 %).
4. SD: the pre-registration says 10 T15 values; the test used 11 (EOF-R583). Test A was not re-run.
5. SD: the Holland bias on both bursts is the best treatment at 00:19 (+0.31 nat). The same treatment fails the 18:25 test (ln p -240.4 against -8.1).
6. SD: the run code is outside the engine tree. It reads fixed Mac paths and an artifact-store path. The run report links an older specification (10,306 bytes against 10,412 bytes in the repo; EOF-R584).
7. SD: the registry is not rebuilt. Run J entries still show current with caveats.
8. SD: the peak impact power in the 9 Nov figures comes from the settling sidecar. Its status is unchecked.
9. SD: the no-pilot share changes from Run J (both BFOs as observed: 0.09) to the final run (0.52). The cause is the withdrawn law. The split stays prior-dependent.
10. SD: the hash of the Boeing zip in `sim/boeing_cases.py` is written as ...d111db. The file hash ends ...3111db.
11. SD: the final median impact latitude is north of the published Davey curve: 0.61 deg (Davey + fuel) and 0.40 deg (waypoints) with both 00:19 BTOs; 0.84 deg and 0.66 deg with no 00:19 data (EOF-R597-EOF-R600). The files do not give the cause.
12. Three sets of 90 % region areas exist. D10 (Holland bias): 62,050 km2 (9 Nov table, EOF-R334), 66,737 km2 (EOF-R538) and 66,588 km2 (EOF-R552). D7 (BTO only): 161,998 km2 (EOF-R313), 163,333 km2 (EOF-R520) and 162,967 km2 (EOF-R553). The paper must use one set.
13. The log-on lag spread (sd 42 s) has no source. The 00:19:37 BTO correction is a project derivation.

## Next steps
1. Ask Pete where `run-j-joined-v2` is. Restore it, or re-run the waypoint arm.
2. Make the registry entries for the final run, the 9 Nov output and the 20-21 Nov figures. Mark Run J products superseded.
3. Move the final-run code and the 20-21 Nov tables into the repo. Replace fixed paths.
4. Run the cheap re-weighting tests in `end-of-flight-earlier-choices.csv`: BFO noise 7 Hz (EOF-R585), log-on lag spread, BTO noise 62 us (EOF-R586), window W.
5. Find the cause of the shift against the Davey curve (core route model or end-of-flight stage).
6. Ask an independent verifier to check the final outputs before the paper uses them.

Files: `end-of-flight-current-results.csv`, `-data-inventory.csv`, `-earlier-choices.csv`, `-online-search-log.csv`, `-bundle-manifest.csv`, `-reproduce.md`, `-superseded.csv`, `-corrections.csv`.
