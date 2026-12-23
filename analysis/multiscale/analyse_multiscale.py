"""Addendum G (exploratory, prereg_G_multiscale.md): LKIF verdicts for SM and VPD across time scales, 15 CanVeg worlds.

Usage: python analyse_multiscale.py <data_dir>      (data_dir holds met/, met_s5/, met_mms/, out/, out_mms/, out_s5/)
Writes results_multiscale.json, results_multiscale.csv and figG_multiscale.png next to this script.
"""
import numpy as np, pandas as pd, scipy.io as sio, json, os, sys, time
from scipy.stats import spearmanr
from lkif import lkif_pooled

DATA = sys.argv[1] if len(sys.argv) > 1 else '.'
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = ['Y', 'SM', 'VPD', 'Rg', 'Ta']
SCALES = ['1h', '1d', '3d', '7d', '15d', '30d']
DT_DAYS = {'1h': 1 / 24, '1d': 1, '3d': 3, '7d': 7, '15d': 15, '30d': 30}
NBOOT = 300

SITES = {
    'MY-LHP': dict(arms=['N', 'R', 'S'], years=range(2013, 2020), out=lambda a, v, y: f'out/{a}_{v}_{y}.mat',
                   met=lambda v, y: f'met/lhp_{v}_{y}.csv', dt=0.5),
    'GF-Guy': dict(arms=['N', 'R', 'S'], years=range(2017, 2023)),
    'US-MMS': dict(arms=['N', 'R', 'G'], years=range(2000, 2024), out=lambda a, v, y: f'out_mms/M{a}_{v}_{y}.mat',
                   met=lambda v, y: f'met_mms/mms_{v}_{y}.csv', dt=1.0),
    'FI-Hyy': dict(arms=['N', 'R', 'S'], years=range(2001, 2019)),
    'FR-Pue': dict(arms=['N', 'R', 'S'], years=range(2015, 2026)),
}
for s in ['GF-Guy', 'FR-Pue', 'FI-Hyy']:
    SITES[s].update(out=(lambda s: lambda a, v, y: f'out_s5/{s}_{a}_{v}_{y}.mat')(s),
                    met=(lambda s: lambda v, y: f'met_s5/{s}_{v}_{y}.csv')(s), dt=0.5)


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def load_world(code, arm):
    """Native-resolution frame: drivers from the base forcing, GPP from base / smclim / vpdclim runs."""
    S = SITES[code]; rows = []
    for y in S['years']:
        met = np.loadtxt(os.path.join(DATA, S['met']('base', y)), delimiter=',')
        start = pd.Timestamp(f'{y}-01-01') + pd.to_timedelta(met[:, 0] - 1, unit='D') + pd.to_timedelta(met[:, 1] - S['dt'], unit='h')
        d = pd.DataFrame({'Ta': met[:, 2], 'Rg': met[:, 3], 'VPD': es(met[:, 2]) - met[:, 4], 'SM': met[:, 11]}, index=pd.DatetimeIndex(start))
        for v in ['base', 'smclim', 'vpdclim']:
            g = np.asarray(sio.loadmat(os.path.join(DATA, S['out'](arm, v, y)), squeeze_me=True, struct_as_record=False)['out'].GPP, float)
            assert len(g) == len(d)
            d[v] = g
        rows.append(d)
    return pd.concat(rows)


def hourly(d):
    h = d.groupby(d.index.floor('h')).mean()
    return h[(h.index.hour >= 9) & (h.index.hour < 16)]


def daily_midday(d):
    hr = d.index.hour + d.index.minute / 60
    mid = d[(hr >= 10 - 1e-6) & (hr < 14 - 1e-6)]
    out = mid.groupby(mid.index.normalize())[['VPD', 'Rg', 'Ta', 'base', 'smclim', 'vpdclim']].mean()
    out['SM'] = d.groupby(d.index.normalize()).SM.mean()
    return out


def anomalies(df, key):
    return df - df.groupby(key).transform('mean')


def build(d, scale, kind):
    """Return list of (year, segment array [n x 5]) and aggregated GPP triple for the benchmark."""
    cols = ['base', 'SM', 'VPD', 'Rg', 'Ta']
    if scale == '1h':
        h = hourly(d)
        if kind == 'anom':
            h = anomalies(h, h.index.dayofyear.astype(str) + '_' + h.index.hour.astype(str))
        segs = []
        for day, g in h.groupby(h.index.normalize()):
            X = g[cols].values
            if len(g) == 7 and np.isfinite(X).all():
                segs.append((day.year, X))
        bench = h[['base', 'smclim', 'vpdclim']].dropna()
        return segs, bench
    dd = daily_midday(d)
    if kind == 'anom':
        dd = anomalies(dd, dd.index.dayofyear)
    k = int(scale[:-1]); segs = []; agg_all = []
    for y, g in dd.groupby(dd.index.year):
        g = g.asfreq('D')
        if k == 1:
            agg = g
        else:
            grp = np.arange(len(g)) // k
            cnt = g['base'].groupby(grp).count()
            agg = g.groupby(grp).mean()
            agg[cnt.values < 0.8 * k] = np.nan
            agg = agg.iloc[:len(g) // k]            # drop the incomplete last block
        agg_all.append(agg)
        X = agg[cols].values; ok = np.isfinite(X).all(1)
        cut = list(np.where(~ok)[0]) + [len(X)]; st = 0
        for c in cut:
            if c - st >= 3:
                segs.append((y, X[st:c]))
            st = c + 1
    bench = pd.concat(agg_all)[['base', 'smclim', 'vpdclim']].dropna()
    return segs, bench


def fit(segs):
    Xs = [s for _, s in segs]
    T, tau = lkif_pooled(Xs)
    Xc = np.concatenate([x[:-1] for x in Xs]); dX = np.concatenate([np.diff(x, axis=0) for x in Xs])
    Xc = Xc - Xc.mean(0); dX = dX - dX.mean(0)
    C = Xc.T @ Xc / (len(Xc) - 1); Cd = Xc.T @ dX / (len(Xc) - 1)
    A = np.linalg.solve(C, Cd).T
    return T, tau, A, C, len(Xc)


def year_boot(segs, rng):
    years = sorted({y for y, _ in segs}); by = {y: [s for yy, s in segs if yy == y] for y in years}
    taus, Ts = [], []
    for _ in range(NBOOT):
        pick = rng.choice(years, len(years), replace=True)
        Xs = [s for y in pick for s in by[y]]
        try:
            T, tau = lkif_pooled(Xs)
        except np.linalg.LinAlgError:
            continue
        taus.append(tau); Ts.append(T)
    return np.array(Ts), np.array(taus)


def main():
    t0 = time.time(); res = {}; rows = []
    outj = os.path.join(HERE, 'results_multiscale.json')
    for code, S in SITES.items():
        for arm in S['arms']:
            d = load_world(code, arm)
            for kind in ['raw', 'anom']:
                for scale in SCALES:
                    segs, bench = build(d, scale, kind)
                    T, tau, A, C, n = fit(segs)
                    Tb, taub = year_boot(segs, np.random.default_rng(11))
                    Sx = {'SM': float((bench.base - bench.smclim).var() / bench.base.var()),
                          'VPD': float((bench.base - bench.vpdclim).var() / bench.base.var())}
                    r = dict(n_tend=n, n_seg=len(segs))
                    for src in ['SM', 'VPD']:
                        j = NAMES.index(src)
                        lo, hi = np.percentile(taub[:, j, 0], [2.5, 97.5])
                        r[src] = dict(S=Sx[src], tau=float(tau[j, 0]), lo=float(lo), hi=float(hi), sig=bool(lo > 0 or hi < 0),
                                      T_per_day=float(T[j, 0] / DT_DAYS[scale]), a_per_day=float(A[0, j] / DT_DAYS[scale]),
                                      cratio=float(C[0, j] / C[0, 0]),
                                      phi_lag1=float(np.corrcoef(np.concatenate([s[:-1, j] for _, s in segs]),
                                                                 np.concatenate([s[1:, j] for _, s in segs]))[0, 1]))
                        rows.append(dict(site=code, arm=arm, kind=kind, scale=scale, driver=src, **{k: v for k, v in r[src].items()}, n_tend=n))
                    res[f'{code}|{arm}|{kind}|{scale}'] = r
                print(f'{code} {arm} {kind}: ' + '  '.join(f"{sc} SM {100 * res[f'{code}|{arm}|{kind}|{sc}']['SM']['tau']:.1f}/{100 * res[f'{code}|{arm}|{kind}|{sc}']['SM']['S']:.0f}"
                                                         f" VPD {100 * res[f'{code}|{arm}|{kind}|{sc}']['VPD']['tau']:.1f}/{100 * res[f'{code}|{arm}|{kind}|{sc}']['VPD']['S']:.0f}"
                                                         for sc in SCALES) + f'  [{time.time() - t0:.0f}s]', flush=True)
                json.dump(res, open(outj, 'w'), indent=1)
            pd.DataFrame(rows).to_csv(os.path.join(HERE, 'results_multiscale.csv'), index=False)
    score(pd.DataFrame(rows))


def score(df):
    out = {}
    for kind in ['raw', 'anom']:
        for drv in ['SM', 'VPD']:
            for sc in SCALES:
                g = df[(df.kind == kind) & (df.driver == drv) & (df.scale == sc)]
                rho = spearmanr(g.tau.abs(), g.S)[0]
                loso = [spearmanr(g[g.site != s].tau.abs(), g[g.site != s].S)[0] for s in g.site.unique()]
                out[f'rho|{kind}|{drv}|{sc}'] = dict(rho=float(rho), loso=[float(min(loso)), float(max(loso))])
    raw = df[df.kind == 'raw']
    sm = raw[raw.driver == 'SM']
    strong = sm[(sm.scale == '1d') & (sm.S > 0.2)][['site', 'arm']].values.tolist()
    def val(site, arm, sc, col, drv='SM'):
        return float(raw[(raw.site == site) & (raw.arm == arm) & (raw.scale == sc) & (raw.driver == drv)][col].iloc[0])
    g1 = {sc: out[f'rho|raw|SM|{sc}']['rho'] for sc in SCALES[:-1]}
    ratios = [val(s, a, '7d', 'tau') / val(s, a, '1h', 'tau') for s, a in strong]
    g3 = {}
    for s in ['US-MMS', 'FI-Hyy', 'FR-Pue']:
        absv = {sc: abs(val(s, 'R', sc, 'tau', 'VPD')) for sc in SCALES[:-1]}
        g3[s] = max(absv, key=absv.get)
    g4 = {sc: bool(raw[(raw.site == 'US-MMS') & (raw.arm == 'R') & (raw.scale == sc) & (raw.driver == 'VPD')].sig.iloc[0]) for sc in SCALES[1:-1]}
    rT, rtau = [], []
    for s, a in strong:
        T = np.array([abs(val(s, a, sc, 'T_per_day')) for sc in SCALES[:-1]]); t = np.array([abs(val(s, a, sc, 'tau')) for sc in SCALES[:-1]])
        rT.append(T.max() / max(T.min(), 1e-12)); rtau.append(t.max() / max(t.min(), 1e-12))
    out['scores'] = {
        'G1': dict(rho=g1, passed=bool(min(g1.values()) >= 0.8)),
        'G2': dict(strong=strong, ratios=ratios, median=float(np.median(ratios)), passed=bool(np.median(ratios) > 1.5)),
        'G3': dict(peak_scale=g3, passed=bool(sum(v == '1h' for v in g3.values()) >= 2)),
        'G4': dict(significant=g4, passed=bool(not any(g4.values()))),
        'G5': dict(median_maxmin_T=float(np.median(rT)), median_maxmin_tau=float(np.median(rtau)), passed=bool(np.median(rT) < np.median(rtau))),
    }
    json.dump(out, open(os.path.join(HERE, 'scores_G.json'), 'w'), indent=1)
    for k, v in out['scores'].items():
        print(k, 'PASS' if v['passed'] else 'FAIL', {kk: vv for kk, vv in v.items() if kk != 'passed'})
    for kind in ['raw', 'anom']:
        for drv in ['SM', 'VPD']:
            print(kind, drv, ' '.join(f"{sc}:{out[f'rho|{kind}|{drv}|{sc}']['rho']:.2f}" for sc in SCALES))


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'score':
        score(pd.read_csv(os.path.join(HERE, 'results_multiscale.csv')))
    else:
        main()
