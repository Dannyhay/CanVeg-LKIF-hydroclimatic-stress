import os
"""Addendum E analysis (prereg_E_five_sites.md): five forests on a common midday basis.

Y   = midday GPP: mean over 10:00-14:00 local standard time.
SM  = daily mean root-zone SM.
VPD, Rg, Ta = midday means.

Truth: share = var(Y_base - Y_held) / var(Y_base), for SM and VPD interventions.
LKIF: 5 variables, pooled within seasons, raw and DOY anomalies, 30-day block bootstrap (500).
Persistence diagnostics: phi from drift, tau* = (T/phi)/Z, IAAFT driver surrogates (200), AR(1) prewhitening.
"""
import numpy as np, pandas as pd, scipy.io as sio, json, os, sys
from lkif import lkif_pooled
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
NAMES = ['Y', 'SM', 'VPD', 'Rg', 'Ta']
UP = os.environ.get('CANVEG_TOWER_DIR', 'data/raw/') + '/'

SITES = {
    'MY-LHP': dict(arms=['N', 'R', 'S'], years=range(2013, 2020), out=lambda a, v, y: f'out/{a}_{v}_{y}.mat',
                   met=lambda v, y: f'met/lhp_{v}_{y}.csv', dt=0.5),
    'US-MMS': dict(arms=['N', 'R', 'G'], years=range(2000, 2024), out=lambda a, v, y: f'out_mms/M{a}_{v}_{y}.mat',
                   met=lambda v, y: f'met_mms/mms_{v}_{y}.csv', dt=1.0),
    'GF-Guy': dict(arms=['N', 'R', 'S'], years=range(2017, 2023)),
    'FR-Pue': dict(arms=['N', 'R', 'S'], years=range(2015, 2026)),
    'FI-Hyy': dict(arms=['N', 'R', 'S'], years=range(2001, 2019)),
}
for s in ['GF-Guy', 'FR-Pue', 'FI-Hyy']:
    SITES[s].update(out=(lambda s: lambda a, v, y: f'out_s5/{s}_{a}_{v}_{y}.mat')(s),
                    met=(lambda s: lambda v, y: f'met_s5/{s}_{v}_{y}.csv')(s), dt=0.5)


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def stamp(met, y, dt):
    start = pd.Timestamp(f'{y}-01-01') + pd.to_timedelta(met[:, 0] - 1, unit='D') + pd.to_timedelta(met[:, 1] - dt, unit='h')
    return pd.DatetimeIndex(start)


def midday_mask(met, dt):
    return (met[:, 1] - dt >= 10 - 1e-6) & (met[:, 1] <= 14 + 1e-6)


def load_site(code):
    S = SITES[code]
    gpp = {}
    drv = None
    for v in ['base', 'smclim', 'vpdclim']:
        for a in S['arms']:
            parts = []
            for y in S['years']:
                met = np.loadtxt(S['met'](v, y), delimiter=',')
                o = sio.loadmat(S['out'](a, v, y), squeeze_me=True, struct_as_record=False)['out']
                g = np.asarray(o.GPP, float)
                assert len(g) == len(met), (code, a, v, y)
                idx = stamp(met, y, S['dt']); m = midday_mask(met, S['dt'])
                parts.append(pd.Series(g[m], index=idx[m]))
            s = pd.concat(parts)
            gpp[(a, v)] = s.groupby(s.index.normalize()).mean()
        if v == 'base':
            rows = []
            for y in S['years']:
                met = np.loadtxt(S['met'](v, y), delimiter=',')
                idx = stamp(met, y, S['dt']); m = midday_mask(met, S['dt'])
                d = pd.DataFrame({'Ta': met[:, 2], 'Rg': met[:, 3], 'VPD': es(met[:, 2]) - met[:, 4], 'SM': met[:, 11], 'mid': m}, index=idx)
                rows.append(d)
            d = pd.concat(rows)
            mid = d[d.mid].groupby(d[d.mid].index.normalize())[['VPD', 'Rg', 'Ta']].mean()
            mid['SM'] = d.groupby(d.index.normalize()).SM.mean()
            daily = d.groupby(d.index.normalize())[['VPD', 'Rg', 'Ta', 'SM']].mean()
            drv = {'midday': mid, 'daily': daily}
    return gpp, drv


def tower_midday(code, index):
    if code == 'MY-LHP':
        h = pd.read_csv(UP + 'lambir/MY-LHP_HH_subset.csv'); dt = 0.5
    elif code == 'US-MMS':
        h = pd.read_csv(UP + 'mms/US-MMS_HR_subset.csv'); dt = 1.0
    else:
        h = pd.read_csv(f'met_s5/{code}_hh_obs.csv.gz').rename(columns={'gpp_obs': 'GPP_DT_VUT_REF', 't': 'TIMESTAMP'}); dt = 0.5
    if 'TIMESTAMP_START' in h:
        h['t'] = pd.to_datetime(h.TIMESTAMP_START.astype(str), format='%Y%m%d%H%M')
    else:
        h['t'] = pd.to_datetime(h.iloc[:, 0])
    h = h.set_index('t')
    hr = h.index.hour + h.index.minute / 60
    m = (hr >= 10) & (hr + dt <= 14 + 1e-6)
    g = h.GPP_DT_VUT_REF[m]
    return g.groupby(g.index.normalize()).mean().reindex(index)


def segments(df, cols, minlen=30):
    """Season segments (one per year), split at NaNs so tendencies never cross a gap."""
    out = []
    for _, g in df.groupby(df.index.year):
        X = g[cols].values
        ok = np.isfinite(X).all(1); cut = list(np.where(~ok)[0]) + [len(X)]; st = 0
        for c in cut:
            if c - st > minlen: out.append(X[st:c])
            st = c + 1
    return out


def anomalies(df):
    return df - df.groupby(df.index.dayofyear).transform('mean')


def flows(Xs):
    T, tau = lkif_pooled(Xs)
    Xc = np.concatenate([x[:-1] for x in Xs]); dX = np.concatenate([np.diff(x, axis=0) for x in Xs])
    Xc = Xc - Xc.mean(0); dXc = dX - dX.mean(0)
    C = Xc.T @ Xc / (len(Xc) - 1); Cd = Xc.T @ dXc / (len(Xc) - 1)
    A = np.linalg.solve(C, Cd).T
    with np.errstate(divide='ignore', invalid='ignore'):
        Z = np.where(tau != 0, T / tau, np.nan)
    return T, tau, A, Z


def boot(Xs, nboot=500, block=30, seed=0):
    rng = np.random.default_rng(seed)
    cand = [(k, s) for k, X in enumerate(Xs) for s in range(0, len(X) - block + 1)]
    nb = int(np.ceil(sum(len(X) for X in Xs) / block))
    tb = np.array([lkif_pooled([Xs[cand[p][0]][cand[p][1]:cand[p][1] + block] for p in rng.integers(0, len(cand), nb)])[1]
                   for _ in range(nboot)])
    return np.percentile(tb, [2.5, 97.5], axis=0)


def iaaft(x, rng, n_iter=50):
    """Iterative amplitude-adjusted Fourier-transform surrogate of a 1-D series."""
    x = np.asarray(x, float); s = np.sort(x); amp = np.abs(np.fft.rfft(x - x.mean()))
    y = rng.permutation(x)
    for _ in range(n_iter):
        Y = np.fft.rfft(y - y.mean()); y = np.fft.irfft(amp * np.exp(1j * np.angle(Y)), n=len(x)) + x.mean()
        y = s[np.argsort(np.argsort(y))]
    return y


def surrogate_test(Xs, j, nsur=200, seed=1):
    rng = np.random.default_rng(seed)
    obs = lkif_pooled(Xs)[1][j, 0]
    null = []
    for _ in range(nsur):
        Xs2 = []
        for X in Xs:
            X2 = X.copy(); X2[:, j] = iaaft(X[:, j], rng); Xs2.append(X2)
        null.append(lkif_pooled(Xs2)[1][j, 0])
    lo, hi = np.percentile(null, [2.5, 97.5])
    return dict(tau=float(obs), null_lo=float(lo), null_hi=float(hi), sig=bool(obs < lo or obs > hi))


def prewhiten(Xs, j):
    """Replace driver j by its AR(1) innovations (phi pooled over segments); drop the first row of each segment."""
    num = sum((X[1:, j] - X[:, j].mean()) @ (X[:-1, j] - X[:, j].mean()) for X in Xs)
    den = sum((X[:-1, j] - X[:, j].mean()) @ (X[:-1, j] - X[:, j].mean()) for X in Xs)
    phi = num / den
    out = []
    for X in Xs:
        X2 = X[1:].copy(); X2[:, j] = X[1:, j] - phi * X[:-1, j]; out.append(X2)
    return out, float(phi)


def lag1(Xs, j):
    num = sum((X[1:, j] - X[:, j].mean()) @ (X[:-1, j] - X[:, j].mean()) for X in Xs)
    den = sum((X[:, j] - X[:, j].mean()) @ (X[:, j] - X[:, j].mean()) for X in Xs)
    return float(num / den)


def analyse(code, gpp, drv, quick=False):
    res = {}
    arms = SITES[code]['arms']
    cases = [(a, gpp[(a, 'base')]) for a in arms] + [('tower', tower_midday(code, drv.index))]
    for a, y in cases:
        df = drv.copy(); df['Y'] = y.reindex(df.index)
        r = {}
        if a != 'tower':
            yb = gpp[(a, 'base')]; idx = yb.index
            r['truth_SM'] = float(np.var(yb - gpp[(a, 'smclim')].reindex(idx)) / np.var(yb))
            r['truth_VPD'] = float(np.var(yb - gpp[(a, 'vpdclim')].reindex(idx)) / np.var(yb))
        for kind in ['raw', 'anom']:
            d2 = anomalies(df) if kind == 'anom' else df
            Xs = segments(d2, NAMES)
            T, tau, A, Z = flows(Xs)
            lo, hi = boot(Xs, nboot=100 if quick else 500)
            k = {}
            for src in ['SM', 'VPD', 'Rg', 'Ta']:
                j = NAMES.index(src)
                k[src] = dict(tau=float(tau[j, 0]), lo=float(lo[j, 0]), hi=float(hi[j, 0]), sig=bool(lo[j, 0] > 0 or hi[j, 0] < 0),
                              T=float(T[j, 0]), phi_drift=float(1 + A[j, j]), phi_lag1=lag1(Xs, j))
                k[src]['tau_star'] = float(T[j, 0] / k[src]['phi_drift'] / Z[0, 0]) if np.isfinite(Z[0, 0]) else np.nan
            j = NAMES.index('SM')
            k['Y->SM'] = dict(tau=float(tau[0, j]), sig=bool(lo[0, j] > 0 or hi[0, j] < 0))
            if kind == 'raw':
                for src in ['SM', 'VPD']:
                    jj = NAMES.index(src)
                    k[src]['surrogate'] = surrogate_test(Xs, jj, nsur=50 if quick else 200)
                    Xp, ph = prewhiten(Xs, jj)
                    Tp, taup = lkif_pooled(Xp)
                    k[src]['prewhite_tau'] = float(taup[jj, 0]); k[src]['prewhite_phi'] = ph
            r[kind] = k
        res[a] = r
        print(code, a, {kk: round(100 * vv, 2) for kk, vv in r.items() if kk.startswith('truth')},
              {s: (round(100 * r['raw'][s]['tau'], 2), r['raw'][s]['sig']) for s in ['SM', 'VPD']}, flush=True)
    return res


if __name__ == '__main__':
    codes = sys.argv[1:] or list(SITES)
    allres = json.load(open('results_5sites.json')) if os.path.exists('results_5sites.json') else {}
    for c in codes:
        gpp, drvs = load_site(c)
        pd.concat({f'{a}_{v}': s for (a, v), s in gpp.items()}, axis=1).join(drvs['midday']).join(drvs['daily'], rsuffix='_day').to_csv(f'midday_{c}.csv')
        for basis in ['midday', 'daily']:
            allres[f'{c}|{basis}'] = analyse(c, gpp, drvs[basis])
        json.dump(allres, open('results_5sites.json', 'w'), indent=1)
