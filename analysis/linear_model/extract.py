"""Run: python analyse.py /path/to/extracted/out_s5 ; results beside script."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.io import loadmat
from scipy.linalg import lstsq
P=Path(sys.argv[1]); dest=Path(__file__).resolve().parent/"data"
tables=[]; qa=[]
for site in ['FI-Hyy','FR-Pue','GF-Guy']:
 for file in sorted(P.glob(site+'_R_base_*')):
  year=int(file.stem[-4:]); records={}; water=[]
  for arm in 'NRS':
   for mode in ['base','smclim','vpdclim']:
    d=loadmat(P/f'{site}_{arm}_{mode}_{year}.mat',simplify_cells=True)['out']
    t=np.array([d['day'],d['hour']])
    if not records: times=t.copy()
    assert np.array_equal(times,t)
    day=d['day'].astype(int); mid=(d['hour']>10)&(d['hour']<=14)
    def mean(v,mask):
     return pd.Series(v[mask]).groupby(day[mask]).mean()
    assert np.all(np.unique(day[mid],return_counts=True)[1]==8)
    assert np.isfinite(d['GPP'][mid]).all()
    records[f'{arm}_{mode}']=mean(d['GPP'],mid)
    if mode=='base' and arm!='N':
     c=d['cfg']['sm'];sm=c['theta_sat']*(d['psi_soil']/c['psi_sat_MPa'])**(-1/c['b'])
     assert np.isfinite(sm).all()
     water.append(sm);records[arm+'_stress']=mean(d['fpsi_canopy'],mid)
     if arm=='R':
      records['water']=mean(sm,mid);records['morning']=mean(sm,(d['hour']>6)&(d['hour']<=10))
   records[arm+'_D']=records[arm+'_base']-records[arm+'_smclim']
  qa.append([site,year,np.max(abs(water[0]-water[1])),np.mean(water[0]>=c['theta_sat']-1e-10)])
  frame=pd.DataFrame(records);frame['year']=year;frame['site']=site;frame.index.name='doy';tables.append(frame.reset_index())
data=pd.concat(tables,ignore_index=True); data.to_csv(dest/'daily.csv',index=False)
pd.DataFrame(qa,columns=['site','year','max_abs_R_S','fraction_at_upper_anchor']).to_csv(dest/'water_check.csv',index=False)
