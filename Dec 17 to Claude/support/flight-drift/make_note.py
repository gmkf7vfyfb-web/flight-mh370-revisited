"""Prepare a Word insert and audit note with the verified numbers."""
import csv,sys
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
root=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
rows=list(csv.DictReader(open('direct-impact-summary.csv')))
def lookup(case,stage,D='D7'):
 return next(r for r in rows if r['case']==case and r['D']==D and r['stage']==stage)
def val(case,stage,field='median',D='D7'):
 return f"{float(lookup(case,stage,D)[field]):.1f}"
def p(s):return doc.add_paragraph(s)
def h(t):return doc.add_heading(t,level=1)
def cap(s):
 q=doc.add_paragraph(s);q.style='Caption';return q
def pic(name):
 q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.paragraph_format.keep_with_next=True;q.add_run().add_picture(str(root/name),width=Inches(6.42))
def urlpara(name,url):
 q=doc.add_paragraph();q.paragraph_format.space_after=Pt(4); rel=doc.part.relate_to(url,RT.HYPERLINK,is_external=True)
 hl=OxmlElement('w:hyperlink');hl.set(qn('r:id'),rel)
 r=OxmlElement('w:r'); pr=OxmlElement('w:rPr');c=OxmlElement('w:color');c.set(qn('w:val'),'174C68');pr.append(c);r.append(pr);t=OxmlElement('w:t');t.text=name;r.append(t);hl.append(r);q._p.append(hl)
def paired_equation():
 q=doc.add_paragraph();q.alignment=WD_ALIGN_PARAGRAPH.CENTER
 m=OxmlElement('m:oMath')
 def txt(parent,value):
  r=OxmlElement('m:r');t=OxmlElement('m:t');t.text=value;r.append(t);parent.append(r)
 txt(m,'L(photo ∣ Réunion, x, m) = ')
 f=OxmlElement('m:f');num=OxmlElement('m:num');den=OxmlElement('m:den')
 txt(num,'∑ᵢ Kᵢ Rᵢ');txt(den,'∑ᵢ Rᵢ');f.append(num);f.append(den);m.append(f);q._p.append(m)
def table(head,body):
 t=doc.add_table(rows=0,cols=len(head));t.style='Normal Table'
 borders=OxmlElement('w:tblBorders')
 for key in ('top','bottom'):
  elem=OxmlElement('w:'+key);elem.set(qn('w:val'),'single');elem.set(qn('w:sz'),'6');elem.set(qn('w:color'),'777777');borders.append(elem)
 t._tbl.tblPr.append(borders)
 for j,rr in enumerate([head]+body):
  cells=t.add_row().cells
  for i,item in enumerate(rr):
   c=cells[i];q=c.paragraphs[0];q.paragraph_format.space_after=Pt(2);q.paragraph_format.space_before=Pt(2);q.alignment=WD_ALIGN_PARAGRAPH.LEFT if i==0 else WD_ALIGN_PARAGRAPH.RIGHT
   r=q.add_run(str(item));r.font.size=Pt(10.5);r.bold=j==0
   if j==0:
    border=OxmlElement('w:tcBorders');el=OxmlElement('w:bottom');el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'777777');border.append(el);c._tc.get_or_add_tcPr().append(border)
doc=Document();sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11)
sec.top_margin=Inches(.82);sec.bottom_margin=Inches(.78);sec.left_margin=Inches(1);sec.right_margin=Inches(1)
for style in ['Normal','Title','Heading 1','Heading 2','Caption']:
 st=doc.styles[style];st.font.name='Times New Roman';st.font.color.rgb=RGBColor.from_string('111111');st.font.size=Pt({'Normal':12,'Title':19,'Heading 1':15,'Heading 2':13,'Caption':10.5}[style])
 for border in st.element.xpath('./w:pPr/w:pBdr'):border.getparent().remove(border)
 rf=st.element.get_or_add_rPr().rFonts
 if rf is not None:
  for a in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:
   if rf.get(qn('w:'+a)):del rf.attrib[qn('w:'+a)]
doc.styles['Normal'].paragraph_format.line_spacing=1.08;doc.styles['Normal'].paragraph_format.space_after=Pt(6)
doc.styles['Caption'].font.bold=False;doc.styles['Caption'].font.italic=False;doc.styles['Caption'].paragraph_format.space_after=Pt(8)
doc.styles['Heading 1'].paragraph_format.space_before=Pt(7);doc.styles['Heading 1'].paragraph_format.space_after=Pt(5)
f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.add_run('16 December 2026     ').font.size=Pt(9)
fld=OxmlElement('w:fldSimple');fld.set(qn('w:instr'),'PAGE');f._p.append(fld)
doc.add_heading('Conditional observations in the MH370 estimate',0)
h('Suomi NPP and the surface-impact distribution')
p('On 7 March 2014 at 18:55:37 UTC the VIIRS Day/Night Band recorded the light identified by Ulich and Bodin at 5.36855°N, 94.12915°E. Conditional on its identification as MH370, the model used the published FL380 aircraft position, 5.35385°N, 94.21238°E (Iannello, 2026a). The observation entered as an isotropic Gaussian position likelihood with a standard deviation of 1 NM. The two lights tested in Claude’s smoke runs were different pixels on this pass. The calculation left heading and subsequent turns free. Among the archived routes weighted by this fix and revised radar, over 99.9% of Davey-plus-fuel weight and 98.1% of waypoint weight was southbound over the bracketing ten minutes.')
p('Both arms used the revised radar inputs described on page 4, the Run J flight and fuel model, and the November end-of-flight model. The two final burst timing offsets were assimilated under the timing-only treatment. The drift update used the 35 debris finds and the absence of finds on populated Australian coasts. The underwater search outcome was held out.')
pic('MH370-NPP-waypoint-impact.png')
cap('Figure 1. Surface-impact latitude with and without the proposed Suomi NPP identification. (a) Satellite, radar and flight model. (b) The same calculation including debris drift. The curves show Monte Carlo estimates for the waypoint model. Each density integrates to one over the full latitude range. The horizontal axis shows the principal region.')
p('For waypoints, assigning the light changed the flight-only median from '+val('waypoints-large-radar','flight')+'°S to '+val('waypoints-large-csl','flight')+'°S. With drift the change was '+val('waypoints-large-radar','drift')+'°S to '+val('waypoints-large-csl','drift')+'°S. For Davey plus fuel the corresponding changes were '+val('df-large-radar','flight')+'°S to '+val('df-large-csl','flight')+'°S and '+val('df-large-radar','drift')+'°S to '+val('df-large-csl','drift')+'°S. The NPP fix shifted both flight-only medians north. After drift, the two models gave opposite signs for a shift of about half a degree. The four-seed check on page 4 limits interpretation of this difference.')
doc.add_page_break();doc.add_heading('The RNZAF photograph and the debris evidence',0)
p('Frames 5809 and 5810 record the camera position as 32.476367°S, 97.824467°E on 28 March 2014 at 04:07:38, taken as UTC. Both exposures constrain one possible sighting. Under the hypothesis that the object was the subsequently recovered right flaperon, a drift track must be consistent with the photograph and the later arrival at Réunion.')
pic('MH370-flaperon-photo-drift.png')
cap('Figure 2. Surface-impact latitude on the 7 November Davey-plus-fuel archive with the 35-item drift and Australian non-find likelihood, with and without the photo assignment. (a) Both final timing offsets. (b) Both timing and both frequency offsets with the Holland startup treatment. The NPP observation was held out. Each comparison uses the common ocean-model domain and the original Run J radar.')
p('With the timing-only treatment, the photo moved the median from 35.42°S to 31.17°S. With the Holland treatment it moved from 35.42°S to 30.73°S. The photo likelihood used a 25 NM Gaussian drift-error scale. The conditional factor was estimated separately in GlobCurrent and GLORYS12 by matching each particle’s day-20 position and its eventual Réunion arrival, with a mean discovery delay of 20 days as in the 35-item analysis. It was then applied to the corresponding 35-item ocean-model likelihood. This transfer between drift calculations is a sensitivity test. At photo-error scales of 10 and 50 NM, the timing-only medians were 32.44°S and 31.72°S.')
paired_equation()
p('At release point x in ocean model m, Kᵢ scores the distance between particle i and the camera position at the observation time. Rᵢ scores its later Réunion arrival. Dividing by the mean recovery likelihood accounts for the flaperon observation already present in the 35-item score.')
p('Claude’s 9 December photo-only calculation, with GlobCurrent and a 25 NM drift-error scale, moved the timing-only median from 36.82°S to about 31.2°S. Figure 2 includes the Réunion recovery, the other selected finds, and Australian non-finds. With the 60-day recovery delay from the original flaperon sensitivity, it gave 31.22°S. On the fresh waypoint runs with both proposed identifications and revised radar, the median was '+val('waypoints-large-csl','drift and photo')+'°S. Its effective sample size was '+str(round(float(lookup('waypoints-large-csl','drift and photo')['ess'])))+'.')
doc.add_page_break();doc.add_heading('Lyne’s proposed impact point',0)
p('The nominal Penang Longitude Hole lies at 33.00°S, 100.28°E, about 198 NM beyond the sea-level seventh arc. Lyne (2024) proposed it as a later impact site. Its position can therefore be tested against the surface-impact distribution without requiring a satellite transmission at the hole.')
pic('MH370-Lyne-source-and-impact.png')
cap('Figure 3. (a) Original and extended drift-grid boundaries with the 63-node GlobCurrent nine-find test. Colour shows the joint log likelihood including Australian non-finds. (b) Smallest regions enclosing 99% of the timing-only Davey-plus-fuel impact probability, using the 7 November archive, before and after the indicated observations. The star marks the proposed source. Contours are ranked by density per unit surface area after Gaussian smoothing of 0.3° in latitude and longitude. The view is centred on the source.')
p('At the smoke-test release 0.89 NM from the hole, the likelihood was 2.68 times the arithmetic mean of the 12 on-arc releases, 0.35 times the best release and ninth among 63. Australian non-finds multiplied the hole likelihood by 0.237. The lowest effective sample size for any individual find there was 2.94.')
p('In the flight archive, 9.2 × 10⁻⁸ of timing-only impact weight lay within 50 NM. With the 35-item drift model and the photograph the value rose to 0.091%. One row carried 99.5% of this local weight, and the 35-item estimate at the hole extrapolates the original grid. At the 25 NM photo scale the hole lay outside the 99% region for all three contour smoothing widths (0.2°–0.5°). Changing the photo scale to 10 NM put it inside the 99% region, with only 35 effective impact samples. At 50 NM it remained outside.')
p('The 11 December completion record reports that all 16 production legs passed. The 56 new releases extend the original 140-node grid by two rows at +150 and +200 NM, covering the hole. Its nearest new release is 11.55 NM away. A verified 35-item score at the expanded releases is still needed.')
doc.add_page_break();doc.add_heading('Radar, sampling and source records',0)
h('Radar update')
p('Run J already used four positions between 18:04 and 18:14, an 18:22:12 position and four cross-track constraints. Iannello (2026b) published a playback return at 18:09:37 that was absent from the Lido slide. Registration of Figure 1 to seven geographical controls gave approximately 6.06°N, 98.11°E. We added this return at 5 NM standard deviation and replaced the existing terminal fix with the measured 6.572°N, 96.324°E. The final fix provided a withheld registration check with a 1.0 NM discrepancy. On 80,000 archived route draws the combined update shifted the airborne 00:19 median by 0.02° for Davey plus fuel and less than 0.001° for waypoints.')
h('Monte Carlo support')
p('For each larger run, four independent seeds used 700,000 core particles apiece. Davey-plus-fuel samples were weighted using flight evidence through 00:11 and the end-of-flight likelihood. For waypoints, the November model combined 22:41 and 00:11 branches, retaining the evidence accrued between the two hand-offs. The table gives the range of medians when each seed was omitted in turn.')
table(['Treatment','Median (°S)','Omit-one range (°S)','Largest seed share'],[[s,val(c,t),val(c,t,'loo_min')+'–'+val(c,t,'loo_max'),f"{100*float(lookup(c,t)['max_seed']):.0f}%"] for s,c,t in [('Flight','df-large-radar','flight'),('Flight + NPP','df-large-csl','flight'),('Drift','df-large-radar','drift'),('Drift + NPP','df-large-csl','drift'),('Waypoint flight','waypoints-large-radar','flight'),('Waypoint + NPP','waypoints-large-csl','flight'),('Waypoint drift','waypoints-large-radar','drift'),('Waypoint drift + NPP','waypoints-large-csl','drift')]])
h('Sources')
urlpara('Iannello, V. (2026a). Was MH370 Detected by an Earth Observation Satellite? 13 December.','https://mh370.radiantphysics.com/2026/12/13/was-mh370-detected-by-an-earth-observation-satellite/')
urlpara('Iannello, V. (2026b). MH370: New Evidence Validates the Lido Hotel Radar Image. 15 December.','https://mh370.radiantphysics.com/2026/12/15/mh370-new-evidence-validates-the-lido-hotel-radar-image/')
urlpara('Lyne, V. (2024). Final two MH370 communications suggest controlled eastward descent. The Journal of Navigation, 77, 201–218.','https://doi.org/10.1017/S0373463324000262')
urlpara('Lyne, V. (2026). RNZAF P-3 Orion’s “Blue Panel” Reveals Striking Matches to MH370’s Flaperon. 2 December.','https://www.linkedin.com/pulse/rnzaf-p-3-orions-blue-panel-reveals-striking-matches-mh370s-lyne-dta2e')
cap('RNZAF image log, workbook dated 26 November 2017, entries 14-005809 and 14-005810. NASA Collection 2 geolocation granule VNP03DNB.A2014066.1854.002.2021021011458, row 873, column 1310, zero-based.')
doc.save(root/'MH370-conditional-evidence.docx')
