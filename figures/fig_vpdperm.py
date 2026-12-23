import os
import pandas as pd, numpy as np, matplotlib, os
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
d = pd.read_csv('results_vpdperm.csv')
INK, MUTED = '#0b0b0b', '#52514e'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c9c8c2', 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.color': '#ecebe6', 'savefig.dpi': 200, 'xtick.color': MUTED, 'ytick.color': MUTED})
col = {'orig': INK, 'cap': '#52514e', 'vp': '#2a78d6', 'vt': '#e34948'}
mk = {'orig': '*', 'cap': 'D', 'vp': 'o', 'vt': 's'}
fig, ax = plt.subplots(1, 4, figsize=(17, 4))
for k, (y, lab) in enumerate([('S_VPD', 'S_VPD (%)'), ('T', 'raw T(VPD→GPP) (nats d⁻¹)'), ('tau', 'τ(VPD→GPP) (%)'), ('a', 'drift coefficient a (d⁻¹); C ratio: A ≈ 0, B ≈ −0.045')]):
    a = ax[k]
    for _, r in d.iterrows():
        v = r[y] * (100 if y in ('S_VPD', 'tau') else 1)
        if y == 'tau':
            a.errorbar(r.phi_achieved, v, yerr=[[100 * (r.tau - r.lo)], [100 * (r.hi - r.tau)]], fmt=mk[r.design], color=col[r.design],
                       mfc=col[r.design] if r.sig else 'white', ms=9 if r.design in ('orig', 'cap') else 6, capsize=2, lw=1)
        else:
            a.scatter(r.phi_achieved, v, marker=mk[r.design], color=col[r.design], s=110 if r.design in ('orig', 'cap') else 40, zorder=3)
    a.axhline(0, color=MUTED, lw=0.7)
    a.set_xlabel('Achieved lag-1 autocorrelation of midday VPD anomaly'); a.set_title(f'{"abcd"[k]}  {lab}', loc='left', fontsize=10)
ax[0].legend([Line2D([0], [0], marker=mk[k], color=col[k], lw=0, ms=8) for k in ['orig', 'cap', 'vp', 'vt']],
             ['original order (uncapped)', 'original order, VPD ≥ 0', 'A: residual reordered (keeps Ta/Rg covariance)', 'B: whole anomaly reordered'], frameon=False, fontsize=8, loc='lower left')
ax[2].text(0.02, 0.96, 'filled = significant', transform=ax[2].transAxes, fontsize=8, color=MUTED, va='top')
plt.tight_layout(); plt.savefig('fig_5s/figF_vpd_persistence.png'); plt.close(); print('ok')
