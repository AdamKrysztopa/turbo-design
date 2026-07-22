# 33 — W3c · **LOSS, OR FAILURE TO DIFFUSE?** The reachability diagnostic behind the B4 null

> ## 🟡 EXPLORATORY — **NOT PRE-REGISTERED. NOTHING IS ADOPTED.**
> Every multiplier below is a **computed requirement**, never a fitted value. **No coefficient
> was created, changed or written.** `git diff --stat turbodesign/` is **EMPTY** at this
> document's commit; the counterfactuals ran in a throwaway script outside the repo that
> mirrors `VanedDiffuser.solve` (`diffusion.py:794-890`) line for line, the same discipline
> `speedline_anatomy._mirror_vaned_diffuser` already uses.
>
> `plans/27` §0.1 binds. **Nothing here says the model is validated.** The three-machine
> falsification stands and **M4 is TERMINAL** — this document is one machine, one speedline,
> and bears on neither.
>
> ### ⚠️ STATUS: **UNTRACKED RUN. NOT YET EVIDENCE BY THIS PROJECT'S OWN STANDARD.**
> `findings/29` §0: *"a diagnosis that cannot be regenerated cannot be checked, and cannot be
> shown to have stopped being true."* The numbers below come from a scratchpad driver, exactly
> the provenance that finding refused. **They are reported as a diagnosis to be promoted or
> discarded, not as a tracked result.** Promoting the reconstruction of §2 into a tracked
> driver with a guard is the first task any follow-on wave must do.

**Date:** 2026-07-22 · **Branch:** `feat/nasa-hecc` at `f9dab05` · **Build:** HECC vaned,
70 % Nc, the same 14 settled rows `findings/32` scored. **Reads:** the FROZEN model only.

---

## 0. THE RESULT IN ONE PARAGRAPH

**The maintainer's hypothesis is half right and half refuted, and the half that is refuted is
refuted structurally rather than numerically.** Incidence has the right *shape* — it is the
only diffuser term whose growth across the sweep (×6.78) is the same order as the growth in
the measured-vs-modelled `Cp` gap (×6.02) — but closing the gap with it needs
`f_inc` = **24.2 … 54.9** against a published 0.6, i.e. **40–92×**, and `f_inc` is the
*fraction of a velocity component's kinetic energy destroyed*: any value above **1.0** is not
an extrapolation, it is a violation of the term's own energy interpretation. Friction cannot
supply slope at all: it scales on a velocity that is pinned (`V̄` moves +4.1 % across a sweep
where the gap grows 6-fold), so multiplying `Cf` translates the curve instead of tilting it —
the `Cf` that hits the top row leaves the bottom row **14.1× band** on the wrong side.
**And the whole framing may be wrong: on all nine rows whose `P06` tap is physically
admissible, reading the measured exit static as a full-channel, uniform flow implies a total
pressure at station 4 BELOW the one MEASURED at station 6, downstream of it. Total pressure
cannot rise across a stationary passage. The uniform-flow reading is therefore contradicted by
the archive itself, and the diffuser exit must be carrying dynamic head that a full-area
reconstruction does not see.**

---

## 1. Q1 — COEFFICIENT REACHABILITY: the clause `findings/29` M4 left explicitly UNTESTED

`findings/29` M4: *"the clause 'cannot carry the droop at any coefficient' is NOT tested here
and must not be quoted as if it were."* It is tested now.

**Method.** At each settled row of the 70 % line, with the solver's own converged
diffuser-inlet state and everything upstream frozen, one multiplier is applied to one term and
raised until the modelled `Cp = (P₄ − P₃)/(P₀₃ − P₃)` reaches the measured value. The
multiplier is the **answer**, not an adoption.

| φ | RDG | `Cp` meas | `Cp` D0 | **k(f_inc)** | ⇒ `f_inc` | **k(Cf)** | ⇒ `Cf` | k(both) | **k(k_bl)** | ⇒ `k_bl` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | +0.6572 | 0.8018 | 91.5 | 54.88 | 4.1 | 0.0205 | 4.0 | 2.6 | 0.129 |
| 0.768 | 3859 | +0.6578 | 0.8002 | 77.0 | 46.18 | 4.0 | 0.0202 | 3.9 | 2.6 | 0.129 |
| 0.782 | 3856 | +0.6580 | 0.7986 | 65.4 | 39.25 | 4.0 | 0.0199 | 3.8 | 2.6 | 0.128 |
| 0.794 | 3852 | +0.6549 | 0.7970 | 58.2 | 34.93 | 4.0 | 0.0199 | 3.8 | 2.6 | 0.130 |
| 0.808 | 3850 | +0.6478 | 0.7953 | 53.2 | 31.92 | 4.1 | 0.0204 | 3.9 | 2.7 | 0.134 |
| 0.836 | 8684 | +0.6237 | 0.7908 | 45.8 | 27.49 | 4.4 | 0.0221 | 4.2 | 3.0 | 0.148 |
| 0.874 | 3846 | +0.5813 | 0.7851 | 42.1 | 25.23 | 5.1 | 0.0255 | 4.7 | 3.5 | 0.175 |
| 0.913 | 8682 | +0.5117 | 0.7771 | **40.4** | **24.23** | 6.2 | 0.0309 | 5.6 | 4.5 | 0.223 |
| 0.932 | 8681 | +0.4714 | 0.7734 | 40.7 | 24.43 | 6.8 | 0.0341 | 6.1 | 5.1 | 0.253 |
| 0.958 | 8679 | +0.3583 | 0.7677 | 47.2 | 28.35 | 8.7 | 0.0437 | 7.6 | 6.9 | 0.344 |
| 0.972 | 3843 | +0.3181 | 0.7612 | 48.7 | 29.25 | 9.3 | 0.0467 | 8.1 | 7.5 | 0.376 |
| 0.985 | 3842 | +0.2143 | 0.7484 | 54.6 | 32.74 | 10.9 | 0.0546 | 9.4 | 9.4 | 0.468 |
| 1.000 | 3841 | +0.0330 | 0.7304 | 66.3 | 39.80 | 13.7 | 0.0687 | 11.7 | 13.1 | 0.655 |
| 1.000 | 8676 | **−0.1430** | 0.7281 | 83.7 | **50.23** | **16.7** | **0.0836** | 14.2 | **17.6** | **0.881** |

Published values: `f_inc` = **0.6**, `Cf` = **0.005**, `k_bl` = **0.05**.

### 1.1 The verdict, term by term

| term | required value | published | published range | **VERDICT** |
|---|---|---|---|---|
| **`f_inc` (incidence)** | **24.2 – 54.9** | 0.6 ("commonly 0.6", Conrad 1979 via Kovář et al. 2021 Eq. 13) | none published; the term is `f·½(V sin Δi)²`, so **`f_inc` ≤ 1 by construction** — it is the fraction of the normal velocity component's kinetic energy destroyed | ❌ **REFUTED, and not by a range argument.** 40–92× the published value and **24–55× the physical ceiling of 1.0.** A coefficient above 1 here destroys more energy than the velocity component it acts on carries. **This is a hard refutation, and it is publishable as one.** |
| **`Cf` (friction)** | **0.0199 – 0.0836** | 0.005 (Japikse 1996 Ch. 4 / Aungier order-of-magnitude; `# UNVERIFIED`, `data/coefficients.md` §12) | no published range held | ❌ **REFUTED.** 4.0–16.7×. Fully-rough turbulent wall friction does not reach 0.08 at any surface finish, and gate **G13 (HECC's surface finish) is unanswered** — a roughness chosen to land here would be a free parameter in a physics costume (`findings/32` §2.3 F3). Refuted structurally as well — §4. |
| **`k_bl` (blade loading)** | **0.129 – 0.881** | 0.05 (Galvas, NASA TN D-7487, verbatim) | fitted for `Df ≲ 0.6`; HECC runs 0.839–0.940 | ❌ **REFUTED.** 2.6–17.6×, **on a term already evaluated outside Lieblein's fitted range** (M5). Raising a coefficient that `DO-NOT-FIT.md` rule 7 says is unwarranted *in magnitude and in the sign of its derivative* is not a repair. |
| **both together** | k = 3.8 – 14.2 | — | — | ❌ same. |

### 1.2 The sharper statement: **no SINGLE value of any term works, at any magnitude**

The table above solves each row **independently**. The project's own rule is one coefficient
set for everything. Choosing the value that hits the **top** row and scoring the whole line:

| term | value that hits the top row | **worst row on the line** |
|---|---|---|
| `f_inc` | 50.23 (k = 83.7) | **6.25× band** (φ = 0.932) |
| `Cf` | 0.0836 (k = 16.7) | **14.14× band** (φ = 0.756) |
| `f_inc` + `Cf` | k = 14.2 | **11.80× band** (φ = 0.756) |
| `k_bl` | 0.8815 (k = 17.6) | **22.73× band** (φ = 0.756) |

D0 as it stands is worst **9.16×** (`findings/32` §5.1). **Three of the four "repairs" are
WORSE than the incumbent on the line as a whole.** And `f_inc`'s required multiplier is
**not monotone** — 91.5 at the bottom, a minimum of **40.4** at φ = 0.913, back to 83.7 at the
top, a 2.26× swing with a turning point in the middle. **A single coefficient cannot trace a
U.** Incidence is refuted on shape as well as on magnitude, one level deeper than §1.1.

### 1.3 What is NOT refuted: the model's `Cp` floor is far below the measurement

Driven to the point where the fixed-angle row can no longer pass the flow, the model's
attainable `Cp` is **−2.38 … −2.30** across the line, against a measured minimum of −0.1430.
So **"loss cannot reach the measurement" is FALSE** — the kinematics permit it. The refutation
in §1.1 is about *what coefficient value it takes*, not about reachability. Stated plainly
because the opposite was the expected result and it did not happen.

---

## 2. Q2 — IS IT LOSS, OR FAILURE TO DIFFUSE? **The measurement answers, and the answer is not (A).**

`Cp → 0` has two physically distinct causes: **(A)** `P₀` destroyed — entropy, what every
candidate in the bake-off assumes; **(B)** the flow never decelerates — separation/blockage
means the geometric area is not used, dynamic head survives as a jet and mixes out downstream
of the tap plane.

**Method — measured data only, no model in the loop.** Measured exit static `p₄` (median of
the taps at `r ≥ 0.98·r₄`), measured `P₀₃`, `P₃`, measured physical `MDOT`, and measured `T₀₇`
as `T₀₄` (stationary rows do no work, CLAUDE.md rule 2 / `diffusion.py` module docstring).
Geometric `A₄ = 2πr₄b(1−blockage) = 0.024602 m²`; exit flow angle = the control's Carter angle
**42.968°**.

### 2.1 Branch (A): read it as a full channel

| φ | RDG | `Cp` meas | `V₄` (A) | `M₄` (A) | `P₀₄/P₀₃` | **ω = (P₀₃−P₀₄)/(P₀₃−P₃)** |
|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | +0.6572 | 56.5 | 0.146 | 0.9211 | 0.292 |
| 0.874 | 3846 | +0.5813 | 66.1 | 0.172 | 0.9069 | 0.349 |
| 0.958 | 8679 | +0.3583 | 79.7 | 0.204 | 0.8495 | 0.552 |
| 0.985 | 3842 | +0.2143 | 85.0 | 0.222 | 0.8121 | 0.686 |
| 1.000 | 3841 | +0.0330 | 92.4 | 0.242 | 0.7657 | 0.855 |
| 1.000 | 8676 | −0.1430 | 100.4 | 0.259 | 0.7197 | **1.023** |

Branch (A) requires the diffuser to destroy **29 % of the inlet dynamic head at low flow rising
to 102 % at the top row** — while simultaneously decelerating the flow from 252.8 m/s to
100.4 m/s, a kinematically *successful* 2.5:1 diffusion. **A channel that genuinely decelerates
2.5:1 and still ends below its own inlet static pressure is not a diffuser with a large loss
coefficient; it is an internally inconsistent picture.**

### 2.2 Branch (B): the effective-area reading

How much effective area reproduces the measured static, if the total-pressure loss is only what
the model already predicts (or zero)?

| φ | RDG | blockage @ `P₀₄ = P₀₃` (no loss) | blockage @ `P₀₄` = model | `A_eff/A_geom` (model) | jet `V₄` | jet `M₄` |
|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | 0.615 | 0.501 | 0.499 | 111.9 | 0.292 |
| 0.874 | 3846 | 0.591 | 0.502 | 0.498 | 130.4 | 0.342 |
| 0.958 | 8679 | 0.624 | 0.579 | 0.421 | 182.5 | 0.476 |
| 1.000 | 3841 | 0.656 | 0.625 | 0.375 | 231.3 | 0.625 |
| 1.000 | 8676 | 0.672 | 0.647 | 0.353 | 262.5 | 0.704 |

**Independent cross-check.** Running the *model* with all coefficients frozen and the **exit
area** as the only knob asks the same question from the other side, and lands in the same
place: the required `A_eff/A_geom` is **0.5225 → 0.3720** (blockage **0.478 → 0.628**),
against **0.501 → 0.647** from the measurement-only reconstruction. Two routes, one answer.

### 2.3 🛑 **THE HARD CONSTRAINT: the archive CONTRADICTS branch (A) on every admissible row**

`P₀` cannot **rise** across a stationary passage. Station 4 → bend → station 6 is stationary,
so `P₀₄ ≥ P₀₆`. `P₀₆` is measured.

> ### ⚠️ `P06` IS ONLY ADMISSIBLE ON ONE CAMPAIGN, AND THAT IS CHECKED HERE, NOT ASSUMED.
> `findings/24` §"P06/P07" recorded that the tap is campaign-dependent and reads **below `P07`**
> — a total-pressure *rise* across a stationary row — in one campaign. Confirmed on this line:
> `P06/P07` is **1.0036 – 1.0105 on all 9 `UFLAG=0` rows** and **0.9395 – 0.9581 on all 5
> `UFLAG=1` rows**. The five `UFLAG=1` rows are **excluded**; `UFLAG` is the campaign label,
> never a settling flag (CLAUDE.md rule 7b).

| φ | RDG | UFLAG | **ω(3→4) required by branch (A)** | **ω(3→6) MEASURED** | verdict |
|---:|---:|---:|---:|---:|---|
| 0.756 | 3862 | 0 | 0.292 | 0.189 | **CONTRADICTED** |
| 0.768 | 3859 | 0 | 0.289 | 0.188 | **CONTRADICTED** |
| 0.782 | 3856 | 0 | 0.286 | 0.187 | **CONTRADICTED** |
| 0.794 | 3852 | 0 | 0.287 | 0.189 | **CONTRADICTED** |
| 0.808 | 3850 | 0 | 0.292 | 0.195 | **CONTRADICTED** |
| 0.874 | 3846 | 0 | 0.349 | 0.242 | **CONTRADICTED** |
| 0.972 | 3843 | 0 | 0.589 | 0.435 | **CONTRADICTED** |
| 0.985 | 3842 | 0 | 0.686 | 0.514 | **CONTRADICTED** |
| 1.000 | 3841 | 0 | 0.855 | 0.648 | **CONTRADICTED** |

**Nine of nine.** The full-channel reading of the measured exit static implies a total pressure
at station 4 that is **lower than the total pressure measured at station 6, downstream of it,
after the bend.** That is impossible. **Branch (A) alone is refuted by the archive.**

The same inequality, inverted, is a **measurement-derived LOWER BOUND on the blockage**, with
no model in it (`P₀₄ = P₀₆` is the limit; the bend's own loss makes the true `P₀₄` higher and
the true blockage larger still):

| quantity | at the Carter exit angle (42.968°) | at the TE metal angle (36.710°) |
|---|---|---|
| **minimum exit blockage**, 9 admissible rows | **0.372 – 0.425** | 0.427 – 0.475 |
| maximum blockage (zero diffuser loss) | 0.588 – 0.672 | — |

**The effective exit area of the HECC vaned diffuser is between ~33 % and ~63 % of geometric,
and the lower end of that band is established without any model at all.**

### 2.4 Expressed as the quantity the channel geometry is argued in: the EFFECTIVE area ratio

| geometric | value |
|---|---|
| Galvas `AR = A₆/A₅` | **3.2965** |
| bare annulus / throat | **4.1120** |

| φ | RDG | `AR_eff` upper bound (`P₀₄=P₀₆`) | `AR_eff` at the model's loss | `AR_eff` at zero loss |
|---:|---:|---:|---:|---:|
| 0.756 | 3862 | 1.896 | 1.644 | 1.271 |
| 0.874 | 3846 | 2.070 | 1.643 | 1.348 |
| 0.972 | 3843 | 2.030 | 1.370 | 1.227 |
| 1.000 | 3841 | 1.957 | 1.236 | 1.133 |

**A channel built with an area ratio of 3.3–4.1 is behaving as if its area ratio were at most
≈ 2.0, and at the collapse rows at most ≈ 1.96 — plausibly as low as 1.13.** That is exactly
what `plans/32` §5's channel-geometry table predicts qualitatively: **L/W = 2.528** against
Clements & Artt's **2.13** ("recovers no more than a vaneless diffuser"), equivalent **2θ =
36–63°** against design practice of **8–10°**. A channel at that divergence is past the line of
appreciable stall in every published channel-diffuser stability map; **an effective area ratio
of 1.1–2.0 out of a geometric 3.3 is what fully-detached ("jet") flow looks like**, and it is
therefore physically plausible rather than an absurd requirement. *(§5 of that plan already
warns that "equivalent 2θ" is indicative, not a verdict, because in a radial cascade much of
the area growth is pitch growing with radius. That warning stands; this section supplies the
independent, measured quantity the warning asked for.)*

### 2.5 🛑 **WHAT THE MEASUREMENT CANNOT DO — the honest limit, not papered over**

1. **There is NO total-pressure instrumentation at station 4.** `inputs/12-station-map.md`
   row 4: the diffuser TE is *"part of the diffuser static array"* — statics only. The nearest
   downstream total is `P06`, at the EGV LE, **after the 90° bend**.
2. **Therefore (A) and (B) cannot be fully separated.** If the retained jet mixes out between
   station 4 and station 6 — which is exactly what "mixes out downstream" means — the mixing
   loss is already inside `P06`. `P06` bounds the pair; it does not resolve it. **The clean
   test needs a total-pressure rake at the diffuser TE, which the archive does not have.**
3. **What IS resolved:** the *extreme* (A) — a full channel with no retained dynamic head —
   is dead on all nine admissible rows (§2.3). Everything admissible is a **mixture**, and the
   blockage component of that mixture is at least 0.372.
4. **Blockage and deviation are DEGENERATE here.** The reconstruction constrains only the
   product `ρ·V·cos α·A`. The identical measured statics are reproduced at the **full**
   geometric area by an exit flow angle of **62.6 – 65.1°** (`P₀₄ = P₀₆` bound) or
   **72.3 – 76.1°** (zero loss), against the control's Carter **42.968°** and the TE metal
   **36.710°**. **"Effective area deficit" and "the vanes turn the flow far less than the metal
   angle says" are the same measurement.** Worth recording: the zero-loss required exit angle
   (72.3–76.1°) brackets the *diffuser inlet* angle (71.9–76.8°, `findings/29` table D) — i.e.
   the measured exit static is close to what a row that barely turns the flow at all would
   produce. **That is an observation, not a claim, and it is not evidence for any model.**
5. **The wall tap is a wall tap.** In a separated channel the mass-averaged static and the
   endwall static need not agree, and the exit-plane spread reaches 0.0411–0.1050 in `Cp`
   (the pre-registered band). This is distortion, not error (`findings/32` §10).
6. **`T₀₄ = T₀₇`** is used as measured. It is exact for a stationary passage in the model's own
   framing; the rig's `T07` carries its own instrument uncertainty, which is not propagated here.

---

## 3. Q3 — WHY DOES BLADE LOADING RUN BACKWARDS, AND HOW MUCH DOES IT MATTER?

Post-F1 `Df` across the 70 % line: **0.9405 → 0.8392**, monotone falling — matching the
generated `\DfDiffuserLo`/`\DfDiffuserHi` (0.839–0.940). **All 14 rows remain far outside
Lieblein's fitted ≈ 0.6** — 1.40× to 1.57× it — so M5 survives F1 unchanged, and
`DO-NOT-FIT.md` rule 7 still applies to both the magnitude **and the sign of the derivative**.

`Df` falls because the exit velocity rises (60.1 → 80.7 m/s pre-F1 basis; 56.3 → 75.8 m/s
post-F1) while the inlet velocity is pinned — the loading loss is *self-limiting by
construction* (`loading_loss` docstring). That is why it runs backwards: it is not a physical
statement that the row unloads toward choke, it is the correlation's own feedback.

### The two DIAGNOSTIC COUNTERFACTUALS — **clearly labelled as such, not proposed models**

| φ | RDG | `Cp` meas | band | `Cp` D0 | `Df` | Δh_load | **`Cp` FLAT** | **`Cp` NO-LOAD** | gap closed by FLAT | ×band D0 | ×band FLAT |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | +0.6572 | 0.0411 | 0.8018 | 0.9405 | 2825.3 | 0.8018 | 0.8996 | 0.0 % | 3.52 | 3.52 |
| 0.836 | 8684 | +0.6237 | 0.0491 | 0.7908 | 0.9100 | 2590.1 | 0.7826 | 0.8828 | 4.9 % | 3.40 | 3.23 |
| 0.913 | 8682 | +0.5117 | 0.0484 | 0.7771 | 0.8787 | 2374.1 | 0.7610 | 0.8633 | **6.1 %** | 5.48 | 5.15 |
| 0.958 | 8679 | +0.3583 | 0.0506 | 0.7677 | 0.8598 | 2253.5 | 0.7470 | 0.8504 | 5.1 % | 8.09 | 7.69 |
| 1.000 | 3841 | +0.0330 | 0.0761 | 0.7304 | 0.8402 | 2141.0 | 0.7056 | 0.8091 | 3.6 % | 9.16 | 8.84 |
| 1.000 | 8676 | −0.1430 | 0.1050 | 0.7281 | 0.8392 | 2131.0 | 0.7029 | 0.8065 | **2.9 %** | 8.30 | 8.06 |

*"FLAT" holds blade loading at its lowest-flow value, 2825.3 J/kg, across the whole sweep —
not increased, merely not allowed to fall. "NO-LOAD" removes the term entirely.*

**Answers:**

- **Holding blade loading FLAT closes at most 6.1 % of the gap (φ = 0.913), and only 2.9 % at
  the row that matters.** D0's worst goes 9.16× → 8.84× band. **The backwards derivative is a
  real defect and a numerically trivial one.**
- **Removing blade loading entirely moves `Cp` the WRONG WAY** — 0.7281 → 0.8065 at the top
  row, widening the gap. Obvious in hindsight (it is a loss), and worth stating: **"the
  dominant term is unwarranted" does not imply "deleting it helps."**
- The term's *level* is what it contributes; its *slope* is worth 3–6 % of the discrepancy.
  M1's arithmetic (`findings/29`) is confirmed and its importance is now bounded.

---

## 4. ALSO SETTLED — friction is structurally incapable of supplying SLOPE

Post-F1 mechanism ledger across the 70 % sweep, from the frozen model:

| φ | RDG | `V₃` | `V₄` | `V̄` | Δh friction | Δh incidence | Δh loading | Δh choke | SUM | `Cp` D0 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | 252.76 | 56.30 | 154.53 | **1384.6** | 48.3 | 2825.3 | 0.0 | 4258.1 | 0.8018 |
| 0.874 | 3846 | 249.63 | 64.90 | 157.27 | 1434.1 | 146.4 | 2503.1 | 0.0 | 4083.7 | 0.7851 |
| 0.958 | 8679 | 246.91 | 71.75 | 159.33 | 1472.0 | 260.4 | 2253.5 | 0.0 | 3985.9 | 0.7677 |
| 1.000 | 8676 | 246.00 | 75.75 | 160.87 | **1500.6** | 327.4 | 2131.0 | 831.2 | 4790.3 | 0.7281 |

- **`V₃` FALLS across the sweep: 252.76 → 246.00 m/s, −2.67 %.** The diffuser inlet velocity is
  pinned, and moves in the *wrong direction* for a rising loss.
- **`V̄` = ½(V₃+V₄) moves 154.53 → 160.87 m/s, +4.11 %.** Friction is `2·Cf·(L/d_h)·V̄²`, so the
  whole span of the friction term across the sweep is **1384.6 → 1500.6 J/kg, ×1.084** — and
  even that small rise is contributed by `V₄`, not by `V₃`.
- **The `Cp` gap to be explained grows ×6.02** (0.1446 at φ = 0.756 → 0.8711 at φ = 1.000).

> ### 🛑 **A COEFFICIENT MULTIPLIES; IT DOES NOT TILT.**
> `Cf` enters linearly and `V̄` is pinned, so raising `Cf` **scales the friction curve by a
> constant and adds essentially no slope.** Demonstrated rather than argued: `Cf` × 16.73
> (= 0.0836) puts the top row exactly on the measurement and leaves the bottom row at
> `Cp` = 0.0763 against a measured 0.6572 — **14.14× its own band, on the wrong side.**
> **The friction half of the hypothesis is refuted on structural grounds, independently of any
> coefficient value.** No `Cf` exists that can work, because the problem is shape and `Cf` has
> none to give.

For contrast, the two terms that **do** have shape are **incidence** (48.3 → 327.4 J/kg,
**×6.78**, the same order as the ×6.02 gap growth) and **choke onset** (0.0 → 831.2 J/kg,
absent over the first ten rows). That is why `f_inc` is the least-bad of the four in §1.2 —
and it still cannot be used, because §1.1 puts its required value 24–55× above a hard
physical ceiling of 1.

---

## 5. VERDICT ON THE MAINTAINER'S HYPOTHESIS

> *"we underestimate the loss vs flow … most probably inlet (angle mismatch) loss and friction
> losses."*

| clause | verdict |
|---|---|
| **"we underestimate the loss vs flow"** | ✅ **SURVIVES as a description.** D0 over-predicts `Cp` on 14 of 14 rows and the error grows 6-fold across the sweep. |
| **"…most probably inlet (angle mismatch) loss"** | ⚠️ **RIGHT SHAPE, REFUTED MAGNITUDE.** Incidence is the only internal term whose growth (×6.78) matches the gap's (×6.02) — so the *intuition about which mechanism has the right flow-dependence is correct*. But closing the gap needs `f_inc` = 24.2–54.9, above a **hard ceiling of 1.0** set by the term's own energy interpretation, and no single value fits the line (its requirement is U-shaped, 2.26× swing). **REFUTED as the cause.** |
| **"…and friction losses"** | ❌ **REFUTED STRUCTURALLY.** `V̄` moves +4.1 % where the gap moves ×6.02. A `Cf` multiplier translates the curve; it cannot tilt it. Requires `Cf` = 0.020–0.084 (4–17× published) *and* still fails at 14.14× band. |
| **the framing itself — "underestimate the LOSS"** | ⚠️ **PARTIALLY INVALIDATED.** On all nine rows with an admissible `P06`, the uniform-full-channel reading of the measured static implies `P₀₄ < P₀₆`, which is impossible. **At least 0.372–0.425 of exit blockage is required by the measurement itself**, with no model involved. The bake-off's premise — that a **recovery/loss law** is the missing object — is not the only reading of the data, and the archive's own totals argue against the pure-loss reading. **The candidate hunt of `findings/32` may have been looking for the wrong kind of object.** |

### 5.1 What this changes about the B4 null — a sharpening, not a retraction

`findings/32`'s **B4 stands and is untouched.** This document does not rescue any candidate,
score any candidate, or reach `Cp ≤ 0` with anything. It adds:

- ✅ **`findings/29` M4's untested clause is now TESTED and CONFIRMED in the strong form:**
  incidence cannot carry the droop **at any admissible coefficient**, because the required
  `f_inc` exceeds the term's own physical ceiling by 24–55×. **M4's caveat can be struck; the
  clause is now quotable, with this document as its evidence.**
- ✅ **A new, measurement-derived quantity that no candidate in the bake-off had:** the
  diffuser's **effective exit area is at most ~63 % and at least ~33 % of geometric**, and its
  **effective area ratio is at most ≈ 2.0 against a geometric 3.30–4.11.**
- ⚠️ **A re-framing to be tested, NOT adopted:** if the object that is missing is an
  **effective-area / blockage** closure rather than a **loss** correlation, then B4's second
  clause — *no published law covers `Cp` at this operating range* — is true for a reason
  sharper than "the tables stop at M = 0.8": **every candidate examined was a recovery law,
  and none of them carries a blockage degree of freedom at all.** Galvas's `B5` is a *throat*
  blockage input, not an exit one. D0 has no blockage state whatsoever: its exit area is
  geometric and its exit angle is flow-independent (M2).
- ❌ **NOT touched:** the three-machine sign split. **M4 is TERMINAL.** One machine, one line.
- ❌ **NOT claimed:** that the model is validated (`plans/27` §0.1 forbids the sentence, and it
  is not written).
- ❌ **NOTHING ADOPTED.** No coefficient, no blockage value, no area. `git diff --stat
  turbodesign/` is **EMPTY**.

### 5.2 The one thing that would settle it, and we do not hold it

**A total-pressure measurement at the vaned-diffuser trailing edge.** Station 4 is
static-only; `P06` sits after the bend and is admissible on only one of the two campaigns.
This is the same shape of limit as G12 and M4: **a question that needs instrumentation (or
hardware) we do not have, reported as impossible rather than as failed.** Any future claim
that the HECC diffuser's `Cp` collapse is a *loss* must first say which total-pressure plane
inside the diffuser it was measured at.

---

## 6. Provenance and what must happen before any of this is cited

| item | status |
|---|---|
| every number above | from a run performed 2026-07-22 against the FROZEN model at `f9dab05` |
| the driver | **UNTRACKED scratchpad script** — mirrors `VanedDiffuser.solve` (`diffusion.py:794-890`) exactly, with multipliers on `_Cascade.f_inc` / `.Cf` / `.blade_loading_k` and on the exit area, plus a measured-data-only reconstruction at station 4 |
| coefficients | **UNCHANGED. `coefficients.FROZEN` untouched, `data/coefficients.md` untouched.** |
| `turbodesign/` | **EMPTY DIFF** |
| tracked-evidence status | ❌ **NOT YET.** By `findings/29` §0's own standard this is a scratchpad diagnosis. **Promote §2's reconstruction to a tracked driver with a guard before quoting it in `docs/paper/`, and cite the generated macro, never the digits printed here.** |
