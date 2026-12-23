# Model: CanVeg as used in this study

## Provenance, verified from code rather than citations

- **Upstream.** The study started from the public MATLAB CanVeg code by D.D. Baldocchi and colleagues, obtained as `CanVeg-main.zip`. This is a GitHub branch archive, presumably from github.com/baldocchi; the repository name and commit were not recorded. The archive's SHA-256 is `e3ac16801028de3218be9a7f0f51949f1247a73024b48f7f8884cff7422e6665`. It has 148 entries, the file dates are 2024-07-11, and it contains no licence file.
- **Not CanVeg2.** This is not the CanVeg2 code of Béland et al. (2026, *Global Change Biology*, doi:10.1111/gcb.70867). Only CanVeg2's hydraulic-safety function and its US-MMS parameter values were borrowed: Eqs 5–6 (Christoffersen et al. 2016), ψ50 = −2.35 MPa and a = 8. They were re-implemented in `fSMStress.m`. CanVeg2 applies this constraint after an optimal stomatal-conductance step. Here the multiplier scales the Ball–Berry slope of upstream CanVeg, and the residual conductance is left unchanged.
- **Interpreter.** All runs used GNU Octave 8.4.0. This version is written in every `.mat` header.

## Comparison of the final run directory with upstream

Line endings are ignored in this comparison. The archived run directory has 96 `.m` files:

- **55 files are identical to upstream.** They are not redistributed here; take them from upstream.
- **8 upstream files were modified.**
  - `Canveg.m`: 46 lines (configuration hook, site cases, generalised time step).
  - `fConcMatrix.m` and `fLeafPsHypoMatrix.m`: vectorised.
  - `DispCanveg_v2a.m`, `fRadTranCanopy_MatrixV2.m` and `fSKY_IR_v2.m`: small Octave and time-step patches.
  - `FiniteDifferenceMatrix.m`: one line.
  - `parameter_alfalfa.m`: demonstration-case paths.
- **33 files were added.**
  - Study-authored, included in `modifications/study_authored/`: `fSMStress.m`, `run_gen.m`, `run_mms.m`, `run_lambir.m`, `site_cfg.m`, the `make_dij_*.m` scripts, test and debug scripts, and the `stubs/` folder of no-op graphics functions for headless Octave.
  - Derived from upstream templates, withheld pending permission: `DispCanveg_vec.m`, `fSetSoil{GEN,Lambir,MMS,Pasoh}.m`, `parameter_{GEN,Lambir,MMS,Pasoh}.m`, `Canveg_pre_GEN.m`, `Canveg_baseline_patched.m`, and the `*_orig.m` reference copies.

## Two version facts that matter for reruns

1. **Lambir runs need the Lambir-stage `Canveg.m`.** The MY-LHP runs (17 November 2026) were made with an earlier `Canveg.m` whose SHA-256 starts `2371345876ff`. A later edit removed the `Dij=csvread(prm.Dij)` line from the `'Lambir'` case. The final `Canveg.m` therefore fails for MY-LHP with "'Dij' undefined", while it reproduces US-MMS and the three five-site forests exactly.
2. **US-MMS and MY-LHP jobs must pass the calibrated parameters explicitly**: `cv_cfg.vcopt=60; cv_cfg.kball=8` for US-MMS, and `45` and `8` for MY-LHP. `run_mms.m` and `run_lambir.m` do not read `calibration.json`. Without these settings the parameter-file defaults apply and GPP changes by up to 22 µmol m⁻² s⁻¹. The first, discarded batch of 322 persistence runs had exactly this problem.

## Fresh reruns made during the audit

The reruns used Ubuntu 24.04 with `octave` 8.4.0-1build5. All four were bit-identical to the archived runs for GPP, LE, H, NEE and Rnet.

| Job | Wall time |
|---|---|
| FR-Pue arm R, base, 2016 | 56 s |
| FR-Pue arm S, VPD-climatology intervention, 2016 | 69 s |
| US-MMS arm G, base, 2012 | 22 s |
| MY-LHP arm S, SM-climatology intervention, 2016 | 100 s |

## Rebuilding the run directory once permission is granted

1. Unpack the upstream archive and check its SHA-256.
2. Copy in `modifications/study_authored/*` and the withheld derived files. Each derived file must match the SHA-256 listed in `documentation/file_provenance_map.csv`.
3. Add the site inputs: dispersion matrices `Dij_*.csv` and leaf-area profiles `prof_*.csv` and `*_LAI_omega_profile.csv`. Who owns the lidar-derived profiles still has to be confirmed.
4. Add the forcing folders `met/`, `met_mms/` and `met_s5/`.
5. Run `python experiments/make_jobs.py > jobs.txt`, then `python experiments/run_jobs.py jobs.txt 2`.
