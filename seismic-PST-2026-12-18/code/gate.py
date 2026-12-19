# Power gate for P and S (steps 1-2). Uses only control-day noise, Swissair, earthquake records; no 8 March record.
import numpy as np,pandas as pd,json,os,sys
from scipy.special import ndtr
R="/Volumes/Porsche 1TB Backup/MH370-seismic/";H=os.path.expanduser('~')
case=sys.argv[1]  # UB, C1, C1K
PAR={'UB':dict(n=1.0,Q=None,K=1.0),'C1':dict(n=1.5,Q=1000.,K=1.0),'C1K':dict(n=1.5,Q=1000.,K=0.1)}[case]
post=np.load(H+'/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
KE=post['kinetic_energy_j'].astype(np.float64);N=len(KE)
w10=np.exp(post['log_weight_D10']-post['log_weight_D10'].max());w10/=w10.sum()
w7=np.exp(post['log_weight_D7']-post['log_weight_D7'].max());w7/=w7.sum()
net=pd.read_csv(H+'/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv')
ns=np.load(R+'work/noise_summary.npz');stas=list(ns['stas']);ix=np.array([stas.index(s) if s in stas else -1 for s in net.station])
has=ix>=0;print('stations with noise',has.sum(),'of',len(net))
mu,sg,th=ns['mu'],ns['sg'],ns['theta']
sw=json.load(open(R+'work/swissair_source.json'));BANDS=['1-3','2-4','4-6','6-8','8-10','10-12'];fc=np.array([np.sqrt(a*b) for a,b in [(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]])
Asw={ph:np.array([np.sqrt(max(sw[b][ph+'_nms']**2-sw[b]['noise_nms']**2,0)) for b in BANDS]) for ph in 'PS'}
fs=net.fs.values;maxf=0.8*fs/2;bandok=(np.array([3,4,6,8,10,12])[None,:]<=maxf[:,None])&has[:,None]
grp=net.group.values;ug=np.unique(grp);gi=np.searchsorted(ug,grp)
out={}
for ph in 'PS':
    arr=np.load(R+'work/step1/out/arr_ak135_%s.npy'%ph,mmap_mode='r');dist=np.load(R+'work/step1/out/dist_deg.npy',mmap_mode='r')
    v=8.0 if ph=='P' else 4.5
    p2=np.zeros(N);p1=np.zeros(N);best=np.zeros(N,np.float32);nst=np.zeros(N,np.int16);snrmed=np.zeros(N,np.float32)
    snr_store=np.lib.format.open_memmap(R+f'work/gate/snr_{case}_{ph}.npy',mode='w+',dtype=np.float16,shape=(N,len(net)))
    for a in range(0,N,20000):
        b=min(a+20000,N);r=np.asarray(dist[a:b])*111.19;t=np.asarray(arr[a:b])+1169.0
        hr=np.clip((t//3600).astype(int),0,2)[:,:,None]*np.ones((1,1,6),int)
        sidx=np.maximum(ix,0)[None,:,None]*np.ones((b-a,1,6),int);bidx=np.arange(6)[None,None,:]*np.ones((b-a,len(net),1),int)
        m_=mu[sidx,bidx,hr];s_=sg[sidx,bidx,hr];t_=th[sidx,bidx,hr]
        sc=np.sqrt(KE[a:b]/2.74e9)[:,None,None]*PAR['K']
        rr=r[:,:,None]
        path=(173.4/rr)**PAR['n']
        if PAR['Q']:path=path*np.exp(-np.pi*fc[None,None,:]*(rr-173.4)/(PAR['Q']*v))
        A=Asw[ph][None,None,:]*sc*path
        ok=bandok[None,:,:]&np.isfinite(m_)
        th2=np.where(ok,t_,np.inf)
        def pdet(A):
            x=np.sqrt(np.maximum(th2**2-A**2,1e-6));return 1-ndtr((np.log(x)-m_)/s_)
        p=np.where(ok,np.maximum(pdet(A)-pdet(np.zeros_like(A)),0),0)
        ps=p.max(2)                                    # best band per station
        snr=np.where(ok,A/np.exp(m_),0);snr_store[a:b]=(20*np.log10(np.maximum(snr.max(2),1e-9))).astype(np.float16)
        mar=np.where(ok,A/th2,0).max(2)               # margin A/threshold
        best[a:b]=20*np.log10(np.maximum(mar.max(1),1e-12))
        nst[a:b]=(mar>0.3162).sum(1)
        pg=np.zeros((b-a,len(ug)))
        for gj in range(len(ug)):
            cols=np.where(gi==gj)[0];pg[:,gj]=ps[:,cols].max(1)
        pg=np.clip(pg,0,1-1e-9);P0=np.prod(1-pg,1);P1=P0*np.sum(pg/(1-pg),1)
        p1[a:b]=1-P0;p2[a:b]=np.maximum(1-P0-P1,0)
    snr_store.flush()
    res={}
    for nm,w in (('D10',w10),('D7',w7)):
        res[nm]={'P_ge2_groups':float((w*p2).sum()),'P_ge1_group':float((w*p1).sum()),'best_margin_dB_wmedian':float(np.interp(.5,np.cumsum(w[np.argsort(best)]),np.sort(best))),'best_margin_dB_wmax95':float(np.interp(.95,np.cumsum(w[np.argsort(best)]),np.sort(best))),'rows_with_P2_gt_0.05_wfrac':float(w[p2>0.05].sum())}
    out[ph]=res;np.savez(R+f'work/gate/rowresult_{case}_{ph}.npz',p_ge2=p2.astype(np.float32),p_ge1=p1.astype(np.float32),best_margin_dB=best,n_stations_above_minus10dB=nst)
    print(case,ph,json.dumps(res))
json.dump(out,open(R+f'work/gate/gate_{case}.json','w'),indent=1)
