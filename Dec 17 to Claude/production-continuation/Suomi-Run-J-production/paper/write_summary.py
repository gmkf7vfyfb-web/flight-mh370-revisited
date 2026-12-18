"""Write the manuscript-facing findings from the verified, pooled production arrays."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1];res=root/'paper/results';ds=root/'diagnostics'
codes={'D7':'BTO','D8':'R600','D9':'Observed','D10':'Bias','Mixture':'Mixture'}
def md(headers,rows):
 return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |',*['| '+' | '.join(map(str,r))+' |' for r in rows]])
def value(row,col):return float(row[col])
def main():
 counts=json.loads((res/'counts.json').read_text());assert counts['seeds']==16
 stats=pd.read_csv(res/'impact-summary.csv');jacks=pd.read_csv(res/'leave-one-seed-out-medians.csv')
 control=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-impact-modes.csv').query("family=='df' and pixel==False")
 result=['# MH370 Run J with revised radar and the conditional Suomi observation','',
 f"The sixteen seeds propagated {counts['flight_particles']:,} flight particles and generated {counts['evaluated_impact_rows']:,} terminal rows. The analysis admitted {counts['admitted_impact_rows']:,} terminal rows under the archived survival, model-family, reachability and finite-position criteria. All sixteen scored terminal archives match the SHA-256 records written at completion.",'',
 'The production model is Davey + fuel, using the five autopilot modes and the revised radar digitization. The waypoint family is excluded. The hypothesis identifies the Suomi NPP VIIRS day/night-band pixel with the aircraft at 18:55:37.341188 UTC on 7 March 2014. The position at FL380 is 5.35385°N, 94.21238°E. The optical likelihood integrates altitude uniformly over FL150–420, with a 0.40 km residual spatial standard deviation and a 0.30 s timing standard deviation. The sea-level geolocation is 5.36855°N, 94.12915°E. Averaging over height puts the optical centre at 5.35672°N, 94.19261°E. Before timing, the standard deviations are 1.86 km along the viewing direction and 0.40 km across it. The code integrates the likelihood along the 6.29 km parallax segment and applies timing uncertainty in the ground-track direction. The 0.40 km term is a modelling choice informed by the pixel size and published geolocation checks. The filter assimilates this likelihood during each new flight simulation. The subsequent drift and searched-area updates reweight the impact rows. These results condition on the identity of the light as MH370.','',
 'The first two Claude smoke overlays applied FL350 fixes at 7.21790°N, 96.31602°E (18:55:01 UTC) and 3.56612°N, 94.33835°E (18:56:07 UTC). Both used different pixels from the published candidate. The later Claude candidate-specific runs are retained in the handoff. The new production likelihood uses the published candidate and its own scan time.','',
 '## Change in the impact distribution','',
 'The radar-matched pixel-omitted comparison uses four seeds of 700,000 particles each (2.8 million total). The included and omitted ensembles differ in particle budget and tempering settings, so their differences carry Monte Carlo uncertainty. Both satellite-only sensitivities omit the later radar and use four seeds of 175,000 particles each (700,000 per scenario). The archived config and posterior tables identify each comparison.','']
 sat=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-SATCOM-only.csv').query("family=='df'")
 satrows=[]
 for endpoint,group in sat.groupby('endpoint',sort=False):
  g=group.set_index('pixel');a,b=g.loc[False],g.loc[True]
  satrows.append([endpoint,f'{a.median_S:.2f}',f'{b.median_S:.2f}',f'{b.median_S-a.median_S:+.2f}',f'{b.p05_S:.2f}–{b.p95_S:.2f}'])
 result+=[md(['Satellite-only sensitivity (four trial seeds)','Pixel omitted (°S)','Pixel included (°S)','Change (° south)','Included 5–95% (°S)'],satrows),'','The following results include the revised radar. The 18:09:37 return was digitised from Iannello’s figure. The 18:22:12 measured return replaces the earlier terminal proxy. Each has a 5 NM positional scale and the archived radar outlier model. The production metadata retains the six discrete returns and four track constraints.','']
 lines=[]
 for d in ['D7','D10']:
  for stage,name in [('flight','Flight'),('drift','Flight + drift'),('post_search','After search non-detection'),('drift_photo','Drift + conditional photograph')]:
   q=stats.query("D==@d and stage==@stage").iloc[0];jack=jacks.query("D==@d and stage==@stage and dropped_seed>0")
   old=control.query("D==@d and stage==@stage");oc=f"{old.iloc[0].median_s:.2f}" if len(old) else '—'
   lines.append([codes[d],name,oc,f'{q.median_S:.2f}',f'{q.p05_S:.2f}–{q.p95_S:.2f}',f'{-q.peak_lat:.2f}°S, {q.peak_lon:.2f}°E',f'{q.seed_ESS:.2f}',f'{jack.median_S.min():.2f}–{jack.median_S.max():.2f}' if len(jack) else '—'])
 result+=[md(['Treatment','Evidence','Omitted median (°S)','Suomi median (°S)','Suomi 5–95% (°S)','Surface-density peak','Effective seeds / 16','Omit-one median range (°S)'],lines),'',
 'Effective seed count is the reciprocal of the sum of squared posterior seed shares. Repeated descendants can give a large particle count while independent seed contributions remain concentrated. The optical-epoch parent and distinct-origin counts are supplied by seed and mode.','',
 '## Disconnected credible regions','']
 missing=pd.read_csv(res/'endpoint-finite-weight-audit.csv')
 d7=missing[missing.D.eq('D7')]
 limits=pd.read_csv(res/'missing-final-packet-bounds.csv')
 top=limits.groupby('D').missing_posterior_mass_upper_bound_pct.max()
 positive=int(d7.nan_endpoint_and_finite_model_weight.sum())
 countrows=int(d7.finite_weight_rows.sum())
 def upper(x):return f'{x:.3g}%' if x>=1e-12 else 'less than 10⁻¹²%'
 result+=[f'Across the sixteen seeds, {countrows:,} impact rows have finite BTO-treatment posterior weight. {positive:,} otherwise weighted rows lack a final-packet likelihood. Their impact times span {d7.earliest_impact_after_first_burst_s.min():.3f}–{d7.latest_impact_after_first_burst_s.max():.3f} s after the first packet. The second packet was recorded at +8.027 s. These rows receive zero weight in the archived treatment. Across flight, drift, post-search and photo sensitivities, their maximum possible posterior mass is bounded by {upper(top["D7"])} under BTO and {upper(top["D10"])} under Bias. The bound uses each available first-packet score and the highest allowed missing-packet likelihood. These checks are included in the two final-packet audit tables.','']
 matched=pd.read_csv(res/'trial-and-production-islands.csv')
 result+=[md(['Treatment','Evidence','Four-seed trial islands','Full-run islands','Full probability inside trial 90% region','90% area intersection / union'],
 [[codes[row.D],row.stage.replace('_',' '),int(row.trial_islands),int(row.production_islands),f'{row.production_mass_in_trial_90_pct:.1f}%',f'{100*row.footprint_area_jaccard:.1f}%'] for _,row in matched[matched.D.isin(['D7','D10'])].iterrows()]),'',
 'Both ensembles include the same optical hypothesis and revised radar. The earlier pixel-included trial used four seeds of 175,000 particles each, totalling 700,000. The full ensemble uses sixteen seeds of 3.5 million each, totalling 56 million. The comparison uses identical grid spacing, bandwidth, eight-neighbour connectivity and a 0.1% minimum component mass. A change in island count alone cannot establish that the same geographic feature disappeared. The intersection and union use physical cell area. The companion table matches each trial island to the production island with the largest area of overlap.','']
 comp=pd.read_csv(ds/'production-components.csv');summary=[]
 for d in ['D7','D10']:
  for st in ['flight','drift','post_search']:
   g=comp[(comp.D==d)&(comp.stage==st)&np.isclose(comp.credible_level,.9)&(comp.mass_percent>=.1)]
   gb=g[g.seeds=='all'];counts90=[len(gb[np.isclose(gb.bandwidth_factor,h)]) for h in [.5,1.,2.]]
   jack=g[(g.seeds!='all')&np.isclose(g.bandwidth_factor,1.)].groupby('seeds').size()
   q=stats.query("D==@d and stage==@st").iloc[0]
   summary.append([codes[d],st.replace('_',' '),*counts90,f'{jack.min()}–{jack.max()}',f'{100*q.largest_seed_share:.1f}%'])
 result+=[md(['Treatment','Evidence','½ bandwidth','Paper bandwidth','2× bandwidth','Omit-one range','Largest seed share'],summary),'',
 'The table counts connected components of the 90% highest-density region containing at least 0.1% of the whole plotted posterior. Components that merge with more smoothing or disappear on removal of one seed have weak numerical support as separate search features. The component catalogue also gives peak coordinates and masses at the 50% and 99% levels.','',
 '## Lyne and the conditional RNZAF flaperon photograph','',
 'Lyne’s proposed point is 33.00°S, 100.28°E. The original 140 releases left this location outside their convex hull, 102.87 NM from the nearest release. The 196-node grid encloses it. Release 36011 at 33.16667°S, 100.16475°E is 11.55 NM away. Its drift-likelihood rank was 87/196 using finds, 74/196 with Australian non-finds, and 1/163 among photo-covered releases under the conditional RNZAF identification. The Australian non-find likelihood uses reporting levels of 1.0 for populated inner coasts, 0.3 for outer coasts and effectively zero for remote coasts. These are drift-only comparisons. The combined position test below uses the nominal point and the impact posterior.','']
 lr=[]
 for d in ['D7','D10']:
  for st in ['flight','finds_only','drift','drift_photo']:
   q=stats.query("D==@d and stage==@st").iloc[0]
   lr.append([codes[d],{'flight':'Flight','finds_only':'Flight + finds','drift':'Flight + finds + Australian non-finds','drift_photo':'Flight + finds + Australian non-finds + photo'}[st],f'{q.lyne_HPD_pct:.6f}',f'{q.lyne_relative_density:.5g}',f'{q.within_50NM_Lyne_pct:.6g}%', 'inside' if q.lyne_HPD_pct<=99 else 'outside'])
 result+=[md(['Treatment','Evidence','Mass at or above local density (%)','Density / peak','Mass within 50 NM','99% region'],lr),'',
 'The nominal-site density uses the nearest 0.025° cell. The 50 NM probability is a direct spherical-distance sum on unsmoothed impact rows. The photo sensitivity uses the joint photo–Réunion likelihood divided by the Réunion marginal within each ocean model before mixing the models. The photographic sensitivity is conditional on the part of the posterior covered by the photo grids.','',
 '## Impact energy and predicted acoustic detections','']
 energy=pd.read_csv(res/'impact-energy.csv')
 ref_energy=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-impact-energy.csv').query("family=='df' and pixel==False").set_index('D')
 for key,old_key in [('median_GJ','median_GJ'),('p05_GJ','q05'),('p95_GJ','q95'),('band_pct','band_pct')]:
  energy['control_'+key]=energy.D.map(ref_energy[old_key])
  energy['change_'+key]=energy[key]-energy['control_'+key]
 energy.to_csv(res/'impact-energy-versus-control.csv',index=False)
 result+=[md(['Treatment','5th percentile (GJ)','Median (GJ)','Omitted-pixel median (GJ)','95th percentile (GJ)','5.6–12.73 GJ (%)'],[[codes[r.D],f'{r.p05_GJ:.2f}',f'{r.median_GJ:.2f}',f'{r.control_median_GJ:.2f}',f'{r.p95_GJ:.2f}',f'{r.band_pct:.1f}'] for _,r in energy.iterrows()]),'']
 ac=pd.read_csv(res/'Figure-9-network.csv');coverage=json.loads((res/'Figure-9-coverage.json').read_text())
 ref_ac=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-acoustic-detection.csv').query("case=='control'").set_index('threshold_db')
 for j,term in enumerate(['one','two','three'],1):
  key=f'at_least_{j}_stations_pct';ac['control_'+key]=ac.margin_dB.map(ref_ac[f'at_least_{term}_pct'])
  ac['change_points_'+key]=ac[key]-ac['control_'+key]
 ac.to_csv(res/'acoustic-network-versus-control.csv',index=False)
 result+=[md(['Margin (dB)','≥1 station','≥2','≥3','≥4','≥5'],[[f'{r.margin_dB:g}',*[f"{r[f'at_least_{i}_stations_pct']:.1f}%" for i in range(1,6)]] for _,r in ac.iterrows()]),'',
 f"Figure 9 conditions on the 5.6–12.73 GJ energy band in the paper’s smoothed 99% latitude–energy region under the Bias treatment. It forecasts detectability from archived acoustic transfer and screened backgrounds. The median distance and time to the matched reference simulation are {coverage['donor_km_quantiles'][0]:.2f} km and {coverage['donor_time_s_quantiles'][0]:.2f} s. Missing recordings contribute zero detections. NEAMS is excluded. No new recording is identified by this forecast.",'',
 '## Table 1 and search blocks','']
 tab=pd.read_csv(res/'Table-1-versus-four-seed-control.csv')
 result+=[md(['Treatment','P(non-detection)','A: searched and missed','B: unsearched inside','C: outside','Change in A vs control (points)','Change in A vs draft (points)'],[[codes[r.D],f'{r.Z_pct:.1f}%',f'{r.PA_pct:.1f}%',f'{r.PB_pct:.1f}%',f'{r.PC_pct:.1f}%',f'{r.difference_points_PA_pct:+.1f}',f'{r.difference_from_manuscript_points_PA_pct:+.1f}'] for _,r in tab.iterrows()]),'',
 'A, B and C are conditional on non-detection, using the draft’s fixed 154,100 km² reference region (154,123.7 km² on the numerical grid). Their sum is 100%. The mixture starts with equal prior weight for the four endpoint treatments and updates those weights using each treatment’s search non-detection probability. The separate photo-conditional calculation is also in Table-1.csv.','']
 mix=tab[tab.D.eq('Mixture')].iloc[0]
 result+=[f"The manuscript’s rounded mixture was A {mix.manuscript_PA_pct:.1f}%, B {mix.manuscript_PB_pct:.1f}% and C {mix.manuscript_PC_pct:.1f}%. The new mixture changes these values by {mix.difference_from_manuscript_points_PA_pct:+.1f}, {mix.difference_from_manuscript_points_PB_pct:+.1f} and {mix.difference_from_manuscript_points_PC_pct:+.1f} percentage points respectively. This manuscript comparison also includes the radar update and the drift-grid extension. The separate radar-matched comparison is the closer test of the optical hypothesis.",'']
 rnk=pd.read_csv(ds/'production-search-ranks.csv');vals=[]
 for _,r in rnk[rnk.held_out_seed==0].iterrows():
  t=rnk[(rnk.D==r.D)&(rnk['rank']==r['rank'])&(rnk.held_out_seed>0)]
  vals.append([codes[r.D],int(r['rank']),f'{-r.north:.2f}–{-r.south:.2f}°S',f'{r.west:.2f}–{r.east:.2f}°E',f'{r.new_km2:,.0f}',f'{r.train_find_pct:.2f}%',f'{t.test_find_pct.min():.2f}–{t.test_find_pct.max():.2f}%'])
 result+=[md(['Treatment','Rank','Latitude bounds','Longitude bounds','New area (km²)','P(find)','Held-out P(find) range'],vals),'',
 'Each block has approximately 2,500 km² gross area, with at least 95% newly searched area. Success probability includes 0.94 detection probability. Bounds enclose the arc-aligned block. Held-out ranges score blocks selected on the other fifteen seeds. The same-rank block can move between fits. Figure 12’s extent check tests every cell of every pooled block.','',
 '## Figures and machine-readable evidence','',
 'Figures 2, 3, 5, 6, 7, 8, 9, 11 and 12 are supplied individually as 600 dpi PNGs for Word and 800 dpi greyscale LZW TIFFs at 127 mm. Figure 2 retains the draft route map. A second rendering overlays the historical waypoint density and fit as a reference. Both figures use the same new Davey + fuel production run. Figures 3 and 6 compare endpoint treatments and the effect of drift. Figure 5 propagates debris separately in GlobCurrent and GLORYS12 from the pooled BTO flight-only surface-density peak and marks Lyne’s location. Figure 7 retains the draft Pléiades reference panels and adds the Suomi scenario. Figures 8 and 9 use conditional impact states. Their latitude–energy contours use density per degree of latitude and unit of log10 energy. Figures 11 and 12 show the posterior on fully unsearched ground and the ranked search blocks.','',
 'The seed verification table, likelihood checks, contour catalogue, kernel and leave-one-seed sensitivity, Table 1 comparisons, energy and detector fields, unsmoothed search scores and figure extent checks accompany the release.']
 fixed=pd.read_csv(res/'draft-search-blocks-rescored.csv')
 result+=['','## Re-ranking the original draft blocks','',md(['Treatment','Draft rank','Omitted-pixel trial rank','Full Suomi rank','Full Suomi P(find)'],[[codes[q.D],int(q.draft_rank),int(q.omitted_pixel_trial_rank),int(q.production_rank_among_draft),f'{q.production_find_pct:.2f}%'] for _,q in fixed.iterrows()])]
 bto_peak=stats[(stats.D=='D7') & (stats.stage=='flight')].iloc[0]
 displayed=', '.join(pd.read_csv(res/'Figure-9-displayed-stations.csv').station)
 captions=[
 'Figure 2. Airborne position at 00:19 UTC. (a) Reference Run J trajectories, search area and credible regions from the manuscript. (b, c) Latitude density on linear and logarithmic scales. (d) Suomi-conditioned density and minimum SATCOM chi-squared in 0.5° latitude bands. The dotted reference is the smallest value for the new run plus 3.84. The optional version adds the archived waypoint fit and density. Both versions use the same sixteen Davey + fuel seeds.',
 'Figure 3. Surface impact density conditional on the Suomi observation and the revised radar. The 00:19 treatments are (a) the two final BTOs, (b) the BTOs and the observed R600 BFO, and (c) the BTOs and both BFOs under the Holland bias model. Shading encloses 50%, 90% and 99% of the plotted impact distribution.',
 f'Figure 5. Predicted debris distribution one, two and three years after release at {-bto_peak.peak_lat:.2f}°S, {bto_peak.peak_lon:.2f}°E, the maximum of the Suomi-conditioned BTO flight-only surface-impact density. Each ocean model supplied 40,064 simulated drifters. The panels show equal-weight GlobCurrent and GLORYS12 results, reported debris finds and Lyne’s proposed source at 33.00°S, 100.28°E.',
 'Figure 6. Impact latitude under the BTO endpoint treatment. (a) Flight and flight-plus-drift distributions with and without the optical identification. The pixel-omitted comparison uses the four-seed radar-matched control. The drift-only profiles are traced along the seventh arc. (b) Relative drift log likelihood from recovered items alone and with Australian non-finds.',
 'Figure 7. (a) Manuscript flight-and-drift posterior. (b) Manuscript Pléiades and COSMO-SkyMed identification hypothesis. (c) Suomi-conditioned BTO flight-and-drift posterior including Australian non-finds. The dashed curve in (c) encloses 90% for the radar-matched pixel-omitted control. Panels (b) and (c) condition on the two proposed identifications separately.',
 'Figure 8. Impact latitude and kinetic energy conditional on the Suomi observation. (a) BTO treatment. (b) Holland bias treatment. Shading encloses 50%, 90% and 99% probability in latitude and log energy. (c) Energy quantiles for the four endpoint treatments and nine reference aircraft at empirical plotting positions. The right-hand energy scale includes the full reference energy intervals.',
 f'Figure 9. Acoustic forecast under the Holland bias treatment. (a) Impact-energy contours and simulated station counts above screened arrival-window background in the 5.6–12.73 GJ band. Symbols are a weighted display sample. (b) Share above threshold within the band and the smoothed 99% region. In descending order of share at zero margin, the five sites are {displayed}. The network counts use all ten sites and their recording availability. NEAMS is excluded.',
 'Figure 11. Impact density after search non-detection, restricted to fully unsearched grid cells under (a) Holland bias and (b) BTO only. Credible regions enclose 50%, 90% and 99% after renormalisation on this ground. The seventh arc, previously searched area and inferred next Ocean Infinity area are shown.',
 'Figure 12. Four successive search blocks under (a) Holland bias and (b) BTO only, with the 99% region on unsearched ground. Each block covers approximately 2,500 km² with at least 95% newly searched area. Ranks maximise prospective detection probability on remaining eligible cells at a detection probability of 0.94. Probabilities in the search table use the full post-search posterior.'
 ]
 (res/'Figure-captions.md').write_text('# Figure captions\n\n'+'\n\n'.join(captions)+'\n')
 (res/'FINDINGS.md').write_text('\n'.join(result)+'\n')
if __name__=='__main__':main()
