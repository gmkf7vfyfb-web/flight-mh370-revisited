"""Recompute MH370 post-search HPD areas and actual-coverage hypotheses."""
from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates
from prior_inputs import read_cov, sample_grid, drift_scores, normalize, xyz, filehash

def probabilities(lat,lon):
    standard=sample_grid(phase,grid,lat,lon)
    low=sample_grid(poor,grid,lat,lon)
    bf,oi18,oi25=[sample_grid(*source,lat,lon)*factor for source,factor in zip(others,[1,.889,.7808])]
    untouched=(1-standard)*(1-bf)*(1-oi18)*(1-oi25)
    miss=(1-.95*standard+.25*low)*(1-.95*bf)*(1-.95*oi18)*(1-.95*oi25)
    return miss,untouched

def arc_frame(la,lo):
    dist,idx=tree.query(xyz(la,lo)/6371)
    side=np.sign(lo-np.interp(la,arc.lat,arc.lon))
    return s7[idx],side*2*6371/1.852*np.arcsin(np.clip(dist/2,0,1))

class GridMap:
    def __init__(self,la,lo,legacy):
        self.legacy=legacy
        self.db=np.arange(-200 if legacy else -600,202 if legacy else 902,2)
        self.sb=np.arange(-350 if legacy else -850,1551 if legacy else 2101,5)
        west,east,south,north=(84,108,-45,-20) if legacy else (78,116,-48,-19.995)
        step=.025
        self.gx=np.arange(west,east,step)+step/2
        self.gy=np.arange(south,north,step)+step/2
        X,Y=np.meshgrid(self.gx,self.gy)
        self.cell=np.broadcast_to((step*60*1.852)**2*np.cos(np.radians(self.gy))[:,None],X.shape)
        s,d=arc_frame(Y.ravel(),X.ravel())
        self.coords=np.array([(d-self.db[0])/2-.5,(s-self.sb[0])/5-.5])
        self.hist_shape=(len(self.db)-1,len(self.sb)-1)
        self.shape=X.shape
        s,d=arc_frame(la,lo)
        si,di=np.floor((s-self.sb[0])/5).astype(int),np.floor((d-self.db[0])/2).astype(int)
        self.keep=(si>=0)&(si<self.hist_shape[1])&(di>=0)&(di<self.hist_shape[0])
        self.index=di[self.keep]*self.hist_shape[1]+si[self.keep]
        self.ix=np.floor((lo-west)/step).astype(int)
        self.iy=np.floor((la-south)/step).astype(int)
        self.onmap=(self.ix>=0)&(self.ix<len(self.gx))&(self.iy>=0)&(self.iy<len(self.gy))
        # Spatial coverage area only. Campaign rates already include estimated OI swath fractions.
        self.unswept=np.zeros_like(X)
        for row in range(0,len(Y),125):
            sl=slice(row,row+125)
            self.unswept[sl]=probabilities(Y[sl].ravel(),X[sl].ravel())[1].reshape(Y[sl].shape)
    def interp(self,w,bw=1):
        hist=np.bincount(self.index,weights=w[self.keep],minlength=np.prod(self.hist_shape)).reshape(self.hist_shape)
        smooth=gaussian_filter(hist,(bw*1.5,bw*2.4))
        density=map_coordinates(smooth,self.coords,order=1,mode='constant',cval=0).reshape(self.shape)
        mass=density*self.cell
        return mass/mass.sum()
    def region(self,mass,q,density_order):
        key=mass/self.cell if density_order else mass
        order=np.argsort(key.ravel())[::-1]
        ix=np.searchsorted(np.cumsum(mass.ravel()[order]),q)
        return key>=key.ravel()[order[ix]]
    def membership(self,region):
        ok=self.onmap
        inside=np.zeros(len(ok),bool)
        inside[ok]=region[self.iy[ok],self.ix[ok]]
        return inside

