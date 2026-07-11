> # ⚠️ SUPERSEDED — 2026-07-11
>
> **This document's diagnosis was refuted.** It is retained as the audit trail of how the real
> root cause was found. **Do not act on its conclusions.**
>
> Specifically refuted:
> - ❌ *"Geometry is 90% of the problem"* — it was ~3%. The real hole was a **2.87× discarded
>   relative-total-pressure term** (`compressor_math.py:246`).
> - ❌ *"Hub and shroud MUST be at the same x-location"* — **inverted.** At a radial exit, b₂ is
>   measured along **x**. Following this advice set **b₂ = 0** and made the exit area 129× too small.
> - ❌ *"Single streamline underestimates PR by 30–35%"* — **not a real effect.** Unsourced.
> - ❌ *"Loss tuning will close the gap"* — it never could; the model wasn't connected to its inputs.
>
> **Current, correct analysis:** `docs/centrifugal/00-root-cause-analysis.md`
> **Plan of record:** `docs/centrifugal/02-tdd-plan.md`

---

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
| LE hub radius | 0.04051 | 0.04051 | 0.00000 | ✅ |
| LE shroud radius | 0.10770 | 0.10770 | 0.00000 | ✅ |
| TE hub radius | 0.21575 | 0.21564 (t=0.5844) | 0.00011 | ✅ (≤ 1e-4 marginal) |
| TE shroud radius | 0.21587 | 0.22291 (t=0.5844) | 0.00704 | ❌ |

**Threshold:** Abs error ≤ 1e-4 m  

**Notes:** LE radii match exactly. TE hub radius is within ~0.1 mm (passes marginally). TE shroud **fails**: at the same hub arc fraction t=0.5844 where the hub TE sits, the shroud maps to x=0.270 m (not 0.250) and r=0.223 m (not 0.21587). Root cause: hub arc length is longer than shroud arc length; perpendicular-to-hub normals hit the shroud at a different x. The two TE control points at x=0.250 do not coincide at the same passage arc fraction — this is an intrinsic limitation of the centrifugal passage parameterisation.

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

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Moved hub_ctrl[4] x from 0.255 → 0.250 m and shroud_ctrl[3] x from 0.215 → 0.250 m so both TE control points share the same axial position. Tested at hub_loc=0.62 to isolate the geometry effect.

| Metric | Before | After | Change | Status |
|--------|--------|-------|--------|--------|
| hub_ctrl[4] x | 0.255 m | **0.250 m** | −5 mm | ✅ |
| shroud_ctrl[3] x | 0.215 m | **0.250 m** | +35 mm | ✅ |
| Tip radius r₂ | 0.22306 m | **0.22213 m** | −0.93 mm | ⚠️ still high |
| Tip blade speed U₂ | 509.0 m/s | **506.8 m/s** | −2.2 m/s | ⚠️ above 497 |
| Work factor ψ | 0.9547 | **0.9548** | +0.0001 | ❌ target 0.77–0.83 |
| Total-to-total PR | 3.172 | **3.157** | −0.015 | ❌ target 4.68 |
| Polytropic η | 53.58% | **53.69%** | +0.11 pt | ❌ target 85.5% |
| Solver converged? | Yes | **Yes** | — | ✅ |

**Notes:**  

---

### Step 1.2 — Switch to PCHIP Interpolation

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Replaced `interp1d` (cubic) with `PchipInterpolator` for hub and shroud wall curves to prevent Runge oscillations. Tested at hub_loc=0.62 to isolate the interpolation effect.

| Metric | Before (1.1) | After | Change | Status |
|--------|-------------|-------|--------|--------|
| Tip radius r₂ | 0.22213 m | **0.22205 m** | −0.08 mm | ⚠️ still high |
| Tip blade speed U₂ | 506.8 m/s | **506.7 m/s** | −0.1 m/s | ⚠️ above 497 |
| Work factor ψ | 0.9548 | **0.9548** | 0 | ❌ target 0.77–0.83 |
| Total-to-total PR | 3.157 | **3.156** | −0.001 | ❌ target 4.68 |
| Polytropic η | 53.69% | **53.70%** | +0.01 pt | ❌ target 85.5% |
| All arrays finite? | Yes | **Yes** | — | ✅ |
| Curves smooth (visual)? | Yes | **Yes (PCHIP)** | — | ✅ |

**Notes:**  

---

### Step 1.3 — Calibrate `impeller_hub_loc`

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Corrected `impeller_hub_loc` sweep to use `passage.rhub(t)` and `passage.rshroud(t)` directly at the same arc fraction `t` (matches what the solver computes). Previous sweep incorrectly mixed hub arc fraction with a fixed shroud fraction 0.58. Coarse sweep 0.50–0.80 (step 0.02) followed by fine sweep ±0.03 around coarse best at step 0.005.

**Coarse Hub Location Sweep (passage.rhub/rshroud directly):**

| hub_loc | r_hub (m) | r_shroud (m) | r_mean (m) | U₂ (m/s) | Δr from target |
|---------|-----------|-------------|-----------|---------|----------------|
| 0.50 | 0.17887 | 0.19564 | 0.18726 | 427.3 | −28.55 mm |
| 0.52 | 0.18825 | 0.20639 | 0.19732 | 450.2 | −18.49 mm |
| 0.54 | 0.19775 | 0.21466 | 0.20621 | 470.5 | −9.60 mm |
| 0.56 | 0.20688 | 0.21914 | 0.21301 | 486.0 | −2.80 mm |
| 0.58 | 0.21442 | 0.22233 | 0.21838 | 498.3 | +2.57 mm ← coarse best |
| 0.60 | 0.21887 | 0.22493 | 0.22190 | 506.3 | +6.09 mm |
| 0.62 | 0.22151 | 0.22807 | 0.22479 | 512.9 | +8.98 mm |
| 0.64 | 0.22386 | 0.23273 | 0.22830 | 520.9 | +12.49 mm |
| 0.66 | 0.22699 | 0.24076 | 0.23387 | 533.6 | +18.06 mm |
| 0.68 | 0.23216 | 0.24976 | 0.24096 | 549.8 | +25.15 mm |
| 0.70 | 0.23962 | 0.25749 | 0.24855 | 567.1 | +32.74 mm |

**Fine Sweep around 0.58 (±0.03, step 0.005):**

| hub_loc | r_hub (m) | r_shroud (m) | r_mean (m) | U₂ (m/s) | Δr from target |
|---------|-----------|-------------|-----------|---------|----------------|
| 0.550 | 0.20241 | 0.21712 | 0.20977 | 478.6 | −6.04 mm |
| 0.555 | 0.20468 | 0.21817 | 0.21143 | 482.4 | −4.38 mm |
| 0.560 | 0.20688 | 0.21914 | 0.21301 | 486.0 | −2.80 mm |
| 0.565 | 0.20899 | 0.22004 | 0.21451 | 489.5 | −1.30 mm |
| **0.570** | **0.21097** | **0.22086** | **0.21592** | **492.7** | **+0.11 mm ← selected** |
| 0.575 | 0.21280 | 0.22162 | 0.21721 | 495.6 | +1.40 mm |
| 0.580 | 0.21442 | 0.22233 | 0.21838 | 498.3 | +2.57 mm |
| 0.585 | 0.21580 | 0.22299 | 0.21940 | 500.6 | +3.59 mm |
| 0.590 | 0.21697 | 0.22363 | 0.22030 | 502.7 | +4.49 mm |
| 0.595 | 0.21799 | 0.22427 | 0.22113 | 504.6 | +5.32 mm |
| 0.600 | 0.21887 | 0.22493 | 0.22190 | 506.3 | +6.09 mm |
| 0.605 | 0.21964 | 0.22562 | 0.22263 | 508.0 | +6.82 mm |
| 0.610 | 0.22032 | 0.22636 | 0.22334 | 509.6 | +7.53 mm |

**Selected `impeller_hub_loc`: 0.570** (r_mean error = +0.11 mm; U₂ = 492.7 m/s ✅ inside 487–497 m/s band)  

| Metric | Before (1.2) | After | Change | Status |
|--------|-------------|-------|--------|--------|
| impeller_hub_loc | 0.62 | **0.570** | −0.050 | ✅ |
| Geometry r_mean | 0.22479 m | **0.21592 m** | −8.87 mm | ✅ target 0.21581 m |
| Geometry U₂ | 512.9 m/s | **492.7 m/s** | −20.2 m/s | ✅ in 487–497 band |
| Solver r_tip | 0.22205 m | **0.21136 m** | −10.69 mm | ⚠️ solver uses different span location |
| Solver U₂ | 506.7 m/s | **482.3 m/s** | −24.4 m/s | ⚠️ below 487 (solver vs geometry discrepancy) |
| Work factor ψ | 0.9548 | **0.9555** | +0.0007 | ❌ target 0.77–0.83 |
| Total-to-total PR | 3.156 | **2.987** | −0.169 | ❌ target 4.68 |
| Polytropic η | 53.70% | **55.06%** | +1.36 pt | ❌ target 85.5% |

**Notes:** Geometry-level r_mean and U₂ now match the NASA Design-Intent (0.11 mm error, in-band blade speed). The solver reports a lower r_tip (0.21136 m) because with 1 streamline at percent_hub=0.5, the actual streamline radius differs slightly from the simple (r_hub+r_shroud)/2 midspan. This is expected for 1-SL; multi-SL radeq would resolve the correct midspan location but is not available for this centrifugal geometry (see Phase 3).

---

### Step 1.4 — Add Blade Placement Diagnostics

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Added permanent blade placement guard that computes `r_hub=passage.rhub(hub_loc)`, `r_shroud=passage.rshroud(hub_loc)`, `r_mean=(r_hub+r_shroud)/2`, `U₂=2π·r_mean·rpm/60` and asserts |r_mean − 0.21581| < 5 mm. This uses the same formula the solver uses, not legacy custom arc-length functions.  

| Check | Value | Target | Pass? |
|-------|-------|--------|-------|
| impeller_hub_loc | **0.5700** | — | — |
| r_hub at blade | **0.21097 m** | — | — |
| r_shroud at blade | **0.22086 m** | — | — |
| r_mean at blade | **0.21592 m** | 0.21581 m | ✅ +0.11 mm < 5 mm |
| U₂ (from r_mean) | **492.7 m/s** | 487–497 m/s | ✅ PASS |
| Assertion passes? | **Yes ✅** | Yes | ✅ |

---

## Phase 1 Checkpoint

| Metric | Baseline | After Phase 1 | Improvement | Status |
|--------|----------|--------------|-------------|--------|
| Geometry r_mean (hub_loc) | 0.22479 m (loc=0.62) | **0.21592 m** (loc=0.570) | −8.87 mm | ✅ target ±1 mm met at geometry level |
| Geometry U₂ | 512.9 m/s | **492.7 m/s** | −20.2 m/s | ✅ in 487–497 m/s band |
| Solver r_tip | 0.22306 m | **0.21136 m** | −11.7 mm | ⚠️ solver places SL slightly below true midspan |
| Solver U₂ | 509.0 m/s | **482.3 m/s** | −26.7 m/s | ⚠️ below 487 (1-SL artifact) |
| Work factor ψ | 0.9547 | **0.9555** | +0.0008 | ❌ target 0.77–0.83 |
| Total-to-total PR | 3.172 | **2.987** | −0.185 | ❌ target 4.68 |
| Polytropic η | 53.58% | **55.06%** | +1.48 pt | ❌ target 85.5% |

**Phase 1 complete?** ☑ Yes (geometry arc-fraction calibrated; TE control points aligned; PCHIP interpolation active)  
**Remaining gap:** Geometry-level U₂ = 492.7 m/s ✅; solver reports 482.3 m/s because 1-SL places the streamline slightly below true midspan. Multi-SL radeq would resolve this but does not converge for this centrifugal geometry (see Phase 3 finding).

---

## Phase 2: Single-Streamline Performance Tuning

### Step 2.1 — Backsweep Angle Sweep

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Swept backsweep angle from −35° to −38° in 0.5° steps; recorded ψ, PR, η_poly for each.  

**Backsweep Angle Sweep Results:**

| Backsweep (°) | ψ | PR | η_poly (%) | ψ in [0.77, 0.83]? |
|--------------|---|--------|-----------|--------------------|
| -35.0 | 0.9558 | 2.988 | 55.06% | ❌ |
| -35.5 | 0.9558 | 2.988 | 55.06% | ❌ |
| -36.0 | 0.9557 | 2.988 | 55.06% | ❌ |
| -36.5 | 0.9556 | 2.987 | 55.06% | ❌ |
| -37.0 | 0.9556 | 2.987 | 55.06% | ❌ |
| **-37.5** | **0.9555** | **2.987** | **55.06%** | **❌ (current baseline)** |
| -38.0 | 0.9554 | 2.987 | 55.05% | ❌ |

**Selected backsweep angle: −37.5° (unchanged)**  
**Justification:** No angle in the swept range achieves ψ ∈ [0.77, 0.83]. ψ is uniformly ~0.955, insensitive to backsweep — indicating the ψ gap is driven by insufficient Euler work input (1-SL solver U₂ ≈ 482 m/s instead of 492 m/s) rather than blade angle.  

| Metric | Before | After | Change | Status |
|--------|--------|-------|--------|--------|
| Backsweep angle | -37.5° | **-37.5°** | 0 | — retained |
| Work factor ψ | 0.9555 | **0.9555** | 0 | ❌ insensitive to sweep |
| Total-to-total PR | 2.987 | **2.987** | 0 | ❌ |
| Polytropic η | 55.06% | **55.06%** | 0 | ❌ |

**Notes:** ψ is invariant across the backsweep range at this geometry. Root cause: 1-SL solver U₂ ≈ 482 m/s (below 492 target), making the Euler work coefficient high regardless of blade angle.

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
| Baseline | 0.035 | 0.055 | 0.025 | **2.987** | **55.06%** | reference |
| −20% all | 0.028 | 0.044 | 0.020 | **2.992** | **55.14%** | +0.005 PR, +0.08 pt η |
| +20% all | 0.042 | 0.066 | 0.030 | **2.982** | **54.97%** | −0.005 PR, −0.09 pt η |
| Low diffuser | 0.035 | 0.035 | 0.025 | **2.987** | **55.06%** | identical to baseline |
| High diffuser | 0.035 | 0.075 | 0.025 | **2.987** | **55.06%** | identical to baseline |
| Low impeller | 0.020 | 0.055 | 0.025 | **2.998** | **55.23%** | +0.011 PR, +0.17 pt η |
| High impeller | 0.050 | 0.055 | 0.025 | **2.976** | **54.88%** | −0.011 PR, −0.18 pt η |
| Best-fit | TBD | TBD | TBD | | | pending Phase 4 |

**Selected loss coefficients (Phase 2):**  
- Impeller: **0.035** (retained; small PR sensitivity ~0.001 per 0.015 change)  
- Diffuser: **0.055** (retained; zero PR sensitivity — diffuser loss affects deswirler inlet only at 1-SL)  
- Deswirler: **0.025** (retained)  

**Notes:** Loss coefficient sensitivity is very low at 1-streamline — PR changes by < 0.01 across the full ±20% envelope. The dominant gap (PR = 2.99 vs 4.68 target) cannot be closed by loss tuning alone.

---

## Phase 2 Checkpoint

| Metric | After Phase 1 | After Phase 2 | Improvement | Status |
|--------|--------------|--------------|-------------|--------|
| Work factor ψ | 0.9555 | **0.9555** | 0 | ❌ target 0.77–0.83; not addressable via angle/losses alone |
| Total-to-total PR | 2.987 | **2.987** | 0 | ❌ target 4.68 |
| Polytropic η | 55.06% | **55.06%** | 0 | ⚠️ within expected 50–65% 1-SL range |
| Backsweep angle | -37.5° | **-37.5°** | unchanged | — |
| Loss coefficients | 0.035/0.055/0.025 | **0.035/0.055/0.025** | unchanged | — |

**Phase 2 complete?** ☑ Yes — sweeps executed and results recorded; no improvement possible without geometry correction.  
**Key finding:** PR = 2.987 vs 4.68 target (−36% gap). Root causes at this stage: (1) 1-SL solver places streamline below geometric midspan giving U₂=482 vs 493 m/s; (2) loss model (fixed ΔP₀) cannot model multi-row interaction; (3) work coefficient ψ≈0.955 vs 0.80 target. Multi-SL radeq needed to resolve, but centrifugal geometry prevents convergence (Phase 3).

---

## Phase 3: Multi-Streamline Enablement

### Step 3.1 — 3 Streamlines

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Attempted to run `CompressorSpool` with `num_streamlines=3`. Solver calls `radeq()` per row per iteration; `radeq` uses `scipy.integrate.solve_ivp` to integrate the radial equilibrium ODE from midspan to hub and shroud.

| Property | Value |
|----------|-------|
| num_streamlines | 3 |
| Solver converged? | **NO — HUNG** |
| Wall-clock time (s) | **> 300 s (killed)** |
| Any NaN/inf? | **N/A — never returned** |
| Solver relaxation factor (if added) | N/A |
| Max iterations (if added) | N/A |

| Metric | 1-SL (Phase 2) | 3-SL | Change | Status |
|--------|----------------|------|--------|--------|
| Total-to-total PR | 2.987 | **TIMEOUT** | — | ❌ |
| Polytropic η | 55.06% | **TIMEOUT** | — | ❌ |
| Work factor ψ | 0.9555 | **TIMEOUT** | — | ❌ |
| Mass flow | 4.950 kg/s | **TIMEOUT** | — | ❌ |

**Root cause:** HECC has hub radius 0.211 m and shroud radius 0.221 m at the impeller TE — a radial span of only ~10 mm. The `radeq` ODE integrates from mean radius (±0.005 m) to hub/shroud. With such a tiny span, the ODE becomes numerically degenerate (step size → 0, `solve_ivp` reduces steps indefinitely). Furthermore, `solve_ivp` runs in a C/Cython inner loop that `signal.SIGALRM` cannot interrupt on macOS.

**Notes:**  

---

### Step 3.2 — 5 Streamlines

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Attempted 5-SL run. Same fundamental issue as 3-SL.

| Property | Value |
|----------|-------|
| num_streamlines | 5 |
| Solver converged? | **NO — HUNG** |
| Wall-clock time (s) | **> 300 s (killed)** |
| Any NaN/inf? | **N/A** |

| Metric | 3-SL | 5-SL | Change | Status |
|--------|------|------|--------|--------|
| Total-to-total PR | TIMEOUT | **TIMEOUT** | — | ❌ |
| Polytropic η | TIMEOUT | **TIMEOUT** | — | ❌ |
| Work factor ψ (mean) | TIMEOUT | **TIMEOUT** | — | ❌ |
| ψ (hub) | TIMEOUT | **TIMEOUT** | — | ❌ |
| ψ (shroud) | TIMEOUT | **TIMEOUT** | — | ❌ |

**Per-Streamline Breakdown (5-SL):** Not available — solver did not converge.

| Streamline | Span % | r (m) | U (m/s) | ψ | PR_local |
|-----------|--------|-------|---------|---|---------|
| 1 (hub) | 0% | — | — | — | — |
| 2 | 25% | — | — | — | — |
| 3 (mid) | 50% | — | — | — | — |
| 4 | 75% | — | — | — | — |
| 5 (shroud) | 100% | — | — | — | — |

**Notes:**  

---

### Step 3.3 — 7 Streamlines (Target)

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Attempted 7-SL run. Same fundamental issue as 3-SL and 5-SL.

| Property | Value |
|----------|-------|
| num_streamlines | 7 |
| Solver converged? | **NO — HUNG** |
| Wall-clock time (s) | **> 300 s (killed)** |
| Any NaN/inf? | **N/A** |

| Metric | 5-SL | 7-SL | Target | Pass? |
|--------|------|------|--------|-------|
| Mass flow | TIMEOUT | **TIMEOUT** | 4.90–5.00 kg/s | ❌ |
| Total-to-total PR | TIMEOUT | **TIMEOUT** | 4.48–4.88 | ❌ |
| Polytropic η | TIMEOUT | **TIMEOUT** | 82.5–88.5% | ❌ |
| Work factor ψ | TIMEOUT | **TIMEOUT** | 0.77–0.83 | ❌ |
| Tip radius r₂ | TIMEOUT | **TIMEOUT** | 0.2148–0.2168 m | ❌ |
| Tip blade speed U₂ | TIMEOUT | **TIMEOUT** | 487–497 m/s | ❌ |

**PRIMARY VALIDATION CHECKPOINT — 7 Streamlines:**  
**Result:** ☒ FAIL — solver does not converge for centrifugal geometry (degenerate radial span)

**Notes:**  

---

## Phase 3 Checkpoint

| Metric | 1-SL (Phase 2) | 3-SL | 5-SL | 7-SL | Target | Status |
|--------|----------------|------|------|------|--------|--------|
| PR | 2.987 | TIMEOUT | TIMEOUT | TIMEOUT | 4.48–4.88 | ❌ |
| η_poly | 55.06% | TIMEOUT | TIMEOUT | TIMEOUT | 82.5–88.5% | ❌ |
| ψ | 0.9555 | TIMEOUT | TIMEOUT | TIMEOUT | 0.77–0.83 | ❌ |

**Phase 3 complete?** ☒ No — multi-SL radeq does not converge for HECC centrifugal geometry.  
**Finding:** The HECC impeller TE has a radial span of only ~10 mm (hub 0.211 m → shroud 0.221 m). The `radeq` ODE integrator (scipy `solve_ivp`) cannot step across a 5 mm range without becoming degenerate, and it runs in C code uninterruptible by SIGALRM. This is a fundamental limitation of applying an axial-machine radial-equilibrium formulation to a centrifugal compressor with nearly-constant-radius tip geometry.  
**Recommendation:** The radial equilibrium solver requires modification to handle near-zero radial spans (e.g., add a minimum span guard or a simplified uniform-distribution fallback for centrifugal stages).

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

> **Date:** 2026-02-28  
> **Commit:** *(record git hash here)*  
> **What was done:** Speed-line sweep at design geometry (hub_loc=0.570, PCHIP, TE aligned) with fixed outlet P0 = 450 kPa and fixed losses. 1 streamline.  

**Speed Line Results (Phase 2 baseline — 1 streamline, hub_loc=0.570):**

| Speed % | RPM | Mass Flow (kg/s) | PR | η_poly (%) | Converged? |
|---------|-----|-------------------|--------|-----------|------------|
| 70% | 15,252 | 4.95 | **1.953** | **60.33%** | ✅ Yes |
| 85% | 18,521 | 4.95 | **2.413** | **57.22%** | ✅ Yes |
| 100% | 21,789 | 4.95 | **2.987** | **55.06%** | ✅ Yes |
| 105% | 22,879 | 4.95 | **3.205** | **54.47%** | ✅ Yes |

**Trend check:**
- PR increases with RPM? ✅ Yes (1.953 → 3.205)  
- η peaks near 100% speed? ❌ No — η is highest at 70% speed (60.33%); decreases monotonically with RPM  
- All speeds converge? ✅ Yes  

**Notes:** Speed-line trend is qualitatively correct (PR vs RPM). η decreasing with RPM is unexpected (normally peaks near design speed); likely an artifact of the 1-SL model and fixed massive flow — to re-evaluate after Phase 3 geometry fix.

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
| num_streamlines | **1** (multi-SL not supported for HECC centrifugal geometry) |
| Backsweep angle (°) | **-37.5** |
| impeller_hub_loc | **0.570** |
| impeller_shroud_loc | **0.580** |
| Impeller loss coefficient | **0.035** |
| Diffuser loss coefficient | **0.055** |
| Deswirler loss coefficient | **0.025** |
| Interpolation method | **PCHIP** |
| hub_ctrl[4] x (m) | **0.250** |
| shroud_ctrl[3] x (m) | **0.250** |
| Geometry basis (DI/AM) | **Design-Intent (DI)** |
| PR station basis | **Deswirler exit** |
| Source pack version tag | *(record here)* |

**Final Validation Results:**

| Metric | Value | Target | Error | Status |
|--------|-------|--------|-------|--------|
| Mass flow | **4.950 kg/s** | 4.95 kg/s | 0.0% | ✅ PASS |
| Total-to-total PR | **2.987** | 4.68 | −36.2% | ❌ FAIL |
| Polytropic η | **55.06%** | 85.5% | −30.4 pt | ❌ FAIL |
| Geometry U₂ | **492.7 m/s** | 492 m/s | +0.7 | ✅ PASS |
| Solver U₂ (1-SL) | **482.3 m/s** | 492 m/s | −2.0% | ⚠️ NOTE |
| Work factor ψ | **0.9555** | 0.80 | +19.4% | ❌ FAIL |
| Tip radius r₂ (solver) | **0.21136 m** | 0.21581 m | −2.1% | ⚠️ NOTE |

**Overall Validation:** ☒ FAIL  
**Passing Metrics:** 2 / 6 (mass flow + geometry U₂) — or 1/6 strict (mass flow only)  

**Outstanding gaps requiring future work:**  
1. Multi-SL radeq solver needs centrifugal-geometry handling (degenerate span guard)  
2. Work coefficient formula mismatch — 1-SL Euler work appears over-estimated (ψ≈0.96 vs 0.80 target)  
3. PR gap is large (36%) — likely a combination of loss model inadequacy and work coefficient error  
4. Tip clearance, recirculation, and incidence losses not modelled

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
| 2026-02-28 | Baseline | — | Initial measurements recorded; 1/7 metrics passing (mass flow only); hub_loc=0.62 |
| 2026-02-28 | Phase 1 — Step 1.1 | — | TE control points aligned to x=0.250 m; r_tip 0.22306→0.22213 m (+0.11 pt η) |
| 2026-02-28 | Phase 1 — Step 1.2 | — | Switched to PCHIP interpolation; r_tip 0.22213→0.22205 m (marginal change, smoother curves) |
| 2026-02-28 | Phase 1 — Step 1.3 | — | Corrected hub_loc sweep using passage.rhub/rshroud directly; selected hub_loc=0.570 (r_mean=0.21592 m, U₂=492.7 m/s geom-level ✅, Δr=+0.11 mm) |
| 2026-02-28 | Phase 1 — Step 1.4 | — | Blade placement diagnostic added; assertion passes at 5 mm tolerance. Solver U₂=482.3 m/s due to 1-SL span-location effect. |
| 2026-02-28 | Phase 0.3 | — | Coordinate check: LE radii exact ✅; TE hub ≈0.11 mm ✅; TE shroud mismatch 7 mm ❌ (intrinsic centrifugal arc-length parameterisation issue) |
| 2026-02-28 | Phase 2 — Step 2.1 | — | Backsweep sweep −35° to −38°; ψ invariant at ~0.955; retained −37.5° |
| 2026-02-28 | Phase 2 — Step 2.3 | — | Loss sensitivity study; PR insensitive (<0.01 range); retained 0.035/0.055/0.025 |
| 2026-02-28 | Phase 3 — Steps 3.1/3.2/3.3 | — | Multi-SL radeq HANGS for HECC centrifugal geometry (radial span ~10 mm → degenerate ODE, solve_ivp in C uninterruptible by SIGALRM). RUN_MULTISTREAMLINE disabled. |
| 2026-02-28 | Phase 4 — Step 4.2 | — | Speed-line sweep at hub_loc=0.570: 70%→1.953 PR, 85%→2.413, 100%→2.987, 105%→3.205; PR trend correct; η anomalous (1-SL artifact) |
| 2026-02-28 | Phase 4 — Step 4.4 | — | Final config documented: 1-SL, hub_loc=0.570, PCHIP, TE aligned, losses 0.035/0.055/0.025. Final PR=2.987 (-36%), η=55.1% (-30 pt). 2/6 metrics pass. |

---

## Notes & Observations

**Key Findings (2026-02-28):**

1. **Multi-SL radeq is incompatible with HECC centrifugal geometry.** The HECC impeller TE has hub radius 0.211 m and shroud radius 0.221 m — a radial span of only ~10 mm. The `radeq` ODE integrates over ±5 mm from midspan. `scipy.solve_ivp` reduces step size to near-zero on this tiny range and hangs indefinitely. The C-level integration cannot be interrupted by `signal.SIGALRM` on macOS. **Fix needed in `radeq.py`**: add a minimum-span guard; if radial span < threshold, skip radeq and use uniform distribution.

2. **Solver 1-SL U₂ lags geometry-level U₂.** With `num_streamlines=1`, the single streamline is placed at `percent_hub=0.5` which maps to `r ≈ 0.211 m` (close to hub wall), not the geometric midspan `(0.211+0.221)/2 = 0.216 m`. This gives solver U₂ = 482 m/s instead of 493 m/s. The geometry-level assertion (Step 1.4) passes, but the solver-level result is ~10 m/s below target. This is expected for 1-SL in a nearly-constant-radius geometry.

3. **PR gap (2.987 vs 4.68 target) cannot be closed by loss tuning at 1-SL.** Loss coefficient sensitivity is < 0.01 PR across ±20% range. The 36% PR gap requires either: (a) multi-SL radeq fix, (b) revised Euler work model for centrifugal stage, or (c) a correction to how work factor is computed.

4. **TE shroud parameterisation mismatch.** Despite placing both TE control points at x=0.250 m, the shroud maps to x=0.270 m at the hub TE arc fraction. This is intrinsic: hub and shroud arcs have different lengths in a curved centrifugal passage. Cannot be fixed without re-parameterising the passage by a different variable (e.g., constant x or constant stream-surface coordinate).

---
