# Pre-registration addendum D: does time-varying, monthly LKIF recover the VPD signal?

Written 18 Nov 2026, ~00:45, before any analysis below. It uses the existing model runs only; no new simulations.

## Dan's hypothesis
Fareeha's study used monthly data, a time-varying LKIF, and the forward directions only (SM, VPD → GPP, LAI). Our tests used a stationary LKIF on daily data. The hypothesis is that VPD-driven flows are real but vary in time, so a single stationary estimate averaged them to insignificance.

## Design
- **Time-varying LKIF.** I do not have Fareeha's code, so this is a sliding-window version of the same estimator, Liang (2021) multivariate: [GPP, SM, VPD, Rg, Ta], normalised τ, computed in windows.
- **Significance.** A within-window moving-block bootstrap, 200 replicates, 95 % percentile interval.
- **Truth per window.** var(GPP − GPP_vpdclim) and var(GPP − GPP_smclim), each divided by var(GPP) inside the window.
- **Configurations:**
  - **Lambir daily:** 90-day windows stepped by 15 days (2013–2019), 10-day blocks; arms N, R, S.
  - **Lambir monthly:** 84 monthly means (2013–2019).
    - Stationary LKIF, with 6-month blocks.
    - Time-varying LKIF in 36-month windows stepped by 3 months, with 6-month blocks.
    - Arms N, R and S.
  - **Morgan Monroe daily (midday GPP, blow-up-free):** 60-day windows stepped by 15 days within each June–September season, 10-day blocks; arms N, R, ISO, ANISO.
  - **Morgan Monroe monthly:** monthly means within seasons (4 per season, 24 seasons). Stationary LKIF only, because a season has just 3 tendencies.

## Predictions (stated so Dan's hypothesis can be confirmed or refuted)
- **D1 (detection).** In time-varying windows where the true VPD share is ≥ 10 %, τ(VPD→GPP) is significant in more than 50 % of windows.
- **D2 (cancellation).** Significant windowed τ(VPD→GPP) takes both signs, each in at least 10 % of windows, in at least one arm.
- **D3 (tracking).** Across windows, |τ(VPD→GPP)| rises with the true VPD share: Spearman ρ > 0.3.
- **D4 (null control).** Where SM's true share is ≈ 0 (Lambir N and R), τ(SM→GPP) is significant in no more than 10 % of windows. With 95 % intervals about 5 % would be expected by chance; more means false positives multiply in time-varying mode.
- **D5 (monthly, stationary).** At monthly resolution, τ(VPD→GPP) is significant where the true monthly VPD share is ≥ 10 %.

**Reading.** If D1–D3 hold, the hypothesis is supported: the stationary daily estimate hid real VPD flows. If they fail, the VPD blindness is not a stationarity artefact.
