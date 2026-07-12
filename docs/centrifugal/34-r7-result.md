# E-R7 — result. Scored against `33-prereg-r7.md`, committed `b5d3a55` **before** the sweep was run.

> ## ⚠️ CONTROL-ERA DOCUMENT — **THE NUMBERS BELOW ARE PRE-E-R11.**
> This result was measured against the **pre-adoption frozen set** (commit `af7088c`, ledger blob
> `47a5a94f…`). **E-R11 adopted three primary-sourced corrections and every number here moved.**
> **The FINDINGS stand; the FIGURES do not.** Live values: `docs/paper/CURRENT-NUMBERS.md`
> (**generated + guarded**). Eckardt's Mach-gate point is now **−4.14 %** (was −6.99 %); its
> decisive point is **−2.02 %** (was −4.51 %) and is now on the **STALLED** branch (D_eq = 2.0364).
> **DO NOT QUOTE A NUMBER FROM THIS FILE INTO THE PAPER.**

**Reproduce:** `uv run python my_scripts/z_stalled_probe.py` (it prints the scorecard).
**Nothing was adopted.** `turbodesign/` is unchanged; the frozen set is untouched; the ledger blob is
unchanged; guards green (347 + 4 xfailed, 124 validation).

---

## 1. The scorecard

| # | pre-registered | measured | verdict |
|---|---|---|---|
| **P1** | *(NEGATIVE CONTROL)* At the decisive point, `Δh_mix` is **bit-identical** across the `Z` sweep. **"If it moves, THE PROBE IS BROKEN. STOP."** | **It moves: span 2184 J/kg, 2.23 pp of PR.** | ❌ **REFUTED — and the pre-registration's own STATED CONSEQUENCE is WRONG. The probe is SOUND. See §2.** |
| **P2** | `Z` **is** load-bearing on the stalled branch | spans **2776 / 4160 J/kg** | ✅ **CONFIRMED** |
| **P3** | ⭐ PR moves **< 0.5 pp** across the sweep ⇒ blade-count mechanism stays dead | **2.01 pp across DEFENSIBLE Z alone (15–30); 3.81 pp across the full sweep** | ❌ **REFUTED, 4× the bar. E-R2b's refutation is NARROWER THAN CLAIMED. See §3.** |
| **P4** | No sign flips; H_doctrine survives | **ALWAYS NEGATIVE**, every point, every `Z` | ✅ **CONFIRMED** |

---

## 2. 🛑 P1 FAILED — AND THE PRE-REGISTRATION'S OWN FALSIFIER WAS WRONG ABOUT WHY

`33-prereg-r7.md` P1 said, in terms: *if the decisive point moves, the probe is broken; STOP; nothing
else may be believed.* **It moved. The probe is not broken.**

**The probe PROVES its own soundness** — at each point's **real** blade count (Z = 20; Eckardt Rotor O
has 20 blades and **no splitters**, so its `Z` is unambiguous) it reproduces the **frozen model
exactly**:

| point | probe at Z = 20 | `CURRENT-NUMBERS.md` §1/§4 | |
|---|---|---|---|
| 14 000 rpm / 5.31 kg/s *(decisive)* | **−4.51 %** | −4.51 % | MATCH |
| 14 000 rpm / 4.53 kg/s *(stalled)* | **−4.09 %** | −4.09 % | MATCH |
| 18 000 rpm / 7.40 kg/s *(stalled)* | **−6.99 %** | −6.99 % | MATCH |

*(The control DID catch one real bug first — the probe initially scored `op.PR`, the impeller-exit
ratio, where Eckardt's measurand is `op.stage_PR`, the vaneless-exit Π_t,30. **That is the negative
control working exactly as designed, on the probe itself.** It was fixed, and P1 still failed.)*

### The real cause — and it is a finding, not a bug

**`D_eq` DEPENDS ON `Z`.**

```
D_eq = (W1xi + W2 + dW) / (2*W2)        dW = 2*pi*D2*Cu2 / (Z * L_tilde)
W_sep = W2               if D_eq <= 2    <- Z drops out ENTIRELY
      = W2 * D_eq / 2    if D_eq >  2    <- Z is LOAD-BEARING
```

**Raising `Z` lowers `dW`, lowers `D_eq`, and drives the point DEEPER into the unstalled branch** —
where `Z` drops out **by construction**.

> ## E-R2b SWEPT `Z` FROM 25 **UPWARD** TO 1 000 000.
> ## ITS SWEEP RAN IN THE ONLY DIRECTION THAT COULD NOT FIRE.

**E-R2b's LITERAL claim is TRUE, and this probe reproduces it exactly** — `Δh_mix` = **2769.342 J/kg,
flat, from Z = 25 to Z = 1e6**. **Its INFERENCE — that `Z` is *structurally* inert — is FALSE.**
Eckardt's decisive point sits **0.07 % BELOW** the `D_eq = 2` threshold. A modest `Z` **reduction**
tips it over, and the term comes alive:

| Z | Δh_mix [J/kg] | PR | error |
|---|---|---|---|
| 5 | 992.1 | 2.1591 | −2.70 % |
| 10 | 585.2 | 2.1684 | −2.28 % |
| 15 | 1860.3 | 2.1394 | −3.59 % |
| **20** ⬅ **the real machine** | **2769.3** | **2.1190** | **−4.51 %** |
| 25 … 10⁶ | 2769.3 *(flat)* | 2.1190 | −4.51 % |

> ### 🛑 A SWEEP THAT ONLY GOES ONE WAY IS A TEST THAT CANNOT FIRE.
>
> This is the project's signature defect class — *"a term that cannot fire cannot be caught being
> wrong"* — **recurring at the level of the EXPERIMENT rather than the code.** The probe was not
> wrong; **the probe was pointed in the one direction where the answer was guaranteed.**
>
> And note **what made it invisible**: the sweep's *upper* end (Z = 10⁶) is absurd, which *looks*
> like extreme thoroughness. **The extremity was in the safe direction.**

---

## 3. P3 REFUTED — the blade-count mechanism is DORMANT, not DEAD

**Across DEFENSIBLE blade counts alone (Z = 15–30), `Z` moves the PR error by up to 2.01 pp on a
stalled point — 4× the pre-registered bar.** Across the full structural sweep, 3.81 pp.

| point | Δ PR-error, defensible Z (15–30) | Δ PR-error, full sweep |
|---|---|---|
| 14 000 / 4.53 *(stalled)* | 1.62 pp | 2.82 pp |
| **18 000 / 7.40** *(stalled, F3's point)* | **2.01 pp** | **3.81 pp** |

**F5's *"the blade-count story is dead"* is TOO STRONG.** The mechanism is **DORMANT**, and it is
dormant **only because all three DECISIVE points happen to sit on the unstalled branch at their real
blade counts** (`CURRENT-NUMBERS.md` §5: 1.9986 / 1.7869 / 1.8737). That is a **property of the three
operating points chosen**, not a structural property of the loss.

**`24-the-map.md` §2a's *"Z is inert on all three"* must say so.**

### And F6's retraction was right for the wrong reason

The Phase-B retraction correctly established that the `D_eq = 2` branch is **C0-continuous** (`W_sep =
W2·D_eq/2` equals `W2` *exactly* at `D_eq = 2`) and therefore **not a discontinuity** — and concluded
it was *"worth 0.01 pp."* **The continuity is real. The 0.01 pp is not.** `W_sep` is continuous in
`D_eq`, but `D_eq` **moves fast in `Z`**, and the *derivative* is large: a 25 % cut in `Z` (20 → 15)
moves the decisive point by **0.92 pp**. **C0-continuous is not the same as insensitive.**

---

## 4. What this does — and does NOT do — to F3's same-Mach argument

**THE MACH GATE STANDS.** Eckardt Rotor O has **20 blades and no splitters**, so its `Z` is a **count,
not a convention**. F3's −6.99 % at 18 000 rpm is the number the real machine gives, and the
opposite-sign result at matched `M_w1s` is unaffected.

> ### ⚠️ BUT IT NOW STANDS ON A TERM THAT IS `Z`-SENSITIVE WHERE IT WAS BELIEVED `Z`-INERT.
>
> It is safe **only because this particular machine's blade count is not in doubt.** On a **SPLITTERED**
> machine — **HECC and CC3, where `Z_eff` is a *convention* (25.4048 vs 30, a live dispute in R6/R9
> and slice S2) and not a count** — a **stalled** operating point would carry a **~2 pp `Z`-convention
> uncertainty that nobody has been budgeting.**
>
> Today, no decisive point is stalled, so **no current result is affected.** **But the uncertainty
> budget in `01-uncertainty.md` has no line for this, and it should.** *(New debt.)*

---

## 5. What is NOT claimed

- **NOTHING IS ADOPTED. NOTHING IS TUNED.** `Z = 20` is Eckardt's real blade count and stays. The
  sweep is a **structural sensitivity probe**, not a menu of options. **Z = 5 and Z = 10 are not
  defensible readings and are never presented as such** — they are there to expose the term's shape.
- **E-R2b's CONCLUSION survives; only its stated SCOPE and REASON do not.** `Z` still cannot explain
  the cross-machine PR map **at the decisive points**, because all three are unstalled there. **The
  blade-count mechanism is not resurrected as an explanation of H_doctrine** — F5's verdict holds at
  the points that matter.
- **This does not touch HECC or CC3's decisive numbers at all.** Both are unstalled; both are
  unchanged; the guards are green.
- ⚠️ **At Z = 1 the impeller exit genuinely CHOKES** on all three points (the mixing loss explodes).
  Reported, excluded from the spans, **never silenced.**
- **The shipped mixing term's response to stall is BACKWARDS, and E-R5 already explains why.** Note
  that `Δh_mix` *falls* (2769 → 1860 → 585) as `Z` drops and the machine stalls *harder* — physically
  perverse. It happens because `W_out = hypot(Cm2·(1−B), U1)` uses the **INLET** blade speed — **the
  Kovář typo E-R5 identified** — making `W_out > W_sep`, so pushing `W_sep` up moves it *closer* to
  `W_out`. **This is a second, independent symptom of the same published typo**, and it is recorded
  here, not re-litigated.
