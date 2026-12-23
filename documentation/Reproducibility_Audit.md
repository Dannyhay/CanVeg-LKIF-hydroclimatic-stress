# Reproducibility audit: CanVeg–LKIF study, EMS resubmission

**Manuscript audited:** *Evaluating information flow as a measure of forest responses to hydroclimatic stress.* Siddique, Aftab and Hagan. File `EMS_technical_DRAFT.pdf`, saved 2026-12-23 19:05 local time, and its sources in `CanVeg_EMS_v2_package` (`main.tex`, `supplement.tex`; 2026-12-22).

**Audit date:** 23 December 2026. **Performed by:** Claude (Anthropic), at D.F.T. Hagan's request. **Originals were not modified.** All work was done on copies in the cloud workspace and in `CanVeg/EMS/audit_2026-12-23/`.

## 1. Summary

| Result | Count | Examples |
|---|---|---|
| Reproduced exactly, by independent recalculation from stored model outputs | 30 checkable items | ρ = 0.85 / 0.95; 13/15 dominance; 7/15 reverse flows; 2.0 µmol m⁻² s⁻¹; +4.6 % / +1.0 % VPD flow; all 360 multiscale estimates; Table 4; tower r |
| Model re-run from scratch, bit-identical | 4 site-years | FR-Pue R base and S vpdclim 2016; US-MMS G base 2012; MY-LHP S smclim 2016 |
| Agreement with archived tables only, not recomputed | 9 items | prewhitening, SM-window, reverse-flow specifications, joint-bootstrap ρ intervals, E/P scores |
| Discrepancy needing a manuscript change | 3 substantive, 6 wording or rounding | "four of eight" contrasts; equal versus depth weighting; FI-Hyy probe depths; "following CanVeg2" |
| External additions, mapped and not audited | Figure 10, Eqs 4–5, Sections 2.12 and 3.8 | |

The numbers in the abstract hold up, with one exception: the "four of eight" contrast count, whose counting rule is undocumented and whose result depends on the bootstrap seed. The audit also exposed two problems that are not visible in the manuscript itself:

- **Prescribed soil moisture is partly gap-filled.** In some site-years it is gap-filled rather than measured. In US-MMS 2018 and FI-Hyy 2004 it is entirely gap-filled.
- **Two model-version facts affect reruns.** The MY-LHP runs need an earlier `Canveg.m`, and the US-MMS and MY-LHP jobs need their calibrated parameters passed explicitly.

## 2. Fresh model reruns

| Item | Detail |
|---|---|
| Environment | Ubuntu 24.04.5 LTS, x86_64, 2 vCPU, 7 GB RAM; GNU Octave 8.4.0, package 8.4.0-1build5. This is the version recorded in every archived `.mat` header. |
| Code | The final run directory from `canveg_forcing_and_base_runs.tar.gz` (SHA-256 `2dded9b3…be865`), with `stubs/` added from `lambir/code`. For MY-LHP, `Canveg.m` was replaced by `lambir/code/Canveg.m` (SHA-256 prefix `2371345876ff`). |
| Inputs | The archived forcing CSVs and configuration JSONs. |
| Command | `octave-cli --no-gui --quiet job.m` (job lines as in `experiments/make_jobs.py`). |

| Job | Wall time | Result against the archived `.mat` (GPP, LE, H, NEE, Rnet; fpsi where present) |
|---|---|---|
| FR-Pue, arm R, base, 2016 | 56 s | identical, 10,272 steps |
| FR-Pue, arm S, vpdclim, 2016 | 69 s | identical |
| US-MMS, arm G, base, 2012 | 22 s | identical, 2,928 steps |
| MY-LHP, arm S, smclim, 2016 | 100 s | identical, 17,568 steps |

**Failures recorded before the identical reruns:**

1. **MY-LHP with the final `Canveg.m`** stopped with `'Dij' undefined near line 232`. When the US-MMS case was added, the Lambir branch lost its `Dij=csvread(prm.Dij)` line. The MY-LHP outputs were produced with the earlier Lambir-stage file, which runs.
2. **US-MMS and MY-LHP without `cv_cfg.vcopt` and `cv_cfg.kball`.** The run completed, but GPP differed from the archived run by up to 22.1 µmol m⁻² s⁻¹ at US-MMS and 3.9 at MY-LHP. With `vcopt` and `kball` set to 60/8 and 45/8, as stored in `out.cfg`, the results are identical.

The stored `out.cfg` of all 1,123 archived outputs was checked. Every production and persistence run carries the Table 1 calibration: 45/8, 60/8, 60/6, 45/6 and 80/6. The only exception is one MY-LHP test run, which is excluded from the analysis.

## 3. Independent recalculation

`reproducibility/audit_lib.py` was written from Equations 2 and 3. It uses OLS with an intercept, the sample covariance of the regressor sample, and the residual variance with n−d−1 degrees of freedom. It does not import the original analysis code. With it, the daily midday tables were re-extracted from the forcing CSVs and the `.mat` outputs, and every quantity below was recomputed.

### 3.1 Daily basis (Sections 3.1–3.3, 3.6, 3.7)

| Claim | Manuscript | Recomputed | Status |
|---|---|---|---|
| Daily tables (5 sites, 12,788 days, 13 columns) | — | Equal to `midday_<site>.csv` to 0.0 | ✔ |
| ρ(signed τ_SM, S_SM), raw / anomalies | 0.85 / 0.95 | 0.846 / 0.950 | ✔ |
| ρ excluding S_SM < 1 % | 0.89 | 0.891 (n = 11) | ✔ |
| Leave-one-site-out ρ | 0.72–0.92, lowest without US-MMS | 0.720 (US-MMS) – 0.916 | ✔ |
| τ point estimates, all 15 × 2 kinds | — | Agree to <1e-12 with `results_5sites.json` | ✔ |
| Significance calls for SM, VPD and reverse flow (30 configurations × 3) | — | All agree (own bootstrap seed) | ✔ |
| S_SM range / S_VPD range | 0.01–71 % / 1–66 % | 0.0067–70.99 % / 1.06–66.29 % | ✔ |
| High-VPD days, US-MMS R | 2.0 µmol m⁻² s⁻¹, 11 % | 1.987, 10.7 % (n = 293) | ✔ |
| High-VPD days, FI-Hyy / FR-Pue / tropical | 2.6 (28 %) / 0.8 (16 %) / ≤ 0.4 | 2.59 (27.6 %) / 0.82 (15.8 %) / GF-Guy 0.44, MY-LHP −0.07 | ✔ with note A |
| Daily τ(VPD→GPP), US-MMS R | 1.0 %, n.s. | 0.98 % (−0.3 to 4.9) | ✔ |
| Table 3: drift and covariance ratio, with intervals | see Table 3 | Identical to two decimals | ✔ with note B |
| Dominance | 13/15; VPD dominant in 12; misses at US-MMS N, R | Same | ✔ |
| Significant GPP→SM, raw daily | 7/15 | 7/15 | ✔ |
| SM flow significant where S_SM < 1 % | 0/4 | 0/4 | ✔ |
| Tower r, arm R | 0.21, 0.23, 0.44, 0.56, 0.63 | 0.214, 0.234, 0.439, 0.559, 0.626 | ✔ |
| Model under-estimate of GPP, FR-Pue / FI-Hyy | 40 % / 26 % | 40.4 % / 26.4 % | ✔ |
| Table 5 tower τ values | see table | Identical point values | ✔ with note C |
| Calibrated Vcmax25 and m | Table 1 | Grid optimum at every site | ✔ |
| Retention-curve dry-end potentials | −1.0 / −3.5 / −0.8; −3 / −6 / −2.5 MPa | −1.000 / −3.501 / −0.800; −3.000 / −6.003 / −2.499 | ✔ |

- **Note A.** At MY-LHP, arms N and R, holding VPD at its climatology slightly *lowers* GPP, by 0.07 µmol m⁻² s⁻¹. The sentence "increased simulated midday GPP at every site" should be qualified. The range −0.26 to +0.39 refers to arm R; across all arms it is −0.25 to +0.56.
- **Note B.** The covariance ratio in Table 3 and Fig. 6 is computed from every day in a segment (`np.cov` on whole segments). The covariance in Eq. 3 uses the regressor sample X[t]. The two differ in the third decimal, for example −0.0158 against −0.0149 at US-MMS. Either state this or use one definition throughout.
- **Note C.** Two significance calls in Table 5 sit on the edge of their bootstrap intervals. For tower MY-LHP τ_SM the stored lower bound is −0.02; with a different seed the interval excludes zero. For tower FI-Hyy τ_VPD the stored lower bound is +0.27; with a different seed the interval includes zero. Mark both as borderline, or increase the number of replicates.

### 3.2 Within-site hydraulic contrasts (Abstract, Sections 3.2, 4.1, 5; Fig. 4)

Point changes in S_SM and τ are identical to the stored values. The manuscript says flow "resolved four of eight non-trivial contrasts, including both at FR-Pue". Neither "non-trivial" nor "resolved" is defined in any script.

If "resolved" means a paired year-bootstrap interval for Δτ that excludes zero, the stored output itself (seed 11, 300 replicates) gives **five**: MY-LHP R→S, US-MMS N→R, FR-Pue N→R, FR-Pue R→S and **FI-Hyy N→R**. The last is Δτ = −0.18 points, with interval −0.46 to −0.01.

Ten further seeds give the following:

| Contrast | Share of seeds in which the interval excludes zero |
|---|---|
| FI-Hyy N→R | 10/10 (always negative, same direction as the unresolved fall in S_SM) |
| GF-Guy R→S | 8/10 |
| US-MMS R→G | 4/10 |
| MY-LHP R→S, US-MMS N→R, FR-Pue ×2 | 10/10 |

The count therefore lies between 5 and 7, depending on the Monte Carlo draw.

- **Recommendation:** define the rule (for example: the Δτ interval excludes zero and has the same sign as ΔS_SM), use 2,000 or more replicates, and report the count with its sensitivity.
- **Affected text:** Abstract, highlight 3, Sections 3.2, 4.1 and 5, and Fig. 4.
- **Effect on conclusions:** small, as long as the statement stays qualitative. "Both FR-Pue contrasts were resolved" holds for every seed.

### 3.3 VPD persistence experiment (Section 3.4, Table 4, Fig. 7)

All 21 trajectories plus the reference were recomputed from the 504 archived runs (archive SHA-256 `1ad8ca03…ea82`). Achieved φ, S_VPD, mean and high-VPD responses, τ, drift and covariance ratio agree exactly with `results_vpdperm.csv`.

| Claim | Manuscript | Recomputed |
|---|---|---|
| Design A achieved φ | 0.25–0.53 | 0.253–0.531 |
| Design A ρ(φ, \|τ\|) | 0.60 (F2 failed) | 0.60 |
| Design B achieved φ | −0.01 to 0.88 | −0.010 to 0.880 |
| Design B ρ(φ, \|τ\|) | — | 0.73 (F2 passed) |
| Table 4, row 3 φ | 0.80–0.81 | **0.79**–0.81 (0.7946) |
| Design B r(VPD, Rg) | 0.01–0.07 | **−0.01** to 0.07 |
| Design B covariance ratio | −0.042 to −0.047 | −0.0426 to −0.0474 |
| Design B S_VPD | 58–70 % | 57.8–70.4 % |
| Design A S_VPD | 51–79 % | 51.2–78.9 % |
| High-VPD loss, design B / design A | 5.4–5.9 / 2.7–3.6 | 5.42–5.92 / 2.70–3.60 |
| Δτ, lowest to highest target (design B) | 6.1 points | 6.12 points (interval 3.50–9.73 is archived only) |

The pre-registered outcomes are reported correctly, including the failures: F1 failed in both designs, F2 failed in A and passed in B, F3 passed with 5/5, and F4 failed in B (change in r up to 0.76).

### 3.4 Multiscale analysis (Section 3.5, Fig. 8, Figs A3–A4)

All 360 point estimates (15 configurations × 2 series × 6 intervals × 2 drivers) were re-implemented from the methods text. They agree with `results_multiscale.csv` to within 9e-15, and every tendency count is identical.

| Claim | Manuscript | Recomputed |
|---|---|---|
| \|τ_SM\| ρ | 0.94, 0.82, 0.86, 0.79, 0.78, 0.55 | same |
| Signed τ_SM ρ | 0.94, 0.85, 0.76, 0.70, 0.57, 0.47 | same |
| US-MMS R τ_VPD, own year bootstrap (seed 2028) | as reported | +4.63 % (0.55–8.39) at 1 h; +0.98 % (−0.09 to 3.03) at 1 d; −18.42 % (−38.1 to −2.5) at 15 d; −28.88 % (−41.4 to −9.6) at 30 d |
| S_VPD at 15 d / 1 d | 104 % / 46 % | 103.6 % / 45.5 % |

The prediction scores G1–G4 follow from these values as reported. The joint-bootstrap intervals for ρ (0.34–0.89 and −0.06–0.84) were not recomputed.

### 3.5 Equations against code

| Item | Finding |
|---|---|
| Eq. 3 | Matches the code if Δt is one sampling step, C is the sample covariance of the regressor states X[t], and σ²_ε is the residual variance of the tendency regression (n−d−1 dof). State these choices. |
| Eq. 2 | `analyse_5sites.py` uses population variances (ddof = 0); `analyse_multiscale.py` uses sample variances. The effect is below 0.1 % relative. |
| Tendencies | Never cross a gap, season or year boundary. Bootstrap blocks are drawn within segments. |
| 30-day block bootstrap | 500 replicates, seed 0 (`analyse_5sites.py`); the paper says 500. |
| Year bootstraps | 300 replicates; seeds 7, 11 and 11 (decomposition, contrasts, multiscale). |
| IAAFT surrogates | 200, seed 1. |

Seeds are fixed but are not stated in the manuscript. Add them to the Methods or the availability statement.

## 4. Data provenance checks

- **FLUXNET release.** The inputs are ONEFlux v1.3 r1 products retrieved on 2026-08-29 with FLUXNET Shuttle 0.3.8. All five ZIP checksums were re-verified. "FLUXNET2025" is not a release name: replace it with the product names and PIDs in `Dataset_Inventory.csv`.
- **Measured fraction of root-zone SM** (quality flag 0) during the study window, from the archives' `_QC` flags:

  | Site | Measured fraction |
  |---|---|
  | US-MMS | ~1.00 in all years except **2018 = 0.00** |
  | FI-Hyy | 2001 0.35, 2002 0.30, 2003 0.28, **2004 0.00**, 2005–2011 0.77–0.85, 2012–2018 0.37–0.65 |
  | MY-LHP | 0.64–1.00 (falls after 2017) |
  | GF-Guy | 0.66–1.00 (2021 = 0.66) |
  | FR-Pue | ≥ 0.93 |

  In a virtual experiment, gap-filled SM is still a valid prescribed forcing, so the model's ground truth is not invalidated. The comparison does, however, depend on which years are included. Dropping the low-QC years (US-MMS 2018 and nine FI-Hyy years; exploratory, post hoc) changes ρ from 0.846 to **0.704** (raw) and from 0.950 to **0.893** (anomalies). FI-Hyy S_SM rises from 9–13 % to 15–23 %. Report the measured fraction and this sensitivity.
- **FI-Hyy 2015 minimum (priority check).** The daily root-zone mean reaches 0.128 m³ m⁻³ on 2015-09-11, the lowest value of 2001–2018. The 1st percentile of each probe across all years is 9.7–14.3 %.
  - All four TDR probes, at 0.09, 0.33, 0.51 and 0.65 m, decline together through late August and September 2015, so a single-sensor spike is ruled out.
  - Between 25 August and 20 September, 58–84 % of half-hours at probes 2–4 are measured, and only 33 % at probe 5.
  - Half-hourly readings at SWC_F_MDS_4 swing by up to ~7 percentage points within a day, falling to 1.9 %.
  - Units are FLUXNET %, divided by 100 in `build_met_gen.py`. Values below 5 % occur 111 times in 2015 at probe 4, all flagged as measured.
  - **Verdict:** a real, multi-probe dry spell with a noisy deepest-but-one sensor. Whether 1.9 % volumetric water is physically plausible needs the site team. The daily means are not dominated by the spikes.
- **Probe depths and weights.**
  - FI-Hyy depths for 2001–2018 are 0.09, 0.33, 0.51 and 0.65 m. Table 1 gives the post-2019 depths (0.1, 0.3, 0.5, 0.7).
  - FR-Pue and FI-Hyy use **equal** weights, not depth weighting; GF-Guy and MY-LHP are weighted.
  - The sensor change at FI-Hyy is dated 2019-01-01 in BIFVARINFO, which supports the 2018 cut.
- **Interventions.** Both climatologies are smoothed over 31 days. The Methods mention smoothing only for SM.

## 5. Experimental workflow recovered

| Element | Recovered from | Status |
|---|---|---|
| Five sites × 3 arms; arm parameters | `run_gen.m`, `run_mms.m`, `run_lambir.m`, `anchors.json`, `calibration.json`, `out.cfg` | ✔ complete (`configurations/`) |
| 594 production runs, 504 persistence runs | archives | ✔ complete |
| Discarded first batch of 322 persistence runs | text only | not archived |
| Forcing and interventions | `build_met*.py`, metlog JSONs | ✔; not regenerated from the zips in this audit |
| LKIF, bootstraps, seeds | `lkif.py`, `analyse_*.py` | ✔ |
| Persistence designs A and B | `build_vpdperm_mms.py`, logs A/B, prereg F | ✔ |
| Multiscale | `analyse_multiscale*.py`, prereg G | ✔ |
| Preregistrations | 7 files | Present. Timing rests only on file modification times (below). |
| Calibration | score CSVs | ✔; the calibration year is recorded only for MY-LHP (2017) |
| Figures 1–9, A1–A4 | figure scripts | ✔ mapped (EMS files are resized re-renders, image r ≥ 0.992) |
| Figure 10, Eqs 4–5 | external package | not audited |

**Preregistration timing.** Last-modified times (UTC, from the run archive) are:

| File | Last modified | First related output |
|---|---|---|
| `prereg_lambir` | 2026-11-17 18:18 | MY-LHP outputs from 18:29 |
| `prereg_mms` | 20:27 | US-MMS outputs ~20:38 (from `.mat` header) |
| `prereg_E` | 2026-12-01 18:23 | five-site outputs from 18:23 |
| `prereg_F` | 2026-12-02 08:16 | persistence forcings 08:15–08:16; runs to 10:07 |
| `prereg_G` | 18:08 | `results_G` 18:16 |

These are last-modification times, not creation times or registered deposits. They support "recorded before analysis" for the Lambir, MMS and G predictions. They cannot establish that prereg E and F preceded their runs, because both were last edited in the same minute the runs began, consistent with the amendments the manuscript reports. Use "recorded with the analysis code before the analyses", not "pre-registered" in the formal sense, unless a timestamped deposit exists.

## 6. What was not done

- Forcing files were not regenerated from the FLUXNET zips.
- The original analysis scripts were not re-run end to end. Their outputs were checked by independent recomputation instead.
- Only 4 of 1,098 model runs were re-run.
- Not recomputed: prewhitening and surrogates, SM-window and reverse-flow specifications, leave-one-year-out prediction, joint-bootstrap ρ intervals, exact-discretisation variants, the 24-hour driver basis.
- Figure 10 and the analytical model were not examined.
- The sentence on FI-Hyy window sensitivity (48.1 % to 43.4 %, "an independent reconstruction") has no code in the audited materials. The 48.1 % baseline was confirmed (48.08 %).

Commands for each remaining step are in `Repository_Structure.md`.

## 7. Environment and commands used

| Item | Detail |
|---|---|
| Recalculation environment | Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pandas 3.0.5, matplotlib 3.11.2, on the same Ubuntu machine |
| Bootstrap seeds | 2026 (block), 2027–2037 (contrast years), 2028 (US-MMS scale intervals), 2029 (tower) |
| Daily checks | `make audit-daily` |
| Multiscale and extraction checks | `make audit-full RUN_DIR=…` |
| Contrast seeds | `make audit-contrasts NSEED=10` |
| Outputs | `reproducibility/audit_outputs/` |

## 8. Corrections recommended (original result → fresh result → proposed text)

| # | Item | Original | Fresh | Proposed |
|---|---|---|---|---|
| 1 | Hydraulic contrasts | "four of eight" | 5 of 8 by the stored bootstrap; 5–7 across seeds | Define the rule, use 2,000 replicates, report the count with its sensitivity |
| 2 | Root-zone SM | "depth-weighted mean" | Equal weights at FR-Pue and FI-Hyy | "probe mean (weights in Table 1)", with the weights added |
| 3 | FI-Hyy depths | 0.1, 0.3, 0.5, 0.7 m | 0.09, 0.33, 0.51, 0.65 m (to 2018) | Correct Table 1 |
| 4 | Stress function | "following CanVeg2" | Christoffersen function and CanVeg2 parameters applied to the Ball–Berry slope | "using the hydraulic-safety function and US-MMS parameters of CanVeg2 (Béland et al., 2026), applied here to the Ball–Berry slope" |
| 5 | Model version | "public MATLAB code" | Upstream archive with no licence, release or commit identifier | Cite the archive SHA-256 and the repository URL; obtain permission |
| 6 | Data release | "FLUXNET2025" | ONEFlux v1.3 r1 products, 2026-08-29 | Product names and PIDs (`Dataset_Inventory.csv`) |
| 7 | Table 4 and text | φ 0.80–0.81; r 0.01–0.07 | 0.79–0.81; −0.01 to 0.07 | Fix the rounding |
| 8 | Table 2 sentence | "at every site" | Not at MY-LHP N/R | "at every extratropical site and at GF-Guy" |
| 9 | Gap-filled SM | not mentioned | US-MMS 2018, FI-Hyy 2004 fully gap-filled | Report measured fractions and the ρ sensitivity (0.70 / 0.89) |
| 10 | Seeds and dt | not stated | see Section 3.5 | Add to Methods |
| 11 | Preregistration wording | "pre-registered" | Modification times only | "recorded before analysis", with an explanation |
