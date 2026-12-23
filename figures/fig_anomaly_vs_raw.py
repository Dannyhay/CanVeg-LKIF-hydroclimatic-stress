"""Figure A4: signed flow across intervals on raw series and on seasonal (DOY) anomalies, for the five worlds whose flow changed sign."""
import os, pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, 'results_multiscale.csv')); ex = pd.read_csv(os.path.join(HERE, 'results_multiscale_exact.csv'))
SC = ['1h', '1d', '3d', '7d', '15d', '30d']; LBL = ['1 h', '1 d', '3 d', '7 d', '15 d', '30 d']; X = np.arange(6)
MUTED, GRID, INK = '#6b6b6b', '#e6e6e6', '#222222'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.spines.top': False, 'axes.spines.right': False})
W = [('US-MMS', 'R', 'VPD'), ('FI-Hyy', 'R', 'VPD'), ('FR-Pue', 'R', 'VPD'), ('GF-Guy', 'S', 'SM'), ('FI-Hyy', 'S', 'SM')]
STY = {'raw': ('#444444', 'Raw series (Euler)'), 'anom': ('#d95f02', 'Seasonal anomalies (Euler)')}
fig, ax = plt.subplots(1, 5, figsize=(15, 3.4), sharey=False)
for a, (s, arm, drv) in zip(ax, W):
    for kind, (c, lab) in STY.items():
        g = d[(d.site == s) & (d.arm == arm) & (d.driver == drv) & (d.kind == kind)].set_index('scale').loc[SC]
        t = 100 * g.tau.values; sig = g.sig.values.astype(bool)
        a.vlines(X + (0.06 if kind == 'anom' else -0.06), 100 * g.lo, 100 * g.hi, color=c, lw=1.1, alpha=0.6)
        a.plot(X + (0.06 if kind == 'anom' else -0.06), t, color=c, lw=1.8, label=lab)
        a.scatter((X + (0.06 if kind == 'anom' else -0.06))[sig], t[sig], color=c, s=24, zorder=3)
        a.scatter((X + (0.06 if kind == 'anom' else -0.06))[~sig], t[~sig], facecolor='white', edgecolor=c, s=24, zorder=3)
    e = ex[(ex.site == s) & (ex.arm == arm) & (ex.driver == drv)].set_index('scale').loc[SC]
    a.plot(X, 100 * e.tau_exact.values, color='#1f78b4', lw=1.3, ls='--', label='Raw series (exact discretisation)')
    a.axhline(0, color=MUTED, lw=0.8); a.grid(axis='y', color=GRID, lw=0.8); a.axvspan(0.75, 1.25, color='#f2f2f2', zorder=0)
    a.set_xticks(X); a.set_xticklabels(LBL, fontsize=8); a.set_title(f'{s} {arm}: τ({drv}→GPP)', loc='left', fontsize=9.5, color=INK)
ax[0].set_ylabel('τ (%)'); ax[0].legend(frameon=False, fontsize=7.5, loc='lower left')
fig.tight_layout(); fig.savefig(os.path.join(HERE, 'figA4_anomaly_vs_raw.png'), dpi=200); print('ok')
