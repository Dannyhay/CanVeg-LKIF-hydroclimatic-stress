import os
"""Step 5 (exploratory): LKIF on hourly daylight data (09:00-16:00 LST), tendencies never cross days.
Compared with the daily midday fits. Arm R (and the strong arm) at all five sites. Truth on the same hourly basis."""
import numpy as np, pandas as pd, scipy.io as sio, json, os
import analyse_5sites as A
from lkif import lkif_pooled
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
NAMES = A.NAMES


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def load_hourly(code, arm):
    S = A.SITES[code]; rows = []
    for y in S['years']:
        met = np.loadtxt(S['met']('base', y), delimiter=','); idx = A.stamp(met, y, S['dt'])
        d = pd.DataFrame({'VPD': es(met[:, 2]) - met[:, 4], 'Rg': met[:, 3], 'Ta': met[:, 2], 'SM': met[:, 11]}, index=idx)
        for v in ['base', 'smclim', 'vpdclim']:
            d[f'Y_{v}'] = np.asarray(sio.loadmat(S['out'](arm, v, y), squeeze_me=True, struct_as_record=False)['out'].GPP, float)
        rows.append(d)
    d = pd.concat(rows)
    h = d.groupby(d.index.floor('h')).mean()            # hourly means (period starting at the hour)
    h = h[(h.index.hour >= 9) & (h.index.hour < 16)]   # 09:00-16:00, 7 hourly values per day
    return h


def day_segments(df, cols):
    return [g[cols].values for _, g in df.groupby(df.index.normalize()) if len(g) == 7 and np.isfinite(g[cols].values).all()]


def boot_days(segs, nboot=300, block=15, seed=3):
    rng = np.random.default_rng(seed); n = len(segs); out = []
    for _ in range(nboot):
        starts = rng.integers(0, n - block + 1, int(np.ceil(n / block)))
        pick = [segs[s + k] for s in starts for k in range(block)]
        out.append(lkif_pooled(pick)[1])
    return np.percentile(np.array(out), [2.5, 97.5], axis=0)


res = {}
for code, arms in [('MY-LHP', ['R', 'S']), ('GF-Guy', ['R', 'S']), ('US-MMS', ['R', 'G']), ('FI-Hyy', ['R', 'S']), ('FR-Pue', ['R', 'S'])]:
    for arm in arms:
        h = load_hourly(code, arm)
        key = h.index.dayofyear.astype(str) + '_' + h.index.hour.astype(str)
        r = {}
        for kind in ['raw', 'anom']:
            hh = h.copy()
            if kind == 'anom':
                for c in hh.columns:
                    hh[c] = hh[c] - hh.groupby(key)[c].transform('mean')
            hh['Y'] = hh.Y_base
            segs = day_segments(hh, NAMES)
            T, tau = lkif_pooled(segs); lo, hi = boot_days(segs)
            r[kind] = {src: dict(tau=float(tau[NAMES.index(src), 0]), sig=bool(lo[NAMES.index(src), 0] > 0 or hi[NAMES.index(src), 0] < 0)) for src in ['SM', 'VPD', 'Rg', 'Ta']}
            r[kind]['rev_SM'] = dict(tau=float(tau[0, 1]), sig=bool(lo[0, 1] > 0 or hi[0, 1] < 0))
            Dv = hh.Y_base - hh.Y_vpdclim; Ds = hh.Y_base - hh.Y_smclim
            r[kind]['S_VPD'] = float(Dv.var() / hh.Y_base.var()); r[kind]['S_SM'] = float(Ds.var() / hh.Y_base.var())
            r[kind]['n_days'] = len(segs)
        res[f'{code}|{arm}'] = r
        print(code, arm, {k: (round(100 * r[k]['S_VPD'], 1), round(100 * r[k]['VPD']['tau'], 2), r[k]['VPD']['sig'], round(100 * r[k]['S_SM'], 1), round(100 * r[k]['SM']['tau'], 2), r[k]['SM']['sig']) for k in ['raw', 'anom']}, flush=True)
        json.dump(res, open('results_hourly.json', 'w'), indent=1)
