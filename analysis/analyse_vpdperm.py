import os
"""Addendum F analysis: US-MMS VPD persistence manipulation (prereg_F_vpd_persistence.md)."""
import numpy as np, pandas as pd, scipy.io as sio, json, os, glob
from scipy.stats import spearmanr
import analyse_5sites as A
from lkif import lkif_pooled
os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))
YEARS = range(2000, 2024)


def es(T):
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def midday(variant, run_variant=None):
    run_variant = run_variant or variant
    g, rows = [], []
    for y in YEARS:
        met = np.loadtxt(f'met_mms/mms_{variant}_{y}.csv', delimiter=',')
        o = sio.loadmat(f'out_mms/MR_{run_variant}_{y}.mat', squeeze_me=True, struct_as_record=False)['out']
        idx = A.stamp(met, y, 1.0); m = A.midday_mask(met, 1.0)
        d = pd.DataFrame({'Y': np.asarray(o.GPP, float), 'VPD': es(met[:, 2]) - met[:, 4], 'Rg': met[:, 3], 'Ta': met[:, 2], 'SM': met[:, 11], 'mid': m}, index=idx)
        rows.append(d)
    d = pd.concat(rows); day = d.index.normalize()
    mid = d[d.mid].groupby(day[d.mid])[['Y', 'VPD', 'Rg', 'Ta']].mean()
    mid['SM'] = d.groupby(day).SM.mean()
    return mid


ref = midday('base')
held = midday('vpdclim')            # VPD-held reference (same climatology for every trajectory)
an = lambda x: x - x.groupby(x.index.dayofyear).transform('mean')
vclim = held.VPD


def stats(tag, mid):
    D = mid.Y - held.Y.reindex(mid.index)
    va = mid.VPD - vclim.reindex(mid.index)
    segs = A.segments(mid, A.NAMES)
    T, tau, Am, Z = A.flows(segs)
    C = np.cov(np.concatenate(segs).T)
    lo, hi = A.boot(segs, nboot=500)
    j = A.NAMES.index('VPD')
    phi = A.lag1([v.values[:, None] for _, v in va.groupby(va.index.year)], 0)
    return dict(tag=tag, phi_achieved=phi, vpd_anom_sd=float(va.std()),
                r_SM=float(np.corrcoef(va, an(mid.SM))[0, 1]), r_Ta=float(np.corrcoef(va, an(mid.Ta))[0, 1]), r_Rg=float(np.corrcoef(va, an(mid.Rg))[0, 1]),
                S_VPD=float(D.var() / mid.Y.var()), mean_D=float(D.mean()), hi_D=float(D[va > va.quantile(0.9)].mean()),
                tau=float(tau[j, 0]), lo=float(lo[j, 0]), hi=float(hi[j, 0]), sig=bool(lo[j, 0] > 0 or hi[j, 0] < 0),
                T=float(T[j, 0]), a=float(Am[0, j]), cratio=float(C[0, j] / C[0, 0]), Z=float(Z[0, 0]),
                tau_SM=float(tau[1, 0]), tau_Rg=float(tau[3, 0]), tau_Ta=float(tau[4, 0]))


rows = [stats('original', ref)]
if len(glob.glob('out_mms/MR_vcap_*.mat')) == 24:
    rows.append(stats('vcap', midday('vcap')))
for tag in sorted({os.path.basename(f).split('_')[1] for f in glob.glob('out_mms/MR_v[pt]p*_2023.mat')}):
    if len(glob.glob(f'out_mms/MR_{tag}_*.mat')) < 24:
        continue
    rows.append(stats(tag, midday(tag)))
    print(rows[-1]['tag'], round(rows[-1]['phi_achieved'], 3), round(100 * rows[-1]['S_VPD'], 1), round(100 * rows[-1]['tau'], 2), rows[-1]['sig'], flush=True)
df = pd.DataFrame(rows); df['design'] = df.tag.str[:2].replace({'or': 'orig', 'vc': 'cap'})
df.to_csv('results_vpdperm.csv', index=False)
sc = {}
S0 = df[df.tag == 'vcap'].S_VPD.iloc[0] if (df.tag == 'vcap').any() else df.S_VPD.iloc[0]
for des, sub in [('A', df[df.design.isin(['cap', 'vp'])]), ('B', df[df.design.isin(['cap', 'vt'])]), ('all', df)]:
    sc[des] = dict(n=len(sub), F1_maxrel=float((sub.S_VPD / S0 - 1).abs().max()), F1=bool(((sub.S_VPD / S0 - 1).abs() <= 0.25).all()),
                   F2_rho_tau=float(spearmanr(sub.phi_achieved, sub.tau.abs()).correlation), F2_rho_T=float(spearmanr(sub.phi_achieved, sub['T'].abs()).correlation),
                   F2=bool(spearmanr(sub.phi_achieved, sub.tau.abs()).correlation > 0.6 and spearmanr(sub.phi_achieved, sub['T'].abs()).correlation > 0.6))
    hiP = sub[sub.tag.str.contains('p85')]
    sc[des]['F3_sig_at_p85'] = f"{int(hiP.sig.sum())}/{len(hiP)}"
    r0 = df[df.tag == 'vcap'].iloc[0] if (df.tag == 'vcap').any() else df.iloc[0]
    sc[des]['F4_max_change_rTa_rRg'] = float(max((sub.r_Ta - r0.r_Ta).abs().max(), (sub.r_Rg - r0.r_Rg).abs().max()))
json.dump(sc, open('scores_F.json', 'w'), indent=1)
pd.set_option('display.width', 220)
print(df[['tag', 'phi_achieved', 'r_Ta', 'r_Rg', 'r_SM', 'S_VPD', 'mean_D', 'hi_D', 'tau', 'lo', 'hi', 'sig', 'T', 'a', 'cratio', 'Z']].round(3).to_string(index=False))
print(json.dumps(sc, indent=1))
