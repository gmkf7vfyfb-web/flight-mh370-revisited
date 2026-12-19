import sys,os,numpy as np,json
sys.path.insert(0,'/Volumes/Porsche 1TB Backup/MH370-seismic/work')
from common import BANDS,sosfiltfilt,butter,read,read_inventory
from obspy import UTCDateTime as U
T0=U('2017-10-26T13:08:04');st=read('brbb.mseed').select(station='BRBB',component='Z');inv=read_inventory('resp.xml');st.merge(method=1,fill_value=0);tr=st[0];fs=80.;t=tr.stats.starttime
r=inv.get_response(tr.id,t);sw=json.load(open('/Volumes/Porsche 1TB Backup/MH370-seismic/work/swissair_source.json'))
rng=np.random.default_rng(8)
out={}
for b in BANDS:
    fc=np.sqrt(b[0]*b[1]);g=abs(r.get_evalresp_response_for_frequencies(np.array([fc]),output='VEL')[0])
    y=sosfiltfilt(butter(4,b,'bp',fs=fs,output='sos'),tr.data.astype(float)-tr.data.mean())/g*1e9
    def E(a,c):i=int((T0+a-t)*fs);j=int((T0+c-t)*fs);return float(np.sum(y[i:j]**2)/fs)   # nm^2/s^2 * s
    sig=E(-0.5,3.0)
    nz=np.array([E(a,a+3.5) for a in range(-420,-60,4)]);nzm=float(np.median(nz));nzmax=float(nz.max())
    A10=float(np.sqrt(max(sig-nzm,0)/10))                      # 10 s-equivalent RMS, noise-subtracted
    out[f'{b[0]}-{b[1]}']={'seismic_energy_window':sig,'noise_median':nzm,'noise_max':nzmax,'ratio_to_noise_max':sig/nzmax,'A10_nms':A10}
    print(b,'ground-borne window energy / max noise window: %.1f ; 10 s-equiv RMS %.2f nm/s'%(sig/nzmax,A10))
KE_lo,KE_hi=2e4,1e6;mass=9557-(1574-1276)
print('mass at impact',mass,'kg; KE range',KE_lo,KE_hi,'J')
res={}
for bn in ('4-6','6-8','8-10','10-12'):
    a=out[bn]
    if a['ratio_to_noise_max']<2:continue
    Asw=np.sqrt(max(sw[bn]['P_nms']**2-sw[bn]['noise_nms']**2,0));f=np.sqrt(np.prod([float(x) for x in bn.split('-')]))
    for n_ in (1.0,1.5,2.0):
        for Q in (None,1000.):
            ks=[]
            for _ in range(4000):
                KE=np.exp(rng.uniform(np.log(KE_lo),np.log(KE_hi)))
                A=a['A10_nms']*np.exp(rng.normal(0,0.25))      # 25 % amplitude uncertainty
                S_mi=A*3.0**n_/np.sqrt(KE)
                corr=np.exp(np.pi*f*(173.4-3.0)/(Q*8.0)) if Q else 1.0
                S_sw=Asw*173.4**n_*corr/np.sqrt(2.74e9)
                ks.append(S_mi/S_sw)
            ks=np.array(ks);res[f'{bn}_n{n_}_Q{Q}']={'median':float(np.median(ks)),'p05':float(np.quantile(ks,.05)),'p95':float(np.quantile(ks,.95))}
for k,v in res.items():print(k,{a:round(c,3) for a,c in v.items()})
json.dump({'bands':out,'K_mi8_over_swissair':res,'mass_kg':mass,'KE_range_J':[KE_lo,KE_hi]},open('mi8_coupling.json','w'),indent=1)
