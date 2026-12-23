# Addendum G — Does LKIF's verdict depend on the time scale? (exploratory, pre-stated before running)

Written 2 Dec 2026, before any multi-scale fit was computed. Uses only the existing CanVeg production runs (no new model runs).

## Question
Dan's hypothesis: LKIF recovers SM control because the daily record matches SM's slow time scale (cf. the monthly ESD study). Does the
verdict for SM and VPD change when the same 15 virtual forests are analysed at finer and coarser resolution?

## Design
- Worlds: all 15 (five sites × three hydraulic arms).
- Scales: 1 h (daylight hourly means 09:00–16:00 LST, tendencies within a day), 1 d (midday basis of the paper), and non-overlapping
  block means of the daily midday series over 3, 7, 15 and 30 days (within each season; tendencies never cross a season).
- Variables: GPP, SM, VPD, Rg, Ta — the same five-variable LKIF as the paper. Raw series primary; DOY (hour × DOY at 1 h) anomalies secondary.
- Benchmark at every scale: S_X = Var(D_X)/Var(Y_base) computed from GPP aggregated in exactly the same way.
- Reported per world × scale × driver: τ, raw flow T converted to nats per day (T_step / Δt in days), drift coefficient, covariance ratio,
  and a 95 % interval from a bootstrap over whole years (300 replicates; all scales resampled the same way).
- Across worlds at each scale: Spearman ρ(|τ_X|, S_X), with the leave-one-site-out range.

## Predictions (stated before running)
- **G1** SM ranking holds at every scale from 1 h to 15 d: ρ(|τ_SM|, S_SM) ≥ 0.8 on raw series.
- **G2** In the strong-SM worlds (S_SM > 20 %), τ_SM rises from 1 h to 7 d: median ratio τ_SM(7 d)/τ_SM(1 h) > 1.5.
- **G3** |τ_VPD| is largest at 1 h in at least 2 of the 3 extratropical R arms (US-MMS, FI-Hyy, FR-Pue).
- **G4** US-MMS arm R: τ_VPD is not significant at any scale ≥ 1 d.
- **G5** The scale dependence sits mainly in the normaliser: across 1 h–15 d in the strong-SM worlds, the median max/min ratio of T_SM
  (nats per day) is smaller than that of τ_SM.
- At 30 d the record holds only 3–11 tendencies per season; 30 d results are reported but not scored.

## What would change our reading
If G1 fails at 1 h, the hourly agreement found in the review round (ρ 0.94 over 10 worlds) does not generalise. If G2 fails, persistence
rather than time scale carries the SM signal. If G5 fails, the flow itself, not only its normalisation, depends on Δt.
