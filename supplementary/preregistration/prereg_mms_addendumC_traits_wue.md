# Pre-registration addendum C (Morgan Monroe): iso- versus anisohydric traits, and water-use efficiency

Written 17 Nov 2026, ~23:45, before any trait run. It follows the main MMS analysis and two findings from it:
- **Energy-balance blow-ups.** 98 % of blow-up hours fall at 16–20 h or 6–8 h; only 1.7 % fall at 11–14 h.
- **The exact Wayson curve.** Roman et al. (2015, *Oecologia* 179:641) give Wayson et al.'s (2006) equation: ΨS = −2.61×10⁸ · 189^(−2.51 θ^0.14), in cm H₂O. Arm R's digitised power law matches it to within 1–8 % over θ = 0.12–0.55. No rerun of arm R is needed.

## Why
- **Roman et al. 2015, same site and same 2012 drought:**
  - oaks are anisohydric (∂ΨL/∂ΨS = 1.3–1.5) and kept gas exchange;
  - tulip poplar (0.30) and sugar maple (not significant, ≈0) are isohydric and cut A and gs;
  - upscaled, a 100 % isohydric stand gives drought/wet GEP = 0.81, and a 100 % anisohydric stand is unchanged (≈1.0).
- **Fareeha's paper** reads couplings against an isohydricity index β (Li et al. 2017: the slope of midday on predawn ψ), and also examines WUE.
- **The question.** Does LKIF recover a trait gradient that the model has by construction?

## Arms (site curve of arm R in all; 24 seasons; base + smclim + vpdclim)
| arm | ψ50 (MPa) | a | intended behaviour |
|---|---|---|---|
| ISO | −1.8 | 12 | stomata close early and steeply; ψleaf held near −1.8 |
| R (existing) | −2.35 | 8 | CanVeg2 MMS values; intermediate |
| ANISO | −4.0 | 3 | stomata stay open; ψleaf follows ψsoil |

## Metrics (primary = midday, chosen before the runs because of the blow-up timing)
- **Midday GPP and ET:** means of the hours ending 11–14 local standard time, per day.
- **WUE** = midday GPP / midday ET (g C per kg H₂O). **IWUE** = WUE × midday VPD (inherent WUE), as a robustness check against the VPD circularity in GPP/ET.
- **ψ diagnostics (top 10 canopy layers):**
  - predawn ψleaf = hour ending 5;
  - midday ψleaf = mean of the hours ending 11–14;
  - **σ** (Li et al. / Martínez-Vilalta) = OLS slope of midday on predawn, 2012 season;
  - ∂ΨL/∂ΨS (Roman) = slope of midday ψleaf on ψsoil, 2012 season.
- **Truth and LKIF.** The same definitions and estimator as the main MMS analysis, on midday series: daily [target, SM, VPD, Rg, Ta], seasons as segments, 30-day block bootstrap. Targets are GPP, WUE and IWUE.

## Predictions
- **C1 (design check).** σ(ISO) < 0.5 and σ(ANISO) > 0.8. If this fails, the arms do not represent the traits and C2–C6 are reported but not interpreted.
- **C2 (Roman's ecosystem result).** Midday GPP 2012/2013 ratio: ISO ≤ 0.90 and ANISO ≥ 0.95, with ISO < R < ANISO.
- **C3 (truth gradient).** share_SM of midday GPP: ISO > R > ANISO.
- **C4 (LKIF gradient, the reading in Fareeha's Fig. 4b).** τ(SM→GPP): ISO > R > ANISO.
- **C5 (VPD blindness replicates).** In every arm where true share_VPD ≥ 5 %, τ(VPD→GPP) is not significant. This is a prediction of LKIF failure, based on the main analyses.
- **C6 (WUE).** For WUE and IWUE, the ranking of |τ(SM→target)| across ISO, R and ANISO matches the ranking of the true share_SM. The sign of τ is reported against the sign of the true response; no threshold.
- **C7 (report only).** The same midday analysis for arms N, R and G and for the tower, so the main MMS results can be re-read free of blow-ups.
