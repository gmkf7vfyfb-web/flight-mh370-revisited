# GNSS module: state of work (24 November 2026)

Abbreviations: GNSS = Global Navigation Satellite System (GPS and GLONASS). RINEX = Receiver Independent Exchange Format (receiver observation files). SP3 = precise satellite orbit file. UTC = Coordinated Universal Time. COCO = GNSS station on the Cocos (Keeling) Islands. CBAY = GNSS station at Campbell Bay, Great Nicobar. UMLH = GNSS station near Banda Aceh, Sumatra. SuGAr = Sumatran GPS Array. EOS = Earth Observatory of Singapore. GA = Geoscience Australia. ACARS = Aircraft Communications Addressing and Reporting System. FL430 = flight level 430 (43,000 ft). Fresnel radius = the radius of the zone around a ray inside which an object changes the received signal (57-291 m for the predicted turn events; GNSS-R31). Run J = the project's current flight-path filter run.

## What the module does

- It asks one question: did a satellite signal to a ground GNSS receiver pass through the aircraft?
- An aircraft in a ray can change the signal for about one second. A recorded change would give a position, a time and a height.
- The module computes the geometry from satellite orbits, station positions and Run J flight paths.
- It then checks the archived receiver data at the predicted seconds.
- It also tests the method on a known flight (MH371 over Hong Kong, 7 March 2014).

## Current result

- COCO: no satellite ray crosses the aircraft height band (25,000-43,000 ft) on any of 48,000 paths. Share in band: 0.0 / 0.0 (refracted / geometric). The test is closed as "no geometry", not as a non-detection. Source: coco-occultation-satellite-summary.csv (version 514c0974).
- Near the final major turn (18:39-19:15 UTC), rays meet the aircraft on a small share of paths. Fraction of Davey model + fuel paths with an event: CBAY 0.0412, UMLH 0.0118. Source: nw-sumatra-gnss-event-summary.csv (version 992f5e8c).
- The archived files cannot test these events. SuGAr files are 15 s, GPS only, with a 10° mask. No CBAY data were found.
- Hong Kong control: one crossing meets the event criterion at true altitude. It is HKOH, satellite R22, 04:20:27 UTC: miss 103.6 m, Fresnel radius 102.0 m (GNSS-R34). It falls during the climb from FL381 to FL400. The 5-minute ACARS reports do not show when the climb happened, so the height there is not well known. No signal change is seen at HKOH or at the other four crossings tested (HKKT −745 m, HKMW −788 m). Because of the height uncertainty, the record does not count HKOH as a failed detection. Sources: hk-mh371-ray-crossings.csv (version 40516dd1), hk-mh371-control-signal-tests.csv (version ad8738e4).
- Chance that a sample falls inside a Fresnel-zone event: 0.8713 / 0.1088 / 0.0544 for 1 s / 15 s / 30 s sampling. Source: gnss-coincidence-capture-by-sampling.csv (version c6370112).
- All numbers in gnss-current-results.csv were read from their files by code.

## Data used

- COCO RINEX (30 s daily and 1 Hz, GA), ESA final orbits, Cocos, Penang and Hong Kong radiosondes.
- SuGAr 15 s RINEX (UMLH, LEWK, BNON, BSIM, PBLI) from SOPAC (Scripps Orbit and Permanent Array Center).
- Hong Kong SatRef 1 Hz RINEX, 12 stations (GNSS-R33b).
- Run J paths: waypoint family (24 seeds) and Davey model + fuel (16 seeds), on the Mac (GNSS-R33a).
- ACARS known-flight track (repo file, all branches).
- Full list: gnss-data-inventory.csv.

## Data held but not used

- XMIS (Christmas Island) daily and 1 Hz samples. The XMIS geometry was proposed but not run.
- Ten other 30 s daily station files (PBRI, NTUS, DGAR and others; GNSS-R33c).
- Four other radiosondes (Phuket, Songkhla, Medan, Penang 00 UTC).
- ATC-Caption-2025 traffic tracks. The GNSS results do not use them. The core traffic check (repo results/n571-traffic-oct11) and an external screen use them.
- Cocos airport document of 7-8 March 2014 (Freedom of Information release).

## Superseded items

- Nine items. See gnss-superseded.csv.
- The main one: an external Hong Kong ranking (misses 129-170 m) used pressure altitude. True altitude moved the misses to about −750 m.

## Suspected defects

1. CBAY position. The work uses 7.05° N, 93.93° E, a rounded value (GNSS-R32a). Gahalaut et al. (2008) give 7.005° N, 93.937° E (GNSS-R32b, read from a web page, not from a file). The difference is 5.06 km (GNSS-R32c). The CBAY event shares need a position as good as the Fresnel radius, 57-236 m at CBAY (GNSS-R31).
2. Turn heights. The turn analysis uses pressure altitude as true height. In the Hong Kong check, the sounding put the aircraft 569 m above its pressure altitude in geopotential height (GNSS-R30a). The geometry applied 592-600 m in geometric height (GNSS-R30b). Both offsets are larger than the Fresnel radius. The Sumatra event shares can change.
3. HKNP. The external screen gives a 539-547 m miss. The project gives 1,413 m on the same altitude basis. Not resolved.
4. The external Hong Kong ranking reverses under true altitude (see Superseded).
5. The proposal file (version e1dce983) links the old event figure with the wrong "1-4 %" headline.
6. The map script coco_v3.py does not run alone. The other GNSS code exists only as session cells.

## Open problems

- No 1 Hz or receiver-native data for CBAY, UMLH or the Simeulue stations. These need requests to EOS and to the Andaman-Nicobar network group.
- Archived signal-strength values are smoothed and rounded. The detection literature used raw signals.
- No free record of other air traffic for 7 March 2014.
- The Wen, Shi and Li (2026) paper was not found.

## Next steps

1. Rerun the CBAY geometry with the published position (about 30 minutes).
2. Convert turn heights to true altitude with the Penang profile and rerun (about 2 hours).
3. Recompute event shares with wider criteria from the held events table (minutes).
4. Run the XMIS geometry (about 1 hour).
5. Send data requests to EOS and to the CBAY network group (weeks).
6. Move the session code into repository scripts.

Files: gnss-current-results.csv, gnss-data-inventory.csv, gnss-earlier-choices.csv, gnss-online-search-log.csv, gnss-bundle-manifest.csv, gnss-reproduce.md, gnss-superseded.csv.
