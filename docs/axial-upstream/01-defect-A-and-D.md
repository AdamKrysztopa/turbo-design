# TDD Plan — Defect A (ideal P0R) and Defect D (Enthalpy loss currency)

**Date:** 2026-07-11
**Scope:** the upstream axial core, `turbodesign/compressor_math.py`. Not `turbodesign/centrifugal/`.
**Status:** plan only. No code written.

---

## 0. Verification pass — what the brief got right, and what it got wrong

Every cited file and line was opened. Verdict per claim:

| Claim | Verdict |
|---|---|
| A: `P0R2,ideal = P0R1` at `compressor_math.py:246` | ✅ **Confirmed, exact line.** |
| A: same bug at `compressor_math.py:363` | ✅ **Confirmed, exact line.** |
| A: correct form is `P0R1·(T0R2/T0R1)^(γ/(γ−1))` | ✅ Confirmed. `T0R2` is *already* computed correctly by rothalpy at `:249` and `:362`. Only the pressure closure is axial-only. |
| A: "discards a ~2.79× term" | ✅ For HECC. **But see §2.3 — it is *not* identically 1.0 in an axial machine either.** |
| D: solver dispatch at `compressor_math.py:200-213` drops Enthalpy to `Yp = 0` | ✅ **Confirmed, exact lines.** Also present, unmentioned, in `stator_calc` at **`:47-60`**. |
| D: "16 OTAC models declare `LossType.Enthalpy`" | ✅ **16 is correct.** `00-root-cause-analysis.md` §D says **14**. It is wrong; the brief is right. That doc needs a one-word fix. |
| D: "`turbine_math.py:73-74` already does this — mirror it" | ❌ **FALSE. This is the plan's most important correction.** See §3.1. |

### Three findings that contradict the brief

**F1 — `turbine_math.py:73-74` is not a template for anything.**
Line 73 is `elif loss_type == LossType.Enthalpy:` and line 74 is a docstring string literal, inside
`compute_quantities()` — a *post-processing* function. It never calls `row.loss_function`. It reads
`row.eta_total` and `row.T0R` and assumes **some outer loop already converged `Yp`**. Mirroring it
would produce a branch that consumes a value nobody ever wrote.

The real Enthalpy→`Yp` dispatch is in **`turbine_spool.py:626-645`** and **`turbine_spool.py:1178-1194`**.
Its shape: set `Yp = 0` → run `rotor_calc` → call the loss function to get a *target* → `minimize_scalar`
over `Yp` until the solved row hits that target. That shape **already exists inside
`compressor_math.py` itself** — the Polytropic branch at `:333-342` and the Entropy branch at
`:343-352`. The fix reuses the local idiom; the turbine is not the reference.

**F2 — the turbine and the compressor Enthalpy losses are in different currencies. Mirroring the
turbine literally would be a new silent bug.**
`turbine_spool.py:632` does `eta_total = float(row.loss_function(row, upstream))` — the turbine's
Enthalpy losses return an **efficiency** (`loss/turbine/fixedefficiency.py:29` returns `self.efficiency`,
`0.89`-ish) or a **T0 drop in K** (`turbine_spool.py:1183`). Every OTAC compressor loss returns a
**specific enthalpy loss Δh in J/kg** (`otac.py:737` — `dh = Cf * (Wbar**2) / 2`, order 10³–10⁴). Feeding 15 000 J/kg into
code that expects an efficiency of 0.89 is garbage in silence — precisely the class of failure Defect D
*is*. **The compressor Enthalpy branch must define its own currency: Δh [J/kg].**

**F3 — 4 of the 16 models are PARASITIC, and a naive Enthalpy→`Yp` branch mis-classifies them,
violating docs/PHYSICS-RULES.md rule 6.**
`ImpellerDiscFrictionDaily` (`otac.py:317`), `ImpellerRecirculationAungier` (`:590`),
`ImpellerRecirculationOh` (`:628`), `ImpellerLeakageAungier` (`:454`) are parasitic: they **add shaft
work** (raise T02) and **do not destroy P0**. Converting them to a pressure-loss `Yp` puts them in the
numerator instead of the denominator of η. `ImpellerVarious` (`:742`) sums all eight of its submodels —
three of them parasitic — into one number. A branch that wires *all* Enthalpy models to `Yp` would make
`ImpellerVarious` *look* fixed while quietly reproducing the exact "unreproducible efficiency rollover"
docs/PHYSICS-RULES.md rule 6 warns about. **This plan therefore wires only the internal losses and hard-*errors* on
the parasitic ones (§3.4, step D5) rather than silently mis-modelling them.**

### Finding 0 — THERE IS NO AXIAL TEST SUITE. The regression net does not exist.

`tests/` contains: `conftest.py`, `oracle/test_hecc_oracle.py`, `unit/test_gas_model.py`,
`unit/test_geometry.py`, `unit/test_slice{1..5}_*.py`. **Every single one imports
`turbodesign.centrifugal`.** Nothing anywhere in `tests/` imports `compressor_math`, `compressor_spool`,
`turbine_math`, or `turbine_spool`.

`grep -rn "compressor_math\|rotor_calc" tests/` → the only hits are *prose in docstrings*.

So the brief's instruction "name the specific test files that must stay green" has an uncomfortable
answer: **none of them exercise the code being changed.** They will stay green because they cannot
possibly go red. That is not a safety net.

The only executable axial regression surface in the repo is:
- `examples/mattingly-axial-compressor/example9.1.py` — 1 streamline, `FixedPressureLoss(0)`, constant
  mean radius. **The clean isentropic axial baseline.**
- `examples/mattingly-axial-compressor/example9.2.py` — **3 streamlines**, `FixedPressureLoss(φ>0)`,
  contracting annulus. **The case that will actually move — see §2.3.**

**Step 0 is therefore not optional: it builds the net before either fix touches the code.**

---

## 1. Test file layout

New files (all under the existing `testpaths = ["tests"]` in `pyproject.toml`):

- `tests/unit/test_axial_baseline.py` — characterization; pins the axial compressor path.
- `tests/unit/test_relative_frame.py` — Defect A.
- `tests/unit/test_loss_currency.py` — Defect D.

---

## 2. Defect A — ideal exit relative total pressure

### 2.1 The defect, confirmed

`turbodesign/compressor_math.py:246` (inside `rotor_calc.calculate_vm_func`):

```python
P0R_local = upstream.P0R - row.Yp * (upstream.P0R - upstream.P)
```

and the twin at **`:363`** (the `calculate_vm=False` / post-radeq path):

```python
row.P0R = upstream.P0R - row.Yp * (upstream.P0R - upstream.P)
```

Set `Yp = 0`: both give `P0R2 = P0R1`. That is the definition of "the isentropic exit relative total
pressure equals the inlet one" — true **iff U1 = U2**.

### 2.2 The correct form

Rothalpy `I = Cp·T0R − U²/2` is conserved. The code already uses it (`:229`, `:249`, `:362`), so `T0R2`
is right. Isentropically in the rotating frame:

> `P0R2,is / P0R1 = (T0R2 / T0R1)^(γ/(γ−1))`,  with  `T0R2/T0R1 = 1 + (U2²−U1²)/(2·Cp·T0R1)`

Minimal fix: the *ideal* base is scaled; the loss term is untouched.

```python
tau_R = T0R_local / upstream.T0R
P0R_is = upstream.P0R * tau_R ** (row.gamma / (row.gamma - 1))
P0R_local = P0R_is - row.Yp * (upstream.P0R - upstream.P)
```

### 2.3 REGRESSION ARGUMENT — and where the standard thesis BREAKS ⚠️

The thesis handed to me: *"this term vanishes identically at U1 == U2 and φ == 0, so axial stays green."*

**Half of that is right and half of it is dangerously wrong.**

*The algebra, honestly:*

```
U1 = ω·r1 ,  U2 = ω·r2          (row.omega is the same object for both stations)
T0R2/T0R1 = 1 + ω²(r2² − r1²)/(2·Cp·T0R1)
r2 == r1  ⟹  ratio = 1  ⟹  1^(γ/(γ−1)) = 1  ⟹  P0R_is = P0R1   (today's line, exactly)
```

The vanishing condition is **`r2 == r1` per streamline**. It is **NOT** `φ == 0`. **φ does not appear
anywhere in the expression.** A machine can be perfectly axial (φ = 0 everywhere) and still have
`r2 ≠ r1` on every streamline — because a real axial compressor **contracts its annulus**.

That is exactly what `example9.2.py` does. Measured on its own geometry (ω = 1000 rad/s, areas
207.2 → 179.1 in², T0R1 ≈ 288 K, γ = 1.4):

| streamline | r1 (m) | r2 (m) | U1 | U2 | T0R2/T0R1 | **P0R2,is/P0R1** |
|---|---|---|---|---|---|---|
| hub    | 0.2699 | 0.2746 | 269.9 | 274.6 | 1.00445 | **1.0157  (+1.57 %)** |
| mean   | 0.3048 | 0.3048 | 304.8 | 304.8 | 1.00000 | **1.0000  ( 0.00 %)** |
| shroud | 0.3397 | 0.3350 | 339.7 | 335.0 | 0.99448 | **0.9808  (−1.92 %)** |

**LOUD FINDING:** the Defect-A fix changes the axial answer by **up to ±1.9 % in P0R on the off-mean
streamlines of the repo's own multi-streamline axial example.** The claim "every existing axial result
is bit-identical" is FALSE for any `num_streamlines > 1` case with a contracting annulus — i.e. for
essentially every real axial compressor.

It vanishes exactly only for `num_streamlines == 1` at a constant mean radius (`example9.1.py`).

*Why this is a correction and not a regression:* today `T0R2` is radius-aware (`:249`) while `P0R2` is
not. The two are **mutually inconsistent** off the mean line — the code is already wrong there, just
less spectacularly than in a centrifugal. The fix makes them consistent. But it **must be landed as a
declared behaviour change with a re-baselined golden value, never as a silent no-op.** Anyone who tells
you the axial numbers cannot move has not looked at `rhub_arr` in `example9.1.py:44`.

### 2.4 Steps (one commit each)

---

**Step A0 — characterization net (prerequisite; blocks A1 and D1)**

(a) `tests/unit/test_axial_baseline.py::test_mattingly_9_1_meanline_is_pinned`
Import and run `examples/mattingly-axial-compressor/example9.1.py`'s `main()` (refactor it to *return*
the spool rather than only printing — that refactor is part of this commit). Assert the current values
of rotor exit `P0`, `T0`, `M`, and stage `P0_ratio` to `rel=1e-9`, with a comment stating these are
**observed-today** values, not physics truth.
Add `test_mattingly_9_2_three_streamline_is_pinned` doing the same for `example9.2.py`, pinning the
**per-streamline** `P0R` array (hub / mean / shroud), not just the mean.

(b) Expected failure before: `ImportError` / `AttributeError: module has no attribute 'main'` returning
a spool — the example currently only prints.

(c) Minimal change: `examples/mattingly-axial-compressor/example9.{1,2}.py` — have `main()` return the
`CompressorSpool`. No physics touched.

(d) Green afterwards: the whole of `tests/` (`uv run pytest`). Nothing else exists to break.

---

**Step A1 — RED: the isentropic relative-frame identity**

(a) `tests/unit/test_relative_frame.py::test_ideal_P0R_scales_with_rothalpy_when_U_changes`
Build a two-station `BladeRow` pair by hand: same `omega`, `r1 = 0.10 m`, `r2 = 0.30 m` (so U2 ≫ U1),
`Yp = 0` (**lossless — this is the whole point: with zero loss the answer is pure thermodynamics and
there is nothing to argue about**). Call `rotor_calc(row, upstream)`. Assert:

```python
tau_R = row.T0R / upstream.T0R
expected = upstream.P0R * tau_R ** (row.gamma / (row.gamma - 1))
assert row.P0R == pytest.approx(expected, rel=1e-6)
```

(b) Expected failure before the fix:
`assert 101325.0 == approx(291000.0 ± 0.3)` — i.e. `row.P0R` comes back as *exactly* `upstream.P0R`
while the rothalpy-consistent value is ~2.9× larger. The ratio in the failure message **is** the
discarded factor.

(c) Minimal code change: `compressor_math.py:246` → the three lines of §2.2.

(d) Still green: `tests/unit/test_axial_baseline.py::test_mattingly_9_1_*` (mean radius constant →
`tau_R = 1` → change is a no-op). **`test_mattingly_9_2_*` WILL GO RED** — that is expected and is the
subject of Step A3. Do not touch it in this commit; A1 lands red on 9.2 and A3 resolves it.

*(If you prefer never to land a red commit: fold A1 and A3 into one commit. They are separated here to
make the behaviour change visible in history, which is worth more than a clean bisect.)*

---

**Step A2 — the axial no-op guard (the regression argument, made executable)**

(a) `tests/unit/test_relative_frame.py::test_ideal_P0R_is_unchanged_when_radius_is_constant`
Same fixture but `r1 == r2 == 0.30`. Assert `row.P0R == pytest.approx(upstream.P0R, rel=1e-9)` with
`Yp = 0`.
Use `rel=1e-9`, **not** exact equality: `T0R_local` is divided by `row.Cp` (`:249`) while `upstream.T0R`
came from `upstream.Cp` (`:226`), so if the gas model gives the two rows slightly different `Cp` the
ratio is 1 ± ε, not 1.0 bit-for-bit.

(b) Expected failure before the fix: **none — this test passes before AND after.** It is a *pin on the
regression argument itself*. It is written second so that A1's red proves it is not vacuous.

(c) No code change.

(d) Green: everything except the known-red `9.2` pin.

---

**Step A3 — re-baseline the multi-streamline axial example, with the delta stated**

(a) Update `test_mattingly_9_2_three_streamline_is_pinned` to the new values. In the same commit, add
`tests/unit/test_relative_frame.py::test_contracting_annulus_shifts_offmean_P0R_by_known_amount`
asserting the hub streamline's `P0R` moved by `+1.57 %` and the shroud's by `−1.92 %` (rel=2e-3) versus
the old pinned array — the numbers from the table in §2.3, so the *size* of the behaviour change is
itself under test and cannot drift unnoticed.

(b) Expected failure before: the old pin fails with a ~1.6 % mismatch on the hub streamline.

(c) Code change: **none.** Test data only. The commit message is the deliverable: it records that the
axial multi-streamline answer changed, by how much, and why (T0R was already radius-aware; P0R now is
too).

(d) Green: all of `tests/`.

---

**Step A4 — the `calculate_vm=False` twin at `:363`**

(a) `tests/unit/test_relative_frame.py::test_ideal_P0R_correct_on_radeq_path`
Same as A1 but call `rotor_calc(row, upstream, calculate_vm=False)` (the path `compressor_spool.py:457`
takes after `radeq`), with `row.Vm` pre-set. Assert the same rothalpy-consistent identity.

(b) Expected failure before: identical to A1 — `row.P0R` equals `upstream.P0R` exactly.

(c) Minimal change: `compressor_math.py:363`, same substitution as §2.2 using `row.T0R` (already set at
`:362`) instead of `T0R_local`.

(d) Green: all of `tests/`, including the A3-rebaselined 9.2 pin (which runs the 3-streamline path and
therefore *does* traverse `:363`).

> **Note, out of scope but record it:** `turbine_math.py:232` carries the *same* axial-only closure
> (`row.P0R = upstream.P0R - row.Yp*(upstream.P0R - row.P)`). The turbine side is not in this plan's
> scope and has zero test coverage; do not touch it here. File it.

---

## 3. Defect D — the Enthalpy loss currency

### 3.1 The defect, confirmed

`turbodesign/compressor_math.py:200-213`, verbatim:

```python
if loss_type == LossType.Pressure and callable(loss_fn):
    row.Yp = loss_fn(row, upstream)
else:
    row.Yp[:] = 0                      # <-- LossType.Enthalpy lands HERE
    if loss_type == LossType.Polytropic:
        ...
    elif loss_type == LossType.Entropy:
        ...
```

No `LossType.Enthalpy` branch. No `else: raise`. The loss function **is never called**. Attaching
`ImpellerVarious()` yields a loss-free isentropic rotor, converged, silent.

The identical hole is at **`compressor_math.py:47-60`** in `stator_calc` — unmentioned in the brief, and
it is the one `DiffuserVanelessStanitz` (`otac.py:202`, the only Enthalpy model that is *not* an
impeller model) falls through.

Count: **16** `super().__init__(LossType.Enthalpy)` in `otac.py` (lines 206, 229, 263, 293, 321, 364,
411, 465, 510, 549, 577, 601, 641, 686, 722, 746) — one per class from `DiffuserVanelessStanitz`
onward. RCA §D's "14" is an undercount.

### 3.2 The conversion (currency, defined once)

An OTAC model returns Δh_loss [J/kg]. Denton (ASME 93-GT-435, §2): for a loss at ~constant static
enthalpy, `T·ds ≈ Δh_loss`, so `ds = Δh_loss / T` at the **local static temperature**. `compressor_math`
already carries `row.entropy_rise` (`:317`) and already knows how to solve `Yp` to hit an entropy target
(`:343-352`). So the Enthalpy branch is an **adapter onto the existing Entropy machinery**, not new
solver physics:

```
target_entropy = Δh_loss / T_local      # J/(kg·K)
```

This is the same derivation `turbodesign/centrifugal/losses.py` documents in its module docstring — keep
the two consistent.

### 3.3 REGRESSION ARGUMENT — airtight, and for a different reason than Defect A

Defect D's argument rests on **control flow, not on a physical identity**:

- Every axial example and every axial loss model in the repo (`FixedPressureLoss`,
  `loss/compressor/diffusion.py`, `loss/turbine/{ainleymathieson,kackerokapuu,TD2}.py`) declares
  `LossType.Pressure`.
- `LossType.Pressure` is caught by the **first** `if` at `:200` (and `:47`), which the fix does not
  touch.
- The new `elif loss_type == LossType.Enthalpy` branch is therefore **unreachable** from any axial case
  in the repository.

Unlike Defect A there is **no ±1.9 % caveat here**. Axial results are bit-identical. This one really is
free.

### 3.4 Steps (one commit each)

---

**Step D1 — RED: prove the silence**

(a) `tests/unit/test_loss_currency.py::test_enthalpy_loss_is_not_silently_dropped`
Construct a rotor with a stub loss whose `loss_type` is `LossType.Enthalpy` and whose `__call__` returns
a constant `Δh = 5000.0` J/kg. Run `rotor_calc`. Assert `float(np.mean(row.Yp)) > 0`.

(b) Expected failure before the fix: `assert 0.0 > 0` — a bare, perfect statement of the bug. Add a
second assertion in the same test that `stub.call_count == 1`, failing as
`assert 0 == 1`: **the loss function is never even invoked.**

(c) Minimal code change: `compressor_math.py:200-213` — add
`elif loss_type == LossType.Enthalpy and callable(loss_fn): target_entropy = float(np.mean(loss_fn(row, upstream))) / float(np.mean(row.T))`
and let the existing `:343-352` entropy solver consume `target_entropy`. **Nothing else.** Do not touch
`stator_calc` yet.

(d) Green: all of `tests/`, plus both `test_axial_baseline` pins (Pressure path untouched — §3.3).

---

**Step D2 — the loss must be re-evaluated on the converged state, not the initial guess**

(a) `tests/unit/test_loss_currency.py::test_enthalpy_loss_is_evaluated_on_the_solved_state`
Stub whose Δh depends on `row.W` (e.g. `0.02 * row.W**2 / 2`, the shape of
`ImpellerSkinFrictionJansen`). Assert the converged `row.entropy_rise` matches
`0.02*row.W**2/2 / row.T` computed from the **final** `row.W` (rel=1e-3).

(b) Expected failure before: the existing Entropy branch calls `loss_fn` **once, at `:212`, before any
solve** — `row.W` is then the stale previous-iteration value, so the assertion misses by however much W
moved. Message: `assert 41.2 == approx(58.9 ± 0.06)`.

(c) Minimal change: move the `loss_fn` call **inside** `obj_entropy` (`compressor_math.py:344-348`), i.e.
recompute `target_entropy` each outer iteration — this is what `turbine_spool.py:634-645`'s `find_yp`
does. **Note this also fixes the pre-existing `LossType.Entropy` staleness**; that is a bonus, and it
must be declared in the commit message, not smuggled.

(d) Green: all of `tests/`. `LossType.Entropy` has no users in the repo, so nothing depends on the old
stale behaviour.

---

**Step D3 — `stator_calc` has the same hole**

(a) `tests/unit/test_loss_currency.py::test_enthalpy_loss_reaches_the_stator`
Same stub, but on a `RowType.Stator` row (this is the path `DiffuserVanelessStanitz` takes). Assert
`row.Yp > 0` and `stub.call_count >= 1`.

(b) Expected failure before: `assert 0.0 > 0` at `compressor_math.py:50`.

(c) Minimal change: mirror D1+D2 into `compressor_math.py:47-60` and `:163-172`.

(d) Green: all of `tests/`, both baseline pins.

---

**Step D4 — an unhandled currency must ERROR, never zero**

(a) `tests/unit/test_loss_currency.py::test_unknown_loss_type_raises`
Stub with a `loss_type` that is a valid `LossType` member the solver does not consume. Assert
`pytest.raises(ValueError, match="does not handle")`.

(b) Expected failure before: `DID NOT RAISE ValueError` — the row solves happily with `Yp = 0`.

(c) Minimal change: replace the bare `else: row.Yp[:] = 0` fallthrough at `:202-203` and `:49-50` with
an explicit `else: raise ValueError(...)` naming the loss class and the currency. **This is the change
that makes Defect D structurally impossible to reintroduce** — it converts an entire class of silent
failure into a startup error. Everything above is a fix; this is the fix that matters.

(d) Green: all of `tests/`, both baseline pins (Pressure never reaches the `else`).

---

**Step D5 — parasitic losses must REFUSE to be a `Yp`** ⚠️ *(the docs/PHYSICS-RULES.md rule-6 guard; see F3)*

(a) `tests/unit/test_loss_currency.py::test_parasitic_otac_model_is_rejected_by_the_pressure_solver`
Parametrise over `[ImpellerDiscFrictionDaily, ImpellerRecirculationOh, ImpellerRecirculationAungier,
ImpellerLeakageAungier, ImpellerVarious]`. Assert each raises `NotImplementedError` matching
`"parasitic"` when attached to a `compressor_math` rotor.

(b) Expected failure before: `DID NOT RAISE` — after D1-D4 these would be *accepted* and converted into
a pressure loss, which is **worse than the original bug**: the original returned a knowably-wrong zero;
this would return a plausibly-wrong non-zero. Physics: a parasitic loss raises T02 and leaves P02 alone;
`Yp` does the exact opposite. It belongs in the denominator of
`η = (Δh_Euler − Δh_int) / (Δh_Euler + Δh_par)`, and `compressor_math.py` has no denominator term.

(c) Minimal change: add a class attribute `is_parasitic: bool = False` to `LossBaseClass`
(`turbodesign/loss/losstype.py`); set it `True` on the four parasitic OTAC classes (`otac.py:317`,
`:454`, `:590`, `:628`) and on `ImpellerVarious` (`:742`, because it *sums* three of them). Raise in the
new Enthalpy branch if the flag is set, with a message pointing at
`turbodesign/centrifugal/losses.py`, which models the split correctly.

(d) Green: all of `tests/`, both baseline pins, and D1-D4's tests (their stubs are internal, so
`is_parasitic = False`).

> **This step is why the brief's "just implement the Enthalpy branch" is not enough.** Implementing it
> without D5 would take a loss suite that is *visibly* dead and make it *invisibly* wrong. The 12
> internal models get wired; the 4 parasitic ones get an error that tells the caller where the right
> model lives.

---

**Step D6 — the hook goes green, and note that it is weak**

(a) Run the local `check_loss_wiring.py` pre-commit guard (it exits 2 today). After D1 it exits 0.

(b) Expected before: `[physics guard] SILENT DEAD LOSS MODEL(S) DETECTED ... LossType.Enthalpy is
DECLARED by 16 model(s) but is NOT handled by turbodesign/compressor_math.py`.

(c) Change: **none** — the hook self-heals. But fix its docstring (`check_loss_wiring.py:7`, "14") and
RCA §D ("14 loss models") to **16**.

(d) Caveat to record in the commit: the hook only regex-greps `LossType.(\w+)` in the solver file. It
would go green if you merely wrote the *token* `LossType.Enthalpy` in a comment. It proves wiring
*exists*, not that it is *correct*. D1-D5 are what prove that; the hook is a tripwire, not a test.

---

## 4. What must be green at the end

```bash
uv run pytest                                  # tests/unit/* + tests/oracle/*
uv run python examples/mattingly-axial-compressor/example9.1.py
uv run python examples/mattingly-axial-compressor/example9.2.py
uv run ruff check .
```

Pre-existing suite (unchanged by this work — every file imports only `turbodesign.centrifugal`, so it is
green by non-participation, not by verification):
`tests/unit/test_gas_model.py`, `tests/unit/test_geometry.py`, `tests/unit/test_slice1_impeller.py`,
`tests/unit/test_slice2_slip.py`, `tests/unit/test_slice3_internal_loss.py`,
`tests/unit/test_slice4_parasitic_loss.py`, `tests/unit/test_slice5_full_loss_set.py`,
`tests/oracle/test_hecc_oracle.py`.

New and load-bearing: `tests/unit/test_axial_baseline.py` (the *only* thing that can catch an axial
regression), `tests/unit/test_relative_frame.py`, `tests/unit/test_loss_currency.py`.

## 5. Scope note — docs/PHYSICS-RULES.md says "do not fix the axial paths"

docs/PHYSICS-RULES.md, §Scope: *"Do not 'fix' the axial paths to make a radial case work."* This plan does modify
`compressor_math.py`. The justification must be stated in the PR, not assumed:

Neither fix is made *to make HECC pass*. HECC is served by `turbodesign/centrifugal/`, which does not
import `compressor_math` at all. **This plan proposes them — nothing here is landed, and zero lines of
`turbodesign/` have been changed** — because they are **wrong for axial machines too**:
Defect A leaves T0R and P0R mutually inconsistent on any contracting annulus (§2.3 — ±1.9 % on the
repo's own axial example), and Defect D means the compressor solver will accept a configured loss model
and silently ignore it. Both are upstream defects worth contributing back. If the maintainers decline
Defect A on stability grounds, **Defect D step D4 alone (error instead of zero) still stands and should
be landed independently** — it changes no number and closes a whole class of silent failure.
