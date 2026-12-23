# Analytical linear model, Figure 10 and graphical abstract

**Provenance.** These files were developed separately from the CanVeg forest experiments, with a different AI tool and under the authors' direction (see `documentation/AI_Assistance_Record.md`). They are copied unchanged from `CanVeg_EMS_v2_package/repository` (dated 22 Dec 2026); the original README is `README_original.md`. Claude's reproducibility audit did not check this code. The authors report a separate check: 27 of 27 analytical settings passed, as did an independent discrete-Lyapunov covariance check and 5 of 5 unit tests.

| Item | Detail |
|---|---|
| Reproduces | Figure 10 (`results/benchmark.pdf`), `results/coupling.csv`, `results/simulation.csv`, the graphical abstract, and `results/forest_contrasts.csv` (from `data/daily.csv`; three sites only) |
| Environment used by its authors | Python 3.12.16, numpy 2.3.5, scipy 1.17.0, pandas 2.2.3, matplotlib 3.10.8 (`requirements_linear_model.txt`) |
| Run | `cd analysis/linear_model && OPENBLAS_NUM_THREADS=1 python run.py && python -m unittest -v` |
| Seed | 1430 (in `run.py`) |
| Data | `data/daily.csv` was extracted with `extract.py` from the GF-Guy, FR-Pue and FI-Hyy model outputs. It is derived from runs forced with CC BY 4.0 FLUXNET products; cite them as listed in `data/README.md`. |
