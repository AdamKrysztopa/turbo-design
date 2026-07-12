# E-R11 RESULT — THE ADOPTION PROBE. **f_c IS REAL, AND IT DOES NOT SAVE THE MODEL.**

**Pre-registered:** `41-prereg-adoption.md`, committed **`a8c2afb`, before any of these numbers existed.**
**Probe:** `my_scripts/fc_adoption_probe.py`. **Nothing adopted. `losses.py` untouched. Frozen set = CONTROL.**

---

## 1. THE TABLE — signed stage-PR error, one frozen coefficient set

| variant | Eckardt Rotor O | NASA HECC | NASA CC3 |
|---|---|---|---|
| **FROZEN (control)** | **−4.51 %** | **+5.30 %** | **+19.24 %** |
| C1 mixing station | −1.68 % | +7.21 % | +20.86 % |
| C2 leakage ×U₂ | −4.51 % | +5.31 % | +19.25 % |
| **C3 f_c** | **−5.14 %** | **+3.17 %** | **+16.24 %** |
| C1+C2 | −1.68 % | +7.23 % | +20.86 % |
| **C1+C2+C3** | **−2.02 %** | **+5.50 %** | **+19.09 %** |

> # 🛑 SIGNS INTACT IN ALL SIX VARIANTS. **H_doctrine SURVIVES EVERYTHING.**
> Eckardt NEGATIVE, HECC and CC3 POSITIVE, in every row. **There is still no bias to calibrate out.**

---

## 2. SCORECARD — every prediction, as locked

| # | prediction | verdict |
|---|---|---|
| **A1** | H_doctrine survives C1 | ✅ **CONFIRMED** — signs intact |
| **A2** | the HECC gap **WIDENS** (+5.30 → ≈+7.21 %) | ✅ **CONFIRMED** — **+7.21 %.** The **9th** time honest sourcing moved the model **AWAY** from the measurement |
| **A3** | the mixing term does **NOT** go to zero | ❌ **REFUTED — SEE §7. I SCORED THIS WRONG THE FIRST TIME.** Measured: **HECC 0.54, Eckardt 2.15, CC3 0.00 J/kg.** The gate was *"< 1 J/kg on any machine"*. **Two machines are under it. The term IS annihilated.** |
| **B1** | C2 is parasitic ⇒ **\|ΔPR\| < 1 pp** | ✅ **CONFIRMED — worst = 0.020 pp.** **RULE 6 HOLDS: the parasitic term moved pressure by essentially nothing.** No leak in the solver |
| **B2** | η falls, ψ rises | ✅ **CONFIRMED** — η: 0.9199→0.9141, 0.9040→0.8997, 0.8729→0.8701 |
| **B3** | no sign flips | ✅ **CONFIRMED** |
| **C3a** | `f_c > 1`, **and f_c(HECC) > f_c(CC3) > f_c(Eckardt)** | ✅ **CONFIRMED — see §9. I FIRST SCORED THIS "PARTIALLY REFUTED" OFF THE WRONG OPERATING POINT.** At the **decisive** points: **1.1198 (Eckardt) < 1.2859 (CC3) < 1.2883 (HECC)** — `f_c > 1` everywhere and **the predicted ordering holds exactly** |
| **C3b** | PR **falls** on all three | ✅ **CONFIRMED** — from both baselines |
| **C3c** | ⭐ **ECKARDT GETS WORSE** | ✅ **CONFIRMED** — **−4.51 → −5.14 %** (f_c alone); **−1.68 → −2.02 %** (on C1+C2). **f_c CANNOT EXPLAIN ALL THREE MACHINES** |
| **C3d** | H_doctrine survives f_c | ✅ **CONFIRMED** — signs intact |
| **C3e** | ⭐ **f_c does NOT close the HECC gap** | ✅ **CONFIRMED** — HECC lands **+3.17 %** (f_c alone) = **20× its ±0.16 % band**; **+5.50 %** on C1+C2+C3 = **34×**. **THE GAP STAYS OPEN** |
| **C3f** | no per-machine coefficient | ✅ **CONFIRMED** — `f_c` is computed from state; nothing was fitted |

---

## 3. ⭐ WHAT f_c ACTUALLY DID — **THE SIXTH MECHANISM IS REFUTED AS A UNIFYING EXPLANATION**

`f_c` is **not** a Galvas-style pattern match. It is **real, published by the author of the
correlations we use, absent from our code, and it moves the model in the direction and with the
scaling he says it should**: `f_c` = **1.1198 (Eckardt) / 1.2883 (HECC) / 1.2859 (CC3)** at the
decisive points — above 1 everywhere, **markedly lowest on the low-Mach, in-range machine** — and it
takes **2.13 pp** off HECC's error and **3.00 pp** off CC3's.

**AND IT STILL DOES NOT SAVE THE MODEL.**

- **It closes 2.13 of HECC's 5.30 pp.** HECC remains at **+3.17 %** — **20× its instrument band.**
- **It makes Eckardt WORSE** (−4.51 → −5.14 %), exactly as pre-registered. **A correction that
  improves two machines and degrades the third is not a unifying mechanism — it is a missing term.**
- **The opposite-sign split is UNTOUCHED.** If anything `f_c` **widens** it.

> ### THE HONEST FINDING, AND IT IS STRONGER THAN A RESCUE WOULD HAVE BEEN:
> **A genuine, primary-sourced, physically-motivated compressibility correction — the one Aungier
> wrote *specifically* to stop accuracy degrading with pressure ratio — recovers less than half of
> HECC's error and cannot touch the sign split at all.**
>
> **THE PRESSURE MECHANISM REMAINS UNIDENTIFIED. Mechanism SIX is refuted. The falsification stands,
> and it now stands against a model that has been given every correction its own sources publish.**

---

## 4. 🛑 THE PROBE BUG — **AND THE PRE-REGISTRATION IS THE ONLY REASON WE CAUGHT IT**

**The first run of this probe reported `f_c` RAISING PR on all three machines** (Eckardt **+1.26**,
HECC **+13.30**, CC3 **+27.53**) and **η RISING** — i.e. a **sign flip**, which by prediction C3d
would have read *"**H_doctrine is DEAD, and that is the headline.**"*

**It was a bug in the probe.** `LossSet.evaluate` keys its result dict by
**`type(model).__name__`** (`losses.py:345`). The first `FcScaled` wrapper gave **every internal loss
the same class name**, so the dict **collapsed eight internal losses into one** and `internal_total`
silently became the last loss alone. **A loss-free-er impeller. Converged. No error. No warning.**
*(The same failure family as upstream defect D — and it bit us in our own probe.)*

**It was caught by exactly one thing: prediction C3b — *"PR falls on all three; if PR RISES anywhere,
we have mis-implemented it"* — locked BEFORE the run.** The test suite could not see it: the probe is
not the library. Without that pre-registered gate, **"the missing compressibility correction raises
pressure ratio" would have been reported as a physics result, and it would have been believed,
because it came with a mechanism and a primary source.**

> ### **A PRE-REGISTRATION IS NOT ONLY A GUARD AGAINST MOTIVATED REASONING. IT IS A UNIT TEST FOR THE EXPERIMENT ITSELF — AND IT IS THE ONLY ONE THAT FIRES WHEN THE BUG IS IN THE PROBE AND NOT IN THE LIBRARY.**
> *The fix (`_fc_wrap`) now carries a hard `assert` on the distinct-name count — scored against a
> COUNT, never a magnitude.*

**This is the 6th mechanism, and the 3rd time a document written to catch an error caught a
different one.**

---

## 5. ⭐⭐ AND THE LEAKAGE PRIMARY WAS **ON OUR SHELF THE WHOLE TIME**

E2 mined **Oh, Yoon & Chung (1997)** — *the paper `OhLossSet` is named after*, held in
`research/papers/` since the beginning. **Its Table 6 prints the leakage loss:**

> **Δh_lk = ṁ_cl · U_cl · U₂ / (2 ṁ)**   — attributed by Oh to Aungier (5)

**That is EXACTLY the `× U₂` derived independently from Aungier (1995) Eq. (10).** **Two primaries,
independently, agree.** C2 is settled beyond argument.

**And `losses.py:1481` said this, for months:**

> *"Source status: **UNVERIFIED / NOT FOUND**. **Aungier (2000)'s own leakage section must be
> obtained before this formula is repaired.**"*

**IT DID NOT NEED TO BE OBTAINED. The correct formula was printed in Table 6 of the paper the loss
set is NAMED AFTER — a PDF we already held, and had already cited for eight other terms.**

> # 🛑 **"WE LEFT A TERM KNOWINGLY BROKEN FOR WANT OF A PRIMARY WE ALREADY HELD."**
> **We went looking for the source of an Aungier term in an Aungier paper, and never checked the
> Oh paper that transcribes it — while using that same Oh paper as the authority for eight other
> losses in the same file.** *A shelf is not a search. Holding a source is not reading it.*
>
> **This is the same failure as E-R9's "a column nobody reads is a measurement nobody uses" — and it
> is the SECOND instance. It belongs in the methodology section as a pair, not as an anecdote.**

---

## 6. WHAT IS RECOMMENDED FOR ADOPTION

| # | change | recommendation | why |
|---|---|---|---|
| **C1** | mixing station → exit tangential | ✅ **ADOPT** | **Two primaries.** Aungier Eq. (26) prints a bare `W_u` in an all-station-2 equation; Kovář's `1ξ` is an addition. It makes the model **worse** (+5.30 → +7.21 %) — **which is precisely why adopting it is honest and not fitting.** |
| **C2** | leakage `× U₂` | ✅ **ADOPT** | **Two independent primaries agree** (Aungier Eq. 10; Oh Table 6). Dimensionally correct. Rule-6 clean (ΔPR = 0.020 pp). **Closes debt D6.** |
| **C3** | `f_c` | ⛔ **DO NOT ADOPT — this round** | It is **real and probably right**, but Eq. (33)'s `Σ Δq` is **Aungier's OWN loss set**, and ours is a **hybrid no paper ever validated**. Adopting it would silently import an assumption into the CONTROL. **Report it as a quantified missing term, and as the strongest single result in the correlations review.** |

**Adoption of C1+C2 requires: PI sign-off (`41-prereg` §5), a NEW ledger blob, a full
`CURRENT-NUMBERS.md` regeneration, and an update of every prose doc citing a moved number.**

**If C1+C2 are adopted, the headline numbers become: Eckardt −1.68 %, HECC +7.23 %, CC3 +20.86 %.**
**The falsification does not merely survive — IT GETS STRONGER.**

---

## 7. 🛑 CORRECTION — **I SCORED A3 WRONG, AND THE TRUTH IS A BIGGER RESULT**

**This section was added AFTER §2 was first committed. §2's A3 row has been corrected in place and
this is the record of why.** *(The prereg is untouched — it is a historical document. This is a
result doc, and a result doc that quietly fixed itself would be worse than one that was wrong.)*

**I first scored A3 CONFIRMED on a PROXY** — *"η moves on all three, so the term must be firing."*
**That is not what A3 said.** A3 said: *"falsified if `Δh_mix ≈ 0` (< 1 J/kg) on any machine at its
real blockage."* **I did not measure `Δh_mix`. I inferred it.** Measured, at each machine's real
blockage, with C1 adopted:

| | before (station = U₁) | **after (station = exit)** |
|---|---|---|
| **Eckardt Rotor O** | 2769 J/kg | **2.15 J/kg** |
| **NASA HECC** | 1735 J/kg | **0.54 J/kg** |
| **NASA CC3** | 1198 J/kg | **0.00 J/kg** |

> # **A3 IS REFUTED. THE MIXING LOSS IS ANNIHILATED — BY A FACTOR OF ~1000.**
> **The `losses.py` docstring was RIGHT** to call the corrected form *"a TENTH term that cannot
> fire."* **`40-aungier-primary-result.md` §1c called that an overstatement. §1c WAS WRONG, and it
> is corrected there too.**

**Why blockage does not save it** (the algebra I should have done before writing §1c):
`W_sep = W₂ = hypot(Cm₂, W_u2)` and `W_out = hypot(Cm₂·(1−B₂), W_u2)`. In a backswept impeller
**W_u2 ≫ Cm₂**, so shrinking the *meridional* leg by a few per cent moves the *hypotenuse* by a
**second-order** amount — and that difference is then **squared**. Exit blockage cannot make this
term fire. **Only the `D_eq > 2` stall branch can.**

**⇒ Aungier's mixing loss, at the station his own equation implies, is STRUCTURALLY NEAR-ZERO for
any attached impeller. It is a stall term wearing a mixing term's name.** *(And note what this does
to E-R7: on a splittered machine, a **stalled** point is now the ONLY place this loss lives at all —
so the ~2 pp Z-convention uncertainty is not a footnote, it is the whole term.)*

### ⭐⭐ AND HERE IS WHAT FILLS THE HOLE — **THE PAPER'S SHARPEST SINGLE FACT**

With the mixing loss gone, HECC's internal budget is now:

| term | J/kg | share |
|---|---|---|
| **ImpellerBladeLoadingCoppage** | **3402** | **~67 %** |
| ImpellerSkinFrictionJansen | 898 | 18 % |
| ImpellerClearanceJansen | 875 | 17 % |
| ImpellerEntranceDiffusionAungier | 248 | 5 % |
| ImpellerIncidenceConrad | 61 | 1 % |
| **ImpellerMixingAungier** | **0.5** | **0.01 %** |
| ImpellerChokeAungier | 0.0 | 0 % |

*(shares are of the pre-f_c internal sum; `test_no_single_loss_dominates` fires at 69 % on its own
state and is the tripwire that surfaced this.)*

> # 🛑 **AFTER CORRECTING THE MIXING STATION AGAINST TWO PRIMARIES, THE MODEL'S LARGEST INTERNAL LOSS — TWO-THIRDS OF THE ENTIRE INTERNAL BUDGET — IS COPPAGE'S `0.05` BLADE-LOADING COEFFICIENT.**
> ### **AND COPPAGE DISOWNS THE EXPRESSION IT COMES FROM — WADC TR 55-257, p.11, VERBATIM:**
> *"In the cases of the **diffusion and blade loading loss**, and the recirculation loss, **experimental
> results were too meager to be of much assistance. The expressions for these losses can only be
> regarded as hypotheses.**"*
>
> ⚠️ **SCOPE — DO NOT OVERQUOTE HIM.** He disowns **the EXPRESSIONS for TWO losses**, *not* "his
> coefficients" as a class, and in the next paragraph he **defends disk friction and skin friction as
> *"already well-established."*** **Blade loading IS one of the two he names — THE CLAIM STANDS.**
>
> **The coefficient (Eq. 2.34, p.16: `Δq_DBL = 0.050·Δ²`) is introduced with *"based on AiResearch
> experience"* — NO data, NO figure, NO range, NO uncertainty.**
>
> **The single most load-bearing number in the internal budget rests on an expression its own author
> called a hypothesis, fitted to data he called "too meager to be of much assistance."**
>
> **The single most load-bearing number in the internal loss budget is one its own author declined
> to call a result.** *This is no longer a remark in the correlations review. It IS the correlations
> review.*

**Nothing here is tuned. The finding is reported exactly as it fell out.**

---

## 8. TWO MORE CORRECTIONS — **`f_c` IS NOT WHAT §3 SAID IT WAS**

Both surfaced while re-baselining the suite against the adopted set. Both are corrections to
statements made **earlier in this very document**, and both are recorded rather than quietly fixed.

### 8a. 🛑 **`f_c` IS NOT A POST-HOC MULTIPLIER. IT FEEDS BACK THROUGH CONTINUITY.**

§3 and the `41-prereg` describe `f_c` as *"a multiplier on the internal sum"*. **That is how it is
APPLIED. It is NOT how it BEHAVES.** Skin friction, measured three ways:

| | raw `Δh_sf` (HECC) |
|---|---|
| pre-E-R11 (control) | 913.6 J/kg |
| C1+C2 (f_c **off**) | **897.9 J/kg** |
| C1+C2+C3 (f_c **on**), raw | **912.1 J/kg** |
| C1+C2+C3, as reported (×f_c) | 1175.0 J/kg |

**The RAW skin friction moved TWICE, IN OPPOSITE DIRECTIONS.** More internal loss ⇒ lower ρ₂ ⇒ the
continuity solve must find a **higher Cm₂** ⇒ **W̄ changes** ⇒ the correlation returns a different
number *before* `f_c` is applied to it.

> ### **ANYONE REASONING ABOUT `f_c` AS "JUST A ×1.29 ON THE LOSS SUM" IS WRONG FOR EVERY QUANTITY DOWNSTREAM OF ρ₂.**
> *(By contrast, the entrance-diffusion loss **IS** a pure f_c scaling to 4 s.f. — its closure reads
> only LE/throat quantities fixed **before** the exit trial loop. That is a clean, independent
> confirmation that **C1 and C2 are correctly localized to the impeller exit** and leak nowhere.)*

### 8b. **`f_c` IS NOT ONE NUMBER PER MACHINE — IT VARIES WITH OPERATING POINT**

On HECC it falls **monotonically with flow**:

| % design flow | 100 % | 90 % | 80 % | 70 % |
|---|---|---|---|---|
| **f_c** | **1.2883** | 1.2753 | 1.2648 | 1.2562 |

**The 1.1198 / 1.2883 / 1.2859 quoted in §2 and §3 are DESIGN-POINT VALUES ONLY.**
They must be labelled as such everywhere they appear. *(This matters: the error GROWS WITH FLOW, and
`f_c` moves in the same direction — so any claim that f_c explains the flow-dependence must be tested
against the speedline, not asserted from one point. **It has not been. Do not assert it.**)*

### 8c. Choke onset — measured, and **NOT** to be over-read

| | choke onset | × design |
|---|---|---|
| f_c **off** | 5.8644 kg/s | 1.1903 |
| f_c **on** (shipped) | **5.7899 kg/s** | 1.1752 |
| shift | **−0.0746 kg/s** | **−1.27 %** |

Same mechanism: more internal loss ⇒ lower ρ₂ ⇒ higher Cm₂ ⇒ the row goes sonic sooner.

> ⚠️ **It moves choke TOWARD the measurement — and that is a trap.** The model already chokes **~10 %
> high** against NASA's 5.24 kg/s. **A 1.3 % move from a loss correction does not close a 10 %
> structural gap, and it MUST NOT be reported as though it does.** Choke flow is set by throat area,
> `P₀₂/√T₀₂` and γ. **E-R6's finding stands: the model chokes on the wrong component.**

---

## 9. 🛑 CORRECTION #2 — **THE f_c VALUES WERE READ OFF THE WRONG OPERATING POINT**

**Found while building E3's audit script (`my_scripts/correlation_audit.py`), which computes the same
quantities independently and DISAGREED.**

`fc_adoption_probe.py` printed `f_c` from `_CAPTURED[-1]` — **the last `delta_h` call of the solve.**
For **HECC** that is correct: it is a single-point solve. **But Eckardt and CC3 solve their ENTIRE
MAP**, so `_CAPTURED[-1]` is the **last point on the speedline** (Eckardt's 18 000 rpm / 7.40 kg/s
point), **not the decisive point.**

| | **as first reported** | **CORRECT (decisive point)** |
|---|---|---|
| Eckardt Rotor O | ~~1.2075~~ | **1.1198** |
| NASA HECC | 1.2883 | **1.2883** ✅ (single solve — was always right) |
| NASA CC3 | ~~1.3059~~ | **1.2859** |

> ### ⭐ AND THE CORRECTION **REVERSES A VERDICT — IN THE PREREGISTRATION'S FAVOUR.**
> **C3a predicted `f_c(HECC) > f_c(CC3) > f_c(Eckardt)`.** I scored it **"PARTIALLY REFUTED"** because
> the (wrong) numbers gave CC3 > HECC. **The decisive-point values are 1.2883 > 1.2859 > 1.1198 —
> THE PREDICTED ORDERING, EXACTLY. C3a IS CONFIRMED.**
>
> **I refuted a correct prediction using a number from the wrong operating point, and then wrote a
> paragraph explaining why the prediction's *rationale* had been wrong. The rationale was fine. The
> measurement was not.**

**⚠️ NOTHING ELSE MOVES.** The PR errors, η, ψ and the adoption itself were **never** read from the
spy — they come from `op.stage_PR` at the correctly-selected decisive point. **`CURRENT-NUMBERS.md`,
the ledger's headline table, and the adopted set are all UNAFFECTED.** Only the *displayed* `f_c`
values were wrong. Both scripts now select **the LAST capture AT THE DECISIVE `mdot`** and carry a
hard `assert`.

**And note the corrected numbers make the physical story STRONGER, not weaker:** `f_c` on Eckardt is
**1.12**, well clear of HECC's and CC3's **~1.29**. **The one machine inside Aungier's published range
is also the one needing the smallest compressibility correction** — which is precisely what a
correction that scales with Mach and pressure ratio *should* do.

> **THE PATTERN, FOR THE METHODOLOGY SECTION:** *a spy on a solver that solves more than one point
> returns the LAST point, not YOUR point.* **HECC, the single-solve machine, agreed — which is exactly
> why the error survived.** *The one machine that could not expose the bug was the one we checked.*
