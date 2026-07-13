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

# NASA HECC Validation Issues - Summary

## Validation Target Performance

**NASA HECC Design-Intent (from NASA/CR-2014-218114 & TM-20240003692):**

| Parameter | Target Value | Source |
|-----------|--------------|--------|
| Mass flow | 4.95 kg/s (11.0 lbm/s) | Design-Intent |
| RPM | 21,789 | Design-Intent |
| Total-to-total PR | 4.68 | Test measurement |
| Polytropic efficiency | 85.5% | Test measurement |
| Isentropic efficiency | 82.2% | Test measurement |
| Tip blade speed U₂ | ~492 m/s | Calculated (r=0.2158m) |
| Work factor ψ | 0.79-0.81 | High for centrifugal |
| Impeller backsweep | 32-42° spanwise | Design geometry |

---

## Current Validation Status

### Single Streamline Results (as of last run):

| Metric | Achieved | Target | Error | Status |
|--------|----------|--------|-------|--------|
| Mass flow | 4.950 kg/s | 4.95 kg/s | 0.0% | ✅ PASS |
| Tip blade speed U₂ | 509.0 m/s | 492 m/s | +3.5% | ⚠️ High |
| Tip radius r₂ | 0.22306 m | 0.21581 m | +3.4% | ⚠️ High |
| Work factor ψ | 0.9547 | 0.79-0.81 | +18% | ❌ FAIL |
| Total-to-total PR | 3.172 | 4.68 | -32% | ❌ FAIL |
| Polytropic η | 53.58% | 85.5% | -37% | ❌ FAIL |
| Impeller PR | 2.974 | ~3.9-4.2 | -23% | ❌ FAIL |

**Validation tolerances:**
- PR: ±0.20 (absolute)
- Polytropic η: ±3.0% (absolute)

**Overall status:** ❌ **VALIDATION FAILED** (2 of 7 metrics pass)

---

## ❌ VALIDATION ISSUE #1: Pressure Ratio Too Low

### Observed:
- **Total stage PR = 3.172** (should be 4.68)
- **32% shortfall** from target

### Root Causes:

1. **Geometry errors** (see GEOMETRY_ISSUES_SUMMARY.md):
   - Blade at wrong radius (22.3 cm vs 21.58 cm)
   - Control points misaligned
   - → Reduces impeller work input by ~3%

2. **Single streamline limitation**:
   - Single streamline (mean-line) **underestimates PR by 30-35%**
   - Doesn't capture spanwise variation in work input
   - You noted: "Single-streamline underestimates work by ~30-35% vs full multi-streamline"
   - Need 5-9 streamlines for accurate PR prediction

3. **Loss model not yet tuned**:
   - Current coefficients: 0.035/0.055/0.025 (impeller/diffuser/deswirler)
   - These are reasonable starting points but not validated
   - May be too aggressive (high losses → low PR)

4. **Backsweep angle approximation**:
   - NASA HECC has spanwise-varying backsweep: 32-42°
   - Current model uses uniform -37.5°
   - May not capture actual exit velocity triangles

### Expected Impact of Fixes:
- Fix geometry → +3-5% PR improvement → **PR ≈ 3.27**
- Enable 7 streamlines → +30-35% PR improvement → **PR ≈ 4.4-4.6**
- Tune losses → ±5-10% PR adjustment → **PR ≈ 4.2-4.9**

**Predicted final PR: 4.3-4.7** (within ±0.35 of target 4.68)

---

## ❌ VALIDATION ISSUE #2: Efficiency Too Low

### Observed:
- **Polytropic η = 53.58%** (should be 85.5%)
- **37% shortfall** from target

### Root Causes:

1. **Single streamline artifact**:
   - Mean-line model doesn't capture spanwise mixing
   - Overpredicts losses relative to 3D reality
   - This is a **modeling limitation**, not a physical issue

2. **Fixed pressure loss model limitations**:
   - Current model: uniform ΔP₀/P₀ at each row
   - Doesn't account for:
     - Incidence losses
     - Clearance losses
     - Secondary flow losses
     - Reynolds number effects
   - More sophisticated loss models needed for validation

3. **Geometry errors compound**:
   - Wrong blade radius → wrong velocity triangles
   - Wrong velocity triangles → wrong loss calculations
   - Especially affects incidence-based losses

### Path Forward:
1. **Short-term**: Accept that single-streamline η is qualitative
2. **Medium-term**: Switch to multi-streamline + fix geometry → η ≈ 75-85%
3. **Long-term**: Implement detailed loss models (CompressorLoss class):
   - Incidence loss (inlet Mach, flow angles)
   - Tip clearance loss
   - Mixing loss
   - Reynolds correction

---

## ❌ VALIDATION ISSUE #3: Work Factor Too High

### Observed:
- **Work factor ψ = 0.9547** (should be 0.79-0.81)
- **18% too high**

### Root Causes:

1. **Blade at wrong radius** (primary cause):
   - Blade currently at r = 0.22306 m
   - Should be at r = 0.21581 m
   - Work factor scales with 1/U² ∝ 1/r²
   - **Geometry fix will reduce ψ by ~7%** → ψ ≈ 0.89

2. **Backsweep angle needs tuning**:
   - Current: uniform -37.5°
   - With geometry fixed, may need to adjust to -36° or -36.5°
   - Reducing backsweep increases swirl, reduces work factor

3. **Exit velocity triangle mismatch**:
   - Current V_θ = 506 m/s (exit swirl)
   - May be too high due to wrong radius + backsweep combo

### Fix Strategy:
1. Fix geometry → r = 0.21581 m → U₂ = 492 m/s → **ψ ≈ 0.89**
2. Adjust backsweep to -36° or -36.5° → **ψ ≈ 0.80-0.82**
3. Iterate until ψ ∈ [0.79, 0.81]

---

## ⚠️ VALIDATION ISSUE #4: Multi-Streamline Solver Hangs

### Observed:
- Script hangs indefinitely when `num_streamlines > 1`
- Partial output shows it enters radial equilibrium solver (radeq)
- Error eventually in PchipInterpolator with non-finite values

### Root Causes:

1. **Geometry curvature discontinuities**:
   - Cubic interpolation + misaligned control points
   - Creates numerical instabilities in d²r/dx² calculation
   - Radial equilibrium solver diverges

2. **Initial streamline placement**:
   - May start too far from converged solution
   - Needs better initialization

3. **Solver tolerance settings**:
   - No relaxation factor implemented
   - No max iteration limit in CompressorSpool
   - Can spiral into non-physical states

### Fix Strategy:
1. **Fix geometry first** (removes curvature discontinuities)
2. **Start with 3 streamlines** (not 7):
   - Test stability incrementally
   - 3 → 5 → 7 as confidence grows
3. **Check for solver options**:
   - Look for relaxation_factor, max_iterations in CompressorSpool
   - Add if missing
4. **Enable debugging**:
   - Add print statements in radeq loop
   - Catch when values go non-finite

---

## ⚠️ VALIDATION ISSUE #5: Unclear Measurement Station

### Observed:
- NASA reports "total-to-total PR = 4.68"
- **Where is this measured?**
  - At impeller exit? (PR ≈ 3.9-4.2)
  - At diffuser exit? (PR ≈ 4.4-4.6)
  - At deswirler exit? (PR ≈ 4.6-4.8)

### Impact:
- Current code compares to deswirler exit (last row before outlet)
- If NASA measured at diffuser exit, target should be ~4.4-4.5 (not 4.68)
- **Could shift validation target by ±5%**

### Action Required:
- Review NASA/CR-2014-218114 to confirm measurement station
- Most likely: **stage total-to-total = inlet to deswirler exit**
- But some papers report impeller-only PR for comparison

---

## 📊 Validation Roadmap (Prioritized)

### Phase 1: Fix Geometry (BLOCKING)
**Goal:** Get blade at correct radius with proper meridional passage

**Tasks:**
1. ✅ Identify geometry issues (DONE - see GEOMETRY_ISSUES_SUMMARY.md)
2. ⬜ Fix control point x-coordinates (hub & shroud at x=0.250m)
3. ⬜ Calibrate hub_location fraction (r=0.21581m)
4. ⬜ Switch to PCHIP interpolation
5. ⬜ Verify: U₂ = 492 m/s, ψ ≈ 0.85-0.90

**Expected results:**
- PR: 3.27 (single streamline)
- U₂: 492 m/s (exact)
- Work factor: 0.85-0.90

---

### Phase 2: Enable Multi-Streamline
**Goal:** Solve with 5-7 streamlines for realistic PR

**Tasks:**
1. ⬜ Test with 3 streamlines first
2. ⬜ Add solver diagnostics (print during radeq)
3. ⬜ Implement relaxation/damping if needed
4. ⬜ Scale to 5, then 7 streamlines

**Expected results:**
- PR: 4.3-4.6 (7 streamlines)
- η: 75-85% (more realistic)
- Stable convergence in <20 iterations

---

### Phase 3: Fine-Tune Loss Models
**Goal:** Achieve PR = 4.68 ± 0.20

**Tasks:**
1. ⬜ Adjust fixed loss coefficients iteratively
2. ⬜ Consider implementing CompressorLoss class (incidence, clearance, mixing)
3. ⬜ Back-calculate losses from PR target if needed

**Expected results:**
- PR: 4.50-4.86 (within tolerance)
- η: 82-88%

---

### Phase 4: Backsweep Optimization
**Goal:** Achieve ψ = 0.79-0.81

**Tasks:**
1. ⬜ With geometry fixed, tune backsweep angle
2. ⬜ Try -36°, -36.5°, -37° systematically
3. ⬜ Check exit velocity triangles match NASA data (if available)

**Expected results:**
- Work factor: 0.79-0.81 (exact)
- Exit swirl: matches design-intent

---

## 🎯 Success Criteria

**Validation PASSES when:**

✅ **Pressure ratio:** 4.48 < PR < 4.88 (±0.20 from 4.68)  
✅ **Polytropic efficiency:** 82.5% < η < 88.5% (±3% from 85.5%)  
✅ **Tip blade speed:** 487 < U₂ < 497 m/s (±1% from 492)  
✅ **Work factor:** 0.77 < ψ < 0.83 (±2.5% from 0.80)  
✅ **Solver stability:** Converges in <30 iterations with 7 streamlines  
✅ **Mass flow:** matches 4.95 kg/s exactly (already achieved)

---

## Summary

### Current Barriers to Validation:
1. **Geometry errors** → Wrong blade radius → Wrong U₂ → Wrong work factor → Wrong PR
2. **Single streamline limitation** → 30-35% PR underestimate
3. **Multi-streamline solver hangs** → Can't verify full model
4. **Loss models not tuned** → Efficiency too low

### Critical Path to Pass Validation:
1. **Fix geometry** (Phase 1) → Unblocks everything else
2. **Enable multi-streamline** (Phase 2) → +30% PR boost → PR ≈ 4.4-4.6
3. **Fine-tune losses** (Phase 3) → PR = 4.68 ± 0.20 ✅
4. **Optimize backsweep** (Phase 4) → ψ = 0.79-0.81 ✅

### Realistic Timeline:
- **Phase 1:** 1-2 hours (geometry fixes)
- **Phase 2:** 2-4 hours (multi-streamline debugging)
- **Phase 3:** 1-2 hours (loss tuning)
- **Phase 4:** 30 min (backsweep sweep)

**Total:** ~1 day of focused work to achieve full validation.

### Bottom Line:
**Geometry is 90% of the problem.** Once fixed, multi-streamline solver should provide PR ≈ 4.4-4.6, then loss tuning closes the final gap to 4.68. The infrastructure is ready—just needs correct inputs.
