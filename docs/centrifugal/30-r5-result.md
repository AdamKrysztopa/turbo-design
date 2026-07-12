# E-R5 — result. Scored against `29-prereg-aungier-secondary.md`, committed `94d2b5b` **before** reading D was run.

**Reproduce:** `uv run python my_scripts/figures/fig05_mixing_lead.py` (it prints the scorecard).
**Nothing was adopted.** Readings B and D are probes in the figure's own script, never in `turbodesign/`.

---

## 1. The scorecard

| # | pre-registered | measured | verdict |
|---|---|---|---|
| **P1** | Reading D is **NOT** identically zero on any machine | **0.00 J/kg on CC3**; 2.79 / 1.02 elsewhere — against **2769 / 1735 / 1198** as shipped | ❌ **REFUTED — and the refutation IS the result. See §3.** |
| **P2** | ⭐ **H_doctrine SURVIVES** — Eckardt NEGATIVE, HECC & CC3 POSITIVE | **−1.68 / +7.21 / +20.86 %** | ✅ **CONFIRMED** |
| **P3** | Reading D does **NOT** close the HECC gap (> 10× the ±0.16 % band) | **+7.21 % = 45× the band** | ✅ **CONFIRMED — and it WIDENS. See §4.** |
| **P4** | No per-machine coefficient needed | one probe, all three machines | ✅ **CONFIRMED** by construction |
| **P5** | D moves Eckardt **less** than B does | **B +2.830 pp, D +2.830 pp — indistinguishable** | ⚠️ **VACUOUS — the prediction's RATIONALE was wrong. See §5.** |

---

## 2. 🛑 OUR CODE IS BYTE-FAITHFUL TO A PUBLISHED **TYPO**

Four independent SECONDARY restatements of Aungier's mixing loss were found. **On the station of the
tangential velocity they are UNANIMOUS, and Kovář et al. is the sole outlier:**

| source | HELD? | cites | tangential station |
|---|---|---|---|
| **Güllü, E. (2015)**, MSc, METU | online | **the BOOK**, Aungier (2000) | **2** |
| **Sanz Solaesa, S. (2016)**, MSc, KTH | online | Aungier (1995) | **2** |
| **Gong, X. & Chen, R. (2014)**, *Mech. Eng. Research* 4(2):45 | ✅ HELD | Aungier (1995) | **2** |
| **Harrison, H.M. III (2020)**, PhD, Purdue, Table 2.10 p.57 | ✅ HELD | Aungier (1995) | **2** |
| **Kovář, P. et al. (2021)**, *Energies* 14(24):8545 — **what we transcribed** | ✅ HELD | Aungier (1995) | **1** ⬅ **ALONE** |

> ### AND HARRISON PRINTS KOVÁŘ'S EQUATION TERM FOR TERM WITH **ONE SUBSCRIPT** DIFFERENT.
> Same `Δh = ½(W_sep − W_out)²`. Same two-branch `W_sep`. Same `D_eq`. Same
> `ΔW = 2π·d₂·U₂·ψ_b/(Z_eff·L_c)`. Same `Z_eff`. **The only difference is `W_θ2` where Kovář prints
> `W_u1ξ`.**

**`losses.py`'s docstring calls our transcription *"verified"*. It was — AGAINST THE TYPO.**

> # BEING BYTE-FAITHFUL TO A PUBLISHED SOURCE IS NOT THE SAME AS BEING RIGHT.

This is the cleanest instance the project has produced of a defect class it has been circling for
months. The transcription was checked, character by character, against the source of record — and the
source of record is wrong. **No amount of transcription discipline catches this. Only a second source does.**

---

## 3. ⭐ P1 REFUTED — AND IT IS THE BIGGEST FINDING IN THIS EXPERIMENT

**Correct the station, and the mixing loss ANNIHILATES ITSELF.**

At zero exit blockage on an **attached** impeller (`D_eq ≤ 2`):

```
W_sep = W2 = hypot(Cm2, W_u2)                     [definition of the relative velocity]
  ⇒  Cm_wake = sqrt(W_sep² − W_u2²) = Cm2
  ⇒  Cm_mix  = Cm2·A2/(π·D2·b2) = Cm2             [at blockage = 0]
  ⇒  Δh_mix  = ½·(Cm2 − Cm2)²  =  0               IDENTICALLY
```

The same collapse holds for reading B (`W_out = hypot(Cm_mix, W_u2) = W2 = W_sep`).

| Δh_mix [J/kg] | Eckardt O | HECC | CC3 |
|---|---|---|---|
| **A** — as shipped (the typo) | **2769.3** | **1735.1** | **1197.7** |
| **B** — exit frame | 2.5 | 0.4 | **0.0** |
| **D** — meridional (the book form) | 2.8 | 1.0 | **0.00** |

**Both corrected readings destroy the term.** It survives at all only through **exit metal blockage**
(HECC's 0.0158) or the **`D_eq > 2` stall branch** (which Eckardt's converged solution slides onto once
the loss is removed — *exactly* the on-switch `28-prereg` §2 predicted).

> ## A TENTH "TERM THAT CANNOT FIRE" — AND THIS ONE IS IN THE **CANON**, NOT IN OUR CODE.
>
> Corrected to its own sources' station, **Aungier's impeller mixing loss is identically zero for an
> attached, unblocked impeller.** It is a *blockage-and-separation* loss wearing the name of a mixing
> loss. Arguably that is coherent physics — a perfectly attached, unblocked impeller has no jet/wake
> non-uniformity to mix out — but it means that **on every machine in this matrix that publishes no exit
> blockage, the term is structurally inert**, and the only thing that made it fire in our model was
> **the typo**.
>
> The typo is **load-bearing**: it is Eckardt's **largest internal loss** (2769 J/kg, **51 %** of its
> internal budget), and Eckardt is the machine carrying the negative sign.

**The pre-registration named this outcome in advance** (§3, P1's falsification clause): *"D is ≡ 0 on
any machine ⇒ a TENTH 'term that cannot fire', and every reading of this loss is degenerate — which
would itself be the result."* **It is the result.**

### ⚠️ And the test written to catch this could not fire either

P1 was first scored with `dh == 0.0`. **It printed CONFIRMED.** The term is *analytically* zero but
evaluates to **~1e-28 J/kg**, because `sqrt(W_sep² − W_u2²)` loses its last bits to catastrophic
cancellation. An `== 0.0` test **cannot** detect this.

**A test that cannot fire catches nothing — including a test written to catch exactly this.**
Re-scored against a physical tolerance (1 J/kg, against internal budgets of 5000–7000 J/kg).

---

## 4. P3 CONFIRMED — the gap does not close. **It widens.**

| PR error | Eckardt O | HECC | CC3 |
|---|---|---|---|
| **A** — as shipped | −4.51 % | **+5.30 %** | +19.24 % |
| **B** — exit frame | −1.68 % | **+7.21 %** | +20.86 % |
| **D** — the book form | −1.68 % | **+7.21 %** | +20.86 % |

**HECC moves +1.92 pp FURTHER FROM NASA** (+5.30 % → +7.21 %, **45× the instrument band**).

> ## ⚠️ THE **EIGHTH** TIME HONEST SOURCING HAS MOVED THE MODEL *AWAY* FROM THE MEASUREMENT.
>
> That is a paper result, not a disappointment. **A correction that makes agreement worse is the
> strongest possible evidence that the agreement was never the thing being measured.**

**P2 CONFIRMED: H_doctrine SURVIVES.** The signs are unchanged — Eckardt negative, HECC and CC3
positive, one coefficient set, nothing tuned. **The falsification does not depend on the typo.**

---

## 5. P5 VACUOUS — the prediction's *reasoning* failed even where its direction did not

P5 predicted D would move Eckardt **less** than B, on the rationale that D *"re-introduces the
tangential subtractively inside the root, which should partially restore the loss B destroys."*

**There is nothing to restore.** Both readings are analytically degenerate, so both land on the *same*
answer: **B +2.830 pp, D +2.830 pp.** Indistinguishable.

**The direction was right by accident; the mechanism behind it was wrong.** Recorded as VACUOUS rather
than quietly counted as a hit — *"a pre-registration corrected after seeing the answer is not a
pre-registration."*

---

## 6. What is NOT claimed

- **NOTHING IS ADOPTED.** B and D are probes in `my_scripts/figures/fig05_mixing_lead.py`. The frozen
  set is untouched; the ledger blob is unchanged; `turbodesign/` is unchanged. **Adopting any reading
  requires the PI's sign-off, a new pre-registration, and a new ledger blob.**
- **THE PRIMARY IS STILL NOT HELD.** Aungier (2000) is unobtainable (every full-text mirror 403s; not
  on archive.org). ⚠️ **SUPERSEDED: Aungier (1995) is NOW HELD and was opened in E-R10** — the equations here are no longer secondary; see `40-aungier-primary-result.md`. *(Original text: "and Aungier (1995) is paywalled. Every equation here is SECONDARY.")* Cite *"Aungier
  via Güllü"*, *"Aungier via Harrison"* — **never a bare "Aungier"**.
- **`28-prereg-aungier.md` IS NOT DISCHARGED.** It locked Q1–Q5 against *acquiring the primary*. The
  primary was not acquired. It stays **OPEN** and still needs the book.
- **THE ALGEBRAIC-FORM AMBIGUITY IS REPORTED, NOT RESOLVED.** Three sources give a *meridional*
  difference (including the only one citing the book); two give a *relative* difference. **They are not
  algebraically equal. We do not get to declare a winner from a head-count** — and here it does not
  matter, because **both collapse to zero anyway.**
- **The mechanism behind H_doctrine remains UNIDENTIFIED.** This experiment killed a *candidate*, not
  the question. The mixing term was the last open lead, and it is now closed: **correcting it makes
  HECC worse and leaves every sign intact.**

---

## 7. What would still settle §6's ambiguity

**One page of Aungier.** Either the 2000 book's impeller wake-mixing section (the source Güllü says he
transcribed) or Aungier (1995), doi:10.1115/1.2835669 (~$25 from ASME). **Neither is needed to reject
reading A** — four independent sources already do that.
