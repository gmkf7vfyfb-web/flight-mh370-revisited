"""Audit the optical event against the archived SNPP Collection 2 radiance and geolocation files."""
from pathlib import Path
import argparse,hashlib,json
from datetime import datetime,timedelta,timezone
import numpy as np,h5py
from pyproj import Geod
parser=argparse.ArgumentParser()
parser.add_argument('directory',type=Path)
args=parser.parse_args()
radiance=next(args.directory.glob('VNP02DNB.A2014066.1854*.nc'))
geometry=next(args.directory.glob('VNP03DNB.A2014066.1854*.nc'))
row,col=873,1310
g=Geod(ellps='WGS84')
utc=lambda x:(datetime(1993,1,1,tzinfo=timezone.utc)+timedelta(seconds=float(x)-8)).isoformat()
with h5py.File(geometry) as geo,h5py.File(radiance) as rad:
 sc=geo['scan_line_attributes']; loc=geo['geolocation_data']; obs=rad['observation_data/DNB_observations']
 lat,lon=[float(loc[k][row,col]) for k in ('latitude','longitude')]
 azi,zen=[float(loc[k][row,col])*float(loc[k].attrs['scale_factor'][0]) for k in ('sensor_azimuth','sensor_zenith')]
 points=[(float(loc['longitude'][i,j]),float(loc['latitude'][i,j])) for i,j in [(row,col+1),(row+1,col)]]
 spacing=[g.inv(lon,lat,*p)[2]/1000 for p in points]
 calc=g.fwd(lon,lat,azi,38000*.3048*np.tan(np.radians(zen)))
 pcb=g.inv(calc[0],calc[1],94.21238,5.35385)[2]/1000
 stamp={k:utc(sc[k][row//16]) for k in ('scan_start_time','ev_mid_time','scan_end_time')}
 d={'radiance_granule':radiance.name,'geolocation_granule':geometry.name,'sha256_geo':hashlib.sha256(geometry.read_bytes()).hexdigest(),'sha256_rad':hashlib.sha256(radiance.read_bytes()).hexdigest(),'zero_based_row':row,'zero_based_col':col,'latitude':lat,'longitude':lon,'clock_UTC':stamp,'sensor_zenith_deg':zen,'sensor_azimuth_deg':azi,'pixel_spacing_along_scan_km':spacing[0],'pixel_spacing_along_track_km':spacing[1],'peak_nW_cm2_sr':float(obs[row,col])*1e9,'adjacent_south_nW_cm2_sr':float(obs[row+1,col])*1e9,'FL380_peak_ray_lat':calc[1],'FL380_peak_ray_lon':calc[0],'published_to_peak_km':pcb}
 print(json.dumps(d,indent=2))
