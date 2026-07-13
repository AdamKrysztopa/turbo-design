# Status — Centrifugal Compressor Support

**Date:** 2026-07-11
**Branch:** `feat/nasa-hecc`
**Tests:** **155 passed, 3 xfailed** (every xfail is a real, documented defect; `strict=True`)
**Upstream `turbodesign/`:** **untouched — zero lines changed** (verified)

---

## The headline, without euphemism

**The model is falsified on the HECC map, and that is the result.**

A 400-sample Monte-Carlo over the physically-admissible parameter box — every bound a *published*
range, none widened — finds **no point that reproduces NASA's measured speedline**. The best
sample still misses PR by **14.4 % RMS**, η by **9.8 %**, and choke flow by **+6.5 %**, against a
2 % tolerance.

**The residual is STRUCTURAL.** No coefficient anywhere in its legal range can rescue this model.
That is a falsification, and it is a far stronger, far more useful result than a fit would have
been. `my_scripts/hecc_identifiability.py`.

**What "done" means here.** It cannot mean "the model matches" — it does not. It means: the physics
is implemented correctly and completely enough that **the disagreement is trustworthy**; every free
parameter is closed or named; and every remaining gap is localised, bounded, and attributed. See
§6.

---

## 1. Design point — on the one geometry NASA published a plot of

`backsweep = −36.0°` (NASA Fig 18). No coefficient tuned. η is **real-gas**.

| | model | NASA measured | error |
|---|---|---|---|
| work factor ψ | 0.8235 | 0.8100 | **+1.7 %** |
| stage PR_tt | 4.9222 | 4.6847 | **+5.1 %** |
| stage η_poly | 0.8609 | 0.8553 | **+0.7 %** |
| choke flow | 5.72 kg/s | 5.24 | **+9 %** |

### ⚠️ Correcting the geometry made the agreement WORSE. That is the finding.

| backsweep | ψ | PR | η | provenance |
|---|---|---|---|---|
| −32.95 | 0.8427 (+4.0 %) | 5.0012 (+6.8 %) | 0.8538 (−0.2 %) | our extraction — **fillet-corrupted** |
| **−36.00** | **0.8235 (+1.7 %)** | **4.9222 (+5.1 %)** | **0.8609 (+0.7 %)** | **NASA Fig 18 — in use** |
| −37.50 | 0.8125 (+0.3 %) | 4.8653 (+3.9 %) | 0.8638 (+1.0 %) | **unsourced** prose midpoint |

The unsourced −37.5 still gives the best ψ *and* the best PR. That is not an argument for −37.5 —
it is the **signature of a compensating error**. −37.5 bought agreement on ψ by cancelling a
structural error elsewhere. With the angle pinned to a plot NASA published, that error has nowhere
left to hide.

The ψ gate (0.81 ± 0.03) now **passes**. **It is not a validation.** ψ is precisely the scalar the
old unsourced angle was implicitly tuned to.

---

## 2. What the speedline shows (`my_scripts/outputs/hecc_speedline.png`)

The model **does** roll over and choke — neither was reproducible at *any* coefficient value before
the throat station existed. Incidence gives the surge side; the throat gives the choke side. But:

- **PR is high everywhere, and the line is too FLAT.** NASA falls 4.83 → 4.20 across 4.7 → 5.2
  kg/s; the model droops only 4.98 → 4.87. A **shape** error, not merely a displacement.
- **The rollover and choke are LATE**, at 5.5–5.7 where NASA does it at 5.0–5.24.
- **The +9 % capacity error is the cleanest indictment.** Choke flow depends only on throat area,
  `P02/√T02` and γ — **no loss coefficient appears in it.** It cannot be tuned away. Roughly 5 of
  the 9 points follow from the model's own PR being 5 % high (an inflated `P02` inflates the
  diffuser's choke capacity); the remainder is the throat itself. **OPEN — see §6.**

---

## 3. The bug that wiring a real `t₁` exposed

`Stage.solve` passed `Z = Z_eff = 25.4` (the **splitter-aware** effective blade count) into every
loss state, and `ImpellerIncidenceConrad` used it to block the **INLET**. HECC's splitter LE is at
r = 0.0675 m; the inducer eye is at r_hub = 0.0380 m. **The splitters are not there.**

| | `Z_eff` = 25.4 (as shipped) | `Z` = 15 (blades that exist at the LE) |
|---|---|---|
| inlet blockage | 21.1 % | **12.3 %** |
| Conrad β_opt | 52.17° | **49.19°** |
| design incidence | **+0.64°** | **+3.62°** |
| Δh_incidence | 2 J/kg | **61 J/kg** |
| incidence minimum | **exactly on the design point** | **+10.6 % above it** |

> **The bug manufactured its own validation.** With `Z_eff` the impeller came out *shockless at its
> design point*, and the long-standing "incidence minimum sits 22 % above design" anomaly appeared
> **resolved** — a result that would have been written up as a triumph. It was an artefact of
> counting blades that do not exist at that station.
>
> The anomaly is **not** resolved. A real `t₁` reduces it from **+22 % → +10.6 %**. The rest is
> open.

Fixed with an explicit `Z_le` (main blades only). **Fifth instance of the same failure mode:**
`t₁ = 0` made `β_opt ≡ β_1b`, so the `Z` in the blockage expression multiplied a zero and nobody
could see *which blade count it used*. It became detectable the moment — and only the moment — the
term could fire.

---

## 4. The recurring risk: free knobs. Five found; five closed or named.

| | Knob | Fate |
|---|---|---|
| 1 | `blockage = 0.05` — justified by citing an area that already contained the 5 % (circular). Tests could not see it: 0.00/0.05/0.08 → PR 6.82/6.73/6.68, **all passing**. | **Killed → 0.0** |
| 2 | `Z_eff` — 22.5 would land ψ *exactly* on the measured 0.81 | **Cited model used** (25.405, from true camberline lengths) |
| 3 | `backsweep = −37.5` — **unsourced**; the ONLY value at which the ψ gate passed | **Killed → −36.0, from NASA Fig 18** |
| 4 | `le_blade_thickness` — NASA's blade tapers to a POINT at the LE, so t₁ is a **station choice**, not a measurement; 4.3× lever on the incidence loss, invisible in ψ (0.0008) and PR (0.1 %) | **Pinned to the inducer throat** — re-derivable |
| 5 | Oh recirculation — **90.1 % of all parasitic work** | ⚠️ **LIVE RISK.** Guard exists and **FAILS** (strict xfail, debt D7) |

**D7 has NO known resolution in hand.** An earlier note claimed the Japikse two-zone model (item 5c)
would resolve it. **That is physically wrong** and has been corrected: two-zone mixing is
**INTERNAL**, recirculation is **PARASITIC** — different *kinds*, entering η in different places
(rule 6). An internal model cannot substitute for a parasitic one **at any coefficient value**.
`docs/centrifugal/10-two-zone.md`'s verdict is *do not implement* (unsourceable; would add 2–5
per-machine-calibrated free parameters).

---

## 5. Negative results — the spine

Every "missing loss" suspect was eliminated **quantitatively**, not by assertion:

| Item | Hypothesis | Verdict |
|---|---|---|
| 5a | Reynolds / real test condition | **REFUTED** — standard-day + corrected mdot is correct (`08-reynolds-and-test-condition.md`) |
| 5b | Tip-clearance schedule | **REFUTED** — HECC's measured schedule is FLAT; the 4× schedule belongs to CC3 (`09-tip-clearance.md`) |
| 5c | Japikse two-zone | **DO NOT IMPLEMENT** — unsourceable; wrong loss *kind* anyway (`10-two-zone.md`) |
| — | Inlet blockage explains the incidence offset | **REFUTED** — needs **24.1 %**. *(The old comparator "real inducers run 2–8 %" was **UNCITED FOLKLORE** and is **STRUCK**; no sourced figure replaces it.)* |
| — | Vane metal blockage explains the η gap | **REFUTED** — geometric blockage is 3.1 % |
| — | NASA used a different angle convention | **REFUTED** by Fig 18 — our LE angles agree to ~1°; a convention change would have moved the LE too |

**And then half the deficit turned out to be γ.** η is *defined* through the polytropic exponent,
and the gas was frozen at 288 K. **A documented approximation is still an error when the
measurement you compare against didn't make it.**

---

## 6. What is still OPEN — read before quoting any number

| | Gap | Bounded? | Can tuning hide it? |
|---|---|---|---|
| **A** | **The model over-delivers PRESSURE: PR +5.1 %, and choke +9 % follows from it** | ✅ **now localised — see below** | **NO** |
| B | Work is +1.7 % high (ψ). **A SEPARATE error from A** — see below | ✅ bounded | ⚠️ it is the parasitic budget |
| C | Oh recirculation = 90.1 % of parasitic work (debt D7) | ✅ named | ⚠️ it *is* the ψ result |
| D | Incidence minimum still **+10.6 %** above design | ✅ bounded | unexplained |
| E | `Air` uses constant cp in the internal solve (~1.5 K on T₀₂). Reported η **is** real-gas corrected | ✅ bounded | — |

### The capacity error is NOT independent — and the parasitic budget CANNOT explain the pressure

**The diffuser throat is CORRECT.** Verified from NASA's coordinates: the splitter vane LE sits at
r = 0.2488 m, *downstream* of the main-to-main throat cut at r = 0.2416 m, with 0.54 in of
clearance and **zero** crossings of the minimum-distance segment. The splitters do **not** block it;
`throat_area = 0.005983` (20 passages) stands. And at the *correct* choke-onset `P02` (474 kPa)
that throat passes **5.18 kg/s — 1 % BELOW NASA's 5.24.** The geometry chokes right.

**⇒ The model chokes 9 % high only because the model's own `P02` is 9 % high.** Choke flow ∝
`A_th·P02/√T02`, so **the capacity error is the PRESSURE error, observed downstream.** It is not a
fifth independent failure.

**And the pressure error is NOT parasitic.** Scaling Oh's recirculation — 90.1 % of all parasitic
work — moves ψ six points and leaves PR and choke *untouched*
(`my_scripts/hecc_which_loss_is_missing.py`):

| recirc scale | ψ | PR | η | choke |
|---|---|---|---|---|
| **1.00** (published) | 0.8235 (+1.7 %) | 4.9222 (+5.1 %) | 0.8609 (+0.7 %) | 5.72 (+9.2 %) |
| 0.75 | 0.8117 (**+0.2 %**) | 4.9198 (+5.0 %) | 0.8706 (+1.8 %) | 5.74 (+9.5 %) |
| 0.00 (deleted) | 0.7763 (−4.2 %) | 4.9126 (**+4.9 %**) | 0.9012 (+5.4 %) | 5.74 (**+9.5 %**) |

**Deleting the entire dominant parasitic term moves PR by 0.2 %.** That is `docs/PHYSICS-RULES.md`
**rule 6** doing precisely what it says: *parasitic losses add work, not pressure.* They raise T₀₂
(ψ moves) and destroy no P₀ (PR cannot move).

> **Therefore ψ and PR have DIFFERENT causes. They are not one error seen twice.**
> - **PR (+5.1 %) ⇒ missing INTERNAL loss, or excess Euler work.** Not parasitic — proven above.
> - **ψ (+1.7 %) ⇒ the parasitic budget**, which is 90 % one exponential correlation (D7).
> - **Choke (+9 %) ⇒ inherits the PR cause.** Not independent.
>
> **No parasitic scaling can satisfy all three simultaneously:** at scale 0.75, where ψ lands on
> NASA, η goes 1.8 % high and PR stays 5 % high. This is a **second, independent falsification** —
> and a sharper one than the Monte-Carlo, because it identifies *which KIND* of loss is missing.

**This result exists only because internal and parasitic losses are kept separate.** Lumped into a
single `Yp` — as upstream does — it would have been undiagnosable. Rule 6 is not bookkeeping.

⚠️ **A caveat on the Monte-Carlo, stated against our own interest.** Its box contains no
recirculation coefficient — Oh (1997) publishes a single value with **no range**, so there was
nothing legitimate to sample. The falsification therefore holds over *the parameters that have
published ranges*. It does **not** prove that no value of the un-ranged dominant term could fit —
though the table above shows that even a free recirculation scale cannot, because **it cannot move
PR at all.**

---

## 7. Scope of this branch: **the centrifugal extension, and nothing else**

**Zero lines of NASA's existing `turbodesign/` have been modified on this branch.** The centrifugal
work lives entirely in `turbodesign/centrifugal/`, which imports nothing from the existing core. We
*avoid* the core's modelling assumptions by construction rather than by patching them.

> The defects in NASA's **existing compressor path** were a separate piece of work. They were split
> out onto their own branch (`fix/axial-compressor-core`), **shipped upstream, and are out of scope
> here.** They are not discussed in this tree. See `record/axial-upstream` for that record.

The one consequence that still touches *us*: every `otac.py` model declares `LossType.Enthalpy`, so
upstream's centrifugal loss suite contributes `Yp = 0` and is **dead code** in the library as it
stands today. That is the gap `turbodesign/centrifugal/` fills.

---

## 8. The transferable lesson

**A model that returns zero is not conservative — it is untestable.** That single pattern hid
*four* real bugs in this project: an identically-zero incidence loss, a dimensionally-wrong choke
loss missing its square, a `Z_eff` measured from the shaft centerline, and a blade count that
counted splitters where no splitters exist. Each became visible **the moment, and only the moment,
its term could fire.**

Upstream's 16 centrifugal loss models are in exactly that state right now.
