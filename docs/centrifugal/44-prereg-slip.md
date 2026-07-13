# Pre-registration E-R12 — **SLIP: THE WORK TERM THE FALSIFICATION ARGUMENT NEVER TESTED**

> ## 🛑 THIS EXPERIMENT CAN KILL ARGUMENT (b) OF THE PAPER. THAT IS WHY IT IS BEING RUN.
> **Committed BEFORE any of the twelve numbers exists.** If you are reading this in a diff that
> also contains its results, **the experiment is void.**
>
> **BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE.**

**Status: LOCKED — but BLOCKED. See §10. The experiment does not run against a model that is
about to change.**
A pre-registration is a historical record. It is superseded, never edited.

Predecessors: `21-prereg.md` (§12 — the hand-computed slip prediction that started this),
`15-experiments-prereg.md` (E5 — the only slip counterfactual ever measured), `41-prereg-adoption.md`.

---

## 1. THE QUESTION

The paper's central argument has two legs. Leg (a) is the sign split. Leg (b) is this:

> *"every repair we can think of is a **MISSING INTERNAL LOSS**, which is non-negative and can only
> push predicted pressure **DOWN**, so no added loss term lifts the low machine back up."*

**Leg (b) is airtight only if every candidate repair is a loss. Slip is not a loss. Slip is a WORK
term.** A slip correction can push predicted pressure **UP** — on precisely the machine (Eckardt,
**−2.02 %**) that leg (b) claims nothing can lift.

**The question:** *are the three signed pressure-ratio errors explained by an error in the slip
model — a **work-input** error whose sign flips with machine class — rather than by a structural
deficit of internal loss?*

---

## 2. FULL DISCLOSURE — everything known BEFORE the run

### 2a. The baseline (`docs/paper/CURRENT-NUMBERS.md` §1, ledger blob `ef3352dd…`)

| machine | measurand | model PR_tt | measured PR_tt | **signed error** | ψ model | ψ measured |
|---|---|---|---|---|---|---|
| **Eckardt O** (14 000 rpm, 5.31 kg/s) | impeller-only, MEASURED | 2.174265 | 2.2190 | **−2.02 %** | — | — |
| **NASA HECC** (design point) | **STAGE**, MEASURED | 4.942431 | 4.6847 | **+5.50 %** | 0.824795 | 0.8100 ± 0.0080 |
| **NASA CC3** (ṁ_corr = 4.563) | impeller-only, DIGITIZED | 4.962161 | 4.1667 | **+19.09 %** | — | — |

**Current max-minus-min spread of the signed errors: `+19.09 − (−2.02)` = **21.11 percentage
points**.** That number is the thing this experiment is trying to shrink, and it is fixed here so
it cannot be redefined later.

### 2b. The five pieces of evidence that put slip in the dock

1. **`21-prereg.md` §12, computed BY HAND BEFORE the driver existed.** Eckardt O has **radial
   blades (β₂b = 0°)**, so `Vt₂ = σ·U₂` **exactly** — the Euler work *is* the slip factor, and
   there is nowhere for a slip error to hide. Wiesner gives **σ = 0.87718**; the primary source
   (TM-75232 Table 6.1, inverted at three speeds) implies **σ ≈ 0.90–0.91**. **Wiesner
   UNDER-predicts σ by ~2.5 %**, an Euler shortfall of **−2.74 / −2.84 / −3.72 %** at
   10 k / 14 k / 18 k rpm.
2. **Propagated to pressure ratio at Eckardt 14 k that is worth ≈ +2.02 %. The measured Eckardt
   error is −2.02 %.** **Correcting the slip closes Eckardt exactly.** That coincidence is either
   the answer or a trap, and this document exists because we cannot tell which from the armchair.
3. **Harrison, Lou & Key (2021) Table 3.2 (held).** Wiesner **UNDER**-predicts σ on the
   splitter-free Eckardt impeller (0.89 vs 0.92–0.96) and **OVER**-predicts on splittered
   high-speed machines **including CC3**. **A slip error whose sign flips with machine class
   reproduces our sign split.**
4. **Du 2018 §4 p.394, on CC3, untuned:** *"the total pressure ratio is **OVERESTIMATED** … which
   indicates that the **slip factor has been OVERESTIMATED**."* An independent team, the same
   machine, the same sign as ours.
5. **HECC: ψ = 0.8248 model vs 0.8100 measured (+1.85 %).** At an unchanged flow coefficient that
   is a **σ over-prediction of ≈ 0.015** (0.9066 → ≈ 0.892). **Roughly +2.3 pp of the +5.50 % PR
   error is a WORK over-prediction, not a loss deficit.**

### 2c. ⭐ THE HOLE IN THE FALSIFICATION — stated plainly, because it is ours

`my_scripts/hecc_identifiability.py` — the **400-sample Monte-Carlo** whose emptiness is the
evidence for the word **"STRUCTURAL"** in `STATUS.md` — **HARD-WIRES `slip=WiesnerSlip()`** and
samples only `backsweep`, `f_inc`, `k_load`, `blk_dif`.

> **THE DOMINANT WORK-INPUT MODIFIER WAS NEVER IN THE BOX WHOSE EMPTINESS WE USED TO CALL THE
> RESIDUAL "STRUCTURAL".** The Monte-Carlo searched the loss coefficients and declared that no loss
> coefficient rescues the model. **That is true and it is not the claim we made from it.**

### 2d. The one slip counterfactual ever measured (`15-experiments-prereg.md` E5)

Swapping HECC to Qiu-with-the-real-`dβ/dm` moved stage PR from **−2.2 %** (the wrong-signed proxy)
to **+8.9 %** — a **~7 pp swing from a term that is not a loss**. **A single non-loss term has
already been shown to move this model by a third of the entire spread leg (b) says it cannot
touch.**

---

## 3. THE HYPOTHESES — stated so the data can tell them apart

**H_slip.** The three signed PR errors are consistent with a **slip-model error whose sign flips
with machine class** (splitter-free / low-Mach → σ under-predicted; splittered / high-Mach → σ
over-predicted). A different slip model, or the slip inferred from the measured work, **materially
reduces the spread of the three signed errors**, coherently, on one coefficient set.

**H_structural (the incumbent).** Slip is not the driver. Changing the slip model **does not
coherently reduce the spread** — it fixes one machine while breaking another, or moves all three
the same way and leaves the spread intact. The residual is a structural loss/physics deficit, and
the sign split survives.

**H_null (the boring third).** The inverted "measured" slip is **not separable from the model's own
parasitic-work budget and from the measurement's own uncertainty** (§6c, §11). We cannot tell.
**This outcome is reported, not hidden, and it is the one this document works hardest to make
visible** — because it is the outcome that a result-shaped narrative would quietly discard.

---

## 4. THE PROCEDURE — exactly, before it is written

**Three machines × four implemented slip models = 12 combinations. ONE coefficient set. Nothing
else changed.**

```bash
# THE PROBE. It does NOT modify turbodesign/centrifugal/coefficients.py, and it does NOT
# change the shipped default (WiesnerSlip). It substitutes ONLY the `slip=` seam.
uv run python my_scripts/slip_probe.py           # writes my_scripts/outputs/slip_probe.csv
```

`my_scripts/slip_probe.py` is a **PROBE** (`41-prereg-adoption.md` §3.1 rules apply verbatim):
it lives in `my_scripts/`, **never** in `turbodesign/centrifugal/`, it adopts nothing, and the
**frozen set with `WiesnerSlip` remains the CONTROL**. Every result is reported control-vs-variant,
side by side.

**Reported for all 12 combinations:**

| column | why |
|---|---|
| `sigma_model` | what the slip model returns at the converged design point |
| `PR_tt`, **signed PR error [%]** | the falsification axis (the ONLY one — `21-prereg.md` §2 rule 1) |
| `psi` | reported **for the record**. **ψ MAY NEVER BE CITED AS EVIDENCE, IN EITHER DIRECTION** (`21-prereg.md` §2 rule 2). It appears here because §2b(5) is a *motivation*, not a *verdict*. |
| `A = dln(PR)/dln(sigma)` | the **amplification factor**, computed per machine by finite difference. Pre-registered range **A ∈ [0.8, 1.3]** (from §12's Eckardt hand-calc, A ≈ 0.81; from E5's HECC swap, A ≈ 1.25). **If A lands outside [0.5, 2.0] anywhere, the probe is wrong, not the model.** |

**Plus, per machine, the two numbers that make this an experiment and not a bake-off (§6).**

---

## 5. ⭐ THE PREDICTION — COMPUTED BY HAND, IN CLOSED FORM, BEFORE THE PROBE EXISTS

Every σ below is arithmetic, not a fit. **If the probe prints anything else (to 4 dp), the probe is
wrong.** This table is recorded so that no number in it can later be described as a result.

Geometry, from the drivers: **Eckardt O** β₂b = 0°, Z = Z_eff = **20** (no splitters) ·
**HECC** β₂b = −36°, Z = Z_eff = **25.4048** · **CC3** β₂b = −50°, Z = Z_eff = **30**.

| slip model | Eckardt O (β=0°, Z=20) | HECC (β=−36°, Z=25.40) | CC3 (β=−50°, Z=30) |
|---|---|---|---|
| **Wiesner** (shipped, CONTROL) | `1 − √cos0/20^0.7` = **0.877177** | **0.906548** *(repo records 0.9066)* | **0.925856** |
| **Busemann** | **0.877177 — IDENTICAL** ⚠ | **0.906548 — IDENTICAL** ⚠ | **0.925856 — IDENTICAL** ⚠ |
| **Stanitz** `1 − 0.63π/Z` | **0.901040** | **0.922093** | **0.934027** ⛔ OUT OF RANGE |
| **Qiu** (radial term; `dσ_turn` raises σ where `dβ/dm < 0`) | **0.850609** *(no `dβ/dm` → `dσ_turn = 0`)* | **0.9265** *(with the real `dβ/dm = −4.8255`; repo-recorded)* | **≥ 0.940186** *(radial-only bound; the real `dβ/dm < 0` can only raise it)* |

### Three disclosures that follow from that table, and they are not small

**⚠ D1 — `BusemannSlip` IS NOT AN INDEPENDENT MODEL.** `slip.py:167-195`: it **delegates to
Wiesner's basic correlation**, verbatim, with the radius-ratio branch removed — and the shipped
Wiesner is called **without** `r1_over_r2` (`solver.py:375`), so that branch is inert too.
**The two models are bit-identical on all three machines.** *There are not four slip models in this
repo. There are **three**, and one of them is labelled with a second author's name.* This is
recorded here, before the run, so that a "Busemann agrees with Wiesner" line can never be reported
as corroboration.

**⛔ D2 — STANITZ IS OUT OF ITS OWN STATED RANGE ON CC3.** `slip.py:150`: *"Validity:
−45° ≤ β₂b ≤ +45°, best at β₂b ≈ 0."* CC3's β₂b is **−50°**. `CLAUDE.md`: *"A correlation outside
its fitted range is an **error**, not an extrapolation."* **So the one model that (by this table)
lands Eckardt's σ inside the primary-source band is the one model we are forbidden from applying to
CC3.** If the result is "Stanitz fixes Eckardt", the honest report is **"and it may not legally be
carried to the machine that would test it"** — which is a *structural* statement about slip
modelling, not a fix.

**⭐ D3 — STANITZ ON ECKARDT IS 0.901040. THE PRIMARY SOURCE SAYS 0.90–0.91.** Stanitz derived his
model **for radially-bladed impellers** — *exactly* the machine class Eckardt O is, and the one
place his correlation is at its best. **A published, in-range, already-implemented slip model lands
on the primary-source value, and the shipped model misses it by 2.5 % in the direction that starves
the Euler work.** *That is the single most dangerous sentence in this project, and it was written
before the probe ran.*

### The predicted signed PR errors, and the predicted spread (A ∈ [0.8, 1.3])

| slip model | Eckardt | HECC | CC3 | **SPREAD (max − min)** |
|---|---|---|---|---|
| **Wiesner (CONTROL)** | −2.02 | +5.50 | +19.09 | **21.11 pp** |
| **Busemann** | −2.02 | +5.50 | +19.09 | **21.11 pp** *(identical — D1)* |
| **Stanitz** | ≈ **+0.2 to +1.5** | ≈ **+6.9 to +7.7** | ≈ **+20.0 to +20.4** | ≈ **19 to 20 pp** |
| **Qiu** | ≈ **−4.4 to −6.0** | ≈ **+9.3** *(E5 measured +8.9 from a +5.1 baseline)* | ≈ **≥ +21** | ≈ **25 to 27 pp** |

> ### 🛑 THE PRE-REGISTERED PREDICTION IS THAT **NO SLIP MODEL GETS THE SPREAD BELOW ~19 pp**.
> **Every slip model moves all three machines in the SAME direction**, because every one of them is
> a monotone function of `(β₂b, Z)` and all three machines sit on the same side of it. **A term that
> moves all three the same way cannot close a spread.** Slip *shifts* the map; the question is
> whether it *rotates* it. **On this arithmetic, it does not.**
>
> **And that is exactly why the criterion below is set where it is: if any model clears it, this
> arithmetic is wrong, and the incumbent hypothesis falls.**

---

## 6. THE OTHER HALF — THE **MEASURED** SLIP. This is the part that is not a bake-off.

For each machine, invert the Euler equation on the **measured** work:

    Δh_actual = cp · ΔT₀,measured  =  Δh_Euler + Δh_parasitic
    Vt₂       = (cp·ΔT₀,meas − Δh_par) / U₂                      (no inlet swirl)
    σ_inv     = Vt₂/U₂ − (Cm₂/U₂)·tan β₂b

**⚠ 6a — THE INVERSION IS NOT MODEL-FREE, AND IT IS DECLARED SO HERE.** It needs `Δh_par` and
`Cm₂/U₂` **from the model**. It is therefore a *semi-measured* quantity. **This is fatal to any
claim that the inverted σ is "the truth".** Two guards, pre-registered:

- **`Δh_par` is SUBTRACTED, always** — even though `21-prereg.md` §12's `σ ≈ 0.90–0.91` did **not**
  subtract it. Since `Δh_par ≥ 0` (rule 6), subtracting it **LOWERS σ_inv**, i.e. it moves Eckardt's
  σ_inv **toward** Wiesner and makes it **HARDER** to refute leg (b). **The conservative direction
  is the one we take, and we take it before we know what it costs.**
- ⚠️ **THIS MAY ERASE THE WHOLE EFFECT.** Eckardt's parasitic budget (Daily disc friction + Oh
  recirculation) is **the term this project has never been able to constrain**. If it is ≈ 3 % of
  the work, σ_inv(Eckardt) falls from ≈ 0.905 to ≈ **0.878 — onto Wiesner, exactly.** **Then the
  §12 hand-calc that motivated this entire experiment was reading the parasitic budget, not the
  slip.** *That is a live outcome. It is H_null. It is reported as the headline if it happens.*

**⚠ 6b — WHAT EACH MACHINE'S ΔT₀ ACTUALLY IS. They are not equal, and only one is clean.**

| machine | ΔT₀ provenance | what σ_inv inherits |
|---|---|---|
| **HECC** | **DIRECTLY MEASURED** (ΔT₀ = 193.3 K, thermocouple rakes; σ(ΔT₀) = 1.89 K) | **The only non-circular, non-digitized inversion in the matrix.** ±≈1 % on σ. **THE ANCHOR.** |
| **Eckardt O** | ⚠️ **NOT MEASURED.** `21-prereg.md` §11: *"η is measured-pressure + Euler-DERIVED temperature"* — Eckardt computes `Tt3` from the equation of moments (his Eq. 5.8) using his **laser traverse**. | **The velocity/angle channel — his WEAK one: ±3.5 % on velocity, up to ±8° on angle** (TM-75232 Table 5.1). **±3.5 % on σ_inv is the SAME SIZE as the 2.5 % effect we are looking for.** ⇒ **Eckardt's σ_inv may be INCAPABLE of resolving the question.** Stated now. |
| **CC3** | **DIGITIZED** (PR 4.167 and η_tt 0.8664, both off Kulkarni Fig. 8) → ΔT₀ inverted from *two* digitized quantities | Compounded digitization error. **`01-uncertainty.md` rule 2: a SCALED/DIGITIZED band can NEVER buy a PASS.** CC3's σ_inv may **FAIL** or be **INCONCLUSIVE**. It may never confirm. |

**6c — the pre-registered SIGN MAP of `σ_inv − σ_Wiesner`** (this is Harrison's claim, on our data):

| machine | class | predicted sign | predicted magnitude |
|---|---|---|---|
| **Eckardt O** | splitter-free, low Mach | **POSITIVE** (Wiesner under-predicts) | +0.023 … +0.033 |
| **HECC** | splittered, high Mach | **NEGATIVE** (Wiesner over-predicts) | ≈ −0.015 |
| **CC3** | splittered, high Mach | **NEGATIVE** (Du 2018: *"overestimated"*) | < 0 |

---

## 7. THE PASS CRITERION — **X = 10.6 PERCENTAGE POINTS**, AND THE FALSIFIER

### 7a. The criterion, committed

> **H_slip is SUPPORTED iff, with one coefficient set and only the `slip=` seam changed:**
>
> 1. **some single slip model reduces the max-minus-min spread of the three signed PR errors from
>    its current `21.11 pp` to **below `X = 10.6 pp`**; AND**
> 2. **no machine's `|signed error|` exceeds its current value** (`2.02 / 5.50 / 19.09 %`) — *a
>    model that fixes one machine by breaking another has not explained anything;* **AND**
> 3. **that same model's σ agrees with the inverted `σ_inv` (§6) on all three machines to within
>    the inversion band** — *i.e. it was right for the right reason, and (§8) it could have been
>    chosen from geometry alone.*
>
> **All three clauses, or H_slip is not supported.**

### 7b. Why 10.6 — the justification, not a vibe

- **It is exactly half of the current spread (21.11/2 = 10.555 → 10.6).** A mechanism that leaves
  **more than half** of the spread unexplained is not "the driver" of the residual, whatever else it
  is. This is the weakest defensible reading of the word *"explained"*.
- **It is deliberately GENEROUS to H_slip — 5× looser than the project's own bar.**
  `21-prereg.md` §4 defines **BIAS** (the model is a usable tool, calibrate the offset out) as a
  spread **≤ 2.0 pp**. We are **not** demanding that. We are demanding *half*. **H_slip is not being
  set up to fail.**
- **It is far outside the reach of the arithmetic in §5** (best case: Stanitz, ≈ 19–20 pp). **So the
  criterion carries real risk for the incumbent:** it cannot be cleared by any small, plausible
  σ shuffle. Clearing it would require a slip model that differs from Wiesner by **≳ +8 % relative
  σ on Eckardt *relative to* CC3** — a machine-class-dependent swing **no published slip model
  spans**. **If a model clears 10.6 pp, our understanding of what these models do is wrong, and we
  will say so.**

### 7c. ⭐ THE FALSIFIER — what result kills H_slip

**H_slip is FALSIFIED if ANY of the following:**

- **(F1)** **No single slip model brings the spread below 10.6 pp.** (Predicted: this is what
  happens. Best case ≈ 19–20 pp.)
- **(F2)** The model that reduces the spread most does so **while increasing at least one machine's
  `|error|`** — i.e. it *trades* machines rather than explaining them.
- **(F3)** ⭐ **THE STRONGEST, AND IT NEEDS NO MODEL SWAP AT ALL:** **`σ_inv − σ_Wiesner` does NOT
  flip sign with machine class** — it comes out the **same sign on Eckardt (splitter-free) as on
  HECC/CC3 (splittered)**. Then Harrison's mechanism is **not present in our data**, and no
  rearrangement of slip models can produce a sign split from a term that does not have one.
  **F3 can fire from the measured data alone, and it is checked FIRST.**
- **(F4)** The signs in §6c are confirmed but the effect **vanishes under the honest parasitic
  subtraction** (§6a) — i.e. σ_inv(Eckardt) lands within the inversion band of σ_Wiesner. Then the
  §12 result was a **parasitic-budget artefact**, not slip, and this whole document was chasing the
  wrong term. **⇒ H_null. Reported as the headline.**

**H_structural is FALSIFIED** iff all three clauses of §7a pass. Then the word **"STRUCTURAL"** comes
out of `STATUS.md`, the Monte-Carlo's conclusion is restated with its missing dimension named
(§2c), and **argument (b) is withdrawn** (§9).

---

## 8. 🛑 THE TRAP — AND WE ARE WALKING TOWARD IT WITH OUR EYES OPEN

**Four slip models × three machines is FOUR FREE PARAMETERS' WORTH OF SEARCH.** Picking the model
that fits best, *post hoc*, **IS TUNING.** It is precisely the retuning `CLAUDE.md` forbids
(*"One coefficient set. All machines. No per-machine retuning"*), and it is **precisely what the
literature we criticise did**:

- **Kovář et al.: 4608 loss-model combinations, scored by fit.**
- **Yang: nine empirical multipliers, tuned per machine.**
- **This project's own §STATUS: *"the unsourced −37.5° gives the best ψ AND the best PR — that is
  not an argument for −37.5°, it is the SIGNATURE OF A COMPENSATING ERROR."***

> ### **A MODEL CHOSEN BECAUSE IT FITS IS NOT EVIDENCE. IT IS THE FIT.**
> **If this experiment ends with "Stanitz is the best of the four", it has produced NOTHING, and it
> will be reported as having produced nothing.**

### How the experiment avoids it — the four rules, binding

1. **THE HONEST TEST IS NOT "WHICH OF THE FOUR FITS BEST".** It is:
   **(i)** does the **measured** slip (`σ_inv`, inverted from measured work — §6) show the
   **machine-class sign flip** Harrison reports? and **(ii)** does **any model predict that flip
   *a priori*, from geometry alone**, without being told the answer?
   **Question (i) is answered from the DATA, with no model swap at all** (§7c F3), **and it is
   answered FIRST, before the 12 combinations are looked at.**
2. **NO MODEL IS ADOPTED BY THIS DOCUMENT.** Not one. Adoption requires a **separate**
   pre-registration, the **PI's sign-off**, a **new ledger blob**, and a full `CURRENT-NUMBERS.md`
   regeneration (`41-prereg-adoption.md` §3.1). **`WiesnerSlip` remains the shipped default
   whatever this finds.**
3. **THE MODEL THAT WINS ON SPREAD IS DISQUALIFIED UNLESS IT ALSO WINS ON σ_inv** (clause 3 of
   §7a). *A model must be right about the slip factor to be allowed to be right about the pressure.*
   **This is what stops a spread reduction that is really a loss error in disguise.**
4. **THE OUT-OF-RANGE BAR IS ENFORCED, EVEN IF IT COSTS US THE ANSWER** (D2): **Stanitz may not be
   applied to CC3 at β₂b = −50°.** If Stanitz is the model that would have won, **it wins on two
   machines and is inadmissible on the third, and we report exactly that** rather than
   extrapolating a 1952 correlation 5° past its stated limit to complete a table.

---

## 9. WHAT WE WILL CONCLUDE, IN ADVANCE, FOR EACH OUTCOME

| # | outcome | **conclusion — committed now** |
|---|---|---|
| **O1** | **F3 fires:** `σ_inv − σ_W` has the **same sign** on all three | **H_slip is DEAD.** Harrison's mechanism is not in our data. Argument (b) **STANDS** — but §9a still applies. **This is the outcome that most protects the paper, and it is the one we are least entitled to expect.** |
| **O2** | **F4 fires:** the sign flip is real but **dies under the honest parasitic subtraction** | **H_null.** *The §12 result — the finding that launched this experiment — was reading the unconstrained **parasitic** budget, not slip.* **The paper gains a new, sharper caveat: our slip evidence and our parasitic evidence are NOT SEPARABLE on Eckardt, and we say so.** |
| **O3** | Sign flip **confirmed**, but **no model clears X = 10.6 pp** (predicted) | **H_slip is supported as a MECHANISM and refuted as a FIX.** Slip error is real, its sign flips with machine class, **and none of the four implemented models captures it.** ⇒ **ARGUMENT (b) MUST BE WITHDRAWN** (§9a). The falsification survives on leg (a) — the sign split — **but the paper may no longer claim that no repair can lift the low machine.** |
| **O4** | **A model clears all three clauses of §7a** | ⭐ **H_structural IS FALSIFIED. The residual is a SLIP-MODEL ERROR, not a structural loss deficit.** The word *"STRUCTURAL"* is struck from `STATUS.md`. **Argument (b) is withdrawn. The Monte-Carlo's conclusion is restated with its missing dimension named.** **The paper changes from a falsification paper to a MECHANISM paper. THIS IS THE BIGGER RESULT AND IT WILL NOT BE SUPPRESSED BECAUSE THE FALSIFICATION IS THE STORY ALREADY DRAFTED.** |
| **O5** | A model reduces the spread but **breaks a machine** (F2), or wins on spread and **loses on σ_inv** | **Rejected as a FIT.** Reported as such, by name, with the number it "achieved". **§8 is why this row exists.** |

### 9a. ⭐ THE WITHDRAWAL CRITERION FOR ARGUMENT (b) — IT IS **WEAKER** THAN X, AND THAT IS THE POINT

**Argument (b) does not claim that slip explains the residual. It claims that *no repair can lift
the low machine*.** Refuting it therefore does **NOT** require any model to fit all three machines.
It requires only **the existence of one credible, source-backed, non-loss repair with the right
sign.**

> **ARGUMENT (b) MUST BE WITHDRAWN FROM THE PAPER IFF:**
> **`σ_inv(Eckardt) > σ_Wiesner(Eckardt) = 0.877177` by more than the §6 inversion band**
> *(with the parasitic work honestly subtracted — §6a)*.
>
> Because then a **WORK** term — non-negative in the right direction, published, already
> implemented (**Stanitz: 0.901040, in its stated range, derived for exactly this blade class**) —
> **raises the low machine's predicted pressure**, and the sentence *"every repair we can think of
> is a missing internal loss, which can only push predicted pressure DOWN"* **is false as written.**

**This can fire in outcome O3 — i.e. WITHOUT any model passing X.** The two criteria are separate
on purpose. **X governs "does slip explain the residual". §9a governs "is the paper's sentence
true".** Conflating them would let a failure to fit rescue a false claim.

---

## 10. 🛑 PRECONDITION — **THIS EXPERIMENT IS BLOCKED. IT DOES NOT RUN AGAINST A MODEL THAT IS ABOUT TO CHANGE.**

**Three suspected defects in the frozen model are under adjudication:**

| # | suspected defect | claimed magnitude |
|---|---|---|
| **B1** | **Jansen skin friction** — the mean relative velocity possibly carries a **wrong sign** | **~3.25×** on the term |
| **B2** | **Daily disc friction** possibly **4× low** | 4× (a **PARASITIC** term — and §6a's whole argument runs through the parasitic budget) |
| **B3** | **Reported efficiency possibly omits the diffusion-system loss** | unknown |

> **IF ANY OF THE THREE IS CONFIRMED, THE BASELINE SIGNED ERRORS `−2.02 / +5.50 / +19.09` CHANGE,
> AND WITH THEM THE `21.11 pp` SPREAD AND THE CRITERION `X = 10.6 pp` DERIVED FROM IT.**
>
> **THIS PRE-REGISTRATION'S NUMBERS MUST THEN BE RESTATED — IN A NEW DOCUMENT, BEFORE THE RUN.**
> A pre-registration is superseded, **never edited**. **`44-…` is not amended to fit a new
> baseline; it is replaced.**
>
> **B2 is not a bystander here — it is load-bearing.** `Δh_par` enters the σ inversion directly
> (§6a). **A 4× error in Daily disc friction moves `σ_inv` on the very machine (Eckardt) whose
> `σ_inv` decides §9a.** **Running this experiment before B2 is adjudicated would produce a
> measured slip factor computed with a disc-friction term we already suspect is wrong by 4×.**

**THE GATE:** ✅ B1, B2 and B3 **adjudicated** (confirmed *or* dismissed, in writing) → ✅ baseline
regenerated via `uv run python my_scripts/current_numbers.py` → ✅ new ledger blob recorded → **then
and only then** the criterion X is restated (in `45-…`) and the probe runs.

---

## 11. THE CONFOUND WE DECLARE AND CANNOT SEPARATE

**Two of the three machines lie OUTSIDE the stated validity range of the correlation set.**

| machine | PR | Aungier's stated validity: **PR ≤ 3.5** | sign of PR error |
|---|---|---|---|
| **Eckardt O** | **2.22** | ✅ **IN RANGE** | **NEGATIVE (−2.02 %)** |
| **CC3** | 4.17 | ❌ **OUT** | POSITIVE (+19.09 %) |
| **HECC** | 4.68 | ❌ **OUT** | POSITIVE (+5.50 %) |

> ### **THE IN-RANGE MACHINE IS THE ONE CARRYING THE NEGATIVE SIGN. THAT IS A COMPLETE ALTERNATIVE
> EXPLANATION FOR THE SIGN SPLIT, AND IT HAS NOTHING TO DO WITH SLIP.**

**Machine class (splittered / splitter-free), Mach number, loading, and correlation-range validity
are ALL CONFOUNDED with each other across these three machines.** Every one of them separates
{Eckardt} from {HECC, CC3}. **This experiment cannot separate them, and no re-analysis of these
three machines can.**

**What this means, concretely, and it is stated before the result so it cannot be forgotten after:**
**even O4 — a slip model clearing all three clauses of §7a — does NOT prove the mechanism is
slip.** It proves that *a σ shift ordered like the confound reduces the spread*, and **every
confound is ordered like the confound.** The claim that survives is the weaker one: **a NON-LOSS
term of the right sign exists** — which is all §9a needs, and all it will be permitted to say.

**Breaking the confound requires a FOURTH machine that is splitter-free AND high-PR, or splittered
AND low-PR. We do not hold one.** It is named here as the acquisition this project needs next.

---

## 12. A MEASUREMENT-BAND CORRECTION, FOUND WHILE WRITING THIS, AND IT AFFECTS §7a CLAUSE 2

**`docs/paper/tex/generated/numbers.tex:93` asserts `\PRBandHeccCoverage = 95\%  % STATED by
Braunscheidel 2014, Table 5`. Braunscheidel Table 5 states NO coverage factor.** The table carries
only a bare `(±Uncertainty)` column; the *"2-sigma, 95 % confidence"* sentence appears once, in
§III.B, attached to the **instrument-level** scanning-pressure system — **not** to the propagated
Table-5 quantities.

- The **value** (±0.16 % = 0.0074/4.68) is **correct and unchanged**.
- The **coverage claim** is **inferred, not stated** — the same status we (correctly) assign to
  Eckardt.
- ⇒ **NEITHER machine publishes a coverage factor on its propagated PR band.** The paper's
  rhetorical contrast — *"Eckardt's is unstated; HECC's is an explicit 95 % CI"* — **is half
  unearned.** The Eckardt caveat becomes **symmetric**, not special pleading.

**Consequence for THIS experiment:** none of the *values* in §2a move, so `X = 10.6 pp` stands. But
**clause 2 of §7a is scored on `|signed error|`, not on `k`**, precisely so that it does not depend
on a coverage factor **neither source states.** *Written that way before this was found; kept that
way now that it is.*

**NOT FIXED HERE.** The fix belongs in the **generator** (`my_scripts/paper_numbers_tex.py`), not in
the generated file, and it requires verifying Braunscheidel §III.B's wording **from a rendered page
image, not OCR**. This document's brief forbids touching `my_scripts/`. **It is handed back, named,
in `docs/BLOCKED.md` terms: OPEN.**

---

## 13. WHAT IS NOT PERMITTED, WHATEVER THE RESULT

1. **NOTHING IS ADOPTED.** `WiesnerSlip` remains the shipped default. The frozen set is the CONTROL.
2. **DO NOT PICK THE MODEL THAT MAKES A MACHINE PASS.** (§8. This is the whole reason for the file.)
3. **No coefficient is changed.** Not one. The `slip=` seam is the only thing this probe touches.
4. **Stanitz is not carried to CC3.** Out of range is an error, not an extrapolation.
5. **ψ is never cited as evidence** (`21-prereg.md` §2 rule 2), in either direction.
6. **CC3 can never buy a PASS** (`01-uncertainty.md` rule 2).
7. **The probe does not run until §10's gate is green.**

---

## 14. PI SIGN-OFF

- [ ] **§10 gate:** B1 / B2 / B3 adjudicated in writing, baseline regenerated, new ledger blob
- [ ] **X = 10.6 pp** and the falsifiers F1–F4 accepted as written
- [ ] **§9a** accepted: the criterion for withdrawing argument (b) is **weaker** than X, and binding
- [ ] `my_scripts/slip_probe.py` may be written (PROBE ONLY — no adoption)

*If the answer is O3 or O4, argument (b) comes out of the paper. That was agreed here, before the
number existed.*
