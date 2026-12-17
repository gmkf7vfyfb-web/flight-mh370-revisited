"""Input readers and drift weighting shared with the November 27 original-contour comparison."""
from pathlib import Path
import hashlib
import struct
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

def filehash(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def read_cov(path):
    buf=path.read_bytes()
    assert buf[:8]==b'MH370COV'
    _, south, west, step, nr, nc, count=struct.unpack('<IdddIII',buf[8:48])
    rec=np.frombuffer(buf, dtype=[('value','u1'),('length','<u2')], count=count, offset=48)
    return np.repeat(rec['value'],rec['length']).reshape(nr,nc)/255., (south,west,step)

def sample_grid(arr, grid, lat, lon):
    south, west, step=grid
    x=(lon-west)/step-.5
    y=(lat-south)/step-.5
    ix=np.floor(x).astype(int)
    iy=np.floor(y).astype(int)
    fx=x-ix
    fy=y-iy
    v=np.zeros_like(lon)
    for dx,wx in ((0,1-fx),(1,fx)):
        for dy,wy in ((0,1-fy),(1,fy)):
            xx,yy=ix+dx,iy+dy
            ok=(xx>=0)&(xx<arr.shape[1])&(yy>=0)&(yy<arr.shape[0])
            v[ok]+=arr[yy[ok],xx[ok]]*wx[ok]*wy[ok]
    return v

def xyz(lat,lon):
    p,l=np.radians(lat),np.radians(lon)
    return 6371*np.column_stack((np.cos(p)*np.cos(l),np.cos(p)*np.sin(l),np.sin(p)))

def drift_scores(table,lat,lon):
    table=table[(table.tag=='d35')&(table.part=='full')]
    nodes=table[['node','lat','lon']].drop_duplicates().sort_values('node')
    assert len(nodes)==140
    dist,idx=cKDTree(xyz(nodes.lat,nodes.lon)).query(xyz(lat,lon),k=6)
    weights=np.maximum(dist,1)**(-2)
    weights/=weights.sum(axis=1,keepdims=True)
    results={'core':np.zeros_like(lat)}
    for key,case in [('finds','d35 finds only'),('drift','d35 populated Australia 1.0')]:
        logs=[]
        for ocean in ['globcurrent','glorys12']:
            vals=table[(table['case']==case)&(table.model==ocean)].set_index('node').loc[nodes.node,'ln_l'].to_numpy()
            logs.append(np.sum(weights*vals[idx],axis=1))
        results[key]=np.logaddexp(*logs)-np.log(2)
    return results

def normalize(logw):
    return (w:=np.exp(logw-np.max(logw[np.isfinite(logw)])))/w.sum()

