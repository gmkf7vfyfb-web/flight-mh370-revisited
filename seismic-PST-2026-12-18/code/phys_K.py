# Test 2: physical coupling of a surface impact in deep water, relative to Swissair 111 (55 m of water). Amplitude factor K per row.
# Terms: (1) spherical spreading of the water-borne pressure pulse from the impact to the seabed: 55 m / H.
#        (2) seabed transmission relative to the shelf: wide factor 0.3 to 3 (impedance of sediment 3.3e6 vs basalt 13.5e6 kg/m2/s; not known for each row).
#        (3) water-column reverberation: band-averaged power gain 1/(1-Rb^2) for Rb=0.6 (1.56, +1.9 dB) when many resonances fall in a band (H=4 km: spacing 0.19 Hz);
#            single-resonance peak 1/(1-Rb) = 2.5 (+8 dB). Swissair (55 m) has no averaging: its factor spans 0.62 to 2.5; taken as 1.
import numpy as np,os,json
R="/Volumes/Porsche 1TB Backup/MH370-seismic/";H=os.path.expanduser('~')
post=np.load(H+'/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
w=np.exp(post['log_weight_D10']-post['log_weight_D10'].max());w/=w.sum()
depth=np.maximum(np.load(R+'work/step1/out/depth_m.npy'),55.0)
Kc=20*np.log10(55/depth)+10*np.log10(1.56)       # central, dB amplitude
lo=Kc+20*np.log10(0.3)-10*np.log10(1.56)          # low: weak seabed transmission, no reverb gain
hi=Kc+20*np.log10(3.0)+20*np.log10(2.5)-10*np.log10(1.56)   # ceiling: strong transmission and a resonance peak
def wq(x,q):o=np.argsort(x);return float(np.interp(q,np.cumsum(w[o]),x[o]))
out={k:{'dB_p05':wq(v,.05),'dB_median':wq(v,.5),'dB_p95':wq(v,.95)} for k,v in (('low',lo),('central',Kc),('ceiling',hi))}
print(json.dumps(out,indent=1));np.savez(R+'work/gate/K_phys.npz',central=Kc.astype(np.float32),low=lo.astype(np.float32),ceiling=hi.astype(np.float32))
json.dump(out,open(R+'work/gate/K_phys.json','w'),indent=1)
