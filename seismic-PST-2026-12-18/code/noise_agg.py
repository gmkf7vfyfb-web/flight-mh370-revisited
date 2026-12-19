import pickle,glob,numpy as np,collections
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
BANDS=[(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]
acc=collections.defaultdict(list)
for f in sorted(glob.glob(R+'noise/*.pkl')):
    for tid,r in pickle.load(open(f,'rb')).items():
        sta='.'.join(tid.split('.')[:2])
        for b,v in r['b'].items():
            h=((r['t0']+10*np.arange(len(v)))//3600).astype(int)
            for hh in range(0,3):
                x=v[h==hh];x=x[np.isfinite(x)&(x>0)]
                if len(x):acc[(sta,b,hh)].append(x)
stas=sorted({k[0] for k in acc});idx={s:i for i,s in enumerate(stas)}
QS=[0.75,0.90,0.95,0.99,0.9967];S=len(stas);THQ=np.full((S,6,3,len(QS)),np.nan,np.float32);MUA=np.full((S,6,3),np.nan,np.float32);SGA=MUA.copy();MUB=MUA.copy();SGB=MUA.copy();mu=np.full((S,6,3),np.nan,np.float32);sg=mu.copy();th=mu.copy();q50=mu.copy();n=np.zeros((S,6,3),np.int32)
for (s,b,h),L in acc.items():
    x=np.concatenate(L);i=idx[s];j=BANDS.index(b)
    lq=np.log(np.quantile(x,[.5,.9,1-0.01/3]));sgt=max((lq[2]-lq[1])/(2.7133-1.2816),0.03);sg[i,j,h]=sgt;mu[i,j,h]=lq[2]-2.7133*sgt
    th[i,j,h]=np.quantile(x,1-0.01/3);THQ[i,j,h]=np.quantile(x,QS);l5=np.log(np.quantile(x,[.5,.9]));SGA[i,j,h]=max((l5[1]-l5[0])/1.2816,0.03);MUA[i,j,h]=l5[0];MUB[i,j,h]=mu[i,j,h];SGB[i,j,h]=sg[i,j,h];q50[i,j,h]=np.exp(lq[0]);n[i,j,h]=len(x)
np.savez(R+'work/noise_summary.npz',stas=np.array(stas),mu=mu,sg=sg,theta=th,q50=q50,n=n)
np.savez(R+'work/noise_summary2.npz',stas=np.array(stas),qs=np.array(QS),thq=THQ,muA=MUA,sgA=SGA,muB=MUB,sgB=SGB,q50=q50,n=n)
print(S,'stations; cells with data',int((n>0).sum()),'of',S*18);print('median block RMS (nm/s) by band, hour0:',np.nanmedian(q50[:,:,0],0).round(2))
