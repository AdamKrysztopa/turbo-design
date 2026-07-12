# Pre-registration R4 — the mixing-loss station. **WRITTEN BEFORE AUNGIER (2000) IS OPENED.**

> ## 🛑 THIS DOCUMENT MUST BE COMMITTED BEFORE THE PDF IS ACQUIRED.
> If you are reading this **after** having opened Aungier (2000), **the experiment is void.** Start a
> new pre-registration and say why. This project has invented and retracted **four** mechanisms; every
> one of them was decided *after* looking. **This is the control against a fifth.**

---

## 1. Why this term, and why it is the last open lead

The pressure mechanism behind H_doctrine is **UNIDENTIFIED** (`24-the-map.md`; two mechanisms proposed,
both refuted by their own probes). Phase B produced exactly **one** surviving candidate, and it was found
**independently by two auditors running different models, from different directions**
(`docs/paper/03-phase-b-findings.md` §5). That convergence is the reason it is worth an acquisition.

**`ImpellerMixingAungier`, `losses.py`:**

    Wu1xi = state.U1                                    # the INLET relative tangential velocity
    W_out = hypot(Cm2 * A2 / (pi*D2*b2), Wu1xi)         # ...used in the EXIT mixed-out state

**The code is BYTE-FAITHFUL to Kovář et al. 2021 Eq. (45)**, which literally prints `W²_u1ξ`. **This is
not our bug.** But it puts an **inlet**-station quantity into an **exit**-station mixing formula — the
exact cross-station shape this project has now shipped **seven** times, except that this time **the shape
is in the published source.**

**It is Eckardt's LARGEST internal loss** (2766 J/kg, ≈50 % of its internal budget; HECC 1725, CC3 1189)
— and **Eckardt is the machine carrying the negative sign**, i.e. the one that makes H_doctrine a
falsification rather than a bias.

## 2. The three readings, and why ALL THREE are pathological

| # | reading | what it does | pathology |
|---|---|---|---|
| **A** | `W_u1ξ = U₁` — **as published, as shipped** | W_out > W_sep on **all three machines** | the model charges a **mixing loss** for what its own kinematics call an **ACCELERATION** |
| **B** | `W_u2 = U₂ − Vt₂` — the exit-frame reading | at zero blockage `A₂ = πD₂b₂` exactly ⇒ `W_out ≡ W₂ ≡ W_sep` | **the term becomes IDENTICALLY ZERO** — a **NINTH** "term that cannot fire", and the D_eq = 2 branch becomes its physical on-switch |
| **C** | Aungier's book form: a **meridional-only** difference, no tangential term at all | unknown | **unknown — and this is what the acquisition is for** |

**Known counterfactual for reading B** (measured, nothing adopted): Eckardt **−4.51 % → ≈ −1.74 %**
(into the noise band); HECC **→ ≈ +7.7 %**; CC3 **→ ≈ +22.6 %**.
**The sign split SURVIVES even reading B** — Eckardt stays negative at all 5 points.

---

## 3. THE ACQUISITION

**Target:** Aungier, R.H. (2000), *Centrifugal Compressors: A Strategy for Aerodynamic Design and
Analysis*, ASME Press, ISBN 0-7918-0093-8 — **the wake-mixing section.**
Secondary: Aungier (1995), *ASME J. Turbomach.* **117**(3):360–366 (paywalled).

**What to extract, and NOTHING else:**
1. The **definition of `W_out`** (or Aungier's equivalent mixed-out velocity) in the mixing loss.
2. **Which tangential velocity, at which station** — or whether there is a tangential term at all.
3. The **`W_sep` separation branch** and its `D_eq` threshold, to confirm Kovář et al. Eq. (44).

**Do not read the rest of the book for ideas before this experiment is scored.** Extract, score, then
read freely. *(This restriction exists because "we found something else interesting in there" is how a
pre-registration becomes a fishing trip.)*

---

## 4. PRE-REGISTERED PREDICTIONS — **locked before the PDF exists in `research/papers/`**

| # | prediction | falsified if |
|---|---|---|
| **Q1** | **Aungier's own form is NOT reading A.** The inlet-station tangential in an exit mixed-out state is a **transcription artefact introduced by Kovář et al.**, not Aungier's physics. | Aungier prints `W_u1ξ` (or its equivalent) ⇒ **Q1 REFUTED**, reading A is the literature, and the "acceleration charged as mixing loss" is **Aungier's model, not a bug** — which is a *stronger* result about the loss canon and **must be reported as such** |
| **Q2** | **Aungier's form is reading C** (meridional-only, no tangential term) rather than reading B. Rationale, recorded now: reading B makes the term **identically zero** for an attached, unblocked impeller, and no author publishes a loss model that is structurally zero at its own design point. | Aungier's form is B ⇒ **the mixing loss IS identically zero at design**, and *every* machine's internal budget must be re-priced |
| **Q3** | **Whatever Aungier's form is, H_doctrine SURVIVES it.** Eckardt stays NEGATIVE; HECC and CC3 stay POSITIVE, with **one coefficient set, all machines**. | **ANY sign flips.** Then H_doctrine is **DEAD**, the three-machine falsification collapses, and **that is the headline** — the paper is rewritten around it, immediately |
| **Q4** | **The correct form does NOT close the HECC gap.** HECC's residual stays **> 10× the ±0.16 % instrument band** (i.e. worse than ±1.6 %). | HECC lands inside ±1.6 % ⇒ **the pressure mechanism IS the mixing station**, the central open question of this project is **ANSWERED**, and that is a far bigger result than the falsification. **It would also mean two Phase-B auditors found in one day what 63 experiments missed.** |
| **Q5** | **No per-machine coefficient is needed.** | if the corrected form needs a different value per machine ⇒ **the doctrine is falsified more deeply**, and *that* is the result |

### The asymmetry, stated in advance so it cannot be exploited afterwards

- **If Q4 is CONFIRMED** (the gap stays open): the paper is unchanged, the mechanism remains
  UNIDENTIFIED, and reading A/B/C becomes a **reported model-ambiguity** in the loss canon.
- **If Q4 is REFUTED** (the gap closes): **the paper's central claim changes.** H_doctrine would become
  *"a single mis-stationed velocity in a widely-cited loss transcription accounts for the cross-machine
  failure"* — a **mechanism**, not just a falsification. **That is the better paper, and it must not be
  suppressed because the falsification is the story already written.**

**BOTH OUTCOMES ARE PUBLISHABLE. NEITHER IS A FAILURE. Refutation is symmetric and will be honoured.**

---

## 5. If Aungier (2000) cannot be acquired

**Say so, and stop.** Do **not**:
- adopt reading B or C on the strength of "it agrees better" — that is a **fit**, and reading B *does*
  move Eckardt into the noise band, which is exactly what makes it dangerous;
- pick the reading that makes a machine pass;
- present any of the three readings as validated.

**Report all three, report the counterfactuals, report that the primary is NOT HELD, and leave the
mechanism UNIDENTIFIED.** That is the honest end state, and the project has already demonstrated it can
write one.

**A coefficient — or a station — changed to rescue a case has hidden something, not fixed it.**
