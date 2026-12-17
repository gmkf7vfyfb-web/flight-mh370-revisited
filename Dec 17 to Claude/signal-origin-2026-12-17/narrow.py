from probe import *
sys.path.insert(0,str(H/'hydro-grid-recheck'));from scan import Search
import waveform as wf
for sid,clock,idx,case in [(3376,3208.3539526462555,461063,'seven'),(3315,2806.455620765686,176893,'two'),(3315,2806.455620765686,368557,'two')]:
 obj=Search('whole',case);ix=np.flatnonzero(obj.ids==idx)[0];lo,hi,p,streams=obj.inputs['PerthCanyon']
 z=np.load(f'{sid}.npz');v=z['v'][:75000].reshape(30,2500);fcal,g=r.gain(sid);fr=wf._FR
 Pwr=abs(np.fft.rfft((v-v.mean(1,keepdims=True))*wf._W))**2*wf._SCALE/np.interp(fr,fcal,g)
 cl=z['start']+np.arange(30)*10+5;sel=np.argmin(abs(cl-clock));ref=np.load(D/f'cells_{sid}_0.npz');valid=np.min(abs(cl[:,None]-ref['t']),1)<.01;ixr=np.argmin(abs(ref['t']-clock))
 corr=np.array([Pwr[:,m].sum(1) for m in wf._MASK[:7]]).T
 print(sid,sel,'target energy ratios',corr[sel]/ref['obs'][ixr])
 neighbors=sel+np.array([-6,-5,-4,4,5,6]);neighbors=neighbors[valid[neighbors]]
 print('bg ratios',np.median(corr[neighbors],0)/ref['bg'][ixr],neighbors)
 for low,high in [(0,0),(10.65,10.95),(10.55,11.05),(10.35,11.15),(9.95,11.25)]:
  keep=~((fr>=low)&(fr<high));raw=Pwr[:,wf._MASK[4]&keep].sum(1);d=raw[sel];bg=np.median(raw[neighbors])
  o=ref['obs'][ixr].astype(float);b=ref['bg'][ixr].astype(float);o[4]=d;b[4]=bg
  shapeP=obj.shape*p[ix];shapeP[:,list(obj.band).index(4)]*=np.sum(wf._MASK[4]&keep)/wf._MASK[4].sum()
  o=o[obj.band];b=b[obj.band];diff=10*np.log10(o/b);sc=np.sqrt(np.mean(diff**2))-np.sqrt(np.mean((diff-10*np.log10(1+shapeP/b))**2,1))
  rest=[('H01W',2675)] if sid==3315 else [('H01W',3065),('SSEIR',2735),('Portland',4555.302844285965)]
  joint=np.minimum.reduce([sc]+[obj.score(s,c)[:,ix] for s,c in rest]).max()
  print(low,high,'removed fraction, original 10Hz band',round(1-d/corr[sel,4],3),'new broadband excess',round(10*np.log10(o.sum()/b.sum()),3),'joint',round(joint,4))
 obj.score.cache_clear()
