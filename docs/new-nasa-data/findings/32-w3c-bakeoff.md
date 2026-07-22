# 32 — W3c · **THE BAKE-OFF RESULT**: D0 vs D1 on the measured diffuser `Cp` — outcome **B4**

> ## ✅ PRE-REGISTERED. Metric, band and outcome table are `plans/29` §4, **SIGNED at commit `ec24419`**, before D1 existed and before any candidate ran.
> Neither gate has been restated, widened or reinterpreted. **No coefficient was created,
> changed or fitted.** `plans/27` §0.1 binds: nothing here says the model is validated, and
> **M4 — the three-machine falsification — stays TERMINAL.**

**Date:** 2026-07-22 · **Branch:** `feat/nasa-hecc` · **Governs:** `plans/32` E2, E4, E6
**Reproduce, end to end:**

```bash
uv run python my_scripts/w3c_bakeoff.py              # E2: the 70 % Nc selection line
uv run python my_scripts/w3c_bakeoff.py --transfer   # E4: every held-out HECC vaned line
uv run python my_scripts/map_tracker.py --config vaned --append --note "..."
```

---

## 0. THE RESULT IN ONE PARAGRAPH

**Both candidates fail both gates, and the published law that was supposed to fix the diffuser
does not reach the operating points that need fixing.** D0 (incumbent) is outside its own band
on **0 of 14** rows of the selection line, worst **9.16×**. D1 (Galvas 1973) is outside on
**0 of 12**, worst **8.96×**, and **cannot produce a number at all on the two φ = 1.000 rows** —
because HECC's throat Mach there is **0.810 / 0.814**, past Galvas's published axis limit of
**0.8**. Neither candidate reaches `Cp ≤ 0`. **This is outcome B4: a null, and a publishable
one.** The deliverable is the gap.

---

## 1. What was contested, and what the contest was NOT

**The contest is the RECOVERY LAW alone.** The choke criterion is held **common** between the
two arms — Dixon & Hall Eq. (7.60) on the geometric throat, which task C1 wired in and which
Galvas independently prescribes (`findings/30` §1.1, §1.4, §3). Everything upstream of the vane
leading edge is the **same solved state** for both arms: D1 is scored against the diffuser-inlet
`FlowState` the frozen solver produces, so a difference between the arms can only come from the
recovery law.

D1 was **not wired into `Stage`.** It is a bake-off candidate scored off-line. Consequence,
stated so it is not mistaken for a null result: **the map snapshots before and after E2 are
identical, cell for cell, by construction** (§6).

---

## 2. THE FULL CANDIDATE LIST — winners, losers, and blocked-with-reason

**Nothing was tried and left out.** `model-bakeoff` §4: reporting only the winner is a silent
multiple comparison, and the count is part of the result.

### 2.1 In the contest — both RUN, both REPORTED

| id | model | recovery law | result |
|---|---|---|---|
| **D0** | **incumbent — the CONTROL, byte-identical** | Lieblein `Df`, `Δh = 0.05·Df²·V²`, + incidence + friction + choke-onset | ❌ **fails both gates** |
| **D1** | **Galvas 1973, NASA TN D-7487** | `Cp**`(M_th, blockage, AR), **120 tabulated values**, listing p.26; `Cp := 0` at throat choke | ❌ **fails both gates, AND leaves its own published range on the decisive rows** |

**D3 (Dixon & Hall §7.13) is not a third arm.** It collapsed into the incumbent at C1
(`findings/30` §3): scoring D0+D3 against D0 would be scoring the code against itself.

### 2.2 Blocked — opened, then rejected, each with its reason

| candidate | why blocked |
|---|---|
| **D2 — Rodgers 1964, Fig. 6** | a digitised **figure**, not a table. The read uncertainty is itself an adjustable quantity. Blocked unless a tabulated form appears |
| **Sovran & Klomp 1967 / Kline et al. 1959** (Dixon Figs 7.27 / 7.25) | **incompressible** data (Dixon says so in his own text) for **conical** and **2-D rectangular** diffusers. Wrong geometry class, wrong Mach regime |
| **Dixon Eq. (7.61)** | derived for *"a radial blade impeller"*; HECC is backswept −36° |
| **Gong & Chen 2014, Eqs (28)/(29)** | `C_3S` and `C*_3` are **never defined in the paper**; Eq. (29)'s second term is un-squared, inconsistent with (28). **Not implementable as published** |
| **Aungier 1990, vaned diffusers** | that 1990 paper is **not in `research/papers/`**; the 1995 paper **IS** on the shelf and is **impeller-only** by its own scope statement (*"the present paper provides a description of the impeller performance prediction methods"*) |
| **Yang et al. 2023** | coefficients obtained by **NSGA-II optimisation**. Importing them is exactly what `DO-NOT-FIT.md` forbids |
| **Hong 2019 `λ ≈ 0.8`** | work-input coefficient **specific to their turbocharger**. Not importable |
| **Agromayor et al. 2019** (annular diffuser) | `C_f` fitted; cannot predict separation |
| **Kosuge et al. 1982** (stall limits) | the diffuser was **removed from the rig** |

**Count: 2 models run, 9 blocked entries recorded, 3 predictions in a separate column.**

### 2.3 NOT RUN in this bake-off, and why — recorded, not silently absent

- **F2 (exit / dump loss).** No published exit or sudden-expansion law for a **radial vaned
  cascade** exists in the sources held — the four candidate sources examined for it are the last
  four rows of §2.2. **The AR ≈ 4 dump into the annulus is therefore absent from BOTH arms.**
  That keeps the comparison internally valid and makes **neither arm absolutely correct**. Both
  halves are reported; this is the register's *common-omission* footnote.
- **F3 (roughness in `Cf`).** **Gate G13 is unanswered** — HECC's machined surface finish is not
  documented in what we hold. A relative roughness that is *chosen* rather than *measured* is a
  free parameter wearing a physics costume, and it would close the gap smoothly, which makes it
  maximally dangerous. **Not estimated. Not run.**

---

## 3. THE METRIC AND THE BAND — as declared, with the commit that declared them

From `plans/29` §4.1, **signed 2026-07-22 at commit `ec24419`**, quoted rather than paraphrased:

> **Metric:** measured vs modelled `Cp` at the diffuser TE, across the whole 70 % Nc flow sweep —
> **the shape, not one point.**
> `Cp = (P_TE − P3)/(P03 − P3)`; measured = the median of the archive's taps at `r ≥ 0.98·r4`;
> both arms are referenced to the **diffuser's own inlet**, so the stage's front-end offset
> divides out and this is a *component* comparison.
>
> **GATE 1 — MAGNITUDE.** `|Cp_model − Cp_measured| ≤ (that row's own exit-plane tap spread)` at
> **every** settled (`DFLAG=1`) row.
> **GATE 2 — SHAPE.** The model must reproduce **the sign of `dCp/dφ`** across the sweep **and
> actually reach `Cp ≤ 0` at φ = 1.000.** *"A candidate that merely flattens `Cp` without
> reversing it has not reproduced the mechanism, however close its magnitude lands. Such a
> candidate scores B3, never B1."*
>
> **Both gates are required for B1. Neither may be restated after any candidate has run.**

**Why component-level:** a stage number is contaminated by every component upstream, so selecting
on it picks the candidate that best *cancels other errors*. That is fitting through a side
channel.

---

## 4. E1b — D1's two derived inputs, CLOSED, and neither is a coefficient

Both were REQUIRED inputs with no default when D1 was built, deliberately left undecided
(`diffusion_candidates.py` ambiguities (C) and (D)). Both are now **derived**, in code, with a
guard test each.

### 4.1 Area ratio — pure geometry

Galvas's nomenclature p.18 reads `AR = A6/A5` with `ADTH = A5`. **`A6` is the CHANNEL exit, not
the bare annulus**: the channel exit plane is normal to the vane, so it is the annulus projected
by the TE metal angle.

```
A6 = 2π·r4·b·(1 − blockage) · cos(β_TE)  =  0.024602 · cos(36.71°)  =  0.019723 m²
AR = A6 / A_th                           =  0.019723 / 0.005983     =  3.2965
```

Inside Galvas's 1.2–5.0. **`findings/30` §1.5's `AR = 4.112` used the bare annulus and is an
UPPER BOUND, not Galvas's `AR`.** Both values sit inside the published axis, so the range guard
cannot arbitrate between them — which is exactly why the derivation is written out. The
projection uses the **metal** angle, never a computed flow angle: D1 has no exit flow angle by
construction, and using one would smuggle back the very deviation rule D1 exists to remove.

### 4.2 Throat blockage — Galvas's own method, from the LIVE state, never pinned

Galvas, printed p.7: *"a one-seventh power velocity distribution in the boundary layer along the
vaneless space endwalls ... used to calculate the displacement thickness representing vaned
diffuser throat blockage."*

```
x      = (r3 − r2)/cos(α)        the vaneless SPIRAL path, α = the live vaneless flow angle
Re_x   = ρ·V·x / μ(T)            ρ, V, T from the SOLVER's vaneless-space state at this point
                                 μ by Sutherland's law (state.py Air.viscosity), NOT the 288 K constant
δ      = 0.37·x / Re_x^0.2       turbulent flat plate
δ*     = δ/8                     1/7-power law — δ*/δ = 1/8 EXACTLY (algebra, not physics)
B5     = 2·δ*/b                  two endwalls
```

**It varies along the speedline, because the state does.** On 70 % Nc:
`B5 = 0.02577` at φ = 0.756 → **`0.02021`** at φ = 1.000. Inside Galvas's `BARR` axis
(0.02–0.12) — but by **1 part in 1000** at the top row. It is recomputed at every operating
point; pinning it to a representative value would convert a derived quantity into a chosen one,
which is category 3.

> ### 🛑 A COEFFICIENT-LEDGER CONSEQUENCE, DECLARED RATHER THAN BURIED
> Deriving `B5` brought the two constants of the flat-plate law (`C = 0.37`, `n = 1/5`) into
> `diffusion_candidates.py`, and the freeze guard's AST literal sweep **caught them** — working
> exactly as designed. They are declared in **`coefficients.CANDIDATES`** (never `FROZEN`) with a
> row in `data/coefficients.md` §12, and both are marked **`# UNVERIFIED — NO HELD PRIMARY PRINTS
> THEM`**: Galvas states the *method* on p.7 but prints neither number, and no source in
> `research/` prints them either. They are the standard textbook values; **that is not a
> citation**, and the distinction is recorded rather than smoothed.
>
> D1's module docstring previously claimed *"nothing is added to `coefficients.CANDIDATES`: D1 has
> no coefficient of its own."* **That became false at E1b and has been struck in place.**

---

## 5. E2 — THE SCORES. Both candidates, including the loser.

**HECC 70 % Nc, vaned build, all 14 settled rows. THIS LINE IS NOW TRAINING DATA, PERMANENTLY**
(`plans/29` §4.3, declared in advance; `model-bakeoff` §5: *selection consumes the data it
selected on*).

| φ | RDG | UFLAG | `Cp` meas | band | `Cp` **D0** | ×band | `Cp` **D1** | ×band | M_th | B5 | `Cp**` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.756 | 3862 | 0 | +0.6572 | 0.0411 | 0.8018 | 3.52 | 0.8844 | **5.53** | 0.479 | 0.02577 | 0.795 |
| 0.768 | 3859 | 0 | +0.6578 | 0.0429 | 0.8002 | 3.32 | 0.8799 | 5.18 | 0.490 | 0.02541 | 0.796 |
| 0.782 | 3856 | 0 | +0.6580 | 0.0455 | 0.7986 | 3.09 | 0.8751 | 4.78 | 0.502 | 0.02504 | 0.797 |
| 0.794 | 3852 | 0 | +0.6549 | 0.0476 | 0.7970 | **2.99** | 0.8706 | 4.53 | 0.513 | 0.02472 | 0.797 |
| 0.808 | 3850 | 0 | +0.6478 | 0.0488 | 0.7953 | 3.02 | 0.8656 | **4.47** | 0.525 | 0.02438 | 0.798 |
| 0.836 | 8684 | 1 | +0.6237 | 0.0491 | 0.7908 | 3.40 | 0.8528 | 4.66 | 0.555 | 0.02365 | 0.800 |
| 0.874 | 3846 | 0 | +0.5813 | 0.0493 | 0.7851 | 4.13 | 0.8359 | 5.16 | 0.594 | 0.02281 | 0.802 |
| 0.913 | 8682 | 1 | +0.5117 | 0.0484 | 0.7771 | 5.48 | 0.8109 | 6.18 | 0.648 | 0.02189 | 0.804 |
| 0.932 | 8681 | 1 | +0.4714 | 0.0485 | 0.7734 | 6.23 | 0.7983 | 6.75 | 0.676 | 0.02150 | 0.806 |
| 0.958 | 8679 | 1 | +0.3583 | 0.0506 | 0.7677 | 8.09 | 0.7776 | 8.29 | 0.720 | 0.02098 | 0.807 |
| 0.972 | 3843 | 0 | +0.3181 | 0.0549 | 0.7612 | 8.07 | 0.7698 | 8.22 | 0.739 | 0.02080 | 0.808 |
| 0.985 | 3842 | 0 | +0.2143 | 0.0604 | 0.7484 | 8.85 | 0.7552 | **8.96** | 0.769 | 0.02053 | 0.808 |
| **1.000** | 3841 | 0 | +0.0330 | 0.0761 | 0.7304 | **9.16** | — | — | **0.810** | 0.02024 | ⛔ **OUT OF RANGE** |
| **1.000** | 8676 | 1 | **−0.1430** | 0.1050 | 0.7281 | 8.30 | — | — | **0.814** | 0.02021 | ⛔ **OUT OF RANGE** |

### 5.1 Gate 1 — MAGNITUDE

| candidate | rows inside their own band | worst | rows with **NO prediction** |
|---|---|---|---|
| **D0** | **0 / 14** | **9.16×** | 0 |
| **D1** | **0 / 12** | **8.96×** | **2** (both φ = 1.000 rows) |

**Both fail.** And on the question of whether the challenger is an *improvement*, the answer is
unambiguous and negative: **D1 is worse than D0 on 12 of the 12 rows it can score** — every
single one. D1's best row is 4.47× against D0's 2.99×. D1's *worst* (8.96×) is smaller than D0's
(9.16×) **only because D1 refuses to answer on the two rows where D0 is worst**; that is a
narrower reporting window, not a better model. **D1 improves the magnitude nowhere.**

*A row a candidate cannot produce a number for is counted as neither a pass nor a fail, and is
reported separately. "No prediction" and "a prediction inside the band" must never look alike.*

### 5.2 Gate 2 — SHAPE

| candidate | sign of `dCp/dφ` | reaches `Cp ≤ 0` at φ = 1.000? | `Cp` at the top row |
|---|---|---|---|
| **D0** | ✅ reproduced (falls) | ❌ **NO** | **+0.7281** |
| **D1** | ✅ reproduced (falls) | ❌ **NO — it produces no value there at all** | n/a |
| *(D1 with `Cp** := 0` forced — see §5.3)* | ✅ reproduced | ✅ yes | −0.3994 |

**Both fail.** Both merely *flatten*; neither *reverses*. The pre-registration named this case in
advance and fixed its score: **B3, never B1.**

### 5.3 Galvas's `Cp := 0` branch — reported SEPARATELY, and it never fires

Galvas draws the vertical portion of a speedline by *"the assumption of zero static pressure
recovery in the vaned diffuser for the cases of vaned diffuser choke"* (p.8). That is the
published, parameter-free mechanism the bake-off was built to test. Forced on every row, it
**does** reach `Cp = −0.3994` at φ = 1.000 (measured −0.1430) and reproduces the sign — but it
still fails Gate 1 on **0 / 14** rows, worst **10.50×**, because at low flow zero recovery is
wildly wrong.

> ### 🛑 AND IT NEVER ACTUALLY FIRES. **The mechanism under test does not activate anywhere on the selection line.**
> Galvas's `Cp := 0` is conditioned on **vaned-diffuser choke**. On the 70 % Nc line the throat
> reaches `M_th = 0.814`, **not 1.0**, and D1 classifies **zero** rows as choked. So the branch
> that produces the collapse is unreachable at the very condition the collapse is measured at.
> The column above is a **diagnostic**, and it is **not D1's score.** Quoting it as one would be
> scoring the candidate on a mechanism its own author's criterion never triggers.

---

## 6. The before/after map snapshots

`docs/new-nasa-data/findings/MAP-TRACKER.md`, both at `7141cf2`, ledger `48d41294223c`, VANED,
147 rows.

| | before E2 | after E2 | Δ |
|---|---|---|---|
| every per-speed cell (7 speeds × 6 columns) | — | — | **0.00 (identical)** |
| every φ-bin residual (4 bins) | — | — | **0.00 (identical)** |
| diffuser `Cp` at 70 % Nc, top row | meas −0.1430 (spread 0.1050) vs model **0.7281** | identical | **0.00** |

**This is the experimental design, not a null.** D1 was scored as a candidate against the same
solved inlet state, and nothing was wired into `Stage`. **A map that moved here would have meant
the control was contaminated.** The two snapshots were verified equal line by line.

---

## 7. E4 — TRANSFER: what could be tested, and what CANNOT be

### 7.1 Held-out HECC vaned speed lines — D1 was tested on all six

| Nc | rows | D0 in band | D0 worst | D1 in band | D1 worst | **D1 rows OUT OF RANGE** | which axis | M_th range |
|---|---:|---|---:|---|---:|---:|---|---|
| **70 % (SELECTION)** | 14 | 0/14 | 9.16× | 0/12 | 8.96× | **2** | M_th > 0.8 | 0.479–0.814 |
| 75 % | 13 | 0/13 | 9.73× | 0/10 | 8.78× | **3** | M_th > 0.8 | 0.515–0.829 |
| 85 % | 23 | 0/23 | 11.81× | 0/16 | 8.50× | **7** | M_th > 0.8 | 0.587–0.829 |
| 90 % | 27 | 0/27 | 11.89× | 0/20 | 10.30× | **7** | M_th > 0.8 | 0.590–0.816 |
| 95 % | 24 | 0/24 | 10.49× | 0/18 | 9.16× | **6** | **blockage < 0.02** | 0.597–0.791 |
| 100 % | 29 | 0/29 | 10.31× | 0/18 | 8.28× | **11** | **blockage < 0.02** | 0.591–0.759 |
| 105 % | 17 | 0/17 | 9.77× | 0/17 | **10.88×** | 0 | — | 0.591–0.708 |

**D0: 0 of 147 rows inside band. D1: 0 of 111 scoreable rows inside band, with 36 rows out of
range.** Neither candidate reaches `Cp ≤ 0` on any line.

> ### 🛑 THE PRE-REGISTERED RANGE PREDICTION IS **REFUTED IN DIRECTION**, AND THAT IS REPORTED, NOT SMOOTHED.
> `plans/29` §4.3 and `findings/30` §1.5 declared, in advance: *"`M_th` rises with speed, so the
> 85–105 % lines will cross 0.8 and leave the table"*, and *"HECC 70 % Nc IS INSIDE GALVAS'S
> STATED RANGE ... on every row of the selection line."*
>
> **Both statements are wrong, and they are wrong in the same place.**
> 1. `M_th` **does not rise with speed** — it is HIGHEST on the 75 % line (0.829) and LOWEST at
>    105 % (0.708). Corrected flow rises with speed, but the diffuser-inlet stagnation density
>    rises faster.
> 2. **The SELECTION LINE ITSELF leaves the table** — at exactly the two φ = 1.000 rows, the rows
>    the whole experiment exists to explain. `findings/30` §1.5's `M_th = 0.766` at φ = 1.000 was
>    obtained by inverting `A_th/A*` from the ledger; D1's own throat solve gives **0.810 / 0.814**.
> 3. At **95 % and 100 %** the binding axis is not Mach at all — it is the **blockage lower bound**,
>    `B5 → 0.0199 < 0.02`. That axis was never mentioned in advance.
>
> **This is a STATED-LIMIT FAILURE, reported as one.** It is not an extrapolation, and it is
> **not a licence to widen the table, extend the interpolation, or add a high-Mach branch**
> (`plans/32` §1 "Explicitly NOT in this matrix"; `DO-NOT-FIT.md` rule 7). The 36 out-of-range
> rows are reported as *out of range*, never as predictions. `GalvasRangeError` fired on every
> one of them and nothing was clamped.

### 7.2 🛑 The VANELESS build, ECKARDT and CC3 — **NOT A FAILED TRANSFER. A TEST THAT CANNOT EXIST.**

| target | why D1 cannot be run on it |
|---|---|
| **HECC `vaneless_bmi`** | `hecc_stage.vaneless_diffusion_system` is `VanelessSpace → VanelessSpace → bend → EGV`. **There is no vaned diffuser**: no throat area `A5`, no TE metal angle, so no `AR` and no `Cp**` query exists to make. VANED and VANELESS are never pooled (`plans/29` §4.4) |
| **Eckardt Rotor O** | `eckardt_stage.build_stage` is `Impeller + a 3.4 mm VanelessSpace`, *"NOTHING ELSE ... no vaned diffuser, no EGV"* — Eckardt's measured `Π_t,30` is impeller-only |
| **NASA CC3** | `cc3_stage.build_stage` is `Impeller + VanelessSpace to r3 = 0.2543 m`, *"NOTHING ELSE — no vaned diffuser, no EGV"*; Fig. 8's measured station is **inside** the vaneless diffuser |

> ### **GATE G12 CANNOT BE CLOSED, AND THIS IS THE SHARPEST FINDING OF E4.**
> G12 asks: *does any candidate transfer to another machine at one coefficient set?* `plans/32`
> §6 calls it *"the whole claim rests here."*
>
> **We hold exactly one machine with a vaned diffuser, and exactly one measured vaned-diffuser
> `Cp` array.** A cross-machine transfer test of a *vaned-diffuser recovery law* is therefore
> **not possible with the data in this repository** — not failed, not deferred, **impossible.**
> Any future claim that a diffuser model "transfers" must first say which second vaned machine it
> transferred to.
>
> This is the same shape of limit as **M4**: a confound that needs hardware we do not hold.
> **It does not soften M4 and does not touch it** — M4 is about the three-machine stage-PR sign
> split, and remains **TERMINAL**.

---

## 8. ADJUDICATION against the pre-committed outcomes (`plans/29` §4.2)

| # | outcome | fires? | why |
|---|---|---|---|
| **B1** | a candidate reproduces the collapse within band **and** transfers | ❌ | neither candidate is inside band on a single row of any line |
| **B2** | a candidate matches HECC but **does not transfer** — *"a per-machine fit"* | ❌ | nothing matched HECC, so there was never anything to transfer |
| **B3** | candidates improve the shape but none reaches the band | ⚠️ **partially, and insufficiently** | both reproduce the **sign** of `dCp/dφ`; **neither reverses** to `Cp ≤ 0`, which the prereg names as the difference between "right" and "close". **D1 does not improve on D0's magnitude on any row it can score** |
| **B4** | **all candidates fail, and no published law covers `Cp` at this operating range** | ✅ **THIS ONE** | see below |
| **B5** | the defect fix alone moves the map materially | ❌ | already adjudicated at C1 (`plans/32` §0): the map did **not** move |

### 🔒 **OUTCOME: B4.** *"A null, and a publishable one. The gap is the deliverable."*

B4 fires **literally**, not by elimination. Its second clause — *no published law covers `Cp` at
this operating range* — is not an admission that we failed to find one; it is a **demonstrated
property of the best candidate we hold**:

- Galvas's `Cp**` table **stops at `M_th = 0.8`**, and HECC's collapse rows sit at **0.810–0.829**;
- Galvas's blockage axis **stops at 0.02**, and HECC's derived `B5` falls to **0.0199** at 95–100 % Nc;
- Galvas's `Cp := 0` collapse mechanism is conditioned on **choke**, and **the throat never chokes**
  anywhere on the selection line;
- the incumbent's Lieblein `Df` runs **0.839–0.940** (post-F1; generated as `\DfDiffuserLo` /
  `\DfDiffuserHi`, reproduce with `paper_numbers_tex.py`) against a fitted limit of
  ≈ 0.6 — the whole line outside it, which `DO-NOT-FIT.md` rule 7 calls **an error, not an
  extrapolation** (M5, confirmed at `findings/29`);
- and **no published exit/dump loss for a radial vaned cascade exists in what we hold at all**
  (§2.3), so the AR ≈ 4 dump is missing from **both** arms.

**Every published law in the candidate set either stops short of HECC's operating point or was
never fitted to a radial cascade in the first place.** That is the finding.

### 8.1 What this changes about **O1** — a permitted sharpening, and a partial retraction

`plans/27` §0.1 allows W3c to **relocate, sharpen or partially retract O1**. K1
(`findings/31`) already relocated it to the vaned diffuser. This document adds:

- ✅ **SHARPENED.** The vaned-diffuser residual is not merely large, it is **outside every
  published recovery law's stated range at the operating point where it appears.** "The model is
  wrong in the diffuser" becomes "**the diffuser runs where no held correlation is defined.**"
- ⚠️ **PARTIALLY RETRACTED — `findings/30` §1.5's claim that HECC 70 % Nc is inside Galvas's
  range is WITHDRAWN.** It is inside on 12 of 14 rows and **outside on the two that matter**
  (§7.1). The claim was made by inverting an area ratio, not by solving the throat; the direct
  solve supersedes it. The struck text stays visible in this document rather than being edited
  away upstream.
- ❌ **NOT touched:** the three-machine sign split. **M4 is TERMINAL.** Nothing here bears on it.
- ❌ **NOT claimed:** that the model is validated. `plans/27` §0.1 forbids the sentence and it is
  not written here.

---

## 9. WHICH DATA SELECTED, WHICH DATA TESTED

| role | data | status |
|---|---|---|
| **SELECTION / TRAINING — permanently** | **HECC vaned, 70 % Nc, 14 settled rows, measured `Cp` at 96 taps** | ⚠️ **CONSUMED.** It participated in the choice and can never again be quoted as independent evidence for a diffuser model. Declared here, per `model-bakeoff` §5 |
| held out, **tested** | HECC vaned 75 / 85 / 90 / 95 / 100 / 105 % Nc (133 further settled rows) | tested; §7.1 |
| held out, **impossible to test** | HECC `vaneless_bmi`, Eckardt Rotor O, NASA CC3 | **no vaned diffuser exists in any of them**; §7.2 |
| **prediction column** (never scored on this metric) | K1 ✅ confirmed (`findings/31`), K2 consistent-only, H1 untestable | separate column, never merged |

**One coefficient set throughout. No per-machine retuning of any kind was performed, considered,
or would have been permitted.**

---

## 10. WHAT THIS MEASUREMENT CANNOT DO — carried into every use of these numbers

- **Station 3 is PRESSURE-ONLY.** `T03` is derived; there is no station-3 temperature tap. This
  is a **P₀-destruction / static-recovery** measurement, **not an energy balance.** It can say the
  diffuser stops recovering; it **cannot** arbitrate how the loss splits between mechanisms.
- **The tap spread is DISTORTION, not an error bar.** The circumferential + hub/shroud spread at
  one radius is something a meanline **cannot reproduce by construction**. It is used here only
  as the pre-registered band. Inside the passage it reaches **1.76** against a signal swing of
  0.80, which is why gate **G10 is closed at the ENDPOINT ONLY** — the *profile* is
  distortion-dominated and is not validated here.
- **`UFLAG` is the campaign label, never a settling flag** (CLAUDE.md rule 7b). The vaned map is
  **two campaigns 18 months apart**; every row above carries its campaign. The measured TPR70
  cross-campaign spread at 70 % Nc is **4.94 %** (G5) — **a residual smaller than that means
  nothing.** The tracker's high-speed spread values (up to 19.1 %) are artefacts of a near-vertical
  speedline and are not used.
- **Galvas's own declared assumption travels with every D1 number:** his `Cp**` is measured on
  **square-throat straight channel diffusers with symmetrical pressure loading**, applied to a
  radial cascade **by assumption** — his word, on p.7. Even inside its range, D1 is a
  straight-channel law wearing a radial hat.
- **The `Cp**` definition itself is `# UNVERIFIED`.** `Cp = (p6 − p5)/(p5′ − p5)` is the standard
  channel-diffuser form (Dixon & Hall §7.11) and the only one under which Galvas's own loss
  equation closes — but **TN D-7487 never prints it**, and his reference 8 is not held.
- **`p5′ = p4′`.** Galvas gives no LE→throat loss, so D1 has **exactly one** loss mechanism
  against D0's four. That is the contest, and it is a property of the source, not a simplification
  chosen here.

---

## 11. Housekeeping

- **The control is intact.** `VanedDiffuser` behaviour is byte-identical; the only diff in
  `turbodesign/centrifugal/diffusion.py` is a **one-line docstring page-number correction**
  (`p. 6` → `p. 7`) that pre-dates this work — verified against the scan, no code path touched.
- `git diff --stat turbodesign/` shows **only `turbodesign/centrifugal/`**.
- Guards: `tests/unit/test_diffusion_galvas_candidate.py` — **20 green** (17 build guards + 3 new
  guards on the derived inputs, one of which asserts `B5` **is not constant**).
- The five macros `plans/32` §8.2 listed as MACRO DEBT now exist and are generated, never typed:
  `\DfDiffuserLo` `\DfDiffuserHi` `\DiffExitAngle` `\VaneArcMain` `\VaneChordMeridional`
  `\GalvasNvalues`. ⚠️ **Two of them moved when F1 landed** — the Carter exit angle is now
  **42.968°**, **not the 46.445° quoted throughout `plans/29` and `findings/30`**, and `Df` is
  **0.839–0.940**, **not 0.996–1.1265**. Every pre-F1 prose figure for those two quantities is
  stale wherever it still stands. **In `docs/paper/` those two numbers must be cited only as
  `\DiffExitAngle` and `\DfDiffuserLo`/`\DfDiffuserHi`** — the values written out here are for a
  findings document that carries its own reproduce command at the top, and they are the argument
  for macros, demonstrated on the register itself.
