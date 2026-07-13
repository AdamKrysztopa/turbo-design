# E-R9 — result (P3/P4). Scored against `38-prereg-r9.md`, committed `02086e3` **before** the comparison was run.

**Reproduce:** `uv run python my_scripts/hecc_impeller_only.py`
**Nothing adopted. Nothing tuned.** `turbodesign/` unchanged, ledger blob `47a5a94f…` unchanged,
guards green (347 + 4 xfailed, 124 validation).

> ⚠️ **P3 and P4 were declared in advance to be STATED COMPUTATIONS, NOT BLIND PREDICTIONS**
> (`38-prereg-r9.md` §0). **They are not counted as hits.** P1 — the genuinely blind one — is
> **NOT YET SCORED**; it needs the vaneless impeller PR to better than 2 s.f. (§4).

---

## 1. ⭐ THE RESULT: **HECC IS FALSIFIED AS AN IMPELLER-ONLY MEASURAND.**

**The rating planes match — verified, not assumed, and ASSERTED IN THE SCRIPT:**

```
model rating plane r = 0.23133 m   r2 = 0.21581 m   r/r2 = 1.0719
NASA rating plane (diffuser LE)                     r/r2 = 1.0719   ==> MATCH
```

**Model vs NASA's MEASURED impeller-only total pressure ratio** (`data/hecc/impeller_vaned.csv`,
transcribed from **NASA/CR-2014-218114/REV1 Table A.5 *(b) "Data"*** — **not** the pre-test-CFD half
of the same table):

| ṁ [kg/s] | model PR | **NASA PR (MEASURED)** | error |
|---|---|---|---|
| 4.7526 | 5.3190 | 5.1740 | **+2.80 %** |
| 4.8434 | 5.3068 | 5.1170 | **+3.71 %** |
| **4.9250** *(design, 10.86 lbm/s)* | **5.2954** | **5.0720** | **+4.40 %** |
| 5.0021 | 5.2840 | 5.0460 | **+4.72 %** |
| 5.0984 | 5.2691 | 5.0230 | **+4.90 %** |
| 5.1992 | 5.2524 | 4.9600 | **+5.89 %** |

**POSITIVE AT EVERY MEASURED FLOW.** *(And it **grows with flow** — +2.80 % → +5.89 % — the **same
flow-dependence** E-R6 found in the pressure channel. Two independent measurands, one signature.)*

---

## 2. 🛑 THE STAGE CONFOUND IS **NOT LOAD-BEARING**. THE PAPER LOSES A CAVEAT AND GAINS A RESULT.

The paper currently spends a paragraph arguing around this (`PHASE-D-PROMPT.md` D6 §4):

> *"HECC is a **STAGE** measurand whose vaned diffuser runs at **D_f = 1.14 — outside every fitted
> range**, which by our own rule is an **error, not an extrapolation**. The clean same-measurand
> opposite-sign pair is **Eckardt(−) vs CC3(+)**, and **CC3 can NEVER PASS.**"*

**All of that was defensive, and none of it is needed.**

> ## STRIP THE ENTIRE DIFFUSION SYSTEM — vaned diffuser, bend, EGV, ALL OF IT — AND HECC'S POSITIVE
> ## SIGN SURVIVES, AT **+4.40 %**, AGAINST A **MEASURED** IMPELLER-ONLY TARGET.
>
> **The D_f = 1.14 out-of-range diffuser cannot be carrying the error, because the error is there
> WITHOUT the diffuser.**

**The clean opposite-sign pair is now:**

| machine | measurand | error |
|---|---|---|
| **Eckardt Rotor O** | impeller-only, MEASURED (TM-75232 Table 6.1), r/r₂ = 1.017 | **−4.51 %** |
| **NASA HECC** | **impeller-only, MEASURED** (CR Table A.5(b)), r/r₂ = **1.072** | **+4.40 %** |

**Both impeller-only. Both from primary sources we hold. Both measured.**

> ### ⭐ AND THE CENTRAL CLAIM NO LONGER RESTS ON CC3 — THE MACHINE THAT CAN NEVER PASS.
> E-R8 warned that if the *"same-measurand pair"* defence failed, **the whole falsification would come
> to rest on CC3** (SCALED band, three untraceable inputs, `01-uncertainty.md` rule 2). **It did fail
> — the stations differ (1.017 vs 1.18) — and this result means IT NO LONGER MATTERS.** CC3 becomes a
> **corroborating** machine instead of a **load-bearing** one.
>
> **And the two remaining stations are 1.017 vs 1.072 — far closer than 1.017 vs 1.18.** E-R8 measured
> what a station shift is worth (**3.60 pp across 1.017→1.18** on CC3); this pair spans **less than a
> third of that gap**, against an **8.91 pp opposite-signed spread.**

---

## 3. 🛑 THE METHODOLOGY FINDING — AND IT IS THE SHARPEST ONE YET

**This measurement has been in the repository for months, and the project has been reading the column
NEXT TO IT.**

`research/notes/_medic_raw.txt` Table A.5(b), row `10.860 lbm/s`:

```
 mdot    eta_imp   PR_imp    TTR    Cp_diff   Cp_diff+EGV   dP0_diff_to_exit
10.860   87.470    5.072    1.671    0.638      0.732           7.168        <-- WE CITED THIS
                   ^^^^^
                   AND NEVER THIS
```

**The `7.168 %` diffusion-system loss cap is quoted in `PHASE-D-PROMPT.md`, in `02-experiment-register.md`,
and in the paper's own bounding argument.** It is the **last column of the same row** whose **third
column is an impeller-only validation target that removes the paper's worst confound.**

> # WE READ ONE COLUMN OF A TABLE AND NEVER LOOKED AT ITS NEIGHBOUR.
>
> **"A term that cannot fire cannot be caught being wrong" has a sibling: A COLUMN NOBODY READS IS A
> MEASUREMENT NOBODY USES.** The project built an elaborate defence of a confound it did not have —
> and the refutation was sitting one column to the left, in a file it had already parsed.
>
> This is the **same defect class** as E-R7's *"a sweep that only goes one way is a test that cannot
> fire"* and E-R6's *"a CSV nobody reads."* **The data was never missing. The looking was.**

---

## 4. What is NOT claimed — and P1 is still open

- ⚠️ **NO UNCERTAINTY BAND EXISTS FOR THE IMPELLER-ONLY QUANTITY.** The CR states none. The **±0.16 %
  stage band is a DIFFERENT quantity and IS NOT REUSED HERE** (`01-uncertainty.md`'s own rule). **This
  is a SIGN result, not a k-σ result, until a band is sourced.** *(New entry for `BLOCKED.md`.)*
  **The falsification's *magnitude* claim still rests on the STAGE number and its ±0.16 %.**
- **P1 IS NOT SCORED.** The genuinely blind prediction — *does NASA's own vaneless impeller PR differ
  from NASA's own vaned impeller PR at matched flow?* — **still needs the vaneless number to better
  than 2 s.f.** It is **not** read off a plot and presented as a measurement. → `docs/BLOCKED.md`:
  email `herbert.harrison@nasa.gov`, or wait for the data.nasa.gov migration.
- **H_blind is NOT yet tested.** That is exactly what P1 is for. **The model's exit-BC blindness
  remains an open question, not a refuted one.**
- **THE PRESSURE MECHANISM IS STILL UNIDENTIFIED.** This result **relocates** the error (it is in the
  impeller, not the diffusion system) — **it does not explain it.** The model over-predicts impeller P₀
  by **+4.40 %** at design, growing to **+5.89 %** as it opens up. **Why remains open.**
- **Nothing about Eckardt, CC3, or the frozen set moved.** Guards green.

---

## 5. What changes in the paper

1. **The abstract's confound sentence changes from a caveat to a result.** *"HECC is a stage
   measurand"* → *"HECC is falsified as an impeller-only measurand at +4.40 %, so the stage confound is
   not load-bearing."*
2. **The opposite-sign pair becomes Eckardt(−4.51 %) vs HECC-impeller(+4.40 %)** — same measurand
   class, both measured, both primary-sourced.
3. **CC3 is demoted from load-bearing to corroborating.** It can never pass; **it no longer has to.**
4. **The D_f = 1.14 out-of-fitted-range diffuser argument is retired** from the critical path (it
   remains true, and remains worth stating — it just no longer carries anything).
5. **A new methodology finding: §3.**
