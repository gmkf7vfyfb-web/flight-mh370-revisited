"""Inspect the production PNG/TIFF pairs and proof the PNGs at 127 mm in an internal DOCX."""
from pathlib import Path
import argparse,hashlib,json,subprocess,tempfile,zipfile
from docx import Document
from docx.shared import Mm,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image,ImageDraw
import pypdfium2 as pdfium
def main():
 p=argparse.ArgumentParser();p.add_argument('figures',type=Path);p.add_argument('review',type=Path);p.add_argument('--trial',action='store_true');a=p.parse_args();a.review.mkdir(parents=True,exist_ok=True)
 files=sorted(a.figures.glob('Fig-*.png'))
 if not a.trial:assert [int(f.name[4:6]) for f in files]==[2,2,3,5,6,7,8,9,11,12]
 records=[];doc=Document();sec=doc.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=Mm(32);sec.right_margin=Mm(32);sec.top_margin=Mm(20)
 for i,png in enumerate(files):
  with Image.open(png) as image,Image.open(png.with_suffix('.tif')) as tif:
   assert image.mode==tif.mode=='L' and image.width==3000 and tif.width==4000 and abs(image.height/600-tif.height/800)<.003
   assert abs(image.info['dpi'][0]-600)<.1 and abs(tif.info['dpi'][0]-800)<.1 and tif.tag_v2.get(259)==5
   assert image.getextrema()==(0,255)
  if i:doc.add_page_break()
  par=doc.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.add_run(png.stem)
  par=doc.add_paragraph();par.alignment=WD_ALIGN_PARAGRAPH.CENTER;par.add_run().add_picture(str(png),width=Mm(127))
  records.append(dict(file=png.name,png_sha256=hashlib.sha256(png.read_bytes()).hexdigest(),tif_sha256=hashlib.sha256(png.with_suffix('.tif').read_bytes()).hexdigest(),width_mm=127,png_dpi=600,tif_dpi=800))
 proof=a.review/'proof.docx';doc.save(proof)
 with zipfile.ZipFile(proof) as z:
  media={hashlib.sha256(z.read(k)).hexdigest() for k in z.namelist() if k.startswith('word/media/')}
  assert media=={r['png_sha256'] for r in records}
 soffice=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/MacOS/soffice'
 with tempfile.TemporaryDirectory() as profile:
  subprocess.run([str(soffice),'-env:UserInstallation='+Path(profile).as_uri(),'--headless','--convert-to','pdf','--outdir',str(a.review),str(proof)],check=True,timeout=180,capture_output=True)
 pdf=pdfium.PdfDocument(a.review/'proof.pdf');assert len(pdf)==len(files)
 for i,page in enumerate(pdf):
  bit=page.render(scale=2);im=bit.to_pil();im.save(a.review/(files[i].stem+'-at-127mm.png'));bit.close();page.close()
 pdf.close()
 with (a.review/'artwork-verification.json').open('w') as f:json.dump(dict(figures=records,embedded_images_verified=True,rendered_pages=len(files)),f,indent=2)
 print('Verified',len(files),'PNG/TIFF pairs and rendered their Word placements.',flush=True)
if __name__=='__main__':main()
