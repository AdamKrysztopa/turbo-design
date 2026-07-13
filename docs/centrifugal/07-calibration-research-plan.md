# Research Plan — Model-to-Measurement Transfer Functions

**Date:** 2026-07-11
**Status:** Proposed. **Research and data collection only. NO CODE.**
**Prerequisite:** the physics must be correct first (`00-root-cause-analysis.md`). This plan is
about the *residual* gap, not the bugs.

---

## 1. The idea

> Validate against many machines. Where the model systematically deviates from measurement,
> derive a **transfer function** that maps model → reality, as a function of physical parameters.

This is legitimate, and it is what the field actually does:

- **Oh, Yoon & Chung (1997)** is not a derivation. It is a **selection** over a database — they
  chose the best-performing combination of published correlations by testing against measurements.
- **Kovář et al. (2021)** brute-forced **all 4,608 combinations** of candidate loss models against
  Eckardt's rotors and published the winner (set No. 2137).
- Every industrial meanline code carries per-loss calibration factors fitted to a proprietary
  database. This is normal engineering.

So the question is not *"is calibration allowed?"* It is *"what makes calibration honest?"*

---

## 2. The trap — and it is the SAME trap that killed the previous attempt

The previous HECC effort tuned loss coefficients toward PR = 4.68 while a **2.79× discarded
pressure term** sat untouched. The coefficients were absorbing a *bug*. The model looked
calibrated and was catastrophically wrong.

A transfer function is a **more sophisticated version of exactly that risk.** With ~10 loss
correlations plus a slip model, and only a handful of validation machines, you can fit *anything*.

**Three rules make it science instead of curve-fitting. All three are non-negotiable.**

### RULE 1 — Hold out. Always.

> **Fit on N−1 machines. Validate on the machine you left out. Rotate.** (Leave-one-out
> cross-validation.)

If you fit on HECC and report agreement with HECC, **you have measured nothing except your own
flexibility.** The number that matters is the error on machines the fit has *never seen*.

**Report both:** in-sample error AND out-of-sample error. If out-of-sample is much worse, the
transfer function is memorising, not modelling.

### RULE 2 — The correction must be a FUNCTION OF PHYSICS, never a per-machine constant.

| Legitimate | Illegitimate |
|---|---|
| `Cf_correction = f(Re)` | `Cf_correction = 1.14 for HECC` |
| `k_recirc = f(ψ)` | `k_recirc = 2.3 because that makes it fit` |
| `slip_correction = f(Z_eff, β₂b)` | a per-machine slip factor |

A per-machine constant carries **zero** predictive power and cannot be tested. It is the tuning
trap in a lab coat.

### RULE 3 — Fix the physics BEFORE fitting the residual.

A transfer function fitted over a **bug** encodes the bug and makes it permanent — and worse,
makes it invisible, because the model now "agrees with data."

**Gate: the physics must pass on at least one machine with published coefficients and NO
correction before any transfer function is fitted.** Otherwise we are calibrating over an
unknown error.

---

## 3. Why this specific project needs it

The residual gap has a **known physical structure** — this is not a blind fit:

| Axis | Range across our machines | Why it should matter |
|---|---|---|
| **Work factor ψ** | CC3 **0.60** → HECC **0.81** | Published correlations were fitted around ψ ≈ 0.6. HECC is an extrapolation. **This is the prime suspect.** |
| **Reynolds number** | rig-dependent (HECC runs 25% below standard day) | Every skin-friction correlation is Re-dependent |
| **Tip Mach / M_rel,inducer** | 0.85 (CC3) → >1 (SRV2) | Shock losses switch on |
| **Specific speed Ns** | varies | Classic correlating parameter |
| **Backsweep** | 0° (Eckardt O) → 52° (SRV2) | Slip and loading |
| **Splitters** | none (Eckardt) → 15+15 (HECC, CC3) | Z_eff, blade loading |

**The hypothesis worth testing:** *the loss correlations degrade predictably with work factor,
and a ψ-dependent correction recovers the accuracy.*

That is a **falsifiable, physically-motivated claim** — not a fudge. If it holds across held-out
machines, it is a real finding worth publishing. If it doesn't, we report that too.

---

## 4. Data collection — the real bottleneck

**With 5 machines you cannot fit a multi-parameter transfer function.** You would overfit
immediately. This is the hard constraint on the whole idea, and the data hunt is therefore the
main work.

### What we have

| | Geometry | Map | ψ |
|---|---|---|---|
| HECC | ✅ (DI; AM locked) | ✅ 7 speeds | 0.81 |
| CC3 | ✅ | ✅ design speed | 0.60 |
| SRV2 | ✅ | ⚠️ digitized, 3 speeds | — |
| Eckardt O/A | ❌ unverified | ⚠️ | — |
| RadiVer | 🔒 license | 🔒 | — |

**Realistically 3 usable machines.** Not enough. **We need 10–15.**

### The hunt — what to look for

A machine qualifies **only** if it has BOTH:
1. **Meanline geometry**: r₁ₕ, r₁ₛ, r₂, b₂, Z, Z_splitter, β₂b, β₁ₛ, tip clearance
2. **Measured performance**: at minimum a design point; ideally a map

### Candidate sources to sweep

- **NASA NTRS** (open): the low-speed centrifugal compressor (LSCC); Krain; older NACA/NASA
  centrifugal rigs (1950s–70s — often fully documented AND fully public, and frequently overlooked)
- **DLR**: SRV2 family, Radiver
- **ASME Turbo Expo**: open-access and preprint versions
- **University theses**: often contain the full geometry table that the paper omits — a
  systematically underrated source
- **sCO₂ compressors** (Sandia, etc.) — different gas, tests the EOS seam
- **Turbocharger literature**: maps are plentiful, geometry rarely public — usually disqualifies
- **Open datasets / code repos**: `radcomp` (MIT) and similar may ship validation cases with data

### Deliverables of the data hunt

- `research/notes/08-machine-database.md` — one row per candidate: geometry completeness, map
  availability, ψ, Ns, Re, Mach, backsweep, splitters, source, licence, **and an honest
  "usable / partial / no" verdict**
- A **coverage plot**: ψ vs Ns vs Re. **Gaps in coverage are gaps in what the transfer function
  can be trusted to predict.** A fit calibrated only at ψ ∈ [0.6, 0.8] must not be applied at 0.95.

---

## 5. Candidate transfer-function forms (brainstorm)

Ordered from most defensible to least. **Prefer the top.**

### 5.1 Model SELECTION, not parameter fitting ⭐ most defensible

Kovář et al.'s approach. Don't fit multipliers — **choose which published correlation to use**, per loss
category, per regime. Far fewer degrees of freedom, so far harder to overfit. Every candidate is
already a published, physically-derived model.

> "For ψ > 0.75, Aungier's blade-loading loss outperforms Coppage's."

That is a *finding*, not a fudge.

### 5.2 Single physically-motivated correction per loss category

`Δh_i_corrected = Δh_i · f_i(Π)` where Π is a **dimensionless group** and `f_i` is **monotone and
smooth** with **1–2 parameters max**.

Constraints, to keep it honest:
- `f_i(Π_nominal) = 1` — no correction in the regime where the correlation was fitted. **Enforce
  this.** It guarantees we do not silently degrade the cases that already work.
- Correction magnitude must be **reported**, always. *"Needs a 2.4× multiplier"* is not a success —
  it is a finding that the loss model is wrong, and it should be reported as such.

### 5.3 A single global efficiency/PR correction ⚠️ weak

`η_corrected = η_model + Δ(ψ, Re)`. Easy, and almost useless: it tells you nothing about *which*
physics is wrong, and it cannot extrapolate.

### 5.4 Machine-learning surrogate ❌ reject

With ~10 machines this is fantasy. It would fit noise, be uninterpretable, and provide no physical
insight. **Do not.**

---

## 6. Research questions (what we actually want to learn)

1. **Does prediction error correlate with work factor?** Plot (model − measured) vs ψ across all
   machines. **If there is no trend, the ψ hypothesis is dead** and we should say so.
2. **Which loss category carries the error?** With the internal/parasitic split we can attribute:
   if ψ is right but PR is low, the error is in **internal** losses; if PR is right but ψ is high,
   it is in **parasitic**. **This decomposition is the sharpest diagnostic we have** — and it only
   exists because we separated the two.
3. **Is the Reynolds correction sufficient?** Are the existing Re terms in Jansen/Galvas adequate,
   or does a residual Re trend remain after applying them?
4. **Does a jet/wake (two-zone) model remove the ψ trend?** If the high-ψ error is really an exit
   flow-structure effect, the **Japikse two-zone model** may fix it *physically* — and then no
   transfer function is needed at all. **Test this BEFORE fitting anything.**
5. **How does the error behave off-design?** Design-point agreement can be luck. Speedline *shape*
   is the real test.

---

## 7. The honest risk, stated plainly

> **This is the most dangerous thing in the project.**

A transfer function fitted with enough freedom will match anything. It will look like success. It
will be presented in a report with excellent agreement plots. And it may encode a bug, an
extrapolation error, or pure noise.

**The three defences:**
1. **Holdout.** Out-of-sample error is the only number that means anything.
2. **Physical form.** A correction that is a function of ψ and Re can be *falsified* on a new
   machine. A per-machine constant cannot.
3. **Fix the physics first.** Question 4 above (two-zone jet/wake) may dissolve the whole problem.
   **Try the physics before reaching for a fit.**

And the calibration point that keeps everything honest:

> **HECC's own 3D CFD missed measured efficiency by 2.7 points.** If our 1D meanline, after
> fitting, reports 0.3-point agreement across all machines — **we have fooled ourselves.** That
> result would be too good to be true, and the correct response is suspicion, not celebration.

---

## 8. Sequencing

| | | Blocks? |
|---|---|---|
| 1 | Finish the physics (slices 5–8) | — |
| 2 | **B1 Reynolds** + **B2 As-Manufactured geometry** — solve the *right problem* first | Config errors would be absorbed into the fit and made permanent |
| 3 | **Deep research: the machine database** (§4) | The whole idea is impossible below ~10 machines |
| 4 | **Try physics before fitting**: Japikse two-zone (§6 Q4) | May dissolve the ψ gap entirely |
| 5 | Model *selection* study (§5.1) | Fewest degrees of freedom |
| 6 | Only then: fitted corrections (§5.2), **with leave-one-out** | — |

**Step 2 is not optional.** Fitting a transfer function while we are solving at the wrong Reynolds
number and against the wrong geometry variant would bake both errors permanently into the
correction — and they would then be invisible forever.
