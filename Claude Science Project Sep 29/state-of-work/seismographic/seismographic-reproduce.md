# seismographic-reproduce

Module: seismographs (seismometer stations, waveforms and analyses that use them). Date: 25 November 2026.

## 1. Environments

| Work | Environment | Versions | Source of the versions |
|---|---|---|---|
| Station survey, availability tests, 3-hour download, noise table (14-15 Nov 2026) | `seis` workspace of the survey session | Python 3.11.16, obspy 1.5.1, pyproj 3.7.2, pandas 2.3.3, numpy 2.4.6, scipy 1.17.1, geographiclib | INPUTS-seis.md version 3 (artifact version 9e519df5) section 7 |
| Island detector, association, impact windows, Royer event 16 relocation (24 Oct 2026) | `mh370-hydro` | not recorded in the note; scripts use obspy, numpy, scipy, pandas, TauP (iasp91) | island-seismic-check-note.md section 5 |
| Swissair 111 and airliner scan (24 Oct 2026) | same session as the island track | not recorded | airliner-seismic-cases-note.md |
| Clean-sheet WP7 Swissair check (13 Nov 2026) | not recorded (STATUS.md: the `seis` environment with pyrocko could not be built) | obspy, numpy, scipy | swissair_lmn.py |
| This record (25 Nov 2026) | `python` | Python 3.11, obspy 1.5.1, pandas, pyproj | own run |

No Rust toolchain is used by this module.

## 2. Commands that reproduce the current results

### 2.1 Station survey (SEIS-01 to SEIS-18)
1. Unzip `seis-extension-scripts-v2.zip` (artifact version 1abf8f2c-36ef-4e63-b94d-368d146b01cd): seis_lib.py and step1_stations.py to step14_report.py.
2. Place the arc file `7th-arc-sea-level-0019-29.csv` (version 94ff272d) and the raw metadata zips (versions f0693add, 0859bd2f) where seis_lib.py expects them (folder `seis/raw/`).
3. Run in order: `python step1_stations.py`, `step2_channels.py`, `step3_build.py`, `step4_tests.py` (network calls to FDSN dataselect; at most 4 in parallel), `step5_isc.py`, `step6_master.py`, `step7_noise.py`, `step8_tables.py`, `step9_pressure.py`, `step10_compare.py`, `step11_package.py`, `step12_stats.py`, `step13_inventory.py`, `step14_report.py`.
4. Inputs: raw metadata zips, arc file, ISC_station.zip, dataselect responses. Outputs: seis-stations-area-3000km.csv, seis-channels-open-20140308.csv, seis-dataselect-tests-2014-03-08.csv, seis-no-open-data-2014-03-08.csv, seis-pressure-hydrophone-infrasound-stations.csv, seis-network-summary-open-2014-03-08.csv, seis-nearest-stations-noise-0p5-5Hz.csv, seis-nearest-stations-waveforms-3h-20140308.zip, seis-download-provenance.csv, seis-comparison-*.csv, seis-nearest-stations-full-arc.csv, REPORT-seis.md.
5. The availability tests (step4) query live services; results may differ if a data centre changes its holdings.

### 2.2 Integrity check of the held 3-hour waveforms (SEIS-19), run on 25 Nov 2026
```python
import zipfile, hashlib, io, obspy, pandas as pd
z = zipfile.ZipFile(host.artifact_path('d073ed6d-8085-4496-8b5d-61e6083fc6f5'))
prov = pd.read_csv(host.artifact_path('c58a85a0-280e-4df6-badd-2f06a3cfb0c8'))
h = {n.split('/')[-1]: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()}
print((prov.file.map(h) == prov.sha256).sum(), 'of', len(prov))        # 46 of 46
print(sum(len(obspy.read(io.BytesIO(z.read(n))).get_gaps()) for n in z.namelist() if n.endswith('.mseed')))   # 0
```

### 2.3 Island seismometer track (ISL-01 to ISL-08)
Scripts (artifact versions): geom.py e306fb7e, detect.py 66fb56ff, 01_download.py 97bc9719, 01b_download_pass2.py b9d8829f, 01c_download_nwao.py 446d9bf5, 02_predict.py 4202e16b, 03_run_detect.py bcf6df9c, 06_roy16_relocate.py 7a02932d, 02b_add_roy16_seismic.py 142f23d0, 04_associate.py 64a27ada, 05_tables.py 766338a5, 07_reunion_array.py 26b48d05, 08_royer_set.py 84419723, 09_cmst_scan.py 721e9d8c, 10_impact_windows.py c00eb688, 11_figures.py cbf20113. Repository copies: branch claude-science-sep29, `Claude Science Project Sep 29/results/hydroacoustics/source-survey-supplement-2026-10-26/`.
Order: 01, 01b, 01c (download 606 MB, 6-10 March 2014), 02, 03, 06, 02b, 04, 05, 07, 08, 09, 10, 11.
Inputs: FDSN waveforms (re-download), hydro_data.sqlite version 6d525329 (hydroacoustics, live), known-events-6-10mar2014.csv version df0f8673, GEBCO_2026 grid (Mac Downloads, read only). Outputs: island-seismic-*.csv, island-impact-*.csv, royer-events-*.csv, roy16_relocation.json, fig1-fig4.
Blind status: steps 10 and 09 evaluate arrival windows on 8 March 2014. Do not re-run them before the blind test is released (COMMON-RULES-items-0-4.md line 10; START-HERE.md line 74).

### 2.4 Swissair 111 and airliner cases (SW-01 to SW-06, AIR-01)
Scripts: swissair111_seismic.py (f2e9c277), airliner_archive_scan.py (a0f71f23), make_figures.py (94f5c5bc). Input: swissair111-waveforms-1998.tar.gz (560885ff) or a fresh CNDC download for 3 Sep 1998 01:14-01:56 UTC. Outputs: swissair111-*.csv, airliner-ocean-impacts-*.csv, swissair111-lmn-record.png.
Clean-sheet WP7: `python swissair_lmn.py` in `~/Downloads/mh370-exchange/hydroacoustics/clean-sheet-2026-11-13/wp7-seismic/code/` reads `~/Downloads/mh370-inputs/seismic/swissair111/fdsnws.mseed` and `query.xml` and writes `../results/`. Its output is superseded (glitch included); do not reproduce it except to show the defect.

### 2.5 Maps (SEIS-24, SEIS-25)
The map tables seismograph-sites-in-map-2014-03-08.csv (91068359) and seismograph-sites-with-data-2014-03-08-coastal-australia.csv (b6b7b8c2) derive from seis-stations-area-3000km.csv. The map script was not found as a separate artifact in session 3e96dcaa (only the figures, captions and tables are saved); the plotting step cannot be reproduced from the saved files.

### 2.6 Values of this record
Every value in seismographic-current-results.csv was read by code on 25 Nov 2026 from the file named in source_location. The GE.CISI FIR stage values (ISL-07 note) were read with `obspy.read_inventory` from GE.CISI.--.BHZ.response.xml inside the 3-hour zip.

## 3. Inputs and outputs
Roles per file are in seismographic-bundle-manifest.csv (column role). Inputs: raw metadata zips, ISC list, arc file, miniSEED, StationXML, catalogues, CN records, TSB report. Outputs: all tables, figures and notes listed in sections 2.1 to 2.5.
