# Pre-registration: does LKIF recover known SM→GPP and VPD→GPP couplings? CanVeg at Lambir Hills (MY-LHP)

Written 17 Nov 2026, before any experiment run below. Only a 3-day smoke test (2017, days 1–3) has been run.

## Why
Fareeha's paper reads LKIF information flow from soil moisture (SM) and VPD to GPP in humid forests. With observations there is no ground truth. In CanVeg the forcing is the tower's own record, so SM and VPD keep their real co-variation, but the model's response to each is known and can be switched off. That gives a ground truth to score LKIF against.

## Model and site
- **Code.** Public CanVeg (Baldocchi, MATLAB, 2024), run in GNU Octave 8.4 with these changes:
  - two loops vectorised, each verified identical to the original (max difference ≤ 1e-9);
  - headless plotting stubs;
  - a switchable soil-moisture control of stomata, `fSMStress.m`. It is CanVeg2-style:
    - Campbell retention curve;
    - ψ_leaf = ψ_soil − ρgh − E/K_L per layer;
    - Christoffersen sigmoid f = 1/(1+(ψ_leaf/ψ50)^a), scaling the Ball–Berry slope.

  With the switch off, the model is the legacy code.
- **Site.** Lambir Hills, MY-LHP. FLUXNET ONEFlux v1.3 half-hourly, 2013–2019:
  - canopy height 40 m, LAI 6.2, flux height 60 m;
  - SWC at 0.1, 0.3, 0.6 and 1.0 m;
  - El Niño dry spells in 2014, 2016 and 2019.

  There is no lidar for Lambir, so Pasoh's lidar LAI and clumping profile (CanVeg2 Zenodo) stands in, rescaled to LAI 6.2.
- **Gap and proxy choices (documented in `build_met.py`):**
  - u* gaps: u* = 0.180 × WS;
  - Tsoil (not measured): 7-day mean Ta − 1.5 K;
  - root-zone SM: thickness-weighted mean of the four probes.

## Calibration (fixed before the experiment)
- **Parameters.** Two: Vcmax25 ∈ {30, 35, 40, 45} µmol m⁻² s⁻¹ and Ball–Berry slope kball ∈ {6, 8, 9.5, 12}.
- **Configuration.** Arm N only.
- **Period.** May–Oct 2017, the wettest stretch, when SM stress is inactive in every arm.
- **Score.** The sum of normalised RMSEs (RMSE/mean) of daytime half-hourly GPP_DT and LE, using QC ≤ 1 data only. The minimum wins.
- **Applies to.** The same two values are used in every arm and every year. Nothing else is tuned.

## Arms (all years 2013–2019, half-hourly, then daily means)
| arm | SM control of stomata | retention curve | meaning |
|---|---|---|---|
| N | off | n/a | legacy CanVeg; SM reaches GPP only via soil evaporation and soil thermal properties |
| R | on | sandy loam (θs 0.435, ψs −0.218 m, b 4.90) | generic curve for Lambir's sandy Ultisol |
| S | on | clay loam (θs 0.476, ψs −0.630 m, b 8.52) | designed so that the observed SWC range spans a real stress range; a synthetic-truth arm, not a claim about Lambir |

- **Hydraulics, all "on" arms.** ψ50 = −2.35 MPa and a = 8 (CanVeg2's Morgan Monroe values; no published tropical values). K_L = 4 mmol m⁻² s⁻¹ MPa⁻¹ (Bonan et al. 2014).
- **Interventions (ground truth).** Each arm is also run with:
  - SM replaced by its smoothed day-of-year climatology (`smclim`);
  - VPD replaced by its smoothed day-of-year × half-hour climatology, with Ta held (`vpdclim`).
- **Effect share.** SM-attributable share of daily GPP variance:

  share_SM = var(GPP_base − GPP_smclim) / var(GPP_base)

  share_VPD is defined in the same way.

## LKIF analysis
- **Estimator.** Liang (2021) multivariate information flow on daily means of [GPP, SM_root, VPD, Rg, Ta], with Δt = 1 day.
- **Normalisation.** Liang's normalised τ.
- **Significance.** A 95 % moving-block bootstrap: 30-day blocks, 500 replicates.
- **Primary analysis.** Raw daily series.
- **Sensitivity.** Anomalies, with the day-of-year climatology removed.
- **Comparison.** The same analysis on the tower's GPP_DT. Caveat: DT partitioning has a VPD term, so tower GPP is not independent of VPD by construction.

## Predictions
- **P1 (null).** In N, true share_SM < 1 %, and LKIF τ(SM→GPP) is not significant. A significant τ here is a false positive.
- **P2 (detection).** In S, true share_SM ≥ 5 %. If it is lower, the test is underpowered and is reported as such.

  LKIF τ(SM→GPP) is significant, and |τ_S| > |τ_N| with non-overlapping 95 % intervals.
- **P3 (realistic).** In R, true share_SM < 1 %, and |τ_R| is not distinguishable from |τ_N| (overlapping intervals).
- **P4 (reverse flow).** τ(GPP→SM) is not significant in any arm. SM is prescribed, so the truth is exactly 0.
- **P5 (VPD).** τ(VPD→GPP) is significant in every arm.
- **P6 (ranking).** The ranking of |τ(SM→GPP)| across N, R and S equals the ranking of their true share_SM.
- **P7 (sign; report only).** The signs of τ(SM→GPP) and τ(VPD→GPP) in S, read under Fareeha's framework. No threshold.

## Model skill (reported, not a gate)
Daily GPP and LE against the tower in years other than the calibration window: r, bias, and the sd ratio.
