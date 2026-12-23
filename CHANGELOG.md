# Changelog

## Unreleased — 2026-12-24
- Licences chosen: MIT for code (`LICENSE`), CC BY 4.0 for data, results and documentation (`LICENSE-DATA.md`); `CITATION.cff` and README updated.

## 0.9.0-rc1 — 2026-12-23 (audit snapshot; unreleased)
Assembled from the original research directories during the EMS reproducibility audit. Originals untouched.

### Portable adaptations (verbatim originals in the private archive under `reproducibility/original_scripts/`; SHA-256 of both in `documentation/file_provenance_map.csv`)
- `os.chdir('/home/claude/cvrun')` → `os.chdir(os.environ.get('CANVEG_RUN_DIR', '.'))` in analysis, figure,
  preprocessing and experiment scripts (the original runs used a container directory `/home/claude/cvrun`).
- Tower-subset path `/mnt/user-data/uploads/.../CanVeg/` → `CANVEG_TOWER_DIR` (default `data/raw/`) in `analysis/analyse_5sites.py`.
- No change to seeds, parameters, windows, thresholds or estimators.

### Added
- `reproducibility/`: independent re-implementation (`audit_lib.py`) and audit scripts; audit outputs; four fresh CanVeg reruns.
- `data/derived/audit_midday_<site>.csv`: independently extracted daily tables (identical to the originals, plus the
  midday VPD of the VPD-climatology forcing needed for the high-VPD analysis).
- `experiments/make_jobs.py`: reconstructed job lines (verified against `out.cfg` stored in all 1,123 archived outputs).
- Documentation, inventories, figure map, tests, Makefile, CITATION.cff, licence placeholder.

### Known issues carried over (not fixed, by design)
- `data/download_scripts/extract_fluxnet_mms.py` docstring names the MY-LHP zip; the US-MMS source is
  `AMF_US-MMS_FLUXNET_1999-2023_v1.3_r1.zip`.
- Final `Canveg.m` cannot run MY-LHP (missing `Dij` read in the `'Lambir'` case); see `model/README.md`.
- Site-file comments call the source "FLUXNET2025"; see `data/README.md` for the exact product names.
