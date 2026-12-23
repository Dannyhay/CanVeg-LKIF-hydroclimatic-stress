import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
fig, ax = plt.subplots(figsize=(11, 4.6)); ax.set_xlim(0, 11); ax.set_ylim(0, 4.6); ax.axis('off')
INK, MUTED = '#0b0b0b', '#52514e'
def box(x, y, w, h, title, body, fc):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.12', fc=fc, ec='none'))
    ax.text(x + 0.15, y + h - 0.22, title, fontsize=10.5, weight='bold', color=INK, va='top')
    ax.text(x + 0.15, y + h - 0.62, body, fontsize=8.8, color=INK, va='top', linespacing=1.45)
def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=14, color=MUTED, lw=1.3))
box(0.1, 1.2, 2.2, 2.4, 'Tower forcing', 'FLUXNET2025, 5 forests\nMY-LHP, GF-Guy (tropical)\nUS-MMS (temperate)\nFR-Pue (Mediterranean)\nFI-Hyy (boreal)', '#eef2ee')
box(2.8, 1.2, 2.3, 2.4, 'CanVeg worlds', 'multilayer canopy model\narm N: SM stress off\narm R: realistic retention\narm S/G: strong retention\n(stomatal slope × f(ψleaf))', '#eef2ee')
box(5.6, 2.5, 2.4, 1.9, 'Interventions', 'base run\nSM held at climatology\nVPD held at climatology\n→ true shares S_SM, S_VPD', '#e6eefa')
box(5.6, 0.2, 2.4, 1.9, 'LKIF on base run', 'midday daily GPP, SM, VPD,\nRg, Ta; multivariate τ,\n30-day block bootstrap', '#fbeaea')
box(8.5, 1.2, 2.4, 2.4, 'Verification', 'τ vs truth: ranking,\nfalse positives, misses,\nsign, reverse flows\nPersistence: φ, τ*,\nsurrogates, prewhitening', '#eef2ee')
arrow(2.3, 2.4, 2.8, 2.4); arrow(5.1, 2.8, 5.6, 3.3); arrow(5.1, 2.0, 5.6, 1.2); arrow(8.0, 3.3, 8.5, 2.8); arrow(8.0, 1.2, 8.5, 2.0)
plt.tight_layout(); plt.savefig('fig_5s/fig1_design.png', dpi=200); print('ok')
