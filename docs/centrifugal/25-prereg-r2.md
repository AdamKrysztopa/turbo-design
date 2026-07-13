# Pre-registration R2 — the loss-channel experiment

**Written BEFORE the candidate sets are run.** Supersedes nothing in `21-prereg.md`: that
pre-registration governs **`OhLossSet`**, which remains **frozen and byte-identical**
(`data/coefficients.md` blob `2ddced1b98fe10df2b64639c230da8e47ed2000e`). This document declares a
**second, separate** experiment using **new, separately-named loss sets**. The published claim is not
touched; CI stays green; nothing is re-pinned.

> **Why this design.** "Break the freeze to test a fix" would have invalidated the very result the
> freeze exists to protect. A candidate set is a **new object with its own ledger rows**, not an edit
> to the frozen one. **The freeze guards a claim; it does not forbid a declared experiment.**

---

## 1. What the retraction changed (`24-the-map.md` §2a)

The synthesis document named **Oh's recirculation** as the mechanism behind the pressure error. **It
cannot be.** It is PARASITIC: by `docs/PHYSICS-RULES.md` **rule 6** it adds work and no pressure.
**Measured** — deleting the entire term on HECC (11.8 kJ/kg, 90 % of all parasitic work):

    PR  4.9558 -> 4.9460   (-0.20 %)        <- the PR error is +5.79 %
    psi 0.8193 -> 0.7759   (-5.29 %)

**Two defects, correlated (both keyed on high blade count + high exit swirl), NOT causally linked:**

| defect | driven by | breaks |
|---|---|---|
| **INTERNAL collapse** — mixing falls 6.6× via Aungier's `ΔW = 2πD₂·Cu₂/(Z·L̃)` (more blades ⇒ smaller ΔW ⇒ less mixing loss) | **Z**, `L̃` | **PRESSURE (PR)** |
| **PARASITIC explosion** — Oh's `sinh(3.5·α₂³)` | **α₂** | **WORK (ψ) and EFFICIENCY (η)** |

**Therefore the pressure experiment and the work experiment are DIFFERENT EXPERIMENTS, and they are
pre-registered separately below.**

---

## 2. Experiment E-R2a — the WORK channel. `OhCoppageLossSet` (**published, zero invented coefficients**)

**Change:** `ImpellerRecirculationOh` → **Coppage (1956)**, as transcribed **identically in two
independent held sources** (Kovář et al. 2021 Eq. 46; Galvas NASA TN D-7487 Eq. B73):

    dh_rc = 0.02 * sqrt(tan(alpha2)) * Df^2 * U2^2

**Sub-exponential** in α₂, against Oh's `sinh` of a **cubic**. Needs only `Df`, `U₂`, `α₂` — all already
computed. **No coefficient is invented.** *(Coppage 1956 itself is NOT HELD; both transcriptions are
cited as such, per the R8 rule.)*

> **Independent prior support, which is why this is a test and not a fishing trip:** **Kovář et al.'s own
> error-minimising search selected Coppage over Oh in ALL THREE of his best-fitting loss sets.** The
> catalog's own author preferred it. We are not the first to distrust the `sinh`.

**PRE-REGISTERED PREDICTIONS:**

| # | prediction | how it is falsified |
|---|---|---|
| **a1** | **PR moves by < 1 % on every machine.** Recirculation is parasitic; it cannot move pressure. | any PR move > 1 % ⇒ **the internal/parasitic separation in this code is BROKEN** — a far more serious finding than the loss model, and it would be reported as such |
| **a2** | **ψ and η improve on HECC and CC3** (where `sinh` explodes) and **degrade slightly or move little on Eckardt** (where it is already small) | if ψ degrades everywhere, Coppage is not the answer and Oh's form is not the defect |
| **a3** | **the ψ/η improvement is achieved with ONE coefficient set, no per-machine value** | if a per-machine coefficient is needed ⇒ **the doctrine is falsified more deeply** — and that is the result |

**E-R2a cannot fix the PR error, and IS NOT EXPECTED TO. Any write-up claiming it did is wrong.**

## 3. Experiment E-R2b — the PRESSURE channel. **The inversion first, the model second.**

**Step 1 — DIAGNOSTIC, no model change, nothing tuned.** For each machine, invert the measured PR for
the **internal loss the measurement actually requires**, and compare it with what the frozen set
supplies:

    dh_internal_required(machine)  vs  dh_internal_model(machine)      [J/kg, and as % of U2^2]

**This is a measurement of the gap, not a fit to it.** It is reported per machine **whatever it says**,
including if it says the gap is not a single coherent quantity.

**PRE-REGISTERED PREDICTION (b1):** the frozen set supplies **too little** internal loss on HECC and CC3
and **too much** on Eckardt — the signs already implied by the PR errors. **If the required internal
loss does NOT come out with opposite signs, the two-defect account in §1 is WRONG and is retracted.**

**Step 2 — the candidate, and its status is stated before it is built.** The mixing closure's `1/Z`
dependence is the indicted term. **There is NO published single-zone alternative in the held
literature** (Oh's literal choice, Johnston & Dean 1966, requires a two-zone jet/wake split this code
cannot supply — `docs/centrifugal/10-two-zone.md` verdict: *do not implement*). So any bounded variant
we test is **OURS**:

> ### ⚠️ `MixingBoundedLossSet` IS NOT LITERATURE. IT IS AN INVENTED FORM.
> It carries **`# UNVERIFIED — THIS PROJECT'S OWN, NOT A PUBLISHED CORRELATION`** in the code, in the
> ledger, and in every table it ever appears in. It is a **diagnostic probe to localise the defect**, and
> it **may never be presented as a validated model, a correlation, or a recommendation.**
> **If it fits, that is not a validation — it is a fit, and it will be labelled a fit.**

**PRE-REGISTERED PREDICTIONS:**

| # | prediction | how it is falsified |
|---|---|---|
| **b2** | a form whose mixing loss does **not** collapse as `1/Z` moves **all three machines toward** their measurements — **in three different directions** — with **ONE coefficient set** | if it needs a different coefficient per machine, **H_doctrine is confirmed at the level of the individual term**, and no single-zone loss set can span this space. **That is a publishable result and it is the more likely one.** |
| **b3** | the residual after b2 is **smaller than the 6–7 kJ/kg** currently unexplained on HECC | if the residual is unchanged, mixing is **not** the pressure mechanism either, and §1's account fails its own test |

---

## 4. The rules that do not move

- **`OhLossSet` is FROZEN and is not edited.** Every candidate is a new, named set with its own ledger
  rows. `tests/validation/test_frozen_coefficients.py` must stay green throughout. **If it ever goes
  red, the experiment has contaminated the control.**
- **One coefficient set. All machines. No per-machine retuning.** A candidate that needs a per-machine
  value has **failed**, and its failure is the finding.
- **Failures are REPORTED, never tuned away.**
- **No claim rests on ψ** (`21-prereg.md` §2) — but ψ is the *quantity E-R2a targets*, so E-R2a's result
  is reported as a **diagnostic of the parasitic channel**, never as a validation.
- **CC3 can never PASS** (SCALED band + digitized target — `docs/paper/01-uncertainty.md` rule 2).
- **Agreeing with our own estimate is not validation.** The inversion in §3 Step 1 produces a *target*;
  a model that reproduces that target has reproduced **our arithmetic**, not the measurement.
