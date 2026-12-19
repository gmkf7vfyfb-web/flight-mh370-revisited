# Correction after Pete's review of MI8-AND-PATH-LOSS.md (18 Dec 2026)

No 8 March record was opened. Nothing was pushed. Pete's files were only read.

## Short answer
Pete is right on both points, and I found a third fault in my own data while checking.

1. **"95–750×" double-counted attenuation.** It came from the earlier central model (r^-1.5 plus Q = 1000), not from the fitted path. The Mi-8 report then applied it to the measured 1–4 Hz path, where the fitted exponent already contains attenuation. That claim is withdrawn.
2. **"Zero earthquake detections at 6–8 Hz" was wrong as worded.** Pete's count is the same rule on my files, and it is correct. The correct statement is that crossings occur at about the noise-only rate (see below).
3. **My earthquake measurements were incomplete for 7 of the 12 strong events.** They were made before the EPOSFR and IRIS downloads finished (about 130 stations instead of about 220). Pete's 1,776 and my first path fits used those partial files. All 63 events were re-measured (`eq_out2/`, code `eq2.py`); the earlier `eq_out/` is untouched.

## Earthquake crossings on the complete data (rule: P-window RMS ≥ 3 × RMS of 90 s ending 20 s before P; M ≥ 5; ≥ 1,500 km)
Noise-only rate measured on the same stations and events at 6 windows 150–650 s before the predicted P (never assumed). Code `eq_valid.py`, `eq_valid_agg.py`, `eq_strat.py`.

| Band (Hz) | Records | Crossings at P | Noise-only rate | Expected from noise | P(≥ observed) |
|---|---:|---:|---:|---:|---:|
| 1–3 | 2,645 | 231 (8.7%) | 0.47% | 12 | < 1e-100 |
| 2–4 | 2,645 | 64 (2.4%) | 0.79% | 21 | 3e-14 |
| 4–6 | 2,645 | 29 (1.1%) | 1.18% | 31 | 0.67 |
| **6–8** | **2,645** | **38 (1.4%)** | **1.49%** | **39** | **0.61** |
| 8–10 | 2,082 | 35 (1.7%) | 1.78% | 37 | 0.65 |
| 10–12 | 2,082 | 41 (2.0%) | 1.99% | 41 | 0.54 |

- All 24 of Pete's crossings (his 23 plus one) are in my 38. The other 14 come from stations that were missing from the partial files.
- At 6–8 Hz the crossings are **not distinguishable from noise**: observed 38 against 39 expected (37 with station-specific null rates). Nothing rises with magnitude (observed/expected: 10/15, 11/9, 14/10, 3/2.5) or falls with distance (2/2.1, 22/19.8, 10/10.4, 4/4.4); no event departs from its expectation (smallest p = 0.08).
- The peak time inside ±60 s of the predicted P is within ±5 s for 34% of crossings and for 38% of the noise-only crossings. Timing does not separate them.
- At 1–3 Hz and 2–4 Hz the earthquakes are clearly detected at P, out to 8,000 km. So the method works, and the earthquakes show real signal below 4 Hz and none above 4 Hz that can be told from noise.
- Verdict for the 6–8 Hz crossings as a population: **noise**. For individual records: undetermined. I agree with Pete that this neither shows nor excludes 6–8 Hz propagation.

## The BKNI and SHL arrivals (11 May 2014, ISC M5.91, USGS Mww 5.8, 610593245)
My own response removal at band centre, windows at the predicted P (±4 s search), noise-corrected, 6–8 Hz:

| Station | Range | Background | Ratio | Amplitude | Peak of best 10 s window |
|---|---:|---:|---:|---:|---|
| GE.BKNI | 5,353 km | 62.6 nm/s | 8.2 | 509 nm/s | at the predicted P (0 s) |
| IN.SHL | 8,180 km | 20.6 nm/s | 3.1 | 60 nm/s | **+32 s**, ratio 4.2 (87 nm/s) |

- Neighbours: five stations within 350 km of BKNI and seven within 330 km of SHL show 6–8 Hz ratios of 0.5–1.8 (none ≥ 3). The 1–3 Hz earthquake arrival is visible at some of them (MY.KOM 5.0, PS.PSI 2.7, CHNR 5.5), so the neighbours had the earthquake but not the 6–8 Hz burst. Of 86 stations within ±600 km of BKNI's range, 1 other crossed at 6–8 Hz (1.2%, the noise rate) and 7 at 1–3 Hz.
- Direction (Pete's three-component analysis, polar.csv, which I read but did not repeat because my files hold only vertical channels): expected back-azimuth 181° (BKNI) and 174° (SHL); apparent 6–8 Hz azimuth 317° and 312–332°, incidence 78–84° where a teleseismic P arrives at about 20–30°. That is not P-like.
- Radiation pattern (USGS moment tensors: near-vertical strike-slip, strikes 33° and 123°; take-off 27° and 21°): both stations lie 30–40° from a nodal plane, with P factors 0.23–0.30 (BKNI) and 0.16–0.25 (SHL). The pattern accounts for at most a factor 1.2–1.7 in amplitude, not 5.
- **Reading: undetermined, leaning against.** BKNI is unusual against its own 4 h (Pete: 0 of 695 control windows as high), so something happened there, but it fails the direction test, the neighbours do not show it, and SHL's own largest window is 32 s late.

## The two-station exponent n ≈ 3.9
- Reproduced: with my amplitudes n = 5.0 ± 1.2 (noise scatter of the 10 s RMS only; ln-scatter 0.36 from the 10,000 pre-arrival windows). With SHL's best window n = 4.2. Pete's 3.91 is inside this range.
- **It cannot be trusted, for four reasons.**
  1. Both stations were picked because they crossed, so both amplitudes are biased upward, and the SHL window depends on the anchor (60 to 92 nm/s).
  2. Radiation differs by up to 1.7× and site response is unknown.
  3. With exponential attenuation the local slope between 5,353 and 8,180 km (about 6,500 km) is larger than the slope nearer the source. With geometric spreading 1 the slope of 3.9 means an attenuation of about 4.5e-4 per km, which is a slope of about 2 at 2,500 km.
  4. **The nearer stations contradict it.** Anchored on BKNI's 509 nm/s, a decay of n = 3.9 predicts 6,000 nm/s in the 2,500–3,500 km bin and 14,000 nm/s below 2,500 km. The measured median there is 1 nm/s and the 99% noise upper limit about 8 nm/s. Of 171 stations closer than 5,000 km, the BKNI-anchored prediction exceeds the noise upper limit at 153 for n = 3.9 and at 151 even for n = 1. Reading it the other way, the upper limits require amplitude to rise with distance (median implied exponent −7.7). Even the pure-exponential reading predicts about 2.5 orders more than seen nearer.
- What it implies: nothing about 1,189–3,791 km. A power law with n = 3.9 would have made the nearer stations record huge 6–8 Hz signals, and none did. So BKNI and SHL do not sit on a common attenuation curve with the rest of the network. It is not a path-loss measurement.

## What two real 6–8 Hz arrivals from an M5.9 would and would not imply
- Radiated seismic energy of Mw 5.9 is about 4.5e13 J (M0 8.9e17 N·m × 5e-5). The posterior's impact energy is 0.37–11.2 GJ, which is 8e-6 to 2.4e-4 of that. With equal seismic efficiency and spectral shape the amplitude ratio is the square root, **−51 to −36 dB**: 481 nm/s at 5,353 km would be 1.3–7 nm/s, and 92 nm/s at 8,180 km would be 0.3–1.4 nm/s.
- **Would imply:** at most that 6–8 Hz energy from a ridge earthquake is occasionally recorded at 5,000–8,000 km. That is a lower bound on transmission for those two paths if the bursts are real, not an upper bound on loss.
- **Would not imply:** anything about coupling of an impact at 4 km depth, anything about attenuation at 1,189–3,791 km, or that a 6–8 Hz impact signal is detectable. The earthquake's 6–8 Hz is the tail of a source whose corner frequency is near 0.3 Hz, so equal spectral shape is not a safe assumption. The gate (below) uses the Swissair source spectrum instead.

## Corrected path-loss fit (complete data, 63 events; effective exponent including attenuation, 95% profile interval; `path_fit3.py`, `results/pf2/`)
| Band (Hz) | P | S |
|---|---|---|
| 1–3 | **1.20 (0.91–1.50)**, 24 events | **0.91 (0.52–1.34)**, 33 events |
| 2–4 | **1.66 (1.19–2.12)**, 28 events | −0.15 (−0.48–0.26) not measured |
| 4–6 | 0.46 (−0.01–0.98) not measured | −0.49 not measured |
| 6–8 | −0.05 (−0.57–0.51) not measured | −0.59 not measured |
| 8–10 | −0.57 (−1.0–0.28) not measured | −1.0 not measured |
| 10–12 | −1.0 not measured | −1.0 not measured |

The earlier values (P 1–3 Hz 1.52, 2–4 Hz 2.14) came from the partial files. The scatter around the fits is large (0.9 to 2.4 decades, with unmodelled glitches and other events), so the intervals are probably too narrow and not trustworthy to better than their stated width. Above 4 Hz the fit finds no decay with distance, which is unphysical and means the detections are noise, not path. **There is no measured path at 4 Hz and above.** The fit covers 300–9,000 km of earthquake (crust and mantle) paths, not the ocean paths to the MH370 stations at 1,189–3,791 km.

## Coupling needed for a 5% detection chance, fitted path alone (no extra Q)
D10-weighted posterior, 6,000 resampled rows, 80 km groups, network rule calibrated to ≤ 1% noise-only, relative to Swissair at 2.74 GJ (`gate4.py`). Block alignment makes these about 1–3 dB low. Exponents low/mid/high are the ends and centre of the 95% interval; 4–6 Hz is floored at 0.5, and every band without a measured path uses n = 1 (optimistic) unless stated.

| Case | Station threshold q | Low | Mid | High |
|---|---|---|---|---|
| P, measured bands only (1–3 and 2–4 Hz) | 0.90 | +12.5 dB (4×) | +20 dB (10×) | +27.5 dB (24×) |
| P, measured bands only | 0.99 | +7.5 dB (2.4×) | +17.5 dB (7.5×) | +25 dB (18×) |
| P, adding 4–6 Hz (n 0.5–0.98, not measured) | 0.90 | +5 dB (1.8×) | +5 dB (1.8×) | +17.5 dB (7.5×) |
| P, all bands, ≥ 6 Hz n = 1 / n = 1.5 assumed | 0.90 | +5 dB / +5 dB (1.8×) | | |
| S, 1–3 Hz only | 0.90 | 0 dB (1×) | +10 dB (3.2×) | +20 dB (10×) |

So **"95–750×" is replaced by roughly 2× to 24× for P and 1× to 10× for S**, depending on exponent, threshold and which bands count. The old figure came from an assumed model that is not supported by the fit, so it is withdrawn. At 0 dB the S detection probability is already 5.4–6.5% in the low-exponent cases (null about 1%), so the optimistic S case stays open, in line with Pete's 4.6%.

The ranges depend strongly on 4–6 Hz, where Swissair's source is strong but the path is unmeasured; this is what moves the answer from 24× to 1.8×. The Swissair source at 1–3 and 2–4 Hz sits at the noise (SNR 0.3–1.8 dB), so the reference level itself is poorly known there.

## Established and open
**Established**
- Earthquakes from the ridge (M ≥ 5) are detected at P in 1–3 Hz (8.7% of records against 0.5% noise) and 2–4 Hz (2.4% against 0.8%) out to about 8,000 km, and not above 4 Hz beyond the noise rate.
- The 6–8 Hz threshold crossings (38 of 2,645) occur at the noise-only rate (1.49%, 39 expected), with no dependence on distance, magnitude or event, so they are not evidence of propagation.
- "95–750×" is not supported; the fitted path alone gives 2×–24× (P) and 1×–10× (S) when the measured and bracketed bands are used.
- The n ≈ 3.9 from BKNI and SHL is contradicted by the nearer non-detecting stations and is not a path-loss estimate.
- Mi-8 is a second water-impact reference, and it does not establish coupling at 4 km depth.

**Open**
- Path loss at 4 Hz and above, and so whether 6–12 Hz is usable, is unmeasured.
- Whether the BKNI and SHL bursts are earthquake energy at all (undetermined, leaning against).
- Ocean-path loss to the MH370 stations at 1,189–3,791 km, and coupling at 4 km depth (nothing measured).
- The optimistic S case (about 5% at Swissair coupling and n = 1 or lower), the T phase (not re-run), and whether the 5% gate counts noise coincidences.

Decisions still with Pete: whether to test T against 8 March, whether to push the code to branch `claude-science-sep29`, and the 5% definition.

## Addendum (coordinator's two questions)

**1. 23 or 24 crossings.** Pete's 23 is right. His `joined.csv` holds 24 records with ratio ≥ 3 at 6–8 Hz; the extra one (YR.ME06, event 604544818, ratio 5.3) is flagged `valid = False` there, because of a coverage gap, and he excluded it from his count. My 38 includes it, since my script does not test that gap. So the 23 valid records of his are all among my 38, and the other 15 are the stations missing from the partial files (14, plus that gap record).

**2. Is 1–4 Hz a band where the impact could be detected?** Mostly not, so the "2.4–24× for P and 1–10× for S" figures need that caveat.
- Swissair source at 173 km (noise-subtracted 10 s RMS, nm/s): P 4.3 at 1–3 Hz (SNR 1.8 dB) and 0.34 at 2–4 Hz (SNR 0.3 dB, effectively noise); S 5.6 at 1–3 Hz (SNR 2.8 dB) and 3.2 at 2–4 Hz (SNR 9.4 dB). At 6–8 Hz they are 2.6 (P) and 3.5 (S) over noise of 0.5. The 1–4 Hz reference level is therefore poorly known, and the coupling factors are relative to it.
- Station noise on the MH370 network (10 s RMS, 10th percentile / median over stations): 1–3 Hz 5.8 / 37 nm/s; 2–4 Hz 3.0 / 25; 4–6 Hz 2.1 / 17; 6–8 Hz 1.7 / 12.
- At 1,200 km with the fitted exponent the Swissair-level P is about 0.4 nm/s at 1–3 Hz, which is 23 dB below the quietest 10% of stations; S at 1–3 Hz is about 1 nm/s. Even +20 dB of coupling puts P at about 4 nm/s, against a median noise of 37. The 1–3 Hz band could only matter for the quietest few stations. The Mi-8 record (no 1–3 Hz signal) and Pete's test both agree.
- Single-band runs at n = 1, q = 0.9, coupling for 5%: P: 1–3 Hz +15 dB, 2–4 +27.5, 4–6 +17.5, **6–8 +7.5**, 8–10 +10, 10–12 +17.5. S: 1–3 +12.5, 2–4 +10, 4–6 +15, **6–8 +5**, 8–10 +7.5, 10–12 +15. The bands where an impact is most detectable are 6–10 Hz, which is exactly where the path is unmeasured.
- So the fitted-path numbers describe the bands where the path is known, not the bands where the signal would be strongest. They are valid as a conditional statement (if the impact has a Swissair-like 1–4 Hz level), not as a statement that the impact could be detected there.

**Correction to "optimistic S reaches 5–6% at Swissair coupling".** That holds only for exponents at or below 0.5: the lower end of the S 1–3 Hz fit (n = 0.52, 6.5% at 0 dB) and the floor I put on 4–6 Hz (n = 0.5, 5.4%). Those are below body-wave spreading (n ≥ 1) and are the poorly measured parts. At the S 1–3 Hz midpoint (0.91) it is 2.3% at 0 dB with +10 dB (3.2×) needed, and with n = 1 in all bands it is 1.9% (null about 1%), with +5 dB needed at 6–8 Hz. Pete's 4.6% from his better detector still stands as his result. So "5–6%" should read "about 2% at body-wave spreading, 5–6% only if the exponent is as low as 0.5".
