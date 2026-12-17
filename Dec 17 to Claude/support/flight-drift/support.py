from photo import *
from scipy.spatial import Delaunay
nodes=pd.read_csv(tabfile).drop_duplicates('node')
h=Delaunay(nodes[['lon','lat']])
for fam in ['df','wp']:
 z=np.load(ROOT/f'Downloads/mh370-exchange/end-of-flight/final-2026-11-07/results/eof-final-handoff-{fam}.npz')
 lon=z['longitude_deg'].astype(float);lat=z['latitude_deg'].astype(float);inside=h.find_simplex(np.c_[lon,lat])>=0; nearby=distance_to_hole(lat,lon)<=50
 for d in ['D7','D10']:
  for k in ['on','off']:
   a=np.load(f'{fam}-{d}-photo-{k}.npy');ix=a[:,0].astype(int);w=a[:,1];g=inside[ix];ho=nearby[ix]
   print(fam,d,k,'outside hull',w[~g].sum(),'in hull median',quant(-lat[ix][g],w[g]),'hole contributors',np.sum(ho&w.astype(bool)),'hole max frac',w[ho].max()/w[ho].sum() if w[ho].sum() else '-')
