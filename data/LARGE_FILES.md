# Large files for separate archival deposit

These archives are too large for a code repository. Deposit them in a data repository with a versioned DOI, for example Zenodo, and link that DOI from the manuscript. Before depositing, check each archive against the SHA-256 below.

| Archive (local name) | Content | Size | SHA-256 |
|---|---|---|---|
| `archive/canveg_forcing_and_base_runs.tar.gz` | Final run directory: model code, forcing `met/`, `met_mms/` (including persistence variants), `met_s5/` and outputs `out/` (MY-LHP and calibration) and `out_mms/` (US-MMS) | 262,955,790 B | 2dded9b3f66ebc223f0467b408ade2dbd201217c9be7702fe78b8eab101be865 |
| `sites5/out_s5_model_outputs.tar.gz` | Outputs for GF-Guy, FR-Pue and FI-Hyy: 315 production runs plus calibration runs | 203,502,744 B | see `inventory/sha256_originals.txt` in the private archive |
| `sites5/out_mms_vpd_persistence_runs.tar.gz` | 504 persistence-experiment runs at US-MMS (21 trajectories × 24 years) | 118,072,329 B | 1ad8ca0320f0f839b13c754ca327065ec524ed2fb0a09662e1c919521235ea82 |

## Before deposit

- The forcing archive also contains upstream CanVeg files and the study's derived model files. Split it into a forcing-and-outputs deposit and a code deposit, and leave the upstream files out until permission is granted.
- Exclude the calibration runs and the debug or test outputs (`*_test_*`, `DBG_*`, `MISO*`, `MANISO*`), or label them clearly.
- Add a README to each deposit, attributing the FLUXNET products under CC BY 4.0 (see `data/README.md`).
