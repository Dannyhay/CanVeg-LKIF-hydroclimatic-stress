"""Manuscript Figure 8 and Figure A3 (addendum G). Run in sites5/multiscale after analyse_multiscale.py and the checks."""
import pandas as pd, numpy as np, json, os, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, 'results_multiscale.csv')); r = d[d.kind == 'raw']
rho = json.load(open(os.path.join(HERE, 'results_multiscale_checks_rho.json')))['rho']
ly = json.load(open(os.path.join(HERE, 'results_multiscale_checks_loyo.json')))['loyo']
f = pd.read_csv(os.path.join(HERE, 'results_multiscale_factors.csv'))
SC = ['1h', '1d', '3d', '7d', '15d', '30d']; LBL = ['1 h', '1 d', '3 d', '7 d', '15 d', '30 d']; X = np.arange(6)
COL = {'MY-LHP': '#2a6fdb', 'GF-Guy': '#1b9e77', 'US-MMS': '#e69f00', 'FI-Hyy': '#7b61c9', 'FR-Pue': '#d7263d'}
INK, MUTED, GRID = '#222222', '#6b6b6b', '#e6e6e6'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.spines.top': False, 'axes.spines.right': False})


def frame(a, title, ylab, zero=True):
    a.set_xticks(X); a.set_xticklabels(LBL); a.set_title(title, loc='left', fontsize=10, color=INK)
    a.set_ylabel(ylab); a.grid(axis='y', color=GRID, lw=0.8)
    a.axvspan(0.75, 1.25, color='#f2f2f2', zorder=0)
    if zero:
        a.axhline(0, color=MUTED, lw=0.8)


def get(site, arm, drv, col):
    return r[(r.site == site) & (r.arm == arm) & (r.driver == drv)].set_index('scale').loc[SC, col].values


def flowpanel(a, worlds, drv, dx=0.06):
    for k, (site, arm) in enumerate(worlds):
        t = 100 * get(site, arm, drv, 'tau'); lo = 100 * get(site, arm, drv, 'lo'); hi = 100 * get(site, arm, drv, 'hi')
        sig = get(site, arm, drv, 'sig').astype(bool); xx = X + (k - (len(worlds) - 1) / 2) * dx
        a.vlines(xx, lo, hi, color=COL[site], lw=1.2, alpha=0.7)
        a.plot(xx, t, color=COL[site], lw=1.8, label=f'{site} {arm}')
        a.scatter(xx[sig], t[sig], color=COL[site], s=28, zorder=3)
        a.scatter(xx[~sig], t[~sig], facecolor='white', edgecolor=COL[site], s=28, zorder=3)


# ---------------- Figure 8
fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.4))
a = ax[0, 0]
for drv, c in [('SM', '#8c510a'), ('VPD', '#01665e')]:
    v = [rho[sc][drv]['abs'] for sc in SC]; lo = [rho[sc][drv]['abs_ci'][0] for sc in SC]; hi = [rho[sc][drv]['abs_ci'][1] for sc in SC]
    a.fill_between(X, lo, hi, color=c, alpha=0.13, lw=0)
    a.plot(X, v, color=c, lw=2, marker='o', ms=5, label=f'{drv}, |τ|')
    a.plot(X, [rho[sc][drv]['signed'] for sc in SC], color=c, lw=1.3, ls='--', marker='s', ms=4, label=f'{drv}, signed τ')
a.set_ylim(-0.8, 1.02); frame(a, 'a  Ranking of worlds by flow vs scale-matched benchmark', 'Spearman ρ across 15 worlds')
a.legend(frameon=False, fontsize=8, loc='lower left', ncol=2)
flowpanel(ax[0, 1], [('MY-LHP', 'S'), ('GF-Guy', 'S'), ('US-MMS', 'G'), ('FR-Pue', 'S'), ('FI-Hyy', 'S')], 'SM')
frame(ax[0, 1], 'b  SM flow in the strong hydraulic arms', 'τ(SM→GPP) (%)'); ax[0, 1].legend(frameon=False, fontsize=8, loc='lower left')
flowpanel(ax[1, 0], [('US-MMS', 'R'), ('FI-Hyy', 'R'), ('FR-Pue', 'R')], 'VPD')
frame(ax[1, 0], 'c  VPD flow, reference arm R', 'τ(VPD→GPP) (%)'); ax[1, 0].legend(frameon=False, fontsize=8, loc='lower left')
t15 = 100 * get('US-MMS', 'R', 'VPD', 'tau')[4]
ax[1, 0].annotate(f'US-MMS 15 d: {t15:.0f} %', xy=(4 - 0.06, t15), xytext=(2.2, -27), fontsize=8, color=COL['US-MMS'],
                  arrowprops=dict(arrowstyle='-', color=COL['US-MMS'], lw=0.8))
a = ax[1, 1]
for site in ['US-MMS', 'FI-Hyy', 'FR-Pue']:
    a.plot(X, 100 * get(site, 'R', 'VPD', 'S'), color=COL[site], lw=1.8, marker='o', ms=4, label=f'{site} R')
frame(a, 'd  VPD benchmark S_VPD, same windows', 'S_VPD (% of baseline GPP variance)'); a.legend(frameon=False, fontsize=8)
for a in ax.flat:
    a.set_xlabel('Interval (1 h: daylight hourly means; ≥ 1 d: block means of daily midday values)', fontsize=7.5, color=MUTED)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'fig8_multiscale.png'), dpi=200); plt.close(fig)

# ---------------- Figure A3: factors, rates and year sensitivity
fig, ax = plt.subplots(2, 2, figsize=(10.5, 7.4))
cases = [('US-MMS', 'R', 'VPD', '-'), ('FI-Hyy', 'R', 'VPD', '-'), ('FR-Pue', 'R', 'VPD', '-'), ('GF-Guy', 'S', 'SM', '--'), ('FI-Hyy', 'S', 'SM', '--')]
fr = f.set_index(['site', 'arm', 'driver', 'scale'])
for site, arm, drv, ls in cases:
    av = np.array([fr.loc[(site, arm, drv, sc), 'a_per_day'] for sc in SC]) * np.array([1 / 24, 1, 3, 7, 15, 30])
    ax[0, 0].plot(X, av, color=COL[site], ls=ls, lw=1.8, marker='o', ms=4, label=f'{site} {arm}, {drv}')
    cr = np.array([fr.loc[(site, arm, drv, sc), 'cratio'] for sc in SC])
    ax[0, 1].plot(X, cr, color=COL[site], ls=ls, lw=1.8, marker='o', ms=4, label=f'{site} {arm}, {drv}')
ax[0, 0].set_yscale('symlog', linthresh=0.05); ax[0, 0].set_yticks([-10, -1, -0.1, 0, 0.1, 1, 10]); ax[0, 0].set_yticklabels(['−10', '−1', '−0.1', '0', '0.1', '1', '10'])
frame(ax[0, 0], 'a  Drift coefficient a (per time step)', 'a (GPP units per driver unit per step)')
frame(ax[0, 1], 'b  Same-time covariance ratio C(GPP, X)/Var(GPP)', 'covariance ratio'); ax[0, 1].legend(frameon=False, fontsize=7.5)
ax[0, 1].set_yscale('symlog', linthresh=0.01); ax[0, 1].set_yticks([-0.3, -0.1, -0.01, 0, 0.01, 0.1]); ax[0, 1].set_yticklabels(['−0.3', '−0.1', '−0.01', '0', '0.01', '0.1'])
a = ax[1, 0]
for site, arm in [('MY-LHP', 'S'), ('GF-Guy', 'S'), ('US-MMS', 'G'), ('FR-Pue', 'S')]:
    g = f[(f.site == site) & (f.arm == arm) & (f.driver == 'SM')].set_index('scale').loc[SC]
    a.plot(X, g.T_per_day.where(g.T_per_day > 0), color=COL[site], lw=1.8, marker='o', ms=4, label=f'{site} {arm}: per day')
    a.plot(X, g.T_per_step.where(g.T_per_step > 0), color=COL[site], lw=1.2, ls=':', marker='s', ms=3, label=f'{site} {arm}: per step')
a.set_yscale('log'); frame(a, 'c  Raw SM flow T: per day and per time step', 'T (nats, log)', zero=False); a.legend(frameon=False, fontsize=6.5, ncol=2)
a = ax[1, 1]
for k, (key, site) in enumerate([('GF-Guy|S|SM', 'GF-Guy'), ('FI-Hyy|S|SM', 'FI-Hyy'), ('US-MMS|R|VPD', 'US-MMS'), ('FI-Hyy|R|VPD', 'FI-Hyy'), ('FR-Pue|R|VPD', 'FR-Pue')]):
    xx = X + (k - 2) * 0.1; full = [100 * ly[key][sc]['full'] for sc in SC]
    a.vlines(xx, [100 * ly[key][sc]['min'] for sc in SC], [100 * ly[key][sc]['max'] for sc in SC], color=COL[site], lw=2.2, alpha=0.6)
    a.plot(xx, full, color=COL[site], ls='--' if key.endswith('SM') else '-', lw=1.2, marker='o', ms=3.5, label=key.replace('|', ' '))
frame(a, 'd  Leave-one-year-out range of τ', 'τ (%)'); a.legend(frameon=False, fontsize=7)
for a in ax.flat:
    a.set_xlabel('Interval', fontsize=7.5, color=MUTED)
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'figA3_multiscale_factors.png'), dpi=200)
print('ok')
