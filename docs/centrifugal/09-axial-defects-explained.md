# The Axial-Assumption Defects — Explained

**Date:** 2026-07-11
**Audience:** (a) anyone at NASA asking "what bug did you find?", (b) the body of the upstream PR.
**Companion to:** `00-root-cause-analysis.md` (the full diagnosis), `05-upstream-pr-plan.md` (the PR sequencing).

---

## 0. Read this before quoting anything below

**The defects are FOUND, DIAGNOSED and REPRODUCED. They are NOT YET FIXED UPSTREAM.**

This distinction is not pedantry — it is the difference between a true and a false statement to
a maintainer:

| | |
|---|---|
| What exists today | A **new module**, `turbodesign/centrifugal/`, written from the correct physics. 136 tests green. |
| What has changed in the upstream axial code | **Nothing.** Zero lines. Verify: `git diff main...HEAD -- turbodesign/ ':!turbodesign/centrifugal'` is **empty**. |
| Why the new module is evidence | It is the control experiment. Same geometry, same operating point, same gas — correct closure. The numbers move exactly as the diagnosis predicts. That is what turns "I think this is a bug" into "this is a bug, and here is the number it costs you". |

⚠️ `STATUS.md` marks defects "✅ Closed". **Closed means "closed in the new module", not "patched
upstream."** Do not let that table be read as a claim that `compressor_math.py` has been fixed.
It has not been touched.

---

## 1. The one-paragraph version

`turbodesign`'s compressor core was built for **axial** machines, where the blade speed is the
same at inlet and exit (`U₁ = U₂`) and the flow is axial (`φ = 0`). Several formulas are exactly
correct under those two conditions and **silently wrong** without them. A centrifugal compressor
violates both: `U₂/U₁ ≈ 2.7` and `φ` sweeps from 0° to 90°. The formulas do not crash, do not
warn, and do not produce absurd output — **they return plausible numbers that are wrong.** The
library was never wrong for its intended use. HECC was the first attempt to drive it somewhere its
assumptions do not hold.

---

## 2. Defect A — the one that matters. `P0R₂,ideal = P0R₁`

`compressor_math.py:246` (and `:363`)

```python
P0R_local = upstream.P0R - row.Yp * (upstream.P0R - upstream.P)
```

Set the loss to zero (`Yp = 0`) and this says: **the ideal exit relative total pressure equals the
inlet relative total pressure.**

That identity is true **if and only if `U₁ = U₂`.** In a rotating frame the correct isentropic
relation is:

> `P0R₂,is / P0R₁ = (T0R₂/T0R₁)^(γ/(γ−1))`,  with `T0R₂/T0R₁ = 1 + (U₂² − U₁²)/(2·Cp·T0R₁)`

The `(U₂² − U₁²)` term **is identically zero in an axial machine.** That is why this survived.

For HECC it is not zero. It is the machine:

| | |
|---|---|
| `T0R₂/T0R₁` | **1.352** |
| `P0R₂,is/P0R₁` | 1.352^3.5 = **≈ 2.8** (2.78 on the RMS streamline; 2.87 at midspan) |
| Impeller PR, with the code's assumption | **1.90** |
| Impeller PR, rothalpy-consistent | **6.82** |

**The work goes in and the pressure never comes out.** The solver computes `T0R₂` *correctly* (it
does use rothalpy, `compressor_math.py:229,249`) — it is only the **pressure** closure that is
axial-only. So the model reports a large temperature rise with almost no pressure rise, which a
performance code faithfully reports as **terrible efficiency**. That was the entire 54-point
efficiency hole. It was never a loss-tuning problem.

**Note for the maintainer:** the unmerged branch `compressor-efficiency-fixes` (2026-02-25) already
carries the comment *"dominated by the frame change for centrifugal compressors"*, and
`entropy_based_efficiency.md` from the same day says classical efficiency definitions *"break down
for radial and mixed-flow machines"*. **Defect A is the missing piece of work that was already
started.** This is not an outside critique; it is a continuation.

---

## 3. The other five, in one table

Each is invisible at `φ = 0` and/or `U₁ = U₂` — i.e. **zero regression risk to existing axial
users**, which is precisely why they are safe to fix.

| | Defect | Location | Why it hides |
|---|---|---|---|
| **E** | `Vr = W·sin(φ)` should be `Vm·sin(φ)`. Uses the *relative speed magnitude* (which contains the tangential component) to build the radial velocity, so `Vm² ≠ Vx² + Vr²`. | `compressor_math.py:261` | `sin(0) = 0`. At a radial exit it degenerates to `Vr = W` — meaningless. The adjacent branch (`:365`) and `stator_calc` (`:84`) are **already correct** — this is a genuine bug, not a convention. |
| **F** | Band-area formula: `S/2 * dx**2 + r*dx` adds **m³ to m²**. `S` should be the *slope*, not the radius difference. | `flow_math.py:40`, copied to `passage.py:171`, `inlet.py:192,220` | Dimensionally impossible, ran for years. Biases area low (measured **2.2%** on a mixed station) and goes **negative** on a decreasing-x cut — the natural ordering at a centrifugal exit. |
| **G** | Exit Mach hard-capped: `bounds=[0.01, 1]`. | `compressor_math.py:329` | Axial stages are subsonic there. A real centrifugal runs `M₂ ≈ 1.0–1.3` at the impeller exit **without choking** — choke is on the *meridional* Mach. Supersonic absolute states are simply inexpressible. |
| **H** | Outlet BC inert: `transfer_quantities(rows[-2])` overwrites the outlet `P0`; `init_total(P0=...)` never enters a residual. | `compressor_spool.py:480` | Evidence: 450 kPa and 480 kPa back-pressure produced **bit-identical** PR = 2.9869270806803803. |
| **D** | All **16** OTAC centrifugal loss models declare `LossType.Enthalpy`. The compressor solver handles only `Pressure`/`Polytropic`/`Entropy` and drops everything else to `Yp = 0`. | `compressor_math.py:200-213` | Attaching `ImpellerVarious()` to a rotor yields a **loss-free, isentropic impeller — no error, no warning.** The whole centrifugal loss suite (799 lines of genuine correlations) is dead code. `turbine_math.py:73` *does* implement the Enthalpy branch; the compressor path was never wired. |

**Defect D is the interesting one for a reviewer,** because it is not an equation error — it is a
*wiring* error, and the failure mode is **silence**. A configured loss model that contributes
nothing, with no diagnostic, is worse than a crash.

---

## 4. What we built, and why it is the proof

`turbodesign/centrifugal/` — a separate module, deliberately **not** a patch to the axial core
(the axial turbine cases the library exists to serve must not regress):

- rothalpy-consistent relative-frame closure (defect A),
- `area = 2πr·b·(1−B)` — one formula, valid at any `φ` (defects B, F),
- meridional-referenced velocity triangles, `Vm² = Vx² + Vr²` by construction (defect E),
- choke bounded on the **meridional** Mach number, so `M₂ = 1.08` solves fine (defect G),
- slip factors (Wiesner/Stanitz/Busemann/Qiu) — **none existed anywhere in the library** (defect C),
- a loss framework with an **explicit internal/parasitic split** (defect D):

> `η = (Δh_Euler − Δh_int − Δh_stat) / (Δh_Euler + Δh_par)` — parasitic in the **denominator**.

That split is physics, not bookkeeping: internal losses destroy `P₀` and add no work; parasitic
losses add work and no pressure. A single lumped `Yp` **cannot express the difference**, which is
the mechanical reason the original model's efficiency fell monotonically with speed instead of
peaking near design.

---

## 5. What is NOT yet proven — state this plainly

If we overclaim to a NASA audience, we lose the room. The honest position:

1. **Coefficients are frozen at published values; nothing was tuned.** ψ = 0.8132 against a
   measured 0.81 ± 0.03.
2. **But that pass rests on one volatile correlation.** Oh's recirculation model is **89.5% of all
   parasitic work**; remove it and ψ = 0.7693, a clear fail. It is a `sinh(α₂³)` form — it grows
   exponentially with exit swirl angle, so a few degrees of error in α₂ swings ψ hard. It is also
   the exact correlation upstream's OTAC got wrong (a double `np.radians`, which zeroed it).
3. **Incidence loss is structurally zero** in our own code — there is no inducer blade-metal-angle
   field yet, so Conrad's term collapses to 0 even off-design. Incidence is the mechanism that
   makes efficiency **roll over** on a speedline. Defect D's pattern, reborn in our own module, and
   recorded rather than hidden.
4. **PR and η cannot be judged yet.** HECC's measured PR 4.685 is a **stage** value (inlet → EGV
   exit); we have no diffuser until Slice 6–7. HECC's vaneless configuration was **never physically
   tested**, so there is no measured impeller-only data to fall back on.
5. **Geometry is design-intent, not as-manufactured.** No as-built table exists publicly.

Per this project's own rule (`05-upstream-pr-plan.md` §0): **validate first, PR second.** The
validation gate is at Slice 7, not Slice 5.

---

## 6. Suggested PR shape

Small and surgical beats large and impressive on a repo that has been quiet since February.

- **PR 1 — the axial fixes only.** Defects A, E, F, G, H, D. ~40 lines. Each with a failing test
  that passes after. Each invisible on axial machines ⇒ **zero regression risk to current users**.
  This PR does *not* mention the centrifugal module at all.
- **PR 2 — the centrifugal module**, offered separately, only if PR 1 lands and there is appetite.

⚠️ **Before submitting:** the repo has **no `CONTRIBUTING.md`, no CLA, and no stated AI-contribution
policy**, and is under **NOSA 1.3** (not MIT/Apache). If an AI-contribution policy appears, respect
it. Disclose tooling honestly.

---

## 7. Reproduce it yourself

```bash
uv run pytest tests/ -q                         # 136 green
git diff main...HEAD -- turbodesign/ ':!turbodesign/centrifugal'   # empty: upstream untouched
```

The single sharpest number, if you only quote one: **the impeller pressure ratio moves from 1.90 to
6.82 on identical work input, because a 2.8× relative-total-pressure term was being discarded.**
