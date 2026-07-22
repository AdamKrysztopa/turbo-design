# 30 — W3c · SOURCE AUDIT: the candidate set, admitted or blocked, after opening every paper

> ## ⚠️ TWO CLASSES OF NUMBER IN THIS DOCUMENT ARE SUPERSEDED. READ THIS FIRST.
> **1. Pre-F1 diffuser outputs.** W3c F1 (`f0c8618`) corrected the vaned chord from the
> MERIDIONAL extent (0.053264 m = `r4 − r3`) to the TRUE camberline arc (0.128920 m), so
> solidity went 0.5957 → 1.4419. The **46.445°** frozen exit angle and the **`Df` 0.996–1.1265**
> range quoted below are the PRE-F1 values; the current ones are the generated macros
> `\DiffExitAngle` and `\DfDiffuserLo`/`\DfDiffuserHi`. The *arguments* are unaffected — D1 still
> has no exit angle at all, and D0's `Df` still runs the whole line outside Lieblein's ≈0.6 — but
> **do not copy the magnitudes forward.**
>
> **2. §1.5's `AR = 4.112`.** That is the exit **ANNULUS** over throat and is arithmetically
> correct as such, but it is **NOT Galvas's `AR = A6/A5`**, whose `A6` is the CHANNEL exit area.
> `findings/32` §4.1 derives Galvas's `AR` as **3.2965** (`A6 = annulus · cos β_TE`). Both land
> inside 1.2–5.0, so the "INSIDE HIS RANGE" verdict below stands — but on 3.2965, not 4.112.

> ## 🟡 EXPLORATORY — **NOT PRE-REGISTERED.** No coefficient created, changed or fitted.
> This document **reads sources and freezes a candidate table**. It runs no candidate, scores
> no model, and adopts nothing. `plans/27` §0.1 binds it: nothing here says "the model is
> validated", and nothing here relocates, sharpens or retracts **O1**.

**Date:** 2026-07-22. **Branch:** `feat/nasa-hecc`. **Follows:** C0 (`032bedc`), C1 (`61a5ff0`).
**Governs:** `plans/_executed/29-w3c-diffuser-bakeoff.md` §3, which this document replaces in full.

---

## 0. Why this document exists

`plans/29` §3 froze a candidate table **before the sources had been opened**. Three papers
sat in `research/new/` and were listed as "admitted" on the strength of their titles. Under
this project's own rule — *a shelf is not a search; never cite an equation number to a paper
nobody has opened* — that table was not admissible.

**All three have now been read, plus the two primary sources they turned out to depend on.**
Two of the three do not survive as loss-model candidates. One of them refutes a premise of
the plan. And one of them turns out to have already published the equation that Task C1
implemented as a "defect fix".

**The result of opening the papers is that the candidate set got SMALLER, not larger.** That
is the honest outcome and it is recorded here rather than quietly absorbed.

---

## 1. What each source actually contains

### 1.1 `research/new/compressor_dixon.pdf` — Dixon & Hall, *Fluid Mechanics and Thermodynamics of Turbomachinery*, Ch. 7 ✅ **ADMITTED (choke only)**

**§7.13 "Choking in a compressor stage"** separates inlet, impeller and diffuser deliberately,
*"making separate analyses ... a necessity"*, and gives three closed forms:

| eq | component | form | frame |
|---|---|---|---|
| (7.57) | inlet | `ṁ/A = ρ₀a₀·[2/(γ+1)]^((γ+1)/(2(γ−1)))` | absolute |
| (7.59) | impeller | `ṁ/A = ρ₀₁a₀₁·[(2+(γ−1)U²/a₀₁²)/(γ+1)]^((γ+1)/(2(γ−1)))` | **relative, via rothalpy `I = h + ½(w²−U²)`** |
| (7.60) | **diffuser** | `ṁ/A = ρ₀₂a₀₂·[2/(γ+1)]^((γ+1)/(2(γ−1)))` | absolute, at **diffuser** stagnation |

> ### 🛑 Eq. (7.60) IS WHAT TASK C1 IMPLEMENTED. C1 was not an invention.
> Dixon: *"The relation for the choking flow, Eq. (7.57) holds for the diffuser passages, it
> being noted that stagnation conditions now refer to the **diffuser** and not the inlet."*
>
> `VanedDiffuser.throat_capacity` (`diffusion.py`) is `A_th·ρ₀·a₀·[2/(γ+1)]^((γ+1)/(2(γ−1)))`
> at the diffuser-inlet stagnation state — **Eq. (7.60), verbatim, at Cd = 1**. The commit
> `61a5ff0` presented it as a bare defect fix and did not cite it, because the source had not
> been opened yet. **That citation is now owed to the code.**
>
> **Lesson, generalised:** a "defect fix" can silently *be* a published law. Check before
> claiming novelty — and check before claiming it is *only* a defect fix, because if a
> published alternative exists the choice between them is category-2 selection.

**Stated limits, in Dixon's own words, both of which bite:**
- Eq. (7.61) (choke referred back to inlet conditions) assumes *"a radial blade impeller"* —
  **HECC is backswept −36°**, so (7.61) is outside its derivation. (7.60) itself is not.
- Fig. 7.27 (Sovran & Klomp 1967 recovery chart): *"**Compressible flow data was not
  available and incompressible data has been used**"*, and the chart is for **conical**
  diffusers. Fig. 7.25 is a **2-D rectangular** diffuser (Kline, Abbott & Fox 1959).

⛔ **Therefore Dixon's Cp charts are NOT admissible as a recovery law for a radial vaned
cascade at M_th ≈ 0.77.** They are incompressible and the wrong geometry class. `plans/29` §7
already forbade using them; the primary text now supplies the author's own reason.

### 1.2 `research/new/METS2Tutorial4.pdf` — Kurz, Brun et al., *Operation of Centrifugal Compressors in Choke Conditions*, 2nd Middle East Turbomachinery Symposium, Doha 2013 ⛔ **BLOCKED as a model — ✅ ADMITTED as a TEST**

**It contains no equation for diffuser recovery or diffuser loss.** Its numbered equations are
a momentum balance for **thrust load** (Eq. 4) and a surge-margin definition. It fails
`model-bakeoff` §1 criteria 1 and 2 (no equation, no published coefficients) and **cannot be a
candidate.** Recorded, not silently dropped.

**But it makes two statements that are directly falsifiable against data we already hold:**

1. > *"Vaned diffusers ... may show the same behavior described for the impeller inlet, and
   > **choke at high negative incidence angles and high velocities**."*

   Our tracked ledger has the diffuser LE incidence going **−2.8772° → −7.7176°** across the
   70 % sweep (findings/29 table E′) — increasingly negative, exactly as described.

2. > *"**Vaneless diffusers offer no particular challenge for operations in choke**"*, whereas
   vaned diffusers choke as above.

> ### ⭐ THIS IS A FREE HELD-OUT TEST, AND IT IS ALREADY IN THE ARCHIVE.
> Kurz predicts the collapse should be **VANED-SPECIFIC**. The HECC archive contains **both a
> vaned and a vaneless build**. If the vaneless build shows the same Cp/TPR collapse, Kurz's
> mechanism is refuted and with it the whole premise that this is a vaned-diffuser problem.
> **VANED and VANELESS rows are never pooled** — this is a comparison of two segregated
> families, not a merge.
>
> **Lesson, generalised:** a source with no equation can still be admissible — as a
> *prediction to test*, in a separate column from *models to run*. A bake-off table that has
> only one column throws these away.

### 1.3 `research/new/Hong_2019_...pdf` — Hong, Ban & Qi, *J. Phys. Conf. Ser.* **1300** 012007 ⛔ **BLOCKED as a recovery model — ✅ ADMITTED as a matching criterion**

**It is a design-optimisation method, not a loss model.** Its object is the **throat-area ratio
A_d/A_i** that makes impeller and diffuser choke at the same mass flow. It computes no Cp, no
diffuser loss, and no exit angle.

**And its two governing equations are not its own** — the paper states: *"**Dixon and Hall
[8] provided two equations** to predict φ_ti1 and φ_td1 as the maximum flow coefficient of the
impeller and diffuser."* Those are §1.1's (7.59) and (7.60) recast into flow-coefficient form.

Its own contribution is Eq. (3)/(4), the **matching coefficient** attributed to Rodgers and
Tamaki: `α = φ_td1/φ_ti1 = 1` at ideal match, giving `A_d/A_i` for simultaneous choke.

**Two fixed constants are declared and are NOT free:** `n = 1.5` (polytropic exponent),
`γ = 1.4`. A third, the work-input coefficient, is quoted as `λ ≈ 0.8` for **their** machine —
**machine-specific, must not be imported.**

⚠️ **Its validation is CFD + rig on a turbocharger with 8+8 impeller blades and 15 wedge
diffuser vanes, throats 1948.02 mm² and 440.70 mm².** HECC is 20+20 diffuser vanes and a
5983 mm² diffuser throat. No stated validity range beyond that machine.

**Admitted for one purpose only:** it gives a published, parameter-free way to ask *which
element chokes first, and does its identity switch with speed* — the question `findings/29` §5
flagged and deferred. It is **not** a Cp candidate and must never be scored on the Cp metric.

### 1.4 `research/papers/galvas_1973_NASA-TN-D-7487` — **RE-READ, and it changes two things** ✅ **ADMITTED (the leading candidate)**

The listing (p. 26) and the method text (p. 7-8) were both read directly from the scan.

**Table axes, read off the `DATA` statements — not inferred:**
- `AMT` = throat Mach `{0.2, 0.4, 0.6, 0.8}`
- `BARR` = aerodynamic blockage `{0.02, 0.04, 0.06, 0.08, 0.10, 0.12}`
- `PREC1…PREC5` = `Cp**` at area ratio `{1.2, 2.0, 3.0, 4.0, 5.0}` — **120 values, confirmed.**

**Galvas's method, in his own words:**
- *"Vaned diffuser choke is predicted from **one-dimensional continuity** using the computed
  values of weight flow, total temperature, total pressure, aerodynamic blockage, and **the
  geometric throat area**."* — **independently confirms C1**, from a second source.
- *"The vertical portions of the speed lines are approximated through the assumption of **zero
  static pressure recovery in the vaned diffuser** for the cases of vaned diffuser choke."*
  — **`Cp := 0` at choke. This is the mechanism the bake-off is testing, and it is published,
  parameter-free, and stated as an approximation by its own author.**
- *"The vaned diffuser exit critical velocity ratio is calculated using **one-dimensional
  continuity**."* — confirms D1 computes **no exit flow angle**, so M2's frozen 46.445° ceases
  to exist structurally rather than by tuning.

**Galvas's own stated limitation, which must travel with any result:**
> *"These data were recorded for channel diffusers with **symmetrical pressure loadings** about
> the channel centerline. The vaned diffuser in a centrifugal compressor is loaded with a
> **pressure gradient across the channel**. In this analysis **it was assumed** that the
> difference in the loadings ... would have **no effect** on calculated diffuser recovery."

Galvas's `Cp**` is measured on **square-throat straight channel diffusers**, applied to a
radial cascade **by assumption**. That is a declared modelling assumption, not a hidden one,
and it is the honest ceiling on any D1 result.

#### 🛑 G11 — CLOSED, and **AGAINST** the plan's expectation

`plans/29` §3 recorded: *"Galvas `PREC3` at blockage 0.10, M_th 0.2 reads `.652` in OCR and
`.642` on the scan. **Re-read the scan.** `.642` is the monotone-consistent value but must be
confirmed by eye."*

**Re-read at 300 dpi, cropped and magnified. The scan reads `.652`.** The full statement:

```
DATA((PREC3(I,J),I=1,4),J=1,6)/.782,.789,.796,.802,.750,.756,.762,
1.768,.708,.716,.724,.732,.672,.680,.687,.695,.652,.648,.654,.660,.
2604,.612,.619,.626/
```

**And the monotonicity argument that motivated `.642` does not survive the neighbouring
arrays.** `PREC1` and `PREC2` do rise monotonically with Mach — but `PREC4` **falls**
(`.842,.838,.833,.828`) and `PREC5` **falls** (`.878,.865,.852,.838`). `Cp**` rises with Mach
at low area ratio and falls at high area ratio, so `PREC3` (AR = 3.0) sits in the transition
where a non-monotone row is **physically unremarkable**.

> **`.652` is transcribed as published.** Changing it to `.642` would have been correcting a
> primary source to match an expectation — which is fitting, in the one place nobody would
> have looked for it. **The value stays `.652`; the anomaly is documented, not smoothed.**
>
> **Lesson, generalised:** when OCR and a plausibility argument disagree, the scan decides,
> and "the value that makes the table look right" is the one to distrust.

### 1.5 Where HECC sits inside Galvas's range — computed, not asserted

From the tracked ledger's `A_th/A*` (findings/29 table E′), inverting the area–Mach relation:

| φ | `A_th/A*` | `M_th` |
|---|---|---|
| 0.756 | 1.4196 | **0.4622** |
| 0.958 | 1.1039 | **0.6873** |
| 1.000 | 1.0539 | **0.7660** |

Area ratio `AR = 0.024602 / 0.005983 = ` **4.112**.

> ### ✅ HECC 70 % Nc IS INSIDE GALVAS'S STATED RANGE. IT IS THE ONLY CANDIDATE OF WHICH THAT IS TRUE.
> `M_th` 0.462 → 0.766 against Galvas's ≤ 0.8; `AR` 4.112 against his 1.2–5.0. **Inside on both
> axes, on every row of the selection line.**
>
> Contrast the incumbent **D0**: Lieblein `Df` runs **0.996 → 1.1265**, against a fitted limit
> near 0.6 — the entire speedline at ≥ 1.66× the limit, which `docs/DO-NOT-FIT.md` rule 7 calls
> **an error, not an extrapolation** (findings/29, M5 CONFIRMED).
>
> ⚠️ **Declared in advance, because it will matter at C5:** `M_th` rises with speed. The
> held-out lines at 85–105 % Nc will cross `M_th = 0.8` and **leave** Galvas's range. When that
> happens it is a **stated-limit failure, to be reported as one** — not an extrapolation, and
> not a licence to widen the table.

---

## 2. THE CANDIDATE TABLE — frozen here, replacing `plans/29` §3

**Column 1 = models that get run and scored. Column 2 = predictions that get tested. They are
not the same thing and are never mixed.**

### 2.1 Models to run against the metric

| id | model | recovery law | choke criterion | our point vs stated range | status |
|---|---|---|---|---|---|
| **D0** | **incumbent — CONTROL, byte-identical** | Lieblein `Df`, `0.05·Df²·V²` | throat (since C1) | `Df` 0.996–1.13 vs **≤ 0.6** ⛔ **OUTSIDE, by 1.66×** | ✅ runs |
| **D1** | **Galvas 1973, NASA TN D-7487** | `Cp**`(M_th, blockage, AR), 120 tabulated values, listing p. 26; **`Cp := 0` at throat choke** | 1-D continuity on the **geometric throat** | `M_th` 0.46–0.77 vs ≤ 0.8; `AR` 4.11 vs 1.2–5.0 ✅ **INSIDE** | ✅ runs |
| **D3** | **Dixon & Hall §7.13** | — (choke only; composes with D0) | Eq. (7.60), diffuser stagnation | analytic, no fitted range | ⚠️ **already in the code as C1** — see §3 |

### 2.2 Predictions to test (no equation, so never scored on Cp)

| id | source | prediction | how it is tested |
|---|---|---|---|
| **K1** | Kurz et al. 2013 | the choke collapse is **vaned-specific**; vaneless diffusers *"offer no particular challenge"* | compare the **vaneless build**'s TPR/Cp collapse against the vaned. Families segregated, never pooled |
| **K2** | Kurz et al. 2013 | vaned diffusers choke *"at high negative incidence angles"* | already consistent: LE incidence −2.88° → −7.72° (findings/29 E′). **Consistency, not confirmation** — one machine, one line |
| **H1** | Hong 2019 Eq. (3)/(4) (via Dixon 7.59/7.60) | impeller and diffuser choke at the same flow when `α = 1`; otherwise one element governs | compute `A_d/A_i` vs the matched value per speed — **does the governing element switch with speed?** |

### 2.3 Blocked — recorded with the reason, never silently dropped

| candidate | why blocked |
|---|---|
| **D2 — Rodgers 1964 Fig. 6** | **DOWNGRADED from `plans/29` §3.** A digitised **figure**, not a table; `plans/29` already marked it `PROXY`. Reading a curve by eye and then selecting on the result introduces a read uncertainty that is *itself* an adjustable quantity. **Blocked unless a tabulated form is found.** |
| **Sovran & Klomp 1967 / Kline et al. 1959** (Dixon Figs 7.25/7.27) | **incompressible data** (Dixon says so explicitly) for **conical and 2-D rectangular** diffusers. Wrong geometry class and wrong Mach regime for a radial cascade at `M_th` 0.77 |
| **Dixon Eq. (7.61)** | derived for *"a radial blade impeller"*; HECC is backswept −36° |
| **Gong 2014 Eqs (28)/(29)** | `C_3S` and `C*_3` **never defined in the paper**; Eq. (29)'s second term un-squared, inconsistent with (28). Not implementable as published |
| **Aungier's 1990 vaned-diffuser paper** ("Aerodynamic Performance Analysis of Vaned Diffusers") | **That 1990 paper is not in `research/papers/`; the 1995 paper IS held** (`aungier_1995_ASME-JTurbo-117_centrifugal-performance.pdf`) and is **impeller-only** by its own scope statement: *"The present paper provides a description of the impeller performance prediction methods"*. The equations exist, but not in what we hold |
| **Yang 2023** | coefficients obtained by **NSGA-II optimisation**. Importing them is precisely what `DO-NOT-FIT.md` forbids |
| **Hong 2019 `λ ≈ 0.8`** | work-input coefficient **specific to their turbocharger**. Not importable |

**Count, stated because it is part of the result: 3 models will run, 3 predictions will be
tested, 7 candidates are blocked.**

---

## 3. A consequence for C1 that must not be quietly absorbed

C1 (`61a5ff0`) was committed as a **category-1 defect fix**, on the reasoning that the code did
not implement its own geometry. That reasoning stands. But §1.1 and §1.4 now show the
implemented formula is **Dixon & Hall Eq. (7.60)**, and that **Galvas independently prescribes
the same 1-D-continuity-on-the-geometric-throat criterion**.

**This does not retroactively make C1 a coefficient change** — it added no adjustable quantity,
and `Cd = 1` is guarded by a test. **But it does two things:**

1. **The code owes a citation.** `throat_capacity`'s docstring cites `DO-NOT-FIT.md` and the
   internal consistency with `_choke_loss`, but not the published source. That is exactly the
   *"no magic numbers — every formula cites its source"* rule, applied to a formula that turned
   out to have one.
2. **D3 is no longer a separate candidate to implement — it is already the incumbent's choke
   criterion.** Scoring "D0+D3" against "D0" would be scoring the code against itself.
   `plans/29` Task C3's D3 half is therefore **complete, by C1**, and the bake-off's real
   contest is **D0 vs D1** on the recovery law, with the choke criterion held common.

**That is a material simplification of the experiment matrix, and it came from reading a
source rather than from running anything.**

---

## 4. What this changes, and what it does not

**It changes:**
1. `plans/29` §3's candidate table is **replaced** by §2 above. D2 is blocked; D3 collapses
   into C1; Kurz and Hong move to a separate, non-scored column.
2. **G11 is CLOSED at `.652`**, against the plan's stated expectation of `.642`.
3. **G12 gains a free held-out test (K1)** using the vaneless build already in the archive.
4. HECC 70 % Nc is confirmed **inside** Galvas's range and **outside** Lieblein's — the first
   time the two candidates have been placed against their own stated limits on the same rows.

**It does NOT:**
- ❌ run any candidate, score anything, or adopt anything.
- ❌ create, change or fit any coefficient. `git diff --stat turbodesign/` is empty at this
  document's commit; `data/coefficients.md` untouched.
- ❌ relocate, sharpen or retract **O1**.
- ❌ say anything about whether the model is validated. `plans/27` §0.1 forbids it.
- ❌ re-open the three-machine sign split. **M4 is terminal.**
