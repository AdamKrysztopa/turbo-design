# 00 — Baseline: what upstream actually guarantees today

**Date:** 2026-07-11
**Baseline commit:** `2b5fe8d` ("Add entropy-based efficiency technical note") — `main` == `upstream/main`, confirmed identical SHA.
**Method:** all measurements taken in a detached worktree at `main`, with `PYTHONPATH` pointed at that
worktree so `import turbodesign` resolves to pristine upstream code. The primary working tree was never
switched off `feat/nasa-hecc`. No library code was modified anywhere; every measurement below is a
runtime probe (monkeypatch) or a read-only inspection.

---

## 1. The critical question, answered

> **Does `upstream/main` have a test suite?**

# NO. There are ZERO tests.

```bash
git ls-tree -r --name-only main | grep -icE '(^|/)tests?/|test_.*\.py|_test\.py'
# -> 0
```

Not "a thin suite". Not "some tests". **None.** There is no `tests/` directory, no `test_*.py`, no
`conftest.py`, no `pytest` in the dependency list (upstream `pyproject.toml` is Poetry-based and
declares no dev/test group beyond a stray `python = ">=3.12"` pin).

**Therefore the sentence "all existing axial tests stay green" is VACUOUS. It asserts nothing.**
There is no green to stay. Any PR that leans on that phrase is claiming a guarantee it cannot make.

**Consequence, and this is the load-bearing conclusion of this document:**

> **Our PR must bring its own regression net.** Before a single line of `turbodesign/` is changed, we
> must land *characterization tests* that pin the CURRENT (defective) axial behaviour to golden values.
> Only then can we say "we changed X and Y did not move" and have it mean something.

---

## 2. What CI actually runs

`.github/workflows/static.yml` — the only workflow. It:

1. checks out, installs Python 3.12, `pip install sphinx sphinx-rtd-theme numpy scipy matplotlib pandas findiff shapely requests pyturbo-aero plot3d`,
2. runs `make html` in `docs/`,
3. uploads/deploys the HTML to GitHub Pages (deploy only on push to `main`/`master`).

**It builds documentation. It does not import the library, run an example, or execute a single
assertion.** It is a docs pipeline wearing a CI badge. A PR that broke every solver in the repo would
go green, provided the docstrings still parsed.

There is no test job to hook into. If we want CI to protect the axial paths, **our PR has to add the
job as well as the tests.**

---

## 3. Are the examples a de-facto regression suite?

They are the only candidate, so I ran **all 40** `examples/**/*.py` from `main` against `main`.

| Status | Count | Meaning |
|---|---|---|
| **PASS** | 12 | exits 0 |
| **FAIL** | 18 | raises |
| **DISABLED** | 10 | `raise SystemExit(...)` at import — upstream deprecated the `td3` API |

**Verdict: no, they are not a suite.** 45% of the examples in upstream `main` are broken *right now*,
before we touch anything. That is the environment we are contributing into.

### 3a. The 18 failures, classified

Five are missing third-party packages (arguably a packaging defect, not a physics one):

| Example | Cause |
|---|---|
| `EEE-HPC/eee-hpc.py`, `EEE-HPC/read_overall_data.py` | `openpyxl` not declared in deps |
| `EEE-HPC/read_geometry.py`, `EEE-HPT/results/main.py` | `pyiges` not declared |
| `radial-turbine/post_process.py` | `tecplot` (commercial) not declared |

**Thirteen are genuine code breakage in upstream `main`:**

| Example(s) | Error |
|---|---|
| `optturb-turbine/optturb-fixed_pressure_loss2.py`, `…-fixed_pressure_loss_match_massflow.py`, `optturb-multistage/multistage-fixed_pressure_loss2.py`, `3RowSteady-1D/3D_Steady_1D.py` | `TypeError: adjust_streamlines() missing 1 required positional argument: 'massflow_fraction'` |
| `optturb-turbine/optturb-craig_cox.py`, `…-fixed_efficiency.py`, `…-traupel.py` | `TypeError: 'int' object is not iterable` |
| `optturb-turbine/optturb-kacker-okapuu.py` | `TypeError: only 0-dimensional arrays can be converted to Python scalars` |
| `EEE-HPT/get_ss_ps.py`, `EEE-HPT/results/get_ss_ps.py`, `EEE-HPT/results/multistage-EEE HPT.py` | `TypeError: list indices must be integers or slices, not str` |
| `EEE-HPT/results/plot_airfoil_inputs.py` | `ValueError: could not convert string to float: 'SECTION'` |
| `R35 - 1 stage hpc/r35_setup.py` | **`SyntaxError: invalid syntax`** — the file does not even parse |

Note `adjust_streamlines()` is called with the wrong arity from four separate examples: the library's
own signature drifted and nothing caught it. **That is precisely the failure a characterization test
prevents, and it is the strongest possible argument, made in upstream's own repo, for adding one.**

### 3b. The 12 passes, and which of them actually solve anything

Six are geometry/plot utilities that never touch a solver (`agf.py`, `plot_blade_rows.py`,
`plot_convergence.py` ×2, `eee_hpt_process_geometry.py`, `endwall.py`). They are worthless as a
regression net.

**Exactly three passing examples run a spool solve on an AXIAL machine:**

| Example | Machine | Path exercised | Runtime | Deterministic? |
|---|---|---|---|---|
| `examples/mattingly-axial-compressor/example9.1.py` | axial compressor, 1 stage | `CompressorSpool` → **`compressor_math.py`** | 1.1 s | **yes** (verified, 2 runs bit-identical) |
| `examples/mattingly-axial-compressor/example9.2.py` | axial compressor, 1 stage | `CompressorSpool` → **`compressor_math.py`** | 1.1 s | **yes** (verified) |
| `examples/EEE-HPT/eee_hpt.py` | axial turbine, 2 stage + SLSQP | `TurbineSpool` → `turbine_math.py`, `radeq.py` | 7.6 s | **yes** (verified) |

And two run a solve on a **radial** machine — these matter enormously, see §5:

| `examples/radial-turbine/radial_turbine-1D.py` | radial turbine | `TurbineSpool`, **hits the buggy area branch** | 2.2 s | yes |
| `examples/radial-turbine/single_execution.py` | (degenerate: φ=0, no radial cuts) | | 1.0 s | yes |

That is the entire inheritance. **Three axial solver examples. No assertions in any of them.**

---

## 4. Which defects are actually visible on axial — measured, not assumed

`docs/centrifugal/09-axial-defects-explained.md` §3 claims every defect is "invisible at φ = 0 and/or
U₁ = U₂ ⇒ **zero regression risk to existing axial users**". **I tested that claim rather than
inheriting it, and it is wrong for two of the six.** Instrumented counts, taken on `main`:

| Defect | Site | Axial-visible? | Evidence measured on `main` |
|---|---|---|---|
| **F** — `S/2*dx**2` adds m³ to m² | `flow_math.py:40` | ### **YES (structurally)** | See the reconciliation immediately below. On the two *passing* axial examples the buggy branch fires **0 times** (`max|dx| = 0`), **but the guard is on `dx`, not on `φ`** — so it is geometry-dependent, not axial-safe. And `compute_streamline_areas` is shared with `turbine_math.py:306` / `turbine_spool.py`, so **axial turbines are exposed.** Treat as behaviour-changing. |
| **E** — `Vr = W·sin(φ)` should be `Vm·sin(φ)` | `compressor_math.py:261` | **NO** | `max|φ| = 0.0000°` on both axial examples ⇒ `sin φ ≡ 0`. Siblings at `:85`, `:177`, `:365` already use `Vm·sin(φ)` — this is a typo, not a convention. Gated by `φ`, and `φ ≡ 0` *is* the definition of an axial station ⇒ provably safe. |
| **G** — Mach bound `[0.01, 1]` | `compressor_math.py:329` | **NO** | Converged rotor-exit `M_rel = [0.650, 0.637, 0.606]`. The bound is never active; raising it is inert here. |
| **D** — 16 OTAC models declare `LossType.Enthalpy`, compressor solver drops them to `Yp = 0` | `compressor_math.py:200‑213` | **NO** | Only `loss/compressor/otac.py` declares `Enthalpy` on the compressor side. No passing axial example uses it (Mattingly uses `FixedPressureLoss` → `LossType.Pressure`). Wiring the branch is pure capability-add. |
| **A** — `P0R₂,ideal = P0R₁` | `compressor_math.py:246`, `:363` | ### **YES** | The meanline is unchanged (`r₂/r₁ = 1.000`), **but the hub and shroud streamlines move**: `r₂/r₁ = [1.0154, 1.0000, 0.9877]`. So `U₁ ≠ U₂` per streamline and the discarded `(U₂²−U₁²)` term is live. Measured error in ideal relative total pressure on Mattingly 9.2: **−1.67% (hub) to +1.38% (shroud)**. |
| **H** — outlet BC inert | `compressor_spool.py:480` | ### **YES** | Reproduced independently on the axial compressor: outlet `P0` set to 1.3×, 1.6×, 2.0× `P01` all yield **bit-identical** `PR = 1.3360587343032544`. The user's back-pressure is overwritten by `transfer_quantities(rows[-2])` every loop. Fixing it makes the BC live ⇒ the converged solution changes. |

**Correction to the working assumption:** defects **A**, **F** and **H** are *not* centrifugal-only.
**A is a real (~1.5–1.9% spanwise) error for NASA's own axial compressor users** wherever streamlines
shift radially through a rotor — i.e. in every real annulus with contraction. It is small on axial and
catastrophic on radial (1.90 → 6.82 PR), but it is not zero, and we must not tell a maintainer that it is.

### 4a. Reconciliation on defect F — "0 hits" does NOT mean "safe"

My branch-hit probe and the structural analysis disagree in *scope*, and the structural analysis wins.
Both statements are true and the PR must carry the second one:

| | |
|---|---|
| **What I measured** | On the only two passing axial examples, the buggy branch fired **0 / 4202** times. `max|dx|` across every span cut was exactly `0.0`. For *those two examples*, fixing F is bit-identical. |
| **Why that is not a guarantee** | **The guard is `if abs(row.x[j] - row.x[j-1]) < 1e-5`. It keys on `dx`, not on `φ`.** "Axial machine" and "constant-x span cut" are not the same condition. Mattingly and EEE-HPT happen to define their span cuts at constant `x`; **any axial station with a sloped/flared endwall does not**, and takes the buggy branch. |
| **Why it reaches turbines** | `compute_streamline_areas` is shared: `turbine_math.py:306` and `turbine_spool.py` call it. **Fixing F can change axial-*turbine* results — the library's primary use case.** |

The error is also strongly **streamline-count dependent** (it scales with `dr` per band, so coarser
discretisation is worse):

| n streamlines | area error |
|---|---|
| 2 | **−16.5%** |
| 3 | −8.3% |
| 5 | −4.2% |
| ~9 | −2.2% ← the figure quoted in `00-root-cause-analysis.md`, which **understates the defect ~8×** |

Measured independently on `examples/radial-turbine/radial_turbine-1D.py` (a *passing* upstream
example): mean area error **−5.92%**, worst **−12.23%** (see §5).

**Classification: F is behaviour-changing, not provably-safe.** It is still the right defect to lead
the PR with — it is dimensionally impossible and verifiable in ten seconds — but it must ship *behind*
a characterization test, not in front of one.

---

## 5. The radial-turbine trap (read before opening the PR)

`examples/radial-turbine/radial_turbine-1D.py` **passes on `main` today** and hits the defect-F branch
**64 times** (φ up to **89.96°**). Fixing F therefore *changes an existing, passing, upstream example*:

```
annulus area as coded : 1.05227509e-03 m^2
annulus area if fixed : 1.11152329e-03 m^2
relative error        : -12.23% .. +0.01%   (mean -5.92%)
```

Upstream is **understating this example's flow area by ~6% on average, 12% at worst**. Its massflow and
PR will move when F is fixed. That is *correct* — the current formula is dimensionally impossible — but
a reviewer will see the number move and we must be the ones who point at it first, with the frustum
derivation, rather than be asked about it.

(The fix: `S` is meant to be the **slope** `dr/dx`, not the radius difference `dr`. With `S = dr/dx`,
the expression collapses exactly to the frustum band area `2π·r_mean·slant` — which is the giveaway
that slope was the intent.)

---

## 6. The characterization harness we must land FIRST

This is commit #1 of the PR, before any `turbodesign/` change. It must be pure addition: new files
only, no library edits, so it is reviewable in two minutes and provably cannot break anything.

### File: `tests/test_axial_characterization.py`

Add `pytest` to the dev dependencies (upstream has none) and a `tests/` package.

**Pin these three cases.** They were chosen because they are the *only* deterministic axial solver runs
upstream has, and between them they cover both code paths our defects touch
(`compressor_math.py` and `turbine_math.py`/`radeq.py`).

#### Case 1 + 2 — `examples/mattingly-axial-compressor/example9.1.py` and `9.2.py` (`compressor_math.py`)

The examples only `print()`. Do **not** pin stdout — reconstruct the spool in the test (the setup is
~20 lines) and assert on solver state. **Pin the per-streamline arrays, not just the meanline scalars**
— the meanline is exactly where defect A vanishes (`r₂/r₁ = 1.000`), so a meanline-only golden would
have missed it. Pin, at `rtol=1e-9`:

| Quantity | Golden (upstream `2b5fe8d`, example 9.1) |
|---|---|
| `spool.massflow` | `22.6796` |
| `spool.overall_pressure_ratio()` | `1.3360587343032544` |
| `rotor.M` | `[0.82329899123, 0.882171122458, 0.947232789356]` |
| `rotor.M_rel` | `[0.638851397703, 0.627935526295, 0.597910853155]` |
| `rotor.P0` | `[118723.70502439793, 135158.28238870634, 147801.11230809323]` |
| `rotor.T0` | `[302.717182747679, 312.798819587163, 319.179654224343]` |
| `rotor.Vm` | `[191.30211051055, 189.461579218897, 180.374698034466]` |
| `rotor.Vt` | `[189.958775440045, 220.96083937431, 255.169505381224]` |
| `stator.M` | `[0.586561267717, 0.670423034066, 0.740061151736]` |
| `stator.P0` | `[122755.33113047821, 135108.6406580774, 148376.59867602392]` |
| `stator.T0` | `[303.69114964611, 312.798819587163, 320.13891871178]` |
| `stator.Vm` | `[150.169132029531, 174.473804850617, 194.551220379079]` |
| `stator.Vt` | `[126.006863300192, 146.40090530025, 163.247857265175]` |

For 9.2 additionally pin the derived performance scalars it prints: polytropic efficiency `0.9343`,
rotor flow coefficient `0.6278`, stage loading `0.2480`, rotor total-to-total efficiency `0.9078`
(regenerate at full precision when writing the test).

#### Case 3 — `examples/EEE-HPT/eee_hpt.py` (`turbine_math.py`, `radeq.py`)

Guards the axial **turbine** — the machine class this library exists to serve, and the one we must
prove we did not regress. It runs an SLSQP optimisation and converges deterministically. Pin:

| Quantity | Golden (upstream `2b5fe8d`) |
|---|---|
| converged design vector `x` | `[0.45847849, 0.48768589, 0.49364169]` |
| objective `fun` | `0.0014191633426164` |
| `nit` / `nfev` | `18` / `106` |

Prefer pinning the converged spool state (row `P0`, `T0`, `M`, `Yp`, massflow) over the optimiser's
bookkeeping, which is more brittle; keep `x` and `fun` as a coarse tripwire. 7.6 s — mark `@pytest.mark.slow`.

#### Case 4 — `examples/radial-turbine/radial_turbine-1D.py` — the **expected-change** golden

Pin it too, and pin it **before** fixing F. Its purpose is inverted: this golden is the one we
*expect* to move. Pinning it first means the F commit shows the reviewer the exact diff in the
numbers, quantified, instead of hiding it.

### What the harness buys us

| Defect | Assertion the harness makes possible |
|---|---|
| F, E, G, D | axial goldens **bit-identical** before and after ⇒ provable zero regression |
| A, H | axial goldens **move by a stated amount** ⇒ we own the change and justify it |
| F | radial-turbine golden moves by the stated −5.92% ⇒ we own it |

Without this harness, every one of those claims is an assertion of faith. With it, each is a diff.

---

## 7. Contribution requirements — there are none

Checked `main` exhaustively:

| Artefact | Present? |
|---|---|
| `CONTRIBUTING.md` | **No** |
| CLA / DCO / sign-off requirement | **No** |
| Pull request template (`.github/PULL_REQUEST_TEMPLATE*`) | **No** |
| Issue template | **No** |
| `CODE_OF_CONDUCT.md` | **No** |
| `LICENSE` file | **No** — license is stated only in `README.md` §License |
| Stated AI-contribution policy | **No** |

`.github/` contains exactly two files: `workflows/static.yml` and `workflows/README.md`.

**License: NASA Open Source Agreement (NOSA) 1.3**, declared only as a README link to
`https://opensource.org/licenses/NASA-1.3`. NOSA 1.3 is an OSI-approved but unusual licence: it
requires contributors to acknowledge that their contribution is their original work and grants NASA a
licence to it. There is **no CLA bot and no signing mechanism configured on this repo**, so nothing
will block the PR mechanically — but see `04-pr-strategy.md` §6 for what we should volunteer anyway.

The README also carries a **Contributors** table (`README.md`, `# Contributors`) with columns
`Person | Contribution/Role | Dates [| Email]`. Adding ourselves is *not* required and we should not
do so unprompted; offer it and let the maintainer decide.

---

## 8. Reproduce every number above

```bash
# 1. pristine worktree at upstream/main (does not disturb the primary tree)
git worktree add --detach /tmp/main-wt main
export PYTHONPATH=/tmp/main-wt MPLBACKEND=Agg

# 2. no tests exist
git ls-tree -r --name-only main | grep -icE '(^|/)tests?/|test_.*\.py'   # -> 0

# 3. CI runs docs only
git show main:.github/workflows/static.yml | grep -c pytest              # -> 0

# 4. the three passing axial solver examples
cd /tmp/main-wt/examples/mattingly-axial-compressor && python example9.1.py
cd /tmp/main-wt/examples/EEE-HPT                    && python eee_hpt.py

# 5. defect H, on the axial compressor: back-pressure is inert
#    outlet P0 = 1.3x / 1.6x / 2.0x P01 -> PR = 1.3360587343032544 every time

git worktree remove /tmp/main-wt
```

---

## 9. Bottom line

1. **Upstream has no tests.** "Existing tests stay green" is an empty promise; do not write it.
2. **Upstream CI builds docs and nothing else.** It cannot catch a physics regression.
3. **Upstream's examples are not a suite** — 18 of 40 are broken on `main` today, 10 more are disabled.
4. **We must land a characterization harness as commit #1**, pinning Mattingly 9.1/9.2 (compressor),
   EEE-HPT (turbine) and the radial turbine, *per streamline*, before touching `turbodesign/`.
5. **Three defects (D, E, G) are provably safe** — they are pure control-flow or `φ`-gated, and `φ ≡ 0`
   *is* the definition of an axial station. Zero regression risk, provable.
6. **Three defects (A, F, H) genuinely change axial numbers.**
   - **A**: +1.57% at hub / −1.92% at shroud on Mattingly 9.2 — `r₂ ≠ r₁` per streamline.
   - **F**: guard is on `dx`, not `φ`; shared with `turbine_math.py:306` ⇒ **changes axial turbines**.
     −16.5% at n=2 streamlines, −4.2% at n=5.
   - **H**: makes the outlet BC live for the first time (today it is bit-identically inert).
7. **Therefore the "zero regression risk" framing is dead.** Half the defect set moves axial numbers.
   The PR strategy must be built on characterization tests, not on an invisibility claim. See
   `04-pr-strategy.md`.
