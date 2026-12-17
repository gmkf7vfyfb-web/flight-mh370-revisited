from pathlib import Path
# Reuse the planner's coordinate bins, cell areas, constraints and greedy optimiser verbatim.
root=Path(__file__).resolve().parent
s=(root/'planning.py').read_text();prefix=s[:s.index('rows=[];oldrows=')];exec(prefix)
def choose(h,elig):
 mass=integ(agg(h*elig));new_area=integ(agg(cell*elig));best=(-1,None)
 for nd in range(3,25):
  ns=max(1,round(2500/(1.852**2*2*nd*5)))
  full=rect(area,nd,ns);new=rect(new_area,nd,ns);v=np.where((full>2425)&(full<2575)&(new>=.95*full),rect(mass,nd,ns),-1.)
  loc=np.unravel_index(v.argmax(),v.shape)
  if v[loc]>best[0]:best=(v[loc],(*loc,nd,ns))
 i,j,nd,ns=best[1];return (d>=db[i])&(d<db[i+nd])&(s>=sb[j])&(s<sb[j+ns])
rows=[]
for code in ['D7','D10']:
 z=np.load(ROOT/('df-tempered-h150420-'+code+'-planning.npz'));w=z['w'];ix=np.rint((z['lon']-x[0])/.025).astype(int);iy=np.rint((z['lat']-y[0])/.025).astype(int);se=z['seed']; inside=(ix>=0)&(ix<len(x))&(iy>=0)&(iy<len(y));pts=iy[inside]*len(x)+ix[inside]
 for seed in range(11,15):
  def raster(smask):
   sw=w*smask;sw/=sw.sum();return np.bincount(pts,weights=sw[inside],minlength=X.size).reshape(ar)
  train=raster(se!=seed);test=raster(se==seed);avail=uns.copy()
  for rk in range(1,5):
   box=choose(train,avail);b=box&avail;rows.append([code,seed,rk,-np.average(Y[box],weights=cell[box]),np.average(X[box],weights=cell[box]),94*train[b].sum(),94*test[b].sum()]);avail&=~box
pd.DataFrame(rows,columns=['D','held_out_seed','rank_on_training','centre_S','centre_E','training_success_pct','held_out_success_pct']).to_csv(OUT/'Suomi-search-block-cross-validation.csv',index=False)
