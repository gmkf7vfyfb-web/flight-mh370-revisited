# Power gate: P and S seismic detection of the MH370 impact (18 Dec 2026)

Scope: work order v2, steps 1 and 2. No 8 March record was opened. Only control days (1–7, 9–31 March 2014), Swissair 111, and 63 ridge earthquakes of 2014 were used.

## Result (D10 weights; network detection = at least 2 independent site groups)

| Case | Phase | P(≥2 groups) | P(≥1 group) | Best station, signal vs detection threshold (median row) |
|---|---|---|---|---|
| Upper bound: spreading 1/r, no loss, coupling as Swissair | P | 0.011 % | 1.6 % | −10.7 dB |
| Upper bound | S | 0.086 % | 4.4 % | −8.2 dB |
| Central: r^-1.5, Q 1000, coupling as Swissair | P | 2e-10 % | 4e-4 % | −42 dB |
| Central | S | 1e-11 % | 4e-5 % | −53 dB |
| Central, coupling ×0.1 (amplitude) | P, S | below 1e-13 % | below 1e-5 % | −62 and −73 dB |

D7 (timing only) gives lower values in every case (P upper bound 0.003 % for ≥2 groups).
The gate is 5 %. P and S fail it in all cases, including the upper bound. P and S are not testable: likelihood ratio near 1.

T phase: not re-run. The 26 Nov report gives a best-station margin of −39 dB (median) and −31.6 dB for an ideal sum over 208 stations. It gives a 11 % average chance that at least one site station exceeds its threshold. That 11 % comes from the upper tail of the assumed transfer scatter, not from a measured limit. I did not compute ≥2 groups for T. Pete decides whether T goes on to step 3.

## What was done

1. Arrival times, ak135 and iasp91, 501,102 rows × 271 stations, with water transit from GEBCO 2026. ak135 reproduces Swissair: P +28.4 s, S +48.9 s (observed +27.5, +48.3).
2. Noise: response-removed 10 s RMS velocity per station, band (1–3, 2–4, 4–6, 6–8, 8–10, 10–12 Hz) and clock hour from the 30 control days. 246 stations have data. Response gain taken at the band centre.
3. Source: Swissair CN.LMN at 173.4 km, 2.74 GJ (value used in earlier work). Amplitude scales as sqrt(KE). Swissair P and S exceed the largest of 36 pre-impact blocks by 1.7 to 6.1 times in 4–6, 6–8 and 8–10 Hz: the method finds Swissair.
4. Path: physical model, because the earthquake fit failed (below). Detection threshold = 99.67 % of the station's own block RMS (1 % false alarm per 30 s window). Signal added to the noise distribution at block level (power sum). The tail of the noise was fitted between the 90 % and 99.67 % points; it matches the empirical tail (excess probability at 0.8 × threshold: 0.0055 fitted against 0.0051 observed, median over 243 stations).
5. Network: best band per station; one detection per 80 km group; Poisson-binomial over the 99 groups.

## Ridge earthquakes (63 events, ISC, 2014, M 3.5–6.3)

At 6–8 Hz, the share of station records with P at least 3× the noise (9.5 dB) is 1–4 % for events beyond 3,000 km at every magnitude up to 6.3. That equals the chance level. Within 1,500 km, 11–50 % of records show detections (22 records for M 3.5–4, 9 for M 4.5–5, 2 for M 5–5.5): too few to measure. Between 1,500 and 3,000 km the share is 10 % for M 3.5–4 (374 records, mostly one swarm region) and 0–0.4 % for M 4–6.3. So these stations do not see M 6 ridge earthquakes at 6–8 Hz beyond about 1,500 km. The impact (about 10 GJ) is far weaker than these.

## Declared limits

- The earthquake path fit (censored regression of amplitude on magnitude and distance) failed: the data are noise-limited and it returned unphysical spreading (8–18). I used no fitted path. The upper bound is generous, so the gate conclusion does not depend on the fit.
- Coupling from a 4 km deep sea to the seabed is not bounded by data. Known-energy events (Mi-8 Svalbard, Starship booster, other splashdowns, Brown et al. 2026) were not collected. The cases above show the result for coupling equal to Swissair (55 m water, the maximum) and 10× less.
- Injection was at block level, not full waveform.
- Station terms, path scatter windows, beamforming of arrays (PSAR, Réunion), WRA and ASAR, and the full per-row SNR and 2-sigma window tables were not produced. Per-row P and S SNR (best band, dB, float16) is on the drive: `MH370-seismic/work/gate/snr_*`.
- 25 of 271 stations have no usable noise cell. Two station-days (GE.KAAM on 20 March, GE.BKB on 27 March) are unreadable in the source files.
- Earthquake magnitudes mix Mw, MS and mb.

## Files

Code, tables and hashes: this folder. Raw data: `/Volumes/Porsche 1TB Backup/MH370-seismic/`. Code hash list: `results/code-sha256.txt` (SHA-256 of that list: 7832c858d0bc923c4df8ec906c596a46bd9eed9e0dee8299275ad8929fff2135). No detection pipeline for step 3 was frozen, because no phase passed.
