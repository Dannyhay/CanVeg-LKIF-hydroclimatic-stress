"""Calibration score for addendum-E sites (same rule as MMS): arm N, one year, daytime half-hours (Rg>10),
tower GPP_DT and LE_F_MDS; score = NRMSE(GPP) + NRMSE(LE). Picks the best (vcmax, kball) per site."""
import glob, re, json, numpy as np, pandas as pd, scipy.io as sio, sys
YEAR = {'GF-Guy': 2017, 'FR-Pue': 2018, 'FI-Hyy': 2004}
best = json.load(open('met_s5/calibration.json')) if len(sys.argv) > 1 else {}
for site, y in YEAR.items():
    files = sorted(glob.glob(f'out_s5/{site}_cal_v*_base_{y}.mat'))
    if len(files) < 12: print(site, 'incomplete', len(files)); continue
    obs = pd.read_csv(f'met_s5/{site}_hh_obs.csv.gz', index_col=0, parse_dates=True)
    met = np.loadtxt(f'met_s5/{site}_base_{y}.csv', delimiter=',')
    ob = obs.loc[str(y)]
    assert len(ob) == len(met), (len(ob), len(met))
    day = met[:, 3] > 10
    rows = []
    for f in files:
        o = sio.loadmat(f, squeeze_me=True, struct_as_record=False)['out']
        v, k = re.search(r'cal_v(\d+)_k([\d.]+)_base', f).groups()
        g, le = np.asarray(o.GPP), np.asarray(o.LE); go, lo = ob.gpp_obs.values, ob.le_obs.values
        mg = day & np.isfinite(go) & np.isfinite(g); ml = day & np.isfinite(lo) & np.isfinite(le) & (np.abs(le) < 1500)
        rg = np.sqrt(np.mean((g[mg] - go[mg]) ** 2)) / go[mg].mean(); rl = np.sqrt(np.mean((le[ml] - lo[ml]) ** 2)) / lo[ml].mean()
        rows.append(dict(vcmax=float(v), kball=float(k), nrmse_gpp=rg, nrmse_le=rl, score=rg + rl, bias_gpp=(g[mg] - go[mg]).mean(),
                         bias_le=(le[ml] - lo[ml]).mean(), r_gpp=np.corrcoef(g[mg], go[mg])[0, 1], r_le=np.corrcoef(le[ml], lo[ml])[0, 1]))
    df = pd.DataFrame(rows).sort_values('score'); print(site); print(df.round(3).to_string(index=False))
    df.to_csv(f'calibration_scores_{site}.csv', index=False)
    b = df.iloc[0]; best[site.replace('-', '_')] = dict(vcopt=float(b.vcmax), kball=float(b.kball))
json.dump(best, open('met_s5/calibration.json', 'w'), indent=1); print(best)
