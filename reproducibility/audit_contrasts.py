"""Within-site hydraulic contrasts (N->R, R->S/G) with a paired whole-year bootstrap, plus seed sensitivity.

Usage: python reproducibility/audit_contrasts.py [derived_dir] [out_dir] [n_seeds]
Each seed: 300 bootstrap replicates; ~45 s per seed for all five sites on one CPU core.
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_lib as L

DER = sys.argv[1] if len(sys.argv) > 1 else 'data/derived'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'reproducibility/audit_outputs/rerun'
NSEED = int(sys.argv[3]) if len(sys.argv) > 3 else 1
os.makedirs(OUT, exist_ok=True)


def stats(t, site):
    o = {}
    for a in L.ARMS[site]:
        yb = t[f'{a}_base']
        o[f'{a}_S'] = L.benchmark(yb, t[f'{a}_smclim'])
        o[f'{a}_tau'] = L.lkif(L.segments(t[['SM', 'VPD', 'Rg', 'Ta']].assign(Y=yb)))[1][0, 1]
    return o


rows = []
for s in L.SITES:
    t = L.load_midday(s, DER); a = L.ARMS[s]; pt = stats(t, s)
    for seed in range(2027, 2027 + NSEED):
        bt = L.year_bootstrap(t, lambda x: stats(x, s), seed=seed)
        for a1, a2 in [(a[0], a[1]), (a[1], a[2])]:
            r = dict(site=s, contrast=f'{a1}->{a2}', seed=seed)
            for q in ['S', 'tau']:
                dl = bt[f'{a2}_{q}'] - bt[f'{a1}_{q}']
                r[f'd{q}_pct'] = 100 * (pt[f'{a2}_{q}'] - pt[f'{a1}_{q}'])
                r[f'd{q}_lo'] = 100 * dl.quantile(.025); r[f'd{q}_hi'] = 100 * dl.quantile(.975)
            r['tau_interval_excludes_zero'] = bool(r['dtau_lo'] > 0 or r['dtau_hi'] < 0)
            rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(f'{OUT}/hydraulic_contrasts.csv', index=False)
print(R.round(2).to_string())
