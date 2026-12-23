"""Optional raw daily diagnostic for matched CanVeg outputs and independent forcing."""
from run import flow,paired,root,out
import pandas as pd
import numpy as np
from itertools import combinations
from scipy.stats import spearmanr
import sys
cols=['GPP','SM','VPD','Rg','Ta']
def fit(g):
    mask=(np.diff(g.year)==0)&(np.diff(g.doy)==1)
    if not mask.any():raise ValueError('No consecutive observations')
    v=g[cols].values
    res={}
    for j,k in [(1,'SM'),(2,'VPD')]:
        mu,var,s=paired(g.GPP,g[k+'_held'])
        a,q,t,tau=flow(v,j,0,mask)
        res.update({k+'_mean':mu,k+'_variance':var,k+'_S':s,k+'_a':a,k+'_q':q,k+'_T':t,k+'_tau':tau})
    res['reverse_tau']=flow(v,0,1,mask)[3]
    res['edges']=sum(mask)
    return res
def analyse(data):
    ids=['site','arm','year','doy']
    data=data.sort_values(ids)
    if data[ids].isna().any().any() or data.duplicated(ids).any():raise ValueError('Incomplete or duplicate keys')
    if not np.isfinite(data[cols+['SM_held','VPD_held']]).all().all():raise ValueError('Supply finite matched records')
    results=[];contrasts=[]
    for site,block in data.groupby('site'):
        arms=dict(list(block.groupby('arm')))
        ref=next(iter(arms.values()))[['year','doy']+cols[1:]].values
        for arm,g in arms.items():
            if not np.array_equal(ref,g[['year','doy']+cols[1:]].values):raise ValueError('Mismatched weather or dates across arms')
            results.append(dict(site=site,arm=arm,**fit(g)))
        for i,j in combinations(arms,2):
            u,v=fit(arms[i]),fit(arms[j])
            contrasts.append(dict(site=site,first=i,second=j,**{k:v[k]-u[k] for k in ('SM_S','SM_tau','VPD_S','VPD_tau')}))
    f=pd.DataFrame(results)
    return f,pd.DataFrame(contrasts)
if __name__=='__main__':
    if len(sys.argv)>1: data=pd.read_csv(sys.argv[1]);prefix='user'
    else:
        rng=np.random.default_rng(42)
        weather=pd.DataFrame(rng.normal(size=(300,4)),columns=cols[1:])
        weather['year']=2001; weather['doy']=np.arange(1,301);weather['site']='DEMO'
        data=pd.concat([weather.assign(arm=str(k),GPP=k*weather.SM-weather.VPD+weather.Rg,
           SM_held=weather.Rg-weather.VPD,VPD_held=k*weather.SM+weather.Rg) for k in (1,2)])
        # Independent shared residual avoids a singular design.
        e=np.tile(rng.normal(size=300),2)
        for key in ['GPP','SM_held','VPD_held']: data[key]+=e
        prefix='demo'
    f,c=analyse(data)
    if prefix=='demo':
        assert np.isclose(f.SM_variance.iloc[1]/f.SM_variance.iloc[0],4)
        assert len(c)==1 and (f.edges==299).all()
    f.to_csv(out/(prefix+'_diagnostics.csv'),index=False)
    c.to_csv(out/(prefix+'_contrasts.csv'),index=False)
    for k in ('SM','VPD'):
        if len(f)>2:print(k,'descriptive pooled signed rank',spearmanr(f[k+'_S'],f[k+'_tau']).statistic)
