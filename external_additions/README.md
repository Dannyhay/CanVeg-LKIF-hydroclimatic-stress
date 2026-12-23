# External additions

**Update 24 Dec 2026:** the analytical model, Figure 10 code and graphical abstract are now included unchanged in `analysis/linear_model/`. In the audit environment they run and pass 5/5 unit tests, and regenerate the archived tables to within 2e-15. The theory note remains excluded.


These materials were developed separately, after the CanVeg forest experiments, and outside the workflow audited here. They are recorded below but have **not** been reconstructed, modified or verified in this audit.

| Item | Where it is | Manuscript use |
|---|---|---|
| Analytical linear stochastic model; Eqs 4–5 | `CanVeg_EMS_v2_package/repository/run.py`, `diagnose.py`, `test_checks.py` | Sections 2.12, 3.8 and 4.2; highlight 5 |
| Figure 10 (`benchmark.pdf`) and its 27 settings, seed 1430 | `repository/results/benchmark.pdf`, `coupling.csv`, `simulation.csv` | Figure 10 |
| Graphical abstract | `repository/results/graphical_abstract.pdf` | Submission item |
| Three-site daily CSV, regenerated from `out_s5` | `repository/data/daily.csv`, `extract.py` | Not used in the manuscript figures |
| Heat-budget theory note | `CanVeg_EMS_v2_package/theory/` | Separate proposal; the package README says to exclude it from submission |

The README of that package records Python 3.12.16 and pins numpy 2.3.5, scipy 1.17.0, pandas 2.2.3 and matplotlib 3.10.8. It also assumes no licence and notes that permission to redistribute the derived series has still to be verified.
