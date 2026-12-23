"""Build hourly CanVeg met inputs for Morgan Monroe (US-MMS), growing season Jun 1 - Sep 30, 2000-2023.
Columns: DOY, hour(end of hour), Ta(C), Rg, eair(kPa), wind, CO2, P(kPa), u*, Tsoil(C, measured TS_F_MDS_1),
SWC(frac, 0.30 m probe), SWC again as root-zone column (single probe at this site).
u* gaps: u* = k*WS fitted on valid hours. Interventions as at Lambir (smclim: DOY climatology of SWC,
31-day smoothing; vpdclim: DOY x hour climatology of VPD, Ta held)."""
import sys, numpy as np, pandas as pd
src, outdir = sys.argv[1], sys.argv[2]
d = pd.read_csv(src)
d['t'] = pd.to_datetime(d.TIMESTAMP_START.astype(str), format='%Y%m%d%H%M')
d = d.set_index('t').loc['2000-01-01':'2023-12-31']
ok = d.USTAR.notna() & d.WS_F.notna()
k = (d.USTAR[ok]*d.WS_F[ok]).sum()/(d.WS_F[ok]**2).sum()
print(f'u*=k*WS k={k:.3f}, valid {ok.mean():.2f}, r={np.corrcoef(d.USTAR[ok], d.WS_F[ok])[0,1]:.2f}')
d['ust'] = d.USTAR.where(d.USTAR.notna(), k*d.WS_F)
d['co2'] = d.CO2_F_MDS.interpolate(limit=48).fillna(d.CO2_F_MDS.mean())
d['sm'] = d.SWC_F_MDS_1/100.0
d['vpd'] = d.VPD_F/10.0
d['tsoil'] = d.TS_F_MDS_1.interpolate(limit=48)
def es_kpa(T): return 0.6108*np.exp(17.27*T/(T+237.3))
doy = np.minimum(d.index.dayofyear.values, 365); hh = d.index.hour.values
def clim(x, by_hh=False):
    df = pd.DataFrame({'x': x.values, 'doy': doy, 'hh': hh})
    if by_hh:
        arr = df.groupby(['doy','hh']).x.mean().unstack().reindex(range(1,366)).values
        pad = np.concatenate([arr[-15:], arr, arr[:15]])
        sm = np.array([np.nanmean(pad[i:i+31], axis=0) for i in range(365)])
        return sm[df.doy.values-1, df.hh.values]
    tab = df.groupby('doy').x.mean().reindex(range(1,366)).values
    pad = np.concatenate([tab[-15:], tab, tab[:15]])
    sm = np.array([np.nanmean(pad[i:i+31]) for i in range(365)])
    return sm[df.doy.values-1]
c_sm, c_vpd = clim(d.sm), clim(d.vpd, True)
gs = (d.index.month >= 6) & (d.index.month <= 9)
for variant in ['base','smclim','vpdclim']:
    v = d.copy()
    if variant == 'smclim': v['sm'] = c_sm
    if variant == 'vpdclim': v['vpd'] = c_vpd
    eair = np.maximum(es_kpa(v.TA_F) - v.vpd, 0.05)
    out = pd.DataFrame({'doy': v.index.dayofyear, 'hour': v.index.hour + 1.0, 'ta': v.TA_F, 'rg': v.SW_IN_F, 'eair': eair,
                        'ws': v.WS_F, 'co2': v.co2, 'p': v.PA_F, 'ust': v.ust, 'tsoil': v.tsoil, 'sm1': v.sm, 'smr': v.sm})[gs]
    for y in range(2000, 2024):
        o = out.loc[str(y)]
        nbad = int(o.isna().any(axis=1).sum())
        o.ffill().bfill().to_csv(f'{outdir}/mms_{variant}_{y}.csv', header=False, index=False, float_format='%.5g')
        if variant == 'base' and nbad: print(y, 'rows with NaN filled:', nbad)
day = pd.DataFrame({'sm': d.sm, 'vpd': d.vpd, 'ta': d.TA_F, 'rg': d.SW_IN_F, 'p': d.P_F, 'gpp_obs': d.GPP_DT_VUT_REF,
                    'gpp_nt': d.GPP_NT_VUT_REF, 'le_obs': d.LE_F_MDS, 'h_obs': d.H_F_MDS, 'nee_qc': d.NEE_VUT_REF_QC,
                    'le_qc': d.LE_F_MDS_QC})[gs].resample('D').mean().dropna(how='all')
day['sm_clim'] = pd.Series(c_sm, index=d.index)[gs].resample('D').mean().dropna()
day.to_csv(f'{outdir}/mms_daily_obs.csv')
print('days', len(day), 'SWC range', round(day.sm.min(),3), round(day.sm.max(),3))
