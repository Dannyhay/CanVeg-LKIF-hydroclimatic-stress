import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import os
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
R = json.load(open('results_review.json')); R5 = json.load(open('results_5sites.json'))
SITES = ['US-MMS', 'FI-Hyy', 'FR-Pue', 'GF-Guy', 'MY-LHP']
SC = {'MY-LHP': '#2a78d6', 'GF-Guy': '#1baf7a', 'US-MMS': '#eda100', 'FI-Hyy': '#6250d6', 'FR-Pue': '#e34948'}
ARMS = {'MY-LHP': ['N', 'R', 'S'], 'GF-Guy': ['N', 'R', 'S'], 'US-MMS': ['N', 'R', 'G'], 'FI-Hyy': ['N', 'R', 'S'], 'FR-Pue': ['N', 'R', 'S']}
MK = {'N': 'o', 'R': 's', 'S': '^', 'G': '^'}
INK, MUTED = '#0b0b0b', '#52514e'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c9c8c2', 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': '#ecebe6', 'grid.linewidth': 0.6,
                     'savefig.dpi': 200})

# R1: paired VPD response vs midday VPD anomaly (arm R everywhere)
fig, ax = plt.subplots(1, 5, figsize=(17, 3.9), sharey=False)
for k, s in enumerate(SITES):
    a = ax[k]; r = R[s]['vpd_response']['R']; b = pd.DataFrame(r['bins'])
    a.fill_between(b.x, b.q25, b.q75, color=SC[s], alpha=0.2, lw=0)
    a.plot(b.x, b.med, color=SC[s], marker='o', ms=4, lw=2, label='all days')
    if b.med_dry.notna().sum() > 3:
        a.plot(b.x, b.med_dry, color=SC[s], ls='--', lw=1.3, label='driest third (SM)')
    a.axhline(0, color=MUTED, lw=0.8); a.axvline(0, color=MUTED, lw=0.8)
    tau = R5[f'{s}|midday']['R']['raw']['VPD']
    a.set_title(f'{"abcde"[k]}  {s}', loc='left', fontsize=10.5)
    a.text(0.03, 0.04, f"S_VPD {100*r['S_VPD']:.0f} %\nmean D {r['mean_D']:+.2f}\ntop-10 % VPD days {100*r['hiVPD_rel']:+.0f} %\nτ {100*tau['tau']:+.1f} %{'' if tau['sig'] else ' (n.s.)'}",
           transform=a.transAxes, fontsize=8, color=INK, va='bottom')
    a.set_xlabel('Midday VPD anomaly (kPa)')
    if k == 0: a.set_ylabel('D_VPD = GPP(base) − GPP(VPD held)\n(µmol m⁻² s⁻¹)')
ax[0].legend(frameon=False, fontsize=8, loc='upper right')
plt.tight_layout(); plt.savefig('fig_5s/figR1_vpd_response.png'); plt.close()

# R2: decomposition of the VPD flow, arm R
fig, ax = plt.subplots(1, 4, figsize=(15, 3.6))
for j, (key, lab) in enumerate([('a', 'drift coefficient a (d⁻¹)'), ('cratio', 'C(GPP,VPD) / C(GPP,GPP)'), ('T', 'raw flow T (nats d⁻¹)'), ('tau', 'normalised τ')]):
    a = ax[j]
    for i, s in enumerate(SITES):
        d = R[s]['vpd_decomposition']['R']; v = d[key]; lo, hi = d[key + '_ci']
        a.errorbar(i, v, yerr=[[v - lo], [hi - v]], fmt='o', color=SC[s], ms=8, capsize=3)
    a.axhline(0, color=MUTED, lw=0.8); a.set_xticks(range(5)); a.set_xticklabels(SITES, fontsize=8, rotation=30)
    a.set_title(f'{"abcd"[j]}  {lab}', loc='left', fontsize=10)
plt.tight_layout(); plt.savefig('fig_5s/figR2_vpd_decomposition.png'); plt.close()

# R3: hydraulic trajectories
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
a = ax[0]
for s in SITES:
    p = R[s]['hydraulic_trajectory']['point']; arms = ARMS[s]
    xs = [100 * p[f'{x}_S'] for x in arms]; ys = [100 * p[f'{x}_tau'] for x in arms]
    a.plot(xs, ys, color=SC[s], lw=1.5, alpha=0.8)
    for x, y, arm in zip(xs, ys, arms):
        a.scatter(x, y, marker=MK[arm], color=SC[s], s=55, zorder=3)
a.set_xlabel('S_SM (% of baseline midday GPP variance)'); a.set_ylabel('τ(SM→GPP) (%)')
a.set_title('a  Within-site trajectories N → R → S/G', loc='left', fontsize=10.5)
a.legend([Line2D([0], [0], color=SC[s], marker='o', lw=1.5) for s in SITES] + [Line2D([0], [0], marker=MK[m], color=MUTED, lw=0) for m in 'NRS'],
         SITES + ['arm N', 'arm R', 'arm S/G'], frameon=False, fontsize=8, loc='upper left')
a = ax[1]
for s in SITES:
    t = R[s]['hydraulic_trajectory']; arms = ARMS[s]
    for (a1, a2), mk in [((arms[0], arms[1]), 'o'), ((arms[1], arms[2]), 's')]:
        dS = t[f'dS_{a1}->{a2}']; dt = t[f'dtau_{a1}->{a2}']
        if abs(dS[0]) < 1e-3 and abs(dt[0]) < 1e-3: continue
        a.errorbar(100 * dS[0], 100 * dt[0], xerr=[[100 * (dS[0] - dS[1])], [100 * (dS[2] - dS[0])]], yerr=[[100 * (dt[0] - dt[1])], [100 * (dt[2] - dt[0])]],
                   fmt=mk, color=SC[s], ms=7, capsize=2, lw=1)
a.axhline(0, color=MUTED, lw=0.8); a.axvline(0, color=MUTED, lw=0.8); a.set_xscale('symlog', linthresh=5)
a.set_xlabel('Paired change in S_SM (percentage points)'); a.set_ylabel('Paired change in τ(SM→GPP) (points)')
a.set_title('b  Paired contrasts (circle N→R, square R→S/G), 95 % year bootstrap', loc='left', fontsize=10)
plt.tight_layout(); plt.savefig('fig_5s/figR3_hydraulic.png'); plt.close()

# R4: reverse flow under specifications
specs = [('daily|raw', 'raw'), ('daily|anom', 'anomalies'), ('pre|raw', 'pre-midday SM'), ('daily+P|raw', '+ precipitation'), ('daily+P|anom', 'anomalies + precipitation')]
cols = ['#52514e', '#2a78d6', '#eda100', '#1baf7a', '#e34948']
fig, a = plt.subplots(figsize=(14, 4.2)); x = 0; ticks, tl = [], []
for s in ['MY-LHP', 'GF-Guy', 'US-MMS', 'FI-Hyy', 'FR-Pue']:
    for arm in ARMS[s]:
        for k, (spec, lab) in enumerate(specs):
            v = R[s]['sm_window_reverse'][f'{arm}|{spec}']
            a.bar(x + k * 0.16, 100 * v['rev'], width=0.15, color=cols[k], alpha=1.0 if v['rev_sig'] else 0.3)
        ticks.append(x + 0.32); tl.append(f'{s}\n{arm}'); x += 1.1
a.axhline(0, color=MUTED, lw=0.8); a.set_xticks(ticks); a.set_xticklabels(tl, fontsize=7.5)
a.set_ylabel('τ(GPP→SM) (%)  — true value 0')
a.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in cols], [l for _, l in specs], frameon=False, fontsize=8, ncol=5, loc='upper left')
a.set_title('Reverse flow under five specifications (dark = significant, 95 % block bootstrap)', loc='left', fontsize=10.5)
plt.tight_layout(); plt.savefig('fig_5s/figR4_reverse.png'); plt.close()

# S1: variance identity + concentration
fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
a = ax[0]; x = 0; ticks, tl = [], []
for s in ['MY-LHP', 'GF-Guy', 'US-MMS', 'FI-Hyy', 'FR-Pue']:
    for arm, v in R[s]['variance_identity'].items():
        for k, (key, c) in enumerate([('N', '#3b6a8f'), ('M', '#d18c2e'), ('cov2', '#94506f')]):
            a.bar(x + (k - 1) * 0.25, 100 * v[key], width=0.24, color=c)
        a.scatter(x, 100 * v['total'], marker='D', color=INK, zorder=3, s=30)
        ticks.append(x); tl.append(f'{s}\n{arm}'); x += 1
a.axhline(0, color=MUTED, lw=0.8); a.set_xticks(ticks); a.set_xticklabels(tl, fontsize=7.5)
a.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in ['#3b6a8f', '#d18c2e', '#94506f']] + [Line2D([0], [0], marker='D', color=INK, lw=0)],
         ['arm-N response', 'change on enabling stress', '2 × covariance', 'total S_SM'], frameon=False, fontsize=8)
a.set_ylabel('% of baseline midday GPP variance'); a.set_title('a  Var(D_a) = Var(D_N) + Var(M_a) + 2Cov(D_N, M_a)', loc='left', fontsize=10)
a = ax[1]
for s in ['MY-LHP', 'GF-Guy', 'US-MMS', 'FI-Hyy', 'FR-Pue']:
    for arm, v in R[s]['stress_concentration'].items():
        if R[s]['variance_identity'][arm]['total'] < 0.01: continue
        a.plot(np.linspace(0, 100, 101), 100 * np.array(v['curve']), color=SC[s], ls='-' if arm in 'SG' else '--', lw=1.6, label=f'{s} {arm}')
a.plot([0, 100], [0, 100], color=MUTED, lw=0.8)
a.set_xlabel('Cumulative days, strongest modelled stress first (%)'); a.set_ylabel('Cumulative SM-response variance (%)')
a.set_title('b  Concentration of the SM response on stressed days (worlds with S_SM ≥ 1 %)', loc='left', fontsize=10); a.legend(frameon=False, fontsize=7.5, ncol=2)
plt.tight_layout(); plt.savefig('fig_5s/figS1_identity_concentration.png'); plt.close()
print('ok')
