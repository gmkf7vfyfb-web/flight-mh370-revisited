from pathlib import Path
import os,sys,subprocess,time
import pandas as pd
out=Path('/Users/pete/Documents/MH370-analysis/conditional-evidence-Dec16')
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':'/tmp/mh370-dec16-analysis/mpl','PYTHONPYCACHEPREFIX':'/tmp/mh370-dec16-analysis/caches'}
while not (out/'MH370-NPP-waypoint-impact.png').is_file():time.sleep(8)
while len(pd.read_csv('direct-impact-summary.csv'))!=48:time.sleep(3)
def call(argv,custom=None):subprocess.run(argv,check=True,env=custom or env)
call([sys.executable,'airborne_figure.py'])
call([sys.executable,'verify_outputs.py'])
runtime=Path.home()/'.cache/codex-runtimes/codex-primary-runtime';deps=runtime/'dependencies';py=str(deps/'python/bin/python3.12')
call([py,'make_note.py'])
call([py,str(runtime/'plugins/openai-primary-runtime/plugins/documents/skills/documents/render_docx.py'),str(out/'MH370-conditional-evidence.docx'),'--output_dir','/tmp/mh370-dec16-analysis/rendered'],{**env,'PATH':str(deps/'bin/override')+':'+env['PATH']})
from PIL import Image
sc=list(sorted(Path('rendered').glob('page-*.png')))
print('Final Word page count',len(sc))
x=Image.new('RGB',(len(sc)*395,535),'#dddddd')
for i,p in enumerate(sc):
 a=Image.open(p).convert('RGB');a.thumbnail((390,528));x.paste(a,(395*i,2))
x.save('rendered/contact.png')
for p in out.glob('*.png'):
 im=Image.open(p).convert('RGB');im.thumbnail((850,540));im.save('rendered/'+p.stem+'.png')
