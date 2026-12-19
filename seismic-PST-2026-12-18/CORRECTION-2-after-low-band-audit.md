# Second correction: after Pete's low-band audit (18 Dec 2026)

No 8 March record was opened. Nothing was pushed. Pete's files were only read. This note supersedes the coupling tables in CORRECTION-after-Pete-review.md.

## Wording fix
The 24th crossing (YR.ME06, event 604544818, ratio 5.28) was excluded by Pete's **amplitude limits** (background 10,933 nm/s above 2,000; P-window RMS 57,752 nm/s above 10,000), not for a coverage gap. My earlier statement was wrong. I applied the same limits (background 0.05–2,000 nm/s, P-window below 10,000 nm/s, `eq_S_count.py`).

## Crossings with his limits (complete data, M ≥ 5, beyond 1,500 km)
- 6–8 Hz P: **37 of 2,577 (1.44%)**, against 1.49% from pre-arrival windows (39 expected). The 23 valid records of Pete's are all in the 37; the other 14 came from stations missing from the partial set.
- 1–3 Hz P: 230 of 2,564 (9.0%), against 0.47% noise.
- **S crossings** (S–P > 150 s, complete windows, three times the pre-P background): 1–3 Hz **20** against shifted controls (±20, 40, 60, 80 s) of 27, 26, 38, 22, 14, 11, 19, 26 (mean 22.9; Pete 22.6). At 2–4 Hz 30 against a mean 37.8; at 4–6 Hz 55 against 57.5; at 6–8 Hz 53 against 65.8. **No S arrival is detected on the vertical component in any band**, so the S window carries no signal to fit a path to. Pete is right.

## Leave-one-event-out of the path fit (same rules, complete data, `path_loo.py`, `results/loo/`)
Reproduced: removing ISC 604091439 (4 March 2014, 23:14 UTC, MS 3.65, 33.1°S 106.0°E, west of Australia) moves P at 1–3 Hz from 1.20 to 0.58 and S from 0.91 to −0.36.

| Band (Hz) | P: all events | P: leave-one-out range | S: all events | S: leave-one-out range |
|---|---|---|---|---|
| 1–3 | 1.20 | 0.58 to 1.29 | 0.91 | **−0.36 to 1.01** |
| 2–4 | 1.66 | 0.78 to 1.80 | −0.15 | −1.00 to −0.06 |
| 4–6 | 0.46 | −1.00 to 0.62 | −0.49 | −1.00 to −0.42 |
| 6–8 | −0.05 | −1.00 to 0.08 | −0.59 | −1.00 to −0.51 |
| 8–10 | −0.57 | −1.00 to −0.32 | −1.00 | −1.00 to −0.96 |
| 10–12 | −1.00 | −1.00 | −1.00 | −1.00 |

- Event 604091439 is the biggest mover in every band. It is a small, nearby event, and it sets the slope where the fit has any leverage at short range.
- **No band has a stable fit.** Only P at 1–3 and 2–4 Hz stays positive when it is removed, and the value falls by half. Everything else sits at or beyond the −1 limit, which means amplitude rising with distance. A fit that can return a negative exponent measures noise and selection, not a path.
- **Withdrawn, because they depend on the fit:** the "2.4–24×" (P) and "1–10×" (S) coupling figures, the 6.5% result and every "fitted path" row of the earlier tables. The earlier 95–750× is also withdrawn (it came from an assumed model, not data).

## Compare Pete's S block-power check with the gate
His, with real control-day blocks added to the signal power: 1–3 Hz S at q = 0.90, network noise below 1% (22 groups): **3.00% (n = 0.52) and 1.58% (n = 0.91)**; at 21 groups (my reported median) the noise is 1.56% and the detection 4.96% and 2.56%. Mine gave 6.5% at n = 0.52. His is better supported: it uses the observed blocks and their correlation (shared days, March 6), while my network null assumes independent log-normal stations and so understates noise coincidences (analytic ≈ 1% against 1.56% measured at the same group count). At matched noise his 3.0% replaces my 6.5%. Neither passes 5%, and the exponents behind both are not measured (above).

## Do earthquakes sit in the control-day noise? (`noise_mask.py`, `results/noise_mask.log`)
- The 4 March 2014 event arrives at about 23:15–23:40 UTC, outside the 00:00–04:30 UTC control windows, so it is not in the thresholds. (It still drives the path fit, as above.)
- Against the ISC box catalogue plus USGS global M ≥ 5 events (160 for March), 26 events have predicted P to S+240 s arrivals inside control windows. Masking P−20 s to S+240 s removes **1.78% of the 12.8 million blocks**.
- Station thresholds change by a median 0.0%; the 95th percentile of the change is 0.7–1.5% (q = 0.75 to 0.9967); the largest single cell moves 4–37% (q 0.95: 1.37). The network false-alarm rate therefore moves negligibly through the thresholds.
- Two M5.0–5.1 events (6 March 00:23 and 03:24 UTC) arrive inside 6 March's windows. That is a plausible cause of the day Pete found contributing many triggers, but I have not tested it. Control windows should be masked around catalogued arrivals in the next noise pass; the effect here is small.

## Exponent-free test: scale the earthquake records, no fitted path
At the same stations and the distances of the search area (1,189–3,791 km), for all 63 events M 3.6–6.3 (`eq_mag_scaling.py`, `eq_chain*.py`). Detection = P-window at least 3× pre-P background, fraction of records per event.
- **1–3 Hz:** the event fractions are at the noise floor for every event below M 4.9 and for most above it. Four of the 20 events M ≥ 4.9 exceed 5% (M 5.0 at 34%, M 5.6 at 74%, M 5.9 at 84%, M 6.3 at 9%); M 5.5 shows none. **2–4 Hz:** only M 5.6 (11%) and M 5.9 (23%). **4 Hz and above: no event up to M 6.3 shows an excess.**
- Source amplitude, by Brune ω² spectrum (3 MPa stress drop, P, free surface, same 173 km path as Swissair, Q 500): the Swissair impact has the same band amplitude as a quake of **M 1.2–2.0** (1.2–2.0 by band). Published analogues: BGS gives Lockerbie ML 1.3 in a book chapter; Wikipedia says 1.6; I found no published magnitude for Swissair 111 (the TSB report records the seismic event at 01:31:18 UTC only). At 1% seismic efficiency 2.74 GJ is M_E 1.8, which agrees.
- **To look like the smallest quake the network sees, the impact would need to be stronger than Swissair by about 72 dB at 1–3 Hz and 92 dB at 2–4 Hz (P)**, and **by at least 70–85 dB at 4–12 Hz (P)**, since nothing up to M 6.3 is seen there. For S the gap is at least 62–85 dB (M 5.0 reference) or 75–100 dB (M 6.3). The posterior's energy range (0.37–11.2 GJ against Swissair's 2.74) moves this by only −9 to +6 dB.
- **Energy check, independent of any model:** even if the whole kinetic energy became seismic waves, 11.2 GJ is an M_E of 3.5 (Gutenberg–Richter), against M ≥ 5 (2e12 J, about 180× more) for the weakest quakes the network sees at 1–3 Hz. At 1% efficiency the largest posterior impact is M_E 2.2.
- **Consistency of the fitted chain (Test 1):** carrying the Brune quake from 173 km out with the fitted exponents predicts 83% of 1–3 Hz records crossing for M ≥ 5 beyond 1,500 km; 8.7% are seen. Matching them needs a further −34 dB (stress drop 1–10 MPa: −28 to −41; exponents low to high: −26 to −42), at 2–4 Hz −32 dB, and at 4–12 Hz −35 to −47 dB (bounds). Even with the nearest, smallest events the offset is at least −17 dB. So the 173 km to 1,500 km leg is much lossier than the fitted exponent assumes, which is what the coordinator suspected. That is why the earlier gate figures understate the coupling needed by about 35 dB or more. (This test uses the unstable exponents; the exponent-free result above does not.)

## Assumptions in the scaling
Brune ω² source with 3 MPa (1–10 MPa moves the result by ±6 dB), average P (0.44) or S (0.60) radiation, free-surface factor 2, 10 s window, Q = 500 from the source to 173 km, ISC magnitudes treated as Mw (mixed Mw, mb, MS), the impact seen as a point source of the same spectral shape, the same path and phase as the ridge earthquakes (crustal P to land stations). The ridge events are 10–15 km deep in rock and the impact is at the sea surface. If ocean-borne energy (T phase) were the route, the test does not apply to it.

## Direct answer
- **P and S at the seismic stations: not detectable on this evidence.** The best single-band gap is about 62–72 dB beyond Swissair, against coupling uncertainty of roughly 20–30 dB (depth, geometry) and the 9 dB posterior energy range.
- The unknown that would change it: how much of the impact's energy is in 6–12 Hz at the sea-floor source and how that band survives 1,200–3,800 km. No earthquake of M ≤ 6.3 in the same region reaches the same stations there, so the empirical bound is already above 70 dB.
- **Not covered:** the T phase, and any 8 March look (still closed).
