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

# NASA HECC Geometry Issues - Summary

## What Was Done (Implementation v2.0)

### ✅ Successfully Implemented:
1. **220-point smooth interpolation** - Dense geometry points for stable solver
2. **Arc-length based infrastructure** - Proper centrifugal-specific blade placement
3. **Comprehensive diagnostics** - U₂, work factor ψ, stage-by-stage PR, validation status
4. **Stable single-streamline solve** - Converges in 2 loops, generates plots & export

### Current Results:
| Metric | Achieved | Target | Error |
|--------|----------|--------|-------|
| Tip blade speed U₂ | 509.0 m/s | ~492 m/s | +3.5% |
| Tip radius r₂ | 0.22306 m | 0.21581 m | +3.4% |
| Work factor ψ | 0.9547 | 0.79-0.81 | +18% |
| Total Stage PR | 3.172 | 4.68 | -32% |

---

## ❌ CRITICAL PROBLEMS DISCOVERED

### Problem #1: Control Points Have Mismatched X-Coordinates

**Current geometry control points:**
```python
hub_ctrl = [
    [0.255, 0.21575],   # Impeller TE hub (index 4)
    ...
]
shroud_ctrl = [
    [0.215, 0.21587],   # Impeller TE shroud (index 3)
    ...
]
```

**Issue:** Hub at x=0.255m but shroud at x=0.215m → **40mm axial offset!**

**Why this is wrong:** 
- Centrifugal impeller exit is a RADIAL section (vertical line in meridional view)
- Hub and shroud MUST be at the same x-location
- Current setup creates a slanted "exit" that doesn't match NASA design-intent

---

### Problem #2: Blade Placement Not Calibrated

**Current code:**
```python
impeller_hub_loc = 0.62  # ≈62% along hub arc length → impeller TE
```

**Issue:** 0.62 is an **arbitrary guess**, not calculated from geometry

**Consequence:**
- Solver places blade at x≈0.272m, r≈0.223m
- Should be at x≈0.250m, r≈0.21581m  
- 3.4% radius error → U₂ = 509 m/s instead of 492 m/s

---

### Problem #3: Cubic Interpolation Overshoot

**Current interpolation:**
```python
f_hub_r = interp1d(..., kind='cubic')
```

**Issue:** Cubic splines overshoot between control points
- Creates unwanted local maxima/minima
- Radius exceeds specified control point values
- Causes geometry to deviate from design-intent

---

## 🔧 REQUIRED FIXES (Priority Order)

### Fix #1: Correct Control Point X-Coordinates

**Impeller TE must have same x for hub & shroud:**
```python
# WRONG (current):
hub_ctrl[4]    = [0.255, 0.21575]
shroud_ctrl[3] = [0.215, 0.21587]

# CORRECT:
hub_ctrl[4]    = [0.250, 0.21575]  # Same x!
shroud_ctrl[3] = [0.250, 0.21587]  # Same x!
```

Use x=0.250m (average of 0.215 and 0.255) as the impeller TE location.

---

### Fix #2: Calibrate hub_location Fraction

After fixing control points, **calculate** which fraction gives r=0.21581m:

```python
# Find x-location where mean radius = 0.21581m
target_x = 0.250  # Impeller TE x-coordinate
target_r = 0.21581  # Mean of hub/shroud radii

# Calculate arc length to this point
idx = np.argmin(np.abs(x_hub - target_x))
impeller_hub_loc = hub_arc_len[idx] / hub_arc_len[-1]
```

Likely ~0.57-0.60 (not 0.62).

---

### Fix #3: Switch to PCHIP Interpolation

**Replace cubic splines:**
```python
from scipy.interpolate import PchipInterpolator

# Instead of:
f_hub_r = interp1d(..., kind='cubic')

# Use:
f_hub_r = PchipInterpolator(t_hub, hub_ctrl[:, 1])
```

PCHIP (Piecewise Cubic Hermite) preserves monotonicity, avoids overshoot.

---

### Fix #4: Add Diagnostic - Print Actual Blade Location

After creating blade rows, verify placement:

```python
# In build_case() or after passage creation:
t_hub_impeller = impeller_hub_loc
x_at_blade = passage.xhub(t_hub_impeller)
r_hub_at_blade = passage.rhub(t_hub_impeller)
r_shroud_at_blade = passage.rshroud(t_hub_impeller)
r_mean_at_blade = (r_hub_at_blade + r_shroud_at_blade) / 2

print(f"Impeller blade placed at:")
print(f"  x = {x_at_blade:.3f} m (target: 0.250 m)")
print(f"  r_mean = {r_mean_at_blade:.5f} m (target: 0.21581 m)")
print(f"  U₂ = {2*np.pi*r_mean_at_blade*21789/60:.1f} m/s (target: 492 m/s)")
```

---

## Expected Results After Fixes

With corrected geometry:
- **Tip radius:** 0.21581 m (exact)
- **U₂:** 492 m/s (exact)  
- **Work factor ψ:** 0.79-0.81 (with fine-tuned backsweep)
- **PR (single streamline):** 3.2-3.5 (will improve with multi-streamline)
- **PR (7 streamlines):** 4.3-4.7 (expected with proper radial equilibrium)

---

## Summary

**The infrastructure is excellent** - diagnostics, arc-length framework, solver stability are all working.

**The geometry definition is wrong** - control points don't match centrifugal impeller topology, and blade placement wasn't calibrated to actual coordinates.

**Next step:** Implement the 4 fixes above to get geometry matching NASA HECC design-intent exactly.
