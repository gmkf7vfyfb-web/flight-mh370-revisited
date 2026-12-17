"""Recompute the saved network ranks from Claude Science station and control tables."""
import csv
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import numpy as np
root = Path('/Users/pete/.claude-science/orgs/9db41e8b-db54-4736-82b9-d77e2a9ad222/artifacts/proj_9cc1a5a85f63/dd32bf93-d02d-4e03-970a-ef7e9037ddef/vdf833196_report-seismic-transfer-and-8march-test-2026-11-25.md').parents[1]
def read(pattern):
    path, = root.glob(pattern)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())
    with path.open() as f:
        return list(csv.DictReader(f))
stations=read('*/v09045b45_eight_march_2014_result_per_station.csv')
null=read('*/v1381cb85_network_false_alarm_null_pseudo_events.csv')
sites=[x for x in stations if x['is_site_representative']=='True']
print('Stations / representatives / control events',len(stations),len(sites),len(null))
for sample in (stations,sites):
    for q in (99,95):
        hits=[x for x in sample if float(x['statistic_dB'])>float(x[f'threshold_{q}pct_dB'])]
        print(len(sample),q,'percentile',len(hits),[x['network_station'] for x in hits])
p=np.array([float(x['p_value']) for x in sites])
for name,obs,sign in [('fisher_mean_statistic',(-2*np.log(p)).mean(),1),('min_p_value',p.min(),-1)]:
    control=np.array([float(x[name]) for x in null])
    print(name,obs,'empirical network p',(1+(sign*control>=sign*obs).sum())/(1+len(control)))
print('Lowest ten station p values with start of maximum 30 s cell in UTC')
for x in sorted(stations,key=lambda x:float(x['p_value']))[:10]:
    print(x['network_station'],datetime.fromtimestamp(float(x['t_max_s']),timezone.utc).time(),x['p_value'])
