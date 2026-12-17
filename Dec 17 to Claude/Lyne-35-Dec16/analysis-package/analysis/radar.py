"""Check the new radar fixes against the archived Run J trajectories."""
import numpy as np
import pandas as pd
from pathlib import Path
from pyproj import Geod
from scipy.optimize import least_squares
from itertools import combinations

G=Geod(ellps='WGS84')
# Pixel centres manually read from Iannello Figure 1, 1024 x 789 published rendition.
# Local affine registration near the 18:09:37 return with the terminal return as a withheld control.
names=['MEKAR','VAMPI','TOSOK','BOSTI','TASEK','GIVAL','Pulau Perak']
pix=np.array([[235,319],[458,388],[338,428],[399,464],[602,581],[544,219],[735,493]],float)
geo=np.array([[6.5038889,96.4911111],[6.1822222,97.5855556],[6.0,97.0],[5.8239,97.313494],[5.258056,98.298889],[7.,98.],[5+41/60,98+56/60]])
def km(a,b):
    a,b=np.broadcast_arrays(a,b)
    return G.inv(a[...,1],a[...,0],b[...,1],b[...,0])[2]/1000
def fit(indices):
    p=pix[indices]
    m=np.linalg.lstsq(np.c_[p,np.ones(len(p))], geo[indices],rcond=None)[0]
    return lambda u: np.c_[np.atleast_2d(u),np.ones(len(np.atleast_2d(u)))]@m
def fix_kernel(d):
    # Spherical-distance bivariate mixture used by Run J, both terms in NM.
    return .9/25*np.exp(-.5*(d/5)**2)+.1/2500*np.exp(-.5*(d/50)**2)
def modeled_distance(a,b):
    a,b=np.broadcast_arrays(np.deg2rad(a),np.deg2rad(b))
    d=a-b
    return 2*3440.065*np.arcsin(np.minimum(1,np.sqrt(np.sin(d[...,0]/2)**2+np.cos(a[...,0])*np.cos(b[...,0])*np.sin(d[...,1]/2)**2)))
if __name__=='__main__':
    reg=fit(np.arange(len(pix))); new=reg([565,414])[0]
    print('18:09',new,'terminal',reg([202,304]),'terminal holdout NM',km(reg([202,304]),[6.572,96.324])/1.852)
    print('residual km',km(reg(pix),geo),'leaveout km', [float(km(fit(np.delete(np.arange(len(pix)),i))(pix[i]),geo[i])[0]) for i in range(len(pix))])
    print('location leaveout',np.stack([fit(np.delete(np.arange(len(pix)),i))([565,414])[0] for i in range(len(pix))]).ptp(0) if int(np.__version__.split('.')[0])<2 else np.ptp(np.stack([fit(np.delete(np.arange(len(pix)),i))([565,414])[0] for i in range(len(pix))]),axis=0))
    rows=[]
    for family in ['run-j-repro-radar','run-j-waypoints']:
        dirs=Path.home()/'Downloads/mh370-exchange/core/run-j'/family/'bto-bfo'
        for p in sorted(dirs.glob('seed-*')):
            r=np.load(p/'routes.npy').astype(float); t=np.load(p/'trace.npy',mmap_mode='r')
            xx=r[:,0]+468/600*(r[:,1]-r[:,0])
            last=t[:,0,:2].astype(float)+.3*(t[:,1,:2].astype(float)-t[:,0,:2])
            dn=modeled_distance(last,[6.572,96.324]); do=modeled_distance(last,[6.5779,96.341]); dh=modeled_distance(xx,new)
            arr={'seed':int(p.name[5:]),'route_row':np.arange(len(r)),'family':family,'miss_new1822_nm':dn,'miss_old1822_nm':do,'miss_180937_nm':dh,
                 'endpoint_ratio':fix_kernel(dn)/fix_kernel(do),'ratio_with_180937':fix_kernel(dn)/fix_kernel(do)*fix_kernel(dh)/fix_kernel(0.)}
            rows.append(pd.DataFrame(arr))
    pd.concat(rows).to_csv('radar_rows.csv.gz',index=False)
