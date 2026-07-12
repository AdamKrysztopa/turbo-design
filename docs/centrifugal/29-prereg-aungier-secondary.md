# Pre-registration R5 — the mixing station, adjudicated on SECONDARY sources

> ## 🛑 WRITTEN AND COMMITTED **BEFORE** ANY READING-D COUNTERFACTUAL IS COMPUTED.
> Reading D's effect on PR is **UNKNOWN** at the moment this file is committed. If you are reading
> this in a diff that also contains reading D's numbers, **the experiment is void.**

---

## 0. Why a NEW pre-registration, and why `28-prereg-aungier.md` is NOT discharged

`28-prereg-aungier.md` locked Q1–Q5 against **acquiring Aungier (2000)**. It says, §5:

> *"If Aungier (2000) cannot be acquired: **Say so, and stop.**"*

**Aungier (2000) was NOT acquired, and Aungier (1995) was NOT acquired.** Both remain **NOT HELD**:
the book is not on archive.org and every full-text mirror returns 403; the paper is paywalled at ASME
(doi:10.1115/1.2835669). **The primary is still not held. That has not changed and is not glossed over.**

What *has* changed is that a literature sweep turned up **four independent SECONDARY restatements** of
Aungier's mixing loss — evidence `28` did not anticipate, because `28` framed the question as
*acquire-or-stop*. Secondary evidence is **weaker** than the primary and **cannot** discharge `28`.
So `28` stays **OPEN**, and this is a **separate, weaker, explicitly-labelled experiment.**

**Nothing here is adopted.** Reading D is a **probe**, exactly as reading B is.

---

## 1. What the sweep found — recorded BEFORE any counterfactual is run

### 1a. The station: **UNANIMOUS, and our code is wrong**

| # | source | HELD? | cites | the tangential in the mixed-out state |
|---|---|---|---|---|
| **S1** | **Güllü, Emrah (2015)**, MSc thesis, Middle East Technical University | FOUND ONLINE (open.metu.edu.tr) | **the BOOK**, Aungier (2000), its ref [13] | **station 2** |
| **S2** | **Sanz Solaesa, Sergio (2016)**, MSc thesis MMK 2016:176, KTH | FOUND ONLINE (kth.diva-portal.org) | Aungier (1995) | **station 2** |
| **S3** | **Gong, Xiaoyang & Chen, Rui (2014)**, *Mech. Eng. Research* **4**(2):45 | ✅ **HELD** — `research/papers/ccsenet-total-pressure-loss-mechanism-centrifugal.pdf` | Aungier (1995) | **station 2** (calls both velocities *radial*) |
| **S4** | **Harrison, H.M. III (2020)**, PhD, Purdue (chair: N.L. Key) | ✅ **HELD** — `research/papers/harrison-2020-purdue-dissertation-slip-work-input.pdf`, Table 2.10 p.57 | Aungier (1995) | **station 2** (`W_θ2`) |
| — | **Kovář, P.; Tater, A.; Mačák, P.; Vampola, T. (2021)**, *Energies* **14**(24):8545 | ✅ **HELD** — `research/papers/zhang-2021-energies-loss-model-set.pdf` *(filename is WRONG; not Zhang)* | Aungier (1995) | **station 1** (`W_u1ξ`) ⬅ **THE SOLE OUTLIER** |

**Four independent restatements of the same source, no dissent, all at station 2.** Kovář is alone.

> ### ⚠️ AND HARRISON PRINTS KOVÁŘ'S EQUATION, TERM FOR TERM, WITH ONE SUBSCRIPT DIFFERENT.
> Same `Δh = ½(W_sep − W_out)²`. Same `W_sep` two-branch stall rule. Same `D_eq = (W1+W2+ΔW)/(2·W2)`.
> Same `ΔW = 2π·d₂·U₂·ψ_b/(Z_eff·L_c)`. Same `Z_eff = Z_MB + (L_SB/L)·Z_SB`.
> **The ONLY difference is `W_θ2` where Kovář prints `W_u1ξ`.**
>
> **Kovář et al. Eq. (45) is, on the balance of evidence, a TYPO — and
> `ImpellerMixingAungier` reproduces it faithfully.**
> `losses.py`'s docstring calls the transcription *"verified"*. It **was** verified — **against the typo.**
> **Being byte-faithful to a published source is not the same as being right, and this is the
> cleanest example of that distinction the project has produced.**

### 1b. The algebraic form: **the sources DISAGREE, and this is NOT papered over**

Two incompatible forms circulate **under Aungier's name**:

| family | form | sources |
|---|---|---|
| **MERIDIONAL-difference** | `Δh = ½·(Cm_wake − Cm_mix)²`, with `Cm_wake = √(W_sep² − W_u2²)`, `Cm_mix = Cm₂·A₂/(π·D₂·b₂)` | **S1** (cites the **BOOK**), **S2**, **S3** |
| **RELATIVE-difference** | `Δh = ½·(W_sep − W_out)²`, with `W_out = √(Cm_mix² + W_θ2²)` | **S4**, **Kovář** *(and this is what we ship, but with W_u1ξ)* |

**These are not algebraically equal.** The meridional-difference family subtracts the tangential
**inside a square root** to recover the *wake meridional component*, then takes a difference of
**meridional** velocities — a Borda–Carnot sudden expansion on the meridional component, with
tangential momentum carried through the mix. The relative-difference family subtracts two full
relative-velocity **magnitudes**, which is not what a sudden-expansion analysis yields.

**S1 is the only source that cites the BOOK and states its correlations are taken from it.** S3
independently describes both velocities as *radial*. S1's **vaned-diffuser** analogue is built the
same way and uses **that component's own exit** tangential — so an inlet-station tangential is
**structurally impossible** in Aungier's scheme.

**This is reported as a genuine ambiguity in the loss canon. No winner is declared from agreement.**

### 1c. Note on `28-prereg-aungier.md`'s reading C

`28` §2 defined reading **C** as *"a meridional-only difference, **no tangential term at all**"*.
**That is not what any source shows.** The meridional-difference form **does** contain the tangential —
**inside the root**, subtractively. So `28`'s reading C, *as literally written*, is **not** any source's
form. The real candidate is **reading D**, defined below. `28` guessed the *shape* (a meridional
difference) and got the *role of the tangential* wrong.

---

## 2. THE FOUR READINGS — D is new

| # | `W_out` / the mixed-out state | status |
|---|---|---|
| **A** | `W_out = √(Cm_mix² + U₁²)` — **inlet** tangential | **AS PUBLISHED (Kovář), AS SHIPPED.** Now believed to be a **typo**. |
| **B** | `W_out = √(Cm_mix² + (U₂−Vt₂)²)` — **exit** tangential, same algebra | **Harrison's form.** A probe. |
| **C** | meridional-only, *no* tangential | **NOT ANY SOURCE'S FORM.** Retired — see §1c. |
| **D** | `Δh = ½·(Cm_wake − Cm_mix)²`, `Cm_wake = √(W_sep² − (U₂−Vt₂)²)` | **NEW. The BOOK-citing form (S1/S2/S3).** A probe. **UNCOMPUTED at commit time.** |

**Reading B is already measured** (`fig05_mixing_lead.py`, post-E-R3):
Eckardt **−1.68 %**, HECC **+7.21 %**, CC3 **+20.86 %**. **The sign split survives it.**

**Reading D has NOT been computed. Its effect on PR is UNKNOWN as this file is committed.**

---

## 3. PRE-REGISTERED PREDICTIONS — locked before reading D is run

| # | prediction | falsified if |
|---|---|---|
| **P1** | **Reading D is NOT identically zero on any machine.** Unlike reading B (which collapses to ≡0 at zero blockage because `W_out ≡ W₂ ≡ W_sep`), D's `Cm_wake = √(W_sep² − W_u2²)` is a *meridional* quantity compared against `Cm_mix`, and the two differ even at zero blockage whenever `W_sep ≠ W₂`. | D is ≡ 0 on any machine ⇒ a **TENTH** "term that cannot fire", and **every** reading of this loss is degenerate — which would itself be the result. |
| **P2** | ⭐ **H_doctrine SURVIVES reading D.** Eckardt stays **NEGATIVE**; HECC and CC3 stay **POSITIVE**, with one coefficient set. | **ANY sign flips** ⇒ H_doctrine is **DEAD**, the three-machine falsification collapses, **that becomes the headline**, and the paper is rewritten around it immediately. |
| **P3** | **Reading D does NOT close the HECC gap.** HECC's residual stays **> 10×** the ±0.16 % instrument band (i.e. worse than ±1.6 %). | HECC lands inside **±1.6 %** ⇒ **the pressure mechanism IS the mis-stationed mixing velocity**, the project's central open question is **ANSWERED**, and that is a **far bigger result than the falsification**. It **must not be suppressed** because the falsification is the story already drafted. |
| **P4** | **No per-machine coefficient is needed.** | If D needs a different value per machine ⇒ **the doctrine is falsified more deeply**, and *that* is the result. |
| **P5** | **Reading D moves Eckardt LESS than reading B does** (B moved it −4.51 → −1.68, i.e. +2.83 pp toward its measurement). Rationale, recorded now: D removes the same spurious `U₁` term but re-introduces the tangential *subtractively inside the root*, which should partially restore the loss B destroys. | D moves Eckardt **more** than B ⇒ P5 refuted; report it. |

### The asymmetry, stated in advance so it cannot be exploited afterwards

- **If P3 is CONFIRMED** (gap stays open): the paper is unchanged; the mechanism remains
  **UNIDENTIFIED**; and *"a widely-cited loss transcription contains a mis-stationed velocity, and
  fixing it does not close the gap"* becomes a **reported model-ambiguity in the canon**.
- **If P3 is REFUTED** (gap closes): **the paper's central claim CHANGES** from a falsification to a
  **MECHANISM**. **That is the better paper and it must be written.**

**BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE.**

---

## 4. What is NOT permitted, whatever the result

1. **NOTHING IS ADOPTED INTO THE FROZEN SET BY THIS EXPERIMENT.** Reading D is a **probe**, defined in
   the figure/probe scripts, **never** in `turbodesign/centrifugal/losses.py`. Adopting it requires the
   **PI's sign-off**, a **newly pre-registered** adoption experiment, and a **new ledger blob**.
2. **DO NOT pick the reading that makes a machine pass.** Reading B moves Eckardt into its noise band.
   **That is exactly what makes it dangerous**, and it is why this file exists.
3. **The primary is STILL NOT HELD.** Every equation here is **SECONDARY**. Every citation must read
   *"Aungier via Güllü"*, *"Aungier via Harrison"* — **never a bare "Aungier"**. `28` is **NOT
   discharged**; it still requires the book.
4. **The algebraic-form ambiguity (§1b) is REPORTED, not resolved.** Three sources say meridional,
   two say relative. **We do not get to declare a winner from a head-count.**

---

## 5. What would actually settle it

**One page of Aungier.** Either:

1. **Aungier (2000)**, ASME Press, ISBN 0-7918-0093-8 — the impeller wake-mixing section
   (`W_SEP`, `C_m,wake`, `C_m,mix`, `ω̄_MIX`). This is the source **S1 says it transcribed**, so it
   directly confirms or refutes the meridional-difference form. Interlibrary loan, or a university
   library copy.
2. **Aungier (1995)**, *ASME J. Turbomach.* **117**(3):360–366, doi:10.1115/1.2835669 — paywalled,
   ~$25 from ASME.

**Neither is needed to reject reading A.** Both are needed to close §1b.
