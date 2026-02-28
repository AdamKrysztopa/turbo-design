# NASA HECC Validation Sheet — Progress Tracker

**Validation Target:** NASA HECC Centrifugal Compressor  
**Reference:** NASA/CR-2014-218114 & TM-20240003692  
**Script:** `my_scripts/nasa-hecc.py`  
**Companion:** `my_scripts/VALIDATION_PLAN.md` (full action details)  

---

## Source Lock & Basis (Mandatory)

### Source Revision Lock

| ID | Source | Revision | URL | Accessed Date | Owner |
|----|--------|----------|-----|---------------|-------|
| S1 | NASA/CR-2014-218114 | | | | |
| S2 | NASA/TM-2015-218455 | | | | |
| S3 | NASA/TM-20240003692/REV1 | | | | |
| S4 | NASA-HECC-Data-Archive.zip | | | | |
| S5 | GT2024 Part 1/2/3 | | | | |

### Active Validation Basis

| Field | Value |
|-------|-------|
| Geometry basis | ☐ Design-Intent / ☐ As-Manufactured |
| PR station basis | ☐ Diffuser exit / ☐ Deswirler exit |
| Source pack version tag | |
| Units convention validated? | ☐ Yes / ☐ No |

**Notes:**  

---

## Phase 0: Source & Dataset Lock

### Step 0.1 — Freeze Source Revisions and Measurement Basis

> **Date:**  
> **Commit:**  
> **What was done:**  

| Check | Value | Pass? |
|-------|-------|-------|
| S1–S5 revisions recorded | | |
| Geometry basis selected | | |
| PR station basis selected | | |
| Run header includes basis tags | | |

**Notes:**  

---

### Step 0.2 — Geometry Variant Matrix (DI vs AM)

> **Date:**  
> **Commit:**  
> **What was done:**  

| Variant | Source Files | PR | η_poly (%) | ψ | r₂ (m) | U₂ (m/s) | Notes |
|---------|--------------|----|------------|---|--------|----------|-------|
| Design-Intent (DI) | | | | | | | |
| As-Manufactured (AM) | | | | | | | |
| Δ(AM-DI) | | | | | | | |

**Notes:**  

---

### Step 0.3 — Units and Coordinate Conventions Check

> **Date:**  
> **Commit:**  
> **What was done:**  

| Check Point | Source Value (m) | Imported Value (m) | Abs Error (m) | Pass? |
|-------------|------------------|--------------------|---------------|-------|
| LE hub radius | | | | |
| LE shroud radius | | | | |
| TE hub radius | | | | |
| TE shroud radius | | | | |

**Threshold:** Abs error ≤ 1e-4 m  

**Notes:**  

---

## Acceptance Criteria

| Parameter | Target | Tolerance | Pass Range |
|-----------|--------|-----------|------------|
| Mass flow | 4.95 kg/s | ±0.05 kg/s | 4.90–5.00 kg/s |
| Total-to-total PR | 4.68 | ±0.20 | 4.48–4.88 |
| Polytropic efficiency | 85.5% | ±3.0% | 82.5–88.5% |
| Tip blade speed U₂ | 492 m/s | ±5 m/s | 487–497 m/s |
| Work factor ψ | 0.80 | ±0.02 | 0.77–0.83 |
| Tip radius r₂ | 0.21581 m | ±0.001 m | 0.2148–0.2168 m |

---

## Baseline (Pre-Fix State)

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **Configuration:** `num_streamlines=1`, backsweep=-37.5°, losses=0.035/0.055/0.025  

| Metric | Value | Target | Error | Status |
|--------|-------|--------|-------|--------|
| Mass flow | 4.950 kg/s | 4.95 kg/s | 0.0% | ✅ PASS |
| Tip radius r₂ | 0.22306 m | 0.21581 m | +3.4% | ❌ FAIL |
| Tip blade speed U₂ | 509.0 m/s | 492 m/s | +3.5% | ❌ FAIL |
| Work factor ψ | 0.9547 | 0.80 | +19.3% | ❌ FAIL |
| Impeller PR | 2.974 | ~3.9–4.2 | -23% | ❌ FAIL |
| Total-to-total PR | 3.172 | 4.68 | -32.2% | ❌ FAIL |
| Polytropic η | 53.58% | 85.5% | -31.9 pt | ❌ FAIL |

**Passing: 1/7 metrics — VALIDATION FAILED**

---

## Phase 1: Geometry Corrections

### Step 1.1 — Align Impeller TE Control Points

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Describe the exact changes made to hub_ctrl and shroud_ctrl)*  

| Metric | Before | After | Change | Status |
|--------|--------|-------|--------|--------|
| hub_ctrl[4] x | 0.255 m | | | |
| shroud_ctrl[3] x | 0.215 m | | | |
| Tip radius r₂ | 0.22306 m | | | |
| Tip blade speed U₂ | 509.0 m/s | | | |
| Work factor ψ | 0.9547 | | | |
| Total-to-total PR | 3.172 | | | |
| Polytropic η | 53.58% | | | |
| Solver converged? | Yes | | | |

**Notes:**  

---

### Step 1.2 — Switch to PCHIP Interpolation

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Describe interpolation change; note any import additions)*  

| Metric | Before (1.1) | After | Change | Status |
|--------|-------------|-------|--------|--------|
| Tip radius r₂ | | | | |
| Tip blade speed U₂ | | | | |
| Work factor ψ | | | | |
| Total-to-total PR | | | | |
| Polytropic η | | | | |
| All arrays finite? | | | | |
| Curves smooth (visual)? | | | | |

**Notes:**  

---

### Step 1.3 — Calibrate `impeller_hub_loc`

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Record the hub_loc sweep results and final selected value)*  

**Hub Location Sweep:**

| hub_loc | r_mean (m) | U₂ (m/s) | Δr from target |
|---------|-----------|----------|----------------|
| 0.50 | | | |
| 0.52 | | | |
| 0.54 | | | |
| 0.56 | | | |
| 0.58 | | | |
| 0.60 | | | |
| 0.62 | | | |
| 0.64 | | | |

**Selected `impeller_hub_loc`:** *(value)*  

| Metric | Before (1.2) | After | Change | Status |
|--------|-------------|-------|--------|--------|
| impeller_hub_loc | 0.62 | | | |
| Tip radius r₂ | | | | ○ Target: 0.2148–0.2168 m |
| Tip blade speed U₂ | | | | ○ Target: 487–497 m/s |
| Work factor ψ | | | | |
| Total-to-total PR | | | | |
| Polytropic η | | | | |

**Notes:**  

---

### Step 1.4 — Add Blade Placement Diagnostics

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Describe diagnostic code added; paste assertion output)*  

| Check | Value | Target | Pass? |
|-------|-------|--------|-------|
| r_mean at blade | | 0.21581 m | |
| U₂ at blade | | 492 m/s | |
| Assertion passes? | | Yes | |

**Notes:**  

---

## Phase 1 Checkpoint

| Metric | Baseline | After Phase 1 | Improvement | Status |
|--------|----------|--------------|-------------|--------|
| Tip radius r₂ | 0.22306 m | | | |
| Tip blade speed U₂ | 509.0 m/s | | | |
| Work factor ψ | 0.9547 | | | |
| Total-to-total PR | 3.172 | | | |
| Polytropic η | 53.58% | | | |

**Phase 1 complete?** ☐ Yes / ☐ No  

---

## Phase 2: Single-Streamline Performance Tuning

### Step 2.1 — Backsweep Angle Sweep

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Record parametric sweep of backsweep angle)*  

**Backsweep Angle Sweep Results:**

| Backsweep (°) | ψ | PR | η_poly (%) | Notes |
|--------------|---|--------|-----------|-------|
| -35.0 | | | | |
| -35.5 | | | | |
| -36.0 | | | | |
| -36.5 | | | | |
| -37.0 | | | | |
| -37.5 | | | | (current) |
| -38.0 | | | | |

**Selected backsweep angle:** *(value)*  
**Justification:** *(ψ in [0.79, 0.81])*  

| Metric | Before | After | Change | Status |
|--------|--------|-------|--------|--------|
| Backsweep angle | -37.5° | | | |
| Work factor ψ | | | | ○ Target: 0.77–0.83 |
| Total-to-total PR | | | | |
| Polytropic η | | | | |

**Notes:**  

---

### Step 2.2 — Confirm Measurement Station

> **Date:**  
> **What was done:**  
> *(Record which NASA document section was reviewed)*  

| Question | Answer |
|----------|--------|
| Measurement station (impeller/diffuser/deswirler exit)? | |
| Original target PR | 4.68 |
| Revised target PR (if changed) | |
| Source document & section | |
| Confidence (high/medium/low) | |

**Notes:**  

---

### Step 2.3 — Loss Coefficient Sensitivity Study

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Record loss coefficient sensitivity sweep)*  

**Loss Sensitivity Table:**

| Case | Impeller Loss | Diffuser Loss | Deswirler Loss | PR | η_poly (%) | Notes |
|------|--------------|--------------|----------------|--------|-----------|-------|
| Baseline | 0.035 | 0.055 | 0.025 | | | |
| -20% all | 0.028 | 0.044 | 0.020 | | | |
| +20% all | 0.042 | 0.066 | 0.030 | | | |
| Low diffuser | 0.035 | 0.035 | 0.025 | | | |
| High diffuser | 0.035 | 0.075 | 0.025 | | | |
| Best-fit | | | | | | |

**Selected loss coefficients:**  
- Impeller: *(value)*  
- Diffuser: *(value)*  
- Deswirler: *(value)*  

**Notes:**  

---

## Phase 2 Checkpoint

| Metric | After Phase 1 | After Phase 2 | Improvement | Status |
|--------|--------------|--------------|-------------|--------|
| Work factor ψ | | | | ○ Target: 0.77–0.83 |
| Total-to-total PR | | | | ○ Target (1-SL): 3.2–3.5 |
| Polytropic η | | | | ○ Expected: 50–65% (1-SL) |
| Backsweep angle | -37.5° | | | |
| Loss coefficients | 0.035/0.055/0.025 | | | |

**Phase 2 complete?** ☐ Yes / ☐ No  

---

## Phase 3: Multi-Streamline Enablement

### Step 3.1 — 3 Streamlines

> **Date:**  
> **Commit:**  
> **What was done:**  
> *(Describe any solver parameter changes needed for convergence)*  

| Property | Value |
|----------|-------|
| num_streamlines | 3 |
| Solver converged? | |
| Wall-clock time (s) | |
| Any NaN/inf? | |
| Solver relaxation factor (if added) | |
| Max iterations (if added) | |

| Metric | 1-SL (Phase 2) | 3-SL | Change | Status |
|--------|----------------|------|--------|--------|
| Total-to-total PR | | | | |
| Polytropic η | | | | |
| Work factor ψ | | | | |
| Mass flow | | | | |

**Notes:**  

---

### Step 3.2 — 5 Streamlines

> **Date:**  
> **Commit:**  
> **What was done:**  

| Property | Value |
|----------|-------|
| num_streamlines | 5 |
| Solver converged? | |
| Wall-clock time (s) | |
| Any NaN/inf? | |

| Metric | 3-SL | 5-SL | Change | Status |
|--------|------|------|--------|--------|
| Total-to-total PR | | | | |
| Polytropic η | | | | |
| Work factor ψ (mean) | | | | |
| ψ (hub) | | | | |
| ψ (shroud) | | | | |

**Per-Streamline Breakdown (5-SL):**

| Streamline | Span % | r (m) | U (m/s) | ψ | PR_local |
|-----------|--------|-------|---------|---|---------|
| 1 (hub) | 0% | | | | |
| 2 | 25% | | | | |
| 3 (mid) | 50% | | | | |
| 4 | 75% | | | | |
| 5 (shroud) | 100% | | | | |

**Notes:**  

---

### Step 3.3 — 7 Streamlines (Target)

> **Date:**  
> **Commit:**  
> **What was done:**  

| Property | Value |
|----------|-------|
| num_streamlines | 7 |
| Solver converged? | |
| Wall-clock time (s) | |
| Any NaN/inf? | |

| Metric | 5-SL | 7-SL | Target | Pass? |
|--------|------|------|--------|-------|
| Mass flow | | | 4.90–5.00 kg/s | |
| Total-to-total PR | | | 4.48–4.88 | |
| Polytropic η | | | 82.5–88.5% | |
| Work factor ψ | | | 0.77–0.83 | |
| Tip radius r₂ | | | 0.2148–0.2168 m | |
| Tip blade speed U₂ | | | 487–497 m/s | |

**PRIMARY VALIDATION CHECKPOINT — 7 Streamlines:**  
**Result:** ☐ PASS / ☐ FAIL  

**Notes:**  

---

## Phase 3 Checkpoint

| Metric | 1-SL (Phase 2) | 3-SL | 5-SL | 7-SL | Target | Status |
|--------|----------------|------|------|------|--------|--------|
| PR | | | | | 4.48–4.88 | |
| η_poly | | | | | 82.5–88.5% | |
| ψ | | | | | 0.77–0.83 | |

**Phase 3 complete?** ☐ Yes / ☐ No  

---

## Phase 4: Final Validation & Documentation

### Step 4.1 — Final Loss Tuning (Multi-Streamline)

> **Date:**  
> **Commit:**  
> **What was done:**  

**Final Loss Tuning Iterations:**

| Iteration | Impeller | Diffuser | Deswirler | PR | η_poly (%) | PR Pass? | η Pass? |
|-----------|---------|---------|-----------|--------|-----------|----------|---------|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| Final | | | | | | | |

**Final loss coefficients:**  
- Impeller: *(value)*  
- Diffuser: *(value)*  
- Deswirler: *(value)*  

**Both PR and η pass simultaneously?** ☐ Yes / ☐ No  

---

### Step 4.2 — Speed Line Validation

> **Date:**  
> **Commit:**  
> **What was done:**  

**Speed Line Results (Final Configuration):**

| Speed % | RPM | Mass Flow (kg/s) | PR | η_poly (%) | Converged? |
|---------|-----|-------------------|--------|-----------|------------|
| 70% | 15,252 | | | | |
| 85% | 18,521 | | | | |
| 100% | 21,789 | | | | |
| 105% | 22,878 | | | | |

**Trend check:**
- PR increases with RPM? ☐ Yes / ☐ No  
- η peaks near 100% speed? ☐ Yes / ☐ No  
- All speeds converge? ☐ Yes / ☐ No  

**Notes:**  

---

### Step 4.3 — Tip Clearance Sensitivity (Validation Robustness)

> **Date:**  
> **Commit:**  
> **What was done:**  

| Clearance Case | Clearance Value | PR | η_poly (%) | ΔPR vs Nominal | Δη vs Nominal | Pass? |
|----------------|-----------------|----|------------|----------------|---------------|-------|
| Low | | | | | | |
| Nominal | | | | 0 | 0 | |
| High | | | | | | |

**Robustness:** ☐ Stable / ☐ Marginal / ☐ Unstable  

**Notes:**  

---

### Step 4.4 — Final Documentation

> **Date:**  
> **Commit:**  

**Final Configuration Summary:**

| Parameter | Value |
|-----------|-------|
| num_streamlines | |
| Backsweep angle (°) | |
| impeller_hub_loc | |
| impeller_shroud_loc | |
| Impeller loss coefficient | |
| Diffuser loss coefficient | |
| Deswirler loss coefficient | |
| Interpolation method | |
| hub_ctrl[4] x (m) | |
| shroud_ctrl[3] x (m) | |
| Geometry basis (DI/AM) | |
| PR station basis | |
| Source pack version tag | |

**Final Validation Results:**

| Metric | Value | Target | Error | Status |
|--------|-------|--------|-------|--------|
| Mass flow | | 4.95 kg/s | | |
| Total-to-total PR | | 4.68 | | |
| Polytropic η | | 85.5% | | |
| Tip blade speed U₂ | | 492 m/s | | |
| Work factor ψ | | 0.80 | | |
| Tip radius r₂ | | 0.21581 m | | |

**Overall Validation:** ☐ PASS / ☐ FAIL  
**Passing Metrics:** __ / 6  

---

## Phase 5: Future Enhancements (Advanced Loss Models)

*To be completed if Phase 4 is insufficient for accurate target matching.*

### Step 5.1 — Implement Comprehensive `CompressorLoss` Class

> **Date:**  
> **Commit:**  
> **What was done:**  

**New Loss Model Sub-components Implemented:**
- [ ] Incidence Loss
- [ ] Tip Clearance Loss
- [ ] Secondary/Mixing Loss
- [ ] Mach/Reynolds Corrections

| Metric | Phase 4 | Phase 5 | Change | Status |
|--------|---------|---------|--------|--------|
| Total-to-total PR | | | | |
| Polytropic η | | | | |
| Setup fully physics-based? | No | Yes | | |

**Notes:**  

---

## Change Log

| Date | Step | Developer | Summary |
|------|------|-----------|---------|
| 2026-02-28 | Baseline | *(name)* | Initial measurements recorded; 1/7 metrics passing |
| | | | |
| | | | |
| | | | |
| | | | |

---

## Notes & Observations

*(Use this section for any additional observations, issues encountered, or deviations from the plan)*

---
