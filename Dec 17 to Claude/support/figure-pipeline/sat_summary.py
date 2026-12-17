from common import *
import time
from artwork import plt,save,lg,lab,L,MM
rows=[];curves={};grid=pd.read_csv(P/'expanded/expanded-drift35.csv').query("part=='full' and australia!='finds only'")
for fam in ['df','waypoints']:
 for pix in [False,True]:
  key=(fam+'-tempered-h150420-sat'+('' if pix else '-omit')) if fam=='df' or pix else 'waypoints-tempered-sat-omit'
  core=N/key;tr=N/(key+'-terminal');air=[];surf=[]
  for seed in range(11,15):
   zpath=tr/f'final-{seed}.npz'
   while not (tr/f'final-{seed}.json').exists():time.sleep(3)
   time.sleep(.2)
   z=np.load(zpath);base=core/'bto-bfo'/f'seed-{seed}';v=np.load(base/'final.npy',mmap_mode='r');use=v[:,0]>0
   air.append(np.c_[-v[use,1],np.log(v[use,0]/v[:,0].sum())+json.loads((base/'diagnostics.json').read_text())['log_evidence'],np.full(use.sum(),seed)])
   ep='m0011' if fam=='df' else 'm2241'
   ev=next(float(i.split()[-1]) for i in (base/f'handoff-{ep}/handoff.toml').read_text().splitlines() if i.startswith('log_evidence = '))
   ok=~z['lostc']&np.isin(z['fam'],[1,2,3])&(z['o_reached']>=.5)&np.isfinite(z['lat']+z['lon'])
   surf.append(np.c_[z['lat'][ok],z['lon'][ok],np.full(ok.sum(),seed),z['lw'][ok].astype(float)+z['C_g75'][ok]+z['D_D7'][ok]+ev])
  a=np.vstack(air);q=np.vstack(surf);v=levels(grid,q[:,0],q[:,1]);ll=np.logaddexp(v['globcurrent'],v['glorys12'])-np.log(2)
  for nm,lat,logw,se in [('00:19 airborne',a[:,0],a[:,1],a[:,2]),('Impact, no drift',-q[:,0],q[:,3],q[:,2]),('Impact, with drift',-q[:,0],q[:,3]+ll,q[:,2])]:
   w=normalize(logw);z=[quant(lat,w*(se!=s),.5) for s in range(11,15)]
   rows.append([fam,pix,nm,*quant(lat,w,[.05,.5,.95]),min(z),max(z),1/(w@w)])
   curves[fam,pix,nm]=curve(lat,w,.35)
out=pd.DataFrame(rows,columns=['family','pixel','endpoint','p05_S','median_S','p95_S','omit_one_median_low_S','omit_one_median_high_S','row_ESS']);out.to_csv(OUT/'Suomi-SATCOM-only.csv',index=False)
f,aa=plt.subplots(1,2,figsize=(127*MM,56*MM));f.subplots_adjust(.1,.29,.979,.95,wspace=.21)
for j,(ax,fam) in enumerate(zip(aa,['df','waypoints'])):
 for pix,nm,ls,c in [(False,'Impact, no drift','--','.48'),(False,'Impact, with drift','-','.55'),(True,'Impact, no drift','--','k'),(True,'Impact, with drift','-','k')]:
  xx,yy=curves[fam,pix,nm];ax.plot(xx,yy,ls=ls,color=c,lw=1)
 ax.set(xlim=(41,22),xlabel='Impact latitude (°S)',ylim=(0,None));ax.spines[['top','right']].set_visible(False);lab(ax,'ab'[j])
aa[0].set_ylabel('Density (per degree)');lg(f,[L('--','.48'),L('-','.55'),L('--'),L('-')],['SATCOM','SATCOM and drift','SATCOM and Suomi','SATCOM, Suomi and drift'],ncol=2,bbox_to_anchor=(.5,0));save(f,'Supplement-SATCOM-only')
