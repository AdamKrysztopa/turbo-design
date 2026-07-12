# Literature review — why is the Euler work / delivered pressure too high?

**Phase 2–3 deliverable.** Six parallel reviews against `12-model-as-implemented.md`, conducted
2026-07-11. Every claim below cites author/year/equation. Anything not traceable to a source we
hold is marked **UNVERIFIED**. Negative results are reported as results.

**The question.** Stage PR is **+5.1 %** high, ψ **+1.7 %** high. A parasitic-scaling probe proved
(`PHYSICS-RULES` rule 6) that parasitic losses cannot move pressure *at all*. So the cause is a
**missing INTERNAL loss** or **excess EULER WORK**.

**The answer, up front.** *Neither, among the candidates the model contains.* Five candidates were
tested; **all five are closed negative.** No coefficient, blade count, slip model, or blockage in
its defensible range can supply the deficit — and correcting a transcription bug found during the
review shows the deficit is **larger** than we have been reporting.

---

## 0. Two things that changed the shape of the problem

### 0.1 The deficit is bigger than the headline. Two errors were cancelling.

`_camberline_length` (debt D4, previously "no primary citation found") is now **sourced**: it is the
impeller axial-length estimator of **Gambini & Vellini, *Turbomachinery: Fundamentals, Selection and
Preliminary Design*, Springer (2021), Ch. 6** (book paywalled; the equation number is UNVERIFIED,
the identification rests on an independent implementation that names the source).

And the transcription is **wrong**. The source's third term is `1.58·(dt²−dh²)·(C1m/U2)` —
algebraically `1.58·φ_t`, the **global flow coefficient** (HECC: **0.0608**). The code uses
`φ = Vm1/U1` = **0.759**. **12.5× too large, in the dominant term.**

| | code | source formula | NASA's actual geometry |
|---|---|---|---|
| `L_z` (axial length) | **0.580 m** | 0.104 m | **0.162 m** (hub LE→TE axial extent) |
| `L̃` (blade length) | **0.522 m** | ≈0.175 m | **0.237875 m** (MEASURED 3-D camber arc) |

The code believes the impeller is **longer than it is wide** (D₂ = 0.432 m). L̃ overstates the true
blade length by ~1.8× and the meridional camberline (NASA: 0.209875 m) by 2.5×.

**Consequence — the significant result of this review.** L̃ divides into Jansen's skin friction
(`Δh_sf = 2·Cf·(L̃/d_h)·W̄²`), the second-largest internal loss. Full coupled re-solves:

| L̃ | Δh_sf | ψ | stage PR |
|---|---|---|---|
| **0.522 m (shipped bug)** | 2 580 J/kg | 0.8235 (+1.67 %) | **4.9222 (+5.07 %)** |
| 0.292395 m (LE-angle projection — **REJECTED**, see below) | 1 429 J/kg | 0.8281 (+2.23 %) | 4.9795 (+6.29 %) |
| **0.237875 m (MEASURED camber arc — ADOPTED)** | **1 160 J/kg** | **0.8292 (+2.37 %)** | **4.9930 (+6.58 %)** |

⚠️ **A sixth cross-station bug, caught during implementation.** The first fix adopted
`l_blade_m = l_main_m / mean(cos β₁b)` = 0.292395 m — dividing the **whole blade's** meridional length
by the cosine of the **INDUCER LEADING-EDGE** angle (45.46°). HECC's blade is S-shaped, so β is nowhere
near its LE value over most of the chord (Fig 18: a mid-chord minimum near 14–20°, cos β ≈ 0.95, not
0.70). It inflates the length by **23 %**. The true 3-D camber arc — `ds = √(dm² + (r·dθ)²)`, integrated
over NASA's 11 sections — **needs no blade angle at all.** It was nearly missed **because the projection
reproduced a rough figure quoted in this very document.** *Agreeing with your own estimate is not
validation.*

> **The bug has been masking 1.2–1.7 points of the PR error.** A fictitious 0.52 m blade inflates a
> real loss, hiding a genuinely absent mechanism. **The true missing internal loss is ≈ 6–7 kJ/kg,
> not the ≈ 4.75 kJ/kg the +5.1 % headline prices.** The model is *worse* than reported.

**Third instance of the project's recurring pattern:** sourcing something honestly makes agreement
worse. (Prior: the Figure-18 backsweep; slip's Z.)

### 0.2 We have been treating NASA's data as error-free. It is not.

`data/hecc/UNCERTAINTY.md` (all figures from Braunscheidel et al. 2014 — the *test* paper, and the
only source with a measurement-uncertainty analysis):

| quantity | rig uncertainty (2σ) | our error | verdict |
|---|---|---|---|
| **stage PR_tt** | **±0.0074 abs (±0.16 %)** | +0.2375 abs | **32× the rig uncertainty — REAL** |
| η_tt | ±1.1 points | +0.56 points | **INSIDE the error bars — evidence of nothing** |
| **η_poly** | **NOT STATED** | — | no floor can be stated |
| **ψ (work factor)** | **NOT STATED** | — | the ±0.03 gate is **engineering judgement** |

**Only ONE of our four headline numbers is falsified beyond the rig's ability to be wrong.** The
ψ gate this project has been passing and failing against is not instrument-traceable, and the
efficiency "agreement" of +0.7 % is inside the noise in both directions.

**And this bounds a claim made during this very review.** The Table A.5 decomposition (measured
impeller PR_tt 5.072 vs model 5.292 ⇒ "~85 % of the excess is born at the impeller exit") rests on:

- **Station 2.2** — NASA's own verdict: *"used only for qualitative assessments,"* **not** in
  detailed component performance analysis. Too uncertain for quantitative use.
- **Station 2.4** — Kiel heads *"calibrated Mach 0.3–0.75; test Mach numbers at this station
  actually exceed 0.75."* Our model puts M₃ = **0.868** there. **Read outside calibration.**

NASA says so themselves: *"all these quantities are highly dependent on P02, and how accurately it
is measured"* (CR-2014-218114/REV1, p. 93). **The stage number is bulletproof; the impeller/diffuser
localisation is a HYPOTHESIS, not a premise.** It is not committed anywhere in the repo, and it must
not be inherited as established.

---

## 1. The five candidates — all closed

### 1.1 Entrance diffusion (Aungier) — ⚠️ **THIS SECTION WAS WRONG. CORRECTED 2026-07-11.**

> **RETRACTION.** This section originally concluded that Δh_edf is **zero at the design point because
> HECC's inducer throat is "matched" to the design-point relative flow (0.3 %)**. That is **FALSE**.
> It was computed from inlet velocities supplied in the review brief — `Vm1 ≈ 152, U1 ≈ 154 m/s` —
> which **are not the model's**. The converged inlet state is **`Vm1 = 139.07 m/s`, `U1(RMS) =
> 183.27 m/s`**, giving `W₁ξ = 230.06 m/s` and `β₁ = 52.81°`.
>
> **The throat is NOT matched. It is 7.9 % LARGER than the relative flow area:**
>
> ```
> A₁·cos β₁ (relative flow area) = 0.019029 m²
> A_th      (NASA Appendix C)    = 0.020525 m²      ⇒ ratio 1.079
> ```
>
> **The flow genuinely diffuses LE → throat, and the loss is LIVE at the design point.**
>
> This is a *"verify against the source, not against our own summary"* failure (`PHYSICS-RULES`), and
> the summary in question was ours. The model refuted the literature review — which is what
> implementing a term so it *can* fire is for.

The class returned exactly 0.0 forever because `W_th := W₁ξ` — an obsolete stand-in (the real throat
exists and `ImpellerChokeAungier` already uses it). Slice S3 implements the standard closure —
**Meroni, Zühlsdorf, Elmegaard & Haglind (2018), *Applied Energy* 232:139–156, Eqs. (3)–(5)** (open
postprint), the same three equations Kovář et al. attribute to Kosuge (✅ **NOW HELD** — `docs/SOURCES.md`; verify against it):

```
W_th  = ṁ / (ρ_th·A_th)          # continuity at the throat
h_th  = h₀₁ − ½W_th² + ½U²₁,rms  # rothalpy LE → throat
s₀₁ − s_th = 0                    # isentropic LE → throat
```

Needs **only `A_th`**, which we have. Solved for HECC on the subsonic branch:

| | value |
|---|---|
| **W_th at design** | **202.3 m/s** (W₁ξ = 230.06 ⇒ genuine deceleration) |
| **Δh_edf at design** | **248.3 J/kg** — *not zero* |
| Δh_edf at 90 % flow | 665.7 J/kg |
| Δh_edf at 80 % flow | 1 155.2 J/kg |
| Δh_edf at 70 % flow | 1 708.9 J/kg |
| Kosuge stall ratio `W₁s/W_th` at design | 1.390 (criterion: stall above 1.75; crossed ≈72 % flow) |

**But the verdict on the LIVE QUESTION is unchanged, and that is the point.** 248 J/kg against a
**≈6–7 kJ/kg** deficit is **under 4 %**. Wiring it moved stage PR from +6.82 % to +6.55 %. *It is a
real internal loss that was structurally dead, and it does not close the gap.* The original section
reached the right conclusion for the wrong reason.

**R11 (`docs/centrifugal/20-review-fixes.md`): the design-point number above is
CONVENTION-SENSITIVE, downgrading an earlier "REFUTED" that was too strong.** "The brief's
velocities are not the model's" (above) and "the pre-registered null reconstructs almost exactly
under a mean-radius, not RMS, blade-speed convention" (`tests/unit/test_inducer_throat.py`'s
module docstring) are the SAME finding, not two independent root causes — say it once: this
section's retraction is the narrative account, `data/coefficients.md` §3.1 is the numeric one
(raw 9 J/kg → net ≈0 under mean-radius; raw 309 → net 248.3 under this codebase's established
RMS convention — the 200 J/kg refutation bar sits INSIDE that band). RMS was kept because it is
what every sibling loss in the same closure already reads, not because it fits. **Still open,
and now sharper:** the term is strongly off-design (1.7 kJ/kg at 70 % flow), so it is
load-bearing for the surge-side speedline — where it was previously contributing *nothing* — and
that off-design growth, not the convention-sensitive design-point figure, is what makes the term
robust.

Provenance corrections stand: Kovář et al.'s ref [12] is **Aungier 1995**, *J. Turbomach.* 117(3) 360–366 —
not the 2000 book; both paywalled ⇒ **UNVERIFIED against the primary.** The `− Δh_inc` term is a
**double-count guard** (`Δh_inc + Δh_edf = max(Δh_inc, 0.4(W₁ξ−W_th)²)`), not an addition. Kovář et al. Eq.
(22) as printed is **unguarded on sign** and fires on *acceleration* too, double-counting against the
choke loss; slice S3 guards it (`W₁ξ > W_th`), marked **UNVERIFIED** against Aungier's primary.

### 1.2 Exit blockage — the lever is the wrong SHAPE, and the mechanism is wrong on a backswept wheel

Mechanically it points the right way: higher B ⇒ higher Cm₂ ⇒ (β₂b < 0) lower Vt₂ ⇒ lower Euler work.

| B | dw/w | dψ/ψ | dPR/PR |
|---|---|---|---|
| 0.05 | −0.89 % | −0.84 % | −1.14 % |
| 0.10 | −1.88 % | −1.77 % | −2.40 % |
| 0.15 | −2.98 % | −2.81 % | −3.82 % |

**B to close ψ: ≈0.09. B to close PR: ≈0.18.** Blockage moves PR ≈**1.36×** more than ψ; the residual
pair demands **2.9×**. *The knob is shaped wrong for the residual.*

**Three double-counts, and a physical objection:**

1. **Oh/Yoon/Chung (1997) — the set we implement — has NO blockage anywhere.** Verified: **zero**
   occurrences of "blockage" in the Kovář et al. 2021 transcription source. Exit non-uniformity is carried
   *entirely* by the mixing loss (2085 J/kg) on a **geometric-area** triangle. Adding blockage while
   keeping mixing charges the same physics twice. Aungier *has* a blockage model — in a **different,
   internally-consistent framework** (his mixing/slip conventions differ), and its coefficients are
   **unobtainable** (book paywalled; the one open transcription is garbled).
2. **Against Wiesner slip:** σ was fitted to reproduce *measured* work of machines whose exits
   already contained their wakes, in analyses whose Cm₂ came from **geometric-area** continuity.
3. **Against Jansen clearance**, partially (the clearance jet *is* a wake source; Aungier's blockage
   correlation contains an explicit clearance term).

**The physical objection is decisive.** **Eckardt, NASA TM-75232** (now in `research/papers/`)
measured that **in the wake the local work factor EXCEEDS the infinite-blade value** while the jet
sits below the mean. The wake is **momentum-rich and mass-poor**. One-zone blockage models it as
mass-displacing and momentum-neutral, then drops the core Vt₂ through the backsweep term ⇒
**blockage-in-the-triangle is an over-correction of work *by construction* on a backswept wheel.**

**Adopt (only because it is TRUE, not for what it does):** the **geometric TE metal blockage
≈ 1.6 %**, re-derivable from Appendix C by the method already accepted for `t₁` and the diffuser
vanes. Worth −0.3 % on work. If adopted, §7.4's hardcoded `A₂` inside the mixing loss must be
reconciled in the same change.

### 1.3 Slip beyond Wiesner — every honest model gives a HIGHER σ

| model (source) | σ at Z=25.4 | σ at Z=30 | ψ | PR |
|---|---|---|---|---|
| **Wiesner 1967 (in use)** | **0.9066** | 0.9168 | +1.7 % | +5.1 % |
| Galvas TN D-7487 B50–B51 (**Z₃ incl. splitters**) | — | 0.9168 | +3.5 % | +6.6 % |
| von Backström 2006 (SRE, solidity-based) | — | 0.926 | — | — |
| **Qiu 2011 FULL, real dβ/dm** | — | **0.9327** | **+6.4 %** | **+8.9 %** |
| Qiu **as coded** (proxy) | 0.8854 | — | −2.2 % | +2.0 % |

**No published model lands at σ ≈ 0.89 honestly.** And even a *perfectly free* σ cannot close the
books: **ψ = 0.81 demands σ = 0.898; PR = 4.6847 demands σ = 0.872.** Two and a half σ-points apart.

**Debt D3 RESOLVED.** Qiu's F-factor factor-of-2 is not a coin flip: the **Appendix derivation
produces the 2 step by step** (`OC = R₂[1 − 2·sin(π/Z₂)·sin(π/Z₂+β₂b)·cos β₂b·sin γ₂]`). **The
body's Eq. (6) is a typo.** The code's choice is confirmed by the primary's own derivation.

**Debt D1 is worse than "unverified" — the proxy has the WRONG SIGN.** Qiu §3.2: *"if the blade
angle decreases toward the impeller exit, dβ/dm < 0, the turning term causes the slip factor to
**increase** with the exit flow coefficient."* HECC is **S-shaped** — |β| has a mid-chord minimum and
**rises** toward the TE (Fig. 18) ⇒ signed **(dβ/dm)₂ = −3.5 ± 1.5 rad/m** (extracted from Appendix
C). The proxy gives **+0.028** where the geometry gives **−0.008**: wrong sign, ~3× wrong magnitude,
and it **inverts the σ(φ₂) trend** across a speedline. Its σ = 0.8854 lands near the "wanted" 0.89
**by compensating error** — the −37.5° backsweep pattern again.

**Δσ_passage (dropped in code) is CONSISTENT with the source:** Qiu §3.3 — *"it will always be
assumed to be zero in all of our validation studies."* |Δσ_passage| ≤ 0.006 for HECC anyway.

**Deviation-in-addition-to-slip: CLOSED.** Qiu **Eq. (14)** is an *identity*:
`C_slip = Cm{tan(β₂b + δ) − tan β₂b}` — the slip velocity **is** the deviation angle, re-expressed.
Qiu §3.2 **derives Carter's rule from the slip model** as its axial limit. **Pampreen & Musgrave
(1978)**, *"A Method of Calculating the Slip Factor … From Deviation Angle"* — the title says it.
They are two parametrisations of one phenomenon; stacking them double-counts. **Nothing in the
literature licenses `Vt2 = σU2 + Cm2·tan(β2b + δ)`.**

**The one lead pointing our way — and it is empirical, not a formula.** **Harrison, Lou & Key
(2021)**, *J. Propulsion & Power* 37(1):3–12: on **five modern high-speed impellers**, *"all three
slip models generally overpredict the slip factor, and the largest error typically occurred near
design speed"*; classical models are *"calibrated with data that are not representative of modern
aerospace compressors."* Wiesner put only **52 %** of their data within ±0.05 of σ. This is the
literature stating, with measurements, that σ on HECC-class machines sits **below** geometric
predictions. Their replacement is **work-input-based**, not a drop-in σ(geometry). **Highest-value
acquisition outstanding** — and the lead author wrote the HECC data-archive users' guide.

**Validity:** HECC is *inside* Wiesner's radius-ratio limit (r₁s/r₂ = 0.458 < ε_lim = 0.771) and
inside Qiu's (r₁/r₂ < F = 0.887). But it is **outside Wiesner's fitted population** in two ways:
**splitters** (Busemann's geometry has none — the Z is a choice external to the correlation) and
**machine class** (Harrison 2021's population). *Inside the letter of the limit, outside the
population.* That is a finding, not a tuning licence.

### 1.4 The vaned diffuser at D_f = 1.07 — a CATEGORY error, and it is capped by measurement

**Df > 1 is not an artefact and not a bug.** The first term alone, `1 − V₄/V₃ = 0.769`, busts
Lieblein's entire range at *any* solidity. In a radial diffuser most deceleration is bought by
**radius and area growth**, not blade circulation — *every* channel diffuser taking M 0.87 → 0.19
shows "Df" ≥ 1 by this formula. **That is why no centrifugal source uses Lieblein there.**

⚠️ **A claim in our own docs, retracted:** that Lieblein's wake law "contains ln(1 − Df)" could
**not** be verified — NACA RM E53D01 is **not** in `research/papers/`. **UNVERIFIED.** The
substantive point (every descendant correlation stops near D ≈ 0.6) stands regardless.

**The right metric is a pressure-recovery coefficient Cp** — bounded (Cp ≤ Cp_ideal < 1), defined at
*any* loading (the maps *contain* the stall regimes), keyed to (AR, L/W, M_th, blockage), carrying
choke naturally through M_th, **and it is what NASA measured.**
- **Galvas TN D-7487's actual vaned-diffuser procedure** is a **Cp map look-up**, not a Df
  correlation (FORTRAN `LININT` interpolates Cp\*\* from throat Mach + blockage), sourced from
  **Runstadler & Dean (1969)**, Creare N-88. Galvas's own design limit: **vaned-diffuser inlet
  Mach ≤ 0.8.** HECC's M₃ = 0.868 **already exceeds Galvas's envelope.**
- HECC: **AR = 3.30**, Cp_ideal = 0.908, **L/W ≈ 3.1–3.9**, equivalent divergence 2θ ≈ 33° (optima
  are 7–11°). Map values **UNVERIFIED** (Runstadler & Dean and Japikse 1996 are **CITED-ONLY**, not
  held).

**The cap.** NASA measured the diffuser's P₀ loss: **7.17 %** vs our **6.31 %** — we are short by
**0.86 points ≈ 1 270 J/kg**, i.e. **~⅕ of the requirement.** *No diffuser fix can honestly close
more than about a fifth of the gap.* Any change big enough to close it would **overshoot NASA's
measured diffuser loss** — the compensating-error pattern, again.

**A real cross-station bug here, and it hides loss.** The cascade is built with `n_vanes +
n_splitters = 40`, but the splitter LE is at r = 0.2488 m — only **20 vanes exist over the first
third** of the passage, where circulation per vane is largest. σ sits in Df's **denominator**, so
overstating it **lowers** Df and **understates** the loading loss by ~0.8–4.8 kJ/kg pre-feedback.
(40 at the **TE**, for Carter deviation, is legal.) Same shape as bug #5.

**Incidence is validated kinematically and cannot be enlarged.** Model i = −4.0°; NASA measured
inflow 12–14.5° from tangential against a 10° vane stagger ⇒ ~4.4° negative incidence,
*"designed with large negative incidence."* The **loss** is necessarily small at design under *any*
published steady model (191 J/kg; even f_inc = 1.4 adds only ~260). What NASA's mismatch complaint
actually supports is **unsteadiness**: instantaneous inflow swings **10–20°** at design — which no
steady correlation in our literature base represents at all.

### 1.5 `Z_eff` inside `D_f` — the suspect is CLEARED, and it produced a falsification

**Galvas is unambiguous, and the code contradicts him.** TN D-7487, Eq. (B59) + p. 5–6, verbatim:

> *"a value of **0.75** is used for K_BL for **conventional impellers** and a value of **0.6** is
> used for **impellers with splitters** … A parametric study of calculated diffusion factors with a
> variation in the number of blades indicated that changing the constant to 0.6 would compensate for
> the changing solidity near the exit."*

The FORTRAN confirms: `CONST1=0.75; IF(SPLT.EQ.1) CONST1=0.6`. And **Z is an INTEGER** — *"number of
impeller blades at exit, Z₃."* **Nowhere in Galvas does a fractional blade count exist.** He
*considered* varying Z to represent splitters **and rejected it** in favour of the constant.

**Our expression appears in no source at all:** Coppage/Galvas's D_f + the **no-splitter constant
0.75** + **Aungier's splitter-aware count from a different loss framework**. Kovář et al. 2021 hard-wire
0.75 because **Kovář et al. never needed the splitter branch** (both validation machines — Eckardt O and A
— are unsplittered). *The code inherited an amputated transcription.*

**But it cannot be the cause.** Across the entire defensible envelope:

| Z | K_BL | D_f | Δh_bl | ψ | PR |
|---|---|---|---|---|---|
| 15 | 0.75 | 0.5708 | 3 950 | +2.10 % | **+4.67 %** |
| **25.405** | **0.75** | **0.5418** | **3 559** | **+1.67 %** | **+5.07 %** |
| 30 | 0.60 | 0.5240 | 3 329 | +1.40 % | +5.31 % |

The whole envelope moves PR by **−0.40/+0.24 points**. The +5.07 % prices at **≈4 750 J/kg** of
missing internal loss (≈**6–7 kJ/kg** once §0.1's L̃ bug is fixed). The most aggressive defensible
setting supplies **374 J/kg — 8 %.** Even the absurd limit Z→0 (D_f = 0.784) falls short while
blowing recirculation past 24 kJ/kg.

**The coupling trap, quantified — a fifth falsification.** D_f² multiplies an internal loss (lowers
PR) *and* a parasitic loss (raises ψ). The gates need **opposite** signs:
- To fix **PR** through D_f: D_f ≈ 0.83 ⇒ Δh_rc ≈ 26.7 kJ/kg ⇒ **ψ = +9.4 %.**
- To fix **ψ** through D_f: D_f ≈ 0.458 ⇒ Δh_bl → 2 542 ⇒ **PR = +6.0 %.**
- Along the achievable segment: **ΔPR% ≈ −0.9·Δψ%.** Every step toward one gate walks away from the
  other at near unit rate.

**No single D_f satisfies both gates; no blade count inside D_f satisfies either.** And unlike bug
#5, `Z_eff` here **manufactures no false agreement** — it is a genuine unsourced defect whose entire
effect is second-order.

---

## 2. What is NOT settled in the literature itself

1. **The splitter question has no answer in this correlation family.** There is no defensible,
   source-traceable Z for a splittered impeller in Coppage/Galvas — only a bracket
   `[Z=15, K=0.75] … [Z=30, K=0.6]`, with the shipped hybrid sitting *inside* it. Galvas's own input
   definition ("at exit" ⇒ 30) contradicts his footnote's logic ("compensate for the changing
   solidity **near the exit**" ⇒ Z stays 15 and the constant absorbs the splitters). **The source
   contradicts itself.** Li/Yang 2023 calls both treatments *"a simple treatment for splitter blades,
   which obviously fails to describe real flows."*
2. **Qiu 2011 contradicts itself** on F (body Eq. 6 omits the leading 2; the Appendix derives it) —
   **now resolved in favour of the Appendix**, by following the derivation rather than the printing.
3. **Aungier is the weak link in the free literature.** His blockage model, his vaned-diffuser
   decomposition, and his entrance-diffusion primary are all **paywalled or garbled** in every open
   transcription. Two open secondaries (**Kovář et al. 2021** vs **Gong & Chen 2014**) disagree on the
   *inventory* of "Aungier's model" — Gong & Chen list nine losses with **no entrance-diffusion and
   no choke loss** at all.
4. **The channel-diffuser maps are not held.** Runstadler & Dean (1969) / Creare TN-186 and Japikse
   (1996) are **CITED-ONLY**. Every Cp map value in §1.4 is **UNVERIFIED**.
5. **Kovář et al. Eq. (19) really does print `W₁ξ` to the first power** in the choke loss — dimensionally
   m/s, not J/kg — and **Kovář et al. Eq. (21) prints `Cr = √(A₁ sin β̃₁ξ)/A_th` with a square root** our
   catalog dropped. Both remain **UNVERIFIED against Aungier's primary.**
6. **ψ has no measured uncertainty on ANY candidate machine.** Not HECC, not CC3, not Eckardt. It is
   not a validatable primary target anywhere.
7. **Citation error in our own ledger:** the Z_eff formula is cited as "Li et al. 2023"; the PDF's
   authors are **Yang, Liu & Zhao**, *Machines* 11(1):118.

---

## 3. Where this leaves the live question

**Five candidates. Five closed.** Nothing in the model — no coefficient, no blade count, no slip
model, no blockage — can supply the missing **6–7 kJ/kg**. Five independent falsifications now agree,
and the strongest knob in the model (slip, which *is* the Euler work) fails too: **ψ demands
σ = 0.898, PR demands σ = 0.872.**

Three hypotheses remain, and they are **perfectly confounded on a single machine**:

1. **Our physics is wrong** — a loss mechanism we do not model at all (the leading unmodelled
   candidate: **unsteady/jet-wake losses**, which every steady correlation in this literature base
   omits, and which NASA's own unsteady CFD shows are present — separated flow at the diffuser TE,
   *negative* loading on the splitter vane, ±5° instantaneous incidence swings).
2. **Our HECC geometry sourcing is wrong** — the spanwise backsweep ambiguity is the remaining
   suspect.
3. **HECC's rig carries a bias** — and the stations underpinning the impeller/diffuser split are
   precisely the two weakest in the machine.

**Only an independent rig can break the degeneracy.** See `14-multi-machine-validation.md`: Eckardt
rotor O — different team, different decade, different instruments, **and the machine the very
correlations we implement were validated against.** A miss there, on frozen coefficients, is
unambiguously **our** defect. A hit there means HECC is out of range, or the rig is.
