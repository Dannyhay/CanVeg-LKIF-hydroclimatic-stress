"""Reproduce the analytical experiment and the available forest contrasts."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.signal import lfilter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
out=root/'results'
out.mkdir(exist_ok=True)
def paired(y,held):
    y,h=map(np.asarray,(y,held))
    if y.shape!=h.shape or not np.isfinite([y,h]).all() or np.var(y)==0:
        raise ValueError('Need aligned finite runs and variable baseline')
    d=y-h
    return d.mean(),d.var(),d.var()/y.var()
def flow(state,source,target,valid,dt=1.):
    """Columns are variables. valid is a length n-1 boolean mask of time edges."""
    v=np.asarray(state,float)
    if not np.isfinite(v).all() or dt<=0 or len(valid)!=len(v)-1: raise ValueError('check samples')
    x=v[:-1][valid]
    y=np.diff(v[:,target])[valid]/dt
    X=x-x.mean(0)
    a,_,rank,_=np.linalg.lstsq(X,y-y.mean(),rcond=None)
    if rank!=v.shape[1]: raise ValueError('singular design')
    c=X.T@X/len(X)
    ratio=c[:,target]/c[target,target]
    t=a*ratio
    z=sum(abs(t))+dt*np.var(y-X@a)/(2*c[target,target])
    return a[source],ratio[source],t[source],t[source]/z
def experiment(p,r,n=200000,seed=1430,b=-1.):
    # Reuse the same source and independent innovations for all correlations.
    if abs(p)>=1 or abs(r)>=1: raise ValueError('stationary nonsingular drivers required')
    e=np.random.default_rng(seed).standard_normal((3,n+1001))
    x,w=lfilter([np.sqrt(1-p*p)],[1,-p],e[:2],axis=1)[:,1000:]
    z=r*x+np.sqrt(1-r*r)*w
    held=2*z[:-1]+e[2,1001:]
    y=held+b*x[:-1]
    v=np.column_stack([x[1:],z[1:],y])
    mask=np.ones(n-1,bool)
    a,q,t,tau=flow(v,0,2,mask)
    _,_,back,_=flow(v,2,0,mask)
    mean,var,s=paired(y,held)
    V=b*b+5+4*b*r
    T=p*b*(b+2*r)/V
    Z=1+abs(T)+abs(2*p*(2+b*r)/V)+.5/V
    return dict(p=p,r=r,b=b,b_hat=a,cov_ratio=q,T=T,T_hat=t,tau=T/Z,tau_hat=tau,S=b*b/V,S_hat=s,
                mean_D=mean,var_D=var,reverse_hat=back)
def check():
    df=pd.DataFrame(experiment(p,r) for p in (0.,.3,.6,.9) for r in (0.,.25,.5,.75,.9))
    for k in ('S','T','tau'):
        err=abs(df[k]-df[k+'_hat']).max()
        print(k,'max abs error',err)
        assert err<.02
    assert abs(df.reverse_hat).max()<.01 and abs(df.b_hat+1).max()<.025
    assert abs(df.var_D-1).max()<.04
    assert paired([1,2,3],[0,1,2])==(1.,0.,0.)
    df.to_csv(out/'simulation.csv',index=False)
    return df
def forests():
    data=pd.read_csv(root/'data/daily.csv').sort_values(['site','year','doy'])
    assert not data.duplicated(['site','year','doy']).any()
    rows=[]
    for site,g in data.groupby('site'):
        valid=(np.diff(g.year)==0)&(np.diff(g.doy)==1)
        for arm in 'NRS':
            y=g[arm+'_base']
            for driver in ['sm','vpd']:
                mu,v,s=paired(y,g[arm+'_'+driver+'clim'])
                rows.append([site,arm,driver,len(g),mu,v,s])
            # Reduced two-variable diagnostic only, never the five-variable estimates.
            assert np.isfinite(flow(g[['water',arm+'_base']],0,1,valid)).all()
    f=pd.DataFrame(rows,columns='site arm driver days mean_D var_D S'.split())
    f.to_csv(out/'forest_contrasts.csv',index=False)
    print(f.pivot(index=['site','arm'],columns='driver',values='S').round(4))
def figure(df):
    g=pd.DataFrame(experiment(.6,0.,b=b) for b in -np.arange(.25,2.1,.25))
    assert np.allclose(g['T'],.6*g.S)
    assert abs(g.b_hat-g.b).max()<.025
    for k in ('S','T','tau'):
        assert abs(g[k]-g[k+'_hat']).max()<.02
    g.to_csv(out/'coupling.csv',index=False)
    allrows=pd.concat([g,df]).drop_duplicates(['p','r','b'])
    print('Distinct settings',len(allrows),'maximum flow error',abs(allrows['T']-allrows.T_hat).max())
    plt.rcParams.update({'pdf.fonttype':42,'font.size':9,'axes.spines.top':False,'axes.spines.right':False,
        'axes.edgecolor':'#78909a','text.color':'#193647','axes.labelcolor':'#193647','axes.titlecolor':'#193647'})
    blue,red='#086e77','#b54919'
    def curve(ax,x,y,xs,ys,color=blue,label=None):
        ax.plot(x,y,color=color,lw=2,label=label)
        ax.scatter(xs,ys,facecolor='white',edgecolor=color,lw=1.4,zorder=4,s=26)
    f,axs=plt.subplots(2,2,figsize=(7.1,5.55),layout='constrained')
    a,h,j,k=axs.flat
    for ax,title,xlabel in zip(axs.flat,['a   Varying response strength','b   Varying persistence','c   Varying driver correlation','d   Agreement across 27 settings'],
        ['Normalised response variance (%)','Persistence, p','Driver correlation, r','Analytical flow (nats per step)']):
        ax.set_title(title,loc='left',weight='bold',fontsize=10)
        ax.set(xlabel=xlabel,ylabel='Flow (nats per step)')
        ax.grid(axis='y',color='#e5ebee')
        ax.set_axisbelow(True)
    curve(a,[0,45],[0,.27],100*g.S_hat,g.T_hat)
    a.text(.06,.84,'$T=0.6 S_X$',transform=a.transAxes)
    for r,color in [(0,blue),(.25,red)]:
        u=df[df.r==r]
        curve(h,u.p,u['T'],u.p,u.T_hat,color,f'r = {r:g}')
    h.legend(frameon=False,fontsize=8)
    h.set_xticks([0,.3,.6,.9])
    r=np.linspace(0,.9,181)
    u=df[df.p==.6]
    j.axhline(0,color='.55',lw=.8)
    j.axvline(.5,color='.55',ls=':')
    curve(j,r,.6*(1-2*r)/(6-4*r),u.r,u.T_hat)
    j.annotate('$S_X=25\\%$',(.5,0),(.57,.059),arrowprops=dict(arrowstyle='->',color='.4'))
    j.set_xticks([0,.25,.5,.75,.9])
    k.plot([-.32,.3],[-.32,.3],ls='--',color='0.5')
    k.scatter(allrows['T'],allrows.T_hat,s=25,alpha=.72,color=blue)
    k.set_ylabel('Simulated flow (nats per step)')
    k.text(.07,.82,'1:1 line',transform=k.transAxes)
    for ext in ['pdf','png']: f.savefig(out/('benchmark.'+ext),dpi=240)
    plt.close(f)
    f,ax=plt.subplots(figsize=(8,3.18))
    f.subplots_adjust(left=.095,right=.47,bottom=.2,top=.72)
    f.text(.035,.87,'Using information flow to compare forest responses to soil moisture',fontsize=14,weight='bold')
    f.text(.035,.754,'Analytical model  |  Independent drivers',fontsize=10,weight='bold',color=blue)
    curve(ax,[0,45],[0,.27],100*g.S_hat,g.T_hat)
    ax.set(xlabel='Normalised response variance (%)',ylabel='Flow (nats per step)')
    ax.text(.05,.81,'$T=0.6 S_X$',transform=ax.transAxes)
    f.text(.535,.754,'CanVeg  |  5 forests, 15 configurations',fontsize=10,weight='bold',color=blue)
    f.text(.535,.585,'Daily soil-moisture flow ranked the variability\nof carbon uptake responses to soil water.',fontsize=10)
    f.text(.535,.425,'ρ = 0.85',fontsize=16,weight='bold',color=blue)
    f.text(.76,.425,'ρ = 0.95',fontsize=16,weight='bold',color=blue)
    f.text(.535,.35,'Raw series',fontsize=9)
    f.text(.76,.35,'Anomalies',fontsize=9)
    f.text(.535,.115,'Under identical weather, flow resolved four of\neight hydraulic contrasts, including both at\nPuéchabon.',fontsize=9.5)
    for ext in ['pdf','png']: f.savefig(out/('graphical_abstract.'+ext),dpi=240)
if __name__=='__main__':
    df=check()
    forests()
    figure(df)
