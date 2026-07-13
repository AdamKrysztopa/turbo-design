# The axial upstream PR — design

**Date:** 2026-07-13
**Status:** approved in shape; Phase 0 authorised
**Target:** `nasa/turbo-design` (`upstream`), **two PRs**, plus a message to the author
**Supersedes the strategy in:** `docs/axial-upstream/04-pr-strategy.md`
**Baseline:** `upstream/main` = `4018a6c`. **Not** `2b5fe8d`, which the axial plan names and which was
already 19 commits stale on the day it was written.

> **The split is NOT the one the old plan drew.** It is not safe-vs-unsafe. It is
> **"code his validated cases never run"** vs **"code they do."** See §1 and §A — that distinction is
> a fact about *his* repo, established by reading his paper and his merge history, not a guess about
> his temperament.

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

## A. What upstream has actually published — read this before writing a line

Read on 2026-07-13: `radial-equilibrium-derivation.md` (new), the GT2026-175147 paper
(`TurboDesign3_Final_v20`), the `compressor-efficiency-fixes` branch, and every open/merged PR.
**Nothing contradicts our defect claims. Three are corroborated by NASA's own new material.** But
four things change how we write them up, and one changes the plan.

### A.1 — Someone already filed our area fix. It has been open for 3.5 months.

**PR #27** (`QU01`, 2026-03-26, **still open**): *"Fix two critical bugs in centrifugal compressor
solver (radial area + massflow sign)"*. It proposes **Pappus, identical to ours**:

```python
dl = np.sqrt(dx**2 + dr**2)
streamline_area[j] = sign * np.pi * (row.r[j] + row.r[j - 1]) * dl
```

His reported symptom — *"unrealistically low pressure ratios (~2.2–2.4 instead of the physically
expected ~4–5)"* — is **the same signature as our HECC low-PR finding.** The maintainer replied once,
2026-04-15: *"i need to carefully review this."* Nothing since.

**We do not claim novelty on F, and we cite #27.** A second, fully independent party deriving the same
formula from the same bug is the strongest corroboration our credibility anchor could have. Filing a
duplicate without acknowledging it would look careless.

### A.2 — Defect A is a PUBLISHED ASSUMPTION, not a slip

The paper, Appendix A **Eq 29c**, states it outright: in the relative frame *"the relative total
temperature is also conserved"*, and in the Loss section, *"in the rotor (in the relative frame), no
work is done, so **T02R = T03R**."* `compressor_math.py:246` is a **faithful implementation of Eq 29c.**

Calling it "a bug" reads as not having read the paper. **The report is:**

> **Eq 29c contradicts the paper's own Eq 21.** Two paragraphs earlier the paper states
> `I = H₀ᵣ − U²/2` and *"Conservation of Rothalpy is assumed across all blade rows."* Rothalpy
> conservation **implies** `T0R` changes when `U` changes. Both cannot hold. And the code says so
> itself — `compressor_math.py:246` assumes `T0R₂ = T0R₁`, while `:249`, **three lines later**,
> computes `T0R` *from rothalpy, with the local `U`.*

`T0R` constant is true **iff U₁ = U₂** — which is exactly the assumption that fails on the radial
machines the paper's own entropy-efficiency section (Eq 27a/b/c) was written to serve.

### A.3 — Defect D's framing invites a one-line rebuttal. Fix the wording.

The paper describes a **deliberate** design: *"A single-objective optimization loop then adjusts the
pressure loss to match the efficiency predicted by the enthalpy-based loss model."* So an
Enthalpy-typed loss is *supposed* to be consumed through that loop.

Our current wording ("the enum is wrong", CLAUDE.md) earns the reply *"that's not a bug, read
§Loss Models."* **The true claim is narrower and survives intact:**

> **The compressor spool never implements the enthalpy→pressure optimisation loop that the turbine
> spool implements.** `turbine_spool.py:626-645` has it. `compressor_math.py:200-213` has no
> `Enthalpy` branch at all, so the loss function is never called and `Yp` is silently `0`.

**Action: correct CLAUDE.md and `docs/centrifugal/00-root-cause-analysis.md` before the PR.**

### A.4 — Defect E is now indefensible for them, and that is a gift

Upstream's **brand-new** `radial-equilibrium-derivation.md` (§11 Closure, and the §13 code-mapping
table) states `Vr = Vm·sin φ`. Their own new derivation doc agrees with us **against their own
`compressor_math.py:261`** — which still says `W_local * np.sin(row.phi)`, while line `:85` of the
same file already says `Vm_local`. Report it flatly; no argument is needed.

### A.5 — Not one validated case exercises the compressor path

The paper validates **two cases, both turbines** (EEE 2-stage HPT; an internal radial turbine), and
**both with the loss coefficient prescribed from CFD, not predicted** — `Yp = 0.136`, marked
"prescribed". The paper's own words: *"Turbo-Design currently does not implement accurate loss models
so to compare; we calculate the Total Pressure Loss in CFD … and apply it for each row."*

And the **conclusion**, verbatim:

> *"While the current Turbo Design tool offers a solid foundation, it lacks integrated loss models
> tailored to specific turbomachinery stages, and **currently does not support compressor design —
> both axial and radial** — which is a key area for future development."*

The title is **"PART I. TURBINES"**. A Part II on compressors is clearly intended.

**This is the single most useful fact we have.** We are not reporting *"your validated feature is
broken."* We are reporting *"the path you have already flagged as unsupported has specific, locatable
defects — here they are, with tests."* That is a friendly contribution to their Part II, and it should
be pitched that way.

### A.6 — How the maintainer actually behaves

Sole maintainer: **Paht Juangphanich** (`@pjuangph`, NASA Glenn). The paper closes: *"If you find any
issues or want any features, please submit a GitHub issue and your comments will be addressed."*

| Observation | Evidence | Consequence for us |
|---|---|---|
| **He merges outside fixes fast.** | All four `lucas-nicol` PRs (#30–#33) merged 2026-07-06, 12 days after filing. | The room is warm. The old plan's "quiet since February, expect slow review" is **false**. |
| **He merges them with ZERO review.** | No review comments on any of the four. And **PR #28 was merged unread**: `otac.py` on that branch **does not parse** (`np.as.array`, `np.Flange`). | **There is no reviewer backstop. A wrong PR from us WILL land.** The burden of correctness is entirely ours. |
| **He stalls on anything that could move his validated numbers.** | The four merged PRs are all *local* loss-correlation fixes. **PR #27 — which touches the shared `flow_math.py` — has sat for 3.5 months.** | **This is the discriminator, and it dictates the split.** |
| **The pattern that gets merged:** narrow, single-defect, **primary-source citation**, honest about missing regression data. | #30 cites SP-290 p.62 and `td2-2.f` line 2771; #31 cites Craig–Cox Fig 5's axis label. | **Copy that structure.** It is 4-for-4 with this maintainer. |

---

## 1. What we are shipping

**Two PRs**, plus a message to the author. **The split is drawn at: does his validated code run this
line?**

| | **PR 1 — the compressor path** | **PR 2 — the shared flow path** |
|---|---|---|
| Contents | harness + CI + **A, E, G, D+J** | **F** + the minors + non-idempotence + **H**, and a supporting review of **#27** |
| Touches | `compressor_math.py` only | `flow_math.py`, `passage.py`, `inlet.py`, `outlet.py`, `compressor_spool.py` |
| Regression risk to his **validated** cases | **ZERO** — both validated cases are turbines, and neither runs `compressor_math.py` (§A.5) | **Real** — `compute_streamline_areas` is shared with `turbine_math.py:306` and reached by `turbine_spool.py` via `compute_massflow` |
| Corroboration | **his own new derivation doc** (E), **his own Eq 21** (A) | **PR #27**, independently derived |
| What it needs to merge | a reviewer to read two adjacent lines | **axial-turbine regression baselines** — or it sits next to #27 forever |

**Why not one PR (the earlier decision, revised on evidence):** bundling A/E/G/D — which are provable,
corroborated by NASA's own documents, and cannot regress a single validated case — behind the shared
area change means the easy wins get parked behind **the exact thing he has demonstrably stalled on
since March**. Do not let the unarguable wait on the arguable.

**PR 2 is not "later, maybe".** It carries F, which is the defect that matters most and the one an
independent party already found. It ships with the EEE-HPT regression baselines built from the
boundary conditions in **his own paper (Table 1)**, so that the question he stalled on for 3.5
months — *"what does this do to my turbines?"* — is answered in the PR body before he asks it.

**Cost of PR 2, stated plainly:** Defect H alone is 120–200 lines of solver architecture, and three of
its fixes change numbers. That is why it is second, not first.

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

**PR 1 (compressor path only — cannot regress a validated case):**
`turtle` (×2) → Oh's radians → **E** → **G** → **D + J + parasitic guard** → **A**.

**PR 2 (shared flow path — ships with the EEE-HPT baselines):**
`Inlet` isentropic → **F** → `DiffusionLoss` → `Outlet` identity → non-idempotence → **H**
(7a refactor / 7b total-P / 7c static-P).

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

### Phase 4 — PR 1, then PR 2, and the message to the author

**Framing:**
- **Pitch it as input to their Part II.** The paper's conclusion already says the compressor path is
  unsupported and is "a key area for future development" (§A.5). We are not attacking a validated
  feature; we are handing them defects, with tests, in a path they have already flagged. Say so.
- **Lead each PR with the argument the reviewer can check without trusting us** — for PR 1, that
  `:246` and `:249` contradict each other; for PR 2, that the formula adds m³ to m².
- **Never mention centrifugal machines or HECC.** The moment it reads as "we need this for our thing"
  it becomes a feature request. It is not one. Every defect is a defect *for their own users*.
- **Cite their own documents back to them.** Their new `radial-equilibrium-derivation.md` for E; their
  Eq 21 for A. This is the completion of work they started, not an outside critique.
- **Cite PR #27** in PR 2 and support it explicitly. Do not duplicate it silently.
- **Copy the structure that is 4-for-4 with this maintainer** (§A.6): narrow, single-defect commits,
  each with a primary-source citation, and honest about what we could not measure.
- **Own every delta.** Volunteer "this changes your turbine areas by up to 16 %" before being asked.
- **Do not add ourselves to the Contributors table.** Offer; let the maintainer decide.

> **CLAUDE INCOGNITO — a standing constraint on everything upstream-facing.**
> No AI attribution on anything that goes to `nasa/turbo-design`: **no `Co-Authored-By` trailer on any
> commit on the PR branch**, no tooling-disclosure line in the PR body, the issues, or the message to
> the author. The PR branch is cut fresh from `main`, so it is clean from its first commit.
>
> **The boundary, stated once so it is never in doubt:** silence is permitted where nothing requires
> disclosure. **An affirmative denial is not.** If the maintainer asks directly, or if the NOSA 1.3
> originality affirmation must be signed, the author answers it truthfully and in his own name. We do
> not write a false statement into a PR body, a commit message, or an email.
>
> **And the reason this matters more here than anywhere else (§A.6): there is no reviewer backstop.**
> He merged a PR whose `otac.py` does not parse. Whatever we send, lands. The correctness of every
> claim is ours alone to guarantee — which is exactly what Phase 0 is for.

**NOSA 1.3.** No `LICENSE` file, no CLA bot, no signing mechanism — the licence is a README link only.
There is nothing to sign and nothing will block the PR mechanically.

**And the thing we must not get wrong (§A.6): there is no reviewer backstop.** He merged a PR whose
`otac.py` **does not parse**. Whatever we send, lands. Every claim in Phase 3 must be pre-registered
and every number generated, not because a reviewer will catch us, but because **nobody will.**

### Phase 5 — the message to the author

One message, to `@pjuangph`. It is not a PR description. Its content:
1. Thanks — and the specific thing we used (the entropy-efficiency note; the new radeq derivation).
2. The two PRs, one sentence each, in his terms: *"neither touches a line your EEE or radial-turbine
   cases execute"* (PR 1) / *"this one does, and here are the baselines"* (PR 2).
3. **PR #27 is correct and has been open since March.** Say so plainly; it costs us nothing and it is
   true.
4. **`otac.py` on `compressor-efficiency-fixes` does not parse** — PR #28 introduced `np.as.array`,
   `np.Flange`, `def __init__(Flange)`. That is almost certainly why the branch never merged.
   **Tell him privately and gently.** It is the single most useful thing we can give him today and it
   costs us nothing.
5. Offer the harness as a standing contribution, whatever he does with the fixes.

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

- **Correct our own documents first.** CLAUDE.md and `docs/centrifugal/00-root-cause-analysis.md`
  state Defect D in a form the paper rebuts (§A.3). Fix the wording **before** the PR, not after.
  While there: RCA §D says "14 loss models" — it is **16**; and its area error of "−2.2 %" understates
  the defect **~8×** (that figure corresponds to n ≈ 9 streamlines; at n = 2 it is −16.5 %).
- **Read PR #27 in full and verify it against our Pappus oracle** before PR 2 is written. If his fix
  is right, we support it. If his sign convention differs from ours, we reconcile it in the open.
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
