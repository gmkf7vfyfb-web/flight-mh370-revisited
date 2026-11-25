# Pléiades module: state of work (24 November 2026)

Slug: `pleiades`. Sources: repository extract of 24 Nov 2026 (all 21 branches), Mac inventory, artifact store, Google Drive shared drive "MH370 Project", web. No memory note is a source here.

## What the module does
- The module tests a conditional hypothesis, H.
- H: at least one object seen by Pléiades 1A on 23 March 2014, or by COSMO-SkyMed (radar satellite) on 21 March 2014, came from 9M-MRO.
- The module moves each possible impact point forward with ocean currents and wind (ocean transport).
- It returns ln L(impact | H): the log-likelihood of the observed object positions for each impact point.
- Codes: F1-F4 are the four COSMO-SkyMed radar contacts. D0-D14 are end-of-flight treatments of the 00:19 satellite data (D0 = 00:19 data not used or log-on event only; D5 = both burst frequencies with a start-up offset; D7 = both 00:19 timings; D10 = timings and both frequencies with Holland's transient bias). A1 = cruise to fuel exhaustion, then no control; the A1-branch pass is an extra sample of that family. CSIRO = Commonwealth Scientific and Industrial Research Organisation. PL-* codes are row identifiers in `pleiades-current-results.csv`.
- It uses positions and times only. It uses no shape or size evidence.
- It gives the impact PDF (probability density function) under H, and its tension with the flight-only PDF.
- It gives no Bayes factor for H and no probability of H. The scene footprints for such a term are not available.

## Current result
- Inputs are current and checked: 70 objects, 12 rated "probably man-made", 27 "possibly man-made", 6 clusters at 3 km (`pleiades-current-results.csv` PL-IN-01..06).
- The likelihood surfaces are current. Their sha256 values match the recorded sums (16 of 16 files) (PL-SF-01).
- The two-image windage test is negative: at most 0.073 bits of information (PL-TE-02).
- The latest conditional result exists only as an artifact. It uses the final end-of-flight run of 7 Nov 2026. Under H, mean impact 35.44 S 92.09 E, effective impacts 34,298 (Davey model with fuel, treatment D0 "log-on event only") (PL-RC-DF-D0-*). Status: current with caveats; not committed; not reviewed by the module.
- This point is 35.8 NM (nautical miles) from the CSIRO Part III location 35.6 S 92.8 E (Griffin and Oke 2017). The result agrees with that publication.
- The latest combined product (flight, drift, H; 22 Nov artifact): 90 % region 33,600 km2; 91.0 % of its probability lies on searched seabed (PL-PB-*).
- The committed run J result (18-20 Oct) is superseded. Mean under H 35.44 S 92.20 E, tension ln S -1.0407 (ln S: log suspiciousness, Handley and Lemos 2019; p 0.2218). Reason: files state that the end-of-flight run J products were withdrawn on 1 Nov 2026 and replaced on 7 Nov 2026.

## Data used
- GA Record 2017/13 (Geoscience Australia) object tables. COSMO-SkyMed contacts F1-F4. Orbit-derived image times.
- GLORYS12 and GlobCurrent currents with ERA5 wind. The sha256 of each file matches the ocean data manifest (checked in this audit).
- Transport error from the GDP (Global Drifter Program) replay. End-of-flight impacts. Drift likelihoods.
- Full list: `pleiades-data-inventory.csv`.

## Data held but not used
- OSCAR v2 currents, WAVERYS Stokes drift, the archived shape screen, the rating-4 objects in the headline, the other 2014 satellite sightings, and the 2014 orbit element sets (TLE) for Pléiades-1A and COSMO-SkyMed in `results/satellite-coverage-2014-03/data/tle-2014-03.csv`.
- RNZAF (Royal New Zealand Air Force) P-3 photo positions.
- The BRAN2016 prior-work grid is not used in current results. Only superseded rows (PL-S11-*) used it.
- Searched-area data are not used in run J (before any seabed search). Older runs and the artifact products (PL-POS-D0, PL-PB-*, PL-D39-*, PL-RC0-*) use them.

## Superseded items
- All runs before run J. Run J, its A1-branch pass, its supplement and the found-debris test, because their upstream input was replaced. Earlier prompts and prior work. List: `pleiades-superseded.csv`.

## Suspected defects (7)
1. D5 cells (18-19 Oct) used a 7 Hz BFO (burst frequency offset) error table; end of flight used 4.3177 Hz. D5 effective sample under H, production seeds alone: 2,503 (7 Hz, PL-A1-D5-PROD) against 1,741 (4.3177 Hz, PL-SU-D5-PROD).
2. The tension ln S changed sign: +0.77 (reference-289, 9 Oct) against -1.04 (run J). The flight posterior changed; this is the probable cause (not verified).
3. Surface metadata gives 197,680 not-computed cells; the file holds 197,804.
4. The GA PDF on Drive is 17,973,019 bytes (PL-IN-15); the manifest gives 17,973,396 bytes (PL-IN-16).
5. Three documents disagree on the COSMO set (F1-F3 reference, F1-F4 headline, "not in the likelihood").
6. The brief has two rules for rows outside the surface (neutral or zero). The code uses zero (effect at most 1.3e-06).
7. The brief names branch `hypothesis/pleiades` for the code. That branch is old (12 Oct). The current code is on `claude-science-sep29`.

## Open problems
- Run the module on the final 7 Nov end-of-flight run for all treatments, with searches, and commit it.
- Commit the artifact-only products of 6-22 Nov with manifests.
- Regenerate the wide-box release tables (not found). The old-box tables and cosmo-tracks.csv are held as artifacts 19364d56, 7a31b36c and 644f142e. Digitise the scene outlines from GA Figures 2-3.
- Start the new scope of 17 Oct (other satellite sightings, RNZAF photos).

## Next steps
- See `pleiades-earlier-choices.csv` (6 to test, 3 to reopen) and `pleiades-reproduce.md`.
- Hydroacoustic test of H: live; captured later.
