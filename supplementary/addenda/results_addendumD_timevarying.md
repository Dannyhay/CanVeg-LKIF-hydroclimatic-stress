# Addendum D results: time-varying and monthly LKIF (18 Nov 2026)

**Question (Dan).** Were the VPD → GPP flows missed because a single stationary LKIF estimate averaged out flows that vary in time? Fareeha's study differs from ours in three ways: monthly data, time-varying LKIF, and forward directions only.

**Design.** Followed the pre-registration in `prereg_D_timevarying.md`.
- Sliding-window multivariate Liang LKIF on [GPP, SM, VPD, Rg, Ta], with a within-window block bootstrap (200 replicates).
- The truth in each window comes from the intervention runs over the same window.
- Scripts: `analyse_tv.py`, `tv_monthly_anom.py`, `synth_tv.py`, `fig_tv.py`.
- Outputs: `results_tv.json`, `results_tv_monthly_anom.json`, `summary_tv.csv`, `fig_story/figD1_timevarying_monthly.png`.

## Scorecard

| Prediction | Result |
|---|---|
| D1: VPD→GPP significant in > 50 % of windows where the true VPD share ≥ 10 % | **Fail.** 3–5 % of 64–70 such windows per arm at MMS midday (≈ false-positive rate). Lambir has no such windows. |
| D2: significant flows of both signs, each in ≥ 10 % of windows | **Fail.** No significant negative VPD flows in any arm. Significant positive flows in 3–8 % of windows. |
| D3: Spearman ρ > 0.3 between \|τ\| and windowed truth | **Fail.** ρ from −0.37 to +0.02. |
| D4: Lambir N/R SM→GPP significant in ≤ 10 % of windows | **Daily pass, monthly fail.** Daily: 9 %. Monthly (36-month windows): 29–41 % raw, 18–24 % deseasonalised. |
| D5: monthly stationary VPD→GPP significant where the true monthly VPD share ≥ 10 % | **Fail at MMS.** True VPD effect > SM effect; τ −14 to −25 %, but the 95 % CI spans 0 (24 seasons × 4 months). Not testable at Lambir (true VPD ≈ 1 %). |

## Interpretation

1. **The stationarity suspicion is not supported in this model.**
   - Windowing did not reveal VPD flows that were hidden by cancellation.
   - The windowed τ distribution is centred near 0 (median 0.4–0.7 %).
   - Windowing traded bias for variance and lost power.
2. **Mechanism: LKIF credit is gated by persistence.**
   - T_{j→i} = a_ij·C_ij/C_ii, so LKIF sees only what a driver carries forward in time.
   - In a synthetic test with equal effect sizes, τ at φ = 0.46 (Lambir VPD) is about half τ at φ = 0.97 (SM).
   - A white-noise driver gives τ ≈ 0, whether its effect is same-step or lagged.
   - At MMS, VPD also correlates 0.70 with Rg (daily, Jun–Sep), which splits the credit further.
3. **Resolution matters more than stationarity.**
   - Monthly aggregation makes the VPD point estimates large and correctly negative, but the samples are short.
   - Monthly data also bring a serious hazard at the humid site. At Lambir:
     - SM→GPP is significant (τ ≈ 12 %) in N and R, where SM has zero effect by construction;
     - it is not significant in S, where SM drives almost all monthly GPP variance.

## Caveats

- Sliding windows approximate, but may not equal, the time-varying LKIF estimator in Fareeha's study.
- CanVeg has no VPD memory (no LAI dynamics or lasting hydraulic damage), so VPD→LAI was not tested.
- MMS monthly has only 72 tendencies.
