"""Run the two archived drift models at the peak of the pooled D_BTO flight-only impact density."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,sys
import numpy as np
import pandas as pd
from plot_maps import root,assets,mm,export
def main(res,out):
 summary=pd.read_csv(res/'impact-summary.csv');row=summary.query("D=='D7' and stage=='flight'").iloc[0];lon=float(row.peak_lon);lat=float(row.peak_lat)
 field=np.load(res/'impact-maps.npz');geo=np.load(root/'diagnostic-inputs/geo.npz');j,i=np.unravel_index((field['D7_flight']/geo['cell']).argmax(),geo['cell'].shape)
 assert np.allclose([lon,lat],[field['x'][i],field['y'][j]],rtol=0,atol=1e-8)
 w=res/'figure-5-inputs';w.mkdir(exist_ok=True)
 spec=w/'release.toml';spec.write_text(f'releases = [[{lon}, {lat}, 1394237977.0]]\ntimes = [1425773977.0, 1457309977.0, 1488845977.0]\n')
 exe=next(f for f in (assets/'ocean-engine/target/release/deps').glob('mh370_hypotheses-*') if f.is_file() and f.suffix!='.d' and os.access(f,os.X_OK))
 dtype=np.dtype([(k,'u1') for k in ('release','env','cls','fate')]+[(k,'<f4') for k in ('day','bx','by','x0','y0','x1','y1','x2','y2')])
 mods=[];provenance=[]
 for model in ['globcurrent','glorys12']:
  cfg=(assets/'sources'/f'final-{model}-1.toml').read_text()
  for k,v in [('current_manifest',assets/'forcing'/f'{model}-full.series.json'),('wind10_manifest',assets/'forcing/era5-full.series.json'),('gshhg_path',Path.home()/'Downloads/mh370-ocean-data/gshhg/gshhs_f.b')]:
   cfg=re.sub('^'+k+' = .*$',k+' = "'+str(v)+'"',cfg,flags=re.M)
  cfg=cfg.replace('particles_per_class = 6250','particles_per_class = 313').replace('threads = 88','threads = 6');cfg=re.sub(r'^always_transport = .*$', '',cfg,flags=re.M)
  cp=w/(model+'.toml');cp.write_text(cfg);b=w/(model+'.bin')
  sig=hashlib.sha256(spec.read_bytes()+cp.read_bytes()+exe.read_bytes()).hexdigest();meta=w/(model+'.json')
  if not (meta.exists() and b.exists() and json.loads(meta.read_text()).get('input_sha256')==sig and hashlib.sha256(b.read_bytes()).hexdigest()==json.loads(meta.read_text())['output_sha256']):
   with (w/(model+'.log')).open('w') as f:
    subprocess.run([str(exe),'::snapshots','--ignored','--nocapture','--test-threads=1'],cwd=assets/'ocean-engine',stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'DRIFT_CONFIG':str(cp),'SNAP_SPEC':str(spec),'SNAP_OUT':str(b)},check=True)
   assert b.stat().st_size==32*4*313*dtype.itemsize
   meta.write_text(json.dumps(dict(input_sha256=sig,output_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),lon=lon,lat=lat,particles=32*4*313),indent=2))
  mods.append(np.fromfile(b,dtype=dtype));print('Verified drift simulation',model,lat,lon,flush=True)
 sys.path.insert(0,str(assets/'sources'));import drift_debris_spread_strip_nov21 as strip
 bins=(np.arange(-50,5.01,.5),np.arange(15,165.01,.5))
 def grid(_,rel,k,day):
  maps=[]
  for z in mods:
   on=np.isfinite(z['day'])&(z['day']<=day)
   def hist(la,lo):return np.histogram2d(la,lo,bins=bins)[0]/len(z)
   maps.append([hist(z['y'+str(k)],z['x'+str(k)]),hist(z['by'][on],z['bx'][on])])
  return np.mean(maps,axis=0)
 strip.grids_from=grid
 shore=strip.gshhg_polys(str(Path.home()/'Downloads/mh370-ocean-data/gshhg/gshhs_l.b'))
 finds=pd.read_csv(root.parent/'Lyne-35-Dec16/analysis-package/expanded/items35.csv');assert len(finds)==35
 f,stats,h=strip.fig_strip2(None,shore,0,[0,1,2],[365,730,1095],(lon,lat),finds=finds,dates=['2015-03-08','2016-03-07','2017-03-07'])
 for j,a in enumerate(f.axes[:3]):
  a.plot(100.28,-33,marker='D',ls='',ms=3.2,mfc='white',mec='black',mew=.6,zorder=9)
  if j==0:a.annotate('Lyne',(100.28,-33),xytext=(115,-43),ha='center',fontsize=6.5,zorder=10,bbox=dict(fc='white',ec='none',pad=.3,alpha=.95),arrowprops=dict(arrowstyle='-',lw=.55))
 f.set_figheight((h+3.6)*mm)
 for a in f.axes[:3]:
  loc=a.get_position();a.set_position([loc.x0,(loc.y0*h+3.6)/(h+3.6),loc.width,loc.height*h/(h+3.6)])
 f.legends[0].get_texts()[2].set_text('Release point (Suomi\nflight-only peak)')
 pd.DataFrame(stats,columns=['afloat_in_display_fraction','first_beached_in_display_fraction'],index=[1,2,3]).rename_axis('year').to_csv(res/'Figure-5-ocean-snapshots.csv')
 export(f,out,'Fig-05-Suomi-drift-release')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=root/'paper/results');p.add_argument('--output',type=Path,default=root/'paper/figures');a=p.parse_args();main(a.results,a.output)
