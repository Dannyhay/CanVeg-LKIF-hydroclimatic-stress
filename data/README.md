# Data

The data fall into four categories, each with its own redistribution terms.

| Category | Location | Redistribution |
|---|---|---|
| Raw observations: FLUXNET ONEFlux v1.3 r1 products | not included; retrieve them (below) | Licensed CC BY 4.0, but not mirrored here. Users fetch them from the hubs so that download-logging and attribution work. |
| Processed model forcing: `met*/` CSVs, including interventions and persistence variants | separate deposit (`LARGE_FILES.md`) | Allowed under CC BY 4.0 with attribution to the five products |
| Model outputs (`out*/` `.mat`) | separate deposit (`LARGE_FILES.md`) | The authors' own; their choice |
| Derived statistical results | `data/derived/`, `results/` | The authors' own; small |

## FLUXNET products used

All five products were downloaded on **2026-08-29** with FLUXNET Shuttle 0.3.8 (github.com/fluxnet/shuttle, commit `028818791fef116db03e97f3f6b0aebdf1a89e90`). Each archive matched the size reported by its hub and passed a ZIP CRC test. The SHA-256 checksums below were re-verified on 2026-12-23.

| Site | Product | Persistent identifier | SHA-256 |
|---|---|---|---|
| MY-LHP | JPF_MY-LHP_FLUXNET_2009-2019_v1.3_r1.zip | hdl:11676/ug2smfKpeFuNSWo-g_LKn8R4 | ba0dac99f2a9785b8d496a3e83f2ca9fc478263d7d6a982398b2f5019e9adcb9 |
| US-MMS | AMF_US-MMS_FLUXNET_1999-2023_v1.3_r1.zip | doi:10.17190/AMF/1854369 | 80ec1c3ce58737bee549bb7eff721dadd58d006cb7916517e8953167bda961ef |
| GF-Guy | ICOS_GF-Guy_FLUXNET_2017-2024_v1.3_r1.zip | hdl:11676/3jDZZoDeBw29TRwEqPKQozcn | de30d96680de070dbd4d1c04a8f290a33727d79a19d8ccd06822d17b4cfdf665 |
| FR-Pue | ICOS_FR-Pue_FLUXNET_2000-2025_v1.3_r1.zip | hdl:11676/HaC9deo1SSLTZxUtYYJcdLAd | 1da0bd75ea354922d367152d61825c74b01d3950f05e7fa22deef25bcec8e0d8 |
| FI-Hyy | ICOS_FI-Hyy_FLUXNET_1997-2025_v1.3_r1.zip | hdl:11676/oIJ9cFYf8Q0e9nfMRRS-90vM | a0827d70561ff10d1ef677cc4514bef74bcc77c66862a6d28b2d1845c8467cc6 |

Full citations, principal investigators, coverage, the soil-moisture columns used and the measured fraction of soil moisture are in `documentation/Dataset_Inventory.csv`.

### What the release is called

"FLUXNET2025" is not a formal release name. These are the per-site FLUXNET (ONEFlux v1.3, release r1) products that the hubs exposed on 29 August 2026. Their processing dates differ: GF-Guy was processed on 2026-01-17 with ONEFlux 1.3.4-rc, and FI-Hyy and FR-Pue on 2026-08-02 with 1.3.5-rc. Cite each product individually.

### Required attribution (from each product's DATA_POLICY_LICENSE_AND_INSTRUCTIONS.txt, version 20251226)

1. Cite each site product in the reference list, with its PID or DOI.
2. Include in the acknowledgements: "FLUXNET data products were produced and harmonized by eddy covariance regional networks and data processing centers, including AmeriFlux, ChinaFlux, European Fluxes Database, ICOS, JapanFlux, KoFlux, OzFlux, SAEON, and TERN. These products also include a modified version of ERA5 hourly data provided by the Copernicus Climate Change Service."
   - For AmeriFlux (US-MMS), add: "Funding for the AmeriFlux data service was provided by the U.S. Department of Energy Office of Science."
   - For JapanFlux (MY-LHP), cite the ESSD data paper whose DOI is given in the licence file (doi:10.5194/essd-17-3807-2025).
3. In the data availability section, state: "The FLUXNET data products used in this work were downloaded from the FLUXNET Shuttle on 29 August 2026."

### Retrieval and reconstruction

```sh
# 1. Download the five products (FLUXNET Shuttle or the hub portals), then check them against the table above
shasum -a 256 -c fluxnet_sha256.txt
# 2. Extract the variables used
python data/download_scripts/extract_fluxnet_s5.py ICOS_FI-Hyy_FLUXNET_1997-2025_v1.3_r1.zip data/raw/FI-Hyy   # likewise FR-Pue, GF-Guy
python data/download_scripts/extract_fluxnet_lhp.py JPF_MY-LHP_FLUXNET_2009-2019_v1.3_r1.zip
python data/download_scripts/extract_fluxnet_mms.py AMF_US-MMS_FLUXNET_1999-2023_v1.3_r1.zip
# 3. Build the forcing and interventions
python preprocessing/build_met_gen.py FI-Hyy data/raw/FI-Hyy_HH.csv.gz <run_dir>/met_s5    # likewise FR-Pue, GF-Guy
python preprocessing/build_met_lambir.py ; python preprocessing/build_met_mms.py ; python preprocessing/build_vpdperm_mms.py
```

The forcing builders in step 3 were run once, during the original study. In this audit, the archived forcing files were **not** regenerated from the zips; that is an open step listed in `documentation/Missing_Files_and_Issues.md`. Instead, the model outputs were checked against forcing files whose provenance is recorded.

## Preprocessing as implemented

The Methods should match these settings, which are taken from the code.

- **Midday window.** Model and forcing intervals that start at or after 10:00 and end at or before 14:00 local standard time: 8 half-hours, or 4 hours at US-MMS. Daily SM is the 24-hour mean.
- **Root-zone SM.**
  - MY-LHP: probes 1–4 at 0.1, 0.3, 0.6 and 1.0 m, thickness-weighted 0.2/0.25/0.35/0.4.
  - GF-Guy: probes 1–3, weighted 0.15/0.35/0.5.
  - FR-Pue: probes 2–4, equal weights.
  - FI-Hyy: probes 2–5, equal weights. Before 2019 these are TDR probes at 0.09, 0.33, 0.51 and 0.65 m.
  - US-MMS: the single probe SWC_F_MDS_1.
- **Gap-filled values are used as is.** All series are FLUXNET `_F` or `_F_MDS` fields, and quality flags are not applied. Part of the root-zone SM is gap-filled rather than measured, as the measured fractions in `documentation/Dataset_Inventory.csv` show. In particular, US-MMS 2018 and FI-Hyy 2004 are 0 % measured.
- **Friction velocity.** Gaps are filled with u* = k·WS, with k fitted by least squares through the origin for each site.
- **CO₂.** Gaps are interpolated up to 48 hours, then filled with the monthly mean, otherwise 400 ppm.
- **Soil temperature.** TS_F_MDS_1 is used where it covers more than 95 % of the record. Otherwise the 7-day running mean of air temperature minus 1.5 K is used, at MY-LHP and FR-Pue.
- **Vapour pressure.** e_air = max(e_s(T_a) − VPD, 0.05 kPa) in every forcing variant.
- **Interventions.**
  - smclim: SM replaced by its day-of-year climatology, smoothed over 31 days.
  - vpdclim: VPD replaced by its day-of-year × time-of-day climatology, also smoothed over 31 days; T_a is held and e_air recomputed.
  - Both climatologies are built from the study years only.
- **Remaining missing rows** are forward- or back-filled. The counts per year are in `configurations/forcing_logs/*_metlog.json`.
- **Seasons.** MY-LHP and GF-Guy all year; US-MMS June–September; FR-Pue April–October; FI-Hyy May–September. Tendencies never cross a season or year boundary.

## Not to redistribute

The FLUXNET Shuttle snapshot CSV contains PI names and e-mail addresses. It is kept out of this repository.
