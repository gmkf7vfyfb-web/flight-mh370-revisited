# Gate v2: calibrated network rule (no false-alarm subtraction), coupling sweep, resampled D10 rows.
import numpy as np,pandas as pd,json,os,sys
from scipy.special import ndtr
R="/Volumes/Porsche 1TB Backup/MH370-seismic/";H=os.path.expanduser('~')
NS=int(os.environ.get('NS','20000'));rng=np.random.default_rng(370)
post=np.load(H+'/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
KE=post['kinetic_energy_j'].astype(np.float64);N=len(KE)
def wts(k):
    w=np.exp(post[k]-post[k].max());return w/w.sum()
net=pd.read_csv(H+'/Documents/MH370-analysis/direct-PS-2026-12-17/network.csv')
ns=np.load(R+'work/noise_summary2.npz');stas=list(ns['stas']);ix=np.array([stas.index(s) if s in stas else -1 for s in net.station])
has=ix>=0;QI=int(os.environ.get('QI','4'));QV=ns['qs'][QI]
if QV<=0.90:mu,sg=ns['muA'],ns['sgA']
else:mu,sg=ns['muB'],ns['sgB']
th=ns['thq'][...,QI]
sw=json.load(open(R+'work/swissair_source.json'));BANDS=['1-3','2-4','4-6','6-8','8-10','10-12']
fc=np.array([np.sqrt(a*b) for a,b in [(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]])
Asw={ph:np.array([np.sqrt(max(sw[b][ph+'_nms']**2-sw[b]['noise_nms']**2,0)) for b in BANDS]) for ph in 'PS'}
fs=net.fs.values;bandok=(np.array([3,4,6,8,10,12])[None,:]<=0.8*fs[:,None]/2)&has[:,None]
grp=net.group.values;ug=np.unique(grp);gi=np.searchsorted(ug,grp)
def pgfun(ps):   # ps (rows,stations) -> group detect prob assuming independence within group
    out=np.zeros((ps.shape[0],len(ug)))
    for j in range(len(ug)):
        c=np.where(gi==j)[0];out[:,j]=1-np.prod(1-ps[:,c],1)
    return out
def pb_tail(pg,k):  # P(count>=k) per row, Poisson-binomial via DP; k per row (array)
    n=pg.shape[1];dist=np.zeros((pg.shape[0],n+1));dist[:,0]=1
    for j in range(n):
        p=pg[:,j:j+1];dist[:,1:]=dist[:,1:]*(1-p)+dist[:,:-1]*p;dist[:,0]*=(1-p[:,0])
    cs=np.cumsum(dist[:,::-1],1)[:,::-1]   # cs[:,k]=P(count>=k)
    return cs
def run(ph,n_,Q,Kdb_list,rows,far=0.01,krule=None):
    arr=np.load(R+f'work/step1/out/arr_ak135_{ph}.npy',mmap_mode='r');dist=np.load(R+'work/step1/out/dist_deg.npy',mmap_mode='r')
    v=8.0 if ph=='P' else 4.5
    r=np.asarray(dist[rows])*111.19;t=np.asarray(arr[rows])+1169.0
    hr=np.clip((t//3600).astype(int),0,2)[:,:,None]*np.ones((1,1,6),int)
    sidx=np.maximum(ix,0)[None,:,None]*np.ones((len(rows),1,6),int);bidx=np.arange(6)[None,None,:]*np.ones((len(rows),len(net),1),int)
    m_=mu[sidx,bidx,hr];s_=sg[sidx,bidx,hr];t_=th[sidx,bidx,hr]
    ok=bandok[None,:,:]&np.isfinite(m_);th2=np.where(ok,t_,np.inf)
    rr=r[:,:,None];path=(173.4/rr)**n_
    if Q:path=path*np.exp(-np.pi*fc[None,None,:]*(rr-173.4)/(Q*v))
    A0=Asw[ph][None,None,:]*np.sqrt(KE[rows]/2.74e9)[:,None,None]*path
    def ps_of(A):
        x=np.sqrt(np.maximum(th2**2-A**2,1e-6));p=1-ndtr((np.log(x)-m_)/s_);return np.where(ok,p,0).max(2)
    pg0=pgfun(ps_of(np.zeros_like(A0)))
    cs0=pb_tail(pg0,None);kstar=(cs0<=far).argmax(1)   # smallest k with null tail <= far
    res={}
    for kj,kd in enumerate(Kdb_list):
        A=A0*(10**(np.asarray(kd)/20)[:,None,None] if np.ndim(kd) else 10**(kd/20));cs=pb_tail(pgfun(ps_of(A)),None)
        res[kj if np.ndim(kd) else kd]=cs[np.arange(len(rows)),kstar]
    return res,kstar,pg0.sum(1)
if __name__=='__main__':
    case=sys.argv[1];n_,Q={'UBpath':(1.0,None),'C1path':(1.5,1000.)}[case]
    w=wts('log_weight_D10');rows=np.sort(rng.choice(N,NS,p=w))
    Kd=[x*2.5 for x in range(-8,37)];out={}
    for ph in 'PS':
        res,k,nfa=run(ph,n_,Q,Kd,rows)
        out[ph]={'K_dB':Kd,'P_detect_D10':[float(res[kd].mean()) for kd in Kd],'kstar_median':float(np.median(k)),'null_expected_groups_median':float(np.median(nfa))}
        print(case,ph,'k* median',np.median(k),'null groups median %.2f'%np.median(nfa));print(' '.join('%d:%.3g'%(kd,res[kd].mean()) for kd in Kd))
    json.dump(out,open(R+f'work/gate/gate3_{case}_q{QV}.json','w'),indent=1)
    for ph in 'PS':
        pd_=np.array(out[ph]['P_detect_D10']);kd=np.array(out[ph]['K_dB']);j=np.argmax(pd_>=0.05) if (pd_>=0.05).any() else -1
        print('REQUIRED',case,'q',QV,ph,'K dB for 5%% detection:',kd[j] if j>=0 else '>max','; P(detect) at K=0 dB: %.4g'%pd_[list(kd).index(0.0)])
