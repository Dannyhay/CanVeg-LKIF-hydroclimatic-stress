# Directional inference and paired response benchmarks

Research snapshot for the CanVeg manuscript. Python 3.12.16 on Linux, CPU only. Use a fresh environment. Paths are relative to this directory.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    OPENBLAS_NUM_THREADS=1 python run.py
    python diagnose.py
    python -m unittest -v

## Reproduction boundary

1. run.py generates correlated autoregressive forcings and paired target trajectories with common noise. It checks 20 persistence and correlation settings against population calculations, including the direction with no physical feedback. Eight response coefficients with independent drivers add seven distinct settings, giving 27 overall. It regenerates results/coupling.csv, results/simulation.csv, benchmark.pdf (Figure 10), graphical_abstract.pdf and PNG previews. Each row is a numerical check with a common seed. The settings share innovations. The limits in the assertions are deterministic regression checks, not confidence bounds. Rounding can vary across platforms.
2. The same command reproduces results/forest_contrasts.csv from data/daily.csv. The table contains 18 unadjusted pairs of response summaries for three sites, three arms and two interventions. S is a ratio. Multiply by 100 for percent. The signed difference is baseline minus replacement. This archive was recovered from Virtual_forest_study_package.zip, upload/out_s5_model_outputs.tar.gz. We reran extract.py on 315 production files (35 site-years), excluding 36 calibration files. To rebuild with that archive extracted, run python extract.py /path/to/out_s5 then rerun run.py. Native model outputs are excluded. Compare the nine paired configurations with the magnitudes in Section 3.1. The input archive may precede the final study revision.
3. Data columns identify site, year and day of year. For N (disabled stomatal soil stress), R (reference) and S (strong), base, smclim and vpdclim are eight-sample midday GPP means in micromoles per square metre per second over (10:00,14:00] local time. D is the SM contrast. Stress is the model canopy stress multiplier. Water and morning are effective water contents reconstructed from retention parameters at midday and (06:00,10:00]. They cannot substitute for measured daily SM. water_check.csv checks arm consistency and upper-bound frequency. Verify permission for public redistribution of derived series before release.
4. diagnose.py without inputs runs a synthetic two-arm smoke test. For a separate, complete daily CSV run python diagnose.py path/to/daily.csv. Required case-sensitive header:

    site,arm,year,doy,GPP,SM,VPD,Rg,Ta,SM_held,VPD_held

The last two columns contain GPP in each paired run, not climate values. Use matched local dates, daily SM and midday GPP, VPD, incoming shortwave and air temperature. Provide one growing season per year. No rows are silently removed. Edges cannot cross gaps or years. Fit uses common valid origins for covariance and regression, an intercept and population residual variance. Results include all pairwise arm differences (second minus first, lexical arm order). These are descriptive point estimates, without bootstrap scoring. Demo files never contain site evidence.

## Items needed for full release

Missing US-MMS, MY-LHP, all original forcing, tower observations, CanVeg solver and local modifications, calibration/configuration inputs, season masks, preregistration files, persistence ensemble and original multiscale and uncertainty scripts. This package cannot regenerate Figures 1–9 or the complete five-site inference. Obtain the exact sites5 tree and persistence archive, check licences and site DOIs, archive the approved code with a version DOI, and run independent comparisons against the frozen results. No public deposit or licensing decision is implied by this snapshot.
