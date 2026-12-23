# CanVeg-LKIF-hydroclimatic-stress

Code, configuration, derived data and verification records for

> Siddique, F., Aftab, R. (equal first authors) and Hagan, D.F.T. *Evaluating information flow as a measure of forest responses to hydroclimatic stress.* Submitted to Environmental Modelling & Software.

**Status: release candidate, not yet published.** This snapshot was assembled during a reproducibility audit on 23 December 2026. Code is MIT-licensed (`LICENSE`); data, results and documentation are CC BY 4.0 (`LICENSE-DATA.md`). It has no DOI or public URL yet. The open decisions are listed in `documentation/Missing_Files_and_Issues.md`.

## What the study does

Paired CanVeg multilayer-canopy simulations at five FLUXNET forests test whether the Liang–Kleeman information flow (LKIF), estimated from a baseline run, ranks gross primary production (GPP) responses to replacing soil moisture (SM) or vapour pressure deficit (VPD) with their climatology. The five forests are MY-LHP, US-MMS, GF-Guy, FR-Pue and FI-Hyy. Each site has three hydraulic configurations (arms), giving 15 configurations in total.

## Three ways to reproduce

| Path | Needs | Time | Command |
|---|---|---|---|
| A. Check the headline daily numbers from the derived tables | Python 3 + numpy/scipy/pandas | ~2 min | `make audit-daily` |
| B. Recompute every analysis from archived model outputs | the run archives in `data/LARGE_FILES.md` | ~5 min audit, ~1 h original scripts | `make audit-full RUN_DIR=/path/to/run_dir` |
| C. Rerun the canopy model | GNU Octave 8.4, upstream CanVeg plus the study modifications (see `model/README.md`), forcing files | ~10–15 CPU-h for all 1,098 runs | `make simulate RUN_DIR=...` |

The analytical linear model and Figure 10 are in `analysis/linear_model/` (developed separately; see its README).

`make smoke` runs the fast self-tests (LKIF synthetic test and checksums of the derived tables) in under a minute.

During the audit, path C was carried out for four site-years. The outputs were bit-identical to the archived runs (`reproducibility/fresh_reruns/`).

## Layout

See `documentation/Repository_Structure.md` for every directory, the order in which to run things, and the expected outputs. Original file paths, checksums and every change to the originals are listed in `documentation/file_provenance_map.csv`.

## Data

The model inputs come from FLUXNET (ONEFlux v1.3, r1) products for the five sites. They were retrieved on 29 August 2026 with FLUXNET Shuttle 0.3.8 and are licensed under CC BY 4.0. Site citations and retrieval instructions are in `data/README.md`. Raw FLUXNET archives are not redistributed here.

## Model code

The upstream CanVeg MATLAB code (Baldocchi and colleagues) has no licence file. This repository therefore contains only the files written specifically for this study. The 21 files derived from upstream code are withheld until the upstream developers give permission; see `model/README.md`.

## Contact

Daniel F.T. Hagan, Hydro-Climate Extremes Lab (H-CEL), Ghent University — Daniel.Hagan@ugent.be
