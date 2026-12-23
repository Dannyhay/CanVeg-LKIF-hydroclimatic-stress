"""Build CanVeg met input files for Lambir Hills (MY-LHP), one per calendar year, plus intervention variants.
Columns (CanVeg forest format + 1): DOY, hour(end of half-hour), Ta(C), Rg(W/m2), eair(kPa), wind(m/s), CO2(ppm),
P(kPa), u*(m/s), Tsoil(C), SWC_0.1m(frac), SWC_rootzone(frac).
Gap handling (all documented): u* gaps from u* = k*WS fitted on valid half-hours; CO2 gaps linearly interpolated
then filled with the monthly mean; Tsoil (not measured) = 7-day running mean Ta - 1.5 K; SWC root zone =
thickness-weighted mean of probes at 0.1/0.3/0.6/1.0 m (weights 0.2/0.25/0.35/0.4 m).
Interventions:
  smclim : both SWC columns replaced by their day-of-year climatology (31-day circular smoothing), 2013-2019.
  vpdclim: VPD replaced by its day-of-year x half-hour climatology (31-day smoothing); eair recomputed from Ta.
"""
import sys, numpy as np, pandas as pd
src, outdir = sys.argv[1], sys.argv[2]
d = pd.read_csv(src)
d['t'] = pd.to_datetime(d.TIMESTAMP_START.astype(str), format='%Y%m%d%H%M')
d = d.set_index('t').loc['2013-01-01':'2019-12-31']
ok = d.USTAR.notna() & d.WS_F.notna()
k = (d.USTAR[ok]*d.WS_F[ok]).sum()/(d.WS_F[ok]**2).sum()
print(f'u*=k*WS fit k={k:.3f} (valid frac {ok.mean():.2f}), r={np.corrcoef(d.USTAR[ok], d.WS_F[ok])[0,1]:.2f}')
d['ust'] = d.USTAR.where(d.USTAR.notna(), k*d.WS_F)
d['co2'] = d.CO2_F_MDS.interpolate(limit=96)
d['co2'] = d.co2.fillna(d.co2.groupby(d.index.to_period('M')).transform('mean')).fillna(400.0)
d['tsoil'] = d.TA_F.rolling(48*7, min_periods=48, center=True).mean() - 1.5
w = np.array([0.2,0.25,0.35,0.4])
sw = d[['SWC_F_MDS_1','SWC_F_MDS_2','SWC_F_MDS_3','SWC_F_MDS_4']].values/100.0
d['sm1'] = sw[:,0]; d['smr'] = (sw*w).sum(1)/w.sum()
def es_kpa(T): return 0.6108*np.exp(17.27*T/(T+237.3))
d['vpd'] = d.VPD_F/10.0  # hPa -> kPa
doy = d.index.dayofyear.values; hh = (d.index.hour*2 + d.index.minute//30).values
# day-of-year climatologies (smoothed)
def doy_clim(x, by_hh=False):
    df = pd.DataFrame({'x':x.values,'doy':np.minimum(doy,365),'hh':hh})
    if by_hh:
        tab = df.groupby(['doy','hh']).x.mean().unstack()           # 365 x 48
        arr = tab.reindex(range(1,366)).values
        pad = np.concatenate([arr[-15:], arr, arr[:15]])
        sm = np.array([np.nanmean(pad[i:i+31],axis=0) for i in range(365)])
        return sm[df.doy.values-1, df.hh.values]
    tab = df.groupby('doy').x.mean().reindex(range(1,366)).values
    pad = np.concatenate([tab[-15:], tab, tab[:15]])
    sm = np.array([np.nanmean(pad[i:i+31]) for i in range(365)])
    return sm[df.doy.values-1]
clim = {'sm1': doy_clim(d.sm1), 'smr': doy_clim(d.smr), 'vpd': doy_clim(d.vpd, by_hh=True)}
hour_end = d.index.hour + d.index.minute/60 + 0.5
for variant in ['base','smclim','vpdclim']:
    v = d.copy()
    if variant == 'smclim': v['sm1'] = clim['sm1']; v['smr'] = clim['smr']
    if variant == 'vpdclim': v['vpd'] = clim['vpd']
    eair = np.maximum(es_kpa(v.TA_F) - v.vpd, 0.05)
    out = pd.DataFrame({'doy':v.index.dayofyear, 'hour':hour_end, 'ta':v.TA_F, 'rg':v.SW_IN_F, 'eair':eair,
                        'ws':v.WS_F, 'co2':v.co2, 'p':v.PA_F, 'ust':v.ust, 'tsoil':v.tsoil, 'sm1':v.sm1, 'smr':v.smr})
    for y in range(2013, 2020):
        o = out.loc[str(y)]
        if variant=='base' and y==2013: pass
        bad = o.isna().any(axis=1).sum()
        o = o.ffill().bfill()
        o.to_csv(f'{outdir}/lhp_{variant}_{y}.csv', header=False, index=False, float_format='%.5g')
        if variant=='base': print(y, len(o), 'rows filled for NaN:', bad)
# daily table of observed drivers & fluxes for later analysis
day = pd.DataFrame({'sm1':d.sm1,'smr':d.smr,'vpd':d.vpd,'ta':d.TA_F,'rg':d.SW_IN_F,'p':d.P_F,
                    'gpp_obs':d.GPP_DT_VUT_REF,'le_obs':d.LE_F_MDS,'h_obs':d.H_F_MDS,'nee_obs':d.NEE_VUT_REF,
                    'nee_qc':d.NEE_VUT_REF_QC, 'le_qc':d.LE_F_MDS_QC}).resample('D').mean()
day['smr_clim']=pd.Series(clim['smr'],index=d.index).resample('D').mean()
day.to_csv(f'{outdir}/lhp_daily_obs.csv')
print('smr range', np.nanmin(d.smr), np.nanmax(d.smr), 'smr 2013 coverage', d.loc['2013','smr'].notna().mean())
