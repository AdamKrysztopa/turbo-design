# 28 — W3b · The slip factor: Qiu vs the rest, and a usage recommendation

**Date:** 2026-07-22
**Branch:** `feat/nasa-hecc`
**Status:** PLAN — not started. **Pre-registration NOT yet signed** (§3).
**Sibling plan:** `27-w3a-diffuser-and-choke.md` — **independent; neither blocks the other.**
**New sources admitted:** Dixon & Hall 7th ed. §7.7–7.8.

> **For agentic workers:** REQUIRED SUB-SKILL — `superpowers:subagent-driven-development` or
> `superpowers:executing-plans`. **Task order is binding:** B0 (reachability) → B1 (oracle) →
> B2 (data) → **SIGN §3** → B3 (run) → B4 (recommend). **B0 may terminate the wave early — that
> is a success, not a failure.**

**Goal.** Establish **which slip model to use, where, and why** — as a *recommendation with stated
validity domains*, scored against **measured slip data** rather than against stage pressure ratio.

**Deliverable.** `findings/34-slip-model-recommendation.md`: a usage recommendation covering
`WiesnerSlip`, `StanitzSlip`, `BusemannSlip`, `QiuSlip`, each with the range it is validated over
and the conditions under which it should be preferred.

**Tech stack.** Python 3.9+, `uv`, pytest. **No new dependencies.**

---

> ## 🛑 §0.1 — THE STATED HOPE, AND WHAT THIS PLAN DOES WITH IT
>
> This wave was requested with an explicit hope attached: **that Qiu fixes FIG-M4 — the sign
> split.** That hope is legitimate, testable, and **must not be allowed to steer the work.** Three
> facts constrain it, and all three are on record *before* anything runs:
>
> **1. R12 already refuted slip as the cause of the sign split** (2026-07-13). W3b is **not** a
> re-litigation of R12. It is admissible only because it brings a **genuinely new input**: Qiu's
> `(dβ/dm)₂`, **measured per machine**, which is the first slip input that differs between machines
> for a *geometric* reason rather than a *correlation-form* reason. **If the write-up cannot state
> what is new since R12 in one sentence, the wave is re-litigating and must stop.**
>
> **2. A slip change is a largely COMMON-MODE lever, and FIG-M4 is a SPREAD.** The figure's three
> signed errors span roughly eighteen percentage points **with opposite signs**. Raising σ raises
> work, which raises PR, on **every** machine. To close a spread, a mechanism's effect must
> **differ across machines in the right direction and by the right amount** — not merely be large.
> Qiu's effect *does* vary per machine (each sits at its own φ₂, with its own `dβ/dm` and `Z`), so
> this is not hopeless. **It is also not assumed. Task B0 measures the available range before
> anything else runs.**
>
> **3. Slip cannot be cleanly separated from the measurand confound.** FIG-M4's own caption states
> it: **Eckardt and CC3 are IMPELLER-ONLY measurands; HECC is a STAGE measurand.** Slip acts on the
> impeller, so a slip change moves the two impeller-only points through a **short, direct** path and
> the stage point through a **long** one that its downstream losses partly absorb. **A slip change
> that appears to align the three is therefore confounded with the measurand split by
> construction** — and M4 is terminal, so that confound **cannot be broken here.** Any apparent
> alignment must be reported with this sentence attached.
>
> ### 🛑 PRE-COMMITTED: W3b MAY NOT "FIX" FIG-M4.
> **No W3b outcome licenses removing or softening the falsification claim in `docs/paper/v2/`.**
> If switching slip models narrows the spread, the honest report is *"the spread is sensitive to
> the slip model, which is a **statement about identifiability**, not a validation"* — because a
> spread that closes when you swap one of 22 correlations was never evidence of a structural
> residual **in either direction**. That is a **weaker** claim than the paper currently makes, and
> it would require its own wave to write up properly. **Re-read `plans/03` §4 before typing
> anything else:**
>
> > **A model that matches after four input changes, each of whose sign we could predict in
> > advance, has not been validated. It has been fitted through a side channel.**
>
> ### ⚠️ And note what "fixing" FIG-M4 would COST.
> `data/coefficients.md` and `plans/06` §6 rule 2: if `(dβ/dm)₂` is **chosen** rather than
> **measured** on any machine, that machine **leaves the sign-split test set permanently.** Fixing
> the figure by tuning `dβ/dm` would consume the very machines the figure is made of. **There is no
> version of this where the figure is fixed by adjustment and still means anything.**

---

## 1. The questions

1. **Is our `QiuSlip` implementation correct?** Dixon's p. 289 worked example gives `F` for Eckardt
   rotor A. **An oracle we have never run.**
2. **Is Qiu's σ *value* right?** Dixon Fig. 7.14 plots **measured σ vs φ₂ for Eckardt rotor A at
   four speeds** — a direct slip measurement that does **not** route through stage pressure ratio.
   **We have never used it.**
3. **Which model, where?** Across `Wiesner`, `Stanitz`, `Busemann`, `Qiu` — on all three machines,
   over their speedlines — what is the defensible recommendation, with validity domains?
4. **Can a slip change reach FIG-M4's spread at all?** (§0.1, Task B0.)

### Dixon's endorsement — and its limits
Dixon is unusually warm (p. 289–290): *"the current model matched the experimental values measured
for this rotor closely at all speeds whereas the Stodola and Wiesner did not come close … a
remarkable achievement by the authors and they deserve everyone's congratulations!"* and *"all the
data points for all four speeds closely followed a single curve … the slip factor correlated with
a single parameter — the exit flow coefficient."*

**Treat that as a strong prior, not as validation.** Its stated basis is **Fig. 7.14 — one rotor**
(Eckardt A), and Dixon's own footnote 3 (p. 286) says the present authors *"do not intend to verify
the wider aspects of the paper (i.e., application to axial and mixed flow compressors), only to
centrifugal compressors."* **A textbook's enthusiasm is not an independent test.** B2 exists to
find how much data actually stands behind it.

---

## Global constraints
- **SI internally**; **angles in radians internally.**
- **Never hand-type a number.**
- **One coefficient set. All machines. No per-machine retuning.**
- **`(dβ/dm)₂` is MEASURED from blade geometry per machine, or that machine does not run Qiu.
  It is NEVER chosen.** (`DO-NOT-FIT.md` rule 9.)
- **`turbodesign/` (upstream, non-centrifugal) untouched.** Verify `git diff --stat turbodesign/`.
- **Scope ruff** to `my_scripts tests`. **Never `ruff format .`.**
- **Rule 8:** no slip model in a vaned diffuser. W3b touches `slip.py` and the impeller call site only.
- **A digitised figure is a `PROXY`, never a table** — with a stated read uncertainty. Agreement
  inside that uncertainty is **"matched the plot's thickness"**, not agreement.

---

## 2. Architecture

```
  B0 │ REACHABILITY BOUND — can a slip swap even span FIG-M4's spread?   │ ⚡ cheap, decisive
     │ σ_model(φ₂) per machine at its own operating point → implied ΔPR  │ may TERMINATE the wave
  B1 │ ORACLE — Dixon p.289 worked example, F = 0.82. Never yet run.     │
  B2 │ HARVEST MEASURED σ DATA — Dixon 7.14; Qiu 2011 validation set;    │
     │ Wiesner 1967 survey; Eckardt originals                            │
     └────────────────────────┬──────────────────────────────────────────┘
              ┌───────────────┴───────────────┐
              │ §3 PRE-REGISTRATION — SIGNED  │
              └───────────────┬───────────────┘
  B3 │ RUN ALL FOUR MODELS × ALL MACHINES × ALL SPEEDLINES               │
  B4 │ THE RECOMMENDATION — with validity domains                        │
```

### 🛑 [2a] SCORE AGAINST σ, NOT AGAINST STAGE PR — WHEREVER σ DATA EXISTS
A slip model scored through stage pressure ratio is scored through **22 other correlations**. Any
disagreement is unattributable. **Where measured σ exists, score σ directly.** Stage-PR effects are
reported **separately** and **never** used to select a slip model.

### 🛑 [2b] THE INSTRUMENT CONTRACT
Drivers **emit a ledger** — no threshold, no verdict. Decisions live in §3's outcome tables.

---

## 3. Pre-registration

> ### 🛑 STATUS: **NOT SIGNED.** Signed between B2 and B3.
> B0/B1/B2 are instrument and source work — un-pre-registered, on the P2a precedent. **Anything
> produced before signing wears the 🟡 EXPLORATORY banner.**
>
> ⚠️ **Honesty disclosure at signing.** The direction of Qiu's effect is **already known from Dixon
> Fig. 7.14** (σ rises with φ₂ where Wiesner falls). The predictions below are therefore **NOT
> blind on direction.** They are blind on *magnitude*, on *whether the machine-to-machine variation
> has the right sign pattern*, and on *the σ data B2 turns up beyond Fig. 7.14*. Say so in those words.

### 3.1 Committed predictions, written before B3 runs
1. **Qiu will agree better than Wiesner with Dixon Fig. 7.14's measured σ** — Dixon's own figure
   shows this, so this is a **transcription check on us**, not a discovery. **Failure means our
   implementation is wrong** (outcome Q3).
2. **Qiu will make HECC's stage-PR residual WORSE.** Our TPR30 residual is already positive and
   grows with flow; Qiu raises σ, raising work, raising PR. **Committed.**
3. **Qiu will not close FIG-M4's spread** — because a slip change is largely common-mode (§0.1).
   **Committed, and B0 tests it before anything else.**

### 3.2 Pre-committed outcomes

| # | outcome | meaning | changes the paper? |
|---|---|---|---|
| **Q0** | **B0 shows the achievable σ range cannot span FIG-M4's spread with the right sign pattern** | **Slip is arithmetically incapable of fixing the sign split.** R12 confirmed by an independent, cheap argument. **The wave may terminate here** | **Yes** — a strong, short result |
| **Q1** | Qiu reproduces Fig. 7.14's measured σ within digitising error; Wiesner does not | **Qiu's value validated at component level.** Adoption becomes live, gated on G3 | **Yes** |
| **Q2** | Qiu matches measured σ **and** worsens HECC stage PR, as predicted | Coherent: **slip is right, the error is downstream.** Independently corroborates W3a's localisation | **Yes** — the strongest available slip result |
| **Q3** | Qiu fails Dixon's worked example (`F = 0.82`) or the measured σ | **A defect in our code or transcription, found by an oracle** | **Yes** — reported as a correction |
| **Q4** | Model differences fall below digitising error | The figure cannot separate them — **an instrument limit**, not "both are fine" | **Yes** — a documented null |
| **Q5** | Qiu **does** narrow FIG-M4's spread | **⚠️ READ §0.1 BEFORE WRITING ANYTHING.** This is a statement about **identifiability**, not validation, and it **weakens** the paper rather than rescuing it. Requires its own wave | **No — not in this wave** |

> **Q5 is the outcome the requester hopes for, and it is the one with the most dangerous write-up.**
> It is pre-committed here precisely so that, if it fires, the interpretation is already fixed and
> cannot be chosen after the fact.

### 3.3 Train/test separation
- **No coefficient is fitted in W3b.** `(dβ/dm)₂` is measured or the machine does not run Qiu.
- ⚠️ **Eckardt is a TEST machine and Dixon Fig. 7.14 is Eckardt data.** Using it to **check** σ is
  scoring, not training — **provided nothing is adjusted to it.** If anything is, **Eckardt leaves
  the sign-split test set** and only CC3 remains, which would gut the claim FIG-M4 makes.
  **Declare this explicitly at signing.**

---

## 4. Tasks

### ⚡ Task B0 — The reachability bound. **Cheap, decisive, and may end the wave.**
**Why this exists.** Before running four models across three machines, answer the question the
requester actually asked — *can a slip swap reach FIG-M4's spread at all?* — with arithmetic, in an
afternoon, **without touching the solver.**

- [ ] **Step 1:** For each machine at its own operating φ₂, compute σ under all four models
      (Qiu with **measured** `dβ/dm` where available, and the `Z` ambiguity reported **both** ways).
- [ ] **Step 2:** Convert each Δσ to an **implied ΔPR**, holding everything else fixed
      (`Δh_Euler ∝ σ`, propagated through the stage PR relation). **This is a bound, not a
      prediction** — state that.
- [ ] **Step 3:** Compare the achievable **per-machine** shifts against FIG-M4's signed errors.
      **The question is not "is the shift big?" but "does the machine-to-machine VARIATION have the
      sign pattern required to collapse a spread with opposite signs?"**
- [ ] **Step 4:** **If it cannot — outcome Q0 fires. Write `findings/33` and consider terminating.**
      Continuing past a negative B0 is legitimate only for questions 1–3 of §1 (is our code right,
      is σ right, which model where) — **never to keep hunting FIG-M4.** Record which reason applies.
- [ ] **Step 5:** Commit. `findings/33-w3b-reachability.md` (🟡 EXPLORATORY).

### Task B1 — The oracle we have never run
- [ ] **B1.1 — `tests/unit/test_qiu_slip.py`:** reproduce Dixon's p. 289 worked example
      (`R₂`, `β_2b`, `γ₂`, `Z`, `t₂`, `dβ/dm` as printed) and hit the book's `F`.
      **`add-loss-model` SKILL.md step 5.1 — `tests/unit/`, not `tests/oracle/`** (an "oracle" here
      is an independent re-implementation, not a paper's worked example).
- [ ] **B1.2 — Record the Dixon transcription hazards** in `data/coefficients.md`, each with its page:
      - **Eq. (7.29) omits the leading `2`** in `F`'s first product term; the p. 289 derivation and
        the worked example both **require** it. Our `QiuSlip` already uses the `2`, resolved against
        the Qiu 2011 Appendix — **Dixon independently confirms it.** Record; **change no code.**
      - **The worked example's `t₂/s₂` omits `Z` from the pitch.** `s₂ ≡ 2πR₂/Z` is required for
        Eq. (7.32a) to follow. **Flagged, not smoothed** — state which reading the oracle pins (G4).
      - **Eq. (7.30)'s `8ρ₂β₂` is a typo for `8ρ₂b₂`** (passage width, not blade angle).
      - **🛑 σ's definition switches mid-chapter** — Eqs. (7.15)–(7.24) are **European**
        (`σ = c_θ2/c_θ2'`), Eq. (7.31) (Qiu) is **American** (`σ = 1 − c_θs/U₂`). **These are not
        interchangeable and mixing them is a live defect risk, not bookkeeping.** Confirm in writing
        which convention `slip.py` and `solver.py` each assume, and **add a test that pins it.**
      - **Eqs. (7.28) vs (7.30) disagree in the sign** of the `dβ/dm` term. **(7.30)→(7.32) is the
        self-consistent set**; treat (7.28)'s sign as the suspect one.
- [ ] **B1.3 — Report the `Z` ambiguity, always labelled.** `Stage.solve` passes `Z = Z_eff`
      (length-weighted, knob #6); Qiu's derivation is stated at the **exit blade count**. `slip.py`
      records both; **neither is silently "the" value.** Every quoted `σ_qiu` states its `Z`.
      **Do not change the `Z = Z_eff` call site** — it would move Wiesner's σ and regress every
      shipped fixture.

### Task B2 — Harvest measured slip data. **"I hope to see more data" — this is that task.**
Each dataset enters with provenance and a status word (`VERBATIM` / `DERIVED` / `PROXY`).

- [ ] **B2.1 — Dixon Fig. 7.14 (p. 283).** ⭐ Measured σ vs φ₂, **Eckardt rotor A, four speeds**
      (10/12/14/16 krpm), φ₂ ≈ 0.2–0.6, against Qiu / Wiesner / Stodola lines.
      **`PROXY (digitised figure)` with a stated read uncertainty.**
- [ ] **B2.2 — 🛑 Qiu et al. (2011) itself.** Dixon reports Qiu was *"supported … by a vast number
      of confirmatory tests on many other types of rotors and pumps."* **That validation set is the
      real prize** — far more data than one figure. Establish what we hold, **read it**, and extract
      every rotor with tabulated σ. **A shelf is not a search.**
- [ ] **B2.3 — Wiesner (1967).** A **survey across many rotors** — the classic slip dataset, and the
      obvious source of machine-to-machine σ data at published geometry. Obtain and read (G11).
- [ ] **B2.4 — Eckardt's original papers.** If Eckardt's **tabulated** σ is obtainable it
      **supersedes** the Fig. 7.14 digitisation (G8) and turns a `PROXY` into a real measurement.
- [ ] **B2.5 — Table 7.1 (p. 296).** `A`, `B` for `M₂ = A·M_u/√(1+B·M_u²)` at
      `β'₂ = 0/15/30/45°` (γ = 1.4, σ = 0.9, φ₂ = 0.375). **Tabulated, not digitised** — an
      independent closed-form cross-check on our computed impeller-exit Mach number.
- [ ] **B2.6 — 🛑 Dixon Appendix B** — "preliminary design of a centrifugal compressor for a
      turbocharger", referenced p. 311 but **NOT in our 53-page extract.** Obtain (G9): a fully
      worked centrifugal design is the end-to-end oracle this library lacks.
- [ ] **B2.7 — Report the harvest as a table** of {source, machine, speeds, φ₂ range, σ points,
      status}. **If B2.2/B2.3 turn up little, that is itself the finding** — it would mean Dixon's
      endorsement rests on thinner evidence than its tone implies, which is worth stating plainly.

**🛑 SIGN THE PRE-REGISTRATION (§3) HERE.**

### Task B3 — Run all four models, all machines, all speedlines
- [ ] **B3.1 — Score σ directly against every dataset from B2** (contract [2a]), reporting the
      digitising band on every figure.
- [ ] **B3.2 — Report stage-PR effects SEPARATELY**, explicitly **not** as model-selection evidence.
- [ ] **B3.3 — Report the FIG-M4 effect**, with §0.1's confound sentence attached: **Eckardt and CC3
      are impeller-only measurands, HECC is a stage measurand; slip reaches them by different-length
      paths, and M4 is terminal so this confound cannot be broken.**
- [ ] **B3.4 — Adjudicate against Q0–Q5.** **If Q5 fires, STOP and re-read §0.1 before writing.**

### Task B4 — The recommendation
- [ ] Write `findings/34-slip-model-recommendation.md`: for each of the four models — the range it
      is **validated** over, its **stated** validity limits, what it costs in inputs, and **when to
      prefer it**. Wiesner's `ε = exp(−8.16·cos β'₂/Z)` radius-ratio limit is **Wiesner's, not
      Qiu's** — do not transfer it. Qiu's own stated limit is `r₁/r₂ < F`, currently unchecked.
- [ ] **State the default explicitly**, and whether it changes. **Qiu is documented, not adopted**,
      unless Q1 fires *and* G3 is green.
- [ ] **Nothing outward-facing ships without explicit approval.**

---

## 5. Open gates

| gate | question | blocks | verdict |
|---|---|---|---|
| **G3** | Is `(dβ/dm)₂` **measured** from blade geometry for Eckardt and CC3, as it already is for HECC? | any adoption | 🛑 open |
| **G4** | Does the Dixon `t₂/s₂` pitch ambiguity change `F` materially at our blade counts? | B1.1 | 🛑 open |
| **G8** | Is Eckardt's **tabulated** σ obtainable, superseding the Fig. 7.14 digitisation? | B2.4 | 🛑 open |
| **G9** | Can Dixon **Appendix B** be obtained? | end-to-end oracle | 🛑 open |
| **G11** | Are Qiu (2011)'s validation set and Wiesner (1967)'s survey **held and read**? | B2.2/B2.3 | 🛑 open |
| **G12** | Which σ convention (European vs American) does each call site assume, and is it pinned by a test? | B1.2 | 🛑 open |
| **G13** | **🛑 WHICH ECKARDT ROTOR is Dixon's σ data?** Dixon's worked example and Fig. 7.14 are reported as **rotor A** with `β_2b = 30°` **backswept**; FIG-M4 validates against **Rotor O** (TM-75232 Table 5.1). Eckardt's radial-bladed and 30°-backswept rotors are **different machines**. If Dixon's data is a rotor we do not model, **it is not a validation of our Eckardt case at all** — it is third-machine σ data, which is still useful but must not be labelled "Eckardt" as if it were the same rotor | **B2.1, B2.4, and every σ comparison** | 🛑 open — **resolve FIRST** |

---

## 6. The rules this wave runs under
1. **One coefficient set. All machines. No per-machine retuning.**
2. **`(dβ/dm)₂` is measured, never chosen.**
3. **Score σ against σ.** Stage PR never selects a slip model (contract [2a]).
4. **Every number regenerated, never recalled.**
5. **A null is a result.** Q0 and Q4 are written up with full weight.
6. **A digitised figure is a `PROXY`, never a table.**
7. **A shelf is not a search.** G8, G9, G11 are **read/obtain** gates.
8. **A textbook's endorsement is a prior, not a test.**

---

## 7. What this wave deliberately does NOT do
- **It does not re-litigate R12.** It is admissible only on the new input named in §0.1(1).
- **It does not "fix" FIG-M4**, and no outcome licenses softening the falsification claim (§0.1).
- **It does not select a slip model by stage pressure ratio.**
- **It does not change `Stage.solve`'s `Z = Z_eff` call site.**
- **It does not apply a slip model to a vaned diffuser** (rule 8).
- **It does not transfer Wiesner's `ε` limit to Qiu.**
- **It does not touch the diffuser or the choke model** — that is `27-w3a`.

---

## Fire-prompts

### ▶ Start / resume W3b — paste into a clean session
```
Branch feat/nasa-hecc, repo turbo-design. Read CLAUDE.md, then
docs/new-nasa-data/plans/28-w3b-slip-recommendation.md IN FULL (especially §0.1), then
docs/DO-NOT-FIT.md, turbodesign/centrifugal/slip.py, and data/coefficients.md §5.

W3b establishes WHICH SLIP MODEL TO USE, WHERE, scored against MEASURED slip data rather
than stage pressure ratio. The diffuser/choke half is a separate plan (27-w3a) — do not do
diffuser work here.

Your next action is Task B0: the reachability bound. Compute sigma under all four models at
each machine's own operating phi2, convert to an implied stage-PR shift, and ask whether the
machine-to-machine VARIATION has the sign pattern needed to collapse FIG-M4's spread. This
is arithmetic, not a solver run, and it may end the wave (outcome Q0) — which is a success.

Hard rules: never type a number — quote the generator. (dbeta/dm) is MEASURED per machine or
that machine does not run Qiu; it is never chosen. Score sigma against sigma. Digitised
figures are PROXY with a stated read uncertainty. Always state which Z a quoted sigma_qiu
used. Do not change Stage.solve's Z = Z_eff call site. git diff --stat turbodesign/ must show
only turbodesign/centrifugal/. Never `ruff format .`.

§0.1 IS BINDING: W3b may NOT "fix" FIG-M4. If the spread narrows (outcome Q5), that is a
statement about IDENTIFIABILITY and it WEAKENS the paper — stop and re-read §0.1 before
writing a word of interpretation.

STOP and show me before: signing the prereg, adopting any model as default, or committing.
```

### ▶ When W3b reaches its terminal state
```
W3b is terminal. Read findings/34-slip-model-recommendation.md and §0.1 of plans/28.
The deliverable is a RECOMMENDATION with validity domains, not an adoption. If Qiu was
adopted, every macro regenerates via my_scripts/current_numbers.py, never edited, and
data/coefficients.md records the change with the cases it was validated against.
The falsification claim in docs/paper/v2/ does not move on W3b evidence alone.
Show the diff and the body before anything ships.
```
