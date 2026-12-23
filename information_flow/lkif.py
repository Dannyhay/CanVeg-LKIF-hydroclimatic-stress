"""Multivariate Liang-Kleeman information flow (Liang 2021, Entropy 23, 679) with normalisation,
and a moving-block bootstrap. Written 17 Nov 2026 for the CanVeg Lambir test.

T_{j->i} = a_ij * C_ij / C_ii, where a_i = C^{-1} C_{.,dX_i} (OLS of the Euler-forward tendency of X_i on X).
Normalisation (Liang 2021): Z_i = sum_j |T_{j->i}| (j = i gives a_ii, the self term) + |dH_i^noise/dt|,
dH_i^noise/dt = 0.5 * dt * var(residual of dX_i) / C_ii.   tau_{j->i} = T_{j->i} / Z_i.
"""
import numpy as np


def lkif(X, dt=1.0, k=1):
    X = np.asarray(X, float)
    n, d = X.shape
    dX = (X[k:] - X[:-k]) / (k * dt)
    Xs = X[:-k]
    Xc = Xs - Xs.mean(0)
    dXc = dX - dX.mean(0)
    N = Xs.shape[0]
    C = Xc.T @ Xc / (N - 1)
    Cd = Xc.T @ dXc / (N - 1)            # C[k, i] = cov(X_k, dX_i)
    A = np.linalg.solve(C, Cd).T          # A[i, j] = a_ij
    T = np.zeros((d, d))                  # T[j, i] = flow j -> i
    tau = np.zeros((d, d))
    for i in range(d):
        for j in range(d):
            T[j, i] = A[i, j] * C[i, j] / C[i, i]
        resid = dXc[:, i] - Xc @ A[i]
        noise = 0.5 * dt * resid.var(ddof=d + 1) / C[i, i]
        Z = np.sum(np.abs(T[:, i])) + abs(noise)
        tau[:, i] = T[:, i] / Z
    return T, tau


def block_bootstrap(X, nboot=500, block=30, seed=0, **kw):
    rng = np.random.default_rng(seed)
    X = np.asarray(X, float)
    n = X.shape[0]
    nb = int(np.ceil(n / block))
    out_T, out_tau = [], []
    for _ in range(nboot):
        starts = rng.integers(0, n - block, nb)
        # keep the tendency inside blocks: compute per-block differences, then pool covariances
        Xb = [X[s:s + block] for s in starts]
        T, tau = lkif_pooled(Xb, **kw)
        out_T.append(T); out_tau.append(tau)
    return np.array(out_T), np.array(out_tau)


def lkif_pooled(blocks, dt=1.0, k=1):
    """Same estimator, with covariances pooled over blocks so no artificial tendency crosses a block join."""
    Xs = np.concatenate([b[:-k] for b in blocks])
    dX = np.concatenate([(b[k:] - b[:-k]) / (k * dt) for b in blocks])
    n, d = Xs.shape
    Xc = Xs - Xs.mean(0); dXc = dX - dX.mean(0)
    C = Xc.T @ Xc / (n - 1); Cd = Xc.T @ dXc / (n - 1)
    A = np.linalg.solve(C, Cd).T
    T = np.zeros((d, d)); tau = np.zeros((d, d))
    for i in range(d):
        for j in range(d):
            T[j, i] = A[i, j] * C[i, j] / C[i, i]
        resid = dXc[:, i] - Xc @ A[i]
        noise = 0.5 * dt * resid.var(ddof=d + 1) / C[i, i]
        Z = np.sum(np.abs(T[:, i])) + abs(noise)
        tau[:, i] = T[:, i] / Z
    return T, tau


if __name__ == '__main__':
    # Self-test 1: Liang (2021) style linear system with known causality: x1 -> x2, x2 not -> x1, x3 independent.
    rng = np.random.default_rng(1)
    n = 20000
    x = np.zeros((n, 3))
    for t in range(n - 1):
        x[t + 1, 0] = 0.6 * x[t, 0] + rng.normal()
        x[t + 1, 1] = 0.5 * x[t, 1] + 0.4 * x[t, 0] + rng.normal()
        x[t + 1, 2] = 0.7 * x[t, 2] + rng.normal()
    T, tau = lkif(x)
    print('T[0->1]=%.4f  T[1->0]=%.4f  T[2->1]=%.4f  T[2->0]=%.4f' % (T[0, 1], T[1, 0], T[2, 1], T[2, 0]))
    print('tau[0->1]=%.3f tau[1->0]=%.3f' % (tau[0, 1], tau[1, 0]))
    # Self-test 2: common driver z -> x and z -> y, no x->y. Multivariate (with z) vs bivariate.
    z = np.zeros(n); xx = np.zeros(n); yy = np.zeros(n)
    for t in range(n - 1):
        z[t + 1] = 0.9 * z[t] + rng.normal()
        xx[t + 1] = 0.5 * xx[t] + 0.5 * z[t] + rng.normal()
        yy[t + 1] = 0.5 * yy[t] + 0.5 * z[t] + rng.normal()
    T2, _ = lkif(np.c_[xx, yy])
    T3, _ = lkif(np.c_[xx, yy, z])
    print('confounded x->y: bivariate T=%.4f, with driver T=%.4f' % (T2[0, 1], T3[0, 1]))
