# TDD Execution Plan — `turbodesign.centrifugal`

**Date:** 2026-07-11
**Status:** Approved, ready to implement
**Reading order:** `00-root-cause-analysis.md` → `01-design.md` → **this** → `03-validation-matrix.md`

---

## How this plan is cut

**Vertical slices, not layers.** Each slice is a *thin, working, end-to-end centrifugal stage*
that computes a pressure ratio you can compare against something real. Each adds one piece of
physics and one **observable behavior change**.

This is a deliberate correction. An earlier draft of this plan was sliced *horizontally*
(Phase 1 = all geometry, Phase 2 = all thermodynamics, Phase 3 = all slip…). That is the classic
TDD anti-pattern: nothing is verifiable until four layers are stacked, so the tests end up
asserting the *shape* of things (`Station`'s fields, `SlipModel`'s signature) rather than
behavior. Shape-tests are exactly the kind that stay green while the physics is wrong — which is
the failure this whole project exists to fix.

**One test → one implementation → repeat.** Never write the next test before the current one is
green. Never write code the current test doesn't demand.

**Never refactor while red.**

---

## The public interface

Every test asserts through this. It is small on purpose: the solver, station model, ODE
integrators and loss internals can all be rewritten without touching a single test.

```python
from turbodesign.centrifugal import (
    Stage, MeridionalPath, Impeller, VanelessSpace, VanedDiffuser,
    InletState, QiuSlip, WiesnerSlip, OhLossSet, Air,
)

stage = Stage(
    path     = MeridionalPath.from_csv("data/cc3/hub.csv", "data/cc3/shroud.csv"),
    impeller = Impeller(n_blades=15, n_splitters=15, backsweep_deg=-50),
    diffuser = VanelessSpace(r_exit=0.2543),
    slip     = QiuSlip(),
    losses   = OhLossSet(),
    fluid    = Air(),
)

op = stage.solve(mdot=4.54, rpm=21789, inlet=InletState(P0=86_000, T0=288.15))

op.PR          # total-to-total pressure ratio
op.eta_poly    # polytropic efficiency
op.eta_is      # isentropic efficiency
op.psi         # work factor, Δh0 / U2²
op.stations    # per-station state, for the deeper assertions
```

Slices 1–4 pass `slip=None` / `losses=None` — the interface must support that from the start.

---

## Slice 0 — Ground truth (no production code)

Not a TDD cycle. Data extraction. Everything downstream is measured against these numbers, so
they are established once and never guessed.

- **0.1** HECC flow-path hub + shroud (Medic CR Appendix C, Tables C.1/C.2) → `data/hecc/`.
  **Use As-Manufactured Hot.**
- **0.2** HECC map (Medic Appendix A, tabulated) → `data/hecc/map.csv`, 70–105% Nc.
- **0.3** CC3 geometry (Kulkarni Table 1) + speedlines → `data/cc3/`. **Both vaneless and vaned.**
- **0.4** Eckardt Rotor O (0° backsweep) and Rotor A (30°) → `data/eckardt/`. Mark every input
  `UNVERIFIED` — secondary sources only.
- **0.5** SRV2 (GT2011-46505 Table 1) + digitized speedlines → `data/srv2/`.
- **0.6** `research/notes/hecc_oracle.py` → `tests/oracle/test_hecc_oracle.py`, frozen.
- **0.7** Fire the slow requests: HECC Data Archive (`herbert.harrison@nasa.gov`, currently
  HTTP 403) and the RadiVer license. Neither blocks.

⛔ **STOP-GATE.** If the extracted HECC TE coordinates do **not** show hub and shroud at the same
radius separated **in x** by ≈15.47 mm, halt. The entire b₂ diagnosis is wrong and this plan
needs rewriting.

---

## Slice 1 — Tracer bullet: a rothalpy-consistent isentropic impeller

> **The whole diagnosis, proved or refuted, in one test.**

**RED**
```python
def test_isentropic_impeller_recovers_rothalpy_consistent_pressure_rise():
    """An impeller with U1 != U2, no slip, no losses.

    The upstream library assumes P0R2,is = P0R1 (true only when U1 == U2) and
    returns PR ~1.90. Rothalpy-consistent physics gives ~5.35.
    """
    stage = Stage(path=hecc_path(), impeller=Impeller(n_blades=15, backsweep_deg=-37.5),
                  diffuser=None, slip=None, losses=None, fluid=Air())
    op = stage.solve(mdot=4.95, rpm=21789, inlet=InletState(P0=101325, T0=288.15))

    assert op.PR == approx(5.35, abs=0.15)      # NOT 1.90
    assert op.stations[2].P0R_is / op.stations[1].P0R == approx(2.873, abs=0.02)
```

**GREEN** — the minimum that makes it pass:
- `MeridionalPath` — hub/shroud splines parameterised by **meridional arc length `m`**.
  `phi(m)`, `kappa(m)` from `d/dm`. **Never `dr/dx`** (singular at a radial exit).
- `Station` — quasi-orthogonal cut. `area = 2πr·b·(1−blockage)`. **One formula, any φ.**
  No branch on "does this look axial".
- `ThermoState` — ideal gas, Cantera for T-dependent Cp.
- Rothalpy `I = h + W²/2 − U²/2`; `T0R2 = (I + U2²/2)/Cp`.
- **`P0R2_is = P0R1·(T0R2/T0R1)^(γ/(γ−1))`** ← the one line that recovers the 2.87×.
- Euler work; continuity solve for Cm₂.

**Also green in this slice** (they cost nothing and guard the original bugs):
```python
def test_exit_area_equals_2_pi_r_b():
    """The assertion that would have caught the original bug on day one."""
    assert hecc_path().station_at(IMPELLER_TE).area == approx(2*pi*0.21581*0.01547, rel=0.01)

def test_area_is_positive_for_decreasing_x_cut():
    """Hub->shroud cut with decreasing x is the NATURAL radial-exit ordering.
    flow_math.compute_streamline_areas returns a NEGATIVE area here."""
    assert radial_station(x_hub=0.2577, x_shroud=0.2423, r=0.21581).area > 0

def test_rothalpy_is_conserved_across_the_impeller():
    assert op.stations[2].rothalpy == approx(op.stations[1].rothalpy, rel=1e-12)

def test_meridional_velocity_decomposition():
    """Vm^2 == Vx^2 + Vr^2. Upstream uses Vr = W*sin(phi), which double-counts."""
    for s in op.stations:
        assert s.Vm**2 == approx(s.Vx**2 + s.Vr**2, rel=1e-12)

def test_reduces_to_axial_when_phi_zero_and_U1_equals_U2():
    """Guards against over-fitting to the radial case."""
    assert axial_stage().solve(...).PR == approx(closed_form_axial_PR, rel=1e-6)
```

**Proves:** defect A (2.87×), defect B (b₂=0), defect E (Vr), defect F (area sign/units).
Four of the five root causes, in one slice, before a single loss model exists.

---

## Slice 2 — Slip

**RED**
```python
def test_slip_reduces_work_factor():
    """No slip -> psi ~0.95 (blades perfectly guide the flow: physically impossible).
    With slip -> psi ~0.72."""
    no_slip = stage(slip=None).solve(...)
    with_slip = stage(slip=WiesnerSlip()).solve(...)
    assert no_slip.psi == approx(0.95, abs=0.02)
    assert with_slip.psi == approx(0.72, abs=0.03)

def test_wiesner_slip_factor_for_hecc():
    assert WiesnerSlip().sigma(beta2b=-37.5, Z=15) == approx(0.866, abs=0.005)
```

> ⚠️ **`-37.5` is unsourced** — the midpoint of NASA's *prose* 32–42° band, in no source. ψ is a
> one-parameter family in backsweep (**0.0066/deg**; NASA's band spans **Δψ = 0.069** vs a gate
> half-width of **0.030**). Blade metal angles are now **derived from NASA's Appendix C
> coordinates** (`data/hecc/blade_angles.csv`, span-averaged TE **32.95°**); see `06-fix-plan.md`
> § C2 SUPERSEDED. Keep −37.5 only as a *fixed numeric input to a σ unit test*, never as HECC's
> geometry.

**GREEN:** `SlipModel` protocol; Wiesner; slip as a **velocity deficit**
(`Vθ2 = σ·U2 + Cm2·tan β2b`), not an additive angle.

Then, one cycle each:
- **Qiu (2011)** — becomes the **default**. It is the only model that varies with *operating
  point*, which is required because we validate speedlines, not just design points. Reduces
  exactly to Stodola / Carter in their limits.
- **Splitter-aware effective blade count** — CC3 and HECC are both 15 main **+ 15 splitter**.
  Test: `Z_eff` for 15+15 ≠ `Z_eff` for 15.
- **Guard:** applying slip to a vaned diffuser **raises**. With ω = 0 the Coriolis term
  vanishes and the derivation collapses. Use Carter's rule there.
  ```python
  def test_slip_on_a_vaned_diffuser_raises():
      with pytest.raises(PhysicsError, match="Coriolis"):
          VanedDiffuser(..., slip=QiuSlip())
  ```
- Mark `UNVERIFIED`: Wiesner's limiting radius-ratio constants (8.16, exp 3); the factor-of-2
  discrepancy between body and appendix of Qiu's F-factor.

✅ **Validation (REVISED — Slice 0 found Eckardt is unrunnable: no inlet radii exist):**
1. **Unit-test each slip model against the published σ in its source paper.** No rig needed.
2. **In-situ check: HECC's MEASURED work factor ψ = 0.81.** ψ is a direct consequence of slip,
   so it validates slip in place, on a real machine, with data we actually have.

⛔ **STOP-GATE (Slice 2):** the published-σ unit tests must be green.

⚠️ **The ψ = 0.79–0.83 gate belongs to SLICE 4, not here.** Slip alone gives the *Euler* work,
which lands at **ψ ≈ 0.738**. NASA measures 0.81. The residual ~0.07 is **parasitic work** (disc
friction, recirculation) and does not exist until Slice 4. **Do not tune σ to close it** — that
buries the parasitic term inside the slip factor and makes the two inseparable forever.

⚠️ **`Z_eff` is the next `blockage`.** HECC and CC3 are both 15 main + 15 splitter, and Z_eff is
a free knob that can absorb anything:

| Z_eff | σ | ψ_euler | +parasitic ≈ |
|---|---|---|---|
| 15 (main only) | 0.866 | 0.738 | 0.79 |
| 22.5 (naive "half a splitter") | 0.899 | 0.771 | **0.81** ← would hit the measured value exactly |
| 30 (main+splitter) | 0.918 | 0.790 | 0.83 |

**Z_eff must come from a CITED model, never from whichever value makes ψ land.**

> **CORRECTION — this doc (and the Slice-2 test) called `Z_eff = 22.5` a "documented trap". It is
> not a trap the code ever fell into: 22.5 is never computed by anything.** The cited
> length-weighted model actually returns **25.31** (with the old meridional-length proxy) and
> **25.405** (with true meridional lengths integrated from NASA's Appendix C coordinates). 22.5 is
> the arithmetic of "15 + 15/2", not the output of any model. Treat the row above as an
> *illustration of the knob's range*, not as a value anything produced. Any text implying the code
> computes or once computed 22.5 is wrong.

**Proves:** defect C.

---

## Slice 3 — One internal loss

**RED**
```python
def test_internal_loss_destroys_pressure_without_changing_work():
    lossless = stage(losses=None).solve(...)
    lossy    = stage(losses=[ImpellerSkinFrictionJansen()]).solve(...)
    assert lossy.stations[2].P0 < lossless.stations[2].P0    # destroys pressure
    assert lossy.stations[2].T0 == approx(lossless.stations[2].T0)  # does NOT add work
```

**GREEN:** `LossModel` protocol with `kind: Literal["internal","parasitic"]` and
`delta_h() -> J/kg`. Adapt the existing OTAC classes — they already declare `LossType.Enthalpy`,
which is exactly the right currency; upstream simply never consumed it.

> **Two corrections to how defect D has been described:**
> **(a)** Of the **16** dead OTAC models, **4 are PARASITIC** (`ImpellerDiscFrictionDaily`,
> `ImpellerRecirculationOh`, `ImpellerRecirculationAungier`, `ImpellerLeakageAungier`). The
> `kind` field is therefore **load-bearing, not decoration** — wiring all 16 into a single `Yp`
> would violate rule 6 and is not a fix.
> **(b)** The claim "`turbine_math.py:73-74` already handles the Enthalpy branch, mirror it" is
> **FALSE**. Those lines are a docstring in a post-processing function that never calls the loss
> function; the real dispatch is `turbine_spool.py:626-645`, and its currency is an efficiency or
> a ΔT₀ in K — **not** Δh in J/kg (10³–10⁴). Mirroring it literally creates a **new** silent bug.

**Proves:** defect D. The `check_loss_wiring.py` hook already flags the 16 dead models.

---

## Slice 4 — One parasitic loss

**RED**
```python
def test_parasitic_loss_adds_work_without_adding_pressure():
    """The distinction upstream's single Yp CANNOT express -- and the reason its
    efficiency falls monotonically with speed instead of peaking."""
    base = stage(losses=None).solve(...)
    para = stage(losses=[ImpellerDiscFrictionDaily()]).solve(...)
    assert para.stations[2].T0 > base.stations[2].T0        # adds work
    assert para.stations[2].P0 == approx(base.stations[2].P0)  # adds NO pressure
    assert para.psi > base.psi
    assert para.eta_poly < base.eta_poly
```

**GREEN:** the internal/parasitic split in the efficiency:

> η = (Δh_Euler − Δh_int − Δh_stat) / (Δh_Euler + Δh_par)

Parasitic in the **denominator**, internal in the **numerator**.

**Now the HECC work factor closes:** slip (σ≈0.87) → ψ_euler ≈ 0.72, plus ~5% parasitic →
**ψ ≈ 0.79–0.81 = the NASA target.**

---

## Slice 5 — Full loss set (Oh 1997 + Aungier)

**RED** — HECC, not CC3. Slice 0 showed CC3 has no measured map and incomplete geometry;
HECC is the only rig with **full real coordinates AND measured performance**.
```python
@pytest.mark.validation
def test_hecc_hits_measured_design_point():
    """First contact with a real machine. Measured values, NOT design intent.
    Source: NASA/CR-2014-218114/REV1 Table A.4a. Station 1 -> Station 4 (full stage)."""
    op = hecc_stage().solve(mdot=4.9269, rpm=21789, inlet=InletState(P0=101325, T0=288.15))
    assert op.PR       == approx(4.685, abs=0.15)   # measured
    assert op.eta_poly == approx(0.855, abs=0.02)   # measured
    assert op.psi      == approx(0.81,  abs=0.03)   # measured
```
⚠️ Geometry is **Design-Intent Hot** (no As-Manufactured table exists). Record this caveat with
every HECC result — we are validating a measured map against design-intent geometry.

**GREEN:** assemble the **Oh–Yoon–Chung (1997)** set — incidence, blade loading, skin friction,
clearance, mixing, disc friction, recirculation, leakage — **plus Aungier's choke and
entrance-diffusion losses.** Oh's canonical set omits both, which "largely overestimates
efficiency near choke" (Kovář et al. 2021), and we sweep to choke in slice 10.

Fix the two OTAC bugs found in audit:
- `ImpellerRecirculationOh` double-applies `np.radians` (`otac.py:669`) → the loss is ~0.
- `DiffusionLoss` divides by `1e-6` for stators.

**Also green:** the sensitivity tests — the *bug signature* disappearing is the *fix signature*.
```python
def test_PR_responds_to_backsweep():
    """Upstream moved 0.001 across 3 degrees. That flatness WAS the bug."""
    assert abs(stage(backsweep=-35).solve(...).PR - stage(backsweep=-38).solve(...).PR) > 0.05

def test_PR_responds_to_loss_coefficients():
    """Upstream moved 0.000 across +-20% of diffuser loss."""
    assert abs(stage(losses=oh()).solve(...).PR - stage(losses=oh(x1.2)).solve(...).PR) > 0.02
```

⛔ **The psi MAGNITUDE gate lives here** (Slice 4 proved only the mechanism): with all three
parasitic terms — disc friction, recirculation, leakage — psi must reach **0.81 ± 0.03**.

⚠️ **The PR / efficiency gate CANNOT be here.** HECC's measured PR = 4.685 is a *stage* value
(Station 1 → EGV exit). At Slice 5 there is no diffuser and no EGV. And there is no measured
impeller-only HECC data to fall back on, because **HECC's vaneless config was never physically
tested**. So the real verdict moves to the end of Slice 7.

**Known weakness of this gate:** HECC has no vaneless config (never tested), so the impeller
cannot be validated *alone* — this is a full-stage number, and a pass could in principle be two
errors cancelling. Mitigate by checking the **intermediate stations** against the impeller-exit
surveys, not just the stage PR. CC3's vaneless config would have given a clean impeller-only
check; it is unavailable (plots only). This is a real limitation, recorded not hidden.

---

## Slice 6 — Vaneless space

**RED**
```python
@pytest.mark.validation
def test_cc3_vaneless_exit_swirl_matches_the_rake():
    """Station-level. Map endpoints can hide compensating errors; station data cannot."""
    op = cc3_vaneless().solve(...)
    assert op.station_at(r_over_r2=1.18).alpha == approx(measured_swirl_deg, abs=3.0)
```

**GREEN:** `VanelessSpace` as a real component — the **Agromayor et al. (2019, IJTPP)**
`A·dU/dm = S` ODE system (arbitrary EOS, wall friction, heat transfer). **Not** a stator with a
guessed exit angle: a vaneless space *has* no prescribed exit angle.

---

## Slice 7 — Vaned diffuser + EGV ⭐⛔ **THE REVIEW GATE**

**RED**
```python
@pytest.mark.validation
def test_cc3_vaned_hits_design_point(): ...
```
**GREEN:** `VanedDiffuser` (loss + deviation, throat blockage), `Deswirler`, `Volute`.

### ⛔ HARD STOP — REVIEW WITH USER

The first and only point at which the full question can be answered: **does the fixed physics
reproduce HECC's measured performance?**

| | Measured | Band | Rig uncertainty (`data/hecc/UNCERTAINTY.md`) |
|---|---|---|---|
| PR_tt | **4.685** | ±0.15 | ±0.0074 — **we validate 20× looser than the rig resolves** |
| η_poly | **85.5%** | ±2 pts | *not stated* — band is judgement |
| ψ | **0.81** | ±0.03 | *not stated* — band is judgement |

**All three simultaneously.** Matching one by breaking another is a compensating error, not a pass.

Because the rig resolves PR twenty times tighter than our band, **a PR miss is a real model miss,
not measurement noise.** There is nowhere to hide.

- **Pass** → diagnosis confirmed end-to-end. Slices 8–12 become extension, not discovery.
- **Fail** → try the *cited* alternatives first (Kovář et al. 2021 set No. 2137; Qiu vs Wiesner), all
  coefficients frozen at their published values. Then report. **Do not tune.**

⚠️ **Known weakness of this gate:** HECC has no vaneless config, so the impeller cannot be
validated *alone*. A pass could in principle be two errors cancelling. Mitigate by checking the
**intermediate stations**, not just the headline PR.

---

## Slice 8 — Real solver, real boundary condition

**RED**
```python
def test_back_pressure_actually_changes_the_answer():
    """Upstream: 450 kPa and 480 kPa gave BIT-IDENTICAL PR = 2.9869270806803803.
    The outlet BC was inert -- overwritten by transfer_quantities()."""
    assert stage().solve(..., p_back=450_000).PR != stage().solve(..., p_back=480_000).PR

def test_converges_from_a_poor_initial_guess(): ...
```
**GREEN:** global residual system (state `[Cm₁…Cmₙ]`, residuals = continuity per station + the
outlet BC), damped Newton. Converge on a **residual norm**, not upstream's "relative change of a
std-dev ≤ 5%" — which measures *stalling*, not convergence.

**Proves:** defect H.

---

## Slice 9 — Speedline

**RED**
```python
@pytest.mark.validation
def test_cc3_speedline_shape():
    line = cc3().speedline(rpm=21789, n=8)
    assert rms(line.PR - measured.PR) < 0.15
    assert all(dPR_dmdot_sign_is_correct(line))   # no false positive-slope region
```
**GREEN:** back-pressure sweep at fixed corrected speed.

---

## Slice 10 — Choke and surge

**RED**
```python
def test_choke_is_on_the_MERIDIONAL_mach_number():
    """The absolute Mach routinely exceeds 1 at a centrifugal impeller exit
    (M2 ~ 1.0-1.3, M_m ~ 0.3) WITHOUT choking. `if M > 1: choked` is a bug.
    From the Agromayor ODE: det(A) = rho^3 * v_m^2 * a^2 * (Ma_m^2 - 1)."""
    op = stage().solve(...)
    assert op.stations[2].M > 1.0        # absolute Mach supersonic
    assert not op.choked                 # but NOT choked
    assert op.stations[2].M_meridional < 1.0

@pytest.mark.validation
def test_cc3_choke_flow():
    assert cc3().choke_flow(rpm=21789) == approx(measured_choke, rel=0.03)
```
**GREEN:** choke on `Ma_m = 1` at the impeller/diffuser throat. Surge on the positive-slope
limit / diffuser-stall criterion. Also: **remove the M ≤ 1 cap** — a real inducer runs M_rel ≈ 1.0–1.2
(defect G).

---

## Slice 11 — Full map

**RED**
```python
@pytest.mark.validation
def test_efficiency_peaks_near_design_speed():
    """Upstream fell monotonically: 60.3% at 70% N -> 54.5% at 105% N.
    Their own sheet flagged it 'likely an artifact'. It was."""
    etas = {n: hecc().speedline(n).peak_eta for n in (70, 80, 90, 100, 105)}
    assert argmax(etas) in (90, 100)
```
**GREEN:** multi-speed map. HECC 70–105% Nc, CC3, SRV2 (100/80/60%).

✅ **SRV2** (T1.7) lands here — PR 6.2, transonic, exercises the shock/choke path.

---

## Slice 12 — Close out

- Full matrix run (`/validate`), **one frozen coefficient set**, → `VALIDATION_RESULTS.md`.
- Rewrite `my_scripts/nasa-hecc.py` on the new module. Retire every fudge factor: invented
  endwalls, back-fitted `hub_location`, 220-point densification, phantom axial stubs, the
  SIGALRM wrapper.
- **Upstream bug report to NASA**: defects A, E, F, G, H + the `LossType.Enthalpy` gap.
  The maintainer's unmerged `compressor-efficiency-fixes` branch already says *"dominated by the
  frame change for centrifugal compressors"* — defect A is the missing piece of work they started.

---

## The rule that governs every validation slice

> **One coefficient set. All machines. No per-machine retuning.**

A code with ~10 loss correlations plus a slip model can hit **any single design point** by tuning.
That is precisely the trap the previous effort fell into — tuning loss coefficients toward
PR = 4.68 while a 2.87× discarded pressure term sat untouched. Any coefficient deviating from its
published value goes in `data/coefficients.md` with a justification and the cases it was
validated against.

**Failures are reported, not tuned away.** HECC's work factor (0.81) is outside the range the
published correlations were fitted to, and its own design CFD missed measured efficiency by
2.7 points. **CC3 can only FAIL or be INCONCLUSIVE, never PASS** — its uncertainty band is SCALED
from HECC, and `docs/paper/01-uncertainty.md` rule 2 forbids a SCALED band from ever buying a pass,
only from judging whether a miss is significant. **A CC3 miss smaller than HECC's is still a
physics-regime finding, not a bug to coefficient-fit.**

---

## Definition of done

| | |
|---|---|
| Slices | 12 |
| Test cycles | ~35, each one test → one implementation |
| Machines validated | 5 (CC3, HECC, Eckardt O, Eckardt A, SRV2) |
| Configs | 6 (CC3 & HECC each vaneless + vaned) |
| Operating points | ≈40 |
| Coefficient sets | **1**, frozen |
| Root causes closed | A, B, C, D, E, F, G, H |
| Upstream library | **untouched** — zero regression risk to the axial turbine cases |
