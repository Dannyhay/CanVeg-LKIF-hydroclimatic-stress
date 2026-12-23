"""Recompute the daily (midday-basis) manuscript claims from the derived daily tables.

Usage:  python reproducibility/audit_daily_claims.py [derived_dir] [out_dir] [--quick]
Default derived_dir = data/derived, out_dir = reproducibility/audit_outputs/rerun.
Needs only the five audit_midday_<site>.csv tables (no model outputs). Runtime: ~1-2 min full, ~15 s with --quick.
"""
import sys, os, json
import numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_lib as L

args = [a for a in sys.argv[1:] if not a.startswith('--')]
quick = '--quick' in sys.argv
DER = args[0] if args else 'data/derived'
OUT = args[1] if len(args) > 1 else 'reproducibility/audit_outputs/rerun'
os.makedirs(OUT, exist_ok=True)
NB = 100 if quick else 500

rows = []
TAB = {s: L.load_midday(s, DER) for s in L.SITES}
for s in L.SITES:
    t = TAB[s]
    for a in L.ARMS[s]:
        yb = t[f'{a}_base']
        r = dict(site=s, arm=a, S_SM=L.benchmark(yb, t[f'{a}_smclim']), S_VPD=L.benchmark(yb, t[f'{a}_vpdclim']))
        df = t[['SM', 'VPD', 'Rg', 'Ta']].assign(Y=yb)
        for kind in ['raw', 'anom']:
            B = L.segments(L.anomalies(df) if kind == 'anom' else df)
            T, tau, A, C, Z = L.lkif(B)
            lo, hi = L.block_bootstrap(B, nboot=NB)
            r[f'n_tend_{kind}'] = sum(len(b) - 1 for b in B)
            for src, j in [('SM', 1), ('VPD', 2)]:
                r[f'tau_{src}_{kind}'] = tau[0, j]; r[f'lo_{src}_{kind}'] = lo[0, j]; r[f'hi_{src}_{kind}'] = hi[0, j]
            r[f'rev_{kind}'] = tau[1, 0]; r[f'rev_lo_{kind}'] = lo[1, 0]; r[f'rev_hi_{kind}'] = hi[1, 0]
            if kind == 'raw':
                r['a_VPD'] = A[0, 2]; r['cratio_VPD'] = C[0, 2] / C[0, 0]
        x = t.VPD - t.VPDc
        D = yb - t[f'{a}_vpdclim']
        m = x > x.quantile(0.9)
        r['hiVPD_gain_when_held'] = -float(D[m].mean()); r['hiVPD_share'] = -float((D[m] / yb[m]).mean())
        r['mean_signed_VPD_response'] = float(D.mean())
        rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(f'{OUT}/daily_flows_and_benchmarks.csv', index=False)
sig = lambda lo, hi: (lo > 0) | (hi < 0)
dom_true = np.where(R.S_VPD > R.S_SM, 'VPD', 'SM'); dom_lk = np.where(R.tau_VPD_raw.abs() > R.tau_SM_raw.abs(), 'VPD', 'SM')
k = R[R.S_SM >= 0.01]
claims = {
    'rho_signed_tauSM_vs_SSM_raw': spearmanr(R.tau_SM_raw, R.S_SM).correlation,
    'rho_signed_tauSM_vs_SSM_anom': spearmanr(R.tau_SM_anom, R.S_SM).correlation,
    'rho_excluding_SSM_below_1pct': spearmanr(k.tau_SM_raw, k.S_SM).correlation,
    'rho_leave_one_site_out': {s: spearmanr(R[R.site != s].tau_SM_raw, R[R.site != s].S_SM).correlation for s in L.SITES},
    'dominance_correct_of_15': int((dom_true == dom_lk).sum()), 'VPD_dominant_of_15': int((dom_true == 'VPD').sum()),
    'significant_reverse_flows_raw_of_15': int(sig(R.rev_lo_raw, R.rev_hi_raw).sum()),
    'significant_SM_flow_among_SSM_below_1pct': f"{int(((R.S_SM < 0.01) & sig(R.lo_SM_raw, R.hi_SM_raw)).sum())}/{int((R.S_SM < 0.01).sum())}",
    'US-MMS_R_hiVPD_gain_umol': float(R[(R.site == 'US-MMS') & (R.arm == 'R')].hiVPD_gain_when_held.iloc[0]),
    'US-MMS_R_daily_tauVPD_pct': 100 * float(R[(R.site == 'US-MMS') & (R.arm == 'R')].tau_VPD_raw.iloc[0]),
    'bootstrap_reps': NB,
}
json.dump(claims, open(f'{OUT}/daily_claims.json', 'w'), indent=1, default=float)
print(json.dumps(claims, indent=1, default=float))
