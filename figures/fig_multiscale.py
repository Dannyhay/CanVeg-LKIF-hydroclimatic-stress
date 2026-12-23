"""Figure G: LKIF verdicts across time scales (addendum G). Run next to results_multiscale.csv and scores_G.json."""
import pandas as pd, numpy as np, json, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, 'results_multiscale.csv')); s = json.load(open(os.path.join(HERE, 'scores_G.json')))
SC = ['1h', '1d', '3d', '7d', '15d', '30d']; X = np.arange(len(SC))
COL = {'MY-LHP': '#2a6fdb', 'GF-Guy': '#1b9e77', 'US-MMS': '#e69f00', 'FI-Hyy': '#7b61c9', 'FR-Pue': '#d7263d'}
INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.spines.top': False, 'axes.spines.right': False})
r = d[d.kind == 'raw']
fig, ax = plt.subplots(2, 3, figsize=(13.5, 7.2))


def series(site, arm, drv, col):
    g = r[(r.site == site) & (r.arm == arm) & (r.driver == drv)].set_index('scale').loc[SC]
    return g[col].values, g.sig.values


def style(a, title, ylab):
    a.set_xticks(X); a.set_xticklabels(SC); a.set_title(title, loc='left', fontsize=10, color=INK)
    a.set_ylabel(ylab); a.grid(axis='y', color=GRID, lw=0.8); a.axhline(0, color=MUTED, lw=0.8)


# (a) ranking skill
a = ax[0, 0]
for drv, c in [('SM', '#8c510a'), ('VPD', '#01665e')]:
    for kind, ls, mk in [('raw', '-', 'o'), ('anom', '--', 's')]:
        v = [s[f'rho|{kind}|{drv}|{sc}']['rho'] for sc in SC]
        lo = [s[f'rho|{kind}|{drv}|{sc}']['loso'][0] for sc in SC]; hi = [s[f'rho|{kind}|{drv}|{sc}']['loso'][1] for sc in SC]
        a.plot(X, v, ls=ls, marker=mk, color=c, lw=2, ms=5, label=f'{drv}, {"raw" if kind == "raw" else "anomalies"}')
        if kind == 'raw':
            a.fill_between(X, lo, hi, color=c, alpha=0.12, lw=0)
a.axhline(0.8, color=MUTED, lw=0.8, ls=':'); a.set_ylim(-0.4, 1.02)
style(a, 'a  Ranking skill across 15 worlds', 'Spearman ρ(|τ|, S)'); a.legend(frameon=False, fontsize=8, loc='lower left')
a.text(5, 0.82, 'G1 threshold', fontsize=7, color=MUTED, ha='right')

SMW = [('MY-LHP', 'S'), ('GF-Guy', 'S'), ('US-MMS', 'G'), ('US-MMS', 'R'), ('FR-Pue', 'S'), ('FI-Hyy', 'S')]
VPW = [('US-MMS', 'R'), ('FI-Hyy', 'R'), ('FR-Pue', 'R'), ('MY-LHP', 'R')]


def lines(a, worlds, drv, col, scale=100):
    for site, arm in worlds:
        v, sig = series(site, arm, drv, col)
        ls = '--' if (site, arm) in [('US-MMS', 'R')] and drv == 'SM' else '-'
        a.plot(X, scale * v, color=COL[site], lw=1.8, ls=ls, label=f'{site} {arm}')
        if col == 'tau':
            a.scatter(X[sig], scale * v[sig], color=COL[site], s=30, zorder=3)
            a.scatter(X[~sig], scale * v[~sig], facecolor='white', edgecolor=COL[site], s=30, zorder=3)


lines(ax[0, 1], SMW, 'SM', 'tau'); style(ax[0, 1], 'b  SM flow τ(SM→GPP)', 'τ (%)')
ax[0, 1].legend(frameon=False, fontsize=7.5, ncol=2, loc='upper left')
lines(ax[0, 2], SMW, 'SM', 'S'); style(ax[0, 2], 'c  SM benchmark S_SM, same aggregation', 'S_SM (%)')
lines(ax[1, 0], VPW, 'VPD', 'tau'); style(ax[1, 0], 'd  VPD flow τ(VPD→GPP)', 'τ (%)')
ax[1, 0].legend(frameon=False, fontsize=7.5, loc='lower left')
lines(ax[1, 1], VPW, 'VPD', 'S'); style(ax[1, 1], 'e  VPD benchmark S_VPD, same aggregation', 'S_VPD (%)')

# (f) raw flow per day, log scale
a = ax[1, 2]
for site, arm in SMW[:5]:
    v, _ = series(site, arm, 'SM', 'T_per_day')
    a.plot(X, np.where(v > 0, v, np.nan), color=COL[site], lw=1.8, marker='o', ms=4, label=f'{site} {arm}')
dts = np.array([1 / 24, 1, 3, 7, 15, 30]); ref = 0.3 * (dts / dts[0]) ** -1
a.plot(X, ref, color=MUTED, ls=':', lw=1.2); a.text(4.0, ref[4] * 1.6, '∝ 1/Δt', color=MUTED, fontsize=8)
a.set_yscale('log'); style(a, 'f  Raw SM flow T, nats per day', 'T (nats d⁻¹, log)'); a.axhline(0, lw=0)
for a in ax.flat:
    a.set_xlabel('Time scale (1 h = daylight hourly; ≥ 1 d = block means of midday values)', fontsize=7.5, color=MUTED)
fig.text(0.01, 0.005, 'Filled markers: 95 % interval from a bootstrap over whole years excludes zero. Dashed line in (b, c): US-MMS R.',
         fontsize=7.5, color=MUTED)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(os.path.join(HERE, 'figG_multiscale.png'), dpi=200)
print('ok')
