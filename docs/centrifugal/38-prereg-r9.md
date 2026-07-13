# E-R9 — PRE-REGISTRATION: ONE IMPELLER, ONE STATION, TWO DIFFUSERS. Is the model's blindness real?

**Status: LOCKED. Committed BEFORE the comparison was scored.** Scored in `39-r9-result.md`.
A pre-registration is a historical record. It is superseded, never edited.

> ## THIS IS THE CLEANEST EXPERIMENT AVAILABLE TO THIS PROJECT, AND IT TESTS THE MODEL'S
> ## MOST BASIC STRUCTURAL ASSUMPTION AGAINST A **NASA-vs-NASA** MEASUREMENT.
> **No coefficient. No correlation. No counterfactual. NASA measured the SAME impeller, at the SAME
> rating plane, behind TWO different downstream systems. The model says those two must be IDENTICAL.**

---

## 0. FULL DISCLOSURE — what I already knew when writing this

**A pre-registration that hides what its author already knows is worthless.** Read this before
believing any prediction below.

### The model side — MEASURED, and already in hand (E-R8 C1)

**The model is CONFIGURATION-BLIND, bit-identically:**

```
FULL stage (vaneless + vaned diffuser + EGV)   impeller PR = 5.374055600800714
IMPELLER ALONE (components = (), all deleted)  impeller PR = 5.374055600800714
```

`Stage.solve` takes `(mdot, rpm, inlet)`. **Mass flow is the independent variable. There is NO EXIT
BOUNDARY CONDITION ANYWHERE.** So the model's predicted **Δ(impeller PR, vaned vs vaneless) is
EXACTLY ZERO, by construction.**

### The NASA side — the VANED impeller number is EXACT and was ALREADY IN THIS REPO, UNUSED

**`research/notes/_medic_raw.txt`, Table A.5 *(b) Data* — MEASURED, tabulated** (the pre-test-CFD
half, A.5(a), is **NOT** used; the trap is real and it is labelled):

| ṁ inlet corrected [lbm/s] | **impeller PR (MEASURED)** | impeller η_tt | P₀ loss, diffuser→exit |
|---|---|---|---|
| 11.030 | **5.046** | 87.57 % | 8.075 % |
| **10.860** | **5.072** | 87.47 % | **7.168 %** ⬅ *the cap the paper already cites* |
| 10.680 | 5.117 | 87.44 % | 6.508 % |

### ⭐ AND THE TWO RATING PLANES ARE THE SAME. **VERIFIED, NOT ASSUMED.**

- **VANED** (Medic §8.2.2): the diffuser loss is *"computed from **diffuser LE** to EGV LE"* ⇒ the
  impeller PR is rated **TO THE DIFFUSER LE**.
- **VANELESS** (GT2023-103128 nomenclature): *"③ Impeller Exit Rating Station **(Vaned Diffuser LE)**"*.
- Users guide Table 4/6: **diffuser inlet radius = impeller exit rating radius = 9.108 in**;
  impeller exit radius = 8.497 in ⇒ **r/r₂ = 1.072, IDENTICAL FOR BOTH BUILDS.**
- Users guide §7: *"…the diffuser configuration [is] different …, **the impeller is unchanged.**"*

> **SAME IMPELLER. SAME RATING PLANE. SAME SPEED. TWO DIFFERENT DOWNSTREAM SYSTEMS. BOTH MEASURED.**

### ⚠️ WHAT I DO **NOT** KNOW — and this is what makes P1 a real prediction

**The VANELESS impeller PR is NOT yet known to useful precision.** The only figure in hand is
**≈ 5.1** — a **2-significant-figure** read from a slide table / plot. **The exact value lives in
`NASA-HECC-Data-Archive.zip` (HTTP 403, migrating to data.nasa.gov) or must be digitized from
GT2023-103128 Fig. 13.** **I genuinely do not know the answer to P1.**

### 🛑 AND P3 IS **NOT** A BLIND PREDICTION. IT IS A STATED COMPUTATION. SAY SO.

I already hold **both** ingredients for P3: the model's converged diffuser-LE total pressure
(**536 524.76 Pa**, from E-R6's characterisation) and NASA's measured 5.072. **Any reader can divide.**
**P3 is therefore recorded as a CONFIRMATORY COMPUTATION, NOT A TEST**, and it will **not** be counted
as a hit. *(Recording it as a prediction would be a pre-registration written after seeing the answer —
the exact sin `30-r5-result.md` §5 caught us committing.)*

---

## 1. THE HYPOTHESIS UNDER TEST

> ## H_blind — the impeller does not care what is downstream of it.
> **The model asserts this ABSOLUTELY** (bit-identical, above). **E-R8 found that Eckardt's rig was
> DELIBERATELY BUILT to make it TRUE** (a throttle ring choked by design: *"downstream disturbances
> cannot react on the bladeless diffuser"*), while **HECC's and CC3's were not.**
>
> **HECC now provides the decisive test of H_blind, on ONE machine, with NO cross-machine confound.**

---

## 2. Predictions — LOCKED

| # | prediction | FALSIFIED IF |
|---|---|---|
| **P1** | ⭐⭐ **GENUINELY BLIND.** At **matched inlet corrected flow (11.0 lbm/s)**, NASA's **vaneless** impeller PR and NASA's **vaned** impeller PR **DIFFER by MORE than the combined measurement uncertainty** (vaneless PR band: **±0.55 %**, stated, GT2023). **⇒ H_blind is FALSE, the impeller DOES feel its diffuser, and the model's exit-BC blindness is FALSIFIED BY MEASUREMENT.** | **they agree within the band ⇒ H_blind is TRUE. The impeller genuinely does NOT care what is downstream, the model's blindness is VINDICATED, and E-R8's lead is DEAD — a SIXTH refuted mechanism.** ***BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE.*** |
| **P2** | **If P1 fires, the VANELESS impeller PR is the HIGHER of the two** — the less-restricted impeller does more useful pressure rise. *(Direction predicted in advance. Coarse data hints at it; ≈5.1 vs ≈5.05. **If it comes out the other way, my reasoning is wrong and it is recorded as a miss.**)* | it is lower ⇒ **recorded as a hit against me.** |
| **P3** | *(**STATED COMPUTATION, NOT A TEST** — see §0.)* The model's impeller PR **at the same plane and the same flow**, scored against Table A.5(b)'s **5.072**, is **HIGH by 3–6 %** — i.e. **HECC's positive sign SURVIVES stripping the entire diffusion system.** | — *not scored as a prediction.* |
| **P4** | ⭐ **THE STAGE CONFOUND IS NOT LOAD-BEARING.** If P3 holds, then HECC is falsified **as an IMPELLER-ONLY measurand**, the *"HECC is a STAGE"* confound the paper spends a paragraph arguing around **stops mattering**, and the clean opposite-sign pair becomes **Eckardt(−) vs HECC-impeller(+)** — **no longer resting on CC3, which can never pass.** | HECC's impeller-only error is **negative or inside its band** ⇒ **the positive sign was an artefact of the diffusion system all along, H_doctrine is in serious question, and THAT IS THE HEADLINE.** |
| **P5** | **NOTHING IS ADOPTED. NOTHING IS TUNED. No exit BC is added to `turbodesign/`.** | violating it voids the experiment. |

---

## 3. Data required, and its status

| needed | status |
|---|---|
| NASA **vaned** impeller PR vs flow | ✅ **EXACT, TABULATED, MEASURED** — Medic Table A.5(b). **In this repo already; never used.** |
| NASA **vaneless** impeller PR vs flow | ⚠️ **≈5.1 only (2 s.f.).** **BLOCKS P1 at full precision.** Routes (`docs/BLOCKED.md`): **(1) email `herbert.harrison@nasa.gov`** — the users guide explicitly invites it; **(2)** data.nasa.gov migration; **(3)** digitize GT2023 Fig. 13. |
| stated uncertainty, vaneless | ✅ **PR < 0.55 %, ṁ < 0.78 %** (GT2023, full paper). **STATED, not scaled ⇒ this case CAN pass or fail.** |
| model impeller PR at r/r₂ = 1.072 | ✅ the model's own converged diffuser-LE total state. |

> **IF THE VANELESS NUMBER CANNOT BE OBTAINED TO BETTER THAN 2 s.f., P1 IS REPORTED AS
> UNRESOLVABLE-ON-CURRENT-DATA. IT IS NOT ESTIMATED, AND IT IS NOT READ OFF A PLOT AND PRESENTED AS A
> MEASUREMENT.** *(`01-uncertainty.md` rule 2's spirit: a number we cannot source cannot buy a verdict.)*

---

## 4. What this experiment CANNOT do

- **It cannot identify the pressure mechanism.** Even if H_blind falls, "the impeller feels its
  diffuser" is a **confound / missing physics**, not an explanation of the **+11.9 % P₀ over-prediction**
  (E-R6). **It would be a SIXTH candidate, and it would need its own probe.**
- **It cannot rescue CC3** (SCALED band; can never pass) — though **P4, if it holds, means we no longer
  NEED CC3** for the central claim.
- **It does not touch Eckardt or the frozen set.** Guards must stay green.

---

## 5. Frozen controls at time of locking

```
HEAD                       170767c
git status --short         (empty)
uv run pytest -q           347 passed, 4 xfailed
uv run pytest tests/validation/ -q   124 passed
git hash-object data/coefficients.md 47a5a94f9512825e05e2796f2d39e727ad8b8279
```
