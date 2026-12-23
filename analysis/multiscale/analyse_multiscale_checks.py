"""Addendum G follow-up checks (exploratory, requested in the 2 Dec integration memo). Run after analyse_multiscale.py.

1. Anchor: daily ranking statistic as in the paper (signed tau vs raw-series benchmark) and as in G (|tau| vs scale-matched benchmark).
2. Ranking uncertainty: joint bootstrap over whole years, the same resampled years for every arm of a site; benchmark recomputed
   from the same years. Signed and absolute tau, SM and VPD, raw series.
3. Support: years, segments and tendencies per site and scale.
4. Leave-one-year-out tau for the worlds whose sign changes with scale (GF-Guy S, FI-Hyy S for SM; US-MMS R, FI-Hyy R, FR-Pue R
   for VPD), and FI-Hyy S without 2015.
5. Factors per scale (from results_multiscale.csv): a, covariance ratio, T per step, T per day, Z = T/tau.
Usage: python analyse_multiscale_checks.py <data_dir> rho   then   python analyse_multiscale_checks.py <data_dir> loyo
"""
import numpy as np, pandas as pd, json, os, sys
from scipy.stats import spearmanr
import analyse_multiscale as M
from lkif import lkif_pooled

HERE = os.path.dirname(os.path.abspath(__file__))
SC = M.SCALES; NB = 300; COLS = ['base', 'SM', 'VPD', 'Rg', 'Ta']


def build_y(d, scale):
    """As M.build (raw), but the benchmark rows keep their year so that years can be resampled."""
    if scale == '1h':
        h = M.hourly(d); segs = []
        for day, g in h.groupby(h.index.normalize()):
            X = g[COLS].values
            if len(g) == 7 and np.isfinite(X).all():
                segs.append((day.year, X))
        b = h[['base', 'smclim', 'vpdclim']].dropna(); b['year'] = b.index.year
        return segs, b.reset_index(drop=True)
    dd = M.daily_midday(d); k = int(scale[:-1]); segs = []; bl = []
    for y, g in dd.groupby(dd.index.year):
        g = g.asfreq('D')
        if k == 1:
            agg = g.reset_index(drop=True)
        else:
            grp = np.arange(len(g)) // k; cnt = g['base'].groupby(grp).count()
            agg = g.groupby(grp).mean(); agg[cnt.values < 0.8 * k] = np.nan; agg = agg.iloc[:len(g) // k]
        b = agg[['base', 'smclim', 'vpdclim']].dropna().copy(); b['year'] = y; bl.append(b)
        X = agg[COLS].values; ok = np.isfinite(X).all(1); cut = list(np.where(~ok)[0]) + [len(X)]; st = 0
        for c in cut:
            if c - st >= 3:
                segs.append((y, X[st:c]))
            st = c + 1
    return segs, pd.concat(bl, ignore_index=True)


def tau_of(segs, years=None):
    if years is None:
        Xs = [s for _, s in segs]
    else:
        by = {}
        for y, s in segs:
            by.setdefault(y, []).append(s)
        Xs = [s for y in years for s in by.get(y, [])]
    T, tau = lkif_pooled(Xs)
    return tau[:, 0], T[:, 0]


def S_of(b, years=None):
    if years is not None:
        b = pd.concat([b[b.year == y] for y in years], ignore_index=True)
    return {'SM': (b.base - b.smclim).var() / b.base.var(), 'VPD': (b.base - b.vpdclim).var() / b.base.var()}


def main(mode):
    worlds = [(c, a) for c, S in M.SITES.items() for a in S['arms']]
    data = {}
    for c, a in worlds:
        d = M.load_world(c, a)
        data[(c, a)] = {sc: build_y(d, sc) for sc in SC}
        print('loaded', c, a, flush=True)
    out = {'support': {}, 'rho': {}, 'loyo': {}}
    # 3. support
    for c in M.SITES:
        a = M.SITES[c]['arms'][1]
        out['support'][c] = {sc: dict(years=len({y for y, _ in data[(c, a)][sc][0]}), segments=len(data[(c, a)][sc][0]),
                                      tendencies=int(sum(len(s) - 1 for _, s in data[(c, a)][sc][0]))) for sc in SC}
    if mode == 'loyo':
        return loyo(data, out)
    # 2. joint year bootstrap of the cross-world ranking
    rng = np.random.default_rng(5)
    for sc in SC:
        pt = {}
        for w in worlds:
            t, _ = tau_of(data[w][sc][0]); s = S_of(data[w][sc][1]); pt[w] = (t, s)
        res = {}
        for drv, j in [('SM', 1), ('VPD', 2)]:
            tv = np.array([pt[w][0][j] for w in worlds]); sv = np.array([pt[w][1][drv] for w in worlds])
            res[drv] = dict(abs=float(spearmanr(np.abs(tv), sv)[0]), signed=float(spearmanr(tv, sv)[0]))
        boots = {('SM', 'abs'): [], ('SM', 'signed'): [], ('VPD', 'abs'): [], ('VPD', 'signed'): []}
        for _ in range(NB):
            draw = {c: rng.choice(sorted({y for y, _ in data[(c, M.SITES[c]['arms'][0])][sc][0]}),
                                  len({y for y, _ in data[(c, M.SITES[c]['arms'][0])][sc][0]})) for c in M.SITES}
            tv = {}; sv = {}
            try:
                for w in worlds:
                    t, _ = tau_of(data[w][sc][0], draw[w[0]]); s = S_of(data[w][sc][1], draw[w[0]]); tv[w] = t; sv[w] = s
            except np.linalg.LinAlgError:
                continue
            for drv, j in [('SM', 1), ('VPD', 2)]:
                x = np.array([tv[w][j] for w in worlds]); y = np.array([sv[w][drv] for w in worlds])
                boots[(drv, 'abs')].append(spearmanr(np.abs(x), y)[0]); boots[(drv, 'signed')].append(spearmanr(x, y)[0])
        for (drv, kind), v in boots.items():
            res[drv][kind + '_ci'] = [float(q) for q in np.nanpercentile(v, [2.5, 97.5])]
        out['rho'][sc] = res
        print(sc, {k: (round(v['abs'], 2), [round(q, 2) for q in v['abs_ci']], round(v['signed'], 2)) for k, v in res.items()}, flush=True)
    json.dump(out, open(os.path.join(HERE, 'results_multiscale_checks_rho.json'), 'w'), indent=1)
    print('done rho')


def loyo(data, out):
    # 4. leave-one-year-out
    for (c, a, drv) in [('GF-Guy', 'S', 'SM'), ('FI-Hyy', 'S', 'SM'), ('US-MMS', 'R', 'VPD'), ('FI-Hyy', 'R', 'VPD'), ('FR-Pue', 'R', 'VPD')]:
        j = 1 if drv == 'SM' else 2; r = {}
        for sc in SC:
            segs = data[(c, a)][sc][0]; years = sorted({y for y, _ in segs}); vals = {}
            for y in years:
                vals[int(y)] = float(tau_of(segs, [yy for yy in years if yy != y])[0][j])
            r[sc] = dict(full=float(tau_of(segs)[0][j]), min=min(vals.values()), max=max(vals.values()),
                         n_neg=sum(v < 0 for v in vals.values()), n_pos=sum(v > 0 for v in vals.values()), by_year=vals)
        out['loyo'][f'{c}|{a}|{drv}'] = r
        print('LOYO', c, a, drv, {sc: (round(100 * r[sc]['full'], 1), round(100 * r[sc]['min'], 1), round(100 * r[sc]['max'], 1)) for sc in SC}, flush=True)
    json.dump(out, open(os.path.join(HERE, 'results_multiscale_checks_loyo.json'), 'w'), indent=1)
    # 5. factors table
    df = pd.read_csv(os.path.join(HERE, 'results_multiscale.csv'))
    df = df[df.kind == 'raw'].copy()
    df['T_per_step'] = df.T_per_day * df.scale.map(M.DT_DAYS)
    df['Z_per_day'] = df.T_per_day / df.tau
    df.to_csv(os.path.join(HERE, 'results_multiscale_factors.csv'), index=False)
    print('done')


if __name__ == '__main__':
    main(sys.argv[2])
