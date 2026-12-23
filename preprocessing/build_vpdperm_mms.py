import os
"""Addendum F: US-MMS VPD trajectories with altered day-to-day persistence (prereg_F_vpd_persistence.md)."""
import numpy as np, pandas as pd, json, os
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
YEARS = range(2000, 2024)
import sys
DESIGN = sys.argv[1] if len(sys.argv) > 1 else 'A'
TARGETS = {'p00': 0.0, 'p30': 0.3, 'p60': 0.6, 'p85': 0.85} if DESIGN == 'A' else {'p00': 0.0, 'p50': 0.5, 'p85': 0.85, 'p95': 0.95}
SEEDS = [1, 2, 3] if DESIGN == 'A' else [1, 2]
PFX = 'vp' if DESIGN == 'A' else 'vt'


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


base = {y: np.loadtxt(f'met_mms/mms_base_{y}.csv', delimiter=',') for y in YEARS}
vcl = {y: np.loadtxt(f'met_mms/mms_vpdclim_{y}.csv', delimiter=',') for y in YEARS}
rows = []
for y in YEARS:
    b, v = base[y], vcl[y]
    assert np.allclose(b[:, :2], v[:, :2]) and np.allclose(b[:, 2], v[:, 2])
    rows.append(pd.DataFrame({'year': y, 'doy': b[:, 0].astype(int), 'hour': b[:, 1].astype(int), 'ta': b[:, 2], 'rg': b[:, 3],
                              'vpd': es(b[:, 2]) - b[:, 4], 'vpdclim': es(v[:, 2]) - v[:, 4]}))
d = pd.concat(rows, ignore_index=True)
# day-of-year x hour climatologies of Ta and Rg (31-day smoothing), as used for VPD
for c in ['ta', 'rg']:
    tab = d.groupby(['doy', 'hour'])[c].mean().unstack()
    full = tab.reindex(range(1, 367)).interpolate(limit_direction='both')
    sm = full.rolling(31, center=True, min_periods=1).mean()
    d[c + '_clim'] = sm.values[d.doy.values - 1, [list(sm.columns).index(h) for h in d.hour]]
d['a'] = d.vpd - d.vpdclim
d['tap'] = d.ta - d.ta_clim
d['rgp'] = d.rg - d.rg_clim
d['fit'] = 0.0
coef = {}
for h, g in d.groupby('hour'):
    X = np.c_[np.ones(len(g)), g.tap, g.rgp]
    beta, *_ = np.linalg.lstsq(X, g.a.values, rcond=None)
    d.loc[g.index, 'fit'] = X @ beta
    coef[int(h)] = [float(x) for x in beta]
d['e'] = d.a - d.fit
mid = d.hour.between(11, 14)   # hour column = end of hour; 10-14 h window
log = {'regression_R2_midday': float(1 - d.e[mid].var() / d.a[mid].var())}
for name, phi in TARGETS.items():
    for seed in SEEDS:
        rng = np.random.default_rng(1000 * seed + int(100 * phi))
        nfloor = 0; ncap_tot = [0]
        for y in YEARS:
            g = d[d.year == y]
            days = np.sort(g.doy.unique())
            col = 'e' if DESIGN == 'A' else 'a'   # design B reorders the whole anomaly
            E = g.pivot(index='doy', columns='hour', values=col).reindex(days)
            emid = g[g.hour.between(11, 14)].groupby('doy')[col].mean().reindex(days).values
            n = len(days); z = np.zeros(n); z[0] = rng.standard_normal()
            for t in range(1, n):
                z[t] = phi * z[t - 1] + np.sqrt(1 - phi ** 2) * rng.standard_normal()
            order_src = np.argsort(emid)          # days sorted by residual
            order_dst = np.argsort(z)             # positions sorted by latent
            perm = np.empty(n, int); perm[order_dst] = order_src   # position k receives source day perm[k]
            Enew = E.values[perm]
            enew = pd.DataFrame(Enew, index=days, columns=E.columns).stack().reindex(pd.MultiIndex.from_arrays([g.doy, g.hour])).values
            vpd_new = g.vpdclim.values + (g.fit.values if DESIGN == 'A' else 0.0) + enew
            ncap = int((vpd_new < 0).sum()); vpd_new = np.maximum(vpd_new, 0.0)     # amendment F-b: no supersaturated forcing
            ea = es(g.ta.values) - vpd_new
            nfloor += int((ea < 0.05).sum()); ncap_tot[0] += ncap
            ea = np.maximum(ea, 0.05)
            m = base[y].copy(); m[:, 4] = ea
            np.savetxt(f'met_mms/mms_{PFX}{name}s{seed}_{y}.csv', m, delimiter=',', fmt='%.5g')
        log[f'{name}s{seed}_floored_hours'] = nfloor; log[f'{name}s{seed}_capped_negVPD_hours'] = ncap_tot[0]
json.dump({'log': log, 'coef': coef}, open(f'met_mms/vpdperm_log_{DESIGN}.json', 'w'), indent=1)
print(json.dumps(log, indent=1))
