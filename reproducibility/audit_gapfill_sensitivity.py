"""Sensitivity of the SM ranking to years with mostly gap-filled soil moisture, with a random-exclusion null.

Excludes US-MMS 2018 and the nine FI-Hyy years whose study-window root-zone SWC is <50 % measured (QC = 0,
documentation/Dataset_Inventory.csv), then compares the resulting Spearman rho with the distribution obtained
by excluding the same number of randomly chosen years (1 US-MMS + 9 FI-Hyy) 1,000 times (seed 42).
Usage: python reproducibility/audit_gapfill_sensitivity.py [derived_dir] [out_dir] [n_draws]     (~2.5 min)
Audit result (23-24 Dec 2026): observed raw 0.704 / anomalies 0.893; random exclusion median 0.771 / 0.925,
95 % range 0.532-0.946 / 0.821-0.971; 30 % / 23 % of random draws at or below the observed value.
"""
import sys, os, json
import numpy as np
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_lib as L

DER = sys.argv[1] if len(sys.argv) > 1 else 'data/derived'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'reproducibility/audit_outputs/rerun'
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
os.makedirs(OUT, exist_ok=True)
LOWQC = {'US-MMS': [2018], 'FI-Hyy': [2001, 2002, 2003, 2004, 2012, 2013, 2016, 2017, 2018]}
FR = {}
for s in L.SITES:
    t = L.load_midday(s, DER)
    for a in L.ARMS[s]:
        FR[(s, a)] = (t[['SM', 'VPD', 'Rg', 'Ta']].assign(Y=t[f'{a}_base']), t[f'{a}_base'], t[f'{a}_smclim'])


def rho(drop):
    S, tr, ta = [], [], []
    for (s, a), (df, yb, yh) in FR.items():
        k = ~df.index.year.isin(drop.get(s, []))
        S.append(L.benchmark(yb[k], yh[k])); d = df[k]
        tr.append(L.lkif(L.segments(d))[1][0, 1]); ta.append(L.lkif(L.segments(L.anomalies(d)))[1][0, 1])
    return spearmanr(tr, S).correlation, spearmanr(ta, S).correlation


obs = rho(LOWQC)
rng = np.random.default_rng(42)
null = np.array([rho({'US-MMS': [int(rng.choice(range(2000, 2024)))], 'FI-Hyy': list(rng.choice(range(2001, 2019), 9, replace=False))})
                 for _ in range(N)])
res = {'observed_raw': obs[0], 'observed_anom': obs[1], 'n_draws': N}
for j, k in enumerate(['raw', 'anom']):
    res[f'null_{k}_median'] = float(np.median(null[:, j])); res[f'null_{k}_p2.5_p97.5'] = np.percentile(null[:, j], [2.5, 97.5]).tolist()
    res[f'share_null_{k}_le_observed'] = float((null[:, j] <= obs[j] + 1e-12).mean())
json.dump(res, open(f'{OUT}/gapfill_sensitivity.json', 'w'), indent=1, default=float)
print(json.dumps(res, indent=1, default=float))
