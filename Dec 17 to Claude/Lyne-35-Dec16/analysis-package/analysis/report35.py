from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from pathlib import Path
from copy import deepcopy
from docx.table import Table
from PIL import Image
d=Document('../../conditional-evidence-Dec16/MH370-conditional-evidence.docx');p=d.paragraphs
fig=Path('expanded/figures')
def edit(i,t):p[i].runs[0].text=t
def picture(i,path):
 blip=p[i]._p.xpath('.//a:blip')[0]
 part=d.part.related_parts[blip.get(qn('r:embed'))]
 part._blob=(fig/path).read_bytes()
 w,h=Image.open(fig/path).size
 for tag in ['wp:extent','a:ext']:
  for e in p[i]._p.xpath('.//'+tag):
   if e.get('cx'):e.set('cy',str(round(int(e.get('cx'))*h/w)))
picture(4,'MH370-NPP-waypoint-impact.png');picture(10,'MH370-flaperon-photo-drift.png');picture(19,'MH370-Lyne-drift35.png')
edit(0,'MH370 impact estimates on the expanded drift grid')
edit(2,p[2].text.replace('The two lights tested in Claude’s smoke runs were different pixels on this pass. ',''))
edit(3,'Both comparisons use the revised radar fixes on page 5, the Run J flight model and the November end-of-flight model. The timing-only treatment uses both final burst timing offsets. The drift update uses 35 debris items and Australian non-finds across 196 release points. The model omits underwater search results.')
edit(6,p[6].text.replace('page 4','page 5'))
edit(12,'Assigning the photo to the flaperon shifted the timing-only median from 35.42°S to 31.18°S. With the Holland treatment it moved from 35.42°S to 30.73°S. The main calculation used a 25 NM Gaussian error scale and a 20-day mean discovery delay. We paired each simulated flaperon’s day-20 position with its later arrival at Réunion, separately for GlobCurrent and GLORYS12. We then multiplied each ocean model’s 35-item likelihood by its conditional photo factor and averaged the two likelihoods with equal prior weights.')
edit(15,'At photo-error scales of 10 and 50 NM, the timing-only medians were 32.44°S and 31.72°S. Changing the mean delay to 60 days for the paired flaperon tracks gave 31.24°S. With revised radar, waypoints and both proposed identifications, the median was 31.71°S, based on only 18 effective impact samples. The paired tracks and the 35-item calculation use separate simulations. These tests assume the panel’s identity and cannot establish it.')
edit(17,'How well does drift fit Lyne’s proposed site?')
edit(18,'The Penang Longitude Hole (33.00°S, 100.28°E) lies about 198 NM beyond the sea-level seventh arc. Lyne (2024) proposed it as a later impact site. The 56 additional releases at +150 and +200 NM put it inside the grid. The closest release, at 33.1667°S, 100.1648°E, is 11.55 NM away.')
edit(20,'Figure 3. Each dot shows a simulated release. The dashed and solid lines bound the original and expanded grids. The ring marks Lyne’s site. Panel (b) assumes the RNZAF object was the flaperon. Crosses mark the 33 releases outside the shared photo coverage. Each panel uses its own peak likelihood.')
edit(21,'With the 35 finds alone, the nearest release ranked 87th of 196. Australian non-finds multiplied its likelihood by 0.053. Other sites lost more support, so it rose to 74th, at 3.18% of the best release (30.83°S, 94.60°E). Interpolating the log likelihoods of the six nearest releases gave 3.24% at Lyne’s coordinates. Linear interpolation gave 3.01%.')
edit(22,'Assigning the photo to the flaperon put the nearest release first among 163 covered sites. It ranked first in GlobCurrent and 11th in GLORYS12. Splitting the drift simulations in half gave ranks of 102nd and 15th without the photo, then eighth and first with it. The exact rank is sensitive to sampling.')
edit(23,'The 35 items include the Réunion flaperon and exclude four Saint-Luce records from the 39-item set. Recalculation from the saved coefficients reproduced all 784 full-ensemble scores across both ocean models and both Australian treatments to within 5 × 10⁻¹⁰ log units.')
def add(t='',style='Normal'):
 return p[25].insert_paragraph_before(t,style)
add('Does the flight model reach the site?','Title')
add('Without the photo, Lyne’s point falls outside the 99% impact region in every timing-only comparison. Assigning the photo brings it inside in one of six comparisons. That result depends on a single simulation seed.')
q=add();q.alignment=WD_ALIGN_PARAGRAPH.CENTER;q.add_run().add_picture(str(fig/'MH370-Lyne-impact99.png'),width=Inches(6.42))
add('Figure 4. Davey plus fuel, with NPP omitted. The lines enclose 99% of impact probability, ranked by density per unit area after 0.3° Gaussian smoothing. The star marks Lyne’s site. Both panels use the expanded grid. Radar inputs and simulated flight samples differ between panels.','Caption')
q=add('Timing-only impact results with the 25 NM photo assumption','Heading 2')
q.paragraph_format.space_before=Pt(3);q.paragraph_format.space_after=Pt(4)
tt=deepcopy(d.tables[0]._tbl);p[25]._p.addprevious(tt);t=Table(tt,d)
data=[['Flight sample','Within 50 NM','Inside 99%?','Effective rows'],['November, Davey + fuel','0.044%','No','298'],['November, waypoints','0.0011%','No','103'],['Revised, Davey + fuel','4.68%','Yes','27'],['Revised, waypoints','0.083%','No','28'],['Revised, Davey + fuel with NPP','0.00014%','No','92'],['Revised, waypoints with NPP','<0.000001%','No','18']]
while len(t.rows)>len(data):tt.remove(t.rows[-1]._tr)
t.autofit=False
for j,w in enumerate([2.65,1.32,1.22,1.28]):t.columns[j].width=Inches(w)
for row,content in zip(t.rows,data):
 for j,(cell,txt) in enumerate(zip(row.cells,content)):
  cell.width=t.columns[j].width;r=cell.paragraphs[0].runs[0];r.text=txt;r.font.size=Pt(10)
q=add('In the revised Davey-plus-fuel run, omitting seed 14 reduced the probability within 50 NM from 4.68% to 0.81% and moved the point outside the 99% region. In the November archive, one impact carried 99.2% of the local weight. Reducing the photo error to 10 NM put the point inside the November 99% region, with only 33 effective rows. At 50 NM it stayed outside.');q.paragraph_format.space_before=Pt(6)
add('Adding both final frequency offsets left no measurable weight within 50 NM in these samples. Sparse coverage limits what the model can say about a later controlled flight to the site.')
p[25].paragraph_format.page_break_before=True
d.core_properties.title='MH370 impact estimates on the expanded drift grid'
d.save('../MH370-conditional-evidence-196.docx')
