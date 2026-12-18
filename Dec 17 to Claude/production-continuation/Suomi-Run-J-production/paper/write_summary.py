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
 'The production model is Davey + fuel, using the five autopilot modes and the revised radar digitization. The waypoint family is excluded. The hypothesis identifies the Suomi NPP VIIRS day/night-band pixel with the aircraft at 18:55:37.341188 UTC on 7 March 2014. The position at FL380 is 5.35385°N, 94.21238°E. The optical likelihood integrates altitude uniformly over FL150–420, with a 0.40 km residual spatial standard deviation and a 0.30 s timing standard deviation. This treatment retains the direction of the parallax uncertainty. All quoted results are conditional on the identification.','',
 '## Change in the impact distribution','',
 'The directly matched pixel-omitted comparison uses the same revised radar and four independent trial seeds of 700,000 particles each. Its Monte Carlo uncertainty is separate from that of the full pixel-included run. The matched satellite-only controls omit the later radar and are preserved in the December 17 handoff. Their sample size remains four seeds.','']
 sat=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-SATCOM-only.csv').query("family=='df'")
 satrows=[]
 for endpoint,group in sat.groupby('endpoint',sort=False):
  g=group.set_index('pixel');a,b=g.loc[False],g.loc[True]
  satrows.append([endpoint,f'{a.median_S:.2f}',f'{b.median_S:.2f}',f'{b.median_S-a.median_S:+.2f}',f'{b.p05_S:.2f}–{b.p95_S:.2f}'])
 result+=[md(['Satellite-only sensitivity (four trial seeds)','Pixel omitted (°S)','Pixel included (°S)','Change (° south)','Included 5–95% (°S)'],satrows),'','The following results include the revised radar.','']
 lines=[]
 for d in ['D7','D10']:
  for stage,name in [('flight','Flight'),('drift','Flight + drift'),('post_search','After search non-detection'),('drift_photo','Drift + conditional photograph')]:
   q=stats.query("D==@d and stage==@stage").iloc[0];jack=jacks.query("D==@d and stage==@stage and dropped_seed>0")
   old=control.query("D==@d and stage==@stage");oc=f"{old.iloc[0].median_s:.2f}" if len(old) else '—'
   lines.append([codes[d],name,oc,f'{q.median_S:.2f}',f'{q.p05_S:.2f}–{q.p95_S:.2f}',f'{-q.peak_lat:.2f}°S, {q.peak_lon:.2f}°E',f'{q.seed_ESS:.2f}',f'{jack.median_S.min():.2f}–{jack.median_S.max():.2f}' if len(jack) else '—'])
 result+=[md(['Treatment','Evidence','Omitted median (°S)','Suomi median (°S)','Suomi 5–95% (°S)','Surface-density peak','Effective seeds / 16','Omit-one median range (°S)'],lines),'',
 'Effective seed count is the reciprocal of the sum of squared posterior seed shares. Repeated descendants can give a large particle count while independent seed contributions remain concentrated. The optical-epoch parent and distinct-origin counts are supplied by seed and mode.','',
 '## Disconnected credible regions','']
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
 'Lyne’s proposed point is 33.00°S, 100.28°E. The expanded drift model includes that location. The nearest release is 11.55 NM away. Its drift-likelihood rank was 87/196 using finds, 74/196 with Australian non-finds, and 1/163 among photo-covered releases under the conditional RNZAF identification. These are drift-only comparisons. The combined position test below uses the nominal point and the impact posterior.','']
 lr=[]
 for d in ['D7','D10']:
  for st in ['flight','drift','drift_photo']:
   q=stats.query("D==@d and stage==@st").iloc[0]
   lr.append([codes[d],st.replace('_',' '),f'{q.lyne_HPD_pct:.6f}',f'{q.lyne_relative_density:.5g}',f'{q.within_50NM_Lyne_pct:.6g}%', 'inside' if q.lyne_HPD_pct<=99 else 'outside'])
 result+=[md(['Treatment','Evidence','Mass at or above local density (%)','Density / peak','Mass within 50 NM','99% region'],lr),'',
 'The nominal-site density uses the nearest 0.025° cell. The 50 NM probability is a direct spherical-distance sum on unsmoothed impact rows. The photo sensitivity uses the joint photo–Réunion likelihood divided by the Réunion marginal within each ocean model before mixing the models. The photographic sensitivity is conditional on the part of the posterior covered by the photo grids.','',
 '## Impact energy and predicted acoustic detections','']
 energy=pd.read_csv(res/'impact-energy.csv')
 result+=[md(['Treatment','5th percentile (GJ)','Median (GJ)','95th percentile (GJ)','5.6–12.73 GJ (%)'],[[codes[r.D],f'{r.p05_GJ:.2f}',f'{r.median_GJ:.2f}',f'{r.p95_GJ:.2f}',f'{r.band_pct:.1f}'] for _,r in energy.iterrows()]),'']
 ac=pd.read_csv(res/'Figure-9-network.csv');coverage=json.loads((res/'Figure-9-coverage.json').read_text())
 result+=[md(['Margin (dB)','≥1 station','≥2','≥3','≥4','≥5'],[[f'{r.margin_dB:g}',*[f"{r[f'at_least_{i}_stations_pct']:.1f}%" for i in range(1,6)]] for _,r in ac.iterrows()]),'',
 f"Figure 9 conditions on the 5.6–12.73 GJ energy band in the paper’s smoothed 99% latitude–energy region under the Bias treatment. It forecasts detectability from archived acoustic transfer and screened backgrounds. The median distance and time to the matched reference simulation are {coverage['donor_km_quantiles'][0]:.2f} km and {coverage['donor_time_s_quantiles'][0]:.2f} s. Missing recordings contribute zero detections. NEAMS is excluded. No new recording is identified by this forecast.",'',
 '## Table 1 and search blocks','']
 tab=pd.read_csv(res/'Table-1-versus-four-seed-control.csv')
 result+=[md(['Treatment','P(non-detection)','A: searched and missed','B: unsearched inside','C: outside','Change in A (points)'],[[codes[r.D],f'{r.Z_pct:.1f}%',f'{r.PA_pct:.1f}%',f'{r.PB_pct:.1f}%',f'{r.PC_pct:.1f}%',f'{r.difference_points_PA_pct:+.1f}'] for _,r in tab.iterrows()]),'',
 'A, B and C are conditional on non-detection, using the draft’s fixed reference region. Their sum is 100%. The mixture starts with equal prior weight for the four endpoint treatments and updates those weights using each treatment’s search non-detection probability. The separate photo-conditional calculation is also in Table-1.csv.','']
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
 (res/'FINDINGS.md').write_text('\n'.join(result)+'\n')
if __name__=='__main__':main()
