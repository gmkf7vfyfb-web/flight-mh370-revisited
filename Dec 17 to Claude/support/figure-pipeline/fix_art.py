from pathlib import Path
p=Path('artwork.py');t=p.read_text().replace("(.488,.00,.983,.657)","(.488,.00,.983,.67)")
start=t.index(' a.plot((np.arange(len(val))');end=t.index("a.set_xticks([0,.5,1])",start)
t=t[:start]+''' for i,(_,r) in enumerate(ref.iterrows()):
  xp=(i+.5)/len(val);low=r.kinetic_energy_total_MJ_low/1000;high=r.kinetic_energy_total_MJ_high/1000
  if np.isfinite(low+high) and high>.18:
   a.vlines(xp,max(.18,low),high,color='k',lw=.55);a.hlines([max(.18,low),high],xp-.014,xp+.014,color='k',lw=.55)
  a.plot(xp,max(.18,val[i]),ls='',marker='o',ms=2.8,mfc='white' if r.aircraft=='AB Aviation 1103' else 'black',mec='black',mew=.45,clip_on=False)
 a.set(xlim=(0,1),ylim=(.18,17),yscale='log',xlabel='Cumulative probability');'''+t[end:]
t=t.replace("pp=bl['poly'];a.plot", "a.contour(xx,yy,bl['uns'].astype(float),[.5],colors='.4',linewidths=.43);pp=bl['poly'];a.plot")
t=t.replace("lg(f,handles+[L('--'),L('-')]", "lg(f,handles+[L('-','.4',.43),L('--'),L('-')]").replace("+['Inferred Ocean Infinity area','7th arc']", "+['Searched area','Inferred Ocean Infinity area','7th arc']")
p.write_text(t)
