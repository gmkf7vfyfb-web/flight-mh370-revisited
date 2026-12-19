# Reconciliation with the independent power test (P-S-independent-power-2026-12-18), 18 Dec 2026

I read README.md, power.csv, validation.csv, verify.log, select.log and plane.csv of that folder. I changed nothing there. No 8 March record was opened.

## Same figures for "central" and "central, noise only"

Meaning: the injection added nothing measurable. In the independent test, the central path gave 1.12 % (P) and 2.37 % (S) with and without the injection; the paired counts are identical (P 345 vs 344 triggers, S 729 vs 729). So all of those percentages are false alarms (noise coincidences), and none is signal. The false-alarm rate is above the 1 % target for S (2.37 %) because one noisy day (6 March: 702 of 1,536 trials trigger in both conditions) lifts it; without that day it is 1.04 %.
My numbers say the same thing: on the central path the detection probability at Swissair coupling equals the noise-only tail (0.73–0.95 %, depending on the station threshold) to the fourth decimal. Optimistic path: signal-caused part is +0.1 to +1.2 percentage points in mine (null 0.7–1.0 %, with signal 0.8–2.0 %), and +1.1 (P) and +3.5 (S) points in the independent test (null 1.1 %, with signal 2.2 % and 4.6 %).

## Where the two agree

- Central path: no detection at Swissair coupling in either. Coupling needed for 5 %: independent 76–95× (P), 234–463× (S); mine 180–320× (P), 420–750× (S). Agreement within a factor of about 2.
- Optimistic path, P: below 5 % in both (2.2 % against 0.8–1.3 %).
- Both find the 1–3 Hz band hardly usable: the Swissair 1–3 Hz signal is at the noise level (their factors 0.97 and 1.09; my 1.8 and 2.8 dB), and the 6–8 Hz band, where Swissair is strong, is the band that the earthquake counts say is attenuated.
- Earthquake counts agree: none of the M ≥ 5 ridge events beyond 1,500 km exceeds three times the noise at 6–8 Hz.

## Where they differ, and why

Optimistic S: 4.63 % (independent, interval 2.88–6.85 %) against 0.9–2.0 % (mine). Coupling needed for 5 %: +0.3 dB (independent), +5 to +10 dB (mine).
1. **Station selection.** The independent test picks, for each row, the four 80 km groups with the best predicted amplitude to noise, and triggers on the second-highest of four. In practice the same four sites (1K.FA11, TM.CRAI, TM.NAYO, AU.RKGY) carry nearly all rows. My rule counts crossings over all 89 to 99 groups, so insensitive groups add noise crossings and raise the count threshold (4 groups). A targeted detector has more power. This is the main reason.
2. **False-alarm handling.** Independent: the threshold is the 99th percentile of the noise-only network scores on other days, so correlated noise is built in, and signal and noise use identical records (paired). Mine: the null tail comes from a lognormal fit to each station, combined as if stations were independent. Theirs is better calibrated.
3. **Normalisation.** Independent: local background (median of the 130 s before the prediction). Mine: fixed level per station, band and clock hour from 30 days. Local normalisation follows changing noise.
4. **Injection.** Independent: network-level, waveform, 30,720 paired trials, D10 weights, timing shifts of ±10 s, polarity varied. Mine: waveform at 24 stations for the single-station curve only; the network combination was analytic.
5. **Control days.** Independent: 20 days (10 for training). Mine: 30 days for the noise, no held-out days.
6. **Path cases.** Same three formulas for the optimistic case (1/r, no loss); they call the central case (r^-1.5, Q 1000) "Central", and add (1/r, Q 1000).
7. **Detection rule.** Independent: largest 10 s block RMS over three consecutive blocks divided by local background. Mine: block RMS against a station-quantile threshold, any station band.

Better test: the independent one for the optimistic-path question (targeted sites, empirical joint null, paired injection, held-out days). Mine remains useful for the coupling sweep over all rows and as a cross-check on the central path, where both give zero signal.

## Their objection to the 37 dB depth penalty: correct, and I withdraw it

My factor 55 m / depth came from the pressure at the seabed point under the source. That ignores that the seabed area lit by the source grows with depth squared; the energy reaching the seabed is not reduced by 1/H². Their plane-wave elastic calculation, which conserves energy flux to 1e-13, gives deep-to-shallow amplitude ratios of 1.2–2.9 (P) at 1–3 Hz and 0.43–0.85 at 6–8 Hz. So my central −35 dB, ceiling −19.5 dB and "coupling is 20 to 47 dB less than Swissair" are not supported and are withdrawn. A difference may still exist because Swissair debris hit a 55 m seabed at speed, while debris takes minutes to sink 4 km. That is unquantified. Coupling relative to Swissair is therefore unmeasured: 0.01× to 3× are all plausible.

## Mi-8: I was wrong

I called the Barentsburg Mi-8 a land crash. It was a sea impact about 2 km offshore, wreck at about 209 m (Norwegian investigation authority, news of 2017 and report 2020/04). It is a real, shallow, known-mass anchor with seismic and infrasound records at 2.5 km. I have not extracted its energy or amplitudes.

## One reconciled statement

Established (both tests agree):
- At Swissair-equivalent coupling on the central path (r^-1.5, Q 1000), neither P nor S is detectable. Signal adds nothing; all triggers are noise. Coupling would need to be 76–750× higher.
- At Swissair coupling on the optimistic path, P is about 2 % (below 5 %).
- Nothing I have shown supports a 20–47 dB coupling deficit.

Open:
- Optimistic path, S: 4.6 % with interval 2.9–6.9 %. It cannot be called below or above 5 %. It would pass the gate with 3 % more amplitude.
- Which path model is right. It matters by two orders of magnitude in amplitude and is unmeasured. The earthquake counts (nothing at 6–8 Hz beyond 1,500 km, some at 1–3 Hz) point to strong high-frequency loss, so the central path is more likely, but this is not a fit.
- Deep-water coupling relative to Swissair.
- The gate definition: whether "detection probability" includes the noise coincidences (4.6 %) or only the signal-caused part (3.5 points).

Status of the phase gate under the work order's 5 % rule: central, P and S fail. Optimistic P fails. Optimistic S is not resolved.
