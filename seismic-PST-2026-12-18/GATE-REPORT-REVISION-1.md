# Gate report, revision 1 (18 Dec 2026): answer to the outside critique and four further tests

This revision replaces the result table and the wording of the first gate report. No 8 March record was opened.

## 1. The critique, point by point

| Claim | Verdict | Evidence |
|---|---|---|
| Swissair is not a defensible upper bound | **Right.** I called the Swissair-coupling case an "upper bound". It never was one: coupling above Swissair was not tested. | Label corrected. The case is now "optimistic path, Swissair coupling". Coupling up to +70 dB above Swissair is now swept (section 2). |
| The earthquake calibration failed | **Right.** | The censored regression returned spreading exponents of 8 to 18 and a negative magnitude term. The path is therefore a model assumption, not a measurement. It is the largest uncertainty (about 40 dB between the two path cases). |
| The model assumes propagation losses without empirical validation | **Right.** | Two path cases are shown, not one. Neither is validated. |
| The injection test used estimates of signal power, not waveforms | **Right for the first gate.** Now done with real waveforms (section 5). | Swissair P and S waveforms, band-passed and response-removed, were added to 30 control days at 24 stations, 453,880 trials. |
| The code subtracts the false-alarm probability before the network probability | **Right.** In `gate.py` each station-band probability was `max(p_signal − p_noise, 0)` before the group and network combination. | A network false-alarm rate is not the sum of station rates, so the first numbers were not calibrated probabilities. Replaced by a calibrated rule (section 2): the network count threshold is set so the noise-only tail is 1 %, then the detection probability is measured at that threshold. |
| The model does not test coupling stronger than Swissair | **Right.** | Now tested (section 2). |
| Gualtieri et al. (2014) shows water-column amplification | **Partly right.** It is a real paper (GJI 197, 1096–1106). It models the ocean site effect on noise body waves from surface sources: strong dependence on period and ocean depth, stronger for P than S, from multiply reflected P waves in the ocean. It treats microseism periods, not 4–12 Hz. | I read the abstract and summaries only, not the full text. It supports the mechanism, not a size at 4–12 Hz. I allowed a resonance gain (up to +8 dB) in section 3. |

Two statements in my first report were too strong and are withdrawn: "upper bound", and "not testable" without conditions.

## 2. Test 1: coupling needed for a 5 % network detection (D10 weights)

Rule: network detection = number of site groups above their own station threshold, with the count threshold k* chosen per row so that the noise-only tail is at most 1 %. Detection probability is then measured at k*. The station threshold quantile was varied (75, 90, 95, 99 %); 6,000 rows drawn by D10 weight; Swissair waveform level scaled by sqrt(KE/2.74 GJ).

Coupling needed, in dB of amplitude above Swissair (power-of-ten amplitude factor in brackets):

| Path | Station threshold | P | S |
|---|---|---|---|
| Optimistic (1/r, no loss) | 75 % | +7.5 (2.4×) | +5.0 (1.8×) |
| | 90 % | +7.5 | +5.0 |
| | 95 % | +12.5 | +10.0 |
| | 99 % | +7.5 | +5.0 |
| | 99.67 % (20,000 rows) | +6 | +4.5 |
| Central (r^-1.5, Q 1000) | 75–99 % | +45 to +50 (180–320×) | +52.5 to +57.5 (420–750×) |

At Swissair coupling (0 dB) the detection probability is 0.8 to 2 % on the optimistic path (noise-only tail 0.6 %) and 0.7 to 1 % on the central path. The result does not depend on the station threshold. The earlier single-station margins (3.4×, 2.6×, 126×, 438×) are the same quantity for one station; the network needs less.

## 3. Test 2: physical coupling, 4 km of water against Swissair's 55 m

Terms (script `phys_K.py`): spherical spreading of the water-borne pulse to the seabed, 55 m / depth (about −37 dB at the median depth, 3,893 m); seabed transmission 0.3 to 3 (sediment against basalt impedance; not known per row); water-column reverberation, band-average power gain 1.56 (+1.9 dB), single resonance peak up to +8 dB.

Coupling relative to Swissair, D10-weighted, in dB: low −47.5, central −35.1, ceiling −19.5.

At the ceiling, the optimistic path still falls short by 27 dB (P) and 25 dB (S). At the central value it falls short by 42 dB. On the central path the shortfall is 65 to 77 dB. This is a simple scaling model, not a full-wave calculation (no sediment layering, angle or source depth). It supports "weaker than Swissair"; it does not prove a value.

## 4. Test 3: empirical anchors with known energy

- Mi-8, Barentsburg 2017: a land crash. It gives no ocean coupling.
- Starship Flight 6 booster (Zheng, Carrasquilla et al., SRL 2026): the abstract reports air waves from the booster relight and the splashdown and explosion, 39.3 s apart. The splashdown was a controlled soft landing in the Gulf. I found no impact energy and no seismic coupling number. I did not read the full paper (not found online here).
- McCormack et al. (arXiv 2604.12723): a single airplane impact gives about 1e-4 energy coupling into the SOFAR channel. It is a hydroacoustic coupling, not a seismic one.

So there is no measured deep-water seismic coupling for an aircraft impact. Test 3 gave no anchor.

## 5. Test 4: real-waveform injection

Swissair P and S waveforms (4–12 Hz bands) were added at random times to control-day records of 24 stations (the best site group per 80 km group). Detection = a 10 s block overlapping the injection exceeds the station's own threshold. 453,880 trials per amplitude level, per station-quantile.

Detection fraction at amplitude 0.7 × the 99.67 % threshold (empirical against analytic model): 0.06 against 0.09. At 1.0 ×: 0.32 against 0.99. At the 75 % and 90 % thresholds the model is within about 0.05 of the measured detection fraction at every level; at 95 % and 99 % within about 0.15. The analytic model overstates detection near threshold, because the injected pulse often falls across two 10 s blocks. So the analytic gate is, if anything, favourable to detection. The first-gate and revision-1 coupling numbers are therefore lower bounds on the coupling needed, by about 1 to 3 dB. Full tables: `results/injection_vs_model.json`.

## 6. Revised conclusion

- At Swissair coupling, P and S network detection is about 1 to 2 % on the most optimistic path I built, and about 1 % on the central path. Both are below the 5 % gate.
- To reach 5 %, the impact would need at least 5 to 8 dB more coupling than Swissair on the optimistic path, or 45 to 58 dB more on the central path. The physical estimate says coupling is 20 to 47 dB less than Swissair, not more.
- This is a model result with a very large path uncertainty (about 40 dB between the two path cases). It is not a calibrated limit. It rests on two things I did not measure: the path loss and the deep-water coupling.
- T phase: unchanged. Not re-run; needs your decision.

## 7. Still not done

Fitted path from earthquakes (failed; needs larger events or a different method); full-wave seabed transmission model; array beamforming; WRA and ASAR; per-row window tables; Fig 8 and 9 numbers; T-phase re-run.
