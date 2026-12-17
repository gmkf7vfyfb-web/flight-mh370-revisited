from pathlib import Path
import csv
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches,Mm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).resolve().parent
OUT=Path.home()/'Documents/MH370-analysis/Suomi-paper-figures'
def read(n):
 return list(csv.DictReader((OUT/n).open()))
def field(cell,name,val):
 e=OxmlElement('w:'+name);e.set(qn('w:val'),val);cell.append(e)
D=Document();sec=D.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.left_margin=sec.right_margin=Mm(25);sec.top_margin=Mm(17);sec.bottom_margin=Mm(16)
for label in ['Normal','Title','Heading 1','Heading 2','Caption','Footer']:
 st=D.styles[label];st.font.name='Times New Roman';st.font.color.rgb=RGBColor.from_string('000000')
 st.font.size=Pt({'Title':19,'Heading 1':15,'Heading 2':12,'Caption':10,'Footer':9}.get(label,11))
 st.paragraph_format.space_after=Pt(4);st.paragraph_format.space_before=Pt(0 if label in ['Caption','Normal','Title'] else 4)
 st.paragraph_format.line_spacing=1.08
 st.font.italic=False
for el in D.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):el.set(qn('w:val'),'nil')
ft=sec.footer.paragraphs[0];ft.alignment=WD_ALIGN_PARAGRAPH.CENTER;ft.add_run('Flight MH370 Revisited     ·     Suomi NPP sensitivity     ·     ');el=OxmlElement('w:fldSimple');el.set(qn('w:instr'),'PAGE');ft._p.append(el)
story=[]
def title(s):D.add_heading(s,0)
def head(s):D.add_heading(s,1)
def sub(s):D.add_heading(s,2)
def p(s):D.add_paragraph(s);story.append(s)
def page():D.add_page_break()
def tab(headers,rows,widths=None):
 t=D.add_table(rows=1,cols=len(headers));t.alignment=1;t.autofit=False
 widths=widths or [160/len(headers)]*len(headers)
 for col,w in zip(t.columns,widths):col.width=Mm(w)
 for i,rr in enumerate([headers]+rows):
  row=t.rows[0] if i==0 else t.add_row()
  if not i:field(row._tr.get_or_add_trPr(),'tblHeader','true')
  for j,(c,v) in enumerate(zip(row.cells,rr)):
   c.width=Mm(widths[j]);q=c.paragraphs[0];q.alignment=0 if j==0 else 2;q.paragraph_format.space_after=Pt(1.3);q.paragraph_format.space_before=Pt(1.3);r=q.add_run(str(v));r.bold=not i;r.font.size=Pt(9.6)
   if not i:
    shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'E8E8E8');c._tc.get_or_add_tcPr().append(shade)
 borders=OxmlElement('w:tblBorders')
 for k in ['top','bottom','insideH']:
  x=OxmlElement('w:'+k);x.set(qn('w:val'),'single');x.set(qn('w:sz'),'3');x.set(qn('w:color'),'B0B0B0');borders.append(x)
 t._tbl.tblPr.append(borders)
def fig(name,caption):
 q=D.add_paragraph();q.paragraph_format.keep_with_next=True;q.paragraph_format.space_after=Pt(1);q.alignment=1;q.add_run().add_picture(str(OUT/(name+'.png')),width=Mm(127))
 c=D.add_paragraph(caption,'Caption');c.alignment=0;story.append(caption)
title('Flight MH370 Revisited')
head('Conditional on the Candidate Suomi Light')
p('The hypothesis assigns the candidate VIIRS Day/Night Band pixel to MH370 on 7 March 2014 at 18:55:37.34 UTC. In the Davey-plus-fuel model, the median 00:19 airborne latitude moves from 36.44°S to 34.60°S. The timing-only surface-impact median moves from 36.76°S to 34.90°S. With the 35 debris finds and Australian coastal non-finds included, the corresponding medians are 35.44°S and 35.00°S.')
p('The principal comparison uses the same revised radar observations on both sides through 18:22. The paired shifts on omitting each seed span 1.77–2.06° north before drift and 0.41–0.48° north after drift. Additional runs use the waypoint/airway family and a SATCOM-only treatment after the common radar-derived initial state. Figures 3–12 below use Davey plus fuel without a waypoint requirement.')
sub('Table 1. Estimated probabilities with the Suomi identification')
table=read('Suomi-Table-1.csv');main=[r for r in table if r['family']=='df' and r['pixel']=='True']
dn={'D7':'BTO only','D8':'BTO + R600 observed','D9':'BTO + both observed','D10':'BTO + both, Holland bias','Mixture':'Four-treatment mixture'}
tab(['00:19 treatment','Z (%)','P(A) (%)','P(B) (%)','P(C) (%)','Weight (%)'],[[dn[r['D']],*[f"{float(r[k]):.1f}" for k in ['Z_pct','PA_pct','PB_pct','PC_pct','treatment_weight_pct']]] for r in main],[54,19,21,21,21,24])
p('Z is the probability of the historical non-detections under each treatment. The reference 99% region is fixed at the draft’s 154,100 km². A denotes searched and missed inside that region, B unsearched inside it, and C outside it. The four treatments have equal weight before search evidence. The draft geographic coverage model uses a 0.94 detection probability conditional on coverage.')
sub('Which comparison measures the effect of the pixel?')
tab(['Four-treatment mixture','Z (%)','A (%)','B (%)','C (%)'],[['9 Dec draft','10.8','52.0','22.8','25.3'],['Revised radar, pixel omitted','10.2','54.2','18.9','26.9'],['Revised radar and Suomi','11.6','46.9','23.8','29.3']],[72,22,22,22,22])
p('Against the revised-radar control, the identification moves 7.3 percentage points out of A, with 4.9 points going to B and 2.4 to C. Omitting one of the four seeds at a time puts A at 42.6–47.9%, B at 23.3–24.0% and C at 28.5–34.1%. These are measures of sampling sensitivity. The PDF is conditional on the identification. These runs assign no probability to the identification itself.')
page();head('Airborne position at 00:19')
fig('Fig-02-Suomi-with-waypoints','Figure 2, alternative 1. Posterior trajectories and 00:19:37 latitude. Panel (a) reproduces the draft route map. Panels (b) and (c) show latitude density on linear and logarithmic scales. The waypoint-only, Suomi-only and joint waypoint–Suomi flight hypotheses can be compared within the same frame. Panel (d) shows the Suomi Davey-plus-fuel density and the lowest sampled SATCOM chi-squared per 0.5° latitude band.')
p('The airborne response depends on the route prior. With waypoints, the matched control median is 36.74°S and the Suomi median is 36.84°S. Without the waypoint constraint the corresponding medians are 36.44°S and 34.60°S. For the four Suomi seeds, dropping one seed gives airborne medians of 34.45–34.75°S without waypoints and 34.97–36.87°S with waypoints.')
p('The candidate lies within the geographic extent of panel (a). The contours along the southern arc concern the terminal location. Testing the pixel requires evaluating each flight at the scan epoch. The conditional filter does this directly.')
page();head('Suomi in place of waypoints')
fig('Fig-02-Suomi-instead-of-waypoints','Figure 2, alternative 2. Draft benchmark routes and density curves with the Suomi position hypothesis in panels (b), (c) and (d). The new conditional curves use the Davey dynamics, fuel and power model. The dotted vertical line in (d) gives the original draft’s minimum plus 3.84 for reference.')
p('Panel (d) scores the SATCOM observations used in the filter. It accumulates standardised BTO residuals and BFO innovations along the ancestry of each surviving trajectory. It excludes the optical likelihood. Bounds of the plotted fit curves reflect the sampled latitude bands. The minimum-plus-3.84 line has no calibrated coverage interpretation for this optical hypothesis.')
sub('Optical measurement model')
p('The Collection 2 peak pixel is at 5.36855°N, 94.12915°E on the reference surface. The published FL380 estimate is 5.35385°N, 94.21238°E. At the midpoint of a uniform FL150–FL420 optical-height prior the position is 5.35672°N, 94.19261°E. The likelihood integrates along the viewing ray over that range and uses a 0.40 km optical uncertainty per axis and 0.30 s timing uncertainty. Before the small velocity-dependent timing term, the effective standard deviations are 1.86 km along view and 0.40 km across view.')
p('The flight dynamics retain their established cruise envelope. The broader height range describes uncertainty in the optical correction. The light supplies one position likelihood with no prescribed heading, subsequent turn or radiance score.')
page();head('Surface impact and debris transport')
fig('Fig-03-Suomi-impact','Figure 3. Suomi-conditioned flight and satellite impact PDFs under (a) final BTO only, (b) BTO and the R600 BFO as observed and (c) BTO and both BFOs with the Holland bias. Shading encloses 50%, 90% and 99% of impact probability. The thin dashed boundary denotes previously searched seabed.')
fig('Fig-05-Suomi-drift-release','Figure 5. One-, two- and three-year forward drift from 35.36°S, 92.24°E, the two-dimensional timing-only flight-impact density peak. The white star marks the release. The open diamond marks Lyne’s 33.00°S, 100.28°E. Shading and beaching dots describe the release at the star. Triangles distinguish debris found by the snapshot date from later discoveries.')
p('GlobCurrent and GLORYS12 each propagated 40,064 particles from the new peak at 00:19:37 on 8 March 2014, using 32 environmental realisations, four debris classes and 313 particles per class per realisation. Ocean models have equal weight. The release time follows the draft’s snapshot convention. Within the mapped domain, the fractions afloat after each year were 76.6%, 43.5% and 31.0%.')
sub('Lyne and the independent aircraft photograph')
p('The 196-point drift grid encloses Lyne’s point. With 35 finds and Australian non-finds its nearest release ranks 74/196 and the interpolated site likelihood is 3.24% of the best release. Identifying the panel in the RNZAF photograph with the Réunion flaperon puts the nearest release first among 163 photo-covered nodes. The joint photo/recovery likelihood accounts for the recovery once.')
p('Combining Suomi with the timing-only flight and drift puts 0.00015% of impact probability within 50 NM of Lyne. Assigning the photographed object to the flaperon raises this to 0.213% and moves the median to 32.67°S. The site remains outside the 99% impact contour. The 50 NM result ranges from effectively zero to 0.419% on seed omission. This separate identification is excluded from the main figures.')
page();head('Combining the flight and drift evidence')
fig('Fig-06-Suomi-flight-and-drift','Figure 6. (a) Latitude densities from the revised-radar flight runs, with the pixel omitted or assigned to MH370, before and after drift. The two additional curves show the drift likelihood evaluated along the seventh arc and normalised over the displayed latitude grid. (b) Drift log likelihood relative to its peak, with and without Australian non-finds.')
fig('Fig-07-Suomi-and-Pleiades','Figure 7. (a) Draft flight and drift posterior. (b) Draft Pléiades/COSMO-SkyMed identification. (c) Suomi identification with flight, drift and Australian non-finds. Panels (a) and (b) retain the draft artwork. In (c) the dashed 90% reference uses the same revised radar and drift with the pixel omitted. Each panel has its own geographic scale.')
page();head('Impact energy and hydroacoustic forecasts')
fig('Fig-08-Suomi-impact-energy','Figure 8. Latitude and kinetic energy at impact for (a) timing only and (b) Holland-corrected BFOs. Panel (c) gives cumulative energy probability for all four terminal treatments and the nine historical aircraft comparison cases. Observations below the plotted energy range appear at its lower edge.')
fig('Fig-09-Suomi-acoustic-forecast','Figure 9. (a) Holland-treatment impact-energy contours with simulated site counts at zero margin in the 5.6–12.73 GJ band. (b) Six station curves for candidates in the band and 99% region. NEAMS is a lost-record reference. Diego Garcia South uses the draft reference-background distribution in (b). The network count in (a) instead uses available arrival-window backgrounds.')
p('The timing-only median impact energy increases from 1.11 to 1.20 GJ. Under the Holland treatment it changes from 9.14 to 9.07 GJ, while the mass in the 5.6–12.73 GJ band increases from 84.4% to 90.9%.')
tab(['Required margin','≥1 site (%)','≥2 sites (%)','≥3 sites (%)'],[['0 dB','95.7','76.4','26.4'],['+1 dB','85.6','64.1','21.7'],['+3 dB','64.6','31.2','4.1']],[58,34,34,34])
p('These are forecasts conditional on the energy band within the 99% region. Ten sites contribute where arrival-window records exist. The corresponding pixel-omitted ≥1-site forecasts are 99.9% at 0 dB and 90.8% at +3 dB. The historical rows give 99.6% and 87.5% under this definition. The draft’s 82% and 28% therefore require a separate denominator or network reconciliation. The conditional forecast also gives 2.38% at ≥1 site among below-band candidates at 0 dB.')
page();head('Unsearched ground and candidate blocks')
fig('Fig-11-Suomi-unsearched-ground','Figure 11. Post-search impact density on mapped unsearched ground under (a) the Holland BFO treatment and (b) BTO only, with Suomi, the 35-item drift evidence and Australian non-finds. Shading is renormalised on the mapped unsearched ground. The inferred Ocean Infinity area and seventh arc are shown.')
fig('Fig-12-Suomi-ranked-search-blocks','Figure 12. Four successively selected blocks of approximately 2,500 km² under (a) the Holland treatment and (b) timing only. Ranking uses probability on eligible new ground, a 0.94 prospective detection probability and a minimum 95% eligible area per rectangle. Percentages in the planning table use the full post-search distribution.')
p('The first three blocks cover about 7,500 km². Their combined in-ensemble probability of a find is 10.05% under timing only and 1.43% under the Holland treatment, compared with 8.93% and 4.92% when the new pixel is omitted. For the inferred next Ocean Infinity area the Suomi estimates are 3.49% and 0.18%, respectively. The archived planning script used 0.90 for prospective detection. These figures use the 0.94 specified in the draft text.')
page();head('Search rankings and numerical support')
bl=read('Suomi-search-blocks.csv')
tab(['Treatment','Rank','Centre (°S, °E)','Area (km²)','P(find) (%)','First n (%)'],[[dn[r['D']],r['rank'],f"{float(r['lat_s']):.2f}, {float(r['lon_e']):.2f}",f"{float(r['gross_km2']):,.0f}",f"{float(r['success_pct']):.2f}",f"{float(r['cumulative_success_pct']):.2f}"] for r in bl if r['pixel']=='True'],[39,12,38,24,23,24])
p('When the original four block boundaries are held fixed, their order becomes 1, 4, 2, 3 for timing only and 4, 1, 2, 3 under Holland. The timing-only scores of original blocks 1 and 4 are 1.657% and 1.645%. That 0.012-point difference is too small to support a preference.')
p('With independent hold-out seeds, the first-ranked timing-only block scores 0.75–6.59%. Three of four training sets favour the vicinity of 33.7°S, 95.6°E. The Holland first-ranked block scores below 0.001% on every held-out seed. The pooled rows after search have effective sizes of 631, 36, 10 and 38 in the four terminal treatments. Shared particle ancestry can reduce independence further. The block coordinates describe the precision of the planning grid.')
sub('Estimated production time on deskstar')
p('The archived 88-thread flight runs took 1 h 33 min without waypoints (56 million initial particles) and 8 h 37 min with waypoints (168 million), or 10 h 09 min serially. Small runs with and without optical tempering give a provisional 2–3 hours for the non-waypoint core and approximately 10–31 hours for the waypoint core after scaling thread-seconds per particle. Budget 1–2 days for both plus terminal propagation and checks. Queue time, server load, validation repeats and extra terminal samples can change that estimate. A production job has not been launched.')
sub('Measurement and acoustic checks')
p('The revised radar includes the terminal contact at 18:22:12 UTC and an intermediate registration of the Lido image. The same radar chain is applied in the main controls. Direct seven-band path corrections are used where transfer grids are available. The other acoustic responses use a nearby archived location and impact time with energy scaling. For Suomi cases, weighted median donor offsets are 2.21 km and 1.59 s. Six archive station curves agree at 0 dB to within 0.04 percentage points. A held-out network check differs by 0.02 points at zero margin and 3.4 points at +3 dB.')
p('Sources include Ulich and Bodin as reported by Iannello (13 December 2026), Iannello’s Lido radar assessment (15 December 2026), NASA Collection 2 products VNP02DNB and VNP03DNB, NOAA/JPSS Platform Holly calibration and Liao et al. (2013). The accompanying archive includes input references, run sizes, tables, validation, and analysis code.')
if not (OUT/'Suomi-SATCOM-only.csv').exists() or not (OUT/'Supplement-SATCOM-only.png').exists():
 D.save(R/'preflight.docx');raise SystemExit
page();head('SATCOM-only sensitivity')
fig('Supplement-SATCOM-only','Supplement. Timing-only surface-impact posterior with post-initial radar omitted throughout, for (a) Davey plus fuel and (b) waypoint/airway dynamics. The common initial state is radar-derived. Curves show the effect of the Suomi likelihood before and after inclusion of the 35-item drift evidence and Australian non-finds.')
sats=read('Suomi-SATCOM-only.csv')
tab(['Flight model and endpoint','Pixel omitted (°S)','With Suomi (°S)'],[[('Davey + fuel' if fam=='df' else 'Waypoints')+' · '+nm,*[f"{float(next(v['median_S'] for v in sats if v['family']==fam and v['pixel']==pix and v['endpoint']==nm)):.2f}" for pix in ['False','True']]] for fam in ['df','waypoints'] for nm in ['00:19 airborne','Impact, no drift','Impact, with drift']],[76,43,41])
p('The earlier SATCOM observations and the power and fuel model still enter all six comparisons. Comparing pixel-on with pixel-off within a row isolates the change associated with including the position measurement under that model. The CSV gives central 90% intervals, row effective sample sizes and leave-one-seed-out medians.')
D.core_properties.title='Flight MH370 Revisited — conditional Suomi NPP figures and results';D.core_properties.subject='Companion to the 9 December paper draft'
D.save(OUT/'Suomi-paper-results.docx')
