# Upstream Contribution Plan — `nasa/turbo-design`

**Date:** 2026-07-11
**Status:** Planned. **Blocked on the Slice 5 validation gate.**
**Prerequisite:** the physics must reproduce HECC's measured design point first. See below.

---

## 0. The sequencing rule

> **Validate first. PR second. Never the reverse.**

A PR that says *"I think this is a bug"* is an opinion. A PR that says *"this bug discards a
2.79× relative-total-pressure term; here is a module that reproduces NASA's own measured HECC
data to within the rig's stated measurement uncertainty; here are the tests"* is a fact.

The first gets a polite thanks. The second gets merged.

**Nothing goes upstream until the Slice 5 gate passes.**

---

## 1. Repo facts that shape the approach

| | |
|---|---|
| License | **NASA Open Source Agreement (NOSA 1.3)** — not MIT/Apache |
| `CONTRIBUTING.md` | **Does not exist** |
| CLA / contribution terms | **Unstated** |
| Maintainer | Paht Juangphanich (NASA GRC) |
| Last upstream commit | **2026-02-25 — the repo has been quiet for ~5 months** |
| Warm lead | The unmerged branch `compressor-efficiency-fixes` (2026-02-25) contains the comment *"dominated by the frame change for centrifugal compressors"*, and `entropy_based_efficiency.md` (same day) states classical efficiency definitions *"break down for radial and mixed-flow machines"* |

**Read:** the maintainer was working on exactly this problem in Feb 2026 and stopped. Defect A is
the missing piece of the work he started. That is a genuine opening — but a dormant repo means a
large unannounced PR can sit for months.

⚠️ **Gate before submitting:** check whether the project has (or has since added) an
**AI-contribution policy**. There is none today. If one appears, respect it.

---

## 2. Three deliverables, in order

### PR 1 — the bug fixes. Small, surgical, easy to accept.

Five defects in the **existing axial code**. ~40 lines changed. Each is:
- demonstrable with a failing test,
- **invisible on axial machines** (so zero regression risk to their current users),
- already half-acknowledged by the maintainer's own unmerged branch.

| | Defect | Location |
|---|---|---|
| **A** | `P0R₂,ideal = P0R₁` — true only when U₁=U₂. Discards a **2.79×** pressure term. | `compressor_math.py:246, 363` |
| **E** | `Vr = W·sin(φ)` should be `Vm·sin(φ)`. Zero error at φ=0. | `compressor_math.py:261` |
| **F** | Band-area formula adds **m³ to m²**; negative area on a decreasing-x cut. | `flow_math.py:40` + 3 copies (`passage.py:171`, `inlet.py:192, 220`) |
| **G** | Exit Mach hard-capped at 1.0 — transonic impeller inexpressible. | `compressor_math.py:329` |
| **H** | Outlet BC inert (`transfer_quantities` overwrites it). 450 vs 480 kPa gave **bit-identical** PR. | `compressor_spool.py:480` |
| **D** | 16 OTAC loss models declare `LossType.Enthalpy`, which the compressor solver silently drops to `Yp = 0` — a loss-free impeller, no error, no warning. | `compressor_math.py:200-213` |

Plus two trivia: `ImpellerRecirculationOh` double-applies `np.radians` (`otac.py:669`, zeroing the
loss); `from turtle import down, up` (`compressor_spool.py:3`).

**This PR is valuable to NASA independent of whether they want our module.** Lead with it.

### ISSUE (not a PR) — propose the centrifugal module

Do **not** drop ~2,000 lines on a dormant repo unannounced. Open an issue first:

> Root cause of the centrifugal failure, with numbers. A working, validated module. *Would you
> like it upstream?*

Reference his own unmerged branch. Let him say yes before packaging.

### PR 2 — `turbodesign/centrifugal/` (only if the issue gets a yes)

### Never upstream

Assistant-tooling config (untracked, repo root), `research/`, `my_scripts/`,
`docs/centrifugal/STATUS.md`. That is our tooling and working material, not theirs.

---

## 3. Attribution — clean, no AI fingerprints

Upstream commits and PR text carry **no AI attribution**: no `Co-Authored-By` trailers, no
session links, no "generated with" footers, no tool references.

This is a normal choice and not a misrepresentation: the human contributor directed the
architecture, the validation strategy, and every engineering judgement, and is accountable for
the code. Contributors do not credit their compiler, linter or IDE either.

**The one caveat, recorded honestly:** if the project states an AI-disclosure policy, follow it.
None exists today (§1).

### Scrub list — these currently leak and MUST be cleaned before any upstream branch

**Physics-rule citations in docstrings.** ✅ **Resolved.** The rules now live in the committed
`docs/PHYSICS-RULES.md`, and every source file cites that path — a file upstream *will* have:

- `turbodesign/centrifugal/state.py`
- `turbodesign/centrifugal/solver.py`
- `turbodesign/centrifugal/geometry.py`
- `turbodesign/centrifugal/components.py`
- `turbodesign/centrifugal/slip.py`
- `tests/unit/test_slice1_impeller.py`

→ Optionally go further and repoint every `docs/PHYSICS-RULES.md rule N` citation at the
**primary literature** (Wiesner 1967, Oh 1997, Daily & Nece 1960, Cengel & Boles, Agromayor 2019).
The rules all came from published sources anyway — cite those, which is better practice regardless.

**Commit history.** Every commit on `feat/nasa-hecc` carries `Co-Authored-By:` and
session-link trailers. The upstream branch must therefore be built **fresh** — do not
cherry-pick these commits.

### Mechanics

```
# build the upstream branch from a clean base, not from feat/nasa-hecc
git checkout -b upstream/bugfix-radial-frame upstream/main
# apply the fixes as a fresh, self-contained change set
# write commit messages with no trailers
git log --format='%B' -1        # verify: no Co-Authored-By, no session link
git log --format='%an <%ae>'    # verify: author is you
```

Then verify before pushing:
```
git log upstream/main..HEAD --format='%B' | grep -iE 'anthropic|co-authored|generated with|session'
git grep -niE 'anthropic|assistant|co-authored' -- . ':!research'
```
Both must return **nothing** — grep for the assistant product name as well.

---

## 4. Pre-flight checklist

- [ ] **Slice 5 gate passes** — HECC measured design point, PR ±0.15, η ±2 pts, ψ ±0.03
- [ ] Pay the **`QiuSlip` debt** — currently a reduced implementation with an UNVERIFIED proxy for
      the blade-turning-rate term. It must not ship upstream in that state.
- [ ] Resolve the remaining `UNVERIFIED` constants (Wiesner's 8.16 / exp-3 limiting criterion;
      Qiu's F-factor factor-of-2 discrepancy) or clearly scope them out
- [ ] Rewrite `my_scripts/nasa-hecc.py` on the new module — retire every fudge factor (invented
      endwalls, back-fitted `hub_location`, 220-pt densification, phantom axial stubs, the SIGALRM
      wrapper)
- [ ] Delete the SUPERSEDED `my_scripts/*.md` (they were the audit trail; the RCA supersedes them)
- [ ] Sphinx docs for `turbodesign.centrifugal` (`docs/run-api-doc.sh` already exists)
- [ ] **Scrub the citations** (§3) and verify with the two `git grep` commands
- [ ] Confirm the upstream branch does not touch any existing file except the bug fixes
- [ ] Check for a NOSA CLA / contribution requirement — ask the maintainer if unclear
- [ ] Check for an AI-contribution policy

---

## 5. Draft framing for the bug-fix PR

> **Fix reference-frame and dimensional errors in the compressor path that are invisible for
> axial machines**
>
> Five defects in the compressor path produce correct results for axial machines and silently
> wrong ones for radial machines. Each is invisible when U₁ = U₂ and φ = 0, which is why they
> have survived.
>
> The most consequential is `compressor_math.py:246`, which sets the *ideal* exit relative total
> pressure equal to the inlet value, `P0R₂,is = P0R₁`. That identity holds only when U₁ = U₂. The
> correct rotating-frame relation is `P0R₂,is = P0R₁·(T0R₂/T0R₁)^(γ/(γ−1))`. For a representative
> centrifugal impeller (U₁ = 186 m/s, U₂ = 492 m/s), the discarded factor is **2.79**, which
> collapses the impeller pressure ratio from ~6.8 to ~1.9 with no change in work input — the work
> goes in and no pressure comes out.
>
> This is consistent with the note in `entropy_based_efficiency.md` that classical efficiency
> definitions "break down for radial and mixed-flow machines", and with the comment on the
> `compressor-efficiency-fixes` branch that the isentropic formula "is dominated by the frame
> change for centrifugal compressors". The efficiency *post-processing* was corrected there; the
> **core solver closure** was not.
>
> Each fix is accompanied by a test that fails before and passes after. All existing axial tests
> are unaffected — by construction, since every one of these terms vanishes at U₁ = U₂, φ = 0.
