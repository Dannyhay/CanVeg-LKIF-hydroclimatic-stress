"""Extract the hourly US-MMS FLUXNET (ONEFlux v1.3) variables needed to force and evaluate CanVeg.
Source: fluxnet-2025/archives/JPF_MY-LHP_FLUXNET_2009-2019_v1.3_r1.zip (FLUXMET_HR). 17 Nov 2026."""
import zipfile, pandas as pd, numpy as np, sys, os
z = sys.argv[1]
cols = ['TIMESTAMP_START','TA_F','TA_F_QC','SWC_F_MDS_1_QC','TS_F_MDS_2','SW_IN_F','SW_IN_F_QC','VPD_F','VPD_F_QC','WS_F','PA_F','USTAR','CO2_F_MDS','CO2_F_MDS_QC',
        'P_F','SWC_F_MDS_1','SWC_F_MDS_2','SWC_F_MDS_3','SWC_F_MDS_4','SWC_F_MDS_1_QC','SWC_F_MDS_2_QC','SWC_F_MDS_3_QC','SWC_F_MDS_4_QC',
        'LE_F_MDS','LE_F_MDS_QC','H_F_MDS','H_F_MDS_QC','LE_CORR','H_CORR','NEE_VUT_REF','NEE_VUT_REF_QC','GPP_NT_VUT_REF','GPP_DT_VUT_REF',
        'NETRAD','G_F_MDS','TS_F_MDS_1','LW_IN_F','LW_OUT','SW_OUT']
with zipfile.ZipFile(z) as f:
    name = [n for n in f.namelist() if 'FLUXMET_HR' in n][0]
    hdr = pd.read_csv(f.open(name), nrows=0).columns
    use = [c for c in cols if c in hdr]
    print('missing:', [c for c in cols if c not in hdr])
    d = pd.read_csv(f.open(name), usecols=use, na_values=[-9999, -9999.0])
d.to_csv('US-MMS_HR_subset.csv', index=False)
print(d.shape)
t = pd.to_datetime(d.TIMESTAMP_START.astype(str), format='%Y%m%d%H%M')
print(t.min(), t.max())
for c in use[1:]:
    print(f'{c:18s} valid={d[c].notna().mean():.3f} mean={d[c].mean():.3g}')
