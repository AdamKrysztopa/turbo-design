# Acceptance Criteria — what "close enough" means, and why

**Date:** 2026-07-11
**Status:** Active
**Applies to:** every test in `tests/`, every row in `VALIDATION_RESULTS.md`

---

## The problem this solves

Tolerances were being chosen ad hoc — `1e-6` here, `rel=0.02` there, `abs=0.15` somewhere
else — with no stated rationale. That is how a validation suite rots: tolerances drift upward
one commit at a time until nothing is actually being checked, and everything is green.

**Every tolerance in this project belongs to exactly one of four tiers, and the tier
determines the number.** If you cannot say which tier a tolerance is in, you do not yet
understand what you are testing.

---

## Tier A — Exact identities. Tolerance: **machine precision** (`rel ≤ 1e-9`)

These are **mathematical consequences**, not physical approximations. They are true by
construction, to the last bit. **Any** drift is a bug.

| Identity | Where |
|---|---|
| `cp = γR/(γ−1)` and `cp/R = γ/(γ−1)` | gas model |
| `Vm² = Vx² + Vr²` | velocity triangles |
| `I = h + W²/2 − U²/2` conserved across a rotor | rothalpy |
| `Δs = 0` across a **lossless** component | entropy |
| `Δs ≥ 0` across **any** component | 2nd law |
| `area = 2πr·b·(1−B)` vs exact frustum geometry | geometry |
| `A > 0` for any physical cut | geometry |
| Reduces to the closed-form axial solution when `φ=0, U₁=U₂` | regression guard |

**Do not widen a Tier-A tolerance to make a test pass.** A Tier-A failure means the physics is
wrong, not that the tolerance is tight.

### Worked example: why this tier is strict even when the error is tiny

The Slice 1 spec gave `cp=1005, γ=1.4, R=287`. These over-determine the gas and violate
`cp = γR/(γ−1)` by **0.05%**. A *lossless* impeller then generated `Δs = +0.185 J/(kg·K)`.

Is that bad? **Numerically, no:**

- pressure error: **0.064%**
- on PR = 4.685: **0.003 absolute**
- against a Tier-C band of **±0.15** — i.e. **50× smaller than the tolerance we validate at.**

So why fix it? **Because `Δs = 0` is a tripwire, and tolerating 0.185 disarms it.** To let that
error pass we would set the entropy tolerance to ~0.2 — and a *real* entropy bug of 0.15 would
then hide inside the slop, undetected. We would have traded a machine-precision bug detector
for nothing, since deriving γ from (cp, R) costs zero.

**The magnitude was irrelevant. The lost diagnostic was not.** That is the whole rationale for
Tier A: these identities are the instruments we detect real bugs with, and an instrument with a
0.2 dead-zone cannot see a 0.15 fault.

---

## Tier B — Numerical convergence. Tolerance: **`residual < 1e-8`**

Solver behaviour, not physics.

| Criterion | Value |
|---|---|
| Continuity residual per station | `< 1e-8` (relative) |
| Global residual norm | `< 1e-8` |
| Max iterations before **raising** | 200 |

**Never converge on "it stopped changing."** Upstream's test is
`abs((err − prev_err)/max(err,1e-6)) ≤ 0.05` (`compressor_spool.py:497`) — that measures
**stalling**, not convergence, and will exit after two passes with a large residual. Converge on
the residual itself, and **raise** rather than silently return an unconverged answer.

---

## Tier C — Validation against measured rig data

This is where the real question lives: *how close must we be to a real machine?*

### The floor: rig measurement uncertainty

**We cannot validate tighter than the rig can measure.** Claiming ±0.1% agreement against an
instrument with ±0.5% uncertainty is meaningless. Typical compressor-rig uncertainties:

| Quantity | Typical rig uncertainty |
|---|---|
| Total pressure ratio | ±0.5 – 1.0% |
| Adiabatic efficiency | ±0.5 – 1.0 points |
| Mass flow | ±0.5% |
| Flow angle (probe) | ±1 – 2° |

⚠️ **ACTION:** the HECC-specific uncertainties are in the Medic report / Harrison TM and have
**not yet been extracted**. Until they are, the bands below are engineering judgement, not
traceable. This is an open item, flagged rather than hidden.

### The bands

| Quantity | Band | Rationale |
|---|---|---|
| **Total pressure ratio** | **±0.15 absolute** (±3.2% at PR 4.685) | ~3–6× rig uncertainty. A meanline code is a *1D* model of a 3D machine; this is the standard expectation for meanline work, not a precision claim. |
| **Polytropic efficiency** | **±2.0 points** | ~2–4× rig uncertainty. Below this, loss-correlation scatter dominates. |
| **Work factor ψ** | **±0.03** (±3.7% at 0.81) | ψ is a direct slip consequence — the tightest *physics* claim we make, because slip models are good to a few percent. |
| **Choke mass flow** | **±3%** | Set by throat-area and blockage uncertainty. |
| **Surge mass flow** | **±8%** | Surge is a *stability* limit; meanline criteria are crude. An honest band. |
| **Flow angle (swirl)** | **±3°** | ~2× probe uncertainty. |
| **Station total pressure** | **±3%** | Station data is a stronger test than map endpoints — it cannot be passed by compensating errors. |

### Tier C rules

1. **Compare against MEASURED data, never design intent.** HECC's measured exit swirl is
   **34.3°** against a design intent of **14°**. A model "predicting" 14° is matching the
   *intent*, not the machine. (CC3's published PR = 4.0 / η ≥ 86% are **design intent** — they
   are not a validation target.)
2. **Never compare against CFD and call it validation.** HECC's Appendix A tables A.3/A.16/A.17
   span 85–105% Nc but are **CFD**, and they over-predict (PR 4.83 / η 86% vs measured
   4.68 / 82.2%). Calibrating to them tunes our code to someone else's error.
3. **PR, η and ψ must be right SIMULTANEOUSLY.** They are not independent. Matching one by
   breaking another is not a pass — it is a compensating error. (The original failure had ψ
   *19% high* while PR was *36% low*; either number alone looks like a tuning problem, and only
   together do they reveal that work was being destroyed.)
4. **One coefficient set, all machines.** A band this wide is only meaningful if the
   coefficients are frozen across every rig. Per-machine retuning makes any tolerance passable.

---

## Tier D — Digitized (not tabulated) data. Tolerance: **widened by the digitizing error**

| Method | Added uncertainty |
|---|---|
| Vector extraction from the PDF content stream | ±2% |
| Raster / pixel digitizing | ±3–5% |

Digitized rows carry a `method` column. **Never present digitized data as tabulated.** When a
test compares against a digitized curve, its band is the Tier-C band **plus** the digitizing
error, and the test must say so.

---

## The rule that ties it together

> **A tolerance may only be widened with a written reason, in the same commit, naming the tier.**

Silent tolerance inflation is the single most common way a validation suite goes from
*meaningful* to *decorative*. If a test needs a wider band, that is a finding — write it down.

And the corollary, from `03-validation-matrix.md`:

> **Failures are reported, not tuned away.** HECC's work factor (0.81) is outside the range the
> published correlations were fitted to, and its own design CFD missed measured efficiency by
> 2.7 points. **CC3 can only FAIL or be INCONCLUSIVE, never PASS** — its uncertainty band is
> SCALED from HECC, and `docs/paper/01-uncertainty.md` rule 2 forbids a SCALED band from ever
> buying a pass, only from judging whether a miss is significant. A CC3 miss smaller than
> HECC's is still a physics-regime finding, not a bug to coefficient-fit.

---

## Open items

- [ ] **Extract the HECC-specific measurement uncertainties** from the Medic report / Harrison
      TM. Until then the Tier-C bands are engineering judgement, not traceable to the rig.
- [ ] Record the digitizing uncertainty per curve once the digitizer lands.
