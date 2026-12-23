"""Figures for the five-site manuscript. Reads table_E.csv, results_5sites.json, midday_<site>.csv."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import os
os.makedirs('fig_5s', exist_ok=True)
SITES = ['MY-LHP', 'GF-Guy', 'US-MMS', 'FI-Hyy', 'FR-Pue']
SC = {'MY-LHP': '#2a78d6', 'GF-Guy': '#1baf7a', 'US-MMS': '#eda100', 'FI-Hyy': '#6250d6', 'FR-Pue': '#e34948'}
MK = {'N': 'o', 'R': 's', 'S': '^', 'G': '^'}
INK, MUTED, SURF = '#0b0b0b', '#52514e', '#ffffff'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#c9c8c2', 'axes.labelcolor': INK, 'xtick.color': MUTED, 'ytick.color': MUTED,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': SURF, 'axes.facecolor': SURF,
                     'axes.grid': True, 'grid.color': '#ecebe6', 'grid.linewidth': 0.6, 'savefig.dpi': 200})
T = pd.read_csv('table_E.csv')
R = json.load(open('results_5sites.json'))


def site_legend(ax, loc='upper left', arms=True):
    h = [Line2D([0], [0], marker='o', color=SC[s], lw=0, ms=7) for s in SITES]
    lab = SITES[:]
    if arms:
        h += [Line2D([0], [0], marker=MK[a], color=MUTED, mfc='none', lw=0, ms=7) for a in ['N', 'R', 'S']]
        lab += ['arm N', 'arm R', 'arm S/G']
    ax.legend(h, lab, frameon=False, fontsize=8, loc=loc, ncol=1)


# ---------- Figure 2: truth gradient
def fig_truth():
    d = T[T.basis == 'midday']
    fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for k, (col, lab) in enumerate([('truth_SM', 'True SM share of midday GPP variance (%)'), ('truth_VPD', 'True VPD share (%)')]):
        x = 0
        ticks, tl = [], []
        for s in SITES:
            g = d[d.site == s]
            for a in g.arm:
                v = 100 * g[g.arm == a][col].iloc[0]
                ax[k].bar(x, v, color=SC[s], alpha={'N': 0.35, 'R': 0.65}.get(a, 1.0), width=0.8)
                ax[k].text(x, v + 1.5, f'{v:.0f}' if v >= 1 else f'{v:.1f}', ha='center', fontsize=7, color=MUTED)
                ticks.append(x); tl.append(a); x += 1
            ax[k].text(x - 2, -14, s, ha='center', fontsize=8.5, color=INK)
            x += 0.8
        ax[k].set_xticks(ticks); ax[k].set_xticklabels(tl, fontsize=8)
        ax[k].set_title(lab, loc='left', fontsize=10)
        ax[k].set_ylim(0, None)
    ax[0].set_ylabel('% of variance')
    plt.tight_layout(); plt.subplots_adjust(bottom=0.16); plt.savefig('fig_5s/fig2_truth.png'); plt.close()


# ---------- Figure 3: LKIF vs truth (SM and VPD), both bases
def fig_lkif_truth():
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    for r, basis in enumerate(['midday', 'daily']):
        d = T[T.basis == basis]
        for c, drv in enumerate(['SM', 'VPD']):
            a = ax[r, c]
            for _, row in d.iterrows():
                key = R[f'{row.site}|{basis}'][row.arm]['raw'][drv]
                tr = max(100 * row[f'truth_{drv}'], 0.01)
                a.errorbar(tr, 100 * key['tau'], yerr=[[100 * (key['tau'] - key['lo'])], [100 * (key['hi'] - key['tau'])]],
                           fmt=MK[row.arm], color=SC[row.site], mfc=SC[row.site] if key['sig'] else 'white', ms=7, capsize=2, lw=1)
            a.axhline(0, color=MUTED, lw=0.8); a.set_xscale('log')
            a.set_xlabel(f'True {drv} share of midday GPP variance (%)'); a.set_ylabel(f'LKIF τ({drv}→GPP) (%)')
            a.set_title(f'{"abcd"[2*r+c]}  {drv}, {basis} drivers', loc='left', fontsize=10)
    site_legend(ax[0, 0])
    ax[0, 1].text(0.02, 0.02, 'filled = significant (95 % block bootstrap)', transform=ax[0, 1].transAxes, fontsize=8, color=MUTED)
    plt.tight_layout(); plt.savefig('fig_5s/fig3_lkif_vs_truth.png'); plt.close()


# ---------- Figure 4: persistence diagnostics and reverse flows (midday basis)
def fig_persistence():
    d = T[T.basis == 'midday']
    fig, ax = plt.subplots(2, 2, figsize=(11, 8.4))
    a = ax[0, 0]; w = 0.2
    cols = ['#2a78d6', '#e34948', '#eda100', '#52514e']
    for i, s in enumerate(SITES):
        k = R[f'{s}|midday']['N']['raw']
        for j, drv in enumerate(['SM', 'VPD', 'Rg', 'Ta']):
            a.bar(i + (j - 1.5) * w, k[drv]['phi_lag1'], width=w * 0.92, color=cols[j])
    a.set_xticks(range(5)); a.set_xticklabels(SITES, fontsize=8.5); a.set_ylabel('Lag-1 autocorrelation φ')
    a.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in cols], ['SM', 'VPD', 'Rg', 'Ta'], frameon=False, fontsize=8, ncol=4,
             loc='upper right')
    a.set_title('a  Driver memory (midday daily series)', loc='left', fontsize=10); a.set_ylim(0, 1.25)
    a = ax[0, 1]
    v = d[d.truth_VPD > 0.3]
    for _, row in v.iterrows():
        key = R[f'{row.site}|midday'][row.arm]['raw']['VPD']
        a.errorbar(row.r1_VPD + {'N': -0.008, 'R': 0, 'S': 0.008, 'G': 0.008}[row.arm], 100 * abs(key['tau']),
                   yerr=[[100 * max(0, abs(key['tau']) - min(abs(key['lo']), abs(key['hi'])) if key['sig'] else abs(key['tau']))], [100 * (max(abs(key['lo']), abs(key['hi'])) - abs(key['tau']))]],
                   fmt=MK[row.arm], color=SC[row.site], mfc=SC[row.site] if key['sig'] else 'white', ms=8, capsize=2, lw=1)
    a.set_xlabel('VPD lag-1 autocorrelation φ'); a.set_ylabel('|τ(VPD→GPP)| (%)')
    a.set_title('b  Arms where VPD explains >30 % of GPP variance', loc='left', fontsize=10)
    a.text(0.02, 0.95, 'true VPD share 35–66 % in all nine arms; filled = significant', transform=a.transAxes, fontsize=8, color=MUTED, va='top')
    a = ax[1, 0]
    for _, row in d.iterrows():
        a.scatter(100 * row.tau_SM, 100 * row.pw_SM, marker=MK[row.arm], color=SC[row.site], s=45)
    lim = 15
    a.plot([-2, lim], [-2, lim], color=MUTED, lw=0.8, ls='--'); a.axhline(0, color=MUTED, lw=0.6); a.axvline(0, color=MUTED, lw=0.6)
    a.set_xlim(-2, lim); a.set_ylim(-2, lim)
    a.set_xlabel('τ(SM→GPP), raw (%)'); a.set_ylabel('τ(SM→GPP) after prewhitening SM (%)')
    a.set_title('c  Removing SM memory removes the SM flow', loc='left', fontsize=10)
    site_legend(a, loc='upper left')
    a = ax[1, 1]
    x = 0; ticks, tl = [], []
    for s in SITES:
        g = d[d.site == s]
        for _, row in g.iterrows():
            key = R[f'{s}|midday'][row.arm]['raw']['Y->SM']
            a.bar(x, 100 * row.tau_rev, color=SC[s], alpha=1.0 if key['sig'] else 0.35, width=0.8)
            ticks.append(x); tl.append(row.arm); x += 1
        a.text(x - 2, -13.2, s, ha='center', fontsize=8)
        x += 0.8
    a.axhline(0, color=MUTED, lw=0.8); a.set_xticks(ticks); a.set_xticklabels(tl, fontsize=8); a.set_ylim(-10, 18)
    a.set_ylabel('τ(GPP→SM) (%)')
    a.set_title('d  Reverse flow, true value 0 everywhere (dark = significant)', loc='left', fontsize=10)
    plt.tight_layout(); plt.subplots_adjust(hspace=0.32); plt.savefig('fig_5s/fig4_persistence.png'); plt.close()


if __name__ == '__main__':
    fig_truth(); fig_lkif_truth(); fig_persistence(); print('figures written')
