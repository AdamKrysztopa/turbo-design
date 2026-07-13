# Root Cause Analysis — Why the Centrifugal Model Fails

**Date:** 2026-07-11
**Branch:** `feat/nasa-hecc`
**Subject:** NASA HECC centrifugal compressor modelled with `turbodesign`; results diverge severely from test data.

---

## 1. The symptom

| Metric | Model | NASA HECC | Error |
|---|---|---|---|
| Mass flow | 4.950 kg/s | 4.95 | 0% (it is an *input*) |
| Total-to-total PR | **2.987** | 4.68 | **−36%** |
| Polytropic efficiency | **55.1%** | 85.5% | **−30.4 points** |
| Work factor ψ | **0.955** | 0.79–0.81 | **+19%** |
| Multi-streamline (3/5/7) | hangs >300 s | — | blocked |

## 2. The contradiction that cracked the case

The model puts in **more** work than the real machine (ψ = 0.955 vs 0.80) yet delivers
**less** pressure (PR 2.99 vs 4.68). Those two facts cannot both be explained by "losses are
too high" or "not enough streamlines".

At ψ = 0.955 and U₂ = 509 m/s, the specific work is 247 kJ/kg → T₀ ratio 1.854. That work
input *must* yield:

- PR = **8.69** if lossless
- PR = **6.82** at HECC's real efficiency (85.5%)

The model returned **3.17**, implying η_isentropic ≈ **46%**. The code was destroying
**~54% of the work fed into it.** The configured loss coefficients (Yp = 0.035/0.055/0.025,
11.5% total) can only account for a drop from 8.69 to ~7.7. **There was a ~50-point
efficiency hole with no configured cause.**

This ruled out the prevailing hypotheses before any code was read:

- ❌ *"Geometry is 90% of the problem"* — the radius error was 3.4%, sitting next to a 54% hole.
- ❌ *"Single streamline underestimates PR by 30–35%"* — **not a real effect.** Meanline vs.
  streamline-curvature moves PR by a few percent, not 30. This number appears in
  `VALIDATION_ISSUES_SUMMARY.md` with no source; it was reverse-engineered to close the gap.
  The entire Phase-2 recovery plan rested on it.

## 3. Root causes (all confirmed against code and by numerical experiment)

### A — Rothalpy-inconsistent ideal relative total pressure ★ **THE efficiency hole**

`turbodesign/compressor_math.py:246` (and `:363`)

```python
P0R_local = upstream.P0R - row.Yp * (upstream.P0R - upstream.P)
```

This sets the **ideal (zero-loss)** exit relative total pressure equal to the inlet value:
`P0R₂,is = P0R₁`. That identity holds **only when U₁ = U₂** — i.e. for an axial machine.

In a rotating frame the correct isentropic relation is:

> P0R₂,is / P0R₁ = (T0R₂ / T0R₁)^(γ/(γ−1)),  with  T0R₂/T0R₁ = 1 + (U₂²−U₁²)/(2·Cp·T0R₁)

For HECC (U₁ = 169 m/s at the 1-streamline midspan, U₂ = 492 m/s):

- T0R₂/T0R₁ = **1.352**
- P0R₂,is/P0R₁ = 1.352^3.5 = **2.873**

**The solver discards a factor of 2.87 in relative total pressure.** Verified numerically:
with identical work input (T₀ ratio 1.626 in both cases), the impeller yields

- **PR = 1.90** with the code's assumption
- **PR = 5.35** with rothalpy-consistent physics

The work goes in; the pressure never comes out. This is the entire 54% hole.

Note: the code computes `T0R₂` **correctly** via rothalpy (`compressor_math.py:229,249`) —
it is only the *pressure* closure that is axial-only. The turbine side shows awareness of
this class of bug (`flow_math.py:152-157` comments on radial frame change) but the fix was
never applied to the compressor core.

### B — Impeller exit blade height collapsed to zero (b₂ = 0)

`GEOMETRY_ISSUES_SUMMARY.md` "Fix #1" asserted:

> *"Centrifugal impeller exit is a RADIAL section (vertical line in meridional view) — hub
> and shroud MUST be at the same x-location."*

**This is inverted.** At a centrifugal impeller exit the flow leaves *radially*, so the exit
blade height b₂ is measured **along x**, not along r. Hub and shroud at the exit share the
**same radius** and are separated **in x by exactly b₂**.

The control points already had hub/shroud at essentially the same radius (0.21575 / 0.21587,
a 0.12 mm difference). Forcing them to the same x set **b₂ = 0** — deleting the impeller exit.

Consequences, verified with the library's own `compute_streamline_areas`:

| Geometry | Exit area | Required Cm₂ |
|---|---|---|
| As-fixed (dx = 0) | 1.63×10⁻⁴ m² | **11,042 m/s** (impossible) |
| Correct (dx = b₂ = 15.47 mm) | 0.020977 m² | 94.8 m/s (Cm₂/U₂ = 0.19 ✓) |
| NASA analytic 2πr₂b₂ | 0.020977 m² | — |

The encoded area was **129× too small**. This explains, in one stroke:

- Why PR was **insensitive to backsweep** (Δ0.001 over 3°) — the exit area dominated everything.
- Why PR was **insensitive to diffuser loss** (Δ0.000 over ±20%) — same reason.
- Why `radeq` **hangs** at 3/5/7 streamlines — the spanwise extent is degenerate, so
  `solve_ivp` drives its step size to zero. **Not a radeq bug. A geometry bug.**
- Why every geometry "fix" made PR *worse* (3.172 → 3.157 → 3.156 → 2.987) — each one
  converged harder onto b₂ = 0.

Correct control points: hub TE at (x₂ + b₂/2, r₂), shroud TE at (x₂ − b₂/2, r₂).

### C — No slip factor exists anywhere in the library

`grep -riE "slip|wiesner|busemann|stanitz"` across the package returns only
`DiffuserVanelessStanitz` — a *loss* model. `turbodesign/deviation/` contains exactly
`FixedDeviation` and `CarterDeviation` (an axial-cascade correlation parameterised by
solidity).

Slip is the centrifugal analogue of deviation and is the dominant work-input modifier
(σ ≈ 0.85–0.92 — i.e. 10–15% of Euler work). Without it the code assumes perfect blade
guidance, over-predicting Vθ₂ and hence work. This is exactly the observed ψ = 0.955.

The physics closes once slip exists: with backsweep 37.5°, σ ≈ 0.87 (Wiesner, Z = 15) and
Cm₂/U₂ ≈ 0.19 → ψ_euler = 0.72, plus ~5% parasitic (disc friction + recirculation) →
**ψ ≈ 0.79–0.81 = the NASA target.**

### D — The entire centrifugal loss suite is dead code

`turbodesign/loss/compressor/otac.py` (799 lines) ships a genuine radial loss library:
`ImpellerIncidence{Aungier,Conrad}`, `ImpellerBladeLoading{Aungier,Coppage}`,
`ImpellerSkinFriction{Jansen,Coppage}`, `ImpellerClearanceJansen`, `ImpellerLeakageAungier`,
`ImpellerDiscFrictionDaily`, `ImpellerRecirculation{Oh,Aungier}`,
`ImpellerMixing{Johnston,Aungier}`, `DiffuserVanelessStanitz`, `ImpellerVarious`.

**Every one declares `LossType.Enthalpy`.** And `compressor_math.py:200-213` handles only
`Pressure`, `Polytropic`, `Entropy`:

```python
if loss_type == LossType.Pressure and callable(loss_fn):
    row.Yp = loss_fn(row, upstream)
else:
    row.Yp[:] = 0          # <-- Enthalpy lands HERE, silently
```

Attaching `ImpellerVarious()` to a rotor produces a **loss-free, isentropic impeller** with
no error and no warning.

> **CORRECTION (verified 2026-07-11) — two things above are wrong.**
>
> **1. The count is 16, not 14** — and **4 of the 16 are PARASITIC**: `ImpellerDiscFrictionDaily`,
> `ImpellerRecirculationOh`, `ImpellerRecirculationAungier`, `ImpellerLeakageAungier`. So "wire the
> Enthalpy branch to `Yp`" is **not** the fix. A parasitic loss **adds work** (raises T₀₂) and adds
> no pressure; routing it into a pressure-loss coefficient violates the internal/parasitic split
> (docs/PHYSICS-RULES.md rule 6) and makes the efficiency rollover unreproducible at any coefficient value.
> The 16 must be **classified**, not uniformly wired.
>
> **2. `turbine_math.py:73-74` does NOT implement the Enthalpy branch.** That claim was false. Those
> lines are a **docstring inside a post-processing function that never calls the loss function**.
> The real dispatch is `turbine_spool.py:626-645`. And the **currencies differ**: turbine Enthalpy
> losses return an efficiency or a ΔT₀ in K; the OTAC compressor losses return Δh in J/kg (10³–10⁴).
> **Mirroring `turbine_math.py` literally would create a new silent bug** — a ΔT₀ of 10⁴ K.

### E — `Vr = W·sin(φ)` should be `Vm·sin(φ)`

`compressor_math.py:261`. Uses the *relative speed magnitude* (which contains the tangential
component) to build the radial velocity, so `Vm² ≠ Vx² + Vr²` and `V` double-counts.

- Axial machine: φ ≈ 0 → sin φ ≈ 0 → **invisible.**
- Centrifugal exit: φ = 90° → `Vr = W` (the whole relative speed) → **meaningless.**

The adjacent branch of the same function is correct (`:365-366`: `row.Vr = row.Vm * np.sin(row.phi)`),
as is `stator_calc` (`:84-85`). This is a genuine bug, not a convention.

### F — Band-area formula is dimensionally inconsistent

`flow_math.py:37-40` (copy-pasted to `passage.py:171`, `inlet.py:192`, `inlet.py:220`):

```python
S = row.r[j] - row.r[j-1]                      # units: m
streamline_area[j] = 2*np.pi*C*(S/2 * dx**2 + row.r[j-1]*dx)
#                                 ^ m·m² = m³      ^ m·m = m²   -> m³ + m²
```

`S` must be the **slope** `(r[j]−r[j−1])/dx`, giving the correct frustum band `2π·r_mean·ds`.
As written the area is biased low by (r_mean/r_hub) at any slanted station — i.e. everywhere
through the bend. Additionally `C·dx` is **negative** when the hub→shroud cut has decreasing x
— which is the natural ordering at a centrifugal exit — yielding a **negative area**.

> **CORRECTION — "2.2% low" was wrong, and it understated the defect by ~8×.**
> The error is a function of streamline count (band width). 2.2% corresponds to ~**9** streamlines.
> At realistic counts the area is low by **−16.5% at 2 streamlines, −8.3% at 3, −4.2% at 5.**
>
> **And this is not axial-invisible.** The guard keys on `dx`, not `φ`, so **any axial station with
> a sloped endwall takes the buggy branch.** `flow_math.compute_streamline_areas` is shared with
> `turbine_math.py` and `turbine_spool.py` — **fixing it changes axial turbine results**, which is
> the library's primary use case. This defect cannot be fixed "for free"; it needs axial regression
> baselines first.

### G — Exit Mach hard-capped at 1.0

`compressor_math.py:329`, `bounds=[0.01, 1]`. A real centrifugal has M_rel ≈ 1.0–1.2 at the
inducer shroud and M₂ ≈ 1.0–1.3 leaving the impeller. Supersonic states are inexpressible.

### H — Outlet boundary condition is inert

`compressor_spool.py:480` — `self.outlet.transfer_quantities(rows[-2])` overwrites the
outlet total pressure with the last row's value. `Outlet.init_total(P0=...)` is never used
as a residual. Evidence: the 450 kPa and 480 kPa runs produced **bit-identical**
PR = 2.9869270806803803.

### I — `solve()` is NON-IDEMPOTENT (added 2026-07-11; on no earlier list)

Calling `solve()` twice on the same spool with the same inputs gives different answers.
PR walks **1.302 → 2.009 → 2.029** over three successive calls.

The carrier is **`P0_ratio`**: it is written as an **output** at `flow_math.py:132` and then read
back as an **input** on the next call. The object accumulates state across solves.

**The consequence is not cosmetic.** `solve_massflow_for_pressure_ratio` calls `solve()` from
inside `minimize_scalar` — so every published result from that path was **optimised against a
model that was drifting under the optimiser.** The objective function is not a function.

This is not axial-only or radial-only. It affects every caller.

---

## 4. The pattern

**E and G are invisible in an axial machine** and only bite when U₁ ≠ U₂ or φ ≠ 0.

> **CORRECTION — we previously wrote "A, E, F and G are all invisible in an axial machine",**
> and from that concluded elsewhere that "all six upstream defects are invisible on an axial
> machine, so fixing them carries no regression risk." **That is FALSE for A and F.**
>
> - **A** vanishes iff `r₂ == r₁` **per streamline**, not iff `φ == 0`. Real axial compressors
>   contract the annulus, so U₁ ≠ U₂ away from the meanline. On NASA's own
>   `examples/mattingly-axial-compressor/example9.2.py` the fix moves P0R by **+1.57% at the hub,
>   −1.92% at the shroud.**
> - **F** guards on `dx`, not `φ`. Any sloped endwall — axial or not — takes the buggy branch, and
>   `compute_streamline_areas` is shared with `turbine_math.py` / `turbine_spool.py`, so **fixing
>   it changes axial turbine results.**
> - **I** (above) affects everything.
>
> **There is no free fix.** An upstream PR touching A, F or I must carry axial regression baselines.

The library was never *visibly* wrong for its intended use, which is why these survived. The HECC
work was the first attempt to drive it somewhere its assumptions do not hold.

Note also that all six PDFs in `references/Compressor/` (Koch & Smith, Schobeiri, Banjac ×2,
Miller, Schwenk) are **axial-cascade loss papers** — none is centrifugal.

---

## 5. Proof the physics closes

An independent meanline calculation (`research/notes/hecc_oracle.py`, **not** using
`turbodesign`) with rothalpy-consistent P0R and Wiesner slip, using **un-tuned, guessed**
loss coefficients:

| | Oracle | `turbodesign` | NASA |
|---|---|---|---|
| U₂ | 492.4 m/s | 482.3 | 492 |
| Wiesner slip σ | 0.866 | *(none)* | — |
| Work factor ψ | **0.751** | 0.955 | 0.79–0.81 |
| Stage PR | **4.13** | 2.99 | 4.68 |
| η_poly | **83.1%** | 55.1% | 85.5% |

Within ~12% on PR and **2.4 points** on polytropic efficiency, with no calibration. The
approach is sound; the library is broken. This oracle becomes the regression target for the
new module (Slice 0).

---

## 6. What was *not* wrong

Worth stating explicitly, because significant effort went into these:

- The **mass flow match** (4.95 kg/s) was never evidence of correctness — it is a solver *input*.
- The **220-point densification**, **PCHIP interpolation**, and **axial extension stubs** were
  all added to placate a solver that was failing for unrelated reasons. They are workarounds
  for symptoms of B.
- The **`radeq` hang** is not a radial-equilibrium defect requiring a minimum-span guard. It is
  a downstream consequence of b₂ = 0.
- **Loss tuning** could never have closed the gap (their own sensitivity study proved
  ΔPR < 0.01 over ±20%) — correctly observed, wrongly attributed.

---

## 7. Data availability (corrects a working assumption)

**The real HECC geometry is fully public.** Complete hot coordinates — flow-path hub
(Table C.1), flow-path shroud (Table C.2), impeller main blade (11 sections), impeller
splitter (11 sections), diffuser vanes, EGV — are tabulated as machine-readable numbers in
**Appendix C of NASA/CR-2014-218114/REV1** (Medic et al., 2017), downloaded to
`research/papers/medic_2017_NASA-CR-2014-218114-REV1_hecc-rotorcraft.pdf` and text-extractable with
`pdftotext -layout`. Appendix A tabulates the numbers behind the performance figures.

The current endwalls in `nasa-hecc.py` are **~2/3 invented** ("Smooth transition", "Knee
region", "typical HECC curvature"). They can be replaced with actual coordinates.

**HECC also has splitter blades** (splitter LE: hub 67.5 mm, tip 120.3 mm). The current model
uses 15 plain blades. Splitters change the effective blade count, which drives slip directly.

See `research/notes/03-validation-cases.md` for the full survey (CC3, SRV2, Eckardt, RadiVer).
