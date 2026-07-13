# The axial upstream PR — design

**Date:** 2026-07-13
**Status:** approved in shape; Phase 0 authorised
**Target:** `nasa/turbo-design` (`upstream`), one PR, plus a message to the author
**Supersedes the strategy in:** `docs/axial-upstream/04-pr-strategy.md` (two PRs → one)
**Baseline:** `upstream/main` = `4018a6c`. **Not** `2b5fe8d`, which the axial plan names and which was
already 19 commits stale on the day it was written.

---

## 0. Why this document exists, when a 2 706-line plan already does

`docs/axial-upstream/` (five documents, 2026-07-11) catalogues the defects, cites every line, and
proposes a fix for each. It is good work and this design keeps almost all of its technical content.

**But it cannot be shipped as written, and the reason is not a difference of opinion — it is that
the plan has drifted against itself in four places in two days, and nothing could catch it.**

| # | The drift | Where |
|---|---|---|
| 1 | **Defect A's headline delta is stated twice, with the signs flipped and the magnitudes different.** `−1.67 % hub / +1.38 % shroud` vs `+1.57 % hub / −1.92 % shroud`. | `00-baseline.md:128` vs `:323` and `01-defect-A-and-D.md:147` |
| 2 | **Two different fixtures are both called "Mattingly 9.1", pinning two different pressure ratios** — `1.3019754226013789` (a hand-built meanline reconstruction that exists nowhere) and `1.3360587343032544` (the real `example9.1.py`). | `03-defect-H-and-minors.md:130` vs `00-baseline.md:212` |
| 3 | **The plan's control case is not a control.** It designates `example9.1.py` "the clean isentropic axial baseline" that Defect A cannot move, on the claim that it is a single-streamline meanline case. It is not: `CompressorSpool` defaults to `num_streamlines = 3` (`compressor_spool.py:71`) and 9.1 never overrides it, while its annulus contracts (`h1 > h2 > h3` at constant `rmean`, `example9.1.py:44-45`). **Defect A moves 9.1 too.** The no-op guard in step A2 is built on a case that is not a no-op. | `01-defect-A-and-D.md:70-74`, `:156` |
| 4 | **The baseline SHA was stale when asserted.** The plan says `main == upstream/main` at `2b5fe8d`, "confirmed identical". Four upstream PRs merged 2026-07-06 — five days earlier. `main` was never re-fetched after the original clone. | `00-baseline.md:4` |

Plus two claims that would have gone to NASA and cost us the reviewer:

- **"CI never imports the library" is false.** `docs/conf.py:43` does `import turbodesign` for Sphinx
  autodoc. The true claim is narrower and still damning: CI imports the package, but never runs a
  solve or executes one assertion.
- **"Four examples call `adjust_streamlines()` with the wrong arity" is imprecise.** Those four never
  call it. They inherit `adjust_streamlines = True` (`turbine_spool.py:103`) and hit the
  three-arg/two-arg mismatch inside `turbine_spool.py:511` and `:710`. The defect is real; the
  sentence describing it is not.

**Every one of these is a number or a claim that was typed by hand and guarded by nothing.** That is
the same disease the centrifugal paper had, and it has a known cure: *no number is ever typed — it is
generated from a solve and guarded by a red test.* The centrifugal work found four wrong published
numbers that way, three of which were faithful transcriptions of errors in the sources. Applying that
machinery to the axial work is Phase 0, and it comes before any fix.

---

## 1. What we are shipping

**One PR** to `nasa/turbo-design`, patching all seven defects, behind a regression net that does not
currently exist. **Plus a message to the author.**

The single-PR decision is the user's, made with the cost stated: Defect H alone is 120–200 lines of
solver architecture, and three of the fixes change numbers. The PR is therefore large, and its
credibility has to be carried by proof and validation rather than by smallness.

### The three constraints (user, verbatim in spirit)

1. **As little code change as possible.** Every fix is minimal-diff. Where a fix can be a *question*
   instead of a patch, we still patch it — but we say what we changed and why, and we never
   opportunistically refactor.
2. **Prove it makes sense.** Every defect must have an argument a reviewer can verify **without
   trusting us and without holding any source**. See §3 — all seven do.
3. **Validation.** Every fix must be checked against something that is not the library. See §4.

---

## 2. The defects — the shipping list

Line numbers re-verified against `upstream/main` = `4018a6c` on 2026-07-13. All still accurate; the
19 new upstream commits touch none of the six defect files.

| ID | Defect | Site(s) | Moves axial numbers? |
|---|---|---|---|
| **F** | Band area adds m³ to m² | `flow_math.py:40`, `passage.py:171`, `inlet.py:192`, `inlet.py:220` | **YES** |
| **A** | Ideal `P0R₂ = P0R₁` — true iff `U₁ = U₂` | `compressor_math.py:246`, `:363` | **YES** |
| **E** | `Vr = W·sin φ`, should be `Vm·sin φ` | `compressor_math.py:261` | no (`φ ≡ 0` axially) |
| **G** | Mach search bracket hard-capped at 1.0 | `compressor_math.py:149, 156, 166, 329, 336, 346` — **six sites, not one** | no (never binding) |
| **D** | `LossType.Enthalpy` → silent `Yp = 0`; 16 OTAC models dead | `compressor_math.py:200-213`, `:47-60` | no (control-flow proof) |
| **J** | Blade count valid at one station, used at another | `otac.py:398` + the `splitter_le` family split | no (dead today; **D's fix arms it**) |
| **H** | Outlet BC inert — the outlet is written to, never read | `compressor_spool.py:480` | **YES** |

**Plus the five minors** (`03-defect-H-and-minors.md`): the stray `turtle` import (**two** files, not
one — `compressor_spool.py:3`, `turbine_spool.py:6`; `turtle` imports `tkinter` and **raises on a
headless machine**); `ImpellerRecirculationOh`'s double-`np.radians` (`otac.py:669`, a 219 764×
error, inert only because D makes it unreachable); the `Inlet` isentropic factor of 2
(`inlet.py:120,121,128,133`); `DiffusionLoss`'s division by a `1e-6` floor for stators
(`diffusion.py:48,54` — **behaviour-changing**, pins every stator at `Yp = 0.08`, totally insensitive
to loading); and the `Outlet.__dict__` wipe (`outlet.py:82`).

**Plus non-idempotence** (unlettered in doc 03; "Defect I" elsewhere): `flow_math.py:132` writes
`row.P0_ratio`, `compressor_math.py:217` reads it back. `solve()` twice gives `PR = 1.302 → 2.009 →
2.029`. Consequence, and it is the sharpest single line in the whole analysis:
**`solve_massflow_for_pressure_ratio` calls `solve()` inside `minimize_scalar`'s objective — that
optimiser is not currently solving the problem it claims to solve.**

### Couplings that constrain the order

- **D arms J.** Every `otac.py` model is unreachable today (`LossType.Enthalpy ⇒ Yp = 0`), which is
  the *only* reason J is not producing wrong numbers. Wiring D makes J fire. **D and J land together
  or not at all.** Likewise Minor 1 (Oh's double-radians): fixing D without it would swap a
  structural zero for an arithmetic one — *a defect made reachable but not made correct is more
  dangerous than one that is unreachable, because reachability is what people check.*
- **H requires Minor 3 and non-idempotence first.** The `Outlet` must still hold its BC when the
  residual is evaluated, and the root-find's iterations would otherwise corrupt each other exactly
  as the double-solve does.

---

## 3. The proof layer — why a reviewer need not trust us

**Nothing in this PR depends on a source we do not hold.** That is a deliberate design property and
it is the PR's whole credibility strategy.

| Defect | The argument | What it costs the reviewer |
|---|---|---|
| **F** | **Dimensional.** `S/2·dx²` is m·m² = **m³**; `r·dx` is m·m = **m²**. The formula adds a cubic metre to a square metre. | Ten seconds. No physics. |
| **F** (fix) | **Pappus's centroid theorem.** The band swept by a straight meridional segment is a conical frustum: `A = 2π·r̄·L` with `r̄ = (r₁+r₂)/2`, `L = √(dx²+dr²)` ⇒ **`A = π(r₁+r₂)√(dx²+dr²)`**. Reduces to `π(r₂²−r₁²)` at `dx = 0` and to `2πrb` at `dr = 0`. One formula, valid at any φ. | Three lines of geometry. |
| **A** | **The function contradicts itself, in adjacent lines, in its own comment.** `compressor_math.py:249` computes `T0R₂` *from rothalpy, using the local `U = ω·r`* — the comment says so: `# Use rothalpy conservation: I = Cp*T0R - U^2/2 = const across rotor`. Line `:246` then sets ideal `P0R₂ = P0R₁`. **Both can be true only if `U₂ = U₁`.** | `grep`. No trust in us. |
| **E** | **The file's own convention.** 10 of the 11 sites that build `Vr` from `φ` use `Vm·sin φ` (`:85`, `:177`, `:365`, `inlet.py:175`, `radeq.py:61`, `turbine_math.py` ×5). Exactly one uses `W`. And `W` carries the tangential component, so `V = √(Vr²+Vt²+Vx²)` at `:267` **double-counts it**. | `grep`. |
| **G** | **A `bounded` search cannot move an interior minimum.** Widening the bracket changes only solutions that were *parked on the boundary* — i.e. never converged. | Optimiser semantics. |
| **D** | **Control flow.** Every axial loss model in the repo declares `LossType.Pressure`, caught by the first `if` at `:200`, which we do not touch. The new `Enthalpy` branch is **unreachable** from any axial case. Bit-identical, and not as a matter of physics. | Reading one `if`. |
| **J** | **`otac.py` contradicts itself.** Four classes discount the blade count for splitters (`mean_blades = Z/2 + (Z/2)(1−splitter_le)`); two use `number_of_blades` **raw** against the inlet tip radius and only toggle a scalar. One family is wrong. | `grep`, one minute. |
| **H** | **A measurement.** Outlet `P0` at 1.3× and 1.8× `P01` returns a **bit-identical** `PR`. The BC is provably inert. | Run it. |
| **Idempotence** | **A measurement.** `solve()` twice, same object, `PR` walks 1.302 → 2.009. | Run it. |

**Consequence for the framing:** the PR leads with **F**, because it is the only defect that needs no
turbomachinery knowledge at all. It is the credibility anchor. **A** follows, framed not as an
outside critique but as *the completion of work a NASA engineer already started* — their own unmerged
`compressor-efficiency-fixes` branch carries the comment **"dominated by the frame change for
centrifugal compressors"** at `flow_math.py:150`.

---

## 4. The validation layer — an oracle per defect

**Rule inherited from the centrifugal work: a code that agrees with itself is not validated.** Each
fix is checked against something that is not `turbodesign`.

| Defect | Independent oracle |
|---|---|
| **F** | Pappus, closed form — **and** an independent numerical quadrature of the surface of revolution. Agreement to machine precision. **The test case is a CONE.** The buggy formula is *exact* when `dr = 0`, so **a cylinder test passes green against the bug**: necessary, not sufficient. |
| **A** | Set `Yp = 0`. The answer is then pure thermodynamics — `P0R₂,is/P0R₁ = (T0R₂/T0R₁)^(γ/(γ−1))` — with nothing to argue about. |
| **E** | The velocity triangle must close: `V² = Vm² + Vt²` and `W² = Vm² + Wt²`. An identity, not a correlation. If it still fails after the fix, **there is a second defect and it gets reported, not patched.** |
| **G** | Assert the optimiser's solution is **interior**. This is also how we **delete the magic number** — see §5. |
| **D** | Currency defined once and cited: `Δh [J/kg] → ds = Δh/T` (Denton, ASME 93-GT-435 §2). A stub loss returning a known `Δh` must produce a known `entropy_rise`. |
| **J** | The two `splitter_le` families must agree on the same input. Today they cannot. |
| **H / idempotence** | `solve()` twice must be **bit-identical**. The test *is* the oracle. |

### The limit we state out loud, in the PR

**We cannot claim the fixed solver is correct — only that seven defects are gone.** End-to-end
validation would need Mattingly's published answer for example 9.2, and **we do not hold the book**
(`research/papers/` has no Mattingly; NASA SP-36, the other obvious axial reference, is a corrupt
zero-page download). Each fix is validated against an analytic oracle; the *solver* is not validated
against an independent solution. Saying so costs us nothing and is the difference between a
contributor and a drive-by.

**Acquisition item (not a blocker):** Mattingly, *Elements of Propulsion*, examples 9.1/9.2. If we
get it, the PR gains an end-to-end check. If we do not, the PR still stands.

---

## 5. Corrections to the plan's own proposed fixes

Three of the plan's fixes are wrong or under-specified. They do not ship as written.

**F — the slope fix is incomplete.** The plan proposes redefining `S = dr/dx`. That repairs the
*dimensional* half only: since `C·dx = sign(dx)·L`, a cut ordered with decreasing `x` still returns a
**negative area**. It recovers ±(★), not (★). **The fix deletes the axial/radial branch entirely** and
computes Pappus directly. This also kills two secondary defects the plan noticed but did not fold in:
the branch threshold is inconsistent across the four sites (`1e-5` vs `1e-12`), and two of the sites
choose the branch from the **whole cut** but apply it **per segment**.

> And the branch itself is a bug independent of the formula: at the guard boundary, **a 2 µm change in
> a coordinate moves the computed area by −16.7 %.** One formula, valid at any φ. Never branch on
> "does this station look axial."

**G — `2.5` is a magic number.** The plan proposes `MACH_SEARCH_BOUNDS = (0.01, 2.5)`, asserted to
"bracket any real impeller inducer with margin", with **no derivation and no measurement**. That
violates our own rule. **Instead: raise when the optimum parks on the boundary.** It needs no
constant, it converts a silently-wrong converged-looking answer into an error, and it is a strictly
stronger fix. (The plan's own words: *"the real defect is silence, not the number 1.0."*)

**Minor 4 — patching the `/2` is not the fix.** Two of the four lines (`inlet.py:121`, `:128`) execute
**unconditionally**: `:121` overwrites the user's supplied static temperature, and `:128` corrupts `T`
*before* `:131` uses `T` to compute `T0` — so `T0` itself is corrupted. **The `T` assignment must move
into the `else` branch**, not merely have its arithmetic corrected.

**And one claim must never reach NASA.** The plan's D-fix rationale originally said *"`turbine_math.py:73-74`
already does this — mirror it."* **It is false.** Line 74 is a docstring inside a post-processing
function that never calls `row.loss_function`. The real dispatch is `turbine_spool.py:626-645`, and
even that is the wrong template, because the currencies differ: the turbine's Enthalpy loss returns an
**efficiency** (~0.89) or a **ΔT₀ in K**, while OTAC's returns **Δh in J/kg** (~10³–10⁴). Feeding
15 000 J/kg into code expecting 0.89 is garbage in silence — *precisely the class of failure Defect D
is.* The compressor branch defines its own currency, and reuses `compressor_math`'s **own**
Polytropic/Entropy objective idiom (`:333-352`).

---

## 6. Phases

### Phase 0 — the generator, the oracle, and the truth (NO library changes)

**This is the phase that makes everything after it trustworthy, and it is where the four drifts in §0
die.**

1. **`my_scripts/axial_numbers.py`** — every number the PR will state, **generated** from a solve
   against pristine `upstream/main` in a detached worktree. Emits a machine-readable file. **No number
   is ever typed.**
2. **`tests/axial/test_axial_numbers.py`** — the guard. A number typed into a doc, a commit message,
   or the PR body that does not resolve to a generated value is a **red test**. This is
   `test_paper_numbers.py`, pointed at the axial core.
3. **Resolve the fixture collision.** One fixture per real example script. Delete the phantom
   `build_mattingly_9_1()` meanline reconstruction; it corresponds to no example.
4. **Settle Defect A's delta.** Regenerate it. Publish one number with one sign. Retract the other in
   writing.
5. **Re-verify the control case.** `example9.1.py` runs 3 streamlines with a contracting annulus, so
   **A moves it**. Establish what the true no-op control is — most likely a hand-built constant-radius
   row, which must then be labelled as a synthetic control and not as "the Mattingly baseline".
6. **The analytic oracles** (§4), each as a standalone test that does not import the solver: Pappus vs
   quadrature; the isentropic relative-frame identity; the triangle-closure identity.

**Exit criterion:** every number in `docs/axial-upstream/` either resolves to a generated value or is
deleted. The four drifts are closed, in writing, with the wrong versions **retracted, not silently
corrected**.

### Phase 1 — the characterisation net (still no library changes)

Pin the current, **defective** behaviour of every example that runs, against `4018a6c`:

- `mattingly-axial-compressor/example9.1.py` and `example9.2.py` (`compressor_math`) — **per
  streamline, never meanline.** The meanline is exactly where Defect A hides (`r₂/r₁ = 1.000`); a
  meanline-only golden would miss it entirely.
- `EEE-HPT/eee_hpt.py` (`turbine_math`, `radeq`) — prefer the converged spool state over the
  optimiser's bookkeeping, which is brittle. `@pytest.mark.slow` (7.6 s).
- `radial-turbine/radial_turbine-1D.py` — **pinned because we expect it to move.** It hits the
  defect-F branch 64 times, at φ up to 89.96°.

Add `pytest` and a `tests/` package (upstream has neither), and **a CI job** — the existing workflow
builds Sphinx docs and runs no assertion.

**A named risk:** if the baseline does not reproduce on the unmodified tree, the case is not
deterministic and nothing downstream is trustworthy. Stop and report.

### Phase 2 — the fixes, in strictly increasing risk

`turtle` (×2) → Oh's radians → `Inlet` isentropic → **E** → **G** → **D + J + parasitic guard** →
**F** → **A** → `DiffusionLoss` → `Outlet` identity → non-idempotence → **H** (7a refactor / 7b total-P
/ 7c static-P).

Each behaviour-changing commit **updates the goldens it moves, in the same commit, with the delta in
the message.** Never a silent re-baseline.

**The step that matters most is the smallest:** an unhandled loss type must **raise**, not silently
return `Yp = 0`; and the four parasitic models must **refuse** to be a pressure loss (`η = (Δh_Euler −
Δh_int)/(Δh_Euler + Δh_par)` — parasitic belongs in the *denominator*, and `compressor_math` has no
denominator term). That single change converts a whole class of silent failure into a startup error,
and it is the one fix that stands **even if NASA declines every other**.

### Phase 3 — pre-registration

Before each behaviour-changing fix: the **predicted delta** and its **falsifier**, in writing, before
the run. Then run. **Misses are reported, not re-rounded.** Three of the four claims the centrifugal
paper had to retract died exactly here — and the retraction is what made the paper credible.

### Phase 4 — the PR, and the message to the author

**Framing (unchanged from the plan, which got this right):**
- Lead with the dimensional bug. It is verifiable in ten seconds with no centrifugal context.
- **Never mention centrifugal machines or HECC.** The moment it reads as "we need this for our thing"
  it becomes a feature request. It is not one. Every defect is a defect *for their axial users*, and
  we have the numbers.
- **Lead with what we are giving.** The harness is the first regression net this library has ever had.
- **Own every delta.** Volunteer "this changes your turbine areas by up to 16 %" before being asked.
- **Disclose the AI tooling**, unprompted, in one line. There is no policy; there will be one day.
- **NOSA 1.3.** No CLA bot, no signing mechanism — so volunteer the originality affirmation in the PR
  body rather than wait to be asked.
- **Do not add ourselves to the Contributors table.** Offer; let the maintainer decide.

**Revised read on the maintainer — the plan is wrong here and it matters.** It says *"the repo has
been quiet since February; expect slow review."* **False.** Four external PRs merged **2026-07-06**,
all from one outside contributor, all of them our exact class of defect: *restore dropped exponents in
TD2 Reynolds and K&O shock-loss corrections*; *warn on out-of-range clamping in LossInterp*; *harden
`compute_gas_constants`*. The maintainer is actively merging outside bug fixes, **and one of those PRs
enforces the very doctrine we are arguing for** — a correlation outside its fitted range must warn,
not silently extrapolate. That is the precedent to cite, and it is a far warmer room than the plan
assumed.

---

## 7. Branch mechanics

Cut from `main` (= `upstream/main` = `4018a6c`), **never** from `feat/nasa-hecc` — that branch carries
the centrifugal module, which must not leak into the PR.

The internal plans must not ship. `docs/axial-upstream/` goes into `.git/info/exclude` (a local-only
exclude — `.gitignore` would itself be a committed file).

**Guard, run before every push. Both must print nothing:**

```bash
git diff --stat upstream/main...HEAD -- docs/axial-upstream/
git diff --name-only upstream/main...HEAD | grep -E 'centrifugal|my_scripts|research|docs/'
```

---

## 8. Done means

- Every number in the PR resolves to a generated value. No typed numbers anywhere.
- Every defect has a proof a reviewer can check **without holding any source**.
- Every fix has an oracle that is not `turbodesign`.
- Every behaviour-changing commit states its delta and re-baselines its own goldens.
- The limit — *"seven defects removed; the solver is not thereby validated"* — is stated **in the PR**,
  not discovered by a reviewer.
- The four drifts of §0 are retracted in writing.

---

## 9. Open items

- **Mattingly is not on the shelf.** Acquisition would upgrade the PR from "defects removed" to
  "validated end-to-end". Not a blocker.
- **`turbine_math.py:232` carries the same Defect-A closure.** Explicitly out of scope, zero test
  coverage. **File it as an issue; do not touch it in this PR.**
- **`ImpellerRecirculationAungier` (`otac.py:590`) was never audited** for the same double-`radians`
  pattern as `ImpellerRecirculationOh`. Check it in Phase 2.
- **`DiffusionLoss`'s replacement needs a real solidity.** `row.pitch_to_chord` is set only when
  `num_blades` **and** `chord` are both present. Behaviour when absent is **undecided** —
  recommendation is **raise**, not a default.
- **The `P0_ratio` drift arithmetic is empirical, not derived.** The fix removes the feedback path
  regardless and the idempotence test pins it, but we cannot yet *explain* 1.302 → 2.009.
- **Report the 18 broken examples as a separate issue** — after the PR lands. Free goodwill.
- **Upstream's new `radial-equilibrium-derivation.md` and GT2026 paper are unread.** They may bear
  directly on the area formula and the relative-frame argument. **Read before writing to the author.**
