import pickle,glob,numpy as np,pandas as pd,os,json
L=[]
for f in glob.glob('../eq_valid/*.pkl'):L+=pickle.load(open(f,'rb'))
d=pd.DataFrame(L,columns='event id M km band r9 rfine kfine bg nul'.split())
sta=pd.read_csv(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv'));ll=dict(zip(sta.id,zip(sta.lat,sta.lon)))
b=(6,8);ev=d[(d.event=='610593245')&(d.band==b)&np.isfinite(d.r9)].copy()
# null distribution of the statistic across all strong far records (pre-arrival windows)
nl=np.array([v[0] for n in d[d.band==b].nul for v in n if np.isfinite(v[0])])
q95=np.quantile(nl,.95);q99=np.quantile(nl,.99);sd_ln=np.std(np.log(nl[nl>0.3]))
print('null r9 quantiles q50 %.2f q95 %.2f q99 %.2f ; sd of ln(ratio) %.2f'%(np.median(nl),q95,q99,sd_ln))
ev['A']=ev.bg*np.sqrt(np.maximum(ev.r9**2-1,0));ev['Aul']=ev.bg*np.sqrt(q99**2-1)  # 99% noise-only upper bound on P-window amplitude, nm/s
def get(i):
    r=ev[ev.id==i].iloc[0];return r
for i in ['GE.BKNI..BHZ','IN.SHL..HHZ']:
    r=get(i);print(i,'km %.0f bg %.1f r9 %.2f A=%.0f nm/s'%(r.km,r.bg,r.r9,r.A))
a1=get('GE.BKNI..BHZ');a2=get('IN.SHL..HHZ')
n=np.log(a1.A/a2.A)/np.log(a2.km/a1.km);sn=np.sqrt(2)*sd_ln/np.log(a2.km/a1.km)
print('n (own amplitudes, predicted-time windows) = %.2f +/- %.2f (noise scatter only)'%(n,sn))
# using SHL fine peak amplitude (window anywhere within +-60 s)
A2f=a2.bg*np.sqrt(a2.rfine**2-1);print('n with SHL best 10-s window within +-60 s: %.2f'%(np.log(a1.A/A2f)/np.log(a2.km/a1.km)))
# Pete's amplitudes
print('n Pete: %.2f'%(np.log(481/91.6)/np.log(8180/5353)))
# predicted amplitude at each station from n=3.9 anchored on BKNI and on SHL
def pred(r,ref,nn):return ref.A*(r.km/ref.km)**(-nn)
ev['pred_n39']=[481*(k/5353)**-3.91 for k in ev.km]
ev['pred_n39_fromSHL']=[91.6*(k/8180)**-3.91 for k in ev.km]
ev['ratio_ul_to_pred']=ev.Aul/ev.pred_n39
bins=[1500,2500,3500,4500,5000,5700,7000,9000]
ev['bin']=pd.cut(ev.km,bins)
g=ev.groupby('bin',observed=True).agg(N=('id','size'),med_bg=('bg','median'),med_A=('A','median'),max_A=('A','max'),med_Aul=('Aul','median'),n_cross=('r9',lambda v:int((v>=3).sum())),pred_39=('pred_n39','median'))
print(g.round(1).to_string())
# stations that would have been strongly detected if n=3.9 held: predicted/bg
ev['pred_snr']=ev.pred_n39/ev.bg
sel=ev[ev.km<5000]
print('stations closer than 5000 km:',len(sel),' with predicted amplitude (n=3.9 from BKNI) > 3x their noise:',int((sel.pred_snr>3).sum()),' of which observed crossing:',int(((sel.pred_snr>3)&(sel.r9>=3)).sum()))
print(' median predicted/observed-ul ratio (n=3.9) for km<5000: %.0f'%np.median(sel.pred_n39/sel.Aul))
# best-fit n from non-detections: smallest n whose BKNI-anchored extrapolation is not above UL at ANY station nearer than 5000 km
for nn in [1,1.5,2,3,3.9]:
    pr=481*(sel.km/5353)**-nn;print('n=%.1f: stations km<5000 where BKNI-anchored prediction exceeds the 99%% noise UL: %d of %d'%(nn,int((pr>sel.Aul).sum()),len(sel)))
# n implied: slope from nearer stations' upper limit to BKNI (minimum n_ul)
res=[]
for _,r in sel.iterrows():
    res.append(np.log(481/ r.Aul)/np.log(r.km/5353)) # exponent that would make r.Aul equal prediction (negative => needs rise with distance)
print('implied exponent from ul at nearer stations (BKNI anchored): quantiles',np.percentile(res,[1,5,50,95]).round(2),'  (negative = amplitude would have to RISE with distance)')
# radiation: P pattern for the USGS moment tensors
def az(a,b):
    a=np.radians(a);b=np.radians(b);dl=b[1]-a[1]
    return np.degrees(np.arctan2(np.sin(dl)*np.cos(b[0]),np.cos(a[0])*np.sin(b[0])-np.sin(a[0])*np.cos(b[0])*np.cos(dl)))%360
src=(-47.99,99.77)
def Rp(strike,dip,rake,azi,i):
    s,dl,la,ph,i=map(np.radians,(strike,dip,rake,azi-strike,i))
    return (np.cos(la)*np.sin(dl)*np.sin(i)**2*np.sin(2*ph)-np.cos(la)*np.cos(dl)*np.sin(2*i)*np.cos(ph)+np.sin(la)*np.sin(2*dl)*(np.cos(i)**2-np.sin(i)**2*np.sin(ph)**2)+np.sin(la)*np.cos(2*dl)*np.sin(2*i)*np.sin(ph))
out={}
for nm,la_ in [('BKNI',None),('SHL',None)]:
    k='GE.BKNI..BHZ' if nm=='BKNI' else 'IN.SHL..HHZ';aa=az(src,ll[k]);ii=27 if nm=='BKNI' else 21
    vals=[Rp(*p,aa,ii) for p in [(41,74,-175),(33,86,180),(33.4,88.8,166.3),(310,85,-16)]]
    out[nm]=dict(az=round(aa,1),take_off=ii,Rp=[round(float(v),2) for v in vals])
print(out)
ev.to_csv('../eq_610593245_6-8Hz_all.csv',index=False)
json.dump(dict(n_own=float(n),sn=float(sn),q99=float(q99),sd_ln=float(sd_ln),rad=out),open('eq_n39.json','w'),indent=1)
