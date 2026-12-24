# Simulation archives (published dataset)

The forcing series and CanVeg simulation outputs are too large for this repository. They are archived separately on Zenodo:

> Siddique, F., Aftab, R., Hagan, D.F.T. (2026). *CanVeg simulation outputs and environmental forcing for evaluating information flow as a measure of forest responses to hydroclimatic stress* (Version 1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25584948 (CC BY 4.0)

| File | Content | Files | Bytes | SHA-256 |
|---|---|---|---|---|
| `forcing_and_evaluation.tar.gz` | Forcing for every run (base, smclim, vpdclim at five sites; 21 US-MMS VPD-persistence trajectories), forcing logs, retention-curve anchors, calibrated parameters, tower GPP subsets | 716 | 87,592,654 | a4fa25bea019cdb53ed69fa144d20cf524e5fd373ceca4f73d4334d161db8d8a |
| `outputs_production.tar.gz` | 594 paired production runs | 594 | 303,948,566 | da00716d7c625c44dd77b86dd7dc1fa8950739c022d5fd15046649d72fb543bf |
| `outputs_persistence.tar.gz` | 504 US-MMS arm-R persistence-experiment runs | 504 | 118,140,914 | 55085ef5ca1e9f757cf6022baeddf4e650ce73c2646812f6460b1bada15fafac |
| `calibration_runs.tar.gz` | Vcmax25 x Ball-Berry slope grid-search runs behind Table 1 | 68 | 30,255,884 | d210250ab79b89dac46d07c0b978cb5a998eb053fb7053c7ace19f79ce2a97e3 |
| `MANIFEST.csv` | One row per archived file, with SHA-256 | 1,882 rows | 323,228 | 06c38dbb96ab7674c4cd0e56685f54825b79843c6ec12e6fb8a30ed9c22f5af4 |

The deposit's `README.md` documents the file formats, forcing columns, units and the FLUXNET citations required for reuse. The deposit contains no CanVeg source code.

## Recomputing the results from the archives

```sh
mkdir zenodo && cd zenodo
# download the files from https://doi.org/10.5281/zenodo.25584948, then
shasum -a 256 -c SHA256SUMS.txt
for f in forcing_and_evaluation outputs_production outputs_persistence; do tar -xzf $f.tar.gz; done
cd /path/to/CanVeg-LKIF-hydroclimatic-stress
reproducibility/arrange_zenodo_dataset.sh /path/to/zenodo /path/to/run_dir   # symbolic links only
make audit-full RUN_DIR=/path/to/run_dir
```

`arrange_zenodo_dataset.sh` links the deposit's `forcing/` and `outputs/` folders into the run-directory layout the analysis scripts expect (`met/`, `met_mms/`, `met_s5/`, `out/`, `out_mms/`, `out_s5/`).
