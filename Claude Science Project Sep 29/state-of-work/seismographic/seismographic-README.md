# Seismographic module: state of work (25 November 2026)

Terms. FDSN = International Federation of Digital Seismograph Networks (open web services). BMKG = Badan Meteorologi, Klimatologi, dan Geofisika (Indonesian agency). ISC = International Seismological Centre. UTC = Coordinated Universal Time. RMS = root mean square. SNR = signal-to-noise ratio. STA/LTA = short-term average over long-term average (a detector). miniSEED and StationXML = FDSN formats for waveforms and instrument metadata. HTTP 403 = access refused; HTTP 204 = no data. T phase = sound in the ocean that a coastal seismometer records. CMST = Curtin University Centre for Marine Science and Technology. TSB = Transportation Safety Board of Canada. MN = Nuttli magnitude. S1 = radiated seismic energy divided by impact kinetic energy. WP7 = work package 7 of the clean-sheet hydroacoustic review (the Swissair 111 seismic check). MoU = memorandum of understanding (a formal data agreement). GB = gigabyte. CTBTO = Comprehensive Nuclear-Test-Ban Treaty Organization.

## 1. What the module does
- It lists the seismometer stations near the 7th arc that were open on 8 March 2014.
- It records which stations give data and which refuse.
- It holds a small set of 8 March 2014 records and their noise level.
- It holds exploratory tests: island stations as a check on hydroacoustic events, and seismic records of aircraft that hit the sea.
- It returns no likelihood to the estimation filters.

## 2. Current result (values read by code; see seismographic-current-results.csv)
- 7,301 stations lie within 3,000 km of the arc from 5 N to 43.75 S (SEIS-01).
- 551 seismometer stations were open on 8 March 2014 (SEIS-05).
- 274 of them returned data. BMKG refused 198 (HTTP 403). 79 returned HTTP 204 (SEIS-06 to SEIS-08).
- The nearest open station is IA.JCJI at 10.19 km. It has no data (SEIS-10).
- The nearest station with data is GE.CISI at 25.82 km. The next is MY.KSM at 182.49 km (SEIS-11, SEIS-12).
- 23 three-hour records (00:00-03:00 UTC) are held. All 46 files match their SHA-256 values. No record has a gap (SEIS-19).
- Quietest noise, 0.5-5 Hz: 8.1 nm/s (MY.SBM) to 30,147.5 nm/s (MS.KAPK) (SEIS-N01 to SEIS-N23).
- Island stations see T phases of earthquakes of magnitude 4.5 or more to about 1,500 km: 14 of 16 pairs (ISL-03).
- The impact-window test gave one report-level candidate, AU.XMI. The co-located station did not confirm it (ISL-05).
- Royer event 16 is a real earthquake. The island relocation is 30.1 km from Royer's position and 24.9 s earlier (ISL-06).
- Swissair 111 is recorded at CN.LMN (173.4 km). S1 lies between 5e-7 and 3.4e-4 (SW-01, SW-05).

## 3. Data used
- FDSN station metadata from EarthScope, GEOFON, RESIF, AusPass, BMKG, IPGP and SED, and the ISC registry.
- FDSN availability tests for 8 March 2014 (1,422 requests).
- 23 three-hour miniSEED records with StationXML.
- Island records. The 5-day set (6-10 March 2014) is not kept. The scripts can download it again.
- 22 island records are held in the artifact store (session c764a583). 12 are full-day records of 8 March 2014 (ISL-09). 10 are 12-hour records from 18:00 on 7 March to 06:00 on 8 March (ISL-10). The data inventory names each file.
- CN.LMN records of 3 September 1998 and the TSB report.
- Published Swissair 111 and aircraft seismic data: McCormack 2003 (CTBTO Spectrum), Ackerley 2022 and Tarvainen 2013 (SW-10 to SW-12).

## 4. Data held but not used
- The 23 three-hour records of 8 March 2014 are used for noise level only. No signal search was made on them (blind rule).
- The 22 held island records include 8 March 2014. The island test of 24 October used them before the blind rule existed. They must stay closed until release (ISL-09, ISL-10).
- 696 rows on seismic topics in the list of data from publications (LIT-01, regex given there). They are not used by any result.
- The literature register of 135 sources (LIT-02). It is background only.

## 5. Superseded items (see seismographic-superseded.csv)
- The station census of 12 November, the EarthScope list of 12 November, the island station set of 24 October and the earlier 20-41 S tables. The full-arc survey of 15 November replaces them.
- Two later Swissair 111 analyses (13 November, WP7; 15 November) report a peak at 103.3 s. That peak is an instrument glitch that the 24 October work excluded. We flag them as suspected defects (SW-07, SW-09).

## 6. Open problems
- BMKG refuses all IA waveforms. Access needs BMKG credentials or an MoU. This decision is for Pete.
- Two wordings of the blind rule exist. The 14 November rule allows level statistics. The 24 November rule allows no use of 8 March 2014 records. The noise table and the island test of 24 October must be checked against the rule that applies.
- The island test of 24 October evaluated 8 March 2014 arrival windows before the blind rule existed.
- The cause of the -47 to -49 s time shift at six GE stations is not known. The held GE.CISI metadata show a filter delay of 1.63 s only.
- The island track used a small-circle arc. It is not checked against the sea-level arc file.
- The MS.KAPK noise value is not confirmed.
- The map script of 19-20 November is not saved.
- Ackerley 2022 gives the Swissair 111 time as 01:31:21 UTC. The TSB gives 01:31:18. The cause of the 3 s difference is not known (SW-11).
- Session 371c6157 was still writing seismograph work at 19:56 UTC on 25 November. It includes a pre-registered 8 March 2014 test. Its results are live and are captured later.

## 7. Next steps (proposed tests; none run)
1. Compare full-response and scalar traces for GE.CISI on the held record. Cost: under 5 minutes.
2. Repeat the GE noise values with scalar sensitivity. Cost: under 1 minute.
3. Compare the small-circle arc with the sea-level arc at all 976 nodes (ARC-01). Cost: about 5 minutes.
4. Correct the Swissair values of WP7 and of the 15 November table.
   Compare the LMN record with the McCormack Fig. 5 envelope. Cost: about 15 minutes. Use the 24 October values. Cost: no compute.
5. After the blind test is released: download full-day 8 March 2014 records for the other 265 of the 274 stations (estimate for all 274: 2.5 GB, EST-01; under 1 hour).

## 8. Files of this record
seismographic-README.md; seismographic-current-results.csv (78 rows); seismographic-data-inventory.csv (42 rows); seismographic-earlier-choices.csv (19 rows); seismographic-online-search-log.csv (48 rows); seismographic-bundle-manifest.csv (327 rows); seismographic-reproduce.md; seismographic-superseded.csv (16 rows); seismographic-corrections.csv (corrections after the independent check of 25 November 2026).
Hydroacoustic inputs (CMST detections, Royer tables, pressure channels) are live and are captured later.
