# Pre-registration: the Lambir LKIF test, replicated at Morgan Monroe (US-MMS)

Written 17 Nov 2026, after the Lambir results and before any Morgan Monroe experiment. Only two 3-day smoke tests (2012, arm R) have been run.

## Why a second site
- **Lambir** is humid and tropical, and VPD's true effect there was only 1–2 %. Its realistic soil curve gave no drought response, so the one arm with real stress was synthetic.
- **Morgan Monroe is the opposite case:**
  - a temperate deciduous forest with a severe measured drought in 2012 (Jun–Sep tower GPP 7.0 against about 10.5 in other years);
  - a published, site-measured retention curve (Wayson et al. 2006, as used by CanVeg2);
  - CanVeg2's own hydraulic-safety parameters, fitted to the 2012 drought.

  So the realistic arm here has a real drought response, and the test is no longer only synthetic.

## Model and site
- **Model.** The Lambir build of CanVeg (Octave), plus two time-step fixes for hourly forcing. Both are bit-identical at half-hourly:
  - the soil heat solver integrates the forcing step rather than a fixed 1800 s;
  - the sky-longwave routine reshapes by steps per day rather than a fixed 48.
- **US-MMS FLUXNET ONEFlux v1.3 hourly data, Jun 1 – Sep 30 (the full-leaf season), 2000–2023:** 24 seasons, 2928 days.
  - **Soil moisture:** a single probe at 0.30 m, used as root-zone SM.
  - **Tsoil:** measured (TS_F_MDS_1).
  - **u\* gaps:** u\* = 0.133 × WS.
- **Structure.** Béland ground-lidar LAI profile and corrected leaf clumping for MMS (GMD stems-paper data), on 1 m layers to 37 m, with LAI rescaled to 5.1 (CanVeg2). Flux height 46 m; planophile leaves; loam.

## Calibration (fixed now)
- **Grid.** Vcmax25 ∈ {30, 40, 50, 60} × kball ∈ {6, 8, 9.5, 12}. The grid is wider than at Lambir, where the optimum sat on the edge.
- **Configuration.** Arm N, Jun–Sep 2018 (the wettest season, SWC 0.42), daytime hours (Rg > 10 W m⁻²) with QC ≤ 1.
- **Score.** Sum of the GPP_DT and LE normalised RMSEs; the minimum wins. The same values are used in every arm.

## Arms
| arm | SM control | retention curve | ψ50, a |
|---|---|---|---|
| N | off | n/a | n/a |
| R | on | Wayson et al. (2006), digitised from CanVeg2 Fig. 5: ψ = −1.82 MPa (θ/0.10)^−1.45 | −2.35 MPa, 8 (CanVeg2 MMS) |
| G | on | generic CLM/Campbell loam (θs 0.451, ψs −0.478 m, b 5.39), the curve CanVeg2 found unusable at MMS | −2.35 MPa, 8 |

- **Shared parameter.** K_L = 4 mmol m⁻² s⁻¹ MPa⁻¹ in every arm.
- **Interventions.** As at Lambir, `smclim` and `vpdclim` in every arm give the true shares share_SM and share_VPD.
- **Caveat on R.** The ψ50 and a values were fitted by CanVeg2 with its own WUE-optimality stomata; here they act on Ball–Berry.

## LKIF
- **Estimator.** As at Lambir: Liang (2021) multivariate, normalised τ, daily [GPP, SM, VPD, Rg, Ta].
- **Segments.** Each growing season is one segment, and tendencies never cross a season boundary.
- **Significance.** 95 % moving-block bootstrap (30-day blocks drawn within seasons, 500 replicates).
- **Analyses.** Raw (primary) and anomalies from the day-of-year climatology (sensitivity), plus the tower's GPP_DT.

## Predictions (stated as the LKIF-correct outcome, the same hypotheses as at Lambir)
- **P1 (null).** N: true share_SM < 1 %, and LKIF τ(SM→GPP) is not significant.
- **P2 (detection).** R: true share_SM ≥ 5 %, and τ(SM→GPP) is significant and above N's with non-overlapping intervals.
- **P3 (ranking).** The ranking of |τ(SM→GPP)| across N, R and G matches the ranking of their true share_SM.
- **P4 (reverse).** τ(GPP→SM) is not significant in any arm.
- **P5 (VPD, conditional on truth; corrects Lambir's P5 design).** Where true share_VPD ≥ 5 %, τ(VPD→GPP) is significant. Where it is < 1 %, it is not.
- **P6 (tower; report only).** τ values for the tower's GPP_DT.
- **P7 (signs; report only).** The signs of τ(SM→GPP), τ(VPD→GPP) and τ(Rg→GPP) in R.

## What Lambir leads me to expect (stated so the replication is honest)
- **E1.** A false-positive τ(SM→GPP) of 1–5 % in N (P1 fails again).
- **E2.** A false-positive τ(GPP→SM) in N (P4 fails again).
- **E3.** τ(Rg→GPP) near zero or negative, although light is the strongest same-day driver of model GPP.
- **E4.** Even if P2's interval test fails, the ranking (P3) holds.
