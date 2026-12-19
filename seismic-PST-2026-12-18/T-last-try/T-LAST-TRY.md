# T phase, last try (power stage only; no 8 March record opened; nothing pushed)

**Verdict: T stays undetermined, leaning fail. Weakest link: no station shows a T signal that scales with earthquake magnitude, so the transfer to the impact is untested.**

## What I ran
1. Fetched 4,300 s windows (origin-60 to +4,200 s) for the 63 ridge earthquakes at 12 candidate T stations (T_mseed/, 189 files). The old 1,800 s windows were too short.
2. 30 s energies, 2.82-7.08 Hz (the 26 Nov detector band), on the 120 control-day files (00:00-04:30 UTC) at the same stations.
3. Per earthquake and station: strongest 30 s energy in a 600 s window centred on the T arrival predicted from 1.48 km/s over the full great-circle (crude), compared with the 99th percentile of the same statistic on control days. Only windows starting 300 s after the S arrival were kept (467 records).
4. Injection: real G.AIS-shaped T envelope added to control-day windows, signal level from the 26 Nov per-row Cape Leeuwin exposure and its station transfers, D10-weighted over 30,000 posterior draws; windows touching catalogued earthquakes (ISC box plus USGS M>=5) masked; paired with no-signal windows so only signal-caused detections count.

## Results
- T-capable stations: none established. Exceedances: II.DGAR 27/63, II.COCO 11/63, AU.MTKN 8/62, G.AIS 4/23, others 0. Smallest magnitude exceeding: M3.7-3.8. But the correlation of window energy with magnitude is 0.09, 0.05, -0.02, 0.09 (slope under 1.5 dB per magnitude unit; physical expectation is several dB per unit). So the exceedances are not tracking the earthquake sources; likely other phases, coda or unrelated global events inside 600 s windows. I cannot call any of them T.
- Hydrophone bridge: no IMS hydrophone record exists for any of the 63 ridge earthquakes (2014; the open archive starts 1 Feb 2015). The only paired hydrophone-seismograph earthquakes are the 2015+ ones the 26 Nov project already used (G.AIS 28, II.COCO 10). I did not reproduce that transfer independently; I used it as given and varied it.
- Power (signal-caused detection of the impact by at least one of five stations, 1% per-station false alarm, vs 5% gate):
  - 26 Nov transfers: 0.11% (CI 0.10-0.12%), 26 Nov sector fit 0.12%.
  - Adding shared coupling scatter (sd 11.3 dB): 1.4% and 0.6%.
  - Adding +10.9 dB on top (roughly the 90th percentile of the 26 Nov coupling): 8.1% and 3.4%. Only this extreme case clears 5%.
  - Margin at the median row: G.AIS -34 dB (optimistic transfer) or -51 dB (sector fit), II.COCO -37 / -54, II.DGAR -44 / -44 dB. Best single station -34 dB.
- Agreement with 26 Nov: yes. Their -39 dB best single station and about -31 dB ideal sum are consistent with my -34 dB (different detector and window, same inputs). I did not measure the transfers, so this agreement is not independent.

## Weak links, ranked
1. T not shown to scale with magnitude at any station (above), so the earthquake-to-impact bridge has no measured anchor here.
2. Transfers (-72.9 dB G.AIS, -71.4 dB II.COCO) rest on earthquakes detected at both stations and on 10-28 events.
3. Impact in-water source level (Section 3.5 model) assumed, not measured.
4. Station false alarms assumed independent across stations; a 5% gate counting only signal-caused detections is applied.
Not done: independent hydrophone-seismograph transfer, S-onset-aware T windows with ray tracing (T-receiver-2026-12-18 not used), 8 March.
