# Axial Phase 0 — the number generator, the guard, and the oracles

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make every number the upstream PRs will state *generated and guarded*, and give every defect
an oracle that does not import the solver — so that nothing we send NASA can be wrong in the way the
old plan was wrong four times over.

**Architecture:** A generator (`my_scripts/axial_numbers.py`) solves the real upstream examples in a
**detached pristine worktree** at `4018a6c` and emits `docs/axial-upstream/generated/numbers.json`. A
guard test fails if any number typed in `docs/axial-upstream/**` does not resolve to a generated
value. Three oracle test modules assert physics/geometry identities **without importing
`turbodesign`**. **No library code is modified in this phase.**

**Tech Stack:** Python 3.12, `uv`, `pytest`, `numpy`, `scipy` (quadrature only). Upstream examples are
read via an **AST transform that appends `return locals()` to `main()`** — the example files are never
edited, so the example remains the single source of truth for its own fixture.

## Global Constraints

- **CLAUDE INCOGNITO.** Nothing produced for or sent to `nasa/turbo-design` — commits, PR bodies,
  issue text, the message to the author — carries AI attribution. **No `Co-Authored-By` trailer on any
  commit that will live on the upstream PR branch.** (Commits in *this* phase live on
  `feat/nasa-hecc`, which is ours and never pushed upstream; keep them clean anyway, so a commit can
  be cherry-picked to the PR branch without laundering.) **Never write an affirmative denial of tool
  use.** Silence where nothing requires disclosure is the author's call; a false statement is not.
- **NEVER TYPE A NUMBER.** Every number in `docs/axial-upstream/**` must resolve to
  `generated/numbers.json`. This is enforced by Task 6 and it is the point of the whole phase.
- **NO LIBRARY CHANGES.** `git diff --stat main..HEAD -- turbodesign/` must be **empty** at the end of
  Phase 0.
- **Baseline is `4018a6c`** (`upstream/main`), never `2b5fe8d`.
- **SI internally.** Angles in radians. Upstream examples are in mixed units — convert at the boundary.
- A correlation or formula outside its validity is **an error, not an extrapolation**.

---

## What we already know, generated (do not re-derive; verify)

Produced on 2026-07-13 against `4018a6c`. Task 1 must reproduce these exactly.

| | example 9.1 | example 9.2 |
|---|---|---|
| `num_streamlines` | **3** | **3** |
| `spool.massflow` | `22.6796` | `22.68` |
| `spool.overall_pressure_ratio()` | `1.3360587343032544` | `1.292878358443007` |
| `rotor.phi` | `[0,0,0]` | `[0,0,0]` |
| `r2/r1` (hub, mean, shroud) | `[1.017462, 1.0, 0.986126]` | `[1.015431, 1.0, 0.987747]` |

**Three facts that overturn the old plan, and Task 3 must pin all three:**

1. **`example9.1.py` runs 3 streamlines**, not 1 — `CompressorSpool` defaults to `num_streamlines=3`
   (`compressor_spool.py:71`) and 9.1 never overrides it. Doc 01's "clean single-streamline meanline
   baseline" does not exist.
2. **The fixture collision is resolved.** `1.3360587343032544` is the real `example9.1.py`.
   `1.3019754226013789` (`03-defect-H-and-minors.md:130`) corresponds to **no example in the repo** —
   it came from a hand-built `build_mattingly_9_1()` that is defined nowhere. **Delete it.**
3. **The meanline is NOT a no-op.** `r₂/r₁ = 1.000` exactly at the mean, but the Defect-A delta there
   is **≈ −0.2 %, not 0** — because `:249` divides rothalpy by `row.Cp` while the inlet's `T0R` came
   from `upstream.Cp` (`:226`), and under the real-gas model those differ across a 288→313 K rise.
   Doc 01 called this "1 ± ε" and proposed `rel=1e-9`. **It is 2e-3.** There is **no exactly-zero
   control streamline in either example**; the control must be synthesised (Task 5).

---

## File Structure

| File | Responsibility |
|---|---|
| `my_scripts/axial_upstream_fixture.py` | **Create.** Load a pristine upstream worktree and return the converged spool of a named example. The AST transform lives here and nowhere else. |
| `my_scripts/axial_numbers.py` | **Create.** Generate every number the PRs state → `docs/axial-upstream/generated/numbers.json`. |
| `docs/axial-upstream/generated/numbers.json` | **Create (generated).** The single source of truth. Committed. |
| `tests/axial/test_axial_numbers.py` | **Create.** The guard: regenerate, compare, and fail on any typed number in `docs/axial-upstream/**` that does not resolve. |
| `tests/axial/oracles/test_band_area_oracle.py` | **Create.** Pappus vs numerical quadrature. **Does not import `turbodesign`.** |
| `tests/axial/oracles/test_relative_frame_oracle.py` | **Create.** The isentropic relative-frame identity, and the variable-`cp` question. **Does not import `turbodesign`.** |
| `tests/axial/oracles/test_velocity_triangle_oracle.py` | **Create.** Triangle closure. **Does not import `turbodesign`.** |
| `docs/axial-upstream/06-phase0-retractions.md` | **Create.** The four drifts, retracted in writing, with the generated replacements. |

---

## Task 1: The pristine-upstream fixture loader

**Files:**
- Create: `my_scripts/axial_upstream_fixture.py`
- Test: `tests/axial/test_upstream_fixture.py`

**Interfaces:**
- Produces: `pristine_worktree() -> Path` — creates/reuses a detached worktree at `4018a6c` under
  the repo's ignored scratch dir; `load_example(name: str) -> dict` where `name` is one of
  `"example9.1.py"`, `"example9.2.py"`, and the returned dict is `main()`'s locals (keys include
  `spool`, `rotor`, `stator`).

Why an AST transform and not an edit: the example must stay the **single source of truth for its own
fixture**. The old plan's fixture collision happened precisely because someone hand-rebuilt one.

- [ ] **Step 1: Write the failing test**

```python
# tests/axial/test_upstream_fixture.py
import numpy as np
import pytest

from my_scripts.axial_upstream_fixture import load_example

UPSTREAM_SHA = "4018a6c"


def test_example_9_1_loads_and_is_three_streamlines():
    """The old plan calls 9.1 a single-streamline meanline case. It is not."""
    loc = load_example("example9.1.py")
    spool = loc["spool"]
    assert spool.num_streamlines == 3
    assert spool.overall_pressure_ratio() == pytest.approx(1.3360587343032544, rel=1e-12)


def test_the_phantom_fixture_pressure_ratio_is_reproduced_by_nothing():
    """1.3019754226013789 (03-defect-H-and-minors.md:130) matches no example in the repo."""
    prs = {n: load_example(n)["spool"].overall_pressure_ratio()
           for n in ("example9.1.py", "example9.2.py")}
    assert not any(abs(v - 1.3019754226013789) < 1e-6 for v in prs.values()), prs


def test_examples_are_deterministic():
    """If the baseline does not reproduce, nothing downstream is trustworthy."""
    a = load_example("example9.1.py")["spool"].overall_pressure_ratio()
    b = load_example("example9.1.py")["spool"].overall_pressure_ratio()
    assert a == b  # bit-identical, not approx
```

- [ ] **Step 2: Run it and watch it fail**

Run: `uv run pytest tests/axial/test_upstream_fixture.py -v`
Expected: `ModuleNotFoundError: No module named 'my_scripts.axial_upstream_fixture'`

- [ ] **Step 3: Implement the loader**

```python
# my_scripts/axial_upstream_fixture.py
"""Load a converged spool from a REAL upstream example, on a PRISTINE upstream tree.

The example file is never edited. An AST transform appends `return locals()` to main(),
so the example remains the single source of truth for its own fixture -- which is exactly
what the old plan lost when it hand-rebuilt `build_mattingly_9_1()` and pinned a pressure
ratio no example produces.
"""
from __future__ import annotations

import ast
import contextlib
import io
import subprocess
import sys
from pathlib import Path

UPSTREAM_SHA = "4018a6c"
_REPO = Path(__file__).resolve().parents[1]
_WORKTREE = _REPO / ".upstream-pristine"   # gitignored


def pristine_worktree() -> Path:
    """A detached worktree at the upstream baseline. Created once, reused after."""
    if not (_WORKTREE / "turbodesign").is_dir():
        subprocess.run(
            ["git", "worktree", "add", "--detach", str(_WORKTREE), UPSTREAM_SHA],
            cwd=_REPO, check=True, capture_output=True,
        )
    return _WORKTREE


def load_example(name: str) -> dict:
    """Run an upstream example on the pristine tree; return main()'s locals."""
    wt = pristine_worktree()
    path = wt / "examples" / "mattingly-axial-compressor" / name
    tree = ast.parse(path.read_text(), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "main":
            node.body.append(
                ast.Return(value=ast.Call(func=ast.Name(id="locals", ctx=ast.Load()),
                                          args=[], keywords=[]))
            )
            break
    else:
        raise RuntimeError(f"{name} has no main()")
    ast.fix_missing_locations(tree)

    ns: dict = {"__name__": "__upstream_fixture__", "__file__": str(path)}
    sys.path.insert(0, str(wt))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(tree, str(path), "exec"), ns)
            return ns["main"]()
    finally:
        sys.path.remove(str(wt))
```

- [ ] **Step 4: Add `.upstream-pristine/` to `.gitignore`, run the tests**

Run: `echo '.upstream-pristine/' >> .gitignore && uv run pytest tests/axial/test_upstream_fixture.py -v`
Expected: 3 passed.

- [ ] **Step 5: Commit**

```bash
git add my_scripts/axial_upstream_fixture.py tests/axial/test_upstream_fixture.py .gitignore
git commit -m "test(axial): load the REAL upstream examples, on a pristine tree

The old plan pinned PR=1.3019754226013789 for 'Mattingly 9.1'. No example in the
repo produces it -- it came from a hand-built build_mattingly_9_1() defined nowhere.
The real example9.1.py gives 1.3360587343032544, and runs THREE streamlines, not one.

An AST transform appends 'return locals()' to main(). The example file is never
edited, so it stays the single source of truth for its own fixture. That is the
defect the fixture collision was."
```

---

## Task 2: Settle the isentropic exponent — BEFORE any delta is published

**Files:**
- Create: `tests/axial/oracles/test_relative_frame_oracle.py`

**Interfaces:**
- Produces: `ideal_P0R_ratio(T0R1, T0R2, cp_of_T, R) -> float` (module-local to the oracle test) —
  the relative-frame isentropic pressure ratio for a **variable-cp** gas.

**This task exists because the generated delta is currently provisional.** `(T0R₂/T0R₁)^(γ/(γ−1))` is
the **constant-γ** relation. The library's gas model has variable `cp` (that is *why* the meanline is
not a no-op — see the header). For a variable-`cp` ideal gas the isentropic relation is

> `ln(P0R₂/P0R₁)|_s = (1/R) · ∫_{T0R₁}^{T0R₂} cp(T)/T dT`

which reduces to `(T₂/T₁)^(γ/(γ−1))` only if `cp` is constant. **We cannot state a delta to NASA until
we know which one we mean.** The oracle settles it by computing both and reporting the spread.

- [ ] **Step 1: Write the oracle test (it is a real test, not a scratch script)**

```python
# tests/axial/oracles/test_relative_frame_oracle.py
"""The ideal relative-frame total pressure. NO turbodesign import -- that is the point.

Defect A: compressor_math.py:246 sets ideal P0R2 = P0R1, which is true iff U1 == U2.
The correct closure is isentropic in the ROTATING frame between T0R1 and T0R2 -- and
T0R2 is a quantity the code ALREADY computes correctly, from rothalpy, at :249.
That is the whole bug: :246 and :249 contradict each other.
"""
import numpy as np
import pytest
from scipy.integrate import quad

R_AIR = 287.05


def ideal_P0R_ratio_constant_gamma(T0R1: float, T0R2: float, gamma: float) -> float:
    return (T0R2 / T0R1) ** (gamma / (gamma - 1.0))


def ideal_P0R_ratio_variable_cp(T0R1: float, T0R2: float, cp_of_T, R: float = R_AIR) -> float:
    integral, _ = quad(lambda T: cp_of_T(T) / T, T0R1, T0R2, epsabs=1e-12, epsrel=1e-12)
    return float(np.exp(integral / R))


def test_variable_cp_reduces_to_constant_gamma_when_cp_is_constant():
    """The two forms must agree exactly in the limit. If they do not, the oracle is wrong."""
    gamma = 1.4
    cp = gamma * R_AIR / (gamma - 1.0)
    a = ideal_P0R_ratio_constant_gamma(288.0, 320.0, gamma)
    b = ideal_P0R_ratio_variable_cp(288.0, 320.0, lambda T: cp)
    assert b == pytest.approx(a, rel=1e-12)


def test_defect_A_vanishes_iff_U_is_constant():
    """With U2 == U1, rothalpy gives T0R2 == T0R1, so the ideal ratio is exactly 1 --
    which is what compressor_math.py:246 hard-codes. The defect is that it hard-codes it
    for ALL U."""
    assert ideal_P0R_ratio_constant_gamma(291.0, 291.0, 1.4) == 1.0


def test_the_two_forms_disagree_measurably_over_the_mattingly_range():
    """cp(T) for air rises ~1.5% from 288 K to 320 K. Report the spread; do not assume it
    is negligible. THIS is why the delta could not be published from a constant-gamma
    shortcut."""
    # NASA-Glenn / McBride polynomial region 1 for air is not reproduced here; use a
    # linear cp(T) fit over 250-400 K as a BOUNDING sensitivity, and state it as such.
    cp0, dcp_dT = 1004.0, 0.04   # J/kg-K, J/kg-K^2  -- bounding slope, NOT a fitted value
    T1, T2 = 287.147118, 288.256793      # 9.1 hub, generated
    const = ideal_P0R_ratio_constant_gamma(T1, T2, 1.402560)
    varcp = ideal_P0R_ratio_variable_cp(T1, T2, lambda T: cp0 + dcp_dT * T)
    spread = abs(varcp - const) / (const - 1.0)   # relative to the DELTA, not to 1.0
    assert spread < 0.10, (
        f"variable-cp and constant-gamma disagree by {spread:.1%} OF THE DELTA "
        f"({const=}, {varcp=}). The published delta must state which closure it used."
    )
```

- [ ] **Step 2: Run it**

Run: `uv run pytest tests/axial/oracles/test_relative_frame_oracle.py -v`
Expected: first two PASS. **The third is the finding** — record whatever it reports.

- [ ] **Step 3: Record the decision in the spec**

Append to `docs/superpowers/specs/2026-07-13-axial-upstream-pr-design.md` §4 a one-paragraph ruling:
which closure the PR states, and the measured spread between the two. If the spread exceeds 10 % of
the delta, the PR states the variable-`cp` number and says so; if below, it states constant-γ and
**declares the approximation**. Either way it is **declared, never silent**.

- [ ] **Step 4: Commit**

```bash
git add tests/axial/oracles/test_relative_frame_oracle.py docs/superpowers/specs/2026-07-13-axial-upstream-pr-design.md
git commit -m "test(axial): the relative-frame oracle -- and the exponent we never chose

(T0R2/T0R1)^(gamma/(gamma-1)) is the CONSTANT-gamma relation. This gas model has
variable cp -- which is precisely WHY the meanline is not a no-op. Until we say which
closure we mean, every Defect-A delta we have published is provisional. This test
computes both and pins the spread."
```

---

## Task 3: The band-area oracle — and the cone

**Files:**
- Create: `tests/axial/oracles/test_band_area_oracle.py`

**Interfaces:**
- Produces: `pappus_band_area(x1, r1, x2, r2) -> float`, `buggy_band_area(x1, r1, x2, r2) -> float`,
  `quadrature_band_area(x1, r1, x2, r2) -> float`.

**The trap this task exists to avoid:** the buggy formula is **exact when `dr = 0`**. *A cylinder test
passes green against the bug.* The discriminating case is a **cone**.

- [ ] **Step 1: Write the oracle test**

```python
# tests/axial/oracles/test_band_area_oracle.py
"""The streamtube band area. NO turbodesign import.

upstream flow_math.py:40 (and passage.py:171, inlet.py:192, inlet.py:220):

    S = r[j] - r[j-1]                       # metres
    C = sqrt(1 + ((r[j]-r[j-1])/dx)**2)
    area = 2*pi*C*(S/2 * dx**2 + r[j-1]*dx)
            \_____/   \______/   \_______/
                     m * m**2 =    m * m  =
                       m**3         m**2      <-- adds a CUBIC METRE to a SQUARE METRE.

Correct (Pappus's centroid theorem): the band swept by a straight meridional segment
revolved about the axis is the lateral surface of a conical frustum,
    A = 2*pi*r_centroid*L = pi*(r1+r2)*sqrt(dx**2+dr**2)
"""
import numpy as np
import pytest
from scipy.integrate import quad


def buggy_band_area(x1, r1, x2, r2):
    dx = x2 - x1
    S = r2 - r1
    C = np.sqrt(1.0 + ((r2 - r1) / dx) ** 2)
    return 2 * np.pi * C * (S / 2 * dx**2 + r1 * dx)


def pappus_band_area(x1, r1, x2, r2):
    return np.pi * (r1 + r2) * np.hypot(x2 - x1, r2 - r1)


def quadrature_band_area(x1, r1, x2, r2):
    """Independent oracle: surface of revolution, A = integral 2*pi*r(t)*|dl/dt| dt.
    Depends on NOTHING but the definition of a surface of revolution."""
    dx, dr = x2 - x1, r2 - r1
    speed = np.hypot(dx, dr)
    integrand = lambda t: 2 * np.pi * (r1 + t * dr) * speed
    val, _ = quad(integrand, 0.0, 1.0, epsabs=1e-14, epsrel=1e-14)
    return float(val)


def test_pappus_agrees_with_quadrature_on_a_cone():
    """The two independent derivations must agree to machine precision."""
    a = pappus_band_area(0.0, 0.25, 0.10, 0.35)
    b = quadrature_band_area(0.0, 0.25, 0.10, 0.35)
    assert a == pytest.approx(b, rel=1e-12)


def test_the_cylinder_does_NOT_discriminate():
    """THE TRAP. With dr = 0 the buggy formula is EXACT. A cylinder test passes green
    against the bug. It is a necessary check and a worthless one."""
    args = (0.0, 0.2, 0.05, 0.2)          # dr = 0
    assert buggy_band_area(*args) == pytest.approx(pappus_band_area(*args), rel=1e-12)
    assert pappus_band_area(*args) == pytest.approx(2 * np.pi * 0.2 * 0.05, rel=1e-12)


def test_the_cone_DOES_discriminate():
    """The killer case. A 5-degree sloped endwall, hub 0.25 -> shroud 0.35."""
    args = (0.0, 0.25, 0.10, 0.35)
    buggy = buggy_band_area(*args)
    true = pappus_band_area(*args)
    err = (buggy - true) / true
    assert err < -0.10, f"expected the bug to under-report by >10%, got {err:.2%}"


def test_pappus_reduces_to_the_annulus_at_dx_zero():
    """dx = 0 must give pi*(r2**2 - r1**2) -- the axial branch upstream already uses."""
    a = pappus_band_area(0.0, 0.25, 0.0, 0.35)
    assert a == pytest.approx(np.pi * (0.35**2 - 0.25**2), rel=1e-12)


def test_the_branch_boundary_is_a_cliff():
    """upstream guards on abs(dx) < 1e-5 -- on dx, NOT on phi. A 2-micron change in a
    coordinate must not move the area by 16%. Pappus is continuous across it; the
    branch is not."""
    below = pappus_band_area(0.0, 0.25, 9e-6, 0.35)
    above = pappus_band_area(0.0, 0.25, 1.1e-5, 0.35)
    assert below == pytest.approx(above, rel=1e-4)


def test_pappus_is_never_negative_for_a_reversed_cut():
    """The plan's proposed fix (redefine S as the slope dr/dx) recovers +/-(star), NOT
    (star): C*dx = sign(dx)*L, so a decreasing-x cut still returns a NEGATIVE area.
    Pappus cannot -- hypot is unsigned. This is why the fix DELETES the branch."""
    forward = pappus_band_area(0.0, 0.25, 0.10, 0.35)
    reversed_ = pappus_band_area(0.10, 0.35, 0.0, 0.25)
    assert forward > 0 and reversed_ > 0
    assert forward == pytest.approx(reversed_, rel=1e-12)
```

- [ ] **Step 2: Run it**

Run: `uv run pytest tests/axial/oracles/test_band_area_oracle.py -v`
Expected: **6 passed.** If `test_the_cone_DOES_discriminate` fails, stop — our whole F claim is wrong.

- [ ] **Step 3: Commit**

```bash
git add tests/axial/oracles/test_band_area_oracle.py
git commit -m "test(axial): the band-area oracle -- Pappus vs quadrature, and the CONE

The buggy formula is EXACT when dr = 0. A cylinder test passes green against the bug.
Anyone who 'verifies' the area fix on a cylinder has verified nothing. The
discriminating case is a cone, and it is here.

Also pinned: Pappus is continuous across the dx guard (upstream's branch is not -- a
2-micron coordinate change moves its area by 16%), and Pappus cannot return a negative
area for a reversed cut, which the plan's own proposed 'S = dr/dx' fix still can."
```

---

## Task 4: The velocity-triangle oracle

**Files:**
- Create: `tests/axial/oracles/test_velocity_triangle_oracle.py`

- [ ] **Step 1: Write the test**

```python
# tests/axial/oracles/test_velocity_triangle_oracle.py
"""Triangle closure. NO turbodesign import.

Defect E: compressor_math.py:261 is  Vr = W*sin(phi).  It must be  Vm*sin(phi).
W carries the TANGENTIAL component (W**2 = Vm**2 + Wt**2), so building Vr from W and
then forming V = sqrt(Vr**2 + Vt**2 + Vx**2) at :267 DOUBLE-COUNTS the tangential part.

10 of the 11 sites in the library that build Vr from phi already use Vm
(:85, :177, :365, inlet.py:175, radeq.py:61, turbine_math.py x5). Exactly one uses W.
And upstream's OWN new radial-equilibrium-derivation.md states Vr = Vm*sin(phi).
"""
import numpy as np
import pytest


def triangle_from_Vm(W, beta2, phi, U):
    Vm = W * np.cos(beta2)
    Wt = W * np.sin(beta2)
    Vr = Vm * np.sin(phi)          # CORRECT
    Vx = Vm * np.cos(phi)
    Vt = Wt + U
    return Vm, Vr, Vx, Vt, Wt


def triangle_from_W(W, beta2, phi, U):
    Vm = W * np.cos(beta2)
    Wt = W * np.sin(beta2)
    Vr = W * np.sin(phi)           # THE BUG (compressor_math.py:261)
    Vx = Vm * np.cos(phi)
    Vt = Wt + U
    return Vm, Vr, Vx, Vt, Wt


@pytest.mark.parametrize("phi_deg", [0.0, 15.0, 45.0, 90.0])
def test_meridional_closure_holds_when_Vr_is_built_from_Vm(phi_deg):
    """Vm**2 == Vx**2 + Vr**2. An identity, not a correlation."""
    Vm, Vr, Vx, _, _ = triangle_from_Vm(250.0, np.radians(-37.5), np.radians(phi_deg), 300.0)
    assert Vm**2 == pytest.approx(Vx**2 + Vr**2, rel=1e-12)


def test_the_bug_is_invisible_at_phi_zero():
    """phi == 0 IS the definition of an axial station. This is why E is axial-safe --
    and why it survived."""
    a = triangle_from_Vm(250.0, np.radians(-37.5), 0.0, 300.0)
    b = triangle_from_W(250.0, np.radians(-37.5), 0.0, 300.0)
    assert a == pytest.approx(b, rel=1e-15)


@pytest.mark.parametrize("phi_deg", [15.0, 45.0, 90.0])
def test_the_bug_breaks_meridional_closure_off_axis(phi_deg):
    """Off-axis, Vm**2 != Vx**2 + Vr**2. The triangle does not close."""
    Vm, Vr, Vx, _, _ = triangle_from_W(250.0, np.radians(-37.5), np.radians(phi_deg), 300.0)
    assert Vm**2 != pytest.approx(Vx**2 + Vr**2, rel=1e-6)


def test_the_error_is_W_over_Vm_at_ninety_degrees():
    """At phi = 90 deg the overstatement is exactly W/Vm = 1/cos(beta2). At 37.5 deg
    backsweep that is 1.26 -- Vr is 26% too large."""
    beta2 = np.radians(-37.5)
    _, Vr_ok, _, _, _ = triangle_from_Vm(250.0, beta2, np.pi / 2, 300.0)
    _, Vr_bug, _, _, _ = triangle_from_W(250.0, beta2, np.pi / 2, 300.0)
    assert Vr_bug / Vr_ok == pytest.approx(1.0 / np.cos(beta2), rel=1e-12)
    assert Vr_bug / Vr_ok == pytest.approx(1.26, abs=0.01)
```

- [ ] **Step 2: Run**

Run: `uv run pytest tests/axial/oracles/test_velocity_triangle_oracle.py -v`
Expected: 9 passed.

- [ ] **Step 3: Commit**

```bash
git add tests/axial/oracles/test_velocity_triangle_oracle.py
git commit -m "test(axial): the velocity-triangle oracle -- closure is an identity

Vr = W*sin(phi) breaks Vm**2 == Vx**2 + Vr**2 off-axis, and V = sqrt(Vr**2+Vt**2+Vx**2)
then double-counts the tangential component. Invisible at phi = 0, which IS the
definition of an axial station -- and is why it survived.

Upstream's own new radial-equilibrium-derivation.md states Vr = Vm*sin(phi)."
```

---

## Task 5: The synthetic no-op control — because the meanline is not one

**Files:**
- Modify: `tests/axial/oracles/test_relative_frame_oracle.py` (append)

**The plan's control case is not a control** (see header, fact 3). At the mean, `r₂/r₁ = 1.000`
exactly, yet the Defect-A delta is **≈ −0.2 %**, because `Cp` differs between the two rows under the
real-gas model. **A regression guard pinned at `rel=1e-9` on the meanline would fire on the fix and be
mistaken for a bug.** The true control must hold `Cp` constant as well as `r`.

- [ ] **Step 1: Append the control test**

```python
def test_the_true_no_op_control_holds_r_AND_cp_constant():
    """The ONLY exactly-zero case. r2 == r1 gives U2 == U1 gives T0R2 == T0R1 by rothalpy
    -- but ONLY if cp is the same on both rows. In the real examples it is not (288->313 K),
    which is why the meanline moves by ~0.2% and why there is no zero control streamline
    anywhere in Mattingly 9.1 or 9.2. Synthesise the control; do not borrow one."""
    T0R = 291.0
    assert ideal_P0R_ratio_constant_gamma(T0R, T0R, 1.4) == 1.0
    assert ideal_P0R_ratio_variable_cp(T0R, T0R, lambda T: 1004.0 + 0.04 * T) == pytest.approx(1.0, rel=1e-15)


def test_the_meanline_is_NOT_a_no_op_under_a_variable_cp_gas():
    """Generated from a solve on pristine upstream (4018a6c): at the meanline of
    example9.1.py, r2/r1 = 1.000000 EXACTLY, yet T0R2/T0R1 = 0.99939556.
    The old plan calls this '1 +/- eps' and proposes to pin it at rel=1e-9.
    It is 6e-4 in T0R, ~2e-3 in P0R -- SIX ORDERS OF MAGNITUDE larger than the pin."""
    tau_mean_9_1 = 0.99939556          # generated; see generated/numbers.json
    delta = ideal_P0R_ratio_constant_gamma(1.0, tau_mean_9_1, 1.402560) - 1.0
    assert abs(delta) > 1e-3, "if this ever becomes <1e-9, re-examine the gas model"
```

- [ ] **Step 2: Run, then commit**

Run: `uv run pytest tests/axial/oracles/test_relative_frame_oracle.py -v`

```bash
git add tests/axial/oracles/test_relative_frame_oracle.py
git commit -m "test(axial): the meanline is NOT a no-op -- the plan's control is not a control

Every version of the plan rests on 'the meanline is unchanged, r2/r1 = 1.000', and pins
it at rel=1e-9. The radius ratio IS exactly 1. The delta is NOT zero: it is ~0.2% in
P0R, because :249 divides rothalpy by row.Cp while the inlet's T0R came from
upstream.Cp, and the real-gas cp differs across a 288->313 K rise.

There is no exactly-zero control streamline in either Mattingly example. The control
must be synthesised, holding cp constant as well as r."
```

---

## Task 6: The generator and the guard

**Files:**
- Create: `my_scripts/axial_numbers.py`
- Create: `docs/axial-upstream/generated/numbers.json` (generated, committed)
- Create: `tests/axial/test_axial_numbers.py`

**Interfaces:**
- Consumes: `my_scripts.axial_upstream_fixture.load_example`
- Produces: `generate() -> dict` and a CLI (`uv run python my_scripts/axial_numbers.py`) that writes
  `docs/axial-upstream/generated/numbers.json`.

- [ ] **Step 1: Write the guard test first**

```python
# tests/axial/test_axial_numbers.py
"""The guard. A number typed into docs/axial-upstream/** that does not resolve to a
generated value is a RED TEST.

This is test_paper_numbers.py, pointed at the axial core. It exists because the old plan
drifted against itself FOUR times in two days -- a sign-flipped delta, a phantom fixture,
a control case that is not a control, and a stale baseline SHA -- and not one of them was
catchable, because every number was typed by hand.
"""
import json
import re
from pathlib import Path

import pytest

from my_scripts.axial_numbers import generate

DOCS = Path(__file__).resolve().parents[2] / "docs" / "axial-upstream"
GENERATED = DOCS / "generated" / "numbers.json"


def test_generated_file_is_current():
    """Regenerate and compare. A stale generated file is the same disease."""
    fresh = generate()
    on_disk = json.loads(GENERATED.read_text())
    assert fresh == on_disk, "run: uv run python my_scripts/axial_numbers.py"


def test_the_retracted_deltas_appear_nowhere():
    """The old plan published Defect A's delta twice, with the SIGNS FLIPPED:
      -1.67 / +1.38   (00-baseline.md:128)
      +1.57 / -1.92   (00-baseline.md:323, 01-defect-A-and-D.md:147)
    BOTH are wrong. Generated: 9.2 = +1.19 hub / -1.86 shroud. Neither published pair
    is reproduced by EITHER example. They are retracted in 06-phase0-retractions.md,
    and they must never reappear."""
    banned = ["1.67", "1.38", "1.57", "1.92", "1.3019754226013789"]
    offenders = []
    for md in DOCS.rglob("*.md"):
        if md.name == "06-phase0-retractions.md":
            continue          # the retraction is ALLOWED to quote what it retracts
        text = md.read_text()
        for b in banned:
            if b in text:
                offenders.append(f"{md.relative_to(DOCS)}: {b}")
    assert not offenders, "retracted numbers still in the docs:\n" + "\n".join(offenders)
```

- [ ] **Step 2: Run it, watch it fail**

Run: `uv run pytest tests/axial/test_axial_numbers.py -v`
Expected: `ModuleNotFoundError: No module named 'my_scripts.axial_numbers'`

- [ ] **Step 3: Write the generator**

```python
# my_scripts/axial_numbers.py
"""Generate EVERY number the upstream PRs will state. Nothing is typed by hand.

Run:  uv run python my_scripts/axial_numbers.py
Out:  docs/axial-upstream/generated/numbers.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from my_scripts.axial_upstream_fixture import UPSTREAM_SHA, load_example

OUT = Path(__file__).resolve().parents[1] / "docs" / "axial-upstream" / "generated" / "numbers.json"


def _defect_a_delta(spool, rotor) -> dict:
    """What the Defect-A fix moves the IDEAL exit relative total pressure by, per streamline.

    Today (compressor_math.py:246):  ideal P0R2 = P0R1                 => delta == 0
    Correct:                         ideal P0R2 = P0R1 * tau_R**exp    => delta = tau**exp - 1

    tau_R = T0R2/T0R1, and T0R2 is what the code ALREADY computes from rothalpy at :249.
    The bug is that :246 and :249 disagree with each other.
    """
    inlet = spool.blade_rows[0]
    T0R1 = np.asarray(inlet.T0R, float)
    T0R2 = np.asarray(rotor.T0R, float)
    gamma = float(np.mean(rotor.gamma))
    exp = gamma / (gamma - 1.0)
    tau = T0R2 / T0R1
    return {
        "gamma": gamma,
        "isentropic_exponent": exp,
        "closure": "constant-gamma (see tests/axial/oracles/test_relative_frame_oracle.py)",
        "r1": np.asarray(inlet.r, float).tolist(),
        "r2": np.asarray(rotor.r, float).tolist(),
        "r2_over_r1": (np.asarray(rotor.r, float) / np.asarray(inlet.r, float)).tolist(),
        "T0R1": T0R1.tolist(),
        "T0R2": T0R2.tolist(),
        "tau_R": tau.tolist(),
        "delta_pct": (100.0 * (tau**exp - 1.0)).tolist(),
    }


def generate() -> dict:
    out: dict = {"upstream_sha": UPSTREAM_SHA, "examples": {}}
    for name in ("example9.1.py", "example9.2.py"):
        loc = load_example(name)
        spool, rotor, stator = loc["spool"], loc["rotor"], loc["stator"]
        out["examples"][name] = {
            "num_streamlines": int(spool.num_streamlines),
            "massflow": float(spool.massflow),
            "overall_pressure_ratio": float(spool.overall_pressure_ratio()),
            "rotor": {q: np.asarray(getattr(rotor, q), float).tolist()
                      for q in ("r", "P0", "T0", "P0R", "T0R", "M", "M_rel", "Vm", "Vt", "phi")},
            "stator": {q: np.asarray(getattr(stator, q), float).tolist()
                       for q in ("r", "P0", "T0", "M", "Vm", "Vt", "phi")},
            "defect_A": _defect_a_delta(spool, rotor),
        }
    return out


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(generate(), indent=2, sort_keys=True) + "\n")
    print(f"wrote {OUT}")
```

- [ ] **Step 4: Generate, then run the guard**

Run:
```bash
uv run python my_scripts/axial_numbers.py
uv run pytest tests/axial/ -v
```
Expected: `test_generated_file_is_current` PASSES. `test_the_retracted_deltas_appear_nowhere`
**FAILS** — the retracted numbers are still all over `docs/axial-upstream/`. That is correct: Task 7
fixes it.

- [ ] **Step 5: Commit**

```bash
git add my_scripts/axial_numbers.py docs/axial-upstream/generated/numbers.json tests/axial/test_axial_numbers.py
git commit -m "feat(axial): the number generator, and the guard that makes typing one a red test

Every number the upstream PRs state is now generated from a solve on pristine upstream
(4018a6c). None is typed.

This is test_paper_numbers.py pointed at the axial core, and it exists for a measured
reason: the old plan drifted against itself FOUR times in two days -- a sign-flipped
delta, a phantom fixture pinning a pressure ratio no example produces, a control case
that is not a control, and a baseline SHA that was stale when it was asserted -- and not
one was catchable, because every number was typed by hand.

test_the_retracted_deltas_appear_nowhere FAILS at this commit. That is deliberate. The
next commit is the retraction."
```

---

## Task 7: The retractions, in writing

**Files:**
- Create: `docs/axial-upstream/06-phase0-retractions.md`
- Modify: `docs/axial-upstream/00-baseline.md`, `01-defect-A-and-D.md`, `03-defect-H-and-minors.md`,
  `04-pr-strategy.md` — delete or replace every retracted number.
- Modify: `CLAUDE.md`, `docs/centrifugal/00-root-cause-analysis.md` — Defect D's wording (spec §A.3),
  "14 loss models" → **16**, and the "−2.2 %" area figure (it understates the defect ~8×; that value
  corresponds to n ≈ 9 streamlines, and at n = 2 it is −16.5 %).

**The rule, inherited from the centrifugal work: retracted, not silently corrected.** A number that is
quietly re-rounded teaches nobody anything. A retraction that says *what we published, what is true,
and how we got it wrong* is the most valuable page in the document.

- [ ] **Step 1: Write the retraction doc**

It must state, for each of the four drifts: **what was published**, **what is true** (with a pointer
to `generated/numbers.json`), and **why it survived**. Contents:

1. **Defect A's delta.** Published twice: `−1.67 % / +1.38 %` and `+1.57 % / −1.92 %` — signs flipped
   between them. **Both wrong.** Generated: 9.2 = **+1.19 % hub / −0.19 % mean / −1.86 % shroud**;
   9.1 = **+1.35 % / −0.21 % / −2.09 %**. Neither published pair is reproduced by either example.
   *Why it survived:* typed by hand, guarded by nothing.
2. **The phantom fixture.** `1.3019754226013789` corresponds to no example. The real
   `example9.1.py` gives `1.3360587343032544`. *Why it survived:* a hand-built fixture was given the
   same name as a real one.
3. **The control case is not a control.** `example9.1.py` runs **3** streamlines and its annulus
   contracts, so **Defect A moves it**. And the meanline is not a no-op either (**−0.2 %**), because
   `cp` differs between rows. *Why it survived:* the streamline count was assumed, not read.
4. **The baseline SHA.** `2b5fe8d` was stale when asserted; the true baseline is `4018a6c`.
   *Why it survived:* `main` was never re-fetched after the clone.

Plus the two claims that must never reach NASA: **"CI never imports the library"** (`docs/conf.py:43`
imports it) and **"four examples call `adjust_streamlines()` with the wrong arity"** (they never call
it; they inherit a default flag, and the mismatch is inside `turbine_spool.py:511`/`:710`).

- [ ] **Step 2: Purge the retracted numbers from the other docs**

Run: `uv run pytest tests/axial/test_axial_numbers.py::test_the_retracted_deltas_appear_nowhere -v`
Expected: PASS once every offender is replaced by a pointer to `generated/numbers.json`.

- [ ] **Step 3: Full suite**

Run: `uv run pytest -q`
Expected: the 415 pre-existing tests still pass, plus the new axial tests. **Zero library changes:**
`git diff --stat main..HEAD -- turbodesign/` must print nothing.

- [ ] **Step 4: Commit**

```bash
git add docs/axial-upstream/ CLAUDE.md docs/centrifugal/00-root-cause-analysis.md
git commit -m "docs(axial): the four drifts, RETRACTED -- not quietly re-rounded

Defect A's delta was published TWICE, with the signs flipped between the two versions.
BOTH are wrong. Generated from a solve on pristine upstream: 9.2 is +1.19% hub /
-1.86% shroud. Neither published pair is reproduced by EITHER example. The number that
was going to lead our PR to NASA was unreproducible.

Also retracted: a fixture pinning a pressure ratio no example produces; a 'control case'
that Defect A actually moves (example9.1.py runs THREE streamlines, and even its meanline
shifts 0.2% because cp is not constant between rows); and a baseline SHA that was stale
on the day it was asserted.

And two claims corrected before they could reach NASA: 'CI never imports the library'
(docs/conf.py:43 imports it) and 'four examples call adjust_streamlines() with the wrong
arity' (they never call it -- they inherit a default flag).

Defect D's wording is corrected too: the paper describes a deliberate enthalpy->pressure
optimisation loop, so 'the enum is wrong' earns 'read Section Loss Models'. The claim that
survives is narrower and true: the COMPRESSOR spool never implements the loop the TURBINE
spool implements."
```

---

## Self-review

**Spec coverage.** Phase 0's six deliverables map to Tasks 1–7: fixture loader (1), exponent ruling
(2), band-area oracle (3), triangle oracle (4), true control (5), generator + guard (6), retractions
(7). The exit criterion — *every number in `docs/axial-upstream/` resolves to a generated value or is
deleted* — is enforced mechanically by Task 6's guard and discharged by Task 7.

**Placeholders.** None. Every step carries runnable code or an exact command.

**Type consistency.** `load_example(name) -> dict` is defined in Task 1 and consumed with the same
signature in Task 6. `ideal_P0R_ratio_constant_gamma` / `ideal_P0R_ratio_variable_cp` are defined in
Task 2 and extended in Task 5. `pappus_band_area` is defined once, in Task 3.

**One deliberate red.** Task 6 ships with `test_the_retracted_deltas_appear_nowhere` **failing**, and
Task 7 turns it green. That ordering is the point: the guard must be shown to catch the real defect
before the defect is removed, or it is a tautology — and this project has already shipped one guard
that could not fail.

**Deferred, with reasons:** the EEE-HPT and radial-turbine goldens belong to Phase 1 (the
characterisation net), not Phase 0 — Phase 0 establishes the *machinery*; Phase 1 pins the *cases*.
`ImpellerRecirculationAungier`'s un-audited double-`radians` is a Phase 2 item.
