# Item 5c — Japikse two-zone (jet/wake) model: RESEARCH RESULT AND RECOMMENDATION

**Status: NOT IMPLEMENTED. Recommended AGAINST.**
**Date: 2026-07-11. Deliverable: this document. `turbodesign/centrifugal/two_zone.py` was NOT written, deliberately.**

The task was: source the Japikse two-zone model, classify it, decide whether it replaces
recirculation + mixing, and implement it *if and only if* it could be properly sourced.

It could not be properly sourced. And on the physics — which is sourceable — two-zone
**cannot do the job item 5c was queued to do.** Both conclusions are below, with numbers.

---

## 1. Sourcing: FAILED. We cannot source this model.

docs/PHYSICS-RULES.md: *"No magic numbers. Every empirical coefficient cites its source."* The two-zone
model cannot presently clear that bar. Here is the complete record of what was tried.

### What we hold

| Source | On disk? | What it actually gives us |
|---|---|---|
| Japikse, *Centrifugal Compressor Design and Performance*, Concepts ETI, **1996** | ❌ | The primary source. **Print/paywalled. Not obtainable.** `research/notes/00-sources.md:112` already flags it `CITED-ONLY`. |
| Japikse, *Assessment of Single- and Two-Zone Modeling*, ASME 1985 | ❌ | Paywalled (ASME DC). |
| **Oh, Yoon & Chung, 2002**, *Systematic two-zone modelling*, Proc. IMechE Part A **216**, 75–87 | ❌ | **The closure we actually need** — this is where the χ (mass-fraction) and wake-deviation correlations live. Paywalled (SAGE). ResearchGate copy is gated. |
| Britton & Gauthier, GT2008-51530, *Performance prediction … two-zone model* | ❌ | Paywalled (ASME DC). |
| Japikse, SAE **2009**-01-0307, *Turbomachinery Performance Modeling* | ❌ | Open copy exists on scispace; **HTTP 403** to both WebFetch and curl. |
| **Kovář et al. 2021**, Energies 14:8545, Eq. (42) | ✅ local | The Johnston & Dean mixing formula — **but it explicitly defers ζ to "the two-zone modeling procedure published by Oh"**, which we do not have. See §1.1: the equation we hold is *itself* unusable. |
| **ETC2017-350** (euroturbo, open access) | ✅ fetched | The model's *architecture*, and — decisively — how its parameters are set in practice. See §1.2. |

**The architecture is sourceable. The closure is not.** Every route to the numbers that
would make the model computable terminates in a paywall or a 403.

Per docs/PHYSICS-RULES.md, reconstructing χ and the wake velocity ratio from memory and presenting them
as sourced would be exactly the failure this project exists to prevent. **We are not doing that.**

### 1.1 The one equation we *do* hold is self-inconsistent

`research/notes/02-loss-models-catalog.md` §7a and Kovář et al. 2021 Eq. (42) give Johnston & Dean:

    Dh_mix = 1/(1 + tan^2(a2)) * ((1 - z - lam)/(1 - z))^2 * C2^2/2

with the catalog annotating **`z` = wake area fraction, `lam` = wake mass fraction**.

Taken literally with those definitions, **this equation does not vanish for a uniform flow.**
Uniform means the wake carries mass in proportion to its area, `lam = z`. Substituting:

| ζ = λ (uniform exit, ZERO non-uniformity) | Δh_mix from Eq. (42), at the HECC exit |
|---|---|
| 0.15 | **2,874 J/kg** |
| 0.25 | **2,279 J/kg** |
| 0.35 | **1,605 J/kg** |

A perfectly uniform impeller exit is predicted to lose 1.6–2.9 kJ/kg to *mixing*. That is
physically absurd — there is nothing to mix.

The physically correct sudden-expansion (Borda–Carnot) result — jet meridional velocity
`Cm_jet = Cm2*(1-chi)/(1-z)`, mixed out to `Cm2` — is

    Dh_mix = 0.5 * Cm2^2 * ((z - chi)/(1 - z))^2          # -> 0 when chi = z. Correct.

which is Eq. (42) **only if Kovář et al.'s `lam` is the *jet* (primary) mass fraction, i.e. `lam = 1 - chi`.**
The source's own symbol list defines ζ as "wake width" and never disambiguates λ.

**So the symbol definitions in the only source we hold contradict the physics of the equation
they annotate.** We cannot implement even the Johnston & Dean *mixing* term correctly, let
alone the two-zone procedure that is supposed to feed it. This is not pedantry: picking the
wrong reading changes the loss from 1,605 J/kg to 0 J/kg at the same operating point.

### 1.2 The literature is explicit that the closure is per-machine calibration

From **ETC2017-350** (open access, fetched — the strongest source we could obtain):

> "Compared to single-zone models, additional input is needed, namely the relative size of
> the jet and wake flows. It can be specified as a mass flow fraction or as a velocity ratio…"

> "Schneider et al. … opt for a two-zone model … The wake size is estimated by iterating
> through relative flow angles at the impeller exit, with a fixed jet-wake velocity ratio of
> **ν = 0.2**. A minimum wake size is imposed through the diffusion ratio; **its value is
> derived from CFD data.**"

And the model's full parameter set, per the two-zone/TEIS literature, is **five** quantities:
diffusion ratio `DR2`/`MR2`, secondary **area** fraction `ε`, secondary **mass** fraction `χ`,
and the two deviation angles `δ2p`, `δ2s`. There is an entire ASME paper — *Extracting
Two-Zone Model Parameters for Centrifugal Compressor Design* (GT2010) — whose subject is
**how to fit these from data.**

That is the whole ballgame for the validation doctrine (docs/PHYSICS-RULES.md):

> **One coefficient set. All machines. No per-machine retuning.**

The published practice for two-zone is to derive the wake size **from CFD of the machine you
are modelling.** That is per-machine retuning by construction.

---

## 2. Classification (docs/PHYSICS-RULES.md rule 6): two-zone mixing is **INTERNAL**. Unambiguously.

From the physics, not by analogy:

The jet/wake mixing control volume sits **downstream of the blade trailing edge**. There is no
blade in it. Therefore there is no torque on the fluid, therefore **no work is done**:
`Delta(r*Vt)` is set by the mixing itself, not by a blade force, and the shaft does not know
the mixing happened. Jet and wake mix at essentially **constant radius** (`r = r2`), so `U` is
constant across the process and rothalpy reduces to enthalpy: `I = h0` is conserved. Mixing
two streams of unequal velocity at constant total enthalpy generates entropy. Hence:

    T0 UNCHANGED,  P0 DOWN,  s UP     ==>  INTERNAL  (docs/PHYSICS-RULES.md rule 6)

This is confirmed verbatim by the nomenclature of `kovar_2021_energies-14-8545_loss-model-set.pdf`,
which we hold locally:

> "Internal losses (incidence, choke, entrance diffusion, blade loading, skin friction,
> clearance, **mixing**)" … "External losses (**recirculation**, disk friction)"

**Mixing is internal. Recirculation is parasitic. They are different KINDS.** Hold on to that —
it is what kills item 5c.

Recirculation is parasitic for an equally physical reason: reversed flow at the impeller tip
is re-ingested and **passes through the blades a second time**, so the blades do work on it
again. That work is real, it raises `T02`, and it buys no pressure. An internal loss cannot
represent it, at any coefficient value, because an internal loss adds **no work term at all**.

---

## 3. Replace or supplement? — It can only replace `ImpellerMixingAungier`. It cannot touch recirculation.

Item 5c's premise (recorded in `tests/unit/test_loss_set_is_not_vacuous.py` and
`data/coefficients.md:137`) was:

> "the Japikse two-zone model (item 5c), **which replaces recirculation *and* mixing** — two
> proxies for the same missing jet/wake physics."

**That premise is wrong, and §2 is why.** Recirculation is parasitic; two-zone mixing is
internal. Swapping one for the other does not substitute a better model for a worse one — it
**deletes 10,505 J/kg of shaft work from the denominator of the efficiency** and puts back a
pressure loss. Those are not interchangeable currencies.

The solver says so directly (HECC design point, backsweep −37.5, published coefficients):

| Configuration | ψ | stage PR | stage η_poly | internal | parasitic |
|---|---|---|---|---|---|
| **NASA measured** | **0.810** | **4.685** | **0.8553** | — | — |
| Baseline (full Oh set) | 0.8125 | 4.898 | 0.8743 | 8,920 | 11,758 |
| **Remove recirculation** | **0.7692** | 4.890 | **0.9117** | 8,920 | 1,253 |
| Remove Aungier mixing | 0.8193 | 4.985 | 0.8782 | 7,338 | 12,867 |
| Remove both | 0.7714 | 4.976 | 0.9196 | 7,338 | 1,262 |

Removing recirculation does **two** unrecoverable things:

1. **ψ collapses 0.8125 → 0.7692.** Against NASA's 0.810 on a ±0.03 gate, that is a pass
   turning into a hard fail. Recirculation (89.3% of parasitic work) is the *only* term
   holding the work factor up.
2. **η goes the WRONG WAY: 0.8743 → 0.9117.** We are already ~1.9 points *too efficient*.
   Deleting recirculation makes us **5.6 points too efficient.**

No internal mixing term can undo either. The largest Δh the two-zone mixing loss can produce
anywhere in its own parameter box is ~3,300 J/kg (§4) — and it is **pressure**, not **work**.
There is no `(ζ, χ)` that restores ψ, because no `(ζ, χ)` adds a joule of shaft work.

**Conclusion: two-zone is a like-for-like replacement for `ImpellerMixingAungier` only
(internal → internal). It leaves `ImpellerRecirculationOh` — and therefore debt D7, and
therefore the entire volatility of the sinh term — completely untouched.**

The `xfail(strict=True)` on `test_no_parasitic_loss_dominates` **will not be resolved by item
5c.** Its stated expected resolution should be corrected. (Not done here — `losses.py` and the
tests are being edited by another process.)

---

## 4. What it would actually be worth — and the size of the knob

The gap we are trying to close is a **pressure** gap, not a **work** gap: ψ is already
essentially right (0.8125 vs 0.810), while PR is 4.6% high and η_poly is 1.9 points high.
That signature — right work, too much pressure — says *missing internal loss*, so an internal
two-zone mixing term is at least the **right kind** of thing. That is the strongest honest
argument in its favour, and it is worth stating.

Now the magnitudes. Calibration of what internal loss buys, from the solver:

| extra internal loss | ψ | stage PR | stage η_poly |
|---|---|---|---|
| +0 (baseline) | 0.8125 | 4.898 | 0.8743 |
| +2,000 J/kg | 0.8048 | 4.796 | 0.8691 |
| +4,000 J/kg | 0.7975 | **4.695** | 0.8635 |
| +6,000 J/kg | 0.7906 | 4.596 | **0.8574** |

**≈1,000 J/kg of internal loss ≈ 0.26 η points.** Closing the full 1.9-point η gap needs
**~6,000 J/kg** of new internal loss (and note this *also* pulls ψ down to 0.791, trading the
η error for a ψ error — the residual is not a clean internal-loss deficit either. That is a
separate finding, consistent with the project's standing conclusion that HECC sits outside
these correlations' fitted range).

Against that, here is what two-zone can deliver across its plausible parameter box
(HECC exit: `Cm2 = 92.1 m/s`, `C2 = 387.3 m/s`, `α2 = 76.25°`; current Aungier mixing = **1,615 J/kg**):

**Literal Eq. (42) reading — Δh_mix, J/kg:**

| | χ=0.10 | χ=0.15 | χ=0.20 | χ=0.25 |
|---|---|---|---|---|
| ζ=0.15 | 3,299 | 2,874 | 2,478 | 2,112 |
| ζ=0.25 | 3,183 | 2,712 | 2,279 | 1,884 |
| ζ=0.35 | 3,034 | 2,508 | 2,031 | 1,605 |
| ζ=0.45 | 2,837 | 2,242 | 1,716 | 1,261 |

**Borda–Carnot (physically correct) reading — Δh_mix, J/kg:**

| | χ=0.10 | χ=0.15 | χ=0.20 | χ=0.25 |
|---|---|---|---|---|
| ζ=0.15 | 15 | 0 | 15 | 59 |
| ζ=0.25 | 170 | 75 | 19 | 0 |
| ζ=0.35 | 627 | 401 | 226 | 100 |
| ζ=0.45 | 1,716 | 1,261 | 876 | 560 |

Read those two tables carefully. They are the whole case against implementing this.

- **The two readings of the same equation disagree by up to 3,300 J/kg** — i.e. by more than
  the entire term. We cannot tell which is meant (§1.1).
- **Within the literal reading, the free-parameter box spans 1,261 → 3,299 J/kg** (2.6×).
  That is a **±0.27 η-point knob** with no published value to pin it to.
- **Within the Borda–Carnot reading, the box spans 0 → 1,716 J/kg** — from "this term does not
  exist" to "bigger than the Aungier term it replaces."
- **Net benefit over the incumbent, at the most favourable corner:** +3,299 − 1,615 =
  **+1,684 J/kg ≈ +0.44 η points.** Of the 1.9 needed. And at other, equally defensible corners
  it is *negative* — it would make the η error **worse**.

So the honest summary is: **the maximum help two-zone can give is ~0.44 of the 1.9 η points,
it can only get there by choosing the corner of an unsourced 2-D parameter box that happens to
help, and the box is wide enough to move η by more than half of that in either direction.**

That is not physics closing a gap. That is a tuning knob, and we would be choosing its value
by looking at the answer.

---

## 5. VERDICT

**(a) Does two-zone properly replace the volatile sinh recirculation?**
**NO — and not for want of tuning: it is categorically the wrong kind of loss.** Two-zone
mixing is INTERNAL (no work); recirculation is PARASITIC (work). Deleting recirculation drops
ψ from 0.8125 to 0.7692 and *raises* η from 0.8743 to 0.9117 — both badly wrong — and no
internal term can restore either, at any `(ζ, χ)`. The premise recorded in the D7 xfail is
mistaken. **The sinh volatility survives item 5c untouched.**

**(b) Does it help close the 1.7 (actually 1.9) η points?**
**Marginally, at best.** It is the right *kind* of loss (internal — and the residual really is
an internal-loss-shaped residual, which is the one genuinely encouraging finding here). But it
is worth **at most ~0.44 η points** against the ~1.9 required, and only at the favourable
corner of its own parameter box. At other corners it is worth *less than the Aungier term it
would replace*, i.e. it makes things worse.

**(c) Does it do so without introducing a new free parameter?**
**Emphatically NO. This is the disqualifying finding.**
Being adversarial, as instructed:
- It introduces **two** free parameters (ζ, χ) at minimum, and the full Japikse/TEIS model
  carries **five** (DR2, ε, χ, δ2p, δ2s).
- **Neither ζ nor χ can be sourced.** The correlations that would supply them (Oh, Yoon &
  Chung 2002) are paywalled and we do not have them.
- The published practice — recorded verbatim in ETC2017-350 — is to derive the wake size
  **from CFD of the machine being modelled**. That is *per-machine calibration*, the precise
  thing the validation doctrine (docs/PHYSICS-RULES.md) forbids.
- The knob's span (±0.27 η points, or 0→1,716 J/kg depending on which reading of the equation
  you take) is a **substantial fraction of the very error it is being introduced to explain**.
  A free parameter whose range covers a quarter of your residual is not a model. It is a fit.

**Two-zone trades one free knob for two, and we cannot even source the equation the knobs go
into. RECOMMENDATION: do not implement. `two_zone.py` was not written.**

We spent this project removing free parameters. This would silently add two back, and it would
buy — at the most generous reading — a quarter of the error it is meant to explain, while
leaving the 89%-dominant sinh recirculation term exactly where it is.

---

## 6. What to do instead

Not part of the assignment, but the analysis points somewhere, and leaving it unsaid would be
worse than saying it:

1. **Correct the D7 xfail's stated resolution.** `tests/unit/test_loss_set_is_not_vacuous.py`
   and `data/coefficients.md:137` both assert that two-zone "replaces recirculation *and*
   mixing". It cannot (§2, §3). D7 needs a different plan; item 5c is not it.
2. **The residual is internal-loss-shaped** (right ψ, high PR, high η). ~6,000 J/kg of internal
   loss is missing — a *67% increase* on the 8,920 J/kg currently modelled. That is a large,
   specific, falsifiable target. The **diffusion system** (vaneless + vaned diffuser + EGV) is
   the newest and least-validated code in the stack and is the obvious place to look for it
   before reaching for another impeller correlation.
3. **If two-zone is ever revisited, it must start with the source.** Obtain Oh, Yoon & Chung
   (2002) and Japikse (1996) first. Without them there is no model — only a shape with holes
   where the numbers go, and a temptation to fill them by looking at the answer.

---

## Appendix — reproduction

All numbers in §3 and §4 were produced by driving the *unmodified* solver
(`turbodesign.centrifugal.Stage`) at the HECC design point: `mdot = 4.9269 kg/s`,
`rpm = 21789`, inlet `P0 = 101325 Pa` / `T0 = 288.15 K`, `backsweep = −37.5°`, `WiesnerSlip`,
`OhLossSet`, full diffusion system (`VanelessSpace` → `VanedDiffuser` → `ExitGuideVanes`) per
`docs/centrifugal/07-diffusion-system-design.md`. Loss terms were added/removed by composing a
`LossSet`, never by editing `losses.py`. Baseline reproduced: ψ = 0.8125.

Baseline budget: internal 8,920 J/kg (BladeLoading 3,434 / SkinFriction 2,676 / **Mixing
1,615** / Clearance 936 / Incidence 260); parasitic 11,758 J/kg (**Recirculation 10,505 =
89.3%** / DiscFriction 1,251 / Leakage 2).

*(Absolute values differ by 1–2% from the figures quoted in the item-5c brief — stage PR 4.898
vs 4.862, recirculation 10,505 vs 13,183 J/kg — because `losses.py` / `diffusion.py` were being
edited concurrently by another process. Every conclusion above rests on ratios and differences
that are unaffected; the sign and magnitude of every argument survive.)*
