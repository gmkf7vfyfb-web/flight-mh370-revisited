# Work order v2: seismic prediction and detection test for the MH370 impact (P, S, T)

Written 18 Dec 2026 (Claude, MH370 project) for Claude Sonnet. Pete Large is the user.
This replaces `WORK-ORDER-seismic-PST-search-for-Claude-Code.md` (same folder). That file stays as it is; its rules 1–7 still apply (section 2).
Method agreed with Pete in the doc "Seismic impact detection: method review and proposal" (https://claude.ai/artifact/9vFRwFt2JopfxKmtt4mhRE).

Read this whole file first. Ask Pete all your questions at once, at the start. Then work.

## 1. Task, in order

1. **Predict.** For every one of the 501,102 rows of the impact posterior, every station and every phase (P, S, T), predict the arrival time with a 2-sigma window and the signal energy against that station's own noise.
2. **Power gate.** Measure the detection probability for each row with injection tests. Stop a phase if its D10-weighted network detection probability is below 5 per cent (Pete agreed 5 per cent, 18 Dec).
3. **Test.** Only for the phases that pass the gate: score 8 March against 30 control days with one frozen pipeline.
4. **Report.** Per-row likelihood ratios, the rank of 8 March, the figures in section 7 and a short ASD-STE100 summary.

Do not open the 8 March records for any purpose before step 3. Steps 1 and 2 use only control-day records, earthquakes and calibration events.

## 2. Rules

Rules 1–7 of the old work order stay in force: show the signal first; look at every claimed arrival (response-removed waveform and spectrogram, ±60 s); windows from physics at about 2 sigma, not over-conservative; chance controls on 20 or more days plus time shifts, never multiply chance rates; no paper text; say plainly what you did not do; a negative result is a valid result.

Changes agreed 18 Dec:

- **No single phase is required.** P, S, T and water reverberation each add weight where the model predicts them. S is not required.
- **No fixed band levels.** Rule 4 of the old order (Level 1–4 bands taken from the Swissair record) is replaced. Swissair sets the source spectrum after its own path is removed (section 4.2). Each station uses the band where its predicted SNR is highest.
- **Use all 501,102 rows** in the file. Pete: ignore the 4-row difference from the 501,098 quoted earlier.
- **Freeze before 8 March.** Hash the full pipeline after it has run on the control days. Record the hash. Make no change after 8 March is opened. Any change after that is a new, labelled exploratory run.

## 3. Inputs

| Item | Path / source | Note |
|---|---|---|
| Impact posterior | `~/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz` (SHA-256 `11c4753e3bc43356c77793917cdf9344998256c936fff500a67c652782cc7d39`) | 501,102 rows. Fields: `latitude_deg`, `longitude_deg`, `impact_s_after_001929` (00:12–02:39 UTC), `kinetic_energy_j` (0.26–12.8 GJ), `vertical_kinetic_energy_j`, `flight_path_angle_deg_descent_positive`, `ground_speed_mps`, `log_weight_D10` (Holland bias), `log_weight_D7` (timing only). |
| Station list | `~/Documents/MH370-analysis/direct-PS-2026-12-17/channels.csv` (277 vertical channels) and `network.csv` (271 usable, 99 groups at 80 km) | Six S1 stations at 10 Hz are useless above 5 Hz. 51 stations at 20 Hz cannot record 10–12 Hz. |
| Existing 8 March records (00:00–03:00 UTC) | Claude Science archive `~/.claude-science/orgs/*/artifacts/proj_9cc*/975e*/vd073*.zip` and single files in that project; `~/Downloads`; `~/Documents/MH370-analysis/seismic-detection/field_records/` | `~/.claude-science` is **read only**: never move, edit or delete anything there. `~/Documents` is iCloud-synced; files may need to download before they can be read. |
| Swissair 111 | `~/Downloads/mh370-inputs/seismic/swissair111/fdsnws.mseed`, `query.xml` | CN.LMN, 173 km, 55 m water. Spike at +102–103 s is an instrument fault. |
| Hydroacoustic predictor (T phase and source spectrum) | specialist-hydroacoustic-module; 26 Nov report v3 (`/mnt/project-files/seismic/report-seismic-transfer-and-8march-test-v3.md`) for the H01W-to-station T transfers | Reuse; do not rebuild. |
| Prior work (data and code only; do not trust conclusions) | `direct-PS-2026-12-17/`, `FB08-STPHI-17dec/` (claim withdrawn), `seismic-detection/`, `seismic-audit-2026-12-16/` | Check every reused number against the raw record. |
| Paper figures to extend | `~/Downloads/DEC 9 DRAFT Flight MH370 Revisited.pdf`, page 15, Figs 8 and 9 | Section 7. |

## 4. Method

### 4.1 Timing (per row, station, phase)

- Origin = row impact time. For P and S add the water transit to the seabed (GEBCO depth / 1.5 km/s).
- P and S: ak135 first arrivals (Pn/P, Sn/S) from the row position (ObsPy TauP). Also compute iasp91.
- T: 1.48 km/s along the GEBCO path; remove blocked paths; add a conversion delay at the receiving slope with its own uncertainty.
- Path correction: measure ak135 residuals per station from catalogued earthquakes (ISC) on the Southeast Indian Ridge and Broken Ridge near the posterior. Use the mean as a correction and the scatter as its sigma.
- 2-sigma window = quadrature sum of path scatter, |ak135 − iasp91|, station clock quality (miniSEED timing flags) and pick error. The rows carry the position spread; do not add it to the window.
- Check: ak135 must reproduce Swissair (predicted P +28.3 s, S +48.9 s; observed +27.5 s, +48.3 s).

### 4.2 Energy (per row, station, phase, band)

- **Source spectrum.** Start from the Swissair CN.LMN record. Remove its 173 km path (geometric spreading and regional Q), site response and the 55 m water-depth effect. Scale to each row by kinetic energy (and entry angle and speed where the hydroacoustic predictor supports it). State every assumption.
- **Seabed coupling.** P transmission at the seabed under each row, with a wide stated prior. Bound it with the known-energy events in 4.4.
- **Path.** Empirical transfer per station and band from the ridge earthquakes: measured amplitude against ISC magnitude and distance on the real path. Physics cross-check: geometric spreading and frequency-dependent Q per path class.
- **Water reverberation.** The pulse repeats every 2 × depth / 1.5 km/s (about 5 s at 4 km). Include it in the template.
- **T phase.** Use the H01W-to-station transfers of the 26 Nov work.
- **Noise.** Each station's own noise per band and clock hour, from the control days.
- Output: predicted SNR per row, station, phase and band (median, 5–95 per cent).

### 4.3 Template and arrays

- P: short pulse with the source spectrum, filtered by the station path, followed by water reverberations. S: same, scaled by the measured S/P ratio of the ridge earthquakes.
- Beamform clustered stations along the direction and apparent speed each row predicts: PSAR (AU.PSA*, 13 elements), Réunion (PF/YV), Mauritius (3E), Madagascar (YR), 1K array. Add WRA and ASAR array data if they can be fetched.

### 4.4 Validation (before the power gate)

- Swissair: the full pipeline must find P and S at CN.LMN.
- Ridge earthquakes: the pipeline must find small catalogued events at the same stations. This gives each station's real detection threshold in magnitude units.
- Known-energy impacts: collect every aircraft, helicopter, rocket-stage and bolide ocean event with an estimable kinetic energy and any seismic, hydroacoustic or infrasound record. Start with:
  - Swissair 111 (173 km).
  - Mi-8, Barentsburg, Svalbard, 26 Oct 2017: seismic and infrasound at 2.5 km (Vinogradov and Fedorov 2019, https://link.springer.com/article/10.1134/S0001433819070107; NSIA report 2020/04).
  - Starship Flight 6 Super Heavy booster splashdown and explosion, 19 Nov 2024, about 32 km offshore: air waves at nodes 6–32 km away, no clear direct P or S (Zheng, Carrasquilla et al. 2026, SRL, https://pubs.geoscienceworld.org/ssa/srl/article/doi/10.1785/0220260136/800289/Seismic-Signals-of-the-19-November-2024-SpaceX). Get the full paper and the booster mass and speed.
  - Brown et al. 2026 (arXiv 2604.12723): no hydroacoustic bolide detections; cites about 1e-4 coupling for an aircraft ocean impact. Find that source.
  - Search for further rocket-stage splashdown records.
  Use these to bound coupling against energy and range.
- Injection: add the predicted signal for each row into control-day noise at the predicted level. Measure how often the detector finds it. This gives the detection probability per row, station and phase.

### 4.5 Power gate

- For each phase (P, S, T) compute the D10-weighted network detection probability (also D7).
- If it is below 5 per cent, stop that phase. Report it as not testable, likelihood ratio near 1.
- Report the gate result to Pete before step 3, with the Fig 9 numbers (section 7).

## 5. Detection test (phases that pass the gate)

1. Freeze and hash the pipeline (section 2).
2. Each record: remove the response; filter to the station's predicted best band; envelope; divide by the noise level of the same station and clock hour from the control days.
3. Each row: sum the normalised envelopes of all stations and beams inside the row's 2-sigma P, S and T windows. Weight each station by its predicted SNR for that row. S counts only at the row's own S−P time.
4. Day outputs: (a) detection statistic = highest row score of the day; (b) likelihood ratio for every row, signal against noise, calibrated by the injections. The weighted sum over the posterior is the evidence for the whole posterior.
5. Null: the identical pipeline on 30 control days (1–7 and 9–31 March 2014, same clock hours) and on 8 March with all records shifted together by 10–60 min. p = (null days at or above 8 March + 1) / (null days + 1). With 30 days the smallest p is 0.032.
6. Vet every row score above the null 95th percentile: rule 2 plots; beam direction and apparent speed; S−P and reverberation period; ISC and USGS catalogue check; at least two independent site groups.
7. Report P/S and P/S/T separately.

## 6. Data to fetch (approved by Pete, 18 Dec 2026)

Public FDSN only (EarthScope/IRIS, GEOFON, RESIF, AusPass): all 277 channels (verticals; horizontals where they exist), 00:00–04:30 UTC, on 8 March 2014 and the 30 control days. Plus WRA and ASAR array elements if public. Plus ridge earthquake records for the calibration.
Pete approved this fetch in writing on 18 Dec 2026. Estimate the download volume and disk space first and tell him before you start.
BMKG (network IA) refuses with HTTP 403. Do not try to get around it. H01W and H08S raw data and IMS infrasound are not public. List what is missing.

## 7. Paper figures (Figs 8 and 9 of the Dec 9 draft)

- Fig 9(b): add one curve per seismic phase (P, S, T): share of the 99 per cent region against the required margin above background (dB), with the same definition as the hydrophone curves. Do not fix the x-axis in advance; set it from the results.
- Fig 9(a): seismic sites above background per candidate.
- Fig 8: the kinetic energy needed for a 50 per cent seismic detection, if it falls inside the plotted range.
- Use the jon-figures skill (Journal of Navigation form). Caption in a separate file.

## 8. Machines and memory

- Mac, 64 GB. Use the mac-memory-guard launcher for any parallel jobs (two crashes came from unguarded launches).
- Deskstar (`ssh deskstar`, 88 threads) for heavy jobs.
- Pete frees disk space himself.

## 9. Deliverables

1. Per row, station and phase: predicted time, 2-sigma window, predicted SNR (median, 5–95 per cent).
2. Validation results (Swissair, ridge earthquakes, known-energy events, injections).
3. Power gate result per phase, with the Fig 9 numbers. Stop here and report to Pete.
4. If any phase passes: rank of 8 March, p-value, candidates with plots, per-row likelihood ratios (D10 and D7).
5. Fig 9 (and Fig 8 if relevant) in JON form.
6. All code, logs, hashes and tables in a new dated folder under `~/Documents/MH370-analysis/`, committed to the repo branch `claude-science-sep29` of `gmkf7vfyfb-web/flight-mh370-revisited`.
7. A short ASD-STE100 summary.
