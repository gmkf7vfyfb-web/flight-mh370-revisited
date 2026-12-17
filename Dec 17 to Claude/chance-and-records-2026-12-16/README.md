# MH370 receiver records and chance controls

8 March 2014 UTC • Exploratory checks run 16 December 2026

## Two comparisons

H1 uses corrected two-band association 6, Cape Leeuwin and Perth Canyon at 10 and 12.5 Hz. Two distinct flight samples, 176893 and 368557, also pass the Cocos and Mauritius windows. They correspond to 00:21:13 and 00:21:22 and to seventh-arc projections of 36.486°S and 36.430°S. Both must pass 1.235236 dB minimum fit improvement in the matched test. H1 did not pass the original seven-band test at those clocks.

H2 uses corrected seven-band association 132, ranked third, with Cape Leeuwin, Perth Canyon, Southeast Indian Ridge and Portland. One flight sample, 461063, also passes the Amsterdam and Diego Garcia windows. Its source time is 00:25:55 and arc projection is 37.821°S. The minimum improvement is only 0.069847204 dB. Predicted acoustic arrivals differ from cell centres by +19.9, +9.3, −20.3 and +25.3 s respectively. The allowance for this row was about 30.4 s on each path. The nominal Diego Garcia arrival was 01:08:54.35, before the strongest second at 01:09:02–03. The retained cell spans 01:08:50–01:09:05. The cell start is not an onset pick.

Each comparison uses the existing acoustic timing allowances and D10 screening domain of 66,952 flight samples. The seismic calculation uses water entry plus WGS84 distance at 1.48 km/s. Each flight sample must satisfy all receivers at once. Each hydrophone must have positive net excess and the same one of 13 source shapes must improve the fit at all hydrophones for that sample. Gain is the reduction in RMS spectral mismatch against the background-only fit, maximized over shapes after taking the minimum over sites. Threshold tolerance is 0.000001 dB. Shapes can differ between samples. Multiple compatible flight samples do not constitute independent detections.

## Conditional rates

| Search allowed | H1 | H2 |
|---|---:|---:|
| Fixed acoustic clocks, all possible seismic start pairs, gain matched | 132 / 24,192 | 54 / 28,545 |
| Comparable December catalogue entries, all start pairs, gain matched | 2,001 / 24,192 | 54 / 28,545 |
| All qualifying acoustic clock sets before shortlisting, all start pairs, gain matched | 2,010 / 24,192 | 144 / 28,545 |
| Real seismic searches shifted together, catalogue, gain matched | 121 / 1,481 | 2 / 664 |
| Real seismic searches shifted together, all qualifying clock sets, gain matched | 121 / 1,481 | 7 / 664 |
| Any two of four seismic sites, all qualifying clock sets, gain matched | 273,974 / 1,000,000 | 43,121 / 1,000,000 |
| Island search with comparable empirical peak ranks and original durations | 26,642 / 200,000 | 19,237 / 200,000 |

Read each line as a separate conditional question. Do not multiply rates. The labels, counts and gain thresholds were chosen after seeing the results. The tests do not recreate all previous choices among 211 stations, speeds, propagation models, filters and catalogues. The results are neither project-wide false alarm probabilities nor probabilities of association with MH370.

### Shifts in real recordings

records.py removes the instrument responses and reruns the peak search. All four peaks reproduce the original UTC starts. The three 30 s windows are the maximum vertical RMS over the 2.817–7.082 Hz band. Diego Garcia uses the original three-component response-corrected 2–6 Hz 15 s power detector. Allowed 5 s grid starts in seconds after midnight are 2845–3800 for Cocos, 3585–4210 for Mauritius, 1835–2655 for Amsterdam, and 3700–4560 for Diego Garcia. The first three require a full 30 s inside the archived 90% window. Diego Garcia uses the separate three-component protocol. An arrival belongs to a cell from its start up to but excluding its end.

The same offset is applied to both complete seismic search intervals, using every 5 s offset fully covered by both records with neither interval overlapping its own original search. Each scan selects its own strongest peak and maps it back by subtracting the offset. Acoustic observations are held fixed. This preserves seismic timing dependence under the translation. No minimum seismic amplitude is required here. The 121 H1 hits form 13 runs. The two H2 catalogue hits are one run at +1040 and +1045 s, and the seven expanded hits form three runs. Adjacent trials share data. There are only three hours at Mauritius and two hours at Diego Garcia, so the tails have considerable uncertainty. No independent-binomial error bars apply. The independent shifts in real-controls.csv exhaust all combinations of the same windows and reuse recordings many times.

### Clock selection and peak strengths

search.py enumerates every allowed start pair, weighting each position equally. Named tests fix the observed hydrophone clocks. Catalogue tests include all full spectral entries at least as large as the target, including unranked entries. The two-band search has 152 such entries and the seven-band search has two quartets. Entries with only bearings or partial spectra do not meet this definition. Positive tests use the earlier positive-fit rule without the stronger gain cut. Expanded tests include every qualifying pair or quartet from the six full-spectrum sites, even clocks outside the shortlist. There are 23 pair sets covering 2,734 distinct rows and 224 quartet sets covering ten distinct rows. Many repeat a row. The search counts a trial once, regardless of how many combinations succeed. check.py verifies expanded membership using the original score function and recomputes all runs.

The four-site simulation draws one uniform grid position per site independently and tests all six pairs per trial. The six-window sensitivity also includes the 2 s Christmas Island spike on a 1 s grid and the second Amsterdam window translated with the first by 1,030 s, without pairing a station with itself. This last sensitivity assumes the translated search range. The combined rates use the same draws for both searches. Seed 3701612.

islands.py and ranks15.py rotate peak positions among 21 island stations, preserving the relative fractional rotation within each site cluster, forbidding same-cluster pairs. The amplitude comparison conditions on measured peak strengths. For a pair to qualify, both ordered station tail ranks must be at least as unusual as the target pair. The archived network ranks are 0.00707 and 0.08125 for H1. H2 uses 3/57 for the three-component Diego Garcia instrument and 0.48265 for Amsterdam. Two and fifteen pairs respectively qualify. This mixes rank estimates based on different control sets. It approximates broader selection, without resimulating the occurrence of a loud peak. With the uniform network 30 s detector instead, ranks.py gives 8.39% and 21.40% with one and 22 eligible pairs. Ignoring peak strength entirely gives 99.99% and 73.45% with the original durations. These large values demonstrate the sensitivity to site choice. Seed 37021.

### Recorder controls

imos.py holds the seismic gates, published spectra and receiver clocks fixed. It replaces IMOS observed and background powers together with those from the nearest valid 10 s cell at the same phase of another 15-minute cycle, within 5.01 s. H2 shifts both recorders together. The unshifted case recovers all three expected flight samples and gains. H1 passed 9 of 90 other cycles on 8 March. Logger 3315 has no adjoining-day series in the input cache. H2 passed 1 of 86 other cycles on 8 March and 1 of 1,366 over 1–15 March combined. The latter comparison includes different dates and background conditions. This is a fixed-clock test of substituting recorded spectra, without searching alternative sites or times.

## Plot data and reproducibility

H1-records.png and H2-records.png show 60 seconds at each site. H2-Diego-Garcia.png adds both horizontals. inventory.csv identifies the source and clock for each panel. Raw seismic traces were corrected to velocity using StationXML or RESP, with a 0.05, 0.1, 8, 9 Hz prefilter. Seismic spectra use 2 s Hann windows stepped by 0.1 s before the narrower display filter. The first and last seconds of spectral estimates use surrounding samples. DGAR's detector calculation uses the original frequency-domain correction on 5 s blocks. For IMOS the atlas uses recorder calibration, magnitude correction and 3.55–17.8 Hz zero-phase filtering. Its spectra use 2 s Hann windows stepped by 0.5 s. Cape traces are digitized vertices from Kadri (2024) Figure 9 panels b and c. Cape H01W2 and ridge spectra are digitized Royer displays. Treat their levels and timing as approximate. Screened columns are grey. The ridge level is derived by summing linear printed spectral density over the selected band times bin width, then converting to dB. No waveform or phase information was reconstructed.

In the station NPZ files, t and ts are seconds relative to the printed clock, f is Hz and db holds the spectrum by frequency and time. The acoustic series is y. Seismic Z, 1 and 2 are velocity in nm/s. Cell and RMS arrays use seconds from midnight and nm/s. DGAR-spectra.npz holds each component spectrum by channel suffix.

On this Mac use the mh370-hydro environment and run search.py, records.py, check.py, islands.py, ranks.py, ranks15.py, imos.py, charts.py and components.py from this directory. Source data and established analysis modules remain in the adjacent project directories, Downloads and the Claude Science project archive. The package includes plotted arrays, code and results. The original large archives are required to rerun the entire analysis.
