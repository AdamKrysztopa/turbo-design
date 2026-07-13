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

# NASA HECC Validation Plan

**Document:** Validation Plan — Actionable Steps  
**Validation Target:** NASA HECC Centrifugal Compressor  
**Reference:** NASA/CR-2014-218114 & TM-20240003692  
**Script:** `my_scripts/nasa-hecc.py`  
**Created:** 2026-02-28  

---

## Evidence Pack (Locked Sources)

Use these as the authoritative baseline for this validation cycle. If any source revision changes, restart Phase 0.

| ID | Source | Purpose |
|----|--------|---------|
| S1 | NASA/CR-2014-218114/REV1 | Design-intent geometry and target conditions |
| S2 | NASA/TM-2015-218455 | Experimental maps and sub-component performance |
| S3 | NASA/TM-20240003692/REV1 | Data archive definitions and station/file semantics |
| S4 | NASA-HECC-Data-Archive.zip | Tabulated coordinates and CAD/reference geometry |
| S5 | GT2024 Part 1/2/3 papers | Recent NASA reconciliation of geometry/performance effects |

---

## Phase 0: Source & Dataset Lock (Mandatory)

### Step 0.1 — Freeze Source Revisions and Measurement Basis

**Problem:** Validation can drift if references are mixed across revisions or stations.

**Requirements:**
- Record exact source revisions/URLs/date accessed for S1–S5
- Define whether validation basis is **Design-Intent** or **As-Manufactured** before any geometry edits
- Define primary PR measurement station (diffuser exit vs deswirler exit) with citation to S1/S2/S3

**Actions:**
1. Populate a source-lock table (doc ID, revision, URL, accessed date, owner)
2. Set active geometry basis for this run (`design_intent` or `as_manufactured`)
3. Record station definition used for `NASA_REFERENCE["pr_tt"]`
4. Add a one-line run header in outputs: geometry basis + station basis

**Verification:**
- Source-lock table is complete (no missing revision fields)
- Geometry basis and station basis are explicitly written in Validation Sheet

---

### Step 0.2 — Create Geometry Variant Matrix

**Problem:** Design-Intent and As-Manufactured can produce materially different results; they must not be blended.

**Requirements:**
- Keep two explicit geometry variants: `design_intent` and `as_manufactured`
- No shared hard-coded control points without variant tagging
- Every run result must carry a variant tag

**Actions:**
1. Define variant names and mapping to source files from S4
2. Add result metadata fields: `geometry_variant`, `station_basis`, `source_pack_version`
3. Run baseline single-streamline for each variant and record deltas

**Verification:**
- Two baseline rows (DI and AM) exist in Validation Sheet
- JSON output includes variant metadata for traceability

---

### Step 0.3 — Units and Coordinate Conventions Check

**Problem:** Mixed units (inches/meters) or inconsistent coordinate axes can invalidate all downstream tuning.

**Requirements:**
- Confirm all imported geometry converted to meters
- Confirm meridional frame conventions (`x` axial, `r` radial) are consistent across data sources and code
- Confirm impeller TE reference values exactly match chosen basis

**Actions:**
1. Log unit conversion rule used from source files
2. Validate sample points against source values (at least LE, TE hub, TE shroud)
3. Record absolute coordinate errors at check points

**Verification:**
- All coordinate check-point errors ≤ 1e-4 m for selected reference points
- Validation Sheet contains unit/convention sign-off

---

## Validation Acceptance Criteria

| Parameter | Target | Tolerance | Pass Condition |
|-----------|--------|-----------|----------------|
| Mass flow | 4.95 kg/s | ±0.05 kg/s | 4.90–5.00 kg/s |
| Total-to-total PR | 4.68 | ±0.20 (absolute) | 4.48–4.88 |
| Polytropic efficiency | 85.5% | ±3.0% (absolute) | 82.5–88.5% |
| Tip blade speed U₂ | 492 m/s | ±5 m/s | 487–497 m/s |
| Work factor ψ | 0.79–0.81 | ±0.02 | 0.77–0.83 |
| Tip radius r₂ | 0.21581 m | ±0.001 m | 0.2148–0.2168 m |

---

## Phase 1: Geometry Corrections (Single Streamline)

### Step 1.1 — Align Impeller TE Control Point X-Coordinates

**Problem:** Hub impeller TE is at x=0.255 m, shroud at x=0.215 m — 40 mm axial offset. A radial impeller exit must have identical x for hub and shroud.

**Requirements:**
- Set both `hub_ctrl[4]` and `shroud_ctrl[3]` x-coordinate to the same value (x=0.250 m recommended, or derive from NASA drawing)
- Verify that after the change, the interpolated endwall curves remain smooth (no kinks or crossings)
- Hub and shroud radii at the aligned x must remain at 0.21575 m and 0.21587 m respectively

**Actions:**
1. In `build_hecc_endwalls()`, change `hub_ctrl[4]` from `[0.255, 0.21575]` to `[0.250, 0.21575]`
2. In `build_hecc_endwalls()`, change `shroud_ctrl[3]` from `[0.215, 0.21587]` to `[0.250, 0.21587]`
3. Run the script with `num_streamlines=1` — verify it converges
4. Check output: r_tip should move closer to 0.21581 m

**Verification:**
- Script converges without error
- Plot shows hub/shroud meeting at same axial station for impeller TE
- Record new r_tip, U₂, ψ, PR in the Validation Sheet

---

### Step 1.2 — Switch from Cubic to PCHIP Interpolation

**Problem:** `interp1d(..., kind='cubic')` can overshoot between control points, pushing radii beyond specified values. PCHIP preserves monotonicity.

**Requirements:**
- Replace all four `interp1d(..., kind='cubic')` calls with `PchipInterpolator`
- Resulting endwall curves must be monotonically increasing in radius for the impeller section (inlet → impeller TE)
- No non-finite values in interpolated arrays

**Actions:**
1. Add `from scipy.interpolate import PchipInterpolator` at the top of the script
2. Replace `f_hub_x`, `f_hub_r`, `f_shroud_x`, `f_shroud_r` with:
   ```python
   f_hub_x = PchipInterpolator(np.arange(len(hub_ctrl)), hub_ctrl[:, 0])
   f_hub_r = PchipInterpolator(np.arange(len(hub_ctrl)), hub_ctrl[:, 1])
   f_shroud_x = PchipInterpolator(np.arange(len(shroud_ctrl)), shroud_ctrl[:, 0])
   f_shroud_r = PchipInterpolator(np.arange(len(shroud_ctrl)), shroud_ctrl[:, 1])
   ```
3. Run the script — verify convergence and no NaN/inf in geometry arrays
4. Visually inspect the meridional plot for smooth curves without oscillation

**Verification:**
- `np.all(np.isfinite(x_hub))` and similar for all arrays
- Meridional plot is smooth, no wiggles or crossings
- Record any changes in r_tip, U₂, ψ, PR in the Validation Sheet

---

### Step 1.3 — Calibrate Blade Hub Location (`impeller_hub_loc`)

**Problem:** `impeller_hub_loc = 0.62` is an arbitrary guess. After geometry corrections, the correct fraction that places the blade at r_mean ≈ 0.21581 m must be calculated.

**Requirements:**
- The impeller blade must be placed such that the mean radius at the blade station equals 0.21581 m (±0.001 m)
- Resulting U₂ = 2π × r_mean × 21789/60 must be within 487–497 m/s
- All other blade locations (diffuser, deswirler) must also be sanity-checked

**Actions:**
1. After creating the passage, add diagnostic code to sweep hub_loc from 0.50 to 0.70 in steps of 0.01 and print the corresponding radius at each
2. Find the hub_loc that gives r_mean closest to 0.21581 m
3. Update `impeller_hub_loc` to the calibrated value (expected: ~0.57–0.60)
4. Also verify `impeller_shroud_loc` maps to a reasonable shroud radius at the same axial station
5. Run full solve and check r_tip, U₂

**Verification:**
- Print statement: `Impeller blade placed at: x=____ m, r_mean=____ m, U₂=____ m/s`
- r_mean within 0.2148–0.2168 m
- U₂ within 487–497 m/s
- Record in Validation Sheet

---

### Step 1.4 — Add Permanent Blade Placement Diagnostics

**Problem:** No automated check that blade is at the correct physical location. Future geometry changes could silently break placement.

**Requirements:**
- After passage creation and before `solve()`, print actual blade location (x, r_hub, r_shroud, r_mean, U₂)
- Add assertion or warning if r_mean deviates from 0.21581 m by more than 0.002 m
- Print U₂ and work factor ψ after solve completes

**Actions:**
1. Add the following diagnostic block after passage creation:
   ```python
   r_hub_blade = passage.rhub(impeller_hub_loc)
   r_shroud_blade = passage.rshroud(impeller_shroud_loc)
   r_mean_blade = (r_hub_blade + r_shroud_blade) / 2
   U2_calc = 2 * np.pi * r_mean_blade * 21789 / 60
   print(f"Impeller TE: x_hub={passage.xhub(impeller_hub_loc):.4f} m, "
         f"r_mean={r_mean_blade:.5f} m, U₂={U2_calc:.1f} m/s")
   assert abs(r_mean_blade - 0.21581) < 0.002, f"Blade radius error: {r_mean_blade:.5f} vs 0.21581"
   ```
2. Run and confirm assertion passes

**Verification:**
- Assertion passes without error
- Printed values match targets
- Record in Validation Sheet

---

## Phase 2: Single-Streamline Performance Tuning

### Step 2.1 — Adjust Backsweep Angle for Correct Work Factor

**Problem:** After geometry fixes, work factor ψ is expected to drop from 0.95 to ~0.89. It needs further reduction to 0.79–0.81 via backsweep angle tuning.

**Requirements:**
- Work factor ψ must be in range 0.79–0.81
- Backsweep angle adjustment must be physically reasonable (range: -32° to -42°, per NASA spanwise data)
- Single-streamline PR should improve (expected: 3.2–3.5)

**Actions:**
1. With geometry fixes from Phase 1 applied, run the baseline and record ψ
2. Try backsweep angles: -35°, -36°, -36.5°, -37°, -37.5°, -38° (parametric sweep)
3. For each, record: ψ, PR, η_poly
4. Select the angle that places ψ in [0.79, 0.81]
5. Update `metal_exit_angle_deg` for the impeller

**Verification:**
- ψ ∈ [0.79, 0.81]
- Record all sweep results in Validation Sheet (table format)
- Confirm PR direction is improving

---

### Step 2.2 — Review and Confirm Measurement Station

**Problem:** NASA reports PR=4.68 but it's unclear if that's at impeller exit, diffuser exit, or deswirler exit.

**Requirements:**
- Identify the measurement station from NASA/CR-2014-218114, NASA/TM-2015-218455, and TM-20240003692 (cross-consistent)
- If not at deswirler exit, adjust the validation target accordingly
- Document the finding

**Actions:**
1. Review S1/S2/S3 for measurement station definition and naming conventions
2. If measured at diffuser exit → validation target becomes ~4.4–4.5
3. If measured at deswirler exit → keep 4.68
4. Update `NASA_REFERENCE["pr_tt"]` if needed
5. Document finding in the Validation Sheet including source citations and confidence

**Verification:**
- Document which station: impeller / diffuser / deswirler exit
- Update target value if needed
- Record reasoning in Validation Sheet

---

### Step 2.3 — Tune Loss Coefficients (Single Streamline)

**Problem:** Fixed pressure loss coefficients (0.035/0.055/0.025) are initial guesses. They need calibration against single-streamline results.

**Requirements:**
- After geometry and backsweep fixes, the single-streamline PR should be in range 3.2–3.5
- Loss coefficients must be physically plausible: impeller 0.02–0.06, diffuser 0.03–0.08, deswirler 0.01–0.04
- Polytropic efficiency in single-streamline mode is expected to be 50–65% (known limitation)

**Actions:**
1. Run baseline with current losses, record PR, η
2. Reduce all losses by 20% → record PR, η
3. Increase all losses by 20% → record PR, η
4. Try targeted adjustments: reduce diffuser loss (most uncertain)
5. Document the sensitivity: ΔPR per Δloss for each row
6. Set "best-fit" coefficients for single-streamline mode (may differ from multi-streamline)

**Verification:**
- Record sensitivity table in Validation Sheet
- Best-fit coefficients documented
- PR in expected single-streamline range (3.2–3.5)

---

## Phase 3: Multi-Streamline Enablement

### Step 3.1 — Enable 3-Streamline Solve

**Problem:** Script hangs with `num_streamlines > 1` due to geometry curvature discontinuities and possible missing solver guards.

**Requirements:**
- `num_streamlines=3` must converge within 60 seconds (typical for simple geometry)
- No NaN/inf values in any output array
- All 3 streamlines produce physically plausible velocity triangles

**Actions:**
1. Confirm all Phase 1 geometry fixes are applied (PCHIP, aligned control points, calibrated hub_loc)
2. Check `CompressorSpool` for solver parameters: `max_iterations`, `relaxation_factor`, `convergence_tolerance` — add/adjust if missing
3. Set `num_streamlines=3` in `build_case()`
4. Run with a timeout mechanism (e.g., `signal.alarm(120)` on macOS)
5. If it hangs:
   - Add print statements inside radial equilibrium loop
   - Check for non-finite values at each iteration
   - Try adding relaxation (0.3–0.5 blending of old/new streamline positions)
6. If it converges, record PR, η, ψ

**Verification:**
- Script completes in < 120 seconds
- No NaN/inf in output
- Record 3-streamline PR, η, ψ in Validation Sheet

---

### Step 3.2 — Scale to 5 Streamlines

**Problem:** 3 streamlines may not capture enough spanwise variation. 5 gives better resolution.

**Requirements:**
- `num_streamlines=5` must converge
- PR should increase relative to 3-streamline result (capturing more work input)
- Hub-to-shroud variation in velocity triangle should be physically reasonable

**Actions:**
1. Set `num_streamlines=5`
2. Run and check convergence
3. If it fails: review which streamline diverges (print per-streamline data)
4. If it converges: compare hub/shroud velocity triangles — they should differ for centrifugal geometry
5. Record PR, η, ψ at each span location

**Verification:**
- Convergence within 300 seconds
- PR closer to 4.0+ range
- Record in Validation Sheet with per-streamline breakdown

---

### Step 3.3 — Scale to 7 Streamlines (Target Configuration)

**Problem:** Full validation requires 5–9 streamlines. 7 is the target for production quality.

**Requirements:**
- `num_streamlines=7` must converge
- PR within 4.48–4.88 (validation pass range)
- Polytropic η within 82.5–88.5%

**Actions:**
1. Set `num_streamlines=7`
2. Run full solve
3. If it diverges: try 6 streamlines as intermediate step
4. Record full performance map (PR, η, ψ, per-streamline velocity triangles)
5. Compare against NASA target

**Verification:**
- PR passes: 4.48 ≤ PR ≤ 4.88
- η passes: 82.5% ≤ η_poly ≤ 88.5%
- Record in Validation Sheet — this is the primary validation checkpoint

---

## Phase 4: Final Validation & Documentation

### Step 4.1 — Final Loss Coefficient Tuning (Multi-Streamline)

**Problem:** Loss coefficients calibrated in single-streamline mode (Step 2.3) may need adjustment for multi-streamline.

**Requirements:**
- With 7 streamlines, PR must be within ±0.20 of target
- η_poly must be within ±3.0% of target
- Loss coefficients must remain physically plausible

**Actions:**
1. With 7 streamlines and Phase 1–3 fixes, run baseline
2. If PR too low: reduce losses slightly
3. If PR too high: increase losses slightly
4. Iterate until both PR and η_poly pass simultaneously
5. Document final loss coefficients

**Verification:**
- Both PR and η_poly pass validation criteria simultaneously
- Loss coefficients are documented and justified
- Record in Validation Sheet

---

### Step 4.2 — Speed Line Validation

**Problem:** Speed lines (70%, 85%, 100%, 105%) provide additional confidence but are secondary to design-point validation.

**Requirements:**
- Speed lines should show physically correct trends:
  - PR increases with RPM
  - η peaks near design speed and drops off-design
  - Mass flow scales approximately with RPM
- No solver failures at any speed

**Actions:**
1. Enable `RUN_SPEED_LINES = True` with final configuration
2. Run all four speed lines
3. Check trend: PR₇₀% < PR₈₅% < PR₁₀₀% ≤ PR₁₀₅%
4. Check η trend: η₁₀₀% ≈ peak, η₇₀% and η₁₀₅% lower
5. Save results to JSON

**Verification:**
- All 4 speed lines converge
- Trends are physically correct
- Record speed-line table in Validation Sheet

---

### Step 4.3 — Tip Clearance Sensitivity (Validation Robustness)

**Problem:** Recent HECC papers show tip clearance can materially shift PR and efficiency; a single assumed clearance may hide model brittleness.

**Requirements:**
- Run at least three clearance levels (nominal, low, high)
- Keep all non-clearance inputs fixed
- Document PR/η sensitivity and whether design-point pass is robust

**Actions:**
1. Define clearance cases from chosen source basis (S3/S5)
2. Run design-point for each clearance case
3. Record ΔPR and Δη relative to nominal
4. Flag if pass/fail flips with small clearance change

**Verification:**
- Sensitivity table completed in Validation Sheet
- Final report states robustness (stable / marginal / unstable)

---

### Step 4.4 — Documentation & Final Report

**Problem:** Validation results must be documented for reproducibility.

**Requirements:**
- All validation metrics recorded in Validation Sheet with PASS/FAIL status
- Final configuration (geometry, backsweep, losses, num_streamlines) fully documented
- Any deviations from NASA target explained

**Actions:**
1. Fill in all remaining Validation Sheet fields
2. Update `NASA_REFERENCE` dict in script if any target values changed
3. Write a brief summary paragraph in the Validation Sheet
4. Commit all changes with a descriptive commit message

**Verification:**
- Validation Sheet is complete with no blank entries
- Script runs end-to-end without manual intervention
- JSON output files are generated correctly

---

## Phase 5: Future Enhancements (Advanced Loss Models)

*This phase is required if fixed pressure loss tuning in Phase 4 cannot achieve the required polytropic efficiency ±3.0% across the operating range, as identified in VALIDATION_ISSUES_SUMMARY.md.*

### Step 5.1 — Implement Comprehensive `CompressorLoss` Class

**Problem:** The current `FixedPressureLoss` model applies a uniform ΔP₀/P₀. It doesn't capture realistic efficiency drops from incidence, tip clearance, or secondary flows, making off-design speed lines inaccurate and absolute efficiency targets difficult to match physically.

**Requirements:**
- Implement a physics-based `CompressorLoss` class to replace `FixedPressureLoss`
- Incorporate incidence loss models (based on inlet Mach number, optimal flow angles)
- Incorporate tip clearance loss models
- Incorporate secondary flow/mixing losses

**Actions:**
1. Create `CompressorLoss` class in `turbodesign/loss/`
2. Update `nasa-hecc.py` to use `CompressorLoss` instead of `FixedPressureLoss` for all three rows
3. Run the baseline and speed lines again
4. Check whether polytropic efficiency naturally converges to ~85.5% without arbitrary tuning

**Verification:**
- `CompressorLoss` code is fully tested and integrated
- Efficiency curves match realistic compressor maps
- Record physical properties (clearance sizes, etc.) used in the model

---

## Dependency Graph

```
Phase 0 (Source & Dataset Lock)
  Step 0.1 ──→ Step 0.2 ──→ Step 0.3
                    │
Phase 1 (Geometry)
  Step 1.1 ──→ Step 1.2 ──→ Step 1.3 ──→ Step 1.4
                                              │
Phase 2 (Single-Streamline Tuning)            │
  Step 2.2 (independent) ────────────────┐    │
  Step 2.1 (depends on 1.4) ◄────────────┼────┘
  Step 2.3 (depends on 2.1) ◄────────────┘
                                  │
Phase 3 (Multi-Streamline)        │
  Step 3.1 ◄─────────────────────┘
  Step 3.2 ◄── Step 3.1
  Step 3.3 ◄── Step 3.2
                    │
Phase 4 (Final)     │
  Step 4.1 ◄────────┘
  Step 4.2 ◄── Step 4.1
  Step 4.3 ◄── Step 4.2
  Step 4.4 ◄── Step 4.3
                    │
Phase 5 (Future)    │
  Step 5.1 ◄────────┘
```

---

## Risk Register

| Risk | Impact | Mitigation |
|------|--------|------------|
| Multi-streamline solver never converges | Phase 3 blocked | Debug radeq solver; add relaxation; limit to 3–5 streamlines |
| Loss model too simplistic for η target | η never passes | Accept qualitative η; implement CompressorLoss class later |
| NASA measurement station unclear | Wrong PR target | Conservative: validate at both diffuser and deswirler exit |
| Backsweep angle alone can't fix ψ | ψ out of range | Also adjust slip factor or blade count |
| PCHIP introduces different curvature issues | Solver instability | Fall back to cubic with more control points for smoothness |
| Source revision drift (S1–S5) | Non-reproducible results | Lock source revisions in Phase 0 and annotate every run |
| DI/AM geometry mix-up | False conclusions on performance gap | Separate variant tags and independent result tables |
