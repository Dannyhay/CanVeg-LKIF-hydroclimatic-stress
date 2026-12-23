# Addendum G results — LKIF across time scales (run on Dan's Mac, 2 Dec 2026)

- **Runs:** 15 CanVeg worlds, existing production runs only.
- **Scales:** 1 h (daylight) and 1, 3, 7, 15 and 30 days.
- **Benchmarks:** recomputed at each scale.
- **Bootstrap:** over whole years, 300 replicates.
- **Code and outputs:** `analyse_multiscale.py`, `fig_multiscale.py`, `results_multiscale.csv`, `scores_G.json`, `figG_multiscale.png`.
- **Check against the paper:** the 1 d column reproduces the paper's midday fits (US-MMS R: τ_SM 3.6 %, τ_VPD 1.0 %). The SM ρ is 0.82 here against 0.85 in the paper, because segments shorter than 30 days are kept here.

## Scores (predictions in prereg_G_multiscale.md)
| | Result | Verdict |
|---|---|---|
| G1 SM ranking ρ ≥ 0.8 at 1 h–15 d | 0.94, 0.82, 0.86, 0.79, 0.78 | Fail (narrowly, at 7 d and 15 d) |
| G2 strong-SM τ rises 1 h → 7 d (median ratio > 1.5) | median 4.0 (MY-LHP S 2.2, US-MMS R 8.2, US-MMS G 5.8, GF-Guy S 0.65) | Pass |
| G3 \|τ_VPD\| largest at 1 h in ≥ 2 of 3 extratropical R arms | peaks at 15 d (US-MMS), 7 d (FI-Hyy), 15 d (FR-Pue) | Fail |
| G4 US-MMS R τ_VPD not significant at any scale ≥ 1 d | significant at 15 d (−18 %) | Fail |
| G5 T_SM varies less across scales than τ_SM | max/min ratio 126 for T against 5.6 for τ | Fail |

## Findings
1. **The SM ranking holds from hourly to fortnightly.**
   - Raw series: ρ = 0.78–0.94. Anomalies: ρ = 0.76–0.90.
   - At 30 d it degrades (0.55 raw, 0.38 anomalies), with only 3–11 tendencies per season.
2. **Coarser scales give SM more credit, and the benchmark rises with them.**
   - US-MMS G: τ_SM goes from 2 % to 19 % between 1 h and 15 d, while S_SM goes from 35 % to 71 %.
   - "Control" itself depends on the time scale: averaging removes fast variability, and the SM effect is slow.
   - Exceptions:
     - GF-Guy S: τ falls and turns negative beyond 7 d. The record is only 6 years, dominated by 2017–18.
     - FI-Hyy S: τ becomes significantly negative at 15–30 d (−6 % and −13 %), where the true effect is positive.
3. **No time scale rescues VPD, and the sign of its flow flips with scale at every extratropical site.**
   - US-MMS R: +4.6 % (1 h), about 0 (1–7 d), −18 % and −29 % (15 d and 30 d).
   - FI-Hyy R: −13 % (1 h), +23 % (7 d).
   - FR-Pue R: +10 % (1 h, 1 d), −32 % (30 d).
   - The true VPD effect lowers GPP at every scale. The VPD ranking collapses at 3–7 d (ρ 0.15 and −0.09).
4. **The raw flow is not scale-invariant.**
   - T in nats per day falls roughly as 1/Δt once Δt exceeds GPP's memory: the Euler tendency saturates.
   - The normalised τ is much more stable than T. Δt therefore enters the flow itself, not only the normaliser.

## Reading
- **Supported:** Dan's time-scale hypothesis holds for SM. Its information sits in the slow level, so LKIF recovers the SM ranking at any scale up to about two weeks, and the credit grows at coarser scales, as in the monthly ESD study.
- **Not supported by this experiment:** the converse, that VPD would be recovered at its own fast scale. Hourly VPD flows have a scale-dependent sign and include false positives (MY-LHP).
- **Implication for monthly analyses:** VPD flows can be large at monthly scale, but their sign need not reflect the direction of the effect.
