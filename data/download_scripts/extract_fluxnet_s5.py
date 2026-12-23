import sys, zipfile, pandas as pd, re
z, out = sys.argv[1], sys.argv[2]
Z = zipfile.ZipFile(z)
hh = [n for n in Z.namelist() if 'FLUXMET_HH' in n][0]
bif = [n for n in Z.namelist() if n.endswith('.csv') and '_BIF_' in n][0]
cols = pd.read_csv(Z.open(hh), nrows=0).columns
want = [c for c in cols if c in ('TIMESTAMP_START','TA_F','VPD_F','SW_IN_F','LW_IN_F','PA_F','P_F','WS_F','USTAR','CO2_F_MDS','NETRAD','G_F_MDS',
        'GPP_DT_VUT_REF','GPP_NT_VUT_REF','LE_F_MDS','H_F_MDS','NEE_VUT_REF_QC','LE_F_MDS_QC','RH','PPFD_IN')
        or re.match(r'^(SWC|TS)_F_MDS_\d+$', c)]
parts = [c[c.notna().any(axis=1)] if False else c for c in pd.read_csv(Z.open(hh), usecols=want, chunksize=200000, na_values=[-9999])]
d = pd.concat(parts); d.to_csv(out + '_HH.csv.gz', index=False, float_format='%.5g')
open(out + '_BIF.csv', 'wb').write(Z.read(bif))
print(out, d.shape, d.TIMESTAMP_START.iloc[0], d.TIMESTAMP_START.iloc[-1])
