# The validation matrix — and why it IS the design space

**Supersedes** `03-validation-matrix.md` (aspirational, 5 machines, never run) and extends
`18-multi-machine-campaign.md` with the design-space question.

> ## ⚠️ THREE CLAIMS BELOW ARE SUPERSEDED. `docs/centrifugal/21-prereg.md` IS THE LIVE DOCUMENT.
>
> Read this file for the *reasoning*; take the *facts* from the pre-registration. Sourcing the four
> machines against their primary reports (before anything ran) refuted three things this file asserts:
>
> 1. **§1's LSCC row and §5's "run LSCC first" are DEAD.** LSCC publishes **no measured pressure
>    ratio, efficiency, work, torque or exit flow angle** — Table 1's `1.17` is labelled
>    **"Estimated"**, and the `±0.042 %` band belongs to a *nominal* PR of 1.13 whose measured value
>    is never printed. This file married an estimated value to a measurement band. **The decisive
>    machine is now Eckardt O.** → prereg §9.1, §10.
> 2. **§1's Eckardt rpm "conflict" was never a conflict.** TM-75232 (rotor O only) gives the design
>    point as **18 000 rpm / PR 2.683**; the 14 000 rpm point is a **test speedline** — the one Kovář et al.
>    digitized. Both sources are right; the secondary literature mislabelled a test point. → prereg §9.2.
> 3. **§4's "ψ has NO STATED MEASUREMENT UNCERTAINTY ON ANY MACHINE" is FALSE.** It was superseded
>    the same day by `docs/paper/01-uncertainty.md`, which **derives** ψ = 0.8100 ± 0.0080 (2σ) from
>    HECC's stated ΔT₀. Our ψ error is **1.4× that band — the noise floor. NO CLAIM MAY REST ON ψ.**
>    **Only PR is falsified beyond the instrument (~37×).** → prereg §2.
>
> Also: LUT's `PR 2.34 / η 0.794` are **total-to-STATIC**, not total-to-total (prereg §9.3).

---

## 0. The question this matrix answers

The model is falsified on HECC: **stage PR +5.67 %** after six sourced fixes (it got *worse* —
`17-tdd-plan.md`). Five independent falsifications say nothing in the model can supply the missing
**≈6–7 kJ/kg** of internal loss.

**One machine cannot tell us what kind of error this is.** And *the kind* is what decides whether
this code is a design tool or a curve fit:

| the error is… | consequence for design-space exploration |
|---|---|
| a **constant BIAS** (same sign, same magnitude, everywhere) | ✅ **USABLE.** Gradients are right. It ranks candidates correctly; you calibrate the offset out. |
| a **SLOPE in Mach** (or in loading) | ⚠️ **USABLE ONLY INSIDE A BAND** — and you must state which band. Outside it, the optimizer walks the wrong way. |
| **unpredictable scatter** | ❌ **NOT A MODEL.** It cannot explore anything. |

> **A single design point cannot distinguish a bias from a slope.** That is the entire reason for
> this matrix. **The design space and the validation matrix are the same object.**

---

## 1. The matrix

Axes chosen because they are the axes a designer actually moves: **loading (ψ)** × **Mach** ×
**backsweep** × **splitters** × **diffuser type**.

| # | machine | rig | ψ / PR | **Mach** | backsweep | **splitters** | diffuser | **stated uncertainty** | geometry source | status |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **NASA LSCC** | NASA GRC (low-speed) | PR **1.17** | **0.31 — LOW** | **55°** | **NO** | vaned | ✅ **PR ±0.042 %, ṁ ±0.3 % (95 % CI)** | TM-103710 Table 1 + TM-4481 | **RUN FIRST** |
| 2 | **LUT H₂ rig** | LUT Finland | PR **2.34**, η 0.794 | low | **40°** | 9+9 | ✅ **VANELESS** | ✅ **PR_tt ±0.70 %, η ±0.75 %** | ETC2023-109 Table 1 | **RUN 2nd** |
| 3 | **Eckardt O** | DLR | PR ~2.1* | low | **0° (radial)** | **NO** | ✅ vaneless | ✅ p_t3 ±0.5–1.5 % | Kovář et al. 2021 Table 1 | ⚠️ **rpm conflict** |
| 4 | **Eckardt A** | DLR | PR ~2.1* | low | **30°** | **NO** | ✅ vaneless | (map only) | Kovář et al. 2021 Table 1 | after #3 |
| 5 | **HECC** | NASA GRC CE-18 | **ψ 0.81**, PR 4.68 | **HIGH** | 36° | 15+15 | vaned | ✅ PR ±0.16 % (2σ) | Appendix C | ✅ **running** |
| 6 | **CC3** | **NASA GRC CE-18 — SAME CELL** | ψ ~0.60, PR 4.0 | HIGH | 50° | 15+15 | vaneless **+** vaned | ❌ **NONE STATED** | Kulkarni Table 1 ✅ | after #1 |
| 7 | SRV2 | DLR | PR 6.2 | **TRANSONIC** | 52° | 13+13 | vaned | ❌ NONE | GT2011-46505 Table 1 ✅ | ⚠️ **would confound** |
| 8 | Honeywell SSCC | Purdue | high | high | — | yes | — | ✅ **best budget found** | ❌ **PROPRIETARY** | ❌ **REJECT** |

\* Eckardt's design point is **DISPUTED**: Kovář et al. Table 1 and the secondary literature say **14 000 rpm,
PR ≈ 2.1**; **Eckardt's own dissertation** (TM-75232, which is NASA's translation of it) says **18 000 rpm,
PR 2.68**. **MUST BE RESOLVED BEFORE #3 RUNS.** Validating against the wrong operating point is the
same class of error as the unverified `Vm1 ≈ 152` that refuted experiment E2.

### Coverage — what the matrix actually spans

```
                 LOW MACH                          HIGH MACH
              +---------------------------+---------------------------+
  CONVENTIONAL|  LUT (PR 2.34, vaneless)  |  CC3 (PR 4.0)             |
      LOADING |  Eckardt A (30 deg)       |  [same rig as HECC]       |
              +---------------------------+---------------------------+
         HIGH |  LSCC  (M 0.31, NO split) |  HECC (psi 0.81)          |
      LOADING |  Eckardt O (0 deg, radial)|  SRV2 (transonic - off-grid)|
              +---------------------------+---------------------------+

  backsweep spanned:  0deg -> 30 -> 36 -> 40 -> 50 -> 52 -> 55
  splitters:          4 machines WITHOUT, 4 WITH
  diffuser:           3 VANELESS (impeller in isolation), rest vaned
  rig families:       NASA GRC (LSCC/HECC/CC3) | DLR (Eckardt/SRV2) | LUT
```

---

## 2. What each machine can and CANNOT arbitrate

| machine | tests | **CANNOT test** |
|---|---|---|
| **LSCC** | **Mach** (0.31 vs HECC's transonic) with **no splitter confound** | loading (its PR is only 1.17) |
| **LUT** | the **impeller in isolation** (vaneless — removes our known-bad vaned-diffuser model) | high Mach |
| **Eckardt O/A** | backsweep **0° vs 30°**, at fixed everything-else. **And Kovář et al. fitted this loss set TO them** | rig bias *between* O and A (same DLR rig) |
| **CC3** | the **out-of-range** hypothesis (ψ 0.60 vs HECC's 0.81) at the same high Mach | ❌ **RIG BIAS — shares HECC's test cell and hardware** |
| **SRV2** | nothing cleanly — **no validated shock path**, so a miss could be the missing shock model | anything, until a shock model exists |

---

## 3. The pre-registered design-space question

**Recorded per machine, not just pass/fail:** the signed error in **PR**, **ψ**, **η**, against
**Mach**, **loading**, **backsweep**, and **splitter presence**.

### Pre-registration — write this down before anything runs

**H_bias:** the PR error is a constant offset, ≈ +5.7 %, on every machine.
⇒ **the model is a usable design tool today**, with a stated bias. Gradients trustworthy.

**H_Mach:** the PR error **grows with Mach** — near zero on LSCC/LUT/Eckardt (M ≲ 0.5), large on
HECC/CC3/SRV2.
⇒ **this is the leading hypothesis**, and it has *independent* support: **Harrison, Lou & Key (2021)**
(Purdue dissertation, obtained) find on **five modern high-speed impellers** that **every** slip
model **over-predicts** σ, worst near design speed — and their **one splitter-free machine (Eckardt A)
is the one where Wiesner *under*-predicts.** ⇒ **the effect is Mach-driven, not splitter-driven.**
⇒ the model is usable **inside a Mach band**, and the band must be stated.

**H_loading:** the error grows with ψ (HECC 0.81 vs CC3 0.60).
⇒ the project's *current* standing narrative. **Harrison's data argues against it.**

**H_ours:** the error is present **everywhere, including LSCC and Eckardt** — the machines the
correlations were *fitted to*.
⇒ **the defect is OURS**, a transcription or wiring error, and Mach/loading are irrelevant.
⇒ **Eckardt is the sharpest test of this**, because Kovář et al. *selected* this loss set by fitting it to
Eckardt O and A. A miss there is **unambiguous**.

**H_doctrine:** the model misses different machines **in different directions**.
⇒ **the one-coefficient-set doctrine is FALSIFIED.** No single loss set spans the space.
⇒ **the most consequential possible outcome. It is reported as the HEADLINE, never buried.**

> **REFUTATION IS SYMMETRIC AND MUST BE HONOURED.** If the model hits LSCC cleanly, H_ours dies. If it
> misses LSCC by +5.7 %, H_Mach dies. **Both outcomes are publishable; neither is a failure.**

---

## 4. ⚠️ The quantity we cannot yet validate — and it is the one design needs most

**ψ (work factor) has NO STATED MEASUREMENT UNCERTAINTY ON ANY MACHINE IN THIS MATRIX.** Not HECC
(Braunscheidel Table 5 leaves the cell blank), not CC3, not Eckardt, not LSCC.

And **ψ and η are exactly what a design optimizer trades.** PR is what we can falsify; **work and
efficiency are what design needs.**

**Consequence, stated plainly:** every ψ number this project has ever quoted — including the ψ gate it
has been passing and failing against — is bounded by **engineering judgement, not by an instrument.**

**Action:** derive ψ's uncertainty from the measured ΔT₀ and propagate it. HECC states T₀ uncertainty
(±1.28 K inlet, ±1.39 K exit, 2σ). `psi = cp*dT0/U2^2` ⇒ a propagated bar is *derivable* even though
it is not *published*. **Do that before quoting ψ as validated anywhere.**

---

## 5. Sequence — smallest decisive step first

| # | step | why here | cost |
|---|---|---|---|
| **0** | **FREEZE the coefficients; commit the predictions** | after this, nothing can be tuned. **This is the whole experiment.** | ½ day |
| **1** | **LSCC** | **low Mach + NO splitters + stated uncertainty.** Kills two confounds at once. Directly tests H_Mach vs H_ours. | 2 days |
| **2** | **LUT** | **vaneless** ⇒ impeller in isolation, no vaned-diffuser model in the way | 1 day |
| **3** | **Eckardt O**, then **A** | the loss set was FITTED to these. A miss is unambiguous. Backsweep 0°→30° at fixed everything. ⚠️ **resolve the rpm conflict first** | 2 days |
| **4** | **CC3** | the loading axis at high Mach | 1 day |
| **5** | SRV2 | **only after** a shock path exists; otherwise it confounds | — |

**Infrastructure, once (before step 1):** a flowpath builder emitting hub/shroud CSVs from a meanline
table + arc reconstruction (`MeridionalPath.from_csv` stays the single entry point), **with a mandatory
sensitivity gate** — perturb the reconstructed arcs; if station quantities move comparably to the
decision threshold, **the reconstruction is inadequate and we say so** rather than report a number the
geometry cannot support. Nothing added to `turbodesign/` outside `centrifugal/`.

---

## 6. The deliverable

Not "does the model match." **A map of where the model is right, where it is wrong, by how much, and
in which direction** — across loading, Mach, backsweep, and splitter count, on **one frozen coefficient
set**, with every input traceable to a published table.

**That map is the contribution**, and it is worth more than a fit. NASA's own design CFD missed HECC's
measured efficiency by **2.7 points**; a meanline model claiming ±1 % would be claiming to beat NASA's
CFD, which should provoke suspicion, not confidence.
