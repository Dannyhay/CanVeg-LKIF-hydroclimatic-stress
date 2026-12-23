# Repository structure, execution order and expected outputs

This describes `CanVeg-LKIF-hydroclimatic-stress/`. The mapping from every file back to its original location, with checksums, is in `documentation/file_provenance_map.csv`.

```text
CanVeg-LKIF-hydroclimatic-stress/
├── README.md  CITATION.cff  LICENSE (MIT, code)  LICENSE-DATA.md (CC BY 4.0, data and docs)  CHANGELOG.md
├── requirements.txt  environment.yml  Makefile
├── model/
│   ├── README.md                  provenance, version facts, rebuild steps
│   └── modifications/study_authored/   fSMStress.m, run_gen.m, run_mms.m, run_lambir.m, site_cfg.m,
│                                       make_dij_*.m, test_*.m, debug scripts, stubs/ (no-op graphics)
│       (upstream-derived files: PRIVATE archive only, pending permission)
├── configurations/   anchors.json (retention curves), calibration.json (Vcmax25, slope), forcing_logs/*.json
├── data/
│   ├── README.md          FLUXNET products, PIDs, checksums, attribution, preprocessing as implemented
│   ├── LARGE_FILES.md     forcing and model-output archives for separate deposit (sizes, SHA-256)
│   ├── download_scripts/  extract_fluxnet_{s5,lhp,mms}.py
│   └── derived/           midday_<site>.csv (original), audit_midday_<site>.csv (independent, + vpdclim VPD)
├── preprocessing/        build_met_lambir.py, build_met_mms.py, build_met_gen.py, build_vpdperm_mms.py
├── experiments/          make_jobs.py (1,098 job lines), run_jobs.py (Octave pool)
├── information_flow/     lkif.py (original estimator and bootstrap)
├── analysis/             analyse_5sites.py, analyse_review.py, analyse_hourly.py, analyse_vpdperm.py,
│   │                     analyse_vpdperm_contrast.py, score_E.py, score_calib_s5.py
│   └── multiscale/       analyse_multiscale.py, analyse_multiscale_checks.py, analyse_multiscale_exact.py, lkif.py
├── figures/              fig1_design.py, figures_5sites.py, figures_review.py, fig_vpdperm.py,
│                         fig_multiscale_paper.py, fig_anomaly_vs_raw.py, fig_multiscale.py
├── results/daily/        frozen outputs of the original scripts (JSON/CSV)
├── results/multiscale/   frozen Addendum G outputs
├── supplementary/        preregistration/ (7 files), addenda/ (results notes)
├── tests/test_smoke.py
├── reproducibility/
│   ├── audit_lib.py  audit_daily_claims.py  audit_contrasts.py  audit_from_model_outputs.py
│   ├── audit_outputs/    independent recomputations (CSV)
│   ├── fresh_reruns/     four Octave reruns (.mat), bit-identical to the archive
│   (original_scripts/: verbatim originals with machine paths - PRIVATE archive; checksums in file_provenance_map.csv)
├── external_additions/README.md   Figure 10, analytical model (mapped, not included)
└── documentation/        Software_Inventory.csv, Dataset_Inventory.csv, Figure_Reproduction_Map.csv,
                          file_provenance_map.csv, and the audit reports
```

The suggested `configurations/` folder holds only parameters. The site-specific Octave settings live in `model/modifications/study_authored/site_cfg.m` and the `run_*.m` files, because that is where the original code reads them.

## 1. Setup

```sh
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt   # or: conda env create -f environment.yml
make smoke          # 4 tests, < 1 min: LKIF synthetic test, original vs independent estimator, derived-table equality, quick claims
```

## 2. Paths and commands

The run times below were measured in the audit environment (2 vCPU).

| Step | Command | Inputs | Outputs | Time |
|---|---|---|---|---|
| Daily headline claims | `make audit-daily` | `data/derived/audit_midday_*.csv` | `reproducibility/audit_outputs/rerun/daily_claims.json`, `daily_flows_and_benchmarks.csv` | 10 s |
| Hydraulic contrasts | `make audit-contrasts NSEED=10` | as above | `hydraulic_contrasts.csv` | ~45 s per seed |
| From model outputs | `make audit-full RUN_DIR=<dir>` | `<dir>/met*`, `<dir>/out*` (from `data/LARGE_FILES.md`) | `audit_midday_*.csv`, `multiscale_flows.csv` | 40 s |
| Original analyses | `make analyse RUN_DIR=<dir>` | as above, plus tower subsets in `CANVEG_TOWER_DIR` | `results_5sites.json`, `results_review.json`, `results_multiscale.*`, `scores_*.json` | ~1 h (bootstraps); not run in the audit |
| Figures | run each script in `figures/` from the run directory after the analyses | `results/*` | PNGs: Figs 1–9 and A1–A4 (mapping in `Figure_Reproduction_Map.csv`) | minutes |
| Model | `make simulate RUN_DIR=<dir>` | full model (`model/README.md`), forcing | `out*/…mat` | 20–100 s per run; 1,098 runs, ~10–15 CPU-h |
| Forcing | `preprocessing/*.py` (see `data/README.md`) | FLUXNET zips | `met*/…csv` | minutes; not regenerated in the audit |

## 3. Order of execution for a full rebuild

1. Retrieve FLUXNET.
2. Extract the variables (`data/download_scripts`).
3. Build the forcing (`preprocessing`).
4. Calibrate: grid over Vcmax25 and slope (`analysis/score_calib_s5.py`; the earlier Lambir and MMS calibrations are in the private archive).
5. Make the jobs (`experiments/make_jobs.py`).
6. Simulate (`experiments/run_jobs.py`).
7. Run `analysis/analyse_5sites.py`, which writes `data/derived/midday_*.csv` and `results_5sites.json`.
8. Run `analysis/score_E.py`.
9. Run `analysis/analyse_review.py`.
10. Run `analysis/analyse_vpdperm.py` and `analyse_vpdperm_contrast.py`.
11. Run `analysis/multiscale/analyse_multiscale.py` and its checks.
12. Make the figures.
13. Run `reproducibility/*`.

## 4. Figure scripts

| Figures | Script |
|---|---|
| 1 | `fig1_design.py` |
| 2, 3, A2 | `figures_5sites.py` |
| 4, 5, 6, 9, A1 | `figures_review.py` |
| 7 | `fig_vpdperm.py` |
| 8, A3 | `fig_multiscale_paper.py` |
| A4 | `fig_anomaly_vs_raw.py` |
| 10 | external (`external_additions/README.md`) |

The EMS figure files are resized copies of these outputs.

## 5. Environment variables

| Variable | Meaning |
|---|---|
| `CANVEG_RUN_DIR` | run directory (originally `/home/claude/cvrun`) |
| `CANVEG_TOWER_DIR` | folder with `lambir/MY-LHP_HH_subset.csv` and `mms/US-MMS_HR_subset.csv` |

## 6. Archive contents (checked after zipping)

The public candidate excludes:
- upstream and upstream-derived model files;
- lidar canopy profiles and dispersion matrices;
- FLUXNET raw data and the Shuttle snapshot (which contains PI e-mail addresses);
- private correspondence and review files;
- the EMS manuscript sources;
- caches.

See `Missing_Files_and_Issues.md`.
