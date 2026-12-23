import os
"""Analyses requested by the 2 Dec 2026 reviews (no new runs). Exploratory unless stated.
(a) paired VPD response vs midday VPD anomaly; (b) VPD-flow decomposition with paired bootstrap;
(c) SM-window and reverse-flow diagnostics (+precipitation, held-out prediction);
(d) hydraulic-arm trajectories with year-paired bootstrap; (e) variance identity + stress concentration;
(f) GF-Guy leave-one-year-out; (g) pairwise-attribution baseline; (h) prewhitening recount; (i) phi definitions."""
import numpy as np, pandas as pd, scipy.io as sio, json, os
from scipy.stats import spearmanr
import analyse_5sites as A
from lkif import lkif_pooled
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
NAMES = A.NAMES
SITES = ['MY-LHP', 'GF-Guy', 'US-MMS', 'FI-Hyy', 'FR-Pue']
STRONG = {'MY-LHP': 'S', 'US-MMS': 'G', 'GF-Guy': 'S', 'FR-Pue': 'S', 'FI-Hyy': 'S'}
OUT = {}


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def load_extra(code):
    """Midday VPD of the vpdclim run, pre-midday / midday / daily SM, daily precipitation, midday fpsi per arm."""
    S = A.SITES[code]; rows = []
    for y in S['years']:
        mb = np.loadtxt(S['met']('base', y), delimiter=','); mc = np.loadtxt(S['met']('vpdclim', y), delimiter=',')
        idx = A.stamp(mb, y, S['dt']); mid = A.midday_mask(mb, S['dt'])
        pre = (mb[:, 1] <= 10 + 1e-6)          # periods ending at or before 10:00
        d = pd.DataFrame({'vpd': es(mb[:, 2]) - mb[:, 4], 'vpdc': es(mc[:, 2]) - mc[:, 4], 'sm': mb[:, 11], 'mid': mid, 'pre': pre}, index=idx)
        for a in S['arms']:
            o = sio.loadmat(S['out'](a, 'base', y), squeeze_me=True, struct_as_record=False)['out']
            d[f'fpsi_{a}'] = np.asarray(o.fpsi_canopy, float) if hasattr(o, 'fpsi_canopy') and np.size(o.fpsi_canopy) == len(mb) else np.nan
        rows.append(d)
    d = pd.concat(rows); day = d.index.normalize()
    g = d[d.mid].groupby(day[d.mid])
    out = pd.DataFrame({'vpd_anom': g.vpd.mean() - g.vpdc.mean()})
    for a in S['arms']:
        out[f'fpsi_{a}'] = g[f'fpsi_{a}'].mean()
    out['SM_mid'] = g.sm.mean()
    out['SM_pre'] = d[d.pre].groupby(day[d.pre]).sm.mean()
    # precipitation (daily)
    if code == 'MY-LHP':
        p = pd.read_csv('met/lhp_daily_obs.csv', index_col=0, parse_dates=True).p
    elif code == 'US-MMS':
        p = pd.read_csv('met_mms/mms_daily_obs.csv', index_col=0, parse_dates=True).p
    else:
        h = pd.read_csv(f'met_s5/{code}_hh_obs.csv.gz', index_col=0, parse_dates=True); p = h.p.groupby(h.index.normalize()).sum(min_count=1)
    out['P'] = p.reindex(out.index)
    return out


def boot_years(df_by_arm, fn, nboot=300, seed=7):
    """Paired bootstrap over years: the same resampled years for every arm. fn(dict arm->df) -> dict of stats."""
    rng = np.random.default_rng(seed)
    years = sorted(set(next(iter(df_by_arm.values())).index.year))
    res = []
    for _ in range(nboot):
        pick = rng.choice(years, len(years), replace=True)
        samp = {}
        for a, df in df_by_arm.items():
            parts = []
            for k, yv in enumerate(pick):
                part = df[df.index.year == yv].copy()
                part.index = part.index + pd.DateOffset(years=1904 + 4 * k + (yv % 4) - yv)   # unique pseudo-years, same leap status
                parts.append(part)
            samp[a] = pd.concat(parts)
        res.append(fn(samp))
    return pd.DataFrame(res)


def decompose(df, src='VPD'):
    Xs = A.segments(df, NAMES)
    T, tau, Am, Z = A.flows(Xs)
    Xc = np.concatenate([x for x in Xs]); C = np.cov(Xc.T)
    j = NAMES.index(src)
    return dict(a=Am[0, j], cratio=C[0, j] / C[0, 0], T=T[j, 0], Z=Z[0, 0], tau=tau[j, 0])


OUT = json.load(open('results_review.json')) if os.path.exists('results_review.json') else {}
for code in [c for c in SITES if c not in OUT]:
    print('==', code, flush=True)
    mid = pd.read_csv(f'midday_{code}.csv', index_col=0, parse_dates=True)
    ex = load_extra(code)
    arms = A.SITES[code]['arms']
    res = {}
    drv = mid[['VPD', 'Rg', 'Ta', 'SM']]
    # (a) paired VPD response
    resp = {}
    for a in arms:
        D = mid[f'{a}_base'] - mid[f'{a}_vpdclim']
        x = ex.vpd_anom.reindex(D.index)
        sm_an = A.anomalies(mid[['SM']]).SM
        bins = np.quantile(x.dropna(), np.linspace(0, 1, 11))
        cut = pd.cut(x, bins, include_lowest=True)
        tab = pd.DataFrame({'x': x, 'D': D, 'dry': sm_an < sm_an.quantile(0.33)}).groupby(cut, observed=True)
        resp[a] = dict(mean_D=float(D.mean()), sd_D=float(D.std()), S_VPD=float(D.var() / mid[f'{a}_base'].var()),
                       mean_base=float(mid[f'{a}_base'].mean()),
                       hiVPD_mean_D=float(D[x > x.quantile(0.9)].mean()), hiVPD_rel=float((D[x > x.quantile(0.9)] / mid[f'{a}_base'][x > x.quantile(0.9)]).mean()),
                       bins=[dict(x=float(g.x.median()), med=float(g.D.median()), q25=float(g.D.quantile(.25)), q75=float(g.D.quantile(.75)), n=int(len(g)),
                                  med_dry=float(g.D[g.dry].median()) if g.dry.sum() >= 10 else None,
                                  med_wet=float(g.D[~g.dry].median()) if (~g.dry).sum() >= 10 else None) for _, g in tab])
    res['vpd_response'] = resp
    # (b) decomposition of VPD->GPP flow, every arm, paired year bootstrap
    dfs = {a: drv.assign(Y=mid[f'{a}_base']) for a in arms}
    dec = {a: decompose(dfs[a]) for a in arms}
    bt = boot_years(dfs, lambda s: {f'{a}_{k}': v for a in s for k, v in decompose(s[a]).items()}, nboot=300)
    for a in arms:
        for k in ['a', 'cratio', 'T', 'Z', 'tau']:
            dec[a][k + '_ci'] = [float(bt[f'{a}_{k}'].quantile(.025)), float(bt[f'{a}_{k}'].quantile(.975))]
    res['vpd_decomposition'] = dec
    # (c) SM window + reverse flow
    win = {}
    for a in arms:
        for smname, smser in [('daily', mid.SM), ('pre', ex.SM_pre), ('mid', ex.SM_mid)]:
            for kind in ['raw', 'anom']:
                df = mid[['VPD', 'Rg', 'Ta']].assign(SM=smser.reindex(mid.index), Y=mid[f'{a}_base'])
                d2 = A.anomalies(df) if kind == 'anom' else df
                Xs = A.segments(d2, NAMES)
                T, tau, Am, Z = A.flows(Xs); lo, hi = A.boot(Xs, nboot=300)
                j = 1
                win[f'{a}|{smname}|{kind}'] = dict(fwd=float(tau[j, 0]), fwd_sig=bool(lo[j, 0] > 0 or hi[j, 0] < 0),
                                                    rev=float(tau[0, j]), rev_sig=bool(lo[0, j] > 0 or hi[0, j] < 0))
        # with precipitation as a sixth variable (raw and anomalies), reverse flow
        for kind in ['raw', 'anom']:
            df = mid[['VPD', 'Rg', 'Ta', 'SM']].assign(P=ex.P.reindex(mid.index), Y=mid[f'{a}_base'])
            cols = ['Y', 'SM', 'VPD', 'Rg', 'Ta', 'P']
            d2 = A.anomalies(df) if kind == 'anom' else df
            Xs = A.segments(d2, cols)
            if len(Xs):
                T, tau = lkif_pooled(Xs); lo, hi = A.boot(Xs, nboot=300)
                win[f'{a}|daily+P|{kind}'] = dict(fwd=float(tau[1, 0]), fwd_sig=bool(lo[1, 0] > 0 or hi[1, 0] < 0),
                                                  rev=float(tau[0, 1]), rev_sig=bool(lo[0, 1] > 0 or hi[0, 1] < 0))
        # held-out predictive test: does GPP_t improve prediction of SM_{t+1}-SM_t beyond SM, VPD, Rg, Ta, P? (leave-one-year-out)
        df = mid[['VPD', 'Rg', 'Ta', 'SM']].assign(P=ex.P.reindex(mid.index), Y=mid[f'{a}_base'])
        df['dSM'] = df.SM.shift(-1) - df.SM
        df.loc[df.index.to_series().diff().shift(-1) != pd.Timedelta('1D'), 'dSM'] = np.nan
        df = df.dropna()
        sse0 = sse1 = sst = 0.0
        for yv in sorted(set(df.index.year)):
            tr, te = df[df.index.year != yv], df[df.index.year == yv]
            for cols, key in [(['SM', 'VPD', 'Rg', 'Ta', 'P'], 0), (['SM', 'VPD', 'Rg', 'Ta', 'P', 'Y'], 1)]:
                X = np.c_[np.ones(len(tr)), tr[cols].values]; b, *_ = np.linalg.lstsq(X, tr.dSM.values, rcond=None)
                e = te.dSM.values - np.c_[np.ones(len(te)), te[cols].values] @ b
                if key == 0: sse0 += (e ** 2).sum()
                else: sse1 += (e ** 2).sum()
            sst += ((te.dSM - tr.dSM.mean()) ** 2).sum()
        win[f'{a}|heldout'] = dict(R2_without_GPP=float(1 - sse0 / sst), R2_with_GPP=float(1 - sse1 / sst))
    res['sm_window_reverse'] = win
    # (d) hydraulic trajectories, paired year bootstrap of tau_SM and S_SM
    def sm_stats(s):
        out = {}
        for a in arms:
            Xs = A.segments(s[a], NAMES)
            out[f'{a}_tau'] = lkif_pooled(Xs)[1][1, 0]
            out[f'{a}_S'] = float(np.var(s[a].Y - s[a].Yh) / np.var(s[a].Y))
        return out
    dfs2 = {a: drv.assign(Y=mid[f'{a}_base'], Yh=mid[f'{a}_smclim']) for a in arms}
    pt = sm_stats(dfs2)
    bt = boot_years(dfs2, sm_stats, nboot=300, seed=11)
    traj = {'point': {k: float(v) for k, v in pt.items()}}
    for a1, a2 in [(arms[0], arms[1]), (arms[1], arms[2]), (arms[0], arms[2])]:
        for q in ['tau', 'S']:
            dlt = bt[f'{a2}_{q}'] - bt[f'{a1}_{q}']
            traj[f'd{q}_{a1}->{a2}'] = [float(pt[f'{a2}_{q}'] - pt[f'{a1}_{q}']), float(dlt.quantile(.025)), float(dlt.quantile(.975))]
    res['hydraulic_trajectory'] = traj
    # (e) variance identity and stress concentration
    ident, conc = {}, {}
    Dn = mid['N_base'] - mid['N_smclim']
    for a in arms[1:]:
        Da = mid[f'{a}_base'] - mid[f'{a}_smclim']; M = Da - Dn; v = mid[f'{a}_base'].var()
        ident[a] = dict(N=float(Dn.var() / v), M=float(M.var() / v), cov2=float(2 * np.cov(Dn, M)[0, 1] / v), total=float(Da.var() / v))
        f = ex[f'fpsi_{a}'].reindex(Da.index)
        if f.notna().mean() > 0.9:
            order = f.sort_values().index
            dev = ((Da - Da.mean()) ** 2).reindex(order).values
            cum = np.cumsum(dev) / dev.sum()
            n = len(cum)
            conc[a] = dict(top5=float(cum[int(0.05 * n) - 1]), top10=float(cum[int(0.10 * n) - 1]), curve=[float(c) for c in cum[np.linspace(0, n - 1, 101).astype(int)]],
                           fpsi_p05=float(f.quantile(.05)), fpsi_median=float(f.median()))
    res['variance_identity'] = ident; res['stress_concentration'] = conc
    # (f) leave-one-year-out for the strong arm (GF-Guy emphasis; computed for all sites)
    a = STRONG[code]; loo = {}
    for yv in sorted(set(mid.index.year)):
        m2 = mid[mid.index.year != yv]
        Xs = A.segments(m2[['VPD', 'Rg', 'Ta', 'SM']].assign(Y=m2[f'{a}_base']), NAMES)
        loo[int(yv)] = dict(S_SM=float(np.var(m2[f'{a}_base'] - m2[f'{a}_smclim']) / np.var(m2[f'{a}_base'])), tau_SM=float(lkif_pooled(Xs)[1][1, 0]),
                            year_share_of_D_var=float((((mid[f'{a}_base'] - mid[f'{a}_smclim']) - (mid[f'{a}_base'] - mid[f'{a}_smclim']).mean()) ** 2)[mid.index.year == yv].sum()
                                                      / (((mid[f'{a}_base'] - mid[f'{a}_smclim']) - (mid[f'{a}_base'] - mid[f'{a}_smclim']).mean()) ** 2).sum()))
    res['loo_strong'] = loo
    OUT[code] = res
    json.dump(OUT, open('results_review.json', 'w'), indent=1, default=float)

# (g) pairwise baseline, (h) prewhitening recount, (i) phi definitions
R = json.load(open('results_5sites.json'))
T = pd.read_csv('table_E.csv'); m = T[T.basis == 'midday'].copy()
m['true_dom'] = np.where(m.truth_VPD > m.truth_SM, 'VPD', 'SM')
m['lkif_dom'] = np.where(m.tau_VPD.abs() > m.tau_SM.abs(), 'VPD', 'SM')
m['margin'] = m.truth_VPD - m.truth_SM
g = {'counts': {k: f"{int((x.true_dom == x.lkif_dom).sum())}/{len(x)}" for k, x in m.groupby('true_dom')},
     'always_VPD': int((m.true_dom == 'VPD').sum()), 'lkif_correct': int((m.true_dom == m.lkif_dom).sum()),
     'discordant': m[m.true_dom != m.lkif_dom][['site', 'arm', 'truth_SM', 'truth_VPD', 'tau_SM', 'tau_VPD']].round(4).to_dict('records')}
pw = {'below_1pct': int((m.pw_SM.abs() < 0.01).sum()), 'exceptions': m[m.pw_SM.abs() >= 0.01][['site', 'arm', 'tau_SM', 'pw_SM']].round(4).to_dict('records'),
      'median_abs_reduction_strong': float((1 - m[m.truth_SM > 0.2].pw_SM.abs() / m[m.truth_SM > 0.2].tau_SM.abs()).median())}
phi = {f'{s}': {d: dict(cond=R[f'{s}|midday']['N']['raw'][d]['phi_drift'], marg=R[f'{s}|midday']['N']['raw'][d]['phi_lag1']) for d in ['SM', 'VPD', 'Rg', 'Ta']} for s in SITES}
p1 = {'rho_tau': float(spearmanr(pd.concat([m.tau_SM.abs(), m.tau_VPD.abs()]), pd.concat([m.truth_SM, m.truth_VPD])).correlation),
      'rho_tstar': float(spearmanr(pd.concat([m.tstar_SM.abs(), m.tstar_VPD.abs()]), pd.concat([m.truth_SM, m.truth_VPD])).correlation), 'n_pairs': 30}
OUT['_pairwise'] = g; OUT['_prewhitening'] = pw; OUT['_phi'] = phi; OUT['_P1_unrounded'] = p1
k = m[m.truth_SM >= 0.01]
OUT['_rank_sensitivity'] = {'rho_excl_lt1pct': float(spearmanr(k.tau_SM, k.truth_SM).correlation), 'n_excl': len(k),
                            'loso': {s: float(spearmanr(m[m.site != s].tau_SM, m[m.site != s].truth_SM).correlation) for s in SITES}}
json.dump(OUT, open('results_review.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in OUT.items() if k.startswith('_')}, indent=1, default=float))
