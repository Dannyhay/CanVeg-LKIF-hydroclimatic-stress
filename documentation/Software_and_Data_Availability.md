# Software and data availability: EMS manuscript text

This text has been checked against the audited files. It replaces the bracketed draft in `EMS_technical_DRAFT.pdf`.

Two items remain open (plus author confirmations), each marked **[▲ …]**:
1. the CanVeg permission wording;
2. the reviewer-access mechanism.

The software DOI (10.5281/zenodo.25584681, release v1.0.1) and the dataset DOI (10.5281/zenodo.25584948, v1.0.0) are published.

The GitHub URL is the intended repository. Until it is created and made public, describe it to EMS as "accessible to reviewers on request through a private invitation", not as public.

---

## Software and data availability

- **Software.**
  - *CanVeg* is a multilayer canopy biosphere–atmosphere model by D.D. Baldocchi and colleagues (Baldocchi and Meyers, 1998), written in MATLAB.
  - This study used the public CanVeg source archive dated 11 July 2024 (`CanVeg-main.zip`, SHA-256 `e3ac1680…6665`). It was run in GNU Octave 8.4.0, the version recorded in every model output.
  - Study modifications:
    - Octave compatibility;
    - vectorised scalar concentration, leaf photosynthesis and dispersion routines;
    - a general model time step;
    - site configurations for five forests;
    - a soil-water stress multiplier on the Ball–Berry slope. It uses the hydraulic-safety function and parameters (ψ50 = −2.35 MPa, a = 8) of CanVeg2 (Béland et al., 2026). The CanVeg2 code itself was not used.
  - The MY-LHP simulations used the 17 November 2026 revision of the main model file (`Canveg.m`, SHA-256 `2371345876ff…9d2e`). All other simulations used the 1 December 2026 revision (SHA-256 `92ee219adb10…7d4c`).
  - Calibrated maximum carboxylation rate at 25 °C, and Ball–Berry slope:

    | Site | Vcmax25 (µmol m⁻² s⁻¹) | Ball–Berry slope |
    |---|---|---|
    | MY-LHP | 45 | 8 |
    | US-MMS | 60 | 8 |
    | GF-Guy | 60 | 6 |
    | FR-Pue | 45 | 6 |
    | FI-Hyy | 80 | 6 |

    These are stored in the configuration of every output file.
  - Study-specific software: *CanVeg-LKIF-hydroclimatic-stress* v1.0.0. It contains the site and experiment drivers, the forcing and climatology-replacement programs, a multivariate Liang–Kleeman information-flow estimator with moving-block and whole-year bootstrap, the response-benchmark, persistence, multiscale and analytical-model programs, the figure scripts, and an independent verification suite.
  - Developers: Daniel F.T. Hagan, Fareeha Siddique and Rukhshinda Aftab [▲ confirm the developer list against CRediT]. The code was generated with AI assistance under the authors' direction (see the declaration of generative AI use).
  - First released: 24 December 2026 (v1.0.0); current archived release v1.0.1.
- **Study contact.** Daniel F.T. Hagan, Hydro-Climate Extremes Lab (H-CEL), Ghent University, Belgium; Daniel.Hagan@ugent.be.
- **Computing requirements.**
  - Hardware: any 64-bit CPU computer (Linux, macOS or Windows). No GPU is needed.
  - CanVeg requirements: GNU Octave ≥ 8.4 (GPL-3.0, free) or MATLAB, with no toolboxes. No compilation is needed.
  - Measured run time for one site-year: 22 s (hourly, June–September, US-MMS) to 100 s (half-hourly, full year, MY-LHP) on one core, using less than 1 GB of memory.
  - The 1,098 simulations together take about 10–15 CPU-hours (estimated from those measurements).
  - Analyses: Python ≥ 3.10 with NumPy, SciPy, pandas and Matplotlib.
    - The analytical example (Figure 10) was developed with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3 and Matplotlib 3.10.8.
    - The verification suite was run with Python 3.13, NumPy 2.5.3, SciPy 1.18.1, pandas 3.0.5 and Matplotlib 3.11.2. In that environment the analytical example reproduced its results to within 2 × 10⁻¹⁵.
    - The daily diagnostics take seconds and all analyses from archived outputs take under one hour on a standard CPU.
  - All software is free of charge.
- **Source code and documentation.**
  - Repository: https://github.com/Dannyhay/CanVeg-LKIF-hydroclimatic-stress. Archived release v1.0.1: https://doi.org/10.5281/zenodo.25584681 (Siddique et al., 2026a).
  - The README and `documentation/` give installation, a master `Makefile`, a smoke test (under 1 minute), commands to recompute every reported statistic from the archived outputs, model rerun instructions, and a file-by-file provenance map with SHA-256 checksums.
  - Program size: about 13 MB, including derived data.
  - Licence: MIT for study code; CC BY 4.0 for derived data, results and documentation.
  - The CanVeg source is not included because the upstream code carries no redistribution licence. The repository lists the upstream archive checksum and every modified file by checksum. [▲ Then either: "The modified CanVeg files are distributed with the developers' permission." or "Modified CanVeg files are available to reviewers through a private invitation, and will be released once the developers grant permission."]
- **Input data.**
  - Sources: FLUXNET products (ONEFlux v1.3, release r1). They were downloaded through the FLUXNET Shuttle (version 0.3.8) on 29 August 2026 and are licensed CC BY 4.0. We used half-hourly or hourly meteorology, soil moisture and daytime-partitioned GPP (`GPP_DT_VUT_REF`).

    | Site | Product | Identifier | Period used | Citation |
    |---|---|---|---|---|
    | MY-LHP | `JPF_MY-LHP_FLUXNET_2009-2019_v1.3_r1` | hdl:11676/ug2smfKpeFuNSWo-g_LKn8R4 | 2013–2019 | Hata et al., 2026 |
    | US-MMS | `AMF_US-MMS_FLUXNET_1999-2023_v1.3_r1` | doi:10.17190/AMF/1854369 | 2000–2023, June–September | Novick and Phillips, 2026 |
    | GF-Guy | `ICOS_GF-Guy_FLUXNET_2017-2024_v1.3_r1` | hdl:11676/3jDZZoDeBw29TRwEqPKQozcn | 2017–2022 | Bonal et al., 2026 |
    | FR-Pue | `ICOS_FR-Pue_FLUXNET_2000-2025_v1.3_r1` | hdl:11676/HaC9deo1SSLTZxUtYYJcdLAd | 2015–2025, April–October | Joffre et al., 2026 |
    | FI-Hyy | `ICOS_FI-Hyy_FLUXNET_1997-2025_v1.3_r1` | hdl:11676/oIJ9cFYf8Q0e9nfMRRS-90vM | 2001–2018, May–September | Mammarella et al., 2026 |

  - Access is open after accepting the CC BY 4.0 terms, through the FLUXNET Shuttle, AmeriFlux or the ICOS Carbon Portal.
  - `data/README.md` in the repository gives the file manifest with SHA-256 checksums, the variables extracted, the measured fraction of soil moisture by site and year, and the extraction and forcing-construction scripts that regenerate every model input from these products.
- **Experiment files.** The data archive (Siddique et al., 2026c; https://doi.org/10.5281/zenodo.25584948, CC BY 4.0) contains:
  - model forcing for all baseline, climatology-replacement and persistence trajectories, as CSV;
  - the run configurations;
  - all 1,098 paired simulation outputs (594 production and 504 persistence runs) and the 68 calibration runs, in Octave MAT v7 format;
  - a file manifest with SHA-256 checksums;
  - four gzipped tar archives, 540 MB in total.

  The repository additionally contains:
  - analysis scripts;
  - derived daily tables (CSV);
  - frozen result tables (JSON and CSV);
  - the prediction records written before each analysis.

  Reuse terms: CC BY 4.0, citing this article and the FLUXNET products above. No input is restricted, and every input can be recreated from the cited products with the repository scripts.

---

### Short form, if EMS asks for the conventional field list

| Field | Entry |
|---|---|
| Name of software | CanVeg-LKIF-hydroclimatic-stress (study software); CanVeg (canopy model) |
| Developers | D.F.T. Hagan, F. Siddique, R. Aftab [▲ confirm]; CanVeg: D.D. Baldocchi and colleagues |
| Contact | Daniel.Hagan@ugent.be |
| Year first available | 2026 (study software); 1998 (CanVeg) |
| Hardware required | 64-bit CPU, 1 GB RAM |
| Software required | GNU Octave ≥ 8.4 or MATLAB; Python ≥ 3.10 with NumPy, SciPy, pandas, Matplotlib |
| Programming language | MATLAB/Octave; Python |
| Program size | ~13 MB (study software); 4.6 MB (CanVeg archive) |
| Availability | https://github.com/Dannyhay/CanVeg-LKIF-hydroclimatic-stress; software doi:10.5281/zenodo.25584681; data doi:10.5281/zenodo.25584948 |
| Licence | MIT (code); CC BY 4.0 (data and documentation); CanVeg: no licence, used with [▲ permission] |
| Cost | Free |

### References to add

- Baldocchi, D.D., Meyers, T.P. (1998). On using eco-physiological, micrometeorological and biogeochemical theory to evaluate carbon dioxide, water vapor and trace gas fluxes over vegetation: a perspective. *Agricultural and Forest Meteorology* 90, 1–25.
- Béland, M., Bonan, G.B., Meyers, T.P., Munger, J.W., Kobayashi, H., Baldocchi, D. (2026). Advances in modelling radiative transfer, heat storage and turbulent transport to evaluate CO2, heat and water fluxes over broad-leaved forests: the CanVeg2 model. *Global Change Biology* 32, e70867. doi:10.1111/gcb.70867.
- The five FLUXNET product citations, worded exactly as in `documentation/Dataset_Inventory.csv` (the `required_citation` column).
- JapanFlux data paper (required for MY-LHP): Ueyama et al., *ESSD* 17 (2025), doi:10.5194/essd-17-3807-2025.
- Acknowledgement text required by FLUXNET and AmeriFlux: see `data/README.md`.
- Siddique, F., Aftab, R., Hagan, D.F.T. (2026c). CanVeg simulation outputs and environmental forcing for evaluating information flow as a measure of forest responses to hydroclimatic stress. Version 1.0.0 [dataset]. Zenodo. doi:10.5281/zenodo.25584948.
