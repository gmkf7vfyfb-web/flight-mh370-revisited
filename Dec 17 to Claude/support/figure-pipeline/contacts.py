from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
p=Path.home()/'Documents/MH370-analysis/Suomi-paper-figures';files=sorted(p.glob('Fig*.png'));out=Image.new('RGB',(1040,275*((len(files)+1)//2)),'white');d=ImageDraw.Draw(out)
for i,q in enumerate(files):
 a=Image.open(q);a.thumbnail((512,250));cx=(i%2)*520;cy=(i//2)*275;out.paste(a,(cx,cy));d.text((cx,cy+252),q.stem,fill='black')
out.save('contacts.jpg')
for q in files[:2]:
 a=Image.open(q);a.thumbnail((845,830));a.save(q.stem+'-qa.png')
