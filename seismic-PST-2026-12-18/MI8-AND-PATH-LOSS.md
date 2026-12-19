# Mi-8 coupling anchor and measured path loss (18 Dec 2026)

No 8 March record was opened. Nothing was pushed.

## 1. Mi-8, Barentsburg, 26 Oct 2017

From the Norwegian investigation report 2020/04 (NSIA): impact on the water at 15:08:04 local (UTC+2), so 13:08:04 UTC, at 78°07'16" N 14°14'33" E, wreck at about 209 m depth. Takeoff mass 9,557 kg, fuel 1,574 kg at departure and 1,276 kg at the accident, so about 9,259 kg at impact. Ground speed fell from about 200 km/h to about 13 km/h in the last minutes; the last GPS values are called unreliable. Vertical speed at impact was not recorded. The report says the impact "was with little energy". My energy range: 0.02 to 1 MJ (vertical speed 2 to 15 m/s; log-uniform). This is my assumption, not a printed figure.

Seismic record: public data from NO.BRBB (78.095 N, 14.215 E, about 3 km from the impact, 80 Hz, EIDA Norway) and NO.BRBA (about 7 km). BRBA is too noisy to show anything. BRBB shows a ground-borne arrival at 0 to +2 s and a much larger air wave at +8 s (about 2.9 km at 343 m/s; 63 nm/s at 10–12 Hz). I used only the ground-borne window, from 0.5 s before to 3 s after the impact time. Energy against the largest of 90 noise windows of the same length: 1–3 Hz 0.9 (not detected), 2–4 Hz 6.7, 4–6 Hz 3.0, 6–8 Hz 5.4, 8–10 Hz 11.6, 10–12 Hz 1.9. The 10 s-equivalent noise-subtracted RMS is 2.9 (4–6), 1.9 (6–8) and 2.4 (8–10) nm/s.

Coupling of the Mi-8 relative to Swissair, per square root of kinetic energy, after correcting for distance with the same exponent n for both legs (3 km and 173 km), 4000 draws over energy and 25 % amplitude error. Median (5–95 %):

| Band | n = 1 | n = 1.5 | n = 2 |
|---|---|---|---|
| 4–6 Hz | 6.5 (2.5–17) | 0.86 (0.33–2.3) | 0.11 (0.04–0.31) |
| 6–8 Hz | 1.8 (0.7–4.7) | 0.23 (0.09–0.62) | 0.03 (0.01–0.08) |
| 8–10 Hz | 3.6 (1.3–9.6) | 0.48 (0.18–1.3) | 0.06 (0.02–0.17) |

With Q = 1000 added, values fall by 1.4 to 1.8 times. The result depends on the path exponent more than on the energy. It does not fix the coupling by itself. What it does show: a low-energy impact in 209 m of water couples to the ground with the same order of magnitude per square root of energy as Swissair, for paths with n of 1 to 1.5. A large deficit is not seen at 209 m. It says nothing about 4 km, and the Mi-8 hit the water at a few metres per second with the tail first, while Swissair hit at high speed.

## 2. Path loss from the ridge earthquakes

Within-event censored regression (each event has its own source level; non-detections at 2 times the noise are treated as upper limits). P amplitude, 10 s RMS, response removed. Effective exponent n of 1/r^n, anelastic loss included, 300 to 9,000 km:

| Band | Events | n (95 %) |
|---|---|---|
| 1–3 Hz | 20 | 1.52 (1.21–1.85) |
| 2–4 Hz | 15 | 2.14 (1.54–2.74) |
| 4–6 Hz | 26 | 1.22 (0.57–1.96) |
| 6–8 Hz | 29 | 0.24 (−0.4–0.9), not physical |
| 8–12 Hz | 21 to 27 | 0.6 and −1.0, not physical |

Scatter is large (0.9 to 2.2 in log10). At 6 Hz and above the fit finds no decay with distance. That means the "detections" there are noise, not earthquakes; those bands cannot be measured with these events. Only 1–4 Hz gives a path. The same holds for S (n = 1.6 at 1–3 Hz, none above).

Meaning: n = 1 is rejected at 1–4 Hz (the optimistic path). The central case (n = 1.5) is inside the interval at 1–3 Hz and below it at 2–4 Hz. At 6 Hz and above, the path is not measured. The earlier count remains: no M ≥ 5 event beyond 1,500 km exceeds 3 times the noise at 6–8 Hz. The selection bias of the censored fit runs towards flatter decay, so these exponents are not too high.

## 3. What this does to the open optimistic S case

- Optimistic S rests on n = 1 with no loss at 4–12 Hz. The earthquake data reject n = 1 at 1–4 Hz and give no detections at 6–8 Hz beyond 1,500 km. The optimistic case is therefore disfavoured by the data, but it is not excluded at 6 Hz and above, where the path cannot be measured.
- The Mi-8 shows that low-energy shallow impacts couple about as strongly as Swissair. It gives no reason to expect a deficit and no reason to expect the several times more coupling that optimistic S would need (about +0.3 dB in the independent test, +5 dB in mine).
- With the measured path at 1–4 Hz (n of 1.5 to 2.1), P and S fall in the central case, where coupling would have to be 95 to 750 times higher.
