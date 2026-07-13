# Defect H + Five Minor Defects — TDD Implementation Plan

**Date:** 2026-07-11
**Branch base:** `feat/nasa-hecc`
**Scope:** `turbodesign/` upstream (axial) core — NOT the new `turbodesign/centrifugal/` module.
**Status of this document:** every claim below was executed, not read. Verification transcripts are
reproduced inline. Two of the six claims as handed to me were **wrong or overstated** — see
§0 "Corrections to the premise" before reading anything else.

---

## 0. Corrections to the premise (read this first)

An inaccurate premise is worse than no plan. Three findings contradict the brief:

### 0.1 Minor 3's *mechanism* is right, its *consequence* is wrong

**Claim:** "`Outlet.transfer_quantities` does `self.__dict__ = upstream.__dict__.copy()`, wiping
`outlet_type`, so a SECOND `solve()` takes a different branch."

- **Wiping: CONFIRMED.** After one `solve()`, `outlet_type` is gone from the instance `__dict__`
  and silently falls back to the *class* attribute (`outlet.py:21`, `= OutletType.static_pressure`):

  ```
  outlet_type pre        : OutletType.total_pressure
  outlet_type post-solve1: OutletType.static_pressure  (in __dict__: False)
  ```

- **"Different branch": FALSE, as stated.** `CompressorSpool.solve()` (`compressor_spool.py:346`)
  branches only on `== OutletType.massflow_static_pressure`. Both `total_pressure` and the
  wiped-to `static_pressure` fall to the same `else` → `balance_pressure()`. And the
  `massflow_static_pressure` case *cannot* be wiped, because that path runs `_angle_match()`,
  which never calls `transfer_quantities` at all. I verified the branch does **not** flip:

  ```
  solve#1 branch: Using angle matching mode...
  solve#2 branch: Using angle matching mode...
  BRANCH FLIPPED: False
  ```

  (An earlier test of mine appeared to show `outlet_type` surviving. That was contaminated:
  `solve_balance_pressure()` restores `outlet_type` in a `finally` (`compressor_spool.py:363,373`).
  Calling `solve()` raw is what exposes the wipe. Noted so nobody re-runs the contaminated test
  and "disproves" the defect.)

- **The real consequence is worse and different.** Because `transfer_quantities` checks
  `self.outlet_type` at `outlet.py:83` *after* it has already destroyed it at `:82`, the check
  **always sees the class default `static_pressure`**. Therefore the `else:  # Compressor` branch at
  `outlet.py:85-86` that rebuilds `P0_fun` is **unreachable dead code**. A compressor outlet
  configured with `init_total()` never gets its `P0_fun` rebuilt — it gets a `P_fun` built from the
  upstream stator's static pressure instead. This is the same root pathology as Defect H
  (see §0.3), not a separate one.

### 0.2 `solve()` IS non-idempotent — but `transfer_quantities` is NOT the cause

The idempotence failure is real and severe (this is a **new finding**, larger than what was claimed):

```
[solve1] PR=1.301975  rotor.P0_ratio=1.3024
[solve2] PR=2.009426  rotor.P0_ratio=2.0143
[solve3] PR=2.028631  rotor.P0_ratio=2.0336
```

Calling `solve()` twice moves pressure ratio by **+54%**. The carrier is **not** the outlet and
**not** `row.power` (I reset `power` to zero between solves and the drift was unchanged —
`PR=2.009426` either way). The carrier is **`row.P0_ratio`**:

- `flow_math.py:132` — `row.P0_ratio = P0_ratio_actual`. `compute_power` overwrites the *design
  input* `P0_ratio` with the *achieved* ratio.
- `compressor_spool.py:330` / `compressor_math.py:217` then read `row.P0_ratio` back as the target
  for the next solve.

So the achieved output is fed back as the next run's input and compounds. `P0_ratio` is
simultaneously an input and an output of the same field. `flow_math.py:125-128` contains a
half-built guard (`P0_ratio_target`) that acknowledges this exact problem and does not close it.

**Consequence for the plan:** the idempotence test (Step 5) will fail *before any fix*, and fixing
`transfer_quantities` alone will **not** make it pass. It needs the `P0_ratio` write-back closed
too. I have scoped this honestly as its own step.

### 0.3 Defect H and minor 3 ARE the same root cause

Yes — same root cause, two symptoms. The root cause is:

> **The compressor's pressure field is driven by per-row `P0_ratio` inputs marched forward from the
> inlet. The outlet object is a passive sink that gets overwritten at the end of every iteration.
> Nothing in the solver ever forms a residual against a boundary condition.**

Defect H is that sink never influencing the solution. Minor 3 is that same sink being clobbered so
hard it loses its own type. Fixing H properly (a real residual) requires the Outlet to *retain its
BC across the solve* — which is exactly what minor 3 must deliver. **Minor 3 is a prerequisite of
Defect H, not an independent ticket.** They should land in that order.

### 0.4 Minor 4 is REAL but INERT in the live path (overstated in the brief)

The algebra is wrong exactly as claimed (§5.4 below). But every wrong value is a **dead store** —
overwritten with the correct relation before any consumer reads it:

```
after __initialize_fluid__: P=54146.8  (correct 73068.2)   T=240.794 (correct 262.447)
after full solve()        : P=73026.2                      T=262.276
```

`__initialize_velocity__` (`inlet.py:168-170`) and `inlet_calc` (`turbine_math.py:302-303`) both
recompute `T`, `P`, `rho` from `T0`, `P0`, `M` using the **correct** `(γ−1)/2` form and clobber the
bad values. So minor 4 is a latent landmine, **not** a current numerical error, and it is
**NOT behaviour-changing** for existing axial users. The brief's framing that minors 2/4 "may
genuinely move axial results" is **half right**: minor 2 does, minor 4 does not. Do not sell
minor 4 to NASA as a numbers-changing fix; sell it as removing a trap.

---

## 1. Verification summary

| # | Defect | Claimed site | Actual site | Verdict |
|---|---|---|---|---|
| H | Outlet BC inert | `compressor_spool.py:480` | **`compressor_spool.py:480`** ✔ | **CONFIRMED** — bit-identical PR |
| 1 | Oh recirc double-radians | `otac.py:669` | **`otac.py:669`** ✔ | **CONFIRMED** — loss ÷ 219,764 |
| 2 | DiffusionLoss ÷1e-6 | `diffusion.py:48-54` | **`diffusion.py:48,54`** ✔ | **CONFIRMED** — DF = 7.0e7 |
| 3 | `__dict__` wipe | `outlet.py:82` | **`outlet.py:82`** ✔ | **CONFIRMED**, consequence mis-stated (§0.1) |
| 4 | Isentropic factor of 2 | `inlet.py:120-121,128,133` | **`inlet.py:120,121,128,133`** ✔ | **CONFIRMED but INERT** (§0.4) |
| 5 | `from turtle import down, up` | `compressor_spool.py:3` | **`compressor_spool.py:3`** ✔ | **CONFIRMED**, `down`/`up` never used |

All cited line numbers are accurate; none had drifted.

### 1.1 Defect H — the transcript

Axial Mattingly Ex. 9.1 case, meanline, identical in every respect except the outlet BC:

```
outlet P0 = 1.3*P01 -> PR = 1.3019754226013789
outlet P0 = 1.8*P01 -> PR = 1.3019754226013789
BIT-IDENTICAL: True
```

A **38% change in the outlet boundary condition** produced zero change in the last bit of the
answer. The BC is inert. `compressor_spool.py:480-481` is the whole story:

```python
self.outlet.transfer_quantities(rows[-2])                              # outlet <- last row
self.outlet.P = self.outlet.get_static_pressure(self.outlet.percent_hub_shroud)
```

The outlet is *written to*, never *read from*. Meanwhile the pressure is set by
`compressor_math.py:218`, `row.P0 = upstream.P0 * P0_ratio_target` — marched from the inlet.
`Outlet.init_total()` stores `P0`/`P0_fun` (`outlet.py:69-71`) and **no code path in
`CompressorSpool` ever reads them.** (`grep` for `get_total_pressure` returns only its own
definition.)

### 1.2 Minor 1 — `otac.py:669`

Class is `ImpellerRecirculationOh` (`otac.py:628`), as claimed. Line 669:

```python
dh = 8e-5 * np.sinh(3.5 * (np.radians(_mean(row.alpha2)) ** 3)) * Df**2 * (_mean(row.U) ** 2)
```

Oh (1997) defines this with **α₂ in radians**. `bladerow.alpha2` is already radians (docs/PHYSICS-RULES.md,
and `compressor_spool.py:547-551` assigns it via `np.radians(...)`). At α₂ = 37.5° = 0.6545 rad:

```
dh current code (np.radians applied): 2.525744e-05 J/kg
dh correct (alpha2 already radians) : 5.5507      J/kg   ratio=219764x
```

The recirculation loss is **zeroed** — five orders of magnitude down. (Note: this is a *parasitic*
loss, `LossType.Enthalpy`, so per root-cause defect D it is currently unreachable from the
compressor solver anyway. Fixing D without fixing this would swap one silent zero for another.)

### 1.3 Minor 2 — `diffusion.py:48,54`

```python
U = 0.0                                                    # :48  (stator branch)
df = 1.0 - V2_mag / V1_mag + dVt / np.maximum(np.abs(U), 1e-6)   # :54
```

For a stator, `dVt / 1e-6` is a division by a floor, not a physical velocity:

```
df = 7.000e+07   (physical DF ~0.2-0.6)      Yp = [0.08]
```

`Yp` saturates at `yp_at_max` for **every stator, always**, regardless of actual diffusion — the
clip at `:59-60` hides the 1e7 blowup and returns a plausible-looking 0.08. This is exactly the
"fails silently, returns plausible numbers" signature from docs/PHYSICS-RULES.md. The correct cascade diffusion
factor for a stator (Lieblein) uses the pitch/solidity term, not U:

> DF = 1 − V₂/V₁ + |ΔVθ| / (2σV₁)

### 1.4 Minor 4 — the algebra, written out

The compressible isentropic stagnation relations are:

> **T₀/T = 1 + ((γ−1)/2)·M²**
> **P₀/P = (1 + ((γ−1)/2)·M²)^(γ/(γ−1))**

The `/2` is **inside** the Mach term, attached to `(γ−1)`. It comes from the energy equation:
h₀ = h + V²/2 → CpT₀ = CpT + V²/2 → T₀/T = 1 + V²/(2CpT). With Cp = γR/(γ−1) and V² = M²γRT:

> V²/(2CpT) = M²γRT / (2 · γR/(γ−1) · T) = **((γ−1)/2)·M²**   ∎

The factor of 2 belongs to the `V²/2` of the kinetic energy term. `inlet.py` drops it in four
places, all writing `(1 + (self.gamma-1) * self.M**2)` — i.e. **2× the correct Mach term**:

| Line | Code | Correct |
|---|---|---|
| `inlet.py:120` | `self.P = self.P0 * 1/(1 + (self.gamma-1) * self.M**2)**(self.gamma/(self.gamma-1))` | needs `(self.gamma-1)/2` |
| `inlet.py:121` | `self.T = self.T0 * 1/(1 + (self.gamma-1) * self.M**2)` | needs `(self.gamma-1)/2` |
| `inlet.py:128` | `self.T = self.T0 * 1/(1 + (self.gamma-1) * self.M**2)` | needs `(self.gamma-1)/2` |
| `inlet.py:133` | `self.P = self.P0 * 1/(1 + (self.gamma-1) * self.M**2)**(self.gamma/(self.gamma-1))` | needs `(self.gamma-1)/2` |

The *neighbouring* lines `117-118` and `130-131` use the **correct** `(self.gamma-1)/2` form — so
the file is internally inconsistent, which is itself the proof that 120/121/128/133 are typos and
not a convention.

Magnitude if it were live (γ=1.4):

| M | T/T₀ correct | T/T₀ buggy | P/P₀ correct | P/P₀ buggy |
|---|---|---|---|---|
| 0.2 | 0.992063 | 0.984252 | 0.972497 | 0.945958 |
| 0.7 | 0.910747 | 0.836120 | 0.720928 | **0.534492** (−26%) |

There is a **second, worse bug on the same lines** that the brief did not mention: line `121` (and
`128`) sits **outside** the `if self.static_defined:` block and executes unconditionally. In the
`static_defined=True` path the user supplies `T`, line `118` derives `T0` from it correctly, and
then line `121` **overwrites the user's `T`** from that `T0` using the wrong relation. In the
no-fluid branch it is worse still: line `128` corrupts `T` *before* line `131` uses `T` to compute
`T0` — so `T0` itself is corrupted. Any fix must move the `T` assignment into the `else` branch,
not merely patch the `/2`.

### 1.5 Minor 5 — `turtle`

```
turbodesign/compressor_spool.py:3:from turtle import down, up
turbodesign/turbine_spool.py:6:from turtle import down
```

Confirmed at `compressor_spool.py:3`. `grep -nE "\b(down|up)\b" turbodesign/compressor_spool.py`
returns **only line 3** — neither name is ever referenced. It is a pure IDE-autocomplete accident.
It is not harmless: `turtle` imports `tkinter`, which raises on headless machines with no Tk, and
it is a needless import cost on every `import turbodesign`. **Bonus find: `turbine_spool.py:6` has
the same import** — the brief only named one. Fix both.

---

## 2. Existing tests that must stay green

```
tests/unit/test_gas_model.py
tests/unit/test_geometry.py
tests/unit/test_slice1_impeller.py
tests/unit/test_slice2_slip.py
tests/unit/test_slice3_internal_loss.py
tests/unit/test_slice4_parasitic_loss.py
tests/unit/test_slice5_full_loss_set.py
tests/oracle/test_hecc_oracle.py
```

136 tests collected; all target the **new** `turbodesign/centrifugal/` module and its oracle.

> ⚠️ **There is not one single regression test covering the axial upstream core.** `tests/validation/`
> is an empty directory. `CompressorSpool`, `Inlet`, `Outlet`, `compressor_math` and `flow_math`
> have **zero** test coverage. The behaviour-changing fixes below therefore have **no safety net**
> and we must build one first. That is Step 0 and it is non-negotiable.

---

## 3. Behaviour-changing vs. safe — say this loudly in the PR

| Fix | Changes existing axial numbers? | Why |
|---|---|---|
| **Minor 5** (turtle) | **NO** | Unused import. |
| **Minor 1** (Oh radians) | **NO** | `LossType.Enthalpy` ⇒ unreachable from the compressor solver today (root-cause D). No axial user calls it. |
| **Minor 4** (isentropic) | **NO** | Dead store, overwritten before use (§0.4). Verified. |
| **Minor 3** (`__dict__` wipe) | **Low risk / possible** | Outlet stops impersonating the last blade row. Any user reading `spool.outlet.<anything>` expecting the stator's values gets a behaviour change. Nothing internal reads it. |
| **Minor 2** (DiffusionLoss) | 🔴 **YES — LOUDLY** | Every stator using `DiffusionLoss` is currently pinned at `Yp = yp_at_max` (0.08). A correct DF drops most stators **below** the `df_limit` threshold ⇒ `Yp → 0`. Stage pressure ratio and efficiency **will move** for any axial user of this loss model. |
| **Defect H** (BC residual) | 🔴 **YES — LOUDLY** | The BC currently does nothing. Making it do something changes the answer *by construction*. Any existing user who set an outlet BC inconsistent with their `P0_ratio` inputs has been silently getting the `P0_ratio` answer; they will now get a different one — or a non-convergence error. **This is the fix that needs the most careful justification.** |
| **§0.2** (`P0_ratio` feedback) | 🔴 **YES** | Second and subsequent `solve()` calls currently drift. Fixing it changes any workflow that solves more than once (e.g. `solve_massflow_for_pressure_ratio`, which calls `solve()` in a loop — **that optimiser is currently optimising against a drifting model**). |

The last row deserves emphasis: `solve_massflow_for_pressure_ratio` (`compressor_spool.py:414-424`)
calls `self.solve()` inside `minimize_scalar`'s objective. Every objective evaluation inherits the
previous one's corrupted `P0_ratio`. **That optimiser is not currently solving the problem it
claims to solve.**

---

## 4. Sequencing

Minor 5 → Minor 1 → Minor 4 → Minor 2 → Minor 3 → §0.2 `P0_ratio` → Defect H.

Rationale: strictly increasing risk. The three no-op fixes land first and prove the harness. The
two behaviour-changers land last, on top of a characterisation net built in Step 0. Defect H is
last because it **depends on** minor 3 (the Outlet must survive the solve) and on §0.2 (`P0_ratio`
must stop being an output) to be implementable at all.

---

## 5. The plan — one step, one commit

### Step 0 — Characterisation net (NO production code changes)

Locks in today's axial behaviour so the later steps can *prove* what they changed.

> ⚠ **Reconcile before implementing — found while cross-checking this document set.** `build_mattingly_9_1()`
> is not defined anywhere in this document; it is assumed to be a *new*, hand-built `num_streamlines=1`
> reconstruction, and its `1.3019754226013789` PR was (per this doc's own header) actually executed against
> some such helper. That is a **different** number from the one `00-baseline.md` §6 and
> `01-defect-A-and-D.md` Step A0 pin for "Mattingly 9.1" — `1.3360587343032544` — because *that* golden comes
> from running the **real** `examples/mattingly-axial-compressor/example9.1.py::main()` unmodified (verified
> by direct execution against pristine `main` during this review: `Massflow: 22.680 kg/s`, `PR: 1.336`,
> matching `00-baseline.md` exactly), and that script is **not** meanline/`num_streamlines=1` — its rotor/
> stator arrays have 3 elements (hub/mean/shroud). **Two different fixtures, both casually called "Mattingly
> 9.1", pin two different pressure ratios.** Before implementation: either (a) define `build_mattingly_9_1()`
> here explicitly as a deliberate meanline simplification with a name that says so
> (`build_mattingly_9_1_meanline()`), so it cannot be confused with the 3-streamline golden other documents
> pin from the real example script, or (b) drop it and reuse the same `main()`-returns-a-spool refactor from
> `01-defect-A-and-D.md` Step A0 so there is exactly one characterisation fixture per example, not two.

**(a) Test** — new file `tests/axial/test_axial_characterisation.py`

```python
def test_mattingly_9_1_pressure_ratio_characterisation():
    spool = build_mattingly_9_1()          # meanline, num_streamlines=1 -- see reconciliation note above
    spool.solve_balance_pressure()
    assert spool.overall_pressure_ratio() == pytest.approx(1.3019754226013789, rel=1e-9)
```

Plus `test_mattingly_9_1_rotor_exit_mach_characterisation`,
`test_mattingly_9_1_inlet_static_state_characterisation` (asserts `inlet.P`, `inlet.T` after a
full solve — this is what proves minor 4 is inert).

Mark them `@pytest.mark.characterisation` and put a header comment: *these assert CURRENT
behaviour, including known-wrong behaviour; steps that intentionally change them must update them
in the same commit and say why.*

**(b) Expected failure before:** none — this is the baseline. It must pass on the unmodified tree.
If it does not, stop: the case is not deterministic and nothing below is trustworthy.
**(c) Code change:** none.
**(d) Stays green:** all 136 existing tests.

---

### Step 1 — Minor 5: remove the `turtle` import

**(a) Test** — `tests/axial/test_no_stray_imports.py`

```python
def test_turbodesign_does_not_import_turtle():
    subprocess.run([sys.executable, "-c",
        "import sys; import turbodesign.compressor_spool, turbodesign.turbine_spool;"
        " assert 'turtle' not in sys.modules, 'turtle graphics is being imported'"],
        check=True)
```

**(b) Expected failure BEFORE:** `CalledProcessError` — `AssertionError: turtle graphics is being
imported`.
**(c) Code change:** delete `compressor_spool.py:3` (`from turtle import down, up`) and
`turbine_spool.py:6` (`from turtle import down`). Two deleted lines, nothing else.
**(d) Stays green:** everything. Zero behaviour change.

---

### Step 2 — Minor 1: `ImpellerRecirculationOh` double-radians

**(a) Test** — `tests/unit/test_slice4_parasitic_loss.py` (extend; it already owns parasitic loss)

```python
def test_oh_recirculation_treats_alpha2_as_radians():
    """Oh (1997): dh = 8e-5 * sinh(3.5*alpha2**3) * Df**2 * U2**2, alpha2 in RADIANS."""
    row, upstream = make_impeller_exit_rows(alpha2_rad=np.radians(37.5), U2=492.0)
    dh = ImpellerRecirculationOh(number_of_blades=15)(row, upstream)
    assert float(np.mean(dh)) > 1.0        # O(1-10) J/kg, not O(1e-5)
```

**(b) Expected failure BEFORE:** `assert 2.5257e-05 > 1.0` → **FAILED**. (Measured: `2.525744e-05`
vs. the correct `5.5507` — a factor of **219,764**.)
**(c) Code change:** `otac.py:669` — `np.radians(_mean(row.alpha2))` → `_mean(row.alpha2)`.
Add a comment citing Oh, Krain & Yoon (1997), Eq. 12, and stating "alpha2 is radians (docs/PHYSICS-RULES.md)".
**(d) Stays green:** all. The model is `LossType.Enthalpy` ⇒ unreachable from the compressor
solver, so no axial number moves. Also audit the sibling `ImpellerRecirculationAungier`
(`otac.py:590`) for the same pattern while you are in the file — but fix it in its own commit if
it is wrong.

---

### Step 3 — Minor 4: isentropic factor of 2 in `Inlet`

**(a) Test** — new `tests/axial/test_inlet_isentropic.py`

```python
@pytest.mark.parametrize("M", [0.2, 0.5, 0.7])
def test_initialize_fluid_matches_isentropic_relations(M):
    inlet = Inlet(hub_location=0); inlet.alpha2 = [0.0]
    inlet.init_total(P0=101325.0, T0=288.15, M=M)
    inlet.__initialize_fluid__(Solution("air.yaml"))
    g = float(np.mean(inlet.gamma))
    T0_T = 1 + (g - 1) / 2 * M**2                       # the /2 is the whole point
    assert float(np.mean(inlet.T)) == pytest.approx(288.15 / T0_T, rel=1e-9)
    assert float(np.mean(inlet.P))  == pytest.approx(101325.0 * T0_T ** (-g / (g - 1)), rel=1e-9)

def test_init_static_does_not_clobber_user_static_temperature():
    """inlet.py:121/:128 run OUTSIDE the static_defined branch and overwrite the user's T."""
    inlet = Inlet(hub_location=0); inlet.alpha2 = [0.0]
    inlet.init_static(P=90000.0, T=280.0, M=0.5)
    inlet.__initialize_fluid__(Solution("air.yaml"))
    assert float(np.mean(inlet.T)) == pytest.approx(280.0, rel=1e-9)   # user input, untouched
```

**(b) Expected failure BEFORE:**
- test 1 at M=0.7: `assert 240.794 == approx(262.447)` and `assert 54146.8 == approx(73068.2)` → **FAILED**.
- test 2: `assert 254.99 == approx(280.0)` → **FAILED** (the user's own static T is destroyed).

**(c) Code change:** `inlet.py`
- `:120` and `:133` → `(1 + (self.gamma-1)/2 * self.M**2)**(self.gamma/(self.gamma-1))`
- `:121` and `:128` → `(1 + (self.gamma-1)/2 * self.M**2)` **and move each into the `else:`
  branch** so it cannot overwrite a user-supplied static `T` (see §1.4). This is ~6 lines.

**(d) Stays green:** all, **including Step 0's characterisation tests** — this is the assertion that
minor 4 is inert. If `test_mattingly_9_1_pressure_ratio_characterisation` moves here, my §0.4
conclusion is wrong and the fix must be re-scoped as behaviour-changing. **Treat that as a
tripwire.**

---

### Step 4 — Minor 2: `DiffusionLoss` division by 1e-6 🔴 BEHAVIOUR-CHANGING

**(a) Test** — new `tests/axial/test_diffusion_loss.py`

```python
def test_stator_diffusion_factor_is_physical():
    row, up = make_stator_rows(V1=200., V2=150., Vt1=50., Vt2=120., solidity=1.5)
    df = DiffusionLoss().diffusion_factor(row, up)     # extract DF to its own method
    assert 0.0 <= float(np.mean(df)) <= 1.0            # DF is a bounded, dimensionless number

def test_stator_loss_is_not_pinned_to_maximum():
    """A lightly-loaded stator must not return yp_at_max."""
    loss = DiffusionLoss(yp_at_max=0.08)
    light = loss(*make_stator_rows(V1=200., V2=190., Vt1=50., Vt2=60., solidity=1.5))
    heavy = loss(*make_stator_rows(V1=200., V2=120., Vt1=50., Vt2=160., solidity=1.5))
    assert float(np.mean(light)) < float(np.mean(heavy))     # it must RESPOND
    assert float(np.mean(light)) < 0.08
```

**(b) Expected failure BEFORE:**
- test 1: `assert 7.0e+07 <= 1.0` → **FAILED** (measured DF = `7.000e+07`).
- test 2: `assert 0.08 < 0.08` → **FAILED**. Both `light` and `heavy` return exactly `0.08`; the
  loss is **totally insensitive to loading**. Per docs/PHYSICS-RULES.md: *"when a model is insensitive to a
  first-order physical input, that is a bug signature."*

**(c) Code change:** `diffusion.py:43-54`. Replace the `U = 0.0` stator branch with the Lieblein
cascade DF, `DF = 1 − V₂/V₁ + |ΔVθ| / (2·σ·V₁)`, using the row's solidity (`row.pitch_to_chord`
is already computed at `compressor_spool.py:236` — solidity = its reciprocal). Guard `σ ≤ 0` as an
**error, not a 1e-6 floor** (docs/PHYSICS-RULES.md: "a correlation outside its fitted range is an error").
Keep the rotor branch on `U` — for a rotor the existing form is the standard one. Cite
Lieblein (1959) NACA. ~12 lines.

**(d) Stays green:** all existing 136. **Step 0's characterisation tests use `FixedPressureLoss`,
so they stay green too** — good, that isolates the blast radius. But the PR must state: *any axial
user who attached `DiffusionLoss` to a stator has been running at a pinned 0.08 loss coefficient
and their pressure ratio and efficiency will change.* Add a characterisation test in Step 0 for a
`DiffusionLoss` stator specifically, and **update it in this commit** with the before/after numbers
in the commit message.

---

### Step 5 — Minor 3: stop `transfer_quantities` destroying the Outlet

**(a) Test** — new `tests/axial/test_outlet_identity.py`

```python
def test_outlet_type_survives_a_solve():
    spool, outlet = build_mattingly_9_1(outlet_P0_factor=1.3)   # init_total => total_pressure
    spool.solve()
    assert outlet.outlet_type == OutletType.total_pressure       # not silently reset

def test_outlet_keeps_its_boundary_condition_after_a_solve():
    spool, outlet = build_mattingly_9_1(outlet_P0_factor=1.3)
    P0_bc = float(np.mean(outlet.P0))
    spool.solve()
    assert float(np.mean(outlet.P0_bc)) == pytest.approx(P0_bc)  # BC preserved, not overwritten

def test_outlet_is_not_aliased_to_the_last_blade_row():
    spool, outlet = build_mattingly_9_1()
    spool.solve()
    assert outlet.P0 is not spool.rows[-1].P0                    # shallow-copy aliasing
```

**(b) Expected failure BEFORE:**
- test 1: `assert OutletType.static_pressure == OutletType.total_pressure` → **FAILED**
  (verified: `outlet_type post-solve1: OutletType.static_pressure, in __dict__: False`).
- test 3: `assert False` → **FAILED** (verified: `outlet.P0 IS rows[-2].P0 (aliased): True`).

**(c) Code change:** `outlet.py:76-87`. Delete `self.__dict__ = upstream.__dict__.copy()`. Replace
with an explicit, enumerated copy of the *flow-field* quantities only (`P`, `T`, `P0`, `T0`, `V`,
`Vm`, `Vt`, `Vx`, `rho`, `M`, `massflow`, `percent_hub_shroud`, …), and **never** copy identity
fields (`outlet_type`, `location`, `num_streamlines`, `row_type`, `loss_function`) or the BC
(`P0_fun`/`P_fun`). Use `np.copy` on arrays to kill the aliasing. Store the BC separately at
`init_total`/`init_static` time as `self.P0_bc` / `self.P_bc` so `transfer_quantities` cannot reach
it. Also fix the now-visible dead branch: the `if self.outlet_type == ...` at `:83` must be
evaluated against the *preserved* type. ~25 lines.

**(d) Stays green:** all 136 + Steps 0–4. Step 0's PR characterisation **must not move** — nothing
in the solver reads the outlet today, so preserving it correctly changes no number. If a Step 0
number moves here, something *does* read the outlet and I have missed it — **tripwire, stop and
investigate.**

---

### Step 6 — `P0_ratio` write-back (prerequisite for H; not in the original brief) 🔴 BEHAVIOUR-CHANGING

**(a) Test** — new `tests/axial/test_solve_idempotence.py` — **the killer test for idempotence:**

```python
def test_solve_twice_gives_the_same_answer():
    """solve() must be idempotent: it is a function of the inputs, not of how often it ran."""
    spool, _ = build_mattingly_9_1(outlet_P0_factor=1.3)
    spool.solve()
    pr_first = spool.overall_pressure_ratio()
    spool.solve()
    pr_second = spool.overall_pressure_ratio()
    assert pr_second == pytest.approx(pr_first, rel=1e-9)

def test_p0_ratio_input_is_not_overwritten_by_the_solver():
    spool, _ = build_mattingly_9_1()
    rotor = spool.rows[0]
    spool.solve()
    assert rotor.P0_ratio_target == pytest.approx(1.3)   # design input, immutable
```

**(b) Expected failure BEFORE:** `assert 2.009426 == approx(1.301975, rel=1e-9)` → **FAILED**.
(Measured: solve1 PR = 1.301975, solve2 PR = 2.009426, solve3 PR = 2.028631 — a **+54%** jump.)

**(c) Code change:**
- `flow_math.py:132` — stop writing `row.P0_ratio`. Keep `row.P0_ratio_actual`
  (already set at `:133`) as the read-only output. Delete `:125-128`'s half-guard.
- `compressor_math.py:217` — read `row.P0_ratio_target` only; raise if it is unset rather than
  falling back to the mutable `row.P0_ratio`.
- `compressor_spool.py:330` — `row.P0_ratio = downstream.P0_ratio` → assign to
  `row.P0_ratio_target` from `downstream.P0_ratio_target`.
~8 lines across 3 files, but it makes `P0_ratio` **an input only**.

**(d) Stays green:** Step 0's *first-solve* characterisation numbers must not move (the first solve
never read a stale value). Everything else green. **PR must state:** `solve_massflow_for_pressure_ratio`
(`compressor_spool.py:414-424`) calls `solve()` inside an optimiser loop and has therefore been
optimising against a drifting model; its results **will change, and will now be correct.**

---

### Step 7 — Defect H: make the outlet BC a real residual 🔴 BEHAVIOUR-CHANGING

> **Honest scoping: this is NOT a ~10-line fix. It is a solver-architecture change,
> ~120–200 lines plus tests.** Anyone who tells you otherwise has not read `balance_pressure`.

**Why it is big.** `balance_pressure` (`compressor_spool.py:426-501`) is a *marching* scheme, not a
*solver*. It walks rows 1..N−1 setting each `row.P0 = upstream.P0 * P0_ratio_target`
(`compressor_math.py:218`), and its only convergence loop is on massflow consistency
(`_massflow_std`), with a loose 5%-relative-change break at `:497`. There is **no residual vector
and no unknown to solve for.** The exit pressure is a *consequence* of the `P0_ratio` inputs.
Making the outlet BC bind means the exit pressure must become an *imposed* quantity and something
else must become the unknown. You cannot bolt a residual onto a marcher; you have to give the
marcher a free variable and wrap it in a root-find.

**(a) Test** — new `tests/axial/test_outlet_bc.py` — **the killer test, exactly as it exposed the
defect:**

```python
def test_different_outlet_pressure_gives_different_pressure_ratio():
    """THE regression test for Defect H.

    Two solves identical in every respect except the outlet total-pressure BC.
    They currently return a BIT-IDENTICAL pressure ratio (1.3019754226013789),
    which proves the boundary condition is inert.
    """
    lo, _ = build_mattingly_9_1(outlet_P0_factor=1.3)
    hi, _ = build_mattingly_9_1(outlet_P0_factor=1.8)
    lo.solve_balance_pressure()
    hi.solve_balance_pressure()
    pr_lo = lo.overall_pressure_ratio()
    pr_hi = hi.overall_pressure_ratio()

    assert pr_lo != pr_hi, (
        f"Outlet BC is inert: PR is bit-identical ({pr_lo!r}) for outlet P0 of "
        f"1.3*P01 and 1.8*P01. The boundary condition does nothing."
    )
    assert pr_hi > pr_lo                       # a higher back-pressure => a higher PR

def test_outlet_bc_is_actually_attained():
    spool, outlet = build_mattingly_9_1(outlet_P0_factor=1.45)
    spool.solve_balance_pressure()
    P0_exit = float(np.mean(spool.rows[-1].P0))
    assert P0_exit == pytest.approx(float(np.mean(outlet.P0_bc)), rel=1e-4)   # residual driven to 0
```

**(b) Expected failure BEFORE:**
`AssertionError: Outlet BC is inert: PR is bit-identical (1.3019754226013789) for outlet P0 of
1.3*P01 and 1.8*P01. The boundary condition does nothing.` — this is the exact, measured failure.

**(c) Code change — scoped honestly, in three sub-commits:**

- **7a (~40 lines).** Extract the marching body of `balance_pressure` into
  `_march_rows(P0_ratio_scale: float) -> float`, which applies `scale` to every rotor's
  `P0_ratio_target`, marches the rows exactly as today, and **returns the achieved exit `P0`**.
  With `scale = 1.0` it must reproduce today's answer bit-for-bit. *No behaviour change; Step 0
  characterisation stays green.* This is the commit that makes the fix possible.

- **7b (~60 lines).** Add `_solve_outlet_residual()`: when `outlet.outlet_type ==
  OutletType.total_pressure`, root-find `scale` on
  `residual(scale) = _march_rows(scale) − outlet.P0_bc` with `scipy.optimize.brentq`
  over a bracketed range, falling back to `minimize_scalar` on `residual**2` if the bracket does
  not straddle zero. **Raise, do not silently clamp,** if the BC is unattainable within the bracket
  — an unreachable back-pressure is a design error the user must see (docs/PHYSICS-RULES.md: guard and warn).
  Route `balance_pressure` through it.

- **7c (~30 lines).** Handle `OutletType.static_pressure` the same way (residual on exit static P),
  and leave `massflow_static_pressure` on the existing `_angle_match` path untouched.

**Dependencies:** 7 **requires** Step 5 (the Outlet must still hold its BC when the residual is
evaluated — today `transfer_quantities` has already overwritten it) and Step 6 (`P0_ratio` must be
a stable input, or the root-find's iterations will corrupt each other exactly as the double-solve
does). **Do not attempt Step 7 before Steps 5 and 6 are merged.**

**(d) Stays green:** all 136 centrifugal tests (untouched module). **Step 0's characterisation tests
WILL CHANGE and must be updated in commit 7b with the before/after numbers in the message.** That
is the point of the fix — but it means every existing NASA axial user who set an outlet BC gets a
different answer.

**PR justification to write for NASA (this is the fix that needs it most):**
> Previously, `Outlet.init_total(P0=...)` had **no effect whatsoever** on a compressor solve — the
> exit pressure was determined entirely by the per-row `P0_ratio` inputs. We demonstrated this by
> solving the same machine with outlet BCs of 450 kPa and 480 kPa and obtaining a bit-identical
> pressure ratio. Users who believed they were imposing a back-pressure were in fact imposing
> nothing; the outlet argument was decorative. This change makes the BC bind. **Existing decks that
> set an outlet BC inconsistent with their `P0_ratio` values will produce different numbers, or
> will now raise where they previously returned a silently wrong answer.** Decks that only ever set
> `P0_ratio` and passed a consistent outlet BC are unaffected.

---

## 6. Commit list

| # | Commit | Risk |
|---|---|---|
| 0 | `test(axial): characterisation net for the untested axial core` | none |
| 1 | `fix(imports): remove stray turtle-graphics import (compressor_spool, turbine_spool)` | none |
| 2 | `fix(loss): ImpellerRecirculationOh — alpha2 is already radians (Oh 1997 Eq.12)` | none |
| 3 | `fix(inlet): restore the factor of 2 in the isentropic relations` | none (dead store) |
| 4 | `fix(loss): DiffusionLoss — use Lieblein DF for stators, not division by 1e-6` | 🔴 behaviour |
| 5 | `fix(outlet): stop transfer_quantities from destroying the Outlet's identity and BC` | low |
| 6 | `fix(solver): P0_ratio is an input, not an output — solve() is now idempotent` | 🔴 behaviour |
| 7a | `refactor(solver): extract _march_rows; no behaviour change` | none |
| 7b | `fix(solver): enforce the outlet total-pressure BC as a real residual (Defect H)` | 🔴 behaviour |
| 7c | `fix(solver): enforce the outlet static-pressure BC as a residual` | 🔴 behaviour |

---

## 7. Open items

- **`ImpellerRecirculationAungier`** (`otac.py:590`) was not audited for the same double-radians
  pattern. Check it in Step 2.
- The exact arithmetic chain by which `P0_ratio` drift produces PR 1.302 → 2.009 was established
  **empirically** (drift observed at `flow_math.py:132` write / `compressor_math.py:217` read),
  not derived symbolically. The fix in Step 6 removes the feedback path regardless, and the
  idempotence test pins it.
- Minor 2's replacement DF needs a real solidity on the row. `row.pitch_to_chord` is only set when
  `num_blades` **and** `chord` are both present (`compressor_spool.py:233`). Decide the behaviour
  when they are absent — recommend **raise**, not a default.
