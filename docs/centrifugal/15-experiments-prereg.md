# Pre-registered experiments

**Phase 5 deliverable.** Every candidate from `13-literature-review.md` becomes a **falsifiable
test**: what number moves, in what direction, by how much — and **what result would REFUTE the
hypothesis**. A test that cannot fail is not a test.

**Baseline (frozen, 2026-07-11, backsweep −36.0°, `OhLossSet`, Wiesner, real-gas η):**

| ψ | stage PR_tt | η_poly | choke |
|---|---|---|---|
| 0.8235 (+1.67 %) | **4.9222 (+5.07 %)** | 0.8609 (+0.7 %) | 5.72 kg/s (+9.2 %) |

**NASA measured:** ψ 0.8100 · PR 4.6847 · η 0.8553 · choke 5.24 kg/s.

**The rig floor** (`data/hecc/UNCERTAINTY.md`): PR ±0.16 % (2σ) · η_tt ±1.1 pts · **ψ and η_poly:
NO STATED UNCERTAINTY.** Only PR is falsifiable beyond the instrument. **A prediction about ψ is a
prediction about a number the rig never bounded** — that is stated in every experiment below that
touches it.

---

## E1 — The camberline bug. THE BASELINE MOVES, AND IT MOVES THE WRONG WAY.

**Hypothesis.** `_camberline_length`'s φ is the wrong flow coefficient (`Vm1/U1 = 0.759` where
Gambini & Vellini use the global `φ_t = 0.0608`). The resulting L̃ = 0.522 m is ~1.8× the true blade
length and inflates Jansen skin friction, **masking part of the PR error**.

**Pre-registered prediction.** Replacing L̃ with NASA's measured geometry:

| L̃ | Δh_sf | ψ | **stage PR** |
|---|---|---|---|
| 0.522 m (shipped) | 2 580 J/kg | 0.8235 | **4.9222 (+5.07 %)** |
| **0.2925 m (blade length)** | **1 430** | 0.8281 | **4.9795 (+6.29 %)** |
| 0.2099 m (meridional) | 1 022 | 0.8298 | 4.9999 (+6.73 %) |

**PR gets WORSE by 1.2–1.7 points. ψ gets worse by 0.6–0.8 points.** Skin friction roughly halves.

**REFUTED IF:** PR does **not** rise by ≥1.0 point when L̃ is set to the blade length; or Δh_sf does
not fall by ≥900 J/kg. Either outcome means the loss is not scaling with L̃ as
`Δh_sf = 2·Cf·(L̃/d_h)·W̄²` requires, and the bug is not where we think.

**Why we do it anyway.** It is **true**. And it reveals the real size of the deficit: **≈6–7 kJ/kg,
not 4.75.** Two errors were cancelling; this un-cancels them.

⚠️ **This experiment RESETS the baseline for every experiment below.** It must run **first and
alone**. Any change bundled with it becomes unattributable.

---

## E2 — Entrance diffusion. ⚠️ **THE PREDICTION IS CONVENTION-SENSITIVE. RESULT RECORDED.**

**Hypothesis (as pre-registered).** `W_th := W₁ξ` makes the loss identically zero. Solving the real
throat (Meroni 2018 Eqs. 3–5) makes it live — but it will stay **≈0 at design**, because HECC's
inducer throat is "matched" (`A₁·cos β₁` = 0.02058 vs `A_th` = 0.020525, a 0.3 % difference).
**Refutation bar: >200 J/kg at design.**

### The bar was crossed under the RMS convention. Δh_edf = **248.3 J/kg** at design — but that bar sits INSIDE the convention band, not cleanly past it.

R11 (`docs/centrifugal/20-review-fixes.md`) downgrades an earlier flat "REFUTED" here: under this
codebase's established RMS blade-speed convention the raw term is 309 J/kg (net 248.3 after the
`− Δh_inc` guard); under the ARITHMETIC-MEAN convention that reconstructs this plan's own quoted
numbers almost exactly, the raw term is ≈9 J/kg (net ≈0) — **the null HOLDS** there. The 200 J/kg
bar pre-registered above sits INSIDE that 0–309 J/kg band. The RIGHT convention (RMS) was kept —
it is what every sibling loss in the same closure already reads, not a choice tuned to cross the
bar. See `data/coefficients.md` §3.1 for the full numeric account (canonical — this section and
`tests/unit/test_ledger_truth.py` both point there rather than re-deriving it). What IS robust
regardless of convention: the OFF-DESIGN growth below.

**The prediction was built on inlet velocities that are not the model's.** The brief said
`Vm1 ≈ 152, U1 ≈ 154 m/s`; the converged inlet is **`Vm1 = 139.07`, `U1(RMS) = 183.27 m/s`**. Redone
on the real state:

```
A₁·cos β₁ (relative flow area) = 0.019029 m²
A_th      (NASA Appendix C)    = 0.020525 m²     ⇒ ratio 1.079
```

**The throat is 7.9 % LARGER than the relative flow area — not matched.** The flow genuinely diffuses
LE → throat. `W_th = 202.3 m/s` against `W₁ξ = 230.06`.

| | design | 90 % | 80 % | 70 % |
|---|---|---|---|---|
| Δh_edf | **248.3 J/kg** | 665.7 | 1 155.2 | 1 708.9 |

Stage PR moved **+6.82 % → +6.55 %**.

**What this does and does not overturn.** It refutes *this experiment's* stated mechanism, and it
refutes `13-literature-review.md` §1.1 as originally written. It does **not** change the verdict on
the live question: **248 J/kg against a ≈6–7 kJ/kg deficit is under 4 %.** The term was structurally
dead, it is now live, and it does not close the gap.

> **The lesson is procedural, and it is the expensive kind.** A number I supplied in a research brief,
> unverified, propagated into a literature review, into a pre-registered prediction, and was only
> caught when the code was made to actually compute it. **Verify against the source, not against our
> own summary** — and the summary in question was ours. The implementation refuted the plan, which is
> precisely what implementing a term so it *can* fire is for.

## E3 — Diffuser solidity: a fix that is CAPPED BY MEASUREMENT, not by the residual.

**Hypothesis.** The cascade uses 40 vanes at the LE where only 20 exist (splitter LE at r = 0.2488 m
sits downstream). Solidity is in Lieblein's Df **denominator**, so this **understates** the loading
loss.

**Pre-registered prediction.**

| vane count at LE | σ | Df | Δh_load (pre-feedback) |
|---|---|---|---|
| 40 (shipped) | 1.31 | **1.074** | 7 384 J/kg |
| length-weighted (≈33.4) | 1.10 | 1.13 | 8 220 |
| **20 (main only)** | **0.657** | **1.378** | **12 170** |

Df rises; loading loss rises; stage PR **falls**. The self-limiting feedback (more loss ⇒ lower ρ ⇒
higher V_out ⇒ lower Df) will damp this, so the converged move is **smaller** than the table.

**THE HARD CEILING — and this is what makes it a real test.** NASA **measured** the diffusion
system's total-pressure loss: **7.17 %** (Table A.5). The model currently gives **6.31 %**.

> **REFUTED IF the converged model's diffuser P₀ loss exceeds ~7.2 %.** That is not a tolerance —
> it is the *measurement*. A "fix" that pushes past it is **not fixing the diffuser; it is
> manufacturing a compensating error** to absorb the impeller's excess. **The correct outcome is a
> partial improvement (≈0.9 points of P₀, ~1 270 J/kg) that leaves most of the gap OPEN.**

**Also refuted if:** the model's diffuser-exit flow angle moves away from NASA's measured value, or
the vane-LE incidence departs from the measured −4.4°. Those are independently constrained and must
not be collateral damage.

---

## E4 — Galvas's K_BL = 0.6. A SOURCED correction that makes the answer worse.

**Hypothesis.** Galvas TN D-7487 prescribes **K_BL = 0.6 for splittered impellers** (0.75 is the
*conventional* value). We use 0.75 on a 15+15 machine. The shipped expression — Coppage's Df + the
no-splitter constant + Aungier's fractional Z_eff — **appears in no source.**

**Pre-registered prediction (full coupled re-solves, on E1's corrected baseline):**

| Z | K_BL | Df | ψ | **stage PR** |
|---|---|---|---|---|
| 25.405 | 0.75 (shipped) | 0.5418 | +1.67 % | **+5.07 %** |
| 15 | 0.75 | 0.5708 | +2.10 % | **+4.67 %** |
| 30 | **0.60** | 0.5240 | +1.40 % | **+5.31 %** |
| 15 | **0.60** | 0.5532 | +1.84 % | +4.91 % |

**K_BL = 0.6 lowers Df ⇒ lowers the blade-loading loss ⇒ RAISES PR.** The sourced value moves PR the
**wrong way** (+5.07 → +5.31 %) and ψ the **right way** (+1.67 → +1.40 %).

**REFUTED IF:** PR does not rise when K_BL falls, or ψ does not fall. (The two must move in
*opposite* directions — that is the signature of Df driving one internal and one parasitic loss.
If they move together, our internal/parasitic split is broken.)

**The decision this forces.** There is **no source-traceable (Z, K_BL) pair** for a splittered
impeller in this correlation family — only the bracket `[15, 0.75] … [30, 0.60]`. Across the *whole*
bracket PR moves −0.40/+0.24 points. **This is not the cause and cannot be made into one.** The
change is about **honesty of provenance**, and it will be reported as making agreement worse.

---

## E5 — Qiu with the real dβ/dm: the proxy is wrong-signed, and fixing it is worse.

**Hypothesis.** `Δσ_turn`'s proxy substitutes `tan(β₂b)` for `s₂·(dβ/dm)₂/cos β₂b`, giving **+0.028**
where HECC's S-shaped blade gives **−0.008** (real signed dβ/dm = **−3.5 ± 1.5 rad/m**, from
Appendix C).

**Pre-registered prediction.**

| slip model | σ | ψ | stage PR |
|---|---|---|---|
| Wiesner Z_eff (in use) | 0.9066 | +1.7 % | +5.1 % |
| Qiu **as coded** (proxy) | 0.8854 | −2.2 % | +2.0 % |
| **Qiu FULL, real dβ/dm, Z=30** | **0.9327** | **+6.4 %** | **+8.9 %** |

**The proxy's apparent good behaviour is a COMPENSATING ERROR.** Correcting it makes every number
dramatically worse.

**The falsifiable claim is about the TREND, not the design point:** with dβ/dm < 0, σ must **RISE**
with flow coefficient φ₂ (Qiu §3.2). The proxy makes it **FALL**.

**REFUTED IF:** across a speedline sweep, `dσ/dφ₂ ≤ 0` with the real dβ/dm. That would contradict
Qiu's own stated behaviour and Eckardt rotor A's *measured* slip (which **rises** with φ₂ — the same
S-shaped blade family).

**Do NOT adopt Qiu as the default on the strength of the design point.** It is worse there. It is
adopted, if at all, because it is *right about the trend* — and that is tested on the speedline, not
at a point.

---

## E6 — THE DECISIVE EXPERIMENT: Eckardt rotor O

Full protocol in `14-multi-machine-validation.md`. Restated here because it is the only experiment
that can distinguish **our physics is wrong** from **the rig is wrong**.

**Configuration.** Eckardt O, 14 000 rpm, ṁ = 5.31 kg/s, impeller + vaneless space **only**,
evaluated at **R/R₂ = 1.017** (Eckardt's own plane). Frozen coefficients, committed first.

**Why it discriminates.** Zhang et al. 2021 **validated the very loss-set lineage we implement**
against Eckardt O and A. Independent rig, independent team, independent decade. And Eckardt O has
**high ψ but LOW Mach** — so if the model hits O and misses HECC, **the discriminating variable is
the compressibility regime, not ψ**, which corrects this project's standing narrative.

**Decision threshold: ±3 %** (Eckardt's stated instrument band ±0.5–1.5 % ⊕ digitization ⊕
contour-reconstruction allowance). HECC's impeller-level residual is +4.3–5.1 % — resolvable with
margin.

| ε = model/measured − 1 | conclusion |
|---|---|
| **≥ +3 %** | **Our impeller physics is wrong.** HECC's rig and geometry are **exonerated.** |
| **≤ 1.5 %** | Model is right where the correlations were fitted ⇒ HECC is out of range, **or the rig is biased.** → run CC3 |
| **≤ −3 %** | **The loss set is machine-dependent** ⇒ **falsifies the one-coefficient-set doctrine itself.** |
| 1.5–3 % | underpowered — escalate to Eckardt A and the speedline slope |

**REFUTED IF** the contour-reconstruction sensitivity check shows station quantities moving
**comparably to the decision threshold**. Then the geometry cannot support the conclusion and **we
say so** rather than reporting a number the data does not carry.

---

## The order — and why it is not negotiable

| # | experiment | effect on PR | why here |
|---|---|---|---|
| **1** | **E1 camberline** | **+5.07 → +6.29 %** | **Resets the baseline.** Everything else is measured against it. Must run ALONE. |
| 2 | E2 entrance diffusion | ±0.00 % | A null at design, by prediction. Confirms the throat closure without moving the baseline. |
| 3 | E4 Galvas K_BL | +0.24 % | Provenance. Small, sourced, and worse. |
| 4 | E3 diffuser solidity | **−0.5 to −1.5 %** (capped) | The only one that helps — and it is **capped by NASA's measurement**, not by the residual. |
| 5 | E5 Qiu trend | (speedline only) | Not a design-point adoption. |
| **6** | **E6 Eckardt** | — | **The one that answers the question.** |

**Expected end state after 1–4: PR is roughly +5.0 to +6.0 % — i.e. NO BETTER, and possibly worse,
than where we started.** That is the pre-registered prediction. **Four correct changes, and the gap
does not close.** If it *does* close, something has gone wrong — an offsetting pair has been
introduced — and the burden is on us to find it.

> **The danger to guard against.** E1 makes PR worse by +1.2 pts. E3 makes it better by up to
> −1.5 pts. **Landing them in one commit would look like "no change" and hide both.** They are
> sequenced apart, and each is measured alone.
