# Real-envelope injection of the T phase at T-capable stations, D10-weighted over posterior rows, paired with no-signal, FAP from control windows.
import sys,os,glob,pickle,numpy as np,pandas as pd,json
R="/Volumes/Porsche 1TB Backup/MH370-seismic/";H=os.path.expanduser('~');rng=np.random.default_rng(1)
WB=20
ctrl={};ctrl_t0={}
for f in sorted(glob.glob(R+'T_ctrl/*.pkl')):
    for tid,r in pickle.load(open(f,'rb')).items():ctrl.setdefault(tid,[]).append(r['E30']);ctrl_t0.setdefault(tid,[]).append(r['t0'])
# catalogued earthquakes (ISC box + USGS global M>=5): mask windows touching P-30 .. S+600 s at the station
Tt=np.load(os.path.expanduser('~/Documents/MH370-analysis/direct-PS-2026-12-17/ak135.npy'))
isc=pd.read_csv(R+'catalog/isc_2014.txt',sep='|').dropna(subset=['Time']);isc=isc[['Time','Latitude','Longitude']]
us=pd.read_csv(R+'catalog/usgs_2014-03_M5.csv')[['time','latitude','longitude']];us.columns=['Time','Latitude','Longitude']
ev=pd.concat([isc,us]);ev['t']=[pd.Timestamp(str(x).replace('Z','')).tz_localize('UTC').timestamp() for x in ev.Time]
ev=ev[(ev.t>=pd.Timestamp('2014-03-01',tz='UTC').timestamp())&(ev.t<pd.Timestamp('2014-04-01',tz='UTC').timestamp())]
SLL={'G.AIS.00.BHZ':(-37.80,77.57),'II.COCO.10.BHZ':(-12.19,96.83),'G.PAF.00.BHZ':(-49.35,70.21),'AU.XMI..BHZ':(-10.45,105.69),'II.DGAR.10.BHZ':(-7.41,72.45)}
def gcd0(a,b,c,d):
    a,c=np.radians(a),np.radians(c);return 6371*np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1))
MASK=int(os.environ.get('MASK','1'))
def wmask(tid,t0,n):
    m=np.zeros(n,bool)
    if tid not in SLL or not MASK:return m
    la,lo=SLL[tid];tb=t0+30*np.arange(n)
    for _,e in ev.iterrows():
        d=gcd0(e.Latitude,e.Longitude,la,lo)/111.19
        if d>97:continue
        a=e.t+np.interp(d,Tt[:,0],Tt[:,1])-30;b=e.t+np.interp(d,Tt[:,0],Tt[:,2])+600
        m|=(tb+30>=a)&(tb<=b)
    return m
# envelope from real T at G.AIS (T_detect output)
env=np.load(R+'work/T/envelope.npy') if os.path.exists(R+'work/T/envelope.npy') else np.array([.15,.35,1.,.6,.3,.15])
p=np.load(H+'/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
w=np.exp(p['log_weight_D10']-p['log_weight_D10'].max());w/=w.sum()
z=np.load(R+'work/prior_T/v3a0b9a25_seismic-likelihood-by-row-2026-11-26.npz');expo=z['median_exposure_cape_leeuwin_dB']
NS=int(os.environ.get('NS','30000'));rows=np.sort(rng.choice(len(w),NS,p=w));rows=rows[np.isfinite(expo[rows])]
lat=p['latitude_deg'][rows].astype(float);lon=p['longitude_deg'][rows].astype(float);ex=expo[rows]
def gcd(a,b,c,d):
    a,c=np.radians(a),np.radians(c);return 6371*np.arccos(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(np.radians(b-d)),-1,1))
HY=(-34.892,114.153)
STA={'G.AIS':(-37.80,77.57),'II.COCO':(-12.19,96.83),'G.PAF':(-49.35,70.21),'AU.XMI':(-10.45,105.69),'II.DGAR':(-7.41,72.45)}
TID={'G.AIS':'G.AIS.00.BHZ','II.COCO':'II.COCO.10.BHZ','G.PAF':'G.PAF.00.BHZ','AU.XMI':'AU.XMI..BHZ','II.DGAR':'II.DGAR.10.BHZ'}
BASES={ # (transfer dB, scatter dB)
 'optimistic (earthquakes detected at both stations)':{'G.AIS':(-72.9,7.0),'II.COCO':(-71.4,7.3),'G.PAF':(-118.9,9.7),'AU.XMI':(-98.8,12.6),'II.DGAR':(-81.5,11.0)},
 '26 Nov sector fit':{'G.AIS':(-89.8,7.0),'II.COCO':(-88.2,13.4),'G.PAF':(-118.9,9.7),'AU.XMI':(-98.1,9.0),'II.DGAR':(-81.5,11.0)},
}
def curve(tid,FAP):
    """paired detection prob vs signal energy (dB re (1nm/s)^2 s, strongest 30 s) with real envelope; windows from control days (first 3 h)."""
    wins=[]
    for e,t0 in zip(ctrl[tid],ctrl_t0[tid]):
        m=wmask(tid,t0,len(e))
        for i in range(0,min(len(e),360)-WB,5):
            if not m[i:i+WB].any():wins.append(e[i:i+WB])
    wins=np.array(wins);base=wins.max(1);thr=np.quantile(base,1-FAP)
    Eg=np.arange(-10,121,2.0);out=[]
    for E in Eg:
        pos=rng.integers(0,WB-len(env),len(wins))
        add=np.zeros_like(wins)
        for k,fr in enumerate(env):add[np.arange(len(wins)),pos+k]=10**(E/10)*fr
        sig=10*np.log10(10**(wins/10)+add).max(1)
        out.append(float(((sig>thr)&(base<=thr)).mean()))
    return Eg,np.array(out),float(thr),len(wins)
res={}
for FAP in (0.01,0.002):
    for sta,tid in TID.items():
        if tid not in ctrl:print('missing',tid);continue
        Eg,pc,thr,nw=curve(tid,FAP);res[(sta,FAP)]=(Eg,pc,thr,nw)
out={}
for bn,B in BASES.items():
    for FAP in (0.01,0.002):
        pdet={};med={}
        CPL=rng.normal(0,float(os.environ.get('CPLSD','11.3')),len(ex))   # shared coupling scatter (95th percentile +18.6 dB, 26 Nov)
        for sta in STA:
            if (sta,FAP) not in res:continue
            la,lo=STA[sta];T,sg=B[sta];rs=gcd(lat,lon,la,lo);rh=gcd(lat,lon,*HY)
            E=ex+T+10*np.log10(rh/rs)-1.2+rng.normal(0,sg,len(ex))+float(os.environ.get('OFF','0'))+CPL
            Eg,pc,thr,nw=res[(sta,FAP)]
            pdet[sta]=np.interp(E,Eg,pc,left=0,right=pc[-1]);med[sta]=(float(np.median(E)),float(np.percentile(E,95)),float(Eg[np.argmax(pc>=0.5)]) if (pc>=0.5).any() else None)
        P=np.array([pdet[s] for s in pdet])
        anyp=1-np.prod(1-P,0)  # independent stations
        bs=[anyp[rng.integers(0,len(anyp),len(anyp))].mean() for _ in range(300)];ci=(float(np.percentile(bs,2.5)),float(np.percentile(bs,97.5)))
        out[f'{bn} | per-station FAP {FAP}']=dict(per_station={s:float(pdet[s].mean()) for s in pdet},network_any=float(anyp.mean()),network_any_ci95=ci,median_pred_energy={s:med[s] for s in med},n_rows=len(ex))
        print('MASK',MASK,bn,'FAP',FAP,'| per-station signal-caused P:',{s:round(float(pdet[s].mean()),4) for s in pdet},'| any-station: %.4f (95%% CI %.4f-%.4f)'%(anyp.mean(),ci[0],ci[1]))
        for s in med:print('   ',s,'median predicted 30 s energy %.1f dB, 95th pct %.1f dB, 50%% detection at %s dB -> margin at median %s dB'%(med[s][0],med[s][1],med[s][2],None if med[s][2] is None else round(med[s][0]-med[s][2],1)))
json.dump(out,open(R+f'work/T/inject_T_mask{MASK}_off{os.environ.get("OFF","0")}.json','w'),indent=1)
