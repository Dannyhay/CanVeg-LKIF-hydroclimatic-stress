# Replicating the LKIF test at Morgan Monroe (US-MMS)

*17 Nov 2026, late evening. Claude for Dan Hagan. Pre-registration: `prereg_mms_sm_vpd.md`, committed before any experiment. Figures are in `fig/`. Lambir report: `../lambir/canveg_lambir_lkif_report.md`.*

## Why this site, and what changed
Morgan Monroe was meant to be the stronger test:
- It has a severe, measured drought: in 2012 the tower's Jun–Sep GPP fell to 7.0 against about 10.5 in other years.
- It has a site-measured retention curve: Wayson et al. (2006), digitised from CanVeg2's Fig. 5 as ψ = −1.82 MPa (θ/0.10)^−1.45.
- CanVeg2 published its own drought parameters for the site.

**Arms**
- **N:** no SM control of stomata.
- **R:** the Wayson curve with CanVeg2's ψ50 = −2.35 MPa and a = 8.
- **G:** the generic CLM loam curve that CanVeg2 rejected for this site.

**Forcing and canopy**
- Hourly FLUXNET forcing, Jun–Sep 2000–2023: 24 seasons, 2928 days.
- Béland's MMS lidar LAI profile and corrected clumping, with LAI 5.1.

**Calibration**
- The pre-registered calibration on 2018 chose Vcmax 60 and Ball–Berry slope 8 (hourly r = 0.77 for GPP and 0.86 for LE).
- Vcmax again sits on the grid's top edge. With the same pattern at both sites, the low-GPP bias looks structural to this legacy code.

## The story, figure by figure

### Figure 1: the drought, and how each arm meets it
- **Panel a.** The tower's 2012 collapse is the clearest interannual signal in the record. The arms rank by their soil curve:

  | | 2012 minus other seasons |
  |---|---|
  | tower | −3.4 |
  | G | −2.6 |
  | R | −1.7 |
  | N | −1.2 |

  The interannual correlation of season-mean GPP with the tower is weak in every arm (0.35–0.49).
- **Panels b and c (2012).**
  - R's stomatal factor never falls below 0.85.
  - G's collapses to near zero for six weeks. G tracks the tower's July–August GPP level best, but it overreacts in 2003, 2007 and 2011, when the tower barely moved.
  - This is consistent with CanVeg2's own finding that the generic curve is wrong for this soil. It also shows that the "published" parameters, transplanted to Ball–Berry stomata, give only a mild drought response.

### A problem found during the checks: energy-balance blow-ups
- **What it is.** Before reading Figure 2, I scanned every run for physically impossible hours: vegetation LE above 0.9 × Rg + 150 W m⁻².
- **How common it is.**
  - In legacy CanVeg they occur in hot, high-VPD, low-light daytime hours. Leaves draw hundreds of W m⁻² of sensible heat from the canopy air and evaporate it, with LE reaching 1400 W m⁻².
  - At MMS, 25 of 72 base runs exceed 1 % of hours, and the worst exceeds 12 % (N, 2012).
  - At Lambir they appear only in the S arm's drought years (3–4 % of hours) and contribute about 1 % of the squared GPP difference. The Lambir conclusions stand.
- **What it does at MMS.** It contaminates the "truth".
  - The blow-ups switch on and off between a run and its intervention twin. Some of what the interventions measure is therefore numerical, not physical.
  - Restricting to the 9 seasons with no blow-ups in any run (2004–06, 2008–09, 2013, 2016, 2018, 2020; exploratory, not pre-registered): N's apparent SM share falls from 9.1 % to 0.01 %. The SM shares of R and G also fall to about 0.02 %, because those are non-drought seasons.
- **Consequence.** The full-sample drought "truth" at MMS cannot be trusted until the instability is fixed. The clean seasons give a trustworthy null instead.

### Figure 2: truth against LKIF (all 24 seasons, as pre-registered)
- **Panel a.** True SM shares are 9 % (N), 13 % (R) and 25 % (G); VPD shares are 25–32 %. These are partly contaminated, as above.
- **Panel b.** τ(SM→GPP) follows the same order: 5.4 % (N), 7.6 % (R), 10.2 % (G).
- **Panel c.** **VPD→GPP is not significant in any model arm, although VPD causes a quarter to a third of daily GPP variance.** This survives the clean-season restriction: the true VPD share there is 11.5 %, and LKIF still finds nothing.
- **Panel d.** Rg→GPP is near zero or negative in the model arms, although Rg has the strongest same-day correlation with model GPP (r ≈ 0.5). It is strongly negative at the tower (−32 %).

### Figure 3: both sites on one axis
- **The trend is real.** Where the true SM effect is large, τ is larger.
- **The floor is high.** Where the true effect is about 0.01 %, raw τ sits at 3.5 % (Lambir) and 4.2 % (MMS clean seasons, significant in all three arms).
- **The two sites differ on anomalies.** At MMS, removing the day-of-year climatology takes the false positive to zero. At Lambir it only shrinks it, from 3.5 % to 1.4 %, and it stays significant.

## Scorecard (pre-registered, all 24 seasons)
| | prediction | result |
|---|---|---|
| P1 | N: truth < 1 %, τ(SM→GPP) not significant | **premise fails**: N's measured share is 9.1 %. It comes from the blow-up seasons, which are also the hot, dry ones, so the two causes cannot be fully separated; in clean seasons it is 0.01 %; there, τ = 4.2 % is **significant: false positive, as at Lambir (E1)** |
| P2 | R: truth ≥ 5 %; τ significant and above N with non-overlapping CIs | truth 12.9 % (contaminated); τ significant ✓; **CIs overlap: fail** (as at Lambir) |
| P3 | ranking of τ matches truth across N, R, G | **pass**, raw and anomalies (E4 replicated), but the truth itself is partly numerical |
| P4 | τ(GPP→SM) not significant anywhere | **fail in G** (8.3 %); N and R not significant under the pre-registered percentile interval, but significant under the basic interval |
| P5 | τ(VPD→GPP) significant where the true VPD share is ≥ 5 % | **fail in every arm**; it holds in clean seasons too |
| P6 | tower (report) | SM→GPP 6.1 % raw (significant), anomalies not significant; VPD→GPP 2.5 % raw and 4.7 % anomalies (significant); Rg→GPP −32 % |
| P7 | signs in R (report) | SM→GPP +; VPD→GPP − (not significant); Rg→GPP + (not significant) |

**Bootstrap note.** In several cases the full-sample τ lies outside its own percentile interval. This means the estimator is biased under block resampling. I report the pre-registered percentile interval and, beside it, the basic (reverse-percentile) interval. The conclusions above do not depend on which is used, except P4 in N and R.

## What the two sites say together
1. **A significant raw τ(SM→GPP) of about 4 % appears where SM truly does nothing, at both sites.** On daily forest data, that is the floor any reported SM coupling has to clear.
2. **LKIF is blind to VPD's effect on GPP even when it is large** (11–32 % of variance at MMS). It also returns near-zero or negative flow for light, the strongest same-day driver.

   Across both sites, the variables LKIF credits are the persistent ones: SM has lag-1 autocorrelation 0.95–0.97, VPD 0.46–0.59, and Rg 0.15–0.41. On daily data, a strong SM→GPP alongside a weak VPD→GPP is the pattern this estimator produces regardless of mechanism.
3. **Ranking held at both sites.** Comparisons of coupling across sites or regimes are more defensible than the absolute size of a coupling.
4. **Anomalies help, inconsistently.** They removed the false positive at MMS but not at Lambir.

## Limits and next step
- The full-sample drought truth at MMS is compromised by the legacy model's energy-balance blow-ups. The clean-season test is a null test only, because its seasons contain no drought.
- **The fix.** The obvious next step is to find and fix the instability, so that MMS's drought arms (R, G) give a clean truth. The candidates are the 0.25/0.75 relaxation and fixed 15 iterations in the scalar-profile loop, and the leaf energy-balance solution at high VPD. CanVeg2's authors point to shorter time steps and Runge–Kutta for the same symptom.
- **Other caveats:**
  - one SWC probe at 0.30 m;
  - SWC above the soil's porosity (0.53) after 2017, which makes the soil air fraction negative in the thermal routine;
  - R's hydraulic parameters were tuned by CanVeg2 on a different stomatal model;
  - my LKIF settings are not necessarily Fareeha's.

## Files
`CanVeg/mms/`:
- the pre-registration and this report;
- `fig/`;
- `results/`: `results_mms.json`, `results_mms_clean.json`, calibration scores, daily model outputs;
- `code/`: `parameter_MMS.m`, `fSetSoilMMS.m`, `run_mms.m`, `build_met_mms.py`, `analyse_mms.py`, `explore_mms_clean.py`, `figures_mms.py`, `MMS_LAI_omega_profile.csv`, `Dij_MMS.csv`, and the updated shared files (`Canveg.m`, `FiniteDifferenceMatrix.m`, `fSKY_IR_v2.m`).
