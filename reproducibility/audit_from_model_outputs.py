"""Audit checks that need the archived CanVeg forcing and outputs (not the solver).

Usage: python reproducibility/audit_from_model_outputs.py <run_dir> [out_dir]
<run_dir> holds met/, met_mms/, met_s5/, out/, out_mms/, out_s5/ (extract the run archives listed in
data/LARGE_FILES.md into one folder). Runtime ~2-3 min, ~2 GB RAM.

1. Re-extracts the daily midday tables independently and compares them with data/derived/midday_<site>.csv.
2. Recomputes the multiscale (1 h ... 30 d) flows and scale-matched benchmarks and compares them with
   results/multiscale/results_multiscale.csv.
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_lib as L

RUN = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'reproducibility/audit_outputs/rerun'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(OUT, exist_ok=True)
COLS = ['base', 'SM', 'VPD', 'Rg', 'Ta']
SC = ['1h', '1d', '3d', '7d', '15d', '30d']


def windows(d, site, arm, scale, kind):
    d = d.rename(columns={f'{arm}_{v}': v for v in ['base', 'smclim', 'vpdclim']})
    if scale == '1h':
        h = d.resample('h').mean()
        h = h[(h.index.hour >= 9) & (h.index.hour <= 15)].dropna(how='all')
        if kind == 'anom':
            h = h - h.groupby([h.index.dayofyear, h.index.hour]).transform('mean')
        segs = [g[COLS].to_numpy() for _, g in h.groupby(h.index.normalize()) if len(g) == 7 and np.isfinite(g[COLS].to_numpy()).all()]
        return segs, h[['base', 'smclim', 'vpdclim']].dropna()
    st = d.index.hour + d.index.minute / 60
    mid = d[(st >= 10 - 1e-9) & (st < 14 - 1e-9)]
    dd = mid.groupby(mid.index.normalize())[['VPD', 'Rg', 'Ta', 'base', 'smclim', 'vpdclim']].mean()
    dd['SM'] = d.groupby(d.index.normalize()).SM.mean()
    if kind == 'anom':
        dd = dd - dd.groupby(dd.index.dayofyear).transform('mean')
    k = int(scale[:-1]); segs = []; agg_all = []
    for y, g in dd.groupby(dd.index.year):
        g = g.reindex(pd.date_range(g.index.min(), g.index.max(), freq='D'))
        if k > 1:
            nb = len(g) // k; g = g.iloc[:nb * k]; bi = np.repeat(np.arange(nb), k)
            cnt = g['base'].notna().groupby(bi).sum(); agg = g.groupby(bi).mean(); agg.loc[cnt.values < 0.8 * k] = np.nan
        else:
            agg = g
        agg_all.append(agg)
        X = agg[COLS].to_numpy(); ok = np.isfinite(X).all(1); run = []
        for i in range(len(X) + 1):
            if i < len(X) and ok[i]:
                run.append(i)
            else:
                if len(run) >= 3:
                    segs.append(X[run[0]:run[-1] + 1])
                run = []
    return segs, pd.concat(agg_all)[['base', 'smclim', 'vpdclim']].dropna()


cmp, rows = {}, []
for s in L.SITES:
    nat = L.native_frame(s, RUN)
    mine = L.midday_table(nat, s)
    mine.to_csv(f'{OUT}/audit_midday_{s}.csv', float_format='%.10g')
    ref = pd.read_csv(f'{ROOT}/data/derived/midday_{s}.csv', index_col=0, parse_dates=True)
    cols = [c for c in mine.columns if c in ref.columns]
    j = mine[cols].join(ref[cols], rsuffix='_ref', how='outer')
    cmp[s] = dict(n_mine=len(mine), n_ref=len(ref), max_abs_diff=max(float(np.nanmax(np.abs(j[c] - j[c + '_ref']))) for c in cols))
    for arm in L.ARMS[s]:
        for kind in ['raw', 'anom']:
            for sc in SC:
                segs, bench = windows(nat, s, arm, sc, kind)
                T, tau, A, C, Z = L.lkif(segs)
                for src, jj in [('SM', 1), ('VPD', 2)]:
                    held = 'smclim' if src == 'SM' else 'vpdclim'
                    rows.append(dict(site=s, arm=arm, kind=kind, scale=sc, driver=src, tau=tau[0, jj], a=A[0, jj],
                                     cratio=C[0, jj] / C[0, 0], n_tend=sum(len(x) - 1 for x in segs),
                                     S=float((bench.base - bench[held]).var() / bench.base.var())))
    print(s, cmp[s], flush=True)
M = pd.DataFrame(rows); M.to_csv(f'{OUT}/multiscale_flows.csv', index=False)
O = pd.read_csv(f'{ROOT}/results/multiscale/results_multiscale.csv')
jm = M.merge(O, on=['site', 'arm', 'kind', 'scale', 'driver'], suffixes=('', '_orig'))
print('multiscale rows', len(jm), 'max|dtau|', float((jm.tau - jm.tau_orig).abs().max()), 'n_tend mismatches', int((jm.n_tend != jm.n_tend_orig).sum()))
g = M[(M.kind == 'raw') & (M.driver == 'SM')]
print('|tau_SM| rank correlation by scale:', {sc: round(spearmanr(x.tau.abs(), x.S).correlation, 2) for sc, x in g.groupby('scale')})
