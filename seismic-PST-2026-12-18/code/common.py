import numpy as np, glob, os
from obspy import read, read_inventory
from scipy.signal import butter, sosfiltfilt
R="/Volumes/Porsche 1TB Backup/MH370-seismic/"
BANDS=[(1,3),(2,4),(4,6),(6,8),(8,10),(10,12)]
def load_inv():
    inv=None
    for f in glob.glob(R+'stationxml/*.xml'):
        i=read_inventory(f);inv=i if inv is None else inv+i
    return inv
def gain(inv,trid,t,f):
    """|H(f)| counts per (m/s) at frequencies f from StationXML response, None if unavailable"""
    try:
        r=inv.get_response(trid,t);h=r.get_evalresp_response_for_frequencies(np.asarray(f,float),output='VEL')
        return np.abs(h)
    except Exception:return None
def band_rms_blocks(tr,inv,blk=10.0):
    """per band: RMS velocity (nm/s) in blk-second blocks, response gain taken at band centre. returns dict band->array (NaN where gap)"""
    fs=tr.stats.sampling_rate;x=tr.data.astype(np.float64)
    if isinstance(tr.data,np.ma.MaskedArray):
        m=np.ma.getmaskarray(tr.data);x=np.where(m,0,tr.data.filled(0)).astype(np.float64)
    else: m=np.zeros(len(x),bool)
    out={}
    n=int(blk*fs);nb=len(x)//n
    for b in BANDS:
        if b[1]>0.8*fs/2: continue
        g=gain(inv,tr.id,tr.stats.starttime,[np.sqrt(b[0]*b[1])])
        if g is None or not np.isfinite(g[0]) or g[0]<=0: continue
        sos=butter(4,[b[0],b[1]],'bp',fs=fs,output='sos')
        y=sosfiltfilt(sos,x-np.mean(x))/g[0]*1e9
        v=(y[:nb*n].reshape(nb,n)**2).mean(1)**.5
        bad=m[:nb*n].reshape(nb,n).any(1);v[bad]=np.nan
        out[b]=v.astype(np.float32)
    return out

def safe_merge(st):
    for tr in st:
        tr.stats.sampling_rate=round(tr.stats.sampling_rate,2)
        if tr.data.dtype.kind!='f': tr.data=tr.data.astype(np.float32)
    try: st.merge(method=0,fill_value=None)
    except Exception:
        out=type(st)()
        for tid in sorted({t.id for t in st}):
            sub=st.select(id=tid)
            try: sub.merge(method=0,fill_value=None)
            except Exception: sub=type(st)([max(sub,key=lambda t:t.stats.npts)])
            out+=sub
        st=out
    return st

def robust_read(f):
    try: return read(f)
    except Exception:
        from obspy import Stream
        out=Stream();bad=[]
        for tid in sorted({t.id for t in read(f,headonly=True)}):
            n,s_,l,c=tid.split('.')
            try: out+=read(f,sourcename=f"{n}.{s_}.{l}.{c}")
            except Exception: bad.append(tid)
        print('skipped unreadable',bad)
        return out
