# 45a — E-R12 RESTATED against the NEW baseline. **WRITTEN BEFORE THE RUN.**

> ## 🛑 THIS DOCUMENT CONTAINS NO RESULTS. IT IS THE PRE-REGISTRATION, RESTATED.
> **It was written, in full, BEFORE `my_scripts/slip_experiment.py` was executed against the
> post-Jansen-fix model.** The result lives in a *separate* file (`46-r12-result.md`) which did
> not exist when this one was finished. If you are reading this in a diff that also contains a
> number produced by the probe, **the experiment is void.**
>
> `44-prereg-slip.md` is **SUPERSEDED, NOT EDITED.** It is a historical record. It stays exactly
> as it was written, wrong baseline and all. **This file replaces it.** That replacement is the
> mechanism `44-…` §10 itself demanded — *"THIS PRE-REGISTRATION'S NUMBERS MUST THEN BE RESTATED
> — IN A NEW DOCUMENT, BEFORE THE RUN."*

**Predecessors:** `44-prereg-slip.md` (the original, blocked at its own §10),
`45-jansen-skinfriction-fix.md` (the model change that moved the baseline), `21-prereg.md`,
`41-prereg-adoption.md`.

---

## 1. THE §10 GATE IS **GREEN**. Here is the adjudication, in writing.

`44-…` §10 blocked the experiment behind three suspected defects. **All three are now
adjudicated.** Two were *refuted*; one was *confirmed and fixed*.

| # | suspected defect | **adjudication** | authority |
|---|---|---|---|
| **B1** | Jansen skin friction — the mean relative velocity is wrong | ✅ **CONFIRMED AND FIXED.** Kovář Eq. (33) is **not a mean**: its weights sum to 2 over a denominator of 4, and it returned `W̄ = 103.6 m/s` at HECC — **below the minimum (148.6 m/s) of the three velocities it was averaging.** Replaced with **Oh (1997) Table 6**'s five-term form, which normalises exactly. Loss was low by **3.65×**. | `45-jansen-skinfriction-fix.md` §1–2 |
| **B2** | Daily disc friction is **4× low** | ❌ **REFUTED. The code was right.** Oh Table 6 prints `Δh_df = f_df·ρ̄·**r₂²**·U₂³/(4ṁ)` — **r₂ squared, not D₂ squared.** Since `D₂² = 4r₂²`, the leading **`0.25` IS the D₂→r₂ conversion**, not a transcription artefact. The class returns **1.058×** Oh's value; the residual is Kovář's clearance term inside `K_f`, not the prefactor. **The accusation was ours, and it was wrong.** | `45-…` §7.1 |
| **B3** | The reported efficiency omits the diffusion-system loss | ❌ **REFUTED for the paper.** The paper reports **`stage_eta_poly_realgas`** — post-diffuser, post-EGV, real-gas exponent. The field that *was* mis-documented (`eta_is`, an **impeller-only** split wrongly attributed to Oh's Eq. 2) had exactly **one** consumer, `my_scripts/fc_adoption_probe.py`, and **no paper number flows through it.** Renamed `impeller_eta_is`, re-documented. | `45-…` §7.2 |

**B2 was load-bearing and it is now dead as a threat.** `44-…` §10 warned: *"Running this
experiment before B2 is adjudicated would produce a measured slip factor computed with a
disc-friction term we already suspect is wrong by 4×."* **We no longer suspect it.** The 4×
sensitivity row stays in the probe's output — but as a **sensitivity**, not as a live defect.

✅ Baseline regenerated (`uv run python my_scripts/current_numbers.py`).
✅ New ledger blob: **`f6ab39cdeae2f5bc0efe4be0e411928ddaad5070`** (was `ef3352dd…`).
✅ **THE GATE IS GREEN. The probe may run — after this document is finished, and not before.**

---

## 2a. THE BASELINE — **RESTATED**. Every number taken from the regenerated
`docs/paper/CURRENT-NUMBERS.md` §1 and `docs/paper/tex/generated/numbers.tex`. **Nothing retyped.**

| machine | measurand | model PR_tt | measured PR_tt | **signed error** | *(was)* |
|---|---|---|---|---|---|
| **Eckardt O** (14 000 rpm, 5.31 kg/s) | impeller-only, MEASURED | **2.158352** | 2.2190 | **−2.73 %** | *(−2.02 %)* |
| **NASA HECC** (design point) | **STAGE**, MEASURED | **4.780524** | 4.6847 | **+2.05 %** | *(+5.50 %)* |
| **NASA CC3** (ṁ_corr = 4.563) | impeller-only, DIGITIZED | **4.813221** | 4.1667 | **+15.52 %** | *(+19.09 %)* |

> ### **NEW max-minus-min spread of the signed errors: `+15.52 − (−2.73)` = 18.25 pp.**
> *(was 21.11 pp)*. **Fixed here, before the run, so it cannot be redefined later.**

**The sign split SURVIVED the fix** — Eckardt negative, HECC and CC3 positive. Leg (a) of the
paper's argument is untouched by anything in this document.

---

## 5. THE PREDICTION — **RESTATED**, and one cell of it **REMOVED**

### 5.1 The σ table is UNCHANGED — and that is a fact about the models, not a convenience

Eleven of the twelve σ are **closed-form functions of `(β₂b, Z)` alone**. The Jansen fix changed
a *loss*; it changed **no geometry**. **Therefore eleven of the twelve σ do not move, and they
remain HARD gates on the probe** (`slip_experiment.py::PREREG_SIGMA`, mismatch ⇒ exit 1):

| slip model | Eckardt O (β=0°, Z=20) | HECC (β=−36°, Z=25.40) | CC3 (β=−50°, Z=30) |
|---|---|---|---|
| **Wiesner** (shipped, CONTROL) | **0.877177** | **0.906548** | **0.925856** |
| **Busemann** | **0.877177 — IDENTICAL** ⚠ D1 | **0.906548 — IDENTICAL** ⚠ | **0.925856 — IDENTICAL** ⚠ |
| **Stanitz** `1 − 0.63π/Z` | **0.901040** | **0.922093** | **0.934027** ⛔ INADMISSIBLE |
| **Qiu** | **0.850609** *(dβ/dm = None ⇒ dσ_turn = 0 exactly)* | **NOT PRE-REGISTERED — see D1 below** | **0.940186** *(dβ/dm = None ⇒ dσ_turn = 0 exactly)* |

D1 (Busemann ≡ Wiesner, bit-for-bit) and D3 (Stanitz-on-Eckardt = 0.901040 lands on the primary
source's σ ≈ 0.90–0.91) from `44-…` §5 **stand verbatim and are not restated here.**

### 5.2 The predicted signed PR errors, restated on the new baseline (A ∈ [0.8, 1.3])

| slip model | Eckardt | HECC | CC3 | **SPREAD (max − min)** |
|---|---|---|---|---|
| **Wiesner (CONTROL)** | −2.73 | +2.05 | +15.52 | **18.25 pp** |
| **Busemann** | −2.73 | +2.05 | +15.52 | **18.25 pp** *(identical — D1)* |
| **Stanitz** | ≈ **−0.6 to +0.7** | ≈ **+3.4 to +4.2** | ⛔ **NOT COMPUTED — see D2** | ⛔ **N/A — INADMISSIBLE** |
| **Qiu** | ≈ **−5.1 to −6.7** | *(flow-dependent — not pre-registered)* | ≈ **≥ +17.5** | ≈ **23 to 25 pp** |

> ### 🛑 THE PRE-REGISTERED PREDICTION IS UNCHANGED IN ITS SUBSTANCE: **NO SLIP MODEL GETS THE SPREAD BELOW ~18 pp.**
> Every slip model here is a **monotone function of `(β₂b, Z)`**, and all three machines sit on the
> same side of it. **Every model moves all three machines the SAME direction.** A term that moves
> all three the same way **cannot close a spread.** Slip *shifts* the map; the question is whether
> it *rotates* it. **On this arithmetic, it does not.** And the criterion below is set precisely
> where a model would have to prove that arithmetic wrong to clear it.

---

## 7. THE PASS CRITERION — **X = 9.13 pp**. **RE-DERIVED BY THE RULE. NOT RE-CHOSEN.**

### 7a. The criterion, committed (clauses unchanged; only X moves, and it moves *mechanically*)

> **H_slip is SUPPORTED iff, with one coefficient set and only the `slip=` seam changed:**
> 1. some single slip model reduces the max-minus-min spread of the three signed PR errors from
>    **`18.25 pp`** to **below `X = 9.13 pp`**; **AND**
> 2. **no machine's `|signed error|` exceeds its current value** (`2.73 / 2.05 / 15.52 %`); **AND**
> 3. that same model's σ agrees with the inverted `σ_inv` (§6) on all three machines to within
>    the inversion band.
>
> **All three clauses, or H_slip is not supported.**

### 7b. ⭐ WHY 9.13, AND WHY THAT IS **NOT** MOVING THE GOALPOSTS

**`44-…` §7b did not commit to the number 10.6. It committed to a RULE, and it wrote the rule
down:**

> *"It is exactly half of the current spread (21.11/2 = 10.555 → 10.6). **A mechanism that leaves
> more than half of the spread unexplained is not 'the driver' of the residual.**"*

**We applied that rule. We did not choose a number.**

```
X = ceil(spread / 2)  to 2 dp    =    18.25 / 2   =   9.125   →   X = 9.13 pp
```

The rounding direction (**up**, i.e. *toward* H_slip) is the same one `44-…` used
(10.555 → **10.6**, not 10.5). **The rule, the tie-break, and the rounding are all inherited.
The only input that changed is the spread — and it changed because the MODEL changed, which is
exactly the contingency §10 was written to handle.**

**This is what "moving the goalposts" would have looked like, and it is what we did not do:**

| | what a goalpost-move looks like | what we did |
|---|---|---|
| **the rule** | quietly restated to fit the new spread | **unchanged, quoted verbatim from `44-…` §7b** |
| **the number** | picked, then justified | **derived; the derivation is one line of arithmetic and it is printed above** |
| **the direction** | X *loosened* because the model got better | **X TIGHTENED (10.6 → 9.13).** The fix shrank the spread, so the bar a slip model must clear got **HARDER**, not easier. |
| **the timing** | after the run | **before the run** |

**Note the direction, because it matters.** The Jansen fix **helped** the model (18.25 pp < 21.11
pp). Under the rule, a smaller spread means a **smaller** X — **a mechanism must now explain a
smaller residual to the same standard.** *We are holding H_slip to a stricter bar than the
document that invented it did.* **Had we wanted to protect the incumbent, keeping X = 10.6 pp
against an 18.25 pp spread would have been the way to do it — that is a 58 % bar instead of a
50 % one. We did not.**

**It remains deliberately GENEROUS to H_slip:** `21-prereg.md` §4 defines **BIAS** (the model is a
usable tool, calibrate the offset out) as a spread **≤ 2.0 pp**. We demand *half*, not that.
**H_slip is not being set up to fail.** And it remains **far outside the reach of the arithmetic
in §5.2** (best case ≈ 18 pp), so it carries real risk for the incumbent: **if a model clears
9.13 pp, our understanding of what these models do is wrong, and we will say so.**

### 7c. The falsifiers F1–F4 are **unchanged**, save for the one number inside F1

- **(F1)** No single slip model brings the spread below **9.13 pp**. *(Predicted: this fires.)*
- **(F2)** The model that reduces the spread most does so **while increasing at least one
  machine's `|error|`** — it *trades* machines rather than explaining them.
- **(F3)** ⭐ **THE STRONGEST, AND IT NEEDS NO MODEL SWAP:** **`σ_inv − σ_Wiesner` does NOT flip
  sign with machine class.** Then Harrison's mechanism is **not present in our data**, and no
  rearrangement of slip models can produce a sign split from a term that does not have one.
  **F3 fires from the MEASURED data alone, and it is checked FIRST.**
- **(F4)** The signs are confirmed but the effect **vanishes under the honest parasitic
  subtraction** (§6a) ⇒ **H_null.** Reported as the headline.

**§9a — the withdrawal criterion for argument (b) — is UNCHANGED and remains BINDING:**

> **ARGUMENT (b) MUST BE WITHDRAWN IFF `σ_inv(Eckardt) > σ_Wiesner(Eckardt) = 0.877177` by more
> than the §6 inversion band**, with the parasitic work honestly subtracted.
> **It is WEAKER than X, it can fire without any model passing X, and that is the point.**

---

## D. ⭐ FOUR DEFECTS THE PROBE FOUND IN `44-…`. Each is resolved HERE, BEFORE THE RUN.

Writing the probe against the pre-registration exposed four places where `44-…` was **wrong, or
demanded something it also forbade.** A pre-registration that survives contact with its own
implementation unchanged has probably not been implemented carefully. **These are recorded, with
their resolutions, before any of them can be traded for a result.**

### D1 — §5 hard-gated **Qiu-on-HECC (0.9265)** as "arithmetic". **IT IS NOT.** ⇒ demoted to WARN.

`44-…` §5 said *"Every σ below is arithmetic, not a fit. If the probe prints anything else (to
4 dp), the probe is wrong."* **That is true of eleven of the twelve cells. It is FALSE of the
twelfth.**

**QiuSlip's `dσ_turn` (Qiu 2011 Eq. 10b) carries `φ₂ = Cm₂/U₂` — a CONVERGED OUTPUT of the
loss/continuity solve.** It moves **whenever `losses.py` moves.** And `losses.py` **just moved**
(B1). **A quantity that is a function of the model under adjudication cannot be a hard gate on
that model.** Hard-gating it would mean the probe **exits 1 whenever the loss model changes** —
i.e. it would be a test of the loss model wearing a slip model's name.

- **RESOLUTION:** `("NASA HECC", "Qiu")` is moved to `FLOW_DEPENDENT_SIGMAS`. It is checked and
  printed at **WARN**, never HARD. **The prereg records NO expected value for it** — the repo's
  `0.9265` is a *recorded* number from a pre-B1 solve, not arithmetic, and it is quoted only as
  the historical value it drifted from. **The other eleven remain HARD.**
- **AND THE ASYMMETRY IS NOT AN ACCIDENT:** Qiu on **Eckardt** and on **CC3** *are* geometry-only
  — **both drivers carry `dbeta_dm_te = None`**, so QiuSlip's own no-fallback rule sets
  `dσ_turn = 0` **exactly**, `φ₂` drops out, and the radial term alone remains. **Only HECC
  supplies a real `dβ/dm`, and only HECC's Qiu σ is therefore flow-dependent.** That is Qiu's own
  treatment of an unavailable gradient (Qiu 2011 §3.3), not a probe simplification.

### D2 — §5 **pre-registered a value for a cell §13 rule 4 FORBIDS COMPUTING.** ⇒ prediction REMOVED.

`44-…` §5 tabulated **"Stanitz on CC3 ≈ +20.0 to +20.4 %"** — and `44-…` §13 rule 4 says
**"Stanitz is not carried to CC3"** (β₂b = −50° against Stanitz's own stated |β₂b| ≤ 45°;
`CLAUDE.md`: *out of range is an ERROR, not an extrapolation*).

> ### **YOU CANNOT BOTH REFUSE TO COMPUTE A CELL AND PRE-REGISTER ITS VALUE.**
> That prediction could only ever have been checked by **doing the forbidden thing.** It was a
> smuggled extrapolation, and it was ours.

- **RESOLUTION: THE PREDICTION IS REMOVED.** §5.2 above carries **⛔ NOT COMPUTED** in that cell.
  The σ (0.934027) remains in the σ table as **arithmetic only** — it is a closed-form function of
  `(β₂b, Z)` and the probe reproduces it **without ever solving the machine with it.**
- **⭐ AND THE CONSEQUENCE IS STATED PLAINLY, BEFORE THE RUN, BECAUSE IT IS ITSELF A FINDING:**

> ## **STANITZ'S SPREAD IS `N/A` (INADMISSIBLE). STANITZ CANNOT CLEAR X **AT ALL**.**
> Clause 1 of §7a is a **three-machine** quantity. **A three-machine spread cannot be formed from
> two machines.** So Stanitz cannot pass — **not because it fails, but because it may not legally
> be carried to the machine that would test it.**
>
> **This is a finding about the EXPERIMENT'S REACH, not about Stanitz.** And it lands on the one
> model that (§5, D3) sits **inside its stated range on Eckardt** and **on the primary source's
> σ ≈ 0.90–0.91**. **The model best placed to test H_slip is the model this experiment is not
> allowed to run.** *We report that rather than extrapolating a 1952 correlation 5° past its
> stated limit to complete a table.* **It is visible BEFORE the run, so it can never be mistaken
> for an excuse constructed after one.**

### D3 — ⭐ §2a and §6b were **INCONSISTENT ON THE ANCHOR BY ~1.1 %**. **INVESTIGATED. RESOLVED. AND IT COST A CLAIM IN `45-…`.**

`44-…` §6b fixes **ΔT₀ = 193.3 K** (directly measured). `44-…` §2a fixes **ψ_measured = 0.8100
± 0.0080**. **With the library's own `cp` and `U₂` these do not agree:**

```
U₂ = ω·r_te = (21789 · π/30) · 0.21581 m           = 492.4220 m/s      (the driver's own r_te)
ψ  = cp·ΔT₀/U₂² = 1005.0 · 193.3 / 492.4220²       = 0.8012            ← NOT 0.8100
```

**A 1.1 % gap, on the ANCHOR machine, OUTSIDE the 0.99 % (2σ) band the prereg itself derives for
ψ.** Both numbers cannot be right.

**THE PRIMARY, READ FROM A RENDERED PAGE IMAGE** (`research/papers/braunscheidel_2014_AIAA_hecc-stage-performance.pdf`, **p. 11, Table 5**, rendered at 160 dpi — **not OCR**):

| what the page actually says | consequence |
|---|---|
| The metric's name is **"Work factor"** and its stated definition, printed in the *Design Goal* column, is **`0.60 < ΔH₀/U₂² < 0.75`** | **It is `ΔH₀/U₂²` — a REAL total-ENTHALPY rise.** It is **NOT** `cp·ΔT₀/U₂²` with a constant `cp`. |
| The *Measured* column reads **`0.81`** — **two significant figures** | ⇒ its true value lies in **[0.805, 0.815]**. |
| **Table 5's `(±Uncertainty)` column carries a band on `p₀,₃/p₀,₀` (±0.0074), `ṁ_c,in` (±0.1) and `η_tt` (±0.011) — and on NOTHING ELSE.** **Work factor has NO ± at all.** | ⇒ **the prereg's `± 0.0080` on ψ is NOT STATED BY THE SOURCE.** It is a *derived* band, and `44-…` §2a presented it as if it were measured. |

**THE RECONCILIATION — and it is exact, using the library's OWN real-gas table
(`state.py::Air.cp_mean`, Çengel & Boles), no new constant introduced:**

```
cp(288.15 K)                       = 1005.0   J/(kg K)     ← the library's CONSTANT cp
cp_mean(288.15 K → 481.45 K)       = 1012.71  J/(kg K)     ← the MASS-AVERAGED cp over HECC's own compression
ΔH₀/U₂²  (Braunscheidel's metric)  = 1012.71 · 193.3 / 492.4220²  =  0.8073   →  rounds to 0.81 at 2 s.f.  ✅
cp·ΔT₀/U₂² (the library's ψ)       = 1005.00 · 193.3 / 492.4220²  =  0.8012   →  rounds to 0.80          ❌
```

**Cross-check, the other way round:** the ΔT₀ implied by NASA's rounded `0.81` on a real-gas
footing is **193.94 K** — against the directly-measured **193.3 K**, a gap of **0.64 K, INSIDE
the measured ±1.89 K (2σ) band.**

> ### ✅ **RESOLVED. THEY WERE NEVER INCONSISTENT — THEY WERE NEVER THE SAME QUANTITY.**
> **NASA's 0.81 is a real-gas `ΔH₀/U₂²`, quoted to 2 s.f., with no stated band. The library's ψ is
> a constant-`cp` `cp·ΔT₀/U₂²`.** The 1.1 % gap is **0.77 % of real-gas `cp` + rounding**, and
> both channels agree with **ΔT₀ = 193.3 K** to well inside its own measured 2σ.

**WHICH VALUE THE EXPERIMENT USES, AND WHY:**

> **THE EXPERIMENT USES ΔT₀ = 193.3 ± 1.89 K (2σ), AND ONLY THAT.**
> It is the **primary measurand** — a thermocouple reading, not a derived, rounded,
> real-gas-dependent ratio. **ψ is a DERIVED quantity in both frames**, and by `21-prereg.md` §2
> rule 2 / `44-…` §13 rule 5 **ψ MAY NEVER BE CITED AS EVIDENCE, IN EITHER DIRECTION.** The σ
> inversion (§6) runs on `cp·ΔT₀`, in the library's own constant-`cp` frame, **consistently on
> both sides of the balance** — model and measurement are compared on the *same* `cp`, which is
> exactly the mistake `44-…` §2a made and this section undoes.

**⚠️ AND IT COSTS A CLAIM — `45-jansen-skinfriction-fix.md` §5.1 IS WRONG, AND IS RETRACTED HERE:**

`45-…` §5.1 announced *"**ψ crossed INTO its band** — from 1.85× its derived 2σ band to **0.34×
(inside it)**"*, by comparing the model's **constant-cp** ψ = 0.8127 against NASA's **real-gas**
0.8100 (+0.33 %). **That comparison is the apples-to-oranges this section just diagnosed.** On a
like-for-like footing:

```
model ΔT₀      = ψ_model·U₂²/cp = 0.8127 · 492.4220² / 1005.0   = 196.09 K
measured ΔT₀   =                                                  193.30 ± 1.89 K (2σ)
work error     = +1.44 %      against a 2σ band of ±0.98 %      = 1.48× the band   ← STILL OUTSIDE
```

> ### **ψ DID NOT CROSS INTO ITS BAND. IT IS AT 1.48× IT, NOT 0.34×.** `45-…` §5.1 IS RETRACTED.
> The **direction** of `45-…`'s claim was right (the fix moved ψ toward the measurement, 1.85× →
> 1.48×); the **conclusion** was not. `docs/paper/01-uncertainty.md` and
> `\PsiMeasHecc = 0.8100` in `numbers.tex` compare a constant-`cp` model ψ against a real-gas
> measured ψ and thereby **UNDERSTATE the work error by ~1.1 pp.** **Handed back as OPEN** (the
> fix belongs in the generator, `my_scripts/paper_numbers_tex.py` — not in a generated file, and
> not in this document, whose brief is the slip experiment).
>
> **This RETRACTION STRENGTHENS the paper's position and we report it anyway** — the model
> over-predicts the work by more than we had just claimed. **We are not in the business of
> reporting only the corrections that cost us something.**

### D4 — §6a never said **WHOSE MODEL** supplies `Δh_par` and `Cm₂/U₂`. ⇒ **PINNED TO THE CONTROL.**

`44-…` §6a admitted the inversion is *semi-measured* — it needs `Δh_par` and `Cm₂/U₂` **from the
model** — but **never said which model.** Both change with the slip model. So `σ_inv` is
**model-dependent**, and §7a **clause 3** ("the model's σ must agree with σ_inv") is **mildly
circular**: each model would be scored against a σ_inv **it had itself moved.**

- **RESOLUTION, written into §6a and into the probe:**
  1. **`σ_inv` IS PINNED TO THE CONTROL (Wiesner) CONVERGED STATE.** One σ_inv per machine, from
     one state, **the same one for every model.** Clause 3 is scored against **that** number and
     no other. **The CONTROL is the frozen shipped model; scoring the variants against the
     incumbent's state is the conservative choice, and it is the one that cannot be gamed by a
     variant that moves its own target.**
  2. **AND `σ_inv` IS *ALSO* REPORTED UNDER EACH MODEL'S OWN CONVERGED STATE**, side by side, in
     the sweep. **The circularity is not eliminated — it is MADE VISIBLE.** If the two columns
     disagree materially, **that disagreement is the size of the circularity**, and it is printed
     rather than hidden inside a clause that quietly resolved it.

---

## 6a. THE INVERSION — restated with D4 folded in

    Δh_actual = cp · ΔT₀,measured  =  Δh_Euler + Δh_parasitic
    Vt₂       = (cp·ΔT₀,meas − Δh_par) / U₂                      (no inlet swirl)
    σ_inv     = Vt₂/U₂ − (Cm₂/U₂)·tan β₂b

- **`Δh_par` and `Cm₂/U₂` come from the CONTROL (WiesnerSlip) converged state.** Per D4. One
  σ_inv per machine. *Also* reported per-model, for visibility, never for scoring.
- **`Δh_par` is SUBTRACTED, always** — even though `21-prereg.md` §12's σ ≈ 0.90–0.91 did **not**
  subtract it. Since `Δh_par ≥ 0`, subtracting it **LOWERS σ_inv**, i.e. it moves Eckardt's σ_inv
  **toward** Wiesner and makes leg (b) **HARDER** to refute. **The conservative direction is the
  one we take, and we take it before we know what it costs.**
- **ΔT₀ per machine — unchanged from `44-…` §6b, except that D3 now vindicates HECC's:**
  **HECC 193.3 ± 1.89 K, DIRECTLY MEASURED — THE ANCHOR** · **Eckardt: NOT MEASURED**, inverted
  from his Euler-derived η via the laser traverse, ±3.5 % (**the same size as the effect we are
  hunting** — Eckardt's σ_inv may be *incapable* of resolving the question, and that is stated
  now) · **CC3: DIGITIZED TWICE OVER**, and by `01-uncertainty.md` rule 2 **can never buy a PASS.**
- **§6c's predicted SIGN MAP is unchanged:** Eckardt (splitter-free) **POSITIVE**; HECC and CC3
  (splittered) **NEGATIVE**. That is Harrison's claim, on our data.

---

## 8 / 11 / 13 — THE TRAP, THE CONFOUND, AND WHAT IS NOT PERMITTED

**All three sections of `44-…` are carried over VERBATIM and remain binding.** They are not
restated because nothing in the new baseline touches them. In brief, and without softening:

- **§8 — THE TRAP.** **PICKING THE BEST-FITTING MODEL POST HOC IS TUNING.** It is what Kovář
  (4608 combinations) and Yang (nine multipliers) did. **A MODEL CHOSEN BECAUSE IT FITS IS NOT
  EVIDENCE. IT IS THE FIT.** If this ends with *"Stanitz is the best of the three"*, **it has
  produced NOTHING and will be reported as having produced nothing.** The honest test is
  **(i)** does the **MEASURED** slip show the machine-class **sign flip**, and **(ii)** does any
  model predict it **a priori from geometry**. **(i) is answered from the data, with no model
  swap, and it is answered FIRST.**
- **§11 — THE CONFOUND.** Machine class, Mach number, loading **and Aungier's PR ≤ 3.5 validity
  range** are **ALL confounded** across these three machines — every one of them separates
  {Eckardt} from {HECC, CC3}, and **the IN-RANGE machine is the one carrying the negative sign.**
  **Even a clean pass would NOT prove the mechanism is slip.** Breaking it needs a **fourth
  machine** (splitter-free AND high-PR, or splittered AND low-PR). **We do not hold one.**
- **§13 — NOT PERMITTED.** Nothing is adopted; `WiesnerSlip` stays the shipped default; no
  coefficient is touched; Stanitz is not carried to CC3; ψ is never evidence; CC3 can never buy a
  PASS.

---

## 14. SIGN-OFF

- [x] **§10 gate GREEN** — B1 confirmed & fixed, **B2 REFUTED**, **B3 REFUTED**, in writing (§1)
- [x] Baseline regenerated; ledger blob `f6ab39cd…`; **spread 18.25 pp** (§2a)
- [x] **X = 9.13 pp — RE-DERIVED BY `44-…`'s OWN RULE (half the spread), NOT RE-CHOSEN** (§7b)
- [x] **D1** Qiu-on-HECC demoted to WARN · **D2** the forbidden Stanitz/CC3 prediction REMOVED,
      and its consequence (**Stanitz cannot clear X at all**) stated · **D3** the anchor's ψ
      RECONCILED from the primary, and `45-…` §5.1 RETRACTED · **D4** the inversion PINNED to the
      CONTROL
- [x] F1–F4 and **§9a** (the withdrawal criterion for argument (b)) accepted as written

> **THIS DOCUMENT IS COMPLETE. THE PROBE MAY NOW RUN.**
> *If the answer is O3 or O4, argument (b) comes out of the paper. That was agreed in `44-…`,
> before the number existed, and it is agreed again here, before the number exists.*
