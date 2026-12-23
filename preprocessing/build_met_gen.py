"""Half-hourly CanVeg met inputs for the addendum-E sites (GF-Guy, FR-Pue, FI-Hyy), FLUXNET2025 FLUXMET_HH.
Same column format and interventions as Lambir (build_met.py):
DOY, hour (end of half-hour), Ta, Rg, eair, wind, CO2, P, u*, Tsoil, SM surface, SM root zone.
- u* gaps: u* = k*WS fitted on valid half-hours.
- CO2 gaps: interpolated, then monthly mean.
- Tsoil: measured TS_F_MDS_1 where it exists for the whole period; otherwise a 7-day running mean of Ta minus 1.5 K (as at Lambir).
- Root-zone SM: depth-weighted mean of the probes listed per site (BIFVARINFO depths).
- Interventions:
  - smclim: day-of-year climatology of SM (31-day smoothing);
  - vpdclim: day-of-year x half-hour climatology of VPD (31-day smoothing), Ta held, eair recomputed.
"""
import sys, json, numpy as np, pandas as pd

SITES = {
    'GF-Guy': dict(years=range(2017, 2023), months=range(1, 13), swc={'SWC_F_MDS_1': 0.15, 'SWC_F_MDS_2': 0.35, 'SWC_F_MDS_3': 0.5},
                   tsoil='TS_F_MDS_1'),
    'FR-Pue': dict(years=range(2015, 2026), months=range(4, 11), swc={'SWC_F_MDS_2': 1, 'SWC_F_MDS_3': 1, 'SWC_F_MDS_4': 1},
                   tsoil=None),
    'FI-Hyy': dict(years=range(2001, 2019), months=range(5, 10), swc={'SWC_F_MDS_2': 1, 'SWC_F_MDS_3': 1, 'SWC_F_MDS_4': 1, 'SWC_F_MDS_5': 1},
                   tsoil='TS_F_MDS_1'),
}


def es_kpa(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def build(site, src, outdir):
    S = SITES[site]
    d = pd.read_csv(src)
    d['t'] = pd.to_datetime(d.TIMESTAMP_START.astype(str), format='%Y%m%d%H%M')
    d = d.set_index('t')
    d = d[(d.index.year >= min(S['years'])) & (d.index.year <= max(S['years']))]
    ok = d.USTAR.notna() & d.WS_F.notna()
    k = (d.USTAR[ok] * d.WS_F[ok]).sum() / (d.WS_F[ok] ** 2).sum()
    log = {'site': site, 'ustar_k': round(float(k), 3), 'ustar_valid': round(float(ok.mean()), 3)}
    d['ust'] = d.USTAR.where(d.USTAR.notna(), k * d.WS_F)
    d['co2'] = d.CO2_F_MDS.interpolate(limit=96)
    d['co2'] = d.co2.fillna(d.co2.groupby(d.index.to_period('M')).transform('mean')).fillna(400.0)
    if S['tsoil'] and d[S['tsoil']].notna().mean() > 0.95:
        d['tsoil'] = d[S['tsoil']].interpolate(limit=96)
    else:
        d['tsoil'] = d.TA_F.rolling(48 * 7, min_periods=48, center=True).mean() - 1.5
        log['tsoil'] = 'proxy (7-day Ta mean - 1.5 K)'
    w = pd.Series(S['swc'])
    sw = d[list(w.index)] / 100.0
    d['smr'] = (sw * w).sum(1, min_count=len(w)) / w.sum()
    d['smr'] = d.smr.interpolate(limit=96)
    d['sm1'] = d.smr
    d['vpd'] = d.VPD_F / 10.0
    doy = np.minimum(d.index.dayofyear.values, 365)
    hh = (d.index.hour * 2 + d.index.minute // 30).values

    def clim(x, by_hh=False):
        df = pd.DataFrame({'x': x.values, 'doy': doy, 'hh': hh})
        if by_hh:
            arr = df.groupby(['doy', 'hh']).x.mean().unstack().reindex(range(1, 366)).values
            pad = np.concatenate([arr[-15:], arr, arr[:15]])
            sm = np.array([np.nanmean(pad[i:i + 31], axis=0) for i in range(365)])
            return sm[df.doy.values - 1, df.hh.values]
        tab = df.groupby('doy').x.mean().reindex(range(1, 366)).values
        pad = np.concatenate([tab[-15:], tab, tab[:15]])
        sm = np.array([np.nanmean(pad[i:i + 31]) for i in range(365)])
        return sm[df.doy.values - 1]

    c_sm, c_vpd = clim(d.smr), clim(d.vpd, True)
    gs = d.index.month.isin(list(S['months']))
    hour_end = d.index.hour + d.index.minute / 60 + 0.5
    for variant in ['base', 'smclim', 'vpdclim']:
        v = d.copy()
        if variant == 'smclim':
            v['sm1'] = c_sm; v['smr'] = c_sm
        if variant == 'vpdclim':
            v['vpd'] = c_vpd
        eair = np.maximum(es_kpa(v.TA_F) - v.vpd, 0.05)
        out = pd.DataFrame({'doy': v.index.dayofyear, 'hour': hour_end, 'ta': v.TA_F, 'rg': v.SW_IN_F, 'eair': eair,
                            'ws': v.WS_F, 'co2': v.co2, 'p': v.PA_F, 'ust': v.ust, 'tsoil': v.tsoil, 'sm1': v.sm1, 'smr': v.smr})[gs]
        for y in S['years']:
            o = out.loc[str(y)]
            nbad = int(o.isna().any(axis=1).sum())
            o.ffill().bfill().to_csv(f'{outdir}/{site}_{variant}_{y}.csv', header=False, index=False, float_format='%.5g')
            if variant == 'base':
                log[f'nan_rows_{y}'] = nbad
    day = pd.DataFrame({'sm': d.smr, 'vpd': d.vpd, 'ta': d.TA_F, 'rg': d.SW_IN_F, 'p': d.P_F, 'gpp_obs': d.GPP_DT_VUT_REF,
                        'gpp_nt': d.GPP_NT_VUT_REF, 'le_obs': d.LE_F_MDS, 'h_obs': d.H_F_MDS})[gs]
    day.to_csv(f'{outdir}/{site}_hh_obs.csv.gz')
    # Campbell anchor statistics on root-zone SM (growing-season record)
    x = d.smr[gs].dropna()
    log['theta_s'] = round(float(x.quantile(0.995)), 4)
    log['theta_1'] = round(float(x.quantile(0.01)), 4)
    log['theta_median'] = round(float(x.median()), 4)
    json.dump(log, open(f'{outdir}/{site}_metlog.json', 'w'), indent=1)
    print(json.dumps(log))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
