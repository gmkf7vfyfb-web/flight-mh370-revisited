# Step 1a: predicted P/S first-arrival times (ak135, iasp91) per posterior row x station. No 8 March records used.
import numpy as np, pandas as pd, json, os, hashlib, sys
H=os.path.expanduser('~'); D=H+'/Documents/MH370-analysis/direct-PS-2026-12-17/'
post=np.load(H+'/Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-df.npz')
lat=post['latitude_deg'];lon=post['longitude_deg'];t0=post['impact_s_after_001929']
net=pd.read_csv(D+'network.csv');slat=net.lat.values;slon=net.lon.values
# water depth at rows (GEBCO 15", bilinear)
g=json.load(open(H+'/Downloads/mh370-ocean-data/gebco/grid/gebco_2026.json'))
el=np.memmap(H+'/Downloads/mh370-ocean-data/gebco/grid/gebco_2026_elevation.i16',dtype='<i2',mode='r',shape=(g['nlat'],g['nlon']))
fx=(lon-g['lon0'])/g['step_deg'];fy=(lat-g['lat0'])/g['step_deg']
ok=(fx>=0)&(fx<g['nlon']-1)&(fy>=0)&(fy<g['nlat']-1);print('rows inside GEBCO tile',ok.sum(),'of',len(lat))
ix=np.clip(fx.astype(int),0,g['nlon']-2);iy=np.clip(fy.astype(int),0,g['nlat']-2);wx=fx-ix;wy=fy-iy
z=(el[iy,ix]*(1-wx)*(1-wy)+el[iy,ix+1]*wx*(1-wy)+el[iy+1,ix]*(1-wx)*wy+el[iy+1,ix+1]*wx*wy).astype(float)
depth=np.where(ok,-z,np.nan);print('depth m: min %.0f med %.0f max %.0f; land/shallow(<0) rows %d'%(np.nanmin(depth),np.nanmedian(depth),np.nanmax(depth),(depth<0).sum()))
wt=np.clip(depth,0,None)/1500.0  # water transit s (1.5 km/s)
# geocentric angular distance (WGS84)
def gc(l):return np.arctan((1-0.00669437999014)*np.tan(np.radians(l)))
a1=gc(lat)[:,None];a2=gc(slat)[None,:]
dl=np.radians(lon[:,None]-slon[None,:])
c=np.sin(a1)*np.sin(a2)+np.cos(a1)*np.cos(a2)*np.cos(dl)
deg=np.degrees(np.arccos(np.clip(c,-1,1)))
out={}
for m in ['ak135','iasp91']:
    T=np.load(D+m+'.npy');out[m]=[np.interp(deg,T[:,0],T[:,k],left=np.nan,right=np.nan) for k in (1,2)]
n=len(lat);os.makedirs('out',exist_ok=True)
for m in out:
    for k,ph in enumerate('PS'):
        t=(t0[:,None]+wt[:,None]+out[m][k]).astype(np.float32)
        np.save(f'out/arr_{m}_{ph}.npy',t)
np.save('out/dist_deg.npy',deg.astype(np.float32));np.save('out/depth_m.npy',depth.astype(np.float32))
print('deg range',deg.min(),deg.max(),'NaN frac P',np.isnan(out['ak135'][0]).mean())
d=out['ak135'][0]-out['iasp91'][0];print('|ak135-iasp91| P median %.2f p95 %.2f s'%(np.nanmedian(np.abs(d)),np.nanpercentile(np.abs(d),95)))
