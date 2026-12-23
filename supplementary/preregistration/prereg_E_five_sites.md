# Pre-registration, addendum E: five forests and persistence diagnostics (written 1 Dec 2026, before any new run)

## Purpose

Turn the Lambir + Morgan Monroe verification into a five-site study for MDPI *Forests*. Two aims:

1. Test whether the earlier findings hold across a wide gradient of true soil-moisture (SM) control:
   - the ranking of SM control is right;
   - SM flows have a false-positive floor;
   - VPD is under-credited.
2. Test diagnostics for the persistence bias derived on 23 Nov 2026. For a driver x with lag-1 autocorrelation φ_x, the raw Liang flow is approximately proportional to φ_x, for both same-step and lagged effects (synthetic check: T/φ = 0.47–0.58 for φ from 0.25 to 0.97).

## New sites (FLUXNET2025, ICOS)

| Site | Forest | Period simulated | Step | Why |
|---|---|---|---|---|
| GF-Guy | Tropical rainforest, French Guiana (Af), h ≈ 35 m, PAI ≈ 7 | 2017–2022, all year | 30 min | Humid tropical with a real dry season (Aug–Nov) |
| FR-Pue | Mediterranean *Quercus ilex* coppice (Csa), h ≈ 5.5 m, PAI ≈ 2.5 | 2015–2025, Apr–Oct | 30 min | Strong summer SM limitation, the only real-world SM-dominated site |
| FI-Hyy | Boreal *Pinus sylvestris* (Dfc), h ≈ 18 m | 2001–2024, May–Sep | 30 min | Energy/VPD-limited, rare SM droughts (2006, 2018) |

Years are restricted to those with root-zone SM:
- FR-Pue has SWC only from 2015.
- GF-Guy loses its deeper probes after 2022.

## Arms (identical logic at every new site)

- **N:** SM stress off. True SM effect = 0 by construction (negative control).
- **R:** Campbell retention curve anchored to the site's own SM record.
  - θs = 99.5th percentile of root-zone SM.
  - ψe = −0.002 MPa.
  - b is set so that ψ at the 1st-percentile θ equals a literature-scale anchor: FR-Pue −3.5 MPa, GF-Guy −1.0 MPa, FI-Hyy −0.8 MPa.
  - These are design anchors that give each site a plausible drought intensity. They are not measured site truth.
- **S:** the same curve, anchored more severely: FR-Pue −6, GF-Guy −3, FI-Hyy −2.5 MPa. This gives a large SM effect everywhere.

**Common hydraulics in all arms:**
- Stomatal sigmoid as at MMS (ψ50 = −2.35 MPa, a = 8).
- K_L = 4e-3.
- One sigmoid is used at every site, so that differences in true SM control come from climate and soil, not from traits. Traits were explored at MMS.

**Interventions:** base, smclim (DOY climatology of SM, 31-day smoothing) and vpdclim (DOY × hour climatology of VPD, Ta held).

**Analysis basis:** daily means of hours ending 11–14 local standard time ("midday"). This avoids the legacy CanVeg dawn/dusk energy-balance blow-ups, as decided by Dan on 1 Dec 2026. Lambir and MMS are re-analysed on the same midday basis, so all five sites are comparable. Lambir uses arms N, R, S; MMS uses N, R, G (G plays the role of S).

**LKIF:**
- Five variables [GPP, SM, VPD, Rg, Ta].
- Pooled within seasons; raw values plus DOY anomalies.
- 30-day moving-block bootstrap with 500 replicates; percentile 95 % CI.

## Predictions: replication across five sites

- **E1. Truth gradient.** In arm R, the midday true SM share of GPP ranks FR-Pue > GF-Guy > FI-Hyy, and FR-Pue R exceeds 20 %.
- **E2. Ranking.** Across all site × arm combinations (15), Spearman ρ between τ(SM→GPP) and the true SM share is > 0.6 (raw values).
- **E3. False-positive floor.** In the N arm, τ(SM→GPP) is significant at ≥ 3 of 5 sites (raw).
- **E4. VPD under-credit.** Where the true VPD share exceeds the true SM share, LKIF gives |τ(VPD→GPP)| < |τ(SM→GPP)| in ≥ 50 % of those cases.

## Predictions: persistence diagnostics

These are computed on raw midday daily series in every site × arm combination.

**φ from the drift.**
- φ_j = 1 + a_jj (Euler, Δt = 1 day). Here a_jj is the driver's own self-coefficient, from the same fitted drift matrix as the flows.
- This is checked against the sample lag-1 autocorrelation.

**D-P1. Persistence-adjusted flow.**
- Define T*_{j→GPP} = T_{j→GPP} / φ_j, normalised as τ* with the same Z.
- Across site × arm × driver (SM, VPD), Spearman ρ(|τ*|, true share) exceeds ρ(|τ|, true share) by ≥ 0.15.

**D-P2. Persistence-matched surrogate null.**
- For each driver, make 200 surrogates of that driver alone, with IAAFT within each season. These keep its amplitude distribution and autocorrelation but break its links to all other variables.
- Significance = observed τ outside the 2.5–97.5 % surrogate range.
- Prediction: the N-arm SM→GPP flow is NOT significant against this null at ≥ 3 of 5 sites.
- Expectation stated honestly: it may fail, because the false positive comes from shared weather (SM–Rg/cloud covariance), which the surrogate also breaks.

**D-P3. Prewhitening.**
- Replace each driver by its AR(1) innovations within seasons and recompute τ. GPP and the other drivers are left unchanged, and the drift is re-fitted.
- Prediction: |τ(SM→GPP)| falls below 1 % in ≥ 80 % of site × arm combinations, including those with large true SM effects. Prewhitening removes memory-carried information, so at daily resolution LKIF "sees" SM almost only through its persistence.

**D-P4. Pairwise attribution.**
- Within each site × arm, does the sign of (|τ_VPD| − |τ_SM|) match the sign of (true VPD − true SM)?
- Prediction: the persistence-adjusted τ* gets the sign right in more site × arms than raw τ.

## Failure handling

- Every prediction is scored and reported, including failures.
- No arm, site or year is dropped after seeing results.
- The only exception is a runtime failure, which will be reported with the number of affected days.

## Amendment E-a (1 Dec 2026, after building met files, before any model run)

FI-Hyy root-zone SM shows a step decline after the 2019 probe change: the seasonal maximum falls from about 0.45–0.53 to 0.30–0.40 (BIFVARINFO lists new sensor depths from 2019).

An anchored retention curve would turn this into spurious drought in later years. FI-Hyy is therefore restricted to 2001–2018 (18 seasons, including the 2006 and 2018 droughts).

This decision is based only on the SM record, not on any model output.

## Amendment E-b (1 Dec 2026, written while coding the analysis; no new-site model output existed yet)

The pre-registration says "daily means of hours ending 11–14" but does not say whether the drivers are also averaged at midday. The two bases:

- **Primary: midday drivers.** VPD, Rg and Ta are averaged over 10:00–14:00 like GPP; SM is the daily mean.
- **Secondary: daily-mean drivers.** These are the drivers used in addenda A–D.

A test of the analysis code on the existing Lambir runs showed that the choice changes the results:
- the N-arm SM→GPP false positive is absent with midday drivers;
- a large VPD flow appears in arm S.

Both bases are therefore reported for every prediction, and neither is dropped.
