# 04 — Upstream PR strategy

**Date:** 2026-07-11
**Target:** `https://github.com/nasa/turbo-design` (remote `upstream`); our fork is `origin`.
**Depends on:** `00-baseline.md` (upstream has **zero** tests; CI builds docs only).

---

## 0. The premise that just died

The plan was going to rest on: *"every defect is invisible on axial ⇒ zero regression risk."*
**That is false.** Measured on upstream `main`:

| Provably safe (φ-gated or pure control flow) | Behaviour-changing on axial |
|---|---|
| **E** — `Vr = W·sin(φ)` → `Vm·sin(φ)`. `φ ≡ 0` *is* the definition of an axial station. | **A** — `P0R₂,ideal = P0R₁`. Vanishing condition is `r₂ == r₁` **per streamline**, not `φ == 0`. Every real annulus contracts ⇒ **+1.57% hub / −1.92% shroud** on NASA's own `example9.2.py`. |
| **G** — choke bound `[0.01, 1]`. Converged axial `M_rel ≈ 0.61–0.65`; bound never active. | **F** — band area adds m³ to m². Guard is on **`dx`**, not `φ`, so any **sloped endwall** takes the buggy branch. `compute_streamline_areas` is shared with `turbine_math.py:306` ⇒ **changes axial turbines, the library's primary use case.** −16.5% @ n=2 streamlines, −8.3% @ n=3, −4.2% @ n=5. |
| **D** — `LossType.Enthalpy` silently → `Yp = 0`. No axial example uses an Enthalpy loss; wiring it is capability-add. | **H** — outlet BC inert. Today 1.3× / 1.6× / 2.0× back-pressure all give **bit-identical** `PR = 1.3360587343032544`. Fixing it makes the BC live ⇒ solutions change. |

**Half the defect set moves axial numbers. We cannot promise "no regression". We can only promise
"here is exactly what moves, and by how much" — and that requires tests upstream does not have.**

---

## 1. Recommendation: **TWO PRs.** Decisively.

And — this is the part that matters — **the split is NOT drawn at safe-vs-unsafe.** It is drawn at:

> **Can the maintainer merge this without re-validating their turbines against CFD/rig data?**

| | PR 1 — *"A regression net, and three fixes that change nothing"* | PR 2 — *"The three fixes that change numbers"* |
|---|---|---|
| Contents | characterization harness + CI job + **E, G, D** + inert minors | **F, A, H** + golden updates |
| Effect on every existing example | **bit-identical. A strict numerical no-op.** | numbers move; each delta quantified |
| What the reviewer must do | read ~40 lines of diff, run `pytest` | **accept a physics argument** and re-validate |
| Merge cost | one sitting | weeks, possibly a rig-data check |

**Why not one PR:** F alone changes axial-turbine areas by 4–16%. That is the library's primary use
case. Bundling it with the harness means the harness — the single most valuable thing we can give this
repo — is held hostage to a discussion about turbine validation. **Do not let the unarguable wait on the
arguable.**

**Why F is in PR 2 and not PR 1, despite being our headline:** it is *dimensionally unarguable* but it is
not *numerically inert*, and PR 1's entire value proposition is that it is inert. Contaminating a
provable no-op with a 16% area change destroys the one claim that makes PR 1 trivially mergeable.

**F still leads the narrative of both PRs.** PR 1's description opens with the m³/m² bug — as the
*motivation for the harness*: *"we found a formula that adds a cubic metre to a square metre; you
currently have no way to tell what fixing it would do to your turbines; this PR builds that way."*
That is a stronger, more honest opener than "here are three invisible fixes", and it earns PR 2.

---

## 2. Branch mechanics

`main` tracks `upstream/main` (verified: same SHA, `2b5fe8d`). **Branch from `main`, never from
`feat/nasa-hecc`** — that branch carries 2 282 lines of centrifugal module that must not leak into the PR.

```bash
cd /Users/adamkrysztopa/projects/aviation/turbo-design
git fetch upstream
git checkout main && git merge --ff-only upstream/main

# PR 1 branch, cut from pristine upstream
git checkout -b fix/axial-core-regression-net main
```

### Pull the plan folder in WITHOUT committing it

`docs/axial-upstream/` is **our internal working material. It must never appear in the PR.**

```bash
# bring the plans into the working tree for reference
git checkout feat/nasa-hecc -- docs/axial-upstream/

# immediately unstage them (checkout -- stages the files!)
git restore --staged docs/axial-upstream/

# and make them locally invisible to git, WITHOUT touching .gitignore
# (.gitignore would itself be a committed file -- use the local-only exclude)
echo 'docs/axial-upstream/' >> .git/info/exclude
```

### The guard — run before every push

```bash
# MUST print nothing. If it prints anything, the plans leaked into the PR.
git diff --stat upstream/main...HEAD -- docs/axial-upstream/

# MUST print nothing: no centrifugal module, no my_scripts, no research
git diff --name-only upstream/main...HEAD | grep -E 'centrifugal|my_scripts|research|docs/centrifugal'
```

Push to `origin`, open the PR against `nasa/turbo-design:main`.

---

## 3. PR 1 — commit sequence

Easiest and safest first; each commit is a failing-test-then-fix pair where a test is meaningful.

| # | Commit | Why it is safe |
|---|---|---|
| 1 | `build: add pytest and a tests/ package` | upstream has **no** test dependency at all. Pure addition. |
| 2 | `test: characterize current axial behaviour (Mattingly 9.1/9.2, EEE-HPT)` | **No library change.** Pins the *current, defective* behaviour to golden values — per-streamline, not meanline (the meanline is exactly where defect A hides). Goldens in `00-baseline.md` §6. |
| 3 | `test: characterize the radial-turbine example` | Pins `radial_turbine-1D.py` **before** F moves it, so PR 2 can show the delta instead of hiding it. |
| 4 | `ci: run pytest on push and pull_request` | The existing workflow builds Sphinx docs and never imports the library. Adds the first real CI job. |
| 5 | `fix(compressor_math): build Vr from Vm, not W` **[E]** | One line, `:261`. Siblings `:85`, `:177`, `:365` **already** use `Vm·sin(φ)` — the fix restores the file's own convention. `φ ≡ 0` on axial ⇒ goldens **bit-identical**. |
| 6 | `fix(compressor_math): bound choke on the meridional Mach number` **[G]** | `:329`, `bounds=[0.01, 1]`. Converged axial `M_rel ≈ 0.63`; the bound is never active ⇒ goldens **bit-identical**. |
| 7 | `fix(compressor_math): dispatch LossType.Enthalpy; raise on unhandled loss type` **[D]** | `:200‑213`. Today an Enthalpy loss silently yields `Yp = 0` — a **loss-free rotor, no error, no warning**. ⚠ **Correction (see `01-defect-A-and-D.md` Finding F1 — this claim was wrong and must not go to NASA):** `turbine_math.py:73-74` is *not* a working reference; it is a docstring inside a post-processing function that never calls `row.loss_function`. The real turbine-side Enthalpy dispatch lives in `turbine_spool.py:626-645` / `:1178-1194`, and even that is not a literal template (different currency — efficiency/ΔT₀ vs OTAC's Δh in J/kg, Finding F2). The fix instead reuses `compressor_math.py`'s own Polytropic/Entropy objective idiom (`:333-342`, `:343-352`). No axial example uses an Enthalpy loss ⇒ goldens **bit-identical**. The `raise` converts silence into a crash. |
| 8 | `fix: <the 5 minors>` | **Only those verified inert against the goldens.** Any minor that moves a number gets bumped to PR 2. |

> ⚠ **Commit 7 (Defect D) ARMS Defect J — see §8.1.** Every `otac.py` model is unreachable today
> (`LossType.Enthalpy` ⇒ `Yp = 0`), which is the only reason Defect J is not currently producing wrong
> numbers. D5 wires the *internal* losses to `Yp`, and `ImpellerIncidenceConrad` is an internal loss.
> **Commit 7 therefore cannot ship without the J fix in the same PR**, or it knowingly converts a dead
> defect into a live one — the exact "swap one silent zero for another" trap this plan refuses elsewhere.
> This does **not** break PR 1's inertness claim (no axial example uses an Enthalpy loss, so the goldens
> stay bit-identical either way); it is a correctness-of-sequencing constraint, not a goldens constraint.

**PR 1's acceptance criterion is mechanical:** commits 5–8 must leave every golden from commits 2–3
**bit-identical**. If one moves, it does not belong in PR 1.

---

## 4. PR 2 — commit sequence

Most-defensible first. Each commit updates the goldens it moves, *in the same commit*, with the delta
stated in the message.

| # | Commit | Delta the reviewer will see |
|---|---|---|
| 1 | `test: add a sloped-endwall axial station` | Exposes F on an axial turbine — the case upstream's own examples happen not to cover. |
| 2 | `fix(flow_math): S is a slope, not a radius difference` **[F]** | `flow_math.py:40` (+ copies at `passage.py:171`, `inlet.py:192,220`). With `S = dr/dx` the expression **collapses exactly to the frustum band area `2π·r_mean·slant`** — which is the proof that slope was the intent. Radial turbine: **−5.92% mean, −12.23% worst**. Axial turbine: scales with streamline count. |
| 3 | `fix(compressor_math): rothalpy-consistent ideal relative total pressure` **[A]** | `:246`, `:363`. `P0R₂,is = P0R₁·(T0R₂/T0R₁)^(γ/(γ−1))`, never `P0R₁`. Mattingly 9.2: **+1.57% hub, −1.92% shroud**. |
| 4 | `fix(compressor_spool): honour the outlet boundary condition` **[H]** | `compressor_spool.py:480`. `transfer_quantities(rows[-2])` overwrites the user's `init_total(P0=…)` every loop. Today back-pressure is **provably inert**; after this it is live. |

**Order rationale:** F first because it is *unarguable* (dimensional). A second because it requires the
maintainer to accept the rothalpy argument — but that argument is already half-made **in their own
repo**: the unmerged branch `compressor-efficiency-fixes` carries the comment *"dominated by the frame
change for centrifugal compressors"*, and `entropy_based_efficiency.md` says classical efficiency
definitions *"break down for radial and mixed-flow machines"*. **Frame A as the completion of work a
NASA engineer already started, not as an outside critique.** H last: it is closest to an API/semantics
change and is the most likely to draw a "that's intentional" response.

---

## 5. How to frame it to NASA

**We are not asking for anything. We found defects in their code and are proposing fixes, in the PR
itself, as commits.** That is the whole posture — note the tense: as of *this* document nothing in
`turbodesign/` has been changed (see `docs/centrifugal/STATUS.md`, "avoided is not fixed"); "fixed" only
becomes true of a given defect once its commit lands inside PR 1 or PR 2, and even then only for the
maintainer's tree, not ours. Concretely:

- **Lead with the dimensional bug.** `S/2 * dx**2` adds m³ to m². A reviewer verifies it in ten seconds
  with no centrifugal context, no physics debate, and no trust in us. It is the credibility anchor.
- **Never mention centrifugal machines or HECC in PR 1.** The moment the PR reads as "we need this for
  our thing", it becomes a feature request. It is not one. Every defect is a defect *for their axial
  users*, and we now have the numbers to prove it (A: 1.9% spanwise; F: 4–16% on turbine areas).
- **Lead with what we're giving, not what's broken.** The harness is a gift: it is the first regression
  net this library has ever had. 18 of their 40 examples are broken on `main` right now — including four
  calling `adjust_streamlines()` with the wrong arity. Say that gently, once, as evidence the net is needed.
- **Own the deltas.** State every number that moves, before being asked. Volunteering "this changes your
  turbine areas by up to 16%" is what separates a contributor from a drive-by.
- **Disclose AI tooling honestly** (see §6).

### Draft PR title (PR 1)

> **Add a regression test net for the axial solvers, and fix three silent defects in the compressor core**

### Draft PR description (PR 1) — 340 words

> **The ten-second version:** `flow_math.py:40` computes a streamtube area as
> `2πC · (S/2 · dx² + r·dx)`, where `S = r[j] - r[j-1]`. The first term is **m·m² = m³**; the second is
> **m·m = m²**. The formula adds a cubic metre to a square metre. It is dimensionally impossible, and it
> has been in the flow path for years.
>
> **This PR does not fix it.** Because when I went to, I found I had no way to tell you what fixing it
> would do to your turbines — `compute_streamline_areas` is shared with `turbine_math.py`, and the
> repository has **no tests**. Not a thin suite: zero. CI builds Sphinx docs and never imports the
> library. Eighteen of the forty example scripts fail on `main` today (four of them call
> `adjust_streamlines()` with the wrong number of arguments), so the examples cannot serve as a net either.
>
> **So this PR builds the net first.**
>
> 1. **Characterization tests** pinning the current behaviour of the three example cases that do run:
>    Mattingly 9.1/9.2 (`compressor_math`) and EEE-HPT (`turbine_math`, `radeq`). Pinned **per
>    streamline**, at `rtol=1e-9`, from the values `main` produces today.
> 2. **A CI job that runs them.**
> 3. **Three fixes that are provable numerical no-ops** — every golden above is bit-identical before and
>    after:
>    - `compressor_math.py:261` builds the radial velocity from the *relative speed* `W` instead of the
>      meridional speed `Vm`. Lines `:85`, `:177` and `:365` already do it correctly; this restores the
>      file's own convention. Invisible wherever `φ = 0`.
>    - `compressor_math.py:329` hard-caps the exit Mach at 1. Never binding on the current cases.
>    - `compressor_math.py:200‑213` silently drops any loss model declaring `LossType.Enthalpy` to
>      `Yp = 0` — **a loss-free rotor, with no error and no warning.** All 16 OTAC compressor models
>      declare it, and the compressor solver has never had a branch for it. This wires one and raises on
>      unhandled loss types.
>
> The area fix, and two further defects that *do* move numbers, follow in a second PR — where, thanks to
> the tests here, you'll be able to see exactly which numbers and by how much.

---

## 6. Contribution requirements — what upstream actually demands

Checked exhaustively on `main`:

| Artefact | Present? |
|---|---|
| `CONTRIBUTING.md` | **No** |
| CLA / DCO / sign-off | **No** — and no CLA bot configured |
| PR template / issue template | **No** |
| `CODE_OF_CONDUCT.md` | **No** |
| `LICENSE` file | **No** — license appears **only** as a README link |
| Stated AI-contribution policy | **No** |

`.github/` contains exactly two files: `workflows/static.yml` and `workflows/README.md`.

**Nothing will block the PR mechanically.** But:

- **License is NOSA 1.3** (NASA Open Source Agreement), not MIT/Apache — declared only via
  `README.md` → `https://opensource.org/licenses/NASA-1.3`. NOSA asks contributors to affirm the
  contribution is their original work and grants the Government a licence to it. **There is no signing
  mechanism on the repo**, so we should **volunteer the affirmation in the PR body** rather than wait to
  be asked. One sentence.
- **No AI-contribution policy exists.** Disclose the tooling honestly and unprompted, in one line. If a
  policy appears later, respect it. Do not hide it and do not make a performance of it.
- **The README has a `Contributors` table** (`Person | Contribution/Role | Dates [| Email]`). Adding
  ourselves is **not** required. **Do not add ourselves.** Offer, and let the maintainer decide.
- The repo has been **quiet since February**. Expect slow review. Small, surgical, and obviously-correct
  beats large and impressive. Do not send PR 2 until PR 1 lands.

---

## 7. Open items

- **OPEN:** the 5 minor defects are not yet enumerated here (owned by the per-defect docs). Each must be
  triaged against the goldens: **inert → PR 1; moves a number → PR 2.**
- **OPEN:** exact golden values for EEE-HPT's converged spool state (currently only the SLSQP `x`/`fun`
  tripwire is pinned; prefer row `P0`/`T0`/`M`/`Yp`).
- **OPEN:** decide whether to also report the 13 genuinely-broken examples as a separate issue. Probably
  yes, *after* PR 1 lands — it is free goodwill and costs us nothing.
- **NAMING:** the non-idempotence defect (`03-defect-H-and-minors.md` §0.2, `flow_math.py:132` write /
  `compressor_math.py:217` read) is **Defect I** in `docs/PHYSICS-RULES.md` and `docs/centrifugal/STATUS.md`,
  but `03-` never gives it that letter. Label it, for consistency with the nine-defect (A–I) count.

---

## 8. Defect J — a blade count valid at ONE station, used at ANOTHER (the "Z_le" class)

**Every citation below re-verified against `git show main:turbodesign/loss/compressor/otac.py`.**

### 8.1 Read this before writing a line of the PR — J is LATENT, and **Defect D's fix ARMS it**

> **All of Defect J is DEAD CODE TODAY.** Every model in `otac.py` declares `LossType.Enthalpy`
> (16 declarations), which the compressor solver does not consume ⇒ `Yp = 0` regardless (that *is*
> Defect D). **J is not producing a wrong number today. It cannot.**
>
> **⚠ But Defect D is in THIS plan, and D5 wires the *internal* losses to `Yp`. `ImpellerIncidenceConrad`
> is an internal loss. So the D fix is exactly what makes J fire for the first time.** D and J are
> **coupled**, and the PR must say so out loud. **Consequence for the §1 split: J cannot trail D into a
> later PR.** Either J lands in the same PR as D, or D's commit knowingly arms a latent defect — which is
> precisely the "swap one silent zero for another" failure this document already refuses at
> `03-defect-H-and-minors.md` Step 2.

**It is SPLITTER-invisible, not axial-invisible.** It vanishes only when there are no splitters, or when
the splitter LE coincides with the main LE. It is **orthogonal to `φ`** — do not file it with E/G, and do
not describe it as axial-invisible.

**Say "diagnosed and proposed", never "fixed".** Zero lines of `turbodesign/` are changed.

### 8.2 J1 — `ImpellerIncidenceConrad` cannot express "blades present at the LE" ✅ *verified*

Class at `otac.py:398`. Conrad's blockage-corrected optimum-incidence angle, `otac.py:433-437`:

```python
area = float(np.pi * (r_tip**2 - r_hub**2))
beta_opt_rad = np.arctan(
    area
    / (area - le_thickness * (r_tip - r_hub) * self.number_of_blades / 2.0)
    * np.tan(np.radians(blade_inlet_angle))
)
```

The **radii are correctly at the inlet** (`:421-422`, `_tip(upstream)` / `_hub(upstream)`). But
`number_of_blades` is a flat constructor arg (`:404`, stored `:413`) with **no way to express "blades
present at the leading edge"**, no docstring naming the station, and no guard.

**The strongest evidence is structural, and it is in the file itself:** `splitter_le` is a declared
parameter of **six** classes (`:228`, `:259`, `:460`, `:505`, `:596`, `:633`) — and is **absent from
`ImpellerIncidenceConrad` (`:398`) entirely.** The class that most needs to know whether the splitters
reach the eye is the one class that cannot be told. **Verdict: wrong-by-design; not currently triggered**
(no live caller supplies a splitter-aware count — because there are no live callers at all, §8.1).

### 8.3 J2 — `otac.py` contradicts *itself* on `splitter_le` ✅ *verified — provable from the file alone*

No primary source is needed for this one, which makes it the right one to lead with.

**Family A — DISCOUNTS the blade count.** Byte-identical in four classes:

```python
mean_blades = self.number_of_blades / 2 + (self.number_of_blades / 2) * (1 - self.splitter_le)
```
`:235` (`ImpellerBladeLoadingAungier`), `:473` (`ImpellerLeakageAungier`), `:518`
(`ImpellerMixingAungier`), `:609` (`ImpellerRecirculationAungier`).

**Family B — uses `number_of_blades` RAW**, multiplied against `r_tip_in` — the **inlet** tip radius —
while `splitter_le` only toggles a scalar constant `Kbl` (0.75 → 0.6):

```python
(self.number_of_blades / np.pi) * (1 - r_tip_in / max(r_exit, 1e-6)) + 2 * r_tip_in / max(r_exit, 1e-6)
```
- `ImpellerBladeLoadingCoppage` — `Kbl` `:271`, `r_tip_in = _tip(upstream)` `:272`, raw count `:275`.
- `ImpellerRecirculationOh` — `Kbl` `:662`, `r_tip_in` `:651`, same raw expression `:665`.

**The same `splitter_le` input therefore produces two structurally different corrections depending on
which class receives it, and the Coppage/Oh family never removes splitter blades from the inlet-anchored
term at all.** One of the two families is wrong. This is a self-inconsistency a reviewer can confirm with
`grep`, in one minute, with no centrifugal expertise and no trust in us.

### 8.4 J3 — `ImpellerClearanceJansen` ⚠ PLAUSIBLE, NOT CONFIRMED — do not upgrade it

Class `:283`. Reads `r_tip_in = _tip(upstream)` (`:303`) and `r_hub_in = _hub(upstream)` (`:304`), and
combines that **inlet** annulus area with an **exit** span `h_exit` (`:300`) against a single flat
`number_of_blades` (`:308-310`). The class has **no `splitter_le` parameter at all** (consistent with the
J1 pattern). **Could not verify against Jansen (1967) without the primary source. Ship it as an open
question to the maintainer, not as a defect claim.**

### 8.5 Magnitude — OUR number, on OUR code. **There is no upstream number to quote.**

**Do not present any of this as a measured upstream error.** No live upstream caller exists (§8.1), so no
upstream number exists. The only measurement is by analogy, from the same formula in
`turbodesign/centrifugal/`, and it must be labelled as such:

| On **our** module | `Z_eff = 25.4` (splitter-aware) | `Z_main = 15` (main blades only) |
|---|---|---|
| inlet blockage | 21.1 % | **12.3 %** |
| `beta_opt` | 52.17° | **49.19°** |
| design incidence | +0.64° | **+3.62°** |
| incidence loss | 2 J/kg | **61 J/kg** |

It **manufactured a spuriously "shockless" design point** — one that would have been written up as a
success. That is the reason this is worth a maintainer's attention even while it is dead code.

### 8.6 The transferable lesson — and it is the same one, a fourth time

**The bug was invisible for exactly as long as the term could not fire.** With `t1 = 0`,
`beta_opt == beta_1b` *identically* — the blade count multiplies a zero, and **nobody can see which count
it is.** `otac.py` is in precisely that state right now, for a different reason (Enthalpy ⇒ `Yp = 0`).

This is the third or fourth instance in this project of the same failure mode: *a model that returns zero
is not "conservative", it is **untestable***. It is the argument for the characterization harness (§3),
stated in the maintainer's own code.

### 8.7 Proposed fix

An explicit **`Z_le` (main blades only)** on the loss state, with `Z` documented as an **exit/passage**
quantity **never to be used at the inlet** — and a `splitter_le` that means the same thing in every class
that accepts it. We have implemented this shape in `turbodesign/centrifugal/`; we propose the same shape
upstream. **Proposed. Not fixed.**
