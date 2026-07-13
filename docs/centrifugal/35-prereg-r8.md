# E-R8 — PRE-REGISTRATION: THE EXIT BOUNDARY CONDITION. Is the model CONFIGURATION-BLIND?

**Status: LOCKED. Committed BEFORE any counterfactual.** Scored in `36-r8-result.md`.
A pre-registration is a historical record. It is superseded, never edited.

> ## ⚠️ THIS EXPERIMENT CAN KILL THE PAPER'S CENTRAL CLAIM. THAT IS WHY IT IS BEING RUN.
> **BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE.**

---

## 0. Full disclosure — what was known when this was written

**Established BEFORE this document, and it is a measurement of the CURRENT model, not a counterfactual:**

**C1 — ⭐ THE MODEL IS BLIND TO WHAT THE IMPELLER DISCHARGES INTO. Measured, bit-identical:**

```
FULL stage (vaneless + vaned diffuser + EGV)   impeller PR = 5.374055600800714   psi = 0.8202614768286391
IMPELLER ALONE (components = (), all deleted)  impeller PR = 5.374055600800714   psi = 0.8202614768286391
```

**Delete the ENTIRE downstream flow path and the impeller does not move by one bit.** `Stage.solve`
takes `(mdot, rpm, inlet)` — **mass flow is the independent variable and there is NO EXIT BOUNDARY
CONDITION ANYWHERE.**

**C2** — This is the **same defect class as upstream defect A8**, already on the register: the axial
path's `Outlet.init_total(P0=...)` is never used as a residual, and **450 kPa vs 480 kPa
back-pressure runs give bit-identical PR = 2.9869270806803803.** **The library has never had a working
exit BC anywhere.**

**C3 — the sign map, which already CONSTRAINS the hypothesis** (`CURRENT-NUMBERS.md` §1):

| machine | measurand | downstream (as this repo models it) | error |
|---|---|---|---|
| **Eckardt O** | impeller-only | vaneless | **−4.51 %** |
| **CC3** | impeller-only | vaneless | **+19.24 %** |
| **HECC** | **STAGE** | vaneless + vaned + EGV | **+5.30 %** |

> ### 🛑 AND THIS ALREADY MAKES THE NAÏVE HYPOTHESIS FALSE.
> **Eckardt and CC3 are the SAME configuration and carry OPPOSITE signs.** So exit configuration
> **alone cannot produce the sign split.** Any surviving version of this hypothesis must explain that,
> and the naïve *"the machines were plumbed differently, therefore the signs differ"* is **DEAD ON
> ARRIVAL. It is not registered.**

**C4 — WHY THIS IS DANGEROUS, AND IT MUST BE SAID BEFORE THE RESULT IS KNOWN.**
The paper's own defence against the HECC stage-confound is: *"the clean same-measurand opposite-sign
pair is Eckardt(−) vs CC3(+)."* **That defence assumes Eckardt and CC3 are like-for-like.**

> **IF THAT ASSUMPTION FAILS, THE ENTIRE FALSIFICATION COMES TO REST ON CC3 — the one machine that
> `01-uncertainty.md` rule 2 says CAN ONLY FAIL OR BE INCONCLUSIVE, NEVER PASS, and whose magnitude is
> already flagged CONTAMINATED (three untraceable inputs).**
>
> **A central claim resting on the weakest machine in the matrix is not a robust claim. If that is
> where we land, WE SAY SO IN THE ABSTRACT.**

---

## 1. Step 1 — CHARACTERISATION (a SOURCE READ; no counterfactual, so none is owed)

For each machine, establish **from the held sources**, quoting page/table:

| | (a) discharged into | (b) measuring station, **r_probe / r₂** | (c) how ṁ was set | (d) configurations tested |
|---|---|---|---|---|
| Eckardt O | | | | |
| CC3 | | | | |
| HECC | | | | |

**Anything not in a held source is recorded `NOT IN ANY HELD SOURCE` and goes straight to
`docs/BLOCKED.md`.** The repo's own code comments are **NOT** a source — where the repo asserts a
station without one, that is flagged as an **unverified assertion**, not evidence.

> **This step can settle the question on its own.** If Eckardt's and CC3's **measuring stations differ**
> (Eckardt's is `r₃/r₂ = 1.017` — essentially at the impeller lip), then **"same measurand" is ALREADY
> FALSE**, the paper's defence collapses **without any model run**, and C4 fires.

---

## 2. Predictions — LOCKED

| # | prediction | FALSIFIED IF |
|---|---|---|
| **P1** | **The model is configuration-blind, and the blindness is TOTAL** — the impeller's converged state is bit-identical for *any* downstream component set, at *every* mass flow (not just the design point, where C1 measured it). | it is not bit-identical off-design ⇒ there is *some* coupling, and C1 is a design-point artefact. |
| **P2** | ⭐ **Eckardt's and CC3's measuring stations are NOT at the same r_probe/r₂.** *(Eckardt: 1.017. CC3: unknown, and the repo has never verified it.)* | they match ⇒ the paper's "same-measurand pair" defence **holds**, and the stage-confound argument survives intact. **That is a GOOD outcome for the paper and must not be talked down.** |
| **P3** | ⭐⭐ **A real exit BC CANNOT flip a sign.** Re-scoring each machine at a **matched** r/r₂ station, and/or with the downstream system that rig actually had, leaves the sign map **−/+/+ intact.** | ⚠️ **ANY sign flips ⇒ H_doctrine is DEAD, the opposite-sign result is an ARTEFACT OF COMPARING DIFFERENT MEASURANDS, and THAT IS THE HEADLINE. THE PAPER IS REWRITTEN, NOT PATCHED.** ***I will say so. Both outcomes are publishable.*** |
| **P4** | The **magnitude** of at least one machine's error moves by **> 1 pp** when re-scored at a matched station. *(The model has no exit BC, so any station/back-pressure difference it was never told about is unmodelled error.)* | nothing moves ⇒ the measurand differences are **numerically irrelevant**, and the confound — while real — is **not load-bearing**. |
| **P5** | **NOTHING IS ADOPTED. NO EXIT BC IS ADDED TO `turbodesign/` under this pre-registration.** Any fix requires a **new** pre-registration, the PI's sign-off, and a **new ledger blob**. | violating it voids the experiment. |

---

## 3. What this experiment CANNOT do

- **It cannot explain the +5.30 % HECC error by itself.** Even if the measurands differ, C3 shows
  configuration alone does not produce the sign split. **This is a test of a CONFOUND, not a proposal
  of a MECHANISM.**
- **It cannot rescue CC3.** CC3's band is SCALED; **it can never pass**, whatever this finds.
- **It does not add an exit boundary condition.** That is a separate, larger decision — and note that
  fixing A8 touches the **axial** paths, which are the library's primary use case and require
  regression baselines.

---

## 4. Frozen controls at time of locking

```
HEAD                       860461f
git status --short         (empty)
uv run pytest -q           347 passed, 4 xfailed
uv run pytest tests/validation/ -q   124 passed
git hash-object data/coefficients.md 47a5a94f9512825e05e2796f2d39e727ad8b8279
```
