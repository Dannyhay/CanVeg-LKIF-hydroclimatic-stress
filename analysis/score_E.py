"""Score addendum-E predictions (E1-E4, D-P1..D-P4) on both driver bases. Writes scores_E.json and table_E.csv."""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr
R = json.load(open('results_5sites.json'))
SITES = ['MY-LHP', 'US-MMS', 'GF-Guy', 'FR-Pue', 'FI-Hyy']
STRONG = {'MY-LHP': 'S', 'US-MMS': 'G', 'GF-Guy': 'S', 'FR-Pue': 'S', 'FI-Hyy': 'S'}
out = {}
rows = []
for basis in ['midday', 'daily']:
    recs = []
    for s in SITES:
        r = R[f'{s}|{basis}']
        for a, v in r.items():
            if a == 'tower':
                continue
            k = v['raw']; ka = v['anom']
            recs.append(dict(basis=basis, site=s, arm=a, truth_SM=v['truth_SM'], truth_VPD=v['truth_VPD'],
                             tau_SM=k['SM']['tau'], sig_SM=k['SM']['sig'], tau_VPD=k['VPD']['tau'], sig_VPD=k['VPD']['sig'],
                             tauA_SM=ka['SM']['tau'], sigA_SM=ka['SM']['sig'], tauA_VPD=ka['VPD']['tau'], sigA_VPD=ka['VPD']['sig'],
                             tstar_SM=k['SM']['tau_star'], tstar_VPD=k['VPD']['tau_star'],
                             phi_SM=k['SM']['phi_drift'], phi_VPD=k['VPD']['phi_drift'], r1_SM=k['SM']['phi_lag1'], r1_VPD=k['VPD']['phi_lag1'],
                             sur_SM=k['SM']['surrogate']['sig'], sur_VPD=k['VPD']['surrogate']['sig'],
                             pw_SM=k['SM']['prewhite_tau'], pw_VPD=k['VPD']['prewhite_tau'],
                             tau_rev=k['Y->SM']['tau'], sig_rev=k['Y->SM']['sig']))
    d = pd.DataFrame(recs); rows.append(d)
    sc = {}
    rr = d[d.arm == 'R'].set_index('site').truth_SM
    sc['E1'] = dict(R_truth_SM={s: round(100 * rr[s], 2) for s in rr.index},
                    passed=bool(rr['FR-Pue'] > rr['GF-Guy'] > rr['FI-Hyy'] and rr['FR-Pue'] > 0.20))
    rho = spearmanr(d.tau_SM, d.truth_SM).correlation; rhoA = spearmanr(d.tauA_SM, d.truth_SM).correlation
    sc['E2'] = dict(rho_raw=round(rho, 3), rho_anom=round(rhoA, 3), passed=bool(rho > 0.6))
    n = d[d.arm == 'N']
    sc['E3'] = dict(N_sig={r.site: (round(100 * r.tau_SM, 2), bool(r.sig_SM), round(100 * r.truth_SM, 2)) for r in n.itertuples()},
                    n_sig=int(n.sig_SM.sum()), passed=bool(n.sig_SM.sum() >= 3),
                    false_pos_truth_lt1pct=[r.site + '/' + r.arm for r in d.itertuples() if r.truth_SM < 0.01 and r.sig_SM])
    vd = d[d.truth_VPD > d.truth_SM]
    frac = float((vd.tau_VPD.abs() < vd.tau_SM.abs()).mean()) if len(vd) else np.nan
    sc['E4'] = dict(n_cases=len(vd), frac_vpd_smaller=round(frac, 3), passed=bool(frac >= 0.5))
    long = pd.concat([pd.DataFrame({'truth': d.truth_SM, 'tau': d.tau_SM.abs(), 'tstar': d.tstar_SM.abs()}),
                      pd.DataFrame({'truth': d.truth_VPD, 'tau': d.tau_VPD.abs(), 'tstar': d.tstar_VPD.abs()})])
    r_tau = spearmanr(long.tau, long.truth).correlation; r_ts = spearmanr(long.tstar, long.truth).correlation
    sc['P1'] = dict(rho_tau=round(r_tau, 3), rho_tstar=round(r_ts, 3), gain=round(r_ts - r_tau, 3), passed=bool(r_ts - r_tau >= 0.15))
    sc['P2'] = dict(N_surrogate_sig={r.site: bool(r.sur_SM) for r in n.itertuples()}, n_not_sig=int((~n.sur_SM).sum()),
                    passed=bool((~n.sur_SM).sum() >= 3))
    small = (d.pw_SM.abs() < 0.01).mean()
    sc['P3'] = dict(frac_prewhite_SM_below_1pct=round(float(small), 3), passed=bool(small >= 0.8),
                    strong_arms={f'{r.site}/{r.arm}': (round(100 * r.tau_SM, 2), round(100 * r.pw_SM, 2)) for r in d.itertuples() if r.truth_SM > 0.2})
    truth_sign = np.sign(d.truth_VPD - d.truth_SM)
    ok_raw = (np.sign(d.tau_VPD.abs() - d.tau_SM.abs()) == truth_sign).sum()
    ok_star = (np.sign(d.tstar_VPD.abs() - d.tstar_SM.abs()) == truth_sign).sum()
    sc['P4'] = dict(n=len(d), correct_raw=int(ok_raw), correct_star=int(ok_star), passed=bool(ok_star > ok_raw))
    out[basis] = sc
pd.concat(rows).to_csv('table_E.csv', index=False)
json.dump(out, open('scores_E.json', 'w'), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
