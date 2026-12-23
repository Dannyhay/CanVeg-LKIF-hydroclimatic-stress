# Pre-registration, addendum F: within-site manipulation of VPD persistence at US-MMS (written 2 Dec 2026, before any run)

## Question

Does LKIF credit to VPD rise with VPD persistence when the forest, the soil, the other drivers and the VPD anomaly distribution are all held fixed?

This tests the persistence explanation for the US-MMS miss: a VPD response of 35–46 % (normalised intervention-response variance) but a midday τ(VPD→GPP) ≤ 1 %. It follows the 2 Dec 2026 external review, section 2.

## Design

- **Site and period:** US-MMS, Jun–Sep 2000–2023, hourly.
- **Arm:** R, chosen in advance. This is the realistic Wayson retention curve with ψ50 = −2.35 MPa and a = 8.
- **Held fixed:** all inputs other than VPD (Ta, Rg, SM, wind, CO2, pressure, u*, Tsoil). Canopy parameters are also unchanged.
- **Hourly VPD anomaly:** a(d,h) = VPD(d,h) − VPDclim(d,h). VPDclim is the day-of-year × hour climatology already used by the vpdclim runs.
- **Split the anomaly** with an hour-specific regression on Ta and Rg anomalies (Ta anomaly relative to its own day-of-year × hour climatology, 31-day smoothing; pooled over all years):
  - a(d,h) = b0_h + bT_h·Ta′(d,h) + bR_h·Rg′(d,h) + e(d,h).
  - The fitted part stays on its own day, so VPD keeps its covariance with Ta and Rg.
  - Only the whole-day residual profiles e(d,·) are reordered across days within each season.
- **Reordering:**
  - For a target persistence φ*, draw a Gaussian AR(1) latent series of season length with coefficient φ*.
  - Assign residual profiles to days by rank matching: the day with the k-th largest midday (10–14 h) residual goes to the position of the k-th largest latent value.
  - The set of residual profiles in each season is therefore unchanged. Only their order changes.
- **Rebuilding the forcing:**
  - VPD′ = VPDclim + fitted + reordered residual.
  - eair = es(Ta) − VPD′, floored at 0.05 kPa.
  - The number of hours affected by the floor is reported.
- **Treatments:** φ* ∈ {0, 0.3, 0.6, 0.85}, with 3 realisations each (seeds 1–3). That is 12 trajectories × 24 seasons = 288 runs.
- **References:**
  - The original order is the existing MR_base run.
  - The VPD-held reference is the existing MR_vpdclim run, valid because VPDclim is identical.

## Measured for every trajectory (midday daily basis, as in the main study)

- Achieved lag-1 autocorrelation of the midday VPD anomaly.
- Its standard deviation.
- Correlations of the midday VPD anomaly with SM, Ta and Rg anomalies.
- Number of floored hours.
- S_VPD = var(Y − Y_vpdclim) / var(Y), and the mean signed response mean(Y − Y_vpdclim).
- τ(VPD→GPP), raw T(VPD→GPP) (per day), the drift coefficient a_GPP,VPD, the covariance ratio C_GPP,VPD / C_GPP,GPP and the normaliser Z_GPP.
- 95 % block-bootstrap interval for τ (30-day blocks, 500 replicates).

## Predictions

- **F1. Comparable response.** Across all 12 trajectories plus the original, S_VPD stays within ±25 % (relative) of the original value. If this fails, changes in flow cannot be attributed to persistence alone.
- **F2. Credit rises with persistence.** Spearman ρ between achieved φ and |τ(VPD→GPP)| > 0.6 across the 13 series. The same holds for |T|.
- **F3. Detection at high persistence.** At φ* = 0.85, τ(VPD→GPP) is significant in ≥ 2 of 3 realisations.
- **F4. Covariances preserved.** |corr(VPD′, Ta′)| and |corr(VPD′, Rg′)| change by less than 0.15 from the original in every trajectory. If this fails, it is reported as a confound.

## Interpretation, fixed in advance

- **F1 holds and F2 holds:** the temporal organisation of VPD controls how much daily LKIF credits a comparable physiological response.
- **F1 holds but F2 fails, with the flow near zero across the achieved range:** persistence alone does not explain the US-MMS miss. The sampling interval, the conditioning set or the covariance structure become the leading explanations.
- **F1 fails:** the timing of VPD changes the canopy response itself. This is reported, and F2 is read with that qualification.

## Amendment F-a (2 Dec 2026, after building the forcing, before any model run)

The covariance-preserving design (A) leaves too narrow a persistence range.
- The Ta/Rg regression explains 64 % of the midday VPD anomaly variance.
- Reordering only the residual therefore gives an achieved lag-1 autocorrelation of 0.25–0.53, against 0.44 for the original order.
- This does not reach the FI-Hyy (0.62) or FR-Pue (0.76) values.

Design A is kept as registered: 288 runs, tag `vp`. A second design (B, tag `vt`) is added:
- It reorders the whole-day VPD anomaly profile a(d,·) by the same rank matching.
- Targets are φ* ∈ {0, 0.5, 0.85, 0.95} with seeds 1–2, giving 192 runs.
- Achieved input persistence is −0.01 to 0.88.
- Design B breaks the covariance of VPD with Ta and Rg by construction, so F4 is expected to fail for B. Those covariances are reported alongside every B result.

Predictions F1–F3 are scored separately for A and B, and for both designs pooled with the original. Floored hours (eair < 0.05 kPa) are 16–66 per trajectory in A and 398–514 in B, out of about 70,000.

## Amendment F-b (2 Dec 2026, before any valid run)

**Discarded runs.** The first 322 runs of addendum F were discarded unanalysed for the persistence question. The job lines omitted the calibrated US-MMS parameters (Vcmax25 = 60, Ball–Berry slope 8), so those runs used the code defaults and are not comparable with MR_base. The error showed up as a 23 % drop in GPP at unchanged VPD. The files are kept in out_mms_discarded/.

**Supersaturated forcing.**
- Reordering anomaly profiles created hours with VPD < 0 (eair > es(Ta)): about 4,200–4,700 hours per trajectory in design A and 2,200–2,400 in design B, out of 70,272.
- The observed forcing itself has 1,122 such hours.
- VPD in every trajectory is now capped at 0.
- A capped original-order trajectory (`vcap`, 24 runs) is added as the matched reference, so the effect of the cap is separated from the effect of reordering.

All runs now pass vcopt = 60 and kball = 8 explicitly. Order of execution: design B, then vcap, then design A.
