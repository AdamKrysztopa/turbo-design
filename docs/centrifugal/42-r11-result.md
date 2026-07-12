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
| **A3** | the mixing term does **NOT** go to zero | ✅ **CONFIRMED** — it fires through exit blockage; η moves on all three. **The docstring's *"TENTH term that cannot fire"* was an overstatement** |
| **B1** | C2 is parasitic ⇒ **\|ΔPR\| < 1 pp** | ✅ **CONFIRMED — worst = 0.020 pp.** **RULE 6 HOLDS: the parasitic term moved pressure by essentially nothing.** No leak in the solver |
| **B2** | η falls, ψ rises | ✅ **CONFIRMED** — η: 0.9199→0.9141, 0.9040→0.8997, 0.8729→0.8701 |
| **B3** | no sign flips | ✅ **CONFIRMED** |
| **C3a** | `f_c > 1`, **and f_c(HECC) > f_c(CC3) > f_c(Eckardt)** | ⚠️ **PARTIALLY REFUTED.** `f_c > 1` on all three ✅ (1.2075 / 1.2883 / **1.3059**) and Eckardt is lowest ✅ — **but CC3 > HECC, not HECC > CC3.** `f_c` keys on **relative inlet Mach and W₁**, not on stage PR. **Our ordering rationale was wrong; the term is not.** Reported, not tidied away |
| **C3b** | PR **falls** on all three | ✅ **CONFIRMED** — from both baselines |
| **C3c** | ⭐ **ECKARDT GETS WORSE** | ✅ **CONFIRMED** — **−4.51 → −5.14 %** (f_c alone); **−1.68 → −2.02 %** (on C1+C2). **f_c CANNOT EXPLAIN ALL THREE MACHINES** |
| **C3d** | H_doctrine survives f_c | ✅ **CONFIRMED** — signs intact |
| **C3e** | ⭐ **f_c does NOT close the HECC gap** | ✅ **CONFIRMED** — HECC lands **+3.17 %** (f_c alone) = **20× its ±0.16 % band**; **+5.50 %** on C1+C2+C3 = **34×**. **THE GAP STAYS OPEN** |
| **C3f** | no per-machine coefficient | ✅ **CONFIRMED** — `f_c` is computed from state; nothing was fitted |

---

## 3. ⭐ WHAT f_c ACTUALLY DID — **THE SIXTH MECHANISM IS REFUTED AS A UNIFYING EXPLANATION**

`f_c` is **not** a Galvas-style pattern match. It is **real, published by the author of the
correlations we use, absent from our code, and it moves the model in the direction and with the
scaling he says it should**: `f_c` = **1.2075 / 1.2883 / 1.3059**, above 1 everywhere, lowest on the
low-Mach machine, and it takes **2.13 pp** off HECC's error and **3.00 pp** off CC3's.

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
