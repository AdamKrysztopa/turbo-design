# TDD Plan — Defects E, F, G (upstream axial core)

**Date:** 2026-07-11
**Scope:** `turbodesign/compressor_math.py`, `turbodesign/flow_math.py`, `turbodesign/passage.py`, `turbodesign/inlet.py`
**Baseline:** `uv run pytest -q` → **136 passed in 0.88s** (commit `41cd9bf`, branch `feat/nasa-hecc`)

---

## 0. Verification summary (read this before the plan)

Every cited line was opened. Three of the claims are confirmed exactly; **three are wrong or
materially understated**, and one of those changes the risk profile of the whole task.

| Claim | Verdict |
|---|---|
| E: `Vr = W*sin(phi)` at `compressor_math.py:261` | ✅ **Confirmed, exactly at :261.** |
| E: adjacent branch `:365` already correct | ✅ **Confirmed.** And it is not the only reference — see §1. |
| F: bug at `flow_math.py:40` + 3 copies | ✅ **Confirmed, all 4 sites, byte-identical formula.** But the 4 sites have **different guards and different discretisations**, so they have **different error magnitudes** — see §2.3. |
| F: `S/2*dx**2 + r*dx` adds m³ to m² | ✅ **Confirmed.** |
| F: negative area on a decreasing-x cut | ✅ **Confirmed.** HECC exit: **−0.020972 m²**. |
| F: "S must be the SLOPE (dr/dx)" | ✅ **Confirmed algebraically** (§2.2). |
| G: `bounds=[0.01, 1]` at `compressor_math.py:329` | ⚠️ **Understated, and this document's own count was still wrong on first pass. There are SIX such sites, not one, not three:** `:329`, `:336`, `:346` in `rotor_calc` (caps `M_rel`), plus `:149`, `:156`, `:166` in `stator_calc` (caps the absolute exit Mach `M_guess`) — see §3.1. Fixing only :329 leaves five other paths still capped. |
| **"F is invisible in an axial machine"** | ❌ **FALSE — and this is the most important finding in this document.** See §0.1. |
| RCA §3.F: "Measured error on a mixed station: 2.2% low" | ⚠️ **Understated by ~8×** at realistic streamline counts. The error is O(span/n): −16.5% at n=2, −8.3% at n=3, −4.2% at n=5. 2.2% corresponds to n≈9. |
| "cylinder (dr=0) is a killer test for F" | ❌ **FALSE. The buggy formula is EXACT when dr = 0.** A cylinder test passes against the bug. It is a necessary guard, not a discriminating one. The **cone** is the killer. See §2.4. |

### 0.1 CRITICAL — Defect F is *not* an axial-invisible bug, and it is *not* confined to the compressor

The task brief hypothesised "these terms vanish at U₁ = U₂, φ = 0". That thesis holds for E and G.
**It does not hold for F.** Two independent reasons:

**(a) The bug fires on any station whose hub→shroud cut is not exactly constant-x.**
The branch guard is on `dx`, not on `phi`. An axial compressor or turbine with a converging
annulus has cutting lines *perpendicular to the streamline*, which tilt as soon as the endwall
slopes. Measured, on a plain axial station (hub r = 0.25 m, shroud r = 0.35 m, 5° endwall slope):

| streamlines n | buggy area [m²] | correct area [m²] | error |
|---|---|---|---|
| 2 | 0.157956 | 0.189216 | **−16.52 %** |
| 3 | 0.173517 | 0.189216 | **−8.30 %** |
| 5 | 0.181349 | 0.189216 | **−4.16 %** |
| 7 | 0.183967 | 0.189216 | −2.77 % |
| 11 | 0.186065 | 0.189216 | −1.67 % |

The buggy formula is a *first-order-convergent discretisation of the right answer* — it tends to
the correct area only as n → ∞. At the streamline counts this library actually runs (3/5/7) the
flow area is **3–8 % too small**, and mass flow with it.

**(b) `flow_math.compute_streamline_areas` is shared by the turbine path.**
Callers: `compressor_math.py:95`, `compressor_math.py:274`, `compressor_spool.py:317`,
**`turbine_math.py:306`**, `turbine_spool.py` (import at :34), `flow_math.py:66`.
Fixing F **will change axial-turbine numbers** (areas go up ⇒ mass flow up ⇒ the solver rebalances).
This is a genuine behaviour change, not a no-op. It must be characterised before it is fixed.

**(c) There is a 16.7 % cliff at the branch boundary.** The axial branch (`pi*(r2²−r1²)`) and the
radial branch disagree in the limit dx → 0, so the guard is a discontinuity, not a special case:

| dx | area returned |
|---|---|
| 0.0 | 0.188496 m² (axial branch) |
| 9 µm | 0.188496 m² (axial branch) |
| **11 µm** | **0.157080 m²** (radial branch) |
| 100 µm | 0.157083 m² |

A **2 µm** change in a coordinate moves the area by **−16.7 %**. This alone is a fatal defect.

### 0.2 CRITICAL — there is no axial regression net at all

All **136** currently-passing tests live in `tests/unit/test_slice{1..5}*.py`,
`tests/unit/test_geometry.py`, `tests/unit/test_gas_model.py`, `tests/oracle/test_hecc_oracle.py`.
Every one of them imports `turbodesign.centrifugal.*` or nothing at all.
**Zero tests exercise `compressor_math.py`, `flow_math.py`, `inlet.py`, `passage.py`, or the turbine
path.** "Existing axial tests stay green" is therefore *vacuously true* — and that is precisely why
these bugs survived. The regression argument for F **cannot** rest on the existing suite. Step F0
below builds the missing net (characterisation / golden-master) *before* anything is touched.

---

## 1. Defect E — `Vr = W·sin(φ)`

### 1.1 Verified state

`turbodesign/compressor_math.py:261`:

```python
Vr_local = W_local * np.sin(row.phi)          # <-- BUG
beta2_eff = row.beta2 + deviation_rad
Vm_local = W_local * np.cos(beta2_eff)        # Vm is defined on the NEXT line
Wt_local = W_local * np.sin(beta2_eff)
Vx_local = Vm_local * np.cos(row.phi)         # <-- Vx correctly uses Vm
```

`W` is the full relative-speed magnitude and contains the tangential component
(`W² = Vm² + Wt²`). Building `Vr` from it makes `Vm² ≠ Vx² + Vr²`, and `V_local` on :267
(`sqrt(Vr² + Vt² + Vx²)`) then double-counts the tangential part.

**Grep proves this is an isolated typo, not a convention.** Of the 12 sites in the library that
form `Vr` from `phi`, **11 use `Vm`** and exactly one uses `W`:

- Correct: `compressor_math.py:85` (stator), `:177`, `:365`; `inlet.py:175`;
  `turbine_math.py:163, 167, 258, 268, 323`.
- Wrong: `compressor_math.py:261`.

Claim verified in full. `:365` is a valid reference; so is `:85`.

### 1.2 Magnitude

Error is `(W − Vm)·sin φ`. At φ = 0 it is identically zero — **defect E is genuinely
axial-invisible**. At a centrifugal exit (φ = 90°, backsweep 37.5°) `W/Vm = 1/cos β₂ = 1.26`,
so `Vr` is **26 % too large** and `V` is inflated correspondingly.

### 1.3 Steps

#### Step E1 — failing test: the meridional identity  *(commit 1)*

**File:** `tests/unit/test_upstream_compressor_math.py` (new)

```python
def test_rotor_meridional_identity_holds_at_nonzero_phi():
    """Vm**2 == Vx**2 + Vr**2 must hold at any phi. compressor_math.py:261
    builds Vr from the relative speed W, which contains the tangential
    component, so the identity breaks for phi != 0."""
```

Build a minimal `BladeRow` rotor with `phi = radians(45)`, `beta2 = radians(-37.5)`,
a single streamline, and drive `rotor_calc(row, upstream, calculate_vm=True)`.
Assert:

```python
assert row.Vm**2 == pytest.approx(row.Vx**2 + row.Vr**2, rel=1e-9)
```

Add a companion pin at φ = 0 (`test_rotor_meridional_identity_holds_at_zero_phi`) asserting the
same identity — this one **passes today** and is the axial-invisibility proof.

**Expected failure before the fix:** the φ=45° case fails with
`Vx² + Vr² = Vm²·cos²φ + W²·sin²φ > Vm²` — for `β₂ = −37.5°`, `W = 1.26·Vm`, so
`Vx²+Vr² = Vm²(0.5 + 1.587·0.5) = 1.294·Vm²`, i.e. **~29 % high**. The φ=0 case passes.

#### Step E2 — minimal fix  *(commit 2)*

`turbodesign/compressor_math.py:261-263` — move the `Vr` assignment below `Vm_local` and source
it from `Vm_local`, matching :365 and :85:

```python
beta2_eff = row.beta2 + deviation_rad
Vm_local = W_local * np.cos(beta2_eff)
Wt_local = W_local * np.sin(beta2_eff)
Vr_local = Vm_local * np.sin(row.phi)    # was: W_local * np.sin(row.phi)
Vx_local = Vm_local * np.cos(row.phi)
```

One line changed, one line moved. Nothing else.

**Green after:** both E1 tests. **Stays green:** all 136 existing tests (none reach
`compressor_math.py`); and the φ=0 pin proves no axial behaviour changed.

#### Step E3 — guard the identity for the whole rotor path  *(commit 3)*

Add `test_rotor_V_is_consistent_with_triangle`: assert
`row.V**2 == pytest.approx(row.Vm**2 + row.Vt**2)` at φ = 45°, and
`row.W**2 == pytest.approx(row.Vm**2 + row.Wt**2)`.
These are the two other closures the same bug corrupted (via :267). Expected to pass once E2
lands; if either fails, there is a second defect in the triangle and it must be reported, not
patched.

### 1.4 Regression argument (E)

- The change is `W·sinφ → Vm·sinφ`. At `phi = 0` **both are identically 0** — verified by the
  φ=0 pin in E1. Axial results are bit-identical.
- `rotor_calc`'s `calculate_vm=False` branch (:365) already used `Vm`; the two branches now agree,
  removing a silent inconsistency between the radeq and non-radeq paths.
- Turbine path untouched (`turbine_math.py` already correct at 5 sites).

---

## 2. Defect F — band area is dimensionally inconsistent  ★ highest value

### 2.1 Verified state — all four sites

The expression is **identical at all four sites**; `S` is the raw radius *difference* in metres
everywhere. What differs is the **guard** and the **discretisation** (⇒ different error magnitude).

| # | file:line (formula) | guard | guard is per-… | n (segments) | `S` is |
|---|---|---|---|---|---|
| 1 | `turbodesign/flow_math.py:40` | `abs(x[j]-x[j-1]) < 1e-5` (`:32`) | **segment** | `len(percent_hub_shroud)−1` → **2–6** | `row.r[j] - row.r[j-1]` [m] |
| 2 | `turbodesign/passage.py:171` | `abs(x[-1]-x[0]) < 1e-12` (`:165`) | **whole cut** ⚠ | **99** (`n = 100`, `:160`) | `r[j] - r[j-1]` [m] |
| 3 | `turbodesign/inlet.py:192` | `abs(x[-1]-x[0]) < 1e-5` (`:186`) | **whole cut** ⚠ | `len(massflow)−1` | `self.r[i] - self.r[i-1]` [m] |
| 4 | `turbodesign/inlet.py:220` | `abs(x[j]-x[j-1]) < 1e-12` (`:214`) | **segment** | `num_streamlines−1` | `self.r[j] - self.r[j-1]` [m] |

Secondary defects found while verifying, worth recording:

- **Sites 2 and 3 choose the branch from the *whole cut* (`x[-1] − x[0]`) but apply it *per
  segment*.** A cut whose endpoints happen to share an x, but which bulges in between, takes the
  axial branch for every segment.
- **The 1e-5 / 1e-12 thresholds are inconsistent across the four sites** for the same decision.
- Site 2 (`passage.get_area`, n = 100) has a *small* error (−0.8 %) precisely because it is finely
  discretised; site 1 (n = 2–6) has a *large* one (−4 % to −16 %). Same formula, 20× different
  error. This is the signature of a discretisation bug, not a modelling choice.

### 2.2 Derivation from first principles

Take one band of the hub→shroud cutting line: a straight meridional segment from
`P₁ = (x₁, r₁)` to `P₂ = (x₂, r₂)`, revolved about the machine axis. Let

    dx = x₂ − x₁ ,  dr = r₂ − r₁ ,  L = √(dx² + dr²)   [the meridional arc length, ds]

The revolved surface is the **lateral surface of a conical frustum**. By **Pappus's second
(centroid) theorem**, the area swept by a plane curve revolved about an axis it does not cross is

    A = 2π · r̄ · L

where `r̄` is the *centroid radius of the generating curve*. For a straight segment the centroid is
its midpoint, so `r̄ = (r₁ + r₂)/2`. Hence

> ### A = π · (r₁ + r₂) · √(dx² + dr²)          … (★)

**Dimensions:** m · m = **m²**. Every term. ✅
**Sign:** `√(·) ≥ 0` and `r₁, r₂ > 0` ⇒ **A ≥ 0 always**, for any ordering of x. ✅

**Limit checks — (★) needs no branch at all** (docs/PHYSICS-RULES.md rule 4: *"one formula, valid at any φ.
Never branch on 'does this station look axial'"*):

- **Axial station, dx = 0:** `A = π(r₁+r₂)·|dr| = π|r₂² − r₁²|` — **exactly** the annulus the
  current axial branch computes. The two branches are the *same formula*; the existing code just
  doesn't know it.
- **Radial station, dr = 0, φ = 90°:** `A = π(2r)·|dx| = 2π·r·b` — **exactly** the b₂ rule.
- **Verified numerically:** dx=0 case → 0.157080 m² from both (★) and the current axial branch;
  cylinder r=0.2, b=0.05 → 0.062832 m² from (★) and the closed form 2πrb.

**Now expand what the code actually computes.** With `C = √(1 + (dr/dx)²)` we have
`C·dx = sign(dx)·√(dx² + dr²) = sign(dx)·L`. So the coded expression

    2π·C·( S/2·dx² + r₁·dx )   =   2π·C·dx·( S·dx/2 + r₁ )   =   2π·sign(dx)·L·( r₁ + S·dx/2 )

With the code's `S = dr` **[metres]**:

    A_code = 2π·sign(dx)·L·( r₁ + dr·dx/2 )

Compare with (★) rewritten as `A = 2π·L·( r₁ + dr/2 )`. **Two defects, exactly as claimed:**

1. **Dimensional:** the bracket is `(m + m·m)` — the centroid offset `dr/2` has been multiplied by
   a spurious length `dx`. Times the outer `C·dx` [m], the expression is **m² + m³**. Since `dx`
   is O(10⁻²) m, `dr·dx/2 ≈ 0`, so **the code effectively computes `2π·r_hub·ds` — it uses the
   INNER radius of every band instead of the MEAN radius.** Bias = `r̄ / r_inner`, i.e. always low.
   Because `dr → 0` as n → ∞, the error vanishes with refinement — a first-order-accurate
   discretisation of the right answer, which is why it never blew up, only ran ~4–16 % lean.
2. **Sign:** the `sign(dx)` factor. A hub→shroud cut with **decreasing x** — the natural ordering
   at a centrifugal exit, where the shroud sits at *lower* x than the hub — returns a **negative
   area**. Measured on HECC (r = 0.21575 m, b₂ = 15.47 mm, hub→shroud with dx < 0):
   **A_code = −0.020972 m²**, A_correct = **+0.020978 m²**.

**If `S` is redefined as the slope** `S = dr/dx` **[dimensionless]**, then
`S/2·dx² = (dr/dx)·dx²/2 = dr·dx/2` ... which recovers `2π·C·dx·(r₁ + dr/2)` = ±(★).
So the brief's claimed fix is **algebraically correct**, and the sign guard is still needed on top.
But since (★) is one line, needs no `C`, no branch, and no guard, **the recommended fix is to
delete the branch and use (★) directly.** The `S = dr/dx` patch is recorded as the minimal-diff
alternative for anyone who wants the smallest possible change to site 2/3/4.

### 2.3 Error magnitudes, by site

Case: axial station, hub r = 0.25 m, shroud r = 0.35 m, 5° endwall slope (so the perpendicular cut
tilts and the *radial* branch fires).

| site | typical n | error |
|---|---|---|
| `flow_math.py:40` (meanline, n = 2) | 1 segment | **−16.52 %** |
| `flow_math.py:40` (3 streamlines) | 2 | **−8.30 %** |
| `flow_math.py:40` (5 streamlines) | 4 | **−4.16 %** |
| `inlet.py:220` (5 streamlines) | 4 | −4.16 % |
| `passage.py:171` (`get_area`, n = 100) | 99 | −0.83 % |

Plus the branch cliff (§0.1c): **−16.7 % for a 2 µm coordinate change**, at every site.
Plus the sign flip: **−200 %** (negative area) whenever the cut runs to decreasing x.

### 2.4 ⚠ The cylinder test does NOT catch this bug

The brief proposes a cylinder (dr = 0) as a killer test. **It is not one.** With `dr = 0`,
`S = 0`, so the `S/2·dx²` term vanishes and `C = 1`; the buggy code returns `2π·r·dx` — the
**exactly correct** answer. Verified: cylinder r = 0.2, b = 0.05 → buggy = 0.062832 m² =
correct = 2πrb. **A cylinder test passes green against the bug.**

Keep it (it pins the b₂ rule and is the φ = 90° limit), but the **discriminating** tests are:

1. a **cone** (dr ≠ 0 and dx ≠ 0) — catches the dimensional error;
2. a **decreasing-x cut** — catches the sign error;
3. **branch continuity** across the dx-guard — catches the r_hub-vs-r_mean substitution in a way
   that is independent of the analytic closed form;
4. **n-invariance** (same geometry, n = 2 vs n = 100 → same area) — catches it as a
   discretisation error, and is the single strongest test because a correct area formula is
   *exact for any n*, while the buggy one is only exact in the limit.

### 2.5 Steps

#### Step F0 — build the missing regression net FIRST  *(commit 4)* ⚠ do not skip

There is no axial coverage (§0.2). Before touching the formula, pin **current** behaviour so the
blast radius of the fix is measured, not guessed.

**File:** `tests/unit/test_upstream_areas_characterisation.py` (new), marked
`@pytest.mark.characterisation` (register the marker in `pyproject.toml`
`[tool.pytest.ini_options] markers`).

Construct three `BladeRow`s directly (no example-file dependency — `Passage.__init__` at
`passage.py:31` takes `xhub, rhub, xshroud, rshroud` arrays, so geometry is inlined):

- `axial_station_vertical_cut` (dx = 0, 5 streamlines)
- `axial_station_sloped_cut` (5° endwall, 5 streamlines) — **this is the one that will move**
- `radial_station` (HECC exit, dx = −b₂)

Record `compute_streamline_areas(row)[0]` and `Passage.get_area(t)` as literal golden values in
the test, each annotated `# GOLDEN (buggy) — expected to change in F2, see 02-defect-E-F-G.md`.

**Expected before the fix:** all pass by construction (they *are* current behaviour).
**Purpose:** F2 will flip exactly these, and the diff on this file is the quantified blast radius
that goes in the commit message. **Delete or re-baseline this file in F5, not before.**

#### Step F1 — failing analytic tests  *(commit 5)*

**File:** `tests/unit/test_upstream_areas.py` (new)

| test | geometry | assertion | before F2 |
|---|---|---|---|
| `test_cylinder_band_area_equals_2_pi_r_b` | r = 0.2 m const, x: 0 → 0.05 | `== approx(2*pi*0.2*0.05)` = 0.0628319 | ✅ **PASSES** (see §2.4 — keep as a guard, it is not the discriminator) |
| `test_cone_band_area_equals_frustum_closed_form` | r: 0.20 → 0.25, x: 0 → 0.05, n = 2 | `== approx(pi*(0.20+0.25)*hypot(0.05,0.05))` = **0.0999654** | ❌ **FAILS: returns 0.0729 (n=2)** — the dimensional bug |
| `test_area_is_positive_for_decreasing_x_cut` | r = 0.21575 const, x: +b₂/2 → −b₂/2 | `> 0` and `== approx(2*pi*r*b2)` = 0.020978 | ❌ **FAILS: returns −0.020972** — the sign bug |
| `test_area_is_invariant_under_refinement` | cone above, n = 2 vs n = 101 | `area(n=2) == approx(area(n=101), rel=1e-9)` | ❌ **FAILS: 0.0729 vs 0.09985** |
| `test_area_is_continuous_across_the_dx_guard` | hub 0.25 → shroud 0.35; dx = 9e-6 vs dx = 1.1e-5 | the two areas agree to `rel=1e-3` | ❌ **FAILS: 0.188496 vs 0.157080 (−16.7 %)** |
| `test_axial_annulus_is_the_dx_zero_limit` | dx = 0, hub 0.25, shroud 0.35 | `== approx(pi*(0.35**2 - 0.25**2))` = 0.188496 | ✅ passes (pins the limit so F2 cannot break it) |
| `test_band_area_is_dimensionally_homogeneous` | scale the whole geometry by k = 10 | area scales by exactly `k**2` | ❌ **FAILS** — an m² + m³ sum cannot scale as k² |

The last one is the *dimensional* test the brief asked for, expressed executably: a homogeneous
degree-2 function must satisfy `A(k·x, k·r) = k²·A(x, r)`. The buggy form has a k³ term, so it
fails for any k ≠ 1. **This test cannot be passed by a formula that is dimensionally wrong.**

Parametrise all of the above over the four call sites so one test body covers
`flow_math.compute_streamline_areas`, `Passage.get_area`, and both `Inlet` paths.

#### Step F2 — fix site 1, the shared one  *(commit 6)*

`turbodesign/flow_math.py:31-41` — **delete the branch**, use (★):

```python
for j in range(1, len(row.percent_hub_shroud)):
    dx = row.x[j] - row.x[j - 1]
    dr = row.r[j] - row.r[j - 1]
    # Pappus: lateral area of the frustum swept by the hub->shroud segment.
    # A = 2*pi*r_centroid*ds = pi*(r1+r2)*sqrt(dx^2+dr^2).  Valid at any phi:
    # dx=0 -> pi*(r2^2-r1^2) (annulus); dr=0 -> 2*pi*r*b (the b2 rule).
    # Always >= 0. See docs/axial-upstream/02-defect-E-F-G.md
    delta = np.pi * (row.r[j] + row.r[j - 1]) * np.hypot(dx, dr)
    streamline_area[j] = delta
    total_area += delta
```

**Green after:** every test in F1. **Flips:** the `axial_station_sloped_cut` golden in F0 — from
0.181349 to 0.189216 m² (+4.34 % at 5 streamlines). Update that golden **in this commit**, with
the delta in the message. The `axial_station_vertical_cut` golden must **not** move (bit-identical
— the dx = 0 limit is exact).

⚠ **This commit changes axial *turbine* results** via `turbine_math.py:306` and `turbine_spool.py`.
That is intended: the old areas were wrong. Say so in the commit message, with the number.

#### Step F3 — fix site 2 (`passage.py:151-173`)  *(commit 7)*

Same replacement inside `get_area`. Additionally **remove the `x[-1] − x[0]` guard** (`:165`) —
with (★) there is nothing to guard, and the whole-cut/per-segment mismatch disappears with it.
Golden moves −0.83 % → +0.84 %; small, because n = 100.

#### Step F4 — fix sites 3 and 4 (`inlet.py:186-192`, `inlet.py:214-220`)  *(commit 8)*

Same replacement, both loops. The cleanest form is to **call
`flow_math.compute_streamline_areas`** rather than re-inline (★) a third and fourth time — the
copy-paste is what let one bug become four. If `Inlet` cannot be shaped into a `BladeRow` cheaply,
extract a module-level helper `band_area(x1, r1, x2, r2) -> float` in `flow_math.py` and call it
from all four sites. **One formula, one place.**

#### Step F5 — re-baseline and record  *(commit 9)*

Convert `test_upstream_areas_characterisation.py` goldens to the corrected values, drop the
`# GOLDEN (buggy)` annotations, and append the measured axial deltas to this document.
Add a line to `docs/centrifugal/00-root-cause-analysis.md` §3.F correcting the "2.2 % low" figure
to "−4 % to −16 %, scaling as O(span/n); and the branch is discontinuous by 16.7 %".

### 2.6 Regression argument (F) — honest version

- **Existing 136 tests stay green trivially**: none of them import `flow_math`, `passage`,
  `inlet`, `compressor_math`, or the turbine path. This is *not* evidence of safety (§0.2).
- **Axial machines with a vertical (constant-x) cut are bit-identical.** Proven analytically —
  (★) reduces to `π(r₂²−r₁²)` exactly at dx = 0 — and pinned by
  `test_axial_annulus_is_the_dx_zero_limit` and the `axial_station_vertical_cut` golden.
- **Axial machines with a sloped endwall WILL change**, by **+2.8 % to +8.3 %** in flow area at
  3–7 streamlines (more at meanline). Mass flow, and therefore the converged operating point,
  moves with it. **This is a correction, not a regression** — but it is a real numerical change to
  the library's primary (turbine) use case, and it must be stated in the PR, not buried.
- **The turbine path is affected** (`turbine_math.py:306`). If any turbine example is to be
  protected, its golden must be captured in F0 and re-baselined in F5 like everything else.
- **Nothing in `turbodesign/centrifugal/` is affected** — that module deliberately does not import
  `flow_math` (`turbodesign/centrifugal/__init__.py:6` says so explicitly). All 136 tests are
  therefore expected to remain green *unchanged* through F2–F4, and if any of them moves, something
  is wrong with the isolation, not with the fix.

---

## 3. Defect G — exit Mach hard-capped at 1.0

### 3.1 Verified state

`turbodesign/compressor_math.py`, **three** sites in `rotor_calc`, not one:

- `:329` — `minimize_scalar(calculate_vm_func, bounds=[0.01, 1], method="bounded")` (default path)
- `:336` — same bounds, inside the **Polytropic** loss objective
- `:346` — same bounds, inside the **Entropy** loss objective

The optimisation variable is `M_rel` — the **relative** Mach at the rotor exit
(`calculate_vm_func(M_rel, ...)`, docstring at :238). It is used at :251
(`P_local = P0R_local / IsenP(M_rel, row.gamma)`) and the whole exit state is reconstructed from it.

> ⚠ **Correction: this document itself undercounts — verified while re-checking against `main` for this
> review.** `stator_calc` has the **identical** pattern at `:149`, `:156`, `:166` — same
> `bounds=[0.01, 1]`, same `method="bounded"`. There the optimisation variable is `M_guess`, and it
> **is** the stator's absolute exit Mach (`compressor_math.py:77`, `M_local = np.full_like(row.area,
> M_guess, ...)`, feeding `V_local` directly at `:82`). So the rotor-side defect described below is
> capping a *relative* Mach at 1 for the wrong reason (rule 5); the stator-side sites cap an *absolute*
> Mach at 1 for the same wrong reason, on a different variable. Six sites total, not three. G2's fix
> (a single named bracket constant) should cover both `calculate_vm_func`s, or the PR must explain why
> a supersonic stator exit is out of scope while a supersonic rotor exit is not.

So the cap is on **relative** Mach, and the brief's framing needs one correction: the code is not
capping the *absolute* M₂ directly. But the substance of the objection stands and is arguably
worse:

- **A transonic inducer is inexpressible.** `M_rel` at the inducer shroud of a real HECC-class
  impeller is **1.0–1.2**. `bounds=[0.01, 1]` makes the true root unreachable; `minimize_scalar`
  will park on the boundary at `M_rel = 1.0` and return a *converged-looking* wrong answer with no
  warning — a mass-flow residual that was never driven to zero.
- **Neither M_rel = 1 nor M = 1 is the choke condition** (docs/PHYSICS-RULES.md rule 5). Choke is at
  `Ma_m = 1` on the **meridional** Mach. At a centrifugal exit M₂ ≈ 1.0–1.3 with M_m ≈ 0.3 — fully
  unchoked. A bound at M = 1 encodes a false physical statement in a place where it silently
  becomes a solver artefact.
- The reconstruction chain (`IsenP` → `P_local` → `W_local` → `Vm_local`) is algebraically valid
  for M_rel > 1; there is **no supersonic branch needed**, only a wider bracket. The guard at :258
  (`T_local >= T0R_local` → return `inf`) already keeps the search physical.

### 3.2 Steps

#### Step G1 — failing test: a transonic rotor is unreachable  *(commit 10)*

**File:** `tests/unit/test_upstream_compressor_math.py` (extend the E1 file)

```python
def test_rotor_can_express_a_transonic_relative_exit_mach():
    """A HECC-class inducer runs M_rel ~ 1.1. bounds=[0.01, 1] at
    compressor_math.py:329 makes that root unreachable; the optimiser parks
    on the boundary and reports a converged solve with a nonzero residual."""
```

Set up a rotor whose mass-flow-consistent solution requires `M_rel ≈ 1.15` (small exit area, high
inlet mass flow). Assert two things:

```python
assert row.M_rel > 1.0
assert abs(row.total_massflow - upstream.total_massflow) / upstream.total_massflow < 1e-4
```

**Expected failure before the fix:** `row.M_rel == pytest.approx(1.0)` — pinned to the bound — and
the mass-flow residual is **large and nonzero**. That second assertion is the important one: it
demonstrates the failure is *silent*, which is the actual defect.

Add `test_subsonic_rotor_solution_is_unchanged_by_wider_bounds` pinning a subsonic case
(`M_rel ≈ 0.6`) to its current converged value — the axial-invisibility proof for G.

#### Step G2 — widen the bracket, all six sites  *(commit 11)*

`compressor_math.py:329`, `:336`, `:346` (rotor `M_rel`) **and** `:149`, `:156`, `:166` (stator
`M_guess`, absolute Mach — see §3.1 correction) — introduce **one** module-level constant so the six
cannot drift apart again:

```python
# Mach search bracket shared by rotor_calc (M_rel) and stator_calc (absolute M). The upper
# bound is NOT a choke limit: choke is Ma_m = 1 on the MERIDIONAL Mach, and a centrifugal exit
# routinely runs M_rel > 1 unchoked (docs/PHYSICS-RULES.md rule 5). 2.5 brackets any real
# impeller inducer (M_rel ~ 1.0-1.2) with margin; the T >= T0R guard at :258 (rotor) and the
# T0_local >= T_local structure of stator_calc reject unphysical iterates.
MACH_SEARCH_BOUNDS = (0.01, 2.5)
```

and use `bounds=MACH_SEARCH_BOUNDS` at all six call sites. If a supersonic stator exit is judged
genuinely out of scope for this PR, that must be a stated decision, not a silent omission — see the
correction in §3.1.

**Green after:** both G1 tests. **Stays green:** all 136 existing tests; and the subsonic pin
proves a subsonic root converges to the identical value — `minimize_scalar(method="bounded")` on a
unimodal residual finds the same interior minimum regardless of how far away the upper bound is.

#### Step G3 — make boundary-parking loud  *(commit 12)*

The real defect is silence, not the number 1.0. In `solve_massflow_for_current_loss` (`:328`), after
`res = minimize_scalar(...)`, warn if the solution sits on either bound **or** if the residual is
not small:

```python
if not np.isclose(res.x, M_REL_SEARCH_BOUNDS, rtol=1e-3).any() is False:  # on a bound
    warnings.warn(f"rotor M_rel search parked on bound {res.x}: no mass-flow root in bracket")
```
(write it cleanly; the point is the warning, not this line)

Add `test_rotor_warns_when_massflow_root_is_outside_the_bracket` — set an impossible area and
assert `pytest.warns(UserWarning)`. Per docs/PHYSICS-RULES.md: *"A correlation outside its fitted range is an
error, not an extrapolation. Guard and warn."*

### 3.3 Regression argument (G)

- Widening a `bounded` bracket cannot move an **interior** minimum. Every currently-converging
  subsonic case has its root strictly inside (0.01, 1) and is therefore unchanged — pinned by
  `test_subsonic_rotor_solution_is_unchanged_by_wider_bounds`.
- The only solutions that move are those that were **parked on the M_rel = 1 boundary**, i.e. those
  that were **never converged in the first place**. Changing a wrong answer to a right one is the
  point.
- Purely axial rotors run M_rel < 1 at the meanline; no axial result is affected. (An axial fan
  with a transonic tip would also have been mis-solved by the old bound — another instance of the
  same silent failure, and another reason G3's warning matters.)
- Zero impact on `turbodesign/centrifugal/` (its solver is separate).

---

## 4. Commit sequence

| # | commit | files |
|---|---|---|
| 1 | `test(compressor): pin Vm^2 == Vx^2 + Vr^2 at phi != 0 (RED)` | `tests/unit/test_upstream_compressor_math.py` |
| 2 | `fix(compressor): Vr from Vm, not W (compressor_math.py:261)` | `turbodesign/compressor_math.py:261-265` |
| 3 | `test(compressor): pin V and W triangle closures` | test file |
| 4 | `test(areas): characterise CURRENT band areas before fixing (golden)` | `tests/unit/test_upstream_areas_characterisation.py`, `pyproject.toml` |
| 5 | `test(areas): analytic frustum, sign, refinement, continuity, scaling (RED)` | `tests/unit/test_upstream_areas.py` |
| 6 | `fix(areas): frustum band area via Pappus; delete the axial branch (flow_math.py:31-41)` | `turbodesign/flow_math.py` |
| 7 | `fix(areas): same in Passage.get_area (passage.py:151-173)` | `turbodesign/passage.py` |
| 8 | `refactor(areas): single band_area helper; remove 3rd and 4th copies (inlet.py:186-220)` | `turbodesign/inlet.py`, `turbodesign/flow_math.py` |
| 9 | `test(areas): re-baseline goldens; record axial deltas` | tests + this doc + `docs/centrifugal/00-root-cause-analysis.md` |
| 10 | `test(compressor): pin transonic M_rel unreachable + silent residual (RED)` | test file |
| 11 | `fix(compressor): widen Mach search bracket to 2.5 at all SIX sites (:329,:336,:346 rotor; :149,:156,:166 stator)` | `turbodesign/compressor_math.py` |
| 12 | `fix(compressor): warn when the M_rel search parks on a bound` | `turbodesign/compressor_math.py` + test |

**Ordering constraint:** F0 (commit 4) must land before F2 (commit 6). E and G are independent of F
and of each other; commits 1–3 and 10–12 may be reordered freely.

## 5. Tests that must stay green throughout

Run `uv run pytest -q` after **every** commit. Baseline: **136 passed**.

- `tests/unit/test_geometry.py`
- `tests/unit/test_gas_model.py`
- `tests/unit/test_slice1_impeller.py`
- `tests/unit/test_slice2_slip.py`
- `tests/unit/test_slice3_internal_loss.py`
- `tests/unit/test_slice4_parasitic_loss.py`
- `tests/unit/test_slice5_full_loss_set.py`
- `tests/oracle/test_hecc_oracle.py`

All eight exercise `turbodesign.centrifugal` only. **If any of them moves during F2–F4, the
centrifugal module's isolation from `flow_math` has been broken — stop and investigate; do not
re-baseline.**
