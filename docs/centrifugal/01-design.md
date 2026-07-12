# Design — `turbodesign.centrifugal`

**Date:** 2026-07-11
**Status:** Approved
**Prerequisite reading:** `00-root-cause-analysis.md`

---

## 1. Decision: a new module alongside, not a patch

The four core defects (A: rothalpy-inconsistent P0R, C: no slip, D: dead loss branch,
E: `Vr` bug) all live in `turbodesign/compressor_math.py` — the shared axial/radial code
path. Three options were considered:

| Option | Verdict |
|---|---|
| Patch `compressor_math.py` in place + upstream PR | Rejected — regression risk to the axial turbine cases that `turbodesign` exists to serve. |
| **New `turbodesign/centrifugal/` module** | **Chosen.** Zero regression risk; the axial paths are never touched. |
| Hard fork and restructure | Rejected — no upstream path, and most of the fork would be code we don't need to change. |

**Consequence:** defects A, E, F, G are avoided **by construction** — the new module does not
route through `compressor_math.py` at all. They still get documented and reported upstream
(Slice 12), because they are real bugs that NASA will want, but they are not on our critical path.

**What we reuse from upstream (unchanged):**

- `turbodesign/loss/compressor/otac.py` — the OTAC radial loss correlations. Good physics,
  currently unreachable. We call them through our own loss protocol.
- `turbodesign/passage.py` — the meridional flow-path container (with a new arc-length
  parameterisation layer on top; see §3.1).
- The Cantera gas model (`bladerow.compute_gas_constants` pattern).
- `turbodesign/isentropic.py`.

**What we deliberately do not reuse:** `compressor_math.py`, `compressor_spool.py`,
`radeq.py`, `flow_math.compute_streamline_areas`, `deviation/`.

---

## 2. Scope

Full scope per approval: geometry + thermodynamic core + slip + losses + vaneless/vaned
diffuser + **solver replacement** + **compressor map generation**.

**Non-goals:** 3D blade generation, CFD coupling, real-gas EOS (ideal gas with T-dependent
Cp is adequate to PR ≈ 8 for air; the seam is kept clean so it can be swapped later),
mixed-flow machines, multi-stage.

---

## 3. Architecture

Five units, each independently testable, each with one job.

```
turbodesign/centrifugal/
    geometry.py     # MeridionalPath, Station  — where things are
    state.py        # ThermoState, velocity triangles, rothalpy — what the flow is doing
    slip.py         # SlipModel protocol + Wiesner/Stanitz/Busemann/Qiu
    losses.py       # LossModel protocol + internal/parasitic split; adapts OTAC
    components.py   # Inducer, Impeller, VanelessSpace, VanedDiffuser, Deswirler, Volute
    solver.py       # StageSolver — global residual, supersonic-capable
    map.py          # speedlines, surge, choke
```

### 3.1 `geometry.py` — where things are

The single most important correction. Two rules:

**Rule 1 — parameterise by meridional arc length `m`, never by `x`.** Upstream computes
`dr/dx` and `d²r/dx²` (`passage.py:119-146`), which is singular at a radial exit and patched
with a `radius_curvature = 1e6` hack. Differentiating `x(m)` and `r(m)` with respect to `m`
is well-conditioned everywhere, including through a 90° bend.

```
phi(m)   = atan2(dr/dm, dx/dm)          # meridional inclination; 0 = axial, pi/2 = radial
kappa(m) = curvature from x(m), r(m)    # no r(x) inversion, never singular
```

**Rule 2 — a `Station` is a quasi-orthogonal cut with an explicit area.**

```
Station:
    r_hub, x_hub, r_shroud, x_shroud     # endpoints of the cut
    r_mean, phi                          # location & inclination
    b                                    # passage width ALONG the cut = hypot(dx, dr)
    area = 2*pi*r_mean*b*(1 - blockage)  # exact for any inclination
    blockage                             # per-station, not per-row
```

This kills defects B and F together. `area` is computed from `2πrb` — a single formula valid
at any φ — rather than branching on whether the station "looks axial". At an axial inlet it
reduces to the annulus; at a radial exit it reduces to `2πr₂b₂`. No branch, no dimensional
error, no sign error.

**Rule 3 — a component owns an LE and a TE station.** Upstream's `BladeRow` is a *single*
cutting line, which is why `axial_chord` and `stagger` had to be invented and why b₂ has no
home. A centrifugal component has two stations and a meridional blade length between them.

### 3.2 `state.py` — what the flow is doing

The rothalpy-consistent core. Defect A is fixed here, by making the *ideal* relative total
pressure a first-class computation:

```
I     = h + W²/2 − U²/2                          # rothalpy, conserved across the impeller
T0R2  = (I + U2²/2) / Cp                         # (upstream already gets this right)
P0R2_is = P0R1 * (T0R2/T0R1)**(gamma/(gamma-1))  # <-- THE MISSING TERM
```

Every rotating component's exit state derives from `P0R2_is` minus a loss, never from
`P0R1` minus a loss. This is the one line that recovers the factor of 2.87.

Velocity triangles use meridional-referenced angles throughout (`Vm`, `Vθ`, and `Vx`/`Vr`
split by φ), with `Vr = Vm·sin(φ)` — defect E, correct by construction.

### 3.3 `slip.py` — the missing physics

```
SlipModel(Protocol):
    def sigma(self, beta2b, Z_eff, r1_r2, ...) -> float
```

**Default: Qiu et al. (2011)** — not Wiesner. Qiu is the only model that varies with
*operating point* (via exit flow coefficient and blade-turning rate), which matters because
we are validating speedlines, not just design points. It reduces exactly to Stodola and to
Carter's rule in their limits, and carries its own validity criterion (`r₁/r₂ < F`).
Wiesner, Stanitz and Busemann are implemented as alternatives / cross-checks.

⚠️ **Slip must NOT be applied to vaned diffusers.** With ω = 0 the Coriolis term vanishes and
the slip derivation collapses. Use Carter's rule there instead. (Qiu states this explicitly;
it is an easy and silent error to make once a `SlipModel` exists in the codebase.)

⚠️ **UNVERIFIED constants** (source paywalled — flag in code, do not silently trust):
Wiesner's limiting radius-ratio constants (8.16, exponent 3); a leading factor-of-2
discrepancy between the body and appendix of the Qiu paper's F-factor.

`Z_eff` must be **splitter-aware** — HECC and CC3 both have 15 main + 15 splitter blades.
Using Z = 15 rather than an effective count materially mis-predicts σ. Splitter LE radius
determines how much of the passage sees the higher blade count.

Slip enters as a velocity deficit, which is its natural form:

```
Vθ2 = sigma*U2 + Cm2*tan(beta2b)      # beta2b negative for backsweep
```

*not* as an additive deviation angle (upstream's `DeviationBaseClass` returns degrees, which
would force a lossy conversion).

### 3.4 `losses.py` — internal vs parasitic

The distinction that upstream's single `Yp` cannot express, and which matters enormously:

- **Internal losses** (incidence, blade loading, skin friction, clearance, mixing, shock)
  destroy total pressure **but do not change the work input**. They reduce η and PR.
- **Parasitic losses** (disc friction, recirculation, leakage) **add work** (raise T₀₂)
  **without adding pressure.** They raise ψ and reduce η.

Conflating them is why ψ and PR could not be reconciled. The protocol:

```
LossModel(Protocol):
    kind: Literal["internal", "parasitic"]
    def delta_h(self, stage_state) -> float     # J/kg, always enthalpy
```

Default set = **Oh, Yoon & Chung (1997)** (`research/notes/02-loss-models-catalog.md`), **plus
two additions**. Oh's canonical set has a documented hole: **no choke loss and no
entrance-diffusion loss**, which "largely overestimates efficiency near choke" (Kovář et al. 2021).
Since we validate *speedlines* out to choke, not just design points, we add **Aungier's choke
and entrance-diffusion losses.** Kovář et al. brute-forced all 4608 model combinations against
Eckardt O/A; their best set (No. 2137) is tabulated in the catalog as an alternative.

The internal/parasitic split is not bookkeeping — it changes the thermodynamics. Oh's
efficiency is:

> η = (Δh_Euler − Δh_internal − Δh_static) / (Δh_Euler + Δh_parasitic)

Note the parasitic term appears in the **denominator** (it adds work) and the internal term in
the **numerator** (it destroys pressure). Lumping them into a single `Yp` — as upstream does —
makes the efficiency-curve rollover **impossible to reproduce at any coefficient value.** This
is why the current code's η falls monotonically with speed instead of peaking.

We adapt the existing OTAC classes to this protocol rather than reimplementing them — they are
already `LossType.Enthalpy`, exactly the right currency; upstream simply never consumed it
(defect D).

Two OTAC bugs to fix while adapting: `ImpellerRecirculationOh` double-applies `np.radians`
(`otac.py:669`), making recirculation loss ~0; `DiffusionLoss` divides by `1e-6` for stators.

### 3.5 `components.py` and `solver.py`

Station numbering (standard):

```
0 inlet  →  1 impeller LE  →  2 impeller TE  →  3 vaneless exit / diffuser LE
         →  4 diffuser TE  →  5 deswirler / volute exit
```

`VanelessSpace` is a real component, not a `Stator` with a guessed exit angle. It integrates a
proper ODE system along the meridional coordinate — **Agromayor et al. (2019, IJTPP, open
access)** give the complete `A · dU/dm = S` form for an arbitrary equation of state with wall
friction and heat transfer. That is the formulation to implement; it is more general than the
hand-rolled angular-momentum form and comes with its own choke criterion (below).

Upstream cannot represent this at all — `stator_calc` *forces* `Vt = Vm·tan(α₂)` at a
prescribed α₂, and a vaneless space has no prescribed exit angle.

**Choke criterion — a correction.** For that system,

> det(A) = ρ³ · v_m² · a² · (Ma_m² − 1)

so **choking depends on the *meridional* Mach number only.** The *absolute* Mach can exceed 1
without choking — which is the normal condition at a centrifugal impeller exit (M₂ ≈ 1.0–1.3
with M_m ≈ 0.3). **Testing `M₂ > 1` for choke is a bug**, and an easy one to write. Choke is
`Ma_m = 1` at the impeller throat or the diffuser throat.

**Solver:** a global residual system over the stage, replacing the sequential per-row
`minimize_scalar` marcher. State vector `[Cm₁, Cm₂, Cm₃, …]`; residuals = continuity at each
station + the outlet boundary condition (which upstream never enforced — defect H). Solved
with a damped Newton / `scipy.optimize.root`. Mach is **not** capped at 1 (defect G); the
supersonic branch of the area–Mach relation is selected explicitly where physical.

### 3.6 `map.py`

Speedlines by sweeping back-pressure (or mass flow) at fixed corrected speed. **Surge** =
the positive-slope limit of the total-pressure characteristic, or a diffuser-stall criterion.
**Choke** = the mass flow at which the impeller throat or diffuser throat reaches M = 1.

---

## 4. Validation strategy

**Five known designs, ≈40 operating points, one frozen coefficient set.**
Full matrix in `03-validation-matrix.md`. Summary:

| Case | Buys us |
|---|---|
| **CC3** (vaneless + vaned) | The field's reference case. Impeller validated *alone* before the diffuser exists. |
| **HECC** (vaneless + vaned) | Same U₂/RPM/r₂ as CC3, work factor 0.60 → **0.81**. A controlled loading experiment. |
| **Eckardt O + A** | Same rig, **0° vs 30° backsweep**. Isolates slip with nothing else confounding it. |
| **SRV2** | PR 6.2, transonic. Exercises shock/choke and the supersonic Mach branch. |
| **RadiVer** | Impeller–diffuser interaction. License request starts in Slice 0. |

The governing rule: **one coefficient set, all machines, no per-machine retuning.** A code
with ~10 loss correlations and a slip model can hit any single design point by tuning — which
is exactly the trap the previous effort fell into. Tiers, gates and acceptance criteria are in
`03-validation-matrix.md`.

**CC3 first, HECC second.** Per `research/notes/03-validation-cases.md`.

CC3 (Skoch/McKain, NASA GRC) is the case NASA's own HECC programme measured itself against.
It is meanline-friendly: constant 50° backsweep, work factor 0.60, PR ≈ 4, no exotic lean.
Crucially it has **both vaneless and vaned configurations**, so the impeller can be validated
*alone* before diffuser modelling is layered on.

HECC is a deliberately hard second target: work factor **0.81**, −29° TE lean,
spanwise-varying backsweep (32–42°), and its **own design CFD missed measured efficiency by
2.7 points.** A meanline code that "fails" on HECC may be failing for the reason the CFD did.

The pair is a controlled experiment. They share tip speed (492 m/s), corrected speed
(21,789 rpm) and exit radius (~215.5 mm), and differ mainly in **work factor (0.60 → 0.81)**
— so a correlation that holds on CC3 and breaks on HECC has been isolated by loading.

**Acceptance (design point):** PR within ±0.15, η_poly within ±2 points, ψ within ±0.03.

**Regression oracle:** `research/notes/hecc_oracle.py` — an independent meanline calc that
already reaches ψ = 0.751 / PR = 4.13 / η_poly = 83.1% with *un-tuned* losses. The new module
must at minimum match it, and with calibrated Oh-1997 losses should beat it.

---

## 5. Testing

- **Unit:** each slip model against its published σ values; each loss correlation against a
  worked example from its source paper; `Station.area` against exact frustum geometry;
  rothalpy conservation as an invariant (`I` constant across the impeller to machine precision).
- **Physics invariants (property tests):** at φ = 0 the module must reproduce the axial result;
  `Vm² = Vx² + Vr²`; entropy must never decrease across a component; σ ∈ (0, 1].
- **Golden:** CC3 impeller-only (vaneless), CC3 staged (vaned), HECC staged — against the
  published maps.
- **Guard against the original failure:** an explicit test asserting exit area ≈ 2πr₂b₂ within
  1%. That single assertion would have caught defect B on day one.

---

## 6. Risks

| Risk | Mitigation |
|---|---|
| Extracting Appendix C coordinates from the PDF is messy (11 blade sections × 2 blades) | Only the **flow-path hub/shroud tables (C.1, C.2)** are needed for meanline. Blade sections are a nice-to-have. Text layer confirmed clean. |
| CC3 coordinate report (McKain & Holbrook) is a **scanned PDF, no text layer** | Kulkarni Table 1 already gives every meanline input except inducer blade angle. Derive that from the velocity triangle, or take SRV2's published 26.5° as a cross-check. |
| Oh-1997 correlations under-perform at HECC's work factor 0.81 | Expected, and the reason for the CC3→HECC A/B design. Report it as a finding rather than tuning it away. |
| HECC Data Archive zip returns HTTP 403 anonymously | Not blocking — geometry and design point are in the NTRS PDFs. Email `herbert.harrison@nasa.gov` in parallel for the experimental CSVs. |
| Scope is large | Sliced vertically; every slice is a working end-to-end stage. Slice 5 already produces a validated meanline code. See `02-tdd-plan.md`. |
| **License contamination from reference code** | See §7. |

---

## 7. Prior art and licensing

Two open-source centrifugal meanline codes were found and read during research:

| Code | License | Use |
|---|---|---|
| **`radcomp`** | **MIT** | ✅ Safe to reference *and* to borrow from, with attribution. |
| **`CIMdes`** | **GPL-2.0** | ⚠️ **Read for understanding only. Do not copy code, structure, or verbatim expressions.** |

`turbodesign` is NASA-derived open source. Pulling GPL-2.0 code into it would force the whole
package to GPL and make the upstream contribution (Slice 12) impossible. **CIMdes is a
reference for the *physics*, which is not copyrightable — never a source of code.** Any
equation taken from it must be traced back to, and cited from, its primary literature source
(Oh 1997, Aungier 2000, Qiu 2011, etc.), which is where we are getting them anyway.
