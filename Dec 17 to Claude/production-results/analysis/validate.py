"""Verify the production run, the conditional weights and the ranking independently."""
from pathlib import Path
import hashlib,json,sys,tomllib
import numpy as np
import pandas as pd
from scipy.special import logsumexp
from summarise import root,weights,quantiles,weight_sum
codes=['D7','D8','D9','D10']
def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def main():
 cache=Path((root/'logs/terminal-work-path').read_text().strip());res=root/'paper/results';ds=root/'diagnostics'
 run_spec=json.loads((root/'run-spec.json').read_text());assert sha(root/'bin/mh370')==run_spec['engine_sha256'];records=[];modes=[];termrows=[];frames=[]
 optical=tomllib.loads((root/'config/h150420.toml').read_text())['hypotheses']['suomi-light']
 radar=tomllib.loads((root/'config/radar-new.toml').read_text())['hypotheses']['radar-fix']
 assert optical['uniform_height_ft']==[15000,42000] and optical['unix_s']==1394218537.341188
 for s in range(1,17):
  name=f'seed-{s:02d}';c=root/'core'/name;term=root/'terminal'/name
  cv=json.loads((c/'verified.json').read_text());tv=json.loads((term/'verified.json').read_text());core=json.loads((c/'run.json').read_text());ass=core['assumptions']['sampler']
  assert cv['seed']==tv['seed']==s and cv['particles']==3500000 and ass['seeds']==[s] and ass['particles_per_mode']==run_spec['particles_per_mode']
  assert [Path(k).name for k in core['config_paths']][-3:]==['radar-new.toml','h150420.toml',name+'.toml']
  actual={h['name']:h['parameters'] for h in core['hypotheses']}
  assert set(actual)=={'radar-fix','suomi-light'} and actual['suomi-light']==optical
  assert all(actual['radar-fix'][key]==values for key,values in radar.items())
  assert len(actual['radar-fix']['tracks'])==4
  assert core['final_columns'][0:3]==['weight','latitude_deg','longitude_deg'] and core['final_columns'][-1]=='satcom_chi2'
  diag=json.loads((cache/name/'air-diagnostics.json').read_text());assert diag['seed']==s and len(diag['modes'])==5
  for mode in diag['modes']:
   pix=next(e for e in mode['epochs'] if e['epoch']=='csl')
   modes.append(dict(seed=s,mode=mode['mode'],posterior_mode_weight=mode['posterior_probability'],final_distinct_origins=mode['distinct_origins'],pixel_distinct_parents=pix['distinct_parents'],pixel_distinct_origins=pix['distinct_origins'],pixel_ESS=pix['ess_after_update'],pixel_temper_steps=len(pix.get('temper_stage_ess',[])),pixel_log_evidence_increment=pix['log_evidence_increment']))
  scored=cache/name/'scored.npz';assert sha(scored)==tv['sha256']
  with np.load(scored) as raw:
   nn=len(raw['lat']);assert nn==tv['rows'] and all(len(raw[k])==nn for k in ['lon','ke','lw','t_imp','D_D7','D_D8','D_D9','D_D10'])
   expected=~raw['lostc']&np.isin(raw['fam'],[1,2,3])&(raw['o_reached']>=.5)&np.isfinite(raw['lat']+raw['lon'])
   with np.load(cache/'paper'/f'{name}-impact.npz') as z:
    assert np.array_equal(raw['lat'][expected],z['lat']) and np.array_equal(raw['lon'][expected],z['lon'])
    frames.append(pd.DataFrame({k:z[k] for k in ['lat','lon','ke','seed','D7','D8','D9','D10','finds','drift','drift_photo','miss','unsearched','inside_R99']}))
  records.append(dict(seed=s,flight_particles=cv['particles'],terminal_rows=nn,admitted_rows=int(expected.sum()),terminal_sha256=tv['sha256'],runtime_flight_s=cv['runtime_s']))
 pd.DataFrame(records).to_csv(res/'production-seed-verification.csv',index=False);pd.DataFrame(modes).to_csv(res/'pixel-ancestry-by-seed-and-mode.csv',index=False)
 d=pd.concat(frames,ignore_index=True);del frames
 validation=pd.read_csv(res/'independent-weight-check.csv')
 assert len(validation)==16*4*3 and np.allclose(validation.row_log_evidence,validation.histogram_log_evidence,rtol=0,atol=5e-5)
 table=pd.read_csv(res/'Table-1.csv');rank=pd.read_csv(ds/'production-search-ranks.csv');bl=np.load(ds/'production-search-blocks.npz')
 geo=np.load(root/'diagnostic-inputs/geo.npz');bx,by=bl['x'],bl['y'];cx=np.ix_((geo['y']>-45)&(geo['y']<-20),(geo['x']>84)&(geo['x']<108));eligible=geo['u'][cx]>=1-1e-9;area=geo['cell'][cx]
 col=np.rint((d.lon.to_numpy(dtype=float)-bx[0])/.025).astype(int);row=np.rint((d.lat.to_numpy(dtype=float)-by[0])/.025).astype(int);on=(col>=0)&(col<len(bx))&(row>=0)&(row<len(by))
 raw_scores=[];jack=[];draft_scores=[];planned=[]
 from plot_maps import assets
 from matplotlib.path import Path as Polygon
 old_cells=pd.read_csv(assets/'blocks/block-cells.csv').query('min_unsearched_pct==95 and scored_new_ground==True')
 poly=Polygon(np.load(assets/'blocks.npz')['poly']);in_plan=poly.contains_points(np.c_[d.lon.to_numpy(),d.lat.to_numpy()])
 baseline=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-Table-1.csv')
 for code in codes:
  base=d[code].to_numpy();si=d.seed.to_numpy();lat=-d.lat.to_numpy();order=np.argsort(lat);miss=d.miss.to_numpy();fresh=d.unsearched.to_numpy();inside=d.inside_R99.to_numpy()
  for case,factor in [('flight',0.),('finds_only',d.finds.to_numpy()),('drift',d.drift.to_numpy()),('post_search',d.drift.to_numpy()+np.log(miss)),('drift_photo',d.drift_photo.to_numpy())]:
   w=weights(base+factor)
   for dropped in range(17):
    v=w if not dropped else w*(si!=dropped);sv=v.sum();cdf=np.cumsum(v[order],dtype=float)/sv
    latq=np.interp(.5,cdf,lat[order]);jack.append(dict(D=code,stage=case,dropped_seed=dropped,median_S=float(latq)))
   if case in ['flight','finds_only','post_search']:continue
   vals=[np.sum(w*miss),np.sum(w*(miss-fresh)*inside),np.sum(w*fresh*inside),np.sum(w*miss*~inside)]
   ref=table[(table.stage==case)&(table.D==code)].iloc[0];refvals=ref[['Z_pct','PA_pct','PB_pct','PC_pct']].to_numpy(dtype=float)
   assert np.allclose(100*np.r_[vals[0],np.array(vals[1:])/vals[0]],refvals,rtol=0,atol=5e-7)
  if code not in ['D7','D10']:continue
  post=weights(base+d.drift.to_numpy()+np.log(miss));avail=eligible.copy()
  planned.append(dict(D=code,polygon_find_pct=94*post[in_plan].sum(),posterior_mass_in_planning_grid_pct=100*post[on].sum()))
  panel='a' if code=='D10' else 'b'
  for original,cells in old_cells[old_cells.panel==panel].groupby('rank'):
   cc=np.rint((cells.longitude.to_numpy()-bx[0])/.025).astype(int);rr=np.rint((cells.latitude.to_numpy()-by[0])/.025).astype(int)
   fixed=np.zeros(eligible.shape,bool);fixed[rr,cc]=True;assert fixed.sum()==len(cells)
   points=np.zeros(len(d),bool);points[on]=fixed[row[on],col[on]]
   draft_scores.append(dict(D=code,draft_rank=int(original),production_find_pct=94*post[points].sum()))
  for k in range(1,5):
   mask=bl[code+'_'+str(k)];roi=mask&avail
   points=np.zeros(len(d),bool);points[on]=roi[row[on],col[on]]
   direct=94*post[points].sum();rd=rank[(rank.D==code)&(rank.held_out_seed==0)&(rank['rank']==k)].iloc[0]
   assert abs(rd.train_find_pct-direct)<1e-6 and abs(area[roi].sum(dtype=float)-rd.new_km2)<.01
   posterior_by_seed=[94*post[points&(si==s)].sum()/post[si==s].sum() for s in range(1,17)]
   raw_scores.append(dict(D=code,rank=k,direct_find_pct=direct,pooled_rank_find_pct=rd.train_find_pct,new_km2=rd.new_km2,gross_km2=rd.gross_km2,min_fixed_block_seed_pct=min(posterior_by_seed),max_fixed_block_seed_pct=max(posterior_by_seed)))
   avail&=~mask
 pd.DataFrame(raw_scores).to_csv(res/'rank-independent-check.csv',index=False)
 fixed=pd.DataFrame(draft_scores);fixed['production_rank_among_draft']=fixed.groupby('D').production_find_pct.rank(method='min',ascending=False).astype(int)
 trial=pd.read_csv(root.parent/'Suomi-paper-figures/Suomi-original-block-ranks.csv').query('pixel==False').rename(columns={'success_pct':'omitted_pixel_trial_find_pct','new_rank_among_draft_blocks':'omitted_pixel_trial_rank'})
 fixed.merge(trial[['D','draft_rank','omitted_pixel_trial_find_pct','omitted_pixel_trial_rank']],on=['D','draft_rank'],validate='one_to_one').to_csv(res/'draft-search-blocks-rescored.csv',index=False)
 pd.DataFrame(planned).to_csv(res/'inferred-next-area.csv',index=False)
 pd.DataFrame(jack).to_csv(res/'leave-one-seed-out-medians.csv',index=False)
 for_pop=baseline[(baseline.family=='df')&(baseline.pixel==False)].set_index('D')
 combined=table.query("stage=='drift'").copy()
 for nm in ['Z_pct','PA_pct','PB_pct','PC_pct','treatment_weight_pct']:
  combined['matched_omitted_pixel_'+nm]=combined.D.map(for_pop[nm]);combined['difference_points_'+nm]=combined[nm]-combined['matched_omitted_pixel_'+nm]
  draft_key='draft_weight_pct' if nm=='treatment_weight_pct' else 'draft_'+nm
  combined['manuscript_'+nm]=combined.D.map(for_pop[draft_key]);combined['difference_from_manuscript_points_'+nm]=combined[nm]-combined['manuscript_'+nm]
 combined.to_csv(res/'Table-1-versus-four-seed-control.csv',index=False)
 counts=json.loads((res/'counts.json').read_text());assert counts['flight_particles']==56000000 and sum(r['terminal_rows'] for r in records)==counts['evaluated_impact_rows'] and counts['admitted_impact_rows']==len(d)
 from pyproj import Geod
 from scipy.spatial import Delaunay
 gridchecks=[]
 for designation,path in [('original',root.parent/'Lyne-35-Dec16/analysis-package/original-records/native-drift35-node-log-likelihoods.csv'),('expanded',root/'diagnostic-inputs/expanded-drift35.csv')]:
  node=pd.read_csv(path)[['node','lat','lon']].drop_duplicates()
  azimuth,_,metres=Geod(ellps='WGS84').inv(np.full(len(node),100.28),np.full(len(node),-33.),node.lon.to_numpy(),node.lat.to_numpy())
  xy=np.c_[metres*np.sin(np.deg2rad(azimuth)),metres*np.cos(np.deg2rad(azimuth))]
  index=int(np.argmin(metres));near=node.iloc[index]
  gridchecks.append(dict(grid=designation,nodes=len(node),Lyne_inside_release_hull=bool(Delaunay(xy).find_simplex([0.,0.])>=0),nearest_node=int(near.node),nearest_lat=near.lat,nearest_lon=near.lon,distance_NM=metres[index]/1852))
 assert [k['nodes'] for k in gridchecks]==[140,196] and [k['Lyne_inside_release_hull'] for k in gridchecks]==[False,True]
 pd.DataFrame(gridchecks).to_csv(res/'Lyne-grid-coverage.csv',index=False)
 from compare_islands import main as compare_islands
 compare_islands()
 from missing_epoch import analyse as audit_final_packet
 audit_final_packet(root,16,res)
 print('Verified all 16 seeds, 56 million input flight particles,',counts['evaluated_impact_rows'],'terminal rows, 192 weight comparisons, eight unsmoothed block probabilities and both conditional Table 1 calculations.',flush=True)
if __name__=='__main__':main()
