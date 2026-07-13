# Pre-registration E-R11 — THE ADOPTION. **WRITTEN BEFORE ANY COUNTERFACTUAL IS RUN.**

> ## 🛑 COMMITTED BEFORE THE NUMBERS EXIST.
> Three code changes are proposed. **Change 3 (`f_c`) has NEVER been computed on any machine.** If
> you are reading this in a diff that also contains its results, **the experiment is void.**
>
> **This project has invented and refuted FIVE mechanisms. Two were killed by the very documents
> written to catch the first. `f_c` is the SIXTH. It gets the same treatment.**

**Predecessors, superseded not edited:** `28-prereg-aungier.md`, `29-prereg-aungier-secondary.md`.
**Primary now HELD and scored:** `40-aungier-primary-result.md` (E-R10).

---

## 0. WHY NOW — the stated reason the defects were left broken has EXPIRED

Two defects were knowingly shipped broken for **one** reason, recorded verbatim in `losses.py:1471`:

> *"DO NOT GUESS THE MISSING FACTOR."* … *"the primary (Aungier 2000 / 1995) is **STILL NOT HELD**."*

**The primary is now held.** We cannot publish a model we know carries a wrong subscript and a
dimensionally broken term **while holding the paper that resolves both.**

---

## 1. THE THREE CHANGES

| # | change | status before this prereg | rule-6 class |
|---|---|---|---|
| **C1** | **Mixing-loss station**: `W_u1ξ = U₁` → **exit relative tangential** `W_u2 = U₂ − Vt₂` | measured as a **probe** (E-R5, reading B). **Never adopted.** | **internal** |
| **C2** | **Leakage dimension**: `Δh_lk = ṁ_cl·U_cl/(2ṁ)` → **`ṁ_cl·U_cl·U₂/(2ṁ)`** | **BROKEN** (returns m/s). Debt **D6**. | **parasitic** |
| **C3** | ⭐ **`f_c`, the head-loss correction** (Aungier Eqs. 31–33) — **currently ABSENT** | **NEVER COMPUTED, ON ANY MACHINE** | multiplier on **Σ internal** |

**Primary authority for each:** C1 — Eq. (26) prints a bare `W_u` in an all-station-2 mixed-out state.
C2 — Eq. (10), open impellers: `I_L = ṁ_CL·U_CL/(2·ṁ·U₂)`, and `I ≡ Δh/U₂²`. C3 — Eqs. (31)–(33).

### The `f_c` caveat, stated BEFORE the result, so it cannot be spun after

Eq. (33)'s `Σ Δq` is *"the various loss coefficients **presented in this paper**."* **Our set is a
HYBRID** — Oh + Aungier + Jansen + Coppage + Conrad — **which no published paper ever validated as a
set.** Applying Aungier's `f_c` to a loss set Aungier never wrote is **an assumption, not a
sanction.** It is made **explicitly, and it is reported as an assumption in the paper.**

**C3 is a PROBE.** It lives in a probe script, **never** in `turbodesign/centrifugal/losses.py`,
unless and until the PI signs off.

---

## 2. PRE-REGISTERED PREDICTIONS — **LOCKED**

### C1 — the mixing station

| # | prediction | falsified if |
|---|---|---|
| **A1** | **H_doctrine survives.** Eckardt **NEGATIVE**, HECC and CC3 **POSITIVE**. E-R5 measured the probe at **−1.68 / +7.21 / +20.86 %**; adopting it into the frozen set should reproduce those signs. | **ANY sign flips** ⇒ **H_doctrine is DEAD, and THAT IS THE HEADLINE.** The paper is rewritten around it immediately. |
| **A2** | **The HECC gap WIDENS, not closes** (+5.30 → ≈ +7.21 %). **The 9th time honest sourcing moved the model AWAY from the measurement.** | HECC lands inside **±1.6 %** ⇒ the mixing station **IS** the pressure mechanism ⇒ **the paper's central claim CHANGES from a falsification to a MECHANISM. It must NOT be suppressed.** |
| **A3** | The term does **NOT** go to zero. `40-...md` §1c: it is **blockage-driven** (`A₂` < `π·d₂·b₂` whenever blades have thickness). `losses.py`'s *"TENTH term that cannot fire"* docstring is an **overstatement** — true only at zero blockage. | `Δh_mix ≈ 0` (< 1 J/kg) on any machine at its real blockage ⇒ the docstring was right and this prereg is wrong. Report it. |

### C2 — the leakage factor (**PARASITIC — rule 6**)

| # | prediction | falsified if |
|---|---|---|
| **B1** | **PR barely moves.** A parasitic term **adds work, not pressure** (rule 6). D2/G7 measured that deleting **90 % of parasitic work** moved PR by **−0.20 %**. Predict **\|ΔPR\| < 1 pp** on all three. | \|ΔPR\| **> 1 pp** on any machine ⇒ either the solver leaks parasitic work into the pressure path (**a BUG — find it**), or rule 6 is violated somewhere. **Either way it is a defect, not a result.** |
| **B2** | **η FALLS and ψ RISES**, materially, on all three. The term is currently **inert** (~1.9, in the wrong units); `×U₂` makes it real. | η/ψ do not move ⇒ the term is still inert ⇒ **an ELEVENTH "term that cannot fire"**, and the fix did not fix it. |
| **B3** | **No sign flips.** | any sign flips ⇒ as A1. |

### C3 — ⭐ `f_c` — **THE ONE THAT HAS NEVER BEEN RUN**

**Both factors of `f_c` exceed 1 and grow with PR and Mach** (`T′_T2 > T′_T1`;
`(P′_T1 − P₁) > ½ρ₁W₁²` in compressible flow). So `f_c > 1` ⇒ **more internal loss ⇒ LOWER PR**, by
an amount that **grows with PR.**

| # | prediction | falsified if |
|---|---|---|
| **C3a** | **`f_c > 1` on all three machines**, and **`f_c(HECC) > f_c(CC3) > f_c(Eckardt)`** — it must scale with PR/Mach or it is not doing what Aungier says it does. | `f_c ≤ 1` anywhere, or the ordering breaks ⇒ **we have mis-implemented it.** Stop and re-read the primary. |
| **C3b** | **PR FALLS on ALL THREE.** | PR rises anywhere ⇒ mis-implemented. |
| **C3c** | ⭐ **ECKARDT GETS WORSE.** It is **under**-predicted (−4.51 %); `f_c` can only push it **MORE negative.** **THIS IS THE POINT: `f_c` CANNOT EXPLAIN ALL THREE MACHINES. It is NOT a unifying mechanism, and it will NOT be presented as one.** | Eckardt improves ⇒ our sign reasoning is wrong ⇒ stop, re-derive. |
| **C3d** | **H_doctrine survives.** Eckardt stays negative (it can only go lower). **HECC and CC3 stay POSITIVE.** | **HECC or CC3 flips NEGATIVE** ⇒ **H_doctrine as stated is DEAD.** The opposite-sign claim collapses into "the model is uniformly low once corrected," and **THAT IS THE HEADLINE.** Rewrite the paper around it. |
| **C3e** | **`f_c` does NOT close the HECC gap.** HECC's residual stays **> ±1.6 %** (10× its ±0.16 % band). | **HECC lands inside ±1.6 %** ⇒ ⭐ **THE PRESSURE MECHANISM IS THE MISSING COMPRESSIBILITY CORRECTION.** The project's central open question is **ANSWERED**; the paper becomes a **mechanism** paper, not a falsification paper. **THIS IS THE BIGGER RESULT AND IT MUST NOT BE SUPPRESSED BECAUSE THE FALSIFICATION IS THE STORY ALREADY DRAFTED.** |
| **C3f** | **No per-machine coefficient is needed.** `f_c` is computed from state, not fitted. | if it needs per-machine tuning ⇒ **the doctrine is falsified more deeply**, and *that* is the result. |

### The asymmetry, stated in advance so it cannot be exploited afterwards

- **If C3e is CONFIRMED** (gap stays open): the falsification stands; `f_c` becomes a **reported
  missing term** and a **quantified** part of the out-of-range register.
- **If C3e is REFUTED** (gap closes): **the paper's central claim CHANGES.** The headline becomes
  *"a compressibility correction, published by the author of the correlations and omitted by every
  code that uses them, accounts for the high-PR failure."* **That is the better paper. It gets
  written.**

**BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE.**

---

## 3. WHAT IS **NOT** PERMITTED, WHATEVER THE RESULT

1. **NOTHING IS ADOPTED INTO THE FROZEN SET BY THIS DOCUMENT.** C1 and C2 are proposed for adoption
   **and require the PI's sign-off, a NEW LEDGER BLOB, and a full `CURRENT-NUMBERS.md`
   regeneration.** **C3 is a PROBE ONLY** and is **not** proposed for adoption in this round.
2. **DO NOT pick the variant that makes a machine pass.** `f_c` moves HECC and CC3 *toward*
   measurement. **That is exactly what makes it dangerous**, and it is why this file exists.
3. **REPORT BOTH SETS.** The **frozen set remains the CONTROL.** Every result is reported
   frozen-vs-corrected, side by side.
4. **A coefficient — or a station, or a correction factor — changed to rescue a case has hidden
   something, not fixed it.**
5. **`f_c` applied to a hybrid loss set is an ASSUMPTION** (§1). It is labelled as one **every time
   it is cited**, in the paper and in the code.

---

## 4. THE GATE

**If any sign flips, H_doctrine is dead and the paper is rewritten around that.**
**If HECC lands inside ±1.6 %, the falsification becomes a mechanism and the paper is rewritten
around that.**

**Both are better outcomes than the one we expect. Neither will be softened.**

---

## 5. PI SIGN-OFF

- [ ] **C1** — mixing station → adopt into frozen set
- [ ] **C2** — leakage `×U₂` → adopt into frozen set
- [ ] **C3** — `f_c` → **probe only**, no adoption this round

*Adoption requires: this pre-registration committed (done), the PI's tick above, a new ledger blob,
and a full `CURRENT-NUMBERS.md` regeneration.*
