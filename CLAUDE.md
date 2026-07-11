# CLAUDE.md — turbo-design

Turbomachinery meanline / throughflow design library (NASA, Paht Juangphanich).
Python 3.9+, `uv`, hatchling. Physics: radial equilibrium, velocity triangles, loss models.

---

## ⚠️ The single most important thing to know

**This library's core was built for AXIAL machines.** `compressor_math.py`, `radeq.py` and
`flow_math.py` silently assume `U₁ = U₂` (no radius change across a blade row) and `φ = 0`
(meridional flow is axial).

**Formulas that are correct for an axial machine are frequently WRONG for a radial one — and
they fail silently, returning plausible numbers.** Four real bugs of exactly this kind were
found in 2026-07 (see `docs/centrifugal/00-root-cause-analysis.md`):

| Bug | Why it survived |
|---|---|
| `P0R₂,ideal = P0R₁` (`compressor_math.py:246`) | True iff U₁ = U₂. Discards a **2.87×** pressure term in a centrifugal. |
| `Vr = W·sin(φ)` (should be `Vm·sin(φ)`) (`:261`) | `sin(0) = 0`, so it is invisible in an axial machine. |
| `S/2 * dx**2` in the band-area formula (`flow_math.py:40`) | Adds **m³ to m²**. Dimensionally impossible, ran for years. |
| 14 loss models declaring `LossType.Enthalpy` | The compressor solver doesn't handle that enum → `Yp = 0`. A **loss-free impeller, no error, no warning.** |

**Rule: before trusting any formula, ask "is this still true when U₁ ≠ U₂, or when φ = 90°?"**

---

## Non-negotiable physics rules

1. **Dimensional homogeneity.** Every term in a sum must have the same units. Check it.
   This is not pedantry — it is how the area bug survived.

2. **Frame discipline.** For a rotor, losses live in the **relative** frame. Absolute total
   pressure P₀ is dominated by the frame change in a radial machine and tells you almost
   nothing about loss. The ideal exit relative total pressure is
   `P0R₂,is = P0R₁·(T0R₂/T0R₁)^(γ/(γ−1))` — **never** `P0R₁`.

3. **Rothalpy, not enthalpy.** `I = h + W²/2 − U²/2` is what's conserved across a rotor.
   The `−U²/2` term is identically zero only when U is constant. In a centrifugal it carries
   50–70% of the work.

4. **The b₂ rule.** At a **radial** station (impeller exit), the passage height b₂ is measured
   **along x**, not along r. Hub and shroud share the same *radius* and are separated in *x*.
   Getting this backwards sets b₂ = 0 and makes the exit area 129× too small.
   Use `area = 2πr·b·(1−blockage)` — one formula, valid at any φ. Never branch on
   "does this station look axial".

5. **Choke is on the MERIDIONAL Mach number**, `Ma_m = 1`. The *absolute* Mach routinely
   exceeds 1 at a centrifugal impeller exit **without choking** (M₂ ≈ 1.0–1.3, M_m ≈ 0.3).
   Writing `if M > 1: choked` is a bug.

6. **Internal vs parasitic losses are different physics, not bookkeeping.**
   - *Internal* (incidence, friction, clearance, mixing, shock): destroy P₀, **do not change work**.
   - *Parasitic* (disc friction, recirculation, leakage): **add work** (raise T₀₂), add no pressure.
   - `η = (Δh_Euler − Δh_int − Δh_stat) / (Δh_Euler + Δh_par)` — parasitic in the *denominator*.
   - Lumping them into one `Yp` makes the efficiency rollover **unreproducible at any coefficient value.**

7. **Slip ≠ deviation.** Slip is the centrifugal analogue and enters as a *velocity* deficit
   (`Vθ₂ = σ·U₂ + Cm₂·tan β₂b`), not an additive angle. **Never apply a slip model to a vaned
   diffuser** — with ω = 0 the Coriolis term vanishes and the derivation collapses. Use
   Carter's rule there.

---

## Conventions

- **SI everywhere internally.** NASA sources are in inches/lbm — convert at the I/O boundary,
  never inline in a formula.
- **Angles in radians internally**; degrees only at the user-facing edge. (`bladerow.alpha2` is
  already radians — `otac.py:669` re-applies `np.radians` to it, zeroing the recirculation loss.)
- **No magic numbers.** Every empirical coefficient cites its source (author, year, equation).
  Anything not traceable to a primary source is marked `# UNVERIFIED`.
- **A correlation outside its fitted range is an error, not an extrapolation.** Guard and warn.

---

## Layout

```
turbodesign/           # library (upstream NASA; axial-oriented core)
  compressor_math.py   # ⚠ axial assumptions — see above
  radeq.py             # ⚠ radial equilibrium, integrates in r — degenerate at a radial station
  loss/compressor/otac.py   # centrifugal loss suite (currently unreachable — LossType.Enthalpy)
  deviation/           # axial only; NO slip factor exists
turbodesign/centrifugal/  # NEW module (planned) — see docs/centrifugal/
docs/centrifugal/      # root-cause analysis, design, implementation plan, validation matrix
my_scripts/            # validation drivers (HECC)
research/              # gitignored: papers + methodology notes
```

**Do not "fix" the axial paths to make a radial case work.** The centrifugal work lives in a
separate module (`turbodesign/centrifugal/`) precisely so the axial turbine cases — which this
library exists to serve — cannot regress.

---

## Validation

**One coefficient set. All machines. No per-machine retuning.**

A meanline code with ~10 loss correlations plus a slip model has enough free parameters to hit
*any single design point* by tuning. Hitting one point proves nothing. See
`docs/centrifugal/03-validation-matrix.md`: 5 machines, ~40 operating points, one frozen
coefficient set.

If a coefficient is changed from its published value, it goes in `data/coefficients.md` with a
justification and the cases it was validated against.

**Failures are reported, not tuned away.** HECC (work factor 0.81) sits outside the range the
published correlations were fitted to, and its own design CFD missed measured efficiency by
2.7 points. A CC3-pass / HECC-miss is a physics finding, not a bug to coefficient-fit.

---

## Commands

```bash
uv run python my_scripts/nasa-hecc.py     # HECC validation driver
uv run pytest                             # tests (once they exist)
uv run ruff format . && uv run ruff check --fix .
cd docs && ./run-api-doc.sh               # Sphinx docs
```

---

## Working style here

- **Numbers over adjectives.** "PR is low" is useless; "PR = 2.99 vs 4.68, implying η = 46%,
  which the configured 11.5% loss cannot explain" is a diagnosis.
- **When a model is insensitive to a first-order physical input, that is a bug signature,
  not a tuning problem.** (PR moved 0.001 across a 3° backsweep change; that was the tell.)
- **Verify against an independent calculation** before trusting the library. See
  `research/notes/hecc_oracle.py`.
