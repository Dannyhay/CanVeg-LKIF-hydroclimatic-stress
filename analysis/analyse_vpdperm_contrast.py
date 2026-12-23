import os
"""Addendum F follow-up (exploratory, post-review): uncertainty of the CHANGE in VPD flow between
persistence treatments at US-MMS.

Two uncertainty sources, reported separately:
  (1) finite record: paired bootstrap over whole years (season segments), the SAME draws for every trajectory,
      so each replicate gives a treatment contrast on identical days;
  (2) ordering (design): spread across the independent reorderings (seeds) within a target.
Contrast = mean over seeds at the highest target minus mean over seeds at the lowest target, for
signed tau, |tau|, T, a, the covariance ratio and S_VPD. Also the slope of signed tau on achieved
persistence across all trajectories in a design.
"""
import numpy as np, pandas as pd, json, glob, os, sys
sys.argv = sys.argv[:1]
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
import analyse_5sites as A
from lkif import lkif_pooled
import importlib.util
spec = importlib.util.spec_from_file_location('vp', 'analyse_vpdperm.py')
# reuse midday() and the VPD-held reference without re-running the full analysis
src = open('analyse_vpdperm.py').read().split('rows = [stats(')[0]
ns = {}
exec(compile(src, 'analyse_vpdperm_head', 'exec'), ns)
midday, held = ns['midday'], ns['held']

tags = sorted({os.path.basename(f).split('_')[1] for f in glob.glob('out_mms/MR_v[pt]p*_2023.mat')})
mids = {'vcap': midday('vcap')}
for t in tags:
    mids[t] = midday(t)
J = A.NAMES.index('VPD')

# common valid days so every trajectory has identical segments
ok = None
for m in mids.values():
    o = np.isfinite(m[A.NAMES].values).all(1)
    ok = o if ok is None else ok & o
idx = list(mids.values())[0].index
for k in mids:
    m = mids[k].copy(); m.loc[~ok, A.NAMES] = np.nan; mids[k] = m
segs = {k: A.segments(m, A.NAMES) for k, m in mids.items()}
L = [len(s) for s in segs['vcap']]
assert all([len(s) for s in v] == L for v in segs.values())


def metrics(Xs, mid=None):
    T, tau = lkif_pooled(Xs)
    _, _, Am, _ = A.flows(Xs)
    C = np.cov(np.concatenate(Xs).T)
    return dict(tau=tau[J, 0], abstau=abs(tau[J, 0]), T=T[J, 0], a=Am[0, J], cratio=C[0, J] / C[0, 0])


def svpd(mid):
    D = mid.Y - held.Y.reindex(mid.index)
    return float(D.var() / mid.Y.var())


full = {k: metrics(segs[k]) for k in segs}
for k in full:
    full[k]['S_VPD'] = svpd(mids[k])
phi = pd.read_csv('results_vpdperm.csv').set_index('tag').phi_achieved

# paired block bootstrap
NB = 1000
rng = np.random.default_rng(7)
boot = {k: [] for k in segs}
for b in range(NB):
    draws = rng.integers(0, len(L), len(L))      # whole season segments (years), same draw for every trajectory
    for k in segs:
        boot[k].append(metrics([segs[k][i] for i in draws]))
boot = {k: pd.DataFrame(v) for k, v in boot.items()}

design = {'A': ('vpp', ['00', '30', '60', '85'], 3), 'B': ('vtp', ['00', '50', '85', '95'], 2)}
out = {}
for d, (pre, targets, nseed) in design.items():
    grp = {t: [f'{pre}{t}s{s}' for s in range(1, nseed + 1)] for t in targets}
    lo_t, hi_t = targets[0], targets[-1]
    res = {}
    for m in ['tau', 'abstau', 'T', 'a', 'cratio']:
        hi_full = np.mean([full[k][m] for k in grp[hi_t]]); lo_full = np.mean([full[k][m] for k in grp[lo_t]])
        bdiff = np.mean([boot[k][m] for k in grp[hi_t]], 0) - np.mean([boot[k][m] for k in grp[lo_t]], 0)
        hs = np.array([full[k][m] for k in grp[hi_t]]); ls = np.array([full[k][m] for k in grp[lo_t]])
        se_order = float(np.sqrt(hs.var(ddof=1) / len(hs) + ls.var(ddof=1) / len(ls)))
        res[m] = dict(low=float(lo_full), high=float(hi_full), diff=float(hi_full - lo_full),
                      ci_record=[float(x) for x in np.percentile(bdiff, [2.5, 97.5])], boot_median=float(np.median(bdiff)), se_ordering=se_order,
                      seeds_low=[float(x) for x in ls], seeds_high=[float(x) for x in hs])
    hs = np.array([full[k]['S_VPD'] for k in grp[hi_t]]); ls = np.array([full[k]['S_VPD'] for k in grp[lo_t]])
    res['S_VPD'] = dict(low=float(ls.mean()), high=float(hs.mean()), diff=float(hs.mean() - ls.mean()),
                        se_ordering=float(np.sqrt(hs.var(ddof=1) / len(hs) + ls.var(ddof=1) / len(ls))))
    # slope of signed tau on achieved phi across all trajectories of the design
    ks = [k for t in targets for k in grp[t]]
    x = np.array([phi[k] for k in ks]); yfull = np.array([full[k]['tau'] for k in ks])
    slope = float(np.polyfit(x, yfull, 1)[0])
    bs = [np.polyfit(x, np.array([boot[k]['tau'].iloc[b] for k in ks]), 1)[0] for b in range(NB)]
    # ordering-only uncertainty: jackknife over seed index
    res['slope_tau_per_phi'] = dict(value=slope, ci_record=[float(v) for v in np.percentile(bs, [2.5, 97.5])])
    # contrasts of each target against the capped original order
    res['vs_vcap'] = {t: dict(dtau=float(np.mean([full[k]['tau'] for k in grp[t]]) - full['vcap']['tau']),
                              ci_record=[float(v) for v in np.percentile(np.mean([boot[k]['tau'] for k in grp[t]], 0) - boot['vcap']['tau'], [2.5, 97.5])])
                      for t in targets}
    res['targets'] = [lo_t, hi_t]; res['phi_low'] = float(np.mean([phi[k] for k in grp[lo_t]])); res['phi_high'] = float(np.mean([phi[k] for k in grp[hi_t]]))
    out[d] = res
out['n_days'] = int(sum(L)); out['nboot'] = NB
json.dump(out, open('results_vpdperm_contrast.json', 'w'), indent=1)
for d in 'AB':
    r = out[d]
    print(d, 'phi', round(r['phi_low'], 2), '->', round(r['phi_high'], 2))
    for m in ['tau', 'abstau', 'T', 'a', 'cratio', 'S_VPD']:
        x = r[m]
        print(f"  {m:7s} {x['low']:+.4f} -> {x['high']:+.4f}  diff {x['diff']:+.4f}  CI_rec {x.get('ci_record')}  se_ord {x['se_ordering']:.4f}")
    print('  slope', r['slope_tau_per_phi'])
    print('  vs vcap', r['vs_vcap'])
