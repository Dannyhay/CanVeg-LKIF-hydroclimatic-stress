"""Exploratory (added after addendum G was scored): LKIF with the exact-discretisation drift A = logm(Phi)/dt,
Phi = lag-one transition matrix of the pooled segments; noise term from the Lyapunov relation Q = -(A C + C A^T).
Same 15 worlds, six intervals, raw series. Usage: python analyse_multiscale_exact.py <data_dir>"""
import sys, os, numpy as np, pandas as pd
from scipy.linalg import logm
from scipy.stats import spearmanr
import analyse_multiscale as M
HERE = os.path.dirname(os.path.abspath(__file__))


def exact_flow(segs, dt):
    Xs = [s for _, s in segs]
    X0 = np.concatenate([x[:-1] for x in Xs]); X1 = np.concatenate([x[1:] for x in Xs])
    m = np.concatenate(Xs).mean(0)
    Phi = np.linalg.lstsq(X0 - m, X1 - m, rcond=None)[0].T
    L = logm(Phi); imag = float(np.abs(np.imag(L)).max()); A = np.real(L) / dt
    C = np.cov(np.concatenate(Xs).T); Q = -(A @ C + C @ A.T)
    d = C.shape[0]; T = np.zeros((d, d)); tau = np.zeros((d, d))
    for i in range(d):
        for j in range(d):
            T[j, i] = A[i, j] * C[i, j] / C[i, i]
        tau[:, i] = T[:, i] / (np.abs(T[:, i]).sum() + abs(0.5 * Q[i, i] / C[i, i]))
    return T, tau, A, imag


rows = []
for code, S in M.SITES.items():
    for arm in S['arms']:
        d = M.load_world(code, arm)
        for sc in M.SCALES:
            segs, b = M.build(d, sc, 'raw')
            T, tau, A, imag = exact_flow(segs, M.DT_DAYS[sc])
            for drv, j in [('SM', 1), ('VPD', 2)]:
                held = b.smclim if drv == 'SM' else b.vpdclim
                rows.append(dict(site=code, arm=arm, scale=sc, driver=drv, tau_exact=tau[j, 0], T_exact_per_day=T[j, 0],
                                 a_exact_per_day=A[0, j], max_imag_logm=imag, S=float((b.base - held).var() / b.base.var())))
r = pd.DataFrame(rows); r.to_csv(os.path.join(HERE, 'results_multiscale_exact.csv'), index=False)
for drv in ['SM', 'VPD']:
    g = r[r.driver == drv]
    print(drv, 'rho |tau| exact:', [round(spearmanr(g[g.scale == s].tau_exact.abs(), g[g.scale == s].S)[0], 2) for s in M.SCALES])
