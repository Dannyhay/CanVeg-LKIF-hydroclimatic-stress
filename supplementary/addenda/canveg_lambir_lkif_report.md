# Can LKIF tell soil moisture from VPD? A CanVeg test at Lambir Hills

*17 Nov 2026. Claude for Dan Hagan. Pre-registration: `prereg_lambir_sm_vpd.md`, committed before any experiment ran. Figures are in `fig/`.*

## The question
Fareeha's paper reads LKIF information flow from soil moisture (SM) and VPD to GPP in humid forests. Observations cannot say whether those numbers are right.

So we built a forest where the answer is known:
- **Model and site.** CanVeg, driven by Lambir Hills' own tower record for 2013–2019. SM and VPD therefore keep their real co-variation.
- **Arms.** The model's response to SM is switched among three settings:
  - **N:** no SM control of stomata (legacy CanVeg);
  - **R:** a realistic sandy-loam soil curve for Lambir's Ultisol;
  - **S:** a "sensitive" clay-loam curve, chosen so the observed moisture range produces real drought stress.
- **True effect size.** Each arm is rerun twice, once with SM and once with VPD held at its seasonal climatology. The difference from the base run measures how much of the daily GPP variance each driver really causes.
- **Scoring.** LKIF (Liang 2021 multivariate, daily, with GPP, SM, VPD, Rg and Ta) is then scored against that truth.

## The story, figure by figure

### Figure 1: the three dry spells and what each arm does with them
- **Dry spells (panel a).** Lambir's root-zone moisture falls well below climatology in early 2014, Feb–Apr 2016 (El Niño) and Feb–Sep 2019.
- **Arm R stays unstressed.** With the generic sandy-loam curve, soil water potential never drops below −0.07 MPa, and the stomatal factor stays at 1.00 throughout.

  This is CanVeg2's Morgan Monroe lesson reappearing at a second site: **a generic retention curve gives no drought response at all.**
- **Arm S responds strongly (panel c).** The stomatal factor collapses in all three spells.
- **GPP (panel d).** S's GPP falls by 3–4 µmol m⁻² s⁻¹ in 2016 and 2019.

  The tower's GPP also dips in 2014, 2016 and 2019. S tracks the timing of those dips; N does not. That is suggestive, but S was not calibrated, and its daily skill is no better than N's (r 0.30 against 0.32). Treat the match as a hint, not evidence.

### Figure 2: truth against LKIF
- **The truth (panel a) is lopsided.**
  - SM explains 81.8 % of daily GPP variance in S, and 0.02 % in N and R.
  - VPD explains only 1.3–1.7 % in every arm. In this Ball–Berry model, stomata respond to leaf-surface humidity, and Lambir's humidity varies little.
- **LKIF's SM→GPP (panel b) gets the ranking right.** S gives the largest τ (8.9 % raw, 12.0 % on anomalies).
- **But N and R give a significant positive τ too** (3.5 % raw, 1.4 % anomalies), even though their true effect is 0.02 %.

  This is a **false positive**, and its mechanism can be traced. Wet soil today predicts a cloudier tomorrow: the partial correlation of SM(t) with Rg(t+1), given today's Rg, VPD and Ta, is −0.13. GPP responds to tomorrow's light, and the regression credits today's persistent soil moisture for it.
- **On the raw series, S's interval overlaps N's.** So the pre-registered detection test fails on the primary analysis. It passes on anomalies.
- **VPD→GPP (panel c) is not significant in any model arm.** That is consistent with VPD's true 1–2 % effect. My prediction that it would be significant was simply wrong about the model.
- **The tower is different.** It shows a significant raw VPD→GPP (3.1 %) and no SM→GPP. Caveat: DT partitioning puts a VPD term into tower GPP itself.

### Figure 3: flow that cannot exist
SM is prescribed in every arm, so GPP→SM is exactly zero by construction.

- **LKIF still reports a significant GPP→SM in N and R:** 4.2 % raw and 2.4 % on anomalies.
- **Adding precipitation as a sixth variable** (exploratory, not pre-registered) removes the false positive in N. It *creates* one in S (5–7 %).

So reverse-flow false positives of a few percent are the normal output of this estimator on daily forest data. They are not an exotic failure.

## Scorecard (pre-registered)
| | prediction | result |
|---|---|---|
| P1 | N: truth < 1 %, LKIF SM→GPP not significant | truth 0.02 % ✓; **LKIF significant (3.5 %): fail, false positive** |
| P2 | S: truth ≥ 5 %; τ significant and above N with no CI overlap | truth 82 % ✓; τ significant ✓; **raw CIs overlap: fail** (anomalies pass) |
| P3 | R ≈ N | **pass**: identical to 4 decimals |
| P4 | GPP→SM not significant anywhere | **fail in N and R** (4.2 %); pass in S and the tower |
| P5 | VPD→GPP significant in every arm | **fail in every arm**. The truth is only 1–2 %, so the prediction, not LKIF, was wrong |
| P6 | the ranking of τ(SM→GPP) matches the truth | **pass** (S > R = N) |
| P7 | signs in S (report only) | SM→GPP positive. Rg→GPP is *negative* (−3.7 %), although light increases GPP; see below |

## What this means for Fareeha's paper
1. **Magnitudes below about 5 % are not interpretable without a null.**
   - In a forest where SM truly does nothing, LKIF gave SM→GPP τ = 3.5 % and GPP→SM τ = 4.2 %, both "significant" under a block bootstrap.
   - Any coupling of that size in her results needs a surrogate or model null before it is read as causal.
2. **LKIF favours persistent drivers over fast ones.**
   - CanVeg's GPP has no memory: it responds to same-day weather.
   - Light is the strongest same-day driver of model GPP (r = 0.40 in N), yet LKIF gives Rg→GPP ≈ 0 in N and a *negative* τ in S and at the tower.
   - SM (lag-1 autocorrelation 0.97) gets credited; Rg (0.15) does not.
   - On daily data, a high SM→GPP against a low VPD→GPP can therefore reflect persistence as much as mechanism.
3. **The sign framework needs care.** Rg's negative τ would read as "stabiliser" under Fareeha's framework. Here it comes from the time structure (a fast driver, a memoryless response), not from the direction of the physical effect.
4. **The ranking survived.** Where the true SM effect was large, LKIF ranked it first. That supports reading her results comparatively, across biomes, rather than as absolute magnitudes.

## Limits
- **Single site and calibration.**
  - This is one site with a surrogate canopy profile (Pasoh lidar).
  - Calibration reached the edge of the pre-registered Vcmax grid (45). GPP is still biased low in the calibration window (−2.5 µmol m⁻² s⁻¹ half-hourly).
  - Daily model–tower skill is modest: GPP r 0.30–0.32; LE r 0.62 in N.
- **Model artefacts.**
  - Night-time sensible heat in legacy CanVeg is unrealistic (about −100 W m⁻²). This does not affect GPP.
  - S's drought response is deliberately strong, with the stomatal factor reaching 0. It is a designed truth, not a claim about Lambir.
- **Not a replica of her analysis.** The LKIF settings here are mine: daily data, five variables, raw and anomaly series, 30-day block bootstrap. Her exact preprocessing and normalisation may differ, so the numbers should be rerun through her own code before anything goes into the paper.

## Files
`CanVeg/lambir/`:
- the pre-registration;
- this report and `fig/`;
- `results_lambir.json` and `results_explore.json`;
- daily model outputs;
- the code.

The code covers:
- the patched CanVeg: `fSMStress.m`, `parameter_Lambir.m`, the vectorised `fConcMatrix.m`, `fLeafPsHypoMatrix.m` and `DispCanveg_vec.m`;
- `build_met.py`;
- `lkif.py`, `analyse.py`, `explore.py` and `figures.py`.
