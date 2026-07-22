# Measurement uncertainty — derived, stated, and (where necessary) SCALED

**Paper component.** Every band in the paper traces to one of three tiers. **The tier is always
printed next to the number.** A model cannot be validated tighter than the rig can resolve, and a
number without a tier is a number without meaning.

| tier | meaning |
|---|---|
| **STATED** | published by the test report, with a page/table. |
| **DERIVED** | propagated from *stated* quantities. Traceable, re-computable, not a guess. |
| **SCALED** | ⚠️ **ASSUMED from a similar rig.** Not a measurement. Governed by §3. |

---

## 1. STATED — what the reports actually publish

### HECC — Braunscheidel et al. (2014), Table 5 + §IV.B. The **only** HECC source with an uncertainty analysis.
*(Medic's CR has **CFD** uncertainty — turbulence-model spread — which is a different thing. Do not conflate.)*

| quantity | uncertainty (2σ, 95 %) |
|---|---|
| **stage PR_tt** | **±0.0074 abs (±0.16 %)** on 4.6847 |
| η_tt | ±1.1 points |
| inlet corrected ṁ | ±0.92 % |
| T₀ (inlet / exit) | **±1.28 K / ±1.39 K** |
| rotational speed | ±17 rpm (±0.078 %) |
| **ψ, η_poly** | **BLANK. NOT STATED.** |

### Other machines

| machine | stated | source |
|---|---|---|
| **NASA LSCC** | **PR ±0.042 %, ṁ ±0.3 %** (95 % CI) | TM-103710 Table 4 |
| **LUT** | **PR_tt ±0.70 %, η_poly ±0.75 %** | ETC2023-109 |
| **Eckardt** | p_t3 ±0.5–1.5 %; ṁ ±1 %; N ±0.03 % — but **velocity ±3.5 %, flow angle up to ±8°** | TM-75232 §5.6 / Table 5.1 |
| **CC3** | ❌ **NONE STATED** | Kulkarni 2014 |
| **SRV2** | ❌ **NONE STATED** | GT2011-46505 |

> **Eckardt's direction channel is his weak one.** Never gate on his velocities or angles — only on
> pressures and mass flow.

---

## 2. DERIVED — ψ's uncertainty, and it changes the argument

**ψ has no stated uncertainty on ANY machine in the matrix.** It does not need one: it is derivable
from quantities HECC *does* state.

```
ψ = cp·ΔT₀ / U₂²

σ(ΔT₀) = √(σ_T01² + σ_T02²) = √(1.28² + 1.39²) = 1.89 K        (2σ)
ΔT₀    = T₀₁·(T₀r − 1) = 288.15 × (1.671 − 1) = 193.3 K
⇒ rel σ(ΔT₀)  = 1.89 / 193.3            = 0.98 %
   rel σ(U₂²) = 2 × (17/21789)          = 0.156 %
⇒ rel σ(ψ)    = √(0.98² + 0.156²)       = 0.99 %   (2σ)

ψ_measured = 0.8100 ± 0.0080  (2σ, DERIVED)
```

### The consequence — and it is a headline result, not a footnote

**⚠️ CURRENT values, post-E-R11 ADOPTION** (`docs/centrifugal/41-prereg-adoption.md` prereg,
`42-r11-result.md` result, 2026-07-12). **Copied from `docs/paper/CURRENT-NUMBERS.md` §2, which is
GENERATED and GUARDED. Cite that file, not this table.** Three primary-sourced corrections were
adopted with PI sign-off and **ZERO free parameters added**: C1 the mixing loss's station (Aungier
1995 Eq. 26), C2 leakage `× U₂` (Aungier Eq. 10 **and** Oh 1997 Table 6), C3 `f_c`, Aungier's
compressibility/head-loss correction (Eqs. 31–33). Ledger blob
`e94770bfb034e1ead36f97eae10a7d80701ad46c`.

The table below supersedes the post-E-R3 numbers (PR 4.932766316914807 / ψ 0.8202614768286391 /
η_poly 0.8647596926867122), themselves superseding the pre-E-R3 figures (PR 4.955847012745787 /
ψ 0.8192631815566565 / η_poly 0.8681262704965542) and the still-earlier S0–S6 ones, all kept here as
history.

| quantity | model | measured | error | **error / (2σ)** |
|---|---|---|---|---|
| **stage PR_tt** | 4.806220575239092 | 4.6847 ± 0.0074 *(STATED)* | +0.121521 | **16.4×** |
| **ψ = ΔH₀/U₂²** *(real-gas)* | 0.8191204325778865 | **0.807313 ± 0.0080** *(band DERIVED BY US — NASA states none)* | +0.011808 | **1.48×** |
| η_poly | 0.8569181093370178 | 0.8553 *(NO STATED BAND — η_tt's ±1.1 pt quoted for scale only)* | +0.001618 | *(0.15× of η_tt's band)* |

> ## 🛑 **THE ψ ROW WAS SCORING TWO DIFFERENT QUANTITIES AGAINST EACH OTHER. IT IS FIXED, AND THE
> ## VERDICT REVERSED — AGAINST US.**
> This row used to read **model `0.8127` vs measured `0.8100`, `0.34×` — "inside its band"**.
> **That was not a measurement.** Braunscheidel (2014) Table 5 (p. 11) **prints the metric's own
> definition** in its Design-Goal column: the work factor is **`ΔH₀/U₂²` — a REAL total-ENTHALPY
> rise**, quoted to **2 s.f.**, and Table 5 states **NO band on it at all** (only PR_tt, ṁ and η_tt
> carry a ±). `solver.py` computes **`cp·ΔT₀/U₂²` with a CONSTANT `cp`**. **They were never the same
> quantity.** Both sides are now `ΔH₀/U₂²` on the library's own real-gas `cp_mean`
> (`state.py::Air.cp_mean`); the measured side is recomputed from the **primary measurand**
> ΔT₀ = **193.3 ± 1.89 K** and lands on **0.8073**, which **rounds to NASA's printed 0.81** — that
> agreement is the check that the frame is right. **⇒ ψ is at 1.48× its band: OUTSIDE, not inside.**
> Diagnosed in `docs/centrifugal/46-r12-result.md` §2.1; it **retracts**
> `45-jansen-skinfriction-fix.md` §5.1.

> **η is UNSCOREABLE (NASA publishes no band on η_poly). ψ is past a band WE DERIVED (1.48×), in the
> same direction as PR — so it CORROBORATES, on a ruler of our own making. PR is past the SOURCE's
> own band by 16.4×** (`CURRENT-NUMBERS.md` §2, generated — this read **12.3×** before W3c F1
> corrected the vaned-diffuser chord).** **THE FALSIFICATION RESTS ON PR: the only channel whose band is not ours.**

<!-- numbers:exempt START — the LEFT-HAND value of every arrow below is SUPERSEDED HISTORY (the pre-skin-friction-fix model, documented in docs/centrifugal/45-jansen-skinfriction-fix.md). It is narrated here precisely so the movement is visible; only the RIGHT-HAND values are live, and they are the ones in the table above, which current_numbers.py regenerates. -->
> ### ⚠️ ψ MOVED TOWARD ITS BAND (IT DID **NOT** CROSS INTO IT — SEE THE RETRACTION ABOVE), AND η CHANGED SIGN. BOTH ARE CONSEQUENCES OF THE SKIN-FRICTION FIX.
> The three model numbers above moved because `ImpellerSkinFrictionJansen`'s velocity average was
> **wrong at source** — Kovář et al. 2021 Eq. (33), `W̄ = (2W₂ + W1s − W1h)/4`, whose weights sum to
> **2 over a denominator of 4**. It is now Oh, Yoon & Chung (1997) Table 6's printed five-term form
> (`docs/centrifugal/45-jansen-skinfriction-fix.md`). Consequences, stated as they fall:
> - **PR: 34.8× → 12.9×.** Still falsified far beyond the instrument. **The central claim survives.**
> - **ψ: 1.85× → 1.48×** *(both like-for-like, on the real-gas ΔH₀/U₂²)*. It moved **toward** the
>   band and **is still outside it**. ⚠️ **This bullet used to read "1.85× → 0.34×, now INSIDE it."
>   THAT WAS FALSE** — it scored a constant-cp model ψ against NASA's real-gas one. **RETRACTED**
>   (`docs/centrifugal/46-r12-result.md` §2.1). The *direction* was right; the *conclusion* was not.
> - **η: +0.0068 → −0.0013.** The model was **above** NASA's measured η_poly; it is now marginally
>   **below** it. η was never evidence (no stated band) and still is not — but the SIGN is no longer
>   what earlier drafts asserted.
>
> **This was not a tuning.** The same fix makes **Eckardt worse** (−2.02 % → −2.73 %) and leaves
> **CC3 falsified** (+19.09 % → +15.52 %). It was compelled by a normalisation failure, not chosen.
<!-- numbers:exempt END -->
>
> ### ⚠️ DO NOT COPY THE WORDS *"1.3σ"* OUT OF `CURRENT-NUMBERS.md`. THEY ARE STALE.
> `my_scripts/current_numbers.py:256` and `:263` print the strings *"barely falsified — 1.3σ"* and
> *"ψ is at 1.3σ"* as **HARD-CODED LITERALS**. The **computed** column beside them (`k_psi =
> |Δψ| / 0.0080`) regenerated and the literal did not move. **The guarded file contains
> an unguarded number — the exact defect class it exists to prevent, for the second time**
> (`CURRENT-NUMBERS.md` §3 carries the first, the CONTROL-era 475.0/474.3/531.5 kPa block).
>
> **AND IT HAPPENED A THIRD TIME.** The summary line beneath that table also hard-coded its verdict
> clause (*"— past it, but N× less far than PR"*) while the `k_psi` beside it was computed. When the
> skin-friction fix drove `k_psi` **1.85 → 0.34**, the computed cell said *INSIDE its band* and the
> hard-coded clause went on saying *past it*. Both are now **functions of `k_psi`**
> (`my_scripts/current_numbers.py`), which is the only thing that stops this recurring.
>
> **The defensible statement is: ψ's residual is 1.48× its DERIVED 2σ band — OUTSIDE it.** *(Quote the
> band multiple, which is what is computed; nothing in the record states ψ's residual in σ.)*
>
> ⚠️ **AND IT HAPPENED A FOURTH TIME — HERE, IN THE SENTENCE ABOVE.** This line read **"0.34× —
> INSIDE it"** and went on reading it after §2.1 of `docs/centrifugal/46-r12-result.md` had retracted
> that very number three paragraphs higher on this page. The retraction corrected every *computed*
> cell and every narrated arrow; it did not correct the **hand-typed verdict in the paragraph that
> exists to warn about hand-typed verdicts.** `01-uncertainty.md` is not generated by
> `my_scripts/current_numbers.py` — nothing regenerates this sentence, and nothing guards it. **That
> is the whole lesson of this section, and this section was the last place still getting it wrong.**
>
<!-- numbers:exempt START — the PARASITIC PROBE's result (docs/paper/02-experiment-register.md); a model output that my_scripts/current_numbers.py does NOT regenerate — see the E7 note at the foot of this file -->

> The ψ/PR split is **independent, quantitative confirmation of the parasitic probe** (deleting 90 %
> of the parasitic work moves PR by 0.2 %): **ψ and PR do not share a cause, and the PR error is the
> real one.**
<!-- numbers:exempt END -->
> The two arguments are methodologically unrelated — one is a sensitivity probe on the
> model, the other is instrument metrology — and they agree.
>
> **It also retires a target.** Every ψ gate this project has passed and failed against (±0.03,
> engineering judgement) was arguing about a quantity whose true 2σ band is **±0.008**. *A ±0.03 gate
> on a ±0.008 quantity is not a validation. Stop quoting it as one.*

---

## 2b. ⚠️ THE DEBT THIS BUDGET HAS NO LINE FOR — **`Z` IS UNDEFINED ON A SPLITTERED IMPELLER**

*(New, 2026-07-12. Sources: `docs/ASSUMPTIONS-AND-CORRELATIONS.md` A13/C3; E-R7,
`docs/centrifugal/34-r7-result.md`; E-R11, `42-r11-result.md` §7.)*

**Wiesner's slip factor is a curve-fit to Busemann's 1928 INVISCID, 2-D, NO-SPLITTER theory.
A splittered impeller has NO well-defined `Z` for it.** HECC and CC3 are **15 + 15**. The number we
feed Wiesner — `Z_eff = 25.4048` (Aungier's length-weighted construct) or the naive `30` — is
**a convention we chose, not a count we measured.** *There is no right answer to look up, because the
quantity does not exist in the theory the correlation fits.*

| | |
|---|---|
| **tier** | ⚠️ **NEITHER STATED, DERIVED, NOR SCALED — it is a MODELLING CONVENTION.** A fourth kind, and the budget had no row for it. |
| **affects** | **HECC, CC3** (splittered). **NOT Eckardt** — 20 blades, **no splitters**: its `Z` is a **COUNT**, not a convention, and no `Z`-convention uncertainty applies to it at all. |
| **magnitude** | **~2 pp of PR** — E-R7 measured **2.01 pp across the DEFENSIBLE blade counts alone (Z = 15–30)**, and 3.81 pp across the full sweep, **on a STALLED point**. |
| **when it fires** | **ONLY on the `D_eq > 2` stall branch.** Below it, `W_sep = W₂`, `dW` drops out, and `Z` is inert *by construction*. |
| **status** | ⚠️ **DORMANT, NOT DEAD.** HECC (`D_eq = 1.7570`) and CC3 (`D_eq = 1.8410`) are **unstalled today**, so **no current result moves**. That is a property of **the operating points chosen**, not of the loss. |

<!-- numbers:exempt START — 1.9986 (pre-E-R11) and 2.0364 (post-E-R11, pre-skin-friction-fix) are SUPERSEDED history, narrated to show the crossing. The LIVE value is 2.0256 and is regenerated in CURRENT-NUMBERS.md S5. -->
> ### AND IT NEARLY FIRED. THE ADOPTION PUSHED ECKARDT ACROSS THE THRESHOLD.
> Eckardt's decisive point moved **`D_eq` = 1.9986 → 2.0364** on adoption, and the skin-friction fix
> nudged it back only to **2.0256** — **still over the line. It is STALLED**
> (`CURRENT-NUMBERS.md` §5), and **3 of its 5 measured points are.** `24-the-map.md` had itself
> flagged that machine as sitting on a knife-edge (finding **F6**), and then the project's own
> primary-sourced correction supplied the push. **Eckardt costs us nothing — its `Z` is known.
> A splittered machine in the same position would cost ~2 pp, and the budget would have had nothing
> to say.**
>
<!-- numbers:exempt START — E-R11's measured mixing-loss values (docs/centrifugal/42-r11-result.md; data/coefficients.md 3.3). Model outputs that my_scripts/current_numbers.py does NOT regenerate — see the E7 note at the foot of this file -->

> **And E-R11 made the branch the WHOLE term.** At Aungier's own station the mixing loss is
> **2.15 / 0.54 / 0.00 J/kg** (Eckardt / HECC / CC3 — *was* 2769 / 1735 / 1198). It is
<!-- numbers:exempt END -->
> **structurally near-zero for any attached impeller** and now fires **only** through the stall
> branch. **So on a splittered, stalled point, `Z` is not one input to the mixing loss — it is the
> only reason the mixing loss exists.** *A ~2 pp uncertainty on a term that is 0.0 J/kg until it is
> suddenly the whole story is exactly the kind of debt an uncertainty budget is for.*

**RULE: any result quoted at a point with `D_eq > 2` on a SPLITTERED machine must carry a
`± ~2 pp (Z-CONVENTION)` band, and must name which `Z` it used.** No such result exists today. **The
budget carries the line so that the first one cannot be published without it.**

---

## 3. ⚠️ SCALED — the policy, because an assumed uncertainty is a liability

CC3 and SRV2 publish **no** uncertainty. Rather than treat them as having *none* (which would let any
miss look significant), their bands are **SCALED from the most similar rig with a stated one.**

### The rules — non-negotiable

1. **A SCALED band may only WIDEN, never narrow.** If scaling would produce a *tighter* band than the
   donor rig's, use the donor's. An assumption must never buy resolution.
2. **A SCALED band can NEVER be used to claim a machine PASSED.** It may only be used to judge whether
   a **miss is significant**. A "pass" inside an assumed band is not evidence — it is an assumption
   agreeing with itself.
3. **Every SCALED number is tagged `# SCALED — UNVERIFIED` in the ledger and in the paper**, with its
   donor rig named. It never appears without the tag.
4. **If a conclusion depends on a SCALED band, the conclusion is SUSPENDED** until the real number is
   found, and the paper says so.

### The scaled bands

| machine | donor | basis | **assumed 2σ** |
|---|---|---|---|
| **CC3** | **HECC** | **The strongest scaling available: SAME rig (NASA GRC CE-18), same shared hardware, same instrumentation family, same design speed (21 789 rpm), same scanning-pressure system.** This is closer to a transfer than an extrapolation. | **PR ±0.16 %, η_tt ±1.1 pt, ψ ±1.0 %** *(SCALED)* |
| **SRV2** | **Eckardt** | Same lab lineage (DLR), but **decades apart and a different rig**. Weak. Widened accordingly, and SRV2's transonic regime is harder to instrument than Eckardt's subsonic one. | **PR ±1.5 %** *(SCALED — WEAK)* |

> ### ⚠️ AND CC3 IS SCORED AGAINST A DIFFERENT BAND THAN THE ONE IN THIS TABLE. BOTH ARE RIGHT.
> `CURRENT-NUMBERS.md` §1 scores CC3's **+15.52 %** against **±2.0 % — the DIGITIZATION FLOOR**, not
> against the **±0.16 % SCALED-from-HECC** band above (`my_scripts/current_numbers.py:63`), giving
> **k = 7.76×**. That is **correct and it is the conservative choice**: CC3's target is read off
> **Kulkarni Fig. 8**, and *a band cannot be tighter than the ruler used to read the number.* **Rule 1
> applies twice over — the wider of the two governs.** But **the two documents print two different
<!-- numbers:exempt START — k = 119x is a COUNTERFACTUAL: CC3's error scored against HECC's band, computed to show why that is forbidden. Not a result; derived in docs/paper/01-uncertainty.md S3 itself -->
> bands for the same machine**, and a reader who takes ±0.16 % from here would report **k = 119×**
<!-- numbers:exempt END -->
> for CC3. **Never quote CC3 against the SCALED instrument band. It is not the binding constraint,
> and by rule 2 it could not buy a pass anyway.**

> **CC3's scaling is defensible; SRV2's is thin.** Say so both times. And note the irony recorded in
> `19-validation-matrix.md`: **CC3's shared rig, which makes its uncertainty scaling strong, is exactly
> what disqualifies it from testing rig bias.** The same fact cuts both ways, and the paper must not
> use it in one direction while ignoring the other.

---

## 4. The floor under every claim in the paper

- **A model cannot be validated tighter than the rig can resolve.** HECC's PR floor is ±0.16 %; a band
  tighter than that is unverifiable *by the instrument*, whatever the model says.
- **NASA's own design CFD missed HECC's measured efficiency by 2.7 points.** A meanline model claiming
  ±1 % would be claiming to **beat NASA's CFD** — which should provoke suspicion, not confidence.
<!-- numbers:exempt START — "34.8x post-E-R11" is SUPERSEDED history (docs/centrifugal/45-jansen-skinfriction-fix.md); the LIVE multiple is 12.9x, regenerated in CURRENT-NUMBERS.md S2. -->
- **Only ONE quantity in this project is falsified beyond the instrument: stage PR (12.9×,
  post-skin-friction-fix; it was 34.8× post-E-R11).**
<!-- numbers:exempt END -->
  η is **unscoreable** (η_poly has **NO STATED BAND** of its own; the 0.12× above is against η_tt's
  ±1.1 pt, a **different quantity**). ψ is at **1.48× a band WE DERIVED** — **past it**, in the same
  direction as PR, so it **corroborates but cannot falsify**: NASA states **no band on the work
  factor at all**. **The falsification rests on PR — the only channel whose band belongs to the
  source and not to us.**
- **And PR is falsified against a model that has now been given EVERY correction its own sources
  publish** (E-R11: mixing station, leakage `× U₂`, and `f_c` — three primaries, zero free
<!-- numbers:exempt START — f_c's 2.13 pp recovery is E-R11's measured result (docs/centrifugal/42-r11-result.md); a model output that my_scripts/current_numbers.py does NOT regenerate — see the E7 note below -->
  parameters). **`f_c` alone recovered 2.13 pp of HECC's error and it still lands 12.9× outside the
  instrument** (34.8× before the skin-friction fix — which recovered a further 3.45 pp, and STILL
  leaves PR falsified). **The pressure mechanism remains UNIDENTIFIED: SIX proposed, SIX refuted.**
<!-- numbers:exempt END -->

---

## ⚠️ E7 FINDING — THE NUMBERS ABOVE THAT **NO GUARD RE-SOLVES**

`tests/validation/test_paper_numbers.py` resolves every number in this document against
`docs/paper/CURRENT-NUMBERS.md`, which is **generated from a full re-solve**. Four numbers here are
**model outputs that the generator does not produce**, so **nothing re-solves them, and they will go
stale in silence the moment the model moves** — the same defect that left a pre-E-R11 headline table
sitting at the top of this file and of `00-INDEX.md`:

<!-- numbers:exempt START — the INDEX of the un-canonicalised numbers; each is sourced in the row beside it (docs/centrifugal/42-r11-result.md, docs/paper/02-experiment-register.md) -->

| number | what it is | where it lives now |
|---|---|---|
| **90 % / 0.2 %** | the parasitic probe | `02-experiment-register.md` |
| **2.15 / 0.54 / 0.00 J/kg** *(was 2769 / 1735 / 1198)* | E-R11 C1's mixing loss | `docs/centrifugal/42-r11-result.md` |
| **2.13 pp** | `f_c`'s recovery | `docs/centrifugal/42-r11-result.md` |
| **k = 119×** | a counterfactual, by construction | derived in §3 above |

<!-- numbers:exempt END -->

They are marked `numbers:exempt` so the guard's failure is not silenced by a lie. **Before the paper
quotes any of them, add them to `my_scripts/current_numbers.py` and cite the generated file.**
