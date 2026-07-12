# The model as implemented — a complete physics map

**Phase 1 deliverable.** Read from the source (`turbodesign/centrifugal/{state,geometry,slip,
components,losses,diffusion,solver}.py`, ~3,300 lines) on 2026-07-11, branch `feat/nasa-hecc`.
Nothing here is fixed or proposed — this is a description of what the code *does*, written so
Phase 2's literature review has something to review *against*.

The last section (§7) is the one that matters most: **every place a quantity valid at one station
is used at another.** That is the bug class that has bitten this project five times.

---

## 1. Stations

| # | Name | Where | How located |
|---|---|---|---|
| 0 | stage inlet | — | `InletState(P0, T0)`; standard day, 101325 Pa / 288.15 K |
| 1 | impeller LE (inducer eye) | axial cut, φ ≈ 0 | `station_at_x(x_le)`, else `inducer_eye()` = argmin hub radius (**a modelling assumption**) |
| 2 | impeller TE | radial cut, φ ≈ π/2 | `station_at_radius(r_te)`, r₂ = 0.21581 m |
| 3 | vaned-diffuser vane LE | radial | r₃ = 0.23133 m (9.1074 in) |
| 4 | vaned-diffuser TE | radial | r₄ = 0.28459 m (11.2044 in) |
| 5 | EGV exit | radial | r_mean = 0.30622 m (12.056 in) |

Geometry is parameterised by **meridional arc length m**, never by x — `φ(m) = atan2(dr/dm, dx/dm)`,
which is well-conditioned through the 90° bend where `dr/dx` is singular. Every station's area is

```
A = 2·π·r_mean·b·(1 − blockage)          # one formula, any φ  (PHYSICS-RULES rule 4)
b = hypot(x_hub − x_shroud, r_hub − r_shroud)     # the passage width ALONG the cut
```

At station 2 hub and shroud share the *radius* and are separated in *x*, so b₂ is measured along x.
There is no "is this station axial" branch anywhere. `_Curve` drops zero-length segments so
`np.gradient(·, m)` cannot divide by zero and emit a silent NaN φ.

---

## 2. The gas

`Air` is a constant-property ideal gas with **two** independent constants, cp = 1005 and R = 287.
**γ is DERIVED**, `γ = cp/(cp − R) = 1.39972` — never an input. Supplying (cp, γ, R) independently
over-determines the gas and manufactures `ds = ln(T₂/T₁)·(cp − γR/(γ−1)) = +0.185 J/(kg·K)` across
an analytically **lossless** impeller. The isentropic exponent is written `n = cp/R` throughout,
which equals `γ/(γ−1)` to machine precision *by construction*.

Two T-dependent escapes exist and are used only at the reporting boundary:
- `cp_at(T)` — tabulated (Çengel & Boles Table A-2b), linear interpolation.
- `gamma_mean(T₀₁, T₀₂)` — γ from the mass-averaged cp over the actual compression. **This, and
  only this, feeds `stage_eta_poly_realgas`.** The internal solve is still frozen at cp = 1005
  (worth ~1.5 K on T₀₂ — open gap E).
- `viscosity(T)` — Sutherland's law. Feeds the Jansen and Daily & Nece Reynolds numbers.

---

## 3. Velocity triangles, station by station

### Station 1 — inducer eye, RMS streamline, no prewhirl

```
r₁,rms = sqrt( (r₁h² + r₁s²) / 2 )        # area-representative
U₁     = ω · r₁,rms
Vt₁    = 0                                 # no IGV anywhere in this model
```

Cx₁ from continuity, solved on the **subsonic branch only**, bracket `[ε, V*₁]`:

```
T₁   = T₀₁ − Cx₁²/(2cp)
P₁   = P₀₁·(T₁/T₀₁)ⁿ
ρ₁   = P₁/(R·T₁)
residual(Cx) = ρ₁·Cx·A₁ − ṁ                # A₁ = le_geom.area, blockage = 0 at the inlet
V*₁  = sqrt( γR·T₀₁ / (1 + (γ−1)/2) )      # Mm = 1
```

Then

```
Vm₁ = Cx₁;   Vx₁ = Vm₁·cos φ₁;   Vr₁ = Vm₁·sin φ₁      # NOT W·sin φ (defect E)
W₁   = hypot(Vm₁, U₁)
T0R₁ = T₁ + W₁²/(2cp)
P0R₁ = P₁·(T0R₁/T₁)ⁿ
I₁   = cp·T₁ + W₁²/2 − U₁²/2
```

### Station 2 — impeller TE, radial

The exit triangle, with slip as a **velocity deficit** (rule 7), β₂b < 0 for backsweep:

```
U₂  = ω·r₂
Vt₂ = σ·U₂ + Cm₂·tan(β₂b)                  # σ = 1 when no slip model configured
w   = U₂·Vt₂                                # EULER WORK, no inlet swirl
T₀₂,aero = T₀₁ + w/cp
W₂  = hypot(Cm₂, Vt₂ − U₂)
T₂  = T₀₂,aero − (Cm₂² + Vt₂²)/(2cp)
T0R₂ = T₂ + W₂²/(2cp)
```

**The fix this module exists for** (rule 2 — never `P0R₂ = P0R₁`, which is true only if U₁ = U₂):

```
P0R₂,is = P0R₁ · (T0R₂/T0R₁)ⁿ
P₂,is   = P0R₂,is · (T₂/T0R₂)ⁿ
ρ₂,is   = P₂,is/(R·T₂)
```

### The coupled continuity solve — this is the heart of the solver

`te_residual(Cm₂)` is **not** a lossless mass balance. Every trial Cm₂ re-evaluates every internal
loss and the density it implies (Denton 1993 §2, `T·ds ≈ dh_loss`):

```
ds_int = Σ Δh_internal(Cm₂, Vt₂, W₂, T₂, ρ₂,is) / T₂
P0R₂   = P0R₂,is · exp(−ds_int/R)
P₂     = P0R₂·(T₂/T0R₂)ⁿ
ρ₂     = P₂/(R·T₂)
residual = ρ₂·Cm₂·A₂ − ṁ
```

The feedback is real and signed: **internal loss ⇒ lower ρ₂ ⇒ higher Cm₂ (fixed ṁ) ⇒ (since
tan β₂b < 0) LOWER Vt₂ ⇒ lower Euler work.** ≈2 % on P₀₂, Cm₂ 86.9 → 88.8 m/s, T₀₂ down ~0.7 K at
the HECC design point. Internal loss never adds a work *term*: `work_actual == work_euler`
bit-for-bit when no parasitic model is configured. The T₀₂ shift is mediated **entirely** through
Vt₂'s dependence on the converged Cm₂.

The sonic bracket is closed-form. Without slip the linear-in-Cm₂ terms cancel exactly and
`V*₂ = _sonic_meridional_velocity(T₀₁ + U₂²/2cp, k = 1 + tan²β₂b)`. **Slip breaks that
cancellation** (σ < 1 decouples the offset from U₂), so T₂(Cm₂) picks up a genuine linear term and
`_sonic_root` solves the full quadratic `Cm² = γR·(C₀ + C₁·Cm − C₂·Cm²)`.

### Parasitic work — added last, to T₀₂ only

```
T₀₂ = T₀₂,aero + Σ Δh_parasitic / cp
P₀₂ = P₂ · (T₀₂,aero / T₂)ⁿ                # ← T₀₂,aero, NOT T₀₂
```

**P₀₂ is bit-for-bit independent of which parasitic models are configured.** That is rule 6
enforced in code, and it is *why* the parasitic probe could prove ψ and PR have different causes.

### Outputs

```
ψ         = cp·(T₀₂ − T₀₁)/U₂²                       # uses the PARASITIC-bumped T₀₂
PR        = P₀₂/P₀₁                                   # IMPELLER only
η_poly    = ((γ−1)/γ)·ln(PR)/ln(T₀₂/T₀₁)
η_is      = (w − Σ Δh_int) / (w + Σ Δh_par)          # Oh 1997 split; parasitic in the DENOMINATOR
stage_PR  = P₀,exit/P₀₁
stage_η_poly_realgas = ((γ̄−1)/γ̄)·ln(stage_PR)/ln(T₀₂/T₀₁),   γ̄ = gamma_mean(T₀₁, T₀₂)
```

---

## 4. Slip — `slip.py`

All four models take β₂b **from meridional** (negative = backswept) and are guarded: an **explicit**
`omega = 0` raises `PhysicsError`. A slip model can never reach a vaned diffuser.

| Model | σ | Status |
|---|---|---|
| **Wiesner (1967)** — **THE DEFAULT, and the only one used** | `σ_B = 1 − √cos β₂b / Z^0.7` | exponent 0.7 VERBATIM (Kovář et al. 2021 Eq. 9) |
| Wiesner limiting-radius branch | `ε_lim = exp(−8.16·cos β₂b/Z)`; cubic roll-off if `r₁/r₂ > ε_lim` | **8.16 and the exponent 3 are UNVERIFIED** — and **NEVER INVOKED**: `r1_over_r2` defaults to `None` (debt D2) |
| Stanitz (1952) | `σ = 1 − 0.63π/Z` | cited-only; **unused** |
| Busemann (1928) | delegates to Wiesner's basic form | **is not Busemann**; unused |
| **Qiu et al. (2011)** | `σ = 1 − Δσ_radial − Δσ_turn` | **IMPLEMENTED BUT UNUSED.** See below. |

Qiu, as implemented:

```
F = 1 − 2·sin(π/Z)·sin(π/Z + β₂b)·cos(β₂b)·sin(γ₂) − t₂/(s₂·cos β₂b)
Δσ_radial = F·π·cos(β₂b)·sin(γ₂)/Z
Δσ_turn   = F·φ₂·tan(β₂b)/4                    # ⚠ UNVERIFIED PROXY — debt D1
Δσ_passage = DROPPED ENTIRELY                   # needs d(ρb)/dm
```

Three documented stand-ins: γ₂ = 90°, t₂/s₂ = 0, and **`Δσ_turn`'s substitution of `tan(β₂b)` for
the real `s₂·(dβ/dm)₂/cos β₂b`.** That proxy is *not in Qiu 2011*. Qiu was selected as the default
*because* it responds to the operating point — and the proxy is precisely the term carrying that
response. The paper also **contradicts itself** on F: the body (Eq. 6) omits the leading 2, the
Appendix includes it. This code uses the 2 (debt D3).

**At the HECC design point: Z = Z_eff = 25.4, β₂b = −36° ⇒ σ_Wiesner = 0.9066.**

---

## 5. Impeller losses — `losses.py`

Ten models. **Seven internal** (destroy P₀, add no work) and **three parasitic** (add work, no
pressure). The split is a `ClassVar` with **no default** — `LossSet.evaluate` raises on any other
value, because guessing it wrong inverts the physics.

### 5.1 Two shared closures — each feeding multiple models

```
# _camberline_length(state)  — UNVERIFIED, code-only, NO primary citation (debt D4)
L_z = 2·r₂·(0.014 + 0.023·r₂/r₁h + 1.58·φ),        φ = Vm₁/U₁
L̃   = (π/4)·(2r₂ − (r₁h + r₁s) − b₂ + 2·L_z) / (cos β₁h + cos β₁s + cos β₂b)

# _diffusion_factor(state)  — Coppage/Galvas; Kovář et al. 2021 Eq. 26
D_f = 1 − W₂/W₁s + (0.75·w/U₂²) / [ (W₁s/W₂)·( (Z/π)·(1 − D₁s/D₂) + 2·D₁s/D₂ ) ]
```

`L̃` feeds **skin friction, mixing, and leakage**. `D_f` feeds **blade loading (internal, largest)
and Oh recirculation (parasitic, 91 % of the budget)**. Two closures, five models: a shared single
point of failure, one of them without a citation at all.

### 5.2 Internal

| Model | Equation | Coefficients | HECC DP |
|---|---|---|---|
| **Incidence (Conrad 1979)** | `Δh = f_inc·W*²/2`, `W* = W₁ξ·sin\|β_opt − β₁ξ\|`, `β_opt = atan[ (πD₁ξ/(πD₁ξ − Z_le·t₁))·tan β₁b ]` | f_inc = 0.6 VERBATIM | **61 J/kg** |
| **Blade loading (Coppage 1956)** | `Δh = 0.05·D_f²·U₂²` | 0.05 VERBATIM (Galvas) | **3784 J/kg** — largest internal |
| **Skin friction (Jansen 1967)** | `Δh = 2·Cf·(L̃/d_h)·W̄²`, `W̄ = (2W₂ + W₁s − W₁h)/4` | Cf = 0.004 VERBATIM (Galvas) | **2415 J/kg** |
| **Clearance (Jansen 1967)** | `Δh = 0.6·(ε/b₂)·\|Cu₂\|·sqrt[ (4π/(b₂·Z))·(r₁s²−r₁h²)/((r₂−r₁s)(1+ρ₂/ρ₁))·\|Cu₂\|·Cm₁ ]` | 0.6 VERBATIM (**4** independent confirmations) | **971 J/kg** |
| **Mixing (Aungier)** | `Δh = 0.5·(W_sep − W_out)²`, `W_sep = W₂·max(1, D_eq/2)`, `D_eq = W_max/W₂` | 0.5, D_eq = 2 VERBATIM | **2085 J/kg** |
| **Choke (Aungier)** | `Δh = W₁ξ²·(0.05x + x⁷)/2`, `x = 10·(1.1 − Cr·A_th/A*_th)` | 0.05, 10, 1.1, 7th power VERBATIM | **≈0 at design** (correctly — not choked) |
| **Entrance diffusion (Aungier)** | `Δh = max(0, 0.4·(W₁ξ − W_th)² − Δh_inc)` | 0.4 VERBATIM | **0.0 J/kg — IDENTICALLY ZERO. See §7.3.** |

Mixing deviates from Oh's literal Johnston & Dean choice, which needs a two-zone ζ/λ split this
single-zone code cannot supply. Documented, and the catalog's own guidance ("if you are
single-zone, prefer 7b").

The choke loss's **ratio is inverted** relative to the catalog's literal transcription (which fires
deep subsonic, giving Δh ≈ 5.5e7 J/kg at the HECC design point — an obvious blow-up contradicting
the source's own prose). No published *number* was changed. And it was missing its **square** —
dimensionally m/s, not J/kg — a bug that survived only because `A_th := A₁` made it structurally
zero.

### 5.3 Parasitic

| Model | Equation | HECC DP | Share |
|---|---|---|---|
| **Disc friction (Daily & Nece 1960)** | `Δh = 0.25·Kf·ρ̄·D₂²·U₂³/(4·ṁ)`, `Kf = 0.102·G^0.1/Re₂^0.2` | 1254 J/kg | 8.7 % |
| **Recirculation (Oh 1997)** | `Δh = 8e-5·sinh(3.5·α₂³)·D_f²·U₂²`, α₂ in **radians** | **13 183 J/kg** | **91.3 %** |
| **Leakage (Aungier)** | `Δh = ṁ_cl·U_cl/(2ṁ)`, `U_cl = 0.816·sqrt(2ΔP_cl/ρ₂)` | 1.9 J/kg | **0.01 % — inert (D6)** |

`G = 0.05` (back-face clearance ratio) is **UNVERIFIED for HECC** — no back-face cavity is modelled
— but the exponent is 0.1, so it moves ψ by 0.002 across Daily & Nece's *entire* tested range. A
weak knob, correctly reported.

**Oh recirculation is debt D7 and the model's largest single risk.** `sinh(3.5·α₂³)` at α₂ = 76.3°
is sinh(8.26) ≈ 1930 — deep in the exponential region, where a **1° error in α₂ swings the term by
~32 %**. And α₂ is *not a measurement*: it is a computed output of slip × backsweep × blockage ×
Cm₂. A `RuntimeWarning` tripwire fires above 70° (**UNVERIFIED engineering judgement — Oh states no
validity range; do not cite it as Oh's**).

---

## 6. The stationary flow path — `diffusion.py`

**U = 0 ⇒ T₀ is conserved across every component here.** A stationary row that changes T₀ has a bug;
there is no physics that permits it. Losses appear in P₀ only, via
`P₀,out = P₀,in·exp(−(Δh_total/T_out)/R)`.

`FlowState` deliberately carries **no** U, W, P0R, T0R or rothalpy — carrying them would invite the
frame confusion rule 2 warns about.

### VanelessSpace (r₂ → r₃), 50 explicit steps in r

```
d(r·Vt)/dr = −Cf·r·V·Vt/(b·Vm)              # wall friction torque
dP₀/dr     = −Cf·ρ·V³/(2·b·Vm)              # friction dissipation
```
with continuity closing Vm at each step and b tapering linearly across HECC's **pinch** (0.609 →
0.559 in). `Cf = 0.005` is **UNVERIFIED** against a primary tabulation. At Cf = 0 it reduces
*exactly* to `r·Vt = const, P₀ = const` — and a test asserts it.

### VanedDiffuser (r₃ → r₄) and ExitGuideVanes — cascades, never rotors

Deviation is **Carter's rule**, `δ = 0.26·θ/√σ` (m = 0.26 **UNVERIFIED at this precision** — Carter's
m is read from a chart). Exit flow angle = TE metal angle + δ. Three internal losses:

```
Δh_inc  = f_inc·(V·sin|α_in − β_LE|)²/2                    # f_inc = 0.6
Δh_fric = 2·Cf·(chord/d_h)·V̄²
Δh_load = 0.05·D_f²·V_in²                                   # ← THE DOMINANT TERM
D_f     = 1 − V_out/V_in + (Vt_in − Vt_out)/(2·σ·V_in)      # Lieblein, NACA RM E53D01 Eq. 5
```

The solve **iterates to a consistent state** (200 iterations, 0.5 under-relaxation): the loading
loss depends on the exit velocity, which depends on the exit density, which depends on the loss.
The loss is self-limiting — more loss ⇒ lower ρ ⇒ higher V_out ⇒ lower D_f.

> **⚠️ THE HECC VANED DIFFUSER RUNS AT D_f ≈ 1.14.** Lieblein's validity limit is 0.6 — well
> exceeded. **RETRACTED (slice S0, docs/centrifugal/17-tdd-plan.md): an earlier version of this**
> **line additionally claimed that above D_f = 1 "his own wake-thickness law contains
> `ln(1 − D_f)` and is UNDEFINED"** — that specific functional form could not be verified against
> the primary (NACA RM E53D01 is not held in `research/papers/`) and is now marked **UNVERIFIED**,
> not asserted. What stands regardless: Lieblein's own data, and every correlation descended from
> it, stop being fitted near D_f ~ 0.6 — well short of 1.14 — so there is no published loss law at
> this condition either way. The code warns loudly on the *converged* D_f and reports the number
> rather than silently extrapolating. **This is a Phase 2 candidate, and it sits directly on the
> live question: it is an INTERNAL loss, in the component between the impeller and the measured
> stage exit.**

The diffuser also carries the **choke** that sets the machine's capacity — `throat_area = 0.005983`
m² over **20** passages (the splitters do *not* block it; verified geometrically).

---

## 7. ⚠️ THE CROSS-STATION AUDIT — the bug class that has bitten us five times

*Rule: is this blade count / radius / area valid at the station where it is being used?*

### 7.1 `Z` (= Z_eff = 25.4, splitter-aware) — where it is used, and whether it is legal there

`ImpellerLossState.Z` is documented as an **exit/passage quantity**. `Z_le` (= 15, main blades) was
introduced after the fifth bug. Current usage:

| Site | Station | Verdict |
|---|---|---|
| `_diffusion_factor` — `(Z/π)·(1 − D₁s/D₂) + 2·D₁s/D₂` | **spans LE → TE** | ⚠️ **QUESTIONABLE — see below** |
| `ImpellerClearanceJansen` — `4π/(b₂·Z)` | exit | ✅ legal |
| `ImpellerMixingAungier` — `ΔW = 2πD₂Cu₂/(Z·L̃)` | exit | ✅ legal |
| `ImpellerSkinFrictionJansen` — `d_h`, both terms | passage average | ✅ legal (splitter genuinely present over most of the wetted length) |
| `ImpellerIncidenceConrad` — `β_opt` blockage | **INLET** | ✅ **now uses `Z_inlet` = 15** (this was bug #5) |
| **`WiesnerSlip`, via `Stage.solve`** | exit | ⚠️ **KNOB #6 — Wiesner was fitted on impellers with NO SPLITTERS** |

**The open question in `_diffusion_factor`.** The `(Z/π)·(1 − D₁s/D₂)` term is a blade-to-blade
loading gradient evaluated across the *whole* LE→TE passage — but over the first ~⅓ of that passage
(r₁ = 0.038 → r_split = 0.0675 m) **only the 15 main blades exist.** `Z_eff = 25.4` is a
length-weighted count built for *loss* correlations (wetted area, hydraulic diameter), and it is
being used inside a term whose D₁s/D₂ factor explicitly reaches back to the **inducer shroud**.
This is the same shape as bug #5 — a splitter-aware count reaching into a station where splitters
are absent — and it has **not** been probed. **D_f drives the largest internal loss AND 91 % of the
parasitic budget.** Phase 5 must test it.

### 7.2 `_camberline_length` (L̃) — an UNVERIFIED closure standing in for TWO different quantities

- `ImpellerSkinFrictionJansen` uses it as the **blade camberline length** — the quantity it is
  (nominally) a closure for.
- `ImpellerMixingAungier` uses it in `ΔW = 2πD₂Cu₂/(Z·L̃)` — same quantity.
- **`ImpellerLeakageAungier` uses it as `Lm`, the impeller MERIDIONAL length** — *a different
  geometric quantity*, explicitly flagged as a PROXY in the docstring.

So an unsourced closure (debt D4) is doing double duty as two distinct length scales. Leakage is
inert (1.9 J/kg), so this currently costs nothing — but **the meridional length is now actually
derivable**: `MeridionalPath` carries `_Curve.m`, the cumulative arc length. The proxy is no longer
necessary.

### 7.3 🔴 `ImpellerEntranceDiffusionAungier` IS IDENTICALLY ZERO — and it should not be

```python
W1xi = math.hypot(state.Vm1, state.U1)
Wth  = W1xi                       # ← throat == LE annulus stand-in
dh   = 0.4 * (W1xi - Wth)**2 - dh_inc      # ≡ 0.4 * 0 - dh_inc  ⇒ max(0, negative) = 0
```

`W_th := W₁ξ` makes the leading term **structurally zero at every operating point, forever.** The
docstring justifies this as "consistent with `ImpellerChokeAungier`'s SAME approximation (throat ==
LE annulus)" — **but that is no longer true.** `ImpellerChokeAungier` was given a real
`A_th = 0.020525 m²` (debt D5, closed), and it now uses it. **This class was left behind.** It
still fires the throat-less stand-in even though `state.A_th` is populated and sitting right there.

**This is a term that cannot fire, in a model that has been bitten five times by exactly that
pattern.** And it is not a bystander: Aungier's entrance-diffusion loss is an **INTERNAL** loss that
fires at **positive incidence** — precisely the condition on the surge side, and precisely the *kind*
of loss (internal, not parasitic) that the parasitic probe proved must be missing. The +5.1 % PR
excess demands a missing internal loss. **Here is an internal loss, in the impeller, returning zero
because of a stand-in that the model has already outgrown.**

Recovering W_th needs the throat velocity, which follows from `A_th` and continuity (Kosuge's
3-equation system in the general case). **The data to fire it now exists.** This is the single
strongest lead Phase 1 produced.

### 7.4 The mixing loss's `A₂` ignores the configured blockage

`ImpellerMixingAungier` hardcodes `A₂ = 2πr₂b₂` — the **geometric** area — because `ImpellerLossState`
does not carry `Impeller.blockage`. Exact today (blockage defaults to 0.0) but it silently decouples
the moment anyone sets an exit blockage. **Phase 2's "exit blockage, aerodynamic vs geometric"
candidate would land directly on this.**

### 7.5 ρ₂ means two different things

`ImpellerLossState.rho2` is the **trial isentropic** ρ₂ for internal losses (evaluated inside the
coupled solve, to avoid Jansen clearance becoming circular with its own output) and the **converged**
ρ₂ for parasitic losses (evaluated after). This is documented, deliberate, and correct — but it is a
field whose meaning depends on *when* it is read, which is the same hazard class. The gap is the
~2 % internal-loss pressure correction, immaterial inside a square root.

### 7.6 `Impeller.blockage = 0.0` — there is NO exit blockage in this model at all

Real impellers run at 0.9–0.95 effective exit area. This model uses **1.0**. The 0.05 default was
killed (its justification was circular — the cited target area already contained the 5 %). **A higher
exit blockage raises Cm₂, which — via `Vt₂ = σU₂ + Cm₂·tan β₂b`, β₂b < 0 — LOWERS Vt₂ and hence
LOWERS the Euler work.** That is the correct *direction* for the live question. It needs a primary
source, not a fudge. **Phase 2 candidate.**

---

## 8. Summary — what Phase 1 hands to Phase 2

The live question: **+5.1 % PR ⇒ a missing INTERNAL loss, or excess EULER WORK.** Phase 1 finds
five concrete places to look, ranked:

1. **🔴 `ImpellerEntranceDiffusionAungier` is structurally zero** (§7.3) — an internal impeller loss
   that cannot fire, whose stand-in is obsolete now that a real throat exists. *Missing internal loss.*
2. **Exit blockage is 0.0** (§7.6) — the model has none, and adding it lowers Euler work through
   the backsweep term. *Excess Euler work.* Needs a source.
3. **`Z_eff` inside `_diffusion_factor`** (§7.1) — a splitter-aware count in a term reaching back to
   the inducer shroud. Drives the largest internal loss *and* 91 % of the parasitic budget. *Untested.*
4. **The vaned diffuser at D_f ≈ 1.14** (§6) — beyond every published correlation (fitted range
   ends near D_f ~ 0.6); the specific "Lieblein is UNDEFINED there" claim is RETRACTED as
   UNVERIFIED (§6, slice S0). *Missing internal loss, downstream.*
5. **Qiu's `Δσ_turn` proxy** (§4, debt D1) — the term carrying the flow-dependence Qiu was chosen
   for is not Qiu's. The meridional derivative `dβ/dm` is now derivable from the blade coordinates.

Two of these (1, 3) are the *same failure mode this project has hit five times*: a quantity valid at
one station used at another, or a term that cannot fire.
