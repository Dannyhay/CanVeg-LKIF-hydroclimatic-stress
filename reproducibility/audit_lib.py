"""Independent re-implementation used in the December 2026 reproducibility audit.

Written from the manuscript equations (Eq. 2 benchmark, Eq. 3 LKIF), not by importing the original
analysis modules, so that agreement with the original code is a genuine cross-check.

Conventions, all taken from the manuscript Methods and checked against the original code:
- Midday window: model/forcing intervals that START at or after 10:00 and END at or before 14:00 local
  standard time (8 half-hours, or 4 hours at US-MMS). Daily SM is the 24-h mean.
- LKIF: OLS (with intercept) of the Euler-forward tendency X[t+1]-X[t] on X[t], pooled over segments
  (one growing season per year, split at missing values; segments must exceed 30 steps on the daily basis).
  T[j->i] = a_ij C_ij / C_ii, C = sample covariance (ddof=1) of the regressors X[t];
  Z_i = sum_k |T[k->i]| + dt * s2_i / (2 C_ii), s2_i = residual variance with n-d-1 degrees of freedom; dt = 1 step.
- Benchmark: S_X = Var(Y_base - Y_held) / Var(Y_base).
"""
import os
import numpy as np
import pandas as pd

VARS = ['Y', 'SM', 'VPD', 'Rg', 'Ta']
SITES = ['MY-LHP', 'US-MMS', 'GF-Guy', 'FR-Pue', 'FI-Hyy']
ARMS = {'MY-LHP': 'NRS', 'US-MMS': 'NRG', 'GF-Guy': 'NRS', 'FR-Pue': 'NRS', 'FI-Hyy': 'NRS'}
YEARS = {'MY-LHP': range(2013, 2020), 'US-MMS': range(2000, 2024), 'GF-Guy': range(2017, 2023),
         'FR-Pue': range(2015, 2026), 'FI-Hyy': range(2001, 2019)}
STEP_H = {'MY-LHP': 0.5, 'US-MMS': 1.0, 'GF-Guy': 0.5, 'FR-Pue': 0.5, 'FI-Hyy': 0.5}


def svp(T):
    """Saturation vapour pressure (kPa), Tetens form used by the forcing builders."""
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def paths(site, data_dir):
    """File layout of the archived CanVeg run directory (forcing + outputs)."""
    d = data_dir
    if site == 'MY-LHP':
        return (lambda v, y: f'{d}/met/lhp_{v}_{y}.csv'), (lambda a, v, y: f'{d}/out/{a}_{v}_{y}.mat')
    if site == 'US-MMS':
        return (lambda v, y: f'{d}/met_mms/mms_{v}_{y}.csv'), (lambda a, v, y: f'{d}/out_mms/M{a}_{v}_{y}.mat')
    return (lambda v, y: f'{d}/met_s5/{site}_{v}_{y}.csv'), (lambda a, v, y: f'{d}/out_s5/{site}_{a}_{v}_{y}.mat')


def native_frame(site, data_dir, arms=None, variants=('base', 'smclim', 'vpdclim')):
    """Native-resolution frame: drivers from the base forcing, VPD of the vpdclim forcing, GPP of each run."""
    import scipy.io as sio
    met, out = paths(site, data_dir)
    dt = STEP_H[site]
    rows = []
    for y in YEARS[site]:
        mb = np.loadtxt(met('base', y), delimiter=',')
        mv = np.loadtxt(met('vpdclim', y), delimiter=',')
        t = pd.Timestamp(f'{y}-01-01') + pd.to_timedelta(mb[:, 0] - 1, 'D') + pd.to_timedelta(mb[:, 1] - dt, 'h')
        d = pd.DataFrame({'Ta': mb[:, 2], 'Rg': mb[:, 3], 'VPD': svp(mb[:, 2]) - mb[:, 4],
                          'VPDc': svp(mv[:, 2]) - mv[:, 4], 'SM': mb[:, 11], 'end_h': mb[:, 1]}, index=pd.DatetimeIndex(t))
        for a in (arms or ARMS[site]):
            for v in variants:
                g = np.asarray(sio.loadmat(out(a, v, y), squeeze_me=True, struct_as_record=False)['out'].GPP, float)
                assert len(g) == len(mb), (site, a, v, y)
                d[f'{a}_{v}'] = g
        rows.append(d)
    return pd.concat(rows)


def midday_table(native, site):
    dt = STEP_H[site]
    start_h = native.end_h - dt
    m = native[(start_h >= 10 - 1e-9) & (native.end_h <= 14 + 1e-9)]
    gcols = [c for c in native.columns if '_' in c and c.split('_')[0] in 'NRSG' and c != 'end_h']
    out = m.groupby(m.index.normalize())[gcols + ['VPD', 'Rg', 'Ta', 'VPDc']].mean()
    out['SM'] = native.groupby(native.index.normalize()).SM.mean()
    return out


def segments(df, cols=VARS, minlen=30):
    out = []
    for _, g in df.groupby(df.index.year):
        X = g[cols].to_numpy(float)
        ok = np.isfinite(X).all(1)
        st = 0
        for c in list(np.where(~ok)[0]) + [len(X)]:
            if c - st > minlen:
                out.append(X[st:c])
            st = c + 1
    return out


def lkif(blocks, dt=1.0):
    """Returns T (T[i, j] = flow j -> i), tau, drift A (A[i, j] = a_ij), C, Z."""
    Xs = np.vstack([b[:-1] for b in blocks])
    dX = np.vstack([(b[1:] - b[:-1]) / dt for b in blocks])
    n, d = Xs.shape
    G = np.c_[np.ones(n), Xs]
    B, *_ = np.linalg.lstsq(G, dX, rcond=None)
    A = B[1:].T
    E = dX - G @ B
    s2 = (E ** 2).sum(0) / (n - d - 1)
    C = np.cov(Xs.T)
    T = A * C / np.diag(C)[:, None]
    Z = np.abs(T).sum(1) + dt * s2 / (2 * np.diag(C))
    return T, T / Z[:, None], A, C, Z


def block_bootstrap(blocks, nboot=500, L=30, seed=2026):
    """Moving-block bootstrap of tau with L-step blocks drawn within segments."""
    rng = np.random.default_rng(seed)
    cand = [(k, s) for k, b in enumerate(blocks) for s in range(len(b) - L + 1)]
    nb = int(np.ceil(sum(len(b) for b in blocks) / L))
    taus = [lkif([blocks[cand[p][0]][cand[p][1]:cand[p][1] + L] for p in rng.integers(0, len(cand), nb)])[1]
            for _ in range(nboot)]
    return np.percentile(np.array(taus), [2.5, 97.5], axis=0)


def year_bootstrap(df, fn, nboot=300, seed=2027):
    """Whole-year bootstrap; resampled years get unique pseudo-years so no tendency crosses a join."""
    yrs = sorted(set(df.index.year))
    rng = np.random.default_rng(seed)
    res = []
    for _ in range(nboot):
        pick = rng.choice(yrs, len(yrs), replace=True)
        parts = []
        for k, yv in enumerate(pick):
            p = df[df.index.year == yv].copy()
            p.index = p.index + pd.DateOffset(years=1904 + 4 * k + (yv % 4) - yv)
            parts.append(p)
        res.append(fn(pd.concat(parts)))
    return pd.DataFrame(res)


def anomalies(df):
    return df - df.groupby(df.index.dayofyear).transform('mean')


def benchmark(base, held):
    return float(np.var(base - held) / np.var(base))


def load_midday(site, derived_dir):
    return pd.read_csv(os.path.join(derived_dir, f'audit_midday_{site}.csv'), index_col=0, parse_dates=True)
